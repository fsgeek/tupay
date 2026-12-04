#!/usr/bin/env python3
"""SMR line: the hold-out runs of PREREG draft 3 §6, in the layout `smr-packets.py items` reads (BUILDERS.md).

derives: PREREG.md §6 (three repetitions per artifact per hold-out; each sweep its own systemd unit, 1 h and 24 GB;
records kept per repetition); §5 (the valid hold-outs, indexed as the suite controls indexed them); amendments 2 and 4
(exploratory artifacts run the same way); steward-practice.md (author code runs only in the sandbox; long processes
are tracked; a memory cap on everything the steward launches).

usage:
  smr-runs.py setup <runs> [--holdouts <dir>]    # extract the harness and artifacts, copy hold-outs, split sweeps
  smr-runs.py run   <runs> <arts> <reps> [--jobs N] [--runtime-max S]   # e.g. run <runs> mg,ic 1,2,3; resumable: a unit with a
                                                      # unit.json is never rerun

The steward never reads a hold-out: `setup` copies the files and splits each into single-sweep schedules by JSON
mechanics, and the runs print counts only. `--holdouts` lets the same code run on the author-visible example
schedules, for testing.
"""
import concurrent.futures, datetime, json, os, pathlib, re, shutil, stat, subprocess, sys, tarfile, tempfile

S = pathlib.Path('/home/tony/projects/tupay-private/smr'); MAIN = pathlib.Path('/home/tony/projects/tupay')
ARTS = {  # label: (export repository, first-version commit, directory, role); BUILDERS.md, runs layout
    'mg': ('export-model-gemini-r1', '5d9d06b', 'model', 'model'),
    'ic': ('export-impl-codex', '27a5330', 'impl', 'implementation'),
    'mn': ('export-model-neon-r1', 'fdc6801', 'model', 'model'),
    'ic2': ('export-impl-codex2-r1', 'f2856ac', 'impl', 'implementation'),
}
LIMITS = ['-p', 'MemoryMax=24G', '-p', 'MemorySwapMax=0']   # §6: 24 GB per sweep
RUNTIME = 3600                                              # §6: 1 h per sweep; --runtime-max only for tests


def rj(p): return json.loads(pathlib.Path(p).read_text())


def now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def setup(runs, holdouts=None):
    runs = pathlib.Path(runs); runs.mkdir(parents=True, exist_ok=False)
    (runs / 'base').mkdir()
    with tarfile.open(S / 'harness/rev2-73d9c8b.tar') as t: t.extractall(runs / 'base', filter='data')
    for lab, (repo, commit, d, _) in ARTS.items():
        (runs / 'art' / lab).mkdir(parents=True)
        tar = subprocess.run(['git', '-C', str(S / 'authors' / repo), 'archive', commit, d], capture_output=True,
                             check=True).stdout
        subprocess.run(['tar', '-x', '-C', str(runs / 'art' / lab)], input=tar, check=True)
    (runs / 'holdouts').mkdir(); (runs / 'units').mkdir(); (runs / 'scratch').mkdir(mode=0o700)
    if holdouts:
        src = sorted(pathlib.Path(holdouts).glob('*.json'))
    else:
        man = [r for r in json.loads((S / 'holdouts/MANIFEST.json').read_text()) if r['valid']]
        src = [S / 'holdouts/schedules' / r['name'] for r in man]
    n = 0
    for i, f in enumerate(src, 1):
        h = f'h{i:02d}'; raw = f.read_bytes(); (runs / 'holdouts' / f'{h}.json').write_bytes(raw)
        sched = json.loads(raw)
        for sw in sched['sweeps']:
            one = dict(sched); one['sweeps'] = [sw]
            assert re.match(r'^[A-Za-z0-9_.-]+$', sw['id']), 'sweep id unsafe as a path'
            (runs / 'units' / f"{h}__{sw['id']}.json").write_text(json.dumps(one, indent=1)); n += 1
    print(f'{len(src)} schedules, {n} sweep units per artifact per repetition')


def bwrap(runs, lab, unit, outdir):
    """The run sandbox (security review of 56eeffe, 2026-12-04): no network, no credential, an empty HOME. It sees only
    the harness and this artifact (read-only), this one sweep's schedule (read-only), and a fresh output directory
    that the host never trusts in place. It sees no other artifact, hold-out or record."""
    _, _, d, role = ARTS[lab]
    return ['bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--clearenv',
            '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/sbin', '/sbin',
            '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64', '--ro-bind', '/etc', '/etc',
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--tmpfs', '/home', '--dir', '/home/run',
            '--ro-bind', str(runs / 'base' / 'harness'), '/w/harness',
            '--ro-bind', str(runs / 'art' / lab), f'/w/art/{lab}',
            '--ro-bind', str(unit), '/w/unit.json',
            '--bind', str(outdir), '/w/out', '--chdir', '/w',
            '--setenv', 'HOME', '/home/run', '--setenv', 'PATH', '/usr/bin', '--setenv', 'LANG', 'C.UTF-8',
            '--setenv', 'PYTHONDONTWRITEBYTECODE', '1',
            '/usr/bin/python3', '-m', 'harness', 'run', '--artifact', f'art/{lab}/{d}/host_hybrid.py',
            '--schedule', 'unit.json', '--out', 'out/r', '--role', role]


ALLOWED = re.compile(r'^(results\.jsonl|summary\.json|logs/[^/]+\.jsonl|stderr/[^/]+\.txt)$')
CAP = 256 * 1024 * 1024


def copy_out(src, dst):
    """Copy the sandbox's output as data: regular files only, expected names only, never following a link, each
    opened with O_NOFOLLOW. Anything else is listed, not copied."""
    refused, n = [], 0
    for root, dirs, files in os.walk(src, followlinks=False):
        for name in dirs + files:
            p = pathlib.Path(root) / name; rel = str(p.relative_to(src))
            st = os.lstat(p)
            if stat.S_ISDIR(st.st_mode) and rel in ('logs', 'stderr'): continue
            if not stat.S_ISREG(st.st_mode) or not ALLOWED.match(rel) or st.st_size > CAP:
                refused.append(rel); continue
            fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
            with os.fdopen(fd, 'rb') as fh: data = fh.read(CAP + 1)
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            (dst / rel).write_bytes(data); n += 1
    return n, refused


def one(runs, lab, rep, unit, runtime=RUNTIME):
    h, sweep = unit.stem.split('__', 1)
    out = runs / lab / f'rep{rep}' / h / sweep           # host-only: the sandbox never sees this directory
    if (out / 'unit.json').exists() and rj(out / 'unit.json').get('result') != 'not-started': return 'skip'
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    scratch = pathlib.Path(tempfile.mkdtemp(dir=runs / 'scratch'))
    t0 = now()
    p = subprocess.run(['systemd-run', '--user', '--wait', '--pipe', '--collect', *LIMITS, '-p', f'RuntimeMaxSec={runtime}',
                        f'--working-directory={runs}', *bwrap(runs, lab, unit, scratch)],
                       stdin=subprocess.DEVNULL, capture_output=True)
    err = p.stderr.decode(errors='replace')
    started = 'Running as unit' in err or 'Finished with result' in err
    m = re.search(r'Finished with result: (\S+)', err)
    sysres = m.group(1) if m else ('success' if p.returncode == 0 else f'rc{p.returncode}')
    hrc = p.returncode if sysres in ('success', 'exit-code') else None
    n, refused = copy_out(scratch / 'r', out) if (scratch / 'r').is_dir() and not (scratch / 'r').is_symlink() else (0, [])
    shutil.rmtree(scratch, ignore_errors=True)
    result = 'success' if sysres == 'success' and hrc == 0 else (sysres if sysres not in ('success', 'exit-code')
                                                                    else f'harness-exit-{hrc}')
    if refused: result = 'refused-output'           # the output held something other than the harness's own files
    if not started: result = 'not-started'          # the unit never ran: a resume runs it again
    (out / 'harness.txt').write_bytes(p.stdout[-200000:])
    (out / 'unit.json').write_text(json.dumps({'result': result, 'systemd': sysres, 'harness_rc': hrc,
        'runtime_max': runtime, 'files': n, 'refused': refused[:50], 'start': t0, 'end': now(),
        'stderr_tail': err[-2000:]}, indent=1))
    return result


def run(runs, arts, reps, jobs=1, runtime=RUNTIME):
    runs = pathlib.Path(runs); units = sorted((runs / 'units').glob('*.json'))
    work = [(lab, int(rep), u) for rep in reps.split(',') for lab in arts.split(',') for u in units]
    tally = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        for res in ex.map(lambda w: one(runs, *w, runtime=runtime), work):
            tally[res] = tally.get(res, 0) + 1
    print(now(), 'units:', tally)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'setup': setup(a[1], a[a.index('--holdouts') + 1] if '--holdouts' in a else None)
    elif a[0] == 'run': run(a[1], a[2], a[3], int(a[a.index('--jobs') + 1]) if '--jobs' in a else 1,
                            int(a[a.index('--runtime-max') + 1]) if '--runtime-max' in a else RUNTIME)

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
import concurrent.futures, datetime, json, os, pathlib, re, subprocess, sys, tarfile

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
    with tarfile.open(S / 'harness/rev2-73d9c8b.tar') as t: t.extractall(runs)
    for lab, (repo, commit, d, _) in ARTS.items():
        (runs / 'art' / lab).mkdir(parents=True)
        tar = subprocess.run(['git', '-C', str(S / 'authors' / repo), 'archive', commit, d], capture_output=True,
                             check=True).stdout
        subprocess.run(['tar', '-x', '-C', str(runs / 'art' / lab)], input=tar, check=True)
    (runs / 'holdouts').mkdir(); (runs / 'units').mkdir()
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


def one(runs, lab, rep, unit, runtime=RUNTIME):
    h, sweep = unit.stem.split('__', 1)
    out = runs / lab / f'rep{rep}' / h / sweep
    if (out / 'unit.json').exists() and rj(out / 'unit.json').get('result') != 'not-started': return 'skip'
    out.parent.mkdir(parents=True, exist_ok=True)
    _, _, d, role = ARTS[lab]
    rel = out.relative_to(runs)
    sh = (f'rm -rf {rel}; python3 -m harness run --artifact art/{lab}/{d}/host_hybrid.py --schedule units/{unit.name} '
          f'--out {rel} --role {role} > {rel}.harness.txt 2>&1; echo $? > {rel}.rc\n')
    t0 = now()
    p = subprocess.run(['systemd-run', '--user', '--wait', '--pipe', '--collect', *LIMITS, '-p', f'RuntimeMaxSec={runtime}', '-E', f"PATH={os.environ['PATH']}", '-E', f"HOME={os.environ['HOME']}",
                        f'--working-directory={MAIN}', 'env', 'PROBE=1', str(MAIN / 'scripts/steward/author-sandbox.sh'),
                        str(runs), 'grok', '-s'], input=sh.encode(), capture_output=True)
    err = p.stderr.decode(errors='replace')
    started = 'Running as unit' in err or 'Finished with result' in err
    m = re.search(r'Finished with result: (\S+)', err)
    sysres = m.group(1) if m else ('success' if p.returncode == 0 else f'rc{p.returncode}')
    rcf = runs / f'{rel}.rc'
    hrc = rcf.read_text().strip() if rcf.exists() else None
    result = 'success' if sysres == 'success' and hrc == '0' else (sysres if sysres != 'success' else f'harness-exit-{hrc}')
    if not started: result = 'not-started'          # the unit never ran: a resume runs it again
    out.mkdir(parents=True, exist_ok=True)
    (out / 'unit.json').write_text(json.dumps({'result': result, 'systemd': sysres, 'harness_rc': hrc, 'runtime_max': runtime,
        'start': t0, 'end': now(), 'stderr_tail': err[-2000:]}, indent=1))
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

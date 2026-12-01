#!/usr/bin/env python3
"""SMR line: the suite controls on the frozen hold-outs (PREREG draft 3 §5), before any artifact runs on them.
usage: smr-suite-controls.py <out-dir>
derives: PREREG.md §5 (review 2, R17): pass_persist must PASS every reached cell; fail_flush_loss must FAIL at least one
clause-(c) cell; fail_foreign at least one clause-(b) cell; a schedule where pass_persist does not PASS is a schedule
defect, dropped and counted. The harness and its layers are author code, so everything runs INSIDE the sandbox. The
steward must not read the schedules, so this prints counts by schedule index only."""
import json, sys, shutil, subprocess, tarfile, pathlib, collections
S = pathlib.Path('/home/tony/projects/tupay-private/smr'); MAIN = pathlib.Path('/home/tony/projects/tupay')
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=False)
man = [r for r in json.load(open(S / 'holdouts/MANIFEST.json')) if r['valid']]
scratch = pathlib.Path('/home/tony/projects/tupay-smr-suite-controls'); shutil.rmtree(scratch, ignore_errors=True)
scratch.mkdir(); tarfile.open(S / 'harness/rev2-73d9c8b.tar').extractall(scratch); (scratch / 'hv').mkdir()
for i, r in enumerate(man, 1): shutil.copy(S / 'holdouts/schedules' / r['name'], scratch / 'hv' / f'h{i:02d}.json')
layers = ['pass_persist', 'fail_flush_loss', 'fail_foreign']
sh = ''.join(f'for f in hv/h*.json; do b=$(basename $f .json); python3 -m harness run --artifact harness/selftest/{L}.py '
             f'--schedule $f --out out/{L}/$b --role implementation > out/{L}-$b.log 2>&1; echo $? > out/{L}-$b.rc; done\n'
             for L in layers)
subprocess.run(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=16G', '-p', 'RuntimeMaxSec=4h', 'env', 'PROBE=1',
                str(MAIN / 'scripts/steward/author-sandbox.sh'), str(scratch), 'grok', '-s'],
               input=('mkdir -p out\n' + sh).encode(), cwd=MAIN, check=False, capture_output=True)
summary = {}
for L in layers:
    for i in range(1, len(man) + 1):
        b = f'h{i:02d}'; kinds = collections.Counter(); clauses = collections.Counter()
        rf = scratch / 'out' / L / b / 'results.jsonl'
        if rf.exists():
            for line in rf.read_text().splitlines():
                rec = json.loads(line)
                if 'crash_point' not in rec: continue   # the trailing count summary line
                kinds[rec['kind']] += 1
                for c in rec.get('violations', []) or []:
                    cl = c.get('clause') if isinstance(c, dict) else str(c)
                    if cl: clauses[cl] += 1
        rc = (scratch / 'out' / f'{L}-{b}.rc').read_text().strip() if (scratch / 'out' / f'{L}-{b}.rc').exists() else 'missing'
        summary[f'{L}/{b}'] = {'rc': rc, 'kinds': dict(kinds), 'clauses': dict(clauses)}
(out / 'summary.json').write_text(json.dumps(summary, indent=1))
shutil.copytree(scratch / 'out', out / 'raw'); shutil.rmtree(scratch, ignore_errors=True)
bad = [k for k, v in summary.items() if k.startswith('pass_persist/') and set(v['kinds']) - {'PASS', 'NOT_REACHED'}]
def any_clause(L, prefix): return sum(1 for k, v in summary.items() if k.startswith(L + '/') and any(c.startswith(prefix) for c in v['clauses']))
print('schedules', len(man))
print('pass_persist: schedules with a non-PASS reached cell (schedule defects):', len(bad), sorted(b.split('/')[1] for b in bad))
print('fail_flush_loss: schedules with a clause-(c) violation:', any_clause('fail_flush_loss', 'SC1.5(c)'))
print('fail_foreign: schedules with a clause-(b) violation:', any_clause('fail_foreign', 'SC1.5(b)'))
for L in layers:
    tot = collections.Counter()
    for k, v in summary.items():
        if k.startswith(L + '/'): tot.update(v['kinds'])
    print(L, 'kinds:', dict(tot))

#!/usr/bin/env python3
"""SMR line: do independently built artifacts fail together? (prereg/AMENDMENT-5.md A5.3; exploratory.)

derives: AMENDMENT-5.md A5.3 (registered before any hold-out run); log 2026-12-02 (diverse implementations as distributed
authority; Knight and Leveson 1986); BUILDERS.md B1 to B3 (cells, universes, triggers, reused from smr-packets.py).

usage: smr-correlation.py <runs> <out.json>

For each pair of artifacts among mg, mn (models) and ic, ic2 (implementations): over the cells both reached in
repetition 1 (kind not NOT_REACHED and not UNSUPPORTED in either), a cell is a failure for an artifact iff its
repetition-1 kind is FAIL or ERROR, or it fires assert_fail, exported_error or flushed_probe_error (B3). Reported per
pair: n, failures of each, joint failures, the coincidence ratio n_ab*n/(n_a*n_b) (1 = independent; Knight and Leveson's
measure), phi, and a 95% interval for the ratio from 2000 bootstrap resamples of hold-outs (cells within one schedule
are not independent), seed "smr-corr-5521". A pair with n_a = 0 or n_b = 0 has no ratio: reported, not evaluable.
"""
import importlib.util, itertools, json, math, pathlib, random, sys

spec = importlib.util.spec_from_file_location('pk', pathlib.Path(__file__).with_name('smr-packets.py'))
pk = importlib.util.module_from_spec(spec); spec.loader.exec_module(pk)
ARTS = ['mg', 'mn', 'ic', 'ic2']
FAMILY = {'mg': 'gemini', 'mn': 'gemini', 'ic': 'codex', 'ic2': 'codex'}
SIDE = {'mg': 'model', 'mn': 'model', 'ic': 'impl', 'ic2': 'impl'}


def rep1(runs, a):
    cells = {}
    for hd in sorted((runs / a / 'rep1').glob('h*')):
        for sd in sorted(p for p in hd.iterdir() if p.is_dir()):
            recs, _, _ = pk.load_unit(sd)
            for r in recs:
                fail = r['kind'] in ('FAIL', 'ERROR') or any(x.get('result') == 'fail' for x in r.get('asserts') or []) \
                    or bool(pk.log_triggers(pk.log_path(sd, r)))
                cells[pk.key_of(hd.name, r)] = (r['kind'], fail)
    return cells


def stats(rows):
    n = len(rows); na = sum(a for a, _ in rows); nb = sum(b for _, b in rows); nab = sum(a and b for a, b in rows)
    ratio = (nab * n / (na * nb)) if na and nb else None
    den = math.sqrt(na * (n - na) * nb * (n - nb)) if n else 0
    phi = ((nab * n - na * nb) / den) if den else None
    return {'n': n, 'n_a': na, 'n_b': nb, 'n_ab': nab, 'ratio': ratio, 'phi': phi}


def main(runs, out):
    runs = pathlib.Path(runs); data = {a: rep1(runs, a) for a in ARTS if (runs / a / 'rep1').is_dir()}
    res = {}
    for a, b in itertools.combinations(sorted(data), 2):
        common = [k for k in data[a] if k in data[b]
                  and data[a][k][0] not in ('NOT_REACHED', 'UNSUPPORTED') and data[b][k][0] not in ('NOT_REACHED', 'UNSUPPORTED')]
        by_h = {}
        for k in common: by_h.setdefault(k[0], []).append((data[a][k][1], data[b][k][1]))
        s = stats([x for v in by_h.values() for x in v])
        rng = random.Random('smr-corr-5521'); hs = sorted(by_h); boots = []
        for _ in range(2000):
            rows = [x for h in (rng.choice(hs) for _ in hs) for x in by_h[h]]
            r = stats(rows)['ratio']
            if r is not None: boots.append(r)
        boots.sort()
        s['ratio_ci95'] = [boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]] if len(boots) >= 100 else None
        s['bootstrap_evaluable'] = len(boots)
        s['kind'] = ('within-family' if FAMILY[a] == FAMILY[b] else 'cross-family') + \
                    (', same side' if SIDE[a] == SIDE[b] else ', model vs implementation')
        res[f'{a}~{b}'] = s
    pathlib.Path(out).write_text(json.dumps(res, indent=1, sort_keys=True) + '\n')
    for k, v in res.items():
        print(k, v['kind'], 'n', v['n'], 'fail', v['n_a'], v['n_b'], 'joint', v['n_ab'], 'ratio', v['ratio'], v['ratio_ci95'])


if __name__ == '__main__':
    main(*sys.argv[1:3])

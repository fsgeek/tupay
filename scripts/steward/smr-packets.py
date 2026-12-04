#!/usr/bin/env python3
"""SMR line: the packet builders (PREREG draft 3 §3, §6 to §9; registration 2; amendments 2 and 4).

derives: PREREG.md §3 (builders committed before any hold-out run), §6 (cells, universes), §7 (items, coverage),
§8 (judge packets, design gate, clustering, mapping), §9 (stage-1 list); prereg/PROMPTS.md §3 to §6 and §8 (prompts,
seeds); prereg/BUILDERS.md B1 to B17 (the readings this code implements; cited per function).

Reads records only. Never imports the harness or any author code (both are author code; they run only in the sandbox).
No steward text enters any packet: every packet is a prompt from PROMPTS.md verbatim plus materials under headers.

usage:
  smr-packets.py headings                                      # B8: the frozen paper section cut list
  smr-packets.py items   <runs> <set> <out>                    # §6, §7: universes, items, coverage
  smr-packets.py judge-packets <out>                           # §8: one packet per item, call order
  smr-packets.py judge  <out> <A|B>                            # §8: run the calls (OPENROUTER_API_KEY)
  smr-packets.py gate   <out>                                  # §8, R6: design candidates, invalid clauses
  smr-packets.py cluster-packets <out>                         # §8: one clustering packet per judge
  smr-packets.py cluster <out> <A|B>                           # §8: run a clustering call
  smr-packets.py mechanisms <out>                              # B13: coarser clustering, frozen components
  smr-packets.py mapping-packet <out>                          # §8: Kimi's mapping packet
  smr-packets.py map <out>                                     # §8: run Kimi's mapping call
  smr-packets.py stage1 <out> <steward-labels.json>            # §8 precedence, §9 stage-1 list
"""
import hashlib, json, os, pathlib, random, re, subprocess, sys, time, urllib.request, urllib.error

S = pathlib.Path('/home/tony/projects/tupay-private/smr')
HARNESS_TAR = S / 'harness/rev2-73d9c8b.tar'
AUTHORS = S / 'authors'
SETS = {'R': ('mg', 'ic'), 'E1': ('mn', 'ic'), 'E2': ('mc', 'ic'), 'E3': ('mg', 'ic2')}   # (model, implementation)
SETUP = {  # B14: each author checkout's steward setup commit (the author-visible documents)
    'export-impl-codex': 'b25662f', 'export-impl-codex2-r1': '92b7c91',
    'export-model-gemini-r1': 'a3b767c', 'export-model-neon-r1': '2a7b109'}
JUDGES = {'A': 'xiaomi/mimo-v2.6-pro', 'B': 'tencent/hy4'}
MAPPER = 'moonshotai/kimi-k3.1-pro'
NONPASS_BAD = set('acefx')          # §8 design gate: neither judge includes any of these
IN_SCOPE_S = ['S1', 'S3', 'S4', 'S5', 'S7']
ID_RE = re.compile(r'\bS[CFED]\d+\.\d+\b')


def rj(p): return json.loads(pathlib.Path(p).read_text())
def wj(p, o): pathlib.Path(p).write_text(json.dumps(o, indent=1, sort_keys=True) + '\n')
def sha(t): return hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()
def norm(t): return re.sub(r'\s+', ' ', re.sub(r'-\n(?=[a-z])', '', t)).strip()


# ---------------------------------------------------------------- prompts (PROMPTS.md, verbatim)
def prompt(n):
    """The quoted prompt of PROMPTS.md section n, its '> ' prefixes removed, nothing else."""
    text = (S / 'prereg/PROMPTS.md').read_text()
    sec = re.split(r'\n## ', text)
    body = next(s for s in sec if s.startswith(f'{n}. '))
    lines = [l[2:] if l.startswith('> ') else l[1:] for l in body.splitlines() if l.startswith('>')]
    assert lines, n
    return '\n'.join(lines)


def section_text(n):
    text = (S / 'prereg/PROMPTS.md').read_text()
    return next(s for s in re.split(r'\n## ', text) if s.startswith(f'{n}. '))


# ---------------------------------------------------------------- inputs and paper (B7, B8)
def inputs_sections():
    """B7: each id's section of inputs-v3.md, from its heading to the next heading of the same or higher level."""
    lines = (S / 'inputs-v3.md').read_text().splitlines(keepends=True)
    heads = [(i, len(m.group(1)), m.group(2)) for i, l in enumerate(lines)
             for m in [re.match(r'^(#{1,6}) (S[CFED]\d+\.\d+)\b', l)] if m]
    allheads = [(i, len(re.match(r'^(#+)', l).group(1))) for i, l in enumerate(lines) if re.match(r'^#+ ', l)]
    out = {}
    for i, lvl, cid in heads:
        end = next((j for j, l2 in allheads if j > i and l2 <= lvl), len(lines))
        out[cid] = ''.join(lines[i:end]).rstrip() + '\n'
    return out


def paper_sections():
    """B8: the paper cut at numbered subsection headings (N.N or N.N.N then a capital). pdftotext lost the top-level
    headings (bare digits among figure labels), so a top-level section's opening text stays with the subsection
    before it. The first segment is 'front matter'."""
    lines = (S / 'paper.txt').read_text().splitlines(keepends=True)
    cuts = [(0, 'front matter')] + [(i, l.strip()) for i, l in enumerate(lines)
                                    if re.match(r'^\d\.\d(\.\d)? +[A-Z]', l)]
    segs = []
    for k, (i, name) in enumerate(cuts):
        end = cuts[k + 1][0] if k + 1 < len(cuts) else len(lines)
        segs.append((name, ''.join(lines[i:end])))
    return segs


LIG = {'\ufb00': 'ff', '\ufb01': 'fi', '\ufb02': 'fl', '\ufb03': 'ffi', '\ufb04': 'ffl'}
def canon(t):
    """B8: lowercase letters and digits only, ligatures unfolded, hyphens deleted, other punctuation a space."""
    for k, v in LIG.items(): t = t.replace(k, v)
    t = re.sub(r'[-\u2010\u2011]\s*\n\s*', '', t.lower())
    t = re.sub(r'[-\u2010\u2011]', '', t)          # pdftotext drops hyphens it joins ("HostHybrid"); so does canon
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', t)).strip()


def cited_paper(clause_texts):
    """B8: sections of the paper containing a v3 quotation of the given clause sections; plus unlocated quotes.
    A quotation is split at its ellipses ("…" or "..."); every fragment of three or more words must be found
    (canonical form) in one section, or the quotation is unlocated."""
    segs = paper_sections(); csegs = [canon(t) for _, t in segs]
    hit, unloc = [], []
    for txt in clause_texts:
        for q in re.findall(r'^> “(.+?)”', txt, re.M):
            frags = [canon(f) for f in re.split(r'…|\.\.\.', q)]
            frags = [f for f in frags if len(f.split()) >= 3]
            k = next((k for k, s in enumerate(csegs) if frags and all(f in s for f in frags)), None)
            if k is None: unloc.append(q)
            elif k not in hit: hit.append(k)
    return [segs[k] for k in sorted(hit)], unloc


# ---------------------------------------------------------------- records (B1 to B3)
def load_unit(d):
    recs = []
    rf = d / 'results.jsonl'
    if rf.exists():
        for line in rf.read_text().splitlines():
            if line.strip(): recs.append(json.loads(line))
    unit = rj(d / 'unit.json') if (d / 'unit.json').exists() else {'result': 'missing'}
    ok = rf.exists() and unit.get('result') == 'success'
    return recs, unit, ok


def key_of(h, r): return (h, r['sweep_id'], r['crash_point'], r['durable_subset'])
def kid(k): return '|'.join(k)


def log_path(d, r):
    """The harness's own slug for a record's log (runner._slug)."""
    cp = r['crash_point'].replace(':', '-')
    sub = r['durable_subset']
    for ch in '{}" ': sub = sub.replace(ch, '')
    sub = sub.replace(':', '-').replace(',', '_').replace('#', 's')
    name = f"{r['sweep_id']}__{cp}__{sub}.jsonl"
    # Records are written inside the run sandbox, where the artifact could rewrite them: their fields are untrusted.
    # A name that could leave logs/ yields a path that does not exist (security review of the runner, 2026-12-04).
    if '/' in name or '\\' in name or name.startswith('.') or '\0' in name:
        return d / 'logs' / '__refused_name__'
    return d / 'logs' / name


def safe_read(p):
    """A log as text only if it is a regular file and not a link (the runner copies only such files; this re-checks)."""
    p = pathlib.Path(p)
    if p.is_symlink() or not p.is_file(): return None
    return p.read_text()


def log_triggers(path):
    """B3 (iii) and (iv), from the event log: non-probe exported error/invalid; flushed-LBA probe error/invalid."""
    out = set()
    txt = safe_read(path)
    if txt is None: return out
    ev = [json.loads(l) for l in txt.splitlines() if l.strip()]
    inj = next((e['log_seq'] for e in ev if e.get('kind') == 'inject'), None)
    acks, flushes = {}, []
    for e in ev:
        if e.get('kind') != 'exported_op': continue
        st = e.get('status')
        if not e.get('probe') and st in ('error', 'invalid'): out.add('exported_error')
        if inj is not None and e['log_seq'] < inj and st == 'ok':
            if e.get('op') == 'write': acks.setdefault(e.get('lba'), []).append(e['log_seq'])
            elif e.get('op') == 'flush': flushes.append(e['log_seq'])
    flushed = {lba for lba, a in acks.items() if any(f > x for x in a for f in flushes)}
    for e in ev:
        if e.get('kind') == 'exported_op' and e.get('probe') and e.get('status') in ('error', 'invalid') \
                and e.get('lba') in flushed:
            out.add('flushed_probe_error')
    return out


def cmd_items(runs, setname, out):
    runs, out = pathlib.Path(runs), pathlib.Path(out); out.mkdir(parents=True, exist_ok=False)
    pair = SETS[setname]; arts = {}
    for a in pair:
        reps = {}
        for rd in sorted((runs / a).glob('rep*')):
            k = int(rd.name[3:]); cells = {}; killed = []
            for hd in sorted(rd.glob('h*')):
                for sd in sorted(p for p in hd.iterdir() if p.is_dir()):
                    recs, unit, ok = load_unit(sd)
                    if not ok: killed.append([hd.name, sd.name, unit.get('result')])
                    for r in recs:
                        trig = set()
                        if r['kind'] != 'PASS': trig.add('kind:' + r['kind'])
                        if any(x.get('result') == 'fail' for x in r.get('asserts') or []): trig.add('assert_fail')
                        trig |= log_triggers(log_path(sd, r))
                        cells[key_of(hd.name, r)] = {'rec': r, 'trig': sorted(trig), 'dir': str(sd)}
            reps[k] = {'cells': cells, 'killed': killed}
        arts[a] = reps
    model, impl = pair
    uni = {a: set(arts[a][1]['cells']) for a in pair}
    items, coverage_items, nondet, unreached, missing = [], [], [], [], {a: [] for a in pair}
    for key in sorted(uni[model] | uni[impl]):
        per = {}
        for a in pair:
            reps = []
            for k in sorted(arts[a]):
                c = arts[a][k]['cells'].get(key)
                if c is None and key in uni[a] and k > 1: missing[a].append([kid(key), k])
                reps.append({'rep': k, **({'kind': c['rec']['kind'], 'trig': c['trig']} if c else {'kind': None, 'trig': []})})
            per[a] = reps
        trig = sorted({t for a in pair for r in per[a] for t in r['trig']})
        kinds = {a: {r['kind'] for r in per[a] if r['kind']} for a in pair}
        only = [a for a in pair if key not in uni[a]]
        if only: coverage_items.append({'key': kid(key), 'absent_from': only})
        for a in pair:
            if len(kinds[a]) > 1: nondet.append({'key': kid(key), 'artifact': a, 'kinds': sorted(kinds[a])})
        allnr = all(k == {'NOT_REACHED'} for k in kinds.values() if k)
        real = [t for t in trig if t != 'kind:NOT_REACHED']
        if allnr and not real:
            unreached.append(kid(key)); continue
        if trig:
            items.append({'id': f'{setname}-{len(items) + 1:04d}', 'key': list(key), 'triggers': trig, 'per': per})
    cov = coverage_table(arts, pair)
    wj(out / 'items.json', {'set': setname, 'pair': {'model': model, 'impl': impl}, 'items': items})
    wj(out / 'report.json', {'coverage_items': coverage_items, 'nondeterminism_items': nondet, 'unreached': unreached,
                             'missing': missing, 'killed': {a: {k: arts[a][k]['killed'] for k in arts[a]} for a in pair},
                             'coverage': cov, 'runs': str(runs)})
    print(f'{setname}: items {len(items)}, coverage items {len(coverage_items)}, nondeterminism {len(nondet)}, '
          f'unreached {len(unreached)}')


def coverage_table(arts, pair):
    """§7, per artifact and clause SC1.1 to SC1.5, over repetition 1. A cell belongs to a clause if any of its asserts
    derives that clause. 'recovered_and_scored': the record's `oracle` assert has result pass or fail (the harness
    logs it only after recovery and the per-sector oracle ran). 'clause_assert_scored': an assert deriving the clause
    has result pass or fail (reported beside it, not used by §7)."""
    out = {}
    for a in pair:
        t = {}
        for key, c in arts[a][1]['cells'].items():
            r = c['rec']; asserts = r.get('asserts') or []
            oracle = any(x.get('assert_id') == 'oracle' and x.get('result') in ('pass', 'fail') for x in asserts)
            cls = {m for x in asserts for m in ID_RE.findall(str(x.get('derives'))) if m.startswith('SC')} or {'(none named)'}
            for cl in cls:
                row = t.setdefault(cl, {'cells': 0, 'recovered_and_scored': 0, 'clause_assert_scored': 0,
                                        'clause_c_checks': 0, 'unsupported': 0, 'not_reached': 0, 'error': 0})
                row['cells'] += 1
                if oracle: row['recovered_and_scored'] += 1
                if any(cl in ID_RE.findall(str(x.get('derives'))) and x.get('result') in ('pass', 'fail') for x in asserts):
                    row['clause_assert_scored'] += 1
                row['unsupported'] += r['kind'] == 'UNSUPPORTED'
                row['not_reached'] += r['kind'] == 'NOT_REACHED'
                row['error'] += r['kind'] == 'ERROR'
                if oracle: row['clause_c_checks'] += flushed_probed(pathlib.Path(c['dir']), r)
        t['_total'] = {'clause_c_checks': sum(flushed_probed(pathlib.Path(c['dir']), c['rec'])
                                              for c in arts[a][1]['cells'].values()
                                              if any(x.get('assert_id') == 'oracle' and x.get('result') in ('pass', 'fail')
                                                     for x in c['rec'].get('asserts') or [])),
                       'cells': len(arts[a][1]['cells'])}
        out[a] = t
    return out


def flushed_probed(d, r):
    """A clause-(c) check happened: some flushed LBA got an ok probe."""
    txt = safe_read(log_path(d, r))
    if txt is None: return 0
    ev = [json.loads(l) for l in txt.splitlines() if l.strip()]
    inj = next((e['log_seq'] for e in ev if e.get('kind') == 'inject'), None)
    if inj is None: return 0
    acks, fl = {}, []
    for e in ev:
        if e.get('kind') == 'exported_op' and e['log_seq'] < inj and e.get('status') == 'ok' and not e.get('probe'):
            if e.get('op') == 'write': acks.setdefault(e['lba'], []).append(e['log_seq'])
            elif e.get('op') == 'flush': fl.append(e['log_seq'])
    flushed = {l for l, a in acks.items() if any(f > x for x in a for f in fl)}
    return sum(1 for e in ev if e.get('kind') == 'exported_op' and e.get('probe') and e.get('status') == 'ok'
               and e.get('lba') in flushed)


# ---------------------------------------------------------------- judge packets (B4 to B10)
def xy(item_id): return random.Random('smr-xy-2903:' + item_id).random() < 0.5   # True: X = model


def item_materials(it, runs_meta, pair):
    h, sweep = it['key'][0], it['key'][1]
    model, impl = pair['model'], pair['impl']
    x_is_model = xy(it['id'])
    X, Y = (model, impl) if x_is_model else (impl, model)
    runs = pathlib.Path(runs_meta)
    def recs_and_log(a):
        lines, logp = [], None
        for r in it['per'][a]:
            d = runs / a / f"rep{r['rep']}" / h / sweep
            rf = d / 'results.jsonl'
            if rf.exists():
                for line in rf.read_text().splitlines():
                    if line.strip():
                        rec = json.loads(line)
                        if key_of(h, rec) == tuple(it['key']):
                            lines.append(f"repetition {r['rep']}: {line}")
                            if logp is None and r['trig']: logp = (r['rep'], log_path(d, rec))
            else:
                lines.append(f"repetition {r['rep']}: no record ({json.dumps(rj(d / 'unit.json')) if (d / 'unit.json').exists() else 'unit missing'})")
        if logp is None:
            r1 = runs / a / 'rep1' / h / sweep
            for line in (r1 / 'results.jsonl').read_text().splitlines() if (r1 / 'results.jsonl').exists() else []:
                rec = json.loads(line)
                if key_of(h, rec) == tuple(it['key']): logp = (1, log_path(r1, rec))
        return lines, logp
    rx, lx = recs_and_log(X); ry, ly = recs_and_log(Y)
    sched = (runs / 'holdouts' / f'{h}.json').read_text()
    def logtext(lp, lab):
        if lp is None: return f'(no event log for {lab}: the cell is not in its records)\n'
        rep, p = lp
        txt = safe_read(p)
        return f'--- event log {lab}, repetition {rep} ---\n' + (txt if txt is not None else '(log file missing)\n')
    trace = f'--- schedule ---\n{sched}\n' + logtext(lx, 'X') + logtext(ly, 'Y')
    ids = set()
    for a in (X, Y):
        for line in (rx if a == X else ry):
            ids |= set(ID_RE.findall(line.split(': ', 1)[1] if ': ' in line else line))
    sf = json.loads(sched)
    for sw in sf.get('sweeps', []):
        if sw.get('id') == sweep and sw.get('sf'): ids |= set(ID_RE.findall(json.dumps(sw['sf'])))
    secs = inputs_sections()
    found = [i for i in sorted(ids) if i in secs]; notfound = [i for i in sorted(ids) if i not in secs]
    clauses = ''.join(secs[i] + '\n' for i in found)
    psecs, unloc = cited_paper([secs[i] for i in found])
    paper = ''.join(f'--- paper section: {n} ---\n{t}' for n, t in psecs)
    hdr_c = 'CLAUSES' + (f' (not found in the inputs: {", ".join(notfound)})' if notfound else '')
    hdr_p = 'PAPER SECTIONS' + (f' (quotations not located in the paper: {len(unloc)})' if unloc else '')
    readme = subprocess.run(['tar', '-xOf', str(HARNESS_TAR), 'README.md'], capture_output=True, check=True).stdout.decode()
    mats = [('RECORDS X', '\n'.join(rx) + '\n'), ('RECORDS Y', '\n'.join(ry) + '\n'), ('TRACE', trace),
            (hdr_c, clauses), (hdr_p, paper), ('HARNESS README', readme)]
    return mats, {'X': X, 'Y': Y, 'clauses': found, 'clauses_not_found': notfound, 'unlocated_quotes': unloc,
                  'paper_sections': [n for n, _ in psecs]}


def assemble(p, mats): return p + ''.join(f'\n\n===== {n} =====\n{t}' for n, t in mats)


def cmd_judge_packets(out):
    out = pathlib.Path(out); d = rj(out / 'items.json'); rep = rj(out / 'report.json')
    pk = out / 'packets'; pk.mkdir(exist_ok=False); p = prompt(3); meta = {}
    for it in d['items']:
        mats, m = item_materials(it, rep['runs'], d['pair'])
        text = assemble(p, mats); (pk / f"{it['id']}.txt").write_text(text)
        meta[it['id']] = {**m, 'chars': len(text), 'sha256': sha(text)}
    order = [it['id'] for it in d['items']]; random.Random('smr-batch-4457').shuffle(order)
    wj(out / 'packets.json', {'prompt_sha256': sha(p), 'order': order, 'packets': meta})
    chars = sum(v['chars'] for v in meta.values())
    print(f'{len(meta)} packets, {chars} characters (about {chars // 4} tokens per judge)')


# ---------------------------------------------------------------- calls (B10)
def call(model, text, path, valid=lambda p: isinstance(p, dict)):
    """One call; a transport failure, or a reply that is not JSON matching the schema (`valid`), is retried at most
    twice (B10); every attempt is kept under path.<n>.json."""
    for attempt in (1, 2, 3):
        req = {'model': model, 'messages': [{'role': 'user', 'content': text}], 'temperature': 0,
               'response_format': {'type': 'json_object'}, 'usage': {'include': True}}
        rec = {'attempt': attempt, 'model': model, 'request_sha256': sha(text), 'time': time.time()}
        try:
            r = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(req).encode(),
                headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
            resp = json.load(urllib.request.urlopen(r, timeout=1800)); rec['response'] = resp
            txt = resp['choices'][0]['message']['content'] or ''
            m = re.search(r'\{.*\}', txt, re.S); parsed = json.loads(m.group(0))
            if valid(parsed):
                rec['parsed'] = parsed; wj(f'{path}.{attempt}.json', rec); return rec
            rec['error'] = 'reply does not match the schema'; rec['unvalidated'] = parsed; wj(f'{path}.{attempt}.json', rec)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors='replace'); rec['error'] = f'HTTP {e.code}: {body[:2000]}'
            wj(f'{path}.{attempt}.json', rec)
            if 'context' in body.lower() and ('length' in body.lower() or 'too long' in body.lower()):
                rec['unjudgeable'] = True; return rec       # §8: does not fit in one call: unjudgeable, not retried
        except Exception as e:
            rec['error'] = repr(e)[:2000]; wj(f'{path}.{attempt}.json', rec)
    return rec


def valid_judgement(p):
    try:
        return isinstance(p['classes'], list) and all(c['class'] in list('abcefgxd') for c in p['classes']) \
            and isinstance(p.get('summary'), str)
    except Exception:
        return False


def cmd_judge(out, j):
    out = pathlib.Path(out); meta = rj(out / 'packets.json'); jd = out / f'judge-{j}'; jd.mkdir(exist_ok=True)
    for iid in meta['order']:
        if list(jd.glob(f'{iid}.*.json')): continue          # resumable; never overwrites an attempt
        text = (out / 'packets' / f'{iid}.txt').read_text()
        assert sha(text) == meta['packets'][iid]['sha256']
        rec = call(JUDGES[j], text, jd / iid, valid_judgement)
        print(iid, 'ok' if valid_judgement(rec.get('parsed', {})) else 'INVALID', rec.get('response', {}).get('usage', {}).get('cost'))


def final(jd, iid):
    """The last attempt with a valid judgement, else None."""
    good = None
    for p in sorted(jd.glob(f'{iid}.*.json')):
        r = rj(p)
        if valid_judgement(r.get('parsed', {})): good = r['parsed']
    return good


# ---------------------------------------------------------------- design gate (B11)
def cmd_gate(out):
    out = pathlib.Path(out); d = rj(out / 'items.json'); meta = rj(out / 'packets.json')
    cands, invalid, missing = [], set(), []
    for it in d['items']:
        ja, jb = final(out / 'judge-A', it['id']), final(out / 'judge-B', it['id'])
        if ja is None or jb is None: missing.append(it['id']); continue
        ca, cb = {c['class'] for c in ja['classes']}, {c['class'] for c in jb['classes']}
        if {'c', 'e'} & (ca | cb):
            invalid |= {c for c in meta['packets'][it['id']]['clauses'] if c.startswith('SC')}
        stable = all(len({r['kind'] for r in reps}) == 1 for reps in it['per'].values()
                     if any(r['kind'] != 'PASS' for r in reps))
        if ({'b', 'g'} & ca) and ({'b', 'g'} & cb) and not (NONPASS_BAD & (ca | cb)) and stable:
            cands.append({'id': it['id'], 'key': it['key'], 'A': ja, 'B': jb,
                          'paper_sections': meta['packets'][it['id']]['paper_sections'],
                          'clauses': meta['packets'][it['id']]['clauses']})
    wj(out / 'candidates.json', {'candidates': cands, 'invalid_clauses_for_q2': sorted(invalid),
                                 'items_without_two_valid_judgements': missing})
    print(f'candidates {len(cands)}; clauses invalid for Q2 {sorted(invalid)}; unjudged {len(missing)}')


# ---------------------------------------------------------------- clustering (B12, B13)
def cmd_cluster_packets(out):
    out = pathlib.Path(out); c = rj(out / 'candidates.json')['candidates']; p = prompt(4)
    blocks = []
    for x in sorted(c, key=lambda x: x['id']):
        blocks.append(json.dumps({'candidate': x['id'], 'cell': x['key'],
            'judge_A': {'classes': [k['class'] for k in x['A']['classes']], 'summary': x['A']['summary']},
            'judge_B': {'classes': [k['class'] for k in x['B']['classes']], 'summary': x['B']['summary']},
            'paper_sections': x['paper_sections']}, indent=1, ensure_ascii=False))
    text = assemble(p, [('CANDIDATES', '\n'.join(blocks) + '\n')])
    (out / 'cluster-packet.txt').write_text(text); print('cluster packet', len(text), 'chars', sha(text))


def cmd_cluster(out, j):
    out = pathlib.Path(out); text = (out / 'cluster-packet.txt').read_text()
    rec = call(JUDGES[j], text, out / f'cluster-{j}',
               lambda p: isinstance(p.get('mechanisms'), list) and all({'id', 'statement', 'candidates'} <= set(m) for m in p['mechanisms']))
    print(j, 'parsed' if 'parsed' in rec else rec.get('error'))


def last_parsed(prefix):
    good = None
    for p in sorted(prefix.parent.glob(prefix.name + '.*.json')):
        r = rj(p)
        if 'parsed' in r: good = r['parsed']
    return good


def cmd_mechanisms(out):
    out = pathlib.Path(out); ids = sorted(x['id'] for x in rj(out / 'candidates.json')['candidates'])
    A, B = last_parsed(out / 'cluster-A'), last_parsed(out / 'cluster-B')
    parent = {i: i for i in ids}
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for cl in (A, B):
        for m in cl['mechanisms']:
            cs = [x for x in m['candidates'] if x in parent]
            for x in cs[1:]: parent[find(x)] = find(cs[0])
    comps = {}
    for i in ids: comps.setdefault(find(i), []).append(i)
    out_c = []
    def amech_key(m): return int(re.sub(r'\D', '', m['id']) or 0)
    for k, members in enumerate(sorted(comps.values(), key=lambda v: min(v)), 1):
        am = sorted([m for m in A['mechanisms'] if set(m['candidates']) & set(members)], key=amech_key)
        bm = [m for m in B['mechanisms'] if set(m['candidates']) & set(members)]
        out_c.append({'id': f'C{k}', 'candidates': members, 'statement': ' '.join(m['statement'] for m in am),
                      'paper_sections': sorted({s for m in am + bm for s in m.get('paper_sections', [])}),
                      'judge_A_mechanisms': [m['id'] for m in am], 'judge_B_mechanisms': [m['id'] for m in bm]})
    wj(out / 'mechanisms.json', {'components': out_c}); print(len(out_c), 'mechanisms (coarser clustering)')


# ---------------------------------------------------------------- mapping (B14, B15)
def author_visible():
    """B14: non-code files of the four setup commits, deduplicated by content; each named by its path and the
    author checkouts that held it (the two briefs share a path)."""
    docs = {}
    for repo, commit in SETUP.items():
        g = AUTHORS / repo
        names = subprocess.run(['git', '-C', str(g), 'ls-tree', '-r', '--name-only', commit], capture_output=True,
                               text=True, check=True).stdout.split()
        for n in sorted(names):
            if not (n.endswith(('.md', '.txt')) or re.match(r'^schedules/[^/]+\.json$', n)): continue
            body = subprocess.run(['git', '-C', str(g), 'show', f'{commit}:{n}'], capture_output=True, check=True).stdout
            d = docs.setdefault(sha(body), {'paths': [], 'holders': [], 'body': body.decode(errors='replace')})
            if n not in d['paths']: d['paths'].append(n)
            d['holders'].append(repo.replace('export-', '').replace('-r1', ''))
    return [(f"{', '.join(d['paths'])} (given to: {', '.join(d['holders'])})", d['body']) for d in docs.values()]


def cmd_mapping_packet(out):
    out = pathlib.Path(out); comps = rj(out / 'mechanisms.json')['components']
    mech = '\n'.join(json.dumps({'mechanism': c['id'], 'statement': c['statement'],
                                 'paper_sections': c['paper_sections']}, ensure_ascii=False) for c in comps) + '\n'
    docs = ''.join(f'--- author-visible document: {n} ---\n{t}\n' for n, t in author_visible())
    text = assemble(prompt(5), [('MECHANISMS', mech), ('SEALED LIST', (S / 'steward-foresight.md').read_text()),
                                ('AUTHOR-VISIBLE DOCUMENTS', docs)])
    (out / 'mapping-packet.txt').write_text(text); print('mapping packet', len(text), 'chars', sha(text))


def cmd_map(out):
    out = pathlib.Path(out)
    rec = call(MAPPER, (out / 'mapping-packet.txt').read_text(), out / 'mapping-kimi',
               lambda p: isinstance(p.get('labels'), list) and all({'mechanism', 'label'} <= set(x) for x in p['labels']))
    print('parsed' if 'parsed' in rec else rec.get('error'))


RANK = {'out_of_scope': 0, 'prompted': 1, 's': 2, 'paper_explicit': 3, 'unforeseen': 4}
def rank(l): return RANK['s'] if re.match(r'^S\d$', l) else RANK[l]


def resolve(a, b):
    """B15: precedence; between two S-ids both kept; unforeseen only if both say so."""
    la, lb = a['label'], b['label']
    sa = set(a.get('s_ids') or []) | ({la} if re.match(r'^S\d$', la) else set())
    sb = set(b.get('s_ids') or []) | ({lb} if re.match(r'^S\d$', lb) else set())
    top = min(rank(la), rank(lb))
    if top == RANK['s']: return {'label': 'S', 's_ids': sorted((sa if rank(la) == top else set()) | (sb if rank(lb) == top else set()))}
    lab = la if rank(la) == top else lb
    return {'label': lab, 's_ids': [], 'kl_k3': bool(a.get('kl_k3') or b.get('kl_k3')) if lab == 'prompted' else False}


# ---------------------------------------------------------------- stage 1 (B16)
def foresight_shapes():
    """B16: each in-scope shape's paragraph, its words verbatim. The id and markup ('- **Sn, ' and the closing '**')
    are provenance, which §9 excludes ('no provenance'; 'mixed and unlabelled'), so they are dropped; wrapped lines
    are joined with one space, as mechanism statements are single paragraphs."""
    lines = (S / 'steward-foresight.md').read_text().splitlines()
    out = {}
    for i, l in enumerate(lines):
        m = re.match(r'^- \*\*(S\d), (.*)$', l)
        if not m: continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not lines[j].startswith('- **S'): j += 1
        first = m.group(2).replace('**', '', 1)
        out[m.group(1)] = ' '.join([first] + [x.strip() for x in lines[i + 1:j]])
    return out


def secnums(*texts):
    """B16: every item's paper sections in one form: bare section numbers, sorted, comma-separated."""
    nums = {n for t in texts for n in re.findall(r'(?<![\d.])[1-9](?:\.\d){0,2}(?![\d.])', t)}
    return ', '.join(sorted(nums, key=lambda s: tuple(int(x) for x in s.split('.'))))


def cmd_stage1(out, steward_labels):
    out = pathlib.Path(out); comps = {c['id']: c for c in rj(out / 'mechanisms.json')['components']}
    kimi = {x['mechanism']: x for x in last_parsed(out / 'mapping-kimi')['labels']}
    stew = {x['mechanism']: x for x in rj(steward_labels)['labels']}
    resolved = {cid: resolve(kimi[cid], stew[cid]) for cid in comps}
    wj(out / 'mapping-resolved.json', resolved)
    items = []
    for cid, r in resolved.items():
        keep = r['label'] in ('unforeseen', 'paper_explicit', 'prompted') or \
               (r['label'] == 'S' and set(r['s_ids']) & set(IN_SCOPE_S))
        if keep: items.append(('mechanism', cid, comps[cid]['statement'], secnums(*comps[cid]['paper_sections'])))
    shapes = foresight_shapes()
    for s in IN_SCOPE_S:
        items.append(('foresight', s, shapes[s], secnums(*re.findall(r'§\s?(\d+(?:\.\d+)*)', shapes[s]))))
    ctl = rj(S / 'prereg/controls/controls.json')['controls']
    segs = paper_sections()
    for k in ('A', 'B'):
        sec = next((n for n, t in segs if norm(ctl[k]['quote']) in norm(t)), 'not located')
        items.append(('control', k, ctl[k]['statement'], secnums(sec.split(' ')[0]) if sec[0].isdigit() else ''))
    random.Random('smr-stage1-8131').shuffle(items)
    sec6 = section_text(6)
    lead = re.search(r'Preceded by: "(.+?)"', sec6, re.S).group(1).replace('\n', ' ')
    form = re.search(r'```\n(.+?)```', sec6, re.S).group(1)
    body = [lead, '']
    for n, (_, _, st, ps) in enumerate(items, 1):
        body.append(form.replace('<n>', str(n)).replace(
            '<statement, verbatim from the frozen mechanism record, or the foresight shape\'s paragraph verbatim, or the control verbatim>', st)
            .replace('<sections>', ps))
    (out / 'stage1.txt').write_text('\n'.join(body))
    wj(out / 'stage1-key.json', [{'n': n, 'kind': k, 'id': i} for n, (k, i, _, _) in enumerate(items, 1)])
    print(len(items), 'stage-1 items')


def cmd_headings():
    for n, t in paper_sections(): print(f'{n}  ({len(t)} chars)')


if __name__ == '__main__':
    a = sys.argv[1:]
    {'headings': lambda: cmd_headings(), 'items': lambda: cmd_items(*a[1:4]),
     'judge-packets': lambda: cmd_judge_packets(a[1]), 'judge': lambda: cmd_judge(a[1], a[2]),
     'gate': lambda: cmd_gate(a[1]), 'cluster-packets': lambda: cmd_cluster_packets(a[1]),
     'cluster': lambda: cmd_cluster(a[1], a[2]), 'mechanisms': lambda: cmd_mechanisms(a[1]),
     'mapping-packet': lambda: cmd_mapping_packet(a[1]), 'map': lambda: cmd_map(a[1]),
     'stage1': lambda: cmd_stage1(a[1], a[2])}[a[0]]()

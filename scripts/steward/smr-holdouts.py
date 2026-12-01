#!/usr/bin/env python3
"""SMR line: generate, validate, repair once, and freeze the hold-out schedules (PREREG draft 3 §5; PROMPTS.md §1-2).
usage: smr-holdouts.py <out-dir>   (OPENROUTER_API_KEY in the environment)
derives: PREREG.md §5 (24 schedules; mechanical validation; one repair call; then frozen; custody self-attested).
The steward must not read the schedules before both first versions are in, so this script prints only counts, validity
and hashes by index, never contents or validator messages. Validation runs the frozen harness's own validator INSIDE the author
sandbox (the harness is author code; host execution of author code is the X3 residue, log 2026-11-28), on a scratch
extract of the frozen harness tar, with the schedules copied into it."""
import json, os, sys, re, hashlib, subprocess, shutil, tarfile, urllib.request, pathlib
S = pathlib.Path('/home/tony/projects/tupay-private/smr'); MAIN = pathlib.Path('/home/tony/projects/tupay')
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=False)
H = S / 'harness/tree-rev2'
prompts = (S / 'prereg/PROMPTS.md').read_text()
def quoted(sec):
    body = prompts.split(f'## {sec}.')[1].split('\n## ')[0]
    return '\n'.join(l[2:] for l in body.splitlines() if l.startswith('> '))
def call(packet, tag):
    req = {'model': 'deepseek/deepseek-v4-pro-0813', 'messages': [{'role': 'user', 'content': packet}], 'temperature': 0,
           'max_tokens': 400000, 'reasoning': {'max_tokens': 100000}}   # attempt 1 spent its default 131,072 on reasoning, no content
    r = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(req).encode(),
        headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
    resp = json.load(urllib.request.urlopen(r, timeout=3600))
    (out / f'{tag}-response.json').write_text(json.dumps(resp, indent=1))
    (out / f'{tag}-packet.sha256').write_text(hashlib.sha256(packet.encode()).hexdigest() + '\n')
    print(tag, 'finish', resp['choices'][0].get('finish_reason'), 'cost', resp.get('usage', {}).get('cost'))
    return resp['choices'][0]['message']['content'] or ''
def parse(txt):
    files = {}
    for m in re.finditer(r'FILE:\s*([A-Za-z0-9._-]+\.json)\s*```(?:json)?\s*(.*?)```', txt, re.S):
        files[m.group(1)] = m.group(2).strip() + '\n'
    return files
def validate(files):
    """Run the harness validator on each file inside the sandbox; return {name: (ok, message)}."""
    scratch = pathlib.Path('/home/tony/projects/tupay-smr-holdout-validate'); shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(); tarfile.open(S / 'harness/rev2-73d9c8b.tar').extractall(scratch)
    (scratch / 'hv').mkdir()
    for n, t in files.items(): (scratch / 'hv' / n).write_text(t)
    script = 'for f in hv/*.json; do python3 -m harness validate --schedule "$f" > "$f.out" 2>&1; echo $? > "$f.rc"; done\n'
    subprocess.run(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', 'env', 'PROBE=1',
                    str(MAIN / 'scripts/steward/author-sandbox.sh'), str(scratch), 'grok', '-s'],
                   input=script.encode(), cwd=MAIN, check=False, capture_output=True, timeout=1800)
    res = {}
    for n in files:
        rc = (scratch / 'hv' / (n + '.rc')).read_text().strip() if (scratch / 'hv' / (n + '.rc')).exists() else 'missing'
        res[n] = (rc == '0', (scratch / 'hv' / (n + '.out')).read_text() if (scratch / 'hv' / (n + '.out')).exists() else 'no output')
    shutil.rmtree(scratch, ignore_errors=True)
    return res
materials = [('THE PAPER', S / 'paper.txt'), ('INPUTS V3', S / 'inputs-v3.md'), ('KNOWN LIMITS OF THE INPUTS', S / 'KNOWN-LIMITS-v3.md'),
             ('PROTOCOL.md', H / 'PROTOCOL.md'), ('HARNESS README', H / 'README.md')]
materials += [(f'EXAMPLE SCHEDULE {p.name}', p) for p in sorted((H / 'schedules').glob('*.json'))]
packet = quoted(1) + ''.join(f'\n\n===== {t} =====\n' + p.read_text() for t, p in materials)
files = parse(call(packet, 'generate'))
print('parsed', len(files), 'schedules')
v = validate(files)
bad = {n: v[n][1] for n in files if not v[n][0]}
print('valid', len(files) - len(bad), 'invalid', len(bad))
if bad:
    rp = quoted(2) + ''.join(f'\n\n===== REJECTED {n} =====\n{files[n]}\n===== VALIDATOR MESSAGE FOR {n} =====\n{bad[n]}' for n in sorted(bad))
    fixed = parse(call(rp, 'repair'))
    for n in bad:
        if n in fixed: files[n] = fixed[n]
    v2 = validate({n: files[n] for n in bad})
    for n in bad: v[n] = v2[n]
final = out / 'schedules'; final.mkdir()
rows = []
for n in sorted(files):
    (final / n).write_text(files[n])
    rows.append({'name': n, 'valid': v[n][0], 'sha256': hashlib.sha256(files[n].encode()).hexdigest()})
(out / 'validation.json').write_text(json.dumps({n: {'valid': v[n][0], 'message': v[n][1]} for n in files}, indent=1))
(out / 'MANIFEST.json').write_text(json.dumps(rows, indent=1))
print('frozen:', len(rows), 'schedules;', sum(r['valid'] for r in rows), 'valid')
for i, r in enumerate(rows, 1): print(i, 'valid' if r['valid'] else 'INVALID', r['sha256'])   # by index: names can carry intent

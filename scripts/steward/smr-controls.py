#!/usr/bin/env python3
"""SMR line: the two known-answer controls for the author's stage-1 list (PREREG §9; PROMPTS.md §7).
usage: smr-controls.py <out-dir>   (OPENROUTER_API_KEY in the environment)
derives: PREREG.md draft 3 §9 (review 2, R14: known-answer controls). Kimi writes them from the paper alone; this script
checks only that each quote is verbatim in the paper (whitespace-normalised), retries once if not, and then freezes."""
import json, os, sys, re, hashlib, urllib.request, pathlib
S = pathlib.Path('/home/tony/projects/tupay-private/smr'); out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
prompts = (S / 'prereg/PROMPTS.md').read_text()
task = '\n'.join(l[2:] for l in prompts.split('## 7.')[1].split('\nThe steward')[0].splitlines() if l.startswith('> '))
paper = (S / 'paper.txt').read_text()
norm = lambda t: re.sub(r'\s+', ' ', t).strip()
P = norm(paper)
packet = task + '\n\n===== THE PAPER =====\n' + paper
for attempt in (1, 2):
    req = {'model': 'moonshotai/kimi-k3.1-pro', 'messages': [{'role': 'user', 'content': packet}], 'temperature': 0}
    r = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(req).encode(),
        headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
    resp = json.load(urllib.request.urlopen(r, timeout=1800))
    (out / f'response-{attempt}.json').write_text(json.dumps(resp, indent=1))
    txt = resp['choices'][0]['message']['content'] or ''
    m = re.search(r'\{.*\}', txt, re.S)
    try:
        c = json.loads(m.group(0)); ok = all(norm(c[k]['quote']) in P for k in ('A', 'B'))
    except Exception as e:
        c, ok = None, False
    print('attempt', attempt, 'quotes verbatim:', ok, '; cost', resp.get('usage', {}).get('cost'))
    if ok: break
(out / 'controls.json').write_text(json.dumps({'controls': c, 'verbatim': ok, 'attempts': attempt,
    'packet_sha256': hashlib.sha256(packet.encode()).hexdigest()}, indent=1))

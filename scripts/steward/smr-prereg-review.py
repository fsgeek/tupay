#!/usr/bin/env python3
"""SMR line: an adversarial outside review of the draft pre-registration, by a family whose only SMR role is checking.
usage: smr-prereg-review.py <model-id> <out-dir>   (OPENROUTER_API_KEY in the environment; DRY=1 builds the packet only)
derives: docs/steward-practice.md "Read the inputs as an outsider would" (a second instance reviews the draft
pre-registration adversarially) and "Before publication, a non-steward family reviews the scoring". The reviewer gets the
draft, the contract and failure model (v3 sections A and B), the known limits, and the frozen harness's known limits. It
does not get the foresight (the draft names its shapes by id only), the drafts or the dispositions."""
import json, os, sys, hashlib, urllib.request, pathlib
S = pathlib.Path('/home/tony/projects/tupay-private/smr')
model, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
v3 = (S / 'inputs-v3.md').read_text()
ab = v3[v3.index('## A. SERVICE CONTRACT'):v3.index('## C. ENVIRONMENT')]
readme = (S / 'harness/tree-rev2/README.md').read_text()
kl = readme[readme.index('## Known limits of the frozen harness'):]
kl = kl[:kl.index('\n## ', 5)] if '\n## ' in kl[5:] else kl
task = """You are reviewing, adversarially, a draft pre-registration for an experiment. A formal model and an implementation of a storage design are built from a research paper by two different AI model families, run against one suite of crash-point schedules, and compared with each other and, if the paper's author agrees, with her unreleased code. The steward who wrote the draft sealed, before the experiment began, a private list of suspected failure shapes (ids S1 to S7; you are not given its contents). The draft uses that list to separate "foreseen" from "unforeseen" findings.
Your task is to find every way this registration could let the experiment produce a result that looks like evidence that the workflow works when it is not. Look for scoring rules that could be bent after outcomes are seen, gaps where the steward's own judgement decides an outcome, predictions that cannot be falsified, missing outcomes, leakage of the steward's hypotheses to authors or judges, and confounds. Also report anything that would make a fair result impossible.
For each finding give: an id (R1, R2, ...), the section of the draft, a quote, what is wrong, a concrete fix, and a severity: BLOCKING (the result could be theater, or the registration is unfalsifiable on a main question), SIGNIFICANT, or MINOR. End with a count by severity."""
parts = [task, '\n\n===== THE DRAFT PRE-REGISTRATION =====\n', (S / 'PREREG.md').read_text(),
         '\n\n===== CONTRACT AND FAILURE MODEL (inputs v3, sections A and B) =====\n', ab,
         '\n\n===== KNOWN LIMITS OF THE INPUTS =====\n', (S / 'KNOWN-LIMITS-v3.md').read_text(),
         '\n\n===== KNOWN LIMITS OF THE FROZEN HARNESS =====\n', kl]
if os.environ.get('PRIOR'):   # a later draft: the earlier review, so the reviewer can check each disposition
    parts += ['\n\n===== THE REVIEW OF THE PREVIOUS DRAFT (check each disposition in the draft\'s last section) =====\n',
              pathlib.Path(os.environ['PRIOR']).read_text()]
packet = ''.join(parts); (out / 'packet.md').write_text(packet)
h = hashlib.sha256(packet.encode()).hexdigest()[:16]
if os.environ.get('DRY'): print(len(packet), 'chars; packet sha256', h, '(dry run)'); sys.exit()
req = {'model': model, 'messages': [{'role': 'user', 'content': packet}], 'temperature': 0}
r = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(req).encode(),
    headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
resp = json.load(urllib.request.urlopen(r, timeout=3600))
(out / 'response.json').write_text(json.dumps(resp, indent=1))
(out / 'review.md').write_text(resp['choices'][0]['message']['content'] or '')
print(len(packet), 'chars; packet sha256', h, '; model', resp.get('model'), '; finish', resp['choices'][0].get('finish_reason'), '; usage', resp.get('usage'))

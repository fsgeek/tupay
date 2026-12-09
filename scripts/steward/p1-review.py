#!/usr/bin/env python3
"""Outside-family adversarial review of P1's pre-registration draft and its two new inputs, before freezing.
usage: [DRAFT=<path>] [CONTROL=<path>] p1-review.py <model-id> <out-dir>   (OPENROUTER_API_KEY in the environment; sent only in this one request)
derives: steward practice "Read the inputs as an outsider would"; log 2026-12-08 "P1 ... draft 1".
Packet: the draft, the encoding, the recipe, the control-format core, and the sources the draft makes claims about.
The task names kinds of defect, never a suspected one. The reviewer has no tools."""
import json, os, sys, hashlib, urllib.request, pathlib
T = pathlib.Path('/home/tony/projects/tupay')
model, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
files = [('the pre-registration draft under review', T / os.environ.get('DRAFT', 'experiments/P1-prereg-draft-1.md')),
         ('new input: the event encoding (authors receive it)', T / 'plugfest/encoding-v1.md'),
         ('new input: the recipe (every author receives it)', T / 'plugfest/recipe-v1.md'),
         ('input: the control format (authors receive it)', T / os.environ.get('CONTROL', 'plugfest/schedule-format-core.md')),
         ('input: the contract (authors receive it)', T / 'contract/v1.md'),
         ('input: the failure model (authors receive it)', T / 'failure-model/v1.md'),
         ('input: AGENTS.md (authors receive it)', T / 'AGENTS.md'),
         ('source, NOT given to authors: the earlier shared observation schema', T / 'observe/schema.md'),
         ('source, NOT given to authors: the earlier shared test list', T / 'tests/pairs-v1.md'),
         ('source, NOT given to authors: the X1 result the known answer cites', T / 'experiments/X1-result.md')]
task = """You are reviewing, adversarially, a draft pre-registration for an experiment, and two new input files it introduces, before anything runs. The experiment: five independently built "instances" (each a formal model plus trace checker by one AI model family, and an implementation by another) are built from the same inputs and then cross-tested; the question is whether they surface a known defect that the draft states in its section 2.

Find defects. Kinds of defect to look for, not suspicions:
- the known answer misstated against the sources, or not actually present in what authors receive;
- anything authors receive (encoding, recipe, control-format core, AGENTS.md) that hints at the known answer, or that removes it (so it can no longer be found), or that bridges it;
- a scoring rule that cannot discriminate success from failure, can be satisfied vacuously, or leaves a choice to be made after outcomes are seen; a path by which the steward's knowledge of the answer reaches a judge who reads instance material;
- a confound: family, harness, pairing, language, build failure, or the shared control format;
- a prediction that is not falsifiable or not scored by the stated rule;
- a step that cannot be carried out as written (for example, a checker that cannot exist under the encoding, or a cross-run that cannot work);
- inconsistency between the draft, the encoding and the recipe;
- anything in the encoding or control-format core that contradicts the contract.

Report a numbered list of findings, each with: severity (blocking / significant / minor), where (section or file), what is wrong, and why (quote the text). If an area is sound, say so in one line. Do not rewrite the files; a one-line suggested fix per finding is enough."""
parts = [task] + [f'\n\n===== {t} ({p.relative_to(T)}) =====\n' + p.read_text() for t, p in files]
packet = ''.join(parts); (out / 'packet.md').write_text(packet)
h = hashlib.sha256(packet.encode()).hexdigest()[:16]
if os.environ.get('DRY'): print(len(packet), 'chars; packet sha256', h, '(dry run)'); sys.exit()
req = {'model': model, 'messages': [{'role': 'user', 'content': packet}], 'temperature': 0}
r = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(req).encode(),
    headers={'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
resp = json.load(urllib.request.urlopen(r, timeout=3600))
(out / 'response.json').write_text(json.dumps(resp, indent=1))
(out / 'review.md').write_text(resp['choices'][0]['message']['content'] or '')
print(len(packet), 'chars; packet sha256', h, '; model', resp.get('model'), '; usage', resp.get('usage'))

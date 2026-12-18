#!/usr/bin/env python3
"""Outside-family adversarial review of P1's scoring before publication. usage: result-review.py <judge dir> <packet.md>
Writes the packet only; `plugfest/tools/packets.py ask` sends it. derives: steward practice "Before publication, a
non-steward family reviews the scoring adversarially against the registration and the evidence"."""
import json, sys
from pathlib import Path
T = Path(__file__).resolve().parents[2]; J = Path(sys.argv[1])
a, b, c, k = (json.load(open(J / f"{n}.json")) for n in ("a", "b", "c", "key")); mark = {x["id"]: x["mark"] for x in b}
log = (T / "docs/seed-log.md").read_text(); log = log[log.index("## 2026-12-18: the plugfest engine written"):]
task = """Review, adversarially, the scoring of a pre-registered experiment before it is published. You are given the registration, the draft result, the two judges' outputs, the text of every cited reading, the registered score, and the steward's log of the day. Find what is wrong. Kinds of defect to look for, not suspicions:
- a score or number in the draft that the registration or the evidence does not support;
- a mark by a judge that the registered MATCH or SUPPORTS rule does not support, and whether any prediction's outcome depends on it;
- a step after outcomes were visible that could have changed the score;
- a claim in the draft stronger than its evidence, or a limitation that is missing or understated;
- a departure from the registration that the draft does not declare.
Report a numbered list: severity (blocking / significant / minor), where, what is wrong, and why, quoting the text. Say in one line each which areas are sound. Do not rewrite the draft."""
cites = "\n\n".join(f"--- {r} (builder {v['party']}) ---\n{v['text']}" for r, v in sorted(k["R"].items(), key=lambda x: int(x[0][1:])) if r in {x["cite"] for x in c})
parts = [("REGISTRATION", (T / "experiments/P1-prereg.md").read_text()), ("CONTRACT", (T / "contract/v1.md").read_text()), ("DRAFT RESULT", (T / "experiments/P1-result.md").read_text()),
         ("JUDGE A LIST WITH JUDGE B MARKS", json.dumps([{**x, "judge_b": mark[x["id"]]} for x in a], indent=1)), ("JUDGE B CITATION MARKS", json.dumps(c, indent=1)),
         ("CITED READINGS", cites), ("CITED CLUSTERS", json.dumps({r: k["D"][r] for r in sorted({x["cite"] for x in c if x["cite"][0] == "D"})}, indent=1)),
         ("REGISTERED SCORE", (J / "score.json").read_text()), ("STEWARD LOG, 2026-12-18 ONWARD", log)]
p = task + "".join(f"\n\n===== {n} =====\n{t}" for n, t in parts); Path(sys.argv[2]).write_text(p); print(len(p), "chars")

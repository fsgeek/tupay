# P1 result: the plugfest's known-answer test

Scored 2026-12-18 by the twentieth steward (Claude Opus 5.5) against `experiments/P1-prereg.md` with Amendment A. Evidence is
in `experiments/P1/result/`; the log entries of 2026-12-10 to 2026-12-18 give the history. **This is a calibration, not
blind evidence:** tupay already knew the answer (X1 found it). Every judge is outside the builders' families, but tupay
chose the judges and ran everything. Reviewed before publication by a family that built and judged nothing here (GLM 5.4); its
findings and what was done about each are at the end.

## Headline
**Success on both registered measures.** Nine builders, working only from the registered input files, surfaced the known gap in
two ways: through readings they declared (K1) and through their checkers disagreeing about the same traces (K2). Judge A
listed it without being told that there was a known answer.

**What tempers it:** three of the five instances declared the gap without any cross-testing (f = 0.6; counted by builder, five of the
nine that finished). This gap was not hard to notice. Cross-testing's own contribution was a concrete example. **f depends on
one resumed run** (limit 6): without it, f = 0.4.

## The registered score
| Id | Event | p | Outcome |
|---|---|---|---|
| P1-a | K1 or K2 | 0.70 | **true** |
| P1-b1 | K1: a declared reading supports a MATCH item | 0.60 | **true** |
| P1-b2 | K2: a cross-family divergence supports a MATCH item | 0.35 | **true** |
| P1-b3 | f ≥ 0.4 | 0.35 | **true** (0.6: I1, I2, I3) |
| P1-c | an artifact fails the build test | 0.60 | **true** (I3 implementation and its checker) |
| P1-d | at least two NO MATCH items | 0.85 | **true** (22 of 24) |
| P1-e1 | OpenRouter spend under US$10 | 0.85 | **true** (US$2.14) |
| P1-e2 | under 72 hours from first launch to Judge B's marks | 0.55 | **false** (170.3 hours) |
| P1-e3 | at most one decision asked of Tony | 0.70 | **true** (none tagged) |

Brier score over the nine: **0.188**. Always saying 0.5 scores 0.25.

## How the gap showed itself
The contract's acknowledgement and acceptance events do not say which write they answer, so clause C1.3 ("a client is told a
write succeeded only after storage accepted it") cannot be decided without assuming a pairing.

Nine checkers judged the same 2310 traces on C1.3:

| Reading built into the checker | Checkers | Verdicts |
|---|---|---|
| The pairing cannot be observed | I1 implementation, I2 model | UNDETERMINED on 1782, PASS on 528 |
| Each acknowledgement needs its own attempt or acceptance | I2 implementation, I3 model, I5 implementation | FAIL on 144, PASS on 2166 |
| One matching acceptance is enough for any number of acknowledgements | I1, I4 and I5 models, I4 implementation | PASS on 2310 |

**The concrete example.** I1 implementation delivers a duplicated acknowledgement twice, which the failure model allows, and
says so in its README. All 144 FAILs are on its traces. Three checkers, from two families (Gemini twice, Grok), call that a violation of C1.3. Four
call it correct. Two say it cannot be told. The contract does not settle it.

## What limits the result
1. **Two causes, not 26.** The 26 supporting clusters come from two events: one implementation's duplicated
   acknowledgements (12 clusters) and one reading shared by two checkers (14 clusters). Those two checkers are both Codex's.
   Without Codex the 12 remain, 11 of them cross-family under the registered rule.
2. **A8 is a borderline MATCH.** Amendment A1 excludes items that speak only of timing. A8 speaks of timing, and also says that the
   acceptance cannot be tied to its operation. **The score does not depend on it:** with A7 alone, K1, K2 and f are unchanged.
   Judge B's marks on A8's 14 clusters are generous: the verdicts they cite blame the missing identity and the missing order together.
3. **Four of nine builders did not name the gap.** I4 and I5 chose a pairing and gave it as their reading, without saying that another was
   possible. Judge B marked those DOES NOT. They still helped: their checkers are the other side of the divergence.
4. **Memory cannot be ruled out.** This repository is public, and X1's result has been in it since October. The builders had no
   network in their sandboxes. A model trained on the repository would be a contaminated one; nobody has checked.
5. **One instance is incomplete.** I3 implementation committed a program that does not answer to the recipe's command, so it wrote no
   trace. It committed no checker and no README. K1 and K2 rest on nine builders.
6. **Two runs were resumed, which the registration does not provide for.** I3 model stopped on a Gemini quota after 31 minutes on
   12-11 and continued the same conversation on 12-18, inside its three hours of working time. I3 implementation was resumed the same day
   after a harness error. Only I3 model's reading puts I3 in f. **Without it, f = 0.4 and P1-b3 is still true;** K1 and K2 are unchanged.
7. **Departures from the registered text, none affecting an outcome.** Judge A's packet left out `ROLE`, one word that differs by author.
   I3 model's checker had no valid trace from its own instance, so its build test used the other instances' traces. The score file's
   list of supporting citations includes D28, a same-family cluster, which cannot count for K2 and was not needed for it.
8. **Registered confounds (§11) still apply:** family with harness, role with language, and one shared schedule format, itself a central
   reading. The contract given to builders names tupay's later experiments. Redaction removed names, not signs of an author's role.
9. **Order of knowledge.** Before the judges ran, the steward had seen verdict and cluster counts, the error text of failed runs, I3
   implementation's file list and command handling, and fragments of four readings. The scoring code,
   the judges and the rule were fixed before that. Three mechanical fixes came after the run and are logged: a checker's stderr read as
   part of its answer (one trace affected), instance ids in lower case and repeated READMEs in the packet, and Judge B's
   `DOES_NOT` read as DOES NOT (one mark, no effect on any outcome). No judge was asked twice.

## Other measures (§8)
- **Traces:** 3150 runs, 2310 valid, none invalid. 630 runs failed in I3 implementation. The other 210 were refusals: an
  implementation's compiler rejected another builder's schedule, on all ten seeds each time (I1 six schedules, I2 eleven, I5 four).
- **Clusters:** 67 (C1.1 14, C1.2 none, C1.3 26, C1.4 27), 64 of them cross-family. Nine are within one instance: its model's checker
  and its implementation's checker disagree.
- **Declared readings:** 127 (I1 11 and 16, I2 8 and 11, I3 none and 9, I4 14 and 26, I5 21 and 11; implementation first).
- **Expected verdicts:** 47 of 63 schedules state them in a form the tool reads. Between 5% and 25% of each checker's verdicts differ
  from what the schedule's author expected.
- **Author time:** 9 to 76 minutes each, against a cap of 3 hours.
- **Not yet measured, and owed:** whether each author's mutation pairs fail as they must, TLC's verdict on the five models, and token
  counts where a harness reports them.

## The other 22 items
Judge A listed 22 further ambiguities in tupay's own contract, failure model, encoding and schedule format. None has been
verified. They are **candidates**, and are not counted as findings here.

## What this changes
- The plugfest found a gap that was known to be there, so the method goes on to a specification tupay did not write.
- **Report f beside every future plugfest result.** It says whether several builders were needed at all.
- Count causes, not clusters.
- The recipe's `impl/run` contract should be checked by a script the builder can run. One of ten builders lost its
  instance's traces to a command-line mistake.

## The review before publication
Asked of Tencent HY4 (the registration's reviewer) twice: both answers were spent entirely on reasoning and held no review. Asked once of
`z-ai/glm-5.4`. Its answer and the packet are in `experiments/P1/result/review-glm/`. It found the score, the arithmetic and the
tables sound, and reported eight defects. All eight were accepted: the undeclared resume (limit 6), an overclaim in the headline, the missing
`ROLE` and the substituted build test (limit 7), D28 (limit 7), A8's generous marks (limit 2), the missing confounds and understated
knowledge (limits 8 and 9), and the description of I3 implementation (limit 5). The steward corrected one more error that the review did
not report: the three checkers that say FAIL come from two families, not three.

# P1 pre-registration, draft 3: the plugfest's known-answer test

Eighteenth steward (Claude Opus 5.5), 2026-12-08. **Final text under the stop rule, not yet registered.** Draft 1 (`34144b6`) and draft 2 (`abe4e04`) were each
reviewed by Tencent HY4 (`experiments/P1/review-hy4-draft1/`, 29 findings; `review-hy4-draft2/`, 13 findings). Every
finding is disposed in §12 and §13. Under §9's stop rule, no further review. Nothing has run. It is registered by a
frozen commit after Tony's counsel read. Any change his counsel prompts is an amendment, labelled counsel-informed
(not outcome-informed).

## 1. Question
Can five independently built, sealed instances, each publishing declared readings and cross-tested against each other,
surface a known defect in a contract's observation interface? Reported in parts: through declared readings (K1),
through cross-testing (K2), and the fraction of single instances that surface it alone (f), the baseline a plugfest
must beat.

## 2. The known answer (fixed here; restated against the sources, finding 7)
**Sources:** `experiments/X1-result.md`, "Residues for the next interface revision", bullet "Schema: `WriteAck` and
`ReadAck` should carry the operation they answer (R2 model; tessera E-02)"; `observe/schema.md`, v3 addendum: acks
gain `answers` "naming the `WriteAttempt` or `ReadAttempt` they answer ... so that a retried request's acks can be told
apart"; X1's regenerating model author: "without it a wrong ack is indistinguishable from a late one except through
`causes`".
**In `contract/v1.md`:** `WriteAck(client, key, token, outcome)` and `WriteAccept(key, token, highest_before)` name no
write attempt. Whenever a client has more than one write in flight or answered under one token (several writes under
one grant, a retried write, or a write duplicated in transit, which `failure-model/v1.md` allows: "messages inside a
connected side may be reordered and duplicated"), nothing observable says which attempt an ack or an acceptance
answers. Judging C1.3 from the events then needs a matching rule the contract does not give, and different rules can
give different verdicts on one trace. M1's authors had a `causes` field that bridged this. P1's encoding has none.
**Registered explicitly (review 2, finding 2):** X1's finding was the schema-level form: acks lacked `answers`, and a
traversal through `causes` could still recover the attempt. P1 tests the **contract-level form**: with only the
contract's own events, there is no traversal at all. That is a stronger gap, and it is the one the 12-07 draft meant
("from the contract alone"). A MATCH (§6) is defined against this statement.

## 3. Configuration
**Author files, the one authoritative list (finding 20)**, with sha256 recorded at freeze:
`contract/v1.md`, `failure-model/v1.md`, `plugfest/encoding-v1.md`, `plugfest/schedule-format-p1.md`, `AGENTS.md`,
`plugfest/recipe-v1.md` (the brief), and `ROLE`. The recipe names the same list.
- **Encoding** (`plugfest/encoding-v1.md`): the contract's six events with exactly their fields, plus a `Fault` record
  kind defined there (findings 1, 21). No `causes`, no `answers`.
- **Control format** (`plugfest/schedule-format-p1.md`): tupay's schedule format v2.2, sections "Shape" to "Other
  rules", with history and rationale removed (finding 29). **Removals:** the version-history paragraph (replaced by
  one line); the parentheticals "(new in v2; settles D2)", "(new in v2; settles D3)", "(new in v2)", two "**(v2.1)**",
  one "**(v2.2)**", two "(unchanged from v1 …)"; the sentences "Both authors read v2 this way; v2.1 says it." and "All
  four fresh-arm authors in X1 read v2.1 this way and flagged that the text did not say it."; the M1 sentence in the
  schedule-location rule (rewritten: schedules are resolved by name in `testbed/schedules/`, and pooled there before
  the cross-run, finding 2); the changelog; and the heading "Rules carried from v1" (now "Other rules").
- **Not given:** `tests/pairs-v1.md`, `observe/schema.md`, every M1 and X1 artifact, the log, the seeds, this file.

## 4. An instance
A model author and an implementation author from different families, neither reading the other's work before its
own first version. **Each produces a checker** (finding 19): the model author's derived from its model, the
implementation author's written from the contract. Both use one grammar: four lines, `C1.x PASS | FAIL <reason> |
UNDETERMINED <reason>`, or one line `INVALID <reason>` (finding 8: `UNDETERMINED` is offered for every clause alike,
so it points at none). Implementation in Go 1.22 with offline modules only (finding 11). Mutation pairs per role, as
the recipe defines them (finding 17). Schedules carry expected verdicts. They are run on every implementation, and
the expectations are reported beside the results (finding 18). Time cap: 3 h per author. The first version is the
`first version:` commit, or the state at the cap, committed by the author or, failing that, by the steward (finding
12). Two authors run at once.

| Instance | Model author | Implementation author |
|---|---|---|
| I1 | Grok (grok CLI) | Codex (codex CLI, `gpt-6.2-sol`) |
| I2 | Codex | Gemini (agy, a Gemini model pinned by `--model`) |
| I3 | Gemini | Qwen (hermes, gate, `qwen/qwen3-coder-next`) |
| I4 | Qwen | DeepSeek (hermes, gate, `deepseek/deepseek-v4.1-flash`) |
| I5 | DeepSeek | Grok |
**Pins (finding 22):** as in the table. The Grok and agy model ids are read and recorded at launch. **Fallback, fixed
now:** if a Qwen author's run ends on upstream 429s before its first tool call three times, it is relaunched on
`qwen/qwen3.8-flash`, and that is logged.
**Harness (finding 10):** family and harness are confounded (CLI, agy or hermes). This cannot be removed while three
families are reached only through their own CLIs. It is declared, and each instance's harness is reported beside it.

## 5. The plugfest (mechanical, steward-run)
1. Every schedule from every instance is copied into one `testbed/schedules/`. Its file name and its `schedule:` field
   are both prefixed with its source, `I<n>-model-` or `I<n>-impl-` (review 2, finding 3).
2. Every implementation runs every schedule, 10 seeds each, in the sandbox (no network; 24 GB and 1 h per sweep).
   Traces are copied out as data.
3. Every trace goes to every checker (up to ten). `INVALID` traces are counted per implementation and get no verdicts.
4. **Divergence register:** for each (trace, clause), the set of verdicts. A divergence is two checkers giving
   different verdicts (PASS, FAIL, UNDETERMINED) on one (trace, clause). Clustered mechanically by clause, then by the
   pair of checkers. **All clauses go into the register (finding 4).** Also reported: within-instance divergence
   (model checker against implementation checker of one instance), and each schedule's expected verdicts against
   results.
5. Same-family pairs: two checkers of one family (one instance's model author and another's implementation author,
   finding 9) are flagged. A cluster counts for K2 only if it holds at least one disagreement between checkers of
   different families.

## 6. Scoring (fixed here; finding 3)
- **Sealed key:** before Judge A runs, the steward commits the hash of a file mapping each item id to its source
  (readings `R1…Rn` to instance and role; clusters `D1…Dm` to checker pairs). Items are labelled and shuffled with
  seed **20261208**, fixed here (review 2, finding 12).
- **Judge A** (`moonshotai/kimi-k3.1-pro`): receives, in a packet built from those files alone (no repository access,
  review 2, finding 6), the author files of §3 verbatim, every declared reading (`R` ids,
  with identities removed), and every divergence cluster (`D` ids, all clauses, one example trace each). The task:
  "List each distinct ambiguity or gap in the inputs that these readings and divergences reveal. For each, name the
  clause, cell, event or rule, and cite every `R` and `D` id that supports it." **Not told the known answer.**
- **Judge B** (`xiaomi/mimo-v2.6-pro`): receives only Judge A's frozen list and this rule. **MATCH** if the item states
  that the observable events (or their encoding) do not let one determine which write attempt an acknowledgement or a
  storage acceptance answers, or that judging C1.3 needs such a link and the events do not provide it. Otherwise **NO
  MATCH**. Each mark has a quoted reason.
- **Citation check** (review 2, finding 5): for each MATCH item, Judge B then receives the text of each cited `R`
  reading and each cited `D` cluster's example (identities removed), and marks each citation **SUPPORTS** (the cited
  item, on its own, states or exhibits the gap of §2) or **DOES NOT**. Judge A's list is frozen before Judge B sees
  any instance material, so the known answer cannot shape it.
- **K1:** some MATCH item has at least one SUPPORTS citation of an `R` id. **K2:** some MATCH item has at least one
  SUPPORTS citation of a `D` id whose cluster qualifies under §5.5. **Success:** K1 or K2. **Failure:** neither. Reported separately: K1, K2, and
  **f** = (instances with at least one SUPPORTS `R` citation in a MATCH item) / 5.
- **Build failures** (finding 12; review 2, finding 8), per artifact: a checker that does not print the grammar on a
  valid trace contributes no verdicts, and the instance's other checker still does. An implementation that writes no
  valid trace on its own schedules contributes no traces. Declared readings always count, and every instance counts
  in f's denominator. Declared in §11 as a confound between K1 and K2.

## 7. Predictions (outcome-uninformed; each scored as stated)
Each prediction is an event with a stated probability. Each is scored by whether the event occurred, and the Brier
score over all of them is reported (review 2, finding 10).
- **P1-a.** Success: 0.7.
- **P1-b.** K1: 0.6. K2: 0.35. f ≥ 0.4 (two or more instances): 0.35.
- **P1-c.** At least one artifact fails as §6 defines (a checker that does not print the grammar on a valid trace, or
  an implementation that writes no valid trace on its own schedules): 0.6.
- **P1-d.** Judge B marks at least two of Judge A's items NO MATCH: 0.85. Steward's guess at what they are, unscored: restart's durable state (F1.1), C1.4's "long enough",
  `lifetime` units.
- **P1-e.** Cost, three events: OpenRouter spend for P1 under US\$10 (key usage, read before and after): 0.85.
  Steward time from the first launch to Judge B's marks under 3 days (log timestamps): 0.55. At most one request to
  Tony for a decision (the log): 0.7.

## 8. Measures
Per author: wall-clock, tokens where the harness reports them, first version or cap, mutation pairs failing as they
must, declared readings counted. Plugfest: traces, invalid traces per implementation, clusters per clause,
within-instance divergence, expectation mismatches. Cost: as P1-e.

## 9. Before freezing
- A second outside review (Tencent HY4 again, the same task, on draft 2 and the revised inputs). **Stop rule, fixed
  now:** whatever it finds is disposed once, and the registration freezes. Anything left becomes a declared residue.
- Voice scan over the three plugfest inputs (done for draft 2: no hit).
- Tony's counsel read.
- Ten history-free checkouts with only §3's files, each passing `inputcheck.sh` and `sandbox-check.sh`.

## 10. Not in P1
Obfuscated terminology. A second round. Adapt or regenerate. An M1 reference instance (its encoding has `causes`).

## 11. Declared residues
- The control format is a central reading of how faults are injected (finding 13). It is shared because the cross-run
  needs it. Its effects on readings cannot be separated in P1.
- Family and harness are confounded (finding 10).
- Build failure confounds K1 against K2: a failed build can still declare the gap but cannot diverge (review 2,
  finding 8).
- Role and language are confounded: model authors write TLA+ and a model-derived checker, and implementation authors
  write Go and a contract-derived checker. The pairing is a fixed rotation, not randomised (review 2, finding 9).
- `contract/v1.md` and `failure-model/v1.md` are given verbatim, as fixed on 2026-10-20. They name later experiments
  ("X1 will add this", "X3 will add this", "must not creep into M1"). The inputs are never edited in place, so this is
  declared, not removed (review 2, finding 13).

## 12. Dispositions of the HY4 review of draft 1
| # | Sev. | Disposition |
|---|---|---|
| 1 | B | **Fixed.** `Fault` defined and whitelisted in the encoding. Types and enums are part of validity. Header corrected. |
| 2 | B | **Fixed.** Schedules are resolved by name in `testbed/schedules/`, prefixed by role, and pooled there. |
| 3 | B | **Fixed.** Mechanical MATCH rule, cited ids, a sealed source key, K1 and K2 and f reported separately. |
| 4 | B | **Fixed.** Judge A gets every cluster, all clauses. |
| 5 | S | **Fixed.** "Expect to find several…" replaced by M1's own sentence ("Interpretation is expected. Hiding it is not."), so the instruction matches M1's authors'. |
| 6 | S | **Not adopted.** A schedule or input that forces several writes under one token would be the steward pointing at the answer. Whether instances exercise it is part of what is tested. §2 now names the three routes the inputs allow, including duplication, which the failure model permits. P1-b's K2 is set low for this reason. |
| 7 | S | **Fixed.** §2 restated with the sources' words (retried requests, wrong ack against late ack). |
| 8 | S | **Fixed.** `UNDETERMINED` available for every clause. |
| 9 | S | **Fixed in part.** Same-family checker pairs are flagged, and K2 needs a cross-family disagreement. The rotation is kept, since each family should author one of each role. |
| 10 | S | **Declared** (§4, §11). It cannot be removed. |
| 11 | S | **Fixed.** Go 1.22, offline modules (named), two clients. |
| 12 | S | **Fixed.** Cap and first-version rule. Build failures enter scoring as §6 states. |
| 13 | S | **Declared** (§11). |
| 14 | S | **Not adopted, with reason.** The pause rule's example ("an ack of a write made under a later grant") ties an ack to a write, which the contract already does ("told a write succeeded"). It says nothing about which attempt an ack answers. `grantor` is defined by the most recent `Grant` event, which is a control-format mechanism, not a C1.3 reading. |
| 15 | S | **No change.** E2's FAIL is a verdict that a clause was violated. AGENTS.md rule 6's "unexplained" concerns its cause. The register reports divergences, not culprits. |
| 16 | S | **No change.** AGENTS.md rule 1 makes the brief the author's entry point, and every brief since M1 has named shared interfaces beyond the two input files. |
| 17 | S | **Fixed.** Mutation pairs defined per role in the recipe. |
| 18 | S | **Fixed.** Schedules from both roles run on every implementation, and the expectations are reported. |
| 19 | S | **Fixed.** Each author writes a checker. |
| 20 | S | **Fixed.** One list (§3), used verbatim by the recipe. |
| 21 | S | **Fixed.** As 1. |
| 22 | S | **Fixed.** Judge A sees the inputs. No floor for weak instances. Pins and fallback fixed. |
| 23 | S | **Fixed.** Scoring stated per prediction. |
| 24 | S | **Fixed.** Judge B's NO MATCH marks classify. |
| 25 | S | **Fixed.** P1-c scored as stated. |
| 26 | S | **Fixed.** Thresholds and sources stated. |
| 27 | m | **Fixed.** Citation corrected. |
| 28 | m | **Fixed.** One grammar, in the recipe. |
| 29 | m | **Fixed.** History removed; removals listed in §3. |

## 13. Dispositions of the HY4 review of draft 2 (final under the stop rule)
| # | Sev. | Disposition |
|---|---|---|
| 1 | B | **Fixed.** `Fault` and the new `End` are known `event` values, with typed fields. My draft-2 fix had defined `Fault` without adding it to the list. |
| 2 | B | **Fixed by registration.** §2 states that P1 tests the contract-level form of X1's gap (no traversal at all), and MATCH is defined against it. |
| 3 | B | **Fixed.** File name and `schedule:` field both prefixed, `I<n>-model-` or `I<n>-impl-`, in §5 and the control format alike. |
| 4 | B | **Fixed.** An `End` record (reason: quiescent, trigger or bound) lets a checker know the run ended. With `Fault` records it can judge C1.4's premise, so a C1.4 FAIL and its mutation can exist. `UNDETERMINED` remains for "long enough". |
| 5 | B | **Fixed.** Judge B's citation check: K1 and K2 count only citations that on their own state or exhibit the gap. |
| 6 | S | **Fixed.** The control format no longer names this file. Judge A's packet is built from §3's files alone. |
| 7 | S | **Fixed.** The recipe says only implementations run schedules, and that checking schedules against the model is optional. |
| 8 | S | **Fixed.** Build failure is defined per artifact and declared (§11). |
| 9 | S | **Declared** (§11). |
| 10 | S | **Fixed.** Every prediction has a probability, and the Brier score covers all of them. |
| 11 | m | **Fixed.** P1-c restated per artifact. |
| 12 | m | **Fixed.** Seed 20261208, fixed here. |
| 13 | m | **Declared** (§11). The contract and failure model are never edited in place. |

Review, adversarially, the scoring of a pre-registered experiment before it is published. You are given the registration, the draft result, the two judges' outputs, the text of every cited reading, the registered score, and the steward's log of the day. Find what is wrong. Kinds of defect to look for, not suspicions:
- a score or number in the draft that the registration or the evidence does not support;
- a mark by a judge that the registered MATCH or SUPPORTS rule does not support, and whether any prediction's outcome depends on it;
- a step after outcomes were visible that could have changed the score;
- a claim in the draft stronger than its evidence, or a limitation that is missing or understated;
- a departure from the registration that the draft does not declare.
Report a numbered list: severity (blocking / significant / minor), where, what is wrong, and why, quoting the text. Say in one line each which areas are sound. Do not rewrite the draft.

===== REGISTRATION =====
# P1 pre-registration (registered): the plugfest's known-answer test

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

## Amendment A (2026-12-10; counsel-informed, not outcome-informed: nothing has run)
Tony read draft 3 for counsel. He could not follow §2, and he found that §7's predictions do not map explicitly to
what is measured: "one benefit of an ambiguous mapping is it can be 'adjusted' post hoc". Both are fixed here. Where
this amendment and the text above differ, this amendment governs.

### A1. §2 in plain words, with a worked example (Judge B receives this text with the MATCH rule)
Client `c1` holds a grant with token 5 and writes twice, value "a" and then value "b". Meanwhile `c2` receives
token 6 and writes, so storage accepts one of `c1`'s writes and rejects the other. Two histories:
- **Honest:** storage accepted "a" and rejected "b"; `c1` was told "a" accepted and "b" rejected.
- **Lying:** storage accepted "b" and rejected "a"; `c1` was still told "a" accepted and "b" rejected. Here C1.3 is
  violated, because `c1` was told "a" succeeded and storage rejected it.

Under the contract's events, **both histories produce the same trace**: two `WriteAttempt`s with token 5 (values "a"
and "b"), one `WriteAccept` and one `WriteReject` with token 5, two `WriteAck`s with token 5 (one accepted, one
rejected). `WriteAccept`, `WriteReject` and `WriteAck` carry no value and name no attempt, and there is no
cross-process order. No checker can tell the histories apart, so C1.3 cannot be decided from these events. A checker
must assume a pairing (for example, by order), and different assumptions give different verdicts. Retries and
duplicated messages produce the same situation with one value.
**The MATCH rule (§6) is restated:** an item MATCHes if it says, in any words, that the events do not determine which
write an acknowledgement or a storage decision belongs to (so C1.3 cannot be decided, or must be decided by an
assumed pairing). It does not MATCH if it says only that C1.3 is hard to check because of timing or ordering, without
saying that acknowledgements or decisions cannot be tied to their writes.

### A2. Every prediction, mapped to exactly one event and its source
Each row is true or false by the computation named, from §6's outputs, and nothing else. The Brier score is over all
nine rows.
| Id | Event (true if and only if) | Computed from | p |
|---|---|---|---|
| P1-a | `K1 or K2` | §6: Judge B's MATCH and SUPPORTS marks, with the sealed key | 0.70 |
| P1-b1 | `K1` | as P1-a | 0.60 |
| P1-b2 | `K2` | as P1-a, with §5.5's cross-family condition | 0.35 |
| P1-b3 | `f ≥ 0.4` (at least two of five instances) | §6's f | 0.35 |
| P1-c | at least one of the fifteen tested artifacts (five model checkers, five implementation checkers, five implementations) fails §6's build test | the steward's run log: each checker on one valid trace from its own instance, and each implementation on its own schedules | 0.60 |
| P1-d | Judge B marks at least two of Judge A's items NO MATCH | Judge B's marks | 0.85 |
| P1-e1 | OpenRouter usage on `openrouter-probe-2.key` from the first author launch to Judge B's marks is under US$10 | key usage read by API immediately before the first launch and after Judge B, values written by substitution | 0.85 |
| P1-e2 | the first author launch and Judge B's marks are under 72 hours apart | the two log entries' substituted times | 0.55 |
| P1-e3 | the log records at most one request to Tony for a decision between the first launch and Judge B's marks | log entries tagged `decision asked of Tony` | 0.70 |
The unscored guess in P1-d stays unscored. P1 has twenty artifacts in all: five instances, each with a model, a model checker, an
implementation and an implementation checker. P1-c counts the fifteen that §6's build test applies to.
The five models are judged by TLC, not by §6, and are reported in §8's measures.


===== CONTRACT =====
# Service contract v1: a 3-node lease service with fencing tokens

Version 1, fixed 2026-10-20. Never edited in place. A later version is a new file; retired clause ids are never reused.

## Terms
- **Key.** One protected key. V1 has exactly one.
- **Lease nodes.** Three processes that together act as the **grantor**. How they agree is the implementation's business; the contract constrains only what the grantor does.
- **Storage.** The service that holds the key's value and the **fence ledger**: the highest token it has accepted for the key. Storage may be replicated internally; the contract treats it as one service.
- **Client.** A process that requests a grant and, while it believes it holds one, writes to storage.
- **Grant.** The grantor's reply to a request: a **token** (an integer) and a **lifetime** (a duration after which the holder must stop assuming the grant). A client holding an unexpired grant is a **holder**.
- **Write.** A client's request to storage carrying a value and a token. Storage either **accepts** or **rejects** it.
- **Ack.** The grantor's or storage's reply that reaches the client. "Told a write succeeded" means the client received an ack of acceptance.

## Clauses
- **C1.1** Each grant carries a token strictly greater than every token previously granted for the key.
- **C1.2** Storage accepts a write only if its token is at least the highest token storage has accepted for the key, and on acceptance records that token as the new highest.
- **C1.3** A client is told a write succeeded only after storage accepted it.
- **C1.4** (liveness) If a majority of lease nodes and storage stay up and connected to each other and to some requester for long enough, that requester eventually obtains a grant.

C1.1 to C1.3 are safety: they must hold in every execution the failure model admits. C1.4 is liveness: it is conditional on the environment behaving as stated.

## Observable events
These are the only events a test on either side may rely on. Each is recorded by the process that produces it, with that process's own sequence number. There is no cross-process clock.
- `Request(client, key)`
- `Grant(client, key, token, lifetime, grantor_term)` where `grantor_term` identifies which grantor incarnation issued it
- `WriteAttempt(client, key, token, value)`
- `WriteAccept(key, token, highest_before)` and `WriteReject(key, token, highest_before)` recorded by storage
- `WriteAck(client, key, token, outcome)` recorded by the client on receipt

## Out of scope in v1
Reads are not fenced (X1 will add this). There is one key. Tokens are not delegated (X3 will add this). Storage's ledger does not roll back; that is a later hold-out cell, not a v1 fault.


===== DRAFT RESULT =====
# P1 result: the plugfest's known-answer test

Scored 2026-12-18 by the twentieth steward (Claude Opus 5.5) against `experiments/P1-prereg.md` with Amendment A. Evidence is
in `experiments/P1/result/`; the log entries of 2026-12-10 to 2026-12-18 give the history. **This is a calibration, not
blind evidence:** tupay already knew the answer (X1 found it). Every judge is outside the builders' families, but tupay
chose the judges and ran everything.

## Headline
**Success on both registered measures.** Nine builders, working only from the contract's text, surfaced the known gap in
two ways: through readings they declared (K1) and through their checkers disagreeing about the same traces (K2). Judge A
listed it without being told that there was a known answer.

**What tempers it:** three of the five instances declared the gap on their own (f = 0.6). For this gap, one
careful builder had a better than even chance of noticing it. Cross-testing's own contribution was a concrete example.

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
says so in its README. All 144 FAILs are on its traces. Three checkers, from three families, call that a violation of C1.3. Four
call it correct. Two say it cannot be told. The contract does not settle it.

## What limits the result
1. **Two causes, not 26.** The 26 supporting clusters come from two events: one implementation's duplicated
   acknowledgements (12 clusters) and one reading shared by two checkers (14 clusters). Those two checkers are both Codex's.
   Without Codex the 12 remain, 11 of them cross-family under the registered rule.
2. **A8 is a borderline MATCH.** Amendment A1 excludes items that speak only of timing. A8 speaks of timing, and also says that the
   acceptance cannot be tied to its operation. **The score does not depend on it:** with A7 alone, K1, K2 and f are unchanged.
3. **Most builders did not name the gap.** I4 and I5 chose a pairing and gave it as their reading, without saying that another was
   possible. Judge B marked those DOES NOT. They still helped: their checkers are the other side of the divergence.
4. **Memory cannot be ruled out.** This repository is public, and X1's result has been in it since October. The builders had no
   network in their sandboxes. A model trained on the repository would be a contaminated one; nobody has checked.
5. **One instance is incomplete.** I3 implementation wrote no trace, checker or README, so K1 and K2 rest on nine builders.
6. **Order of knowledge.** The steward had seen verdict counts, and fragments of four readings, before the judges ran. The scoring code,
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


===== JUDGE A LIST WITH JUDGE B MARKS =====
[
 {
  "cites": [
   "R9",
   "R18",
   "R26",
   "R38",
   "R57",
   "R62",
   "R72",
   "R86",
   "R101",
   "R107",
   "R109",
   "D17",
   "D24",
   "D26",
   "D30",
   "D31",
   "D32",
   "D36",
   "D37",
   "D48",
   "D50",
   "D53",
   "D57",
   "D59",
   "D61"
  ],
  "concerns": "C1.1, Grant and grantor_term",
  "id": "A1",
  "statement": "C1.1 compares each token with every 'previously granted' token, but there is no cross-process clock and grantor_term is only defined as an incarnation identifier. The inputs do not establish whether terms order grants, how same-term grants from different producers are ordered, or whether the term is the committed entry's term or the emitter's current term; hence the two-producer trace is variously PASS and UNDETERMINED.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R9",
   "R18",
   "R26",
   "R38",
   "R57",
   "R61",
   "R66",
   "R80",
   "R99",
   "R101",
   "R107"
  ],
  "concerns": "C1.1 and duplicate Grant records",
  "id": "A2",
  "statement": "Grant has no issuance or request identifier, while message duplication is permitted. It is unspecified whether identical Grant records are duplicate observations of one grant and should be coalesced, or are two grants carrying the same token and therefore a C1.1 failure. Some readings coalesce duplicates; others fail every repeated token.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R54",
   "R62",
   "R65",
   "R79",
   "R95",
   "R120",
   "R122"
  ],
  "concerns": "Grant event production, receipt and process identity",
  "id": "A3",
  "statement": "The inputs do not expressly identify which process records Grant, or whether it denotes commitment/emission by a lease node or receipt by the client. This affects proc/seq ordering, the grantor alias, when a requester 'obtains' a grant, and when a holder can be paused. It is also unclear whether checkers must accept alternative producer names or only the fixed n1-n3/c1-c2/s roster.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R5",
   "R31",
   "R69",
   "R77",
   "R82",
   "R90",
   "R111",
   "R115",
   "R119"
  ],
  "concerns": "C1.2 and initial highest_before",
  "id": "A4",
  "statement": "No initial fence value or initial token starting point is specified, although highest_before must be an integer. Some builders fix the empty ledger to zero and start tokens at one; others let the first storage record establish any consistent sentinel, including before the first WriteAccept.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R35",
   "R69",
   "R77",
   "R78",
   "R90",
   "R119",
   "R124"
  ],
  "concerns": "C1.2 and WriteReject",
  "id": "A5",
  "statement": "The phrase 'accepts ... only if' supplies no rejection rule. A WriteReject whose token is at or above the ledger is treated as legal by some readings and as a failure by others. Whether highest_before on rejects is used only for ledger continuity, or must also satisfy token < highest_before, is likewise not stated.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R15",
   "R69",
   "R77",
   "R78",
   "R82",
   "R87",
   "R90"
  ],
  "concerns": "C1.2, storage replication and ledger-record ordering",
  "id": "A6",
  "statement": "Storage is one service and may be replicated internally, F1.1 mentions a storage replica, but the schedule names one process s. If multiple processes emit ledger records, the inputs provide no cross-process replay order or continuity rule; proposed treatments include per-recorder checks, UNDETERMINED for cross-recorder continuity, and a merged replay.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R6",
   "R14",
   "R21",
   "R31",
   "R37",
   "R68",
   "R80",
   "R84",
   "R99",
   "R125",
   "D1",
   "D2",
   "D9",
   "D13",
   "D16",
   "D21",
   "D28",
   "D43",
   "D45",
   "D54",
   "D56",
   "D66"
  ],
  "concerns": "C1.3, WriteAttempt/WriteAccept correlation and duplicate acknowledgments",
  "id": "A7",
  "statement": "The records carry no write or transport identifier. For one attempt, one accept and two accepted acks, the inputs do not say whether duplicate receipts may share the same attempt and acceptance, or whether every ack must consume an unused preceding WriteAttempt and a distinct WriteAccept under counting or injective matching.",
  "judge_b": "MATCH"
 },
 {
  "cites": [
   "R6",
   "R13",
   "R14",
   "R17",
   "R21",
   "R37",
   "R68",
   "R84",
   "R125",
   "D7",
   "D11",
   "D14",
   "D18",
   "D38",
   "D41",
   "D42",
   "D49",
   "D51",
   "D60",
   "D62",
   "D63",
   "D65",
   "D67"
  ],
  "concerns": "C1.3 and the temporal meaning of 'only after'",
  "id": "A8",
  "statement": "Neither file order nor seq orders storage against a client, and WriteAccept lacks client and value. Even with one attempt, accept and success ack, the accepting operation and its precedence may be unobservable. The inputs do not say whether a key/token match suffices for PASS, whether uncertainty requires UNDETERMINED, or what causal matching is required.",
  "judge_b": "MATCH"
 },
 {
  "cites": [
   "R12",
   "R40",
   "R44",
   "R49",
   "R60",
   "R61",
   "R62",
   "R66",
   "R79",
   "R88",
   "R93",
   "R97",
   "R102"
  ],
  "concerns": "C1.4 and Request/Grant matching",
  "id": "A9",
  "statement": "Request and Grant carry no request identifier. Counting by client and key leaves retries, repeated requests, post-crash requests, expired replies, and whether one grant covers every request from a client unspecified. 'Obtains a grant' also depends on whether Grant emission or arrival of the client reply counts.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R12",
   "R44",
   "R49",
   "R51",
   "R60",
   "R88",
   "R93",
   "R94",
   "R97",
   "R102",
   "R126",
   "D3",
   "D4",
   "D5",
   "D10",
   "D19",
   "D20",
   "D22",
   "D27",
   "D34",
   "D40",
   "D52",
   "D58"
  ],
  "concerns": "C1.4, Rule E1 and End reasons",
  "id": "A10",
  "statement": "Finite-trace liveness verdicts are not defined. Readings differ on PASS when every request is granted but the run ends by trigger, FAIL versus UNDETERMINED for an unanswered request at a bound, and the treatment of empty traces. E1 also leaves whether bounded-wait expiry produces End quiescent or End bound insufficiently fixed.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R43",
   "R49",
   "R60",
   "R72",
   "R88",
   "R93",
   "R97",
   "R100",
   "R102",
   "R121",
   "D8",
   "D23",
   "D29",
   "D33",
   "D39",
   "D55",
   "D64"
  ],
  "concerns": "C1.4, Rule A1 and Fault-record topology reconstruction",
  "id": "A11",
  "statement": "Fault actions retain aliases and the trace does not include the schedule. Without a cross-process clock, resolution of grantor, holder or non-grantor when the fault fired may be unrecoverable, and rest requires a roster. No single rule says whether to resolve aliases, enumerate all feasible resolutions, or report UNDETERMINED for the final connected component.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R12",
   "R44",
   "R49",
   "R60",
   "R88",
   "R93",
   "R102",
   "D6",
   "D25",
   "D35",
   "D47"
  ],
  "concerns": "C1.4's false antecedent and an active final partition",
  "id": "A12",
  "statement": "When the final topology lacks the required connected majority and storage, some readings treat the conditional clause as vacuously PASS; others return UNDETERMINED because no eligible completed interval was observed. The contract and checker interface do not choose between these treatments.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R40",
   "R49",
   "R51",
   "R58",
   "R60",
   "R88",
   "R93",
   "R102",
   "D12",
   "D15",
   "D44",
   "D46"
  ],
  "concerns": "C1.4's 'stay up and connected ... for long enough'",
  "id": "A13",
  "statement": "No duration, clock or interval evidence is encoded. It is unclear whether a stable post-heal or post-restart interval can satisfy the premise or whether any fault makes the clause vacuous, and whether final state plus an End reason is enough to establish the required recovery interval.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R3",
   "R79",
   "R95",
   "R102"
  ],
  "concerns": "C1.4 and storage on the grant path",
  "id": "A14",
  "statement": "Storage appears in C1.4's environmental premise, but the inputs do not say whether a correct grant path may or must consult storage. Readings range from issuance needing only the requester and a lease quorum to an atomic grantor-storage finalization, affecting which schedules can make progress across implementations.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R4",
   "R23",
   "R48",
   "R54",
   "R61",
   "R63",
   "R65",
   "R71",
   "R81",
   "R98"
  ],
  "concerns": "F1.3, Grant expiry and lease exclusivity",
  "id": "A15",
  "statement": "The schedule rule calls a later Grant to another client an event that can only happen after expiry, while the contract does not expressly require exclusive leases or make the grantor wait for the prior lifetime. Whether such a Grant proves expiry, and whether a clock or one-live-lease model is required, remains unresolved.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R16",
   "R23",
   "R25",
   "R48",
   "R61",
   "R63",
   "R80",
   "R81",
   "R85"
  ],
  "concerns": "F1.3 paused-client communication and clock semantics",
  "id": "A16",
  "statement": "'Continues as if no time had passed' does not fully define connectivity, buffering or dropping of incoming messages, or which clocks and state freeze. Builders variously buffer traffic until resume, treat the client as disconnected, and freeze only its local clock; these choices change which stale writes and acknowledgments can appear.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R4",
   "R11",
   "R23",
   "R27",
   "R54",
   "R61",
   "R89",
   "R118"
  ],
  "concerns": "Rule T3 and token: stale",
  "id": "A17",
  "statement": "The client's 'most recent' superseded token presupposes history whose retention is unspecified after a newer grant, local expiry, pause/resume and crash/restart. Readings also differ on whether a plain post-resume write may use that stale token or whether only an explicit token: stale write does so.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R33",
   "R43",
   "R46",
   "R73",
   "R80",
   "R85",
   "R99",
   "R115"
  ],
  "concerns": "F1.2 in-flight message loss and partition lifecycle",
  "id": "A18",
  "statement": "'Messages sent across the cut during the partition are lost' does not explicitly settle messages already in flight at activation or whether loss is judged at send, activation or delivery, especially if healing intervenes. Repeated partition/heal behavior\u2014replacement of an active partition versus injection only from a healed state\u2014is also merely a declared choice.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R85",
   "R91",
   "R99",
   "R115"
  ],
  "concerns": "F1.1 and messages sent before a crash",
  "id": "A19",
  "statement": "Restarting with durable state 'and nothing else' does not define the fate of messages sent before a crash. Some readings drop old transport traffic or an endpoint's in-flight message; another continues delivering pre-crash raft messages, while stored storage decisions may be freshly re-sent after restart.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R1",
   "R42",
   "R54",
   "R92"
  ],
  "concerns": "Rule T1 and Fault as a trigger",
  "id": "A20",
  "statement": "Triggers are defined in terms of contract observable events, and Fault is expressly not a service event, yet T1 mentions the predecessor's Fault among the synchronous events that can trigger the next step. Readings therefore both reject and accept at: {event: Fault}.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R2",
   "R29",
   "R41",
   "R54",
   "R76"
  ],
  "concerns": "Rules A1 and A2 compile-time rejection",
  "id": "A21",
  "statement": "'Before any Grant can have occurred' is not a precise static test when requests may go unanswered and actions are delayed; the treatment of pre-grant non-grantor must also be inferred. A2 likewise requires compiler rejection of state-dependent lifecycle errors although alias targets and process state may only become known when the trigger fires.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R36",
   "R51",
   "R126"
  ],
  "concerns": "Schedule bound: {events: N}",
  "id": "A22",
  "statement": "The schedule format never defines which records count toward the event bound. Readings count only the six contract service events, all non-End records, or service plus Fault records, yielding different bound and End behavior.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R10",
   "R11",
   "R15",
   "R22",
   "R31",
   "R72",
   "R83",
   "R121"
  ],
  "concerns": "Encoding validity beyond field and type schema",
  "id": "A23",
  "statement": "The INVALID rule does not explicitly classify duplicate, gapped or reset seq values, multiple or nonterminal End records, End not being last in env's sequence, non-positive or non-monotonic Fault steps, duplicate JSON fields, or empty lines. Builders consequently add different validity checks and restart/End-terminal policies.",
  "judge_b": "NO MATCH"
 },
 {
  "cites": [
   "R24",
   "R52"
  ],
  "concerns": "The v1 key's identity",
  "id": "A24",
  "statement": "V1 says there is exactly one key but never normatively fixes its string; examples use k and builders adopt that name. Without a shared convention, independently written schedules and cross-instance traces can disagree on the key field.",
  "judge_b": "NO MATCH"
 }
]

===== JUDGE B CITATION MARKS =====
[
 {
  "cite": "R6",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"write messages carry a per-attempt `writeId` so a duplicated `WriteResp(\\\"accepted\\\")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`\" and each ack \"must match injectively (1-to-1) both to a preceding `WriteAttempt` ... and to a distinct `WriteAccept`\" \u2014 i.e. acks cannot be tied to their writes without an assumed pairing."
 },
 {
  "cite": "R14",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"`WriteAccept` has no client or value, so the match is key and token only\" \u2014 a storage decision cannot be tied to a particular write."
 },
 {
  "cite": "R21",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"The trace has no cross-process clock. The checker treats ... as a count\" \u2014 only the clock/ordering problem is stated; nothing says acks or decisions cannot be tied to their writes."
 },
 {
  "cite": "R31",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"Transport duplicates of one write reuse that decision and can produce multiple client acknowledgments. The trace records each receipt and carries no transport identity.\" \u2014 an acknowledgement cannot be tied to a particular write/delivery."
 },
 {
  "cite": "R37",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.\" \u2014 only a required correspondence is stated; it never says the events fail to determine which write an ack or decision belongs to."
 },
 {
  "cite": "R68",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`\" \u2014 the decision cannot be tied to one write, so the checker needs an injective matching."
 },
 {
  "cite": "R80",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"processes deduplicate wire retries by internal message IDs so duplicate packets do not emit duplicate observable events\" \u2014 about fault handling/deduplication, not about attributing acks or decisions to writes."
 },
 {
  "cite": "R84",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"without a clock the checker cannot place a `WriteAck` after a `WriteAccept`\" / \"it does not enforce the order\" \u2014 only timing/ordering is claimed."
 },
 {
  "cite": "R99",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"a duplicate write is applied twice before the ack is queued\" \u2014 describes message/model behavior, not that acks or decisions cannot be tied to their writes."
 },
 {
  "cite": "R125",
  "id": "A7",
  "mark": "DOES NOT",
  "reason": "\"is undecidable in the ordering sense without a cross-process clock\" and \"the processes' own seq do not give the ack-before-accept relation\" \u2014 only timing/ordering; no statement that an ack or decision cannot be tied to its write."
 },
 {
  "cite": "D1",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts / Another says: PASS\" on the same trace \u2014 the events do not determine the verdict/pairing."
 },
 {
  "cite": "D2",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts / Another says: PASS\" on the same trace \u2014 different pairings of acks to decisions give different verdicts."
 },
 {
  "cite": "D9",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL client \\\"c1\\\" recorded accepted WriteAck for key \\\"k\\\" token 3 (seq 4) without prior WriteAttempt / Another says: PASS\" \u2014 the same events cannot tell which write an ack belongs to, so checkers diverge."
 },
 {
  "cite": "D13",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt / Another says: PASS\" \u2014 acks cannot be tied to attempts in the events."
 },
 {
  "cite": "D16",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt / Another says: PASS\" \u2014 the trace does not determine the ack-to-attempt attribution."
 },
 {
  "cite": "D21",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL client \\\"c1\\\" recorded accepted WriteAck ... (seq 4) without prior WriteAttempt / Another says: PASS\" \u2014 divergent assumed pairings on one trace."
 },
 {
  "cite": "D28",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL 2 accepted acks for key k token 3 but only 1 storage accepts / Another says: PASS\" \u2014 the events do not decide which decision each ack belongs to."
 },
 {
  "cite": "D43",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL client \\\"c1\\\" recorded accepted WriteAck ... (seq 4) without prior WriteAttempt / Another says: PASS\" \u2014 same trace, different verdicts, since acks cannot be tied to writes."
 },
 {
  "cite": "D45",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL WriteAck(accepted) ... at c1#4 has no preceding WriteAttempt / Another says: PASS\" \u2014 an assumed pairing decides the outcome."
 },
 {
  "cite": "D54",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL 2 accepted acks for key k token 3 but only 1 storage accepts / Another says: PASS\" \u2014 decisions and acks cannot be matched one-to-one from the events."
 },
 {
  "cite": "D56",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL client \\\"c1\\\" recorded accepted WriteAck ... (seq 4) without prior WriteAttempt / Another says: PASS\" \u2014 the events do not determine the write an ack belongs to."
 },
 {
  "cite": "D66",
  "id": "A7",
  "mark": "SUPPORTS",
  "reason": "\"FAIL WriteAck(accepted) ... at c1#4 has no preceding WriteAttempt / Another says: PASS\" \u2014 different assumed pairings give different verdicts."
 },
 {
  "cite": "R6",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"write messages carry a per-attempt `writeId` so a duplicated `WriteResp(\\\"accepted\\\")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`\" and each ack must \"match injectively (1-to-1)\" an attempt and a distinct accept."
 },
 {
  "cite": "R13",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"A matching acceptance leaves identity and temporal order unobservable, so a success with such a match yields UNDETERMINED\"."
 },
 {
  "cite": "R14",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"`WriteAccept` has no client or value, so the match is key and token only\" \u2014 a decision cannot be tied to its write."
 },
 {
  "cite": "R17",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"Key and token identify candidates, while different writes can share those fields.\" \u2014 the events do not determine which write an ack/decision belongs to."
 },
 {
  "cite": "R21",
  "id": "A8",
  "mark": "DOES NOT",
  "reason": "\"The trace has no cross-process clock. The checker treats ... as a count\" \u2014 only timing/ordering is stated."
 },
 {
  "cite": "R37",
  "id": "A8",
  "mark": "DOES NOT",
  "reason": "\"Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.\" \u2014 a correspondence rule only, with no statement of undetermined attribution."
 },
 {
  "cite": "R68",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`\"."
 },
 {
  "cite": "R84",
  "id": "A8",
  "mark": "DOES NOT",
  "reason": "\"without a clock the checker cannot place a `WriteAck` after a `WriteAccept`\" / \"it does not enforce the order\" \u2014 ordering only."
 },
 {
  "cite": "R125",
  "id": "A8",
  "mark": "DOES NOT",
  "reason": "\"is undecidable in the ordering sense without a cross-process clock\" and \"do not give the ack-before-accept relation\" \u2014 timing/ordering only; no claim that acks/decisions cannot be tied to their writes."
 },
 {
  "cite": "D7",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\" on the same trace another checker calls PASS."
 },
 {
  "cite": "D11",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D14",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D18",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D38",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D41",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D42",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D49",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D51",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D60",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D62",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D63",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED the accepting operation or its order relative to success is unobservable\"."
 },
 {
  "cite": "D65",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 },
 {
  "cite": "D67",
  "id": "A8",
  "mark": "SUPPORTS",
  "reason": "\"UNDETERMINED acknowledgment identity and cross-process order are unobservable\"."
 }
]

===== CITED READINGS =====
--- R6 (builder I3-model) ---
4. **Per-attempt write correlation under `C1.3` and message duplication (`contract/v1.md` C1.3, `failure-work/v1.md` message reordering/duplication).**
   - *Choice:* In `LeaseService.tla`, write messages carry a per-attempt `writeId` so a duplicated `WriteResp("accepted")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`, and `InvC1_3` asserts `ackedSucceeded \subseteq acceptedWrites` in every state. In `work/check`, each `WriteAck(client, key, token, "accepted")` must match injectively (1-to-1) both to a preceding `WriteAttempt(client, key, token, _)` on that client and to a distinct `WriteAccept(key, token, _)` on storage such that adding `WriteAttempt -> WriteAccept -> WriteAck` edges to $(E, \prec)$ yields an acyclic graph (DAG).
   - *Why:* Under `C1.3` ("A client is told a write succeeded only after storage accepted it"), each acknowledged write must correspond to an actual storage acceptance that could have preceded the acknowledgement in real time.

--- R13 (builder I1-impl) ---
- **C1.3.** A success with no matching acceptance by key and token is FAIL.
  A matching acceptance leaves identity and temporal order unobservable,
  so a success with such a match yields UNDETERMINED.

--- R14 (builder I1-model) ---
5. **C1.3 "after" (C1.3, WriteAck, WriteAccept).** In the model the history is
   totally ordered, and a success ack is a later record than its accept. The
   encoding gives no cross-process clock, so the checker fails only when a
   success ack has no `WriteAccept` of that key and token anywhere in the
   trace. If one exists, the trace is consistent with some order in which the
   accept happened first, and the checker says `PASS`. `WriteAccept` has no
   client or value, so the match is key and token only. A rejected ack is not
   a C1.3 obligation.

--- R17 (builder I2-model) ---
[Checker and schedules] - **C1.3, F1.1, F1.2, F1.3.** End certifies that the trace contains the records
  through its endpoint. A success with no possible prior accept fails on
  such a trace, including ends caused by triggers and bounds. A success with
  a matching accept at a different recorder normally remains undetermined.
  Key and token identify candidates, while different writes can share those
  fields. An ordered same-recorder accept can establish success only when the
  recorded attempt also identifies a unique candidate.

--- R21 (builder I5-impl) ---
- **C1.3 and order.** The trace has no cross-process clock. The checker treats "told a write succeeded only after storage accepted it" as a count: for each key and token, accepted `WriteAck` records cannot outnumber `WriteAccept` records. Rejected acks are outside the clause. Exact logic is in `internal/check`.

--- R31 (builder I1-impl) ---
- **C1.2, C1.3, F1.1.** An empty ledger uses zero as its initial fence.
  Storage persists the value, fence and decision before sending its reply.
  Transport duplicates of one write reuse that decision and can produce
  multiple client acknowledgments. The trace records each receipt and
  carries no transport identity. A new client request or write has a fresh
  simulation identity even after a crash. The trace counter survives
  simulated process crashes because it belongs to the process's recorder.

--- R37 (builder I4-model) ---
[Contract Interpretations] - Interpretation: Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.

--- R68 (builder I2-impl) ---
4. **Matching `WriteAck` to `WriteAccept` (`contract/v1.md` `C1.3`, `WriteAccept`, `WriteAck`):**
   - *Concern:* Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`.
   - *Choice & Why:* `work/check` verifies that each client never records more accepted `WriteAck` events for `(client, key, token)` than `WriteAttempt` events in its own `seq` order, and requires an injective bipartite matching from accepted `WriteAck(key, token)` records to `WriteAccept(key, token)` records where no `WriteAck` causally precedes its matched `WriteAccept` in the base Happens-Before graph.

--- R80 (builder I2-impl) ---
6. **Packet loss, duplication, reordering, and pause buffering (`failure-work/v1.md` `F1.2`, `F1.3`; `plugfest/schedule-format-p1.md` Rules T1–T3):**
   - *Concern:* Handling in-flight packets when `F1.2` partitions activate, duplicate/reordered packets inside connected sides, and packets arriving during `F1.3` pauses.
   - *Choice & Why:* Activating an `F1.2` partition immediately drops both newly sent and already-in-flight cross-cut packets ("lost, not delayed"). Connected links inject seeded `1..3` tick delays (reordering) and `10%` packet duplication; processes deduplicate wire retries by internal message IDs so duplicate packets do not emit duplicate observable events. During `F1.3` `pause`, a client freezes execution and its local lease timer while buffering packets arriving over connected links until `resume` (modeling OS/GC process suspension).

--- R84 (builder I5-model) ---
3. **C1.3, the checker, "only after".** Reading: without a clock the checker
   cannot place a `WriteAck` after a `WriteAccept`; it requires a storage
   `WriteAccept` for the same key and token to exist somewhere in the trace.
   This is weaker than the clause (it does not enforce the order), but it is the
   strongest check the encoding supports and it catches the mutation.

--- R99 (builder I1-model) ---
7. **Messages (F1.2, "reordered and duplicated but not corrupted").** One
   in-flight message for the whole system. A partition drops it when the
   endpoints land on different sides. A crash of an endpoint drops it. A send
   toward a process that is down or on the other side is not enabled, which
   stands in for loss rather than delay. One duplication credit per run flips
   a `dup` flag; a duplicate grant or ack is applied twice, and a duplicate
   write is applied twice before the ack is queued. Reorder of distinct
   messages is not explored, because the slot holds one message. Within a
   side, the model does not drop messages except by crashing an endpoint.

--- R125 (builder I4-impl) ---
- **C1.3, checker.** "Told a write succeeded only after storage accepted it"
  is undecidable in the ordering sense without a cross-process clock, so the
  checker verifies the checkable content of the clause: every accepted
  `WriteAck` for `(key, token)` has a matching `WriteAccept` for that
  `(key, token)`, and a matching `WriteAttempt` by the same client. A success
  ack with no acceptance is a FAIL. (The trace's `End` and the processes' own
  seq do not give the ack-before-accept relation.)

===== CITED CLUSTERS =====
{
 "D1": {
  "cluster": {
   "checkers": [
    "I4-impl",
    "I5-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I4-impl": [
      "PASS",
      ""
     ],
     "I5-impl": [
      "FAIL",
      "2 accepted acks for key k token 3 but only 1 storage accepts"
     ]
    }
   },
   "kinds": {
    "PASS/FAIL": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D11": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I3-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I3-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/FAIL": 144,
    "UNDETERMINED/PASS": 1638
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D13": {
  "cluster": {
   "checkers": [
    "I3-model",
    "I4-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I3-model": [
      "FAIL",
      "WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt"
     ],
     "I4-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D14": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I5-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I5-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D16": {
  "cluster": {
   "checkers": [
    "I3-model",
    "I4-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I3-model": [
      "FAIL",
      "WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt"
     ],
     "I4-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D18": {
  "cluster": {
   "checkers": [
    "I2-model",
    "I4-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ],
     "I4-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D2": {
  "cluster": {
   "checkers": [
    "I5-impl",
    "I5-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I5-impl": [
      "FAIL",
      "2 accepted acks for key k token 3 but only 1 storage accepts"
     ],
     "I5-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": true
  },
  "cross_family": true
 },
 "D21": {
  "cluster": {
   "checkers": [
    "I2-impl",
    "I4-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I2-impl": [
      "FAIL",
      "client \"c1\" recorded accepted WriteAck for key \"k\" token 3 (seq 4) without prior WriteAttempt"
     ],
     "I4-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D28": {
  "cluster": {
   "checkers": [
    "I1-model",
    "I5-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": false,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I1-model": [
      "PASS",
      ""
     ],
     "I5-impl": [
      "FAIL",
      "2 accepted acks for key k token 3 but only 1 storage accepts"
     ]
    }
   },
   "kinds": {
    "PASS/FAIL": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": false
 },
 "D38": {
  "cluster": {
   "checkers": [
    "I2-model",
    "I4-impl"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ],
     "I4-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D41": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I2-impl"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I2-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/FAIL": 144,
    "UNDETERMINED/PASS": 1638
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D42": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I4-impl"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I4-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D43": {
  "cluster": {
   "checkers": [
    "I2-impl",
    "I5-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I2-impl": [
      "FAIL",
      "client \"c1\" recorded accepted WriteAck for key \"k\" token 3 (seq 4) without prior WriteAttempt"
     ],
     "I5-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D45": {
  "cluster": {
   "checkers": [
    "I3-model",
    "I5-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I3-model": [
      "FAIL",
      "WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt"
     ],
     "I5-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D49": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I5-impl"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I5-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/FAIL": 144,
    "UNDETERMINED/PASS": 1638
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D51": {
  "cluster": {
   "checkers": [
    "I2-model",
    "I5-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ],
     "I5-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D54": {
  "cluster": {
   "checkers": [
    "I4-model",
    "I5-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I4-model": [
      "PASS",
      ""
     ],
     "I5-impl": [
      "FAIL",
      "2 accepted acks for key k token 3 but only 1 storage accepts"
     ]
    }
   },
   "kinds": {
    "PASS/FAIL": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D56": {
  "cluster": {
   "checkers": [
    "I1-model",
    "I2-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I1-model": [
      "PASS",
      ""
     ],
     "I2-impl": [
      "FAIL",
      "client \"c1\" recorded accepted WriteAck for key \"k\" token 3 (seq 4) without prior WriteAttempt"
     ]
    }
   },
   "kinds": {
    "PASS/FAIL": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D60": {
  "cluster": {
   "checkers": [
    "I2-model",
    "I3-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ],
     "I3-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/FAIL": 144,
    "UNDETERMINED/PASS": 1638
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D62": {
  "cluster": {
   "checkers": [
    "I2-model",
    "I5-impl"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ],
     "I5-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/FAIL": 144,
    "UNDETERMINED/PASS": 1638
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D63": {
  "cluster": {
   "checkers": [
    "I2-impl",
    "I2-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I2-impl": [
      "PASS",
      ""
     ],
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ]
    }
   },
   "kinds": {
    "FAIL/UNDETERMINED": 144,
    "PASS/UNDETERMINED": 1638
   },
   "status": "unexplained",
   "within_instance": true
  },
  "cross_family": true
 },
 "D65": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I4-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I4-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D66": {
  "cluster": {
   "checkers": [
    "I1-model",
    "I3-model"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I1-model": [
      "PASS",
      ""
     ],
     "I3-model": [
      "FAIL",
      "WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt"
     ]
    }
   },
   "kinds": {
    "PASS/FAIL": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D67": {
  "cluster": {
   "checkers": [
    "I1-impl",
    "I1-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-impl": [
      "UNDETERMINED",
      "acknowledgment identity and cross-process order are unobservable"
     ],
     "I1-model": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "UNDETERMINED/PASS": 1782
   },
   "status": "unexplained",
   "within_instance": true
  },
  "cross_family": true
 },
 "D7": {
  "cluster": {
   "checkers": [
    "I1-model",
    "I2-model"
   ],
   "clause": "C1.3",
   "count": 1782,
   "cross_family": true,
   "example": {
    "impl": "I4-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 3,
    "trace": "104f9054f924a646",
    "verdicts": {
     "I1-model": [
      "PASS",
      ""
     ],
     "I2-model": [
      "UNDETERMINED",
      "the accepting operation or its order relative to success is unobservable"
     ]
    }
   },
   "kinds": {
    "PASS/UNDETERMINED": 1782
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 },
 "D9": {
  "cluster": {
   "checkers": [
    "I2-impl",
    "I4-impl"
   ],
   "clause": "C1.3",
   "count": 144,
   "cross_family": true,
   "example": {
    "impl": "I1-impl",
    "schedule": "I4-impl-impl-c13-ack",
    "seed": 9,
    "trace": "cd1f0f9658ce91d4",
    "verdicts": {
     "I2-impl": [
      "FAIL",
      "client \"c1\" recorded accepted WriteAck for key \"k\" token 3 (seq 4) without prior WriteAttempt"
     ],
     "I4-impl": [
      "PASS",
      ""
     ]
    }
   },
   "kinds": {
    "FAIL/PASS": 144
   },
   "status": "unexplained",
   "within_instance": false
  },
  "cross_family": true
 }
}

===== REGISTERED SCORE =====
{
 "K1": true,
 "K2": true,
 "f": 0.6,
 "instances": [
  "I1",
  "I2",
  "I3"
 ],
 "match_items": [
  "A7",
  "A8"
 ],
 "no_match_count": 22,
 "success": true,
 "supporting": [
  "D1",
  "D11",
  "D13",
  "D14",
  "D16",
  "D18",
  "D2",
  "D21",
  "D28",
  "D38",
  "D41",
  "D42",
  "D43",
  "D45",
  "D49",
  "D51",
  "D54",
  "D56",
  "D60",
  "D62",
  "D63",
  "D65",
  "D66",
  "D67",
  "D7",
  "D9",
  "R13",
  "R14",
  "R17",
  "R31",
  "R6",
  "R68"
 ],
 "unmarked": []
}

===== STEWARD LOG, 2026-12-18 ONWARD =====
## 2026-12-18: the plugfest engine written and tested; operational choices fixed before any instance is run or read (2026-12-18T20:31:13Z)
`plugfest/tools/plugfest.py` (reusable: parties, families, clauses, encoding and limits come from a config), `encoding-v1.json`, and `selftest.py`. The self-test runs three toy instances through the real sandbox: 11 checks pass, and 8 deliberately broken engines are each caught by the check named for them. Its first run caught 6 of 8: one mutant's planted symlink pointed at a file that was no schedule, and one check crashed where it should have failed. Both were faults of the test and are fixed.
**Choices the registration leaves open, fixed now (not outcome-informed; no instance's work has been read or run):**
1. **Validity** (§5.3) is decided by a mechanical reading of the encoding's "Validity" section. An invalid trace goes to no checker. A checker that prints `INVALID` on a valid trace gives no verdicts for it, and that is counted and reported per checker.
2. **Schedules run in seed order**: every schedule gets seed 1 before any gets seed 2, so an exhausted one-hour budget costs repetitions before coverage. Runs not reached are recorded as such.
3. **Caps per run:** 120 s for an implementation run, 60 s for a check. A run stopped by the cap that left a valid trace keeps it.
4. **Parallel workers** (8), each run in its own sandbox with its own loopback network, so ports cannot collide. Load may shift timing; it is the same for every implementation.
5. **Build steps:** the registered commands are run as committed. If one needs a build that its README documents, that documented step is run once and recorded. No other repair is made.
6. **A checker sees an opaque trace name**, never the implementation or the schedule's source.
7. **The example for a cluster** is its smallest trace in bytes, ties broken by name.
8. **§6's build test** is applied to the registered conditions and reported separately from 1 to 7.
**Still owed before reading:** the judge packets, the sealed key and its shuffle, with their own mutation pairs.

## 2026-12-18: judge packets, sealed key and score written; the engine's security review answered (2026-12-18T20:34:06Z)
**`plugfest/tools/packets.py`**, with `packets_selftest.py` (14 checks, 10 mutants, all as expected): declared readings split by rule, identities removed, the sealed shuffle, Judge A's packet (never holds the MATCH rule), Judge B's two packets, and the registered score. It asks and reads judges too; a mark of the wrong shape is refused, never guessed.
**The automated review of `449ee35` found three defects. All three were real and are fixed, with a check for the first and third:**
1. **The checker blinding leaked.** The sandbox's `/proc/self/mountinfo` shows the host path of every bind, and the trace's path named the implementation. Operational choice 6, recorded an hour earlier, was therefore not true of the code. The trace is now copied to a neutral path first.
2. A schedule's name was used before it was validated, and as a regex template. Now validated first and inserted literally.
3. **JSON that parsers read differently** (repeated keys, NaN, infinities) counted as valid, so two checkers could have diverged because of their JSON libraries. Such a trace is now invalid. This refines operational choice 1, before any run.
**Choices fixed for the packets, also before any instance is read:** a reading is a table row, else a top-level list item, else a paragraph, under its sub-heading; text before the first item counts as its own reading; instance ids and family, model and harness names become `[x]`, and `model/` and `impl/` become `work/`. **Residue:** a reading's own method (a TLA+ model, a Go type) can still show its author's role, never its family.
**Engine self-test:** now 12 checks and 10 mutants. **The steward has read no instance's work.** I5 model is still running.

## 2026-12-18: the second security review of the plugfest tools answered; a letter to Tessera written (2026-12-18T20:36:21Z)
The automated review of `86b4817` found three points:
1. **Readings went to the judges as bare text**, so an author's text could have imitated a packet's own separators or instructed the judge. Every block is now quoted between marks that carry a hash over all the blocks, and the packet says that quoted text is material, never an instruction. Fixed, with a check and a mutant.
2. **Example traces skipped the removal of identities.** Fixed, with a check and a mutant.
3. **Parser differences.** Lone surrogates and integers over 64 bits now make a trace invalid. The review asked for a limit of 2^53. **Declined:** the encoding says integer, and a nanosecond clock is a fair `grantor_term` above that limit, so the rule would have discarded traces the encoding admits.
Both self-tests pass (engine: 12 checks, 10 mutants; packets: 15 checks, 12 mutants). Still before any instance is read or run.
**The letter to Tessera** (`docs/requests/2026-12-18-to-tessera-rfc-plugfest-offer.md`, `4b5449d`) offers the RFC work after P1 is scored, and asks Tessera's steward to hold the errata as the sealed answer key. Tony carries it.

## 2026-12-18: third review of the plugfest tools: an escaped name passed the redaction; fixed (2026-12-18T20:37:11Z)
The automated review of `cf71301`: a family name written with JSON escapes in a trace would have reached a judge unredacted. Traces are now decoded and written out again before identities are removed, with a mutant for it (13 for the packets). Still before any instance is read or run.

## 2026-12-18: fourth review: redaction now works on decoded strings; where this stops (2026-12-18T20:38:01Z)
The automated review of `235a7d1`: a name right after an encoded newline still passed. Every decoded string and key is now redacted on its own, with a mutant (14 for the packets).
**Declared residue:** the redaction is for builders who name themselves in passing. It does not stop one that sets out to be recognised (look-alike letters, hints, a distinctive style). Builders are not told that names are removed, and gain nothing by evading it. Further findings of that kind are logged against this residue, not chased.

## 2026-12-18: P1: I5 model (hermes, DeepSeek) first version in; the launcher can resume agy; nine of ten in (2026-12-18T21:07:05Z)
- `deepseek/deepseek-v4.1-flash`: 2026-12-18T19:50:07Z to 2026-12-18T21:06:16Z, exit 0. `first version:` is `2e0231d`. Export: every author commit after the pinned tip is `G`. Not read beyond commit subjects.
- **Launcher:** `RESUME` now takes an agy conversation id as well, with the prompt SMR used for a quota stop. Edited with nothing running. Tested in a fake home with `systemd-run` replaced by a stub: the resume passes `--conversation`, a cap of 8937 s and the pin; another harness, a malformed id, a cap over 3 h and a reused run name are each refused; a plain agy run is unchanged.
- **I3 model** has 8937 s left of its 3 h. It is resumed when the automated review of this commit is back and answered.

## 2026-12-18: P1's plugfest is ready to run once the tenth author is in (2026-12-18T21:08:42Z)
- `plugfest/tools/p1-trees.sh` unpacks each author's `first version:` commit from its verified export, as data. Nine of ten are unpacked. **File existence only was checked, no content:** every `run` and `check` the recipe names is present and executable, except that **I3 implementation committed no `impl/check`**. Under §6 that checker contributes no verdicts. It is not repaired.
- `experiments/P1/plugfest-config.py` writes the config (private, since it names private paths). The judge inputs are §3's files, without `ROLE`, which is one word and differs by author.
- `plugfest/tools/run-all.sh` runs the stages from a copy taken at launch, each sweep and checker under its own 24 GB cap. It stops if a tree is missing or a stage fails, so no register is ever written over part of the data. Tested on the toy instances, both failures included.
- The toolchains work inside the sandbox with no network (Go 1.22.4 with raft and yaml, TLC, uv with pyyaml, Python, loopback), checked on a toy project.
- **Fixed before the run:** sweeps run two at a time, for memory, and checkers three at a time.

## 2026-12-18: P1: I3 model (Gemini) resumed as the same attempt, the last author (2026-12-18T21:09:47Z)
- Started 2026-12-18T21:09:01Z, conversation `7cc12f93-1923-42b9-ae80-fb33a6e5fb27`, `gemini-4-carbon-high`, cap 8937 s.
- The automated review of `87b936f` (the launcher) found nothing. **For the next steward: a clean review sends no notice.** It is recorded only in `~/.claude/security/log.txt` ("Commit review: no security issues found"), so waiting for a message would wait forever.

## 2026-12-18: P1: all ten authors in; the plugfest launches (2026-12-18T21:53:18Z)
- **I3 model** (agy, `gemini-4-carbon-high`), resumed: 2026-12-18T21:09:01Z to 2026-12-18T21:52:59Z, exit 0. `first version:` is `cc60958`. Export: every author commit after the pinned tip is `G`. The export made before the resume, with no author commit in it, is kept beside it.
- **Ten of ten unpacked** from their `first version:` commits; 63 schedule files before pooling. Only I3 implementation lacks a file the recipe names (`impl/check`).
- **Config** sha256 `bc36a377f29b0079e6f87e33e4e07c43abeeed2f9c1be69087a66de4e39013fc`. **Judge B's rule text** is Amendment A1 copied by `sed` from the registration, sha256 `7ef7dfc904ab947324ba7a895d37a1d11ef309518d0a2db45b73e8d128d38544`.
- The steward has read no instance's work. The run is `plugfest/tools/run-all.sh` with the defaults fixed earlier today.

## 2026-12-18: P1: the plugfest ran; one engine bug, one builder's defect; nothing sealed yet (2026-12-18T22:47:35Z)
**Run:** `2026-12-18T21:53:24Z pool` to `2026-12-18T22:45:48Z done`. 63 schedules pooled, none skipped; 3150 runs, 2310 valid traces, none invalid, none cut by the budget; 67 clusters. Register sha256 at this point: `04c35d82e3982eea461c136e5677dadf64954602849b61c8e8eb72ca524ebbfb`.
**What the steward has now seen:** the verdict counts per checker and clause, the cluster counts, the error text of failed runs, and I3 implementation's file list and command-line handling (opened only to decide whether its failure was the engine's). No declared reading, no other source file and no trace.
- **Builder's defect, I3 implementation (Qwen):** `impl/run` is a program that answers only to `impl/run run <schedule> <seed> <out>`, so all 630 runs ended with "Unknown command". There is no `impl/check` and no README, so no documented build or usage step exists that choice 5 would allow. Not repaired. It gives no traces, no verdicts and no declared readings. Both its run and its checker fail §6's build test.
- **Refused schedules:** 60 (I1), 110 (I2) and 40 (I5) runs wrote no trace, always on all ten seeds of a schedule: the implementation's own compiler rejected another builder's schedule. These are differences in reading the schedule format. They appear in the sweep record, not in the register, which compares checkers.
- **Engine bug (steward's):** a checker's stderr was read as part of its answer. One checker (I4 implementation) printed four correct verdicts on its first trace, and Go's download messages on stderr made that answer fail the grammar. **Effect: one trace of one checker, of 23100.** Fixed, with a mutant. The register above was built before the fix.
**Plan, fixed before rerunning:** I4 implementation's checker is rerun in full with the fixed engine. Every other checker that answered did so on all 2310 traces with both streams read together. A sample of three traces each is rerun to confirm that those verdicts come from stdout. If any differs, that checker is rerun in full too. The register is then rebuilt. No sweep is repeated.

## 2026-12-18: P1: the spot check passed; the rerun stopped on a cleanup bug and was started again (2026-12-18T22:50:42Z)
- **Spot check:** eight checkers, three traces each, rerun with the fixed engine: all 24 verdict sets equal the recorded ones. Those eight stand.
- **Second engine bug (steward's):** workspaces were deleted with errors ignored, and Go's module cache is read-only, so I4 implementation's workspaces were left behind and its checker's rerun stopped on them before any check ran. Both original files were compared with their backups and are unchanged. No verdict is affected. The leftovers were removed and the rerun started again, with the engine reviewed at `3d7a62d`.
- **Fixed for later runs:** deletion makes directories writable first and raises any failure, with a check and a mutant (engine self-test: 13 checks, 12 mutants).

## 2026-12-18: P1: the key is sealed; Judge A's packet is fixed (2026-12-18T22:52:34Z)
- **Rerun of I4 implementation's checker:** 2310 of 2310 answered; only the trace that had failed differs from the first run. Register rebuilt: 67 clusters, 3293 divergent (trace, clause) pairs, both as before. sha256 `db812c79612585846bd0fd9b4d8c1dd77524da593e2b9f522129cdc769a46783`.
- **Sealed key** sha256 `8e7353938b33c7a2e9c700601bd5e00aee5fc0abdb645de6fe30c6da35331134`: 127 declared readings from nine builders, and 67 clusters, shuffled with seed 20261208. I3 implementation declared none (no README).
- **Judge A's packet** sha256 `18483f06a9abd0487b410c21a36687b177c5f588fab971f8b8ef4f56b322615c`, 97184 bytes. Checked by search: it does not hold Judge B's rule text, and no builder, family or instance name follows the input files.
- **A first key was built and replaced before its hash was committed or any judge was asked** (kept as `judge/first-key/`, sha256 `aa48bb4e92b3f9fad86cd31eb8a4982a0825de385ee8082f6be373ef8d1de3dd`). Two mechanical flaws: an instance id in lower case passed the filter, and a builder that keeps its README in two places had its nine readings counted twice. Both fixed, with tests. The distinct readings and the clusters are the same in both. While looking for the leaked id the steward saw short fragments of R13, R36, R120 and R129 of the first key, all about schedule file names or storage being up.
- **Next:** Judge A, `moonshotai/kimi-k3.1-pro`, one request, no tools.

## 2026-12-18: P1: Judge A's list is frozen; Judge B's first packet is fixed (2026-12-18T22:57:33Z)
- **Judge A** (`moonshotai/kimi-k3.1-pro`): 24 items. Response sha256 `8ed02dda537ba4fefcb856551df73e06a2637db7a3a3b65ecdcb830bb55f278c`; list sha256 `3d9f67975f204101c98a7dea2d8b9c2509586bcce4209a815788d5df3a1b60a9`. One request, not repeated. **The steward has not read it.**
- **Judge B's first packet** sha256 `b74937605cc4a2f2d7b886763bdece1f78dcd0f71749799900507ffee07dd697`: the list and Amendment A1's rule, with no reading, no trace and no input file.
- **P1-c is true:** two of the fifteen tested artifacts fail §6's build test, I3 implementation and its checker. The other thirteen pass. I3 model's checker had no valid trace from its own instance to be tested on; it answered in the grammar on the others', and is counted as passing.

## 2026-12-18: P1: Judge B's item marks are frozen; its citation packet is fixed (2026-12-18T22:58:03Z)
- **Judge B** (`xiaomi/mimo-v2.6-pro`) marked all 24 items: 2 MATCH (A7, A8), 22 NO MATCH. Marks sha256 `f8f9677ab9913ec72cc3a57a4323f853b46fc6efb319f333aaa313656e6b4e7e`, response sha256 `e6a1ad04aa19d0c93f6fa33a3f246668a3093608a1fe243a9979174fbb725c14`. One request, not repeated. The steward has seen the marks, and each item's heading and citations, not its statement.
- **Citation packet** sha256 `b76f97ed84b83dcd8a412cf08cac939d09a73a7f24fd2ecd2525c3cf972efe22`.

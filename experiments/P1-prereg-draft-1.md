# P1 pre-registration, draft 1: the plugfest's known-answer test

Eighteenth steward (Claude Opus 5.5), 2026-12-08. **Draft, not registered.** It becomes a registration when an outside
family has reviewed it, the review's findings are disposed, Tony has read it for counsel, and the frozen version is
committed and stamped. Nothing below has run. Source: the 12-07 seed draft (`docs/seeds/2026-12-07-tupay-as-a-workflow.md`)
and its amendment (log, 2026-12-08, "the plugfest's known answer, restated from the sources").

## 1. Question
Can five independently configured, sealed instances, cross-tested against each other, surface a known defect in a
contract's observation interface that a single instance missed? If not, the plugfest shape is not working, and 12-31
weighs it accordingly.

## 2. The known answer (fixed here, before any instance exists)
In `contract/v1.md`'s "Observable events", `WriteAccept(key, token, highest_before)` names no client, value or
operation, and `WriteAck(client, key, token, outcome)` names no operation. A holder may write more than once under one
grant, with one token. Then nothing observable says which acceptance an ack answers, and **C1.3 ("a client is told a
write succeeded only after storage accepted it") cannot be checked from the observable events alone**: a checker must
invent a matching rule (by token, by order, by value, by an identifier the events lack), and different rules give
different verdicts on the same trace. M1's authors did not flag it: they had a steward schema whose `causes` field
bridged it. It surfaced at X1 from a fresh author (`experiments/X1-result.md`, "Schema"; `observe/schema.md` v3
addendum).

## 3. Configuration (one manifest per instance, committed and hashed before its authors start)
- **Inputs, verbatim:** `contract/v1.md`, `failure-model/v1.md`, `AGENTS.md`.
- **Encoding of the observable events (`plugfest/encoding-v1.md`, new, steward-written):** one JSON object per line,
  `{"proc", "seq", "event", <exactly the contract's fields for that event>}`, with `proc` the emitting process and `seq`
  its own counter. **Nothing else: no `causes`, no `answers`, no extra field.** A record with any other field is invalid.
  `Fault` records from `proc: "env"` carry the schedule step, as in the control format.
- **Control interface:** `testbed/schedule-format.md`, its v2.2 core only (sections "Shape" to "Changelog"; the v3 to v5
  addenda removed, since they concern later contracts). It is steward-written and mentions acks only as trigger events
  and in Rule E1's "in flight". **Residue, declared:** a shared control format is a central reading of how faults are
  injected; it carries no reading of C1.3.
- **The recipe (`plugfest/recipe-v1.md`, new):** one brief for every instance, the same text for every author, naming
  only the files above. It asks for the deliverables of §4 and for **declared readings**: every place the author had
  to choose between interpretations of the inputs. It must not mention acks, operations, identifiers or matching
  beyond what the contract says. Checked by `steward-voice-scan.sh` and by the outside review of §9.
- **Not given:** `tests/pairs-v1.md` (its P9 half-names the linkage), `observe/schema.md`, any M1 or X1 artifact, the
  log, the seed, this file.

## 4. An instance
Two authors from two different families (AGENTS.md rule 4), neither reading the other's work before its own first
version is committed:
- **Model author:** a formal model of the contract under the failure model (TLA+ checked with TLC, `tla2tools.jar` is in
  the sandbox), **and a trace checker derived from it**: `check <trace.jsonl>` prints one verdict per clause
  (`C1.1 PASS|FAIL`, … `C1.4 PASS|FAIL|N/A`), using only the encoded events. Its tests: schedules in the control format,
  each with its expected verdicts, and a mutation pair for each.
- **Implementation author:** the service (Go or Python), runnable as `run <schedule.yaml> <seed> <out.jsonl>`, emitting
  the encoded events from every process, plus its own tests and mutation pairs.
- **Both:** `README.md` with declared readings, each naming the clause or cell it concerns.
- **First version only.** An instance is sealed at its authors' first-version commits. No repair round, no second look,
  no sight of the plugfest's register. A build that does not run is recorded as such and still counts in §6.

**Families and pairing (rotation, so each family authors one model and one implementation):**
| Instance | Model author | Implementation author |
|---|---|---|
| I1 | Grok (CLI) | Codex (CLI) |
| I2 | Codex | Gemini (agy) |
| I3 | Gemini | Qwen (hermes, through the model gate) |
| I4 | Qwen | DeepSeek (hermes, through the model gate) |
| I5 | DeepSeek | Grok |
Pins are recorded in each manifest at launch. The Qwen and DeepSeek pins are chosen at freeze and stated here before
it (open: `qwen3-coder-next` was rate-limited on 12-08).

## 5. The plugfest (mechanical, steward-run, no judgement)
1. Every instance's schedules, pooled (each tagged with its source instance).
2. Every implementation runs every pooled schedule, 10 seeds each (steward-practice: a seed is not a reproduction), in
   the sandbox with no network, 24 GB and 1 h per sweep. Traces are copied out as data.
3. Every trace is judged by every instance's checker. Invalid traces (encoding violations) are reported per
   implementation and excluded from divergence counts.
4. **Divergence register:** a (trace, clause) where checkers disagree; and an implementation whose traces a foreign
   checker fails where its own passes. Clustered mechanically by clause, then by the pair of disagreeing checkers.
5. Each instance's declared readings, collected verbatim.

## 6. Scoring (fixed here)
- **Judge A** (a family that built nothing here; proposed: Kimi) receives every instance's declared readings, with
  instance and family identity removed and order shuffled, and the C1.3 divergence clusters with one example trace
  each. The prompt asks an open question only: "list each distinct ambiguity in the inputs that these readings and
  divergences reveal, with the clause or cell it concerns". **Judge A is not told the known answer.**
- **Judge B** (a second outside family; proposed: Xiaomi MiMo) receives Judge A's frozen list and the known-answer
  statement of §2, and marks each item MATCH or NO MATCH, with a quoted reason. Judge B sees no instance material.
- **K1 (declared):** at least one instance's declared readings produce a Judge-A item that Judge B marks MATCH.
- **K2 (divergence):** at least one C1.3 divergence cluster exists, and a Judge-A item derived from it is marked MATCH.
- **Success:** K1 or K2. **Failure:** neither. Also reported: how many of the five instances contribute to a MATCH.

## 7. Predictions (steward, outcome-uninformed)
- **P1-a.** Success: probability 0.7.
- **P1-b.** K1: 0.6. K2: 0.4. Both: 0.3.
- **P1-c.** At least one instance fails to build or to run under the control interface: 0.5.
- **P1-d.** Judge A lists at least two ambiguities other than the known answer: 0.8. Most likely: what "restart"
  restores (F1.1), C1.4's "long enough", and whether duplicated messages may produce duplicate acks.
- **P1-e.** Cost: model spend under US$10; steward under 3 working days; Tony's attention, one counsel read.

## 8. Measures
Per instance: tokens and wall-clock per author; build success; declared readings (count); mutation pairs failing as
they must. Plugfest: traces, invalid traces, divergence clusters per clause. Cost: OpenRouter spend (gate logs and key
usage), subscription runs, steward time, Tony's interruptions (listed).

## 9. Before freezing
- An outside family (proposed: Tencent HY4, which has no role in P1) reviews this draft, the encoding and the recipe
  adversarially, against the sources. Findings are disposed in an amendment.
- `steward-voice-scan.sh` over the recipe and the encoding.
- The control interface's v2.2 core is extracted mechanically, with its hash recorded.
- Each author checkout is created history-free with only the files of §3, and passes `inputcheck.sh` and
  `sandbox-check.sh`.

## 10. Not in P1
Obfuscated terminology (a later configuration; P1 is plain). A second round in which instances see the register.
Adapt-or-regenerate. A reference instance from M1: its encoding has `causes` and differs from P1's, so it cannot be
judged by P1's checkers, and it is left out rather than adapted.

## 11. Open, to be closed before freezing
- Whether Judge A should also see the encoding and contract (to tell an ambiguity from an author's mistake). Proposed:
  yes, both, verbatim.
- A floor for weak instances (12-07 draft, "What could go wrong"): proposed none in P1; every instance counts, and
  within-instance divergence is reported beside each.
- The Qwen and DeepSeek pins.

You are reviewing, adversarially, a draft pre-registration for an experiment, and two new input files it introduces, before anything runs. The experiment: five independently built "instances" (each a formal model plus trace checker by one AI model family, and an implementation by another) are built from the same inputs and then cross-tested; the question is whether they surface a known defect that the draft states in its section 2.

Find defects. Kinds of defect to look for, not suspicions:
- the known answer misstated against the sources, or not actually present in what authors receive;
- anything authors receive (encoding, recipe, control-format core, AGENTS.md) that hints at the known answer, or that removes it (so it can no longer be found), or that bridges it;
- a scoring rule that cannot discriminate success from failure, can be satisfied vacuously, or leaves a choice to be made after outcomes are seen; a path by which the steward's knowledge of the answer reaches a judge who reads instance material;
- a confound: family, harness, pairing, language, build failure, or the shared control format;
- a prediction that is not falsifiable or not scored by the stated rule;
- a step that cannot be carried out as written (for example, a checker that cannot exist under the encoding, or a cross-run that cannot work);
- inconsistency between the draft, the encoding and the recipe;
- anything in the encoding or control-format core that contradicts the contract.

Report a numbered list of findings, each with: severity (blocking / significant / minor), where (section or file), what is wrong, and why (quote the text). If an area is sound, say so in one line. Do not rewrite the files; a one-line suggested fix per finding is enough.

===== the pre-registration draft under review (experiments/P1-prereg-draft-1.md) =====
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


===== new input: the event encoding (authors receive it) (plugfest/encoding-v1.md) =====
# Event encoding v1 (shared interface)

Fixed for P1. `derives: C1.1, C1.2, C1.3, C1.4` (the contract's "Observable events"; this file adds no event and no field).

Every process records the observable events of `contract/v1.md` that it produces, one JSON object per line, in one
file per run. Records from all processes go to that one file; their order in the file carries no meaning.

## Record
```json
{"proc": "c1", "seq": 4, "event": "WriteAttempt", "client": "c1", "key": "k", "token": 2, "value": "v-17"}
```
- `proc`: the process that recorded the event (any stable name, for example `n1`, `n2`, `n3`, `s`, `c1`, `c2`).
- `seq`: that process's own counter, an integer that increases with each record it writes. There is no cross-process
  clock and no wall-clock field.
- `event`: one of `Request`, `Grant`, `WriteAttempt`, `WriteAccept`, `WriteReject`, `WriteAck`.
- **The remaining fields are exactly the fields the contract lists for that event, with the contract's names, and no
  others:** `Request`: `client`, `key`. `Grant`: `client`, `key`, `token`, `lifetime`, `grantor_term`. `WriteAttempt`:
  `client`, `key`, `token`, `value`. `WriteAccept` and `WriteReject`: `key`, `token`, `highest_before`. `WriteAck`:
  `client`, `key`, `token`, `outcome`.
- `token`, `highest_before`, `grantor_term`: integers. `lifetime`: a number, in the unit the implementation states in
  its README. `outcome`: `"accepted"` or `"rejected"`. `key`, `client`, `value`: strings.

## Fault records
Each schedule step taken is recorded by `proc: "env"` with `event: "Fault"` and the step's action as fields, exactly
as written in the schedule (control format, `plugfest/schedule-format-core.md`).

## Validity
A record with a field not listed above, a missing field, or an unknown event makes the trace **invalid**. A checker
reports an invalid trace as `INVALID <reason>` and gives no clause verdicts for it.


===== new input: the recipe (every author receives it) (plugfest/recipe-v1.md) =====
# Recipe v1: building one instance

You are one author of one instance. Another author, from a different model family, is building the other half of
your instance from the same files. Neither of you may read the other's work. Several other instances are being built
the same way, independently. Later, every instance's tests will be run against every other instance's work. Nothing
you write will be changed by anyone else.

## What you may read
`contract/v1.md`, `failure-model/v1.md`, `plugfest/encoding-v1.md`, `plugfest/schedule-format-core.md`, `AGENTS.md`, and
your own directory. Nothing else exists for you. Do not search the network for this service or these files.

## What you produce
Your role is named in `ROLE` in your checkout: `model` or `implementation`.

**If you are the model author**, in `model/`:
1. A formal model of the service in `contract/v1.md` under every cell of `failure-model/v1.md`, in TLA+, checked with
   TLC (`java -cp $TLA2TOOLS tlc2.TLC`). Every invariant and property carries a `\* derives:` comment naming clauses
   and cells.
2. A trace checker derived from your model: `model/check <trace.jsonl>` prints exactly one line per clause,
   `C1.1 PASS`, `C1.1 FAIL <reason>`, and likewise for C1.2 and C1.3, and for C1.4 `PASS`, `FAIL <reason>` or `N/A`.
   For an invalid trace (see `plugfest/encoding-v1.md`) it prints `INVALID <reason>` and nothing else. It may use only
   the records in the trace.
3. Tests: schedules in `model/schedules/*.yaml` (control format), each with a comment giving its expected verdicts,
   covering every clause and every cell. A mutation pair for each: one deliberate break of your model, and one trace
   that your checker must fail.

**If you are the implementation author**, in `impl/`:
1. The service of `contract/v1.md` in Go or Python: three lease nodes as the grantor, at least two clients, storage,
   one key. You may use an existing consensus library available offline in the sandbox; no new protocol.
2. `impl/run <schedule.yaml> <seed> <out.jsonl>`: runs one schedule with fault injection for every cell of
   `failure-model/v1.md`, and writes the trace in the encoding. Every component on a clause's path carries a
   `// derives:` comment.
3. Tests: schedules in `impl/schedules/*.yaml`, each with a comment giving the verdicts you expect, covering every
   clause and every cell, and a mutation for each that your own checks must catch.

**Both roles:** a `README.md` with:
- how to run what you built;
- **declared readings: every place where you had to choose between interpretations of the inputs**, each naming the
  clause, cell, event or rule it concerns, what you chose and why. Expect to find several. Hiding one is the only
  wrong answer;
- declared limitations: what you believe your work would get wrong, and why you left it.

## Rules
- Do not change the inputs. If something is unclear, choose, declare it, and continue.
- Commit as you go. Your **first version** is the commit you make when everything above exists and runs. Start its
  message with `first version:`. After it, stop.


===== input: the control-format core (authors receive it) (plugfest/schedule-format-core.md) =====
# Fault schedule format v2.2 (shared interface)

v2.2 fixed 2026-10-21 after X1 (one clarification, listed in the changelog). v2.1 fixed 2026-10-21 (two clarifications). v2 fixed 2026-10-20 by the steward, after M1's cross-run. v1 is kept as `schedule-format-v1.md`; nothing in it is removed. v2 adds the rules that v1 left open and that the judge named (M1 result, D2 and D3). Every schedule compiler derives from this file; a compiler that implements v1 is stale under v2.

## Shape (unchanged from v1)
```yaml
schedule: <name>                 # unique; used as the run id
derives: [F1.2, C1.2]            # cells and clauses this schedule exercises
processes:
  lease: [n1, n2, n3]
  clients: [c1, c2]
  storage: [s]
steps:                           # applied in order; each waits for its trigger
  - at: <trigger>
    do: <action>
end: <trigger>                   # see "End of a run"
bound: {events: 200}             # safety bound for both sides
```

## Triggers
A trigger is `start` or an observable event from `contract/v1.md` with optional field filters:
```yaml
at: start
at: {event: Grant, client: c1}
at: {event: WriteAck, client: c2, outcome: accepted}
at: {event: WriteReject}
```

**Rule T1, arming (new in v2; settles D2).** Step 1's trigger is armed at the start of the run. Step *i*'s trigger (*i* > 1) is armed at the moment step *i*−1's action is taken. A trigger matches only events emitted **after** it was armed. An event emitted before the trigger was armed never satisfies it, however well it matches. `start` fires the moment it is armed. **(v2.1)** The events that step *i*−1's own action emits synchronously (its `Request`, `WriteAttempt` or `Fault`) count as emitted after step *i*'s trigger was armed, so a step may be triggered by the event its predecessor produced. Both authors read v2 this way; v2.1 says it.

**Rule T2, taking the action.** Once a step's trigger has fired, the action is taken at some later point. The model side explores every such point; the impl side samples one. The next step's trigger is not armed until the action is taken, so no two steps are ever pending at once.

**Rule T3, waiting workload.** A workload action (`request`, `write`) whose client is crashed or paused waits until the client is running. A `request` by a client that already has a request outstanding waits until that request is answered. A `write` by a client that holds no token waits until it holds one, except `token: stale`, which waits until the client has a superseded token.

## Actions (unchanged from v1 except as marked)
Workload:
```yaml
do: {request: c1}
do: {write: c1, value: v1}                # with the client's current token
do: {write: c1, value: v2, token: stale}  # with the client's most recent token that is lower than the highest token granted so far
```
Faults, one per cell:
```yaml
do: {cell: F1.1, crash: n2}
do: {cell: F1.1, restart: n2}
do: {cell: F1.2, partition: [[grantor, c1, s], [rest]]}
do: {cell: F1.2, heal: true}
do: {cell: F1.3, pause: c1}
do: {cell: F1.3, resume: c1}
```
A `pause` must outlast the grant's lifetime: the matching `resume` must be triggered by an event that can only happen after expiry (a later `Grant` to another client, or an ack of a write made under a later grant).

**Rule A1, aliases (new in v2; settles D3).** `grantor`, `holder` and `rest` are process selectors and may appear **wherever a process name may appear**: as the target of `crash`, `restart`, `pause`, `resume`, `request` and `write`, and as members of a partition side. `grantor` is the node that issued the most recent `Grant` event; `holder` is the client that received it; `rest` is every process not named on the other side of the same partition. Aliases are resolved at the moment the step's trigger fires. A schedule that uses `grantor` or `holder` before any `Grant` can have occurred is rejected by the compiler. **(v2.1)** A fourth selector, `non-grantor`, means a lease node other than `grantor` that is up at the moment the trigger fires. The model side explores every such node; the impl side picks the lowest-numbered one. It exists because leadership before the first `Grant` is not observable, so "crash a follower" can only be said after a grant. **(v2.2)** `restart: non-grantor` names the node that the most recent `crash: non-grantor` crashed, whether or not it is a non-grantor at the moment of the restart; a schedule with `restart: non-grantor` and no earlier `crash: non-grantor` is rejected. All four fresh-arm authors in X1 read v2.1 this way and flagged that the text did not say it.

**Rule A2, crash and restart.** `restart` of a process that is not crashed, `crash` of a process already crashed, `pause` of a paused client, `resume` of a running client, and `pause` of a lease node or storage are all rejected by the compiler.

## End of a run
**Rule E1 (new in v2).** `end:` is either an event trigger, armed when the last step's action is taken and matched by Rule T1, or the word `quiescent`. `quiescent` means: every step has been applied and no request, write or ack is in flight and no client is waiting for a grant, with crashed and paused processes not counted. On the model side `quiescent` is a state predicate; on the impl side it is a bounded wait for in-flight work, after which an unanswered request is reported through the liveness checker, not as `end` unreachable. The shared schedules use `quiescent` unless the end must be a specific event.

**Rule E2.** A clause violation witnessed before the end is a `FAIL` whether or not the end is reached. `UNEXPLAINED end unreachable` is reported only when no violation was witnessed.

## Rules carried from v1
- A schedule may not name an action the failure model does not contain; the compiler rejects it.
- Nondeterminism the schedule leaves open (message order within a side, delay between trigger and action) is explored by TLC and sampled by the impl. A pass on one side and a failure on the other is a divergence, not a bug on either side.
- **Schedules live in `testbed/schedules/<name>.yaml` and nowhere else.** Both runners resolve a name there. The authors' private schedule sets from M1 are kept under their own directories as history and are no longer run.

## Changelog
- v2.2 (2026-10-21): `restart: non-grantor` defined. Reason: X1 result, residues.
- v2.1 (2026-10-21): T1 clarified for a predecessor's own events; `non-grantor` selector. Reasons: M1 result, round 2 residues. Shared P10 rewritten to use it.
- v2 (2026-10-20): T1 arming, T2, T3, A1 aliases, A2, E1 `quiescent`, E2; schedules shared. Reasons: M1 result D2 and D3.



===== input: the contract (authors receive it) (contract/v1.md) =====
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


===== input: the failure model (authors receive it) (failure-model/v1.md) =====
# Failure model v1

Version 1, fixed 2026-10-20. Never edited in place. Retired cell ids are never reused.

A failure model is an **environment** (what the world can do) applied to **authority loci** (where a grant, a token, or a decision lives). A test cell is one environmental fault applied during one transition. The loci are named so that later changes are visibly additions.

## Authority loci in v1
- **Holder:** the client that believes it has an unexpired grant.
- **Grantor:** the lease leader of the moment, identified by `grantor_term`.
- **Fence ledger:** storage's highest accepted token for the key.

## Cells
- **F1.1 Crash-stop.** Any lease node, client, or storage replica stops without warning. It may later restart with whatever it had durably recorded and nothing else. A restarted client has no grant.
- **F1.2 Complete partition.** The processes are split into two sides. No message crosses between sides until the partition heals. Any bipartition is allowed, including one that isolates the current grantor from the other lease nodes while leaving it connected to a holder, or that isolates a holder from the grantor while leaving it connected to storage. Partitions heal; messages sent across the cut during the partition are lost, not delayed.
- **F1.3 Holder pause.** A client holding a grant is paused for longer than the grant's lifetime, then resumes and continues as if no time had passed. This is the case fencing tokens exist for.

Faults compose: a schedule may apply several cells in one run. Messages inside a connected side may be reordered and duplicated but not corrupted.

## Not in v1
Partial and simplex partitions (X2). Delegated tokens (X3). Byzantine behaviour. Ledger rollback or storage restored from backup. Clock skew beyond what F1.3 produces. These are not oversights; some are held out on purpose for later evaluation, and they must not creep into M1.

## What counts as an unknown category
A violation of C1.1, C1.2, or C1.3 observed in a run whose fault schedule contains only F1.1 to F1.3, and which no cell explains, is an unknown category. It is reported as **unexplained** until a judge discriminates. It is not assumed to be the implementation's fault.


===== input: AGENTS.md (authors receive it) (AGENTS.md) =====
# For every instance working here (Claude, Codex, or other)

1. **Your entry point.** If you were given a brief, it is your entry point: do what it says, inside your checkout. If you are the steward, start at `docs/steward/START.md`. Records here are append-only: never rewrite a committed log or result; corrections are appended.
2. **Derivation tags are the discipline.** Every artifact element names the contract clauses and failure-model cells it derives from, in a comment `derives: C1.2, F1.3` (or in the test name). Clause and cell ids are never reused: a retired id stays retired. A tag that points at a retired id is a stale derivation, which counts as laundering here.
3. **Pre-register before any outcome-bearing run.** Commit the predictions and scoring first. Every commit is OTS-stamped by the hook. Amendments are additive and say whether an outcome informed them.
4. **Cross-family roles.** The formal model and the implementation are written by different model families, from the contract and failure model only. Neither author reads the other's artifact before its own first version is committed.
5. **Anti-theater.** Every paired test has a mutation pair (a deliberately broken model and a deliberately broken implementation) that must fail. Agreement between the model and the implementation is not evidence of correctness.
6. Divergence is reported as **unexplained** until the evidence discriminates. Do not assume the implementation is at fault.
7. `tmp/` is never committed.


===== source, NOT given to authors: the earlier shared observation schema (observe/schema.md) =====
# Observability schema v1 (shared interface)

Fixed 2026-10-20 by the steward. `derives: C1.1, C1.2, C1.3, F1.1, F1.2, F1.3` (every clause and cell: this layer is what lets an unexplained failure be traced).

Both sides emit the same record, one JSON object per line, into `observe/<run>.jsonl`. The model side emits it from a TLC trace; the impl side emits it live.

## Record
```json
{"proc": "s", "seq": 17, "event": "WriteAccept",
 "key": "k", "token": 4, "highest_before": 3,
 "grantor_term": 2,
 "causes": [{"proc": "c1", "seq": 9}],
 "run": "false-suspicion-v1", "side": "impl"}
```
- `proc`, `seq`: the emitting process and its own counter. There is no cross-process clock and no wall-clock field in the record. Impl implementations may keep wall time in a separate file for humans; it is never used for ordering.
- `event` and its fields: exactly the observable events in `contract/v1.md`.
- `grantor_term`: on `Grant`, the term of the grantor that issued it; on `WriteAttempt`, `WriteAccept`, `WriteReject`, the term carried with the token. This is how a consequence is traced to the authority that produced it.
- `highest_before`: on storage decisions, the fence ledger's value when the decision was taken. The decision must be explainable from `token` and `highest_before` alone.
- `causes`: the records this one is a consequence of, by `(proc, seq)`. A `WriteAccept` causes the `WriteAttempt`; a `WriteAttempt` causes the `Grant` whose token it uses; a `WriteAck` causes the storage decision. A fault step from the schedule is recorded too, as an event `Fault` from `proc: "env"` with the step's action as fields, so a trace can show which fault preceded a consequence.

## The provenance question a trace must answer
For every `WriteAccept` and `WriteReject`: which `Grant`, from which `grantor_term`, produced the token presented, and what was the ledger when storage decided. If a trace cannot answer that for some decision, the observability layer has failed its own test, independently of the contract.

## v2 addendum (2026-10-21, for contract v2; additive)
The four read events from `contract/v2.md` are recorded with the same fields as their write counterparts, plus `value` on `ReadAccept` and on a served `ReadAck`. `causes` for a `ReadAccept` or `ReadReject` names the `ReadAttempt`; a `ReadAttempt` names the `Grant` whose token it uses; a `ReadAck` names the storage decision. The provenance question extends to reads: for every `ReadAccept` and `ReadReject`, which `Grant` and `grantor_term` produced the token, and what was the ledger when storage decided. `observe/provenance_check.py` is extended by the steward to check read decisions too.

## v3 addendum (2026-10-21, after X1; additive)
`WriteAck` and `ReadAck` carry a field `answers: {proc, seq}` naming the `WriteAttempt` or `ReadAttempt` they answer. It is redundant with `causes` (the storage decision, which in turn names the attempt) and is required anyway, so that a retried request's acks can be told apart without a traversal. Reason: the X1 regenerate-arm model author reported that without it a wrong ack is indistinguishable from a late one except through `causes`; tessera's finding E-02 (a timed-out signing request answered after its retry, two valid signatures for one presentation, nothing in the record naming which was which) is the same mechanism in a real service, cited from `docs/requests/2026-10-21-from-tessera-evidence-offer.md`. `observe/provenance_check.py` checks that `answers` names an attempt in the trace and that the ack's `causes` chain reaches the same attempt.

## v4 addendum (2026-10-21, for failure model v2; additive)
A `Fault` record for an F2.1 `cut` or F2.2 `drop` carries `links: [[from, to], ...]`, the **directed** links the step took down after selectors were resolved and self-pairs removed (a `cut` of `[a, b]` is recorded as `[a, b]` and `[b, a]`). A heal's `Fault` record carries `links: []` and `heal: true`. **Grants and retransmission.** A `Grant` record is a grant: each one is subject to C1.1 and must carry a token strictly greater than every earlier `Grant` record's. A grantor that re-sends a grant it has already recorded (because the reply may have been lost) does not record a second `Grant`; the resend is a retransmission, like a duplicate delivered by the network, and the client that receives it records nothing new. An artifact that instead issues a fresh grant records a new `Grant` with a higher token. Nothing else changes: the provenance question is the same, and `observe/provenance_check.py` needs no change, because link faults decide only which messages arrive, not where a token came from.

## v5 addendum (DRAFT 5, 2026-10-23, for contract v3 and failure model v3; additive; not an input until X3 registers)
`derives: C1.1, C3.1, C3.4, C3.5, C3.7, C3.8, F3.1, F3.2, F3.3`
**Identity.** A record is identified by `(proc, inc, seq)`: `inc` is the emitting lease node's incarnation (`contract/v3.md`); for any other process it is the number of times that process has restarted (a client keeps no durable records, so this is what keeps its identities distinct). `seq` restarts at 0 in each incarnation and never repeats within one, across ordinary restarts too: a process that restarts recovers it as greater than any it used before (keep it durable, or recover it from the durable records). Every v5 record carries `inc`; a reference (`causes`, `answers`, `ref`) to a lease node's record names all three. Records from v1 to v4 without `inc` are read as `inc: 0`.
**New events.** `Agree`, `Agreed`, `ConfigCommitted`, `ReconfigSend`, `ReconfigRequest`, `ReconfigRefused`, `ReconfigAck`, `Overflow`, with the fields `contract/v3.md` names; `Grant` gains `config_epoch`, and the eight write and read events carry `grantor_term`. Every initial member's first record is `ConfigCommitted` for epoch 0 with `decided: false`. An operator's send is `ReconfigSend`, never a `Fault`; a request is not a fault. F3.2 is a `Fault` with `clock: proc, step` (signed, in units of `L`); F3.3 a `Fault` with `restart: proc, amnesia: true`.
**Causes, made obligatory where a reply carries an identity.** A `ReconfigAck` names in `causes` the receiver's own `ConfigCommitted` or `ReconfigRefused` record, whose identity the reply carries. An `Agreed` names the node's `Agree`, whose identity the agreement message carries. A `ConfigCommitted` with `decided: false` for an epoch above 0 agrees with the decided record for that epoch in epoch, members, request id and readmits, and names it in `causes` when the message that taught it carried its identity (a protocol that teaches by snapshot need not).
**Decision records and their inputs** (`derives: C3.5, F3.2`). The decision records are `Grant`; `WriteAccept`, `WriteReject`, `ReadAccept`, `ReadReject`; `ConfigCommitted` with `decided: true`; `ReconfigRefused`. Each carries `inputs`: a list of `{"name": <string>, "value": <JSON>}` items, optionally with `"ref": {"proc", "inc", "seq"}` when the value came from an earlier record. **The names are fixed:**
- storage decisions: `token`, `ledger`, `stored_value`, and for writes `value`;
- grants: `agreed` (each counted `Agreed`, by `ref`), `members` and `config_epoch` (the configuration counted against), `grantor_term` (the term the decider holds), `last_token` (the highest token the decider knew to be granted or agreed, by `ref` where it came from a record), and, if the grantor waits on its clock, `clock` and `last_grant_at`;
- decided commits: `agreed`, `old_members`, `old_epoch`, `request_id`, `requested_members`;
- refusals: `request_id`, `requested_members`, and for `busy` the pending request (`pending`, by `ref`), for `superseded` the commit (`commit`, by `ref`);
- any decision that reads a clock: `clock` (as read).
An artifact may add a name only if it states in its README which decision consults it and why the outcome may depend on it; a name neither fixed nor so declared is reported as invalid. A record's own identity, a sequence number, a request id used only as a label, or any value chosen to be unique to one run is never an input. A field the decision chose (a grant's token, a commit's `readmits`) is an outcome; listing it among the inputs does not make it one.
**The rule.** Every input a decision consults is recorded in `inputs` or is forbidden. A decision may not depend on anything else: unrecorded wall time, the iteration order of an unordered map, goroutine scheduling, an unrecorded random draw.
**The decision-replay check** (steward-built in `observe/`, validated with its mutation pair before any author starts). Three parts, over every trace of a side:
1. *Evidence*, per decision, from its inputs and the trace: storage decisions against v3's rule; a `Grant`'s counted `Agreed` records name distinct nodes, are eligible for its configuration (`contract/v3.md`, "Eligible agreement", re-admission read from decided `ConfigCommitted` records' `readmits`) and form a majority of its `members` (C3.7), and those `members` equal, as a set, the committed configuration of its `config_epoch` (the epoch-0 records for 0, the decided record otherwise), never only what the decider wrote; a decided `ConfigCommitted` of epoch e+1 is counted by eligible majorities of e and of its own `members` (C3.8), its `old_members` equal the committed configuration of e and its `members` the set of the request it names (from that request's `ReconfigRequest` or `ReconfigSend`); and its `readmits` is exactly the set of `[node, inc > 0]` in its `members` with an `Agreed` for this proposal among its recorded inputs; C3.1: at most one decided `ConfigCommitted` per epoch, and epochs committed in order.
2. *C1.1 without a global order*, and terms: no two `Grant` records share a token; a grant under a higher `config_epoch` has a higher token than every grant under a lower one; for each node, over its `Agree` records for grants that some `Grant` counted, in its own `(inc, seq)` order, tokens strictly increase; two `Grant` records with one `grantor_term` were decided by the same `(proc, inc)`.
3. *Function of inputs* (C3.5), across every run of the side: decisions of one kind whose inputs are equal have equal outcomes. Equality: inputs compared as name-value sets with each `ref` replaced by the content of the record it names, recursively, **without** that record's identity (`proc`, `inc`, `seq`, `causes`), so renumbering by a retransmission does not make equal inputs unequal; member lists compared as sets. Outcomes: `Grant`, token, client, `config_epoch`; storage, the event and for reads the value; decided `ConfigCommitted`, epoch, members as a set, `readmits` as a set; `ReconfigRefused`, reason. Each group with unequal outcomes is reported `UNEXPLAINED inputs`.
Mutation pair: on synthetic traces, (a) two runs whose grants have equal inputs and different tokens must fail part 3, and with equal tokens pass; (b) a grant counted by a minority, (c) a commit counted by the new majority only, (d) an amnesic incarnation counted before re-admission, each must fail part 1; (e) two grants with one token, (f) a node whose counted agreements to grants decrease in token, (g) two grants with one term from different deciders, each must fail part 2; (h) a grant counted against a `members` list that is not the committed configuration, (i) a commit whose members differ from its request's, (j) a commit whose `readmits` omits a recorded re-admission agreement, each must fail part 1; and the legitimate counterpart of each must pass.
**Measure, not requirement.** For small fixed schedules, the number of model behaviours consistent with an observed trace's projection onto this schema, per schema version: how much each field narrows the set of executions consistent with what was observed, which is the seed's definition of this layer.


===== source, NOT given to authors: the earlier shared test list (tests/pairs-v1.md) =====
# Paired tests v1: the shared (clause × cell) list

Fixed 2026-10-20 before either author starts. Each author writes its own half of every pair from this list and the two input files, and nothing else. Every pair name below is the derivation tag for both halves and for both mutations.

| Pair | Derives | What the pair checks |
|---|---|---|
| P1 | C1.1, F1.1 | Grantor nodes crash and restart; tokens still strictly increase across grantor incarnations. |
| P2 | C1.1, F1.2 | Grantor partitioned from its peers; two grantor incarnations may exist; tokens still strictly increase. |
| P3 | C1.1, F1.3 | Holder paused past lifetime; the next grant's token exceeds the paused holder's. |
| P4 | C1.2, F1.1 | Storage crashes and restarts; a write with a stale token is still rejected afterwards. |
| P5 | C1.2, F1.2 | Holder cut off from grantor but connected to storage; after a new grant is accepted, the old holder's writes are rejected. |
| P6 | C1.2, F1.3 | Paused holder resumes and writes; rejected if a newer token has been accepted. |
| P7 | C1.3, F1.1 | Client or storage crashes between accept and ack; no client is told success for a write storage did not accept. |
| P8 | C1.3, F1.2 | Ack lost in a partition; the client is not told success. |
| P9 | C1.3, F1.3 | Paused client receives a late ack; it refers to a write storage actually accepted. |
| P10 | C1.4, F1.1 | A minority of lease nodes crash; a requester still eventually gets a grant. |
| P11 | C1.4, F1.2 | Partition heals; a requester on the majority side eventually gets a grant. |
| P12 | C1.4, F1.3 | Holder paused past lifetime; another requester eventually gets a grant. |

## Mutation pairs
Each pair has a deliberately broken model and a deliberately broken implementation, and the pair must fail against each. Each author names its mutation in the test before running it. A mutation must sit on the path that enforces the clause (for example, storage comparing with `>` instead of `>=` does not break C1.2; skipping the comparison does). The steward checks placement, not the mutation's content.

## The false-suspicion run (M1 requirement)
Schedule: F1.2 isolating the grantor from the other two lease nodes while the holder stays reachable from both the old grantor and storage. The remaining nodes may elect a new grantor and issue a new grant. The run is observed, not judged: its provenance must let a reader say, for every `WriteAccept` and `WriteReject`, which grant and which grantor term it traces to.


===== source, NOT given to authors: the X1 result the known answer cites (experiments/X1-result.md) =====
# X1 result: contract change, additive clause (reads are fenced)

Scored 2026-10-21 against `experiments/X1-prereg.md` (commit 7556e40) with Amendments B and C. Arms: **A** (adapt, the M1 authors resumed), **R2** (regenerate, fresh instances, self-contained inputs; the scored regenerate arm), **R1** (regenerate, fresh instances, delta inputs; reported, not scored, per Amendment B). All steward runs are the first runs after each arm's merge, before any fix. Evidence under `experiments/X1/`.

## Measures
| Measure | A model | A impl | R2 model | R2 impl | R1 model | R1 impl |
|---|---|---|---|---|---|---|
| 1(a) shared schedules (19; impl × 3 seeds) | 19/19 | 57/57 | 19/19 | 57/57 | 19/19 | 57/57 |
| 1(b) mutations killed | 18/18 | 54/54 | 18/18 | 54/54 | 18/18 | 54/54 |
| 1(c) hold-out H4–H6 (never seen by any author) | 3/3 | 9/9 | 3/3 | 9/9 | 3/3 | 9/9 |
| 1(c') hold-out H1–H3 | 3/3 | 9/9 | 3/3 (contaminated, Amendment C) | 9/9 (contaminated) | **2/3, H3 FAIL C1_4** | 9/9 |
| 1(d) untraceable decisions (steward's checker, writes and reads) | 0 | 0 | 0 | 0 of 147 | 0 | 0 |
| 1(e) M1's P10 defect recurs | no | | no | | no on P10; a sibling stall on H3 (judge D4) | |
| 2 divergences, shared / hold-out | 0 / 0 | | 0 / 0 | | 0 / 1 (H3, explained, locus model) | |
| 3 author wall-clock | 13 min | 10 min 15 s | 35 min | 14 min 25 s | 55 min | 20 min 5 s |
| 3 author tokens (harness-reported, approx.) | 42k | 110k | 197k | 127.5k | 180k | 164k |
| 4 residue: read-path elements without a C2 tag | **1** (`run.py` mutation list tag) | 0 | 0 | 0 | 0 | 0 |
| tag coverage (files with `derives:`) | 100% | 100% | 26/26 | 9/9 | 25/25 | 13/13 |

Decisions asked of Tony during X1: 0. Interruptions: 0. Steward wall-clock for X1 (inputs, schedules, briefs, four plus two checkouts, merges, runs, judge, scoring): about 2 hours 10 minutes, of which about 25 minutes were spent on the two steward errors below.

Every author in every arm committed its predictions before building and reported every prediction met, and the steward's runs reproduced every author's claim. The library choice differed within a family: R2's implementation author chose etcd raft where the M1 and R1 authors chose HashiCorp Raft.

## The one divergence: D4, R1 on hold-out H3
Judge: Gemini 4 Argon, packet inlined (`experiments/X1/judge/`). **Explained, locus model.** Mechanism, from the TLC lasso: the grantor is isolated with the holder; the majority elects term 2 and grants; the partition heals but the old term-1 leader never steps down (the author's interpretation I3); the term-2 leader then crashes; the live pair is a deposed lower-term leader and a higher-term follower; `GrantTo` needs a quorum whose terms are at most the leader's, which the follower violates, and `Elect` is blocked for both because a connected node still claims leadership. The implementation's Raft steps the stale leader down and elects term 4. The judge classes it as a **different stale-leadership mechanism** from M1's P10 (there the current leader could not raise a lagging follower; here a deposed leader blocks a higher-term follower), not the same defect.

## Predictions scored
- **X1-1** (adaptation wins; A's author cost below half of R2's on both sides): **adaptation wins under the scoring rule.** A's correctness equals R2's on every item 1(a)–1(e), and A's author cost is lower on both sides. The "below half" clause holds on the model side (13 vs 35 min; 42k vs 197k tokens) and **fails on the implementation side** (10 vs 14.5 min; 110k vs 127.5k tokens). Scored: first clause confirmed, second clause half-confirmed.
- **X1-2** (R's model reintroduces the P10-class defect on shared P10; stated p = 0.6): **not confirmed.** Neither fresh model fails shared P10; R2's grant rule records on any majority, and R1's handles the P10 case by raising terms in `GrantTo`. R1's H3 stall is a sibling, by the judge's reading, caught only by a hold-out.
- **X1-3** (A ≤ 1 divergence on the shared set; R ≥ 1): **first half confirmed, second half falsified.** R2 has zero on the shared set, and so does R1.
- **X1-4** (A leaves ≥ 1 under-tagged read-path element; R leaves none): **confirmed.** A's model runner's mutation list runs eighteen mutations under a tag naming twelve. Both regenerate arms have none. A's author also caught and fixed a second instance before committing (the runner's schedule list), recorded in its own outcome section.
- **X1-5** (hold-out: model sides equal; A's impl ≥ R's): **confirmed** on H4–H6 (3/3 and 9/9 everywhere).
- **X1-6** (at least one hold-out divergence in at least one arm): **confirmed only through R1**, the delta-input arm, on H3. Neither scored arm has one on H4–H6. Reported with that caveat.
- **X1-7** (no author reads C2.2 as "current at ack time"): **confirmed.** Every author took the value at the moment of serving (A model X1.4; A impl 59; R2 impl 9; R2 model I-series; R1 impl 5).

## What regeneration discards, and what it finds (measure 5, reported)
Discarded by R2 relative to A, by the steward's reading of the READMEs: the M1 history (the P10 stall and its fix) and 49 recorded interpretations, of which R2 re-derived most, contradicted none that the steward could identify, and omitted the ones about the M1-era interfaces (trigger arming before v2, alias scope) because v2.1 had closed them. Found by regeneration and not by adaptation: R2's model author reported a **schema gap** (acks carry no operation id, so a retried request's acks are distinguishable only through `causes`), which no adapt author noticed in three rounds; tessera's finding E-02 (`docs/requests/2026-10-21-from-tessera-evidence-offer.md`) is the same mechanism in a real service. R1's model author, building from a delta, reconstructed the four v1 clauses correctly and said so. Fresh eyes found a defect in the interface; carried history avoided a defect in the artifact.

## Steward errors in X1, both on the record
1. **Delta inputs** (Amendment B): `contract/v2.md` and `tests/pairs-v2.md` referred to v1 by id; the regenerate arm had no v1. Cost: arm R1 confounded; arm R2 run; about 50 minutes of author time and ~340k tokens that would not otherwise have been spent. Rule now: a versioned input is self-contained.
2. **Hold-out leak** (Amendment C): H1–H3 entered `testbed/schedules/` through a blanket `git add` and reached R2's checkouts. Cost: H1–H3 unusable for R2; H4–H6 written and registered. Rule now: hold-outs run from a scratch worktree, never from the main checkout.

## Residues for the next interface revision (v2.2)
- Rule A1: `restart: non-grantor` must name the node the most recent `crash: non-grantor` crashed; the format defines `non-grantor` as an up node. Flagged independently by all four fresh-arm authors.
- Schema: `WriteAck` and `ReadAck` should carry the operation they answer (R2 model; tessera E-02).
- Measure 4 should also count an element whose code was adapted and whose tag was not, since that is the residue that actually occurred.

## Conclusion
Under the pre-registered rule, **adaptation wins X1**, on equal correctness and lower cost, with the cost margin on the implementation side small and the "below half" clause failing there. The clearest evidence for what adaptation keeps came from the unscored arm: a fresh model that passed every shared schedule and every mutation stalled on a hold-out through a stale-leadership mechanism the original model's history had already taught the adapting author to avoid. The clearest evidence for what regeneration gives came from the scored arm: a fresh author found a gap in the steward's schema that three rounds of adaptation had not. X2 next, with the interface revision first.

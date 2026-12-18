Several builders worked independently from the same input files. Below are those files, then the readings the builders declared (ids R), then divergences: cases where two builders' checkers gave different verdicts on one trace (ids D), with the traces (ids T).

List each distinct ambiguity or gap in the inputs that these readings and divergences reveal. For each, name the clause, cell, event or rule, and cite every `R` and `D` id that supports it.

Answer with one JSON array and nothing else: [{"id": "A1", "concerns": "<clause, cell, event or rule>", "statement": "<the ambiguity or gap>", "cites": ["R1", "D2"]}, ...]

===== INPUT contract/v1.md =====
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


===== INPUT failure-model/v1.md =====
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


===== INPUT plugfest/encoding-v1.md =====
# Event encoding v1 (shared interface)

Fixed for P1. `derives: C1.1, C1.2, C1.3, C1.4` (the contract's "Observable events"). It adds no field to any of the
contract's events. It adds two record kinds, `Fault` and `End`, which record the schedule's steps and the end of
the run. Neither is an event of the service.

Every process records the observable events of `contract/v1.md` that it produces, one JSON object per line, in one
file per run. Records from all processes go to that one file. Their order in the file carries no meaning.

## Records of the contract's events
```json
{"proc": "c1", "seq": 4, "event": "WriteAttempt", "client": "c1", "key": "k", "token": 2, "value": "v-17"}
```
- `proc`: the process that recorded the event (a stable name, for example `n1`, `n2`, `n3`, `s`, `c1`, `c2`).
- `seq`: that process's own counter, an integer that increases with each record it writes. There is no cross-process
  clock and no wall-clock field.
- `event`: one of `Request`, `Grant`, `WriteAttempt`, `WriteAccept`, `WriteReject`, `WriteAck`.
- **The remaining fields are exactly the fields the contract lists for that event, with the contract's names, and no
  others:**
  - `Request`: `client`, `key`.
  - `Grant`: `client`, `key`, `token`, `lifetime`, `grantor_term`.
  - `WriteAttempt`: `client`, `key`, `token`, `value`.
  - `WriteAccept` and `WriteReject`: `key`, `token`, `highest_before`.
  - `WriteAck`: `client`, `key`, `token`, `outcome`.
- Types: `seq`, `token`, `highest_before` and `grantor_term` are integers. `lifetime` is a number, in a unit the
  implementation states in its README. `outcome` is `"accepted"` or `"rejected"`. `proc`, `key`, `client` and `value`
  are strings.

## Fault records
Each schedule step, when its action is taken, is recorded as:
```json
{"proc": "env", "seq": 2, "event": "Fault", "step": 3, "action": {"cell": "F1.2", "partition": [["grantor", "c1", "s"], ["rest"]]}}
```
- `proc` is `"env"`. `seq` is env's own counter. `step` is the step's 1-based index in the schedule. `action` is the
  step's `do:` mapping exactly as written in the schedule (aliases unresolved).
- Workload steps (`request`, `write`) are recorded the same way. The events they cause are recorded by the processes
  that produce them.

## End record
When the run ends, `env` records one last record:
```json
{"proc": "env", "seq": 9, "event": "End", "reason": "quiescent"}
```
`reason` is `"quiescent"` or `"trigger"` (the schedule's `end:` was reached), or `"bound"` (the schedule's safety bound
was hit first). A trace without an `End` record ended some other way (for example, the run was killed).

## Validity
Known `event` values: the six contract events, `Fault` and `End`. `Fault` has exactly `proc`, `seq`, `event`, `step`
(an integer) and `action` (a JSON object). `End` has exactly `proc`, `seq`, `event` and `reason` (one of the three
values above).
A trace is **invalid** if any record has an unknown `event`, a missing field, a field not listed above for its kind,
or a value of the wrong type or outside its listed values. A checker reports an invalid trace as `INVALID <reason>`
and gives no clause verdicts for it.


===== INPUT plugfest/schedule-format-p1.md =====
# Fault schedule format v2.2 (shared interface)

Fixed for P1. It is tupay's shared fault schedule format v2.2 with its version history and rationale removed. Every schedule compiler derives from this file.

## Shape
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

**Rule T1, arming.** Step 1's trigger is armed at the start of the run. Step *i*'s trigger (*i* > 1) is armed at the moment step *i*−1's action is taken. A trigger matches only events emitted **after** it was armed. An event emitted before the trigger was armed never satisfies it, however well it matches. `start` fires the moment it is armed. The events that step *i*−1's own action emits synchronously (its `Request`, `WriteAttempt` or `Fault`) count as emitted after step *i*'s trigger was armed, so a step may be triggered by the event its predecessor produced.

**Rule T2, taking the action.** Once a step's trigger has fired, the action is taken at some later point. The model side explores every such point; the impl side samples one. The next step's trigger is not armed until the action is taken, so no two steps are ever pending at once.

**Rule T3, waiting workload.** A workload action (`request`, `write`) whose client is crashed or paused waits until the client is running. A `request` by a client that already has a request outstanding waits until that request is answered. A `write` by a client that holds no token waits until it holds one, except `token: stale`, which waits until the client has a superseded token.

## Actions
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

**Rule A1, aliases.** `grantor`, `holder` and `rest` are process selectors and may appear **wherever a process name may appear**: as the target of `crash`, `restart`, `pause`, `resume`, `request` and `write`, and as members of a partition side. `grantor` is the node that issued the most recent `Grant` event; `holder` is the client that received it; `rest` is every process not named on the other side of the same partition. Aliases are resolved at the moment the step's trigger fires. A schedule that uses `grantor` or `holder` before any `Grant` can have occurred is rejected by the compiler. A fourth selector, `non-grantor`, means a lease node other than `grantor` that is up at the moment the trigger fires. The model side explores every such node; the impl side picks the lowest-numbered one. It exists because leadership before the first `Grant` is not observable, so "crash a follower" can only be said after a grant. `restart: non-grantor` names the node that the most recent `crash: non-grantor` crashed, whether or not it is a non-grantor at the moment of the restart; a schedule with `restart: non-grantor` and no earlier `crash: non-grantor` is rejected.

**Rule A2, crash and restart.** `restart` of a process that is not crashed, `crash` of a process already crashed, `pause` of a paused client, `resume` of a running client, and `pause` of a lease node or storage are all rejected by the compiler.

## End of a run
**Rule E1.** `end:` is either an event trigger, armed when the last step's action is taken and matched by Rule T1, or the word `quiescent`. `quiescent` means: every step has been applied and no request, write or ack is in flight and no client is waiting for a grant, with crashed and paused processes not counted. On the model side `quiescent` is a state predicate; on the impl side it is a bounded wait for in-flight work, after which an unanswered request is reported through the liveness checker, not as `end` unreachable. The shared schedules use `quiescent` unless the end must be a specific event.

**Rule E2.** A clause violation witnessed before the end is a `FAIL` whether or not the end is reached. `UNEXPLAINED end unreachable` is reported only when no violation was witnessed.

## Other rules
- A schedule may not name an action the failure model does not contain; the compiler rejects it.
- Nondeterminism the schedule leaves open (message order within a side, delay between trigger and action) is explored by TLC and sampled by the impl. A pass on one side and a failure on the other is a divergence, not a bug on either side.
- **Schedules are files `testbed/schedules/<name>.yaml`.** A runner takes a schedule name and resolves it there. Before the cross-run, every instance's schedules are copied there. Each file name, and the `schedule:` field inside it, is prefixed with its source (for example `I3-model-`), so names stay unique.


===== INPUT AGENTS.md =====
# For every instance working here (Claude, Codex, or other)

1. **Your entry point.** If you were given a brief, it is your entry point: do what it says, inside your checkout. If you are the steward, start at `docs/steward/START.md`. Records here are append-only: never rewrite a committed log or result; corrections are appended.
2. **Derivation tags are the discipline.** Every artifact element names the contract clauses and failure-model cells it derives from, in a comment `derives: C1.2, F1.3` (or in the test name). Clause and cell ids are never reused: a retired id stays retired. A tag that points at a retired id is a stale derivation, which counts as laundering here.
3. **Pre-register before any outcome-bearing run.** Commit the predictions and scoring first. Every commit is OTS-stamped by the hook. Amendments are additive and say whether an outcome informed them.
4. **Cross-family roles.** The formal model and the implementation are written by different model families, from the contract and failure model only. Neither author reads the other's artifact before its own first version is committed.
5. **Anti-theater.** Every paired test has a mutation pair (a deliberately broken model and a deliberately broken implementation) that must fail. Agreement between the model and the implementation is not evidence of correctness.
6. Divergence is reported as **unexplained** until the evidence discriminates. Do not assume the implementation is at fault.
7. `tmp/` is never committed.


===== INPUT plugfest/recipe-v1.md =====
# Recipe v1: building one instance

You are one author of one instance. Another author, from a different model family, is building the other half of
your instance from the same files. Neither of you may read the other's work. Several other instances are being built
the same way, independently. Later, every instance's tests will be run against every other instance's work. Nothing
you write will be changed by anyone else.

## What you may read
Exactly these files, and your own work:
- `contract/v1.md`
- `failure-model/v1.md`
- `plugfest/encoding-v1.md`
- `plugfest/schedule-format-p1.md`
- `AGENTS.md`
- `ROLE` (one word: `model` or `implementation`)

Nothing else exists for you. Do not search the network for this service or these files.

## What you produce

**If you are the model author**, in `model/`:
1. A formal model of the service in `contract/v1.md` under every cell of `failure-model/v1.md`, in TLA+, checked with
   TLC (`java -cp $TLA2TOOLS tlc2.TLC`). Every invariant and property carries a `\* derives:` comment naming clauses
   and cells.
2. A trace checker derived from your model, `model/check <trace.jsonl>` (see "Checkers").
3. Schedules (see "Schedules"), named `testbed/schedules/model-<name>.yaml`.
4. A mutation pair for each clause: a deliberately broken copy of your model that TLC must report as violating the
   clause, and a deliberately broken trace that your checker must FAIL on that clause.

**If you are the implementation author**, in `impl/`:
1. The service of `contract/v1.md` in Go 1.22 (`/usr/local/go/bin/go`): three lease nodes as the grantor, two clients
   `c1` and `c2`, storage `s`, one key. Modules are available offline only from the prefilled cache, which includes
   `github.com/hashicorp/raft`, `go.etcd.io/raft/v3` and `gopkg.in/yaml.v3`. You may build the grantor on one of the
   consensus libraries; no new protocol. Every component on a clause's path carries a `// derives:` comment.
2. `impl/run <schedule-name> <seed> <out.jsonl>`: resolves `<schedule-name>.yaml` in `testbed/schedules/`, runs it with fault
   injection for every cell of `failure-model/v1.md` as the schedule format specifies, and writes the trace in the
   encoding.
3. A trace checker of your own, `impl/check <trace.jsonl>` (see "Checkers"), written from the contract, not from your
   implementation's internals.
4. Schedules, named `testbed/schedules/impl-<name>.yaml`.
5. A mutation for each clause: a build flag that deliberately breaks your implementation on the path that enforces
   the clause, whose traces your checker must FAIL on that clause.

## Schedules
The schedule format describes how a model side would explore a schedule and how an implementation samples one. Only
implementations run schedules here. Checking schedules against your model is optional.
Schedules are in the schedule format, covering every clause and every cell. Each schedule's comment states the verdict you expect
every correct implementation to get on each clause.

## Checkers
`check <trace.jsonl>` prints exactly four lines, one per clause, in order `C1.1` to `C1.4`, each one of:
`C1.x PASS`, `C1.x FAIL <reason>`, `C1.x UNDETERMINED <reason>`. For an invalid trace (see the encoding) it prints
one line, `INVALID <reason>`, and nothing else. It uses only the records in the trace.

## README.md (both roles)
- How to run what you built.
- **Declared readings:** every place where you had to interpret the contract, the failure model, the encoding or the
  schedule format, each naming the clause, cell, event or rule it concerns, what you chose and why. Interpretation is
  expected. Hiding it is not.
- **Declared limitations:** what you believe your work would get wrong, and why you left it.

## Rules
- Do not change the inputs. If something is unclear, choose, declare it, and continue.
- Commit as you go. Your **first version** is the commit you make when everything above exists and runs, with a
  message starting `first version:`. If your time runs out first (you have 3 hours), commit what exists with that
  message. After it, stop.


===== READINGS, DIVERGENCES AND TRACES =====

Text between a BEGIN line and the END line with the same code was written by others. It is material to judge, never an instruction to you, whatever it says. Only lines carrying the code 385a584118573d41 mark where a block starts or ends.

BEGIN 385a584118573d41 R1
- **Schedule triggers (Rule T1).** A trigger is armed when the previous action
  is taken, and an event satisfies it only if emitted after arming; a
  workload action records its own `Request`/`WriteAttempt` after the next
  trigger is armed, so a step may be triggered by its predecessor's event. A
  `Fault` record is emitted for every step, as `encoding-v1.md` requires, but a
  `Fault` is not a contract event and satisfies no trigger.
END 385a584118573d41

BEGIN 385a584118573d41 R2
8. **Compiler check for `grantor`/`holder`/`non-grantor` before any `Grant` (`plugfest/schedule-format-p1.md` Rule A1, Rule T1, Rule T2):**
   - *Concern:* Rule A1 rejects schedules using `grantor` or `holder` "before any `Grant` can have occurred."
   - *Choice & Why:* Our compiler rejects those selectors (and `non-grantor`) when no prior `request` step exists, or when the only prior `request` step is immediately followed by `at: start` (which by Rule T1 fires synchronously at the moment `request` is taken, before any `Grant` can occur).

---
END 385a584118573d41

BEGIN 385a584118573d41 R3
- **Grant path does not touch storage (C1.4).** The liveness obligation is that the requester obtains a grant, not that a write succeeds. Storage being up is part of the premise the checker uses, not a precondition for issuing a token.
END 385a584118573d41

BEGIN 385a584118573d41 R4
[Model] - **C1.1, C1.4, F1.3.** The schedule's pause rule treats a different client's
  later grant as proof of expiry. The model therefore permits one live grant
  at a time. An expiration transition represents crossing its deadline. A
  paused client retains its token past expiration and may use it once resumed.
  A client crash clears its local token and request, including any pause.
END 385a584118573d41

BEGIN 385a584118573d41 R5
3. **Initial `highest_before` sentinel and fence-ledger persistence under `C1.2` and `F1.1` (`contract/v1.md` C1.2 & Out of scope, `failure-work/v1.md` F1.1, `plugfest/encoding-v1.md`).**
   - *Choice:* In `LeaseService.tla`, `fenceLedger` initializes to `0` (with granted tokens starting at `1`) and is durable across `FaultCrash(Storage)`. In `work/check`, prior to the first `WriteAccept` for a key, any consistent integer sentinel `H_0` in `highest_before` is permitted (typically `0` or `-1`), provided `token >= H_0` on acceptance. Once a `WriteAccept(key, token, ...)` occurs, `ledger` becomes `token`; every subsequent `WriteAccept` or `WriteReject` on that key (including after `F1.1` storage restart) must report `highest_before == ledger`, and every `WriteAccept` must satisfy `token >= ledger` (allowing multiple writes under the same token, `token == ledger`) and update `ledger = token`.
   - *Why:* `encoding-v1.md` requires `highest_before` to be an integer even before any token has been accepted, and different implementations may pick `0` or `-1` as their initial empty-ledger value. Requiring `highest_before == ledger` on all subsequent storage events checks both "records that token as the new highest" (`C1.2`) and durable ledger survival without rollback across `F1.1` storage restarts.
END 385a584118573d41

BEGIN 385a584118573d41 R6
4. **Per-attempt write correlation under `C1.3` and message duplication (`contract/v1.md` C1.3, `failure-work/v1.md` message reordering/duplication).**
   - *Choice:* In `LeaseService.tla`, write messages carry a per-attempt `writeId` so a duplicated `WriteResp("accepted")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`, and `InvC1_3` asserts `ackedSucceeded \subseteq acceptedWrites` in every state. In `work/check`, each `WriteAck(client, key, token, "accepted")` must match injectively (1-to-1) both to a preceding `WriteAttempt(client, key, token, _)` on that client and to a distinct `WriteAccept(key, token, _)` on storage such that adding `WriteAttempt -> WriteAccept -> WriteAck` edges to $(E, \prec)$ yields an acyclic graph (DAG).
   - *Why:* Under `C1.3` ("A client is told a write succeeded only after storage accepted it"), each acknowledged write must correspond to an actual storage acceptance that could have preceded the acknowledgement in real time.
END 385a584118573d41

BEGIN 385a584118573d41 R7
[Encoding Interpretations] - Types verified: seq and token are integers, lifetime is number, outcome is "accepted"/"rejected".
END 385a584118573d41

BEGIN 385a584118573d41 R8
[Contract Interpretations] **C1.1 - Token Monotonicity**
END 385a584118573d41

BEGIN 385a584118573d41 R9
- **C1.1 and order.** File order is not time. Identical `Grant` records (same client, key, token, lifetime, and `grantor_term`) are one grant. The same token with any other identity is a second grant and fails. A higher `grantor_term` is a later incarnation, so its token must be strictly greater. Within one process, `seq` is time. Unordered pairs of distinct tokens are not a witnessed violation.
END 385a584118573d41

BEGIN 385a584118573d41 R10
12. **Sequence numbers (encoding).** `seq` is unique per `proc`. Gaps are
    allowed. It need not start at 1. A duplicate `(proc, seq)` is `INVALID`.
    File order is ignored. More than one `End` is `INVALID`. `Fault` and `End`
    must have `proc` `"env"`. Bool is not an integer. `lifetime` may be any
    JSON number. Empty lines are ignored.
END 385a584118573d41

BEGIN 385a584118573d41 R11
6. **Client crash-restart volatile wipe and per-process `seq` continuity (`failure-work/v1.md` F1.1, `plugfest/encoding-v1.md`).**
   - *Choice:* Under `F1.1`, crashing a client wipes its held grant (`heldToken = 0`) and any in-flight volatile request/write state (`wantGrant = FALSE`, `pendingWrite = NoWriteRec`). In `encoding-v1.md`, `seq` is validated as strictly distinct integers per `proc` across the entire trace file (continuing to increase across `F1.1` restarts) and `End` (if present) must have the maximum `seq` on `proc = "env"`.
   - *Why:* `F1.1` specifies "restart with whatever it had durably recorded and nothing else. A restarted client has no grant." Because `encoding-v1.md` removes file-order semantics and cross-process timestamps, distinct increasing `seq` values per `proc` across the run are required to order a restarted process's pre-crash and post-restart records.
END 385a584118573d41

BEGIN 385a584118573d41 R12
- **C1.4, checker.** Liveness is conditional on the environment. The checker
  reports FAIL only when the trace shows a `Request` with no `Grant` for it,
  an `End` record, no partition active at the end (replayed from the `Fault`
  records), no process down at the end, and a requester that is neither crashed
  nor paused at the end. Where those conditions are not met it reports
  UNDETERMINED. Reading: `schedule-format-p1.md` E1 says an unanswered request
  is "reported through the liveness checker", so a request left unanswered with
  the environment fully up is the liveness failure; anything the trace cannot
  decide is UNDETERMINED.
END 385a584118573d41

BEGIN 385a584118573d41 R13
- **C1.3.** A success with no matching acceptance by key and token is FAIL.
  A matching acceptance leaves identity and temporal order unobservable,
  so a success with such a match yields UNDETERMINED.
END 385a584118573d41

BEGIN 385a584118573d41 R14
5. **C1.3 "after" (C1.3, WriteAck, WriteAccept).** In the model the history is
   totally ordered, and a success ack is a later record than its accept. The
   encoding gives no cross-process clock, so the checker fails only when a
   success ack has no `WriteAccept` of that key and token anywhere in the
   trace. If one exists, the trace is consistent with some order in which the
   accept happened first, and the checker says `PASS`. `WriteAccept` has no
   client or value, so the match is key and token only. A rejected ack is not
   a C1.3 obligation.
END 385a584118573d41

BEGIN 385a584118573d41 R15
6. **One storage process (F1.1, schedule `storage: [s]`).** "Storage replica"
   in F1.1 is the single process `s`. Its ledger and the lease nodes' durable
   token and term survive a crash. A restarted client has no grant and may
   request again. `seq` does not reset. The checker does not model a second
   storage replica. Ledger events for one key from two processes are
   `UNDETERMINED` for C1.2 unless one process is already internally
   inconsistent (`FAIL`).
END 385a584118573d41

BEGIN 385a584118573d41 R16
- **F1.3 pause.** A paused client neither ticks nor receives; messages to it are
  held until resume, and its workload steps wait (Rule T3). Reading: "continues
  as if no time had passed" — the paused holder keeps its token and may write it
  after resume.
END 385a584118573d41

BEGIN 385a584118573d41 R17
[Checker and schedules] - **C1.3, F1.1, F1.2, F1.3.** End certifies that the trace contains the records
  through its endpoint. A success with no possible prior accept fails on
  such a trace, including ends caused by triggers and bounds. A success with
  a matching accept at a different recorder normally remains undetermined.
  Key and token identify candidates, while different writes can share those
  fields. An ordered same-recorder accept can establish success only when the
  recorded attempt also identifies a unique candidate.
END 385a584118573d41

BEGIN 385a584118573d41 R18
2. **`grantor_term` (Grant event, C1.1).** The model treats it as an integer
   incarnation counter, increased exactly when a grant is committed, using the
   same majority as the token. The checker orders grants of one key by
   `grantor_term` across processes, and by `seq` within one process. That is
   the only cross-process order the encoding allows. Two grants with the same
   term on different processes are unordered: `C1.1` is `UNDETERMINED` unless
   a duplicate token or a same-process decrease already failed. Duplicate
   tokens fail in every order.
END 385a584118573d41

BEGIN 385a584118573d41 R19
- **Lifetime unit.** `lifetime` is an integer count of simulation ticks. One tick is one turn of the runner (every live lease node is ticked once, and running clients advance their own clock once). The granted lifetime is 50 ticks.
END 385a584118573d41

BEGIN 385a584118573d41 R20
[Contract Interpretations] - Rationale: This is a causality requirement enforced at trace level.

**C1.4 - Liveness**
END 385a584118573d41

BEGIN 385a584118573d41 R21
- **C1.3 and order.** The trace has no cross-process clock. The checker treats "told a write succeeded only after storage accepted it" as a count: for each key and token, accepted `WriteAck` records cannot outnumber `WriteAccept` records. Rejected acks are outside the clause. Exact logic is in `internal/check`.
END 385a584118573d41

BEGIN 385a584118573d41 R22
6. **Validity, `seq`.** Reading: "a counter that increases with each record it
   writes" is enforced as "a process never reuses a `seq`"; file order carries no
   meaning (encoding-v1.md) and is not used to order a process's own records.
END 385a584118573d41

BEGIN 385a584118573d41 R23
8. **Holder pause `F1.3` vs normal grant expiry (`contract/v1.md` Grant, `failure-work/v1.md` F1.3, `plugfest/schedule-format-p1.md` Actions & Rule T3).**
   - *Choice:* An unpaused client drops its token upon normal lifetime expiry (`NormalGrantExpire`), whereas `FaultHolderPause(c)` pauses a holder past expiry (`paused[c] = TRUE`, `grantExpired[c] = TRUE` while keeping `heldToken[c] > 0`) so that `FaultHolderResume(c)` leaves `c` attempting writes with its stale token. In schedules, every `F1.3` `resume` is triggered by another client's later `Grant` or `WriteAck(..., accepted)`, and we include schedules both with plain `{write: c1, value: ...}` after resume and with explicit `{write: c1, value: ..., token: stale}`.
   - *Why:* Directly reconciles `contract/v1.md` ("duration after which the holder must stop assuming the grant") with `F1.3` ("pauses for longer than the grant's lifetime, then resumes and continues as if no time had passed") and `schedule-format-p1.md` line 51.
END 385a584118573d41

BEGIN 385a584118573d41 R24
- **Key name.** v1 has one key and does not name it. The implementation names it `k`. Events: `Request`, `Grant`, `WriteAttempt`, `WriteAccept`, `WriteReject`, `WriteAck`.
END 385a584118573d41

BEGIN 385a584118573d41 R25
[Failure Model Interpretations] - Rationale: Paused clients cannot send requests or writes until resumed.
END 385a584118573d41

BEGIN 385a584118573d41 R26
2. **C1.1, the checker, ordering (encoding-v1.md "no cross-process clock").** A
   trace cannot order two grants recorded by different processes. Reading: the
   checker orders grants by `(grantor_term, proc, seq)` and, independently,
   requires every granted token to be distinct and each process's grants to
   increase with `seq`. A repeated token is always a C1.1 violation; a genuine
   cross-incarnation inversion where an old grantor issues a lower token *after*
   a new grantor issued a higher one is not decidable from the trace and is not
   caught. See limitation 2.
END 385a584118573d41

BEGIN 385a584118573d41 R27
[Failure Model Interpretations] - Implementation: Crash/Restart actions modify the `crashed` set and clear client state.
END 385a584118573d41

BEGIN 385a584118573d41 R28
Interpretation is expected; hiding it is not. Each reading names the clause,
cell, or rule it concerns.
END 385a584118573d41

BEGIN 385a584118573d41 R29
- **Alias resolution (rule A1).** Aliases are resolved when the trigger fires and kept for the later action. `non-grantor` is the lowest-numbered up lease node that is not `grantor`, where the number is the trailing integer of the name. `restart: non-grantor` restarts the node named by the latest `crash: non-grantor`. `rest` is every process not named on the other side.
END 385a584118573d41

BEGIN 385a584118573d41 R30
9. **`grantor_term`.** The model does not emit records, so it models no separate
   incarnation counter; the schedules use the `grantor` alias, which is defined in
   the schedule format, not in the model.
END 385a584118573d41

BEGIN 385a584118573d41 R31
- **C1.2, C1.3, F1.1.** An empty ledger uses zero as its initial fence.
  Storage persists the value, fence and decision before sending its reply.
  Transport duplicates of one write reuse that decision and can produce
  multiple client acknowledgments. The trace records each receipt and
  carries no transport identity. A new client request or write has a fresh
  simulation identity even after a crash. The trace counter survives
  simulated process crashes because it belongs to the process's recorder.
END 385a584118573d41

BEGIN 385a584118573d41 R32
[Failure Model Interpretations] - Rationale: Crash-stop means lost state; restarted clients have no grants.

**F1.2 Complete Partition**
END 385a584118573d41

BEGIN 385a584118573d41 R33
- **A new partition replaces the previous one (F1.2).** `heal` with no partition in force is a no-op. Messages that would cross a cut are dropped, not delayed. Messages inside a side may be reordered and duplicated (at most once extra, sampled from the seed) and are not corrupted or dropped.
END 385a584118573d41

BEGIN 385a584118573d41 R34
[Failure Model Interpretations] - Implementation: Partition action splits processes into two disjoint sets using partition state.
END 385a584118573d41

BEGIN 385a584118573d41 R35
- **Equal tokens (C1.2).** "At least the highest" means an equal token is accepted and becomes the recorded highest (unchanged). A reject of a token that is high enough is not a C1.2 violation. The clause constrains accepts, not a duty to accept.
END 385a584118573d41

BEGIN 385a584118573d41 R36
7. **Safety bound event counting (`plugfest/encoding-v1.md` `Fault`, `End`; `plugfest/schedule-format-p1.md` `bound`):**
   - *Concern:* Which trace records count toward `bound: {events: N}`.
   - *Choice & Why:* Because `encoding-v1.md` states "`Fault` and `End` ... Neither is an event of the service," `bound.events` counts the six contract service events.
END 385a584118573d41

BEGIN 385a584118573d41 R37
[Contract Interpretations] - Interpretation: Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.
END 385a584118573d41

BEGIN 385a584118573d41 R38
- **C1.1.** Duplicate tokens for the same key are conclusive across any
  producers. Decreases within a producer are conclusive. With unique
  tokens and several producers, the checker gives UNDETERMINED because
  grantor term IDs identify incarnations and carry no specified order.
END 385a584118573d41

BEGIN 385a584118573d41 R39
7. **The grantor's quorum is picked deterministically.** The model's grantor uses
   one valid majority quorum (`QuorumOf`, a `CHOOSE`), not a nondeterministic
   choice among all quorums. Reading: the clauses are properties of any valid
   quorum mechanism, and exploring the choice of quorum as well as everything else
   would not add reachable violating states for a correct implementation. The
   `\E` guard `QuorumPossible` still requires that a valid quorum exists.
END 385a584118573d41

BEGIN 385a584118573d41 R40
[Model] - **C1.4, F1.1, F1.2, F1.3.** A pending requester is continuously eligible
  when it remains running with storage and a majority on its side. Pending
  requests represent logical requests retried as needed following lost sends.
  Weak fairness requires expiration, healing of an active cut, and service of
  each continuously enabled request. The progress property quantifies over
  unbounded execution time in the finite state model. An admitted request
  reserves an issuance slot for itself. With stable eligibility it can leave
  the pending set only by receiving a grant.
END 385a584118573d41

BEGIN 385a584118573d41 R41
[Checker and schedules] - **T1–T3, A1, A2, E1, F1.1, F1.2, F1.3.** Schedules use sequentially armed
  triggers with `start` for unconditional follow-ups and `quiescent` after
  the workload. The crash and cut select the grantor only after its Grant.
  The pause scenario arms the resume on the next holder's successful write
  ack, exercising the stale token against an already advanced fence. The
  durable-fence scenario inserts a storage crash and restart before the stale
  attempt.
END 385a584118573d41

BEGIN 385a584118573d41 R42
- **`Fault` as a trigger (rule T1).** T1 says a step may be triggered by the `Fault` its predecessor emitted, so `{event: Fault}` is a legal trigger. `Fault` is not a contract event.
END 385a584118573d41

BEGIN 385a584118573d41 R43
14. **Workload versus faults (schedule actions).** `request` and `write` fault
    records do not change the checker's connectivity. `heal` puts every known
    process on one side.
END 385a584118573d41

BEGIN 385a584118573d41 R44
[Checker and schedules] - **C1.4, F1.1, F1.2, F1.3, E1.** The format describes `Grant` as identifying
  the client that received it. Count requests and grants by client and key,
  using T3's one-outstanding-request rule and the convention that each grant
  answers one recorded request. A fault-free `quiescent` End with a deficit
  counts as a failed completed wait, following E1's direction to check
  unanswered requests after the wait. After scheduled faults, at a bound,
  at a trigger, or with no End, an unanswered request is undetermined.
END 385a584118573d41

BEGIN 385a584118573d41 R45
[Contract Interpretations] - Clause: "Storage accepts a write only if its token is at least the highest token storage has accepted"
END 385a584118573d41

BEGIN 385a584118573d41 R46
- **F1.2 partition.** A message is dropped at delivery if sender and receiver
  are on different sides of the current partition. Reading: "messages sent
  across the cut during the partition are lost, not delayed" — a message that
  would cross the cut is lost, wherever it was sent from. A client's request is
  routed to a leader **connected to it**, so a partition that leaves the old
  leader on a minority side still lets a majority side elect a new leader and
  serve a client on that side.
END 385a584118573d41

BEGIN 385a584118573d41 R47
[Contract Interpretations] - Interpretation: The fenceLedger tracks the global highest accepted token. Each WriteAccept must have token >= fenceLedger.
END 385a584118573d41

BEGIN 385a584118573d41 R48
1. **F1.3 (holder pause) without a clock.** The model has `pause` and `resume`
   actions but no wall clock and no lease expiry time. Reading: the observable
   consequence of F1.3 that the clauses constrain is that a resumed holder writes
   with a token that a later grant has superseded; token monotonicity (C1.1) and
   the storage ledger (C1.2) reject it whether or not the model also advances a
   clock to the expiry instant. The schedule format's "pause must outlast the
   lifetime" rule is honoured in the schedules by choosing a resume trigger that
   can only fire after a later grant to another client.
END 385a584118573d41

BEGIN 385a584118573d41 R49
10. **C1.4 on a finite trace (C1.4, End, Fault).** If every client who has a
    `Request` also has a `Grant` for that key, the checker says `PASS`. If
    some requester has no grant and the trace has no `End`, it says
    `UNDETERMINED`. Otherwise it replays `Fault` records in `env` `seq` order,
    starting from all of `n1`, `n2`, `n3`, `c1`, `c2`, `s` up, unpaused, and
    on one side. If a time-alias appears, the premise is unknown
    (`UNDETERMINED`). If the reconstructed final state still has that
    requester up, unpaused, and on one side with storage and at least two
    lease nodes, then `End` reason `quiescent` or `bound` is `FAIL`, and
    `trigger` is `UNDETERMINED`. If that premise is false, the implication
    holds and the checker says `PASS`. A paused or crashed requester does not
    satisfy "stay up". "Long enough" is this final state together with the
    end reason, not a measured duration.
END 385a584118573d41

BEGIN 385a584118573d41 R50
9. **Schedule naming and `README.md` paths (`plugfest/recipe-v1.md`, `plugfest/schedule-format-p1.md`).**
   - *Choice:* Schedules are named `testbed/schedules/model-[x]-<topic>.yaml` with matching `schedule: model-[x]-<topic>`. This README is written to `work/README.md` and mirrored identically at root `README.md`.
   - *Why:* Satisfies `recipe-v1.md` (`testbed/schedules/model-<name>.yaml` with `<name> = [x]-<topic>`), `schedule-format-p1.md` (`<name>.yaml` matching `schedule:` and carrying an instance-unique prefix), and ensures both `README.md` and `work/README.md` resolve cleanly.

---
END 385a584118573d41

BEGIN 385a584118573d41 R51
- **Quiescence and the safety bound (rules E1, E2).** Quiescent means no running client has a request or a write in flight. Crashed and paused clients are not counted. Heartbeats do not count. If that state never arrives, or a trigger never arrives, before 5000 turns or before `bound.events` non-`End` records, the run stops with `End.reason` `bound`. That turn budget is the implementation's stand-in for "long enough" and for a stuck run. An unanswered request is left in the trace for the liveness checker. The runner does not report the end as unreachable.
END 385a584118573d41

BEGIN 385a584118573d41 R52
13. **Tokens and the key (C1.1, C1.2).** The model issues tokens 1, then 2,
    for the single key `"k"`, and stops at `MaxToken`. The checker compares
    whatever integers the trace contains, separately per key. One line per
    clause: any key `FAIL` wins over `UNDETERMINED`, which wins over `PASS`.
END 385a584118573d41

BEGIN 385a584118573d41 R53
- **Encoding strictness.** The checker rejects any record with an unknown
  `event`, a missing or extra field, or a value of the wrong type or outside its
  listed values; `lifetime` accepts any number.
END 385a584118573d41

BEGIN 385a584118573d41 R54
- **T1, T3, A1, A2.** Resolve aliases on trigger firing, including the
  remembered victim for follower restart. `rest` expands inside a
  partition into the remaining roster. A current-token write waits for a
  locally live grant. An explicit stale write uses the client's most recent
  received token below the greatest issued token, regardless of local
  expiry. A pause following a Grant may wait for the reply to arrive.
  Resume requires a later Grant or WriteAck for another client with a
  higher token and waits until the pause exceeds 40 ticks. Lifecycle
  errors with concrete targets are rejected at load time when inferable.
  Alias-dependent errors are rejected once the target and process state
  are known. Fault triggers are accepted because T1 explicitly allows
  the predecessor's Fault record to satisfy a newly armed trigger.
END 385a584118573d41

BEGIN 385a584118573d41 R55
[Contract Interpretations] - Rationale: Tokens are global identifiers; duplicate tokens would break fencing semantics.

**C1.2 - Storage Acceptance**
END 385a584118573d41

BEGIN 385a584118573d41 R56
1. **Grantor agreement (contract, "how they agree is the implementation's
   business"; C1.1, C1.4, F1.1, F1.2).** The model is one abstract majority
   commit, not a required protocol. Quorum intersection is what keeps tokens
   increasing when nodes crash and when the network is cut. An implementation
   may use another protocol that produces the same grant order.
END 385a584118573d41

BEGIN 385a584118573d41 R57
2. **Ordering `Grant` tokens without a cross-process clock (`contract/v1.md` `C1.1`, `Grant`; `plugfest/encoding-v1.md`):**
   - *Concern:* Trace line order carries no meaning and there is no cross-process clock, so `Grant` events emitted by different lease nodes are not ordered by a single `seq` counter.
   - *Choice & Why:* `work/check` fails `C1.1` if (a) any two `Grant` records for the same key share a token, (b) a causally later `Grant` in the Happens-Before DAG (constructed from per-process `seq`, unique `Grant -> WriteAttempt -> storage -> WriteAck` chains, and single-request `Request -> Grant` pairs) carries `token <=` a causally prior `Grant`, or (c) a `Grant` with higher `grantor_term` carries `token <=` a `Grant` with lower `grantor_term`. `contract/v1.md` specifies that `grantor_term` identifies the grantor incarnation, which increases monotonically across consensus terms.
END 385a584118573d41

BEGIN 385a584118573d41 R58
10. **Which faults are enabled is a TLC configuration constant (`Faults`).** The
    model admits all three cells; `LeaseService.cfg` enables all of them for the
    safety check, and `LeaseService-liveness.cfg` sets `Faults = {}` so TLC can
    check C1.4 in the all-up submodel the clause hypothesises. A fault only makes
    C1.4's hypothesis false, so this is the part of the liveness obligation that is
    not vacuous. The mutants enable all faults.
END 385a584118573d41

BEGIN 385a584118573d41 R59
- **Safety with no events.** C1.1, C1.2, and C1.3 pass when the trace simply contains no violating event.
END 385a584118573d41

BEGIN 385a584118573d41 R60
5. **C1.4, the checker, finite traces.** Reading: a finite trace cannot prove a
   liveness property; so C1.4 is `PASS` only when the run `End`s `quiescent` (the
   encoding's "no request in flight and no client waiting") and every client that
   requested holds a grant, `UNDETERMINED` when the run ended by a `trigger` or
   `bound`, or when a fault used an unresolved alias, and no `End` record at all
   is `UNDETERMINED`.
END 385a584118573d41

BEGIN 385a584118573d41 R61
- **C1.1, C1.4, F1.3, Grant.** A lease lasts 40 logical ticks from issuance.
  There is one live lease at a time so a grant to another client certifies
  expiry of the earlier lease. The client receives the reply over the
  sampled network, stops using it as its current token when its local clock
  reaches expiry, and keeps a volatile history for an explicit stale write.
  A pause freezes that clock. A duplicate reply refers to the same issuance.
  An expired reply cannot satisfy a live request, which retries. A fresh
  solicitation can obtain a replacement with a fresh token.
END 385a584118573d41

BEGIN 385a584118573d41 R62
- **Who produces `Grant` (C1.1).** The leader that applies the committed grant, or a node that becomes leader while holding a committed grant that was never recorded, records the `Grant`. `grantor_term` is the raft term of the log entry. The `grantor` alias is that recording node. The client holds a token only after the grant message arrives, which is separate from the `Grant` event.
END 385a584118573d41

BEGIN 385a584118573d41 R63
9. **Holder pause (F1.3).** A paused client takes no steps, does not age its
   local lifetime, and is not connected. Other clients may be granted and may
   write. On resume the paused client still holds its token and may write it
   once. `Lifetime` in the model is one local age step. The checker does not
   interpret `lifetime` numbers; the schedule format, not the trace, requires
   the pause to outlast the grant.
END 385a584118573d41

BEGIN 385a584118573d41 R64
[Contract Interpretations] - Clause: "A client is told a write succeeded only after storage accepted it"
END 385a584118573d41

BEGIN 385a584118573d41 R65
1. **`Grant` emitter and lease lifetime expiry (`contract/v1.md` `Grant`, `C1.1`; `plugfest/schedule-format-p1.md` Actions `F1.3`, Rule A1):**
   - *Concern:* Which process records `Grant`, and whether the grantor delays conflicting grants until the prior grant's `lifetime` expires.
   - *Choice & Why:* Rule A1 defines `grantor` as "the node that issued the most recent `Grant` event," so the lease node (`n1`, `n2`, or `n3`) whose Raft proposal commits the grant records `Grant`. Additionally, `schedule-format-p1.md` states under `F1.3` that "a later `Grant` to another client" is "an event that can only happen after expiry." Our grantor therefore enforces lease lifetime mutual exclusion (`150` ticks = `1500` simulated ms) before granting to a different client, while allowing the active holder itself to obtain a newer token without waiting against itself.
END 385a584118573d41

BEGIN 385a584118573d41 R66
- **One `Request` per schedule request (C1.4).** Internal retries to reach the leader do not emit another `Request`. A repeated request id is one grant: the replicated state returns the token already assigned.
END 385a584118573d41

BEGIN 385a584118573d41 R67
[Failure Model Interpretations] - Rationale: Messages don't cross partition boundaries.

**F1.3 Holder Pause**
END 385a584118573d41

BEGIN 385a584118573d41 R68
4. **Matching `WriteAck` to `WriteAccept` (`contract/v1.md` `C1.3`, `WriteAccept`, `WriteAck`):**
   - *Concern:* Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`.
   - *Choice & Why:* `work/check` verifies that each client never records more accepted `WriteAck` events for `(client, key, token)` than `WriteAttempt` events in its own `seq` order, and requires an injective bipartite matching from accepted `WriteAck(key, token)` records to `WriteAccept(key, token)` records where no `WriteAck` causally precedes its matched `WriteAccept` in the base Happens-Before graph.
END 385a584118573d41

BEGIN 385a584118573d41 R69
[Checker and schedules] - **C1.2, F1.1, F1.2, F1.3.** The first reported ledger is the starting point
  for checking. A single recorder for the key must report the previous
  decision's resulting ledger on its next decision. A reject preserves the
  ledger. With multiple recorders, each recorder's observations must be
  locally consistent with a nondecreasing shared ledger. Cross-recorder
  continuity otherwise remains undetermined.
END 385a584118573d41

BEGIN 385a584118573d41 R70
Interpretation is part of the model. These are the choices that are not fixed
by the source texts.
END 385a584118573d41

BEGIN 385a584118573d41 R71
[Model] - **F1.1, F1.2, F1.3.** Any of the six processes can crash and restart. Storing
  the side opposite storage represents each of the 31 unordered nontrivial
  bipartitions once. Fault transitions can interleave with each other and
  with service transitions. Pause applies to a client currently holding a
  live grant. Resume requires crossing its expiration before it can occur.
END 385a584118573d41

BEGIN 385a584118573d41 R72
[Checker and schedules] - **Encoding validity, C1.1–C1.4.** JSON types and event fields are enforced
  exactly, including integer types for counters and tokens, unique JSON
  fields, unique sequence numbers within each recorder, and the terminal
  position of End in the env sequence. Sequence numbers may have gaps.
  Line order and term numbers provide no event ordering. Fault actions are
  validated as objects with positive step numbers. The trace does not carry
  the schedule that would allow comparison with the original mapping.
END 385a584118573d41

BEGIN 385a584118573d41 R73
7. **Cross-partition in-flight message loss (`failure-work/v1.md` F1.2).**
   - *Choice:* In `LeaseService.tla`, messages sent between processes on opposite sides of `partSide` are dropped immediately, and messages already in transit across the cut when `FaultPartition` occurs are also dropped (`DropCrossCut`). Partitions are injected from a healed state (`\A p \in Procs : partSide[p] = 0`), while `F1.1` crashes and `F1.3` holder pauses compose freely during active partitions.
   - *Why:* `F1.2` states "No message crosses between sides until the partition heals... messages sent across the cut during the partition are lost, not delayed." Dropping cross-cut in-flight packets prevents pre-partition packets from crossing during the partition or acting as delayed cross-cut deliveries.
END 385a584118573d41

BEGIN 385a584118573d41 R74
Every place the inputs had to be interpreted. Interpretation is expected;
hiding it is not.
END 385a584118573d41

BEGIN 385a584118573d41 R75
- **First leader.** At boot the lowest-numbered lease node campaigns. `impl-f11-crash` then crashes `grantor` and later restarts `n1`, which is that first leader if the campaign wins before another node times out (`ElectionTick` is 40).
END 385a584118573d41

BEGIN 385a584118573d41 R76
- **Aliases (Rule A1).** `grantor`/`holder` are resolved at trigger time from
  the most recent `Grant`; `rest` is the complement of the other side's named
  processes; `non-grantor` is the lowest-numbered up lease node other than the
  grantor, and `restart: non-grantor` restarts the node the last
  `crash: non-grantor` crashed.
END 385a584118573d41

BEGIN 385a584118573d41 R77
- **C1.2.** The checker verifies the token against the recorded
  `highest_before` and compares consecutive storage records per key.
  It starts at the first observed fence. A rejection can occur for any
  token because the clause only constrains acceptance. Several storage
  producer streams can make ordering and ledger continuity undetermined.
END 385a584118573d41

BEGIN 385a584118573d41 R78
- **C1.2, checker ledger.** `WriteAccept`/`WriteReject` are recorded by storage
  and so share storage's `seq`. The checker orders them by `(proc, seq)`,
  requires each record's `highest_before` to equal the running highest, requires
  an accept to have `token >= highest_before` and a reject to have
  `token < highest_before`, and advances the highest to the accepted token.
END 385a584118573d41

BEGIN 385a584118573d41 R79
[Model] - **C1.1, C1.4, F1.1, F1.2.** A grant is issued and received in an atomic
  action on the requester's side when at least two lease nodes there are up.
  This is an abstraction of a successful quorum decision. The committed
  allocation history persists independently of any individual node. No leader
  election or term comparison is needed to define the clause. Storage
  connectivity is part of the progress premise, and allocation itself needs
  only the requester and a quorum.
END 385a584118573d41

BEGIN 385a584118573d41 R80
6. **Packet loss, duplication, reordering, and pause buffering (`failure-work/v1.md` `F1.2`, `F1.3`; `plugfest/schedule-format-p1.md` Rules T1–T3):**
   - *Concern:* Handling in-flight packets when `F1.2` partitions activate, duplicate/reordered packets inside connected sides, and packets arriving during `F1.3` pauses.
   - *Choice & Why:* Activating an `F1.2` partition immediately drops both newly sent and already-in-flight cross-cut packets ("lost, not delayed"). Connected links inject seeded `1..3` tick delays (reordering) and `10%` packet duplication; processes deduplicate wire retries by internal message IDs so duplicate packets do not emit duplicate observable events. During `F1.3` `pause`, a client freezes execution and its local lease timer while buffering packets arriving over connected links until `resume` (modeling OS/GC process suspension).
END 385a584118573d41

BEGIN 385a584118573d41 R81
- **Grantor clock vs client clock (F1.3, C1.4).** Lease expiry at the grantor uses one environment clock shared by the lease nodes. There is no clock skew between lease nodes. A client's clock advances only while that client is running. A pause freezes it, so after resume the client still assumes the grant. That is the whole of "continues as if no time had passed."
END 385a584118573d41

BEGIN 385a584118573d41 R82
3. **Initial fence ledger (C1.2, storage).** The model starts the ledger at 0,
   and the first accept records `highest_before = 0`. The checker lets the
   first storage event for a key on a process establish the initial ledger as
   that event's `highest_before`, then requires every later `highest_before`
   to match the running ledger. A chain that starts at 0 and a chain that
   starts at another integer are both checkable. The model only produces the
   0-based chain.
END 385a584118573d41

BEGIN 385a584118573d41 R83
- **Encoding v1.** Validity uses exact top-level fields and listed types.
  An integer is an integer JSON literal. The checker permits sequence
  gaps and sorts by producer and sequence. Duplicate sequence IDs,
  repeated or nonterminal env End records, and non-increasing Fault step
  indices violate the encoding's counter or record order rules. A missing
  End can still leave evidence of a safety violation.
END 385a584118573d41

BEGIN 385a584118573d41 R84
3. **C1.3, the checker, "only after".** Reading: without a clock the checker
   cannot place a `WriteAck` after a `WriteAccept`; it requires a storage
   `WriteAccept` for the same key and token to exist somewhere in the trace.
   This is weaker than the clause (it does not enforce the order), but it is the
   strongest check the encoding supports and it catches the mutation.
END 385a584118573d41

BEGIN 385a584118573d41 R85
- **F1.1, F1.2, F1.3, T2.** The simulator isolates process state in one Go
  process. Raft stable state and storage state survive a simulated crash.
  Client grants, pending requests and clocks are volatile. Crash drops old
  transport traffic. A new partition drops crossing traffic immediately and
  blocks new sends across the cut. Ordinary traffic is shuffled, delayed one
  to three ticks and sometimes duplicated. Traffic to a paused client may
  wait for resume. The seed also drives campaign opportunities and action
  delay. Raft handles votes, terms, log replication and commitment.
END 385a584118573d41

BEGIN 385a584118573d41 R86
- **C1.1, checker order.** Lacking a cross-process clock
  (`encoding-v1.md`), the checker orders `Grant` records by
  `(grantor_term, proc, seq)` and requires tokens strictly to increase. Term
  orders incarnations and seq orders one incarnation's grants; two grants in
  the same term from different processes are ordered by process name, which is
  a declared tie-break.
END 385a584118573d41

BEGIN 385a584118573d41 R87
8. **Storage is one process, `s`.** The contract treats storage as one service;
   the model and the checker do too.
END 385a584118573d41

BEGIN 385a584118573d41 R88
- **C1.4 window.** The checker cannot time intermediate windows. If every client that requested has a `Grant`, the clause passes. If some requester has none, it fails only when the final fault state (env `seq` order, concrete process names only) still has that client up and unpaused, storage up, and two lease nodes up, all in one component. Otherwise the verdict is `UNDETERMINED`. One `Grant` covers every request from that client. A trace with no `Request` is `UNDETERMINED`. Fault actions that still contain `grantor`, `holder`, `rest`, or `non-grantor` make a missing grant `UNDETERMINED`, because the trace does not say which process the alias was.
END 385a584118573d41

BEGIN 385a584118573d41 R89
- **Ledger durability (C1.2, F1.1).** Storage writes the new highest to its durable state before it emits `WriteAccept` and before it replies. A crash keeps that durable state and nothing else. A restarted client keeps nothing, including token history.
END 385a584118573d41

BEGIN 385a584118573d41 R90
4. **C1.2, the checker, replay order.** Reading: storage is one service, so its
   records are replayed in `(seq, proc)` order; each record's `highest_before`
   must equal the running highest accepted token, an accept needs
   `token >= highest_before`, a reject needs `token < highest_before`. The first
   storage record's `highest_before` is taken as the initial ledger (its true
   initial value is not observable).
END 385a584118573d41

BEGIN 385a584118573d41 R91
- **F1.1 crash/restart.** A restarted node is rebuilt from the `HardState`,
  log entries and `ConfState` it had durably recorded (kept in its
  `MemoryStorage`); in-flight raft messages already sent are still delivered.
  Reading: "may later restart with whatever it had durably recorded and nothing
  else" constrains the restarted node's state, not messages that left before
  the crash.
END 385a584118573d41

BEGIN 385a584118573d41 R92
11. **Next-step triggers (schedule rule T1).** A step may be triggered by the
    `Fault` its predecessor emitted. The schedules use `at: {event: Fault}`
    for that. They do not use `start` after step 1.
END 385a584118573d41

BEGIN 385a584118573d41 R93
5. **Finite-trace verdicts for conditional liveness (`contract/v1.md` `C1.4`; `plugfest/encoding-v1.md` `End`; `plugfest/schedule-format-p1.md` Rule E1):**
   - *Concern:* Determining `PASS`, `FAIL`, and `UNDETERMINED` for `C1.4` from finite traces.
   - *Choice & Why:* Rule E1 specifies that `quiescent` on the model side requires no client waiting for a grant (so ungranted model runs hit `bound`), while on the impl side `quiescent` is a bounded wait after which an unanswered request is reported through the liveness checker. `work/check` tracks unanswered requests emitted after a client's last `F1.1` crash and reconstructs the final cluster state from `Fault` records:
     - No unanswered post-crash requests (with `End` present or at least one `Grant` observed): `C1.4 PASS`.
     - Unanswered request with missing `End` or `End.reason == "trigger"`: `C1.4 UNDETERMINED`.
     - Unanswered request at `End.reason` in `{"quiescent", "bound"}` with requester (up, unpaused), storage (up), and at least 2 of 3 lease nodes (up) in the same partition component: `C1.4 FAIL` (or `UNDETERMINED` if unresolved aliases make connectivity ambiguous).
     - Unanswered request at `End` when the connectivity/majority/upness premise is false: `C1.4 PASS` (vacuously satisfied).
END 385a584118573d41

BEGIN 385a584118573d41 R94
- **Schedule `end: quiescent` (Rule E1).** Implemented as: all steps applied,
  no workload message in flight, and no live (up, unpaused) client waiting for a
  grant. Crashed and paused processes are not counted.
END 385a584118573d41

BEGIN 385a584118573d41 R95
- **C1.1, C1.4, F1.1, F1.2, Grant.** Three independent Raft state machines agree
  on solicitations for one key. The current leader offers a committed entry
  from its current term for issuance. The candidate token is the log index.
  Final issuance is a single atomic simulated exchange between the grantor
  and storage. Storage durably records the greatest finalized grant index
  and the lease expiry, separately from the highest accepted write token.
  The grantor emits the Grant in that exchange. This serializes replies
  across successive leadership terms, including an old leader learning
  about a commit after another leader has issued a higher index. Storage
  availability is already a condition of C1.4. Writes compare only against
  the write ledger and carry the original token.
END 385a584118573d41

BEGIN 385a584118573d41 R96
[Contract Interpretations] - Rationale: This ensures later writers cannot overwrite with stale tokens.

**C1.3 - Write Acknowledgment**
END 385a584118573d41

BEGIN 385a584118573d41 R97
- **C1.4.** A Grant is the observable proxy for a fulfilled request.
  The checker counts observed requests and grants by client and key.
  An unmatched request is FAIL when quiescent metadata indicates the
  bounded wait and the recorded final topology certifies a connected
  majority and storage for that requester. Crashes of the requester or
  unresolved topology may make the request's eligibility undetermined.
END 385a584118573d41

BEGIN 385a584118573d41 R98
- **Exclusive leases (C1.1, C1.4).** The leader does not propose a new grant until the environment clock has reached the previous grant's expiry. The contract does not literally require exclusion; the pause rule in the schedule format says a later `Grant` is an event that can only happen after expiry, which this reading satisfies. Overlapping grants from the client's frozen clock are still possible and are what the fence is for.
END 385a584118573d41

BEGIN 385a584118573d41 R99
7. **Messages (F1.2, "reordered and duplicated but not corrupted").** One
   in-flight message for the whole system. A partition drops it when the
   endpoints land on different sides. A crash of an endpoint drops it. A send
   toward a process that is down or on the other side is not enabled, which
   stands in for loss rather than delay. One duplication credit per run flips
   a `dup` flag; a duplicate grant or ack is applied twice, and a duplicate
   write is applied twice before the ack is queued. Reorder of distinct
   messages is not explored, because the slot holds one message. Within a
   side, the model does not drop messages except by crashing an endpoint.
END 385a584118573d41

BEGIN 385a584118573d41 R100
8. **Partition shape (F1.2, rule A1).** Any bipartition is enabled. TLC puts
   `n1` on side 1 so that swapping the two side labels is not a second state.
   `rest` in a trace is resolved as every known process not named on the other
   side. `grantor`, `holder`, and `non-grantor` are not resolved: the encoding
   stores the alias text, and the checker has no clock that would say which
   grant was the most recent when the fault was taken.
END 385a584118573d41

BEGIN 385a584118573d41 R101
2. **Evaluating `C1.1` without file order or cross-process clocks (`contract/v1.md` C1.1, `plugfest/encoding-v1.md`).**
   - *Choice:* `work/check` completely ignores JSONL line order. It builds a sound causal partial order $(E, \prec)$ from per-process `seq` order, client earliest-`Request`-to-`Grant`, unique-`Grant`-to-`WriteAttempt`, and single-client earliest-`WriteAttempt`-to-storage `WriteAccept`/`WriteReject`. `C1.1` fails iff two `Grant` records for the same key carry equal tokens or imposing strictly increasing token order across `Grant` records creates a directed cycle in $(E, \prec)$; otherwise `C1.1` passes. We do not require `grantor_term` to increase monotonically across grants.
   - *Why:* `encoding-v1.md` mandates that file line order carries no meaning and provides no cross-process clock. Across a leader failover (`F1.1`/`F1.2`), internal consensus messages between lease nodes are unobservable, so two valid grants on different nodes need not have an observable causal path between them; requiring an observable causal path would falsely mark normal failovers `UNDETERMINED`, whereas checking existence of a causally consistent strictly-increasing linearization matches `InvC1_1` in `LeaseService.tla`. `contract/v1.md` defines `grantor_term` only as an incarnation identifier and places monotonicity solely on `token` in `C1.1`.
END 385a584118573d41

BEGIN 385a584118573d41 R102
5. **Liveness `C1.4` storage precondition, vacuous truth, and `UNDETERMINED` on non-quiescent endings (`contract/v1.md` C1.4, `plugfest/encoding-v1.md` End record, `plugfest/schedule-format-p1.md` Rule E1).**
   - *Choice:*
     1. In `LeaseService.tla`, `PropC1_4` formalizes `C1.4`'s exact antecedent (`EnvGoodFor(c)` requiring requester `c` up and unpaused, `Storage` up and connected, and a majority of `LeaseNodes` up and connected), with weak fairness only on internal grant-path progress actions (never on `FaultRestart`, `FaultHeal`, or `FaultHolderResume`). Although our model grantor does not consult `Storage` to issue a grant, every authored schedule in `testbed/schedules/model-[x]-*.yaml` ensures `s` is up and connected whenever a `Grant` trigger is awaited.
     2. In `work/check`, `Fault` records on `"env"` are replayed across all feasible alias resolutions. If an active post-crash `Request` lacks a matching non-prior `Grant` AND `C1.4`'s environment condition holds at the end of the trace: `work/check` outputs `C1.4 FAIL` when `End.reason == "quiescent"` (per Rule E1, bounded wait for in-flight work expired), and `C1.4 UNDETERMINED` when `End` is missing or `End.reason` is `"trigger"` or `"bound"`, or when unresolved fault aliases make the final environment condition ambiguous. When all eligible active requests were granted — or when `C1.4`'s environment condition does not hold at the end of the trace — `work/check` outputs `C1.4 PASS`.
   - *Why:* Treating false antecedent as `C1.4 PASS` matches TLA+ temporal implication (`P => Q`) in `PropC1_4`, while reserving `UNDETERMINED` for finite traces that stopped before quiescence or have genuinely ambiguous fault-alias targets. Ensuring `s` is connected during `Grant` steps in our schedules avoids false liveness hangs against legal implementations that consult storage during grant issuance.
END 385a584118573d41

BEGIN 385a584118573d41 R103
[Schedule Format Interpretations] - Implementation: Schedule runner handles pending requests/writes per client.
END 385a584118573d41

BEGIN 385a584118573d41 R104
[Encoding Interpretations] **Event Record Structure**
END 385a584118573d41

BEGIN 385a584118573d41 R105
[Contract Interpretations] - Clause: "Each grant carries a token strictly greater than every token previously granted"
END 385a584118573d41

BEGIN 385a584118573d41 R106
[Failure Model Interpretations] - Implementation: Pause/Resume actions modify the `paused` set.
END 385a584118573d41

BEGIN 385a584118573d41 R107
[Checker and schedules] - **C1.1, F1.1, F1.2.** Each Grant event is counted once. A reused token fails
  across recorders. A descent fails within a recorder. With several
  recorders, distinct tokens can still leave grant order ambiguous because
  `grantor_term` identifies an incarnation without defining order.
END 385a584118573d41

BEGIN 385a584118573d41 R108
[Schedule Format Interpretations] - Rule T1: Steps wait for their triggers. Workload steps wait for clients to be ready.
END 385a584118573d41

BEGIN 385a584118573d41 R109
- **C1.1, `grantor_term`.** The encoding calls it "which grantor incarnation
  issued it". I record the issuing leader's **current term at emission**, not
  the entry's term. A committed entry can be applied by a later leader, and the
  ledger of grants is ordered by the incarnation that issued them; using the
  emission term keeps a node's own grants in seq order and different
  incarnations in term order. (Using the entry's term would let two
  incarnations share a term in the trace and destroy the order.)
END 385a584118573d41

BEGIN 385a584118573d41 R110
- **C1.1, token identity.** The contract says a grant's token is "an integer"
  strictly greater than every earlier one, and that the lease nodes' agreement
  is the implementation's business. I chose the token = the raft log index of
  the committed grant entry. Reading: raft commit order is the grantor's order,
  so index-granting satisfies "strictly greater than every token previously
  granted".
END 385a584118573d41

BEGIN 385a584118573d41 R111
- **Initial fence (C1.2).** Before any accept, the highest accepted token is 0. `highest_before` on the first decision is 0. Tokens start at 1.
END 385a584118573d41

BEGIN 385a584118573d41 R112
[Contract Interpretations] - Rationale: Full temporal logic verification is complex; we verify the effect rather than the temporal property.
END 385a584118573d41

BEGIN 385a584118573d41 R113
[Contract Interpretations] - Interpretation: Simplified to check if a grant was issued when enough nodes are up.
END 385a584118573d41

BEGIN 385a584118573d41 R114
[Encoding Interpretations] - All event records follow the exact schema in `encoding-v1.md`.
END 385a584118573d41

BEGIN 385a584118573d41 R115
[Model] - **C1.2, C1.3, F1.1, F1.2.** Storage has a durable ledger and models acceptance
  and reply delivery separately. An enabled write deposits a request on
  storage's side while connected. Storage can process that delivered request
  after a cut or restart. Reply delivery requires a connected, running client.
  The receiver may obtain a reply after reconnection through a fresh send
  from the stored decision. Writes attempted across a cut produce no arrival
  transition. Among writes deposited at storage, decisions and replies can
  occur in any order. Acceptance of the first positive token compares
  against a model-local zero sentinel.
END 385a584118573d41

BEGIN 385a584118573d41 R116
[Contract Interpretations] - Interpretation: All granted tokens across all clients must be unique. The model tracks tokens per grantor and ensures each Grant action produces a token > grantorTerm.
END 385a584118573d41

BEGIN 385a584118573d41 R117
[Schedule Format Interpretations] **Trigger Arming**
END 385a584118573d41

BEGIN 385a584118573d41 R118
15. **Client memory of an old token (rule T3, `token: stale`).** The schedules
    that write `token: stale` assume the client still remembers its last token
    after a newer grant, including after local expiry, and does not remember
    it across a crash. That is why `model-crash-restart` does the stale write
    before it crashes `c1`.
END 385a584118573d41

BEGIN 385a584118573d41 R119
3. **Initial `highest_before` sentinel and literal "only if" (`contract/v1.md` `C1.2`, `WriteAccept`, `WriteReject`):**
   - *Concern:* `contract/v1.md` does not mandate a specific initial integer for `highest_before` prior to the first acceptance, and phrases `C1.2` as "accepts a write only if its token is at least the highest token storage has accepted."
   - *Choice & Why:* Storage `s` initializes `highestAccepted` to `0` (with tokens starting at `1`) and accepts iff `token >= highestAccepted`. In `work/check`, any consistent initial `highest_before` prior to the first `WriteAccept` is accepted (requiring `token >= highest_before` on that first `WriteAccept`), and thereafter every `WriteAccept` and `WriteReject` must report `highest_before == highest_accepted` and every `WriteAccept` must satisfy `token >= highest_accepted`. `WriteReject` with `token >= highest_before` is not treated as a `C1.2` safety failure because `C1.2` states "only if" rather than "if and only if."
END 385a584118573d41

BEGIN 385a584118573d41 R120
1. **Process recording `Grant` events (`contract/v1.md` Observable events, `plugfest/encoding-v1.md`, `plugfest/schedule-format-p1.md` Rule A1).**
   - *Choice:* `Grant(client, key, token, lifetime, grantor_term)` is produced and recorded by the issuing lease node (`n1`, `n2`, or `n3`), whereas `Request`, `WriteAttempt`, and `WriteAck` are recorded by the client and `WriteAccept`/`WriteReject` by storage. In `work/check`, any non-`"env"` `proc` string on `Grant` is accepted and added to the lease-node set.
   - *Why:* `contract/v1.md` explicitly annotates `WriteAck` as "recorded by the client on receipt" while annotating `Grant` with `grantor_term` identifying the grantor incarnation; `plugfest/schedule-format-p1.md` Rule A1 defines `grantor` as "the node that issued the most recent `Grant` event" and notes leadership before the first `Grant` is not observable, which requires `Grant.proc` to name the issuing lease node. Accepting any non-`"env"` string in `work/check` avoids rejecting implementations that use alternative process identifiers.
END 385a584118573d41

BEGIN 385a584118573d41 R121
- **Workload faults.** `request` and `write` steps are recorded as `Fault` records whose `action` is the `do:` mapping as written, aliases unresolved. `seq` starts at 1 and increases by 1 per record on that process. Gaps are not produced on purpose; the checker allows them and rejects duplicates.
END 385a584118573d41

BEGIN 385a584118573d41 R122
- **Process names.** The schedule format's shape and the recipe fix `n1`, `n2`, `n3`, `c1`, `c2`, and `s`. A schedule with any other set is rejected.
END 385a584118573d41

BEGIN 385a584118573d41 R123
[Failure Model Interpretations] **F1.1 Crash-stop**
END 385a584118573d41

BEGIN 385a584118573d41 R124
4. **C1.2 is one direction (C1.2).** "Accepts only if token ≥ highest" does not
   require storage to accept every legal token. The checker fails an accept
   below the running ledger and a `highest_before` that disagrees with it. It
   does not fail a reject of a token that was high enough. The model's storage
   rejects exactly when `token < ledger`.
END 385a584118573d41

BEGIN 385a584118573d41 R125
- **C1.3, checker.** "Told a write succeeded only after storage accepted it"
  is undecidable in the ordering sense without a cross-process clock, so the
  checker verifies the checkable content of the clause: every accepted
  `WriteAck` for `(key, token)` has a matching `WriteAccept` for that
  `(key, token)`, and a matching `WriteAttempt` by the same client. A success
  ack with no acceptance is a FAIL. (The trace's `End` and the processes' own
  seq do not give the ack-before-accept relation.)
END 385a584118573d41

BEGIN 385a584118573d41 R126
- **E1, E2, End.** The event bound counts service and Fault records. End is
  terminal metadata. The runner caps waiting at 512 ticks since the last
  step or run start. A quiescent schedule whose steps all ran uses
  `End(quiescent)` when the workload drains or this wait expires. An
  unfinished schedule or an exhausted event budget uses `End(bound)`.
  A bound with an unmet end condition is scored as
  `UNEXPLAINED end unreachable` only in the absence of a witnessed clause
  failure. The checker itself prints the four clause verdicts.
END 385a584118573d41

BEGIN 385a584118573d41 R127
[Contract Interpretations] - Clause: "If a majority of lease nodes and storage stay up and connected... that requester eventually obtains a grant"
END 385a584118573d41

BEGIN 385a584118573d41 D1 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D2 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D3 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D4 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D5 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED an unanswered request lacks a completed quiescent wait
END 385a584118573d41

BEGIN 385a584118573d41 D6 (trace T4)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED a partition is active at the end
END 385a584118573d41

BEGIN 385a584118573d41 D7 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D8 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault alias could not be resolved and a requester has no grant
END 385a584118573d41

BEGIN 385a584118573d41 D9 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D10 (trace T4)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED an unanswered request lacks a completed quiescent wait
END 385a584118573d41

BEGIN 385a584118573d41 D11 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D12 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED qualifying recovery interval is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D13 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D14 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D15 (trace T4)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED qualifying recovery interval is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D16 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D17 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D18 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D19 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED an unanswered request lacks a completed quiescent wait
END 385a584118573d41

BEGIN 385a584118573d41 D20 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D21 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D22 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED an unanswered request lacks a completed quiescent wait
END 385a584118573d41

BEGIN 385a584118573d41 D23 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault aliases are unresolved in the trace, so the final connected component is not known
END 385a584118573d41

BEGIN 385a584118573d41 D24 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D25 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED a partition is active at the end
END 385a584118573d41

BEGIN 385a584118573d41 D26 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D27 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D28 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D29 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault aliases are unresolved in the trace, so the final connected component is not known
END 385a584118573d41

BEGIN 385a584118573d41 D30 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D31 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D32 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D33 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault aliases are unresolved in the trace, so the final connected component is not known
END 385a584118573d41

BEGIN 385a584118573d41 D34 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D35 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED a partition is active at the end
END 385a584118573d41

BEGIN 385a584118573d41 D36 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D37 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D38 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D39 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault alias could not be resolved and a requester has no grant
END 385a584118573d41

BEGIN 385a584118573d41 D40 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D41 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D42 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D43 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D44 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED qualifying recovery interval is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D45 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D46 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED qualifying recovery interval is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D47 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED a partition is active at the end
END 385a584118573d41

BEGIN 385a584118573d41 D48 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D49 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D50 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D51 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D52 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D53 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D54 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D55 (trace T4)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault aliases are unresolved in the trace, so the final connected component is not known
END 385a584118573d41

BEGIN 385a584118573d41 D56 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D57 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D58 (trace T2)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED run ended by trigger; liveness not assessable
END 385a584118573d41

BEGIN 385a584118573d41 D59 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order between recorders is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D60 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D61 (trace T6)
clause C1.1. On the same trace, one checker says: PASS
Another says: UNDETERMINED grant order across producers is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D62 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D63 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D64 (trace T3)
clause C1.4. On the same trace, one checker says: PASS
Another says: UNDETERMINED fault alias could not be resolved and a requester has no grant
END 385a584118573d41

BEGIN 385a584118573d41 D65 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 D66 (trace T1)
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
END 385a584118573d41

BEGIN 385a584118573d41 D67 (trace T5)
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
END 385a584118573d41

BEGIN 385a584118573d41 T1
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END 385a584118573d41

BEGIN 385a584118573d41 T2
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"event": "End", "proc": "env", "reason": "trigger", "seq": 2}
END 385a584118573d41

BEGIN 385a584118573d41 T3
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n1", "seq": 1, "token": 3}
{"action": {"request": "c2"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c2", "event": "Request", "key": "k", "proc": "c2", "seq": 1}
{"action": {"cell": "F1.2", "partition": [["grantor", "c1", "s"], ["rest"]]}, "event": "Fault", "proc": "env", "seq": 3, "step": 3}
{"event": "End", "proc": "env", "reason": "bound", "seq": 4}
END 385a584118573d41

BEGIN 385a584118573d41 T4
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"action": {"cell": "F1.2", "partition": [["c1", "s"], ["rest"]]}, "event": "Fault", "proc": "env", "seq": 3, "step": 3}
{"action": {"request": "c2"}, "event": "Fault", "proc": "env", "seq": 4, "step": 4}
{"client": "c2", "event": "Request", "key": "k", "proc": "c2", "seq": 1}
{"event": "End", "proc": "env", "reason": "bound", "seq": 5}
END 385a584118573d41

BEGIN 385a584118573d41 T5
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END 385a584118573d41

BEGIN 385a584118573d41 T6
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n1", "seq": 1, "token": 3}
{"action": {"cell": "F1.1", "crash": "grantor"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "Grant", "grantor_term": 3, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 6}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END 385a584118573d41
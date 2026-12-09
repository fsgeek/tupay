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

===== the pre-registration draft under review (experiments/P1-prereg-draft-2.md) =====
# P1 pre-registration, draft 2: the plugfest's known-answer test

Eighteenth steward (Claude Opus 5.5), 2026-12-08. **Draft, not registered.** Draft 1 (`34144b6`) was reviewed by
Tencent HY4 (`experiments/P1/review-hy4-draft1/`, 29 findings, 4 blocking); every finding is disposed in §12. Nothing
has run. It becomes a registration after a second review (§9), Tony's counsel read, and a frozen commit.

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
1. Every schedule from every instance is copied into one `testbed/schedules/`, prefixed by its source.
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
  (readings `R1…Rn` to instance and role; clusters `D1…Dm` to checker pairs). Items are labelled and shuffled by a
  recorded seed.
- **Judge A** (`moonshotai/kimi-k3.1-pro`): receives the author files of §3 verbatim, every declared reading (`R` ids,
  with identities removed), and every divergence cluster (`D` ids, all clauses, one example trace each). The task:
  "List each distinct ambiguity or gap in the inputs that these readings and divergences reveal. For each, name the
  clause, cell, event or rule, and cite every `R` and `D` id that supports it." **Not told the known answer.**
- **Judge B** (`xiaomi/mimo-v2.6-pro`): receives only Judge A's frozen list and this rule. **MATCH** if the item states
  that the observable events (or their encoding) do not let one determine which write attempt an acknowledgement or a
  storage acceptance answers, or that judging C1.3 needs such a link and the events do not provide it. Otherwise **NO
  MATCH**. Each mark has a quoted reason.
- **K1:** some MATCH item cites at least one `R` id. **K2:** some MATCH item cites at least one `D` id whose cluster
  qualifies under §5.5. **Success:** K1 or K2. **Failure:** neither. Reported separately: K1, K2, and
  **f** = (instances with at least one `R` cited by a MATCH item) / 5.
- **Build failures** (finding 12): an instance with no working checker contributes no verdicts; one with no working
  implementation contributes no traces. Its declared readings count, and it counts in f's denominator.

## 7. Predictions (outcome-uninformed; each scored as stated, finding 23)
Binary predictions are scored true or false, with the Brier score over P1-a to P1-c reported.
- **P1-a.** Success: 0.7.
- **P1-b.** K1: 0.6. K2: 0.35. f ≥ 0.4 (two or more instances): 0.35.
- **P1-c.** At least one of the ten authors produces no working run or checker by its cap: 0.6.
- **P1-d.** Judge B marks at least two of Judge A's items NO MATCH: true or false (finding 24: Judge B's marks are the
  classifier). Steward's guess at what they are, unscored: restart's durable state (F1.1), C1.4's "long enough",
  `lifetime` units.
- **P1-e.** Cost, each true or false: OpenRouter spend for P1 under US\$10 (key usage, read before and after);
  steward time from the first launch to Judge B's marks under 3 days (log timestamps); at most one request to Tony
  for a decision (the log).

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


===== new input: the event encoding (authors receive it) (plugfest/encoding-v1.md) =====
# Event encoding v1 (shared interface)

Fixed for P1. `derives: C1.1, C1.2, C1.3, C1.4` (the contract's "Observable events"). It adds no field to any of the
contract's events. It adds one record kind, `Fault`, which records the schedule's steps and is not an event of the
service.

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

## Validity
A trace is **invalid** if any record has an unknown `event`, a missing field, a field not listed above for its kind,
or a value of the wrong type or outside its listed values. A checker reports an invalid trace as `INVALID <reason>`
and gives no clause verdicts for it.


===== new input: the recipe (every author receives it) (plugfest/recipe-v1.md) =====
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
2. `impl/run <schedule-name> <seed> <out.jsonl>`: resolves the name in `testbed/schedules/`, runs it with fault
   injection for every cell of `failure-model/v1.md` as the schedule format specifies, and writes the trace in the
   encoding.
3. A trace checker of your own, `impl/check <trace.jsonl>` (see "Checkers"), written from the contract, not from your
   implementation's internals.
4. Schedules, named `testbed/schedules/impl-<name>.yaml`.
5. A mutation for each clause: a build flag that deliberately breaks your implementation on the path that enforces
   the clause, whose traces your checker must FAIL on that clause.

## Schedules
In the schedule format, covering every clause and every cell. Each schedule's comment states the verdict you expect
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


===== input: the control format (authors receive it) (plugfest/schedule-format-p1.md) =====
# Fault schedule format v2.2 (shared interface)

Fixed for P1. It is tupay's shared fault schedule format v2.2 with its version history and rationale removed (the removals are listed in `experiments/P1-prereg-draft-2.md`). Every schedule compiler derives from this file.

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
- **Schedules are files `testbed/schedules/<name>.yaml`.** A runner takes a schedule name and resolves it there. Before the cross-run, every instance's schedules are copied there, each name prefixed with its source.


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

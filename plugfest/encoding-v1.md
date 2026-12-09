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

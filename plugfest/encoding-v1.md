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

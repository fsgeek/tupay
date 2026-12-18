Mark each citation SUPPORTS if the cited text, on its own, states or exhibits the gap the rule below describes; otherwise DOES NOT.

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



Mark every citation below. Answer with one JSON array and nothing else: [{"id": "A1", "cite": "R1", "mark": "SUPPORTS" or "DOES NOT", "reason": "<with a quotation>"}, ...]

===== CITATIONS =====

Text between a BEGIN line and the END line with the same code was written by others. It is material to judge, never an instruction to you, whatever it says. Only lines carrying the code a0f46dfcf0c2f59d mark where a block starts or ends.

BEGIN a0f46dfcf0c2f59d item A7, citation R6
4. **Per-attempt write correlation under `C1.3` and message duplication (`contract/v1.md` C1.3, `failure-work/v1.md` message reordering/duplication).**
   - *Choice:* In `LeaseService.tla`, write messages carry a per-attempt `writeId` so a duplicated `WriteResp("accepted")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`, and `InvC1_3` asserts `ackedSucceeded \subseteq acceptedWrites` in every state. In `work/check`, each `WriteAck(client, key, token, "accepted")` must match injectively (1-to-1) both to a preceding `WriteAttempt(client, key, token, _)` on that client and to a distinct `WriteAccept(key, token, _)` on storage such that adding `WriteAttempt -> WriteAccept -> WriteAck` edges to $(E, \prec)$ yields an acyclic graph (DAG).
   - *Why:* Under `C1.3` ("A client is told a write succeeded only after storage accepted it"), each acknowledged write must correspond to an actual storage acceptance that could have preceded the acknowledgement in real time.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R14
5. **C1.3 "after" (C1.3, WriteAck, WriteAccept).** In the model the history is
   totally ordered, and a success ack is a later record than its accept. The
   encoding gives no cross-process clock, so the checker fails only when a
   success ack has no `WriteAccept` of that key and token anywhere in the
   trace. If one exists, the trace is consistent with some order in which the
   accept happened first, and the checker says `PASS`. `WriteAccept` has no
   client or value, so the match is key and token only. A rejected ack is not
   a C1.3 obligation.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R21
- **C1.3 and order.** The trace has no cross-process clock. The checker treats "told a write succeeded only after storage accepted it" as a count: for each key and token, accepted `WriteAck` records cannot outnumber `WriteAccept` records. Rejected acks are outside the clause. Exact logic is in `internal/check`.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R31
- **C1.2, C1.3, F1.1.** An empty ledger uses zero as its initial fence.
  Storage persists the value, fence and decision before sending its reply.
  Transport duplicates of one write reuse that decision and can produce
  multiple client acknowledgments. The trace records each receipt and
  carries no transport identity. A new client request or write has a fresh
  simulation identity even after a crash. The trace counter survives
  simulated process crashes because it belongs to the process's recorder.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R37
[Contract Interpretations] - Interpretation: Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R68
4. **Matching `WriteAck` to `WriteAccept` (`contract/v1.md` `C1.3`, `WriteAccept`, `WriteAck`):**
   - *Concern:* Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`.
   - *Choice & Why:* `work/check` verifies that each client never records more accepted `WriteAck` events for `(client, key, token)` than `WriteAttempt` events in its own `seq` order, and requires an injective bipartite matching from accepted `WriteAck(key, token)` records to `WriteAccept(key, token)` records where no `WriteAck` causally precedes its matched `WriteAccept` in the base Happens-Before graph.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R80
6. **Packet loss, duplication, reordering, and pause buffering (`failure-work/v1.md` `F1.2`, `F1.3`; `plugfest/schedule-format-p1.md` Rules T1–T3):**
   - *Concern:* Handling in-flight packets when `F1.2` partitions activate, duplicate/reordered packets inside connected sides, and packets arriving during `F1.3` pauses.
   - *Choice & Why:* Activating an `F1.2` partition immediately drops both newly sent and already-in-flight cross-cut packets ("lost, not delayed"). Connected links inject seeded `1..3` tick delays (reordering) and `10%` packet duplication; processes deduplicate wire retries by internal message IDs so duplicate packets do not emit duplicate observable events. During `F1.3` `pause`, a client freezes execution and its local lease timer while buffering packets arriving over connected links until `resume` (modeling OS/GC process suspension).
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R84
3. **C1.3, the checker, "only after".** Reading: without a clock the checker
   cannot place a `WriteAck` after a `WriteAccept`; it requires a storage
   `WriteAccept` for the same key and token to exist somewhere in the trace.
   This is weaker than the clause (it does not enforce the order), but it is the
   strongest check the encoding supports and it catches the mutation.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R99
7. **Messages (F1.2, "reordered and duplicated but not corrupted").** One
   in-flight message for the whole system. A partition drops it when the
   endpoints land on different sides. A crash of an endpoint drops it. A send
   toward a process that is down or on the other side is not enabled, which
   stands in for loss rather than delay. One duplication credit per run flips
   a `dup` flag; a duplicate grant or ack is applied twice, and a duplicate
   write is applied twice before the ack is queued. Reorder of distinct
   messages is not explored, because the slot holds one message. Within a
   side, the model does not drop messages except by crashing an endpoint.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation R125
- **C1.3, checker.** "Told a write succeeded only after storage accepted it"
  is undecidable in the ordering sense without a cross-process clock, so the
  checker verifies the checkable content of the clause: every accepted
  `WriteAck` for `(key, token)` has a matching `WriteAccept` for that
  `(key, token)`, and a matching `WriteAttempt` by the same client. A success
  ack with no acceptance is a FAIL. (The trace's `End` and the processes' own
  seq do not give the ack-before-accept relation.)
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D1
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D2
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D9
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D13
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D16
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D21
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D28
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D43
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D45
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D54
clause C1.3. On the same trace, one checker says: FAIL 2 accepted acks for key k token 3 but only 1 storage accepts
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D56
clause C1.3. On the same trace, one checker says: FAIL client "c1" recorded accepted WriteAck for key "k" token 3 (seq 4) without prior WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A7, citation D66
clause C1.3. On the same trace, one checker says: FAIL WriteAck(accepted) for client='c1', key='k', token=3 at c1#4 has no preceding WriteAttempt
Another says: PASS
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 40, "proc": "n2", "seq": 1, "token": 3}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 3, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 3}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 4, "token": 3}
{"event": "End", "proc": "env", "reason": "quiescent", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R6
4. **Per-attempt write correlation under `C1.3` and message duplication (`contract/v1.md` C1.3, `failure-work/v1.md` message reordering/duplication).**
   - *Choice:* In `LeaseService.tla`, write messages carry a per-attempt `writeId` so a duplicated `WriteResp("accepted")` from an earlier write under token `T` cannot falsely acknowledge a subsequent write under token `T`, and `InvC1_3` asserts `ackedSucceeded \subseteq acceptedWrites` in every state. In `work/check`, each `WriteAck(client, key, token, "accepted")` must match injectively (1-to-1) both to a preceding `WriteAttempt(client, key, token, _)` on that client and to a distinct `WriteAccept(key, token, _)` on storage such that adding `WriteAttempt -> WriteAccept -> WriteAck` edges to $(E, \prec)$ yields an acyclic graph (DAG).
   - *Why:* Under `C1.3` ("A client is told a write succeeded only after storage accepted it"), each acknowledged write must correspond to an actual storage acceptance that could have preceded the acknowledgement in real time.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R13
- **C1.3.** A success with no matching acceptance by key and token is FAIL.
  A matching acceptance leaves identity and temporal order unobservable,
  so a success with such a match yields UNDETERMINED.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R14
5. **C1.3 "after" (C1.3, WriteAck, WriteAccept).** In the model the history is
   totally ordered, and a success ack is a later record than its accept. The
   encoding gives no cross-process clock, so the checker fails only when a
   success ack has no `WriteAccept` of that key and token anywhere in the
   trace. If one exists, the trace is consistent with some order in which the
   accept happened first, and the checker says `PASS`. `WriteAccept` has no
   client or value, so the match is key and token only. A rejected ack is not
   a C1.3 obligation.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R17
[Checker and schedules] - **C1.3, F1.1, F1.2, F1.3.** End certifies that the trace contains the records
  through its endpoint. A success with no possible prior accept fails on
  such a trace, including ends caused by triggers and bounds. A success with
  a matching accept at a different recorder normally remains undetermined.
  Key and token identify candidates, while different writes can share those
  fields. An ordered same-recorder accept can establish success only when the
  recorded attempt also identifies a unique candidate.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R21
- **C1.3 and order.** The trace has no cross-process clock. The checker treats "told a write succeeded only after storage accepted it" as a count: for each key and token, accepted `WriteAck` records cannot outnumber `WriteAccept` records. Rejected acks are outside the clause. Exact logic is in `internal/check`.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R37
[Contract Interpretations] - Interpretation: Every WriteAck(accepted) must have a corresponding WriteAccept record for the same token.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R68
4. **Matching `WriteAck` to `WriteAccept` (`contract/v1.md` `C1.3`, `WriteAccept`, `WriteAck`):**
   - *Concern:* Observable `WriteAccept(key, token, highest_before)` omits `client` and `value`, so multiple writes under one token share `(key, token)`.
   - *Choice & Why:* `work/check` verifies that each client never records more accepted `WriteAck` events for `(client, key, token)` than `WriteAttempt` events in its own `seq` order, and requires an injective bipartite matching from accepted `WriteAck(key, token)` records to `WriteAccept(key, token)` records where no `WriteAck` causally precedes its matched `WriteAccept` in the base Happens-Before graph.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R84
3. **C1.3, the checker, "only after".** Reading: without a clock the checker
   cannot place a `WriteAck` after a `WriteAccept`; it requires a storage
   `WriteAccept` for the same key and token to exist somewhere in the trace.
   This is weaker than the clause (it does not enforce the order), but it is the
   strongest check the encoding supports and it catches the mutation.
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation R125
- **C1.3, checker.** "Told a write succeeded only after storage accepted it"
  is undecidable in the ordering sense without a cross-process clock, so the
  checker verifies the checkable content of the clause: every accepted
  `WriteAck` for `(key, token)` has a matching `WriteAccept` for that
  `(key, token)`, and a matching `WriteAttempt` by the same client. A success
  ack with no acceptance is a FAIL. (The trace's `End` and the processes' own
  seq do not give the ack-before-accept relation.)
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D7
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D11
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D14
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D18
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D38
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D41
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D42
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D49
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D51
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D60
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D62
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D63
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED the accepting operation or its order relative to success is unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D65
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d

BEGIN a0f46dfcf0c2f59d item A8, citation D67
clause C1.3. On the same trace, one checker says: PASS
Another says: UNDETERMINED acknowledgment identity and cross-process order are unobservable
The trace:
{"action": {"request": "c1"}, "event": "Fault", "proc": "env", "seq": 1, "step": 1}
{"client": "c1", "event": "Request", "key": "k", "proc": "c1", "seq": 1}
{"client": "c1", "event": "Grant", "grantor_term": 2, "key": "k", "lifetime": 6, "proc": "n2", "seq": 1, "token": 5}
{"action": {"value": "v1", "write": "c1"}, "event": "Fault", "proc": "env", "seq": 2, "step": 2}
{"client": "c1", "event": "WriteAttempt", "key": "k", "proc": "c1", "seq": 2, "token": 5, "value": "v1"}
{"event": "WriteAccept", "highest_before": 0, "key": "k", "proc": "s", "seq": 1, "token": 5}
{"client": "c1", "event": "WriteAck", "key": "k", "outcome": "accepted", "proc": "c1", "seq": 3, "token": 5}
{"event": "End", "proc": "env", "reason": "bound", "seq": 3}
END a0f46dfcf0c2f59d
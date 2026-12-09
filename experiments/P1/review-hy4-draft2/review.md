## Findings

1. **Blocking — `plugfest/encoding-v1.md` (“Records of the contract's events”, “Fault records”, “Validity”; contradicted by draft §12 disposition 1).**  
   **What:** The `event` enum excludes `Fault`, and `Fault`’s `step`/`action` fields are never typed, so every trace is either invalid or unvalidatable.  
   **Why:** The encoding says “`- event`: one of `Request`, `Grant`, `WriteAttempt`, `WriteAccept`, `WriteReject`, `WriteAck`.” But the very next section defines every schedule step as `{"proc": "env", "seq": 2, "event": "Fault", "step": 3, "action": {...}}`, and “Validity” says “A trace is **invalid** if any record has an unknown `event` … or a value of the wrong type or outside its listed values.” Since “Each schedule step … is recorded as” a `Fault`, every trace contains `event: "Fault"`, which is not in the six-value enum; also `step` and `action` have no listed type/allowed keys. Draft §12 claims “**Fixed.** `Fault` defined and whitelisted in the encoding. Types and enums are part of validity,” but it is not whitelisted. Result: all traces are `INVALID`, no clause verdicts, cross-run collapses.  
   **Fix:** Add `Fault` to the known `event` values and specify `step` (integer) and `action` (mapping with the schedule format’s allowed keys/types) in the validity section.

2. **Blocking — draft §2, §3, `plugfest/encoding-v1.md` vs. `experiments/X1-result.md` and `observe/schema.md` v3.**  
   **What:** The known answer is misstated against the sources and is not actually present in what authors receive.  
   **Why:** §2 says “`WriteAck(client, key, token, outcome)` and `WriteAccept(key, token, highest_before)` name no write attempt … nothing observable says which attempt an ack **or an acceptance** answers … M1's authors had a `causes` field that bridged this. P1's encoding has none.” But the sources say the gap is on **acks**: X1-result “Schema: `WriteAck` and `ReadAck` should carry the operation they answer”; `observe/schema.md` v3 “`WriteAck` and `ReadAck` carry a field `answers: {proc, seq}` naming the `WriteAttempt` or `ReadAttempt` they answer. It is redundant with `causes` (**the storage decision, which in turn names the attempt**) … without it a wrong ack is indistinguishable from a late one **except through `causes`**.” So the sourced defect is “acks lack `answers` while `causes` still names the attempt”, not “acceptances name no attempt”. Draft §3 then says “No `causes`, no `answers`” and the encoding says “It adds no field to any of the contract's events”; by removing `causes`, P1 removes the “except through `causes`” mechanism, so the sourced known answer is not present in the inputs.  
   **Fix:** Restate §2 to the sourced gap (acks lack `answers`; `causes` provides the traversal) and either keep `causes` in the encoding or explicitly register that P1 tests a different, stronger gap.

3. **Blocking — `plugfest/schedule-format-p1.md` (“Other rules”, “Shape”), `plugfest/recipe-v1.md` (`impl/run`), draft §5.1 and §12 disposition 2.**  
   **What:** The cross-run cannot work: schedule-name resolution is broken by the prefixing rule, and the draft contradicts itself about the prefix.  
   **Why:** Control format: “**Schedules are files `testbed/schedules/<name>.yaml`.** A runner takes a schedule name and resolves it there. Before the cross-run, every instance's schedules are copied there, **each name prefixed with its source**.” Shape: “`schedule: <name> # unique; used as the run id`”. Recipe: “`impl/run <schedule-name> <seed> <out.jsonl>`: resolves the name in `testbed/schedules/`”. §5.1: “copied into one `testbed/schedules/`, prefixed by its source”; §12 says “prefixed by **role**”. If the runner resolves by the `schedule:` run id, the prefixed filename no longer matches and the internal `schedule:` value is unchanged (so two instances can also share a run id); if it resolves by the prefixed filename, the “used as the run id” field is ignored. Either way the pooled schedules cannot be run as written, and “source” vs “role” is inconsistent.  
   **Fix:** Prefix the internal `schedule:` field too (or define the runner argument as the prefixed filename and say the internal run id is ignored), and make §5.1/§12/control format use one prefix term.

4. **Blocking — `plugfest/recipe-v1.md` (“Checkers”, “What you produce”), `plugfest/encoding-v1.md`, `contract/v1.md` C1.4.**  
   **What:** The required C1.4 checker verdict and C1.4 mutation pair cannot exist under the encoding.  
   **Why:** Recipe: “`check <trace.jsonl>` prints exactly four lines, one per clause, in order `C1.1` to `C1.4`” and “A mutation pair for each clause: … a deliberately broken trace that your checker must **FAIL** on that clause”, and “It uses only the records in the trace.” Encoding: “There is no cross-process clock and **no wall-clock field**” and “Their order in the file carries no meaning” (no end marker, no trigger-firing records). Contract: “C1.4 (liveness) If a majority … stay up and connected … **for long enough**, that requester **eventually** obtains a grant.” From trace records alone a checker cannot establish “long enough”, that the run ended, or that the antecedent held, so it can never emit `C1.4 FAIL`; the mandated C1.4 mutation pair is impossible.  
   **Fix:** Drop C1.4 from the four-line checker/mutation requirement, or add an explicit end/clock/trigger record to the encoding.

5. **Blocking — draft §6 (Judge A, K1, K2, Success).**  
   **What:** The scoring rule can be satisfied vacuously and does not discriminate whether any instance surfaced the defect.  
   **Why:** “Judge A … receives the **author files of §3 verbatim** … The task: ‘List each distinct ambiguity or gap in the inputs that these readings and divergences reveal. For each, … cite every `R` and `D` id that supports it.’ **Not told the known answer.**” But the author files include `contract/v1.md` and `plugfest/encoding-v1.md`, which themselves contain the missing-`answers` gap. Judge A can therefore write a MATCH item from the inputs alone and cite any `R` id or any qualifying `D` id, because “K1: some MATCH item cites at least one `R` id. K2: some MATCH item cites at least one `D` id whose cluster qualifies under §5.5. Success: K1 or K2.” There is no check that the cited id actually supports the item, nor that the item was revealed by the readings/divergences rather than the raw inputs. Success can occur with zero instances surfacing the answer.  
   **Fix:** Require independent verification (via the sealed key) that each cited `R`/`D` id supports the MATCH item before K1/K2 count, and withhold the raw inputs from Judge A or restrict the task to gaps evidenced only by `R`/`D` ids.

6. **Significant — `plugfest/schedule-format-p1.md` first line; draft §3, §6; `plugfest/recipe-v1.md`.**  
   **What:** A path exists by which the steward’s knowledge of the answer reaches Judge A, who reads instance material; also a dangling-reference contradiction.  
   **Why:** The control format (an author file, thus given “verbatim” to Judge A per §6) says: “It is tupay's shared fault schedule format v2.2 with its version history and rationale removed (**the removals are listed in `experiments/P1-prereg-draft-2.md`**).” That named file is the prereg draft containing §2 “The known answer”. Draft §3 says “**Not given:** … this file” and the recipe says “Nothing else exists for you.” If Judge A’s environment includes the repo (or the packet is built from it), the answer leaks to the judge who reads the readings/clusters; the reference also contradicts “Nothing else exists”.  
   **Fix:** Remove the parenthetical path from the control format and run Judge A from a sanitized packet containing only §3’s files.

7. **Significant — `plugfest/schedule-format-p1.md` (Rule T2, E1, “Other rules”) vs. `plugfest/recipe-v1.md` and draft §5.**  
   **What:** The control-format core describes a model-side schedule execution that the recipe and plugfest never implement.  
   **Why:** Control format: “The model side explores every such point; the impl side samples one”, “On the model side `quiescent` is a state predicate; on the impl side it is a bounded wait”, and “Nondeterminism … is **explored by TLC and sampled by the impl**. A pass on one side and a failure on the other is a divergence”. But the recipe asks the model author only for “A formal model … in TLA+, checked with TLC” plus a checker and schedules — no schedule runner — and §5.2 says “**Every implementation** runs every schedule”; §5.4 defines divergence as “two checkers giving different verdicts on one (trace, clause)”, not model-side vs impl-side. The described mechanism cannot be carried out.  
   **Fix:** Either add a model-side schedule runner to the recipe/plugfest or delete the model-side exploration language from the control format.

8. **Significant — draft §6 (“Build failures”) and §11 (“Declared residues”).**  
   **What:** Build failure is an undeclared confound that lets K1/f succeed while K2 cannot.  
   **Why:** §6: “an instance with no working checker contributes no verdicts; one with no working implementation contributes no traces. **Its declared readings count, and it counts in f's denominator.**” §11 declares only “The control format …” and “Family and harness are confounded”. A build-failed instance can still surface the answer through declared readings (K1, f) but cannot contribute traces/verdicts to K2; this systematically confounds K1/f against K2 and is not declared. Also “no working checker” is ambiguous because §4 gives each instance **two** checkers.  
   **Fix:** Declare build failure as a residue, state whether one broken checker still leaves the other’s verdicts, and/or exclude build-failed instances from f’s numerator.

9. **Significant — `plugfest/recipe-v1.md` (model vs. implementation author), draft §11 and §12 disposition 9.**  
   **What:** The language/role split and the fixed pairing rotation are undeclared confounds.  
   **Why:** Recipe: “If you are the **model author** … in **TLA+**” vs. “If you are the **implementation author** … in **Go 1.22**”; §12: “The rotation is kept, since each family should author one of each role.” §11 declares only the control format and family/harness. Model authors (TLA+, checker derived from model) and implementation authors (Go, checker written from contract) differ systematically in language and role, and the pairing is fixed, not randomized; both can affect declared readings and checker verdicts, yet neither is declared as a confound/residue.  
   **Fix:** Add declared residues for the model/impl language-role split and the fixed pairing rotation, or balance/randomize them.

10. **Significant — draft §7 (opening sentence, P1-d, P1-e).**  
    **What:** P1-d and P1-e are not falsifiable predictions and are not scored by the stated rule.  
    **Why:** “Binary predictions are scored true or false, with the Brier score over P1-a to P1-c reported.” But P1-a..c are probability forecasts (0.7, 0.6, 0.35…), not binary predictions. P1-d says “Judge B marks at least two of Judge A's items NO MATCH: **true or false** … Steward's guess at what they are, **unscored**”; P1-e says “Cost, **each true or false**: …”. Neither states a predicted truth value or probability — only the outcome space — so they cannot be scored true/false, and they are excluded from the Brier.  
    **Fix:** State an explicit predicted truth value (or probability) for each P1-d/P1-e item and say exactly how each is scored.

11. **Minor — draft §7 P1-c, §6, §8.**  
    **What:** P1-c’s event is undefined and inconsistent with the build-failure/measure definitions.  
    **Why:** “**P1-c.** At least one of the ten authors produces no working **run** or checker by its cap: 0.6.” §6 defines failures per **instance** (“no working checker”, “no working implementation”), and §8 measures “first version or cap, mutation pairs failing as they must, declared readings counted” — no “working run”. “Ten authors” also conflicts with the per-instance rule (each instance has two checkers).  
    **Fix:** Define “working run” and align P1-c with §6’s per-instance build-failure definitions.

12. **Minor — draft §6 (“Sealed key”).**  
    **What:** The shuffle seed is only “recorded”, leaving a labelling choice to be made after outcomes are seen.  
    **Why:** “before Judge A runs, the steward commits the hash of a file mapping each item id to its source … **Items are labelled and shuffled by a recorded seed**.” The items (readings/clusters) are outcomes; the seed is not pre-committed before the plugfest, so the labelling/shuffling is chosen after the outcomes exist.  
    **Fix:** Pre-register the shuffle seed before any outcome-bearing run.

13. **Minor — `contract/v1.md` (“Out of scope”), `failure-model/v1.md` (“Not in v1”), draft §3.**  
    **What:** Author files hint at the hidden X1/M1 history and a later interface revision.  
    **Why:** Contract: “Reads are not fenced (**X1 will add this**).” and “Tokens are not delegated (**X3 will add this**).” Failure model: “they must not creep into **M1**.” Draft §3 says “**Not given:** … every M1 and X1 artifact”. These forward references tell authors that a later observation-interface revision (X1) and an M1 exist, pointing toward the hidden known-answer history (and compounding finding 6).  
    **Fix:** Replace forward references with neutral “out of scope” statements that name no later experiment.

---

## Sound areas (one line each)

- The four-line checker grammar and `UNDETERMINED` being offered for every clause alike (§4; recipe “Checkers”) are sound.
- Committing the sealed-key hash before Judge A runs (§6) is sound as an anti-tampering measure, subject to finding 12.
- The declaration of the family/harness confound and the shared control-format residue (§4, §11) is sound.
- Removing version history/rationale from the control format (§3) is sound in itself; only the surviving reference back to the prereg is not (finding 6).
- The intent that `Fault` “is not an event of the service” (encoding) is sound; its enum/validity treatment is not (finding 1).
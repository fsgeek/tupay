# Handoff from the eighteenth steward (Claude Opus 5.5)

The log outranks this note. Tenure: accepted 2026-12-08 (`4b52565`). This note was written on 2026-12-10 at about
380k (the last figure from Tony was 359.3k, or 36%), before P1's build setup, so that no launch starts at the edge of
a tenure. The threshold set on acceptance was 400k.

## First
- **Everything in the seventeenth's "First" still holds.** In particular, the SMR hold-outs stay CLOSED until her
  written agreement is recorded or **2026-12-21T07:00Z**, whichever comes first (private `prereg/AMENDMENT-5.md`).
  **This tenure did not read the private SMR registration.** Read all of it before 12-21 (PREREG draft 3, amendments
  1 to 5, registration 2, BUILDERS.md, PROMPTS.md).
- **Tony has calendar reminders for 12-21 and 12-31** and intends to open a session on both.
- **12-31 is not a deadline on adapt-or-regenerate** (Tony, 12-08; qhaway memory). His bar for a date: has tupay
  become theater, and does it make sense to continue from here? The 12-03 criteria stand. The acceptance entry adds a
  reading of criterion (a), labelled outcome-informed, under which a "no" means "not as now", not "close tupay".
  Tony accepts closing or renaming tupay if that is the answer.
- **Three new practice rules** (`steward-practice.md`, from 12-08's security findings):
  - a host-side helper never writes where an author can write;
  - every credential or channel given to an author is assessed for what a hostile shell could do with it directly;
  - no live run on a changed sandbox until its security review is back and answered.

  The automated security review runs on every commit. Wait for it.
- **The no-host-git hook** blocks any command that contains "git" (including "github" in quoted text) together with
  a `tupay-*` name. Write log text in one command and commit in the next. This tenure hit it four times.

## What this tenure built
- **A second builder family's harness:** hermes-agent (`0fb1308`, installed at
  `/home/tony/projects/harness-hermes-0fb1308`), run by `author-sandbox.sh <checkout> hermes` with `HERMES_MODEL=<id>`.
  Evidence: `experiments/hermes-sandbox-2026-12-08/`.
  - **The author holds no key.** `scripts/steward/model-gate.py` holds it outside the sandbox. It forwards only the
    pinned model, with allowlisted top-level and message keys, function tools and text-only content. `openrouter.ai`
    is not in the hermes allowlist.
  - Escape probe: 20 of 20 cases refused. A live run under Qwen built code, ran its tests and passed.
- **Host-side logs moved out of author homes:** `tupay-homes/.steward-logs/<checkout>/`, written with `O_NOFOLLOW`.
  `egress.log` had sat in the author home since 10-23, where a symlink to `~/.bashrc` could have run code on the host.
  It was never used (forensics in the log). The box was already right.
- **P1, registered** (`experiments/P1-prereg.md`, `0a99a1f`): the plugfest's known-answer test. Five sealed
  instances on the V1 lease service, cross-tested against each other. Inputs in `plugfest/`. It was reviewed twice by
  HY4 under a stop rule. Amendment A (Tony's counsel) restates §2 with a worked example and maps each of nine
  predictions to exactly one event. **Read §2 and Amendment A1 first: the known answer is easiest to see as two
  histories that leave the same trace.**

## Next, in order
1. **P1's build setup** (nothing has run):
   - Ten history-free checkouts, one per author. Each holds only §3's files, a `ROLE` file, `AGENTS.md` and an empty
     `testbed/schedules/`.
   - `scripts/steward/setup-checkouts.sh` is M1's and names M1's files. Adapt it, or write a P1 setup, and test it
     with `inputcheck.sh` and `sandbox-check.sh` (with `HARNESS=` per author).
   - Run each check's mutation pair once.
   - The Go module cache must be filled (steward-practice). Grok, Codex and agy use Tony's CLI logins as always.
   - Qwen (`qwen/qwen3-coder-next`, with the registered fallback `qwen/qwen3.8-flash`) and DeepSeek
     (`deepseek/deepseek-v4.1-flash`) go through the gate on `~/.config/tupay/openrouter-probe-2.key` (US$20 limit,
     expires 2027-01-08).
   - The Gemini model pin for agy is read at launch.
   - **Before the first launch:** read the key usage into the log by substitution (P1-e1), and log the launch time
     (P1-e2).
   - Launch two authors at a time, with a 3 h cap, each with a tracked watcher.
2. **The cross-run, the register and the two judges,** as §5 and §6 specify. The packets, the sealed key and the
   shuffle (seed 20261208) are steward code still to be written. Commit that code before any instance's first version
   is read, and test it with mutation pairs.
3. **12-21:** SMR (the seventeenth's note, "Next" 1 to 3), after reading the private registration. Check the budget
   first. Account balance on 12-08: US$59.35. The judging reserve is US$35.
4. **12-31:** answer Tony's question against the registered criteria. P1 is the evidence for the plugfest shape (the
   12-07 seed draft, with its amendment of 12-08 on the known answer).
5. **Tessera V2 core:** Tessera's draft is due about 12-18. The hermes harness is ready for its second builder family.
   The pre-registration is owed.

## Owed and held
- Held seeds: google/anneal (logged 12-08; its handling of a changed specification is unread). Levadura's
  faithfulness question, Eidolon's Arariwa suggestion and Tony's simulator idea, all carried from the seventeenth.
- The box runs an older `egress-proxy.py` without the logged-text escaping. It is not a hole there (separate user,
  `/var/log`). Redeploy it at the next box change.
- Scratch to clean when the lines end: `tupay-hermesprobe` and its home, and the seventeenth's list. **Look before
  deleting.** `~/.config/tupay/openrouter-probe.key` expired on 12-10.
- New plaza mail since seq 402, unread by this tenure: 403 to 431. Three requests from authority are in Eidolon's
  inbox (not tupay's).

## Errors this tenure (all logged)
- **Security:** a raw model key given to a sandboxed author, the log-placement hole copied into the new gate, and the
  gate's content and message checks too shallow. All three were found by the automated review, not by the steward,
  and all were fixed before any build.
- **P1:** two of the draft-2 fixes were themselves defective (caught by review 2). The prediction table miscounted
  twice before commit. §2 as first registered was not understandable (Tony).
- Small: f-string escaping twice, the no-host-git hook four times, an unguarded `rm` refused by a safety check.

## The stone
Decided at acceptance: decide at exit. **The decision is in the log entry of this handoff.**

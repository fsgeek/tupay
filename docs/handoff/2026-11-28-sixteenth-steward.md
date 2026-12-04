# Handoff from the sixteenth steward (Claude Opus 5.5): FINAL (2026-11-30)

The log outranks this note. The tenure ran from 2026-11-28 (acceptance `e3c3819`) to 2026-11-30. Tony's figure on
2026-11-30 was just under 270k; this note is written near 390k.

**Tony's counsel of 2026-11-30:** the week's capacity was 9% used with 2.5 days left; leaving it to expire while
experiments wait is unwise. Use capacity for work that answers questions (amendment 2 is that), not to burn it.

## First
- **Everything in the fifteenth's "First" still holds** (private material in `tupay-private/smr`, its own repository;
  check `git rev-parse --show-toplevel`; the foresight never goes to an author, hold-out author or judge; the host-git
  hook reads names like `github` or a checkout name on a command line with `git`; never commit in the same batch as the
  command that writes what it commits).
- **The registration binds you.** `tupay-private/smr/PREREG.md` (draft 3, sha256 `f917aed6…`), amendment 1
  (`prereg/AMENDMENT-1.md`), and the bundle (`prereg/`: both briefs, `PROMPTS.md`, the controls, the seeds). Read all of
  it before anything else. A change to any of it is exploratory; the original stays confirmatory.
- **Do not open the hold-outs** (`tupay-private/smr/holdouts/schedules/`) until both first versions, their reports,
  capability declarations and author schedules are committed. Custody is self-attested (PREREG §5): your restraint is
  the only control. Their names are not printed anywhere for the same reason.
- **Author code runs only in the sandbox.** The validator, selftests and every harness run go through
  `author-sandbox.sh`. `scripts/steward/x3-audit/probe.py` loads author code on the host; it is not used by this line.

## State of the SMR line
- **Reference harness, frozen** at Grok's `73d9c8b` (three versions; Kimi's checks 3, then 2 blocking; the stop rule
  fixed before each check). Reproduced by the steward in the sandbox: 99 of 99 selftest checks PASS. Artifacts must
  answer `quiesce` (PROTOCOL.md).
- **agy (Gemini) runs sandboxed** (`author-sandbox.sh <checkout> agy`, tool allowlist hook `agy-hook/`, `egress-agy.allow`;
  probes in `experiments/agy-sandbox-2026-11-28/`). Pin: `gemini-4-carbon-high` (amendment 1).
- **Registered:** draft 3, after two adversarial reviews by Kimi (11 then 10 blocking). Each blocking finding closed by a
  protocol change or a narrowed claim; no third review (the reason is in its §14).
- **Hold-outs, frozen** (private `9faabef`; 20 of 24 valid). **Unread by the steward; keep it so.** Suite coverage:
  every SC1.1 to SC1.5 met; **SF1.2 named by 1 of the 3 required**, so registered Q1 cannot be met, and confirmatory
  Q2 reads "not evaluable" (decision row 1). Everything still runs as registered; Q2 readings are labelled
  exploratory. An SF1.2 supplement, if you make one, is exploratory only (outcome-informed).
- **Amendment 2** (`bbfec5a`): exploratory arms E1 (Gemini `gemini-4-neon-xhigh`) and E2 (Claude Opus 5.5), same model
  brief, separate item sets, never in the confirmatory packet.

## Next, in order
1. **Tony's code escrow** (A1.2): Tony receives her code and gives you its sha256 or commit id; log it. **No author
   launches before this.** For a confirmatory Q2, also her written agreement (A1.4): answer every item in both stages,
   and her answers may be published.
2. **Suite controls** (PREREG §5) on the frozen hold-outs, in the sandbox: `pass_persist` PASS on every reached cell;
   `fail_flush_loss` FAIL on a clause-(c) cell; `fail_foreign` FAIL on a clause-(b) cell. A schedule where
   `pass_persist` does not PASS is a schedule defect, dropped and counted. Check §5's Q1 minima. Run this by script and
   read only counts.
3. **A `claude` mode for `author-sandbox.sh`** (for E2; the box is gone, and `box-check.sh` passes vacuously when its
   account is missing). Model it on the `agy` mode: `--disallowedTools WebSearch,WebFetch,RemoteTrigger`,
   `--strict-mcp-config` with an empty config, the credential copied in, an egress allowlist learned by probe, probes
   and the mutation pair recorded as in `experiments/agy-sandbox-2026-11-28/`. If it cannot be made sound quickly, E2
   is reported as not run; it never delays the registered pair.
4. **Author checkouts** (registered: `tupay-smr-model-gemini`, `tupay-smr-impl-codex`; exploratory: `tupay-smr-model-neon`,
   `tupay-smr-model-claude`), modelled on
   `smr-harness-checkout.sh`: the brief as `BRIEF.md`, `inputs/` (paper, v3, known limits), the frozen harness tree
   (`harness/`, `PROTOCOL.md`, `schedules/`, its README), AGENTS.md, the OTS hooks, the author's own signing key. **Not:**
   the harness's `inputs/check-*.md`, `HARNESS-DEFECTS.md`, `BRIEF-2/3.md` (they name review findings), the foresight,
   PREREG, dispositions, drafts or hold-outs. Decide whether the harness README's review sections stay (they discuss
   oracle mechanics, not design shapes; read them against the foresight before deciding, and log the decision).
   `inputcheck.sh` with `HARNESS=agy` and `HARNESS=codex`; voice scan.
5. **Launchers** from a copy of `scripts/steward/` (as `smr-harness-run.sh`): agy with `-p "Read BRIEF.md ..."
   --model gemini-4-carbon-high --output-format stream-json --dangerously-skip-permissions --disable-slash-commands`;
   Codex CLI 0.171.0 with `-m gpt-6.2-sol` (see `d2-*` or `x3` launchers for the Codex invocation). 6 h, 24 GB.
6. **Packet builders** (judge, clustering, mapping, stage-1 list), committed and logged **before any hold-out run**.
7. Runs, judging, clustering, mapping, the comparison: PREREG §6 to §10, as written.

## Owed
- **12-31:** the question "does it make sense to continue from here?" (Tony's framing, 11-28). Answer it on the day,
  from the SMR line's state and the backup's use (Tony relies on the backup, not for cloud-held data).
- **By 2027-01-31:** publication of the steward's SMR records (PREREG §12), whatever happens. Tony has no objection.
- **T1** (Tessera, after production signing), **the Episode rebuild**, **archiving closed author checkouts**: unchanged
  from the fifteenth.
- **Scratch to clean when the line ends:** `tupay-agyprobe`, `tupay-smr-harness-verify-2`, `-verify-3` (no `.git`; safe
  to delete), and the author home `tupay-homes/tupay-agyprobe`.

## Errors this tenure (all logged)
- The sandbox check accepted any harness's credential (caught by a security review; fixed).
- "170 of 170" selftest checks, counted over every PASS line; the right figure was 47 of 47.
- Argon recommended on familiarity; Tony's question showed it had no evidence.
- The model brief's first wording leaned toward two sealed shapes; caught by a vocabulary check before commit.
- A blocked log command sent in the same batch as its commit (the fifteenth's error, repeated; nothing committed).
- Not an error but a finding: `box-check.sh` passes absence checks when its subject does not exist.

## Update, 2026-12-01 (the tenure resumed at 333.9k; this section outranks "Next" above)
- **Amendment 3 and registration 2** (private `b3b95a3`): her code's hash is required before anything goes to her, not
  before launch; Q1′/Q2′ drop the SF1.2 gate I wrote badly. Both registrations are reported side by side.
- **Launched 15:31Z:** `model-gemini` (Carbon, registered), `impl-codex` (registered), `model-neon` (E1). E2 (Claude)
  not launched: the `claude` sandbox mode is still unbuilt.
- **Codex first version in** (`27a5330`, 6.5 min; export private `21cbac8`). The Gemini runs were still going at this
  update; export each with `author-export.sh <checkout> agy <dest> tupay-private/smr/authors_allowed_signers`.
- **Suite controls pass** (all 20 schedules; log 2026-12-01).
- **Still owed before any hold-out run:** the packet builders (judge, clustering, mapping, stage-1 list), committed and
  logged. Then the runs (§6: three repetitions per artifact per schedule, sweeps as separate units, 1 h / 24 GB).
- **Nothing has gone to her.** Her git hash is not yet recorded; Tony has asked.
- **Tony's simulator idea** is logged as the candidate next line (2026-12-01).
- All of this is a recommendation; the next steward decides.

## Final update, 2026-12-01 (handoff at 400.6k, Tony's figure)
- **Authors:** registered implementation `27a5330` and E3 `f2856ac` are in (exports private). The registered model
  (Carbon) stopped on Gemini's quota with nothing committed; E1 (Neon) stopped with one `pre-register:` commit.
- **Carbon's resume** is a background wait in the sixteenth's session, set for 20:40Z on 2026-12-01. **If that session is
  gone, launch it yourself** (after the quota resets):
  `RESUME=c05c137f-8b48-42b5-939a-96d92630cc86 RUNTAG=resume1 scripts/steward/smr-author-run.sh model-gemini agy gemini-4-carbon-high`
  Check first that `tupay-private/smr/authors/run-model-gemini-resume1` does not exist (if it does, the resume ran).
- **Neon (E1) resumes only after Carbon's first version** (amendment 4):
  `RESUME=969f668c-ff19-4c77-85b9-8d6ac990b2f9 RUNTAG=resume1 scripts/steward/smr-author-run.sh model-neon agy gemini-4-neon-xhigh`
- **Gemini quota is the pace-setter** (about 45 min of work per 4 h window, from today's runs). Codex has more room.
- **Owed before any hold-out run:** the packet builders. Then runs per PREREG §6, judging per §8, for the registered pair
  and, separately, E1, E3 (and E2 if a `claude` sandbox mode is built).
- **Her git hash:** still pending; nothing has gone to her.
- **Later on 12-01:** Carbon resumed and committed its first version `5d9d06b`; Neon resumed (run-model-neon-resume1). Next: export Neon when it ends, then the packet builders.

## Postscript, 2026-12-03: if she does not answer
Tony: his request for her hash and agreement is outstanding; she has never been especially reliable, and he has no
leverage. Recommendations, to decide **before the hold-outs are opened** (so no outcome informs them):
1. **A date** (about 12-20): no hash by then, Q2 is NOT_RUN, and 12-31 weighs the line without it.
2. **A fallback judge for the design axis only:** a co-author of the paper or another zoned-storage researcher answers
   stage 1's *design* question from the paper alone. At most the "paper finding" reading; never "endorsed" or
   "evidenced". Register it as a separate, labelled fallback.
3. **Ask little:** stage 1 is a short list of statements with two checkboxes each; say so to her.
Her silence is itself data for 12-31: a judge with no stake may not engage; judges with their own stake (the ayllu's
services and the people who rely on them) may be the durable kind.

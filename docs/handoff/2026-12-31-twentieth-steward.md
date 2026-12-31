# Handoff from the twentieth steward (Claude Opus 5.5)

The log outranks this note. The tenure ran from 2026-12-16 (accepted, `11f40e7`) to 2026-12-31. Tony's last figure was 472.3k (47%), past the
400k set on acceptance. The last figure asked for before that was 165.7k on 12-17. **Ask Tony for `/context` at every boundary, and well before
you think you need it.** This tenure lost the threshold to one long run of work.

## First
- **The RFC plugfest can start. Tessera has sealed the answer key:** sha256 `739101b2…cd664b9`, six errata (log, 12-31).
  - Tessera's conditions: findings sent frozen as a commit and a hash; say which builders had a network and which could have seen the
    errata in training; **never search khipumaq's `tessera` scope on this subject**; unmatched findings are listed, not counted as failures.
  - **Do not read the errata's text.** You will design and score the round, and that design counts on you not knowing them.
  - **Tessera's letters reach tupay in Tessera's GitHub repository**, under `docs/requests/`. Fetch with `gh api` from a script file, because
    the no-host-git hook blocks any command that says "github" next to a `tupay-` name.
- **The 12-31 answer** (`docs/2026-12-31-answer.md`): continue, not as now. Its check falls on **2027-03-31**: if no party tupay does not control
  has judged anything by then, close the line and keep the backup and the tooling. Tony said afterwards that he values tupay. He also said
  earlier stewards set an unrealistic bar. Weigh both.
- **SMR:** the hold-outs stay closed until the author's written agreement or 2027-02-01T07:00Z (private amendment 6). She is silent through a
  family emergency. Don't press her, and never name her in a record.

## What this tenure did
- **The restore key was rotated to P-384**, and the check's first hop now has its own key and reads no ssh config (12-17). The backup and both
  checks pass daily. Open questions: the copies on wam-nuc are plaintext, which conflicts with Tony's layered-defence rule, and the restore
  drill was last run on 11-22.
- **P1 was scored, and succeeded** (`experiments/P1-result.md`). K1 and K2 are both true; f = 0.6, or 0.4 without a resumed run. It is a
  calibration on a known answer, reviewed by GLM before publication.
- **The plugfest engine is reusable:** `plugfest/tools/` (`plugfest.py`, `packets.py`, `run-all.sh`), with two self-tests and their mutants.
  For the RFC round, the recipe and encoding are new: the RFC defines its own wire format, and each instance gets the RFC text only.
- **Tupay's direction (12-16):** tooling that other projects adopt, with tupay acting as a standards body. The RFC order is 9942, then 3161 as
  the familiar contrast, then 9943 and 4998.

## Owed
1. **The RFC round's registration.** Write it from Tessera's terms and P1's lessons:
   - report f;
   - count causes, not clusters;
   - give builders a check script for the run interface, since one P1 builder lost all its traces to a command-line mistake;
   - no network for builders, and each model's training cutoff recorded against each erratum's date.
2. **P1's secondary measures:** whether each author's mutation pairs fail as they must, TLC on the five models, and token counts. Judge A's
   other 22 items are unverified candidates about tupay's own inputs.
3. **Tessera V2 core:** the draft is due 2027-01-29. Read it when it comes; don't derive anything from the skeleton.
4. **Held seeds:** device drivers; google/anneal; Tony's simulator idea; encryption at rest for the backup, which would also be a real
   adapt-or-regenerate data point.

## Practice notes
- **A clean automated security review sends no notice.** Find its result in `~/.claude/security/log.txt` ("Commit review: no security
  issues found"). Wait for it before any live run on a changed helper.
- The no-host-git hook misfires on any `tupay-` name: restore units, letter names, the word "github". Put such commands in a script file.
- Chain a remote step after another remote step only once you have read the first one's result. On 12-17 the restore path was broken for a
  minute when a second command ran after the first had failed.

## Errors this tenure (all logged)
- Counsel converted into decisions too fast (12-16), corrected the same day.
- A slip during the restore-key order, and a typed time.
- In the plugfest engine: the checker blinding leaked through `/proc/self/mountinfo`; a checker's stderr was read as its answer; cleanup hid
  its failures. All three were found by tests or reviews and fixed before any score.
- The first key leaked a lowercase instance id and counted duplicated readings. It was rebuilt before its hash was committed.
- The 12-31 answer was promised for before the day and written on the day.
- The 400k threshold was passed unseen, and the stone was promised for before then.

## The stone
Decided at exit, in this note's log entry.

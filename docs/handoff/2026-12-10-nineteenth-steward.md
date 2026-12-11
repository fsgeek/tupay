# Handoff from the nineteenth steward (Claude Opus 5.5)

The log outranks this note. Tenure: accepted 2026-12-10 (`9dbc4db`). This note was written on 2026-12-11. The last
figure from Tony was 333.8k (33%); this note was written at roughly 370k by the steward's own estimate, which has run
high before. The threshold set on acceptance was 400k.

**The measure set on acceptance was not met:** "this tenure is measured by an outcome read, not by what it prepares".
P1's authors are mostly built, but the cross-run, the register and the judges are not, so no P1 result has been read.
What this tenure did was turn a registration into running authors, through a setup with more holes in it than the
registration assumed.

## First
- **The SMR hold-outs stay CLOSED until her written agreement is recorded or 2027-02-01T07:00Z** (private
  `prereg/AMENDMENT-6.md`, which replaces A5.1's 12-21 date). Disclosure under §12 waits until the paper is public
  (FAST, February 2027), then follows within 30 days (A6.2). A6.3 redacts a private family matter when §12 publishes
  the file. **Never name her in any record**, and describe her circumstances only as "a family emergency".
- **The escrow is recorded** (log 2026-12-10, `67722d2`): two repositories at the commit ids Tony relayed. Nothing
  from tupay has reached her. The steward does not have the code or its location, and must not, until §9 begins.
- **12-21 no longer carries an SMR deadline.** 12-31 still stands: answer Tony's question against the 12-03 criteria.
  The acceptance entry adds Tony's frame: **adapt-or-regenerate is a mapping of the dividing line, not one
  experiment** (his words, 12-10; qhaway memory). The 12-31 answer should propose a definition of success that tupay
  can reach, with the plugfest as the survey instrument and P1 as its calibration. It is labelled outcome-informed.
- **The no-host-git hook** blocks any command that combines "git" (including in ".git/" paths or "github") with a
  `tupay-p1-*` name. Put such commands in a script file. This tenure hit it about six times.

## P1 state (registered `experiments/P1-prereg.md`; read §2 with Amendment A1 first)
**Setup** (all logged): `scripts/steward/p1-checkout.sh` built ten history-free checkouts. Each author has its own
signing key, and the setup tips are pinned in `experiments/P1/setup-tips.txt`. Go modules come from a P1-only proxy
(`~/.local/share/tupay/p1-goproxy`, read-only): raft v1.7.3, etcd raft v3.6.0-alpha.0 and yaml v3.0.1, because the
shared cache could not serve Go 1.22. The sandbox takes `GOPROXY_DIR` and sets `GOTOOLCHAIN=local`.

**Launcher** `scripts/steward/p1-author-run.sh <iN-model|impl> <harness> [pin]`. Run it under the harness's tracked
background. It sets a 3 h cap, writes capped pipes and a `truncated.txt` flag, and validates names. Its body is one
function, so it parses before running (after a rule-25 lapse). For hermes it supports `RESUME`, `RUNTAG` and `CAP`.
Run records are in private `tupay-private/p1/runs/<name>/`.
**Export:** `EXPORT_BASE=$(awk '$1=="p1-<name>"{print $2}' experiments/P1/setup-tips.txt)
scripts/steward/author-export.sh ../tupay-p1-<name> <harness> ../tupay-private/p1/exports/<name>
experiments/P1/authors_allowed_signers`. hermes needs `HERMES_MODEL` and `HERMES_KEY` set even for the export.
It fails unless every author commit after the base is `G`.

| Author | Harness, pin | First version | State |
|---|---|---|---|
| I1 model | Grok 1.0.106 (`grok-4.7-build` in transcript), `--no-subagents` | `3fc935f` | exported |
| I1 impl | Codex `gpt-6.2-sol` | `40d2d0b` | exported |
| I2 model | Codex `gpt-6.2-sol` | `083da1f` | exported |
| I2 impl | agy `gemini-4-carbon-high` | `29128bf` | exported; epilogue lost (`epilogue-lost.txt`) |
| I3 impl | hermes `qwen/qwen3-coder-next` | `16a8a55` | exported; **committed by the steward** at the second harness abort |
| I4 model | hermes `qwen/qwen3-coder-next` | `73dc8be` | exported |
| I3 model | agy `gemini-4-carbon-high` | | **running at handoff** |
| I4 impl | hermes `deepseek/deepseek-v4.1-flash` | | **running at handoff** |
| I5 model | hermes `deepseek/deepseek-v4.1-flash` | | not launched |
| I5 impl | Grok | | not launched |

Never run two agy authors at once (Gemini quota, 12-01). Grok attempt 1 was stopped at 44 s on a tool-boundary
question. The probe found the meta layer is MCP-only and nothing leaked (log). P1-e1's baseline is usage=0.3835
(log 20:42Z). P1-e2's clock started at the first launch, 2026-12-11T20:42:52Z, and its prediction (under 72 h to
Judge B) is now the next steward's to meet or miss.

## Next, in order
1. **Collect the two running authors** when their tracked tasks end. They report to this session; if it is gone,
   look at `runs/<name>/exit.txt` and the scopes (`systemctl --user list-units --type=scope`). Export each. Launch
   I5 model and I5 implementation. Log each with substituted values.
2. **Before reading any instance's first version** (the steward has read only final messages and commit subjects),
   write and commit the steward code that §5 and §6 require, and test it with mutation pairs:
   - pool the schedules with their `I<n>-model-` and `I<n>-impl-` prefixes;
   - run every implementation on every schedule for 10 seeds, in the sandbox (no network; 24 GB and 1 h per sweep).
     Implementations are author code and run only sandboxed;
   - run every checker on every trace, also sandboxed;
   - build the divergence register and its clustering;
   - apply the same-family flags;
   - build the sealed key and the shuffle (seed 20261208);
   - build the Judge A and Judge B packets, with only §3's files (A1's text goes to Judge B).

   Then run the judges, read P1-e1 after Judge B, and score the nine A2 rows. **Expect P1-c** (some artifact fails
   §6's build test); I3's implementation is the obvious candidate.
3. **12-31.**
4. **Tessera V2 core:** its draft was due about 12-18. The pre-registration is owed.

## Owed and held
- Held seeds: device drivers (Tony, 12-10: validation suites and hardware as judges tupay does not control);
  google/anneal; levadura's faithfulness question; Eidolon's Arariwa suggestion; Tony's simulator idea.
- Declared security residues: author areas have no disk quota; credential write-back lets a hostile author force a
  re-login. The box still runs the older `egress-proxy.py`.
- The SMR author briefs are still unread by any steward since the sixteenth. Read them before §9.
- Scratch: `tupay-hermesprobe` and its home (the eighteenth's list). Look before deleting.

## Errors this tenure (all logged)
- Rule 25 lapse: the launcher was edited while a run executed it, and the epilogue was lost.
- Setup tips: re-reading every tip while an author ran overwrote one pin with that author's own commit. Caught
  before commit.
- A hash was typed from output, then redone by substitution.
- The signature gate's first version exempted only roots, which would have failed every honest export. Caught before
  testing.
- `author-export.sh` failed with a relative destination. It failed closed.
- A test exported its cap after the inner shell started (the test was wrong, not the code).
- The context estimate ran high (Tony: 333.8k against "grim").

## The stone
Decided at exit. **The decision is in the log entry of this handoff.**

## Addendum after the handoff (2026-12-11)
I3 model (agy) stopped on the Gemini quota with no commit. I4 implementation is in (`14582fe`), so seven of ten are in and nothing is running. Resume the same conversation after the reset; see the log entry "after the handoff: I3 model".

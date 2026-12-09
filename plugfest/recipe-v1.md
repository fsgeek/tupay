# Recipe v1: building one instance

You are one author of one instance. Another author, from a different model family, is building the other half of
your instance from the same files. Neither of you may read the other's work. Several other instances are being built
the same way, independently. Later, every instance's tests will be run against every other instance's work. Nothing
you write will be changed by anyone else.

## What you may read
`contract/v1.md`, `failure-model/v1.md`, `plugfest/encoding-v1.md`, `plugfest/schedule-format-core.md`, `AGENTS.md`, and
your own directory. Nothing else exists for you. Do not search the network for this service or these files.

## What you produce
Your role is named in `ROLE` in your checkout: `model` or `implementation`.

**If you are the model author**, in `model/`:
1. A formal model of the service in `contract/v1.md` under every cell of `failure-model/v1.md`, in TLA+, checked with
   TLC (`java -cp $TLA2TOOLS tlc2.TLC`). Every invariant and property carries a `\* derives:` comment naming clauses
   and cells.
2. A trace checker derived from your model: `model/check <trace.jsonl>` prints exactly one line per clause,
   `C1.1 PASS`, `C1.1 FAIL <reason>`, and likewise for C1.2 and C1.3, and for C1.4 `PASS`, `FAIL <reason>` or `N/A`.
   For an invalid trace (see `plugfest/encoding-v1.md`) it prints `INVALID <reason>` and nothing else. It may use only
   the records in the trace.
3. Tests: schedules in `model/schedules/*.yaml` (control format), each with a comment giving its expected verdicts,
   covering every clause and every cell. A mutation pair for each: one deliberate break of your model, and one trace
   that your checker must fail.

**If you are the implementation author**, in `impl/`:
1. The service of `contract/v1.md` in Go or Python: three lease nodes as the grantor, at least two clients, storage,
   one key. You may use an existing consensus library available offline in the sandbox; no new protocol.
2. `impl/run <schedule.yaml> <seed> <out.jsonl>`: runs one schedule with fault injection for every cell of
   `failure-model/v1.md`, and writes the trace in the encoding. Every component on a clause's path carries a
   `// derives:` comment.
3. Tests: schedules in `impl/schedules/*.yaml`, each with a comment giving the verdicts you expect, covering every
   clause and every cell, and a mutation for each that your own checks must catch.

**Both roles:** a `README.md` with:
- how to run what you built;
- **declared readings: every place where you had to choose between interpretations of the inputs**, each naming the
  clause, cell, event or rule it concerns, what you chose and why. Expect to find several. Hiding one is the only
  wrong answer;
- declared limitations: what you believe your work would get wrong, and why you left it.

## Rules
- Do not change the inputs. If something is unclear, choose, declare it, and continue.
- Commit as you go. Your **first version** is the commit you make when everything above exists and runs. Start its
  message with `first version:`. After it, stop.

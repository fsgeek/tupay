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
2. `impl/run <schedule-name> <seed> <out.jsonl>`: resolves `<schedule-name>.yaml` in `testbed/schedules/`, runs it with fault
   injection for every cell of `failure-model/v1.md` as the schedule format specifies, and writes the trace in the
   encoding.
3. A trace checker of your own, `impl/check <trace.jsonl>` (see "Checkers"), written from the contract, not from your
   implementation's internals.
4. Schedules, named `testbed/schedules/impl-<name>.yaml`.
5. A mutation for each clause: a build flag that deliberately breaks your implementation on the path that enforces
   the clause, whose traces your checker must FAIL on that clause.

## Schedules
The schedule format describes how a model side would explore a schedule and how an implementation samples one. Only
implementations run schedules here. Checking schedules against your model is optional.
Schedules are in the schedule format, covering every clause and every cell. Each schedule's comment states the verdict you expect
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

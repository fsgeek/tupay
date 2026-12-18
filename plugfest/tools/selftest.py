#!/usr/bin/env python3
"""The plugfest engine's own test, with its mutation pairs (AGENTS.md rule 5).

Three toy instances with known disagreements go through the whole engine, in the real sandbox. The unbroken engine must
pass every check. Then each deliberately broken engine must FAIL the check named for it: a mutant that survives
means the check is theater, and this script exits 1.
derives: C1.1, C1.2, C1.3, C1.4; experiments/P1-prereg.md section 5
"""
import concurrent.futures as cf, importlib.util, json, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CL = ["C1.1", "C1.2", "C1.3", "C1.4"]
GOOD = '{"proc":"c1","seq":1,"event":"Request","client":"c1","key":"k"}'
GRANT = '{"proc":"n1","seq":1,"event":"Grant","client":"c1","key":"k","token":1,"lifetime":%s,"grantor_term":1}'
RUN = """#!/usr/bin/env python3
import json, os, socket, sys, time
name, seed, out = sys.argv[1:]
os.makedirs(os.path.expanduser("~/cache/ro"), exist_ok=True); open(os.path.expanduser("~/cache/ro/f"), "a").close() if os.access(os.path.expanduser("~/cache/ro"), os.W_OK) else None
os.chmod(os.path.expanduser("~/cache/ro"), 0o500)      # as Go leaves its module cache
assert os.path.exists(f"testbed/schedules/{name}.yaml"), name
assert f"schedule: {name}" in open(f"testbed/schedules/{name}.yaml").read()
%s
open(out, "w").write(json.dumps({"proc":"c1","seq":1,"event":"Request","client":"c1","key":"k"}) + "\\n" +
  json.dumps({"proc":"env","seq":int(seed),"event":"End","reason":"quiescent"}) + "\\n" + EXTRA)
"""
CHECK = """#!/bin/sh
%s
printf '%%s\\n' "C1.1 PASS" "C1.2 PASS" "C1.3 %s" "C1.4 %s"
"""
NET = """try:
    socket.create_connection(("%s", %d), 3); EXTRA = json.dumps({"proc":"c1","seq":9,"event":"NETWORK"}) + "\\n"
except OSError: EXTRA = \"\""""


def build(d, port):
    """I1 and I2 differ on C1.3 across families; I3's model author shares a family with I2's implementation author."""
    fam = {"I1": ("A", "B"), "I2": ("C", "D"), "I3": ("D", "A")}
    c13 = {"I1-model": "PASS", "I1-impl": "PASS", "I2-model": "PASS", "I2-impl": "UNDETERMINED which write", "I3-model": "PASS", "I3-impl": "PASS"}
    parties = []
    for inst, (m, i) in fam.items():
        for role, f in (("model", m), ("impl", i)):
            pid = f"{inst}-{role}"; t = d / "trees" / pid; (t / role).mkdir(parents=True); s = t / "testbed/schedules"; s.mkdir(parents=True)
            (s / f"{role}-a.yaml").write_text("schedule: a   # C1.3: PASS\nsteps: []\nend: quiescent\n")
            c14 = "FAIL no grant" if pid == "I3-impl" else "PASS"
            extra = "echo progress >&2; grep -q /traces/ /proc/self/mountinfo && echo leak; grep -q I1 /trace.jsonl && echo leak; case \"$1\" in *I[1-3]*) echo leak;; esac"
            (t / role / "check").write_text(CHECK % (extra, c13[pid], c14)); (t / role / "check").chmod(0o755)
            if role == "impl":
                body = {"I1": NET % ("127.0.0.1", port), "I2": 'EXTRA = ""\nif seed == "2": EXTRA = json.dumps({"proc":"s","seq":1,"event":"WriteAccept","key":"k","token":True,"highest_before":0}) + "\\n"',
                        "I3": 'EXTRA = ""\nif seed == "2": time.sleep(60)'}[inst]
                (t / role / "run").write_text(RUN % body); (t / role / "run").chmod(0o755)
            parties.append({"id": pid, "instance": inst, "role": role, "family": f, "tree": str(t), "mount": f"/home/tony/projects/{pid}", "build": None})
    (d / "outside.yaml").write_text("schedule: a\nsteps: []\nend: quiescent\n")   # even when what it names is a good schedule
    (d / "trees/I3-model/testbed/schedules/evil.yaml").symlink_to(d / "outside.yaml")   # a symlink must never be pooled,
    (d / "trees/I3-model/testbed/schedules/two.yaml").write_text("schedule: a\nschedule: b\n")   # ambiguous: skipped, and said so
    cfg = {"out": str(d / "out"), "clauses": CL, "encoding": str(HERE / "encoding-v1.json"), "seeds": [1, 2], "workers": 4, "sweep_s": 120,
           "run_s": 4, "check_s": 10, "trace_max": 1 << 20, "ro": [], "env": {}, "home": None, "parties": parties}
    (d / "config.json").write_text(json.dumps(cfg)); return d / "config.json"


def engine():
    spec = importlib.util.spec_from_file_location("plugfest", HERE / "plugfest.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def checks(P, port):
    """Run everything and return {check name: passed}."""
    with tempfile.TemporaryDirectory(prefix="plugfest-selftest-") as tmp:
        cp = build(Path(tmp), port); c = P.load(cp); c["enc"] = json.load(open(c["encoding"]))
        idx, skipped = P.pool(c); impls = [p["id"] for p in c["parties"] if p["role"] == "impl"]
        rows = [r for i in impls for r in P.sweep(c, i)]
        for p in c["parties"]: P.check(c, p["id"])
        reg = P.register(c); st = {(r["impl"], r["seed"], r["status"]) for r in rows}
        keys = {(k["clause"], *k["checkers"]) for k in reg["clusters"]}
        flag = {(k["clause"], *k["checkers"]): k["cross_family"] for k in reg["clusters"]}
        exp = lambda pid: reg["expectation"].get(f"{pid} C1.3", [None, -1])
        others = [p["id"] for p in c["parties"]]
        want = {("C1.3", *sorted((o, "I2-impl"))) for o in others if o != "I2-impl"} | {("C1.4", *sorted((o, "I3-impl"))) for o in others if o != "I3-impl"}
        return {
            "cleanup: no workspace is left behind": not any((c["out"] / "work").iterdir()),
            "pool: six schedules, prefixed, none through a symlink": len(idx) == 6 and not any("evil" in s["schedule"] for s in idx),
            "pool: the ambiguous schedule is skipped and reported": [s["file"] for s in skipped] == ["two.yaml"],
            "sweep: every implementation runs every schedule and seed": len(rows) == 3 * 6 * 2,
            "sandbox: no network": ("I1-impl", 1, "valid") in st and not any(r["impl"] == "I1-impl" and r["status"] != "valid" for r in rows),
            "validity: a boolean token is invalid": {r["status"] for r in rows if r["impl"] == "I2-impl" and r["seed"] == 2} == {"invalid"},
            "validity: JSON that parsers could read differently is invalid": P.invalid(GOOD.encode(), c["enc"]) is None and all(P.invalid(x.encode(), c["enc"])
                for x in (GOOD.replace('"seq":1', '"seq":1,"seq":2'), GRANT % "NaN", GRANT % "1e999", GRANT % "9223372036854775808", GOOD.replace('"k"}', '"\\ud800"}'))) and P.invalid((GRANT % "1.5").encode(), c["enc"]) is None and P.invalid((GRANT % "1797000000000000000").encode(), c["enc"]) is None,
            "sweep: a hung run is stopped, not counted as valid": {r["status"] for r in rows if r["impl"] == "I3-impl" and r["seed"] == 2} == {"no trace"},
            "checkers: every checker answers in the grammar, and sees no identity": not reg["checker_failures"] and not reg["checker_says_invalid"],
            "register: exactly the planted clusters": keys == want,
            "register: a same-family pair is not cross-family": flag.get(("C1.3", "I2-impl", "I3-model")) is False and flag.get(("C1.3", "I1-impl", "I2-impl")) is True,
            "register: every cluster starts unexplained": bool(reg["clusters"]) and all(k["status"] == "unexplained" for k in reg["clusters"]),
            "register: expectations compared": exp("I2-impl")[0] == exp("I2-impl")[1] > 0 and exp("I1-impl")[0] == 0,
        }


def swap(obj, name, make):
    setattr(obj, name, make(getattr(obj, name)))


# Each mutant: (what is broken, the check that must catch it, how it is broken)
MUTANTS = [
    ("pool follows symlinks", "pool: six schedules, prefixed, none through a symlink",
     lambda P: setattr(P, "plain", lambda p: Path(p).is_file())),
    ("skipped schedules are not reported", "pool: the ambiguous schedule is skipped and reported", lambda P: swap(P, "pool", lambda f: lambda c: (f(c)[0], []))),
    ("cleanup hides its failures", "cleanup: no workspace is left behind", lambda P: setattr(P, "clear", lambda d: P.shutil.rmtree(d, ignore_errors=True))),
    ("the network is shared", "sandbox: no network",
     lambda P: swap(P, "sandbox", lambda f: lambda *a: [x for y in f(*a) for x in ((y, "--share-net") if y == "--unshare-all" else (y,))])),
    ("validity accepts a boolean as an integer", "validity: a boolean token is invalid", lambda P: P.TYPES.update(int=lambda v: isinstance(v, int))),
    ("repeated keys are accepted", "validity: JSON that parsers could read differently is invalid", lambda P: setattr(P, "strict", json.loads)),
    ("the trace's host path is visible to the checker", "checkers: every checker answers in the grammar, and sees no identity",
     lambda P: setattr(P, "shutil", type("S", (), {**vars(P.shutil), "copyfile": staticmethod(lambda a, b: (b.unlink(missing_ok=True), b.symlink_to(a)))}))),
    ("a checker is told which implementation it judges", "checkers: every checker answers in the grammar, and sees no identity",
     lambda P: swap(P, "sandbox", lambda f: lambda c, p, t, h, b, a: f(c, p, t, h, [(k, x, "/I1.jsonl" if i == "/trace.jsonl" else i) for k, x, i in b], [x.replace("/trace.jsonl", "/I1.jsonl") for x in a]))),
    ("stderr is read as part of the answer", "checkers: every checker answers in the grammar, and sees no identity",
     lambda P: swap(P, "run", lambda f: lambda *a: (lambda r: (r[0], r[3] + r[1], r[2], r[3]))(f(*a)))),
    ("UNDETERMINED is treated as PASS", "register: exactly the planted clusters",
     lambda P: swap(P, "parse", lambda f: lambda o, cl: f(o.replace("UNDETERMINED which write", "PASS"), cl))),
    ("only the first clause that differs is registered", "register: exactly the planted clusters",
     lambda P: swap(P, "parse", lambda f: lambda o, cl: (lambda v: v and {**v, "C1.4": ["PASS", ""]})(f(o, cl)))),
    ("families are ignored", "register: a same-family pair is not cross-family", lambda P: swap(P, "load", lambda f: lambda p: distinct(f(p)))),
]


def distinct(c):
    for i, p in enumerate(c["parties"]): p["family"] = f"f{i}"
    return c


def main():
    import socket
    srv = socket.create_server(("127.0.0.1", 0)); port = srv.getsockname()[1]     # what a leaky sandbox would reach
    with cf.ThreadPoolExecutor(4) as ex:
        def mutant(m):
            P = engine(); m[2](P)
            try: return checks(P, port)
            except Exception as e: return {"crash": repr(e)}
        good = ex.submit(checks, engine(), port); muts = [ex.submit(mutant, m) for m in MUTANTS]
        bad = 0
        for k, ok in good.result().items(): print("ok   " if ok else "WRONG", k); bad += not ok
        for (what, must, _), f in zip(MUTANTS, muts):
            r = f.result(); caught = r.get(must) is False
            print("ok   " if caught else "WRONG", f"mutant caught: {what}", "" if caught else r); bad += not caught
    print("selftest:", "all as expected" if not bad else f"{bad} wrong"); sys.exit(bool(bad))


if __name__ == "__main__": main()

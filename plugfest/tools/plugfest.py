#!/usr/bin/env python3
"""Plugfest engine: run every implementation on every schedule, every checker on every trace, and register divergence.

usage: plugfest.py <config.json> pool | sweep <impl> | check <checker> | register
Reusable: which parties exist, their families, the clauses, the encoding and the limits all come from the config.
derives: C1.1, C1.2, C1.3, C1.4 (by the config's clause list); experiments/P1-prereg.md section 5, steps 1 to 5.
Standard library only. Author code runs only inside bubblewrap with no network; its outputs are handled as data.

Config: {"out": dir, "clauses": [...], "encoding": json file, "seeds": [...], "workers": n, "sweep_s": s, "run_s": s,
 "check_s": s, "trace_max": bytes, "ro": [[host, inside], ...], "env": {...}, "home": template dir or null,
 "parties": [{"id": "I1-impl", "instance": "I1", "role": "impl"|"model", "family": "...", "tree": dir,
              "mount": path inside, "build": [argv] or null}, ...]}
"""
import collections, concurrent.futures as cf, hashlib, json, os, queue, re, shutil, stat, subprocess, sys, threading, time
from pathlib import Path

SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,150}")


def load(path):
    c = json.load(open(path))
    c["out"] = Path(c["out"]); c["by"] = {p["id"]: p for p in c["parties"]}
    if len(c["by"]) != len(c["parties"]): raise SystemExit("duplicate party id")
    return c


def plain(p):
    """True for a regular file that is not a symlink: the only kind of author output the host opens."""
    try: return stat.S_ISREG(os.lstat(p).st_mode)
    except OSError: return False


def files_in(root, sub):
    """Regular files in root/sub. Author trees may hold symlinks, so no path component may be one."""
    d = Path(root)
    for part in Path(sub).parts:
        d = d / part
        if d.is_symlink(): return []
    return sorted(f for f in d.iterdir() if plain(f)) if d.is_dir() else []


# ---- step 1: pool the schedules ------------------------------------------------------------------------------------
def pool(c):
    dst = c["out"] / "schedules"; dst.mkdir(parents=True)
    index, skipped = [], []
    for p in c["parties"]:
        for f in files_in(p["tree"], "testbed/schedules"):
            if f.suffix != ".yaml": continue
            name = f"{p['id']}-{f.stem}"
            if not SAFE.fullmatch(name): skipped.append({"party": p["id"], "file": f.name, "why": "unsafe name"}); continue
            text = f.read_text(errors="replace")
            new, n = re.subn(r"^schedule:[ \t]*[^\s#]+", lambda _: f"schedule: {name}", text, flags=re.M)
            if n != 1: skipped.append({"party": p["id"], "file": f.name, "why": f"{n} schedule: fields"}); continue
            (dst / f"{name}.yaml").write_text(new)
            index.append({"schedule": name, "party": p["id"], "expected": expected(text, c["clauses"])})
    dump(c["out"] / "schedules.json", {"schedules": index, "skipped": skipped})
    return index, skipped


def expected(text, clauses):
    """Verdicts a schedule's comments state, where they say so plainly ('C1.3: PASS'); None where they do not."""
    comments = "\n".join(l[l.index("#"):] for l in text.splitlines() if "#" in l)
    out = {}
    for cl in clauses:
        found = set(re.findall(re.escape(cl) + r"\b[\s:=*`-]{1,5}(PASS|FAIL|UNDETERMINED)\b", comments))
        out[cl] = found.pop() if len(found) == 1 else None
    return out


# ---- the sandbox ---------------------------------------------------------------------------------------------------
def sandbox(c, party, tree, home, binds, argv):
    m = party["mount"]
    a = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--ro-bind", "/usr", "/usr",
         "--symlink", "usr/bin", "/bin", "--symlink", "usr/sbin", "/sbin", "--symlink", "usr/lib", "/lib",
         "--symlink", "usr/lib64", "/lib64", "--ro-bind", "/etc", "/etc", "--proc", "/proc", "--dev", "/dev",
         "--tmpfs", "/tmp", "--bind", str(home), "/home/tony"]
    for h, i in c.get("ro", []): a += ["--ro-bind", h, i]
    a += ["--bind", str(tree), m]
    for kind, h, i in binds: a += [f"--{kind}", str(h), i]
    for k, v in {"HOME": "/home/tony", "LANG": "C.UTF-8", "PATH": "/usr/bin", **c.get("env", {})}.items(): a += ["--setenv", k, v]
    return a + ["--chdir", m, *argv]


def workspace(c, party, where, src=None):
    """A private copy of the party's tree and a fresh home. Symlinks are copied as symlinks, never followed."""
    where = Path(where); where.mkdir(parents=True)
    shutil.copytree(src / "tree" if src else party["tree"], where / "tree", symlinks=True)
    h = src / "home" if src else c.get("home")
    shutil.copytree(h, where / "home", symlinks=True) if h else (where / "home").mkdir()
    return where


def clear(d):
    """Delete a workspace. Go's module cache is read-only, so directories are made writable first; a failure is raised,
    never ignored (P1, 2026-12-18: a hidden one left a workspace that stopped a later rerun). Follows no symlink."""
    if not os.path.lexists(d): return
    for root, dirs, _ in os.walk(d):
        os.chmod(root, 0o700)
        for x in dirs:
            if not os.path.islink(os.path.join(root, x)): os.chmod(os.path.join(root, x), 0o700)
    shutil.rmtree(d)


def run(argv, timeout, fsize=None, out_max=20000):
    """(exit code or "timeout", stdout, seconds, stderr). The streams stay apart: a tool's progress messages on stderr are
    not part of a checker's answer (P1, 2026-12-18: go's download lines cost one correct checker a trace)."""
    pre = ["prlimit", f"--fsize={fsize}"] if fsize else []
    t0 = time.monotonic()
    p = subprocess.Popen(pre + argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    kept = {"out": bytearray(), "err": bytearray()}
    def drain(f, k):
        for b in iter(lambda: f.read(65536), b""):
            if len(k) < out_max: k.extend(b[:out_max - len(k)])
    ts = [threading.Thread(target=drain, args=a, daemon=True) for a in ((p.stdout, kept["out"]), (p.stderr, kept["err"]))]
    for t in ts: t.start()
    try: rc = p.wait(timeout=max(0.1, timeout))
    except subprocess.TimeoutExpired: p.kill(); p.wait(); rc = "timeout"
    for t in ts: t.join(5)
    return rc, bytes(kept["out"]).decode(errors="replace"), round(time.monotonic() - t0, 2), bytes(kept["err"]).decode(errors="replace")


def prepare(c, party, work, sched):
    """One base workspace, with the party's own documented build step, if any, run once; workers copy it."""
    base = workspace(c, party, work / "base"); note = None
    sd = base / "tree/testbed/schedules"
    if sched is not None:
        for q in (base / "tree/testbed", sd):
            if q.is_symlink(): q.unlink()
        clear(sd); shutil.copytree(sched, sd)
    if party.get("build"):
        rc, out, s, err = run(sandbox(c, party, base / "tree", base / "home", [], party["build"]), 900)
        note = {"argv": party["build"], "rc": rc, "s": s, "tail": (out + err)[-2000:]}
    return base, note


# ---- step 2: one implementation, every schedule, every seed --------------------------------------------------------
def sweep(c, pid):
    party = c["by"][pid]; end = time.monotonic() + c["sweep_s"]
    work, tr = c["out"] / "work" / f"sweep-{pid}", c["out"] / "traces" / pid
    tr.mkdir(parents=True)
    names = [s["schedule"] for s in json.load(open(c["out"] / "schedules.json"))["schedules"]]
    base, build = prepare(c, party, work, c["out"] / "schedules")
    jobs = [(s, n) for s in c["seeds"] for n in names]      # every schedule gets seed 1 before any gets seed 2
    rows, lock = [], threading.Lock()
    def one(ws, job):
        seed, name = job; row = {"impl": pid, "schedule": name, "seed": seed}
        left = end - time.monotonic()
        if left <= 0: row["status"] = "not run: sweep budget"
        else:
            od = ws / "out"; clear(od); od.mkdir()
            argv = sandbox(c, party, ws / "tree", ws / "home", [("bind", od, "/out")], ["impl/run", name, str(seed), "/out/t.jsonl"])
            rc, out, s, err = run(argv, min(left, c["run_s"]), c["trace_max"])
            row.update(rc=rc, s=s, status="no trace", tail=(out + err)[-400:])
            f = od / "t.jsonl"
            if plain(f) and f.stat().st_size:
                data = f.read_bytes(); h = hashlib.sha256(data).hexdigest()
                why = invalid(data, c["enc"])
                # an opaque name: a checker must not learn which implementation or schedule it is judging
                row.update(status="invalid" if why else "valid", why=why, sha256=h, bytes=len(data), trace=f"{hashlib.sha256(f'{pid}/{name}/{seed}'.encode()).hexdigest()[:16]}")
                (tr / f"{row['trace']}.jsonl").write_bytes(data)
        with lock:
            rows.append(row)
            with open(c["out"] / f"sweep-{pid}.partial.jsonl", "a") as fh: fh.write(json.dumps(row) + "\n")
    if jobs:
        # The first job runs alone in the base workspace, so a build that run triggers is cached before it is copied.
        (base / "out").mkdir(exist_ok=True); one(base, jobs[0])
        spread(c, party, work, base, jobs[1:], one)
    dump(c["out"] / f"sweep-{pid}.json", {"impl": pid, "build": build, "rows": rows})
    clear(work)
    return rows


def spread(c, party, work, base, jobs, one):
    n = min(c["workers"], len(jobs)); free = queue.Queue()
    for i in range(n): free.put(workspace(c, party, work / f"w{i}", src=base))
    def task(job):
        ws = free.get()
        try: one(ws, job)
        finally: free.put(ws)
    with cf.ThreadPoolExecutor(max(1, n)) as ex:
        for f in [ex.submit(task, j) for j in jobs]: f.result()


# ---- validity, from the encoding -----------------------------------------------------------------------------------
TYPES = {"int": lambda v: type(v) is int, "number": lambda v: type(v) in (int, float), "str": lambda v: type(v) is str,
         "object": lambda v: type(v) is dict}


def strict(line):
    """JSON that every parser reads the same way: UTF-8, no repeated key, NaN, infinity, lone surrogate, or integer over
    64 bits (not 53: the encoding says integer, and a nanosecond clock is a fair grantor_term). Otherwise two checkers
    could differ because of their JSON libraries, and the register would blame the contract."""
    def pairs(ps):
        if len({k for k, _ in ps}) != len(ps): raise ValueError("repeated key")
        return dict(ps)
    def number(x):
        v = float(x)
        if v in (float("inf"), float("-inf")): raise ValueError("not finite")
        return v
    def whole(x):
        if not -2**63 <= int(x) < 2**63: raise ValueError("over 64 bits")
        return int(x)
    def const(x): raise ValueError(x)
    v = json.loads(line.decode("utf-8"), object_pairs_hook=pairs, parse_constant=const, parse_float=number, parse_int=whole)
    json.dumps(v, ensure_ascii=False).encode("utf-8")     # a lone surrogate, at any depth, raises UnicodeEncodeError
    return v


def invalid(data, enc):
    """None for a valid trace, else the first reason it is not. enc: {event: {field: type name or list of values}}."""
    lines = [l for l in data.split(b"\n") if l.strip()]
    if not lines: return "empty"
    for i, l in enumerate(lines, 1):
        try: r = strict(l)
        except (ValueError, RecursionError) as e: return f"line {i}: not strict JSON ({str(e)[:60]})"
        if type(r) is not dict: return f"line {i}: not an object"
        want = enc.get(r.get("event")) if type(r.get("event")) is str else None
        if want is None: return f"line {i}: unknown event"
        if set(r) != set(want) | {"event"}: return f"line {i}: fields {sorted(set(r) ^ (set(want) | {'event'}))}"
        for k, t in want.items():
            if not (TYPES[t](r[k]) if type(t) is str else r[k] in t): return f"line {i}: {k}"
    return None


# ---- step 3: one checker, every valid trace ------------------------------------------------------------------------
def traces(c):
    """Every valid trace of every implementation. Refuses to go on if a sweep is missing, so a partial run shows."""
    out = []
    for p in c["parties"]:
        if p["role"] == "impl": out += json.load(open(c["out"] / f"sweep-{p['id']}.json"))["rows"]
    return sorted((r for r in out if r["status"] == "valid"), key=lambda r: r["trace"])


def parse(out, clauses):
    """The checker grammar: one line per clause in order, or one INVALID line. Anything else is a grammar failure."""
    ls = [l.rstrip() for l in out.splitlines() if l.strip()]
    if len(ls) == 1 and re.match(r"INVALID\s+\S", ls[0]): return {"INVALID": ls[0][8:300]}
    if len(ls) != len(clauses): return None
    v = {}
    for l, cl in zip(ls, clauses):
        m = re.match(re.escape(cl) + r" (PASS|(?:FAIL|UNDETERMINED) \S.*)$", l)
        if not m: return None
        v[cl] = [m[1].split(" ", 1)[0], m[1].partition(" ")[2][:300]]
    return v


def check(c, pid):
    party = c["by"][pid]; rows, lock = [], threading.Lock(); ts = traces(c)
    work = c["out"] / "work" / f"check-{pid}"; base, build = prepare(c, party, work, None)
    cmd = f"{party['role']}/check"
    def one(ws, r):
        # A copy at a neutral path: the sandbox's /proc/self/mountinfo shows the source of every bind, and the original's
        # path names the implementation (security review of 449ee35, 2026-12-18).
        src = ws / "in.jsonl"; shutil.copyfile(c["out"] / "traces" / r["impl"] / f"{r['trace']}.jsonl", src)
        rc, out, s, err = run(sandbox(c, party, ws / "tree", ws / "home", [("ro-bind", src, "/trace.jsonl")], [cmd, "/trace.jsonl"]), c["check_s"])
        v = parse(out, c["clauses"]) if rc != "timeout" else None
        row = {"checker": pid, "trace": r["trace"], "rc": rc, "s": s, "verdicts": v}
        if v is None: row["tail"] = (out + err)[-400:]
        with lock: rows.append(row)
    if ts:
        one(base, ts[0]); spread(c, party, work, base, ts[1:], one)
    rows.sort(key=lambda r: r["trace"])
    dump(c["out"] / f"check-{pid}.json", {"checker": pid, "build": build, "rows": rows})
    clear(work)
    return rows


# ---- steps 4 and 5: the divergence register ------------------------------------------------------------------------
def register(c):
    ts = {r["trace"]: r for r in traces(c)}; size = {t: r["bytes"] for t, r in ts.items()}
    by = collections.defaultdict(dict); failures, invalids = collections.Counter(), collections.Counter()
    for p in c["parties"]:
        for r in json.load(open(c["out"] / f"check-{p['id']}.json"))["rows"]:
            v = r["verdicts"]
            if v is None: failures[p["id"]] += 1
            elif "INVALID" in v: invalids[p["id"]] += 1     # this checker rejects a trace the encoding admits
            else: by[r["trace"]][p["id"]] = v
    clusters, hit = {}, set()
    for t, vs in by.items():
        ids = sorted(vs)
        for cl in c["clauses"]:
            for i, a in enumerate(ids):
                for b in ids[i + 1:]:
                    if vs[a][cl][0] == vs[b][cl][0]: continue
                    hit.add((t, cl)); k = (cl, a, b)
                    d = clusters.setdefault(k, {"clause": cl, "checkers": [a, b], "traces": [], "kinds": collections.Counter()})
                    d["traces"].append(t); d["kinds"][f"{vs[a][cl][0]}/{vs[b][cl][0]}"] += 1
    out = []
    for k in sorted(clusters):
        d = clusters[k]; a, b = (c["by"][x] for x in d["checkers"])
        ex = min(d["traces"], key=lambda t: (size[t], t))   # the smallest trace, so the example is the easiest to read
        out.append({"clause": d["clause"], "checkers": d["checkers"], "cross_family": a["family"] != b["family"],
                    "within_instance": a["instance"] == b["instance"], "count": len(d["traces"]), "kinds": dict(sorted(d["kinds"].items())),
                    "status": "unexplained", "example": {"trace": ex, "impl": ts[ex]["impl"], "schedule": ts[ex]["schedule"],
                    "seed": ts[ex]["seed"], "verdicts": {x: by[ex][x][d["clause"]] for x in d["checkers"]}}})
    exp = {s["schedule"]: s["expected"] for s in json.load(open(c["out"] / "schedules.json"))["schedules"]}
    mism = collections.Counter(); stated = collections.Counter()
    for t, vs in by.items():
        for pid, v in vs.items():
            for cl, want in exp[ts[t]["schedule"]].items():
                if want: stated[f"{pid} {cl}"] += 1; mism[f"{pid} {cl}"] += v[cl][0] != want
    sweeps = {}
    for p in c["parties"]:
        if p["role"] == "impl":
            sweeps[p["id"]] = dict(collections.Counter(r["status"] for r in json.load(open(c["out"] / f"sweep-{p['id']}.json"))["rows"]))
    reg = {"valid_traces": len(ts), "divergent_trace_clauses": len(hit), "sweeps": sweeps, "checker_failures": dict(failures),
           "checker_says_invalid": dict(invalids), "expectation": {k: [mism[k], stated[k]] for k in sorted(stated)}, "clusters": out}
    dump(c["out"] / "register.json", reg)
    return reg


def dump(path, obj):
    tmp = Path(f"{path}.tmp"); tmp.write_text(json.dumps(obj, indent=1, sort_keys=True)); os.replace(tmp, path)


def main():
    c = load(sys.argv[1]); c["enc"] = json.load(open(c["encoding"])); cmd = sys.argv[2]
    if cmd == "pool": i, s = pool(c); print(f"{len(i)} schedules pooled, {len(s)} skipped")
    elif cmd == "sweep": print(sys.argv[3], dict(collections.Counter(r["status"] for r in sweep(c, sys.argv[3]))))
    elif cmd == "check": print(sys.argv[3], dict(collections.Counter("failed" if r["verdicts"] is None else "ok" for r in check(c, sys.argv[3]))))
    elif cmd == "register": r = register(c); print(f"{r['valid_traces']} valid traces, {len(r['clusters'])} clusters, {r['divergent_trace_clauses']} divergent (trace, clause)")
    else: raise SystemExit(__doc__)


if __name__ == "__main__": main()

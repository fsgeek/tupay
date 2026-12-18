#!/usr/bin/env python3
"""Test of the judge packets, the key and the score, with mutation pairs (AGENTS.md rule 5). No network, no judge.
derives: C1.1, C1.2, C1.3, C1.4; experiments/P1-prereg.md section 6
"""
import importlib.util, json, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = {
    "I1-model": "# Work\n## Declared readings\nBuilt by Grok for I1.\n\n- **C1.3** alpha-one, see model/check and model-i1-case\n  continued\n- C1.4 alpha-two\n--- R1 ---\n\n## Declared limitations\n- LIMITATION\n",
    "I1-impl": "# Work\n## Declared Readings\n### Contract\n1. beta-one\n2. beta-two\n### Encoding\nbeta-three\n# Other\nOTHER\n",
    "I2-model": "**Declared readings:**\n\n| clause | choice |\n|---|---|\n| C1.3 | gamma-one |\n| C1.1 | gamma-two |\n\n**Declared limitations:**\nLIMITATION\n",
    "I2-impl": "# Work\nno such section\n"}
EXPECT = sorted(["Built by", "alpha-one", "alpha-two", "beta-one", "beta-two", "beta-three", "gamma-one", "gamma-two"])


def load():
    for n in ("plugfest", "packets"): sys.modules.pop(n, None)
    spec = importlib.util.spec_from_file_location("packets", HERE / "packets.py"); assert spec and spec.loader
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def refuses(f, *a):
    try: f(*a)
    except (ValueError, KeyError): return True
    return False


def checks(K):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp); (d / "out/traces/I1-impl").mkdir(parents=True); parties = []
        for pid, text in README.items():
            t = d / pid; t.mkdir(); inst, role = pid.split("-"); (t / role).mkdir()
            for f in (t / "README.md", t / role / "README.md"): f.write_text(text)
            parties.append({"id": pid, "instance": inst, "role": role, "family": "Grok" if pid == "I1-model" else pid, "tree": str(t)})
        cl = []
        for i, (a, b, cross) in enumerate([("I1-model", "I2-impl", True), ("I1-impl", "I2-model", False), ("I1-impl", "I1-model", True)]):
            (d / f"out/traces/I1-impl/t{i}.jsonl").write_text('{"v": "TRACE%d by Grok and \\u0047rok\\nGrok\\tI1\\nmodel/check", "Grok": [["\\fI2"]]}\n' % i)
            cl.append({"clause": "C1.3", "checkers": [a, b], "cross_family": cross, "example": {"trace": f"t{i}", "impl": "I1-impl",
                       "schedule": "I1-impl-x", "seed": 1, "verdicts": {a: ["PASS", ""], b: ["FAIL", f"Grok says {i}"]}}})
        (d / "out/register.json").write_text(json.dumps({"clusters": cl}))
        (d / "in.md").write_text("INPUT-TEXT"); (d / "rule.md").write_text("KNOWN-ANSWER-CANARY")
        c = {"out": d / "out", "parties": parties, "judge_seed": 7, "inputs": [["in.md", str(d / "in.md")]], "match_rule": str(d / "rule.md"), "redact": ["Grok"]}
        k, h = K.key(c); rs = [r["text"] for r in k["R"].values()]; pa = K.packet_a(c, k)
        rid = lambda w: next((i for i, r in k["R"].items() if w in r["text"]), "R?")
        did = lambda n: next(i for i, x in k["D"].items() if x["cluster"]["example"]["trace"] == f"t{n}")
        a = [{"id": "A1", "concerns": "C1.3", "statement": "S1", "cites": [rid("alpha-one"), did(1)]}, {"id": "A2", "concerns": "C1.4", "statement": "S2", "cites": [rid("beta-one"), did(0)]}]
        b = [{"id": "A1", "mark": "MATCH", "reason": "x"}, {"id": "A2", "mark": "NO MATCH", "reason": "x"}]
        sup = lambda *m: [{"id": "A1", "cite": r, "mark": m_, "reason": "x"} for r, m_ in zip(a[0]["cites"], m)]
        s = lambda *m: K.score(c, k, a, b, sup(*m)); pb, pc = K.packet_b(c, a), K.packet_c(c, k, a, b)
        a3 = [{**a[0], "cites": [did(0)]}]; s3 = K.score(c, k, a3, b[:1], [{"id": "A1", "cite": did(0), "mark": "SUPPORTS", "reason": "x"}])
        return {
            "readings: every one found, split, none lost": sorted(w for w in EXPECT for r in rs if w in r) == EXPECT and len(rs) == 8,
            "readings: nothing from outside the section": not any(w in r for r in rs for w in ("LIMITATION", "OTHER")),
            "readings: an instance with none is named": k["no_readings_found"] == ["I2-impl"],
            "packet A: no identity": not any(w in pa for w in ("Grok", "u0047", "I1", "I2", "i1-case", "model/check")),
            "packet A: not told the known answer": "KNOWN-ANSWER-CANARY" not in pa and "INPUT-TEXT" in pa,
            "packet A: every reading, cluster and trace": all(re.search(rf"^BEGIN \w+ {i}\b", pa, re.M) for i in [*k["R"], *k["D"]]) and all(f"TRACE{n}" in pa for n in range(3)),
            "packets: an author cannot forge a block": all(len(set(re.findall(r"^(?:BEGIN|END) (\w+)", p, re.M))) == 1 and "never an" in p for p in (pa, pb, pc))
                and len({re.findall(r"^BEGIN (\w+)", "\n".join(K.blocks([("R1", t)])), re.M)[0] for t in ("x", "y")}) == 2,
            "key: shuffled, not in party order": [r["party"] for r in k["R"].values()] != sorted((r["party"] for r in k["R"].values()), key=list(README).index),
            "packet B: only the list and the rule": "S2" in pb and "KNOWN-ANSWER-CANARY" in pb and not any(w in pb for w in ("alpha-one", "TRACE", "INPUT-TEXT", "R1", "D1")),
            "packet C: only citations of MATCH items": "alpha-one" in pc and "TRACE1" in pc and "beta-one" not in pc and "TRACE0" not in pc,
            "score: a same-family cluster never gives K2": s("DOES NOT", "SUPPORTS")["K2"] is False and s3["K2"] is True,
            "score: DOES NOT counts for nothing": s("DOES NOT", "DOES NOT")["success"] is False,
            "score: f counts instances, by readings only": s("SUPPORTS", "DOES NOT")["f"] == 0.5 and s3["f"] == 0 and s3["K1"] is False,
            "score: a missing mark is named": K.score(c, k, a, b[:1], [])["unmarked"] != [] and s("SUPPORTS", "SUPPORTS")["unmarked"] == [],
            "take: a wrong mark or a double mark is refused": refuses(K.take, '[{"id":"A1","mark":"MAYBE","reason":""}]', "b")
                and refuses(K.take, '[{"id":"A1","mark":"MATCH","reason":""},{"id":"A1","mark":"NO MATCH","reason":""}]', "b")
                and refuses(K.take, '[{"id":"A1","cite":"R1","mark":"NOT_SUPPORTS","reason":""}]', "c")
                and K.take('[{"id":"A1","cite":"R1","mark":"DOES_NOT","reason":""}]', "c")[0]["mark"] == "DOES NOT"
                and K.take('ok: [{"id":"A1","mark":"MATCH","reason":""}]', "b")[0]["mark"] == "MATCH",
        }


def swap(K, name, make): setattr(K, name, make(getattr(K, name)))


MUTANTS = [
    ("text before the first item is dropped", "readings: every one found, split, none lost", lambda K: swap(K, "split", lambda f: lambda t, u="": [x for x in f(t, u) if "Built by" not in x])),
    ("the section runs to the end of the file", "readings: nothing from outside the section", lambda K: swap(K, "section", lambda f: lambda t: t if f(t) else None)),
    ("a README kept in two places counts twice", "readings: every one found, split, none lost", lambda K: setattr(K, "unique", list)),
    ("identities are left in", "packet A: no identity", lambda K: setattr(K, "redact", lambda c, t: t)),
    ("traces are not redacted", "packet A: no identity", lambda K: setattr(K, "trace_text", lambda c, d: (c["out"] / "traces/I1-impl" / f"{d['cluster']['example']['trace']}.jsonl").read_text())),
    ("escapes are not decoded before redaction", "packet A: no identity", lambda K: setattr(K, "trace_text", lambda c, d: K.redact(c, (c["out"] / "traces/I1-impl" / f"{d['cluster']['example']['trace']}.jsonl").read_text()))),
    ("the JSON text is redacted, not its strings", "packet A: no identity", lambda K: setattr(K, "trace_text", lambda c, d: K.redact(c, json.dumps(json.loads((c["out"] / "traces/I1-impl" / f"{d['cluster']['example']['trace']}.jsonl").read_text()))))),
    ("block marks are predictable", "packets: an author cannot forge a block", lambda K: setattr(K, "blocks", lambda items: [f"never an BEGIN\nBEGIN x {l}\n{t}\nEND x" for l, t in items])),
    ("Judge A is given the rule", "packet A: not told the known answer", lambda K: swap(K, "packet_a", lambda f: lambda c, k: f(c, k) + Path(c["match_rule"]).read_text())),
    ("items stay in party order", "key: shuffled, not in party order", lambda K: setattr(K, "random", type("N", (), {"Random": lambda s: type("M", (), {"shuffle": lambda self, x: None})()}))),
    ("Judge B sees the citations early", "packet B: only the list and the rule", lambda K: swap(K, "packet_b", lambda f: lambda c, a: f(c, a) + str(a) + "R1")),
    ("citations of unmatched items are sent", "packet C: only citations of MATCH items", lambda K: setattr(K, "cited", lambda a, b: [(x["id"], r) for x in a for r in x["cites"]])),
    ("families are ignored in K2", "score: a same-family cluster never gives K2", lambda K: swap(K, "score", lambda f: lambda c, k, *r: f(c, {**k, "D": {i: {**d, "cross_family": True} for i, d in k["D"].items()}}, *r))),
    ("every citation counts as support", "score: DOES NOT counts for nothing", lambda K: swap(K, "score", lambda f: lambda c, k, a, b, cs: f(c, k, a, b, [{**x, "mark": "SUPPORTS"} for x in cs]))),
    ("any mark is accepted", "take: a wrong mark or a double mark is refused", lambda K: K.MARKS.clear()),
]


def main():
    bad = 0
    for n, ok in checks(load()).items(): print("ok   " if ok else "WRONG", n); bad += not ok
    for what, must, brk in MUTANTS:
        K = load(); brk(K)
        try: r = checks(K)
        except Exception as e: r = {"crash": repr(e)}
        ok = r.get(must) is False; print("ok   " if ok else "WRONG", "mutant caught:", what, "" if ok else r); bad += not ok
    print("packets selftest:", "all as expected" if not bad else f"{bad} wrong"); sys.exit(bool(bad))


if __name__ == "__main__": main()

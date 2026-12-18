#!/usr/bin/env python3
"""Write P1's plugfest config. usage: plugfest-config.py <private p1/plugfest dir> > config.json
derives: C1.1, C1.2, C1.3, C1.4; experiments/P1-prereg.md sections 3 to 6; log 2026-12-18 (operational choices)
The environment repeats scripts/steward/author-sandbox.sh, so that work runs where it was written, minus any network."""
import json, sys
from pathlib import Path
T, D = Path(__file__).resolve().parents[2], Path(sys.argv[1]).resolve(); U = "/home/tony"
FAMILY = {"I1": ("grok", "codex"), "I2": ("codex", "gemini"), "I3": ("gemini", "qwen"), "I4": ("qwen", "deepseek"), "I5": ("deepseek", "grok")}
parties = [{"id": f"{i}-{r}", "instance": i, "role": r, "family": f, "tree": str(D / "trees" / f"{i}-{r}"),
            "mount": f"{U}/projects/tupay-p1-{i.lower()}-{r}", "build": None} for i, fs in FAMILY.items() for r, f in zip(("model", "impl"), fs)]
same = [f"{U}/projects/tlaplus/tla2tools.jar", f"{T}/.venv", f"{U}/.local/share/uv/python", f"{U}/.local/bin/uv"]
json.dump({"out": str(D / "out"), "clauses": ["C1.1", "C1.2", "C1.3", "C1.4"], "encoding": str(T / "plugfest/tools/encoding-v1.json"),
    "seeds": list(range(1, 11)), "workers": 8, "sweep_s": 3600, "run_s": 120, "check_s": 60, "trace_max": 1 << 26,
    "ro": [[p, p] for p in same] + [[f"{U}/.local/share/tupay/p1-goproxy", "/opt/gomodcache"]], "home": str(D / "home"), "parties": parties,
    "env": {"USER": "tony", "PATH": f"/usr/local/go/bin:{U}/.local/bin:/usr/bin", "TLA2TOOLS": same[0], "UV_OFFLINE": "1", "GOMODCACHE": f"{U}/go/pkg/mod",
            "GOPROXY": "file:///opt/gomodcache", "GOSUMDB": "off", "GOFLAGS": "-modcacherw", "GOTOOLCHAIN": "local"},
    "judge_seed": 20261208, "match_rule": str(D / "match-rule.md"),
    "inputs": [[n, str(T / n)] for n in ("contract/v1.md", "failure-model/v1.md", "plugfest/encoding-v1.md", "plugfest/schedule-format-p1.md", "AGENTS.md", "plugfest/recipe-v1.md")],
    "redact": ["grok", "xai", "x.ai", "codex", "openai", "chatgpt", "gpt", "gemini", "google", "antigravity", "agy", "qwen", "alibaba", "deepseek", "hermes", "nous", "claude", "anthropic"]},
    sys.stdout, indent=1)

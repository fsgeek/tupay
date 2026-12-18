#!/bin/bash
# Run a whole plugfest: pool, every sweep, every checker, the register. Run it under the harness's tracked background.
# usage: run-all.sh <config.json> [sweeps at once, default 2] [checkers at once, default 3]
# Each sweep and each checker has its own 24 GB cap (no swap), so (at once x 24 GB) must fit in the memory that is free:
# checked before each stage. A stage that fails stops the run: a register over part of the data would look complete.
# Runs from a copy taken at launch (steward practice: never edit a script a run is executing).
# derives: C1.1, C1.2, C1.3, C1.4; experiments/P1-prereg.md section 5; steward practice "hard memory cap"
main() {
set -euo pipefail
CFG=$(realpath "$1"); S=${2:-2}; K=${3:-3}; SRC=$(dirname "$(realpath "$0")")
OUT=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["out"])' "$CFG")
[ -e "$OUT" ] && { echo "exists: $OUT"; exit 1; }
mkdir -p "$OUT"; cp -a "$SRC" "$OUT/tools-copy"; cp "$CFG" "$OUT/config.json"; (cd "$OUT/tools-copy" && sha256sum ./*.* > "$OUT/tools.sha256")
export PF="$OUT/tools-copy/plugfest.py" CFG OUT
python3 - "$CFG" <<'PY'
import json, os, sys
gone = [p["id"] for p in json.load(open(sys.argv[1]))["parties"] if not os.path.isdir(p["tree"])]
sys.exit(f"no tree for {gone}" if gone else 0)
PY
ids() { python3 -c 'import json,sys; print(*[p["id"] for p in json.load(open(sys.argv[1]))["parties"] if sys.argv[2] in ("all", p["role"])], sep="\n")' "$CFG" "$1"; }
room() { local free; free=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo); [ "$free" -ge $(($1 * 24)) ] || { echo "only $free GB free for $1 x 24 GB"; exit 1; }; }
one() { systemd-run --user --scope -q -p MemoryMax=24G -p MemorySwapMax=0 python3 "$PF" "$CFG" "$1" "$2" > "$OUT/$1-$2.log" 2>&1 || { echo "FAILED: $1 $2 (see $OUT/$1-$2.log)"; return 255; }; cat "$OUT/$1-$2.log"; }
export -f one
stamp() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/stages.txt"; }
stamp pool; python3 "$PF" "$CFG" pool
room "$S"; stamp "sweeps, $S at once"; ids impl | xargs -P "$S" -I{} bash -c 'one sweep {}'
room "$K"; stamp "checkers, $K at once"; ids all | xargs -P "$K" -I{} bash -c 'one check {}'
stamp register; python3 "$PF" "$CFG" register; stamp done
}
main "$@"; exit $?

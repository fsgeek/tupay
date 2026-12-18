#!/bin/bash
# Unpack each P1 author's `first version:` commit from its verified export into a clean tree, as data.
# usage: p1-trees.sh <exports-dir> <trees-dir>     skips a tree that exists; prints one line per author; reads no content
# The tree is the commit itself, so files an author left uncommitted or ignored are absent, as they would be for anyone.
# derives: C1.1, C1.2, C1.3, C1.4 (through the artifacts unpacked); experiments/P1-prereg.md sections 4 and 5
set -euo pipefail
X=$(realpath "$1"); mkdir -p "$2"; T=$(realpath "$2"); n=0
for d in "$X"/i[1-5]-{model,impl}; do
  N=$(basename "$d"); [ -d "$d/.git" ] || { echo "$N: no export"; continue; }
  g=(git -c core.hooksPath=/dev/null -c core.fsmonitor=false -C "$d")
  mapfile -t C < <("${g[@]}" log --all --format='%H %s' | awk '$2=="first" && $3=="version:"{print $1}')
  [ "${#C[@]}" = 1 ] || { echo "$N: ${#C[@]} 'first version:' commits; not unpacked"; continue; }
  [ "$("${g[@]}" log -1 --format=%s "${C[0]}" | wc -l)" = 1 ]
  P="$(tr 'im' 'Im' <<<"${N%%-*}")-${N#*-}"
  if [ ! -e "$T/$P" ]; then
    rm -rf "$T/.new"; mkdir "$T/.new"
    "${g[@]}" archive "${C[0]}" | tar -x --no-same-owner -C "$T/.new"; mv "$T/.new" "$T/$P"
  fi
  echo "$P ${C[0]} files=$(find "$T/$P" -type f | wc -l) symlinks=$(find "$T/$P" -type l | wc -l)"; n=$((n+1))
done
echo "$n of 10 unpacked"

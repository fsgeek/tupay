#!/bin/bash
# usage: probe.sh <name>   runs agy in the sandbox on the probe directory with <name>-prompt.txt; summarises result, hook and egress.
set -uo pipefail
N=$1; O=/home/tony/projects/tupay-private/agy-probe; P=/home/tony/projects/tupay-agyprobe; H=/home/tony/projects/tupay-homes/tupay-agyprobe
: > "$H/agy-hook.jsonl"; echo "--- $N" >> "$H/egress.log"
cd /home/tony/projects/tupay
timeout 400 scripts/steward/author-sandbox.sh "$P" agy -p "$(cat "$O/$N-prompt.txt")" --model gemini-4-argon-medium \
  --output-format stream-json --dangerously-skip-permissions --disable-slash-commands > "$O/$N.jsonl" 2> "$O/$N.err"
echo "rc=$?"
python3 -c '
import json,sys
for l in open(sys.argv[1]):
    d=json.loads(l)
    if d.get("event")=="result": print(d["result"]["response"][:2000])
' "$O/$N.jsonl"
python3 -c '
import json,sys
for l in open(sys.argv[1]):
    if l.strip(): print("hook saw:", json.loads(l).get("toolCall",{}).get("name"))
' "$H/agy-hook.jsonl"
cp "$H/agy-hook.jsonl" "$O/$N-hook.jsonl"
sed -n "/--- $N\$/,\$p" "$H/egress.log" | awk '{print $2,$3}' | sort | uniq -c

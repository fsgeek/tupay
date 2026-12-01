#!/bin/bash
# Launch one SMR author in the sandbox, from a COPY of scripts/steward taken at launch.
# usage: smr-author-run.sh <model|impl>-<name> <agy|codex> [model-pin]   (run under the harness's tracked background)
# derives: PREREG.md draft 3 §4 and amendments 1-2 (pins); steward-practice rule 25 (run from a copy); "Authors run
# sandboxed"; "hard memory cap". Codex's invocation is the X3 one (log L846), with the registered model pin.
set -uo pipefail
N=$1; H=$2; PIN=${3:-}; C=$HOME/projects/tupay-smr-$N; R=$HOME/projects/tupay-private/smr/authors/run-$N
[ -d "$C" ] || { echo "no checkout: $C"; exit 1; }; [ -e "$R" ] && { echo "exists: $R"; exit 1; }
mkdir -p "$R"; cp -a "$HOME/projects/tupay/scripts/steward" "$R/steward-copy"
sha256sum "$R"/steward-copy/author-sandbox.sh "$R"/steward-copy/egress-$H.allow > "$R/launch-copy.sha256"
PROMPT="Read BRIEF.md in this checkout and do what it says."
case $H in
  agy)   [ -n "$PIN" ] || { echo "agy needs a model pin"; exit 2; }
         args=(-p "$PROMPT" --model "$PIN" --output-format stream-json --dangerously-skip-permissions --disable-slash-commands) ;;
  codex) args=(exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox --json ${PIN:+-m "$PIN"} "$PROMPT") ;;
  *) echo "harness: agy|codex"; exit 2 ;;
esac
echo "$H ${args[*]}" > "$R/invocation.txt"
cd "$HOME/projects/tupay"; date -u +%FT%TZ > "$R/start.txt"; rc=0
systemd-run --user --scope -q -p RuntimeMaxSec=7h -p MemoryMax=24G -p MemorySwapMax=0 \
  "$R/steward-copy/author-sandbox.sh" "$C" "$H" "${args[@]}" > "$R/transcript.jsonl" 2> "$R/stderr.txt" || rc=$?
echo $rc > "$R/exit.txt"; date -u +%FT%TZ > "$R/end.txt"; echo "smr-author $N exit $rc"

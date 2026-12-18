#!/bin/bash
# Launch one P1 author in the sandbox, from a COPY of scripts/steward taken at launch, under a 3 h systemd cap.
# usage: p1-author-run.sh <i1..i5>-<model|impl> <grok|codex|agy|hermes> [model-pin]
# Run it under the harness's tracked background. hermes needs the pin (an OpenRouter id, through the model gate);
# agy needs a Gemini pin; codex takes one; grok's model is read from its transcript and recorded.
# derives: experiments/P1-prereg.md §4 (instances, pins, 3 h cap, first version) and A2 (P1-e2's launch time);
# steward-practice rule 25 (run from a copy), "Authors run sandboxed", "hard memory cap"; smr-author-run.sh and
# smr-harness-run.sh (the same codex, agy and grok invocations); log 2026-12-10 (GOPROXY_DIR; HERMES_KEY given explicitly).
# Security review 2026-12-11 (Codex): the name is validated and the checkout root may not be a symlink, before any write;
# the author gets pipes, not the host's log files, and a host-side head caps each (TRANSCRIPT_MAX, default 2 GiB).
# Rule 25 for the launcher itself (2026-12-11: an edit while an agy run was executing broke its epilogue): the whole
# body is one function, so bash parses all of it before running any of it.
main() {
set -uo pipefail
N=$1; H=$2; PIN=${3:-}
[[ $N =~ ^i[1-5]-(model|impl)$ ]] || { echo "name: i1..i5-model|impl"; exit 2; }
case $H in grok|codex|agy|hermes) ;; *) echo "harness: grok|codex|agy|hermes"; exit 2 ;; esac
C=$HOME/projects/tupay-p1-$N; R=$HOME/projects/tupay-private/p1/runs/$N
# RESUME=<session id> RUNTAG=resume<k> CAP=<seconds>: continue the same attempt after a harness or provider stop (as SMR,
# 12-01), within what is left of the 3 h. hermes (log 2026-12-11) and agy (a conversation id; log 2026-12-18).
if [ -n "${RESUME:-}" ]; then
  [[ ${RUNTAG:-} =~ ^resume[1-9]$ ]] && [[ $RESUME =~ ^[A-Za-z0-9_-]+$ ]] && [[ ${CAP:-} =~ ^[0-9]+$ ]] && [ "$CAP" -le 10800 ] \
    && [[ $H =~ ^(hermes|agy)$ ]] || { echo "resume: RUNTAG=resume<k>, a plain session id, CAP<=10800, hermes or agy"; exit 2; }
  [ -d "$R" ] || { echo "no first run to resume: $R"; exit 1; }; R=$R.$RUNTAG
fi
[ -d "$C" ] && [ ! -L "$C" ] || { echo "no checkout, or a symlink: $C"; exit 1; }; [ -e "$R" ] && { echo "exists: $R"; exit 1; }
export GOPROXY_DIR=$HOME/.local/share/tupay/p1-goproxy; [ -d "$GOPROXY_DIR" ] || { echo "no P1 proxy"; exit 1; }
mkdir -p "$R"; cp -a "$HOME/projects/tupay/scripts/steward" "$R/steward-copy"
sha256sum "$R"/steward-copy/author-sandbox.sh "$R"/steward-copy/egress-$H.allow "$R"/steward-copy/egress-proxy.py \
  "$R"/steward-copy/model-gate.py > "$R/launch-copy.sha256"
PROMPT="Read plugfest/recipe-v1.md in this checkout and do what it says."
case $H in
  grok)   args=(--single "$PROMPT" --output-format streaming-json --always-approve --no-subagents) ;;   # 2026-12-11: subagents unprobed for server-side tools
  codex)  args=(exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox --json ${PIN:+-m "$PIN"} "$PROMPT") ;;
  agy)    [ -n "$PIN" ] || { echo "agy needs a model pin"; exit 2; }
          [ -n "${RESUME:-}" ] && PROMPT="Your previous session in this checkout stopped on a provider quota error. Continue the work plugfest/recipe-v1.md describes from where you left off."
          args=(${RESUME:+--conversation "$RESUME"} -p "$PROMPT" --model "$PIN" --output-format stream-json --dangerously-skip-permissions --disable-slash-commands) ;;
  hermes) [ -n "$PIN" ] || { echo "hermes needs a model pin"; exit 2; }
          export HERMES_MODEL=$PIN HERMES_KEY=$HOME/.config/tupay/openrouter-probe-2.key
          [ -n "${RESUME:-}" ] && PROMPT="Your previous session in this checkout stopped on a harness error (an invalid tool call). Continue the work plugfest/recipe-v1.md describes from where you left off."
          args=(${RESUME:+--resume "$RESUME"} -q "$PROMPT" -Q --max-turns 2000) ;;
  *) echo "harness: grok|codex|agy|hermes"; exit 2 ;;
esac
printf '%s %s\n' "$H" "${args[*]}" > "$R/invocation.txt"; echo "pin: ${PIN:-from transcript}" >> "$R/invocation.txt"
cd "$HOME/projects/tupay"; date -u +%FT%TZ > "$R/start.txt"; rc=0
systemd-run --user --scope -q -p RuntimeMaxSec=${CAP:-10800} -p MemoryMax=24G -p MemorySwapMax=0 \
  "$R/steward-copy/author-sandbox.sh" "$C" "$H" "${args[@]}" < /dev/null 2> >(head -c "${TRANSCRIPT_MAX:-2147483648}" > "$R/stderr.txt") \
  | head -c "${TRANSCRIPT_MAX:-2147483648}" > "$R/transcript.jsonl"; rc=${PIPESTATUS[0]}
wait; M=${TRANSCRIPT_MAX:-2147483648}   # third review: a stream cut at the cap must not look complete
for f in transcript.jsonl stderr.txt; do [ "$(stat -c %s "$R/$f")" -ge "$M" ] && echo "$f truncated at $M bytes" >> "$R/truncated.txt"; done
echo $rc > "$R/exit.txt"; date -u +%FT%TZ > "$R/end.txt"; echo "p1-author $N exit $rc"
}
main "$@"; exit $?

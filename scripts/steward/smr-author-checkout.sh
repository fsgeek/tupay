#!/bin/bash
# An SMR author's checkout: a fresh, history-free repository holding only what the registered brief names.
# usage: smr-author-checkout.sh <model|impl> <name>   (creates /home/tony/projects/tupay-smr-<model|impl>-<name>)
# derives: PREREG.md draft 3 §3, §4 (bundle briefs; roles); AGENTS.md rules 4 and 7; steward-practice "Before an author
# starts" (history-free checkouts; inputcheck.sh); practice rule 18 (no foresight, PREREG, drafts, dispositions, hold-outs).
# The frozen harness comes from the steward's tar of 73d9c8b. Removed from it: the harness author's briefs, its defect
# log and the review files under inputs/ (they name review findings, not inputs). Its README stays whole (log 2026-12-01).
set -euo pipefail
R=$1; N=$2; P=/home/tony/projects; S=$P/tupay-private/smr; C=$P/tupay-smr-$R-$N; MAIN=$P/tupay
case $R in model|impl) ;; *) echo "role: model|impl"; exit 2 ;; esac
[ -e "$C" ] && { echo "exists: $C"; exit 1; }
mkdir -p "$C" && tar -xf "$S/harness/rev2-73d9c8b.tar" -C "$C"
rm -rf "$C/BRIEF.md" "$C/BRIEF-2.md" "$C/BRIEF-3.md" "$C/HARNESS-DEFECTS.md" "$C/inputs" "$C/timestamps" "$C/scripts"
mkdir -p "$C/inputs" "$C/scripts/hooks" "$C/$R"
cp "$S/prereg/BRIEF-$R.md" "$C/BRIEF.md"
cp "$S/paper.txt" "$S/inputs-v3.md" "$S/KNOWN-LIMITS-v3.md" "$C/inputs/"
cp "$MAIN/AGENTS.md" "$C/AGENTS.md"
cp "$MAIN/scripts/hooks/post-commit" "$MAIN/scripts/hooks/post-merge" "$C/scripts/hooks/"
printf 'tmp/\n__pycache__/\n' > "$C/.gitignore"
cd "$C"; git init -q -b main
git config user.name "tupay SMR $R author ($N)"; git config user.email "smr-$R-$N@tupay.invalid"
cp scripts/hooks/post-commit scripts/hooks/post-merge .git/hooks/
git add -A; git -c commit.gpgsign=false commit -q -m "inputs for the SMR $R author (steward, unsigned setup commit)"
echo "$C"

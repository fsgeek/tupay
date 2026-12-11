#!/bin/bash
# A P1 author's checkout: a fresh, history-free repository holding only P1-prereg §3's author files, ROLE, an empty
# testbed/schedules/ (kept by .gitkeep) and the OTS hooks. usage: p1-checkout.sh <I1..I5> <model|implementation>
# (creates /home/tony/projects/tupay-p1-<i1..i5>-<model|impl>, and its manifest in experiments/P1/manifests/)
# derives: experiments/P1-prereg.md §3 (the one authoritative list), §4 (instances), §9 (ten history-free checkouts);
# AGENTS.md rules 4 and 7; steward-practice "Before an author starts"; modelled on smr-author-checkout.sh.
# Every §3 file is checked against the sha256 registered at freeze (log 2026-12-10, "P1 registered"); a mismatch aborts.
# scripts/hooks/ and .gitkeep are infrastructure, as in every round since M1, not author inputs (declared in the log).
set -euo pipefail
I=$1; R=$2; P=/home/tony/projects; MAIN=$P/tupay
case $I in I1|I2|I3|I4|I5) ;; *) echo "instance: I1..I5"; exit 2 ;; esac
case $R in model) S=model ;; implementation) S=impl ;; *) echo "role: model|implementation"; exit 2 ;; esac
i=$(echo "$I" | tr I i); C=$P/tupay-p1-$i-$S; MAN=$MAIN/experiments/P1/manifests/p1-$i-$S.sha256
[ -e "$C" ] && { echo "exists: $C"; exit 1; }
declare -A FROZEN=(
  [contract/v1.md]=1309e60970733614510687b6ddd5607a6e3b482f981fe0e639a3600bbcab7d5a
  [failure-model/v1.md]=61c5eb7fc8b49563782e22f125adfb1ba0de7dcf7f2379ebbb7298c847452d83
  [plugfest/encoding-v1.md]=b60962e4a990506a5eb51c5358aa4e19a3663cdfc7df08d60cc613b2373e747a
  [plugfest/schedule-format-p1.md]=2848c7ea544933ccc4514f8c5fd2ea903a4b58d8a2988bad31b6dbc101814b4e
  [AGENTS.md]=bd6d03c9b4535dcb11aea7740130e706d46cec1c4cbc5571459d6dca63f411f3
  [plugfest/recipe-v1.md]=a5b79f5e20a6682c74e85bfc8dd4f4dbece1f512e8d0e62741899532a4e0b2dd
)
for f in "${!FROZEN[@]}"; do
  h=$(sha256sum < "$MAIN/$f" | cut -d' ' -f1); [ "$h" = "${FROZEN[$f]}" ] || { echo "not the frozen $f: $h"; exit 1; }; done
mkdir -p "$C/contract" "$C/failure-model" "$C/plugfest" "$C/testbed/schedules" "$C/scripts/hooks" "$C/$S"
for f in "${!FROZEN[@]}"; do cp "$MAIN/$f" "$C/$f"; done
echo "$R" > "$C/ROLE"; : > "$C/testbed/schedules/.gitkeep"
cp "$MAIN/scripts/hooks/post-commit" "$MAIN/scripts/hooks/post-merge" "$C/scripts/hooks/"
printf 'tmp/\n__pycache__/\n.venv\n' > "$C/.gitignore"
cd "$C"; git init -q -b main
git config user.name "tupay P1 $I $R author"; git config user.email "p1-$i-$S@tupay.invalid"
cp scripts/hooks/post-commit scripts/hooks/post-merge .git/hooks/
mkdir -p .venv/bin; printf '#!/bin/bash\nexec %s/.venv/bin/ots "$@"\n' "$MAIN" > .venv/bin/ots; chmod +x .venv/bin/ots
git add -A; git -c commit.gpgsign=false commit -q -m "inputs for P1 $I, $R author (steward, unsigned setup commit)"
mkdir -p "$(dirname "$MAN")"
find . \( -path ./.git -o -path ./.venv \) -prune -o -type f -print | LC_ALL=C sort | xargs sha256sum > "$MAN"
echo "$C: $(wc -l < "$MAN") files"

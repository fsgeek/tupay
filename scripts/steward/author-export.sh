#!/bin/bash
# Bring an author's work out of its sandbox as data. usage: [EXPORT_BASE=<setup tip>] [EXPORT_MAX=<bytes>] author-export.sh <checkout> <codex|grok> <dest-clone> <allowed-signers>
# derives: AGENTS.md rule 4; log 2026-10-23 "author isolation"; automated security review of author-sandbox.sh
# The author can write its checkout's .git (config, hooks, attributes), so host git must never run there: core.fsmonitor,
# gpg.ssh.program, diff.external, a pager or a filter driver planted by the author would execute outside the sandbox.
# The bundle is made inside the sandbox; the host only fetches from the bundle file into a fresh repository whose
# config is the steward's, then verifies every commit's signature there.
set -euo pipefail
CO=$(realpath "$1"); H=$2; DEST=$(realpath -m "$3"); AS=$(realpath "$4"); SD=$(dirname "$(realpath "$0")")
B=$CO/.tupay-export.bundle
echo '/usr/bin/git bundle create .tupay-export.bundle --branches' | PROBE=1 "$SD/author-sandbox.sh" "$CO" "$H" -s
# The author controls what sits at $B: a symlink would make the host copy a file of Tony's, a FIFO would hang it
# (Codex security review, 2026-12-11). Open without following links or blocking, copy only a regular file, and stop
# at EXPORT_MAX bytes (default 1 GiB; second review, 2026-12-11: an unbounded bundle could fill the host disk).
[ -e "$DEST" ] || [ -e "$DEST.bundle.tmp" ] || [ -e "$DEST.bundle" ] && { echo "exists: $DEST"; exit 1; }
trap 'rm -f "$DEST.bundle.tmp"' EXIT
python3 - "$B" "$DEST.bundle.tmp" "${EXPORT_MAX:-1073741824}" <<'PY'
import os, stat, sys
fd = os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
if not stat.S_ISREG(os.fstat(fd).st_mode): sys.exit("export: not a regular file: " + sys.argv[1])
cap, n = int(sys.argv[3]), 0
with os.fdopen(fd, "rb") as src, open(sys.argv[2], "xb") as dst:
    while (b := src.read(1 << 20)):
        n += len(b)
        if n > cap: sys.exit(f"export: bundle exceeds {cap} bytes")
        dst.write(b)
PY
git init -q "$DEST"
G=(git -C "$DEST" -c core.hooksPath=/dev/null -c gpg.ssh.allowedSignersFile="$AS")
"${G[@]}" bundle verify "$DEST.bundle.tmp" >/dev/null
"${G[@]}" fetch -q "$DEST.bundle.tmp" '+refs/heads/*:refs/remotes/author/*'
echo "signatures (G good, N none, B/U/E bad or unknown):"
"${G[@]}" log --format='%h %G? %s' --remotes=author
# Every author commit must carry a good signature from an allowed key, or the export fails and the bundle is not
# published (second review, 2026-12-11: exit 0 used to mean nothing about signers). The steward's unsigned setup
# commits are exempt only through EXPORT_BASE, the setup tip pinned before the author started (P1:
# experiments/P1/setup-tips.txt); without it, only root commits are exempt.
# Branches only, so every ref published passes this gate (third review: a tag under --all bypassed it). A base is
# required unless EXPORT_ALLOW_ROOTS=1 is given explicitly (third review: an unset base exempted any root).
if [ -z "${EXPORT_BASE:-}" ] && [ "${EXPORT_ALLOW_ROOTS:-}" != 1 ]; then echo "export: EXPORT_BASE is required"; exit 1; fi
if [ -n "${EXPORT_BASE:-}" ]; then
  bad=$("${G[@]}" log --format='%h %G?' --remotes=author "^$EXPORT_BASE" | awk '$2 != "G" {print $1}')
else
  bad=$("${G[@]}" log --format='%h %G? %P' --remotes=author | awk '$3 != "" && $2 != "G" {print $1}')
fi
[ -z "$bad" ] || { echo "export: commits without a good signature: $bad"; exit 1; }
mv "$DEST.bundle.tmp" "$DEST.bundle"; trap - EXIT

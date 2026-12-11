#!/bin/bash
# Run an author's harness in a bubblewrap sandbox that sees only its checkout, the toolchains, and the harness's own
# credential. usage: [PROBE=1] [EGRESS=<allowlist>|--learn] [EXTRA_RO=<path>] [GOPROXY_DIR=<dir>] author-sandbox.sh <checkout> <codex|grok|agy|hermes> [harness args...]
# derives: AGENTS.md rule 4; docs/steward-practice.md "Author isolation"; log 2026-10-22 "what reaches an author's harness"
# Two separate guards. Configuration: HOME is a per-author directory, so none of Tony's Claude, Codex or Grok
# configuration (MCP servers, plugins, hooks, memories, history) loads. Access: only the paths bound below exist
# inside, so the log, other checkouts, khipumaq and ~/.ssh cannot be read by absolute path either.
# Python packages: uv runs offline from the author home's own cache, which the steward fills on the host before launch
# (UV_CACHE_DIR=<author home>/.cache/uv uv run --with <pin> ...); probe 2026-10-23: empty cache fails, filled one works.
# Network: the sandbox has none of its own (--unshare-net). Its only way out is an HTTPS CONNECT proxy on a unix
# socket (egress-proxy.py, outside), reached through a relay inside (sandbox-relay.py), which allows the hosts in
# scripts/steward/egress-<harness>.allow and logs every attempt to tupay-homes/.steward-logs/<checkout>/egress.log (outside the author home). Without it, a plain
# curl from the author's shell reached the public repository and its log (probe, 2026-10-23).
# The credential is copied in and, if the harness rotated it, written back after the run. Until 2026-10-25 it was
# bind-mounted, to keep a refreshing copy from invalidating Tony's login; that did the harm it meant to prevent: a
# refresh rotates the token at the provider, and the harness saves by renaming over auth.json, which a bind-mounted
# file refuses (EBUSY), so the new token was lost and Tony's Grok login died (log 2026-10-25, "the sandbox killed
# Tony's Grok login"). Write-back happens only if Tony's file is unchanged since the copy (else a concurrent run
# already rotated it, and this run's copy is stale) and the new file is JSON with the same top-level keys. The author
# can read its own copy of its harness credential; nothing else of Tony's.
set -euo pipefail
CO=$(realpath "$1"); H=$2; shift 2
U=/home/tony; MAIN=$U/projects/tupay
AH=$(dirname "$CO")/tupay-homes/$(basename "$CO")   # the author's HOME; its transcripts land here
mkdir -p "$AH/.codex" "$AH/.grok" "$AH/.gemini/antigravity-cli/bin" "$AH/.cache" "$AH/go"
NODE=$(dirname "$(dirname "$(readlink -f "$(command -v node)")")")
GROKBIN=$(readlink -f "$U/.grok/bin/grok")
SD=$(dirname "$(realpath "$0")"); EG=${EGRESS:-$SD/egress-$H.allow}
# Host-side logs (egress, model gate) live OUTSIDE the author home, which is bound into the sandbox: a log there can be
# replaced by the author with a symlink to a host file, and the host-side writer would follow it (security review of
# 458694b; for egress.log the hole dates from 2026-10-23). LD is never bound into the sandbox.
LD=$(dirname "$CO")/tupay-homes/.steward-logs/$(basename "$CO"); mkdir -p -m 700 "$LD"
SOCKDIR=$(mktemp -d); python3 "$SD/egress-proxy.py" "$SOCKDIR/egress.sock" "$LD/egress.log" "$EG" & PROXY=$!
KEEP_CRED=0   # the copy is removed at exit unless it holds a rotated token that could not be written back (2026-11-08)
# The author owns $AH and could plant a symlink there pointing at Tony's credential (inside the sandbox /home/tony is $AH,
# outside it is Tony's HOME). realcred refuses any path whose directory or file is a symlink, or that does not resolve
# under $AH. At exit the sandbox's pid namespace is gone, so the check cannot race (security review, 2026-11-08).
realcred() { local d; d=$(dirname "$1"); [ ! -L "$d" ] && [ -d "$d" ] && [ ! -L "$1" ] &&
  case "$(realpath -m "$1")" in "$(realpath "$AH")"/*) return 0 ;; *) return 1 ;; esac; }
rmcred() { [ "$KEEP_CRED" = 1 ] && return; [ -n "${ACRED:-}" ] || return
  if realcred "$ACRED"; then rm -f "$ACRED"; else echo "author-sandbox: $ACRED is not a plain file under the author home; not touched" >&2; fi; }
GATE=; trap 'kill $PROXY ${GATE:-} 2>/dev/null; rm -rf "$SOCKDIR"; rmcred' EXIT
for _ in $(seq 50); do [ -S "$SOCKDIR/egress.sock" ] && break; sleep 0.1; done
args=(--unshare-net --unshare-pid --unshare-ipc --unshare-uts --die-with-parent --new-session --clearenv
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/sbin /sbin --symlink usr/lib /lib --symlink usr/lib64 /lib64
  --ro-bind /etc /etc --ro-bind /mnt/wsl/resolv.conf /mnt/wsl/resolv.conf
  --proc /proc --dev /dev --tmpfs /tmp
  --bind "$AH" "$U"
  --ro-bind "$NODE" "$NODE"
  --ro-bind "$U/projects/tlaplus/tla2tools.jar" "$U/projects/tlaplus/tla2tools.jar"
  --ro-bind "$MAIN/.venv" "$MAIN/.venv" --ro-bind "$U/.local/share/uv/python" "$U/.local/share/uv/python"
  --ro-bind "$U/.local/bin/uv" "$U/.local/bin/uv"
  --ro-bind "${GOPROXY_DIR:-$U/go/pkg/mod/cache/download}" /opt/gomodcache
  ${GOPROXY_DIR:+--setenv GOTOOLCHAIN local}   # a round's own proxy pins the toolchain too (P1: Go 1.22, log 2026-12-10)
  --bind "$CO" "$CO" --chdir "$CO"
  ${EXTRA_RO:+--ro-bind "$EXTRA_RO" "$EXTRA_RO"}   # steward's mutation of the check only: plant one forbidden path
  --bind "$SOCKDIR" /run/egress --ro-bind "$SD/sandbox-relay.py" /opt/sandbox-relay.py
  --setenv HTTPS_PROXY http://127.0.0.1:3128 --setenv https_proxy http://127.0.0.1:3128
  --setenv HTTP_PROXY http://127.0.0.1:3128 --setenv http_proxy http://127.0.0.1:3128
  --setenv ALL_PROXY http://127.0.0.1:3128 --setenv NO_PROXY localhost,127.0.0.1 --setenv no_proxy localhost,127.0.0.1
  --setenv HOME "$U" --setenv USER tony --setenv TERM "${TERM:-xterm}" --setenv LANG C.UTF-8
  --setenv PATH "$NODE/bin:/usr/local/go/bin:$U/.local/bin:/usr/bin"
  --setenv TLA2TOOLS "$U/projects/tlaplus/tla2tools.jar"
  --setenv UV_OFFLINE 1 --setenv GOMODCACHE "$U/go/pkg/mod" --setenv GOPROXY file:///opt/gomodcache --setenv GOSUMDB off --setenv GOFLAGS -modcacherw)   # go.sum still verifies
case $H in
  codex) args+=(--ro-bind "$U/node_modules/@openai" "$U/node_modules/@openai")
         # account-side tools reach past the file sandbox (codex_apps: GitHub, mail, SharePoint; web; browsers), so off
         cmd=("$NODE/bin/node" "$U/node_modules/@openai/codex/bin/codex.js" -c 'web_search="disabled"')
         for f in apps plugins remote_plugin browser_use browser_use_external in_app_browser computer_use image_generation \
                  skill_mcp_dependency_install tool_suggest; do cmd+=(-c "features.$f=false"); done ;;
  grok)  args+=(--ro-bind "$GROKBIN" /opt/grok
                --setenv GROK_CLAUDE_AGENTS_ENABLED 0 --setenv GROK_CLAUDE_HOOKS_ENABLED 0 --setenv GROK_CLAUDE_MCPS_ENABLED 0
                --setenv GROK_CLAUDE_RULES_ENABLED 0 --setenv GROK_CLAUDE_SKILLS_ENABLED 0 --setenv GROK_WORKFLOWS 0)
         # --trust loads AGENTS.md (author checkouts hold no .grok/). An allowlist of internal tool IDs: X search, media
         # and workflows run on xAI's side, past the proxy, and a denylist by shown name removed nothing (2026-10-23)
         cmd=(/opt/grok --trust --disable-web-search --tools \
           run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,task,get_task_output,wait_tasks,kill_task) ;;
  agy)   # agy (Gemini). Its web tools (search_web, read_url_content, browser) run on the provider's side, past the proxy,
         # and headless permissions do not stop them (log 2026-10-25), so a workspace PreToolUse hook allows only an
         # allowlist of tool names (agy-hook/allow.sh). The hook files are bound read-only over the checkout's .agents/,
         # so the author cannot edit them. agy writes its own helper (bin/agentapi) into the author home, so that stays
         # writable (probe 2026-11-28: a read-only bin/ broke run_command). The model is pinned by the caller (--model); agy also offers Claude models.
         mkdir -p "$CO/.agents"
         args+=(--ro-bind "$(readlink -f "$U/.local/bin/agy")" /opt/agy
                --ro-bind "$SD/agy-hook" "$CO/.agents" --ro-bind "$SD/agy-hook" /opt/agy-hook)
         cmd=(/opt/agy) ;;
  hermes) # hermes-agent (Nous), the second builder family's harness (log 2026-12-08). Installed from a pinned export
         # with its lockfile at HERMES_DIR, bound read-only at its own path because the venv's paths are absolute.
         # --safe-mode: no user config, plugins, MCP servers, memory or AGENTS.md injection. -t terminal,file,todo: which
         # tools reach the model is shown by the fake-endpoint probe (experiments/hermes-sandbox-2026-12-08/), not assumed.
         # --yolo: approvals are off and the sandbox is the guard, as for Grok.
         # The author holds NO key. Its only model route is the model gate (model-gate.py, outside), which holds a
         # spend-capped key, forwards only HERMES_MODEL with allowlisted fields, and rejects plugins and web options;
         # openrouter.ai is not in egress-hermes.allow (security review of b292c7c: a raw key plus a shell reaches any
         # model and OpenRouter's server-side web tools, past the egress proxy).
         HD=${HERMES_DIR:-$U/projects/harness-hermes-0fb1308}
         : "${HERMES_MODEL:?HERMES_MODEL (the pinned OpenRouter model id) is required}"
         GKEY=${HERMES_KEY:-$U/.config/tupay/openrouter-probe.key}
         [ -s "$GKEY" ] || { echo "no gate key at $GKEY" >&2; exit 2; }
         python3 "$SD/model-gate.py" "$SOCKDIR/gate.sock" "$LD/model-gate.log" "$GKEY" "$HERMES_MODEL" & GATE=$!
         for _ in $(seq 100); do [ -S "$SOCKDIR/gate.sock" ] && break; sleep 0.1; done
         [ -S "$SOCKDIR/gate.sock" ] || { echo "model gate did not start" >&2; kill $GATE 2>/dev/null; exit 2; }
         args+=(--ro-bind "$HD" "$HD")
         cmd=("$HD/.venv/bin/hermes" chat --safe-mode --yolo -t terminal,file,todo
              --provider custom --base-url http://127.0.0.1:8780/v1 --api-key gate -m "$HERMES_MODEL") ;;
  *) echo "harness: codex|grok|agy|hermes" >&2; exit 2 ;;
esac
if [ "$H" != hermes ]; then   # hermes gets no credential: the model gate holds the key outside
case $H in agy) CREL=.gemini/antigravity-cli/antigravity-oauth-token ;; *) CREL=.$H/auth.json ;; esac
CRED=$U/$CREL; ACRED=$AH/$CREL
[ -s "$CRED" ] || { echo "no credential at $CRED (log in on the host first)" >&2; exit 2; }
mkdir -p "$(dirname "$ACRED")"; realcred "$ACRED" || { echo "author-sandbox: $ACRED is a symlink or outside the author home; refusing" >&2; exit 2; }
install -m 600 "$CRED" "$ACRED"; ORIG=$(sha256sum < "$CRED")
fi
[ -n "${PROBE:-}" ] && cmd=(bash)   # PROBE=1: a shell in the same sandbox, for the steward's access probes
# the relay starts first; the harness waits for its port
bwrap "${args[@]}" bash -c '/usr/bin/python3 /opt/sandbox-relay.py /run/egress/egress.sock &
  [ -S /run/egress/gate.sock ] && /usr/bin/python3 /opt/sandbox-relay.py /run/egress/gate.sock 8780 &
  for _ in $(seq 50); do
  (exec 3<>/dev/tcp/127.0.0.1/3128) 2>/dev/null && break; sleep 0.1; done; exec "$@"' relay "${cmd[@]}" "$@" && rc=0 || rc=$?
if [ "$H" != hermes ] && realcred "$ACRED" && [ -s "$ACRED" ] && [ "$(sha256sum < "$ACRED")" != "$ORIG" ]; then
  if [ "$(sha256sum < "$CRED")" = "$ORIG" ] && python3 -c 'import json,sys; a,b=(json.load(open(f)) for f in sys.argv[1:]); sys.exit(0 if isinstance(a,dict) and a.keys()==b.keys() else 1)' "$ACRED" "$CRED"; then
    install -m 600 "$ACRED" "$CRED.tupay-new" && mv "$CRED.tupay-new" "$CRED" && echo "author-sandbox: rotated $H credential written back" >&2
  else KEEP_CRED=1; echo "author-sandbox: $H credential rotated in the sandbox but not written back (Tony's changed meanwhile, or shape differs); copy kept at $ACRED" >&2; fi
fi
exit $rc

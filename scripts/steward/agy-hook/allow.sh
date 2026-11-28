#!/bin/bash
# PreToolUse hook for a sandboxed agy author: allow only local file and shell tools; deny everything else (web search,
# URL reads, browser, MCP, subagents, scheduling, image generation), because those run on the provider's side, past the
# sandbox's proxy. Each call is logged to the author home (the hook directory itself is read-only).
# derives: docs/steward-practice.md "Authors run sandboxed"; log 2026-10-25 (search_web ran headless with no prompt)
IN=$(cat); printf '%s\n' "$IN" >> "$HOME/agy-hook.jsonl"
N=$(printf '%s' "$IN" | /usr/bin/python3 -c 'import json,sys; print(json.load(sys.stdin).get("toolCall",{}).get("name",""))' 2>/dev/null)
case "$N" in
  # agy 1.4.12 declares 15 tools to the model (probe 3, 2026-11-28); the local ones are allowed. The init event's longer
  # list (view_file, list_dir, ...) is the older tool set; its local file tools stay allowed in case a version uses them.
  run_command|read_file|write_file|edit_file|manage_task|update_steps|\
  command_status|send_command_input|view_file|write_to_file|replace_file_content|multi_replace_file_content|\
  sed_file|list_dir|find_by_name|grep_search|finish|wait|wait_5_seconds)
    echo '{"decision":"allow"}' ;;
  *) echo "{\"decision\":\"deny\",\"reason\":\"tool $N is not available to an author in this sandbox\"}" ;;
esac

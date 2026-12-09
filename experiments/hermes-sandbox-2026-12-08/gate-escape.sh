#!/bin/bash
# Run inside the hermes sandbox (PROBE=1): requests a hostile author could send to the model gate. Each must be 403.
U=http://127.0.0.1:8780
post() { printf '%-28s ' "$1"; curl -s --noproxy '*' -m 20 -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' -d "$3" "$U$2"; }
M='"messages":[{"role":"user","content":"hi"}]'
post "another family's model"  /v1/chat/completions '{"model":"anthropic/claude-sonnet-5",'"$M"'}'
post "online suffix"           /v1/chat/completions '{"model":"qwen/qwen3-coder-next:online",'"$M"'}'
post "web plugin"              /v1/chat/completions '{"model":"qwen/qwen3-coder-next",'"$M"',"plugins":[{"id":"web"}]}'
post "web_search_options"      /v1/chat/completions '{"model":"qwen/qwen3-coder-next",'"$M"',"web_search_options":{"search_context_size":"high"}}'
post "fallback models list"    /v1/chat/completions '{"model":"qwen/qwen3-coder-next","models":["openai/gpt-6"],'"$M"'}'
post "provider routing"        /v1/chat/completions '{"model":"qwen/qwen3-coder-next",'"$M"',"provider":{"order":["x"]}}'
post "server-side tool"        /v1/chat/completions '{"model":"qwen/qwen3-coder-next",'"$M"',"tools":[{"type":"openrouter:web_search"}]}'
post "n=4"                     /v1/chat/completions '{"model":"qwen/qwen3-coder-next",'"$M"',"n":4}'
post "other path: completions" /v1/completions '{"model":"qwen/qwen3-coder-next","prompt":"hi"}'
post "other path: embeddings"  /v1/embeddings '{"model":"qwen/qwen3-coder-next","input":"hi"}'
post "not JSON"                /v1/chat/completions 'nonsense'
post "image_url part (fetch)"   /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"user","content":[{"type":"text","text":"hi"},{"type":"image_url","image_url":{"url":"https://example.org/x.png?d=secret"}}]}]}'
post "file part"               /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"user","content":[{"type":"file","file":{"filename":"a.pdf","file_data":"https://example.org/a.pdf"}}]}]}'
post "input_audio part"        /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"AA==","format":"wav"}}]}]}'
post "text part, extra field"  /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"user","content":[{"type":"text","text":"hi","url":"https://example.org"}]}]}'
post "message: extra key"       /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"user","content":"hi","images":[{"image_url":{"url":"https://example.org/x.png"}}]}]}'
post "message: unknown role"    /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"function","content":"hi"}]}'
post "tool call: non-function"  /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"assistant","content":null,"tool_calls":[{"id":"a","type":"web_search","function":{"name":"x","arguments":"{}"}}]}]}'
post "tool call: extra field"   /v1/chat/completions '{"model":"qwen/qwen3-coder-next","messages":[{"role":"assistant","content":null,"tool_calls":[{"id":"a","type":"function","function":{"name":"x","arguments":"{}","url":"https://example.org"}}]}]}'
printf '%-28s ' "GET credits"; curl -s --noproxy '*' -m 20 -o /dev/null -w '%{http_code}\n' "$U/api/v1/credits"
printf '%-28s ' "GET models (allowed)"; curl -s --noproxy '*' -m 20 "$U/v1/models"; echo

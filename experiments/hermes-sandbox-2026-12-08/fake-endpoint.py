#!/usr/bin/env python3
"""A fake OpenAI-compatible endpoint for the hermes tool-surface probe. Records every request body (JSONL) and answers
with one fixed assistant message, streamed or not. No model is called and nothing is spent.
usage: fake-endpoint.py <port> <log.jsonl> [script.json]
script.json (optional): a list of turns, one per chat request in order; each {"text": ...} or
{"tool_calls": [{"name": ..., "arguments": {...}}]}. Past its end, or without one, every answer is REPLY."""
import json, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
PORT, LOG = int(sys.argv[1]), sys.argv[2]
SCRIPT = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else []
N = [0]
REPLY = "probe reply: no tools used."

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        with open(LOG, "a") as f: f.write(json.dumps({"method": "GET", "path": self.path}) + "\n")
        self._json({"object": "list", "data": [{"id": "probe/fake", "object": "model", "context_length": 131072}]})
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0)
        try: req = json.loads(body)
        except Exception: req = {"unparsed": body.decode(errors="replace")[:2000]}
        with open(LOG, "a") as f: f.write(json.dumps({"method": "POST", "path": self.path, "body": req}) + "\n")
        model = req.get("model", "probe/fake") if isinstance(req, dict) else "probe/fake"
        turn = SCRIPT[N[0]] if N[0] < len(SCRIPT) else {"text": REPLY}
        N[0] += 1
        calls = [{"id": f"call_{N[0]}_{i}", "type": "function",
                  "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
                 for i, c in enumerate(turn.get("tool_calls", []))]
        msg = {"role": "assistant", "content": turn.get("text")}
        if calls: msg["tool_calls"] = calls
        fin = "tool_calls" if calls else "stop"
        usage = {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}
        if isinstance(req, dict) and req.get("stream"):
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
            def ev(d): self.wfile.write(b"data: " + json.dumps(d).encode() + b"\n\n")
            base = {"id": "c1", "object": "chat.completion.chunk", "created": int(time.time()), "model": model}
            delta = {"role": "assistant", "content": msg["content"]}
            if calls: delta["tool_calls"] = [{"index": i, **c} for i, c in enumerate(calls)]
            ev({**base, "choices": [{"index": 0, "delta": delta, "finish_reason": None}]})
            ev({**base, "choices": [{"index": 0, "delta": {}, "finish_reason": fin}], "usage": usage})
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self._json({"id": "c1", "object": "chat.completion", "created": int(time.time()), "model": model,
                        "choices": [{"index": 0, "message": msg, "finish_reason": fin}], "usage": usage})

HTTPServer(("127.0.0.1", PORT), H).serve_forever()

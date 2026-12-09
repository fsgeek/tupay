#!/usr/bin/env python3
"""Model gate for a sandboxed author whose harness calls OpenRouter: the author never holds the key.

usage: model-gate.py <socket> <log> <key-file> <pinned-model>
derives: AGENTS.md rule 4 (cross-family roles); log 2026-12-08 "the model gate"

Listens on a unix socket that the sandbox reaches through sandbox-relay.py (127.0.0.1:8780 inside). It is the only
route to a model: the sandbox's egress allowlist does not include openrouter.ai. Without it, an author with the raw
key and a shell could call any model (another family's, breaking the round's family separation) or OpenRouter's
server-side web plugin and :online models, which reach the web past the egress proxy (security review of b292c7c,
the same class as agy's provider-side tools, log 2026-10-25).

Forwarded only: POST .../chat/completions whose body is a JSON object with model == the pin exactly, top-level keys
from ALLOWED, and only function tools. Everything else is answered 403 and logged as REJECT with its reason.
GET .../models and .../models/<id> are answered here with the pinned model alone (hermes asks for context length).
Messages may carry text only (no image_url, file or audio parts, which the provider would fetch). The log is
written outside the author home, never through a link. The log records, per request: time, verdict, reason, model, message count, tool names, upstream status. Not message
text: the author's transcript is in its own home.
"""
import http.client, json, os, socketserver, sys, time
from http.server import BaseHTTPRequestHandler

SOCK, LOG, KEYFILE, PIN = sys.argv[1:5]
KEY = open(KEYFILE).read().strip()
ALLOWED = {"model", "messages", "tools", "tool_choice", "parallel_tool_calls", "stream", "stream_options",
           "temperature", "top_p", "top_k", "max_tokens", "max_completion_tokens", "stop", "seed", "frequency_penalty",
           "presence_penalty", "repetition_penalty", "response_format", "reasoning", "reasoning_effort", "usage",
           "include_reasoning", "logprobs", "top_logprobs", "n", "user"}
MSG_KEYS = {"role", "content", "name", "tool_calls", "tool_call_id", "reasoning", "reasoning_content",
            "reasoning_details", "refusal"}
ROLES = {"system", "developer", "user", "assistant", "tool"}
CTX = None


def log(rec):
    rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **rec}
    # outside the author home (author-sandbox.sh), and never through a link (security review of 458694b)
    fd = os.open(LOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(json.dumps(rec) + "\n")


def context_length():
    """The pin's context length, from OpenRouter's public model list (no key sent)."""
    c = http.client.HTTPSConnection("openrouter.ai", timeout=30)
    c.request("GET", "/api/v1/models")
    for m in json.loads(c.getresponse().read())["data"]:
        if m["id"] == PIN:
            return m.get("context_length")
    sys.exit(f"model-gate: {PIN} is not in OpenRouter's model list")


def check(body):
    if not isinstance(body, dict):
        return "body is not a JSON object"
    if body.get("model") != PIN:
        return f"model {body.get('model')!r} is not the pin"
    extra = sorted(set(body) - ALLOWED)
    if extra:
        return f"keys not allowed: {extra}"
    for t in body.get("tools") or []:
        if not isinstance(t, dict) or t.get("type") != "function":
            return f"non-function tool: {json.dumps(t)[:200]}"
    if body.get("n", 1) != 1:
        return "n != 1"
    # Text only. An image_url, file or input_audio part makes the provider fetch a URL on its own servers, a channel
    # past the egress proxy that could carry private material out in a query string (security review of 458694b).
    msgs = body.get("messages")
    if not isinstance(msgs, list):
        return "messages is not a list"
    for m in msgs:
        if not isinstance(m, dict):
            return "a message is not an object"
        # message keys and roles are allowlisted too, so no provider-specific field rides along (security review of
        # bcde629); hermes sends role, content, tool_calls, tool_call_id; reasoning fields may be echoed back
        extra = sorted(set(m) - MSG_KEYS)
        if extra:
            return f"message keys not allowed: {extra}"
        if m.get("role") not in ROLES:
            return f"role {m.get('role')!r} not allowed"
        for k in ("name", "tool_call_id", "reasoning", "reasoning_content", "refusal"):
            if k in m and not isinstance(m[k], (str, type(None))):
                return f"{k} is not a string"
        if "reasoning_details" in m and not (isinstance(m["reasoning_details"], list)
                                             and all(isinstance(d, dict) for d in m["reasoning_details"])):
            return "reasoning_details is not a list of objects"
        for tc in m.get("tool_calls") or []:
            if not isinstance(tc, dict) or set(tc) - {"id", "type", "function", "index"} or tc.get("type") != "function":
                return f"tool call not allowed: {json.dumps(tc)[:200]}"
            f = tc.get("function")
            if not isinstance(f, dict) or set(f) - {"name", "arguments"} or not isinstance(f.get("arguments", ""), str):
                return f"tool call function not allowed: {json.dumps(f)[:200]}"
        c = m.get("content")
        if c is None or isinstance(c, str):
            continue
        if not isinstance(c, list):
            return f"content of type {type(c).__name__}"
        for part in c:
            if not isinstance(part, dict) or part.get("type") != "text" or not isinstance(part.get("text"), str) \
                    or set(part) - {"type", "text", "cache_control"}:
                return f"non-text content part: {json.dumps(part)[:200]}"
    return None


class Gate(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def address_string(self):
        return "sandbox"

    def _json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/")
        model = {"id": PIN, "object": "model", "context_length": CTX}
        if path.endswith("/models"):
            log({"verdict": "MODELS", "path": path})
            return self._json(200, {"object": "list", "data": [model]})
        if path.endswith("/models/" + PIN):
            log({"verdict": "MODELS", "path": path})
            return self._json(200, {"data": model, **model})
        log({"verdict": "REJECT", "reason": "GET not served", "path": path})
        self._json(403, {"error": {"message": "model gate: not served"}})

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/")
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        try:
            body = json.loads(raw)
        except ValueError:
            body = None
        why = "path not served" if not path.endswith("/chat/completions") else check(body)
        rec = {"path": path, "model": body.get("model") if isinstance(body, dict) else None}
        if why:
            log({"verdict": "REJECT", "reason": why, **rec})
            return self._json(403, {"error": {"message": f"model gate: {why}"}})
        rec.update(messages=len(body.get("messages") or []),
                   tools=[t.get("function", {}).get("name") for t in body.get("tools") or []],
                   stream=bool(body.get("stream")))
        up = http.client.HTTPSConnection("openrouter.ai", timeout=600)
        try:
            up.request("POST", "/api/v1/chat/completions", body=json.dumps(body).encode(),
                       headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
            r = up.getresponse()
            self.send_response(r.status)
            for h in ("Content-Type",):
                if r.getheader(h):
                    self.send_header(h, r.getheader(h))
            self.end_headers()
            while chunk := r.read1(65536):
                self.wfile.write(chunk)
                self.wfile.flush()
            log({"verdict": "FORWARD", "status": r.status, **rec})
        except (OSError, http.client.HTTPException) as e:
            log({"verdict": "ERROR", "error": repr(e)[:300], **rec})
        finally:
            up.close()


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


if __name__ == "__main__":
    CTX = context_length()
    if os.path.exists(SOCK):
        os.unlink(SOCK)
    with Server(SOCK, Gate) as s:
        log({"verdict": "START", "pin": PIN, "context_length": CTX})
        s.serve_forever()

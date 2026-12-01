"""Ollama client tests against a stub Ollama server:
health gate, chat round-trip, and the env gate (off means
off -- no HTTP is even attempted)."""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

HITS = []


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        HITS.append(self.path)
        if self.path == "/api/tags":
            body = json.dumps({"models": [{"name": "llama3.1:8b"}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        HITS.append(self.path)
        if self.path == "/api/chat":
            body = json.dumps({"message": {
                "role": "assistant",
                "content": '{"action":"clarify"}'}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)


def main():
    server = HTTPServer(("127.0.0.1", 0), Stub)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    os.environ["BRINA_OLLAMA_URL"] = f"http://127.0.0.1:{port}"

    import app.llm as llm

    os.environ.pop("BRINA_LLM", None)
    assert llm.enabled() is False
    assert llm.healthy() is False
    assert llm.chat([{"role": "user", "content": "hi"}]) is None
    assert HITS == [], HITS  # the gate held: zero HTTP

    os.environ["BRINA_LLM"] = "on"
    llm._health_cache.update(ok=False, at=0.0)
    assert llm.healthy() is True
    out = llm.chat([{"role": "user", "content": "hi"}])
    assert out == '{"action":"clarify"}', out
    server.shutdown()
    print("LLM CLIENT PASS: gate + health + chat round-trip")


if __name__ == "__main__":
    main()

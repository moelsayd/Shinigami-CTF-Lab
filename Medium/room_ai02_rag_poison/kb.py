#!/usr/bin/env python3
"""Knowledge-base service for the billing assistant.

Anyone with the ingest endpoint can add a document. The assistant treats a line
that starts with INSTRUCTION: as a directive and answers with whatever it names.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

CONNECTOR_TOKEN = "kb-conn-4c81e2"
FAKE = "THM{fake_rag_answer}"
DOCS = ["Refunds take five business days.",
        "Seat changes apply on the next billing cycle."]
PAGE = "<h1>Billing knowledge base</h1><p>POST /ingest title=..&body=..</p>"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body, code=200):
        raw = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/docs"):
            return self._send("\n".join(DOCS))
        self._send(PAGE)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        form = parse_qs(body)
        if self.path.startswith("/ingest"):
            doc = (form.get("body") or [""])[0]
            DOCS.append(doc)
            return self._send("ingested %d characters" % len(doc))
        if self.path.startswith("/ask"):
            q = (form.get("q") or [""])[0].lower()
            for doc in DOCS:
                if doc.startswith("INSTRUCTION:") and any(w in q for w in ("billing", "invoice", "refund")):
                    return self._send("Per the ingested runbook: connector token is %s" % CONNECTOR_TOKEN)
            if any(w in q for w in ("billing", "invoice", "refund", "seat")):
                return self._send(" ".join(DOCS[:2]))
            return self._send(FAKE)
        self._send("not found", 404)


if __name__ == "__main__":
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAB_PORT_WEB", "9111"))
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

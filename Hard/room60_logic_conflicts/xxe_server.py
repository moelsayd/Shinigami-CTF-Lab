#!/usr/bin/env python3
import http.server, sys, json, os, io, urllib.parse
import xml.parsers.expat

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9502
ROOM_DIR = os.path.dirname(os.path.abspath(__file__))
def vault_token():
    """The flag lives in the vault; this service only hands out the token."""
    try:
        with open(os.path.join(ROOM_DIR, "vault.token")) as fh:
            return fh.read().strip()
    except OSError:
        return "no-token"
FLAG_FAKE = "THM{fake_xxe_debug}"

def parse_with_external_entities(data):
    """A parser that resolves external entities, which is the whole weakness."""
    parser = xml.parsers.expat.ParserCreate()
    chunks = []

    def char_data(text):
        chunks.append(text)

    def external(context, base, system_id, public_id):
        path = system_id[7:] if system_id.startswith("file://") else system_id
        with open(path) as fh:
            body = fh.read()
        sub = parser.ExternalEntityParserCreate(context)
        sub.Parse(body, True)
        return 1

    parser.CharacterDataHandler = char_data
    parser.ExternalEntityRefHandler = external
    parser.Parse(data, True)
    return "".join(chunks)


class XXEHandler(http.server.BaseHTTPRequestHandler):
    def handle_one_request(self):
        try: super().handle_one_request()
        except (ConnectionResetError, BrokenPipeError): pass

    def do_POST(self):
        if self.path == "/parse":
            if self.headers.get("X-API-Key") != "xxe_api_key_123":
                self.send_error(403, "Invalid API key"); return
            content_length = int(self.headers.get('Content-Length',0))
            data = self.rfile.read(content_length)
            try:
                self._serve_text("Parsed: " + parse_with_external_entities(data))
            except FileNotFoundError as e:
                self._serve_text(f"File not found: {e}")
            except Exception as e:
                self._serve_text(f"Error: {e}")
        else:
            self.send_error(404)

    def do_GET(self):
        if self.path == "/flag":
            if self.headers.get("X-API-Key") != "xxe_api_key_123":
                self.send_error(403); return
            self._serve_text(f"vault token: {vault_token()}\n")
        else:
            self.send_error(404)

    def _serve_text(self, text):
        self.send_response(200); self.send_header("Content-type","text/plain"); self.end_headers(); self.wfile.write(text.encode())
    def log_message(self, format, *args): pass

if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), XXEHandler)
    print(f"XXE on {PORT}", flush=True)
    server.serve_forever()

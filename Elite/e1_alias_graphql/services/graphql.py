#!/usr/bin/env python3
"""Alias - a GraphQL gateway whose authorisation check never looks inside fragments."""
import http.server, json, os, re, sys

PORT = int(os.environ.get("LAB_PORT_WEB") or (sys.argv[1] if len(sys.argv) > 1 else 8080))
FLAG = "@@FLAG@@"
USERS = {
    1: {"id": 1, "name": "guest", "email": "guest@northwind.test", "role": "user", "privateEmail": None},
    2: {"id": 2, "name": "ops", "email": "ops@northwind.test", "role": "staff", "privateEmail": None},
    3: {"id": 3, "name": "admin", "email": "admin@northwind.test", "role": "admin", "privateEmail": FLAG},
}
INTERNAL = {"privateEmail"}
TOKEN = re.compile(r'\.\.\.|[{}(),:]|"(?:\\.|[^"])*"|[A-Za-z_][A-Za-z0-9_]*|-?\d+')
SCHEMA = {"types": [
    {"name": "Query", "fields": [{"name": "me"}, {"name": "user"}, {"name": "users"}]},
    {"name": "User", "fields": [{"name": "id"}, {"name": "name"}, {"name": "email"}, {"name": "role"},
                                {"name": "privateEmail", "description": "internal - not exposed"}]}]}


class Parser:
    def __init__(self, text):
        self.tokens = TOKEN.findall(text)
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        token = self.peek()
        self.pos += 1
        return token

    def expect(self, token):
        if self.take() != token:
            raise ValueError("parse error")

    def document(self):
        ops, fragments = [], {}
        while self.peek() is not None:
            token = self.peek()
            if token == "fragment":
                self.take()
                name = self.take()
                self.expect("on")
                self.take()
                fragments[name] = self.selection()
            elif token in ("query", "mutation"):
                self.take()
                if self.peek() not in ("{", None):
                    self.take()
                ops.append(self.selection())
            elif token == "{":
                ops.append(self.selection())
            else:
                self.take()
        return ops, fragments

    def selection(self):
        self.expect("{")
        fields = []
        while self.peek() not in ("}", None):
            if self.peek() == "...":
                self.take()
                fields.append(("__spread__", self.take(), {}, []))
                continue
            name = self.take()
            alias, args, children = name, {}, []
            if self.peek() == ":":
                self.take()
                name = self.take()
            if self.peek() == "(":
                self.take()
                while self.peek() not in (")", None):
                    key = self.take()
                    self.expect(":")
                    args[key] = self.take().strip('"')
                    if self.peek() == ",":
                        self.take()
                self.expect(")")
            if self.peek() == "{":
                children = self.selection()
            fields.append((alias, name, args, children))
        self.expect("}")
        return fields


def one_level_names(fields):
    """What the gateway calls 'the fields in the query' - it stops one level in."""
    names = set()
    for _, name, _, children in fields:
        names.add(name)
        for _, child, _, _ in children:
            names.add(child)
    return names


def resolve(fields, obj, fragments, viewer):
    out = {}
    for alias, name, args, children in fields:
        if alias == "__spread__":
            out.update(resolve(fragments.get(name, []), obj, fragments, viewer))
            continue
        if name == "__schema":
            out[alias] = SCHEMA
            continue
        if name == "me":
            value = viewer
        elif name == "user":
            value = USERS.get(int(args.get("id", "1")))
        elif name == "users":
            value = list(USERS.values())
        elif isinstance(obj, dict) and name in obj:
            value = obj[name]
        else:
            continue
        if children:
            if isinstance(value, dict):
                value = resolve(children, value, fragments, viewer)
            elif isinstance(value, list):
                value = [resolve(children, item, fragments, viewer) for item in value]
        out[alias] = value
    return out


PAGE = """<!doctype html><meta charset=utf-8><title>Northwind Graph</title>
<body style="font-family:system-ui;background:#0b0e14;color:#c9d1d9;padding:2rem">
<h1>Northwind Graph</h1><p>POST GraphQL to <code>/graphql</code> as <code>{"query": "..."}</code>.</p>
<p>The gateway blocks internal fields such as <code>privateEmail</code>. See <code>__schema</code>.</p></body>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, '{"ok":true}') if self.path == "/health" else self._send(200, PAGE, "text/html")

    def do_POST(self):
        if self.path != "/graphql":
            self._send(404, '{"errors":[{"message":"not found"}]}')
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            query = body.get("query", "")
        except ValueError:
            self._send(400, '{"errors":[{"message":"bad json"}]}')
            return
        try:
            ops, fragments = Parser(query).document()
        except (ValueError, IndexError):
            self._send(200, '{"errors":[{"message":"syntax error"}]}')
            return
        for op in ops:
            blocked = one_level_names(op) & INTERNAL
            if blocked:
                self._send(200, json.dumps({"errors": [{"message": "field %s is internal" % sorted(blocked)[0]}]}))
                return
        viewer = USERS[1]
        data = {}
        for op in ops:
            data.update(resolve(op, viewer, fragments, viewer))
        self._send(200, json.dumps({"data": data}))


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

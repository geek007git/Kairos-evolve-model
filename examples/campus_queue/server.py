"""Synthetic source-inspection fixture; not executed by the evaluator."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

tickets = []
next_id = 1


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, value):
        raw = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            self.respond(200, {"status": "ok"})
        elif self.path == "/tickets":
            self.respond(200, {"tickets": tickets})
        else:
            self.respond(404, {"error": "not found"})

    def do_POST(self):
        global next_id
        if self.path != "/tickets":
            return self.respond(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                return self.respond(400, {"error": "invalid body length"})
            payload = json.loads(self.rfile.read(size))
            name = payload.get("name", "").strip()
            if not name or len(name) > 80:
                return self.respond(400, {"error": "name must contain 1–80 characters"})
        except (ValueError, TypeError, AttributeError):
            return self.respond(400, {"error": "invalid request"})
        ticket = {"id": next_id, "name": name}
        next_id += 1
        tickets.append(ticket)
        self.respond(201, ticket)

    def do_DELETE(self):
        try:
            ticket_id = int(self.path.removeprefix("/tickets/"))
        except ValueError:
            return self.respond(404, {"error": "not found"})
        for index, ticket in enumerate(tickets):
            if ticket["id"] == ticket_id:
                tickets.pop(index)
                return self.respond(200, {"removed": ticket_id})
        self.respond(404, {"error": "ticket not found"})


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()


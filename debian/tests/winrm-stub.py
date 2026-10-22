#!/usr/bin/python3
# Minimal HTTP server standing in for a WinRM endpoint: it records each
# request and answers 401. Usage: winrm-stub.py PORT_FILE LOG_FILE
import http.server
import os
import sys


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        scheme = (self.headers.get("Authorization") or "").split(" ")[0]
        with open(sys.argv[2], "a") as log:
            log.write(f"{self.command} {self.path} "
                      f"UA={self.headers.get('User-Agent')} AUTH={scheme}\n")
        self.send_response(401)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
with open(sys.argv[1] + ".tmp", "w") as f:
    f.write(str(server.server_address[1]))
# Rename so the port file never appears half written
os.rename(sys.argv[1] + ".tmp", sys.argv[1])
server.serve_forever()

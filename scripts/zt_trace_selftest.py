#!/usr/bin/env python3
"""Does the recording proxy forward a request body?

It did not: every POST through it sent a Content-Length and no body, the target waited for bytes
that never came, and the arm died on the upstream timeout - which read as a mysterious non-zero exit
while the gate reported correctly on evidence the proxy had silently destroyed. A proxy that drops
bodies is invisible until something depends on a body, so this depends on one.

Loopback only: a local upstream, a local proxy, one POST, no estate traffic.
"""
import http.client
import http.server
import json
import subprocess
import sys
import threading

BODY = b'{"probe": "the body a proxy must not eat"}'
got = {}


class Upstream(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        got['body'] = self.rfile.read(int(self.headers.get('content-length') or 0))
        self.send_response(200)
        self.send_header('content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'ok')

    def log_message(self, *a):
        pass


def main():
    up = http.server.HTTPServer(('127.0.0.1', 0), Upstream)
    threading.Thread(target=up.serve_forever, daemon=True).start()
    p = subprocess.Popen([sys.executable, '-u', 'scripts/zt_trace.py'], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True)
    try:
        url = json.loads(p.stdout.readline())['proxy']
        host, port = url.replace('http://', '').split(':')
        c = http.client.HTTPConnection(host, int(port), timeout=10)
        c.request('POST', f'http://127.0.0.1:{up.server_address[1]}/probe', body=BODY,
                  headers={'content-type': 'application/json', 'content-length': str(len(BODY))})
        try:
            r = c.getresponse()
            r.read()
        except (TimeoutError, OSError) as e:
            # The upstream never answered because it was still waiting for a body that never came.
            # That is the failure this test exists to name, so it is reported, not raised.
            got.setdefault('error', str(e))
    finally:
        p.stdin.close()
        p.wait(timeout=10)
        up.shutdown()
    if got.get('body') != BODY:
        print(f'FAIL: the upstream received {len(got.get("body") or b"")} bytes of {len(BODY)}: '
              f'the proxy dropped the request body')
        return 1
    print(f'PASS: the upstream received all {len(BODY)} bytes of the request body through the proxy')
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""zt_trace - the recording proxy the proof gate runs a candidate's arms behind.

Why this exists: a proof used to be a difference in stdout, and nothing tied that
difference to the asset the manifest named. A PoC pointed at a local mock, or at
nothing at all, produced a `proven` verdict. This module records the host every
arm actually opened, so the gate can refuse a proof whose runs never reached the
asset it claims.

It is a plain HTTP proxy: it records the host of every absolute-URI request and
every CONNECT, then forwards the bytes. It records hosts, never bodies, headers
or credentials.

What it cannot see, stated rather than hidden: a PoC that opens a raw socket,
or one that ignores `http_proxy`/`https_proxy`, produces no recorded host. That is
refused by the gate, not waved through - a proof that cannot show where it went is
not evidence that it went to the asset.
"""

from __future__ import annotations

import http.client
import re
import socket
import socketserver
import threading
import urllib.parse


def norm(text: str) -> str:
    """Whitespace-insensitive comparison. One space must not decide a verdict."""
    return re.sub(r"\s+", " ", text or "").strip()


def asset_host(asset: str) -> str:
    """The host part of a declared asset: `host`, `host:port`, or a URL."""
    a = (asset or "").strip()
    if "://" in a:
        a = urllib.parse.urlsplit(a).netloc or ""
    a = a.split("/")[0].split("@")[-1]
    if a.startswith("["):
        return a.split("]")[0].lstrip("[")
    return a.split(":")[0]


def asset_port(asset: str):
    a = (asset or "").strip()
    if "://" in a:
        a = urllib.parse.urlsplit(a).netloc or ""
    a = a.split("/")[0]
    if a.startswith("["):
        rest = a.split("]", 1)[1] if "]" in a else ""
        return int(rest.lstrip(":")) if rest.lstrip(":").isdigit() else None
    if ":" in a:
        p = a.rsplit(":", 1)[1]
        return int(p) if p.isdigit() else None
    return None


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            line = self.rfile.readline(65536).decode("latin-1")
            if not line:
                return
            parts = line.split()
            if len(parts) < 2:
                return
            method, target = parts[0], parts[1]
            headers = []
            while True:
                h = self.rfile.readline(65536).decode("latin-1")
                if h in ("\r\n", "\n", ""):
                    break
                headers.append(h)

            if method.upper() == "CONNECT":
                host, _, port = target.partition(":")
                port = int(port or 443)
                self.server.record(host, port)
                self._tunnel(host, port)
                return

            u = urllib.parse.urlsplit(target)
            host = u.hostname or ""
            port = u.port or 80
            self.server.record(host, port)
            conn = http.client.HTTPConnection(host, port, timeout=20)
            hdrs = {}
            for h in headers:
                if ":" in h:
                    k, v = h.split(":", 1)
                    if k.strip().lower() in ("proxy-connection", "connection", "host"):
                        continue
                    hdrs[k.strip()] = v.strip()
            hdrs["Host"] = u.netloc
            path = u.path or "/"
            if u.query:
                path += "?" + u.query
            # forward the request body: without this a POST tells the target a
            # Content-Length and sends nothing, so the target blocks until the
            # upstream timeout and every POST-based arm fails with a 502.
            body = b""
            length = 0
            chunked = False
            for k, v in hdrs.items():
                lk = k.lower()
                if lk == "content-length":
                    try:
                        length = int(v)
                    except ValueError:
                        length = 0
                elif lk == "transfer-encoding" and "chunked" in v.lower():
                    chunked = True
            if chunked:
                while True:
                    line = self.rfile.readline(65536)
                    if not line:
                        break
                    size = int((line.split(b";")[0].strip() or b"0"), 16)
                    if size == 0:
                        self.rfile.readline(65536)
                        break
                    body += self.rfile.read(size)
                    self.rfile.readline(2)
            elif length > 0:
                body = self.rfile.read(length)
            conn.request(method, path, body=body or None, headers=hdrs)
            r = conn.getresponse()
            body = r.read()
            self.wfile.write(("HTTP/1.1 %d %s\r\n" % (r.status, r.reason)).encode("latin-1"))
            for k, v in r.getheaders():
                if k.lower() in ("transfer-encoding", "connection", "content-length"):
                    continue
                self.wfile.write(("%s: %s\r\n" % (k, v)).encode("latin-1"))
            self.wfile.write(("Content-Length: %d\r\n\r\n" % len(body)).encode("latin-1"))
            self.wfile.write(body)
            self.wfile.flush()
        except Exception:
            try:
                self.wfile.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            except Exception:
                pass

    def _tunnel(self, host, port):
        try:
            up = socket.create_connection((host, port), timeout=20)
        except OSError:
            return
        self.wfile.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        self.wfile.flush()
        down = self.connection

        def pump(a, b):
            try:
                while True:
                    data = a.recv(65536)
                    if not data:
                        break
                    b.sendall(data)
            except OSError:
                pass
            finally:
                for s in (a, b):
                    try:
                        s.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass

        t = threading.Thread(target=pump, args=(up, down), daemon=True)
        t.start()
        pump(down, up)
        t.join(timeout=5)
        up.close()


class RecordingProxy(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.hosts = []
        self._lock = threading.Lock()
        self._thread = None

    def record(self, host, port):
        with self._lock:
            self.hosts.append((host or "", int(port or 0)))

    def start(self):
        self._thread = threading.Thread(target=self.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self):
        self.shutdown()
        self.server_close()

    @property
    def url(self):
        return "http://127.0.0.1:%d" % self.server_address[1]

    def seen(self):
        with self._lock:
            return sorted({h for h, _ in self.hosts if h})


if __name__ == "__main__":
    import json
    import sys
    p = RecordingProxy().start()
    print(json.dumps({"proxy": p.url}))
    try:
        sys.stdin.read()
    finally:
        p.stop()

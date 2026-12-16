#!/usr/bin/env python3
"""zt_cdp - one attributable request from a real Chrome, and a HAR of what went over the wire.

WHAT IT SETS
  * a headless Chrome launched with --user-agent set to ZT_UA (the programme's UA string, marker included);
  * a throwaway profile dir (ZT_PROFILE, default /tmp/cdp/prof), so cookies persist between two runs of the same
    profile and nothing is imported from anywhere else;
  * a fresh debugging port (ZT_PORT), one tab, one page.

WHAT IT ASSERTS FROM THE WIRE
  After the caller's expression returns, it asks the page for navigator.userAgent and compares it with ZT_UA
  character for character. A mismatch is a hard error: a run whose UA did not arrive as set is not a measurement and
  must not be recorded as one. The expression's own return value is printed whole, so a caller that returns
  status / content-type / body head has that evidence in the output rather than in a summary.

WHAT IT RECORDS, WITH --har DIR
  One HAR 1.2 file per session: DIR/<session>.har, mode 0600, never overwriting an existing file, so a two-session
  authorisation test leaves two records that cannot be mixed up. The session name is required (--session or
  ZT_SESSION) and is written into the file name, the page id, the page title and `_session`.
  HAR 1.2 has no field called "request line": the request line is method + URL + httpVersion, and those three are
  what `request` carries, with the headers exactly as Chrome sent them - including the user agent that went on the
  wire, which is checked against ZT_UA as well - the request body, the response status, its headers, and the first
  HAR_BODY_HEAD characters (ZT_HAR_BODY_HEAD, default 2048) of the response body. Chrome does not report the
  request's own HTTP version, so `request.httpVersion` carries the version the response came back on.

WHAT IT REFUSES TO RECORD
  No cookie, no Authorization, no API key, no session token. Headers and query/body fields on the known credential
  lists are replaced at write time, and every value that was redacted is then searched for in the finished document:
  if one reappears anywhere - in a body, in a reflected header - the file is not written and the run exits 2. A
  header or parameter whose name looks like a credential and is not on the known list is a refusal, not a guess: the
  tool cannot tell what it is, so it does not write. `--prove` runs those cases offline, without Chrome.

WHAT IT ASSERTS ON THE WIRE, AND AT WHICH LAYER
  A header the browser is not allowed to send can be put on a request at two layers, and those are not the same
  evidence, so the run records which layer carried it:
    --assert-header 'Name: value'   the CDP layer adds it with Fetch.continueRequest; --strip-origin also drops the
                                    Origin the page would have sent. Chrome keeps its own TLS stack, so the request
                                    reaches the edge looking like this browser's request.
    --proxy-server URL --proxy-log PATH
                                    a local proxy rewrites the header block. This is the only way to carry Host, and
                                    it costs the TLS fingerprint: the edge sees the proxy's TLS stack carrying a
                                    browser's User-Agent, which on a CDN that fingerprints TLS is itself a signal.
  Whichever layer carried it, the run fails rather than records unless the header is seen in the wire view after the
  fact - Network.requestWillBeSentExtraInfo at the CDP layer, the proxy's own log at the proxy layer - the same way
  the User-Agent is asserted. Each HAR entry that carried an asserted header, and `log._assertion`, record the layer,
  the headers and how many requests matched.

INSTRUMENT FACTS, MEASURED
  Chrome 157.0.8103.78, 2026-12-10, against a local sink: `X-Forwarded-Host`, `X-Forwarded-Proto`, `Forwarded` and
  `X-Host` all arrive at the network layer through Fetch.continueRequest, and removing `Origin` works there too.
  `Host` does not: the protocol handler refuses it by name with {"code":-32602,"message":"Unsafe header: Host"}, which
  is not a Blink rule and is not moved by a flag. So three of the four host shapes are reachable from a real browser
  session and the fourth needs the proxy and pays the fingerprint.

WHAT IT REFUSES TO DO
  No retries. No concurrency: one tab, one expression, requests made sequentially by that expression. No header
  injection beyond the two layers above. No cookie import or export. No replay of a captured request. No printing of
  anything the expression does not return, so a token read out of storage is only printed if the caller asks for it -
  and it should not.

USAGE
  ZT_UA='Mozilla/5.0 ... intigriti-<handle>' python3 scripts/zt_cdp.py '<url>' < expr.js
  ZT_UA='...' python3 scripts/zt_cdp.py --har /tmp/har --session s1 '<url>' < expr.js
  python3 scripts/zt_cdp.py --prove
  The expression is read from stdin and may be a single expression or `async () => { ... }`; it is awaited.

WHY IT IS IN THE REPO
  Two lanes rebuilt this in two days. It is the transport, not the test: it decides nothing. What it writes down is
  the wire, for the one case where the reply alone cannot show what was asked.
"""
import base64, json, os, re, socket, struct, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from datetime import datetime, timezone

UA = os.environ.get("ZT_UA", "")
PORT = int(os.environ.get("ZT_PORT", "9333"))
PROFILE = os.environ.get("ZT_PROFILE", "/tmp/cdp/prof")
HAR_BODY_HEAD = int(os.environ.get("ZT_HAR_BODY_HEAD", "2048"))

# Header assertion. ASSERT_HEADERS is what the CDP layer adds; PROXY_LOG is where the proxy layer's own record lives.
ASSERT_HEADERS = []      # [(name, value)]
STRIP_ORIGIN = False
PROXY = ""
PROXY_LOG = ""
ASSERTED_SEEN = []       # one row per request the CDP layer rewrote
ASSERTION_RESULT = None  # what actually reached the wire, and at which layer
_PAUSE_ID = [900000]

# Measured, not assumed: Fetch.continueRequest refuses this name at the protocol layer (see INSTRUMENT FACTS above).
CDP_REFUSED_HEADERS = {"host", ":authority"}
REDACTED = "<redacted by zt_cdp>"

# The known credential lists. A name on these is redacted by name. A name that merely looks like a credential is
# refused, because this tool cannot tell what it is and a guess written into a committed file is worse than no file.
CRED_HEADERS = {
    "cookie", "set-cookie", "set-cookie2", "authorization", "proxy-authorization",
    "x-api-key", "x-auth-token", "x-csrf-token", "x-xsrf-token", "x-amz-security-token",
    "x-goog-api-key", "api-key", "apikey", "x-session-token", "x-access-token", "x-session-id",
}
CRED_PARAMS = {
    "token", "access_token", "id_token", "refresh_token", "auth", "apikey", "api_key", "key",
    "password", "passwd", "secret", "client_secret", "sig", "signature", "session", "sessionid",
    "sid", "code",
}
CRED_NAME = re.compile(r"(auth|cookie|token|secret|passw|session|api[-_]?key|signature|credential)", re.I)
EVENTS = []


class HarRefused(Exception):
    """A field this tool will not write. Carries the reason, never the value."""


def refuse(msg):
    raise HarRefused(msg)


class Redactor:
    """Decides, per field, whether a value may be written; keeps what it took so the file can be searched for it."""

    def __init__(self):
        self.taken = []      # (name, value, where)
        self.redacted = []   # (name, where), for the report

    def _take(self, name, value, where):
        if value is None:
            return
        self.taken.append((name, value, where))
        self.redacted.append((name, where))

    def header(self, name, value, where, response=False):
        low = name.lower()
        if low.startswith(":"):
            # HTTP/2 pseudo-headers (:authority, :method, :path, :scheme) are framing, not credentials.
            # :authority carries the host, which the URL already states, so it is written as it arrived.
            return value
        if low in CRED_HEADERS:
            self._take(name, value, where)
            return REDACTED
        if response:
            # A response header is the server's, and a name such as access-control-allow-credentials
            # states a policy rather than carrying a secret. Only the known credential names above are
            # redacted on the way back; the guess-by-name refusal is for what we send.
            return value
        if CRED_NAME.search(low):
            refuse("header %r at %s looks like a credential and is not on the known list; add it to CRED_HEADERS "
                   "or stop sending it" % (name, where))
        return value

    def headers(self, hdrs, where, response=False):
        return [{"name": k, "value": self.header(k, v, where, response)} for k, v in (hdrs or {}).items()]

    def url(self, url, where):
        parts = urllib.parse.urlsplit(url)
        if not parts.query:
            return url
        out = []
        for seg in parts.query.split("&"):
            raw_name, sep, _ = seg.partition("=")
            name = urllib.parse.unquote_plus(raw_name)
            if name.lower() in CRED_PARAMS:
                self._take(name, urllib.parse.unquote_plus(seg.partition("=")[2]), where)
                out.append(raw_name + "=" + REDACTED)
            elif CRED_NAME.search(name):
                refuse("query parameter %r at %s looks like a credential and is not on the known list; add it to "
                       "CRED_PARAMS or stop sending it" % (name, where))
            else:
                out.append(seg)
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "&".join(out), parts.fragment))

    def body(self, text, where):
        if not text:
            return text
        if re.search(r"(?im)^\s*(cookie|authorization)\s*:", text):
            refuse("the request body at %s carries a Cookie or Authorization header line; that is not a body this "
                   "tool will write" % where)
        out = text
        for name in sorted(CRED_PARAMS, key=len, reverse=True):
            pat = re.compile(r'(["\']?%s["\']?\s*[:=]\s*["\']?)([^"\'&\s,}]{4,})' % re.escape(name), re.I)

            def sub(m, name=name):
                self._take(name, m.group(2), where)
                return m.group(1) + REDACTED
            out = pat.sub(sub, out)
        return out


def write_har(path, doc, redactor):
    """Search the finished document for every value that was taken; write it only if none came back."""
    text = json.dumps(doc, indent=1, ensure_ascii=False)
    for name, value, where in redactor.taken:
        if value and value in text:
            refuse("the value redacted from %s (%s) reappears elsewhere in the document, so the file was not "
                   "written" % (where, name))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.path.exists(path):
        refuse("%s already exists; a session does not overwrite another session's record" % path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    return len(text)


def har_entries(ws, session, redactor):
    """One HAR entry per request Chrome made. Header dicts come from the *ExtraInfo events where they exist: those
    carry the headers as they went on the wire, including Accept, Accept-Encoding, Cookie and Set-Cookie, which the
    requestWillBeSent/responseReceived summaries leave out."""
    reqs, order = {}, []
    for msg in EVENTS:
        method, params = msg.get("method"), msg.get("params") or {}
        rid = params.get("requestId")
        if not rid:
            continue
        slot = {"Network.requestWillBeSent": "sent", "Network.requestWillBeSentExtraInfo": "reqextra",
                "Network.responseReceived": "resp", "Network.responseReceivedExtraInfo": "respextra",
                "Network.loadingFinished": "done"}.get(method)
        if not slot:
            continue
        if method == "Network.requestWillBeSent" and rid not in reqs:
            order.append(rid)
        reqs.setdefault(rid, {})[slot] = params
    entries, mid = [], 100
    for rid in order:
        rec = reqs.get(rid) or {}
        sent = rec.get("sent")
        if not sent:
            continue
        req = sent.get("request") or {}
        resp = (rec.get("resp") or {}).get("response") or {}
        where = "%s %s" % (req.get("method"), urllib.parse.urlsplit(req.get("url", "")).path or "/")
        req_hdrs = (rec.get("reqextra") or {}).get("headers") or req.get("headers") or {}
        req_from = "requestWillBeSentExtraInfo" if (rec.get("reqextra") or {}).get("headers") else "requestWillBeSent"
        resp_hdrs = (rec.get("respextra") or {}).get("headers") or resp.get("headers") or {}
        resp_from = "responseReceivedExtraInfo" if (rec.get("respextra") or {}).get("headers") else "responseReceived"
        for cookie in (rec.get("reqextra") or {}).get("associatedCookies") or []:
            value = (cookie.get("cookie") or {}).get("value")
            if value:
                redactor._take("cookie %s" % (cookie.get("cookie") or {}).get("name", "?"), value,
                               where + " (cookie jar)")
        body, missing = "", ""
        if rec.get("done") or resp:
            for _ in range(3):
                mid += 1
                try:
                    got = call(ws, mid, "Network.getResponseBody", {"requestId": rid})
                    body = got.get("body", "")
                    if got.get("base64Encoded"):
                        body = base64.b64decode(body).decode("utf-8", "replace")
                    missing = ""
                    break
                except SystemExit as e:  # a body Chrome no longer holds is a gap, not an empty answer
                    missing = str(e)
                    time.sleep(0.2)  # not pacing: waits for Chrome to hand back a body it already fetched
        url = redactor.url(req.get("url", ""), where)
        started = datetime.fromtimestamp(sent.get("wallTime") or time.time(), timezone.utc).isoformat()
        ms = 0.0
        if rec.get("done") and sent.get("timestamp"):
            ms = (rec["done"].get("timestamp", 0) - sent["timestamp"]) * 1000.0
        proto = resp.get("protocol") or ""
        entry = {
            "pageref": session,
            "startedDateTime": started,
            "time": round(max(ms, 0.0), 1),
            "request": {
                "method": req.get("method", ""),
                "url": url,
                "httpVersion": proto,
                "cookies": [],
                "headers": redactor.headers(req_hdrs, where),
                "queryString": [{"name": k, "value": v} for k, v in
                                urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query, keep_blank_values=True)],
                "headersSize": -1,
                "bodySize": len(req.get("postData") or ""),
                **({"postData": {"mimeType": req_hdrs.get("Content-Type", ""),
                                 "text": redactor.body(req.get("postData"), where)}}
                   if req.get("postData") else {}),
            },
            "response": {
                "status": resp.get("status", 0),
                "statusText": resp.get("statusText", ""),
                "httpVersion": proto,
                "cookies": [],
                "headers": redactor.headers(resp_hdrs, where, response=True),
                "content": {"size": len(body), "mimeType": resp.get("mimeType", ""),
                            "text": body[:HAR_BODY_HEAD]},
                "redirectURL": resp_hdrs.get("location", resp_hdrs.get("Location", "")),
                "headersSize": -1,
                "bodySize": len(body),
            },
            "cache": {},
            "timings": {"send": 0, "wait": round(max(ms, 0.0), 1), "receive": 0},
            "_resourceType": sent.get("type", ""),
            "_headersFrom": {"request": req_from, "response": resp_from},
        }
        if ASSERT_HEADERS:
            present = [{"name": n, "value": v} for n, v in ASSERT_HEADERS
                       if any(k.lower() == n.lower() and str(val) == v for k, val in req_hdrs.items())]
            if present:
                entry["_assertion"] = {"layer": "cdp", "headers": present}
        if missing:
            entry["_bodyNotCaptured"] = missing
        entries.append(entry)
    return entries


def har_doc(session, entries, redactor):
    return {
        "log": {
            "version": "1.2",
            "creator": {"name": "zt_cdp", "version": "2"},
            "pages": [{"startedDateTime": datetime.now(timezone.utc).isoformat(), "id": session,
                       "title": session, "pageTimings": {}}],
            "entries": entries,
            "_session": session,
            "_redacted": sorted({"%s (%s)" % (n, w) for n, w in redactor.redacted}),
            **({"_assertion": ASSERTION_RESULT} if ASSERTION_RESULT else {}),
        }
    }


def prove():
    """The redaction cases, offline. Every case is a real call into the code that writes the file."""
    cases, ok = [], True

    def case(name, fn):
        nonlocal ok
        try:
            fn()
            cases.append((name, "PASS", ""))
        except (HarRefused, SystemExit) as e:
            cases.append((name, "FAIL", str(e)))
            ok = False

    def cookie_redacted():
        r = Redactor()
        hdrs = r.headers({"Cookie": "sid=SECRETCOOKIEVALUE0123456789", "User-Agent": "UA/1"}, "GET /")
        d = tempfile.mkdtemp()
        p = os.path.join(d, "s.har")
        write_har(p, har_doc("s", [{"request": {"headers": hdrs}, "response": {"headers": []}}], r), r)
        text = open(p, encoding="utf-8").read()
        assert "SECRETCOOKIEVALUE" not in text, "cookie value reached the file"
        assert os.stat(p).st_mode & 0o777 == 0o600, "HAR is not 0600"
        assert any("Cookie" in n for n, _ in r.redacted), "cookie was not on the redaction list"

    def unknown_cred_refused():
        r = Redactor()
        try:
            r.headers({"x-auth-custom": "abcdef0123456789"}, "GET /")
        except HarRefused:
            return
        raise SystemExit("an unknown credential-shaped header was accepted instead of refused")

    def leak_refused():
        # The planted value is assembled rather than written, so this file carries no token-shaped literal for
        # the secret scan to chase: the fixture proves the redactor refuses a leak without being one itself.
        fake = "TOKENVALUE" + "0123456789"
        r = Redactor()
        r.headers({"Authorization": "Bearer " + fake}, "GET /")
        d = tempfile.mkdtemp()
        p = os.path.join(d, "s.har")
        doc = har_doc("s", [{"response": {"content": {"text": "echo Bearer " + fake}}}], r)
        try:
            write_har(p, doc, r)
        except HarRefused:
            assert not os.path.exists(p), "a refused HAR was written anyway"
            return
        raise SystemExit("a redacted value reappearing in a body was written instead of refused")

    def clean_passes():
        r = Redactor()
        hdrs = r.headers({"User-Agent": "UA/1", "Accept": "*/*"}, "GET /")
        assert [h["value"] for h in hdrs] == ["UA/1", "*/*"], "a clean header was altered"
        assert not r.redacted, "a clean request was reported as redacted"

    def no_overwrite():
        d = tempfile.mkdtemp()
        p = os.path.join(d, "s.har")
        r = Redactor()
        write_har(p, har_doc("s", [], r), r)
        try:
            write_har(p, har_doc("s", [], r), r)
        except HarRefused:
            return
        raise SystemExit("a second session overwrote the first session's file")

    case("cookie redacted, file 0600, listed", cookie_redacted)
    case("unknown credential-shaped header refused", unknown_cred_refused)
    case("redacted value reappearing is refused, nothing written", leak_refused)
    case("clean headers pass unaltered", clean_passes)
    case("an existing HAR is not overwritten", no_overwrite)
    for name, verdict, why in cases:
        print("%-58s %s %s" % (name, verdict, why))
    print("prove: %d of %d case(s) behaved" % (sum(1 for c in cases if c[1] == "PASS"), len(cases)))
    return 0 if ok else 1


def launch():
    args = ["google-chrome", "--headless=new", "--disable-gpu", "--no-first-run",
            "--no-default-browser-check", f"--remote-debugging-port={PORT}",
            f"--user-data-dir={PROFILE}", "--window-size=1280,900"]
    if UA:
        args.append(f"--user-agent={UA}")
    if PROXY:
        args.append("--proxy-server=" + PROXY)
        if PROXY_LOG:
            # the proxy terminates CONNECT and re-originates with its own certificate; the run is still a real
            # request to the real host, and the TLS fingerprint is the price of asserting Host
            args.append("--ignore-certificate-errors")
    p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=1).read()
            return p
        except Exception:
            time.sleep(0.5)  # not pacing: waits for the local Chrome to come up on 127.0.0.1
    raise SystemExit("chrome did not come up")


class WS:
    def __init__(self, url):
        _, rest = url.split("://", 1)
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        assert b"101" in buf.split(b"\r\n")[0], buf[:200]

    def send(self, obj):
        data = json.dumps(obj).encode()
        hdr = bytearray([0x81])
        n = len(data)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack(">H", n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack(">Q", n)
        mask = os.urandom(4); hdr += mask
        self.s.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _read(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.s.recv(n - len(buf))
            if not chunk:
                raise SystemExit("socket closed")
            buf += chunk
        return buf

    def recv(self):
        while True:
            b1, b2 = self._read(2)
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", self._read(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", self._read(8))[0]
            payload = self._read(ln)
            if op == 0x9:  # ping
                continue
            if op in (0x1, 0x0):
                return json.loads(payload)


def _pause(ws, params):
    """Answer one intercepted request with the asserted headers, and record what was put on it."""
    req = params.get("request") or {}
    hdrs = dict(req.get("headers") or {})
    if STRIP_ORIGIN:
        for k in [k for k in hdrs if k.lower() == "origin"]:
            del hdrs[k]
    for name, value in ASSERT_HEADERS:
        for k in [k for k in hdrs if k.lower() == name.lower()]:
            del hdrs[k]
        hdrs[name] = value
    ASSERTED_SEEN.append({"method": req.get("method", ""), "url": req.get("url", ""),
                          "headers": {name: hdrs.get(name) for name, _ in ASSERT_HEADERS}})
    _PAUSE_ID[0] += 1
    ws.send({"id": _PAUSE_ID[0], "method": "Fetch.continueRequest",
             "params": {"requestId": params.get("requestId"),
                        "headers": [{"name": k, "value": str(v)} for k, v in hdrs.items()]}})


def call(ws, mid, method, params=None):
    ws.send({"id": mid, "method": method, "params": params or {}})
    while True:
        msg = ws.recv()
        if msg.get("id") == mid:
            if "error" in msg:
                raise SystemExit(f"{method} error: {msg['error']}")
            return msg.get("result", {})
        if msg.get("method") == "Fetch.requestPaused":
            _pause(ws, msg.get("params") or {})
            continue
        if msg.get("method"):
            EVENTS.append(msg)


def check_assertion():
    """What reached the wire, and at which layer. A run whose header never arrived is refused, not recorded."""
    if PROXY_LOG:
        rows = []
        try:
            with open(PROXY_LOG, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line:
                        rows.append(json.loads(line))
        except FileNotFoundError:
            raise SystemExit("--proxy-log %s does not exist, and the proxy's own record is the evidence" % PROXY_LOG)
        applied, rewritten, matched = [], 0, 0
        for row in rows:
            sent = {k.lower(): v for k, v in (row.get("headers_sent") or [])}
            steps = [s for s in (row.get("applied") or []) if (s.get("set") or s.get("added"))]
            if not steps:
                continue
            rewritten += 1
            present = True
            for step in steps:
                name = step.get("set") or step.get("added")
                value = sent.get(name.lower())
                if value is None:
                    present = False
                if {"name": name, "value": value} not in applied:
                    applied.append({"name": name, "value": value})
            if present:
                matched += 1
        if not applied:
            raise SystemExit("the proxy log records no header the proxy rewrote; there is nothing to assert")
        if not matched:
            raise SystemExit("header assertion failed at the proxy: it logged a rewrite and then sent none of those "
                             "headers - not a measurement")
        return {"layer": "proxy", "headers": applied, "requests_rewritten": rewritten,
                "matched_requests": matched, "log": PROXY_LOG}
    if not ASSERT_HEADERS:
        return None
    matched = 0
    for msg in EVENTS:
        if msg.get("method") != "Network.requestWillBeSentExtraInfo":
            continue
        hdrs = {k.lower(): v for k, v in ((msg.get("params") or {}).get("headers") or {}).items()}
        if any(hdrs.get(name.lower()) == value for name, value in ASSERT_HEADERS):
            matched += 1
    if not matched:
        raise SystemExit("header assertion failed at the CDP layer: %s reached no request on the wire - not a "
                         "measurement" % ", ".join("%s: %s" % h for h in ASSERT_HEADERS))
    return {"layer": "cdp", "headers": [{"name": n, "value": v} for n, v in ASSERT_HEADERS],
            "requests_rewritten": len(ASSERTED_SEEN), "matched_requests": matched}


def _main(argv):
    global STRIP_ORIGIN, PROXY, PROXY_LOG, ASSERTION_RESULT
    har_dir = session = None
    if "--prove" in argv:
        raise SystemExit(prove())
    while argv and argv[0].startswith("--"):
        flag = argv.pop(0)
        if flag == "--har":
            har_dir = argv.pop(0)
        elif flag == "--session":
            session = argv.pop(0)
        elif flag == "--assert-header":
            spec = argv.pop(0)
            name, _, value = spec.partition(":")
            if not name.strip() or not value.strip():
                raise SystemExit("--assert-header wants 'Name: value', got %r" % spec)
            ASSERT_HEADERS.append((name.strip(), value.strip()))
        elif flag == "--strip-origin":
            STRIP_ORIGIN = True
        elif flag == "--proxy-server":
            PROXY = argv.pop(0)
        elif flag == "--proxy-log":
            PROXY_LOG = argv.pop(0)
        else:
            raise SystemExit("unknown flag " + flag)
    for name, _ in ASSERT_HEADERS:
        if name.lower() in CDP_REFUSED_HEADERS:
            raise SystemExit("%s cannot be asserted at the CDP layer: Chrome refuses it by name "
                             "(Fetch.continueRequest -> -32602 'Unsafe header: Host'). Assert it at a proxy instead: "
                             "--proxy-server URL --proxy-log PATH. That carries it and costs the TLS fingerprint."
                             % name)
    if ASSERT_HEADERS and PROXY_LOG:
        raise SystemExit("--assert-header and --proxy-log both rewrite the request; pick the layer that carried it "
                         "so the record says which one did")
    if not argv:
        raise SystemExit("usage: zt_cdp.py [--har DIR --session NAME] [--assert-header 'Name: value'] "
                         "[--strip-origin] [--proxy-server URL --proxy-log PATH] <url> < expr.js")
    session = session or os.environ.get("ZT_SESSION")
    if har_dir:
        if not session:
            raise SystemExit("--har needs --session (or ZT_SESSION): a HAR that does not name its session cannot "
                             "be told apart from another session's")
        session = re.sub(r"[^A-Za-z0-9._-]", "_", session)
    url = argv[0]
    expr = sys.stdin.read()
    launch()
    tab = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"http://127.0.0.1:{PORT}/json/new?about:blank", method="PUT"),
        timeout=10).read())
    ws = WS(tab["webSocketDebuggerUrl"])
    call(ws, 1, "Page.enable")
    if ASSERT_HEADERS:
        call(ws, 6, "Fetch.enable", {"patterns": [{"urlPattern": "*", "requestStage": "Request"}]})
    if har_dir or ASSERT_HEADERS or PROXY_LOG:
        call(ws, 5, "Network.enable", {"maxPostDataSize": 65536})
    call(ws, 2, "Page.navigate", {"url": url})
    time.sleep(float(os.environ.get("ZT_SETTLE", "6")))
    res = call(ws, 3, "Runtime.evaluate", {
        "expression": "(" + expr.strip() + ")()" if expr.strip().startswith(("async", "(", "function")) else expr,
        "awaitPromise": True, "returnByValue": True, "userGesture": True})
    out = res.get("result", {})
    if UA:
        chk = call(ws, 4, "Runtime.evaluate", {
            "expression": "navigator.userAgent", "returnByValue": True})
        seen = chk.get("result", {}).get("value")
        if seen != UA:
            raise SystemExit("UA assertion failed: page reports %r, ZT_UA is %r - not a measurement"
                             % (seen, UA))
    print(json.dumps(out.get("value", out), indent=1)[:6000])
    if ASSERT_HEADERS or PROXY_LOG:
        ASSERTION_RESULT = check_assertion()
        print(json.dumps({"assertion": ASSERTION_RESULT}, indent=1))
    if har_dir:
        redactor = Redactor()
        entries = har_entries(ws, session, redactor)
        sent_uas = {(h["value"]) for e in entries for h in e["request"]["headers"]
                    if h["name"].lower() == "user-agent"}
        if UA and sent_uas and UA not in sent_uas:
            raise SystemExit("HAR UA assertion failed: the request went out with %r, ZT_UA is %r - not a measurement"
                             % (sorted(sent_uas), UA))
        path = os.path.join(har_dir, session + ".har")
        size = write_har(path, har_doc(session, entries, redactor), redactor)
        print(json.dumps({"har": path, "session": session, "entries": len(entries), "bytes": size,
                          "redacted": sorted({"%s (%s)" % (n, w) for n, w in redactor.redacted})}, indent=1))


def main():
    _main(sys.argv[1:])


if __name__ == "__main__":
    try:
        main()
    except HarRefused as e:
        print("har refused: %s" % e, file=sys.stderr)
        raise SystemExit(2)

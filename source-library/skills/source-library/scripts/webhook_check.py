#!/usr/bin/env python3
"""Signed-webhook receiver logic and its five-case test (standard library only).

Before a workflow acts on an inbound webhook it should:
  1. verify an HMAC-SHA256 signature over "timestamp.raw_body" (the raw bytes,
     never re-serialised JSON), compared in constant time
  2. reject a timestamp outside the tolerance window (default 300 s) to stop
     replays; never set the tolerance to 0
  3. store the event once, keyed by its event id (insert or ignore), and reply
     2xx fast; process later from that inbox, and never trust arrival order:
     re-read current state from the source when order matters
Pattern from Ducktate's data architecture lesson and the GTM Engineering Handbook ch. 14
idempotency rule, in our own words. Header formats differ by vendor (Stripe:
t=...,v1=...; Segment: HMAC-SHA1 hex): adapt parse() and the digest, keep the
order of checks.

Commands:
  selftest                       run the five cases: valid, duplicate, bad
                                 signature, stale timestamp, unsigned; expects
                                 200, 200 (stored once), 400, 400, 400
  sign --secret S --body FILE    print a test signature header for FILE
The secret comes from the platform's credential store in production, never
from the workflow file or the company brain. Turning a live receiver on is an
approval gate.
"""
import argparse, hashlib, hmac, json, sys, time

TOLERANCE = 300


def make_header(secret: bytes, body: bytes, ts: int) -> str:
    sig = hmac.new(secret, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def parse(header: str):
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    return parts.get("t"), parts.get("v1")


class Receiver:
    def __init__(self, secret: bytes, tolerance=TOLERANCE):
        if tolerance <= 0:
            raise ValueError("tolerance must be positive: 0 disables replay protection")
        self.secret, self.tolerance = secret, tolerance
        self.inbox = {}          # event id -> payload, stands in for a table with a primary key

    def handle(self, body: bytes, header, now=None):
        now = int(now if now is not None else time.time())
        if not header:
            return 400, "unsigned"
        ts, sig = parse(header)
        if not ts or not sig or not ts.isdigit():
            return 400, "malformed signature header"
        if abs(now - int(ts)) > self.tolerance:
            return 400, "stale timestamp"
        want = hmac.new(self.secret, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(want, sig):
            return 400, "bad signature"
        try:
            event = json.loads(body)
        except ValueError:
            return 400, "not json"
        eid = event.get("id")
        if not eid:
            return 400, "no event id"
        if eid in self.inbox:
            return 200, "duplicate, stored once"
        self.inbox[eid] = event
        return 200, "stored"


def selftest():
    secret, now = b"whsec_test_only", 1_800_000_000
    body = json.dumps({"id": "evt_1", "type": "customer.updated"}).encode()
    good = make_header(secret, body, now)
    r = Receiver(secret)
    cases = [
        ("valid", body, good, now, 200),
        ("duplicate", body, good, now, 200),
        ("bad signature", body, make_header(b"wrong", body, now), now, 400),
        ("stale timestamp", body, make_header(secret, body, now - 3600), now, 400),
        ("unsigned", body, None, now, 400),
    ]
    ok = True
    for name, b, h, t, want in cases:
        code, why = r.handle(b, h, t)
        flag = "ok" if code == want else "WRONG"
        ok &= code == want
        print(f"{name:16} -> {code} {why} [{flag}]")
    stored_once = len(r.inbox) == 1
    print(f"events stored: {len(r.inbox)} (expected 1) [{'ok' if stored_once else 'WRONG'}]")
    if not (ok and stored_once):
        sys.exit(1)
    print("all five cases behave as expected")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    s = sub.add_parser("sign")
    s.add_argument("--secret", required=True); s.add_argument("--body", required=True)
    s.add_argument("--ts", type=int, default=None)
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest()
    else:
        with open(a.body, "rb") as f:
            print(make_header(a.secret.encode(), f.read(), a.ts or int(time.time())))


if __name__ == "__main__":
    main()

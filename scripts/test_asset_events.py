#!/usr/bin/env python3
"""test_asset_events.py - the cases that prove the door, the key and the audit trail.

Each case is a way this goes wrong in the estate, not a shape the code happens to have.
Run: python3 scripts/test_asset_events.py
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_events as A


def repo_with(target, scope=None, names=()):
    root = tempfile.mkdtemp()
    d = os.path.join(root, "programmes", target)
    os.makedirs(d)
    if scope is not None:
        with open(os.path.join(d, "scope.json"), "w") as fh:
            json.dump(scope, fh)
    p = os.path.join(d, "subdomains.txt")
    with open(p, "w") as fh:
        fh.write("# names\n")
        for n in names:
            fh.write(n + "\n")
    return root, p


def scope(in_hosts, out_hosts=(), coverage="hosts"):
    return {"schema": 1, "host_coverage": coverage, "in_scope_hosts": list(in_hosts),
            "out_of_scope_hosts": list(out_hosts), "platform": "Bugcrowd", "programme": "P"}


def yes(host, timeout=8):
    return (True, ["203.0.113.9"], "")


class TheDoor(unittest.TestCase):
    def test_exact_row_admits_and_sets_the_stage(self):
        r, p = repo_with("t", scope(["console.example.com"]), ["console.example.com"])
        got = A.admit_run(r, "t", "example.com", ["console.example.com"], "fetch_run", "run-1",
                          resolver=yes, path_hint=p)
        self.assertEqual(got["admitted"], 1)
        node = A.read_jsonl(os.path.join(r, "graph", "t", "nodes.jsonl"))[0]
        self.assertEqual(node["stage"], "S2")
        self.assertEqual(node["state"], "unseen")
        self.assertEqual(node["scope"]["rule"], "asset_identifier exact")
        shutil.rmtree(r)

    def test_wildcard_reaches_a_name_and_not_the_apex(self):
        r, p = repo_with("t", scope(["*.example.com"]), ["a.example.com", "example.com"])
        got = A.admit_run(r, "t", "example.com", ["a.example.com", "example.com"], "fetch_run",
                          "run-1", resolver=yes, path_hint=p)
        self.assertEqual(got["admitted"], 1)
        self.assertEqual(got["refused_out_of_scope"], 1)
        node = A.read_jsonl(os.path.join(r, "graph", "t", "nodes.jsonl"))[0]
        self.assertEqual(node["value"], "a.example.com")
        self.assertEqual(node["scope"]["rule"], "wildcard root")
        shutil.rmtree(r)

    def test_an_exclusion_beats_an_in_scope_row(self):
        r, p = repo_with("t", scope(["aivencloud.com"], ["aivencloud.com"]), ["aivencloud.com"])
        got = A.admit_run(r, "t", "aivencloud.com", ["aivencloud.com"], "fetch_run", "run-1",
                          resolver=yes, path_hint=p)
        self.assertEqual(got["admitted"], 0)
        self.assertEqual(got["refused_out_of_scope"], 1)
        shutil.rmtree(r)

    def test_no_scope_object_admits_nothing_and_says_why(self):
        r, p = repo_with("t", None, ["console.example.com"])
        got = A.admit_run(r, "t", "example.com", ["console.example.com"], "fetch_run", "run-1",
                          resolver=yes, path_hint=p)
        self.assertEqual(got["admitted"], 0)
        self.assertEqual(got["refused_unknown_scope"], 1)
        rows = A.read_jsonl(os.path.join(r, "graph", "t", "admitted.jsonl"))
        self.assertIn("scope_unknown", rows[0]["reason"])
        self.assertEqual(A.read_jsonl(os.path.join(r, "graph", "t", "nodes.jsonl")), [])
        shutil.rmtree(r)

    def test_unresolved_is_never_admitted(self):
        r, p = repo_with("t", scope(["*.example.com"]), ["a.example.com"])
        got = A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-1",
                          resolver=lambda h, timeout=8: (False, [], ""), path_hint=p)
        self.assertEqual(got["admitted"], 0)
        self.assertEqual(got["suppressed_no_resolution"], 1)
        shutil.rmtree(r)

    def test_out_of_scope_is_never_resolved(self):
        r, p = repo_with("t", scope(["*.example.com"]), ["other.test"])
        called = []
        A.admit_run(r, "t", "example.com", ["other.test"], "fetch_run", "run-1",
                    resolver=lambda h, timeout=8: called.append(h) or (True, ["1.2.3.4"], ""),
                    path_hint=p)
        self.assertEqual(called, [])
        shutil.rmtree(r)


class TheKey(unittest.TestCase):
    def test_the_same_host_on_two_programmes_is_two_assets(self):
        a = A.dedupe_key("internal", "host_new", {"slug": "p1", "root": "example.com"}, "shared.example.com")
        b = A.dedupe_key("internal", "host_new", {"slug": "p2", "root": "example.com"}, "shared.example.com")
        self.assertNotEqual(a, b)
        r, p = repo_with("p1", scope(["shared.example.com"]), ["shared.example.com"])
        os.makedirs(os.path.join(r, "programmes", "p2"))
        json.dump(scope(["shared.example.com"]), open(os.path.join(r, "programmes", "p2", "scope.json"), "w"))
        A.admit_run(r, "p1", "example.com", ["shared.example.com"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        A.admit_run(r, "p2", "example.com", ["shared.example.com"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        self.assertEqual(len(A.read_jsonl(os.path.join(r, "graph", "p1", "nodes.jsonl"))), 1)
        self.assertEqual(len(A.read_jsonl(os.path.join(r, "graph", "p2", "nodes.jsonl"))), 1)
        shutil.rmtree(r)

    def test_a_kind_change_is_a_different_asset(self):
        host = A.dedupe_key("internal", "host_new", {"slug": "p"}, "a.example.com")
        port = A.dedupe_key("internal", "service_new", {"slug": "p"}, "a.example.com")
        self.assertNotEqual(host, port)

    def test_event_id_is_derived_so_the_same_finding_twice_is_the_same_id(self):
        s = {"slug": "p", "root": "example.com"}
        e1 = A.build_event("internal", "host_new", s, "a.example.com", "t1", "t1", {}, {}, {}, "observed")
        e2 = A.build_event("internal", "host_new", s, "A.EXAMPLE.COM.", "t2", "t2", {}, {}, {}, "observed")
        self.assertEqual(e1["event_id"], e2["event_id"])

    def test_a_scope_row_change_does_not_manufacture_a_second_asset(self):
        r, p = repo_with("t", scope(["*.example.com"]), ["a.example.com"])
        A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        json.dump(scope(["a.example.com"]), open(os.path.join(r, "programmes", "t", "scope.json"), "w"))
        got = A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-2", resolver=yes, path_hint=p)
        self.assertEqual(got["admitted"], 0)
        self.assertEqual(got["suppressed_duplicate"], 1)
        self.assertEqual(len(A.read_jsonl(os.path.join(r, "graph", "t", "nodes.jsonl"))), 1)
        shutil.rmtree(r)


class TheAuditTrail(unittest.TestCase):
    def test_a_re_run_leaves_a_row_even_when_it_admits_nothing(self):
        r, p = repo_with("t", scope(["*.example.com"]), ["other.test"])
        A.admit_run(r, "t", "example.com", ["other.test"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        rows = A.read_jsonl(os.path.join(r, "graph", "t", "admitted.jsonl"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["verdict"], "suppressed")
        self.assertEqual(rows[0]["event"]["suppressed"], "out_of_scope")
        shutil.rmtree(r)

    def test_second_sighting_updates_last_seen_and_keeps_one_node(self):
        r, p = repo_with("t", scope(["a.example.com"]), ["a.example.com"])
        A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        got = A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-2", resolver=yes, path_hint=p)
        self.assertEqual(got["suppressed_duplicate"], 1)
        nodes = A.read_jsonl(os.path.join(r, "graph", "t", "nodes.jsonl"))
        self.assertEqual(len(nodes), 1)
        self.assertEqual(nodes[0]["events"].__len__(), 1)
        shutil.rmtree(r)

    def test_the_event_carries_the_plan_shape(self):
        r, p = repo_with("t", scope(["a.example.com"]), ["a.example.com"])
        A.admit_run(r, "t", "example.com", ["a.example.com"], "fetch_run", "run-1", resolver=yes, path_hint=p)
        ev = A.read_jsonl(os.path.join(r, "graph", "t", "admitted.jsonl"))[0]["event"]
        for k in ("event_id", "direction", "kind", "subject", "asset", "first_seen", "observed_at",
                  "source", "proof", "scope", "confidence", "stage_entered", "suppressed"):
            self.assertIn(k, ev)
        self.assertTrue(ev["event_id"].startswith("evt-"))
        self.assertEqual(ev["stage_entered"], "S2")
        self.assertEqual(ev["asset"], {"type": "host", "value": "a.example.com"})
        shutil.rmtree(r)


if __name__ == "__main__":
    unittest.main(verbosity=2)

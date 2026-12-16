#!/usr/bin/env python3
"""Tests for the technique gate. Stdlib only, no network.

    python3 -m unittest discover -s scripts/tests -p "test_*.py"
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import technique_gate as gate  # noqa: E402

CLOUDINARY = {
    "slug": "cloudinary",
    "in_scope_hosts": ["api.cloudinary.com"],
    "techniques": {
        "schema": 1,
        "source": {"url": "https://bugcrowd.com/engagements/cloudinary", "read_on": "2026-12-12"},
        "stage_rules": {
            "mutation": {"allowed": False, "rule": "T-PROH-02",
                         "reason": "the mutation stage sends a fuzz, and the page prohibits automated scanners"},
        },
        "allowed": [
            {"id": "T-ALLOW-01", "technique": "single_request"},
            {"id": "T-ALLOW-02", "technique": "control_test_pair", "max_requests_per_cell": 4},
        ],
        "prohibited": [
            {"id": "T-PROH-01", "technique": "automated_scanner",
             "quote": "Use of automated scanners", "applies_to": ["mutation", "sweep"]},
            {"id": "T-PROH-02", "technique": "payload_fuzz", "quote": "Use of automated scanners"},
            {"id": "T-PROH-03", "technique": "webshell_upload",
             "quote": "Uploading files that allow arbitrary commands (i.e webshells)"},
        ],
        "rate": {"id": "RATE-NONE-PUBLISHED", "max_requests_per_second": None},
        "state_change": {"allowed": False, "id": "STATE-REFUSED",
                         "quote": "Do not access or modify data that does not belong to you"},
    },
}


class TestCloudinary(unittest.TestCase):
    def test_mutation_stage_refused_by_the_page(self):
        d = gate.stage_allowed(CLOUDINARY, "mutation")
        self.assertFalse(d["allow"])
        self.assertEqual(d["rule_id"], "T-PROH-02")

    def test_payload_fuzz_refused(self):
        d = gate.decide(CLOUDINARY, "hunt", "payload_fuzz")
        self.assertFalse(d["allow"])
        self.assertEqual(d["rule_id"], "T-PROH-02")

    def test_scanner_refused_in_sweep(self):
        self.assertFalse(gate.decide(CLOUDINARY, "sweep", "automated_scanner")["allow"])

    def test_single_request_allowed(self):
        d = gate.decide(CLOUDINARY, "sweep", "single_request")
        self.assertTrue(d["allow"])
        self.assertEqual(d["rule_id"], "T-ALLOW-01")

    def test_control_test_pair_capped(self):
        self.assertTrue(gate.decide(CLOUDINARY, "probe", "control_test_pair", 2)["allow"])
        self.assertFalse(gate.decide(CLOUDINARY, "probe", "control_test_pair", 5)["allow"])

    def test_webshell_refused(self):
        self.assertFalse(gate.decide(CLOUDINARY, "hunt", "webshell_upload")["allow"])

    def test_state_change_refused(self):
        self.assertFalse(gate.state_change_allowed(CLOUDINARY)["allow"])

    def test_pacing_is_ours_not_theirs(self):
        p = gate.pacing(CLOUDINARY)
        self.assertEqual(p["seconds"], 2.0)
        # the number now comes from _shared/PACING.json, so the run record names the file rather than "estate default"
        self.assertIn("PACING.json", p["source"])
        self.assertEqual(p["seconds"], gate.ESTATE_PACING_SECONDS)

    def test_page_ceiling_wins_when_published(self):
        s = json.loads(json.dumps(CLOUDINARY))
        s["techniques"]["rate"] = {"id": "RATE-PAGE", "max_requests_per_second": 0.5}
        p = gate.pacing(s)
        self.assertEqual(p["seconds"], 2.0)
        self.assertEqual(p["source"], "page")


class TestFailClosed(unittest.TestCase):
    def test_no_block_allows_one_paced_request(self):
        self.assertTrue(gate.decide({"slug": "x"}, "sweep", "single_request", 1)["allow"])

    def test_no_block_refuses_scanner_shaped_work(self):
        d = gate.decide({"slug": "x"}, "mutation", "payload_fuzz")
        self.assertFalse(d["allow"])
        self.assertEqual(d["rule_id"], "NO-BLOCK-REFUSE-01")

    def test_unknown_technique_default_denied(self):
        d = gate.decide(CLOUDINARY, "sweep", "graphql_introspection_bomb")
        self.assertFalse(d["allow"])
        self.assertEqual(d["rule_id"], "DEFAULT-DENY")

    def test_unknown_schema_refused(self):
        s = json.loads(json.dumps(CLOUDINARY))
        s["techniques"]["schema"] = 99
        self.assertFalse(gate.decide(s, "sweep", "single_request")["allow"])


class TestCli(unittest.TestCase):
    def test_exit_codes(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(CLOUDINARY, f)
            path = f.name
        try:
            self.assertEqual(gate.main(["--scope", path, "--stage", "sweep",
                                        "--technique", "single_request"]), 0)
            self.assertEqual(gate.main(["--scope", path, "--stage", "mutation",
                                        "--technique", "payload_fuzz"]), 3)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()

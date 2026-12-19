#!/usr/bin/env python3
"""Tests for the Signal Engine -> LinkedIn evidence adapter."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("export_linkedin.py")
SPEC = importlib.util.spec_from_file_location("export_linkedin", SCRIPT)
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)


class AdapterTests(unittest.TestCase):
    def row(self, **updates):
        base = {
            "group": "work", "domain": "acme.example", "company": "Acme",
            "signal_type": "funding", "signal": "Announced a round",
            "signal_link": "https://news.example/acme", "signal_date": "2026-12-19",
            "fit": "strong", "tier": "1", "play_id": "P1",
        }
        base.update(updates)
        return base

    def test_work_signal_maps_without_inventing_confidence(self):
        evidence, holdout, skipped = adapter.convert([self.row()])
        self.assertEqual(len(evidence), 1)
        self.assertEqual(evidence[0]["signal_type"], "New funding")
        self.assertEqual(evidence[0]["evidence_confidence"], "")
        self.assertTrue(evidence[0]["prospect_id"].startswith("account:"))
        self.assertEqual((holdout, skipped), ([], []))

    def test_holdout_never_enters_outreach_evidence(self):
        evidence, holdout, skipped = adapter.convert([self.row(group="holdout")])
        self.assertEqual(evidence, [])
        self.assertEqual(len(holdout), 1)
        self.assertEqual(holdout[0]["group"], "holdout")
        self.assertEqual(skipped, [])

    def test_other_type_is_not_guessed(self):
        evidence, _, skipped = adapter.convert([self.row(signal_type="other")])
        self.assertEqual(evidence, [])
        self.assertIn("unmapped signal type", skipped[0][1])

    def test_missing_group_and_bad_url_fail_closed(self):
        evidence, holdout, skipped = adapter.convert([
            self.row(group=""), self.row(signal_link="http-not-a-url")
        ])
        self.assertEqual((evidence, holdout), ([], []))
        self.assertEqual(len(skipped), 2)

    def test_duplicate_account_signal_is_deduplicated(self):
        evidence, _, skipped = adapter.convert([self.row(), self.row()])
        self.assertEqual(len(evidence), 1)
        self.assertIn("duplicate", skipped[0][1])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Regression tests for the LinkedIn SDR signal scorer."""
import importlib.util
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).with_name("signal_score.py")
SPEC = importlib.util.spec_from_file_location("signal_score", SCRIPT)
signal_score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(signal_score)

class SignalScoreTests(unittest.TestCase):
    def test_freshness_bands(self):
        self.assertEqual(signal_score.freshness(0), 1.0)
        self.assertEqual(signal_score.freshness(30), .85)
        self.assertEqual(signal_score.freshness(181), 0.0)
        self.assertEqual(signal_score.freshness(-1), 0.0)

    def test_source_and_confidence_are_required(self):
        rows = [{
            "prospect_id": "p1", "company": "Acme",
            "signal_type": "RFP / tender", "signal_detail": "Published RFP",
            "source_url": "", "observed_at": "2026-12-20",
            "evidence_confidence": "high",
        }]
        result = signal_score.score_rows(rows, date(2026, 12, 20))
        self.assertEqual(result[0]["signal_score_0_100"], 0.0)

    def test_scoring_prefers_distinct_signal_types_and_ranks(self):
        rows = [
            {"prospect_id":"p1","company":"Acme","signal_type":"RFP / tender","signal_detail":"RFP published","source_url":"https://example.com/rfp","observed_at":"2026-12-20","evidence_confidence":"high"},
            {"prospect_id":"p1","company":"Acme","signal_type":"RFP / tender","signal_detail":"Same RFP mirrored","source_url":"https://example.com/mirror","observed_at":"2026-12-20","evidence_confidence":"high"},
            {"prospect_id":"p1","company":"Acme","signal_type":"Relevant role opened","signal_detail":"Hiring SDR ops","source_url":"https://example.com/jobs","observed_at":"2026-12-10","evidence_confidence":"medium"},
            {"prospect_id":"p2","company":"Beta","signal_type":"Event participation","signal_detail":"Conference speaker","source_url":"https://example.com/event","observed_at":"2026-12-19","evidence_confidence":"high"},
        ]
        result = signal_score.score_rows(rows, date(2026, 12, 20))
        self.assertEqual(result[0]["prospect_id"], "p1")
        self.assertEqual(result[0]["qualified_signal_count"], 2)
        self.assertEqual(result[1]["prospect_id"], "p2")
        self.assertGreater(result[0]["signal_score_0_100"], result[1]["signal_score_0_100"])

if __name__ == "__main__":
    unittest.main()

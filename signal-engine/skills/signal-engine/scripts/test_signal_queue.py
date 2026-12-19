#!/usr/bin/env python3
"""Regression tests for Signal Engine account screening."""
import csv
import hashlib
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("signal_queue.py")
SPEC = importlib.util.spec_from_file_location("signal_queue", SCRIPT)
signal_queue = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(signal_queue)


def held_domains(count, share):
    found = []
    n = 1
    while len(found) < count:
        domain = f"hold{n}.example"
        if signal_queue.in_holdout(domain, share):
            found.append(domain)
        n += 1
    return found


class SignalQueueTests(unittest.TestCase):
    def run_screen(self, candidates, *args):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "candidates.csv"
            output = Path(tmp) / "today.csv"
            with source.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "company", "website", "signal_type", "signal", "signal_date",
                    "signal_link", "fit", "tier"
                ])
                writer.writeheader()
                writer.writerows(candidates)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "screen", str(source),
                 "--today", "2026-12-20", "--max", "1", "--holdout", "0.5",
                 "--out", str(output), *args],
                text=True, capture_output=True
            )
            with output.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            return result, rows

    def test_all_holdout_rows_are_retained_even_when_work_cap_is_reached(self):
        candidates = [{
            "company": d, "website": "https://" + d, "signal_type": "funding",
            "signal": "Funding announced", "signal_date": "2026-12-19",
            "signal_link": "https://news.example/story", "fit": "strong", "tier": "1"
        } for d in held_domains(4, 0.5)]
        result, rows = self.run_screen(candidates)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len([r for r in rows if r["group"] == "holdout"]), 4)
        self.assertEqual(len([r for r in rows if r["group"] == "work"]), 0)

    def test_invalid_source_url_is_rejected(self):
        candidates = [{
            "company": "Bad URL", "website": "https://bad.example",
            "signal_type": "funding", "signal": "Funding",
            "signal_date": "2026-12-19", "signal_link": "http-not-a-url",
            "fit": "strong", "tier": "1"
        }]
        result, rows = self.run_screen(candidates)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(rows, [])
        self.assertIn("invalid signal link", result.stderr)

    def test_invalid_limits_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "empty.csv"
            source.write_text("company,website,signal_type,signal_date,signal_link,fit\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "screen", str(source), "--max", "0"],
                text=True, capture_output=True
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--max must be at least 1", result.stderr)


if __name__ == "__main__":
    unittest.main()

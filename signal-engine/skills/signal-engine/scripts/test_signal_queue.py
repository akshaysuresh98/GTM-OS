#!/usr/bin/env python3
"""Regression tests for Signal Engine account screening."""
import csv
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
    def run_screen(self, candidates, *args, exclusions="none,Sam,2026-12-20\n", contacted=None):
        with tempfile.TemporaryDirectory() as tmp:
            args = list(args)
            for flag, text in (("--exclusions", exclusions), ("--contacted", contacted)):
                if text is not None:
                    path = Path(tmp) / (flag.strip("-") + ".csv")
                    path.write_text(text, encoding="utf-8-sig")
                    args += [flag, str(path)]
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
            rows = None
            if output.exists():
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

    ONE = [{"company": "Corvane Foods", "website": "https://www.corvane.example", "signal_type": "funding", "signal": "Funding",
            "signal_date": "2026-12-19", "signal_link": "https://news.example/story", "fit": "strong", "tier": "1"}]

    def test_no_exclusion_list_writes_nothing(self):
        result, rows = self.run_screen(self.ONE, exclusions=None)
        self.assertEqual((result.returncode, rows), (2, None))

    def test_an_exclusion_list_that_cannot_be_read_writes_nothing(self):
        for text in ("", "domain,reason\n", "name,reason\nJohn Smith,asked to stop\n"):
            result, rows = self.run_screen(self.ONE, exclusions=text)
            self.assertEqual((result.returncode, rows), (2, None), text)

    def test_exclusions_match_with_capital_headers_and_a_full_url(self):
        result, rows = self.run_screen(self.ONE, exclusions="Website,Reason\nhttps://corvane.example/about,customer\n")
        self.assertEqual(rows, [], result.stderr)
        self.assertIn("customer", result.stderr)

    def test_exclusions_with_nothing_to_compare_companies_on_write_nothing(self):
        result, rows = self.run_screen(self.ONE, exclusions="email,reason\njo@corvane.example,asked to stop\n")
        self.assertEqual((result.returncode, rows), (2, None))

    def test_exclusions_match_on_company_name(self):
        self.assertEqual(self.run_screen(self.ONE, exclusions="company,reason\nCorvane Foods Ltd,open deal\n")[1], [])

    def test_contacted_dates_that_cannot_be_read_write_nothing(self):
        for text in ("domain,last_touch\ncorvane.example,12/19/2026\n", "site,when\ncorvane.example,2026-12-01\n"):
            result, rows = self.run_screen(self.ONE, contacted=text)
            self.assertEqual((result.returncode, rows), (2, None), text)
        self.assertEqual(self.run_screen(self.ONE, contacted="Domain,Last_touch\ncorvane.example,2026-12-01\n")[1], [])
        self.assertEqual(len(self.run_screen(self.ONE, contacted="domain,last_touch\ncorvane.example,\n")[1]), 1)     # blank: never contacted

    def test_no_contacted_file_is_said_out_loud(self):
        self.assertIn("cooldown wasn't checked", self.run_screen(self.ONE)[0].stderr)

    def test_invalid_limits_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "empty.csv"
            source.write_text("company,website,signal_type,signal_date,signal_link,fit\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "screen", str(source), "--max", "0", "--exclusions", str(source)],
                text=True, capture_output=True
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--max must be at least 1", result.stderr)


if __name__ == "__main__":
    unittest.main()

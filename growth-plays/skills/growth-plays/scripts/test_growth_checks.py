"""Tests for ad_decision.py, ad_launch_check.py, content_numbers.py, own_history.py and creator_price.py. Run: python -m unittest discover -s growth-plays/skills/growth-plays/scripts -p "test_*.py" """
import subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE.parent.parent.parent / "examples" / "data"


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / script), *args], capture_output=True, text=True)


class Verdict(unittest.TestCase):
    def setUp(self):
        self.r = run("ad_decision.py", "verdict", "--results", str(D / "ads-results.csv"),
                     "--target-cpa", "40", "--spend-gate", "80")

    def test_each_verdict(self):
        out = self.r.stdout
        self.assertEqual(self.r.returncode, 0)
        for line in ("SCALE     A1", "KILL      A4", "KILL      A5", "ITERATE   A3", "TAG FIRST A7", "WAIT      A2", "WAIT      A6"):
            self.assertIn(line, out)
        self.assertIn("Proposed only", out)


class Stages(unittest.TestCase):
    def test_empty_thin_and_shared_page(self):
        r = run("ad_decision.py", "stages", "--ads", str(D / "ads-stages.csv"))
        self.assertEqual(r.returncode, 0)
        self.assertRegex(r.stdout, r"solution\s+0\s+0%\s+EMPTY")
        self.assertIn("/lp/pain", r.stdout)


class Guard(unittest.TestCase):
    def test_fails_hold_the_push(self):
        r = run("ad_decision.py", "guard", "--mer", "2.6", "--mer-floor", "3.0", "--cac", "61", "--cac-target", "55",
                "--stock", "180", "--stock-min", "250")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout.count("FAIL"), 3)

    def test_pass(self):
        r = run("ad_decision.py", "guard", "--mer", "3.4", "--mer-floor", "3.0", "--cac", "48", "--cac-target", "55")
        self.assertEqual(r.returncode, 0, r.stdout)


class FunnelMemoFadingPages(unittest.TestCase):
    def test_funnel_names_the_broken_step(self):
        r = run("ad_decision.py", "funnel", "--ads", str(D / "ads-funnel.csv"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"F2 .*BREAKS AT actions per landing view")
        self.assertRegex(r.stdout, r"F3 .*BREAKS AT click rate")
        self.assertRegex(r.stdout, r"F4 .*BREAKS AT landing views per click")
        self.assertRegex(r.stdout, r"F5 .*BREAKS AT results per action")

    def test_memo(self):
        r = run("ad_decision.py", "memo", "--results", str(D / "ads-results.csv"), "--target-cpa", "40",
                "--spend-gate", "80", "--plan", "600", "--spend-to-date", "730")
        self.assertEqual(r.returncode, 0)
        self.assertIn("spend on ads the rules say to kill: 260 across 2", r.stdout)
        self.assertIn("spend over plan: 730 against 600, 130 over", r.stdout)

    def test_fading_and_pages(self):
        r = run("ad_decision.py", "fading", "--weekly", str(D / "ads-weekly.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("FADING six hours saved", r.stdout)
        r = run("ad_decision.py", "pages", "--pages", str(D / "lp-pages.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("/lp/proof: an offer page for product-aware", r.stdout)


class LaunchCheck(unittest.TestCase):
    ARGS = ("--campaign-budget", "150", "--naming", r"TEST-Q1_AS\d+_[a-z]+_[vs]\d+", "--now", "2026-12-21T12:00:00+05:30")

    def test_bad_plan(self):
        r = run("ad_launch_check.py", "--plan", str(D / "launch-plan.csv"), *self.ARGS)
        self.assertEqual(r.returncode, 1)
        for s in ("no hypothesis", "enhancements must be off", "videos and statics together", "floors add up to 130"):
            self.assertIn(s, r.stdout)

    def test_clean_plan(self):
        r = run("ad_launch_check.py", "--plan", str(D / "launch-plan-ok.csv"), *self.ARGS)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("ready for the recap", r.stdout)


class ContentNumbers(unittest.TestCase):
    def test_outliers_calls_angles(self):
        r = run("content_numbers.py", "outliers", "--items", str(D / "video-items.csv"), "--today", "2026-12-21")
        self.assertIn("before-after: 3 account(s)", r.stdout)
        r = run("content_numbers.py", "calls", "--items", str(D / "video-calls.csv"))
        self.assertRegex(r.stdout, r"CUT: bottom third after 2 rounds.*p2 ")
        r = run("content_numbers.py", "angles", "--quotes", str(D / "angle-quotes.csv"))
        self.assertIn("monday reporting: 2 independent", r.stdout)

    def test_matrix(self):
        r = run("content_numbers.py", "matrix", "--plan", str(D / "ugc-plan.csv"), "--accounts", str(D / "ugc-accounts.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("before its 7-day warm-up", r.stdout)


class OwnHistory(unittest.TestCase):
    def test_rate(self):
        r = run("own_history.py", "rate", "--history", str(D / "campaigns-history.csv"), "--current", str(D / "campaigns-now.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("positive_rate 0.008 bad", r.stdout)
        self.assertIn("replies ok but few positive", r.stdout)


class SeoChecks(unittest.TestCase):
    def test_decay_and_robots(self):
        r = run("seo_checks.py", "decay", "--pages", str(D / "seo-pages.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"spend-cube: .*lost rank")
        self.assertRegex(r.stdout, r"winter-buying: .*seasonal: likely")
        r = run("seo_checks.py", "robots", "--robots", str(D / "robots.txt"))
        self.assertRegex(r.stdout, r"PerplexityBot .*BLOCKED")
        self.assertRegex(r.stdout, r"ChatGPT-User +user ")   # fetches for a person; may ignore robots.txt

    def test_cannibal_clusters_titles(self):
        self.assertIn('QUERY "spend cube": 2 pages', run("seo_checks.py", "cannibal", "--pairs", str(D / "seo-pairs.csv")).stdout)
        self.assertIn('CLUSTER "spend analysis": 2 keyword', run("seo_checks.py", "clusters", "--serps", str(D / "seo-serps.csv")).stdout)
        self.assertIn("same title on 2 pages", run("seo_checks.py", "titles", "--crawl", str(D / "seo-crawl.csv")).stdout)

    def test_linkgap(self):
        links, them = str(D / "seo-links.csv"), ("--competitors", "kestrel.example, https://www.arbolt.example/")
        r = run("seo_checks.py", "linkgap", "--links", links, "--us", "https://www.tallowmere.example/", *them)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("SITE procurementweekly.example: links to 2", r.stdout)      # www and bare are one site
        self.assertIn("SITE erp-partners.example", r.stdout)
        self.assertNotIn("SITE plantbuyers.example", r.stdout)                      # links to us already
        self.assertNotIn("SITE sourcingcast.example", r.stdout)                     # one competitor only
        self.assertNotIn("SITE blog.arbolt.example", r.stdout)                      # a competitor's own site
        self.assertIn("SITE sourcingcast.example", run("seo_checks.py", "linkgap", "--links", links, "--us", "tallowmere.example", *them, "--min", "1").stdout)
        self.assertNotIn("SITE packnews.example", r.stdout)                         # two parts of one competitor's site count once

    def test_linkgap_needs_our_own_links(self):
        links, them = str(D / "seo-links.csv"), ("--competitors", "kestrel.example,arbolt.example")
        r = run("seo_checks.py", "linkgap", "--links", links, "--us", "other.example", *them)
        self.assertEqual(r.returncode, 2)
        self.assertIn("every site would look like a gap", r.stderr)
        self.assertEqual(run("seo_checks.py", "linkgap", "--links", links, "--us", "other.example", *them, "--no-links-yet").returncode, 1)
        r = run("seo_checks.py", "linkgap", "--links", links, "--us", "tallowmere.example", "--competitors", "kestrel.example,missing.example")
        self.assertEqual(r.returncode, 2)                                           # a competitor with no rows is a missing export, not a finding
        self.assertIn("missing.example", r.stderr)


class AdChecks(unittest.TestCase):
    def test_words(self):
        r = run("ad_checks.py", "words", str(D / "ad-copy.txt"))
        self.assertEqual(r.returncode, 1, r.stderr)
        for line, kind in ((2, "about the reader"), (3, "health claim"), (3, "set time"), (4, "before and after"),
                           (5, "absolute"), (6, "urgency"), (7, "figure")):
            self.assertRegex(r.stdout, rf"line {line} .*{kind}")
        self.assertNotRegex(r.stdout, r"line 1 ")
        self.assertNotIn("approved", r.stdout.replace("doesn't mean approved", ""))

    def test_words_without_a_flag_is_not_a_yes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.txt"
            p.write_text("Two plants opened. Whose desk do the contracts land on?\nCounselling for depression, by phone.\n", encoding="utf-8")
            r = run("ad_checks.py", "words", str(p))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("doesn't mean approved", r.stdout)
            p.write_text("\n", encoding="utf-8")
            self.assertEqual(run("ad_checks.py", "words", str(p)).returncode, 2)

    def test_words_leaves_colours_and_breakages_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.txt"
            p.write_text("Your black bag, back in stock.\nThe day your zip broke.\n", encoding="utf-8")
            r = run("ad_checks.py", "words", str(p))
            self.assertEqual(r.returncode, 0, r.stdout)
            p.write_text("Are you broke?\nMeet other Black women near you.\nAre you over 50?\n", encoding="utf-8")
            self.assertEqual(run("ad_checks.py", "words", str(p)).stdout.count("about the reader"), 3)

    def test_account(self):
        s = str(D / "account-settings.csv")
        r = run("ad_checks.py", "account", "--settings", s, "--platform-purchases", "131", "--store-orders", "100")
        self.assertEqual(r.returncode, 1, r.stderr)
        for part in ("FIX    Attribution setting", "FIX    Creative enhancements", "LOOK   Multi-advertiser ads",
                     "KEPT   Recent buyers left out", "31% more"):
            self.assertIn(part, r.stdout)
        self.assertNotIn("FIX    Objective", r.stdout)
        self.assertIn("38% fewer", run("ad_checks.py", "account", "--settings", s, "--platform-purchases", "62", "--store-orders", "100").stdout)

    def test_account_bad_input(self):
        s = str(D / "account-settings.csv")
        for extra in (("--platform-purchases", "10"), ("--platform-purchases", "10", "--store-orders", "0")):
            self.assertEqual(run("ad_checks.py", "account", "--settings", s, *extra).returncode, 2)


class EcomNumbers(unittest.TestCase):
    def test_margin_tiers_concentration(self):
        r = run("ecom_numbers.py", "margin", "--periods", str(D / "ecom-periods.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("QUESTION 2026-11", r.stdout)
        self.assertIn("PROPOSE UP to tier 3", run("ecom_numbers.py", "tiers", "--days", str(D / "ecom-days.csv"), "--tiers", str(D / "ecom-tiers.csv"), "--current", "2").stdout)
        self.assertIn("80% of launches", run("ecom_numbers.py", "concentration", "--launches", str(D / "ecom-launches.csv")).stdout)

    def test_rpv_and_affiliates(self):
        self.assertIn("needs 400 more visitors", run("ecom_numbers.py", "rpv", "--test", str(D / "ecom-test.csv")).stdout)
        self.assertIn("HOLD   @offtopic", run("ecom_numbers.py", "affiliates", "--creators", str(D / "ecom-affiliates.csv")).stdout)


class CreatorPrice(unittest.TestCase):
    def test_fair_prices(self):
        r = run("creator_price.py", "--paid-cpm", "12", "--creators", str(D / "creators.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("fair 180", r.stdout)
        self.assertIn("asked 600 is over fair", r.stdout)

    def test_single_under_fair(self):
        r = run("creator_price.py", "--paid-cpm", "10", "--views", "40000,40000,40000", "--offer", "100")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_input(self):
        self.assertEqual(run("creator_price.py", "--paid-cpm", "10", "--views", "abc").returncode, 2)


if __name__ == "__main__":
    unittest.main()

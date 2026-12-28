#!/usr/bin/env python3
"""Two checks before money goes into ads: words a platform or a regulator may object to, and account settings.

  ad_checks.py words copy.txt
      One line of ad, page or script per line. Points at lines a person has to look at: a personal trait said
      about the reader, a health claim, a result by a set time, before and after, an absolute promise, urgency
      that has to be true, and a figure that needs its source. English only. It reads words, not images, video
      or the page behind the ad, so a line with no flag isn't approved.
  ad_checks.py account --settings settings.csv [--platform-purchases N --store-orders N] [--max-gap 0.1]
      settings.csv columns: setting, wanted, now, reason. FIX where they differ, KEPT where they differ and a
      reason is written down, LOOK where nobody has checked. The two counts are for the same full days: purchase
      events the ad platform received (its events page, not the ads report) and orders in the store.

Exit codes: 0 nothing to look at, 1 something to look at, 2 bad input. Standard library only.
It changes nothing. A person decides, and a person changes the account.
"""
import argparse, csv, re, sys

I = re.IGNORECASE
YOU = re.compile(r"\b(you|your|yours|you're|you've|yourself)\b", I)
TRAIT = re.compile(r"\b(anxi\w+|depress\w+|adhd|autis\w+|diabet\w+|overweight|obes\w+|fat|acne|wrinkl\w+|insomnia|menopaus\w+|pregnan\w+|"
                   r"disab\w+|addict\w+|cancer|illness|disease|debts?|bankrupt\w*|(?:are you|you're) broke|bad credit|unemployed|divorced|"
                   r"christian|muslim|hindu|jewish|sikh|buddhist|gay|lesbian|bisexual|trans|transgender|"
                   r"(?:black|white|asian|hispanic|latin[oax])\s+(?:people|women|men|singles|girls|boys|skin)|immigrants?|convict\w*|felon|criminal record|union member|"
                   r"over \d\d|in your \d\ds|\d\d years old)\b", I)
NUMBER = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|thirty|ninety)"
CHECKS = [
    ("health claim", re.compile(r"\b(cur(?:e|es|ed|ing)|heal(?:s|ed|ing)?|(?:treats?|prevents?|reverses?|eliminates?|gets? rid of)\b.*\b(?:pain|anxiety|depression|acne|"
                                r"disease|diabetes|cancer|insomnia|arthritis|infection|symptoms?|wrinkles))\b", I),
     "say only what you have solid evidence for, and check the platform's health rules"),
    ("a result by a set time", re.compile(rf"\b(?:in|within|after)\s+(?:just\s+|only\s+|under\s+|as little as\s+)?{NUMBER}\s+(?:hour|day|night|week|month)s?\b", I),
     "true for most buyers, and can you show it?"),
    ("before and after", re.compile(r"\bbefore\s*(?:and|&|/|vs\.?)\s*after\b", I), "restricted or banned for body, weight and skin products"),
    ("absolute promise", re.compile(r"\b(guaranteed?|risk[- ]free|no side effects|never fails?|always works|instant(?:ly)?|the best|world'?s (?:best|first)|number one)\b|100\s?%|#1\b", I),
     "honour it as written, show the source, or say something smaller"),
    ("urgency", re.compile(r"\b(last chance|today only|only today|ends? (?:today|tonight|soon|at midnight)|hurry|selling fast|almost gone|only \d+ left|while (?:stocks?|supplies) lasts?|limited (?:time|stock|edition))\b", I),
     "has to be true when it's read, and stay true: no timer that starts again"),
    ("figure", re.compile(r"\d+(?:[.,]\d+)*\s?(?:%|x\b|times\b|out of\b)|\b\d[\d,.]*\+?\s+(?:\w+\s+)?(?:customers?|people|buyers?|travellers?|reviews?|users?|women|men|doctors?|dentists?)\b", I),
     "write its source and date in the brief"),
]


def words(a):
    with open(a.copy, encoding="utf-8-sig") as f:
        lines = [(n, line.strip()) for n, line in enumerate(f, 1) if line.strip()]
    if not lines:
        raise ValueError(f"{a.copy} is empty")
    hits = 0
    for n, line in lines:
        found = [("about the reader", "it says or implies something personal about them; talk about the product or the situation")] if YOU.search(line) and TRAIT.search(line) else []
        found += [(kind, why) for kind, rx, why in CHECKS if rx.search(line)]
        for kind, why in found:
            hits += 1
            print(f"  LOOK line {n} \"{line[:70]}{'...' if len(line) > 70 else ''}\": {kind}; {why}")
    print(f"{len(lines)} line(s), {hits} thing(s) to look at. No flag doesn't mean approved: read the platform's current rules, and look at the images and the page yourself.")
    return 1 if hits else 0


def account(a):
    with open(a.settings, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)} for r in csv.DictReader(f)]
    if not rows or {"setting", "wanted", "now", "reason"} - set(rows[0]):
        raise ValueError(f"{a.settings} needs at least one row and the columns: setting, wanted, now, reason")
    if (a.platform_purchases is None) != (a.store_orders is None):
        raise ValueError("give both --platform-purchases and --store-orders, for the same full days")
    if a.store_orders is not None and (a.store_orders < 1 or a.platform_purchases < 0):
        raise ValueError("--store-orders has to be at least 1, or there is nothing to compare")
    todo = 0
    for r in rows:
        if not r["wanted"] or "[fill in]" in r["wanted"]:
            todo += 1
            print(f"  LOOK   {r['setting']}: nobody has decided what it should be")
        elif not r["now"]:
            todo += 1
            print(f"  LOOK   {r['setting']}: not checked yet; should be {r['wanted']}")
        elif r["now"].lower() != r["wanted"].lower():
            todo += not r["reason"]
            print(f"  KEPT   {r['setting']}: {r['now']}, because {r['reason']}" if r["reason"] else f"  FIX    {r['setting']}: {r['now']}, should be {r['wanted']}")
    if a.store_orders is not None:
        gap = (a.platform_purchases - a.store_orders) / a.store_orders
        if abs(gap) > a.max_gap:
            todo += 1
            print(f"  FIX    Tracking: the platform received {abs(gap):.0%} {'more purchases than the store has orders; look for the same order sent twice' if gap > 0 else 'fewer purchases than the store has orders; look for a missing server connection or a broken checkout tag'}")
        else:
            print(f"  OK     Tracking: within {a.max_gap:.0%} of the store")
    print(f"{len(rows)} setting(s), {todo} to look at or fix. Nothing was changed: a person changes the account, and writes down the date.")
    return 1 if todo else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("words"); p.add_argument("copy")
    p = s.add_parser("account"); p.add_argument("--settings", required=True); p.add_argument("--platform-purchases", type=int)
    p.add_argument("--store-orders", type=int); p.add_argument("--max-gap", type=float, default=0.1)
    a = ap.parse_args()
    try:
        return {"words": words, "account": account}[a.cmd](a)
    except (OSError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

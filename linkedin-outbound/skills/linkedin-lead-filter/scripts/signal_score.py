#!/usr/bin/env python3
"""Score sourced LinkedIn prospect signals; Python 3 standard library only."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

WEIGHTS = {
    "rfp / tender": 5, "vendor evaluation": 5, "budget or programme approval": 5,
    "new funding": 4, "geographic expansion": 4, "new office or facility": 3,
    "rapid headcount growth": 2, "new business unit": 3, "acquisition or merger": 4,
    "relevant role opened": 4, "leadership appointment": 4, "team build out": 4,
    "restructuring or reorganisation": 3, "leadership departure": 2,
    "product launch": 4, "product repositioning": 3, "technology migration": 4,
    "new integration or partnership": 2, "legacy platform retirement": 4,
    "digital transformation initiative": 4, "new market segment": 3,
    "new pricing or packaging": 3, "go to market hiring or investment": 4,
    "customer proof / case study": 2, "competitive displacement": 5,
    "demand generation push": 2, "relevant executive post": 3,
    "repeated problem discussion": 4, "request for recommendations": 5,
    "public initiative deadline": 4, "event participation": 1,
}
FRESHNESS = [(14, 1.0), (30, .85), (60, .65), (90, .40), (180, .20)]

def parse_date(value):
    try:
        return date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None

def norm(value):
    return " ".join((value or "").strip().lower().replace("_", " ").replace("-", " ").split())

def freshness(age):
    if age < 0:
        return 0.0
    for limit, multiplier in FRESHNESS:
        if age <= limit:
            return multiplier
    return 0.0

def score_rows(rows, as_of):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row.get("prospect_id", "").strip(), row.get("company", "").strip())].append(row)
    output = []
    for (pid, company), items in grouped.items():
        best = {}
        for row in items:
            signal = norm(row.get("signal_type"))
            weight = WEIGHTS.get(signal, 0)
            source = (row.get("source_url") or "").strip()
            observed = parse_date(row.get("observed_at"))
            confidence = norm(row.get("evidence_confidence"))
            if not (pid and weight and source and observed and confidence in {"high", "medium"}):
                continue
            adjusted = weight * freshness((as_of - observed).days) * (1.0 if confidence == "high" else .7)
            if adjusted <= 0:
                continue
            item = {"signal_type": row.get("signal_type", ""), "signal_detail": row.get("signal_detail", ""),
                    "source_url": source, "observed_at": observed.isoformat(),
                    "evidence_confidence": confidence, "adjusted": adjusted}
            key = norm(signal)
            if key not in best or adjusted > best[key]["adjusted"]:
                best[key] = item
        ranked = sorted(best.values(), key=lambda x: x["adjusted"], reverse=True)[:3]
        total = sum(x["adjusted"] for x in ranked)
        output.append({
            "prospect_id": pid, "company": company,
            "signal_score_0_100": round(min(100, total / 15 * 100), 1),
            "qualified_signal_count": len(best),
            "top_signals": " | ".join(x["signal_type"] for x in ranked),
            "top_signal_evidence": " | ".join(x["signal_detail"] for x in ranked),
            "top_signal_sources": " | ".join(x["source_url"] for x in ranked),
            "evidence_confidence": "high" if ranked and all(x["evidence_confidence"] == "high" for x in ranked) else ("medium" if ranked else "none"),
        })
    return sorted(output, key=lambda x: x["signal_score_0_100"], reverse=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="CSV: prospect_id, company, signal_type, signal_detail, source_url, observed_at, evidence_confidence")
    parser.add_argument("--out", default="scored-signals.csv")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="Scoring date YYYY-MM-DD")
    args = parser.parse_args()
    with open(args.input, newline="", encoding="utf-8-sig") as handle:
        results = score_rows(csv.DictReader(handle), date.fromisoformat(args.as_of))
    fields = ["prospect_id", "company", "signal_score_0_100", "qualified_signal_count", "top_signals", "top_signal_evidence", "top_signal_sources", "evidence_confidence"]
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    print(f"Scored {len(results)} prospects -> {Path(args.out)}")

if __name__ == "__main__":
    main()

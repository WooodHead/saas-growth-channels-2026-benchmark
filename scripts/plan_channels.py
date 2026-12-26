#!/usr/bin/env python3
"""Recommend a 2026 SaaS distribution mix benchmarked against 31,294 software products."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "growth_channels_2026.csv"


def load_channels() -> list[dict[str, str]]:
    with DATA_PATH.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def recommend(price: float, audience: str, stage: str) -> list[str]:
    picks = ["content_seo", "programmatic_seo"]
    if stage == "launch":
        picks.append("launch_directory")
    if audience == "dev":
        picks.extend(["open_source_dev", "plg_self_serve"])
    elif audience == "b2b" or price >= 49:
        picks.append("b2b_sales")
        if price >= 29:
            picks.append("affiliate_kol")
    else:
        picks.extend(["plg_self_serve", "ecosystem_store"])
    if stage == "growth" and price >= 25:
        picks.append("paid_ads")
    # Preserve order without duplicates
    seen: set[str] = set()
    return [k for k in picks if not (k in seen or seen.add(k))]


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan a SaaS launch distribution mix (zero dependencies).")
    parser.add_argument("--price", type=float, default=19.0, help="Monthly entry price in USD (default: 19)")
    parser.add_argument("--audience", choices=["dev", "b2b", "prosumer"], default="dev")
    parser.add_argument("--stage", choices=["launch", "early", "growth"], default="launch")
    parser.add_argument("--list", action="store_true", help="Print full 2026 adoption table")
    args = parser.parse_args()

    channels = load_channels()
    by_key = {c["channel_key"]: c for c in channels}

    if args.list:
        print("2026 SaaS Distribution Channels (31,294 verified software products):")
        for c in channels:
            print(f"  {c['channel_key']:18s} | {float(c['share_of_software_pct']):5.2f}% | {int(c['product_count']):6,d} | {c['channel_name']}")
        return 0

    picks = recommend(args.price, args.audience, args.stage)
    print(f"Suggested 2026 distribution mix (${args.price:.0f}/mo | audience={args.audience} | stage={args.stage}):")
    print("-" * 78)
    for k in picks:
        c = by_key[k]
        print(f"  - {c['channel_name']} ({c['share_of_software_pct']}% adoption, {int(c['product_count']):,d} products)")
        print(f"    Why: {c['best_fit']}")
    print("-" * 78)
    print("Benchmark & sample CSV: https://audit.windtask.com/pricing-data")
    print("Top 50 directories & $20 custom pack: https://audit.windtask.com/directories")
    print("Free homepage teardown: https://audit.windtask.com/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

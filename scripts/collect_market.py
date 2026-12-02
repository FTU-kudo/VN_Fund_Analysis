#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Thu giá ETF + chỉ số benchmark → data/market/prices.csv (sep=';', hợp nhất, ghi nguyên tử).

  python scripts/collect_market.py --dry-run --limit 1     # thử mạng, không ghi file
  python scripts/collect_market.py                         # đọc [market] trong config.toml (nếu có)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vnfa.config import load_config  # noqa: E402
from vnfa.market import DEFAULT_BENCHMARKS, DEFAULT_ETFS, collect, merge_prices  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="config.toml")
    ap.add_argument("--out", default="data/market/prices.csv")
    ap.add_argument("--start", default=None)
    ap.add_argument("--limit", type=int, default=None, help="chỉ N mã đầu tiên")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    m = load_config(a.config).get("market", {})
    etfs, bench = m.get("etfs", DEFAULT_ETFS), m.get("benchmarks", DEFAULT_BENCHMARKS)
    symbols = {**{b: "points" for b in bench}, **{e: "k_vnd" for e in etfs}}
    if a.limit:
        symbols = dict(list(symbols.items())[: a.limit])
    start = a.start or m.get("start", "2020-01-01")
    end = date.today().isoformat()
    new, errs = collect(symbols, start, end, m.get("source", "VCI"))
    print(json.dumps({"requested": len(symbols), "ok": int(new["symbol"].nunique()) if len(new) else 0,
                      "rows": int(len(new)), "errors": errs}, ensure_ascii=False, indent=2))
    if a.dry_run:
        return 0 if len(new) else 1
    if new.empty:
        return 1   # không ghi đè khi toàn bộ lỗi; workflow sẽ đỏ thay vì im lặng
    merge_prices(Path(a.out), new)
    return 0 if not errs else 3   # 3 = ghi một phần


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only diagnostic probe for Fmarket NAV history (G1 & G2).

Implements Stage 2 diagnostic experiments without modifying data/:
  - 2.2 (G1): Tests parameter variants on POST /res/product/get-nav-history for
    representative funds (default: SSISCA [STOCK], SSIBF [BOND], VCBFTBF [BALANCED]),
    comparing row counts, min/max dates, and last NAV against GET /res/products/{id}.
  - 2.3 (G2): Queries GET /res/products/{id} and POST /res/product/get-nav-history
    for the 14 funds missing from data/nav.csv.

Safety invariants:
  - Read-only: never writes to data/.
  - Respects [http].delay_seconds and [http].timeout_seconds in config.toml.
  - Never persists raw provider payloads, cookies, or tokens.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vnfa.config import load_config  # noqa: E402
from vnfa.fmarket import BASE, DEFAULT_UA, ICT, parse_nav_history  # noqa: E402

DEFAULT_G1_FUNDS = ["SSISCA", "SSIBF", "VCBFTBF"]
DEFAULT_G2_FUNDS = [
    "ABEF", "ACBCBOND", "ACBCSFUND", "AEIF", "DCBA", "KSIF", "LHFCF",
    "LPLF", "MADEF", "SSIPDF", "UMMF", "USIF", "VBIF", "VCBFCFO",
]


def make_fmarket_session() -> requests.Session:
    sess = requests.Session()
    sess.headers.update({
        "User-Agent": DEFAULT_UA,
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Origin": "https://fmarket.vn",
        "Referer": "https://fmarket.vn/",
    })
    return sess


def build_g1_variants(product_id: int, today_iso: str, from_ref: str = "2025-10-31") -> list[tuple[str, dict[str, Any]]]:
    """Build explicit request-body variants for /product/get-nav-history."""
    today_dt = datetime.strptime(today_iso, "%Y-%m-%d").date()
    from_90d = (today_dt - timedelta(days=90)).isoformat()
    from_ref_compact = from_ref.replace("-", "")
    today_compact = today_iso.replace("-", "")
    return [
        ("v1_current_isAllData_1", {"isAllData": 1, "productId": product_id, "fromDate": from_ref, "toDate": today_iso}),
        ("v2_isAllData_0_from_ref", {"isAllData": 0, "productId": product_id, "fromDate": from_ref, "toDate": today_iso}),
        ("v3_no_isAllData_from_ref", {"productId": product_id, "fromDate": from_ref, "toDate": today_iso}),
        ("v4_isAllData_0_yyyymmdd", {"isAllData": 0, "productId": product_id, "fromDate": from_ref_compact, "toDate": today_compact}),
        ("v5_isAllData_0_last_90d", {"isAllData": 0, "productId": product_id, "fromDate": from_90d, "toDate": today_iso}),
        ("v6_isAllData_1_no_dates", {"isAllData": 1, "productId": product_id}),
    ]


def _call_json(session: Any, method: str, path: str, *, delay: float, timeout: int, json_body: dict | None = None) -> tuple[int | None, Any, str | None]:
    if delay > 0:
        time.sleep(delay)
    try:
        resp = session.request(method, f"{BASE}{path}", json=json_body, timeout=timeout)
    except requests.RequestException as exc:
        return None, None, type(exc).__name__
    try:
        return resp.status_code, resp.json(), None
    except ValueError:
        return resp.status_code, None, "JSONDecodeError"


def summarize_nav_response(http_status: int | None, payload: Any, err: str | None) -> dict[str, Any]:
    if err or http_status is None:
        return {"http_status": http_status, "api_status": None, "raw_rows": None, "valid_rows": 0,
                "min_date": None, "max_date": None, "last_nav": None, "after_2025_10_31": False, "error": err}
    api_status = payload.get("status") if isinstance(payload, dict) else None
    data = payload.get("data", payload) if isinstance(payload, dict) else payload
    if not isinstance(data, list):
        return {"http_status": http_status, "api_status": api_status, "raw_rows": None, "valid_rows": 0,
                "min_date": None, "max_date": None, "last_nav": None, "after_2025_10_31": False,
                "error": f"non_list_data:{type(data).__name__}"}
    parsed = parse_nav_history(data)
    if parsed.empty:
        return {"http_status": http_status, "api_status": api_status, "raw_rows": len(data), "valid_rows": 0,
                "min_date": None, "max_date": None, "last_nav": None, "after_2025_10_31": False, "error": None}
    max_d = str(parsed["date"].iloc[-1])
    return {
        "http_status": http_status,
        "api_status": api_status,
        "raw_rows": len(data),
        "valid_rows": int(len(parsed)),
        "min_date": str(parsed["date"].iloc[0]),
        "max_date": max_d,
        "last_nav": float(parsed["nav"].iloc[-1]),
        "after_2025_10_31": max_d > "2025-10-31",
        "error": None,
    }


def extract_detail_nav_meta(detail: Any) -> dict[str, Any]:
    """Extract only scalar NAV/date fields from GET /products/{id} (no raw payload)."""
    if not isinstance(detail, dict):
        return {}
    date_keys = [k for k in detail.keys() if "nav" in k.lower() or "date" in k.lower() or "issue" in k.lower()]
    return {
        "nav": detail.get("nav"),
        "extra_price_nav": (detail.get("extra") or {}).get("lastNAV") if isinstance(detail.get("extra"), dict) else None,
        "nav_or_date_keys": sorted(date_keys)[:25],
        "firstIssueAt": detail.get("firstIssueAt"),
        "navDate_field": detail.get("navDate") or detail.get("updateAt"),
    }


def run_fmarket_probe(
    *,
    g1_funds: list[str],
    g2_funds: list[str],
    delay: float,
    timeout: int,
    session: Any | None = None,
    today_iso: str | None = None,
) -> dict[str, Any]:
    started_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    today_str = today_iso or datetime.now(ICT).date().isoformat()
    sess = session or make_fmarket_session()

    filter_body = {
        "types": ["NEW_FUND", "TRADING_FUND"], "issuerIds": [], "sortOrder": "DESC",
        "sortField": "navTo6Months", "page": 1, "pageSize": 500, "isIpo": False,
        "fundAssetTypes": [], "bondRemainPeriods": [], "searchField": "",
        "isBuyByReward": False, "thirdAppIds": [],
    }
    f_status, f_payload, f_err = _call_json(sess, "POST", "/products/filter", delay=delay, timeout=timeout, json_body=filter_body)
    id_map: dict[str, dict[str, Any]] = {}
    if isinstance(f_payload, dict):
        data = f_payload.get("data", f_payload)
        rows = data.get("rows", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
        for r in rows:
            if isinstance(r, dict) and r.get("code") and r.get("id") is not None:
                asset = r.get("dataFundAssetType") or r.get("assetType") or {}
                id_map[str(r["code"]).strip().upper()] = {
                    "id": int(r["id"]),
                    "asset_code": asset.get("code") if isinstance(asset, dict) else asset,
                    "list_nav": r.get("nav"),
                }

    g1_results: list[dict[str, Any]] = []
    for code in g1_funds:
        meta = id_map.get(code)
        if not meta:
            g1_results.append({"fund": code, "found_in_filter": False, "variants": {}})
            continue
        pid = meta["id"]
        d_status, d_payload, d_err = _call_json(sess, "GET", f"/products/{pid}", delay=delay, timeout=timeout)
        detail_data = d_payload.get("data", d_payload) if isinstance(d_payload, dict) else None
        variants_out: dict[str, Any] = {}
        for vname, body in build_g1_variants(pid, today_str):
            st, pay, err = _call_json(sess, "POST", "/product/get-nav-history", delay=delay, timeout=timeout, json_body=body)
            variants_out[vname] = summarize_nav_response(st, pay, err)
        g1_results.append({
            "fund": code,
            "product_id": pid,
            "asset_code": meta.get("asset_code"),
            "found_in_filter": True,
            "detail_http_status": d_status,
            "detail_error": d_err,
            "detail_meta": extract_detail_nav_meta(detail_data),
            "variants": variants_out,
        })

    today_dt = datetime.strptime(today_str, "%Y-%m-%d").date()
    from_365d = (today_dt - timedelta(days=365)).isoformat()
    g2_results: list[dict[str, Any]] = []
    for code in g2_funds:
        meta = id_map.get(code)
        if not meta:
            g2_results.append({"fund": code, "found_in_filter": False})
            continue
        pid = meta["id"]
        st1, pay1, err1 = _call_json(
            sess, "POST", "/product/get-nav-history", delay=delay, timeout=timeout,
            json_body={"isAllData": 1, "productId": pid, "fromDate": "2014-01-01", "toDate": today_str},
        )
        st0, pay0, err0 = _call_json(
            sess, "POST", "/product/get-nav-history", delay=delay, timeout=timeout,
            json_body={"isAllData": 0, "productId": pid, "fromDate": from_365d, "toDate": today_str},
        )
        g2_results.append({
            "fund": code,
            "product_id": pid,
            "asset_code": meta.get("asset_code"),
            "found_in_filter": True,
            "list_nav": meta.get("list_nav"),
            "isAllData_1": summarize_nav_response(st1, pay1, err1),
            "isAllData_0_365d": summarize_nav_response(st0, pay0, err0),
        })

    return {
        "started_at_utc": started_at,
        "completed_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "today_ict": today_str,
        "delay_seconds": delay,
        "timeout_seconds": timeout,
        "filter_http_status": f_status,
        "filter_error": f_err,
        "filter_total_products": len(id_map),
        "g1_experiments": g1_results,
        "g2_missing_funds": g2_results,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Fmarket NAV History Diagnostic Report (Sanitized)",
        "",
        f"- Started (UTC): `{report['started_at_utc']}` | Completed (UTC): `{report['completed_at_utc']}`",
        f"- Today (ICT): `{report['today_ict']}` | delay: `{report['delay_seconds']}s` | timeout: `{report['timeout_seconds']}s`",
        f"- `/products/filter`: HTTP `{report['filter_http_status']}` | total products mapped: `{report['filter_total_products']}` | error: `{report['filter_error']}`",
        "",
        "## 2.2 Thí nghiệm G1 (biến thể tham số `/product/get-nav-history`)",
        "",
        "| Fund | Asset | Detail NAV | Variant | HTTP | API status | Valid rows | Min date | Max date | Last NAV | > 2025-10-31? | Error |",
        "|---|---|---:|---|---:|---:|---:|---|---|---:|---|---|",
    ]
    for item in report.get("g1_experiments") or []:
        if not item.get("found_in_filter"):
            lines.append(f"| `{item['fund']}` | — | — | NOT_IN_FILTER | — | — | 0 | — | — | — | False | — |")
            continue
        d_nav = (item.get("detail_meta") or {}).get("nav")
        for vname, res in (item.get("variants") or {}).items():
            lines.append(
                f"| `{item['fund']}` | `{item.get('asset_code')}` | {d_nav if d_nav is not None else '—'} "
                f"| `{vname}` | {res.get('http_status')} | {res.get('api_status')} "
                f"| {res.get('valid_rows', 0)} | {res.get('min_date') or '—'} | {res.get('max_date') or '—'} "
                f"| {res.get('last_nav') if res.get('last_nav') is not None else '—'} "
                f"| `{res.get('after_2025_10_31')}` | {res.get('error') or '—'} |"
            )

    lines.extend([
        "",
        "## 2.3 Kiểm tra 14 quỹ thiếu lịch sử NAV (G2)",
        "",
        "| Fund | Asset | List NAV | `isAllData=1` rows | `isAllData=1` max_date | `isAllData=0 (365d)` rows | `isAllData=0` max_date |",
        "|---|---|---:|---:|---|---:|---|",
    ])
    for item in report.get("g2_missing_funds") or []:
        if not item.get("found_in_filter"):
            lines.append(f"| `{item['fund']}` | — | — | NOT_IN_FILTER | — | — | — |")
            continue
        r1 = item["isAllData_1"]
        r0 = item["isAllData_0_365d"]
        lines.append(
            f"| `{item['fund']}` | `{item.get('asset_code')}` | {item.get('list_nav') if item.get('list_nav') is not None else '—'} "
            f"| {r1.get('valid_rows', 0)} (HTTP {r1.get('http_status')}) | {r1.get('max_date') or '—'} "
            f"| {r0.get('valid_rows', 0)} (HTTP {r0.get('http_status')}) | {r0.get('max_date') or '—'} |"
        )

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    cfg = load_config()
    http_cfg = cfg.get("http") or {}
    default_delay = float(http_cfg.get("delay_seconds", 1.0))
    default_timeout = int(http_cfg.get("timeout_seconds", 30))

    parser = argparse.ArgumentParser(description="Read-only Fmarket NAV history diagnostic for G1/G2.")
    parser.add_argument("--g1-funds", default=",".join(DEFAULT_G1_FUNDS),
                        help="Comma-separated representative funds for G1 parameter experiments")
    parser.add_argument("--g2-funds", default=",".join(DEFAULT_G2_FUNDS),
                        help="Comma-separated funds missing from data/nav.csv for G2 checks")
    parser.add_argument("--delay", type=float, default=default_delay,
                        help=f"Delay between requests in seconds (minimum {default_delay}s from config.toml)")
    parser.add_argument("--timeout", type=int, default=default_timeout,
                        help=f"HTTP timeout in seconds (default {default_timeout}s)")
    parser.add_argument("--markdown-out", type=Path, default=None, help="Optional Markdown report path")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args(argv)

    effective_delay = max(default_delay, float(args.delay))
    g1 = [s.strip().upper() for s in args.g1_funds.split(",") if s.strip()]
    g2 = [s.strip().upper() for s in args.g2_funds.split(",") if s.strip()]

    report = run_fmarket_probe(
        g1_funds=g1,
        g2_funds=g2,
        delay=effective_delay,
        timeout=max(5, int(args.timeout)),
    )
    md = render_markdown(report)
    if args.markdown_out:
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

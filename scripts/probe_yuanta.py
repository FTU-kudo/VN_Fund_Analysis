#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only diagnostic probe for Yuanta YSradar public endpoints.

Implements Stage 1 verification requirements:
  - 1.3: 2x2 matrix {current vnfa UA, browser UA} x {plain GET, challenge-following GET}
         across all endpoints expected by vnfa/yuanta.py and reference endpoints from
         VN_indexes_market_breadth, covering both ysradar.yuanta.com.vn and
         ysradarapi.yuanta.com.vn for list_stock_info.
  - 1.4: Response contract inspection (top-level keys, sample field names & types,
         error/success keys, latest trading date & close price) for representative
         symbols across HOSE, HNX, UPCOM plus VNINDEX.
  - 1.6: ETF ticker availability check on Yuanta history endpoints using an explicit
         list of HOSE-listed ETFs (never inferred from memory).

Safety invariants:
  - Read-only: never writes to data/.
  - Never persists raw HTTP payloads, cookies, Authorization headers, or jskey tokens.
  - Challenge redirects are restricted to HTTPS on allowed Yuanta hosts, carrying jskey=,
    up to MAX_CHALLENGE_HOPS redirects.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vnfa.config import load_config  # noqa: E402

ALLOWED_YUANTA_HOSTS = frozenset({"ysradar.yuanta.com.vn", "ysradarapi.yuanta.com.vn"})
MAX_CHALLENGE_HOPS = 3
_CHALLENGE_RE = re.compile(r"window\.location\.href\s*=\s*[\"']([^\"']+)[\"']")
_JSKEY_RE = re.compile(r"(jskey=)[^&\"'\s]+", re.IGNORECASE)

UA_CURRENT = "Mozilla/5.0 (X11; Linux x86_64) VN-Fund-Research/1.0"
UA_BROWSER = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

# 14 ETFs verified in HOSE 2026 official disclosures (V-DOC, 2026-12-04) + FUEIP100 (status unverified).
DEFAULT_HOSE_ETFS = [
    "E1VFVN30", "FUEDCMID", "FUEFCV50", "FUEKIV30", "FUEKIVFS",
    "FUEKIVND", "FUEMAV30", "FUEMAVND", "FUESSV30", "FUESSV50",
    "FUESSVFL", "FUETCC50", "FUEVFVND", "FUEVN100", "FUEIP100",
]

DEFAULT_CONTRACT_SYMBOLS = ["ACB", "SHS", "ACV"]  # HOSE, HNX, UPCOM


def redact_url(url: str) -> str:
    """Strip sensitive token parameters (such as jskey) from URLs before logging/reporting."""
    if not url:
        return ""
    try:
        parts = urlsplit(url)
        pairs = []
        for k, v in parse_qsl(parts.query, keep_blank_values=True):
            if k.lower() in {"jskey", "token", "key", "apikey", "api_key", "auth", "signature"}:
                pairs.append((k, "REDACTED"))
            else:
                pairs.append((k, v))
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(pairs), ""))
    except ValueError:
        return _JSKEY_RE.sub(r"\1REDACTED", url)


def redact_text(text: str) -> str:
    """Remove jskey query tokens from any free text before writing summaries."""
    return _JSKEY_RE.sub(r"\1REDACTED", str(text))


def extract_challenge_redirect(body: str) -> str | None:
    """Return an allowed HTTPS Yuanta redirect URL carrying jskey=, or None."""
    head = (body or "")[:2000]
    if "jskey=" not in head:
        return None
    match = _CHALLENGE_RE.search(head)
    if not match:
        return None
    target = match.group(1).replace("\\/", "/")
    parsed = urlsplit(target)
    if parsed.scheme != "https" or parsed.netloc not in ALLOWED_YUANTA_HOSTS:
        return None
    if "jskey=" not in parsed.query:
        return None
    return target


def classify_response(
    *,
    http_status: int | None,
    content_type: str,
    text: str,
    json_payload: Any,
    json_ok: bool,
    network_error: str | None = None,
) -> tuple[str, int | None]:
    """Classify one HTTP probe outcome without storing raw payload content."""
    if network_error:
        return "NETWORK_ERROR", None
    if http_status is None:
        return "NETWORK_ERROR", None
    if http_status >= 400:
        return "HTTP_ERROR", None
    if json_ok:
        if isinstance(json_payload, dict) and json_payload.get("success") is False:
            return "JSON_API_FAIL", 0
        if isinstance(json_payload, dict) and json_payload.get("s") not in (None, "ok", "no_data"):
            return "JSON_API_FAIL", 0
        return "JSON_OK", count_json_records(json_payload)
    if extract_challenge_redirect(text) is not None:
        return "CHALLENGE", None
    if "html" in (content_type or "").lower() or "<html" in (text or "")[:500].lower():
        return "HTML_OTHER", None
    return "HTTP_ERROR", None


def count_json_records(payload: Any) -> int:
    """Count primary records across Yuanta response shapes."""
    if isinstance(payload, list):
        return len(payload)
    if not isinstance(payload, dict):
        return 0
    if isinstance(payload.get("bars"), list):
        return len(payload["bars"])
    if isinstance(payload.get("t"), list):
        return len(payload["t"])
    for key in ("response", "data"):
        val = payload.get(key)
        if isinstance(val, list):
            return len(val)
        if isinstance(val, dict):
            if isinstance(val.get("data"), list):
                return len(val["data"])
            if isinstance(val.get("detail"), list):
                return len(val["detail"])
            return 1
    return 1 if payload else 0


def build_endpoint_specs(symbol: str = "ACB", ref_date: date | None = None) -> list[dict[str, Any]]:
    """Return all vnfa/yuanta.py endpoints + VN_indexes_market_breadth reference endpoints."""
    today = ref_date or datetime.now(UTC).date()
    from_30d = (today - timedelta(days=30)).isoformat()
    to_iso = today.isoformat()
    from_epoch = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) - 30 * 86400
    to_epoch = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) + 2 * 86400
    api = "https://ysradarapi.yuanta.com.vn"
    web = "https://ysradar.yuanta.com.vn"

    return [
        # Dual-host comparison for list_stock_info (Section 1.3 requirement)
        {"id": "api_list_stock_info_hsx", "group": "vnfa_universe", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/list_stock_info", "params": {"exchange": "HSX"}},
        {"id": "web_list_stock_info_hsx", "group": "ref_breadth", "host": "ysradar",
         "url": f"{web}/api/v3/market_data/price_board/stock/list_stock_info", "params": {"exchange": "HSX"}},
        {"id": "web_list_index", "group": "ref_breadth", "host": "ysradar",
         "url": f"{web}/api/v3/market_data/price_board/index/list_index", "params": None},
        {"id": "web_tv_history_stock", "group": "ref_breadth", "host": "ysradar",
         "url": f"{web}/v2/tradingview/history",
         "params": {"symbol": symbol, "resolution": "1D", "from": from_epoch, "to": to_epoch, "limit": 100}},
        {"id": "web_tv_history_vnindex", "group": "ref_breadth", "host": "ysradar",
         "url": f"{web}/v2/tradingview/history",
         "params": {"symbol": "VNINDEX", "resolution": "1D", "from": from_epoch, "to": to_epoch, "limit": 100}},
        # vnfa/yuanta.py universe + Page 1-5 endpoints
        {"id": "api_list_stock_by_sector", "group": "vnfa_universe", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/list_stock_by_sector", "params": None},
        {"id": "api_p1_stock_rating_info", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/stock_rating/info/{symbol}", "params": {"lang": "vi"}},
        {"id": "api_p1_profile_info", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/ysw/api/v3/market_data/profile/info", "params": {"stock_code": symbol}},
        {"id": "api_p1_shareholder", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/ysw/api/v3/market_data/profile/shareholder", "params": {"stock_code": symbol}},
        {"id": "api_p1_stock_info", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/stock_info/{symbol}", "params": None},
        {"id": "api_p1_list_stock_info_sym", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/list_stock_info",
         "params": {"stock_list": symbol, "stock_type": "ST"}},
        {"id": "api_p1_list_stock_rating_info", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/list_stock_rating_info",
         "params": {"stock_list": symbol, "stock_type": "ST"}},
        {"id": "api_p1_peers", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/ysw/api/v3/market_data/profile/peers/{symbol}", "params": {"num_peers": 10}},
        {"id": "api_p1_last_bid_offer", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/last_bid_offer/{symbol}", "params": {"odd_lot": "false"}},
        {"id": "api_p1_list_transaction", "group": "vnfa_page1", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/price_board/stock/list_transaction/{symbol}",
         "params": {"limit": 10, "last_auto_id": 0}},
        {"id": "api_p2_price_history", "group": "vnfa_page2", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/market_watch/price_history/{symbol}",
         "params": {"from_date": from_30d, "to_date": to_iso}},
        {"id": "api_p2_price_history_foreign", "group": "vnfa_page2", "host": "ysradarapi",
         "url": f"{api}/api/v3/market_data/market_watch/price_history_foreign/{symbol}",
         "params": {"from_date": from_30d, "to_date": to_iso}},
        {"id": "api_p2_foreign_ngay_gd", "group": "vnfa_page2", "host": "ysradarapi",
         "url": f"{api}/api/v3/foreign_screener/ngay_giao_dich",
         "params": {"from_date": from_30d, "ma_ck": symbol, "to_date": to_iso}},
        {"id": "api_p2_foreign_gtgd", "group": "vnfa_page2", "host": "ysradarapi",
         "url": f"{api}/api/v3/foreign_screener/gtgd_binh_quan_chart",
         "params": {"from_date": from_30d, "ma_ck": symbol, "to_date": to_iso}},
        {"id": "api_p2_foreign_von_hoa", "group": "vnfa_page2", "host": "ysradarapi",
         "url": f"{api}/api/v3/foreign_screener/ty_le_von_hoa_chart",
         "params": {"from_date": from_30d, "icb": "", "ma_ck": symbol, "san": "HOSE", "to_date": to_iso}},
        {"id": "api_p4_fin_cstc", "group": "vnfa_page4", "host": "ysradarapi",
         "url": f"{api}/api/v3/vietstock/financial_statement/report",
         "params": {"lang": "vi", "page_index": 1, "page_size": 5, "report_term_type": 2,
                    "report_type": "CSTC", "stock_code": symbol, "term_code": "Q4",
                    "unit": 1000000, "year_period": today.year}},
        {"id": "api_p4_fin_bctt", "group": "vnfa_page4", "host": "ysradarapi",
         "url": f"{api}/api/v3/vietstock/financial_statement/report",
         "params": {"lang": "vi", "page_index": 1, "page_size": 5, "report_term_type": 2,
                    "report_type": "BCTT", "stock_code": symbol, "term_code": "Q4",
                    "unit": 1000000, "year_period": today.year}},
        {"id": "api_p5_articles", "group": "vnfa_page5", "host": "ysradarapi",
         "url": f"{api}/ysw/api/v3/market_data/article",
         "params": {"from": from_30d, "lang": "vi", "page": 1, "page_size": 10,
                    "stock_code": symbol, "to": to_iso}},
    ]


def make_session(user_agent: str) -> requests.Session:
    sess = requests.Session()
    sess.headers.update({
        "User-Agent": user_agent,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8",
        "Referer": "https://ysradar.yuanta.com.vn/",
        "Origin": "https://ysradar.yuanta.com.vn",
    })
    return sess


def probe_once(
    session: Any,
    url: str,
    params: dict[str, Any] | None,
    *,
    follow_challenge: bool,
    timeout: int,
    delay: float,
) -> tuple[dict[str, Any], Any]:
    """Execute one probe request and return (sanitized_summary, parsed_json_or_None)."""
    if delay > 0:
        time.sleep(delay)
    hops = 0
    try:
        resp = session.get(url, params=params, timeout=timeout)
        while follow_challenge and resp.status_code == 200 and hops < MAX_CHALLENGE_HOPS:
            target = extract_challenge_redirect(resp.text)
            if not target:
                break
            hops += 1
            if delay > 0:
                time.sleep(min(delay, 0.5))
            resp = session.get(target, timeout=timeout)
    except requests.RequestException as exc:
        return {
            "http_status": None,
            "content_type": "",
            "bytes": 0,
            "classification": "NETWORK_ERROR",
            "records": None,
            "challenge_hops": hops,
            "error": type(exc).__name__,
        }, None

    content_type = (resp.headers.get("content-type") or "").split(";")[0].strip()
    raw_bytes = len(resp.content or b"")
    json_payload = None
    json_ok = False
    try:
        json_payload = resp.json()
        json_ok = True
    except ValueError:
        json_ok = False

    cls, rec_cnt = classify_response(
        http_status=resp.status_code,
        content_type=content_type,
        text=resp.text or "",
        json_payload=json_payload,
        json_ok=json_ok,
    )
    summary = {
        "http_status": resp.status_code,
        "content_type": content_type,
        "bytes": raw_bytes,
        "classification": cls,
        "records": rec_cnt,
        "challenge_hops": hops,
        "error": None,
    }
    return summary, (json_payload if json_ok else None)


def summarize_contract(payload: Any) -> dict[str, Any]:
    """Extract sanitized schema contract (keys, types, error flags) without raw body dumps."""
    if isinstance(payload, list):
        sample_keys = sorted(payload[0].keys())[:25] if payload and isinstance(payload[0], dict) else []
        return {"root_type": "list", "length": len(payload), "sample_keys": sample_keys}
    if not isinstance(payload, dict):
        return {"root_type": type(payload).__name__}

    out: dict[str, Any] = {
        "root_type": "dict",
        "top_keys": sorted(payload.keys()),
        "success": payload.get("success"),
        "error_code": payload.get("error_code", payload.get("errorCode")),
        "status_s": payload.get("s"),
    }
    # Inspect primary item fields and types
    sample: Any = None
    for k in ("bars", "response", "data"):
        v = payload.get(k)
        if isinstance(v, list) and v:
            sample = v[0]
            out["data_container"] = f"{k}[{len(v)}]"
            break
        if isinstance(v, dict):
            out["data_container"] = f"{k}(dict)"
            out["nested_keys"] = sorted(v.keys())[:20]
            if isinstance(v.get("data"), list) and v["data"]:
                sample = v["data"][0]
            break
    if isinstance(sample, dict):
        out["sample_field_types"] = {k: type(v).__name__ for k, v in list(sample.items())[:25]}
    return out


def extract_price_sample(payload: Any) -> dict[str, Any]:
    """Extract latest trading date and close price from either TradingView or market_watch history."""
    if not isinstance(payload, dict):
        return {"records": 0}
    if isinstance(payload.get("bars"), list) and payload["bars"]:
        bars = payload["bars"]
        first_t = bars[0].get("t")
        last_b = bars[-1]
        last_t = last_b.get("t")
        min_d = datetime.fromtimestamp(int(first_t), tz=UTC).date().isoformat() if first_t else None
        max_d = datetime.fromtimestamp(int(last_t), tz=UTC).date().isoformat() if last_t else None
        return {
            "records": len(bars),
            "min_date": min_d,
            "max_date": max_d,
            "last_close": last_b.get("c"),
            "last_vol": last_b.get("v"),
            "last_t": last_t,
        }
    if isinstance(payload.get("t"), list) and payload["t"]:
        ts = payload["t"]
        cs = payload.get("c") or []
        vs = payload.get("v") or []
        return {
            "records": len(ts),
            "min_date": datetime.fromtimestamp(int(ts[0]), tz=UTC).date().isoformat(),
            "max_date": datetime.fromtimestamp(int(ts[-1]), tz=UTC).date().isoformat(),
            "last_close": cs[-1] if cs else None,
            "last_vol": vs[-1] if vs else None,
            "last_t": ts[-1],
        }
    rows = payload.get("response") or payload.get("data")
    if isinstance(rows, list) and rows and isinstance(rows[0], dict):
        dates = [str(r.get("TradingDate") or "")[:10] for r in rows if r.get("TradingDate")]
        latest = max(rows, key=lambda r: str(r.get("TradingDate") or ""))
        return {
            "records": len(rows),
            "min_date": min(dates) if dates else None,
            "max_date": max(dates) if dates else None,
            "last_close": latest.get("Close"),
            "last_vol": latest.get("Volume"),
        }
    return {"records": 0}


def run_probe(
    *,
    matrix_symbol: str,
    contract_symbols: list[str],
    etf_symbols: list[str],
    delay: float,
    timeout: int,
    skip_matrix: bool = False,
    skip_etf: bool = False,
    session_factory: Any = make_session,
) -> dict[str, Any]:
    """Run Sections 1.3 (matrix), 1.4 (contract), and 1.6 (ETF) probes."""
    started_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    specs = build_endpoint_specs(symbol=matrix_symbol)

    modes = [
        ("ua_current_plain", UA_CURRENT, False),
        ("ua_current_challenge", UA_CURRENT, True),
        ("ua_browser_plain", UA_BROWSER, False),
        ("ua_browser_challenge", UA_BROWSER, True),
    ]

    matrix_rows: list[dict[str, Any]] = []
    if not skip_matrix:
        sessions = {name: session_factory(ua) for name, ua, _ in modes}
        for spec in specs:
            row: dict[str, Any] = {
                "id": spec["id"],
                "group": spec["group"],
                "host": spec["host"],
                "path": urlsplit(spec["url"]).path,
                "results": {},
            }
            for mode_name, _ua, follow in modes:
                summary, _payload = probe_once(
                    sessions[mode_name],
                    spec["url"],
                    spec["params"],
                    follow_challenge=follow,
                    timeout=timeout,
                    delay=delay,
                )
                row["results"][mode_name] = summary
            matrix_rows.append(row)

    # Section 1.4: contract & unit check on 3 exchange reps + VNINDEX using browser + challenge
    best_sess = session_factory(UA_BROWSER)
    today = datetime.now(UTC).date()
    from_30d = (today - timedelta(days=30)).isoformat()
    to_iso = today.isoformat()
    from_epoch = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) - 30 * 86400
    to_epoch = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) + 2 * 86400

    contract_rows: list[dict[str, Any]] = []
    for sym in [*contract_symbols, "VNINDEX"]:
        tv_summary, tv_payload = probe_once(
            best_sess,
            "https://ysradar.yuanta.com.vn/v2/tradingview/history",
            {"symbol": sym, "resolution": "1D", "from": from_epoch, "to": to_epoch, "limit": 100},
            follow_challenge=True,
            timeout=timeout,
            delay=delay,
        )
        mw_summary = None
        mw_payload = None
        if sym != "VNINDEX":
            mw_summary, mw_payload = probe_once(
                best_sess,
                f"https://ysradarapi.yuanta.com.vn/api/v3/market_data/market_watch/price_history/{sym}",
                {"from_date": from_30d, "to_date": to_iso},
                follow_challenge=True,
                timeout=timeout,
                delay=delay,
            )
        contract_rows.append({
            "symbol": sym,
            "tv_history": {
                "probe": tv_summary,
                "contract": summarize_contract(tv_payload) if tv_payload is not None else None,
                "price_sample": extract_price_sample(tv_payload) if tv_payload is not None else None,
            },
            "mw_price_history": None if mw_summary is None else {
                "probe": mw_summary,
                "contract": summarize_contract(mw_payload) if mw_payload is not None else None,
                "price_sample": extract_price_sample(mw_payload) if mw_payload is not None else None,
            },
        })

    # Section 1.6: ETF availability on both TradingView history and market_watch price_history
    etf_rows: list[dict[str, Any]] = []
    if not skip_etf:
        for etf in etf_symbols:
            tv_sum, tv_pay = probe_once(
                best_sess,
                "https://ysradar.yuanta.com.vn/v2/tradingview/history",
                {"symbol": etf, "resolution": "1D", "from": from_epoch, "to": to_epoch, "limit": 100},
                follow_challenge=True,
                timeout=timeout,
                delay=delay,
            )
            mw_sum, mw_pay = probe_once(
                best_sess,
                f"https://ysradarapi.yuanta.com.vn/api/v3/market_data/market_watch/price_history/{etf}",
                {"from_date": from_30d, "to_date": to_iso},
                follow_challenge=True,
                timeout=timeout,
                delay=delay,
            )
            etf_rows.append({
                "symbol": etf,
                "tv_history": {
                    "classification": tv_sum["classification"],
                    "http_status": tv_sum["http_status"],
                    "hops": tv_sum["challenge_hops"],
                    **extract_price_sample(tv_pay),
                },
                "mw_price_history": {
                    "classification": mw_sum["classification"],
                    "http_status": mw_sum["http_status"],
                    "hops": mw_sum["challenge_hops"],
                    **extract_price_sample(mw_pay),
                },
            })

    return {
        "started_at_utc": started_at,
        "completed_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "matrix_symbol": matrix_symbol,
        "delay_seconds": delay,
        "timeout_seconds": timeout,
        "matrix": matrix_rows,
        "contracts": contract_rows,
        "etfs": etf_rows,
    }


def _fmt_cell(res: dict[str, Any]) -> str:
    st = res.get("http_status")
    st_s = str(st) if st is not None else "ERR"
    cls = res.get("classification", "?")
    rec = res.get("records")
    rec_s = f" n={rec}" if rec is not None else ""
    hops = res.get("challenge_hops") or 0
    hop_s = f" h={hops}" if hops else ""
    return f"{cls} ({st_s}, {res.get('bytes', 0)}B{rec_s}{hop_s})"


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Yuanta YSradar Endpoint Probe Report (Sanitized)",
        "",
        f"- Started (UTC): `{report['started_at_utc']}`",
        f"- Completed (UTC): `{report['completed_at_utc']}`",
        f"- Matrix symbol: `{report['matrix_symbol']}` | delay: `{report['delay_seconds']}s` | timeout: `{report['timeout_seconds']}s`",
        "- Sanitization: no raw payloads, cookies, or `jskey` tokens stored.",
        "",
        "## 1.3 Ma trận 4 tổ hợp (UA hiện tại vs UA trình duyệt × GET thuần vs theo challenge)",
        "",
        "| Endpoint ID | Host | Path | UA hiện tại + GET thuần | UA hiện tại + Challenge | UA trình duyệt + GET thuần | UA trình duyệt + Challenge |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in report.get("matrix") or []:
        r = row["results"]
        lines.append(
            f"| `{row['id']}` | `{row['host']}` | `{row['path']}` "
            f"| {_fmt_cell(r['ua_current_plain'])} "
            f"| {_fmt_cell(r['ua_current_challenge'])} "
            f"| {_fmt_cell(r['ua_browser_plain'])} "
            f"| {_fmt_cell(r['ua_browser_challenge'])} |"
        )

    lines.extend([
        "",
        "## 1.4 Contract & mẫu giá (3 sàn + VNINDEX)",
        "",
        "| Symbol | Endpoint | Classification | Top keys | Records | Min date | Max date | Last close | Last vol |",
        "|---|---|---|---|---:|---|---|---:|---:|",
    ])
    for item in report.get("contracts") or []:
        for ep_name in ("tv_history", "mw_price_history"):
            blk = item.get(ep_name)
            if not blk:
                continue
            pr = blk["probe"]
            ct = blk.get("contract") or {}
            ps = blk.get("price_sample") or {}
            top_k = ",".join(ct.get("top_keys") or [])[:45]
            lines.append(
                f"| `{item['symbol']}` | `{ep_name}` | `{pr['classification']}` ({pr['http_status']}) "
                f"| `{top_k}` | {ps.get('records', 0)} | {ps.get('min_date') or '—'} "
                f"| {ps.get('max_date') or '—'} | {ps.get('last_close') if ps.get('last_close') is not None else '—'} "
                f"| {ps.get('last_vol') if ps.get('last_vol') is not None else '—'} |"
            )

    if report.get("etfs"):
        lines.extend([
            "",
            "## 1.6 Kiểm tra mã ETF HOSE trên Yuanta",
            "",
            "| ETF | TV history (`ysradar`) | TV records | TV max_date | TV last_close | MW price_history (`ysradarapi`) | MW records | MW max_date | MW last_close |",
            "|---|---|---:|---|---:|---|---:|---|---:|",
        ])
        for e in report["etfs"]:
            tv = e["tv_history"]
            mw = e["mw_price_history"]
            lines.append(
                f"| `{e['symbol']}` | `{tv['classification']}` ({tv['http_status']}) | {tv.get('records', 0)} "
                f"| {tv.get('max_date') or '—'} | {tv.get('last_close') if tv.get('last_close') is not None else '—'} "
                f"| `{mw['classification']}` ({mw['http_status']}) | {mw.get('records', 0)} "
                f"| {mw.get('max_date') or '—'} | {mw.get('last_close') if mw.get('last_close') is not None else '—'} |"
            )

    return redact_text("\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    cfg = load_config()
    http_cfg = cfg.get("http") or {}
    default_delay = float(http_cfg.get("delay_seconds", 1.0))
    default_timeout = int(http_cfg.get("timeout_seconds", 30))

    parser = argparse.ArgumentParser(description="Sanitized read-only probe for Yuanta YSradar endpoints.")
    parser.add_argument("--symbol", default="ACB", help="Primary stock symbol for 2x2 matrix (default: ACB)")
    parser.add_argument("--contract-symbols", default=",".join(DEFAULT_CONTRACT_SYMBOLS),
                        help="Comma-separated symbols across 3 exchanges for contract check")
    parser.add_argument("--etfs", default=",".join(DEFAULT_HOSE_ETFS),
                        help="Comma-separated ETF tickers to test on history endpoints")
    parser.add_argument("--delay", type=float, default=default_delay,
                        help=f"Delay between requests in seconds (minimum {default_delay}s from config.toml)")
    parser.add_argument("--timeout", type=int, default=default_timeout,
                        help=f"HTTP timeout in seconds (default {default_timeout}s)")
    parser.add_argument("--skip-matrix", action="store_true", help="Skip 2x2 endpoint matrix")
    parser.add_argument("--skip-etf", action="store_true", help="Skip ETF availability probe")
    parser.add_argument("--markdown-out", type=Path, default=None, help="Optional Markdown report path")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args(argv)

    effective_delay = max(default_delay, float(args.delay))
    contract_syms = [s.strip().upper() for s in args.contract_symbols.split(",") if s.strip()]
    etf_syms = [s.strip().upper() for s in args.etfs.split(",") if s.strip()]

    report = run_probe(
        matrix_symbol=args.symbol.strip().upper() or "ACB",
        contract_symbols=contract_syms,
        etf_symbols=etf_syms,
        delay=effective_delay,
        timeout=max(5, int(args.timeout)),
        skip_matrix=args.skip_matrix,
        skip_etf=args.skip_etf,
    )
    md = render_markdown(report)
    if args.markdown_out:
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_out.write_text(md, encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(redact_text(json.dumps(report, ensure_ascii=False, indent=2)), encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""Offline unit tests for sanitized Yuanta and Fmarket diagnostic probes."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import requests

from scripts import probe_fmarket_nav as fp
from scripts import probe_yuanta as yp


class FakeResponse:
    def __init__(
        self,
        *,
        status_code: int = 200,
        text: str = "",
        json_payload: Any = None,
        content_type: str = "application/json",
    ) -> None:
        self.status_code = status_code
        self._json = json_payload
        if json_payload is not None and not text:
            text = json.dumps(json_payload)
        self.text = text
        self.content = text.encode("utf-8")
        self.headers = {"content-type": content_type}

    def json(self) -> Any:
        if self._json is None:
            raise ValueError("not json")
        return self._json


class FakeSession:
    def __init__(self, handler) -> None:
        self.handler = handler
        self.calls: list[tuple[str, str, dict | None, dict | None]] = []

    def get(self, url: str, params: dict | None = None, timeout: int | None = None) -> FakeResponse:
        self.calls.append(("GET", url, params, None))
        return self.handler("GET", url, params, None)

    def request(self, method: str, url: str, json: dict | None = None, timeout: int | None = None) -> FakeResponse:
        self.calls.append((method, url, None, json))
        return self.handler(method, url, None, json)


def test_challenge_redirect_validation_and_redaction():
    good_html = (
        '<html><script>window.location.href='
        '"https://ysradar.yuanta.com.vn/api/v3/market_data/price_board/index/list_index?jskey=SECRET123%2B"</script></html>'
    )
    target = yp.extract_challenge_redirect(good_html)
    assert target is not None and "jskey=SECRET123%2B" in target
    redacted = yp.redact_url(target)
    assert "SECRET123" not in redacted
    assert "jskey=REDACTED" in redacted

    # Reject non-Yuanta host, http scheme, or missing jskey
    assert yp.extract_challenge_redirect(good_html.replace("ysradar.yuanta.com.vn", "evil.example.com")) is None
    assert yp.extract_challenge_redirect(good_html.replace("https://", "http://")) is None
    assert yp.extract_challenge_redirect(good_html.replace("jskey=SECRET123%2B", "foo=bar")) is None


def test_yuanta_probe_matrix_challenge_and_redaction():
    challenge_html = (
        '<html><script>window.location.href='
        '"https://ysradarapi.yuanta.com.vn/api/v3/test?jskey=TOPSECRETTOKEN999"</script></html>'
    )

    def handler(_method, url, params, _body):
        if "jskey=" not in url and "ysradarapi.yuanta.com.vn" in url:
            return FakeResponse(status_code=200, text=challenge_html, content_type="text/html")
        if "/v2/tradingview/history" in url:
            sym = (params or {}).get("symbol", "")
            if sym == "FUEIP100":
                return FakeResponse(status_code=200, json_payload={"s": "no_data"})
            return FakeResponse(
                status_code=200,
                json_payload={"s": "ok", "bars": [{"t": 1764720000, "o": 25.0, "h": 25.5, "l": 24.8, "c": 25.2, "v": 100000}]},
            )
        if "/price_history/" in url:
            return FakeResponse(
                status_code=200,
                json_payload={"success": True, "response": [{"TradingDate": "2026-12-03T00:00:00", "Close": 25.2, "Volume": 100000}]},
            )
        return FakeResponse(status_code=200, json_payload={"success": True, "response": [{"StockCode": "ACB"}]})

    report = yp.run_probe(
        matrix_symbol="ACB",
        contract_symbols=["ACB"],
        etf_symbols=["E1VFVN30", "FUEIP100"],
        delay=0.0,
        timeout=5,
        session_factory=lambda _ua: FakeSession(handler),
    )

    # Check dual-host list_stock_info presence and challenge classification
    by_id = {row["id"]: row for row in report["matrix"]}
    assert "api_list_stock_info_hsx" in by_id
    assert "web_list_stock_info_hsx" in by_id
    assert by_id["api_list_stock_info_hsx"]["results"]["ua_current_plain"]["classification"] == "CHALLENGE"
    assert by_id["api_list_stock_info_hsx"]["results"]["ua_current_challenge"]["classification"] == "JSON_OK"
    assert by_id["api_list_stock_info_hsx"]["results"]["ua_current_challenge"]["challenge_hops"] == 1

    # ETF check distinguishes available vs no_data
    etfs = {row["symbol"]: row for row in report["etfs"]}
    assert etfs["E1VFVN30"]["tv_history"]["records"] == 1
    assert etfs["FUEIP100"]["tv_history"]["records"] == 0

    # Rendered Markdown must never leak jskey token
    md = yp.render_markdown(report)
    assert "TOPSECRETTOKEN999" not in md
    assert "api_list_stock_info_hsx" in md
    assert "E1VFVN30" in md


def test_yuanta_probe_network_and_api_fail_classification():
    def err_handler(_method, _url, _params, _body):
        raise requests.ConnectionError("boom")

    sess = FakeSession(err_handler)
    summary, payload = yp.probe_once(sess, "https://ysradar.yuanta.com.vn/test", None,
                                     follow_challenge=True, timeout=5, delay=0.0)
    assert summary["classification"] == "NETWORK_ERROR"
    assert payload is None

    cls, rec = yp.classify_response(
        http_status=200, content_type="application/json", text='{"success":false}',
        json_payload={"success": False, "error_code": 400}, json_ok=True,
    )
    assert cls == "JSON_API_FAIL" and rec == 0


def test_fmarket_probe_g1_variants_and_g2():
    def handler(method, url, _params, body):
        if url.endswith("/products/filter"):
            return FakeResponse(json_payload={
                "status": 200,
                "data": {"rows": [
                    {"id": 11, "code": "SSISCA", "nav": 39409.52, "dataFundAssetType": {"code": "STOCK"}},
                    {"id": 99, "code": "ABEF", "nav": 10200.0, "dataFundAssetType": {"code": "STOCK"}},
                ]},
            })
        if url.endswith("/products/11"):
            return FakeResponse(json_payload={
                "status": 200,
                "data": {"id": 11, "code": "SSISCA", "nav": 39409.52, "firstIssueAt": 1411689600000},
            })
        if url.endswith("/product/get-nav-history"):
            pid = (body or {}).get("productId")
            if pid == 99:
                return FakeResponse(json_payload={"status": 200, "data": []})
            if (body or {}).get("isAllData") == 0:
                return FakeResponse(json_payload={
                    "status": 200,
                    "data": [{"navDate": "2025-10-31", "nav": 46156.97}, {"navDate": "2026-12-03", "nav": 39557.22}],
                })
            return FakeResponse(json_payload={
                "status": 200,
                "data": [{"navDate": "2025-10-31", "nav": 46156.97}],
            })
        return FakeResponse(status_code=404, text="not found", content_type="text/plain")

    report = fp.run_fmarket_probe(
        g1_funds=["SSISCA"],
        g2_funds=["ABEF"],
        delay=0.0,
        timeout=5,
        session=FakeSession(handler),
        today_iso="2026-12-04",
    )
    assert report["filter_total_products"] == 2
    g1 = report["g1_experiments"][0]
    assert g1["variants"]["v1_current_isAllData_1"]["after_2025_10_31"] is False
    assert g1["variants"]["v2_isAllData_0_from_ref"]["after_2025_10_31"] is True
    assert g1["variants"]["v2_isAllData_0_from_ref"]["max_date"] == "2026-12-03"
    g2 = report["g2_missing_funds"][0]
    assert g2["isAllData_1"]["valid_rows"] == 0
    md = fp.render_markdown(report)
    assert "SSISCA" in md and "ABEF" in md


def test_probe_workflows_pin_actions_by_sha():
    wf_dir = Path(".github/workflows")
    for name in ("yuanta_probe.yml", "fmarket_probe.yml"):
        text = (wf_dir / name).read_text(encoding="utf-8")
        assert "timeout-minutes:" in text
        assert "concurrency:" in text
        assert "permissions:" in text
        uses = re.findall(r"uses:\s*([^\s#]+)", text)
        assert uses, f"{name} must declare actions"
        for ref in uses:
            assert re.search(r"@[0-9a-f]{40}$", ref), f"{name} action not pinned to 40-char SHA: {ref}"

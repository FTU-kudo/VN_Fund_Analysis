"""Offline scanner safety and Yuanta five-quarter pagination regressions."""
from pathlib import Path

import pandas as pd
import pytest

from scripts import scan_yuanta_universe as scanner
from vnfa.yuanta import YuantaClient


class FakeClient:
    source_events = []


def result(symbol):
    financial = pd.DataFrame([
        {"symbol": symbol, "period": "2010_Q1", "report_component": "Income", "field_name": "Profit", "value": 10.0},
        {"symbol": symbol, "period": "2025_Q1", "report_component": "Income", "field_name": "Profit", "value": 11.0},
    ])
    return {
        "symbol": symbol, "scanned_at": "2026-01-01T00:00:00Z",
        "master": {"symbol": symbol, "exchange": "HOSE"}, "taxonomy": {},
        "overview": {"profile_info": {"name": "Example"}, "_errors": {}},
        "daily_df": pd.DataFrame([
            {"symbol": symbol, "trading_date": "2010-01-04", "close": 5.0, "foreign_buy_vol": None},
            {"symbol": symbol, "trading_date": "2025-01-03", "close": 8.0, "foreign_buy_vol": 3.0},
        ]),
        "foreign_charts": {"flow": [{"date": "2025-01-03", "value": 3.0}]},
        "trading_errors": {}, "cstc_df": financial.copy(), "bctt_df": financial.copy(),
        "financial_errors": {}, "articles": [{"article_id": "1", "title": "News", "published_date": "2025-01-01"}],
        "events_error": None, "correlation_input": {"symbol": symbol},
    }


def setup_prior(tmp_path):
    data = tmp_path / "lake"
    checkpoint = scanner.save_ticker_checkpoint(result("AAA"), data / "checkpoints")
    static = tmp_path / "static"; static.mkdir()
    (static / "universe.json").write_text("original static", encoding="utf-8")
    return data, checkpoint, static


@pytest.mark.parametrize("failure", [
    "endpoint_error", "financial_empty", "financial_missing_period", "financial_revision",
    "chart_empty", "chart_truncated", "events_empty", "daily_empty", "daily_revision",
    "overview_empty", "master_missing", "exchange_changed", "partial_scope", "intraday_off",
])
def test_rejected_refresh_preserves_prior_bytes_and_static(tmp_path, monkeypatch, failure):
    data, checkpoint, static = setup_prior(tmp_path)
    before = checkpoint.read_bytes()
    item = result("AAA")
    if failure == "endpoint_error": item["trading_errors"] = {"price_history": "HTTPError"}
    if failure == "financial_empty": item["cstc_df"] = item["cstc_df"].iloc[:0]
    if failure == "financial_missing_period": item["cstc_df"] = item["cstc_df"].iloc[1:]
    if failure == "financial_revision": item["bctt_df"].loc[0, "value"] = 99.0
    if failure == "chart_empty": item["foreign_charts"]["flow"] = []
    if failure == "chart_truncated": item["foreign_charts"]["flow"] = [{"date": "2026-01-01", "value": 4}]
    if failure == "events_empty": item["articles"] = []
    if failure == "daily_empty": item["daily_df"] = item["daily_df"].iloc[:0]
    if failure == "daily_revision": item["daily_df"].loc[0, "close"] = 6.0
    if failure == "overview_empty": item["overview"]["profile_info"] = None
    if failure == "master_missing": item["master"]["exchange"] = None
    if failure == "exchange_changed": item["master"]["exchange"] = "HNX"
    monkeypatch.setattr(scanner, "scan_single_ticker", lambda *a, **kw: item)
    monkeypatch.setattr(scanner, "materialize_lake_and_static_bundles", lambda *a, **kw: pytest.fail("must not publish partial batch"))
    output = scanner.run_scan(tickers=["AAA"], incremental=True, data_dir=data, static_dir=static,
                              modules={"trading"} if failure == "partial_scope" else None,
                              include_intraday=failure != "intraday_off", client=FakeClient())
    assert output["scanned_failed"] == ["AAA"] and output["status"] == "incomplete"
    assert checkpoint.read_bytes() == before
    assert (static / "universe.json").read_text() == "original static"
    assert not list(data.glob(".yuanta-pending-*"))


def test_batch_is_not_committed_if_one_symbol_fails(tmp_path, monkeypatch):
    data, checkpoint, static = setup_prior(tmp_path)
    original = checkpoint.read_bytes()
    good, bad = result("AAA"), result("BBB")
    bad["financial_errors"] = {"CSTC": "HTTPError"}
    monkeypatch.setattr(scanner, "scan_single_ticker", lambda client, seed, **kw: good if seed["symbol"] == "AAA" else bad)
    output = scanner.run_scan(tickers=["AAA", "BBB"], workers=2, incremental=True,
                              data_dir=data, static_dir=static, client=FakeClient())
    assert output["scanned_ok"] == 1 and output["scanned_failed"] == ["BBB"]
    assert checkpoint.read_bytes() == original
    assert not (data / "checkpoints" / "BBB.json.gz").exists()
    assert (static / "universe.json").read_text() == "original static"


def test_incremental_uses_checkpoint_date_and_preserves_old_price_when_foreign_only(tmp_path, monkeypatch):
    data, checkpoint, static = setup_prior(tmp_path)
    updated = result("AAA")
    updated["daily_df"] = pd.DataFrame([
        {"symbol": "AAA", "trading_date": "2025-01-03", "close": None, "foreign_buy_vol": 3.0},
        {"symbol": "AAA", "trading_date": "2026-01-01", "close": 9.0, "foreign_buy_vol": None},
    ])
    captured = {}
    def fake_scan(client, seed, **kwargs):
        captured.update(kwargs)
        return updated
    monkeypatch.setattr(scanner, "scan_single_ticker", fake_scan)
    monkeypatch.setattr(scanner, "materialize_lake_and_static_bundles", lambda *a, **kw: {})
    output = scanner.run_scan(tickers=["AAA"], incremental=True, data_dir=data, static_dir=static, client=FakeClient())
    assert not output["scanned_failed"]
    assert captured["cached_last_trading_date"] == "2025-01-03"
    assert captured["foreign_from_date"] == "2010-01-01"
    rows = scanner.load_ticker_checkpoint(checkpoint)["daily_records"]
    assert [r["trading_date"] for r in rows] == ["2010-01-04", "2025-01-03", "2026-01-01"]
    assert rows[1]["close"] == 8.0 and rows[0]["foreign_buy_vol"] is None


def test_fixed_five_quarter_windows_walk_each_anchor_without_gaps(monkeypatch):
    client = YuantaClient(delay=0)
    requests = []
    def get(path, *, params, symbol):
        anchor = params["year_period"] * 4 + int(params["term_code"][1]) - 1
        requests.append((params["year_period"], params["term_code"], params["page_index"]))
        periods = [divmod(anchor - n, 4) for n in range(5)]
        titles = [{"year_period": y, "term_code": f"Q{q+1}"} for y, q in periods]
        return {"success": True, "response": {"title": {"data": titles}, "detail": [
            {"report_component_name": "Income", "data": [{"field_name": "Profit", "value": [1] * 5}]}]}}
    monkeypatch.setattr(client, "get_json", get)
    frame = client.fetch_full_financial_report("AAA", start_year=2010, end_year=2012)
    assert set(frame.period) == {f"{y}_Q{q}" for y in range(2010, 2013) for q in range(1, 5)}
    assert (2011, "Q3", 1) in requests
    assert (2010, "Q2", 1) in requests


def test_provider_declared_failure_is_not_empty_success():
    class Response:
        status_code = 200
        content = b'{}'
        def raise_for_status(self): pass
        def json(self): return {"success": False, "response": [], "message": "secret-payload"}
    class Session:
        def get(self, *args, **kwargs): return Response()
    client = YuantaClient(session=Session(), retries=1, delay=0)
    with pytest.raises(ValueError, match="Provider reported failure"):
        client.get_json("/test")
    assert client.source_events[0]["status"] != "empty_response"
    assert "secret-payload" not in str(client.source_events)


def test_empty_exchange_universe_fails_closed(monkeypatch):
    client = YuantaClient(delay=0)
    monkeypatch.setattr(client, "list_stocks_by_sector", lambda: [])
    monkeypatch.setattr(client, "list_exchange_stocks", lambda exchange: [])
    with pytest.raises(ValueError, match="universe response is empty"):
        client.discover_universe()


def test_workflow_prevents_partial_or_failed_scans_from_publication():
    text = Path('.github/workflows/yuanta_scan.yml').read_text(encoding='utf-8')
    save = text.split('- name: Save updated Yuanta checkpoints and static bundles to Actions cache', 1)[1].split('- name:', 1)[0]
    assert "if: success() && steps.publish_scope.outputs.publishable == 'true'" in save
    assert "needs.scan.outputs.publishable == 'true'" in text
    assert 'is_publishable_scope(' in text
    assert '"--no-resume"' in text
    assert 'steps.restore_lake.outputs.cache-matched-key' in text
    assert 'Incremental refresh requires a restored checkpoint cache' in text
    assert 'BASELINE_KEY' in text


def test_restored_baseline_requires_all_checkpoint_and_static_files(tmp_path):
    data, checkpoint, static = setup_prior(tmp_path)
    (static / 'universe.json').write_text('{"count":1,"stocks":[{"symbol":"AAA"}]}')
    (static / 'stocks').mkdir()
    bundle = static / 'stocks' / 'AAA.json.gz'; bundle.write_bytes(b'not-empty')
    assert scanner.validate_cached_baseline(data / 'checkpoints', static) == 1
    checkpoint.unlink()
    with pytest.raises(ValueError, match='missing a checkpoint'):
        scanner.validate_cached_baseline(data / 'checkpoints', static)


def test_snapshot_missing_nested_field_is_rejected(tmp_path, monkeypatch):
    data, checkpoint, static = setup_prior(tmp_path)
    original = checkpoint.read_bytes()
    item = result('AAA'); item['overview']['profile_info'] = {'different': 'value'}
    monkeypatch.setattr(scanner, 'scan_single_ticker', lambda *a, **kw: item)
    output = scanner.run_scan(tickers=['AAA'], incremental=True, data_dir=data, static_dir=static, client=FakeClient())
    assert output['scanned_failed'] == ['AAA']
    assert checkpoint.read_bytes() == original


@pytest.mark.parametrize("field,value", [
    ("tickers", "AAA"), ("limit", "1"), ("limit", "bad"), ("from_year", "2011"),
    ("no_intraday", "true"), ("no_intraday", "invalid"), ("baseline_key", ""), ("exchanges", "HOSE,HNX"),
])
def test_shared_publication_requires_full_scope_and_baseline(field, value):
    kwargs = dict(exchanges="HOSE,HNX,UPCOM", tickers="", limit="0", from_year="2010",
                  no_intraday="false", baseline_key="some-restored-key")
    assert scanner.is_publishable_scope(**kwargs)
    kwargs[field] = value
    assert not scanner.is_publishable_scope(**kwargs)

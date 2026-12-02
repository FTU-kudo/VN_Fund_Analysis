# -*- coding: utf-8 -*-
"""Test offline cho vnfa.analytics - dùng dữ liệu tổng hợp, không phụ thuộc archive thật đang lớn dần."""
import math

import numpy as np
import pandas as pd
import pytest

from vnfa.analytics import flows as F
from vnfa.analytics import performance as PF
from vnfa.analytics import portfolio as P
from vnfa.analytics.eligibility import Policy, build_eligibility
from vnfa.analytics.loader import Archive, latest_disclosure
from vnfa import market


def _nav(days=400, mu=0.0004, sig=0.01, seed=1, start="2024-01-01", step=1):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=days, freq=f"{step}D")
    r = rng.normal(mu * step, sig * math.sqrt(step), days)
    return pd.Series(100 * np.exp(np.cumsum(r)), index=idx)


def test_vol_unbiased_for_irregular_sampling():
    daily = _nav(3000, sig=0.01, seed=3)
    weekly = daily.iloc[::7]
    v1 = PF.perf_metrics(daily)["ann_vol"]
    v2 = PF.perf_metrics(weekly)["ann_vol"]
    assert abs(v1 - 0.01 * math.sqrt(365.25)) < 0.02
    assert abs(v2 - v1) / v1 < 0.1          # lấy mẫu thưa không làm lệch vol


def test_short_window_not_annualized():
    m = PF.perf_metrics(_nav(40))
    assert m["status"] == "short_window_not_annualized"
    assert math.isnan(m["ann_return"]) and math.isnan(m["sharpe"]) and not math.isnan(m["total_return"])


def test_insufficient_obs_returns_nan_not_zero():
    m = PF.perf_metrics(_nav(5))
    assert m["status"] == "insufficient" and math.isnan(m["total_return"])


def test_max_drawdown_exact():
    s = pd.Series([100, 120, 90, 110, 130, 104.0], index=pd.date_range("2025-01-01", periods=6, freq="10D"))
    m = PF.perf_metrics(s, min_obs=3, min_span_days=10)
    assert m["max_drawdown"] == pytest.approx(90 / 120 - 1)
    assert m["current_drawdown"] == pytest.approx(104 / 130 - 1)


def test_collapse_unchanged_removes_weekend_repeats():
    idx = pd.date_range("2026-01-01", periods=6)
    s = pd.Series([10, 10, 10, 11, 11, 12.0], index=idx)
    assert list(PF.collapse_unchanged(s).values) == [10, 11, 12]


def test_trailing_return_requires_anchor_within_tolerance():
    s = _nav(500)
    assert not math.isnan(PF.trailing_returns(s)["ret_1Y"])
    sparse = s.iloc[[0, -1]]                # không có điểm neo gần mốc 1Y → NaN, không nội suy
    assert math.isnan(PF.trailing_returns(sparse)["ret_1Y"])


def test_beta_recovers_known_beta():
    b = _nav(800, seed=5, sig=0.012)
    rng = np.random.default_rng(9)
    lb = np.log(b).diff().fillna(0)
    f = 100 * np.exp((1.3 * lb + rng.normal(0, 0.001, len(lb))).cumsum())
    r = PF.beta_vs_benchmark(f, b)
    assert r["beta"] == pytest.approx(1.3, abs=0.05) and r["r2"] > 0.9


def test_beta_uses_only_exact_common_dates():
    b = _nav(300, seed=2)
    f = _nav(150, seed=3, start="2024-01-01", step=2)   # chỉ trùng ngày chẵn → n_common = 150, không nội suy ngày lẻ
    assert PF.beta_vs_benchmark(f, b)["n_common"] == 150
    f2 = _nav(300, seed=3, start="2030-01-01")
    assert math.isnan(PF.beta_vs_benchmark(f2, b)["beta"])


def test_peer_percentile_only_within_modal_end_date():
    df = pd.DataFrame({"fund": list("ABCDE"), "asset_code": "STOCK", "x": [1, 2, 3, 4, 99.0],
                       "end": pd.to_datetime(["2026-12-02"] * 4 + ["2026-11-01"])})
    out = PF.add_peer_percentile(df, "x", "asset_code", "end")
    assert out.loc[4, "x_peer_pct"] != out.loc[4, "x_peer_pct"]      # NaN: khác ngày kết thúc
    assert out.loc[3, "x_peer_pct"] == 100 and out.loc[0, "x_peer_n"] == 4


def _hold():
    return pd.DataFrame({
        "fund": ["F1"] * 3 + ["F2"] * 2, "ticker": ["AAA", "BBB", "CCC", "AAA", "DDD"],
        "weight": [0.10, 0.05, 0.05, 0.08, 0.02], "rank": [1, 2, 3, 1, 2],
        "asset_value": [1000.0, 500.0, 500.0, 400.0, 100.0], "industry": ["Bank", "Bank", "RE", "Bank", "RE"],
        "update_date": pd.to_datetime(["2026-10-08"] * 5), "observed_date": pd.to_datetime(["2026-10-27"] * 5)})


def test_implied_aum_and_concentration():
    h = _hold()
    aum = P.implied_aum(h).set_index("fund")
    assert aum.loc["F1", "aum_est_vnd"] == pytest.approx(10000) and aum.loc["F2", "aum_est_vnd"] == pytest.approx(5000)
    c = P.concentration(h).set_index("fund")
    assert c.loc["F1", "coverage"] == pytest.approx(0.20) and c.loc["F1", "hhi_in_disclosed"] == pytest.approx(0.5 ** 2 + 0.25 ** 2 * 2)


def test_latest_disclosure_keeps_newest_period_per_fund():
    h = _hold()
    old = h.copy()
    old["update_date"] = pd.Timestamp("2026-09-08")
    old["weight"] = 0.5
    cur = latest_disclosure(pd.concat([old, h], ignore_index=True))
    assert len(cur) == 5 and cur["weight"].max() == pytest.approx(0.10)


def test_overlap_matrix_symmetric_and_bounded():
    m = P.overlap_matrix(_hold())
    assert m.loc["F1", "F2"] == pytest.approx(0.08) and (m.values == m.values.T).all()


def test_issuer_parser():
    assert P.issuer_of("MSN123009") == "MSN" and P.issuer_of("123") is None


def test_flows_exclude_uncertain_and_split_asset_class():
    ch = pd.DataFrame({"observed_date": pd.to_datetime(["2026-11-20"] * 4), "fund": ["A", "B", "A", "C"],
                       "ticker": ["TCB", "TCB", "VCB", "X1"], "action": ["BUY", "BUY", "SELL", "BUY"],
                       "est_value_vnd": [100.0, 50.0, -30.0, 5.0], "censored": [False] * 4,
                       "asset_class": ["STOCK", "STOCK", "STOCK", "BOND"]})
    out = F.net_flows_by_ticker(ch, asset_class="STOCK").set_index("ticker")
    assert out.loc["TCB", "net_value_vnd"] == 150 and out.loc["VCB", "agreement"] == -1 and "X1" not in out.index


def test_premium_discount_exact_dates_only():
    px = pd.DataFrame({"symbol": ["E1"] * 2, "date": pd.to_datetime(["2026-12-01", "2026-12-02"]), "close": [25.5, 26.0]})
    nav = pd.DataFrame({"etf": ["E1"], "date": ["2026-12-01"], "nav": [25000.0]})
    pdx = market.premium_discount(px, nav)
    assert len(pdx) == 1 and pdx["premium"].iloc[0] == pytest.approx(0.02)


def test_merge_prices_is_idempotent_and_keeps_old_symbols(tmp_path):
    path = tmp_path / "prices.csv"
    a = pd.DataFrame({"symbol": ["E1"], "date": pd.to_datetime(["2026-12-01"]), "close": [25.0], "volume": [1.0],
                      "unit": "k_vnd", "source": "t", "observed_at": "x"})
    b = a.assign(symbol="VNINDEX", unit="points")
    market.merge_prices(path, a)
    market.merge_prices(path, b)
    out = market.merge_prices(path, b)
    assert sorted(out["symbol"]) == ["E1", "VNINDEX"] and len(out) == 2


def test_eligibility_flags_stale_history_and_snapshot_only(tmp_path):
    d = tmp_path
    (d / "holdings").mkdir()
    (d / "bonds").mkdir()
    pd.DataFrame({"code": ["A", "B", "C"], "short_name": "x", "mgmt_co": "M", "asset_code": "STOCK",
                  "management_fee": 1.0, "last_seen": "2026-12-02"}).to_csv(d / "funds.csv", sep=";", index=False)
    pd.DataFrame({"fund": ["A"] * 100, "date": pd.date_range("2025-01-01", periods=100).strftime("%Y-%m-%d"),
                  "nav": np.linspace(10, 11, 100)}).to_csv(d / "nav.csv", sep=";", index=False)
    snap = pd.DataFrame({"fund": ["B"] * 20, "date": pd.date_range("2026-11-01", periods=20).strftime("%Y-%m-%d"),
                         "nav": np.linspace(10, 11, 20)})
    snap.to_csv(d / "nav_snapshots.csv", sep=";", index=False)
    e = build_eligibility(Archive(d), Policy(as_of=pd.Timestamp("2026-12-02"))).set_index("fund")
    assert e.loc["A", "nav_tier"] == "HISTORY_STALE" and e.loc["B", "nav_tier"] == "SNAPSHOT_ONLY" and e.loc["C", "nav_tier"] == "NO_NAV"

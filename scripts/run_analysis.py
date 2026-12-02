#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Chạy toàn bộ lớp phân tích offline trên archive hiện có → reports/analysis/*.csv + latest.md.

  python scripts/run_analysis.py                      # as_of = ngày snapshot NAV mới nhất
  python scripts/run_analysis.py --rf 0.045           # lãi suất phi rủi ro năm (thập phân) cho Sharpe/Sortino
  python scripts/run_analysis.py --rf-csv data/rf.csv # CSV 'date;yield' (yield thập phân), lấy trung bình trong cửa sổ

Không gọi mạng, không sửa data/. Chỉ ghi vào --out.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vnfa.analytics import flows as F  # noqa: E402
from vnfa.analytics import performance as PF  # noqa: E402
from vnfa.analytics import portfolio as P  # noqa: E402
from vnfa.analytics.eligibility import Policy, build_eligibility, summarize  # noqa: E402
from vnfa.analytics.loader import Archive, latest_disclosure  # noqa: E402
from vnfa.market import load_prices  # noqa: E402

SEP = ";"


def _save(df: pd.DataFrame, out: Path, name: str) -> None:
    df.to_csv(out / name, sep=SEP, index=False, float_format="%.6g")


def _series(df: pd.DataFrame, fund: str) -> pd.Series:
    s = df[df["fund"] == fund]
    return pd.Series(s["nav"].values, index=pd.DatetimeIndex(s["date"]))


def _rf(args, start, end) -> float:
    if args.rf_csv:
        r = pd.read_csv(args.rf_csv, sep=SEP, parse_dates=["date"])
        w = r[(r["date"] >= start) & (r["date"] <= end)]["yield"]
        if not w.empty:
            return float(w.mean())
    return float(args.rf)


def perf_table(navdf: pd.DataFrame, funds: list[str], meta: pd.DataFrame, args, *, snapshot: bool,
               bench: pd.Series | None) -> pd.DataFrame:
    rows = []
    for f in funds:
        s = _series(navdf, f)
        s = PF.collapse_unchanged(s) if snapshot else PF.clean_nav(s)
        rf = _rf(args, s.index.min(), s.index.max()) if len(s) else args.rf
        m = PF.perf_metrics(s, rf, min_obs=6 if snapshot else 30)
        m.update(PF.trailing_returns(s, {"1M": 30, "3M": 91, "6M": 182, "1Y": 365, "3Y": 1096, "5Y": 1826}))
        if bench is not None and not snapshot:
            m.update(PF.beta_vs_benchmark(s, bench, rf_annual=rf))
        m.update(fund=f, rf_used=rf, series="snapshot_collapsed" if snapshot else "source_history")
        rows.append(m)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = df.merge(meta[["fund", "asset_code", "mgmt_co"]], on="fund", how="left")
    key = "total_return" if snapshot else "ret_1Y"
    return PF.add_peer_percentile(df, key, "asset_code", "end")


def build_report(ctx: dict) -> str:
    L = []
    L.append(f"# Phân tích quỹ mở — as_of {ctx['as_of']:%Y-%m-%d}\n")
    L.append("> Phân tích mô tả từ archive hiện có. Không phải khuyến nghị đầu tư; Top-N là dữ liệu bị kiểm duyệt; "
             "thiếu dữ liệu giữ là thiếu.\n")
    L.append("## 1. Tình trạng dữ liệu (quyết định mức độ tin cậy của mọi kết quả bên dưới)\n")
    L.append(ctx["tier"].to_markdown() + "\n")
    st = ctx["elig"]
    L.append(f"- Quỹ có lịch sử NAV theo ngày nguồn: **{int((st.hist_n > 0).sum())}/{len(st)}**; ngày nguồn mới nhất toàn archive: "
             f"**{st.hist_last.max():%Y-%m-%d}** (cũ {int((ctx['as_of'] - st.hist_last.max()).days)} ngày). "
             "Lịch sử NAV KHÔNG được làm mới → chưa thể tính Sharpe/Sortino/Calmar hiện hành 1Y+ từ nguồn đáng tin.")
    L.append(f"- Quỹ chỉ có snapshot ngày quan sát: **{int((st.nav_tier == 'SNAPSHOT_ONLY').sum())}**; không có NAV: "
             f"**{int((st.nav_tier == 'NO_NAV').sum())}**; snapshot xung đột khóa quỹ/ngày: **{int(st.snap_conflict.sum())}** quỹ.")
    L.append(f"- Danh mục cổ phiếu đủ mới: **{int(st.hold_ok_equity.sum())}** quỹ; trái phiếu: **{int(st.hold_ok_bond.sum())}** quỹ.\n")

    ps = ctx["perf_snap"]
    if not ps.empty:
        L.append("## 2. Hiệu suất cửa sổ ngắn (snapshot ngày quan sát — KHÔNG annualize)\n")
        for ac, g in ps[ps.status != "insufficient"].groupby("asset_code"):
            g = g.sort_values("total_return", ascending=False).copy()
            g["start"], g["end"] = g["start"].dt.strftime("%Y-%m-%d"), g["end"].dt.strftime("%Y-%m-%d")
            cols = ["fund", "start", "end", "n_obs", "total_return", "ann_vol", "max_drawdown"]
            L.append(f"**{ac}** — top 5 / bottom 3 theo lợi suất cửa sổ ({len(g)} quỹ)\n")
            L.append(pd.concat([g.head(5), g.tail(3)])[cols].to_markdown(index=False, floatfmt=".4f") + "\n")

    ph = ctx["perf_hist"]
    if not ph.empty:
        L.append(f"## 3. Hiệu suất lịch sử đến mốc nguồn cuối ({ctx['hist_end']:%Y-%m-%d}) — dữ liệu CŨ, chỉ để nghiên cứu cấu trúc\n")
        cols = ["fund", "n_obs", "ann_return", "ann_vol", "max_drawdown", "calmar", "sharpe", "ret_1Y", "ret_3Y"]
        for ac, g in ph[ph.status == "ok"].groupby("asset_code"):
            g = g.sort_values("ret_1Y", ascending=False)
            L.append(f"**{ac}** — top 5 theo lợi suất 1Y tại mốc nguồn cuối ({len(g)} quỹ)\n")
            L.append(g.head(5)[[c for c in cols if c in g]].to_markdown(index=False, floatfmt=".3f") + "\n")
        rf = ph["rf_used"].iloc[0]
        L.append(f"rf dùng: **{rf:.2%}**. " + ("rf = 0 nghĩa là chưa đặt: Sharpe/Sortino chỉ là excess so với 0, không dùng để xếp hạng. " if rf == 0 else "")
                 + "Quỹ trái phiếu định giá theo chi phí phân bổ/ít biến động → vol thấp và Sharpe rất cao là hiện tượng NAV 'mượt' "
                 "(tự tương quan), không phải rủi ro thực thấp; ưu tiên Max Drawdown, lợi suất và phân tích danh mục.\n")

    L.append("## 4. Danh mục cổ phiếu/cân bằng (phần Top-N công bố)\n")
    L.append("**Mã được nhiều công ty quản lý cùng nắm (crowding)**\n")
    L.append(ctx["crowd"].head(10)[["ticker", "industry", "n_funds", "n_mgmt_co", "mean_weight", "held_value_vnd"]]
             .to_markdown(index=False, floatfmt=".4g") + "\n")
    L.append("**Cơ cấu ngành gộp (theo giá trị công bố)**\n")
    L.append(ctx["sector_agg"].head(8).to_frame("tỷ trọng").to_markdown(floatfmt=".1%") + "\n")

    if not ctx["bond_iss"].empty:
        L.append("## 5. Quỹ trái phiếu — tập trung tổ chức phát hành (phần công bố)\n")
        b = ctx["bond_iss"].sort_values("hhi_issuer", ascending=False)
        L.append(b[b.coverage >= 0.2].head(8).to_markdown(index=False, floatfmt=".3f") + "\n")
        L.append("Kỳ hạn, coupon, tài sản đảm bảo không có trong dữ liệu Fmarket → chưa tính được Duration/YTM danh mục "
                 "(xem docs/ANALYSIS_PLAN.md, Giai đoạn 3).\n")

    if not ctx["flow"].empty:
        L.append("## 6. Dòng vị thế suy luận gộp — cổ phiếu (BUY/SELL không bị cờ bất định)\n")
        L.append("Mua ròng lớn nhất:\n")
        L.append(ctx["flow"].head(5).to_markdown(index=False, floatfmt=".4g") + "\n")
        L.append("Bán ròng lớn nhất:\n")
        L.append(ctx["flow"].tail(5).to_markdown(index=False, floatfmt=".4g") + "\n")
    L.append("## 7. Giới hạn\n")
    L.append("- Quỹ ETF niêm yết chưa nằm trong nguồn Fmarket; xem `scripts/collect_market.py` và `vnfa/market.py`.\n"
             "- Quy mô quỹ (`aum_est_vnd`) là ước lượng = trung vị(asset_value / weight), không phải NAV chính thức.\n"
             "- Ngày công bố danh mục (update_date) khác nhau giữa các quỹ; so sánh chéo quỹ chỉ mang tính tham khảo.\n")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out", default="reports/analysis")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--rf", type=float, default=0.0, help="rf năm, thập phân (0.0 = chưa đặt → Sharpe là excess so với 0)")
    ap.add_argument("--rf-csv", default=None)
    args = ap.parse_args()

    arc, out = Archive(Path(args.data_dir)), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    snaps, hist = arc.nav_snapshots(), arc.nav_history()
    as_of = pd.Timestamp(args.as_of) if args.as_of else (snaps["date"].max() if not snaps.empty else pd.Timestamp.today().normalize())

    elig = build_eligibility(arc, Policy(as_of=as_of))
    _save(elig, out, "eligibility.csv")
    meta = elig[["fund", "asset_code", "mgmt_co"]]

    prices = load_prices(Path(args.data_dir) / "market" / "prices.csv")
    bench = None
    if not prices.empty and (prices["symbol"] == "VNINDEX").any():
        b = prices[prices["symbol"] == "VNINDEX"]
        bench = pd.Series(b["close"].values, index=pd.DatetimeIndex(b["date"]))

    perf_snap = perf_table(snaps, list(elig[elig.nav_tier.isin(["SNAPSHOT_ONLY", "HISTORY_OK"])]["fund"]), meta, args, snapshot=True, bench=None)
    perf_hist = perf_table(hist, list(elig[elig.hist_n >= 30]["fund"]), meta, args, snapshot=False, bench=bench)
    _save(perf_snap, out, "perf_snapshot.csv")
    _save(perf_hist, out, "perf_history.csv")
    hist_end = hist["date"].max() if not hist.empty else pd.NaT

    funds_df = arc.funds().rename(columns={"code": "fund"})
    eq = latest_disclosure(arc.holdings())
    bd = latest_disclosure(arc.bonds())
    crowd = P.crowding(eq, funds_df)
    conc = P.concentration(eq).merge(P.implied_aum(eq), on="fund", how="left")
    sect = P.sector_exposure(eq)
    sector_agg = (eq.groupby("industry")["asset_value"].sum() / eq["asset_value"].sum()).sort_values(ascending=False)
    bond_iss, bond_sec = P.bond_exposure(bd)
    chg = arc.changes()
    flow = F.net_flows_by_ticker(chg, asset_class="STOCK")
    flow_bond = F.net_flows_by_ticker(chg, asset_class="BOND")
    _save(conc, out, "equity_concentration.csv")
    _save(crowd, out, "equity_crowding.csv")
    sect.reset_index().to_csv(out / "equity_sector_by_fund.csv", sep=SEP, index=False, float_format="%.6g")
    P.overlap_matrix(eq).reset_index(names="fund").to_csv(out / "equity_overlap.csv", sep=SEP, index=False, float_format="%.4g")
    _save(bond_iss, out, "bond_issuer_concentration.csv")
    bond_sec.reset_index().to_csv(out / "bond_sector_by_fund.csv", sep=SEP, index=False, float_format="%.6g")
    _save(flow, out, "flows_stock_by_ticker.csv")
    _save(flow_bond, out, "flows_bond_by_code.csv")
    _save(P.fee_summary(arc.fees_latest()), out, "fees_summary.csv")

    report = build_report(dict(as_of=as_of, elig=elig, tier=summarize(elig), perf_snap=perf_snap, perf_hist=perf_hist,
                               hist_end=hist_end, crowd=crowd, sector_agg=sector_agg, bond_iss=bond_iss, flow=flow))
    (out / "latest.md").write_text(report, encoding="utf-8")
    (out / f"{as_of:%Y-%m-%d}.md").write_text(report, encoding="utf-8")
    print(f"OK → {out}  (quỹ: {len(elig)}, snapshot-perf: {len(perf_snap)}, history-perf: {len(perf_hist)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

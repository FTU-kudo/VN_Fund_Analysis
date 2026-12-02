# -*- coding: utf-8 -*-
"""Bộ lọc: quỹ nào đủ điều kiện cho phân tích nào. Mọi lý do loại đều được ghi lại, không loại im lặng."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .loader import Archive, latest_disclosure


@dataclass(frozen=True)
class Policy:
    as_of: pd.Timestamp
    max_history_age_days: int = 7      # lịch sử NAV có ngày nguồn phải mới hơn ngưỡng này
    min_history_obs: int = 60
    min_snapshot_obs: int = 8          # snapshot ngày quan sát: chỉ dùng cho cửa sổ ngắn
    min_snapshot_span_days: int = 14
    max_holdings_age_days: int = 45    # khớp [freshness].fund_holdings trong config.toml


NAV_TIERS = ("HISTORY_OK", "HISTORY_STALE", "SNAPSHOT_ONLY", "NO_NAV")


def build_eligibility(arc: Archive, policy: Policy) -> pd.DataFrame:
    funds = arc.funds()[["code", "mgmt_co", "asset_code"]].rename(columns={"code": "fund"})
    prof = arc.profile_latest()
    if not prof.empty:
        funds = funds.merge(prof[["fund", "risk_level", "settle_days", "management_fee_pct", "first_issue_date"]],
                            on="fund", how="left")

    hist = arc.nav_history()
    h = (hist.groupby("fund")["date"].agg(hist_first="min", hist_last="max", hist_n="count")
         if not hist.empty else pd.DataFrame(columns=["hist_first", "hist_last", "hist_n"]))
    snap = arc.nav_snapshots()
    s = (snap.groupby("fund")["date"].agg(snap_first="min", snap_last="max", snap_n="count")
         if not snap.empty else pd.DataFrame(columns=["snap_first", "snap_last", "snap_n"]))
    conflicts = arc.nav_snapshot_conflicts()
    conflict_funds = set(conflicts["fund"]) if not conflicts.empty else set()

    out = funds.merge(h, left_on="fund", right_index=True, how="left").merge(s, left_on="fund", right_index=True, how="left")
    for c in ("hist_n", "snap_n"):
        out[c] = out[c].fillna(0).astype(int)
    out["hist_age_days"] = (policy.as_of - out["hist_last"]).dt.days
    out["snap_span_days"] = (out["snap_last"] - out["snap_first"]).dt.days
    out["snap_conflict"] = out["fund"].isin(conflict_funds)

    def tier(r) -> str:
        if r["hist_n"] >= policy.min_history_obs and r["hist_age_days"] <= policy.max_history_age_days:
            return "HISTORY_OK"
        if r["hist_n"] > 0:
            return "HISTORY_STALE" if (r["snap_n"] < policy.min_snapshot_obs) else "SNAPSHOT_ONLY"
        if r["snap_n"] >= policy.min_snapshot_obs and (r["snap_span_days"] or 0) >= policy.min_snapshot_span_days:
            return "SNAPSHOT_ONLY"
        return "NO_NAV"

    out["nav_tier"] = out.apply(tier, axis=1)

    # danh mục: kỳ công bố mới nhất của từng quỹ (cổ phiếu/cân bằng ở holdings, trái phiếu ở bonds)
    rows = []
    for kind, df in (("equity", arc.holdings()), ("bond", arc.bonds())):
        cur = latest_disclosure(df)
        if cur.empty:
            continue
        g = cur.groupby("fund").agg(update_date=("update_date", "max"), n=("ticker", "count"), cover=("weight", "sum"))
        g["kind"] = kind
        rows.append(g.reset_index())
    if rows:
        d = pd.concat(rows)
        piv = d.pivot(index="fund", columns="kind", values=["update_date", "n", "cover"])
        piv.columns = [f"{a}_{b}" for a, b in piv.columns]
        out = out.merge(piv, left_on="fund", right_index=True, how="left")
    for kind in ("equity", "bond"):
        col = f"update_date_{kind}"
        if col not in out:
            out[col] = pd.NaT
        out[f"hold_age_{kind}"] = (policy.as_of - pd.to_datetime(out[col])).dt.days
        out[f"hold_ok_{kind}"] = out[f"hold_age_{kind}"].le(policy.max_holdings_age_days).fillna(False)

    reasons = []
    for _, r in out.iterrows():
        x = []
        if r["nav_tier"] == "NO_NAV":
            x.append("không có NAV dùng được")
        elif r["nav_tier"] == "HISTORY_STALE":
            x.append(f"lịch sử NAV cũ {int(r['hist_age_days'])} ngày")
        elif r["nav_tier"] == "SNAPSHOT_ONLY":
            x.append("chỉ có snapshot ngày quan sát (cửa sổ ngắn)")
        if r["snap_conflict"]:
            x.append("snapshot có khóa quỹ/ngày xung đột")
        if not (r["hold_ok_equity"] or r["hold_ok_bond"]):
            x.append("danh mục thiếu/quá hạn")
        reasons.append("; ".join(x))
    out["notes"] = reasons
    return out.sort_values(["asset_code", "fund"]).reset_index(drop=True)


def summarize(elig: pd.DataFrame) -> pd.DataFrame:
    return (elig.pivot_table(index="asset_code", columns="nav_tier", values="fund", aggfunc="count", fill_value=0)
            .reindex(columns=list(NAV_TIERS), fill_value=0))

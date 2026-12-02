# -*- coding: utf-8 -*-
"""Tổng hợp dòng vị thế SUY LUẬN từ data/changes.csv. Không phải lệnh giao dịch (xem README, mục Interpreting changes)."""
from __future__ import annotations

import pandas as pd

EXCLUDE_FLAGS = ("CORP_ACTION", "PRORATA", "UNCONFIRMED")


def _clean(changes: pd.DataFrame) -> pd.DataFrame:
    c = changes[changes["action"].isin(["BUY", "SELL"])].copy()
    if "censored" in c:
        c = c[~c["censored"].astype(str).str.lower().eq("true")]
    c = c[c["est_value_vnd"].notna()]
    return c


def net_flows_by_ticker(changes: pd.DataFrame, since: pd.Timestamp | None = None,
                        asset_class: str | None = None) -> pd.DataFrame:
    """Gộp theo mã. Nên truyền asset_class ('STOCK'/'BOND') để không trộn cổ phiếu với trái phiếu."""
    c = _clean(changes)
    if asset_class is not None:
        c = c[c["asset_class"] == asset_class]
    if since is not None:
        c = c[c["observed_date"] >= since]
    if c.empty:
        return pd.DataFrame(columns=["ticker", "n_buy_funds", "n_sell_funds", "net_value_vnd", "gross_value_vnd", "agreement"])
    g = c.groupby("ticker")
    out = pd.DataFrame({
        "n_buy_funds": g.apply(lambda x: x.loc[x["action"] == "BUY", "fund"].nunique(), include_groups=False),
        "n_sell_funds": g.apply(lambda x: x.loc[x["action"] == "SELL", "fund"].nunique(), include_groups=False),
        "net_value_vnd": g["est_value_vnd"].sum(), "gross_value_vnd": g["est_value_vnd"].apply(lambda s: s.abs().sum()),
    }).reset_index()
    # độ đồng thuận (-1..1): mọi quỹ cùng mua = +1, cùng bán = -1
    tot = (out["n_buy_funds"] + out["n_sell_funds"]).replace(0, pd.NA)
    out["agreement"] = ((out["n_buy_funds"] - out["n_sell_funds"]) / tot).astype(float)
    return out.sort_values("net_value_vnd", ascending=False).reset_index(drop=True)


def net_flows_by_class(changes: pd.DataFrame) -> pd.DataFrame:
    c = _clean(changes)
    if c.empty:
        return pd.DataFrame()
    return c.groupby(["asset_class", "action"])["est_value_vnd"].agg(["count", "sum"]).reset_index()


def flag_quality(changes: pd.DataFrame) -> pd.DataFrame:
    """Tỷ lệ dòng bị loại vì cờ bất định - dùng để biết độ tin cậy của dòng tiền tổng hợp."""
    if changes.empty:
        return pd.DataFrame()
    return changes["action"].value_counts().rename_axis("action").reset_index(name="rows")

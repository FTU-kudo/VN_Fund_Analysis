# -*- coding: utf-8 -*-
"""Phân tích danh mục (Top-N bị kiểm duyệt) cho quỹ cổ phiếu/cân bằng và quỹ trái phiếu.

Mọi thước đo chỉ mô tả PHẦN ĐƯỢC CÔNG BỐ (thường Top-10). `coverage` = tổng tỷ trọng công bố, luôn đi kèm kết quả.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

ISSUER_RE = re.compile(r"^([A-Z]+)")


def implied_aum(cur: pd.DataFrame) -> pd.DataFrame:
    """Ước lượng quy mô quỹ (VND) = trung vị(asset_value / weight) theo từng mã công bố.

    Là ước lượng gián tiếp (weight làm tròn 4 chữ số, asset_value có thể theo giá kỳ báo cáo): kèm `aum_cv`
    (độ phân tán) để lọc. Không thay thế số NAV chính thức của công ty quản lý quỹ.
    """
    d = cur[(cur["weight"] > 0) & cur["asset_value"].notna() & (cur["asset_value"] > 0)].copy()
    if d.empty:
        return pd.DataFrame(columns=["fund", "aum_est_vnd", "aum_cv", "aum_n"])
    d["aum_i"] = d["asset_value"] / d["weight"]
    g = d.groupby("fund")["aum_i"]
    out = pd.DataFrame({"aum_est_vnd": g.median(), "aum_n": g.count(),
                        "aum_cv": g.std(ddof=0) / g.mean()}).reset_index()
    return out


def concentration(cur: pd.DataFrame) -> pd.DataFrame:
    """Tập trung trong phần công bố: top1/top3/top5, HHI và N hiệu dụng trên tỷ trọng đã chuẩn hóa."""
    rows = []
    for fund, g in cur.groupby("fund"):
        w = g["weight"].dropna().sort_values(ascending=False)
        if w.empty:
            continue
        cover = float(w.sum())
        wn = w / cover if cover > 0 else w
        hhi = float((wn ** 2).sum())
        rows.append({"fund": fund, "n_disclosed": int(len(w)), "coverage": cover, "top1": float(w.iloc[0]),
                     "top3": float(w.iloc[:3].sum()), "top5": float(w.iloc[:5].sum()),
                     "hhi_in_disclosed": hhi, "eff_n_in_disclosed": 1 / hhi if hhi > 0 else np.nan})
    return pd.DataFrame(rows)


def sector_exposure(cur: pd.DataFrame) -> pd.DataFrame:
    """Tỷ trọng theo ngành (trường industry của nguồn) trên phần công bố; cột cuối là phần chưa công bố."""
    p = cur.groupby(["fund", "industry"])["weight"].sum().unstack(fill_value=0.0)
    p["_undisclosed"] = (1 - p.sum(axis=1)).clip(lower=0)
    return p


def crowding(cur: pd.DataFrame, funds: pd.DataFrame) -> pd.DataFrame:
    """Mã được nhiều quỹ/nhiều công ty quản lý cùng nắm trong Top-N. Giá trị = Σ asset_value công bố (VND)."""
    m = cur.merge(funds[["fund", "mgmt_co"]], on="fund", how="left")
    g = m.groupby("ticker")
    out = pd.DataFrame({
        "n_funds": g["fund"].nunique(), "n_mgmt_co": g["mgmt_co"].nunique(),
        "mean_weight": g["weight"].mean(), "max_weight": g["weight"].max(),
        "held_value_vnd": g["asset_value"].sum(min_count=1), "industry": g["industry"].agg(lambda s: s.mode().iloc[0] if not s.mode().empty else None),
    }).reset_index()
    return out.sort_values(["n_mgmt_co", "held_value_vnd"], ascending=False).reset_index(drop=True)


def overlap_matrix(cur: pd.DataFrame) -> pd.DataFrame:
    """Độ chồng lấn có trọng số Σ min(w_i, w_j) trên các mã chung trong phần công bố (0..~1)."""
    piv = cur.pivot_table(index="fund", columns="ticker", values="weight", aggfunc="max", fill_value=0.0)
    f = list(piv.index)
    a = piv.values
    m = np.zeros((len(f), len(f)))
    for i in range(len(f)):
        m[i] = np.minimum(a[i], a).sum(axis=1)
    return pd.DataFrame(m, index=f, columns=f)


def issuer_of(code: str) -> str | None:
    """Tiền tố chữ của mã trái phiếu doanh nghiệp = mã tổ chức phát hành (VD MSN123009 → MSN).

    Chỉ đúng với trái phiếu có tiền tố là mã DN; không suy ra kỳ hạn/coupon từ mã (cần nguồn HNX/VSDC).
    """
    m = ISSUER_RE.match(str(code))
    return m.group(1) if m else None


def bond_exposure(cur: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Quỹ trái phiếu: tập trung theo tổ chức phát hành và theo ngành (dựa trường industry của nguồn)."""
    b = cur.copy()
    b["issuer"] = b["ticker"].map(issuer_of)
    iss = b.groupby(["fund", "issuer"])["weight"].sum().reset_index()
    rows = []
    for fund, g in iss.groupby("fund"):
        w = g["weight"].sort_values(ascending=False)
        cover = float(w.sum())
        wn = w / cover if cover > 0 else w
        rows.append({"fund": fund, "n_issuers": int(len(w)), "coverage": cover, "top_issuer": g.loc[w.index[0], "issuer"],
                     "top_issuer_w": float(w.iloc[0]), "hhi_issuer": float((wn ** 2).sum())})
    sector = b.groupby(["fund", "industry"])["weight"].sum().unstack(fill_value=0.0)
    return pd.DataFrame(rows), sector


def fee_summary(fees: pd.DataFrame) -> pd.DataFrame:
    """Biểu phí mới nhất: phí bán ở mốc nắm giữ ngắn nhất, phí bán thấp nhất, số tháng để về mức thấp nhất.

    unit=MONTH: [begin, end) tính theo tháng nắm giữ (SELL); unit=MONEY: theo giá trị giao dịch (BUY). Đơn vị phí do nguồn quy định.
    """
    if fees.empty:
        return pd.DataFrame()
    s = fees[(fees["type"] == "SELL") & (fees["unit"] == "MONTH")]
    rows = []
    for fund, g in s.groupby("fund"):
        g = g.sort_values("begin")
        rows.append({"fund": fund, "sell_fee_first_bracket": g["fee"].iloc[0], "sell_fee_min": g["fee"].min(),
                     "months_to_min_fee": g.loc[g["fee"] == g["fee"].min(), "begin"].min()})
    return pd.DataFrame(rows)

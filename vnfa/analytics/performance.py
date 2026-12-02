# -*- coding: utf-8 -*-
"""Chỉ số hiệu suất/rủi ro từ chuỗi NAV có lấy mẫu KHÔNG ĐỀU (quỹ mở VN: NAV theo phiên, có quỹ chỉ 1-2 lần/tuần).

Phương pháp
-----------
* Log-return giữa hai điểm liên tiếp r_i, khoảng cách g_i ngày lịch. Giả định gia số kiểu Brownian: Var(r_i) ∝ g_i.
* μ_ngày = Σr / Σg (ước lượng GLS); σ²_ngày = Σ[(r_i − μ·g_i)²/g_i] / (n−1). Vol năm = sqrt(σ²·365.25).
  Cách này không bị lệch khi quỹ định giá thưa hoặc khi chuỗi snapshot lặp NAV qua cuối tuần.
* Không annualize cửa sổ < `annualize_min_days` (mặc định 180): trả NaN thay vì số gây hiểu lầm.
* KHÔNG nội suy, KHÔNG ghép snapshot với lịch sử: người gọi truyền từng chuỗi riêng.
* NAV mở không tính cổ tức; hầu hết quỹ mở VN tích lũy nên NAV ≈ total return, nhưng cần kiểm tra điều lệ từng quỹ.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

DAYS = 365.25
WINDOWS = {"1M": 30, "3M": 91, "6M": 182, "1Y": 365, "3Y": 1096, "5Y": 1826}


def clean_nav(s: pd.Series) -> pd.Series:
    s = s.dropna()
    s = s[s > 0]
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.astype(float)


def collapse_unchanged(s: pd.Series) -> pd.Series:
    """Với chuỗi snapshot: giữ lần đầu xuất hiện của mỗi mức NAV mới, bỏ các ngày lặp (cuối tuần/quỹ định giá thưa)."""
    s = clean_nav(s)
    if s.empty:
        return s
    keep = s.ne(s.shift())
    keep.iloc[0] = True
    return s[keep]


def _log_steps(nav: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    r = np.log(nav.values[1:] / nav.values[:-1])
    g = np.diff(nav.index.values.astype("datetime64[D]")).astype(float)
    ok = g > 0
    return r[ok], g[ok]


def perf_metrics(nav: pd.Series, rf_annual: float = 0.0, *, min_obs: int = 8, min_span_days: int = 14,
                 annualize_min_days: int = 180) -> dict:
    nav = clean_nav(nav)
    base = {"n_obs": int(len(nav)), "start": nav.index.min() if len(nav) else pd.NaT,
            "end": nav.index.max() if len(nav) else pd.NaT}
    keys = ["total_return", "ann_return", "ann_vol", "sharpe", "sortino", "max_drawdown", "current_drawdown",
            "calmar", "hit_rate", "worst_period", "best_period"]
    out = {**base, **{k: np.nan for k in keys}, "span_days": np.nan, "status": "insufficient"}
    if len(nav) < min_obs:
        return out
    span = (nav.index[-1] - nav.index[0]).days
    out["span_days"] = span
    if span < min_span_days:
        return out
    r, g = _log_steps(nav)
    n = len(r)
    if n < 2:
        return out
    mu = r.sum() / g.sum()
    var = np.sum((r - mu * g) ** 2 / g) / (n - 1)
    vol = math.sqrt(var * DAYS)
    rf_c = math.log1p(rf_annual)
    ann_log = mu * DAYS
    peak = nav.cummax()
    dd = nav / peak - 1.0
    out.update(total_return=float(nav.iloc[-1] / nav.iloc[0] - 1), ann_vol=vol, max_drawdown=float(dd.min()),
               current_drawdown=float(dd.iloc[-1]), hit_rate=float((r > 0).mean()),
               worst_period=float(np.expm1(r.min())), best_period=float(np.expm1(r.max())), status="ok")
    if span >= annualize_min_days:
        out["ann_return"] = math.expm1(ann_log)
        if vol > 0:
            out["sharpe"] = (ann_log - rf_c) / vol
        dn = np.minimum(r - (rf_c / DAYS) * g, 0.0)
        dvar = np.sum(dn ** 2 / g) / (n - 1)
        if dvar > 0:
            out["sortino"] = (ann_log - rf_c) / math.sqrt(dvar * DAYS)
        if out["max_drawdown"] < 0:
            out["calmar"] = out["ann_return"] / abs(out["max_drawdown"])
    else:
        out["status"] = "short_window_not_annualized"
    return out


def trailing_returns(nav: pd.Series, windows: dict[str, int] | None = None, *, tolerance_days: int = 7) -> dict:
    """Lợi suất cuối kỳ theo cửa sổ. Điểm neo phải nằm trong `tolerance_days` trước mốc cửa sổ, nếu không → NaN.

    ≤ 1Y: lợi suất đơn; > 1Y: CAGR.
    """
    nav = clean_nav(nav)
    windows = windows or WINDOWS
    out = {f"ret_{k}": np.nan for k in windows}
    if nav.empty:
        return out
    end = nav.index[-1]
    for label, days in windows.items():
        target = end - pd.Timedelta(days=days)
        prior = nav[nav.index <= target]
        if prior.empty:
            continue
        anchor = prior.index[-1]
        if (target - anchor).days > tolerance_days:
            continue
        gross = nav.iloc[-1] / prior.iloc[-1]
        yrs = (end - anchor).days / DAYS
        out[f"ret_{label}"] = gross ** (1 / yrs) - 1 if days > 365 and yrs > 0 else gross - 1
    return out


def add_peer_percentile(df: pd.DataFrame, value_col: str, group_col: str = "asset_code",
                        end_col: str = "end") -> pd.DataFrame:
    """Phân vị trong nhóm (100 = tốt nhất), CHỈ so các quỹ có cùng ngày kết thúc (mode của nhóm) - đúng nguyên tắc 'ngày nguồn chung'."""
    df = df.copy()
    df[f"{value_col}_peer_pct"] = np.nan
    df[f"{value_col}_peer_n"] = 0
    for _, idx in df.groupby(group_col).groups.items():
        sub = df.loc[idx]
        mode = sub[end_col].mode()
        if mode.empty:
            continue
        sub = sub[(sub[end_col] == mode.iloc[0]) & sub[value_col].notna()]
        if len(sub) < 3:
            continue
        df.loc[sub.index, f"{value_col}_peer_pct"] = sub[value_col].rank(pct=True) * 100
        df.loc[sub.index, f"{value_col}_peer_n"] = len(sub)
    return df


def common_correlation(navs: dict[str, pd.Series], *, min_common: int = 12) -> pd.DataFrame:
    """Tương quan log-return từng cặp, chỉ trên các ngày NGUỒN chung chính xác của cặp đó."""
    names = sorted(navs)
    ser = {k: np.log(clean_nav(v)) for k, v in navs.items()}
    m = pd.DataFrame(np.nan, index=names, columns=names)
    for i, a in enumerate(names):
        m.loc[a, a] = 1.0
        for b in names[i + 1:]:
            j = pd.concat([ser[a], ser[b]], axis=1, join="inner").dropna()
            if len(j) < min_common:
                continue
            c = j.diff().dropna().corr().iloc[0, 1]
            m.loc[a, b] = m.loc[b, a] = c
    return m


def beta_vs_benchmark(nav: pd.Series, bench: pd.Series, *, rf_annual: float = 0.0, min_common: int = 24) -> dict:
    """Beta/alpha/TE/IR theo log-return trên các ngày chung chính xác của quỹ và benchmark (VD VNINDEX)."""
    j = pd.concat([np.log(clean_nav(nav)).rename("f"), np.log(clean_nav(bench)).rename("b")], axis=1, join="inner").dropna()
    nan = {"beta": np.nan, "alpha_ann": np.nan, "r2": np.nan, "tracking_error": np.nan, "info_ratio": np.nan, "n_common": len(j)}
    if len(j) < min_common:
        return nan
    d = j.diff().dropna()
    g = np.diff(j.index.values.astype("datetime64[D]")).astype(float)
    ok = g > 0
    d, g = d[ok], g[ok]
    if len(d) < min_common - 1:
        return nan
    # chuẩn hóa theo √g để quy về cùng phương sai (gia số Brownian) rồi hồi quy qua gốc
    w = 1 / np.sqrt(g)
    fy, by = d["f"].values * w, d["b"].values * w
    beta = float((fy * by).sum() / (by * by).sum())
    resid = fy - beta * by
    te = float(np.sqrt(np.sum(resid ** 2) / (len(resid) - 1) * DAYS))
    act = (d["f"].values - d["b"].values)
    act_ann = float(act.sum() / g.sum() * DAYS)
    ss_tot = ((fy - fy.mean()) ** 2).sum()
    r2 = float(1 - (resid ** 2).sum() / ss_tot) if ss_tot > 0 else np.nan
    rf = math.log1p(rf_annual)
    alpha = float((d["f"].sum() - beta * d["b"].sum()) / g.sum() * DAYS - (1 - beta) * rf)
    return {"beta": beta, "alpha_ann": alpha, "r2": r2, "tracking_error": te,
            "info_ratio": act_ann / te if te > 0 else np.nan, "n_common": len(j)}

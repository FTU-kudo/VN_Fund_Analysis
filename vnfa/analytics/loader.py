# -*- coding: utf-8 -*-
"""Nạp archive CSV (sep=';') thành DataFrame có kiểu dữ liệu chuẩn. Chỉ đọc, không ghi."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from vnfa.store import read_csv_safe


def _to_dt(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce")


def _concat_dir(folder: Path) -> pd.DataFrame:
    frames = [read_csv_safe(p) for p in sorted(folder.glob("*.csv"))]
    frames = [f for f in frames if not f.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


@dataclass(frozen=True)
class Archive:
    """Truy cập có kiểu tới thư mục data/ của repo."""

    root: Path = Path("data")

    def _csv(self, name: str) -> pd.DataFrame:
        p = self.root / name
        return read_csv_safe(p) if p.exists() else pd.DataFrame()

    # ---- danh bạ & hồ sơ -------------------------------------------------
    def funds(self) -> pd.DataFrame:
        return self._csv("funds.csv")

    def profile_latest(self) -> pd.DataFrame:
        """Hồ sơ quỹ ở lần quan sát gần nhất của TỪNG quỹ."""
        df = self._csv("profile.csv")
        if df.empty:
            return df
        df["observed_date"] = _to_dt(df["observed_date"])
        return df.sort_values("observed_date").drop_duplicates("fund", keep="last").reset_index(drop=True)

    def fees_latest(self) -> pd.DataFrame:
        df = self._csv("fees.csv")
        if df.empty:
            return df
        df["observed_date"] = _to_dt(df["observed_date"])
        last = df.groupby("fund")["observed_date"].transform("max")
        return df[df["observed_date"] == last].reset_index(drop=True)

    # ---- NAV --------------------------------------------------------------
    def nav_history(self) -> pd.DataFrame:
        """Lịch sử NAV theo NGÀY HIỆU LỰC của nguồn (nav.csv)."""
        df = self._csv("nav.csv")
        if df.empty:
            return pd.DataFrame(columns=["fund", "date", "nav"])
        df["date"] = _to_dt(df["date"])
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna(subset=["date", "nav"])
        df = df[df["nav"] > 0]
        return df.drop_duplicates(["fund", "date"], keep="last").sort_values(["fund", "date"]).reset_index(drop=True)

    def nav_snapshots_raw(self) -> pd.DataFrame:
        """Snapshot theo NGÀY QUAN SÁT (nav_snapshots.csv), giữ nguyên các dòng trùng."""
        df = self._csv("nav_snapshots.csv")
        if df.empty:
            return pd.DataFrame(columns=["fund", "date", "nav"])
        df["date"] = _to_dt(df["date"])
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        return df.dropna(subset=["date", "nav"]).reset_index(drop=True)

    def nav_snapshot_conflicts(self) -> pd.DataFrame:
        """Các khóa (quỹ, ngày) có >1 giá trị NAV khác nhau - cần xem như finding chất lượng."""
        raw = self.nav_snapshots_raw()
        if raw.empty:
            return raw
        g = raw.groupby(["fund", "date"])["nav"].agg(["nunique", "min", "max", "count"]).reset_index()
        return g[g["nunique"] > 1].reset_index(drop=True)

    def nav_snapshots(self) -> pd.DataFrame:
        """Snapshot đã khử trùng (giữ dòng ghi SAU CÙNG theo thứ tự file = thứ tự quan sát)."""
        raw = self.nav_snapshots_raw()
        if raw.empty:
            return raw
        out = raw.drop_duplicates(["fund", "date"], keep="last")
        return out.sort_values(["fund", "date"]).reset_index(drop=True)

    # ---- danh mục -----------------------------------------------------------
    def holdings(self) -> pd.DataFrame:
        return self._typed_holdings(_concat_dir(self.root / "holdings"))

    def bonds(self) -> pd.DataFrame:
        return self._typed_holdings(_concat_dir(self.root / "bonds"))

    @staticmethod
    def _typed_holdings(df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        for c in ("observed_date", "update_date"):
            df[c] = _to_dt(df[c])
        for c in ("weight", "volume", "price_k", "asset_value", "rank"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        return df

    def allocation(self) -> pd.DataFrame:
        df = self._csv("allocation.csv")
        if df.empty:
            return df
        df["observed_date"] = _to_dt(df["observed_date"])
        df["report_date"] = _to_dt(df["report_date"])
        df["pct"] = pd.to_numeric(df["pct"], errors="coerce")
        return df

    def industry(self) -> pd.DataFrame:
        df = self._csv("industry.csv")
        if df.empty:
            return df
        df["observed_date"] = _to_dt(df["observed_date"])
        df["pct"] = pd.to_numeric(df["pct"], errors="coerce")
        return df

    def changes(self) -> pd.DataFrame:
        df = self._csv("changes.csv")
        if df.empty:
            return df
        df["observed_date"] = _to_dt(df["observed_date"])
        for c in ("w_prev", "w_new", "w_delta", "vol_prev", "vol_new", "vol_pct", "vol_rel", "est_value_vnd"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        return df


def latest_disclosure(df: pd.DataFrame) -> pd.DataFrame:
    """Với mỗi quỹ chỉ giữ kỳ công bố mới nhất (update_date lớn nhất).

    Trong cùng một kỳ công bố, nếu nhiều lần quan sát cùng ghi một mã thì giữ lần quan sát sau cùng.
    """
    if df.empty:
        return df
    last = df.groupby("fund")["update_date"].transform("max")
    cur = df[df["update_date"] == last]
    cur = cur.sort_values(["fund", "ticker", "observed_date"]).drop_duplicates(["fund", "ticker"], keep="last")
    return cur.sort_values(["fund", "rank"]).reset_index(drop=True)

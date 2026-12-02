# -*- coding: utf-8 -*-
"""Thu thập giá ETF niêm yết và chỉ số benchmark qua vnstock; đối chiếu premium/discount với NAV nhập từ nguồn chính thức.

Lưu ý quan trọng
----------------
* Fmarket KHÔNG phục vụ ETF niêm yết: ETF cần nguồn riêng. Module này chỉ lấy GIÁ KHỚP/KLGD và chỉ số.
* NAV/iNAV của ETF phải lấy từ công bố chính thức của công ty quản lý quỹ/sở GDCK, nhập qua data/etf/etf_nav.csv
  (cột: etf;date;nav;source;url). Code không đoán endpoint của từng công ty quản lý quỹ.
* vnstock thay đổi API giữa các phiên bản; `fetch_history` thử API v3 rồi API cũ và báo lỗi rõ ràng nếu cả hai hỏng.
* Đơn vị giá: cổ phiếu/ETF theo nghìn đồng (k VND); chỉ số theo điểm. Cột `unit` ghi rõ.
* Chưa kiểm thử với mạng thật trong môi trường tạo file này: chạy `--dry-run` / `--limit 1` trước.
"""
from __future__ import annotations

import logging
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger("vnfa.market")
SEP = ";"
PRICE_COLS = ["symbol", "date", "close", "volume", "unit", "source", "observed_at"]

# Danh sách ETF niêm yết thường gặp - CẦN đối chiếu với danh sách niêm yết hiện hành của HOSE trước khi dùng.
DEFAULT_ETFS = ["E1VFVN30", "FUEVFVND", "FUESSV30", "FUESSVFL", "FUEMAV30", "FUEKIV30", "FUEIP100", "FUEVN100", "FUEDCMID"]
DEFAULT_BENCHMARKS = ["VNINDEX", "VN30"]


def fetch_history(symbol: str, start: str, end: str, source: str = "VCI") -> pd.DataFrame:
    """Trả DataFrame [date, close, volume] cho một mã. Ném RuntimeError nếu mọi API thất bại."""
    errors: list[str] = []
    try:  # vnstock >= 3
        from vnstock import Vnstock
        df = Vnstock().stock(symbol=symbol, source=source).quote.history(start=start, end=end, interval="1D")
    except Exception as exc:  # noqa: BLE001 - provider thay đổi thường xuyên, gom lỗi để báo
        errors.append(f"v3: {type(exc).__name__}: {exc}")
        df = None
    if df is None or len(df) == 0:
        try:  # API cũ
            from vnstock import stock_historical_data
            df = stock_historical_data(symbol=symbol, start_date=start, end_date=end, resolution="1D", type="stock")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"legacy: {type(exc).__name__}: {exc}")
            df = None
    if df is None or len(df) == 0:
        raise RuntimeError(f"{symbol}: không lấy được dữ liệu ({'; '.join(errors) or 'phản hồi rỗng'})")
    df = df.rename(columns={"time": "date", "TradingDate": "date", "Close": "close", "Volume": "volume"})
    if "date" not in df or "close" not in df:
        raise RuntimeError(f"{symbol}: schema không như kỳ vọng, cột = {list(df.columns)}")
    out = pd.DataFrame({"date": pd.to_datetime(df["date"], errors="coerce").dt.tz_localize(None).dt.normalize(),
                        "close": pd.to_numeric(df["close"], errors="coerce"),
                        "volume": pd.to_numeric(df["volume"], errors="coerce") if "volume" in df else np.nan})
    return out.dropna(subset=["date", "close"]).drop_duplicates("date", keep="last").sort_values("date")


def collect(symbols: dict[str, str], start: str, end: str, source: str = "VCI") -> tuple[pd.DataFrame, list[dict]]:
    """symbols: {mã: unit}. Trả (bảng giá chuẩn, danh sách lỗi theo mã). Một mã lỗi không làm hỏng mã khác."""
    frames, errs = [], []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for sym, unit in symbols.items():
        try:
            h = fetch_history(sym, start, end, source)
            h.insert(0, "symbol", sym)
            h["unit"], h["source"], h["observed_at"] = unit, f"vnstock:{source}", now
            frames.append(h)
        except Exception as exc:  # noqa: BLE001
            log.warning("%s", exc)
            errs.append({"symbol": sym, "error": str(exc)})
    got = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=PRICE_COLS)
    return got[PRICE_COLS] if len(got) else got, errs


def merge_prices(path: Path, new: pd.DataFrame) -> pd.DataFrame:
    """Hợp nhất vào file hiện có (khóa symbol+date, bản mới thắng), ghi nguyên tử. Không xóa mã cũ khi mã mới lỗi."""
    old = pd.read_csv(path, sep=SEP, parse_dates=["date"]) if path.exists() else pd.DataFrame(columns=PRICE_COLS)
    if new.empty:
        return old
    comb = pd.concat([old, new], ignore_index=True)
    comb["date"] = pd.to_datetime(comb["date"])
    comb = comb.drop_duplicates(["symbol", "date"], keep="last").sort_values(["symbol", "date"]).reset_index(drop=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    os.close(fd)
    comb.assign(date=comb["date"].dt.strftime("%Y-%m-%d")).to_csv(tmp, sep=SEP, index=False)
    os.replace(tmp, path)
    return comb


def load_prices(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=PRICE_COLS)
    df = pd.read_csv(path, sep=SEP, parse_dates=["date"])
    return df


def premium_discount(prices: pd.DataFrame, nav: pd.DataFrame, *, price_unit_vnd: float = 1000.0) -> pd.DataFrame:
    """Premium/discount = giá khớp / NAV − 1, CHỈ trên các ngày trùng chính xác giữa giá và NAV nguồn.

    prices: [symbol,date,close,...] (k VND). nav: [etf,date,nav] (VND/CCQ) từ công bố chính thức.
    Giá đóng cửa so với NAV cuối ngày là xấp xỉ; iNAV trong phiên cho kết quả khác.
    """
    p = prices[["symbol", "date", "close"]].rename(columns={"symbol": "etf"})
    n = nav[["etf", "date", "nav"]].copy()
    n["date"] = pd.to_datetime(n["date"])
    j = p.merge(n, on=["etf", "date"], how="inner")
    j["premium"] = j["close"] * price_unit_vnd / j["nav"] - 1
    return j.sort_values(["etf", "date"]).reset_index(drop=True)


def summarize_premium(pd_df: pd.DataFrame) -> pd.DataFrame:
    if pd_df.empty:
        return pd.DataFrame()
    g = pd_df.groupby("etf")["premium"]
    return pd.DataFrame({"n": g.count(), "mean": g.mean(), "std": g.std(), "p05": g.quantile(0.05), "p95": g.quantile(0.95),
                         "last": g.last()}).reset_index()

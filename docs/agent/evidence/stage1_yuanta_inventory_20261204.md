# Bằng chứng Giai đoạn 1 — Kiểm kê API Yuanta (`V-CODE`), Trạng thái G7 (`V-LIVE`/`UNVERIFIED`) và Danh sách ETF HOSE (`V-DOC`)

- **Ngày lập (UTC):** `2026-12-04`
- **Commit SHA của repo:** `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`
- **Bảo mật:** Không chứa payload thô, cookie hay chuỗi `jskey`.

---

## 1.1 Bảng kiểm kê endpoint trong `vnfa/yuanta.py` và `scripts/scan_yuanta_universe.py` (`V-CODE`)

Cấu hình chung trong `vnfa/yuanta.py`:
- Host mặc định: `YUANTA_BASE_URL = "https://ysradarapi.yuanta.com.vn"` (`vnfa/yuanta.py:42`).
- Headers: `User-Agent: Mozilla/5.0 (X11; Linux x86_64) VN-Fund-Research/1.0`, `Accept: application/json, text/plain, */*`, `Referer: https://ysradar.yuanta.com.vn/`, `Origin: https://ysradar.yuanta.com.vn` (`vnfa/yuanta.py:864-870`).
- Retry & lỗi (`vnfa/yuanta.py:885-938`): thử lại `retries=3` lần cho HTTP `429` / `>=500` và ngoại lệ `(requests.RequestException, ValueError)`; nếu `payload.get("success") is False` ném `ValueError("Provider reported failure")`; **không** có xử lý HTML redirect `jskey`.
- Unwrap payload (`vnfa/yuanta.py:349-359`): ưu tiên `payload["response"]`, sau đó `payload["data"]`, hoặc trả thẳng `list`/`dict`.

| # | Module / Hàm gọi | Host + Path | Tham số | Parser & Trường bắt buộc / chính | Xử lý lỗi | Bằng chứng (`V-CODE`) |
|---|---|---|---|---|---|---|
| 1 | `list_exchange_stocks` / `discover_universe` | `ysradarapi` + `/api/v3/market_data/price_board/stock/list_stock_info` | `exchange` (`HSX`\|`HNX`\|`UPCOM`) | `_unwrap_payload` (list), `is_equity_stock_row`: `StockCode`/`symbol`/`code`, `StockType`/`SecType`, `CompanyNameVi`, `RefPrice`, `LastMP`, `TotalVol` | Rỗng hoặc không có cổ phiếu hợp lệ → ném `ValueError`, dừng quét | `vnfa/yuanta.py:966-970,1010-1030` |
| 2 | `list_stocks_by_sector` / `discover_universe` | `ysradarapi` + `/api/v3/market_data/price_board/stock/list_stock_by_sector` | Không | `_unwrap_payload` (list): `Sector`/`SectorName`, `StockCode`/`Stocks`/`StockList` | Bắt `(RequestException, ValueError)`, log warning và tiếp tục | `vnfa/yuanta.py:972-1007` |
| 3 | `fetch_page1_overview` (`stock_rating_info`) | `ysradarapi` + `/api/v3/stock_rating/info/{symbol}` | `lang=vi` | `_unwrap_payload` | Bắt `(RequestException, ValueError)` → `result[key]=None`, ghi `errors[key]` | `vnfa/yuanta.py:1033-1055` |
| 4 | `fetch_page1_overview` (`profile_info`) | `ysradarapi` + `/ysw/api/v3/market_data/profile/info` | `stock_code={symbol}` | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1036,1048-1055` |
| 5 | `fetch_page1_overview` (`shareholders`) | `ysradarapi` + `/ysw/api/v3/market_data/profile/shareholder` | `stock_code={symbol}` | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1037,1048-1055` |
| 6 | `fetch_page1_overview` (`stock_info`) | `ysradarapi` + `/api/v3/market_data/price_board/stock/stock_info/{symbol}` | Không | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1038,1048-1055` |
| 7 | `fetch_page1_overview` (`list_stock_info`) | `ysradarapi` + `/api/v3/market_data/price_board/stock/list_stock_info` | `stock_list={symbol}`, `stock_type=ST` | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1039,1048-1055` |
| 8 | `fetch_page1_overview` (`list_stock_rating_info`) | `ysradarapi` + `/api/v3/market_data/price_board/stock/list_stock_rating_info` | `stock_list={symbol}`, `stock_type=ST` | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1040,1048-1055` |
| 9 | `fetch_page1_overview` (`peers`) | `ysradarapi` + `/ysw/api/v3/market_data/profile/peers/{symbol}` | `num_peers=1000` | `_unwrap_payload` | Như #3 | `vnfa/yuanta.py:1041,1048-1055` |
| 10 | `fetch_page1_overview` (`last_bid_offer`, intraday) | `ysradarapi` + `/api/v3/market_data/price_board/stock/last_bid_offer/{symbol}` | `odd_lot=false` | `_unwrap_payload` (chỉ gọi khi `include_intraday=True`) | Như #3 | `vnfa/yuanta.py:1043-1055` |
| 11 | `fetch_page1_overview` (`list_transaction`, intraday) | `ysradarapi` + `/api/v3/market_data/price_board/stock/list_transaction/{symbol}` | `limit=50`, `last_auto_id=0` | `_unwrap_payload` (chỉ gọi khi `include_intraday=True`) | Như #3 | `vnfa/yuanta.py:1043-1055` |
| 12 | `fetch_page2_trading` (`price_history`) | `ysradarapi` + `/api/v3/market_data/market_watch/price_history/{symbol}` | `from_date`, `to_date` (`YYYY-MM-DD`) | `parse_ohlcv_and_foreign`: `TradingDate`, `Open`, `Highest`, `Lowest`, `Close`, `Average`, `PerChange`, `Volume`, `Value`, `ForeignVolumeBuy/Sell`, `PutThroughVolume/Value` | Bắt `(RequestException, ValueError)` → ghi `errors["price_history"]` | `vnfa/yuanta.py:85-100,362-423,1074-1097` |
| 13 | `fetch_page2_trading` (`price_history_foreign`) | `ysradarapi` + `/api/v3/market_data/market_watch/price_history_foreign/{symbol}` | `from_date`, `to_date` | `parse_ohlcv_and_foreign`: `TradingDate`, `RemainRoom`, `BuyVol`, `BuyVal`, `SellVol`, `SellVal`, `NetVol`, `NetVal`, `ForeignValRate`, `ForeignOwnedRate` | Ghi `errors["price_history_foreign"]` | `vnfa/yuanta.py:102-113,362-423,1076-1097` |
| 14 | `fetch_page2_trading` (`ngay_giao_dich`) | `ysradarapi` + `/api/v3/foreign_screener/ngay_giao_dich` | `from_date`, `ma_ck`, `to_date` | `_unwrap_payload` | Ghi `errors["ngay_giao_dich"]` | `vnfa/yuanta.py:1078-1097` |
| 15 | `fetch_page2_trading` (`gtgd_binh_quan_chart`) | `ysradarapi` + `/api/v3/foreign_screener/gtgd_binh_quan_chart` | `from_date`, `ma_ck`, `to_date` | `_unwrap_payload` | Ghi `errors["gtgd_binh_quan_chart"]` | `vnfa/yuanta.py:1080-1097` |
| 16 | `fetch_page2_trading` (`ty_le_von_hoa_chart`) | `ysradarapi` + `/api/v3/foreign_screener/ty_le_von_hoa_chart` | `from_date`, `icb`, `ma_ck`, `san`, `to_date` | `_unwrap_payload` | Ghi `errors["ty_le_von_hoa_chart"]` | `vnfa/yuanta.py:1082-1097` |
| 17 | `fetch_full_financial_report` (`CSTC`, `BCTT`) | `ysradarapi` + `/api/v3/vietstock/financial_statement/report` | `lang=vi`, `page_index`, `page_size=5`, `report_term_type=2`, `report_type`, `stock_code`, `term_code`, `unit=1000000`, `year_period` | `parse_financial_report_page`: `title.data[{year_period, term_code}]`, `detail[{report_component_name, data[{field_name, unit, value[]}]}]` | Walk-back theo quý nếu `page_index` lặp; nếu không tuân anchor → ném `ValueError`; caller bắt ghi `fin_errors[rtype]` | `vnfa/yuanta.py:426-507,1103-1208`; `scripts/scan_yuanta_universe.py:255-267` |
| 18 | `fetch_page5_articles` | `ysradarapi` + `/ysw/api/v3/market_data/article` | `from`, `lang=vi`, `page`, `page_size=100000`, `stock_code`, `to` | `parse_articles`: `ArticleID`/`ID`, `Title`/`Content`, `PublishTime`/`PublishedDate`, `Url`/`Link`, `ChannelName`, `Head`, `hasNextPage` | Caller bắt `Exception`, ghi `events_error` | `vnfa/yuanta.py:510-544,1211-1255`; `scripts/scan_yuanta_universe.py:270-275` |

### Endpoint tham chiếu chỉ-đọc ở `FTU-kudo/VN_indexes_market_breadth` (`V-CODE`, đọc qua `gh api` ngày `2026-12-04`)

| # | Host + Path | Tham số | Parser & Hợp đồng | Khác biệt đáng chú ý | Bằng chứng (`V-CODE`) |
|---|---|---|---|---|---|
| R1 | `ysradar.yuanta.com.vn` + `/api/v3/market_data/price_board/index/list_index` | Không | `parse_index_list`: `{"success": true, "response": [{"IndexCode","IndexName","OrderID"}]}` | Host `ysradar` (không phải `ysradarapi`), có xử lý `jskey` redirect (tối đa 3 hops) | `backend/config.py:15-16`, `backend/yuanta_api.py:85-93,143-199` |
| R2 | `ysradar.yuanta.com.vn` + `/api/v3/market_data/price_board/stock/list_stock_info` | `exchange` hoặc `index_code` | `parse_stock_list`: `StockCode`, `Exchange`, `SymbolType` | Cùng path với #1 nhưng trên host `ysradar` | `backend/config.py:17`, `backend/yuanta_api.py:96-104` |
| R3 | `ysradar.yuanta.com.vn` + `/v2/tradingview/history` | `symbol`, `resolution=1D`, `from` (epoch), `to` (`today+2d` epoch), `limit=100000` | `parse_history`: `{"s":"ok","bars":[{"t","o","h","l","c","v"}]}` hoặc UDF `{"s","t":[],"o":[],...}` | Hỗ trợ chỉ số (`VNINDEX`) và cổ phiếu; `to` cộng thêm 2 ngày | `backend/config.py:18`, `backend/yuanta_api.py:52-60,115-138,207-210` |
| R4 | `ysradarapi.yuanta.com.vn` + `/api/v3/vietstock/financial_statement/report` | `report_type` (`KQKD`,`CDKT`,`LCTT`,`CSTC`), `term_code`, `year_period`, `unit=1000000`, `page_size=5` | `parse_report`: walk-back từng quý vì `page_index` bị bỏ qua | Dùng chung host `ysradarapi` như #17 | `backend/config.py:57`, `backend/fundamentals_api.py:1-130` |

### Điều kiện xuất bản trong `.github/workflows/yuanta_scan.yml` và `scripts/scan_yuanta_universe.py` (`V-CODE`)
- `is_publishable_scope()` (`scripts/scan_yuanta_universe.py:386-396`): chỉ cho phép lưu cache v2 và deploy Pages khi ĐỒNG THỜI thỏa: `bool(baseline_key)` AND `exchanges == {"HOSE", "HNX", "UPCOM"}` AND `tickers == ""` AND `limit == 0` AND `from_year <= 2010` AND `no_intraday` là false.
- Các bước phạm vi nhỏ (như mục 1.8 bước 1) sẽ tạo artifact `yuanta-parquet-lake` và **không** ghi đè cache chung hay deploy Pages.

---

## 1.2 Bằng chứng hiện có cho lần chạy scanner lỗi `46201621769` (`V-LIVE` + `UNVERIFIED`)

- **Run URL:** `https://github.com/FTU-kudo/VN_Fund_Analysis/actions/runs/46201621769` (`V-LIVE`)
- **Job ID:** `141154891917` (`scan`), chạy từ `2026-11-28T23:26:40Z` đến `2026-11-28T23:32:15Z` (5m35s, trigger `schedule`).
- **Kết quả từng step (`gh run view 46201621769`):**
  - `Restore cached Yuanta checkpoints and static bundles`: `✓`
  - `Run Yuanta 3-exchange scanner (Pages 1-5 + Parquet + .json.gz)`: `X` (`Process completed with exit code 1`, annotation `.github#140`)
  - `Save updated Yuanta checkpoints and static bundles to Actions cache`: `✓` (lưu `yuanta-lake-v1-46201621769`, `382,151,918` bytes — trước khi PR #16 thêm guard chỉ lưu cache khi thành công)
  - `Upload consolidated Parquet lake artifact`: `✓` nhưng `gh api .../runs/46201621769/artifacts` trả rỗng (0 artifact).
- **Trạng thái thông điệp lỗi nguyên văn:** `UNVERIFIED` — lệnh `gh run view 46201621769 --log-failed` bị sandbox đóng kết nối EOF tại `results-receiver.actions.githubusercontent.com` (`F-002`). Xem `OQ-001` để lấy log trực tiếp từ chủ repo.

---

## 1.6 Danh sách ETF niêm yết trên HOSE xác minh từ nguồn chính thức (`V-DOC`, truy cập `2026-12-04`)

Không dùng danh sách từ trí nhớ. Các mã sau được trích trực tiếp từ tài liệu công bố của HOSE năm 2026:

| # | Mã ETF | Bằng chứng chính thức (`V-DOC`) | Trạng thái trên Yuanta (`V-LIVE`) |
|---|---|---|---|
| 1 | `E1VFVN30` | Thống kê GDTự doanh HOSE `01/06/2026` (`staticfile.hsx.vn/.../2466806/20260601...pdf`) | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 2 | `FUEDCMID` | Như trên | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 3 | `FUEFCV50` | CBTT HOSE `24/04/2026` (`hsx.vn/vi/tin-tuc/fuefcv50-ket-thuc-giao-dich-hoan-doi-ngay-23-04-2026/2456745`) | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 4 | `FUEKIV30` | Thống kê GDTự doanh HOSE `01/06/2026` & Hồ sơ ETF `hsx.vn/vi/quan-ly-niem-yet/etf/FUEKIV30/3808` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 5 | `FUEKIVFS` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 6 | `FUEKIVND` | Thống kê GDTự doanh HOSE `01/06/2026` & CBTT `11/03/2026` (`staticfile.hsx.vn/.../2443690/...`) | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 7 | `FUEMAV30` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 8 | `FUEMAVND` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 9 | `FUESSV30` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 10 | `FUESSV50` | Thống kê GDTự doanh HOSE `01/06/2026` & CBTT `19/05/2026` (`staticfile.hsx.vn/.../2463153/...`) | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 11 | `FUESSVFL` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 12 | `FUETCC50` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 13 | `FUEVFVND` | Thống kê GDTự doanh HOSE `01/06/2026` & Hồ sơ ETF `hsx.vn/vi/quan-ly-niem-yet/etf/FUEVFVND/2881` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| 14 | `FUEVN100` | Thống kê GDTự doanh HOSE `01/06/2026` | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| *(Kiểm tra thêm)* | `FUEIP100` | Có trong `vnfa/market.py:29` (`V-CODE`), **chưa** xác minh tình trạng niêm yết 2026 trên HOSE (`UNVERIFIED`) | `UNVERIFIED` — chờ `yuanta_probe.yml` |
| *(Nộp hồ sơ mới)* | `Quỹ ETF VCAM GROWTH VNDIVIDEND` | HOSE Niêm yết mới (`www1.hsx.vn/vi/quan-ly-niem-yet/niem-yet-moi`), nộp hồ sơ `26/10/2026`, chưa có mã CK | Chưa niêm yết |

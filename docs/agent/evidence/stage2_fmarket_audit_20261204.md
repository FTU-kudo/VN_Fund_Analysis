# Bằng chứng Giai đoạn 2 — Kiểm kê Fmarket (`V-CODE`), Phân tích G1/G2/G3 (`V-DATA`/`V-LIVE`/`V-DOC`), Coverage & Trái phiếu

- **Ngày lập (UTC):** `2026-12-04`
- **Commit SHA của dữ liệu & code:** `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`

---

## 2.1 Kiểm kê điều `vnfa/fmarket.py` và `scripts/run_daily.py` đang gọi (`V-CODE`)

- Host cơ sở: `BASE = "https://api.fmarket.vn/res"` (`vnfa/fmarket.py:23`).
- Headers: `User-Agent: VN_Fund_Analysis/0.1 (personal research; public data)`, `Accept: application/json`, `Content-Type: application/json`, `Origin: https://fmarket.vn`, `Referer: https://fmarket.vn/` (`vnfa/fmarket.py:25,52-57`).
- Delay & timeout: mặc định `delay_seconds = 1.0`, `timeout_seconds = 30` từ `config.toml:34-36`; urllib3 `Retry(total=4, backoff_factor=2.0, status_forcelist=(429,500,502,503,504))` (`vnfa/fmarket.py:59-61`).

| Endpoint | Method | Body / Tham số | Parser & Lọc | Bằng chứng (`V-CODE`) |
|---|---|---|---|---|
| `/products/filter` | `POST` | `{"types":["NEW_FUND","TRADING_FUND"],"issuerIds":[],"sortOrder":"DESC","sortField":"navTo6Months","page":1,"pageSize":500,"isIpo":false,"fundAssetTypes":[],"bondRemainPeriods":[],"searchField":"","isBuyByReward":false,"thirdAppIds":[]}` | `parse_product_row`; bắt buộc `rows` là list object có `id` và `code` | `vnfa/fmarket.py:187-212,255-266` |
| `/products/{product_id}` | `GET` | Không | `parse_detail` (Top-N CP), `parse_bonds`, `parse_allocation`, `parse_industries`, `parse_fees`, `parse_profile`, `parse_performance` (tắt mặc định); `nav` hiện hành dùng làm snapshot ngày quan sát (`observed_date` theo ICT) | `vnfa/fmarket.py:214-230,270-418`; `scripts/run_daily.py:117-262` |
| `/product/get-nav-history` | `POST` | `{"isAllData": 1, "productId": product_id, "fromDate": from_date, "toDate": to_date}` (`YYYY-MM-DD`). `run_daily.py` truyền `from_date = nav_last` (ngày nguồn cuối đã lưu) và `to_date = observed_date`. | `parse_nav_history`: nhận `navDate`/`d` và `nav`/`v`, loại ngày lỗi hoặc `nav <= 0`. `run_daily.py:278-288` lọc `in_range = (dates <= observed_date) & (dates >= nav_last)`; các dòng ngoài khoảng cộng vào `n_nav_history_out_of_range_rows`. | `vnfa/fmarket.py:232-246,317-332`; `scripts/run_daily.py:263-310` |

---

## 2.2 Chẩn đoán G1 (`data/last_run.json` & đối chiếu sự thật cơ sở `V-DOC`)

### Số liệu đo được từ `data/last_run.json` (`2026-12-04`, `V-DATA`)
- `n_nav_funds`: `73` (59 `success` + 14 `empty_response` trong `data/source_runs.csv` run `336f17e7e92e4af9a60a9a0d2899b6f6`)
- `n_nav_history_failed`: `0` | `n_nav_history_empty`: `14` | `n_nav_history_no_in_range`: `0`
- `n_nav_history_out_of_range_rows`: `47062` | `n_nav_history_rows_accepted`: `59` (chính xác 1 dòng/quỹ tại ngày nguồn cuối cũ)
- `nav_history_max_effective_date`: `2025-10-31` | `nav_rows_new`: `0`

### Đối chiếu sự thật cơ sở từ trang chính thức CTQLQ (`V-DOC`, truy cập `2026-12-04`) vs `data/` (`V-DATA`)

| Quỹ | Nhóm | Nguồn chính thức (`V-DOC`) | Ngày giao dịch | NAV chính thức (VND) | `data/nav_snapshots.csv` (`2026-11-20`) | Chênh lệch | `data/nav.csv` max date |
|---|---|---|---|---:|---:|---:|---|
| `SSISCA` | `STOCK` | `https://www.ssi.com.vn/en/individual-customer/sca-performance` | `2026-11-20` | `39,830.44` | `39,830.44` | `0.00` | `2025-10-31` (`46,156.97`) |
| `SSIBF` | `BOND` | `https://www.ssi.com.vn/en/individual-customer/sca-performance` | `2026-11-20` | `17,228.52` | `17,228.52` | `0.00` | `2025-10-31` (`16,358.92`) |
| `VCBFBCF` / `VCBFTBF` / `VCBFFIF` | `STOCK` / `BALANCED` / `BOND` | `https://www.vcbf.com/images/2026/b_n_tin_v_m_tu_n_07092026_11092026.pdf` & trang quỹ VCBF (có báo cáo NAV đến `01-12-2026`) | `2026-09-11` (`VCBF-FIF`: `10/09/2026`) | `41,910.19` / `38,250.46` / `16,151.39` | *(tại 2026-12-04: `37,696.72` / `36,003.82` / `16,414.15`)* | Không cùng ngày | `2025-10-30` |

**Kết luận hiện tại cho G1:** Trạng thái **(c) Chưa xác định nguyên nhân phía API** (đã loại trừ giả thuyết "quỹ ngừng định giá" và "Fmarket mất hoàn toàn NAV 2026"). Cần chạy `.github/workflows/fmarket_probe.yml` (`scripts/probe_fmarket_nav.py`) để kiểm chứng trực tiếp 6 biến thể tham số trên runner GitHub Actions (`OQ-003`).

---

## 2.3 Giải thích chi tiết G2 và G3 (`V-DATA` + `V-LIVE`)

### G2 — 14 quỹ không có dòng nào trong `data/nav.csv`
Tất cả 14 quỹ đều có snapshot trong `data/nav_snapshots.csv` (73/73 quỹ có snapshot — **hiệu chỉnh bàn giao cũ** `F-010`) và đều nhận HTTP `200` + `empty_response` (`record_count=0`) ở 100% lần gọi `POST /product/get-nav-history` trong `data/source_runs.csv`:

| Mã quỹ | Nhóm | CTQLQ | `first_issue_date` (`profile.csv`) | Số lần `get-nav-history` `empty_response` (HTTP 200) | Số ngày trong `nav_snapshots.csv` |
|---|---|---|---|---:|---:|
| `ABEF` | `STOCK` | `ABF` | `NaN` | 26 | 22 |
| `ACBCBOND` | `BOND` | `ACBC` | `NaN` | 17 | 14 (`2026-11-20..12-04`, phẳng `10000.0`) |
| `ACBCSFUND` | `BOND` | `ACBC` | `NaN` | 17 | 14 (`2026-11-20..12-04`, phẳng `10000.0`) |
| `AEIF` | `STOCK` | `AMBER CAPITAL` | `2026-05-11` | 26 | 22 |
| `DCBA` | `BALANCED` | `DCVFM` | `2026-07-29` | 26 | 22 |
| `KSIF` | `BOND` | `KIM` | `NaN` | 26 | 22 |
| `LHFCF` | `BOND` | `LIGHTHOUSE CAPITAL` | `NaN` | 26 | 22 |
| `LPLF` | `STOCK` | `LPBA` | `NaN` | 26 | 22 |
| `MADEF` | `STOCK` | `MIRAE ASSET` | `NaN` | 26 | 21 (`2026-10-28..12-04`) |
| `SSIPDF` | `STOCK` | `SSIAM` | `NaN` | 26 | 22 |
| `UMMF` | `BOND` | `UOBAM VIETNAM` | `NaN` | 26 | 22 |
| `USIF` | `BOND` | `UOBAM VIETNAM` | `NaN` | 26 | 22 |
| `VBIF` | `BALANCED` | `VIETINBANK CAPITAL` | `NaN` | 26 | 22 |
| `VCBFCFO` | `BOND` | `VIETCOMBANK FUND` | `2026-09-15` | 17 | 14 (`2026-11-20..12-04`) |

*(Lưu ý: 3 quỹ thiếu trong `data/allocation.csv` là `ACBCBOND`, `ACBCSFUND`, `MADEF`.)*

### G3 — 17 ngày thiếu và 10 khóa xung đột trong `data/nav_snapshots.csv`
1. **16 ngày thiếu `2026-11-04..2026-11-19`:** `daily.yml` fail liên tiếp 17 run từ `41794906406` (`2026-11-04T07:49:11Z`) đến `44706314609` (`2026-11-20T08:54:50Z`), được khắc phục bởi PR #10 (`mergedAt: 2026-11-20T10:11:43Z`) (`V-LIVE`).
2. **1 ngày thiếu `2026-12-01`:** run `46708277439` (`schedule`) khởi chạy trễ lúc `2026-12-01T17:52:53Z` = `2026-12-02 00:52:53 ICT`, nên toàn bộ dữ liệu được gắn `observed_date = 2026-12-02` (`V-LIVE`, `V-DATA`).
3. **10 khóa `(fund, date)` xung đột (truy vết đầy đủ `observed_at` UTC từ `data/research_observations/part-*.csv`):**

| Quỹ | `observed_date` (ICT) | Giá trị 1 (VND) | `observed_at` 1 (UTC) | Giá trị 2 (VND) | `observed_at` 2 (UTC) | Nguyên nhân (`V-DATA`) |
|---|---|---:|---|---:|---|---|
| `TVPF` | `2026-10-29` | `9,709.94` | `2026-10-29T06:48:39Z` | `9,700.76` | `2026-10-29T07:33:58Z` | 2 lần chạy cách 45 phút (manual + schedule) |
| `UMMF` | `2026-10-29` | `10,002.94` | `2026-10-29T06:48:43Z` | `10,004.37` | `2026-10-29T07:34:01Z` | Như trên |
| `VCAMBF` | `2026-10-29` | `20,969.94` | `2026-10-29T06:48:58Z` | `21,009.72` | `2026-10-29T07:34:17Z` | Như trên |
| `VCAMDF` | `2026-10-29` | `10,219.79` | `2026-10-29T06:49:01Z` | `10,239.91` | `2026-10-29T07:34:21Z` | Như trên |
| `VCAMFI` | `2026-10-29` | `12,590.76` | `2026-10-29T06:49:04Z` | `12,595.19` | `2026-10-29T07:34:24Z` | Như trên |
| `MAFBAL` | `2026-12-02` | `17,053.00` | `2026-12-01T17:54:53Z` | `17,064.00` | `2026-12-02T06:17:51Z` | Run `46708277439` (00:54 ICT) vs `Refresh` `46823302749` (13:17 ICT) |
| `MAFEQI` | `2026-12-02` | `18,005.00` | `2026-12-01T17:54:57Z` | `18,007.00` | `2026-12-02T06:17:54Z` | Như trên |
| `MDI` | `2026-12-02` | `11,273.00` | `2026-12-01T17:55:17Z` | `11,276.00` | `2026-12-02T06:18:14Z` | Như trên |
| `VNDBF` | `2026-12-02` | `16,602.35` | `2026-12-01T17:57:25Z` | `16,605.26` | `2026-12-02T06:20:22Z` | Như trên |
| `VNDCF` | `2026-12-02` | `12,017.00` | `2026-12-01T17:57:29Z` | `12,018.55` | `2026-12-02T06:20:25Z` | Như trên |

---

## 2.4 & 2.6 Tóm tắt Coverage vũ trụ quỹ và Danh mục trái phiếu (G4, G5, G6)

- **Coverage vũ trụ (`V-DOC` vs `V-DATA`):**
  - Toàn thị trường theo UBCKNN đến `09/2025` (`F-018`): **43 CTQLQ**, **126 quỹ** được cấp phép, gồm **91 quỹ đại chúng** (quỹ mở, quỹ đóng, ETF, REIT).
  - Trong `data/funds.csv` (`2026-12-04`, `F-007`): **27 CTQLQ**, **73 quỹ mở** (`35 STOCK`, `27 BOND`, `11 BALANCED`), **0 ETF**, **0 quỹ đóng**, **0 REIT**.
  - Thiếu đã xác minh tên mã (`V-DOC`): **14 ETF niêm yết HOSE** (bảng 1.6 ở `stage1_yuanta_inventory_20261204.md`). Danh sách tên cụ thể của các quỹ đóng/REIT và quỹ mở ngoài Fmarket chưa xác minh đầy đủ (`OQ-006`).
- **Danh mục trái phiếu (`data/bonds/*.csv`, `V-DATA`):**
  - 35 tệp quỹ trái phiếu/cân bằng có danh mục trái phiếu, tổng cộng **56 mã trái phiếu duy nhất** ở kỳ công bố gần nhất; top mã xuất hiện ở nhiều quỹ nhất: `BAF126003` (14 quỹ), `VHM121025` (14 quỹ), `DSE125018` (12 quỹ), `NLG12501` (11 quỹ), `MSN123008` (11 quỹ), `MSN123009` (11 quỹ), `MSN123010` (8 quỹ).
  - Nguồn chính thức cho kỳ hạn/coupon/đáo hạn/đảm bảo là Chuyên trang TPDN HNX `https://cbonds.hnx.vn/` (`V-DOC`), hiện chưa có collector → **chưa tính Duration/YTM/DV01** (`UNVERIFIED`, `OQ-007`).
  - Cảnh báo quy ước tiền tố mã (`F-020`): một số mã có tiền tố 4 chữ cái (ví dụ `KBCL12601`) cần xác minh trực tiếp trên `cbonds.hnx.vn` thay vì mặc định cắt theo `^[A-Z]+`.

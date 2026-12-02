# Kế hoạch phân tích VN_Fund_Analysis

Tài liệu này mô tả (1) repo đang có gì, (2) khoảng trống dữ liệu đã đo được, (3) lộ trình phân tích theo giai đoạn, (4) code đã thêm.
Số liệu đo trên archive tại 02/12/2026.

## 1. Repo hiện có
Pipeline Fmarket (73 quỹ: 35 cổ phiếu, 27 trái phiếu/MMF, 11 cân bằng; 27 công ty quản lý) → CSV `sep=';'` append-only có provenance
(`vnfa/provenance.py`, `research_observations/`), kiểm tra chất lượng (`quality.py`), suy luận thay đổi vị thế (`diff.py`),
dashboard tĩnh trên GitHub Pages, scanner Yuanta YSradar. Điểm mạnh: tách `observed/effective/published/ingested`, không suy diễn dữ liệu thiếu.

## 2. Khoảng trống đã đo được (ưu tiên xử lý TRƯỚC khi phân tích sâu)
| # | Phát hiện | Bằng chứng | Hệ quả |
|---|---|---|---|
| G1 | Lịch sử NAV theo ngày nguồn dừng ở **31/10/2025** (59 quỹ có dữ liệu, 0 quỹ cập nhật) | `last_run.json`: `nav_history_max_effective_date=2025-10-31`, 47.062 dòng "out of range", 59 dòng mới chấp nhận | Không có chuỗi lợi suất liên tục ≥1Y đến hiện tại; Sharpe/Sortino/Calmar hiện hành chưa tính được |
| G2 | 14 quỹ không có NAV lịch sử (ABEF, AEIF, DCBA, KSIF, …); 3 quỹ trái phiếu không có cả snapshot | `nav.csv` vs `funds.csv` | Chỉ phân tích được cửa sổ ngắn |
| G3 | Snapshot NAV (ngày quan sát) chỉ từ 27/10/2026, có khoảng trống 04–19/11; 10 khóa quỹ/ngày xung đột | `nav_snapshots.csv` | Cửa sổ ≈ 5 tuần, không annualize |
| G4 | **ETF niêm yết không nằm trong Fmarket** | `profile.fund_type` chỉ có "Quỹ mở" | Thiếu hẳn một nhóm đối tượng |
| G5 | Danh mục trái phiếu không có kỳ hạn/coupon/đảm bảo | `bonds/*.csv` chỉ có weight, volume, asset_value, industry | Chưa tính được Duration/YTM/DV01 |
| G6 | Danh mục chỉ Top-10 (phủ trung vị ~49% NAV với cổ phiếu (0–64%), ~43% với trái phiếu (4–97%)) | cột `coverage` | Mọi thước đo danh mục là "trong phần công bố" |

Quan sát cho G1: collector gửi `fromDate=ngày nguồn cuối` nhưng nhận lại cả lịch sử (~47k dòng "out of range"), nên `isAllData=1` đang bỏ qua khoảng ngày; đồng thời không có dòng nào mới hơn 31/10/2025. Nguyên nhân phía nguồn (ngừng cập nhật, cache hay đổi định dạng ngày) CHƯA kiểm chứng.
Cách kiểm: `scripts/diagnose_sources.py` hoặc gọi thử một quỹ với `isAllData=0` + khoảng ngày; so với trang NAV của công ty quản lý quỹ.
Nếu Fmarket thực sự dừng, cần nguồn thay thế (công bố NAV chính thức của từng công ty quản lý quỹ, hoặc vnstock `Fund`), nạp qua một adapter riêng,
vẫn giữ nguyên tắc không ghép snapshot với lịch sử.

## 3. Lộ trình
**GĐ0 — Sửa nguồn NAV (chặn mọi thứ khác).** Xác định nguyên nhân G1; thêm kiểm tra "ngày nguồn mới nhất theo quỹ" vào `data_inventory` / SLA; ngưỡng cảnh báo khi >7 ngày.

**GĐ1 — Phân tích hiệu suất (cần G1 xong).** Lợi suất 1M/3M/6M/1Y/3Y; vol, Max Drawdown, Calmar; Sharpe/Sortino với rf lấy từ dataset lợi suất TPCP (`--rf-csv`);
phân vị trong nhóm cùng loại (chỉ so quỹ cùng ngày nguồn); beta/alpha/tracking error so VN-Index (cổ phiếu/cân bằng); tương quan giữa quỹ (ngày chung chính xác).
Quỹ trái phiếu: NAV "mượt" → không xếp hạng theo Sharpe; dùng lợi suất, MDD và rủi ro danh mục.

**GĐ2 — Danh mục cổ phiếu/cân bằng.** Tập trung (top-N, HHI, N hiệu dụng), ngành, crowding theo số công ty quản lý, chồng lấn giữa quỹ, ước lượng quy mô quỹ,
dòng vị thế suy luận gộp theo mã/ngành. Nối với YSradar (Stock Rating, dòng ngoại) theo `ticker` để kiểm tra: quỹ đồng thuận mua có đi trước/đi sau giá không (cần event-study, tránh look-ahead: chỉ dùng `update_date`, không dùng `observed_date`).

**GĐ3 — Quỹ trái phiếu (Fixed Income).** Cần bổ sung master data trái phiếu: kỳ hạn, coupon, đảm bảo, ngày đáo hạn, đợt phát hành (HNX/VSDC, công bố thông tin DN). Khi đủ:
Duration/DV01 danh mục, spread so TPCP cùng kỳ hạn, tập trung theo tổ chức phát hành/ngành (BĐS, NH, CK), shadow rating nội bộ (DSCR/ICR từ BCTC) cho top issuer,
kịch bản parallel shift / spread widening. Hiện chỉ có tập trung issuer/ngành (`bond_exposure`).

**GĐ4 — ETF.** `vnfa/market.py` + `scripts/collect_market.py` lấy giá/KLGD và chỉ số; NAV chính thức nhập vào `data/etf/etf_nav.csv`
(`etf;date;nav;source;url`) → premium/discount, tracking difference/error, thanh khoản (giá trị khớp), AUM qua công bố.

**GĐ5 — Tự động hóa & hiển thị.** `analysis.yml` xuất artifact sau mỗi lần thu thập; sau khi ổn định, thêm exporter vào `dashboard_export.py` để hiện bảng eligibility/crowding/perf.

## 4. Code đã thêm (không sửa code cũ ngoài `requirements.txt` thêm `tabulate`)
| File | Vai trò |
|---|---|
| `vnfa/analytics/loader.py` | Nạp archive có kiểu; `latest_disclosure` (kỳ công bố mới nhất mỗi quỹ); khử trùng snapshot, liệt kê xung đột |
| `vnfa/analytics/eligibility.py` | **Lọc**: `HISTORY_OK / HISTORY_STALE / SNAPSHOT_ONLY / NO_NAV` + lý do, độ mới danh mục |
| `vnfa/analytics/performance.py` | Chỉ số cho chuỗi lấy mẫu không đều; trailing returns; phân vị nhóm; tương quan; beta/alpha/TE |
| `vnfa/analytics/portfolio.py` | Quy mô quỹ ước lượng, tập trung, ngành, crowding, chồng lấn, tập trung issuer trái phiếu, phí |
| `vnfa/analytics/flows.py` | Dòng vị thế suy luận gộp (loại cờ CORP_ACTION/PRORATA/UNCONFIRMED và dòng censored) |
| `vnfa/market.py`, `scripts/collect_market.py` | **Thu thập** giá ETF/chỉ số (vnstock) + premium/discount; chưa kiểm thử mạng thật |
| `scripts/run_analysis.py` | Chạy tất cả → `reports/analysis/*.csv` + `latest.md` |
| `tests/test_analytics.py` | 17 test offline (dữ liệu tổng hợp) |
| `.github/workflows/analysis.yml` | Chạy sau Daily/Refresh, xuất artifact |
| `.github/workflows/collect_market.yml` | Chạy tay: thu giá ETF/chỉ số, commit `data/market/prices.csv` (mặc định dry-run) |

Chạy local: `pip install -r requirements.txt && python scripts/run_analysis.py --rf 0.045 && python -m pytest tests/test_analytics.py -q`.

## 5. Quy tắc phương pháp (kế thừa + bổ sung)
1. Không ghép snapshot với lịch sử NAV; mỗi chuỗi tính riêng, ghi nhãn `series`.
2. So sánh chéo quỹ chỉ trên ngày nguồn chung chính xác của nhóm; không nội suy.
3. Không annualize cửa sổ < 180 ngày; không đủ quan sát → NaN, không điền 0.
4. Top-N là censored: mọi kết quả danh mục kèm `coverage`.
5. `BUY/SELL` là suy luận từ khối lượng, không phải lệnh; chỉ dùng trường `update_date` làm mốc thông tin công bố trong kiểm định dự báo.
6. Kết quả hiệu suất chỉ để nghiên cứu; không phải khuyến nghị đầu tư.

# Câu hỏi mở và hạng mục `UNVERIFIED` (`OPEN_QUESTIONS.md`)

> Quy tắc: Không xóa mục nào cho đến khi có bằng chứng xác minh (`V-LIVE`, `V-DOC`, `V-CODE`, `V-DATA`) giải quyết dứt điểm.

---

### OQ-001 — Thông điệp lỗi nguyên văn của lần chạy Yuanta scanner thất bại (`46201621769`) [G7 / Mục 1.2]
- **Câu hỏi:** Ngoại lệ và thông điệp lỗi đầu tiên trong step `Run Yuanta 3-exchange scanner (Pages 1-5 + Parquet + .json.gz)` của run `46201621769` (`2026-11-28`) là gì?
- **Vì sao quan trọng:** Xác định chính xác nguyên nhân thất bại (HTML challenge `JSONDecodeError`, HTTP 4xx/5xx, timeout, hay guard) để không sửa sai chỗ.
- **Bằng chứng hiện có:** `F-002`, `F-016` (`V-LIVE` từ GitHub API xác nhận step fail sau 5m35s với exit code 1, annotation `.github#140`, nhưng sandbox không tải được log từ `results-receiver.actions.githubusercontent.com`).
- **Bước tiếp theo:** Chủ repo mở `https://github.com/FTU-kudo/VN_Fund_Analysis/actions/runs/46201621769`, sao chép đoạn log lỗi đầu tiên (đã che bất kỳ token/`jskey` nào) và dán cho agent.
- **Ai quyết định / thực hiện:** Chủ repo cung cấp log.

### OQ-002 — Kết quả probe trực tiếp 4 tổ hợp Yuanta, contract và ETF trên GitHub Actions runner [Mục 1.3, 1.4, 1.5, 1.6]
- **Câu hỏi:** Từ runner GitHub Actions thật, tổ hợp `{UA hiện tại, UA trình duyệt} × {GET thuần, theo challenge}` cho kết quả gì trên cả 2 host `ysradar.yuanta.com.vn` và `ysradarapi.yuanta.com.vn`? Đơn vị giá thực tế là nghìn đồng hay đồng? Trong 14 ETF HOSE (+ `FUEIP100`), mã nào có dữ liệu trên Yuanta?
- **Vì sao quan trọng:** Cổng nghiệm thu bắt buộc của Giai đoạn 1 trước khi được phép sửa `vnfa/yuanta.py` (mục 1.7) hoặc chạy thử scanner (mục 1.8).
- **Bằng chứng hiện có:** `F-001`, `F-003`, `F-014`, `F-015`. Đã xây dựng `scripts/probe_yuanta.py` + `.github/workflows/yuanta_probe.yml` + unit tests (`tests/test_probes.py`, 147/147 pass).
- **Bước tiếp theo:** Sau khi merge PR vào `main`, chạy `Actions → Yuanta endpoint probe → Run workflow` (để mặc định), đọc `GITHUB_STEP_SUMMARY` / artifact `yuanta-probe-report` và lưu bản đã làm sạch vào `docs/agent/evidence/yuanta_probe_<YYYYMMDD>.md`.
- **Ai quyết định / thực hiện:** Chủ repo duyệt/merge PR và kích hoạt workflow (hoặc cho phép agent kích hoạt sau khi đã ở trên `main` và gửi lại summary).

### OQ-003 — Nguyên nhân gốc rễ G1 (`POST /product/get-nav-history` dừng ở `2025-10-31`) và 14 quỹ trống G2 [Mục 2.2, 2.3]
- **Câu hỏi:** Khi gọi `POST /res/product/get-nav-history` với `isAllData=0`, bỏ `isAllData`, hoặc định dạng `YYYYMMDD` trên 3 quỹ đại diện (`SSISCA`, `SSIBF`, `VCBFTBF`) và 14 quỹ G2, Fmarket có trả dữ liệu NAV mới hơn `2025-10-31` không, hay bảng lịch sử đó trên Fmarket thực sự ngừng cập nhật?
- **Vì sao quan trọng:** G1 đang chặn toàn bộ phân tích hiệu suất dài hạn ≥1Y (`0/73` quỹ đạt `HISTORY_OK`).
- **Bằng chứng hiện có:** `F-008`, `F-009`, `F-013` (`V-DOC` xác nhận SSIAM và VCBF vẫn công bố NAV suốt 2026 và `GET /products/{id}` của Fmarket khớp `0.00` VND ngày `2026-11-20`). Đã xây dựng `scripts/probe_fmarket_nav.py` + `.github/workflows/fmarket_probe.yml`.
- **Bước tiếp theo:** Sau khi merge PR vào `main`, chạy `Actions → Fmarket NAV history diagnostic → Run workflow`, đọc summary/artifact để phân loại kết luận (a)/(b)/(c) theo mục 2.2.
- **Ai quyết định / thực hiện:** Chủ repo duyệt/merge PR và kích hoạt workflow.

### OQ-004 — Quy tắc xử lý 10 khóa `(fund, date)` xung đột trong `data/nav_snapshots.csv` [Mục 2.3 / Mục 8.5]
- **Câu hỏi:** Chủ repo muốn áp dụng quy tắc nào cho 10 khóa xung đột (5 khóa ngày `2026-10-29` và 5 khóa ngày `2026-12-02`) khi phân tích và trong kiểm định chất lượng?
- **Vì sao quan trọng:** `data/nav_snapshots.csv` đang bị gắn `quality = invalid` (`duplicate_nav_key: 20` trong `data_inventory.py`), và mục 2.3 + 8.5 cấm agent tự chọn giá trị đúng hoặc sửa tay `data/`.
- **Bằng chứng hiện có:** `F-012` (`V-DATA` chứng minh 10/10 khóa đều là 2 lần chạy trong cùng ngày ICT, giá trị sau có `observed_at` muộn hơn phản ánh cập nhật mới của Fmarket trong ngày).
- **Bước tiếp theo:** Đề xuất 2 phương án để chủ repo chọn: (A) giữ nguyên `nav_snapshots.csv` append-only làm sổ gốc, chuẩn hóa quy tắc khử trùng phân tích bằng `observed_at` mới nhất từ provenance (hoặc `keep="last"` có kiểm tra thứ tự thời gian); (B) bổ sung cột `observed_at` vào schema snapshot cho tương lai.
- **Ai quyết định:** Chủ repo.

### OQ-005 — Phạm vi tuân thủ Điều khoản sử dụng Fmarket trên repo public [Mục 2.2 / Mục 8.1]
- **Câu hỏi:** Điều khoản sử dụng `fmarket.vn` (`F-019`, `V-DOC`) giới hạn sử dụng cá nhân và cấm mục đích thương mại khi chưa có phép của Fincorp. Chủ repo có tiếp tục duy trì thu thập Fmarket trên repo public này cho nghiên cứu nội bộ, hay chuyển sang nguồn công bố trực tiếp từ từng công ty quản lý quỹ / chuyển repo về private?
- **Vì sao quan trọng:** Tuân thủ pháp lý và điều khoản nhà cung cấp (Mục 2.2 & 8.1).
- **Bằng chứng hiện có:** `F-019` (`https://fmarket.vn/legal?tab=privacy`, truy cập `2026-12-04`).
- **Bước tiếp theo:** Chờ xác nhận của chủ repo trước khi mở rộng thêm bất kỳ collector Fmarket mới nào.
- **Ai quyết định:** Chủ repo.

### OQ-006 — Danh sách định danh từng quỹ đại chúng nằm ngoài Fmarket [Mục 2.4]
- **Câu hỏi:** Trong 91 quỹ đại chúng được cấp phép tại Việt Nam (thống kê UBCKNN đến 09/2025, `F-018`), ngoài 73 quỹ mở trên Fmarket và 14 ETF HOSE đã xác minh danh sách, các quỹ còn lại (quỹ đóng, quỹ BĐS/REIT, quỹ mở chỉ phân phối trực tiếp) gồm những mã nào? Và `FUEIP100` (trong `vnfa/market.py:29`) hiện còn niêm yết trên HOSE không?
- **Vì sao quan trọng:** Đánh giá thiên lệch chọn mẫu (selection bias) và thiên lệch sống sót (survivorship bias) khi nghiên cứu thị trường quỹ VN.
- **Bằng chứng hiện có:** `F-007`, `F-018`.
- **Bước tiếp theo:** Tra cứu danh sách chi tiết trên cổng công bố thông tin UBCKNN / VSDC và bảng mã chứng khoán đang niêm yết chính thức của HOSE.
- **Ai quyết định:** Agent thực hiện ở đợt nghiên cứu kế tiếp khi mở rộng phạm vi nguồn.

### OQ-007 — Dữ liệu master trái phiếu doanh nghiệp (kỳ hạn, coupon, ngày đáo hạn, tài sản đảm bảo) [G5 / Mục 2.6]
- **Câu hỏi:** Có thể thu thập hợp lệ dữ liệu điều kiện, điều khoản cho 56 mã trái phiếu trong `data/bonds/*.csv` từ Chuyên trang TPDN HNX (`https://cbonds.hnx.vn/`) không? Điều khoản sử dụng và cơ chế kỹ thuật của `cbonds.hnx.vn` là gì?
- **Vì sao quan trọng:** Thiếu dữ liệu này nên chưa thể tính Duration / YTM / DV01 cho 27 quỹ trái phiếu (và không được suy ra kỳ hạn từ chuỗi mã trái phiếu).
- **Bằng chứng hiện có:** `F-017`, xác minh `V-DOC` rằng `https://cbonds.hnx.vn/` công khai các trường: mã TP CBTT, mã ISIN, tổ chức phát hành, kỳ hạn, ngày phát hành, ngày đáo hạn, lãi suất phát hành, loại lãi suất, tài sản bảo đảm, xếp hạng tín nhiệm.
- **Bước tiếp theo:** Đọc điều khoản sử dụng / `robots.txt` của `cbonds.hnx.vn`, kiểm tra độ phủ cho 56 mã trái phiếu hiện có trong `data/bonds/`, xác minh ánh xạ tiền tố mã → tổ chức phát hành trên tối thiểu 10 mã (mục 2.6 & 4.4).
- **Ai quyết định:** Chủ repo duyệt nguồn trước khi viết adapter.

### OQ-008 — Tình trạng hoạt động thực tế của `collect_market.yml` (`vnstock`) trên GitHub Actions [G4 / Mục 2.5]
- **Câu hỏi:** Workflow `Collect ETF and index prices` (`.github/workflows/collect_market.yml`, chưa có run nào trong lịch sử Actions) có chạy được từ IP GitHub Actions runner không, điều khoản của nguồn `VCI` qua `vnstock` ra sao, và danh sách `DEFAULT_ETFS` trong `vnfa/market.py` có nên cập nhật theo 14 ETF HOSE đã xác minh (`F-018`) không?
- **Vì sao quan trọng:** Cần chuỗi giá VN-Index / VN30 và ETF đã xác minh để làm benchmark Giai đoạn 4 (mục 4.2, 4.5).
- **Bằng chứng hiện có:** `gh run list --workflow 438687724` trả về rỗng (0 run); `vnfa/market.py:29` ghi rõ chưa kiểm thử mạng thật.
- **Bước tiếp theo:** Đánh giá điều khoản nguồn trước; nếu chủ repo duyệt, chạy `Collect ETF and index prices` với `dry_run=true, limit=1` hoặc ưu tiên kiểm tra kết quả probe Yuanta `/v2/tradingview/history` (`OQ-002`) trước.
- **Ai quyết định:** Chủ repo.

### OQ-009 — Xử lý tệp `VN_Fund_Analysis_analytics.zip` (63 KB) ở thư mục gốc và các chỉnh sửa nhỏ ở `vnfa/analytics/`
- **Câu hỏi:** Tệp `VN_Fund_Analysis_analytics.zip` ở root (được tải lên cùng các file đã giải nén trong commit `Add files via upload` ngày 02/12/2026) có cần xóa khỏi repo không? Chủ repo có muốn ẩn `ann_vol` ở cửa sổ `< 180` ngày trong `vnfa/analytics/performance.py` (`F-020`) không?
- **Vì sao quan trọng:** Giữ repo gọn gàng và đảm bảo tính nhất quán tuyệt đối với quy tắc không annualize `< 180` ngày (mục 4.2).
- **Bằng chứng hiện có:** `F-020`, `unzip -l VN_Fund_Analysis_analytics.zip` xác nhận nội dung trùng với các file đã giải nén trong repo.
- **Bước tiếp theo:** Chờ chủ repo quyết định trước khi xóa file hoặc sửa logic `vnfa/analytics/performance.py`.
- **Ai quyết định:** Chủ repo.

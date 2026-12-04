# Sổ sự thật đã xác minh (`FACTS.md`)

> Quy ước nhãn bắt buộc theo Master Prompt mục 1.2: `V-CODE`, `V-DATA`, `V-LIVE`, `V-DOC`, `INFERRED`, `UNVERIFIED`.
> Commit nền của bản checkout: `9fbc54258e9d3cd7d3202d66d7424f70092ddf11` (`main`, `data: fund holdings 2026-12-04`).

---

### F-001
Khẳng định: Môi trường chạy của agent có shell, Python 3.11.2, Node.js, `gh` CLI đã đăng nhập GitHub, nhưng kết nối TLS trực tiếp từ sandbox ra `ysradar.yuanta.com.vn`, `ysradarapi.yuanta.com.vn` và `api.fmarket.vn` bị đóng (`SSLError: SSLZeroReturnError EOF`).
Nhãn: V-LIVE
Bằng chứng: Chạy probe Python trong sandbox lúc `2026-12-04T09:51:00Z` tới 3 URL trên; cả 3 đều trả `SSLError(SSLZeroReturnError(6, 'TLS/SSL connection has been closed (EOF)'))`. `gh auth status` lúc `2026-12-04T09:50:09Z` xác nhận đăng nhập `github.com`.
Thời điểm xác minh (UTC): 2026-12-04T09:51:00Z
Cách kiểm lại: Chạy `requests.get(...)` tới 3 host trên và `gh auth status` trong sandbox.
Hết hạn khi: Chính sách mạng outbound của sandbox thay đổi.

### F-002
Khẳng định: Từ sandbox có thể đọc metadata PR, commit, workflow, run và cache qua `api.github.com` (`gh run list`, `gh run view <id>`, `gh api`), nhưng không thể tải raw log của GitHub Actions vì redirect tới `results-receiver.actions.githubusercontent.com` bị EOF.
Nhãn: V-LIVE
Bằng chứng: `gh run view 46201621769 --log-failed` lúc `2026-12-04T09:53Z` trả lỗi `failed to get run log: Get "https://results-receiver.actions.githubusercontent.com/...": EOF`; ngược lại `gh run view 46201621769` và `gh api repos/FTU-kudo/VN_Fund_Analysis/actions/caches` thành công.
Thời điểm xác minh (UTC): 2026-12-04T09:53:00Z
Cách kiểm lại: Chạy `gh run view 46201621769 --log-failed`.
Hết hạn khi: Sandbox mở outbound tới `results-receiver.actions.githubusercontent.com`.

### F-003
Khẳng định: GitHub Actions chỉ cho phép kích hoạt sự kiện `workflow_dispatch` đối với tệp workflow đã tồn tại trên nhánh mặc định (`main`); khi đã có trên `main`, có thể chỉ định nhánh chạy bằng `--ref`.
Nhãn: V-DOC
Bằng chứng: `https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow`, truy cập `2026-12-04` ("To trigger the workflow_dispatch event, your workflow must be in the default branch").
Thời điểm xác minh (UTC): 2026-12-04T09:58:00Z
Cách kiểm lại: Mở URL tài liệu GitHub Docs nêu trên.
Hết hạn khi: GitHub thay đổi cơ chế `workflow_dispatch`.

### F-004
Khẳng định: Tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`, repo đã có sẵn `vnfa/analytics/` (6 file), `vnfa/market.py`, `scripts/run_analysis.py`, `scripts/collect_market.py`, `.github/workflows/analysis.yml`, `.github/workflows/collect_market.yml` và `tests/test_analytics.py`; chưa có `vnfa/yuanta_edge.py` và chưa có workflow probe Yuanta/Fmarket.
Nhãn: V-CODE
Bằng chứng: `ls -la .github/workflows vnfa vnfa/analytics scripts tests` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:50:00Z
Cách kiểm lại: Chạy `ls -la .github/workflows vnfa vnfa/analytics`.
Hết hạn khi: Có PR mới thêm/xóa các file này trên `main`.

### F-005
Khẳng định: Bộ kiểm thử offline gốc của repo đạt 142/142 Python tests (`pytest`) và 29/29 Node tests (`node --test tests/test_dashboard_ui.mjs`); sau khi thêm `tests/test_probes.py`, đạt 147/147 Python tests và 29/29 Node tests.
Nhãn: V-LIVE
Bằng chứng: `.venv/bin/python -m pytest -q` (142 passed in 16.05s; sau thêm test: 147 passed in 15.69s) và `node --test tests/test_dashboard_ui.mjs` (pass 29, fail 0).
Thời điểm xác minh (UTC): 2026-12-04T10:08:00Z
Cách kiểm lại: Chạy `.venv/bin/python -m pytest -q && node --test tests/test_dashboard_ui.mjs`.
Hết hạn khi: Code hoặc test thay đổi.

### F-006
Khẳng định: Kiểm tra ngân sách dung lượng `data/` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11` trả trạng thái `warn` (exit 0, 0 lỗi): 97 tệp, tổng `28.612 MB` (vượt mức cảnh báo `25.0 MB`, dưới ngưỡng cứng `80.0 MB`), tệp lớn nhất `research_observations/part-000002.csv` (`8.0 MB`, dưới ngưỡng cứng `20.0 MB`), dự phóng 90 ngày `42.584 MB`.
Nhãn: V-DATA
Bằng chứng: `.venv/bin/python scripts/check_data_budget.py --data-dir data` trên commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:52:00Z
Cách kiểm lại: Chạy `python scripts/check_data_budget.py --data-dir data`.
Hết hạn khi: Thư mục `data/` có commit mới từ workflow `daily.yml`.

### F-007
Khẳng định: `data/funds.csv` chứa đúng 73 quỹ mở thuộc 27 công ty quản lý quỹ: 35 `STOCK`, 27 `BOND`, 11 `BALANCED`; 21/73 quỹ có `code` khác `short_name` (ví dụ `VFMVF1`=`DCDS`, `VMPF`=`VMEEF`).
Nhãn: V-DATA
Bằng chứng: Đọc `data/funds.csv` và `data/profile.csv` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11` bằng Python (`pandas.read_csv(..., sep=';')`).
Thời điểm xác minh (UTC): 2026-12-04T09:52:00Z
Cách kiểm lại: `python -c "import pandas as pd; f=pd.read_csv('data/funds.csv',sep=';'); print(len(f), f['asset_code'].value_counts().to_dict(), f['mgmt_co'].nunique())"`.
Hết hạn khi: Fmarket thêm hoặc gỡ quỹ trong lần chạy `daily.yml` mới.

### F-008
Khẳng định: `data/nav.csv` có 47.121 dòng, 59 quỹ, 0 dòng trùng lặp, 0 khóa xung đột, khoảng ngày `2004-05-20` đến `2025-10-31` (phân bố ngày cuối mỗi quỹ: `2025-10-28`: 1, `2025-10-29`: 2, `2025-10-30`: 12, `2025-10-31`: 44). `data/last_run.json` ngày `2026-12-04` ghi nhận `n_nav_funds=73`, `n_nav_history_empty=14`, `n_nav_history_failed=0`, `n_nav_history_out_of_range_rows=47062`, `n_nav_history_rows_accepted=59`, `nav_history_max_effective_date=2025-10-31`, `nav_rows_new=0`.
Nhãn: V-DATA
Bằng chứng: Đọc `data/nav.csv` và `data/last_run.json` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:52:00Z
Cách kiểm lại: Đọc `data/last_run.json` và chạy kiểm kê `data/nav.csv`.
Hết hạn khi: Collector thu được dòng NAV lịch sử mới hơn `2025-10-31`.

### F-009
Khẳng định: 14 quỹ thiếu trong `data/nav.csv` là `ABEF`, `ACBCBOND`, `ACBCSFUND`, `AEIF`, `DCBA`, `KSIF`, `LHFCF`, `LPLF`, `MADEF`, `SSIPDF`, `UMMF`, `USIF`, `VBIF`, `VCBFCFO`; trong `data/source_runs.csv`, 100% các lần gọi `POST /product/get-nav-history` cho 14 quỹ này đều trả HTTP `200` với `status=empty_response` (`record_count=0`). Ít nhất 3 quỹ có `first_issue_date` sau `2025-10-31` (`AEIF`: `2026-05-11`, `DCBA`: `2026-07-29`, `VCBFCFO`: `2026-09-15`).
Nhãn: V-DATA
Bằng chứng: Truy vấn `data/nav.csv`, `data/profile.csv`, `data/source_runs.csv` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:56:00Z
Cách kiểm lại: Xem lệnh tái lập trong `docs/agent/evidence/stage2_fmarket_audit_20261204.md`.
Hết hạn khi: Fmarket trả dữ liệu lịch sử cho các quỹ này.

### F-010
Khẳng định: Hiệu chỉnh bàn giao cũ (G2): KHÔNG có quỹ nào thiếu trong `data/nav_snapshots.csv` — toàn bộ 73/73 quỹ đều có dữ liệu snapshot dương, không null (`1591` dòng, 22 ngày quan sát từ `2026-10-27` đến `2026-12-04`). Ba quỹ `ACBCBOND`, `ACBCSFUND`, `VCBFCFO` bị xếp `NO_NAV` trong `reports/analysis/eligibility.csv` (ngày `2026-12-02`) là vì mới có snapshot từ `2026-11-20` (`snap_span_days=12 < min_snapshot_span_days=14` tại `vnfa/analytics/eligibility.py:19`), không phải do không có snapshot. Ba quỹ thiếu trong `data/allocation.csv` là `ACBCBOND`, `ACBCSFUND`, `MADEF`.
Nhãn: V-DATA
Bằng chứng: Đọc `data/nav_snapshots.csv`, `data/allocation.csv`, `reports/analysis/eligibility.csv`, và `vnfa/analytics/eligibility.py:16-55` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:54:00Z
Cách kiểm lại: Kiểm tra `set(funds['code']) - set(snaps['fund'])` và đọc `vnfa/analytics/eligibility.py:16-55`.
Hết hạn khi: Có quỹ mới thêm vào `funds.csv` chưa có snapshot hoặc ngưỡng `eligibility.py` thay đổi.

### F-011
Khẳng định: `data/nav_snapshots.csv` thiếu 17 ngày lịch trong đoạn `2026-10-27..2026-12-04`: 16 ngày `2026-11-04..2026-11-19` (do 17 lần chạy `daily.yml` liên tiếp fail từ run `41794906406` đến `44706314609`, được khắc phục bởi PR #10 merge ngày `2026-11-20T10:11:43Z`) và ngày `2026-12-01` (do lịch cron `daily.yml` run `46708277439` chạy trễ tới `2026-12-01T17:52:53Z` = `2026-12-02 00:52:53 ICT`, nên được ghi vào ngày quan sát `2026-12-02`).
Nhãn: V-LIVE
Bằng chứng: `gh run list --workflow 397764251 --limit 40`, `gh api repos/FTU-kudo/VN_Fund_Analysis/actions/runs/{41794906406,44706314609,46708277439}`, `gh pr view 10`, đối chiếu `data/nav_snapshots.csv` và `data/research_observations/part-*.csv`.
Thời điểm xác minh (UTC): 2026-12-04T09:57:00Z
Cách kiểm lại: Chạy `gh run list --workflow 397764251` và kiểm tra cột `date` của `data/nav_snapshots.csv`.
Hết hạn khi: Không hết hạn (sự kiện lịch sử đã xảy ra).

### F-012
Khẳng định: Cả 10 khóa `(fund, date)` có >1 giá trị NAV trong `data/nav_snapshots.csv` đều do collector chạy 2 lần trong cùng ngày theo giờ ICT và Fmarket cập nhật NAV mới giữa 2 lần chạy: 5 quỹ ngày `2026-10-29` (`TVPF`, `UMMF`, `VCAMBF`, `VCAMDF`, `VCAMFI`; `observed_at` lúc `06:48..06:49Z` vs `07:33..07:34Z`) và 5 quỹ ngày `2026-12-02` (`MAFBAL`, `MAFEQI`, `MDI`, `VNDBF`, `VNDCF`; `observed_at` lúc `2026-12-01T17:54..17:57Z` vs `2026-12-02T06:17..06:20Z`).
Nhãn: V-DATA
Bằng chứng: Đối chiếu `data/nav_snapshots.csv` với `data/research_observations/part-*.csv` và `data/source_runs.csv` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`. Chi tiết đầy đủ tại `docs/agent/evidence/stage2_fmarket_audit_20261204.md`.
Thời điểm xác minh (UTC): 2026-12-04T09:56:00Z
Cách kiểm lại: Chạy truy vấn `nav_snapshots.csv` nối với `research_observations/part-*.csv`.
Hết hạn khi: Có thêm ngày chạy nhiều lần sinh khóa mới trong `nav_snapshots.csv`.

### F-013
Khẳng định: Đối chiếu sự thật cơ sở (G1): Website chính thức SSIAM công bố NAV ngày giao dịch `20/11/2026` cho `SSI-SCA` = `39,830.44` VND và `SSIBF` = `17,228.52` VND; giá trị trong `data/nav_snapshots.csv` ngày `2026-11-20` cho `SSISCA` (`39830.44`) và `SSIBF` (`17228.52`) khớp chính xác `0.00` VND. Website VCBF cũng công bố báo cáo NAV đều đặn suốt năm 2026 (tới `01-12-2026`). Như vậy quỹ vẫn định giá bình thường trong năm 2026 và `GET /products/{id}` của Fmarket vẫn trả NAV cập nhật, trong khi `POST /product/get-nav-history` với tham số hiện tại (`isAllData=1`) chỉ trả tối đa `2025-10-31`.
Nhãn: V-DOC
Bằng chứng: `https://www.ssi.com.vn/en/individual-customer/sca-performance` và `https://www.vcbf.com/en/open-ended-funds/open-ended-funds-of-vcbf/vcbf-blue-chip-fund/` (truy cập `2026-12-04`), đối chiếu `data/nav_snapshots.csv` tại `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T10:02:00Z
Cách kiểm lại: Mở 2 URL trên và lọc `SSISCA`, `SSIBF` ngày `2026-11-20` trong `data/nav_snapshots.csv`.
Hết hạn khi: Website SSIAM thay đổi hiển thị lịch sử gần nhất.

### F-014
Khẳng định: `vnfa/yuanta.py` định nghĩa toàn bộ 18 endpoint gọi về một host duy nhất `https://ysradarapi.yuanta.com.vn` (`vnfa/yuanta.py:42`), dùng `User-Agent: Mozilla/5.0 (X11; Linux x86_64) VN-Fund-Research/1.0` (`vnfa/yuanta.py:865`), và `get_json()` (`vnfa/yuanta.py:885-938`) không có xử lý redirect `jskey`. Ngược lại, repo tham chiếu chỉ-đọc `FTU-kudo/VN_indexes_market_breadth` (`backend/config.py:15-18`, `backend/yuanta_api.py:143-199`) dùng host `https://ysradar.yuanta.com.vn` cho `list_index`, `list_stock_info`, `/v2/tradingview/history`, dùng `ysradarapi.yuanta.com.vn` cho `financial_statement/report`, dùng User-Agent Chrome và đi theo HTML redirect `jskey` (tối đa 3 hops, chỉ HTTPS, chỉ 2 host Yuanta).
Nhãn: V-CODE
Bằng chứng: `vnfa/yuanta.py:42,858-938,966-1255` tại `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`; `FTU-kudo/VN_indexes_market_breadth` (`backend/config.py:15-18,57`, `backend/yuanta_api.py:143-199`, `tests/test_challenge.py`), đọc qua `gh api` ngày `2026-12-04`.
Thời điểm xác minh (UTC): 2026-12-04T09:55:00Z
Cách kiểm lại: Đọc trực tiếp các dòng mã đã trích dẫn.
Hết hạn khi: Một trong hai repo cập nhật client Yuanta.

### F-015
Khẳng định: Khi truy cập `https://ysradar.yuanta.com.vn/robots.txt` qua công cụ web (`fetch_page`), máy chủ edge Yuanta đã thực hiện redirect kèm tham số `?jskey=<REDACTED>` trước khi trả nội dung `User-Agent: * / Allow: /`.
Nhãn: V-LIVE
Bằng chứng: Kết quả `fetch_page("https://ysradar.yuanta.com.vn/robots.txt")` ngày `2026-12-04`, URL đích chứa `?jskey=<REDACTED>` (đã che token).
Thời điểm xác minh (UTC): 2026-12-04T09:58:00Z
Cách kiểm lại: Gọi HTTP tới `https://ysradar.yuanta.com.vn/robots.txt` từ mạng ngoài hoặc chạy workflow `Yuanta endpoint probe`.
Hết hạn khi: Yuanta thay đổi cấu hình edge/WAF.

### F-016
Khẳng định: Lần chạy gần nhất của `Yuanta 3-exchange stock scanner` (run `46201621769`, `2026-11-28T23:26:40Z..23:32:15Z`, job `141154891917`) thất bại ở step `Run Yuanta 3-exchange scanner (Pages 1-5 + Parquet + .json.gz)` sau 5m35s với `Process completed with exit code 1` (annotation `.github#140`), không có artifact được tải lên, và vẫn ghi cache `yuanta-lake-v1-46201621769` (`382,151,918` bytes). Hiện tại repo có 2 cache Yuanta: `yuanta-lake-v1-44958957409` (`382,235,063` bytes, run thành công 2026-11-22) và `yuanta-lake-v1-46201621769`. Thông điệp ngoại lệ nguyên văn trong step fail là `UNVERIFIED` do hạn chế F-002.
Nhãn: V-LIVE
Bằng chứng: `gh run view 46201621769`, `gh api repos/FTU-kudo/VN_Fund_Analysis/check-runs/141154891917`, `gh api repos/FTU-kudo/VN_Fund_Analysis/actions/caches`.
Thời điểm xác minh (UTC): 2026-12-04T09:53:00Z
Cách kiểm lại: Chạy lại các lệnh `gh` nêu trên; đọc log thật trên GitHub Actions UI cho run `46201621769`.
Hết hạn khi: GitHub xóa log/cache quá hạn lưu trữ.

### F-017
Khẳng định: Danh mục cổ phiếu `data/holdings/` (46 quỹ) có độ phủ Top-10 trung vị `49.28%` (`0.02%..63.95%`), `update_date` trong khoảng `2026-11-10..2026-11-13` (tuổi `21..24` ngày so với `2026-12-04`, 0 quỹ vượt ngưỡng 45 ngày). Danh mục trái phiếu `data/bonds/` (35 quỹ, 56 mã trái phiếu duy nhất ở kỳ công bố gần nhất) có độ phủ trung vị `42.96%` (`3.90%..96.49%`), `update_date` `2026-10-09..2026-11-13`, trong đó 1 quỹ (`MBVF`, `update_date=2026-10-09`, tuổi 56 ngày) vượt ngưỡng 45 ngày.
Nhãn: V-DATA
Bằng chứng: Script kiểm kê Python chạy trên `data/holdings/*.csv` và `data/bonds/*.csv` tại commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`.
Thời điểm xác minh (UTC): 2026-12-04T09:52:00Z
Cách kiểm lại: Chạy lại lệnh kiểm kê trong `docs/agent/evidence/stage2_fmarket_audit_20261204.md`.
Hết hạn khi: `daily.yml` ghi kỳ công bố danh mục mới.

### F-018
Khẳng định: Theo tài liệu chính thức UBCKNN, tính đến cuối tháng 9/2025 Việt Nam có 43 công ty quản lý quỹ và 126 quỹ đầu tư chứng khoán được cấp phép, trong đó có 91 quỹ đại chúng. Theo tài liệu chính thức HOSE năm 2026, có ít nhất 14 mã ETF niêm yết trên HOSE (`E1VFVN30`, `FUEDCMID`, `FUEFCV50`, `FUEKIV30`, `FUEKIVFS`, `FUEKIVND`, `FUEMAV30`, `FUEMAVND`, `FUESSV30`, `FUESSV50`, `FUESSVFL`, `FUETCC50`, `FUEVFVND`, `FUEVN100`) và 1 quỹ ETF mới nộp hồ sơ niêm yết ngày `26/10/2026` (`Quỹ ETF VCAM GROWTH VNDIVIDEND`). Không có ETF nào trong 14 mã trên xuất hiện trong `data/funds.csv`.
Nhãn: V-DOC
Bằng chứng: Dự thảo Tờ trình UBCKNN (`https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620160840&dID=167881&filename=1.+Du+thao+to+trinh+Bo.pdf`), Thống kê giao dịch tự doanh HOSE 01/06/2026 (`https://staticfile.hsx.vn/Uploads/UploadDocuments/2466806/20260601%20-%20Thong%20ke%20Giao%20Dich%20Tu%20doanh.pdf`), CBTT `FUEFCV50` ngày 24/04/2026 (`https://www.hsx.vn/vi/tin-tuc/fuefcv50-ket-thuc-giao-dich-hoan-doi-ngay-23-04-2026/2456745`), HOSE Niêm yết mới (`https://www1.hsx.vn/vi/quan-ly-niem-yet/niem-yet-moi`), truy cập `2026-12-04`.
Thời điểm xác minh (UTC): 2026-12-04T10:03:00Z
Cách kiểm lại: Truy cập các URL chính thức trên và so với `data/funds.csv`.
Hết hạn khi: HOSE/UBCKNN cấp phép thêm hoặc hủy niêm yết quỹ.

### F-019
Khẳng định: Điều khoản sử dụng công khai của Fmarket (`fmarket.vn`) giới hạn quyền truy cập cho sử dụng cá nhân và cấm sử dụng cho mục đích thương mại khi chưa có sự cho phép của công ty Fincorp. `fmarket.vn/robots.txt` chỉ chặn `/assets/params/`, `/blog/ket-qua-tim-kiem/*`, `/help-center/ket-qua-tim-kiem/*`.
Nhãn: V-DOC
Bằng chứng: `https://fmarket.vn/legal?tab=privacy` và `https://fmarket.vn/robots.txt`, truy cập `2026-12-04`.
Thời điểm xác minh (UTC): 2026-12-04T09:59:00Z
Cách kiểm lại: Truy cập 2 URL trên.
Hết hạn khi: Fincorp/Fmarket cập nhật Điều khoản sử dụng hoặc `robots.txt`.

### F-020
Khẳng định: Trong `vnfa/analytics/` và `vnfa/market.py` (commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`), có 3 điểm cần lưu ý trước khi dùng kết quả phân tích chính thức: (1) `vnfa/analytics/performance.py:67-80` vẫn tính và xuất `ann_vol` cho cửa sổ `< 180` ngày dù đã đặt `ann_return/sharpe/sortino/calmar = NaN`; (2) `vnfa/analytics/portfolio.py:72-78` suy ra mã tổ chức phát hành trái phiếu bằng tiền tố chữ cái (`^[A-Z]+`) chưa qua đối chiếu toàn bộ 56 mã với HNX/VSDC (ví dụ `KBCL12601` cho tiền tố `KBCL`); (3) `vnfa/market.py:29` chỉ liệt kê 9 mã `DEFAULT_ETFS` (thiếu 6 mã ETF đã xác minh trên HOSE 2026 là `FUEFCV50`, `FUEKIVFS`, `FUEKIVND`, `FUEMAVND`, `FUESSV50`, `FUETCC50`, và chứa `FUEIP100` chưa xác minh tình trạng niêm yết 2026).
Nhãn: V-CODE
Bằng chứng: `vnfa/analytics/performance.py:67-80`, `vnfa/analytics/portfolio.py:72-78`, `vnfa/market.py:29` tại `9fbc54258e9d3cd7d3202d66d7424f70092ddf11`; đối chiếu F-018.
Thời điểm xác minh (UTC): 2026-12-04T10:05:00Z
Cách kiểm lại: Đọc 3 vị trí code nêu trên.
Hết hạn khi: Các mô-đun này được cập nhật.

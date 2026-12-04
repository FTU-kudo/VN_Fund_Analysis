# Nhật ký quyết định thiết kế (`DECISIONS.md`)

---

### D-001 — Giữ nguyên nhánh làm việc hiện tại `arena/aac33cfc-vn-fund-analysis`
- **Bối cảnh:** Master Prompt mục 2.4 nhắc quy ước tên nhánh `agent/<mô-tả-ngắn>`, trong khi môi trường phiên làm việc Arena cố định nhánh theo phiên là `arena/aac33cfc-vn-fund-analysis` (tách từ commit `9fbc54258e9d3cd7d3202d66d7424f70092ddf11` của `main`) và cấm đổi/tạo nhánh khác.
- **Phương án:** (1) Làm việc, commit, push và mở PR trực tiếp từ `arena/aac33cfc-vn-fund-analysis` vào `main`; (2) Tạo nhánh mới (vi phạm ràng buộc hạ tầng phiên).
- **Lựa chọn:** Phương án (1). Vẫn tuân thủ đầy đủ nguyên tắc an toàn Git: không push trực tiếp vào `main`, không force-push, không tự merge PR.
- **Hệ quả:** PR mở từ `arena/aac33cfc-vn-fund-analysis` → `main`, gọn một mục đích, có đầy đủ bằng chứng.
- **Người duyệt:** Hệ thống / Chủ repo review qua PR.

### D-002 — Không sửa `vnfa/yuanta.py` để thêm xử lý `jskey` trước khi có bằng chứng `V-LIVE`
- **Bối cảnh:** Đọc code cho thấy `vnfa/yuanta.py` chưa có xử lý challenge `jskey` (`F-014`) và truy cập web `ysradar.yuanta.com.vn/robots.txt` có redirect `?jskey=` (`F-015`). Tuy nhiên chưa có bằng chứng `V-LIVE` từ GitHub Actions runner trên `ysradarapi.yuanta.com.vn` và chưa đọc được log run `46201621769` (`F-002`, `OQ-001`).
- **Phương án:** (1) Thêm ngay code xử lý `jskey` vào `vnfa/yuanta.py`; (2) Tạo script + workflow probe read-only trước, chạy trên runner để thu bằng chứng `V-LIVE`, rồi mới quyết định sửa tối thiểu ở PR tiếp theo.
- **Lựa chọn:** Phương án (2), tuân thủ trực tiếp Master Prompt mục 1.7 (*"Nếu 1.3 cho thấy client hiện tại không bị challenge, không thêm code xử lý 'cho chắc'"*) và mục 6.
- **Hệ quả:** Không rủi ro đưa logic chưa kiểm chứng vào collector sản xuất; PR hiện tại an toàn 100% và sẵn sàng chạy probe ngay sau khi merge.
- **Người duyệt:** Chủ repo review qua PR.

### D-003 — Tách riêng 2 workflow chẩn đoán read-only (`yuanta_probe.yml` và `fmarket_probe.yml`)
- **Bối cảnh:** Sandbox không kết nối trực tiếp tới Yuanta và Fmarket (`F-001`), và `workflow_dispatch` chỉ kích hoạt được sau khi workflow có mặt trên `main` (`F-003`).
- **Phương án:** (1) Gộp chung một workflow chẩn đoán; (2) Tách riêng `Yuanta endpoint probe` (Giai đoạn 1: mục 1.3, 1.4, 1.6) và `Fmarket NAV history diagnostic` (Giai đoạn 2: mục 2.2, 2.3), cả hai đều `permissions: contents: read`, không ghi `data/`, không commit, ghim action SHA từ workflow hiện có, tôn trọng `[http].delay_seconds` và `[http].timeout_seconds` trong `config.toml`, và ghi báo cáo Markdown đã làm sạch vào cả `$GITHUB_STEP_SUMMARY` lẫn artifact.
- **Lựa chọn:** Phương án (2), bám sát tên workflow và cấu trúc giai đoạn trong Master Prompt mục 1.3 và 2.2.
- **Hệ quả:** Chủ repo có thể chạy độc lập từng chẩn đoán, xem trực tiếp bảng kết quả sạch ngay trên trang Actions Summary mà không cần tải file thô, và agent/chủ repo dễ lưu vào `docs/agent/evidence/`.
- **Người duyệt:** Chủ repo review qua PR.

### D-004 — Không sửa tay thư mục `data/`, không chỉnh `vnfa/analytics/` và không xóa `VN_Fund_Analysis_analytics.zip` trong đợt này
- **Bối cảnh:** Phát hiện 10 khóa xung đột trong `data/nav_snapshots.csv` (`F-012`), `ann_vol` vẫn được tính ở `< 180` ngày trong `vnfa/analytics/performance.py` (`F-020`), và tệp lưu trữ `VN_Fund_Analysis_analytics.zip` nằm ở thư mục gốc.
- **Lựa chọn:** Ghi nhận đầy đủ bằng chứng vào `FACTS.md` và `OPEN_QUESTIONS.md` (`OQ-004`, `OQ-009`), giữ nguyên toàn bộ `data/` và code phân tích hiện hữu cho đến khi chủ repo duyệt quy tắc xử lý (tuân thủ mục 2.5 và mục 8.3/8.5).
- **Hệ quả:** Không làm sai lệch dữ liệu gốc hoặc vi phạm phạm vi PR chẩn đoán GĐ0–GĐ2.
- **Người duyệt:** Chủ repo.

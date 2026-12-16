# Thay đổi danh mục quỹ mở — 2026-12-16

- Quỹ kiểm tra đầy đủ: **73/73** (lỗi: 0; ghi một phần: 0)
- Quỹ có vị thế Top-N thay đổi: **1** | Ghi mốc lần đầu: 0
- Cập nhật trường công bố không đổi vị thế: cổ phiếu 45, trái phiếu 0; không suy ra giao dịch.
- Cảnh báo chất lượng dữ liệu: **1** quỹ cổ phiếu/cân bằng trả về danh mục rỗng; không suy ra là không nắm giữ.
- Lịch sử NAV: 14 phản hồi rỗng; 0 dòng mới/điều chỉnh. Ngày nguồn mới nhất trong các dòng nhận: 2025-10-31; thành công không bảo đảm nguồn mới.
- Validation: **293** report; 0 lỗi cứng; 601 cảnh báo; 0 dataset phụ bị từ chối.
- Provenance: **422** observation rows appended; observed/published times không biết được giữ trống, không suy ra từ kỳ hiệu lực.
- Source trace: **147** request events appended; trạng thái này không xác nhận điều khoản sử dụng hoặc độ đầy đủ của nguồn.
- Bảng bổ sung trả rỗng (allocation: 3, industry: 28); snapshot cũ được giữ lại, không xem là dữ liệu hiện tại hoặc tỷ trọng 0.

## Tăng vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| KDH | 1 | 0 | 0 | 0 | 0 | +21.8 |

## Giảm vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| VNM | 0 | 1 | 0 | 0 | 0 | -40.0 |

## Thay đổi chưa xác nhận / thiếu giá trị ước tính

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| FPT | 0 | 0 | 1 | 1 | 0 | — |
| STB | 0 | 0 | 1 | 0 | 0 | — |

## Watchlist (FPT, HPG, MBB)

- **FPT** | TVPF (NTP AM): Tỷ trọng đổi — chưa suy ra giao dịch | tỷ trọng 5.20% → 4.40% | cờ: `WEIGHT_ONLY_UNCONFIRMED`
- **FPT** | VNDAF (IPA PARTNER): Vào top 10 | tỷ trọng – → 1.96%
- **HPG** | VNDAF (IPA PARTNER): Rời top 10 | tỷ trọng 3.84% → –

## Chi tiết theo quỹ

### TVPF (NTP AM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| FPT | Tỷ trọng đổi — chưa suy ra giao dịch | weight / WEIGHT_ONLY_UNCONFIRMED | 5.20% → 4.40% |  | — |
| STB | Tỷ trọng đổi — chưa suy ra giao dịch | weight / WEIGHT_ONLY_UNCONFIRMED | 4.80% → 5.60% |  | — |

### VNDAF (IPA PARTNER)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VNM | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 18.60% → 4.35% | -76.9% | -40.0 |
| KDH | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 9.41% → 17.95% | +77.7% | +21.8 |
| DXG | Vào top 10 | rank | – → 4.44% |  | — |
| HCM | Vào top 10 | rank | – → 1.38% |  | — |
| FPT | Vào top 10 | rank | – → 1.96% |  | — |
| HPG | Rời top 10 | rank | 3.84% → – |  | — |
| NLG | Rời top 10 | rank | 4.14% → – |  | — |
| PVS | Vào top 10 | rank | – → 4.68% |  | — |
| VCB | Rời top 10 | rank | 3.81% → – |  | — |

## Lưu ý

- Fmarket chỉ công bố **top 10** cổ phiếu mỗi quỹ: "Vào/Rời top 10" chưa chắc là mua mới/bán hết.
- Tăng/giảm vị thế là **suy luận** từ khối lượng sau khi dùng trung vị các mã chung làm proxy quy mô quỹ; không phải dữ liệu lệnh hay xác nhận giao dịch.
- Khi có dưới 4 mã chung với khối lượng hợp lệ, không thể tách đáng tin thay đổi vị thế khỏi dòng tiền vào/ra; hệ thống gắn "Chưa xác nhận" và loại khỏi dòng tiền ròng.
- Khi chỉ có tỷ trọng mà thiếu khối lượng, tỷ trọng có thể đổi do giá, dòng tiền hoặc corporate actions; hệ thống chỉ ghi "Tỷ trọng đổi — chưa suy ra giao dịch".
- "Nghi do quyền" là heuristic từ các quỹ cùng đổi khối lượng gần nhau (cổ tức cổ phiếu, thưởng, chia tách); chưa được xác minh bằng lịch corporate actions chính thức.
- Giá trị nắm giữ ước tính theo giá tại kỳ báo cáo, không phải giá mua/bán thực tế. Sidecar provenance tách effective/published/observed/ingested; legacy observed_date chỉ có độ chính xác theo ngày, còn ngày mirror commit là xấp xỉ và không PIT-safe.

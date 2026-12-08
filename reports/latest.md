# Thay đổi danh mục quỹ mở — 2026-12-08

- Quỹ kiểm tra đầy đủ: **73/73** (lỗi: 0; ghi một phần: 0)
- Quỹ có vị thế Top-N thay đổi: **12** | Ghi mốc lần đầu: 0
- Cập nhật trường công bố không đổi vị thế: cổ phiếu 34, trái phiếu 2; không suy ra giao dịch.
- Cảnh báo chất lượng dữ liệu: **1** quỹ cổ phiếu/cân bằng trả về danh mục rỗng; không suy ra là không nắm giữ.
- Lịch sử NAV: 14 phản hồi rỗng; 0 dòng mới/điều chỉnh. Ngày nguồn mới nhất trong các dòng nhận: 2025-10-31; thành công không bảo đảm nguồn mới.
- Validation: **293** report; 0 lỗi cứng; 601 cảnh báo; 0 dataset phụ bị từ chối.
- Provenance: **1939** observation rows appended; observed/published times không biết được giữ trống, không suy ra từ kỳ hiệu lực.
- Source trace: **147** request events appended; trạng thái này không xác nhận điều khoản sử dụng hoặc độ đầy đủ của nguồn.
- Bảng bổ sung trả rỗng (allocation: 3, industry: 28); snapshot cũ được giữ lại, không xem là dữ liệu hiện tại hoặc tỷ trọng 0.

## Tăng vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| MWG | 1 | 1 | 0 | 0 | 0 | +12.4 |
| MBB | 1 | 0 | 0 | 1 | 0 | +1.3 |
| VIX | 1 | 0 | 0 | 0 | 0 | +0.3 |

## Giảm vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| BVH | 0 | 1 | 0 | 0 | 0 | -24.9 |
| REE | 0 | 1 | 0 | 0 | 0 | -9.2 |
| VRE | 0 | 1 | 0 | 0 | 0 | -6.4 |
| TCB | 0 | 1 | 0 | 0 | 0 | -2.3 |
| HPG | 0 | 1 | 0 | 0 | 0 | -2.2 |
| VPB | 0 | 1 | 0 | 0 | 1 | -1.0 |

## Watchlist (FPT, HPG, MBB)

- **FPT** | BVFED (BAOVIETFUND): Đổi đồng loạt (ước tính) | tỷ trọng 5.40% → 5.22% | KL +5.3% | ~+0.7 tỷ (ước tính) | cờ: `PRORATA`
- **HPG** | BVFED (BAOVIETFUND): Giảm vị thế (suy luận) | tỷ trọng 10.00% → 9.68% | KL -3.0% | ~-2.2 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | VESAF (VINACAPITAL): Đổi đồng loạt (ước tính) | tỷ trọng 6.36% → 6.86% | KL +7.9% | ~+10.9 tỷ (ước tính) | cờ: `PRORATA`
- **MBB** | BVFED (BAOVIETFUND): Tăng vị thế (suy luận) | tỷ trọng 5.27% → 5.98% | KL +14.5% | ~+1.3 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **MBB** | TCGF (TCAM): Vào top 10 | tỷ trọng – → 4.38%
- **MBB** | VESAF (VINACAPITAL): Đổi đồng loạt (ước tính) | tỷ trọng 6.42% → 6.85% | KL +7.3% | ~+10.2 tỷ (ước tính) | cờ: `PRORATA`

## Chi tiết theo quỹ

### ABEF (ABF)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VHM | Rời top 10 | rank | 3.96% → – |  | — |
| VPL | Vào top 10 | rank | – → 4.22% |  | — |

### AEIF (AMBER CAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| BID | Rời top 10 | rank | 0.74% → – |  | — |
| POW | Vào top 10 | rank | – → 0.71% |  | — |

### BVFED (BAOVIETFUND)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| TCB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.32% → 4.68% | -10.7% | -2.3 |
| HPG | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 10.00% → 9.68% | -3.0% | -2.2 |
| HDB | Đổi đồng loạt (ước tính) | volume / PRORATA | 5.63% → 6.19% | +10.2% | +1.6 |
| MWG | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.42% → 4.09% | -5.8% | -1.3 |
| MBB | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.27% → 5.98% | +14.5% | +1.3 |
| VPB | Đổi đồng loạt (ước tính) | volume / PRORATA | 6.36% → 6.35% | +7.2% | +1.2 |
| SHB | Đổi đồng loạt (ước tính) | volume / PRORATA | 4.17% → 4.55% | +8.5% | +1.0 |
| FPT | Đổi đồng loạt (ước tính) | volume / PRORATA | 5.40% → 5.22% | +5.3% | +0.7 |
| MSN | Rời top 10 | rank | 2.73% → – |  | — |
| LPB | Vào top 10 | rank | – → 3.09% |  | — |

### BVPF (BAOVIETFUND)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VCB | Vào top 10 | rank | – → 4.61% |  | — |
| VIB | Rời top 10 | rank | 4.47% → – |  | — |

### KDEF (KIM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VPB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.20% → 3.09% | -22.0% | -1.0 |

### LHCDF (LIGHTHOUSE CAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VIX | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.73% → 4.37% | +14.9% | +0.3 |
| HHS | Vào top 10 | rank | – → 3.21% |  | — |

### MAFBAL (MANULIFE INVESTMENTS)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| HDB | Vào top 10 | rank | – → 1.71% |  | — |

### MDI (MANULIFE INVESTMENTS)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| CTG | Vào top 10 | rank | – → 1.73% |  | — |
| VPB | Rời top 10 | rank | 1.76% → – |  | — |

### TCGF (TCAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| HHS | Vào top 10 | rank | – → 3.87% |  | — |
| HHV | Vào top 10 | rank | – → 3.95% |  | — |
| MBB | Vào top 10 | rank | – → 4.38% |  | — |
| OCB | Vào top 10 | rank | – → 4.21% |  | — |
| SHB | Rời top 10 | rank | 0.41% → – |  | — |
| TCX | Rời top 10 | rank | 0.53% → – |  | — |
| VCK | Vào top 10 | rank | – → 4.21% |  | — |
| VSC | Rời top 10 | rank | 3.29% → – |  | — |

### VESAF (VINACAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| BVH | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 6.15% → 4.68% | -14.3% | -24.9 |
| MWG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.96% → 6.90% | +17.4% | +13.7 |
| HPG | Đổi đồng loạt (ước tính) | volume / PRORATA | 6.36% → 6.86% | +7.9% | +10.9 |
| MBB | Đổi đồng loạt (ước tính) | volume / PRORATA | 6.42% → 6.85% | +7.3% | +10.2 |
| REE | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.27% → 4.30% | -2.8% | -9.2 |
| CTR | Đổi đồng loạt (ước tính) | volume / PRORATA | 4.28% → 4.33% | +8.9% | +7.7 |
| VCB | Đổi đồng loạt (ước tính) | volume / PRORATA | 5.43% → 5.36% | +6.7% | +7.3 |
| VRE | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.24% → 4.42% | +0.0% | -6.4 |
| CTG | Đổi đồng loạt (ước tính) | volume / PRORATA | 4.98% → 5.41% | +5.1% | +5.7 |
| ACB | Rời top 10 | rank | 4.46% → – |  | — |
| IDC | Vào top 10 | rank | – → 4.32% |  | — |

## Lưu ý

- Fmarket chỉ công bố **top 10** cổ phiếu mỗi quỹ: "Vào/Rời top 10" chưa chắc là mua mới/bán hết.
- Tăng/giảm vị thế là **suy luận** từ khối lượng sau khi dùng trung vị các mã chung làm proxy quy mô quỹ; không phải dữ liệu lệnh hay xác nhận giao dịch.
- Khi có dưới 4 mã chung với khối lượng hợp lệ, không thể tách đáng tin thay đổi vị thế khỏi dòng tiền vào/ra; hệ thống gắn "Chưa xác nhận" và loại khỏi dòng tiền ròng.
- Khi chỉ có tỷ trọng mà thiếu khối lượng, tỷ trọng có thể đổi do giá, dòng tiền hoặc corporate actions; hệ thống chỉ ghi "Tỷ trọng đổi — chưa suy ra giao dịch".
- "Nghi do quyền" là heuristic từ các quỹ cùng đổi khối lượng gần nhau (cổ tức cổ phiếu, thưởng, chia tách); chưa được xác minh bằng lịch corporate actions chính thức.
- Giá trị nắm giữ ước tính theo giá tại kỳ báo cáo, không phải giá mua/bán thực tế. Sidecar provenance tách effective/published/observed/ingested; legacy observed_date chỉ có độ chính xác theo ngày, còn ngày mirror commit là xấp xỉ và không PIT-safe.

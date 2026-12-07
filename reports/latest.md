# Thay đổi danh mục quỹ mở — 2026-12-07

- Quỹ kiểm tra đầy đủ: **73/73** (lỗi: 0; ghi một phần: 0)
- Quỹ có vị thế Top-N thay đổi: **16** | Ghi mốc lần đầu: 0
- Cập nhật trường công bố không đổi vị thế: cổ phiếu 30, trái phiếu 0; không suy ra giao dịch.
- Cảnh báo chất lượng dữ liệu: **1** quỹ cổ phiếu/cân bằng trả về danh mục rỗng; không suy ra là không nắm giữ.
- Lịch sử NAV: 14 phản hồi rỗng; 0 dòng mới/điều chỉnh. Ngày nguồn mới nhất trong các dòng nhận: 2025-10-31; thành công không bảo đảm nguồn mới.
- Validation: **293** report; 0 lỗi cứng; 599 cảnh báo; 0 dataset phụ bị từ chối.
- Provenance: **1941** observation rows appended; observed/published times không biết được giữ trống, không suy ra từ kỳ hiệu lực.
- Source trace: **147** request events appended; trạng thái này không xác nhận điều khoản sử dụng hoặc độ đầy đủ của nguồn.
- Bảng bổ sung trả rỗng (allocation: 3, industry: 28); snapshot cũ được giữ lại, không xem là dữ liệu hiện tại hoặc tỷ trọng 0.

## Tăng vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| HPG | 2 | 2 | 1 | 1 | 1 | +13.3 |
| CTG | 2 | 0 | 0 | 0 | 1 | +7.9 |
| MWG | 1 | 0 | 0 | 1 | 0 | +4.3 |
| TCX | 1 | 0 | 0 | 0 | 0 | +4.2 |
| LPB | 1 | 0 | 0 | 0 | 0 | +1.6 |
| TCB | 2 | 0 | 0 | 0 | 1 | +1.5 |
| PHP | 1 | 0 | 0 | 1 | 0 | +1.0 |
| STB | 1 | 0 | 0 | 1 | 0 | +0.3 |
| TV2 | 1 | 0 | 0 | 0 | 0 | +0.1 |

## Giảm vị thế ròng ước tính: lớn nhất

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| VCB | 0 | 4 | 0 | 1 | 2 | -35.1 |
| VPB | 0 | 2 | 0 | 1 | 2 | -12.1 |
| BID | 1 | 1 | 0 | 0 | 2 | -8.0 |
| HDB | 0 | 1 | 0 | 2 | 1 | -5.5 |
| CTD | 0 | 1 | 1 | 0 | 0 | -4.7 |
| MBB | 0 | 3 | 0 | 1 | 0 | -1.9 |
| ACB | 0 | 1 | 0 | 0 | 0 | -0.8 |
| VIC | 0 | 1 | 0 | 1 | 0 | -0.3 |
| FPT | 0 | 1 | 0 | 0 | 1 | -0.3 |

## Thay đổi chưa xác nhận / thiếu giá trị ước tính

| Mã | Tăng vị thế* | Giảm vị thế* | Chưa xác nhận | Vào top 10 | Rời top 10 | Ròng ước tính (tỷ đồng) |
|---|---:|---:|---:|---:|---:|---:|
| CTD | 0 | 1 | 1 | 0 | 0 | -4.7 |
| HPG | 2 | 2 | 1 | 1 | 1 | +13.3 |
| VND | 0 | 0 | 1 | 0 | 0 | — |

## Watchlist (FPT, HPG, MBB)

- **FPT** | GDEGF (HDCAPITAL): Rời top 10 | tỷ trọng 3.97% → –
- **FPT** | LPLF (LPBA): Giảm vị thế (suy luận) | tỷ trọng 5.13% → 1.99% | KL -56.0% | ~-0.3 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | ENF (EASTSPRING VIET NAM): Tăng vị thế (suy luận) | tỷ trọng 2.10% → 3.03% | KL +45.4% | ~+0.6 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | EVESG (EASTSPRING VIET NAM): Tăng vị thế (suy luận) | tỷ trọng 3.39% → 4.07% | KL +18.1% | ~+14.7 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | GDEGF (HDCAPITAL): Giảm vị thế (suy luận) | tỷ trọng 8.73% → 4.50% | KL -48.3% | ~-1.7 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | LPLF (LPBA): Giảm vị thế (suy luận) | tỷ trọng 9.89% → 4.74% | KL -50.0% | ~-0.3 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **HPG** | PBIF (PVCB CAPITAL): Khối lượng đổi — chưa tách được quy mô quỹ | tỷ trọng 0.01% → 4.60% | KL +65000.0% | cờ: `FUND_SCALE_UNIDENTIFIED`
- **HPG** | SSISCA (SSIAM): Rời top 10 | tỷ trọng 2.66% → –
- **HPG** | VCAMDF (VCAM): Vào top 10 | tỷ trọng – → 4.00%
- **MBB** | ENF (EASTSPRING VIET NAM): Giảm vị thế (suy luận) | tỷ trọng 3.74% → 2.61% | KL -29.2% | ~-0.7 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **MBB** | GDEGF (HDCAPITAL): Giảm vị thế (suy luận) | tỷ trọng 6.39% → 4.65% | KL -26.4% | ~-0.7 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **MBB** | PBIF (PVCB CAPITAL): Vào top 10 | tỷ trọng – → 0.01%
- **MBB** | SSIEF (SSIAM): Giảm vị thế (suy luận) | tỷ trọng 2.99% → 2.29% | KL -18.6% | ~-0.5 tỷ (ước tính) | cờ: `FUND_SCALE_MEDIAN_PROXY`
- **MBB** | SSISCA (SSIAM): Đổi đồng loạt (ước tính) | tỷ trọng 4.69% → 4.06% | KL -12.9% | ~-7.3 tỷ (ước tính) | cờ: `PRORATA`

## Chi tiết theo quỹ

### ENF (EASTSPRING VIET NAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VCB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 6.07% → 4.00% | -28.2% | -1.1 |
| MBB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.74% → 2.61% | -29.2% | -0.7 |
| HPG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 2.10% → 3.03% | +45.4% | +0.6 |
| VPB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.48% → 2.72% | -15.3% | -0.3 |
| HDB | Vào top 10 | rank | – → 1.91% |  | — |
| CTG | Rời top 10 | rank | 1.95% → – |  | — |
| BID | Rời top 10 | rank | 2.04% → – |  | — |
| SSI | Vào top 10 | rank | – → 2.74% |  | — |

### EVESG (EASTSPRING VIET NAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VCB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 8.19% → 6.39% | -16.9% | -30.6 |
| HPG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.39% → 4.07% | +18.1% | +14.7 |
| VPB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.77% → 4.03% | -11.0% | -11.7 |
| BID | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.47% → 2.95% | -11.5% | -9.1 |
| HDB | Rời top 10 | rank | 2.88% → – |  | — |
| SSI | Vào top 10 | rank | – → 3.22% |  | — |

### GDEGF (HDCAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| HPG | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 8.73% → 4.50% | -48.3% | -1.7 |
| PHP | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 9.13% → 12.12% | +26.5% | +1.0 |
| MBB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 6.39% → 4.65% | -26.4% | -0.7 |
| CTG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.77% → 4.63% | +19.0% | +0.3 |
| TV2 | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.76% → 4.15% | +8.5% | +0.1 |
| DGW | Rời top 10 | rank | 3.34% → – |  | — |
| FPT | Rời top 10 | rank | 3.97% → – |  | — |
| SSI | Vào top 10 | rank | – → 10.84% |  | — |
| VIX | Vào top 10 | rank | – → 8.88% |  | — |

### LPLF (LPBA)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| LPB | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.80% → 6.67% | +20.0% | +1.6 |
| TCB | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.16% → 4.81% | +22.2% | +1.2 |
| BID | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 8.58% → 6.82% | -12.5% | +1.1 |
| VIB | Đổi đồng loạt (ước tính) | volume / PRORATA | 5.68% → 3.13% | -42.8% | -1.1 |
| HPG | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 9.89% → 4.74% | -50.0% | -0.3 |
| VIC | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.68% → 2.47% | -54.5% | -0.3 |
| FPT | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 5.13% → 1.99% | -56.0% | -0.3 |
| MSN | Rời top 10 | rank | 6.74% → – |  | — |
| MWG | Vào top 10 | rank | – → 1.50% |  | — |
| VCI | Rời top 10 | rank | 4.75% → – |  | — |
| VCB | Vào top 10 | rank | – → 9.08% |  | — |
| VHM | Rời top 10 | rank | 4.05% → – |  | — |
| VPB | Vào top 10 | rank | – → 4.86% |  | — |

### PBIF (PVCB CAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| CTD | Khối lượng đổi — chưa tách được quy mô quỹ | volume / FUND_SCALE_UNIDENTIFIED | 2.07% → 1.21% | -50.0% | — |
| HPG | Khối lượng đổi — chưa tách được quy mô quỹ | volume / FUND_SCALE_UNIDENTIFIED | 0.01% → 4.60% | +65000.0% | — |
| MBB | Vào top 10 | rank | – → 0.01% |  | — |
| MSN | Rời top 10 | rank | 2.26% → – |  | — |
| VND | Khối lượng đổi — chưa tách được quy mô quỹ | volume / FUND_SCALE_UNIDENTIFIED | 3.03% → 0.24% | -92.9% | — |

### SSIEF (SSIAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| MBB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 2.99% → 2.29% | -18.6% | -0.5 |
| TCB | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.10% → 3.27% | +12.7% | +0.3 |
| VCB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 2.95% → 2.31% | -10.9% | -0.2 |
| PHR | Vào top 10 | rank | – → 1.56% |  | — |
| VPB | Rời top 10 | rank | 2.62% → – |  | — |

### SSISCA (SSIAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| CTG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.46% → 3.91% | +9.0% | +7.6 |
| MBB | Đổi đồng loạt (ước tính) | volume / PRORATA | 4.69% → 4.06% | -12.9% | -7.3 |
| HDB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 7.58% → 6.49% | -14.6% | -5.5 |
| CTD | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.26% → 2.96% | -19.1% | -4.7 |
| MWG | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 6.96% → 6.64% | -3.4% | +4.3 |
| TCX | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 3.99% → 4.11% | +0.0% | +4.2 |
| VCB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 4.44% → 3.49% | -15.1% | -3.2 |
| PHP | Vào top 10 | rank | – → 2.86% |  | — |
| HPG | Rời top 10 | rank | 2.66% → – |  | — |
| STB | Vào top 10 | rank | – → 2.85% |  | — |
| PHR | Rời top 10 | rank | 3.24% → – |  | — |

### VBIF (VIETINBANK CAPITAL)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| VPB | Rời top 10 | rank | 0.01% → – |  | — |

### VCAMBF (VCAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| ACB | Giảm vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 2.75% → 2.14% | -20.0% | -0.8 |
| STB | Tăng vị thế (suy luận) | volume / FUND_SCALE_MEDIAN_PROXY | 2.60% → 3.04% | +8.3% | +0.3 |
| BVH | Rời top 10 | rank | 2.03% → – |  | — |
| ABB | Rời top 10 | rank | 2.59% → – |  | — |
| GEE | Vào top 10 | rank | – → 2.00% |  | — |
| HAH | Rời top 10 | rank | 1.95% → – |  | — |
| POW | Vào top 10 | rank | – → 2.49% |  | — |
| HVN | Vào top 10 | rank | – → 2.13% |  | — |
| SSI | Vào top 10 | rank | – → 1.95% |  | — |
| TCB | Rời top 10 | rank | 2.65% → – |  | — |
| VCB | Rời top 10 | rank | 2.58% → – |  | — |
| VIC | Vào top 10 | rank | – → 2.51% |  | — |

### VCAMDF (VCAM)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| BID | Rời top 10 | rank | 4.01% → – |  | — |
| HDB | Vào top 10 | rank | – → 4.13% |  | — |
| HPG | Vào top 10 | rank | – → 4.00% |  | — |
| PHR | Rời top 10 | rank | 4.00% → – |  | — |
| POW | Vào top 10 | rank | – → 4.71% |  | — |
| VCB | Rời top 10 | rank | 4.16% → – |  | — |

### VCBFMGF (VIETCOMBANK FUND)

| Mã | Hành động | Cờ / căn cứ | Tỷ trọng | Khối lượng | Giá trị ước tính (tỷ) |
|---|---|---|---|---|---|
| PVS | Rời top 10 | rank | 3.69% → – |  | — |
| TLG | Vào top 10 | rank | – → 3.54% |  | — |

## Lưu ý

- Fmarket chỉ công bố **top 10** cổ phiếu mỗi quỹ: "Vào/Rời top 10" chưa chắc là mua mới/bán hết.
- Tăng/giảm vị thế là **suy luận** từ khối lượng sau khi dùng trung vị các mã chung làm proxy quy mô quỹ; không phải dữ liệu lệnh hay xác nhận giao dịch.
- Khi có dưới 4 mã chung với khối lượng hợp lệ, không thể tách đáng tin thay đổi vị thế khỏi dòng tiền vào/ra; hệ thống gắn "Chưa xác nhận" và loại khỏi dòng tiền ròng.
- Khi chỉ có tỷ trọng mà thiếu khối lượng, tỷ trọng có thể đổi do giá, dòng tiền hoặc corporate actions; hệ thống chỉ ghi "Tỷ trọng đổi — chưa suy ra giao dịch".
- "Nghi do quyền" là heuristic từ các quỹ cùng đổi khối lượng gần nhau (cổ tức cổ phiếu, thưởng, chia tách); chưa được xác minh bằng lịch corporate actions chính thức.
- Giá trị nắm giữ ước tính theo giá tại kỳ báo cáo, không phải giá mua/bán thực tế. Sidecar provenance tách effective/published/observed/ingested; legacy observed_date chỉ có độ chính xác theo ngày, còn ngày mirror commit là xấp xỉ và không PIT-safe.

# Phân tích quỹ mở — as_of 2026-12-02

> Phân tích mô tả từ archive hiện có. Không phải khuyến nghị đầu tư; Top-N là dữ liệu bị kiểm duyệt; thiếu dữ liệu giữ là thiếu.

## 1. Tình trạng dữ liệu (quyết định mức độ tin cậy của mọi kết quả bên dưới)

| asset_code   |   HISTORY_OK |   HISTORY_STALE |   SNAPSHOT_ONLY |   NO_NAV |
|:-------------|-------------:|----------------:|----------------:|---------:|
| BALANCED     |            0 |               0 |              11 |        0 |
| BOND         |            0 |               0 |              24 |        3 |
| STOCK        |            0 |               0 |              35 |        0 |

- Quỹ có lịch sử NAV theo ngày nguồn: **59/73**; ngày nguồn mới nhất toàn archive: **2025-10-31** (cũ 397 ngày). Lịch sử NAV KHÔNG được làm mới → chưa thể tính Sharpe/Sortino/Calmar hiện hành 1Y+ từ nguồn đáng tin.
- Quỹ chỉ có snapshot ngày quan sát: **70**; không có NAV: **3**; snapshot xung đột khóa quỹ/ngày: **10** quỹ.
- Danh mục cổ phiếu đủ mới: **46** quỹ; trái phiếu: **34** quỹ.

## 2. Hiệu suất cửa sổ ngắn (snapshot ngày quan sát — KHÔNG annualize)

**BALANCED** — top 5 / bottom 3 theo lợi suất cửa sổ (10 quỹ)

| fund    | start      | end        |   n_obs |   total_return |   ann_vol |   max_drawdown |
|:--------|:-----------|:-----------|--------:|---------------:|----------:|---------------:|
| VBIF    | 2026-10-27 | 2026-12-02 |       6 |         0.0071 |    0.0082 |         0.0000 |
| UVDIF   | 2026-10-27 | 2026-12-02 |       6 |        -0.0217 |    0.0487 |        -0.0262 |
| SSIEF   | 2026-10-27 | 2026-12-02 |      13 |        -0.0233 |    0.0720 |        -0.0301 |
| MAFBAL  | 2026-10-27 | 2026-12-02 |      13 |        -0.0303 |    0.0632 |        -0.0381 |
| DCBA    | 2026-10-27 | 2026-12-02 |      13 |        -0.0335 |    0.1195 |        -0.0408 |
| VCBFTBF | 2026-10-27 | 2026-12-02 |      13 |        -0.0509 |    0.1166 |        -0.0656 |
| VCAMBF  | 2026-10-27 | 2026-12-02 |      13 |        -0.0531 |    0.1385 |        -0.0622 |
| ENF     | 2026-10-27 | 2026-11-27 |       6 |        -0.0557 |    0.1490 |        -0.0557 |

**BOND** — top 5 / bottom 3 theo lợi suất cửa sổ (23 quỹ)

| fund   | start      | end        |   n_obs |   total_return |   ann_vol |   max_drawdown |
|:-------|:-----------|:-----------|--------:|---------------:|----------:|---------------:|
| HDBOND | 2026-10-27 | 2026-12-02 |      13 |         0.0241 |    0.2520 |        -0.0139 |
| VFF    | 2026-10-27 | 2026-12-02 |       6 |         0.0093 |    0.0065 |         0.0000 |
| LHFCF  | 2026-10-27 | 2026-12-02 |      13 |         0.0090 |    0.0037 |         0.0000 |
| VNDBF  | 2026-10-27 | 2026-12-02 |      13 |         0.0090 |    0.0123 |        -0.0005 |
| VFMVFB | 2026-10-27 | 2026-12-02 |      13 |         0.0087 |    0.0149 |        -0.0013 |
| LHBF   | 2026-10-27 | 2026-11-30 |       7 |         0.0036 |    0.0023 |         0.0000 |
| USIF   | 2026-10-27 | 2026-12-02 |       6 |        -0.0023 |    0.0792 |        -0.0060 |
| DFIX   | 2026-10-27 | 2026-12-02 |       6 |        -0.0133 |    0.0473 |        -0.0149 |

**STOCK** — top 5 / bottom 3 theo lợi suất cửa sổ (33 quỹ)

| fund   | start      | end        |   n_obs |   total_return |   ann_vol |   max_drawdown |
|:-------|:-----------|:-----------|--------:|---------------:|----------:|---------------:|
| SSIPDF | 2026-10-27 | 2026-12-02 |      13 |        -0.0003 |    0.0230 |        -0.0040 |
| VNDAF  | 2026-10-27 | 2026-12-02 |      13 |        -0.0363 |    0.1630 |        -0.0466 |
| LHCDF  | 2026-10-27 | 2026-12-02 |       7 |        -0.0442 |    0.1701 |        -0.0526 |
| LPLF   | 2026-10-27 | 2026-12-02 |      13 |        -0.0503 |    0.1391 |        -0.0648 |
| BMFF   | 2026-10-27 | 2026-12-02 |      13 |        -0.0514 |    0.1092 |        -0.0626 |
| UVEEF  | 2026-10-27 | 2026-12-02 |      13 |        -0.0849 |    0.2239 |        -0.0991 |
| DCAF   | 2026-10-27 | 2026-12-02 |      13 |        -0.0857 |    0.1663 |        -0.1035 |
| ABEF   | 2026-10-27 | 2026-12-02 |      13 |        -0.0899 |    0.2369 |        -0.1151 |

## 3. Hiệu suất lịch sử đến mốc nguồn cuối (2025-10-31) — dữ liệu CŨ, chỉ để nghiên cứu cấu trúc

**BALANCED** — top 5 theo lợi suất 1Y tại mốc nguồn cuối (8 quỹ)

| fund    |   n_obs |   ann_return |   ann_vol |   max_drawdown |   calmar |   sharpe |   ret_1Y |   ret_3Y |
|:--------|--------:|-------------:|----------:|---------------:|---------:|---------:|---------:|---------:|
| VCBFTBF |     945 |        0.120 |     0.131 |         -0.247 |    0.486 |    0.868 |    0.186 |    0.190 |
| VCAMBF  |    1140 |        0.070 |     0.151 |         -0.278 |    0.251 |    0.446 |    0.181 |    0.177 |
| ENF     |     798 |        0.130 |     0.132 |         -0.232 |    0.558 |    0.925 |    0.128 |    0.147 |
| VIBF    |    1029 |        0.113 |     0.110 |         -0.217 |    0.520 |    0.977 |    0.127 |    0.127 |
| MAFBAL  |     885 |        0.077 |     0.111 |         -0.229 |    0.337 |    0.673 |    0.123 |    0.125 |

**BOND** — top 5 theo lợi suất 1Y tại mốc nguồn cuối (19 quỹ)

| fund   |   n_obs |   ann_return |   ann_vol |   max_drawdown |   calmar |   sharpe |   ret_1Y |   ret_3Y |
|:-------|--------:|-------------:|----------:|---------------:|---------:|---------:|---------:|---------:|
| LHBF   |     164 |        0.140 |     0.043 |         -0.020 |    6.924 |    3.075 |    0.076 |  nan     |
| MBBOND |    1319 |        0.072 |     0.015 |         -0.036 |    1.990 |    4.558 |    0.073 |    0.071 |
| VNDBF  |    1586 |        0.070 |     0.011 |         -0.004 |   18.980 |    6.241 |    0.072 |    0.077 |
| MAFF   |     623 |        0.072 |     0.127 |         -0.101 |    0.712 |    0.547 |    0.071 |    0.077 |
| VFMVFB |    1022 |        0.089 |     0.057 |         -0.076 |    1.164 |    1.485 |    0.069 |    0.065 |

**STOCK** — top 5 theo lợi suất 1Y tại mốc nguồn cuối (29 quỹ)

| fund    |   n_obs |   ann_return |   ann_vol |   max_drawdown |   calmar |   sharpe |   ret_1Y |   ret_3Y |
|:--------|--------:|-------------:|----------:|---------------:|---------:|---------:|---------:|---------:|
| BVFED   |     792 |        0.102 |     0.197 |         -0.474 |    0.214 |    0.491 |    0.382 |    0.274 |
| VFMVF1  |    3445 |        0.116 |     0.238 |         -0.758 |    0.153 |    0.463 |    0.326 |    0.262 |
| BMFF    |     695 |        0.189 |     0.147 |         -0.168 |    1.128 |    1.176 |    0.281 |  nan     |
| MAGEF   |     906 |        0.128 |     0.235 |         -0.342 |    0.375 |    0.513 |    0.267 |    0.225 |
| VCBFBCF |     876 |        0.141 |     0.187 |         -0.372 |    0.378 |    0.704 |    0.260 |    0.240 |

rf dùng: **0.00%**. rf = 0 nghĩa là chưa đặt: Sharpe/Sortino chỉ là excess so với 0, không dùng để xếp hạng. Quỹ trái phiếu định giá theo chi phí phân bổ/ít biến động → vol thấp và Sharpe rất cao là hiện tượng NAV 'mượt' (tự tương quan), không phải rủi ro thực thấp; ưu tiên Max Drawdown, lợi suất và phân tích danh mục.

## 4. Danh mục cổ phiếu/cân bằng (phần Top-N công bố)

**Mã được nhiều công ty quản lý cùng nắm (crowding)**

| ticker   | industry            |   n_funds |   n_mgmt_co |   mean_weight |   held_value_vnd |
|:---------|:--------------------|----------:|------------:|--------------:|-----------------:|
| HPG      | Vật liệu xây dựng   |        31 |          20 |       0.04662 |        1.195e+12 |
| TCB      | Ngân hàng           |        31 |          19 |       0.0448  |        1.333e+12 |
| MBB      | Ngân hàng           |        33 |          18 |       0.0514  |        1.479e+12 |
| MWG      | Bán lẻ              |        30 |          17 |       0.04901 |        1.797e+12 |
| CTG      | Ngân hàng           |        27 |          17 |       0.04293 |        9.998e+11 |
| VCB      | Ngân hàng           |        26 |          15 |       0.04888 |        1.183e+12 |
| VPB      | Ngân hàng           |        18 |          15 |       0.03749 |        6.165e+11 |
| MSN      | Thực phẩm - Đồ uống |        15 |          13 |       0.04047 |        4.929e+11 |
| HDB      | Ngân hàng           |        17 |           9 |       0.04285 |        8.824e+11 |
| ACB      | Ngân hàng           |        14 |           8 |       0.0583  |        6.644e+11 |

**Cơ cấu ngành gộp (theo giá trị công bố)**

| industry               |   tỷ trọng |
|:-----------------------|-----------:|
| Ngân hàng              |      50.4% |
| Bất động sản           |      14.3% |
| Bán lẻ                 |      11.8% |
| Vật liệu xây dựng      |       7.6% |
| Thực phẩm - Đồ uống    |       3.9% |
| Vận tải - Kho bãi      |       2.4% |
| Công nghệ và thông tin |       1.8% |
| Bảo hiểm               |       1.7% |

## 5. Quỹ trái phiếu — tập trung tổ chức phát hành (phần công bố)

| fund   |   n_issuers |   coverage | top_issuer   |   top_issuer_w |   hhi_issuer |
|:-------|------------:|-----------:|:-------------|---------------:|-------------:|
| MBBOND |           3 |      0.715 | NVL          |          0.648 |        0.827 |
| SSIEF  |           2 |      0.342 | BCM          |          0.188 |        0.505 |
| SSIBF  |           2 |      0.344 | MSN          |          0.173 |        0.500 |
| SSIPDF |           2 |      0.363 | BCM          |          0.182 |        0.500 |
| DFIX   |           3 |      0.324 | VBA          |          0.176 |        0.449 |
| VIBF   |           4 |      0.292 | MSN          |          0.174 |        0.408 |
| VLBF   |           3 |      0.316 | MSN          |          0.155 |        0.375 |
| MBAM   |           4 |      0.646 | BAF          |          0.277 |        0.357 |

Kỳ hạn, coupon, tài sản đảm bảo không có trong dữ liệu Fmarket → chưa tính được Duration/YTM danh mục (xem docs/ANALYSIS_PLAN.md, Giai đoạn 3).

## 6. Dòng vị thế suy luận gộp — cổ phiếu (BUY/SELL không bị cờ bất định)

Mua ròng lớn nhất:

| ticker   |   n_buy_funds |   n_sell_funds |   net_value_vnd |   gross_value_vnd |   agreement |
|:---------|--------------:|---------------:|----------------:|------------------:|------------:|
| TCB      |            10 |              1 |       3.03e+11  |         3.032e+11 |      0.8182 |
| HDB      |             6 |              1 |       1.113e+11 |         1.138e+11 |      0.7143 |
| GMD      |             2 |              0 |       9.067e+10 |         9.067e+10 |      1      |
| MSN      |             1 |              1 |       8.925e+10 |         9.479e+10 |      0      |
| HPG      |             4 |              2 |       1.623e+10 |         8.726e+10 |      0.3333 |

Bán ròng lớn nhất:

| ticker   |   n_buy_funds |   n_sell_funds |   net_value_vnd |   gross_value_vnd |   agreement |
|:---------|--------------:|---------------:|----------------:|------------------:|------------:|
| ACB      |             0 |              4 |      -7.001e+10 |         7.001e+10 |     -1      |
| VCB      |             2 |              5 |      -7.453e+10 |         7.537e+10 |     -0.4286 |
| BID      |             0 |              3 |      -1.388e+11 |         1.388e+11 |     -1      |
| VIC      |             5 |              3 |      -1.953e+11 |         2.282e+11 |      0.25   |
| VPB      |             0 |              6 |      -2.246e+11 |         2.246e+11 |     -1      |

## 7. Giới hạn

- Quỹ ETF niêm yết chưa nằm trong nguồn Fmarket; xem `scripts/collect_market.py` và `vnfa/market.py`.
- Quy mô quỹ (`aum_est_vnd`) là ước lượng = trung vị(asset_value / weight), không phải NAV chính thức.
- Ngày công bố danh mục (update_date) khác nhau giữa các quỹ; so sánh chéo quỹ chỉ mang tính tham khảo.

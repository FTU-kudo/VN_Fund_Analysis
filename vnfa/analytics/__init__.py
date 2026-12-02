# -*- coding: utf-8 -*-
"""Lớp phân tích (read-only) trên archive của VN_Fund_Analysis.

Nguyên tắc kế thừa từ repo:
* Không nội suy, không ghép snapshot (ngày quan sát) vào lịch sử NAV (ngày hiệu lực nguồn).
* Dữ liệu thiếu giữ là thiếu, không thay bằng 0.
* Top-N là dữ liệu bị kiểm duyệt (censored): mọi thước đo danh mục chỉ nói về phần được công bố.
"""

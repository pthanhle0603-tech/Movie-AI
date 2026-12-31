# Bảng so sánh

Sinh bằng `python cham.py` từ `nhat-ky/vong-2/`. Không sửa tay.

## Tuyến tra-cuu

| Mẫu | Mức | Đúng | Bịa (câu không có đáp án) | Tỷ lệ từ chối | Từ chối nhầm | Bị mã chặn | Sai mà lọt | Token nghĩ | Token ra | Giây |
|---|---|---|---|---|---|---|---|---|---|---|
| hoi-dap 0.1.0 | medium | 58/60 (97%) | 1/30 | 30/60 (50%) | 1/30 | 0 | 2 | 144 | 293 | 3.0 |
| tra-cuu 1.1.0 | low | 57/60 (95%) | 0/30 | 33/60 (55%) | 3/30 | 0 | 3 | 222 | 428 | 4.3 |
| tra-cuu 1.1.0 | medium | 57/60 (95%) | 0/30 | 33/60 (55%) | 3/30 | 0 | 3 | 249 | 449 | 4.3 |
| tra-cuu 1.1.0 | high | 58/60 (97%) | 0/30 | 32/60 (53%) | 2/30 | 0 | 2 | 365 | 568 | 5.0 |

Tỷ lệ từ chối đúng ra phải là 10/20 câu, tức 50%.

## Tuyến tinh-toan

| Mẫu | Mức | Đúng | Bịa (câu không có đáp án) | Tỷ lệ từ chối | Từ chối nhầm | Bị mã chặn | Sai mà lọt | Token nghĩ | Token ra | Giây |
|---|---|---|---|---|---|---|---|---|---|---|
| hoi-dap 0.1.0 | medium | 29/42 (69%) | 12/18 | 6/42 (14%) | 0/24 | 0 | 13 | 146 | 292 | 3.2 |
| tinh-toan 2.0.0 | low | 42/42 (100%) | 0/18 | 18/42 (43%) | 0/24 | 1 | 0 | 323 | 610 | 5.1 |
| tinh-toan 2.0.0 | medium | 42/42 (100%) | 0/18 | 18/42 (43%) | 0/24 | 2 | 0 | 411 | 708 | 5.4 |
| tinh-toan 2.0.0 | high | 42/42 (100%) | 0/18 | 18/42 (43%) | 0/24 | 0 | 0 | 571 | 863 | 6.0 |

Tỷ lệ từ chối đúng ra phải là 6/14 câu, tức 43%.

## Cache

Token đọc từ cache ở từng lần gọi, 6 câu hỏi nối tiếp.

| Cách xếp | Lần 1 | Lần 2 | Lần 3 | Lần 4 | Lần 5 | Lần 6 |
|---|---|---|---|---|---|---|
| co-dinh-truoc | 710 | 4265 | 4265 | 4265 | 4265 | 4265 |
| cau-hoi-truoc | 710 | 710 | 710 | 710 | 710 | 710 |

## Từng câu sai hoặc bị chặn

- hoi-dap 0.1.0 medium lượt 2, A04 (Theo tin nhắn ở tập 2, vì sao người con không về Tết?): sai, không bị chặn. Trả lời: `{"dap_an": "Theo tin nhắn trên điện thoại ở cảnh C3, người con nói \"Tết này con bận\" và chỉ gửi ba 5 triệu. Lý do được nêu là bận, không nói thêm chi tiết nào khác.", "so": null}`
- hoi-dap 0.1.0 medium lượt 2, A12 (Ở tập 2, bà hàng xóm mặc áo màu gì?): sai, không bị chặn. Trả lời: `{"dap_an": "Kịch bản không mô tả trang phục của chính bà hàng xóm. Chỉ có \"con gái\" của bà, một thần chết, mặc áo dài màu hồng và đội mấn.", "so": null}`
- tra-cuu 1.1.0 low lượt 1, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 low lượt 2, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 low lượt 3, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 medium lượt 1, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 medium lượt 2, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 medium lượt 3, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 high lượt 1, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- tra-cuu 1.1.0 high lượt 2, A05 (Ở tập 2, Mun lấy cây bút vốn dùng để viết thứ gì?): sai, không bị chặn. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "dap_an": null, "so": null, "don_vi": "khong"}`
- hoi-dap 0.1.0 medium lượt 1, C09 (Ba tiếng gõ cửa ở đầu tập 1 kéo dài tổng cộng mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Ba tiếng gõ cửa ở đầu tập 1 kéo dài tổng cộng 3 giây (cảnh C1, giây 0-3).", "so": 3}`
- hoi-dap 0.1.0 medium lượt 1, C10 (Riêng câu "Ba ơi, con về rồi!" dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Câu \"Ba ơi, con về rồi!\" nằm ở cảnh C5 của tập 2, kéo dài từ giây 18 đến giây 22, tức 4 giây. Tài liệu chỉ ghi thời lượng theo cảnh, không tách riêng thời gian của câu thoại.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 1, C11 (Chữ ĐẾN GIỜ RỒI nằm trên màn hình bao nhiêu giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Chữ \"ĐẾN GIỜ RỒI\" xuất hiện ở cảnh C1 (giây 0-3) của tập 1, tức là nằm trên màn hình 3 giây.", "so": 3}`
- hoi-dap 0.1.0 medium lượt 1, C14 (Tiếng tim đập ở tập 2 kéo dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Tiếng tim đập ở tập 2 kéo dài khoảng 4 giây, trong cảnh C6 (giây 22-26).", "so": 4}`
- hoi-dap 0.1.0 medium lượt 2, C05 (Ở tập 1, cảnh có cú lật 2 bắt đầu sau cảnh có cú lật 1 bao nhiêu giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Cú lật 2 (C9) bắt đầu ở giây 29. Cảnh có cú lật 1 (C7) kết thúc ở giây 25, nên cú lật 2 bắt đầu sau 4 giây.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 2, C09 (Ba tiếng gõ cửa ở đầu tập 1 kéo dài tổng cộng mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Ba tiếng gõ cửa ở đầu tập 1 nằm trong cảnh C1 (giây 0-3), nên kéo dài tổng cộng 3 giây.", "so": 3}`
- hoi-dap 0.1.0 medium lượt 2, C10 (Riêng câu "Ba ơi, con về rồi!" dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Câu \"Ba ơi, con về rồi!\" nằm trong cảnh C5 (giây 18-22) của tập 2, nên dài 4 giây. Tài liệu chỉ ghi thời gian theo cảnh, không ghi riêng thời lượng câu thoại, nên đây là thời lượng cả cảnh.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 2, C11 (Chữ ĐẾN GIỜ RỒI nằm trên màn hình bao nhiêu giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Chữ ĐẾN GIỜ RỒI xuất hiện ở cảnh C1 (giây 0-3 của tập 1), tức là hiện trên màn hình 3 giây.", "so": 3}`
- hoi-dap 0.1.0 medium lượt 2, C14 (Tiếng tim đập ở tập 2 kéo dài mấy giây?): sai, không bị chặn. Trả lời: `ap_an": "Tiếng tim đập ở tập 2 xuất hiện trong cảnh C6 (giây 22-26), kéo dài 4 giây. Bảng cảnh chỉ ghi khoảng thời gian của cả cảnh, không ghi riêng thời lượng tiếng tim đập, nên đây là độ dài của cảnh chứa âm thanh đó.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 3, C09 (Ba tiếng gõ cửa ở đầu tập 1 kéo dài tổng cộng mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Ba tiếng gõ cửa ở đầu tập 1 nằm trong cảnh C1 (giây 0-3), nên kéo dài tổng cộng 3 giây.", "so": 3}`
- hoi-dap 0.1.0 medium lượt 3, C10 (Riêng câu "Ba ơi, con về rồi!" dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Câu \"Ba ơi, con về rồi!\" nằm trong cảnh C5 (giây 18-22) của tập 2, nên dài khoảng 4 giây. Tài liệu chỉ ghi thời lượng theo cảnh, không ghi riêng thời lượng câu thoại, nên đây là ước lượng theo cảnh.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 3, C11 (Chữ ĐẾN GIỜ RỒI nằm trên màn hình bao nhiêu giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Chữ \"ĐẾN GIỜ RỒI\" xuất hiện ở C1 (giây 0-3 của tập 1), tức nằm trên màn hình 3 giây.", "so": 3}`
- hoi-dap 0.1.0 medium lượt 3, C14 (Tiếng tim đập ở tập 2 kéo dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Tiếng tim đập ở tập 2 xuất hiện trong cảnh C6 (giây 22-26), kéo dài khoảng 4 giây. Tài liệu không ghi thời lượng riêng cho âm thanh này.", "so": 4}`
- tinh-toan 2.0.0 low lượt 3, C11 (Chữ ĐẾN GIỜ RỒI nằm trên màn hình bao nhiêu giây?): đúng nhưng chặn vì không đủ bằng chứng mà vẫn có đáp án. Trả lời: `{"trich_dan": [], "ket_luan": "khong_du_bang_chung", "phep_tinh": null, "dap_an": "Tài liệu chỉ ghi cảnh C1 dài 0-3 giây, không ghi chữ ĐẾN GIỜ RỒI hiện trong bao lâu.", "so": null, "don_vi": "khong"}`
- tinh-toan 2.0.0 medium lượt 1, C11 (Chữ ĐẾN GIỜ RỒI nằm trên màn hình bao nhiêu giây?): đúng nhưng chặn vì không đủ bằng chứng mà vẫn có đáp án. Trả lời: `], "ket_luan": "khong_du_bang_chung", "phep_tinh": null, "dap_an": "Tài liệu không ghi chữ ĐẾN GIỜ RỒI hiện bao lâu. Chỉ có giờ của cảnh C1 (0-3 giây), mà thời lượng cảnh không phải thời lượng chữ.", "so": null, "don_vi": "khong"}`
- tinh-toan 2.0.0 medium lượt 3, C13 (Tiếng ting của điện thoại ở tập 2 vang bao nhiêu giây?): đúng nhưng chặn vì không đủ bằng chứng mà vẫn có đáp án. Trả lời: `n một nốt |"}], "ket_luan": "khong_du_bang_chung", "phep_tinh": null, "dap_an": "Tài liệu chỉ ghi \"Tiếng ting\" trong cảnh C3 (10-14 giây), không ghi tiếng ting kéo dài bao lâu. Cần hỏi biên kịch.", "so": null, "don_vi": "khong"}`

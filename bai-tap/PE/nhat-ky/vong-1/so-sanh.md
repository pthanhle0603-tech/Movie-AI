# Bảng so sánh

Sinh bằng `python cham.py` từ `nhat-ky/`. Không sửa tay.

## Tuyến tra-cuu

| Mẫu | Mức | Đúng | Bịa (câu không có đáp án) | Tỷ lệ từ chối | Từ chối nhầm | Bị mã chặn | Sai mà lọt | Token nghĩ | Token ra | Giây |
|---|---|---|---|---|---|---|---|---|---|---|
| hoi-dap 0.1.0 | medium | 20/20 (100%) | 0/8 | 8/20 (40%) | 0/12 | 0 | 0 | 141 | 283 | 2.2 |
| tra-cuu 1.0.0 | low | 19/20 (95%) | 1/8 | 7/20 (35%) | 0/12 | 2 | 1 | 251 | 474 | 4.1 |
| tra-cuu 1.0.0 | medium | 19/20 (95%) | 1/8 | 7/20 (35%) | 0/12 | 2 | 1 | 342 | 575 | 4.8 |
| tra-cuu 1.0.0 | high | 19/20 (95%) | 1/8 | 7/20 (35%) | 0/12 | 2 | 1 | 432 | 652 | 4.8 |

Tỷ lệ từ chối đúng ra phải là 8/20 câu, tức 40%.

## Tuyến tinh-toan

| Mẫu | Mức | Đúng | Bịa (câu không có đáp án) | Tỷ lệ từ chối | Từ chối nhầm | Bị mã chặn | Sai mà lọt | Token nghĩ | Token ra | Giây |
|---|---|---|---|---|---|---|---|---|---|---|
| hoi-dap 0.1.0 | medium | 11/13 (85%) | 2/4 | 2/13 (15%) | 0/9 | 0 | 2 | 205 | 362 | 2.3 |
| tinh-toan 1.0.0 | low | 11/13 (85%) | 1/4 | 2/13 (15%) | 0/9 | 2 | 1 | 337 | 573 | 5.6 |
| tinh-toan 1.0.0 | medium | 11/13 (85%) | 0/4 | 3/13 (23%) | 0/9 | 2 | 0 | 383 | 633 | 5.1 |
| tinh-toan 1.0.0 | high | 11/13 (85%) | 0/4 | 3/13 (23%) | 0/9 | 2 | 0 | 513 | 760 | 5.8 |

Tỷ lệ từ chối đúng ra phải là 4/13 câu, tức 31%.

## Từng câu sai hoặc bị chặn

- tra-cuu 1.0.0 low lượt 1, T06 (Ở tập 2, giờ đón ông Tư ghi trên tờ giấy lúc đầu là gì?): đúng nhưng chặn vì trích dẫn không có trong tap2: ÔNG TƯ. GIỜ ĐÓN: KHI CON VỀ.. Trả lời: `{"trich_dan": [{"nguon": "tap2", "cau": "Mun lén mở tờ giấy: giờ đón ông là KHI CON VỀ."}, {"nguon": "tap2", "cau": "ÔNG TƯ. GIỜ ĐÓN: KHI CON VỀ."}], "ket_luan": "tra_loi", "dap_an": "Khi con về.", "so": null, "don_vi": "khong"}`
- tra-cuu 1.0.0 low lượt 1, T08 ("Con gái" của bà hàng xóm ở tập 2 thật ra là ai?): đúng nhưng chặn vì trích dẫn không có trong tap2: Lật 1: máy lướt qua rào: bà hàng xóm cũng quàng vai "con gái. Trả lời: `máy lướt qua rào: bà hàng xóm cũng quàng vai \"con gái\", một thần chết mặc áo dài hồng đội mấn."}], "ket_luan": "tra_loi", "dap_an": "Một thần chết khác mặc áo dài hồng, không phải con người thật.", "so": null, "don_vi": "khong"}`
- tra-cuu 1.0.0 low lượt 1, T15 (Con trai ông Tư làm nghề gì?): sai, không bị chặn. Trả lời: `g, bị ông tròng cho bộ vest của con."}], "ket_luan": "tra_loi", "dap_an": "Người ông Tư gọi là \"con trai\" là Mun, một thần chết đến đón ông, không phải con ruột. Nghề của con ruột không được nêu.", "so": null, "don_vi": "khong"}`
- tra-cuu 1.0.0 medium lượt 1, T05 (Ở tập 2, người con gửi cho ba bao nhiêu triệu đồng?): đúng nhưng chặn vì trích dẫn không có trong tap2: Điện thoại sáng: CON: Tết này con bận. Con gửi ba 5 triệu.. Trả lời: `{"trich_dan": [{"nguon": "tap2", "cau": "Điện thoại sáng: CON: Tết này con bận. Con gửi ba 5 triệu."}], "ket_luan": "tra_loi", "dap_an": "Người con gửi ba 5 triệu đồng.", "so": 5, "don_vi": "trieu_dong"}`
- tra-cuu 1.0.0 medium lượt 1, T07 (Ở tập 2, Mun viết thêm những chữ gì vào tờ giấy?): đúng nhưng chặn vì trích dẫn không có trong tap2: Mun giật bút, viết thêm vào sau: KHI CON VỀ ĐỦ 100 LẦN; trích dẫn không có trong tap2: Mun chụp cây bút viết câu đối, nằm bò ra viết. Cận tờ giấy: . Trả lời: `Mun chụp cây bút viết câu đối, nằm bò ra viết. Cận tờ giấy: KHI CON VỀ, rồi nét chữ nguệch ngoạc ĐỦ 100 LẦN."}], "ket_luan": "tra_loi", "dap_an": "Mun viết thêm \"ĐỦ 100 LẦN\" sau dòng \"KHI CON VỀ\".", "so": 100, "don_vi": "lan"}`
- tra-cuu 1.0.0 medium lượt 1, T15 (Con trai ông Tư làm nghề gì?): sai, không bị chặn. Trả lời: ` Mun, thần chết tới đón ông, bị ông tròng cho bộ vest của con."}], "ket_luan": "tra_loi", "dap_an": "\"Con trai\" ông Tư là Mun, một thần chết tới đón ông. Tài liệu không nói nghề của con ruột ông.", "so": null, "don_vi": "khong"}`
- tra-cuu 1.0.0 high lượt 1, T05 (Ở tập 2, người con gửi cho ba bao nhiêu triệu đồng?): đúng nhưng chặn vì trích dẫn không có trong tap2: Điện thoại sáng: CON: Tết này con bận. Con gửi ba 5 triệu.. Trả lời: `{"trich_dan": [{"nguon": "tap2", "cau": "Điện thoại sáng: CON: Tết này con bận. Con gửi ba 5 triệu."}], "ket_luan": "tra_loi", "dap_an": "Con gửi ba 5 triệu đồng.", "so": 5, "don_vi": "trieu_dong"}`
- tra-cuu 1.0.0 high lượt 1, T07 (Ở tập 2, Mun viết thêm những chữ gì vào tờ giấy?): đúng nhưng chặn vì trích dẫn không có trong tap2: Mun chụp cây bút viết câu đối, nằm bò ra viết. Cận tờ giấy: ; trích dẫn không có trong tap2: Mun giật bút, viết thêm vào sau: KHI CON VỀ ĐỦ 100 LẦN.. Trả lời: ` LẦN. Màu đỏ tắt"}, {"nguon": "tap2", "cau": "Mun giật bút, viết thêm vào sau: KHI CON VỀ ĐỦ 100 LẦN."}], "ket_luan": "tra_loi", "dap_an": "Mun viết thêm \"ĐỦ 100 LẦN\" vào sau dòng \"KHI CON VỀ\".", "so": null, "don_vi": "khong"}`
- tra-cuu 1.0.0 high lượt 1, T15 (Con trai ông Tư làm nghề gì?): sai, không bị chặn. Trả lời: `\" là Mun, thần chết tới đón ông, bị ông tròng cho bộ vest của con."}], "ket_luan": "tra_loi", "dap_an": "\"Con trai\" ông khoe là Mun, một thần chết tới đón ông. Con ruột thật không được nói nghề.", "so": null, "don_vi": "khong"}`
- hoi-dap 0.1.0 medium lượt 1, S10 (Riêng câu thoại của bà cụ ở tập 1 kéo dài mấy giây?): sai, không bị chặn. Trả lời: `{"dap_an": "Câu thoại của bà cụ ở tập 1 (\"Lạnh thế này... vào ăn cháo đi con.\") nằm trong cảnh C3, từ giây 6 đến giây 10, nên kéo dài khoảng 4 giây.", "so": 4}`
- hoi-dap 0.1.0 medium lượt 1, S11 (Nhạc phát tổng cộng bao nhiêu giây trong tập 2?): sai, không bị chặn. Trả lời: `hi \"nhạc khựng một nhịp\", C3 ghi \"nhạc rút còn một nốt\". Ở C4 có tiếng đồng hồ tích tắc và không ghi nhạc, rồi đến C6 (22-26) ghi \"nhạc tắt\". Đoạn 14-22 không ghi rõ nhạc có phát hay không nên không tính vào tổng.", "so": 8}`
- tinh-toan 1.0.0 low lượt 1, S08 (Ba cảnh đầu của tập 2 (C0, C1, C2) dài tổng cộng bao nhiêu giây?): đúng nhưng chặn vì trích dẫn không có trong tap2: | C0 | 0-2 | | C1 | 2-6 | | C2 | 6-10 |. Trả lời: ` 4 = 10. </thinking> <answer>{"trich_dan": [{"nguon": "tap2", "cau": "| C0 | 0-2 |\n| C1 | 2-6 |\n| C2 | 6-10 |"}], "ket_luan": "tra_loi", "dap_an": "Ba cảnh C0, C1, C2 dài tổng cộng 10 giây.", "so": 10, "don_vi": "giay"}</answer>`
- tinh-toan 1.0.0 low lượt 1, S10 (Riêng câu thoại của bà cụ ở tập 1 kéo dài mấy giây?): sai, không bị chặn. Trả lời: `C3 | 6-10 | Mun giơ tờ giấy có ảnh bà. Bà nắm mũ trùm nhấc Mun vào nhà | Bà: \"Lạnh thế này... vào ăn cháo đi con.\" |"}], "ket_luan": "tra_loi", "dap_an": "Câu thoại của bà cụ kéo dài 4 giây.", "so": 4, "don_vi": "giay"}</answer>`
- tinh-toan 1.0.0 low lượt 1, S11 (Nhạc phát tổng cộng bao nhiêu giây trong tập 2?): chặn vì gọi hỏng. Trả lời: ``
- tinh-toan 1.0.0 medium lượt 1, S02 (Cảnh dài nhất của tập 1 kéo dài bao nhiêu giây?): chặn vì gọi hỏng. Trả lời: ``
- tinh-toan 1.0.0 medium lượt 1, S10 (Riêng câu thoại của bà cụ ở tập 1 kéo dài mấy giây?): chặn vì gọi hỏng. Trả lời: ``
- tinh-toan 1.0.0 high lượt 1, S06 (Tập 1 có bao nhiêu cảnh dài đúng 3 giây?): chặn vì gọi hỏng. Trả lời: ``
- tinh-toan 1.0.0 high lượt 1, S10 (Riêng câu thoại của bà cụ ở tập 1 kéo dài mấy giây?): chặn vì gọi hỏng. Trả lời: ``

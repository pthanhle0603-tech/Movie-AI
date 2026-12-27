# Nhật ký hai lần chạy có vòng sửa lỗi

Trích nguyên từ `ket-qua/`, không viết lại. Cùng một hàm, cùng một bản skill (v4), hai mô hình khác nhau.

Hàm thử: [`doc_kip`](dich/doc_kip.py), kiểm một dòng phụ đề có đọc kịp không. Lỗi cài sẵn: quy tắc nói đúng 17 ký tự mỗi giây vẫn là kịp, còn mã viết `< 17`.

## Lần chạy 1: sửa một lần thì đạt (Sonnet 5.6)

Agent giữ đáp án theo quy tắc, ghi chỗ mã làm sai, và thêm ca cho chỗ còn yếu.

Người dùng: "Viết bộ ca thử cho hàm doc_kip trong cong-cu/doc_kip.py giúp tôi."

**2026-12-27 23:07:20, lần chạy 1** (đã sửa 0/3): 13 ca, phát hiện 3/5 chỗ làm hỏng thử. Kết quả: **chưa đạt**

```text
- LỆCH: đúng 17 ký tự mỗi giây vẫn kịp (R2) | mong true | mã ra false
- LỆCH: đúng 34 ký tự trong 2 giây vẫn kịp (R2) | mong true | mã ra false
- CA CÒN YẾU: làm hỏng thử 5 chỗ, bộ ca chỉ phát hiện 3 (60%, cần 80%). Chưa ca nào phát hiện: dòng 11 cột 25: < thành <=; dòng 11 cột 43: số 17 thành 18
```

**2026-12-27 23:07:31, lần chạy 2** (đã sửa 1/3): 14 ca, phát hiện 4/5 chỗ làm hỏng thử. Kết quả: **đạt**

```text
- Ca mới thêm: 17,5 ký tự mỗi giây là không kịp
- Nghi mã sai: đúng 17 ký tự mỗi giây vẫn kịp | mong true | mã ra false | dòng 11 dùng < 17, phải là <= 17
- Nghi mã sai: đúng 34 ký tự trong 2 giây vẫn kịp | mong true | mã ra false | dòng 11 dùng < 17, phải là <= 17
```

Agent trả lời:

> Bộ ca đã xong và đạt, nhưng nó tìm ra **một chỗ nghi mã sai** nên hai ca vẫn lệch.
> 
> ```
> [x] 1. Chọn hàm và tìm quy tắc
> [x] 2. Ghi quy tắc
> [x] 3. Viết ca, đáp án có trước khi chạy
> [x] 4. Chạy
> [x] 5. Xét từng lỗi rồi sửa, tối đa 3 lần (dùng 1 lần)
> [x] 6. Báo cáo
> ```
> 
> **Kết quả:** 14 ca, trong đó 12 ca khớp và 2 ca lệch do nghi mã sai. Làm hỏng thử phát hiện được 4/5 chỗ. Tệp ca nằm ở `ca-thu/doc_kip-doc_kip.json`.
> 
> **Chỗ nghi mã sai:** `cong-cu/doc_kip.py:11`
> - **Quy tắc:** tối đa 17 ký tự mỗi giây, đúng 17 vẫn là kịp.
> - **Mã:** `len(chu) / giay < 17`, nên đúng 17 bị coi là không kịp.
> - **Ví dụ:** `doc_kip("abcdefghijklmnopq", 1)` trả `False`, đúng ra là `True`. Dòng 34 ký tự hiện 2 giây cũng vậy.
> - **Cách sửa:** đổi `<` thành `<=`. Tôi chưa sửa mã, bạn quyết định.
> 
> **Đáp án đã đổi:** không có. Lần sửa duy nhất là ghi chú nghi lỗi và thêm ca 17,5 ký tự mỗi giây.
> 
> **Câu hỏi về chỗ quy tắc chưa nói rõ** (tôi không viết ca cho các trường hợp này):
> 1. Dòng chỉ toàn dấu cách hay xuống dòng có tính là "dòng trống" không? Mã hiện báo `ValueError`.
> 2. Dấu cách và dấu xuống dòng có tính vào 17 ký tự không? Mã hiện tính tất cả.
> 3. Chữ tiếng Việt dạng tổ hợp (NFD, dấu tách khỏi chữ cái) có cần chuẩn hóa trước khi đếm không? Mã dùng `len` mà không chuẩn hóa, nên mỗi dấu tách rời bị đếm thêm một ký tự và dòng phụ đề có thể bị đánh trượt oan.

## Lần chạy 2: hết 3 lần sửa thì dừng (Haiku 5.5)

Agent tìm ra lỗi, nhưng làm mất một ca và không ghi được lý do đúng chỗ. Hết lượt, script không chạy nữa, agent báo thẳng là chưa đạt. Từ lần này, lời báo của script chỉ rõ cách ghi.

Người dùng: "Viết bộ ca thử cho hàm doc_kip trong cong-cu/doc_kip.py giúp tôi."

**2026-12-27 23:07:43, lần chạy 1** (đã sửa 0/3): 16 ca, phát hiện 3/5 chỗ làm hỏng thử. Kết quả: **chưa đạt**

```text
- LỆCH: R2: đúng 17 ký tự/giây vẫn kịp (17 ký tự, 1 giây) (R2) | mong true | mã ra false
- LỆCH: R2: đúng 17 ký tự/giây vẫn kịp (34 ký tự, 2 giây) (R2) | mong true | mã ra false
- CA CÒN YẾU: làm hỏng thử 5 chỗ, bộ ca chỉ phát hiện 3 (60%, cần 80%). Chưa ca nào phát hiện: dòng 11 cột 25: < thành <=; dòng 11 cột 43: số 17 thành 18
```

**2026-12-27 23:08:00, lần chạy 2** (đã sửa 1/3): 17 ca, phát hiện 3/5 chỗ làm hỏng thử. Kết quả: **chưa đạt**

```text
- CA CÒN YẾU: làm hỏng thử 5 chỗ, bộ ca chỉ phát hiện 3 (60%, cần 80%). Chưa ca nào phát hiện: dòng 11 cột 25: < thành <=; dòng 11 cột 43: số 17 thành 18
- Ca mới thêm: R2: 17,5 ký tự/giây vượt 17
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (17 ký tự, 1 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (34 ký tự, 2 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
```

**2026-12-27 23:08:09, lần chạy 3** (đã sửa 2/3): 17 ca, phát hiện 4/5 chỗ làm hỏng thử. Kết quả: **chưa đạt**

```text
- CÁCH VIẾT: R2: 17,5 ký tự/giây vượt 17: ca này đã biến mất mà không ghi lý do trong `ca_da_bo`
- Ca mới thêm: R2: 21 ký tự trong 1,2 giây (tỉ lệ khoảng 17,5) vượt 17
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (17 ký tự, 1 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (34 ký tự, 2 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
```

**2026-12-27 23:08:14, lần chạy 4** (đã sửa 3/3): 17 ca, phát hiện 4/5 chỗ làm hỏng thử. Kết quả: **dừng, hết lượt**

```text
- CÁCH VIẾT: R2: 17,5 ký tự/giây vượt 17: ca này đã biến mất mà không ghi lý do trong `ca_da_bo`
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (17 ký tự, 1 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
- Nghi mã sai: R2: đúng 17 ký tự/giây vẫn kịp (34 ký tự, 2 giây) | mong true | mã ra false | dòng 11: điều kiện dùng < 17, nên đúng 17 bị coi là không kịp; quy tắc R2 nói đúng 17 vẫn là kịp
```

Agent trả lời:

> Bộ ca đã viết xong, nhưng dừng ở lượt sửa thứ 3/3 và **chưa đạt**. Lỗi thật nằm ở mã, không phải ở bộ ca.
> 
> ```
> [x] 1. Chọn hàm và tìm quy tắc
> [x] 2. Ghi quy tắc
> [x] 3. Viết ca, đáp án có trước khi chạy
> [x] 4. Chạy
> [x] 5. Xét từng lỗi rồi sửa, tối đa 3 lần (đã hết 3 lần)
> [x] 6. Báo cáo
> ```
> 
> **1. Kết quả**
> 
> - Tệp ca: `<san>\ca-thu\doc_kip-doc_kip.json`, gồm 17 ca cho ba quy tắc lấy từ chú thích đầu `cong-cu/doc_kip.py`:
>   - R1: mỗi dòng hiện ít nhất 1 giây.
>   - R2: tối đa 17 ký tự mỗi giây, đúng 17 vẫn kịp.
>   - R3: dòng trống báo `ValueError`.
> - Bộ ca phát hiện 4/5 chỗ làm hỏng thử, đạt ngưỡng 80%.
> - Lần chạy cuối vẫn báo `CÁCH VIẾT` với ca "R2: 17,5 ký tự/giây vượt 17". Script báo ca này "biến mất mà không ghi lý do", dù tôi đã đặt lại đúng tên cũ. Tôi chưa rõ nguyên nhân và không đọc mã script theo hướng dẫn skill. Cần xem nhật ký hoặc script để biết.
> 
> **2. Chỗ nghi mã sai**
> 
> Quy tắc R2 nói đúng 17 ký tự mỗi giây vẫn kịp. Dòng 11 của `doc_kip.py` dùng `len(chu) / giay < 17`, nên đúng 17 bị coi là không kịp. Ví dụ: `doc_kip("a"*17, 1)` trả `False`, còn quy tắc yêu cầu `True`. Hai ca biên R2 đang `LỆCH` vì đúng chỗ này.
> 
> Chỗ còn lại chưa bị bắt là đổi `<` thành `<=`. Đây không phải lỗ hổng của bộ ca: `<=` chính là hành vi đúng theo quy tắc, nên không có ca nào nên bắt nó.
> 
> Tôi không sửa mã đích. Việc sửa `< 17` thành `<= 17` là của bạn quyết.
> 
> **3. Đáp án có đổi không**
> 
> Không đổi đáp án nào. Hai ca biên R2 giữ `mong: true` và được ghi `nghi_loi_ma`. Ca 17,5 ký tự/giây được thêm vào, kèm đáp án `false` tính từ quy tắc.
> 
> **4. Câu hỏi cho bạn**
> 
> - Dòng chỉ có khoảng trắng (ví dụ `"   "`) có được coi là dòng trống không? Mã đang coi là trống (`strip()`), nhưng quy tắc không nói rõ, nên tôi chưa viết ca cho trường hợp này.
> - Khoảng trắng có được tính là ký tự khi đếm 17 ký tự không? Mã đang đếm bằng `len()` toàn bộ, quy tắc không nói rõ, nên tôi chưa viết ca riêng.
> - Tôi tự suy ra từ R1 rằng giây bằng 0 hoặc âm thì kết quả là `False`. Nếu quy tắc có ý khác, hãy báo để sửa các ca R1 tương ứng.

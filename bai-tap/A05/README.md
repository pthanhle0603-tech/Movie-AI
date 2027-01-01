# A05: Context engineering & memory

**Số token trước và sau khi dọn:** [KET-QUA.md](KET-QUA.md), từng lượt ở [cap.md](nhat-ky/cap.md). **Tệp lưu quyết định, do agent sinh ra khi chạy thật:** [so-tay-mau.json](nhat-ky/so-tay-mau.json). **Code:** [ngu_canh.py](ngu_canh.py).

"Chưa dọn" ở đây nghĩa là nạp sẵn cả sáu bản quy ước và giữ mọi kết quả tool. Phần này lắp vào vòng lặp của [A01](../A01), không sửa vòng lặp đó. Việc để thử: một dự án phụ đề bị làm hỏng 14 chỗ ở sáu tệp, có sáu bản quy ước nhưng chỉ hai, ba bản liên quan.

## Kết quả với Haiku 5.5

**Cùng một lượt, gửi cả bản chưa dọn và bản đã dọn:**

| Lần chạy | Tổng token vào, trước | Sau | Giảm | Lượt cuối, trước | Sau |
|---|---|---|---|---|---|
| 1 (32 lượt) | 535.752 | 305.610 | **43%** | 27.925 | 9.965 |
| 2 (26 lượt) | 343.600 | 238.137 | **31%** | 20.704 | 9.731 |

Chưa dọn thì ngữ cảnh dài mãi theo số lượt. Đã dọn thì đứng quanh 10.000 token.

**Cho làm trọn việc** (số ở giữa của các lần chạy):

| Cách | Số lần | Đạt hết bài thử ẩn | Số lượt | Lượt nặng nhất | Token cả việc | Giây |
|---|---|---|---|---|---|---|
| Không dọn | 5 | 5/5 | 23 | 21.550 | 412.189 | 137 |
| Có dọn, bản đang dùng | 10 | 10/10 | 32 | 12.899 | 412.888 | 226 |

**Dọn không làm cả việc rẻ hơn, và chậm hơn.** Mỗi lượt nhẹ đi nhiều, nhưng agent phải mở lại vài thứ nên cần thêm lượt, cộng lại là hòa. Lợi ích chắc chắn là ngữ cảnh không phình theo số lượt, nên việc dài không bị đầy. Việc ngắn cỡ này thì không dọn vẫn ổn.

## Mỗi lượt mô hình thấy gì

| | Cách làm |
|---|---|
| Quy ước | Ban đầu chỉ có mục lục, mỗi bản một dòng. Cần bản nào thì gọi tool `doc_quy_uoc` để nạp bản đó |
| Tệp đang mở | Đúng một bản, đọc lại từ đĩa ở mỗi lượt. Quá mức thì cất bản lâu không dùng nhất |
| Kết quả tool đã cũ | Thay bằng một dòng. Log CI cũ giữ lại dòng XANH hay ĐỎ |
| Log CI mới nhất | Giữ, và ghi rõ từ đó đến nay đã sửa mấy chỗ |
| Hội thoại quá dài | Cắt từ phía cũ, giữ đề bài và các lượt gần nhất. Lệnh gọi và kết quả của nó luôn đi cùng nhau |

Nhật ký vẫn giữ đủ hội thoại gốc. Chỉ bản gửi cho mô hình là được dọn.

## Quyết định nằm trong tệp

- Muốn sửa tệp thì agent **phải ghi lý do**, thiếu là bị từ chối. Sửa được rồi host mới chép lý do đó vào sổ. Không trông chờ mô hình tự nhớ ra mà ghi.
- Điều người dùng dặn được ghi vào sổ bằng tool `ghi_nho`.
- Mỗi lượt đọc sổ lại từ đĩa. Agent không sửa thẳng được tệp sổ.

**Thử xem sổ có tác dụng thật không** ([noi_tiep.py](noi_tiep.py)): người dùng dặn tốc độ đọc là 17, trong khi tài liệu ghi 20. Cho agent làm 10 lượt rồi bỏ cả hội thoại. Mở phiên mới, chỉ nói "làm tiếp", không nhắc lại lời dặn.

| Phiên mới có gì | Dùng đúng số 17 |
|---|---|
| Có tệp sổ | **3/3** |
| Không có sổ | **0/3** |

Cả sáu phiên đều báo xong và CI đều xanh. Ba phiên không có sổ sai mà không ai biết, chỉ bài thử ẩn thấy.

Trong một phiên liền mạch thì sổ **không** giúp gì đo được: bỏ sổ vẫn đạt 5/5 và token không nhiều hơn (342.863 so với 364.195, đo cùng đợt). Sổ chỉ đáng giá khi hội thoại bị cắt hoặc phải mở phiên mới.

## Lỗi tìm được khi chạy thật

Có một bản qua hết ca thử nhưng chạy thật thì **4/4 lần bị dừng vì lặp lệnh**, dù ba lần mã đã đúng. Tôi dọn cả log CI cũ, chỉ để lại chữ "đã bỏ". Mô hình không còn biết CI đã xanh nên cứ chạy lại mãi. Dọn quá tay cũng hỏng như không dọn. Giờ dòng kết luận được giữ, và log mới nhất nói rõ còn đúng với mã hiện tại hay không. Nhật ký các bản thử đó ở [đây](nhat-ky/thu-truoc-khi-chot.jsonl); bảng trên đo sau khi sửa và đã commit.

Lỗi cùng họ quay lại khi đo lần sau: 1/5 lần có dọn bị dừng vì chạy CI lặp lại, dù mã đã đúng. Log CI xanh mới nhất dài, bị cắt giữa, mô hình thấy chữ "đã bỏ" thì tưởng chưa xem đủ nên chạy lại. Giờ log mới nhất mà xanh thì giữ nguyên văn. Đo lại [mười lần](nhat-ky/sau-khi-va.jsonl), không lần nào lặp. Năm lần trước khi sửa vẫn để trong [KET-QUA.md](KET-QUA.md): chúng ít token hơn, nhưng tôi không lấy số đó vì bản đó còn lỗi.

## Lỗi do phiên khác tìm ra

Một phiên Claude không viết bài này [soát lại](../soat-doc-lap/vong-2/A05.json). Nặng nhất:

- Bản chưa dọn bị đếm quy ước **hai lần**, nên mức giảm tôi báo trước đó cao hơn thật. Số ở trên đo lại sau khi sửa, số cũ giữ ở [lan-1](nhat-ky/lan-1).
- Mở phiên mới mà sổ không được nạp ngay lượt đầu.
- Cắt hội thoại có thể để lại kết quả tool mà mất lệnh gọi của nó.
- Lý do sửa để trống vẫn được nhận vào sổ.

## Kết quả thử

- 31/31 ca đạt ([log](nhat-ky/thu.txt)), không gọi mô hình. Có một ca chạy 3.000 hội thoại ngẫu nhiên.
- Tôi cố ý phá mã ở 14 chỗ: bộ thử bắt được [cả 14](nhat-ky/thu-pha.txt).

```
pip install -r ../T02/requirements.txt
python thu.py           # 31 ca, không gọi mô hình
python thu_pha.py       # phá mã 14 chỗ xem bộ thử có bắt được không
python bang.py          # dựng lại KET-QUA.md từ nhật ký
python do_cap.py 2      # đo cặp với Haiku thật, cần Claude Code
python do.py 5          # làm trọn việc, ba cách, mỗi cách năm lần
python noi_tiep.py 3    # mở phiên mới, có sổ và không có sổ
```

## Còn hạn chế

- Số token do Claude Code báo, gồm khoảng 1.700 token khung của nó ở mỗi lượt.
- Đo cặp mới hai lần, mở phiên mới mỗi cách ba lần, một mô hình, một dự án nhỏ.
- Trong đo cặp, agent chỉ thấy bản đã dọn. Bản chưa dọn gửi đi để đếm token, không dùng câu trả lời.
- Dọn làm thay đổi phần đầu ngữ cảnh, nên dùng lại cache kém hơn. Bảng trên đếm token, không phải tiền.
- Agent ghi sổ sai thì phiên sau tin theo. Chưa có bước kiểm lại điều đã ghi.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

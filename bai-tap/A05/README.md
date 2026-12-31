# A05: Context engineering & memory

**Số token trước và sau khi dọn:** [KET-QUA.md](KET-QUA.md), từng lượt ở [cap.md](nhat-ky/cap.md). **Tệp lưu quyết định, do agent sinh ra khi chạy thật:** [so-tay-mau.json](nhat-ky/so-tay-mau.json). **Code:** [ngu_canh.py](ngu_canh.py).

"Chưa dọn" ở đây nghĩa là nạp sẵn cả sáu bản quy ước và giữ mọi kết quả tool. Phần này lắp vào vòng lặp của [A01](../A01), không sửa vòng lặp đó. Việc để thử: một dự án phụ đề bị làm hỏng tám chỗ, có sáu bản quy ước nhưng chỉ hai, ba bản liên quan.

## Kết quả với Haiku 5.5

**Cùng một lượt, gửi cả bản chưa dọn và bản đã dọn:**

| Lần chạy | Tổng token vào, trước | Sau | Giảm | Lượt cuối, trước | Sau |
|---|---|---|---|---|---|
| 1 (34 lượt) | 579.446 | 329.678 | **43%** | 26.481 | 10.043 |
| 2 (29 lượt) | 425.883 | 259.734 | **39%** | 22.914 | 9.624 |

Chưa dọn thì ngữ cảnh dài mãi theo số lượt. Đã dọn thì đứng quanh 10.000 token.

**Cho làm trọn việc, mỗi cách năm lần:**

| Cách | Đạt hết bài thử ẩn | Số lượt | Lượt nặng nhất | Token cả việc | Giây |
|---|---|---|---|---|---|
| Không dọn | 5/5 | 23 | 20.607 | 377.888 | 150 |
| Có dọn | 5/5 | 30 | 13.124 | 354.752 | 185 |

**Cả việc chỉ rẻ hơn khoảng 6%, và chậm hơn.** Mỗi lượt nhẹ đi nhiều, nhưng agent phải mở lại vài thứ nên thêm lượt. Hai khoảng số đo còn chồng lên nhau, nên với việc ngắn cỡ này tôi không nói là tiết kiệm. Lợi ích chắc chắn là ngữ cảnh không phình, nên việc dài không bị đầy.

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

Trong một phiên liền mạch thì sổ **không** giúp gì đo được: bỏ sổ vẫn đạt 5/5 và còn ít token hơn (310.425). Sổ chỉ đáng giá khi hội thoại bị cắt hoặc phải mở phiên mới.

## Lỗi tìm được khi chạy thật

Có một bản qua hết ca thử nhưng chạy thật thì **4/4 lần bị dừng vì lặp lệnh**, dù ba lần mã đã đúng. Tôi dọn cả log CI cũ, chỉ để lại chữ "đã bỏ". Mô hình không còn biết CI đã xanh nên cứ chạy lại mãi. Dọn quá tay cũng hỏng như không dọn. Giờ dòng kết luận được giữ, và log mới nhất nói rõ còn đúng với mã hiện tại hay không. Nhật ký các bản thử đó ở [đây](nhat-ky/thu-truoc-khi-chot.jsonl); bảng trên đo sau khi sửa và đã commit.

## Kết quả thử

- 26/26 ca đạt ([log](nhat-ky/thu.txt)), không gọi mô hình. Có một ca chạy 3.000 hội thoại ngẫu nhiên.
- Tôi cố ý phá mã ở mười chỗ: bộ thử bắt được [cả mười](nhat-ky/thu-pha.txt).

```
pip install -r ../T02/requirements.txt
python thu.py           # 26 ca, không gọi mô hình
python thu_pha.py       # phá mã mười chỗ xem bộ thử có bắt được không
python bang.py          # dựng lại KET-QUA.md từ nhật ký
python do_cap.py        # đo cặp với Haiku thật, cần Claude Code
python noi_tiep.py 3    # mở phiên mới, có sổ và không có sổ
```

## Còn hạn chế

- Số token do Claude Code báo, gồm khoảng 1.700 token khung của nó ở mỗi lượt.
- Đo cặp mới hai lần, mở phiên mới mỗi cách ba lần, một mô hình, một dự án nhỏ.
- Trong đo cặp, agent chỉ thấy bản đã dọn. Bản chưa dọn gửi đi để đếm token, không dùng câu trả lời.
- Dọn làm thay đổi phần đầu ngữ cảnh, nên dùng lại cache kém hơn. Bảng trên đếm token, không phải tiền.
- Agent ghi sổ sai thì phiên sau tin theo. Chưa có bước kiểm lại điều đã ghi.
- Có AI (Claude Code) trợ giúp viết mã và ca thử.

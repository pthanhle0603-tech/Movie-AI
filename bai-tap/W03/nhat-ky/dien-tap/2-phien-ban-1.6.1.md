# Ghi chú phát hành 2027-01-02

17 commit, 2027-01-01 tới 2027-01-02, không kể 4 commit gộp nhánh.

**Đã có, nay thay đổi:** A01, A05, A08, T03, soat-doc-lap.

**Mới:** M01, M02, M03, O01, O02, O03, TC, W01, W02.

## Phần đã có, nay thay đổi: nên xem lại

- **A01** (Thay đổi): Nhận ra kiểu đảo qua đảo lại; thêm phép chạy thật, dễ bị kẹt; chốt trước khi chạy. [`6ec22c0`](https://github.com/pthanhle0603-tech/Movie-AI/commit/6ec22c0)
- **A01, A05, A08** (Kết quả đo): Mười lần chạy thật: mô hình tự chọn trong đủ ba tool, và có lúc kẹt thật. [`4c68aca`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4c68aca)
- **M01, soat-doc-lap** (Kết quả đo): Nhật ký ba phiên thật, phép phá luật và số đo so với một phiên. [`bb4c3ae`](https://github.com/pthanhle0603-tech/Movie-AI/commit/bb4c3ae)
- **M01, soat-doc-lap** (Sửa lỗi): Vá các lỗi do phiên soát độc lập tìm ra; chặn đường ra ngoài qua bài thử. [`12d524c`](https://github.com/pthanhle0603-tech/Movie-AI/commit/12d524c)
- **M03, soat-doc-lap** (Kết quả đo): Gộp ba kết quả trái nhau của M01 bằng bằng chứng chạy được, chờ người tích hợp xác nhận. [`d1b7a88`](https://github.com/pthanhle0603-tech/Movie-AI/commit/d1b7a88)
- **soat-doc-lap** (Kết quả đo): Bảy lần soát độc lập và hai vòng soát độc lập, kèm các bản vá. [`475090a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/475090a), [`4f53290`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4f53290)
- **T03** (Mới): Thêm mô hình mối đe dọa; chặn đường mô hình mở thẳng tệp sổ việc, có ca đối chứng chạy thật. [`4f53290`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4f53290)
- **W01, soat-doc-lap** (Sửa lỗi): Bịt các kẽ phiên soát vòng 3 tìm ra. [`6e47427`](https://github.com/pthanhle0603-tech/Movie-AI/commit/6e47427)

## Phần mới

- **M01** (Mới): Soạn trước khi chạy: phân công ba phiên, bài kiểm và danh sách chấm. [`f2f7c0a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/f2f7c0a)
- **M01** (Tài liệu): Thêm API.md, do một phiên viết riêng khi các phiên khác chạy cùng lúc; host soát rồi commit. [`b7b7f86`](https://github.com/pthanhle0603-tech/Movie-AI/commit/b7b7f86)
- **M01** (Tài liệu): Thêm REVIEW-API.md, bản rà soát do một phiên khác viết; host soát rồi commit. [`f0cbee3`](https://github.com/pthanhle0603-tech/Movie-AI/commit/f0cbee3)
- **M01** (Mới): Thêm thu/test\_api.py, bài kiểm API do một phiên viết riêng; host soát rồi commit. [`2623811`](https://github.com/pthanhle0603-tech/Movie-AI/commit/2623811)
- **M01** (Thay đổi): Để Windows chặn ghi khi chạy bài thử. [`450f614`](https://github.com/pthanhle0603-tech/Movie-AI/commit/450f614)
- **M02** (Thay đổi): Giao việc bằng hợp đồng, nhận bằng bằng chứng. [`450f614`](https://github.com/pthanhle0603-tech/Movie-AI/commit/450f614)
- **M01, M02** (Sửa lỗi): Vá lỗi do phiên soát độc lập tìm ra ở M01 và M02; chạy lại và đo lại M02. [`e6f5cdc`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6f5cdc)
- **M03** (Thay đổi): Người tích hợp chốt cả ba quyết định. [`86a5113`](https://github.com/pthanhle0603-tech/Movie-AI/commit/86a5113)
- **M03** (Tài liệu): Nói đúng cách xác nhận. [`e6086ee`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6086ee)
- **O01** (Mới): Phân loại câu hỏi thật sang đường đi, câu mơ hồ thì hỏi người, trần worker nằm trong mã. [`475090a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/475090a)
- **O02** (Mới): Phân biệt lỗi tạm thời và vĩnh viễn, ngân sách giữ chỗ trước, phiếu có khóa chống lặp. [`475090a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/475090a)
- **O03** (Mới): Viết, chấm, sửa có trần; so với cách đơn giản trên bộ giữ riêng cùng ngân sách. [`475090a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/475090a)
- **TC** (Mới): Host trả đủ tool\_result trong một tin, lệnh ghi có khóa chống lặp, tool\_choice auto/none với strict. Chạy thật với Haiku. [`4f53290`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4f53290)
- **W01, W02** (Mới): Thêm bài W01 và W02: quy trình nhiều bước có cửa kiểm, hai nhánh soát song song gộp có đối chiếu. [`e6ee144`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6ee144)

---

Câu chữ do AI viết, phiên bản 1.6.1, model `claude-haiku-5-5`. [Ghi chú sai hay khó hiểu? Góp ý ở đây](https://github.com/pthanhle0603-tech/Movie-AI/issues/new?template=gop-y-ghi-chu.yml&title=%5Bghi-chu%5D+2027-01-02).

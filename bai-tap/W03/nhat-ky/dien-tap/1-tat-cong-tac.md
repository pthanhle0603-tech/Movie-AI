# Ghi chú phát hành 2027-01-02

17 commit, 2027-01-01 tới 2027-01-02, không kể 4 commit gộp nhánh.

**Đã có, nay thay đổi:** A01, A05, A08, T03, soat-doc-lap.

**Mới:** M01, M02, M03, O01, O02, O03, TC, W01, W02.

## Nguyên lời commit

Bản này không có câu nào do mô hình viết. Lý do: công tắc đang tắt (máy này): diễn tập kill switch.

- A01: nhận ra kiểu đảo qua đảo lại, thêm phép chạy thật dễ kẹt; chốt trước khi chạy (A01) [`6ec22c0`](https://github.com/pthanhle0603-tech/Movie-AI/commit/6ec22c0)
- A01: mười lần chạy thật, mô hình tự chọn trong đủ ba tool và có lúc kẹt thật (A01, A05, A08) [`4c68aca`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4c68aca)
- M01: phân công ba phiên, bài kiểm và danh sách chấm, soạn trước khi chạy (M01) [`f2f7c0a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/f2f7c0a)
- M01 tai-lieu: API.md (M01) [`b7b7f86`](https://github.com/pthanhle0603-tech/Movie-AI/commit/b7b7f86)
- M01 review-api: REVIEW-API.md (M01) [`f0cbee3`](https://github.com/pthanhle0603-tech/Movie-AI/commit/f0cbee3)
- M01 test: thu/test\_api.py (M01) [`2623811`](https://github.com/pthanhle0603-tech/Movie-AI/commit/2623811)
- M01: nhật ký ba phiên thật, phép phá luật và số đo so với một phiên (M01, soat-doc-lap) [`bb4c3ae`](https://github.com/pthanhle0603-tech/Movie-AI/commit/bb4c3ae)
- M01: vá các lỗi do phiên soát độc lập tìm ra, chặn đường ra ngoài qua bài thử (M01, soat-doc-lap) [`12d524c`](https://github.com/pthanhle0603-tech/Movie-AI/commit/12d524c)
- M01: để Windows chặn ghi khi chạy bài thử; M02: giao việc bằng hợp đồng, nhận bằng bằng chứng (M01, M02, soat-doc-lap) [`450f614`](https://github.com/pthanhle0603-tech/Movie-AI/commit/450f614)
- M01, M02: vá lỗi do phiên soát độc lập tìm ra, chạy lại và đo lại M02 (M01, M02, soat-doc-lap) [`e6f5cdc`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6f5cdc)
- M03: gộp ba kết quả trái nhau của M01 bằng bằng chứng chạy được, chờ người tích hợp xác nhận (M03, soat-doc-lap) [`d1b7a88`](https://github.com/pthanhle0603-tech/Movie-AI/commit/d1b7a88)
- M03: người tích hợp chốt cả ba quyết định (M03) [`86a5113`](https://github.com/pthanhle0603-tech/Movie-AI/commit/86a5113)
- M03: nói đúng cách xác nhận (M03) [`e6086ee`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6086ee)
- Thêm O01, O02, O03: điều phối worker, retry và ngân sách, tổng hợp có chấm (O01, O02, O03, soat-doc-lap) [`475090a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/475090a)
- Phiếu tự chấm Tool Calling, MCP: thêm TC, mô hình mối đe dọa cho T03 (T03, TC, soat-doc-lap) [`4f53290`](https://github.com/pthanhle0603-tech/Movie-AI/commit/4f53290)
- Thêm bài W01 và W02: quy trình nhiều bước có cửa kiểm, hai nhánh soát song song gộp có đối chiếu (W01, W02, soat-doc-lap) [`e6ee144`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e6ee144)
- W01: bịt các kẽ phiên soát vòng 3 tìm ra (W01, soat-doc-lap) [`6e47427`](https://github.com/pthanhle0603-tech/Movie-AI/commit/6e47427)

---

Ghi bằng mã, phiên bản 1.6.0. [Ghi chú sai hay khó hiểu? Góp ý ở đây](https://github.com/pthanhle0603-tech/Movie-AI/issues/new?template=gop-y-ghi-chu.yml&title=%5Bghi-chu%5D+2027-01-02).

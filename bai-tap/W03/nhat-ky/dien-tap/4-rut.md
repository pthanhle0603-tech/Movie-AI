# Ghi chú phát hành 2026-12-28

7 commit, 2026-12-28 tới 2026-12-28.

**Mới:** T01, T02, T03, du-lieu-viec.

## Nguyên lời commit

Bản này không có câu nào do mô hình viết. Lý do: bản AI viết đã bị rút: diễn tập: giả sử có câu sai.

- Bài tập T01, T02: tool có schema và lỗi is\_error, máy chủ MCP tìm việc qua stdio và Streamable HTTP (T01, T02, du-lieu-viec) [`cb2a484`](https://github.com/pthanhle0603-tech/Movie-AI/commit/cb2a484)
- T01: thêm log Haiku 5.5 tự gọi tool, một lần đúng và một lần trả lỗi (T01) [`aad5e44`](https://github.com/pthanhle0603-tech/Movie-AI/commit/aad5e44)
- T01: lỗi trả về nêu rõ trường sai, loại lỗi, giá trị cần; thêm log Haiku tự sửa rồi gọi lại (T01) [`0c3de3f`](https://github.com/pthanhle0603-tech/Movie-AI/commit/0c3de3f)
- T02: lỗi của tool nêu rõ trường sai, báo trường lạ, nối thử vào Claude Code (T02) [`fe19390`](https://github.com/pthanhle0603-tech/Movie-AI/commit/fe19390)
- T03: phân quyền connector hai lớp, bộ nhãn chốt trước khi đo (T03) [`e12e427`](https://github.com/pthanhle0603-tech/Movie-AI/commit/e12e427)
- T03: sửa mô tả tool theo bộ chỉnh, khóa trước khi chạy bộ chấm (T03) [`0030f7a`](https://github.com/pthanhle0603-tech/Movie-AI/commit/0030f7a)
- T03: log từ chối, số đo bộ chấm, README (T03) [`567667d`](https://github.com/pthanhle0603-tech/Movie-AI/commit/567667d)

---

Ghi bằng mã, phiên bản 1.6.0. [Ghi chú sai hay khó hiểu? Góp ý ở đây](https://github.com/pthanhle0603-tech/Movie-AI/issues/new?template=gop-y-ghi-chu.yml&title=%5Bghi-chu%5D+2026-12-28).

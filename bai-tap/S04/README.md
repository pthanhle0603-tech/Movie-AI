# S04: Viết mô tả để agent chọn đúng skill

Biến thể của bài mẫu "skill review file .jmx im lặng khi được hỏi lý thuyết load testing". Skill `kiem-phim` tìm lỗi trong một bản phim đã dựng, và phải im lặng khi người dùng hỏi lý thuyết về phim, âm thanh.

**Kết quả trên bộ câu hỏi giữ riêng: skill kích hoạt đúng 48/50 lượt (mô tả cũ 27/50). Với câu lý thuyết, câu không liên quan và câu gài bẫy, skill im lặng 82/82 lượt.**

## Xem gì trước

1. Mô tả ngay bên dưới, hoặc trong [SKILL.md](../../.claude/skills/kiem-phim/SKILL.md).
2. [bang-ket-qua.md](bang-ket-qua.md): 50 câu hỏi đã thử, mỗi câu có kích hoạt hay không.

## Mô tả cuối (v4)

> Tìm lỗi trong một bản phim đã dựng: hình nháy, đứng hình, tay hay đồ vật xuyên qua nhau, nhân vật bị cắt mép, chữ khó đọc, phụ đề không khớp lời, tiếng lệch, tiếng quá to hay quá nhỏ; so bản mới với bản cũ sau khi sửa cảnh. Dùng khi người dùng nhờ xem, kiểm hay so một bản phim, kể cả chỉ hỏi một câu ngắn về một tập, như gửi đi được chưa, còn lỗi gì không, sửa xong có hỏng thêm chỗ nào không. Luôn gọi skill này trước khi tự mở tệp phim, phụ đề hay khung hình. Không dùng khi: hỏi kiến thức chung mà không nhắc tới bản phim nào; soát kịch bản hay ý tưởng (phan-bien); nhờ sửa một lỗi chưa sửa (dung-phim-3d); hỏi số liệu người xem (doc-so-lieu); đóng gói để đăng (dong-goi-dang).

| Phần | Trong mô tả |
|---|---|
| Làm gì | "Tìm lỗi trong một bản phim đã dựng: hình nháy, đứng hình..." |
| Dùng khi nào | "Dùng khi người dùng nhờ xem, kiểm hay so một bản phim, kể cả chỉ hỏi một câu ngắn..." |
| Không dùng khi nào | Câu hỏi kiến thức chung, và bốn việc của skill gần giống, kèm tên skill phải dùng |

## Kết quả

Mỗi câu là một phiên agent mới, có đủ 6 skill của xưởng và công cụ đọc tệp. Ghi lại skill đầu tiên agent gọi.

| Bộ giữ riêng, 22 câu | Haiku 5.5, mô tả cũ | Haiku 5.5, mô tả mới | Sonnet 5.6, mô tả cũ | Sonnet 5.6, mô tả mới |
|---|---|---|---|---|
| Kích hoạt khi nên | 14/30 | **30/30** | 13/20 | **18/20** |
| Im lặng với câu lý thuyết | 12/12 | 12/12 | 8/8 | 8/8 |
| Im lặng với câu không liên quan | 12/12 | 12/12 | 8/8 | 8/8 |
| Nhường đúng skill gần giống | 11/12 | **12/12** | 8/8 | 8/8 |

Thêm 10 câu gài bẫy, có nhắc tới phim tập 1 nhưng không nhờ kiểm (dịch phụ đề, hỏi độ dài, tóm tắt): mô tả mới im lặng 30/30.

## Lỗi tìm ra và cách sửa

| Bản | Thấy gì | Sửa gì |
|---|---|---|
| v1, đang dùng | Im lặng rất tốt nhưng bỏ sót hơn nửa: agent tự mở tệp ra xem thay vì gọi skill. Trên Haiku không hơn mô tả cụt "Kiểm phim." rõ rệt | Viết theo lời người dùng hay nói, dặn gọi skill trước khi tự mở tệp, nêu rõ khi nào không dùng |
| v2 | Câu "Sửa cảnh 5 rồi đó, so với bản cũ..." vẫn sang `dung-phim-3d` | Phân biệt "nhờ sửa" với "đã sửa xong, nhờ xem lại" ở cả hai skill |
| v3 | Mất cụm "Dùng khi"; `dong-goi-dang` bị bỏ sót khi đứng cạnh mô tả mới | Thêm lại, sửa luôn mô tả `dong-goi-dang` |
| v4 | Bản cuối | |

Mô tả cũ để đối chiếu:

> Kiểm một bản dựng trước khi gửi người dùng xem. Bắt hình nháy, đứng hình, chữ khó đọc, tiếng lệch, phụ đề sai, độ to sai; soi khung cỡ lớn để tìm lỗi dựng 3D; so bản sửa với bản cũ. Dùng sau mỗi lần ghép phim, sau mỗi lần sửa theo góp ý, hoặc khi người dùng hỏi phim có lỗi gì không, nhờ so bản mới với bản cũ. Không dùng cho kịch bản: việc đó là của phan-bien.

## Cách làm để so sánh công bằng

- Bộ chỉnh (18 câu) được nhìn khi sửa mô tả. Bộ giữ riêng (22 câu) viết cùng lúc nhưng không dùng để sửa. Cả hai commit trước lần chạy đầu (commit `4edaef4`).
- Bộ giữ riêng chạy lần đầu với v3, đạt 65/66 trên Haiku và 44/44 trên Sonnet. v4 sửa vì lý do ở bảng trên, không phải để chữa câu sai của bộ này.
- Bộ gài bẫy viết sau khi có v3, để thử xem chữ "Luôn gọi" có làm skill gọi quá tay không.
- Lượt đầu giới hạn 6 bước được bỏ và chạy lại với 15 bước, để chắc agent không bị cắt trước khi kịp gọi skill.

## Còn hạn chế

- Câu G07 "Xuất lại bản mới rồi, test lại tập 1 đi" vẫn sang `dung-phim-3d` ở cả 2 lượt Sonnet với v4, trong khi v3 đúng cả 2. Câu này nói tắt, có thể hiểu là nhờ xuất lại.
- Câu C02 trong bộ chỉnh vẫn sai 1/2 lượt trên Haiku.
- Câu gài bẫy "Mở nhip.json giải thích giúp" có lượt gọi `dung-phim-3d`. `kiem-phim` vẫn im lặng.
- Câu hỏi do cùng người viết mô tả soạn ra, mỗi câu 2 đến 3 lượt.

## Chạy lại

```
python cham.py                       # lập lại bảng, chỉ cần Python 3
python chay.py v4 giu_rieng 1 haiku   # hỏi agent thật; bộ: chinh, giu_rieng, bay
```

Mô tả, câu hỏi và mã thử được làm với sự trợ giúp của Claude Code.

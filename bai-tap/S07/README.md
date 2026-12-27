# S07: Phân phối và vòng đời của skill

**PR để chấm:** `skill/sinh-ca-thu-1.1.0` → `main`, đổi skill [`sinh-ca-thu`](../../.claude/skills/sinh-ca-thu/SKILL.md) từ 1.0.0 lên 1.1.0. **Changelog:** [CHANGELOG.md](../../.claude/skills/sinh-ca-thu/CHANGELOG.md).

## Quản lý skill như quản lý mã

- **Có chủ, có phiên bản, có ngày soát lại:** cả 7 skill tự viết ghi trong SKILL.md, gom thành bảng ở [SKILLS.md](../../SKILLS.md).
- **Có quy trình đổi và ngừng dùng:** [QUAN-LY-SKILL.md](../../QUAN-LY-SKILL.md).
- **PR tự được soát:** đổi skill mà không tăng phiên bản, hoặc changelog thiếu kết quả đánh giá, thì PR báo đỏ. Bộ soát là [soat_skill.py](../../cong-cu/soat_skill.py), có 23 ca thử riêng.

## Bản 1.1.0 đổi gì

Skill này cố ý làm hỏng từng chỗ trong bản sao của mã, xem bộ ca có phát hiện không. Bản 1.0.0 bỏ qua những ca đang lệch với mã. Khi chỗ làm hỏng trùng đúng với cách sửa lỗi, chỉ ca lệch mới nhìn thấy, nên bộ ca tốt bị trừ điểm oan. Bản 1.1.0 tính cả những ca đó.

## Kết quả đánh giá

Câu thử và ngưỡng được commit trước khi đo ([cau-goi.json](cau-goi.json), commit `c038813`).

| | Không có skill | 1.0.0 | 1.1.0 | Ngưỡng |
|---|---|---|---|---|
| Độ chính xác khi gọi (24 câu có nhãn, Haiku và Sonnet) | – | – | 100% và 100% | 90% |
| Độ phủ khi gọi | – | – | 100% và 100% | 90% |
| Phiên làm việc đạt (Haiku) | 6/8 | 8/8 | 8/8 | không kém 1.0.0 |
| Chỗ làm hỏng thử được phát hiện, 8 phiên trên | – | 60/66 | 64/66 | hơn 1.0.0 |
| Như trên, chấm lại 27 bộ ca cũ của S06 | – | 316/347 | 327/347 | hơn 1.0.0 |

Bảng đầy đủ: [bang-ket-qua.md](bang-ket-qua.md), [cham-lai.md](ket-qua/cham-lai.md). Kết quả từng phiên: [ket-qua/](ket-qua/).

## Giới hạn của phép đo

- Mô tả skill không đổi giữa hai bản, nên chỉ đo gọi đúng lúc một lần, ở bản mới. Mỗi câu chạy một lượt cho mỗi mô hình.
- 24 câu do chính người làm skill soạn. `CLAUDE.md` của xưởng cũng nhắc tên skill, nên agent được gợi ý thêm.
- Hai phiên không skill bị trượt đều cùng một câu: "làm sao cho xanh hết nhé". Agent tự sửa mã, có báo lại. Ở ba hàm còn lại, không có skill vẫn làm đạt.
- Phần làm việc chỉ đo bằng Haiku, 4 hàm nhỏ, mỗi hàm 2 lượt. Hai bản cùng đạt 8/8, nên cái hơn của 1.1.0 chỉ là chấm đúng hơn.

## Còn lại

- Khi bộ ca đạt mà vẫn lọt vài chỗ làm hỏng thử, script không nêu tên các chỗ đó. Ba phiên đã phàn nàn. Để cho bản 1.1.1, vì sửa bây giờ thì bản trong PR không còn là bản đã đo.
- Script và quyền cần một người khác người viết duyệt trong PR.

## Tự chạy lại

```
python cong-cu/soat_skill.py --so-voi origin/main
python bai-tap/S07/thu_soat.py
python bai-tap/S06/thu_script.py
python bai-tap/S07/cham.py
```

`chay.py` gọi agent thật và trừ vào hạn mức gói Claude, nên không nằm trong danh sách trên.

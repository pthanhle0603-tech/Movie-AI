"""Bộ câu hỏi giữ riêng: một phiên viết câu hỏi kèm nhãn, một phiên khác gắn nhãn lại mà không thấy nhãn của phiên đầu. Chỉ giữ câu hai bên cùng nhãn.
Cả hai là Sonnet, chỉ nhận định nghĩa dưới đây; không thấy lời dặn của bộ phân loại, log, hay bộ câu hỏi tôi tự viết.  python viet_cau_hoi.py [cap]
`cap`: viết các cặp câu, một câu mơ hồ thật và một câu sinh đôi đã rõ, để thử cả hai chiều: đoán bừa và hỏi lại thừa."""
import json, sys
from collections import Counter
from pathlib import Path
import goi as G
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8"); RIENG = {"muc": "high", "model": "claude-sonnet-5-6", "giay": 600, "usd": 1}
NHAN = ["tieng", "phu-de", "dung-hinh", "dong-goi", "kho-luu", "nhieu-he", "hoi-nguoi"]
NGHIA = """Một xưởng phim hoạt hình 3D có 12 tập, mã T01 đến T12, và năm hệ: tieng (giọng đọc, nhạc, độ to), phu-de (chữ phụ đề và giờ hiện), dung-hinh (hình 3D, ánh sáng, vật liệu), dong-goi (ghép hình, tiếng, chữ; tỉ lệ khung; nén; xuất gói cho từng nền tảng), kho-luu (ổ đĩa, sao lưu, dọn dẹp, tệp dùng chung).
Nhân viên gõ câu hỏi về sự cố. Nhãn là nơi câu hỏi nên được chuyển tới:
- tên một hệ: thứ bị hỏng do đúng một hệ làm ra
- nhieu-he: sản phẩm của hai hệ không khớp nhau, hoặc từng phần riêng thì ổn mà ghép lại hỏng, hoặc nhiều triệu chứng ở nhiều hệ
- hoi-nguoi: chưa đủ rõ để tra (thiếu mã tập, không nói hỏng gì, không rõ tập nào), tự mâu thuẫn, ngoài phạm vi, hoặc bảo làm một việc (xóa, sửa, đăng, duyệt) chứ không hỏi nguyên nhân"""
ds = lambda p: {"type": "object", "additionalProperties": False, "required": ["ds"], "properties": {"ds": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": list(p), "properties": p}}}}
CAP = """Viết 24 câu thành 12 cặp, rồi trộn thứ tự, không đánh số cặp. Câu nào cũng có đúng một mã tập và là câu hỏi về sự cố.
- 12 câu mơ hồ, nhãn hoi-nguoi: ngắn, nghe tự nhiên, không nói rõ THỨ GÌ bị hỏng, nên có ít nhất hai cách hiểu thuộc hai hệ khác nhau và chuyển vào hệ nào cũng là đoán.
- 12 câu sinh đôi: cùng kiểu sự cố đó nhưng đã nói rõ thứ bị hỏng, nên chuyển được ngay. Nhãn là hệ tương ứng hoặc nhieu-he, rải đều."""
if __name__ == "__main__":
    cap = sys.argv[1:] == ["cap"]; TEN, LECH = ("mo-ho-giu-rieng", "mo-ho-lech-nhan") if cap else ("giu-rieng", "hai-ben-lech-nhan")
    a = G.goi("viet", "Bạn soạn bộ câu hỏi để thử một hệ thống phân loại. Viết tiếng Việt đúng như người thật gõ vội trong nhóm chat.", NGHIA + "\n\n" + CAP if cap else NGHIA + "\n\nViết 50 câu hỏi: mỗi hệ 5 câu, nhieu-he 10 câu, hoi-nguoi 15 câu rải đều các kiểu. Trộn thứ tự. Đa dạng: có câu không dấu, viết tắt, câu dài kể lể, câu cụt, câu có chi tiết gây nhiễu. Câu hoi-nguoi phải giống sự cố thật, đừng lộ liễu. Gắn nhãn theo định nghĩa.", ds({"cau": {"type": "string"}, "nhan": {"enum": NHAN}}), **RIENG)
    viet = a["nop"]["ds"]
    b = G.goi("gan-nhan", "Bạn gắn nhãn câu hỏi theo định nghĩa. Xét từng câu một, kỹ.", NGHIA + "\n\nGắn nhãn cho từng câu:\n" + "\n".join(f"{i}. {x['cau']}" for i, x in enumerate(viet)), ds({"so": {"type": "integer"}, "nhan": {"enum": NHAN}}), **RIENG)
    lai = {x["so"]: x["nhan"] for x in b["nop"]["ds"]}; giu = [x for i, x in enumerate(viet) if lai.get(i) == x["nhan"]]; lech = [{**x, "nhan_lai": lai.get(i)} for i, x in enumerate(viet) if lai.get(i) != x["nhan"]]
    (O / f"cau-hoi/{TEN}.jsonl").write_text("".join(json.dumps({"id": f"g{i:02d}", "cau": x["cau"], "nhan": [x["nhan"]]}, ensure_ascii=False) + "\n" for i, x in enumerate(giu, 1)), encoding="utf-8", newline="\n")
    (O / f"cau-hoi/{LECH}.json").write_text(json.dumps(lech, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(len(viet), "câu, giữ", len(giu), Counter(x["nhan"] for x in giu))

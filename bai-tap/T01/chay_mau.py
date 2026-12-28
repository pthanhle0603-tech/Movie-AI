"""Ghi log cho T01: một lần gọi đúng, một lần trả lỗi rồi gọi lại theo lý do trong lỗi.
Khối tool_use ở đây viết sẵn, KHÔNG phải do mô hình sinh ra. Phần host chạy thật.
  python chay_mau.py > nhat-ky.txt"""
import json, sys
from cong_cu import TOOL, xu_ly
sys.stdout.reconfigure(encoding="utf-8")


def in_ra(ten, d): print(f"{ten}\n{json.dumps(d, ensure_ascii=False, indent=2)}\n")


print("Khối tool_use viết sẵn để thử host, không phải do mô hình sinh ra.\n")
for i, (ten, vao) in enumerate([("1. GỌI ĐÚNG", {"ma_viec": "XP-07"}), ("2. GỌI SAI HAI TRƯỜNG", {"ma_viec": "7", "kem_mo_ta": "có"}), ("3. GỌI LẠI sau khi sửa đúng hai trường được nêu", {"ma_viec": "XP-07", "kem_mo_ta": True})], 1):
    print(f"===== {ten} =====\n"); g = {"type": "tool_use", "id": f"toolu_mau_{i}", "name": TOOL["name"], "input": vao}
    in_ra("Đề xuất gửi tới host:", g); in_ra("Host trả về:", xu_ly(g))

"""Thử phía host, không cần mô hình: python thu.py. Mã thoát 0 là đạt."""
import sys
import cong_cu as c
sys.stdout.reconfigure(encoding="utf-8")
T = c.TOOL["name"]
# (tên ca, tên công cụ, tham số, có lỗi không, chữ phải có trong kết quả)
CA = [("đúng", T, {"ma_viec": "XP-07"}, 0, '"trang_thai": "dang-lam"'), ("đúng, kèm mô tả", T, {"ma_viec": "XP-05", "kem_mo_ta": True}, 0, "Đã vá"),
      ("không kèm mô tả thì không trả", T, {"ma_viec": "XP-05"}, 0, "XP-05"), ("thiếu mã", T, {}, 1, "Thiếu tham số bắt buộc: ma_viec"),
      ("mã là số", T, {"ma_viec": 7}, 1, "sai kiểu"), ("mã sai dạng", T, {"ma_viec": "7"}, 1, "ví dụ XP-07"), ("chữ thường", T, {"ma_viec": "xp-07"}, 1, "sai dạng"),
      ("ba chữ số", T, {"ma_viec": "XP-007"}, 1, "đúng hai chữ số"), ("dính ký tự xuống dòng", T, {"ma_viec": "XP-07\n"}, 1, "Chưa chạy"), ("đường dẫn", T, {"ma_viec": "../../x"}, 1, "sai dạng"),
      ("tham số lạ", T, {"ma_viec": "XP-07", "xoa": True}, 1, "Có tham số lạ: xoa"), ("sai hai chỗ báo cả hai", T, {"ma_viec": "7", "kem_mo_ta": "có"}, 1, "kem_mo_ta"),
      ("mã không tồn tại", T, {"ma_viec": "XP-99"}, 1, "Không có việc XP-99"), ("công cụ lạ", "xoa_viec", {"ma_viec": "XP-07"}, 1, "Không có công cụ xoa_viec")]
hong = 0
def cham(ten, dat, r):
    global hong; hong += not dat; print("ĐẠT " if dat else "HỎNG", ten, "|", ("is_error " if r.get("is_error") else "") + r["content"])
for ten, cc, vao, loi, chu in CA:
    r = c.xu_ly({"type": "tool_use", "id": "toolu_thu", "name": cc, "input": vao}); cham(ten, bool(r.get("is_error")) == bool(loi) and chu in r["content"] and r["tool_use_id"] == "toolu_thu" and not (ten.startswith("không kèm") and "mo_ta" in r["content"]), r)
cu, c.TEP = c.TEP, c.TEP.with_name("khong-co.json"); r = c.xu_ly({"id": "a", "name": T, "input": {"ma_viec": "XP-07"}}); c.TEP = cu
cham("mất tệp dữ liệu: không lộ đường dẫn", r.get("is_error") and "khong-co" not in r["content"], r)
print(f"{len(CA) + 1 - hong}/{len(CA) + 1} đạt"); sys.exit(bool(hong))

"""Thử phía host, không cần mô hình: python thu.py. Mã thoát 0 là đạt."""
import json, sys
import cong_cu as c
sys.stdout.reconfigure(encoding="utf-8")
T = c.TOOL["name"]
# (tên ca, tên công cụ, tham số, lỗi phải nêu {trường: loại}, có nên gọi lại, chữ phải có trong kết quả)
CA = [("đúng", T, {"ma_viec": "XP-07"}, {}, None, '"trang_thai": "dang-lam"'), ("đúng, kèm mô tả", T, {"ma_viec": "XP-05", "kem_mo_ta": True}, {}, None, "Đã vá"),
      ("không kèm mô tả thì không trả", T, {"ma_viec": "XP-05"}, {}, None, "XP-05"), ("thiếu mã", T, {}, {"ma_viec": "thieu"}, True, "đúng hai chữ số"),
      ("mã là số", T, {"ma_viec": 7}, {"ma_viec": "sai_kieu"}, True, '"da_nhan": 7'), ("mã sai dạng", T, {"ma_viec": "7"}, {"ma_viec": "sai_dang"}, True, '"da_nhan": "7"'), ("chữ thường", T, {"ma_viec": "xp-07"}, {"ma_viec": "sai_dang"}, True, "xp-07"),
      ("ba chữ số: chỉ báo một lần", T, {"ma_viec": "XP-007"}, {"ma_viec": "sai_dang"}, True, "đúng hai chữ số"), ("dính ký tự xuống dòng", T, {"ma_viec": "XP-07\n"}, {"ma_viec": "sai_dang"}, True, "Chưa chạy"), ("đường dẫn", T, {"ma_viec": "../../x"}, {"ma_viec": "sai_dang"}, True, ""),
      ("tham số lạ", T, {"ma_viec": "XP-07", "xoa": True}, {"xoa": "truong_la"}, True, "chỉ nhận: ma_viec, kem_mo_ta"), ("mã đúng, trường kia sai: chỉ nêu trường sai", T, {"ma_viec": "XP-07", "kem_mo_ta": "có"}, {"kem_mo_ta": "sai_kieu"}, True, "true hoặc false"),
      ("sai hai trường báo cả hai", T, {"ma_viec": "7", "kem_mo_ta": "có"}, {"ma_viec": "sai_dang", "kem_mo_ta": "sai_kieu"}, True, ""), ("thiếu mã và có trường lạ", T, {"ma": "XP-07"}, {"ma_viec": "thieu", "ma": "truong_la"}, True, ""),
      ("tham số không phải object", T, ["XP-07"], {None: "sai_kieu"}, True, "object"), ("mã không tồn tại", T, {"ma_viec": "XP-99"}, {"ma_viec": "khong_ton_tai"}, False, "từ XP-01 tới XP-10"), ("công cụ lạ", "xoa_viec", {"ma_viec": "XP-07"}, {"name": "cong_cu_la"}, True, "xoa_viec")]
hong = 0
def cham(ten, dat, r):
    global hong; hong += not dat; print("ĐẠT " if dat else "HỎNG", ten, "|", ("is_error " if r.get("is_error") else "") + r["content"])
def dung(r, loi, lai):
    """Lỗi phải nêu đúng tập trường, đúng loại, không trùng, và dòng nào cũng nói cần gì."""
    d = json.loads(r["content"])
    if not loi: return "is_error" not in r and "loi" not in d
    return r.get("is_error") is True and len(d["loi"]) == len(loi) and {x["truong"]: x["loai"] for x in d["loi"]} == loi and all(x["can"] for x in d["loi"]) and d["goi_lai"] is lai and bool(d["lam_tiep"])
for ten, cc, vao, loi, lai, chu in CA:
    r = c.xu_ly({"type": "tool_use", "id": "toolu_thu", "name": cc, "input": vao}); cham(ten, dung(r, loi, lai) and chu in r["content"] and r["tool_use_id"] == "toolu_thu" and not (ten.startswith("không kèm") and "mo_ta" in r["content"]), r)
cu, c.TEP = c.TEP, c.TEP.with_name("khong-co.json"); r = c.xu_ly({"id": "a", "name": T, "input": {"ma_viec": "XP-07"}}); c.TEP = cu
cham("mất tệp dữ liệu: không lộ đường dẫn", dung(r, {None: "cong_cu_hong"}, False) and "khong-co" not in r["content"], r)
print(f"{len(CA) + 1 - hong}/{len(CA) + 1} đạt"); sys.exit(bool(hong))

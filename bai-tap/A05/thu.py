"""Thử phần dọn ngữ cảnh bằng mô hình đóng thế, không gọi mô hình thật.  python thu.py"""
import json, random, sys, tempfile
from pathlib import Path
from do import DE, GH, HE, MUC_LUC, QUY_UOC
from mo_hinh import DongThe, HET, dung_tool
from ngu_canh import GonGang, SoTay, XuongNho, don, uoc
from viec import cham, dung
from vong_lap import GioiHan, chay
sys.stdout.reconfigure(encoding="utf-8"); diem = []
def dat(ten, dk, them=""): diem.append(bool(dk)); print(("[ĐẠT] " if dk else "[HỎNG] ") + ten + (f"  ({them})" if them else ""))
def chu(tin): return json.dumps(tin, ensure_ascii=False)
def doc(t, i): return dung_tool("doc_tep", i, duong_dan=t)
def sua(t, cu, moi, vi, i): return dung_tool("sua_tep", i, duong_dan=t, cu=cu, moi=moi, vi_sao=vi)
def ci(i): return dung_tool("chay_ci", i)
def quy(t, i): return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": i, "name": "doc_quy_uoc", "input": {"ten": t}}]}


def lan(*pha, d=None, moi=True, **kw):
    """Chạy một kịch bản viết sẵn trên dự án hỏng. Trả (dự án, sổ, các tin nhắn đã gửi ở từng lượt, mô hình)."""
    d = Path(d or tempfile.mkdtemp()); g = d / "da"
    if moi: dung(g)
    so = SoTay(d / "so-tay.json", DE); x = XuongNho(g, so, QUY_UOC); mh = GonGang(DongThe(*pha), x, **kw)
    chay(mh, x, HE + MUC_LUC, DE, lambda g: (True, "đạt"), GH, lambda b: None); return g, so, [n["tin"] for n in mh.mh.nhan], mh


# 1. Dọn không làm hỏng hội thoại
rd = random.Random(5); hong = lech = 0; TEP = ["ma/srt.py", "ma/gio.py", "ma/soat.py"]
for _ in range(3000):
    tin = [{"role": "user", "content": DE}]
    for i in range(rd.randint(0, 25)):
        t = rd.choice(["doc_tep", "sua_tep", "chay_ci", "doc_quy_uoc", "liet_ke"]); ts = {"doc_tep": {"duong_dan": rd.choice(TEP)}, "sua_tep": {"duong_dan": rd.choice(TEP), "cu": "x" * rd.randint(1, 200), "moi": "y" * rd.randint(1, 200), "vi_sao": "v"}, "doc_quy_uoc": {"ten": "ten-tep"}}.get(t, {})
        tin += [{"role": "assistant", "content": [{"type": "tool_use", "id": f"g{i}", "name": t, "input": ts}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"g{i}", "content": "n" * rd.randint(1, 3000), "is_error": rd.random() < .2}]}]
        if rd.random() < .1: tin.append({"role": "user", "content": f"host nhắc {i}"})      # vòng lặp có lúc chèn tin của host, làm lệch cặp
    truoc = chu(tin); r = don(tin, rd.sample(TEP, rd.randint(0, 3)), giu=rd.randint(1, 3), giu_luot=rd.randint(1, 5), tran=rd.randint(500, 9000)); lech += chu(tin) != truoc
    cho = None; hong += r[0] != tin[0] or uoc(r) > uoc(tin)
    for m in r[1:]:
        if isinstance(m["content"], str): hong += cho is not None; continue
        k = m["content"][0]; hong += m["role"] != ("user" if k["type"] == "tool_result" else "assistant") or (k["type"] == "tool_use" and cho is not None) or (k["type"] == "tool_result" and k["tool_use_id"] != cho); cho = k["id"] if k["type"] == "tool_use" else None
    hong += cho is not None or len(tin) > 1 and r[-1] != tin[-1] and r[-1]["content"][0].get("tool_use_id") != tin[-1]["content"][0].get("tool_use_id")
dat("3000 hội thoại ngẫu nhiên: mỗi kết quả vẫn đi sau đúng lệnh gọi của nó, đề bài và lượt cuối còn nguyên, không bao giờ dài ra", not hong, f"{hong} sai")
dat("Bản gốc trong nhật ký không bị đụng", not lech)
loi = [{"role": "user", "content": DE}, *[m for i in range(2) for m in ({"role": "assistant", "content": [{"type": "tool_use", "id": f"a{i}", "name": "doc_tep", "input": {"duong_dan": "ma/x.py"}}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"a{i}", "content": "KHÔNG CÓ TỆP NÀY " * 20, "is_error": True}]})]]
dat("Thông báo lỗi của tool không bị coi là kết quả cũ mà bỏ", chu(don(loi)).count("KHÔNG CÓ TỆP NÀY") == 40)

# 2. Chỉ nạp khi cần
CU, MOI = "TOC_DO = 20", "TOC_DO = 17"; dau_qu = {t: c.splitlines()[-1] for t, c in QUY_UOC.items()}
g, so, gui, mh = lan(quy("ten-tep", "a"), doc("ma/soat.py", "b"), HET)
dat("Lượt đầu chỉ có mục lục, chưa có nội dung bản quy ước nào", not any(v in HE + MUC_LUC + chu(gui[0]) for v in dau_qu.values()))
dat("Gọi bản nào thì chỉ bản đó được nạp", [t for t, v in dau_qu.items() if json.dumps(v, ensure_ascii=False)[1:-1] in chu(gui[-1])] == ["ten-tep"])
dat("Mỗi thứ đang mở có đúng một bản, không vừa trên bàn vừa trong hội thoại", chu(gui[-1]).count("TOC_DO = 20") == 1)

# 3. Kết quả cũ
g, so, gui, mh = lan(doc("ma/soat.py", "a"), ci("b"), sua("ma/soat.py", CU, MOI, "người dùng đặt 17", "c"), doc("ma/gio.py", "d"), ci("e"), HET)
dat("Sửa tệp xong thì nội dung cũ của nó không còn được gửi đi", all("def doc_khong_kip" not in chu(m) or MOI in chu(m) for m in gui[3:]) and not any('"content": "' in chu(m) and "\\nTOC_DO = 20" in chu(m) for m in gui[3:]))
dat("Nội dung mới lấy từ đĩa, có mặt ngay lượt sau", "\\nTOC_DO = 17" in chu(gui[3]))
dat("Luôn chỉ có một log CI, là bản mới nhất", all(chu(m).count("FAILED (") <= 1 for m in gui) and chu(gui[-1]).count("FAILED (") == 1)
dat("Log chạy trước khi sửa thì nói rõ đã sửa mấy chỗ từ đó", "đã sửa 1 chỗ" in chu(gui[3]) and "còn đúng với mã hiện tại" in chu(gui[-1]))
_lx = "CI XANH\n.............\n" + "-" * 70 + "\nRan 13 tests\nOK"; _tx = [{"role": "user", "content": "đề"}]
for _i in (1, 2): _tx += [{"role": "assistant", "content": [{"type": "tool_use", "id": f"x{_i}", "name": "chay_ci", "input": {}}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"x{_i}", "content": _lx}]}]
_dx = don(_tx); dat("Log CI xanh mới nhất để nguyên, log xanh cũ hơn thì rút gọn (rút log mới nhất từng làm mô hình tưởng bị cắt, chạy lại CI mãi)", _dx[-1]["content"][0]["content"] == _lx and "đã có log mới hơn" in _dx[2]["content"][0]["content"])
dat("Log CI đã bỏ vẫn giữ dòng kết luận XANH hay ĐỎ", all(k["content"].startswith("CI ĐỎ") for t in gui[-1][1:-1] for k in t["content"] if k["type"] == "tool_result" and k["tool_use_id"] in "be"))
(g / "ma/gio.py").write_text("DOI_NGOAI = 1\n", encoding="utf-8"); dat("Tệp bị đổi từ bên ngoài thì lượt sau thấy bản mới", "DOI_NGOAI" in chu(mh.soan(mh.tin)))
g, so, gui, mh = lan(*[doc(f"ma/{t}.py", t) for t in ("srt", "vtt", "gio", "soat", "chia", "ten_tep")], HET, muc_ban=900)
dat("Bàn đầy thì cất bản lâu không dùng nhất, chừa bản vừa mở", mh.xuong.dang_mo[-1] == "ma/ten_tep.py" and "ma/srt.py" not in mh.xuong.dang_mo and "=== ma/ten_tep.py" in chu(gui[-1]))
mh.xuong.muc = 0; mh.muc_ban = 1; dat("Một tệp lớn hơn cả bàn vẫn được mở, không mất trắng", "=== ma/ten_tep.py" in chu(mh.soan(mh.tin)))

# 4. Quyết định nằm trong tệp
nhieu = [doc(t, f"n{i}") for i, t in enumerate([TEP[int(c)] for c in "012021102210120201"])]      # không theo chu kỳ, nếu không vòng lặp A01 coi là kẹt và dừng
g, so, gui, mh = lan(sua("ma/soat.py", CU, MOI, "LÝ DO SỐ 17", "a"), dung_tool("ghi_nho", "b", dieu="ĐIỀU CẦN NHỚ"), *nhieu, HET, tran=1500)
dat("Hội thoại đã bị cắt thật", len(gui[-1]) < len(mh.tin) and '"vi_sao"' not in chu(gui[-1])); dat("Quyết định và điều ghi nhớ đầu tiên vẫn tới tay mô hình sau khi hội thoại bị cắt", "LÝ DO SỐ 17" in chu(gui[-1]) and "ĐIỀU CẦN NHỚ" in chu(gui[-1]))
dat("Lời người dùng còn nguyên", DE in gui[-1][0]["content"])
s = so.tep.read_text(encoding="utf-8"); so.tep.write_text(s.replace("LÝ DO SỐ 17", "SỬA TRONG TỆP"), encoding="utf-8"); m = chu(mh.soan(mh.tin)); dat("Nội dung lấy từ TỆP chứ không từ bộ nhớ: sửa tệp thì lượt sau đổi theo", "SỬA TRONG TỆP" in m and "LÝ DO SỐ 17" not in m); so.tep.write_text(s, encoding="utf-8")
_, _, gui2, _ = lan(HET, d=g.parent, moi=False); dat("Phiên mới hoàn toàn, chỉ còn tệp sổ: lượt đầu đã thấy quyết định của phiên trước", "LÝ DO SỐ 17" in chu(gui2[0]) and "ĐIỀU CẦN NHỚ" in chu(gui2[0]))
_, so3, gui3, _ = lan(sua("ma/soat.py", "KHÔNG CÓ CHUỖI NÀY", "x", "QUYẾT ĐỊNH HỤT", "a"), HET); dat("Sửa hụt thì không được ghi thành quyết định", not so3.doc()["quyet_dinh"])
g4, so4, gui4, _ = lan(dung_tool("sua_tep", "a", duong_dan="ma/soat.py", cu=CU, moi=MOI), HET); dat("Sửa mà không nói vì sao thì bị từ chối, tệp không đổi", CU in (g4 / "ma/soat.py").read_text(encoding="utf-8") and '"is_error": true' in chu(gui4[1]))
g5, so5, gui5, _ = lan(doc("../so-tay.json", "a"), dung_tool("sua_tep", "b", duong_dan="../so-tay.json", cu="yeu_cau", moi="x", vi_sao="v"), HET); dat("Agent không đọc, không sửa thẳng được tệp sổ", so5.doc()["yeu_cau"] == DE and chu(gui5[-1]).count('"is_error": true') == 2)
try: SoTay(so.tep, "việc khác"); dat("Không ghi đè sổ của việc khác", False)
except ValueError: dat("Không ghi đè sổ của việc khác", True)
_, so6, gui6, _ = lan(sua("ma/soat.py", CU, MOI, "RIÊNG TRONG SỔ", "a"), *nhieu, HET, tran=1500, co_so=False); dat("Đối chứng: bỏ sổ thì quyết định đầu tiên biến mất khỏi ngữ cảnh", "RIÊNG TRONG SỔ" not in chu(gui6[-1]) and so6.doc()["quyet_dinh"])
_, _, gui7, _ = lan(dung_tool("ghi_nho", "a", dieu="CHỈ CÓ GHI NHỚ"), HET, d=(t7 := tempfile.mkdtemp())); _, _, gui8, _ = lan(HET, d=t7, moi=False); dat("Phiên trước chỉ ghi nhớ, chưa sửa gì: phiên mới vẫn thấy sổ ngay lượt đầu", "CHỈ CÓ GHI NHỚ" in chu(gui8[0]))
g9, so9, gui9, _ = lan(sua("ma/soat.py", CU, MOI, "    ", "a"), sua("ma/soat.py", CU, MOI, "d" * 301, "b"), dung_tool("ghi_nho", "c", dieu="  "), dung_tool("ghi_nho", "d", dieu="e" * 401), HET); dat("Lý do trống hay quá dài thì bị trả lại, không ghi cụt vào sổ", chu(gui9[-1]).count('"is_error": true') == 4 and not so9.doc()["quyet_dinh"] and not so9.doc()["ghi_nho"] and CU in (g9 / "ma/soat.py").read_text(encoding="utf-8"))
g, so, gui, mh = lan(ci("a"), HET); a = chu(mh.soan(mh.tin)); (g / "ma/gio.py").write_text("DOI = 1\n", encoding="utf-8"); b = chu(mh.soan(mh.tin)); dat("Tệp bị đổi từ ngoài sau khi chạy CI thì log không còn được gọi là còn đúng", "còn đúng với mã" in a and "còn đúng với mã" not in b and "đã cũ" in b)
hut = [{"role": "user", "content": DE}, *[m for i, e in enumerate((True, False, False)) for m in ({"role": "assistant", "content": [{"type": "tool_use", "id": f"s{i}", "name": "sua_tep", "input": {"duong_dan": "ma/x.py", "cu": "x" * 90, "moi": "y" * 90, "vi_sao": "v"}}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"s{i}", "content": "k", "is_error": e}]})]]; r = don(hut); dat("Lệnh sửa hụt giữ nguyên đoạn đã thử, chỉ lệnh sửa được mới rút gọn", "x" * 90 in chu(r[1]) and "đã áp dụng" in chu(r[3]))

d10 = Path(tempfile.mkdtemp()); g10 = d10 / "da"; dung(g10); so10 = SoTay(d10 / "so.json", DE); x10 = XuongNho(g10, so10, QUY_UOC); mh10 = GonGang(DongThe(ci("a"), sua("ma/soat.py", CU, MOI, "người dùng đặt 17", "b"), HET, doc("ma/gio.py", "c"), HET), x10); chay(mh10, x10, HE, DE, x10.danh_gia, GioiHan(luot=5, token=900_000, giay=60), lambda b: None); gui10 = [chu(n["tin"]) for n in mh10.mh.nhan]
dat("Mô hình báo xong mà CI của host đỏ: log của host là log mới nhất, chỉ gửi một bản, sổ cũng đổi theo", gui10[3].count("FAILED (") == 1 and "Host kiểm lại, chưa đạt" in gui10[3] and "còn đúng với mã hiện tại" in gui10[3] and "chưa chạy lại" not in gui10[3] and gui10[4].count("FAILED (") == 1)
dx = tempfile.mkdtemp(); xg = Path(dx, "da"); dung(xg, False); sx = SoTay(Path(dx, "so.json"), DE); xx = XuongNho(xg, sx, QUY_UOC); mx = GonGang(DongThe(ci("a"), doc("ma/gio.py", "b"), HET), xx); chay(mx, xx, HE, DE, lambda g: (True, "đạt"), GH, lambda b: None); cu_ = chu(mx.soan(mx.tin)); xx.goi("sua_tep", {"duong_dan": "ma/soat.py", "cu": MOI, "moi": CU, "vi_sao": "thử đổi"}, 20); tin_x = [*mx.tin, {"role": "assistant", "content": [{"type": "tool_use", "id": "z", "name": "sua_tep", "input": {"duong_dan": "ma/soat.py", "cu": MOI, "moi": CU, "vi_sao": "thử đổi"}}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "z", "content": "Đã sửa"}]}]; sau_ = chu(mx.soan(tin_x))
dat("Log xanh chỉ gửi một bản, trước và sau khi sửa tiếp", cu_.count("Ran ") == 1 and sau_.count("Ran ") == 1 and "đã sửa 1 chỗ" in sau_, f"{cu_.count('Ran ')}, {sau_.count('Ran ')}")
for vs, a, b in (("lý do thứ A", CU, MOI), ("lý do thứ B", MOI, CU), ("lý do thứ A", CU, MOI)): xx.goi("sua_tep", {"duong_dan": "ma/soat.py", "cu": a, "moi": b, "vi_sao": vs}, 20)
dat("Sửa qua, sửa lại rồi sửa qua lần nữa: mục cuối trong sổ là quyết định đang có hiệu lực", sx.doc()["quyet_dinh"][-1]["vi_sao"] == "lý do thứ A" and [y["vi_sao"] for y in sx.doc()["quyet_dinh"]].count("lý do thứ A") == 1)
xx.goi("chay_ci", {}, 20); a = sx.chu(xx.bam_ma()); (xg / "ma/gio.py").write_text("X = 1\n", encoding="utf-8"); x2 = XuongNho(xg, SoTay(Path(dx, "so.json")), QUY_UOC); b = chu(GonGang(DongThe(HET), x2).soan([{"role": "user", "content": "Làm tiếp"}])); dat("Mã bị đổi sau lần CI cuối: phiên mới đọc sổ biết kết quả CI đã cũ", "CI XANH" in a and "phải chạy lại" not in a and "phải chạy lại" in b)
xx.mo("ma/gio.py"); (xg / "ma/gio.py").unlink(); dat("Tệp đang mở bị xóa từ ngoài thì bỏ khỏi bàn, không hỏng lần chạy", "ma/gio.py" not in xx.ban(5000))

# 5. Thước đo
with tempfile.TemporaryDirectory() as d: dung(Path(d, "a"), False); dung(Path(d, "b")); a, b = cham(Path(d, "a")), cham(Path(d, "b")); dat("Thước chấm: dự án đúng đạt hết, dự án hỏng trượt cả bài lộ lẫn bài ẩn", all(a.values()) and not b["bài thử lộ"] and sum(not x for x in b.values()) >= 4, f"{sum(not x for x in b.values())} mục trượt")
g, so, gui, mh = lan(*nhieu, HET); dat("Đến lượt cuối của một hội thoại dài, bản gửi đi nhỏ hơn một nửa bản gốc", mh.nk[-1]["sau"] < mh.nk[-1]["truoc"] / 2, f"{mh.nk[-1]['truoc']} → {mh.nk[-1]['sau']} token ước lượng")
print(f"{sum(diem)}/{len(diem)} mục đạt"); sys.exit(not all(diem))

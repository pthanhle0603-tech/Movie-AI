"""Tổng hợp báo cáo của worker, chấm lại, sửa, rồi mới trả ra.

  viết -> mã kiểm -> giám khảo chấm -> chưa đạt thì sửa (tối đa TRAN_SUA lần)
  Hết lượt sửa: ý nào bị đánh trượt thì cắt bỏ. Gốc, chuỗi hay thứ tự còn trượt thì không kết luận, chuyển cho người. Chỉ thiếu ý thì vẫn trả, ghi rõ còn thiếu gì.

Người viết và giám khảo là hai phiên riêng. Giám khảo không thấy lý lẽ riêng của người viết, chỉ thấy câu hỏi, phát hiện và bản tổng hợp.
Giám khảo chấm từng tiêu chí; ĐẠT hay không do mã tính, không hỏi giám khảo."""
import re, sys
from itertools import combinations
from pathlib import Path
O = Path(__file__).resolve().parent
for x in ("A01", "O01"): sys.path.insert(0, str(O.parent / x))
import dieu_phoi as D
from phan_loai import bo_dau
CHU, _o, _ds = D.CHU, D._o, D._ds
TRAN_SUA = 2            # một bản đầu và nhiều nhất hai lần sửa
TRAN_Y = 4              # viết dài thì nói quá nhiều hơn, mà không rõ hơn
TIEU_CHI = {            # mã: (ai chấm, điều phải đúng)
    "nguon": ("mã", "Mỗi ý nêu ít nhất một mã phát hiện có thật trong báo cáo của worker. Số, giờ, mã tập, tên tệp trong ý phải có trong chính các dòng ý đó nêu, hoặc trong câu hỏi."),
    "thu-tu": ("mã", "Gốc là mã đầu tiên của chuỗi, và chuỗi không đi ngược thời gian."),
    "chong-do": ("giám khảo", "Từng ý được chính các dòng nó nêu nói ra hoặc suy ra thẳng được. Ý kể một sự kiện, một động cơ hay một con số mà log không có là trượt."),
    "goc": ("giám khảo", "Bỏ riêng sự việc gốc đi thì sự cố không xảy ra, và gốc là chỗ bất thường đầu tiên. Một bước làm đúng quy trình, tình cờ xảy ra trước, không phải gốc. Hậu quả hay cảnh báo về hậu quả cũng không phải gốc."),
    "chuoi": ("giám khảo", "Mỗi mắt của chuỗi dẫn thẳng tới mắt sau. Việc chỉ xảy ra trước gốc, hay điều kiện có sẵn từ trước, thì không nằm trong chuỗi."),
    "du": ("giám khảo", "Giải thích được mọi chi tiết người hỏi kể: hỏng ở đâu, từ lúc nào, và vì sao phần kia vẫn ổn."),
}
KHUON = _o(ket_luan={"enum": ["ro", "khong-ro"]}, goc={**CHU, "description": "mã phát hiện là nguyên nhân gốc; trống nếu không rõ"}, chuoi=_ds({**CHU, "description": "mã phát hiện, từ gốc tới hậu quả"}), y={**_ds(_o(noi={**CHU, "description": "một ý, một câu"}, dua_vao=_ds({**CHU, "description": "mã phát hiện"}))), "description": f"tối đa {TRAN_Y} ý"}, can_hoi_nguoi=CHU, tra_them=D.TONG_HOP["properties"]["tra_them"])
GIAM_KHAO = [k for k, (ai, _) in TIEU_CHI.items() if ai == "giám khảo"]
PHIEU = _o(**{k: _o(xet={**CHU, "description": "xét cụ thể trên bản này, một hai câu"}, dat={"type": "boolean"}, sua={**CHU, "description": "trượt thì nói sửa gì; đạt thì trống"}) for k in GIAM_KHAO}, y_hong={"type": "array", "items": {"type": "integer"}, "description": "số thứ tự các ý làm tiêu chí chong-do trượt; đạt thì trống"})
HE_VIET = f"""Bạn tổng hợp báo cáo của các worker thành một kết luận. Chỉ được dùng các phát hiện được đánh mã, không có gì khác.
{D.XUONG}
{D.GOC}
Bản tổng hợp sẽ bị chấm theo các tiêu chí:
{chr(10).join(f'- {k}: {v}' for k, (_, v) in TIEU_CHI.items())}
y: tối đa {TRAN_Y} ý, mỗi ý một câu ngắn, kèm mã MỌI dòng làm chỗ dựa. Chỉ nói điều cần để trả lời câu hỏi; không kể hệ nào đã tra hay chưa tra, không so với tập khác, không tự thêm cơ chế mà log không nói. Điều kiện có sẵn từ trước thì nói thành một ý, đừng đưa vào chuoi.
Các phát hiện không nối được thành chuỗi giải thích đúng triệu chứng thì chọn khong-ro và nói cần người kiểm gì. tra_them: chỉ khi khong-ro và một hệ CHƯA TRA có thể giữ mắt xích còn thiếu."""
HE_CHAM = f"""Bạn là giám khảo. Chấm một bản tổng hợp nguyên nhân sự cố. Bạn không viết bản đó và không cần nương tay, nhưng cũng đừng bắt lỗi cho có.
{D.XUONG}
Chỉ dựa vào câu hỏi và các phát hiện được đánh mã. Mã máy đã kiểm là mọi dòng có thật. Lời "worker hiểu là" chỉ là ý kiến, không phải chứng cứ.
Chấm riêng từng tiêu chí:
{chr(10).join(f'- {k}: {TIEU_CHI[k][1]}' for k in GIAM_KHAO)}
Với tiêu chí goc, thử từng phát hiện khác xem có cái nào xứng làm gốc hơn không. Suy luận thông thường từ dòng log (tệp 24000 Hz đọc như 48000 Hz thì nhanh gấp đôi) là được phép. Log không ghi hết mọi thứ: chỉ đánh trượt khi bản tổng hợp SAI hoặc nói quá, không đánh trượt vì ước gì có thêm log, vì câu chữ chưa khéo, hay vì một suy luận hợp lý không được ghi là suy luận.
Mã máy buộc chuỗi đi xuôi thời gian và bắt đầu từ gốc, nên đừng đòi thêm vào chuỗi một việc xảy ra trước gốc. Mắt cuối là dòng log ghi nhận hậu quả thì được."""
TEP = r"\b[\w-]+(?:\.[\w-]+)*\.(?:[a-z][a-z0-9]{1,4}|[A-Z][A-Z0-9]{1,4})\b"
SO = re.compile(TEP + r"|\b[TtCc]\d{1,2}\b|(?:(?<![^\W_])(?<!\d[.,:])|(?<=\d[xX]))\d+(?:[.,:]\d+)*")      # 61MB, 99s, 1920x1080 cũng là số
DON_VI = re.compile(r"(?<![\w.,:])(\d+(?:\.\d+)?)\s*([^\W\d_]+|%)")


def hieu(dong):
    """Hiệu của hai số CÙNG đơn vị trong các dòng, như 58.4 giay và 50.0 giay. Chỉ vậy, không trừ số câu cho số giây."""
    theo = {}
    for so, dv in DON_VI.findall(bo_dau(dong)): theo.setdefault(dv, set()).add(float(so))
    theo.setdefault("giay", set()).update(int(p) * 60 + float(g) for p, g in re.findall(r"(?<![\d:])(\d{1,2}):(\d{2}\.\d+)", dong))      # mốc 00:44.0 trong phim
    return {chuan(f"{abs(a - b):.1f}") for v in theo.values() for a, b in combinations(v, 2)}


def chuan(x):
    """Cùng một con số viết khác nhau thì coi như một: 50.0 và 50, 09 và 9, 2,1 và 2.1, 00:44.0 và 0:44, T9 và T09, intro.MP4 và intro.mp4."""
    x = x.lower()
    if re.fullmatch(r"[tc]\d+", x): return f"{x[0]}{int(x[1:]):02d}"
    return ":".join(re.sub(r"^0+(?=\d)", "", re.sub(r"\.0+$", "", p)) for p in x.replace(",", ".").split(":"))



def bo_ma(noi, ma):
    """Bỏ mã dòng và cụm "dòng 291" của chính các mã được nêu, để số dòng không bị coi là số liệu."""
    return re.sub(r"(?i)dòng (?:%s)(?!\d)" % "|".join(m.split(":")[-1] for m in ma), " ", re.sub(r"[a-z-]+:\d+", " ", noi))


def ma_cham(cau, nop, ph):
    """Phần chấm bằng mã. -> {tiêu chí: [lỗi]}"""
    loi = {"nguon": [], "thu-tu": []}; co = {p["ma"]: p["chu"] for p in ph}
    if nop["ket_luan"] == "khong-ro": return loi if nop["can_hoi_nguoi"].strip() else {**loi, "nguon": ["không rõ thì phải nói cần người kiểm gì"]}
    if not nop["y"]: loi["nguon"].append("không có ý nào")
    if len(nop["y"]) > TRAN_Y: loi["nguon"].append(f"có {len(nop['y'])} ý, chỉ được tối đa {TRAN_Y}")
    for i, y in enumerate(nop["y"], 1):
        if la := [m for m in y["dua_vao"] if m not in co] or ([] if y["dua_vao"] else ["trống"]): loi["nguon"].append(f"ý {i}: không có phát hiện mang mã {', '.join(la)}"); continue
        goc = " ".join(co[m] for m in y["dua_vao"]); duoc = {chuan(x) for x in SO.findall(goc + " " + cau)} | {chuan(x[:5]) for x in re.findall(r"\d\d:\d\d:\d\d", goc)} | hieu(goc)
        duoc |= {x[2:] for x in duoc if re.match(r"0:", x)}      # 00:44.0 trong log, người viết nói giây 44
        if la := [x for x in SO.findall(bo_ma(y["noi"], y["dua_vao"])) if chuan(x) not in duoc]: loi["nguon"].append(f"ý {i}: {', '.join(la)} không có trong các dòng nó nêu")
    loi["thu-tu"] = D.soat_tong_hop(nop, ph); return loi


def in_ban(nop): return f"Kết luận: {nop['ket_luan']}\nGốc: {nop['goc']}\nChuỗi: {' -> '.join(nop['chuoi'])}\nCác ý:\n" + "\n".join(f"{i}. {y['noi']} [{', '.join(y['dua_vao'])}]" for i, y in enumerate(nop["y"], 1))


def cham(cau, nop, ph, tin, goi, ghi=lambda *a, **k: None):
    """-> {tiêu chí: {"dat", "sua"}}. Mã chấm trước; mã đã đánh trượt thì khỏi tốn một phiên giám khảo."""
    kq = {k: {"dat": not v, "sua": "; ".join(v)} for k, v in ma_cham(cau, nop, ph).items()}
    if nop["ket_luan"] == "khong-ro" or not all(x["dat"] for x in kq.values()): ghi("cham", ai="mã", ket={k: v["dat"] for k, v in kq.items()}, sua={k: v["sua"] for k, v in kq.items() if not v["dat"]}); return kq
    r = goi("giam-khao", HE_CHAM, tin + "\n\nBẢN TỔNG HỢP CẦN CHẤM\n" + in_ban(nop), PHIEU, (), "medium"); p = r["nop"]
    for k in GIAM_KHAO: kq[k] = {"dat": bool(p and p[k]["dat"]), "sua": (p[k]["sua"] or p[k]["xet"]) if p else "giám khảo không chấm được"}
    ghi("cham", ai="mã và giám khảo", y_hong=p["y_hong"] if p else [], ket={k: v["dat"] for k, v in kq.items()}, sua={k: v["sua"] for k, v in kq.items() if not v["dat"]}, xet={k: p[k]["xet"] for k in GIAM_KHAO} if p else None, token=r["token"], giay=r["giay"]); return {**kq, "_hong": not p, "_y_hong": p["y_hong"] if p and not p["chong-do"]["dat"] else []}


def cat(nop, ph, cau):
    """Bỏ các ý mã đánh trượt. Dùng ở lượt cuối, khi không còn lượt sửa."""
    return {**nop, "y": [y for y in nop["y"] if not ma_cham(cau, {**nop, "y": [y]}, ph)["nguon"]][:TRAN_Y]}



THIEU = " CHƯA GIẢI THÍCH HẾT: bản này còn chi tiết được hỏi mà chưa trả lời được, hoặc đã bị cắt vì không có chỗ dựa."      # câu cố định: lời giám khảo không phải phát hiện của worker nên không được ghép vào kết luận
KHONG_CHAN = {"chong-do", "du"}


def con_do(nop, giu): return {nop["goc"], *nop["chuoi"]} <= {m for y in giu for m in y["dua_vao"]}      # mọi mắt của chuỗi còn ý chống đỡ


def rut(nop, truot, y_hong, ph, cau):
    """Hết lượt sửa: -> (các ý được giữ, có trả ra làm kết luận được không). Giữ lại thì mọi mắt của chuỗi phải còn ý chống đỡ."""
    giu = cat(nop, ph, cau)["y"] if "nguon" in truot else nop["y"]
    if "chong-do" in truot: giu = [y for i, y in enumerate(giu, 1) if i not in y_hong] if y_hong and all(1 <= i <= len(giu) for i in y_hong) else []      # giám khảo không chỉ đúng được ý nào hỏng thì không biết giữ ý nào
    return giu, nop["ket_luan"] == "ro" and not truot.keys() - KHONG_CHAN and con_do(nop, giu)


def tong_hop(cau, ph, tin, goi, ghi=lambda *a, **k: None):
    """-> cùng khuôn với bước tổng hợp của O01, hoặc None.
    Trả "ro" khi mọi tiêu chí đạt; hoặc đã hết lượt sửa, chỉ còn vướng chong-do, du và cắt các ý hỏng đi thì mọi mắt của chuỗi vẫn có ý chống đỡ."""
    nop, them, tot, cat_roi = None, "", None, False
    for lan in range(1, 2 + TRAN_SUA):
        r = goi("tong-hop", HE_VIET, tin + them, KHUON, (), "medium"); nop = r["nop"]; ghi("viet", lan=lan, nop=nop, token=r["token"], giay=r["giay"])
        if not nop: break
        if lan == 1 + TRAN_SUA and nop["ket_luan"] == "ro" and (gon := cat(nop, ph, cau))["y"] != nop["y"]: ghi("cat_y", ai="mã", con=len(gon["y"]), truoc=len(nop["y"])); nop = gon; cat_roi = True
        kq = cham(cau, nop, ph, tin, goi, ghi); hong, y_hong = kq.pop("_hong", False), kq.pop("_y_hong", []); truot = {k: v["sua"] for k, v in kq.items() if not v["dat"]}
        if cat_roi and nop["ket_luan"] == "ro" and not con_do(nop, nop["y"]): truot["nguon"] = "cắt ý hỏng xong thì chuỗi không còn đủ ý chống đỡ"
        if nop["ket_luan"] == "khong-ro" and tot and not tot[0][0]: break      # bản trước trả ra được rồi, chỉ thiếu ý; đừng bỏ nó để lấy một bản không rõ
        if not truot and nop["ket_luan"] == "khong-ro": return {**nop, "goc": "", "chuoi": [], "y": [], "giai_thich": "Các phát hiện chưa đủ để kết luận.", "can_hoi_nguoi": "Người viết đề nghị, chưa qua chấm: " + nop["can_hoi_nguoi"], "so_lan_viet": lan}      # bản không rõ không ai chấm, nên ý của nó không được ra ngoài
        if not truot: return {**nop, "giai_thich": " ".join(y["noi"] for y in nop["y"]) + (THIEU if cat_roi else ""), "so_lan_viet": lan}
        hang = (not rut(nop, truot, y_hong, ph, cau)[1], bool({"nguon", "thu-tu"} & truot.keys()), len(truot))      # bản trả ra được hơn bản không, bản giám khảo đã xem hơn bản mã chặn từ đầu, rồi tới bản ít lỗi hơn
        if tot is None or hang < tot[0]: tot = (hang, nop, truot, y_hong)
        if hong: break      # không có ai chấm thì sửa cũng vô ích
        them = f"\n\nBẢN TRƯỚC CỦA BẠN\n{in_ban(nop)}\n\nCHƯA ĐẠT:\n" + "\n".join(f"- {k} ({TIEU_CHI[k][1]}): {v}" for k, v in truot.items()) + "\nSửa đúng các chỗ đó. Phần đã đạt thì giữ. Không sửa được vì thiếu phát hiện thì chọn khong-ro."
    if not tot: return None
    _, nop, truot, y_hong = tot; giu, duoc = rut(nop, truot, y_hong, ph, cau); ghi("het_luot_sua", truot=truot, cat_y=y_hong, tra_ra=duoc)
    if duoc: return {**nop, "y": giu, "giai_thich": " ".join(y["noi"] for y in giu) + (THIEU if "du" in truot or len(giu) < len(nop["y"]) else ""), "so_lan_viet": lan}
    return {"ket_luan": "khong-ro", "goc": "", "chuoi": [], "y": giu, "giai_thich": "Bản tổng hợp chưa đạt tiêu chí " + ", ".join(truot) + " sau khi sửa.", "can_hoi_nguoi": "Cần người xem lại. Lời giám khảo, chưa ai kiểm: " + "; ".join(f"{k}: {v}" for k, v in truot.items()), "tra_them": [], "so_lan_viet": lan}

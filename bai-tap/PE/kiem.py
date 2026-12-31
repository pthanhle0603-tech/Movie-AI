"""Kiểm output bằng mã, trước khi bước sau được dùng. Schema chỉ giữ đúng hình dạng; phần này kiểm khoảng giá trị và luật nghiệp vụ.
kiem(tho, tai_lieu, tuyen) trả về (đối tượng hoặc None, danh sách lý do chặn). Bị chặn thì chuyển người xem."""
import ast, html, json, operator, re
from pathlib import Path
from jsonschema import Draft202012Validator
SCHEMA = {t: json.loads((Path(__file__).resolve().parent / f"schema-{t}.json").read_text(encoding="utf-8")) for t in ("tra-cuu", "tinh-toan")}
# hai tập cộng lại 70 giây, 18 cảnh
KHOANG = {"giay": (0, 70), "canh": (0, 18), "cau_thoai": (0, 20), "tuoi": (0, 200), "trieu_dong": (0, 1000), "lan": (0, 1000)}
PHEP = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


def gon(s): return re.sub(r"\s+", " ", html.unescape(s).replace("**", "")).strip()      # ** là dấu in đậm của Markdown, không phải nội dung


def tinh(chu):
    """Tính biểu thức chỉ có số, + - * và ngoặc. Thứ khác thì báo ValueError; không dùng eval."""
    def di(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in PHEP: return PHEP[type(n.op)](di(n.left), di(n.right))
        raise ValueError(chu)
    if len(chu) > 200: raise ValueError("dài quá")
    try: return di(ast.parse(chu.strip(), mode="eval").body)
    except SyntaxError: raise ValueError(chu)


def kiem(tho, tai_lieu, tuyen):
    try: o = json.loads(tho)
    except Exception: return None, ["không phải JSON"]
    if sai := [f"schema, {'.'.join(map(str, e.path)) or 'gốc'}: {e.message[:80]}" for e in Draft202012Validator(SCHEMA[tuyen]).iter_errors(o)]: return None, sai
    if o["ket_luan"] == "khong_du_bang_chung": return o, ["không đủ bằng chứng mà vẫn có đáp án"] if o["dap_an"] is not None or o["so"] is not None else []
    chan = []
    if not o["dap_an"]: chan.append("trả lời mà thiếu dap_an")
    elif len(o["dap_an"].split()) > 40: chan.append("dap_an quá dài")
    if not o["trich_dan"]: chan.append("trả lời mà không có trích dẫn")
    for q in o["trich_dan"]:
        if len(gon(q["cau"])) < 3 or gon(q["cau"]) not in gon(tai_lieu[q["nguon"]]): chan.append(f"trích dẫn không có trong {q['nguon']}: {q['cau'][:60]}")
    if (o["so"] is None) != (o["don_vi"] == "khong"): chan.append("so và don_vi không khớp nhau")
    elif o["so"] is not None and not KHOANG[o["don_vi"]][0] <= o["so"] <= KHOANG[o["don_vi"]][1]: chan.append(f"số {o['so']} {o['don_vi']} ngoài khoảng cho phép")
    if tuyen == "tinh-toan":
        try:
            if tinh(o["phep_tinh"] or "") != o["so"]: chan.append(f"phép tính {o['phep_tinh']} không ra {o['so']}")
        except ValueError: chan.append(f"phep_tinh không tính được: {str(o['phep_tinh'])[:60]}")
    return o, chan

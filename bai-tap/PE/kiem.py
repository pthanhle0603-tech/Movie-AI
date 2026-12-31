"""Kiểm output bằng mã, trước khi bước sau được dùng. Schema chỉ giữ đúng hình dạng; phần này kiểm khoảng giá trị và luật nghiệp vụ.
kiem(tho, tai_lieu, co_the) trả về (đối tượng hoặc None, danh sách lý do chặn). Bị chặn thì chuyển người xem."""
import html, json, re
from pathlib import Path
from jsonschema import Draft202012Validator
SCHEMA = json.loads((Path(__file__).resolve().parent / "schema.json").read_text(encoding="utf-8")); SOAT = Draft202012Validator(SCHEMA)
# phim dưới 60 giây; hai tập cộng lại 18 cảnh
KHOANG = {"giay": (0, 60), "canh": (0, 18), "cau_thoai": (0, 20), "tuoi": (0, 200), "trieu_dong": (0, 1000), "lan": (0, 1000)}


def gon(s): return re.sub(r"\s+", " ", html.unescape(s)).strip()


def tach(tho):
    """Đúng một cặp thinking rồi một cặp answer. Trả về (phần suy luận, JSON thô)."""
    m = re.fullmatch(r"\s*<thinking>(.*?)</thinking>\s*<answer>(.*?)</answer>\s*", tho, re.S)
    return (m[1].strip(), m[2]) if m and "<answer>" not in m[1] else (None, None)


def kiem(tho, tai_lieu, co_the=False):
    if co_the:
        _, tho = tach(tho)
        if tho is None: return None, ["không đúng dạng thinking rồi answer"]
    try: o = json.loads(tho)
    except Exception: return None, ["không phải JSON"]
    if sai := [f"schema, {'.'.join(map(str, e.path)) or 'gốc'}: {e.message[:80]}" for e in SOAT.iter_errors(o)]: return None, sai
    if o["ket_luan"] == "khong_du_bang_chung": return o, ["không đủ bằng chứng mà vẫn có đáp án"] if o["dap_an"] is not None or o["so"] is not None else []
    chan = []
    if not o["dap_an"]: chan.append("trả lời mà thiếu dap_an")
    elif len(o["dap_an"].split()) > 40: chan.append("dap_an quá dài")
    if not o["trich_dan"]: chan.append("trả lời mà không có trích dẫn")
    for q in o["trich_dan"]:
        if len(gon(q["cau"])) < 3 or gon(q["cau"]) not in gon(tai_lieu[q["nguon"]]): chan.append(f"trích dẫn không có trong {q['nguon']}: {q['cau'][:60]}")
    if (o["so"] is None) != (o["don_vi"] == "khong"): chan.append("so và don_vi không khớp nhau")
    elif o["so"] is not None and not KHOANG[o["don_vi"]][0] <= o["so"] <= KHOANG[o["don_vi"]][1]: chan.append(f"số {o['so']} {o['don_vi']} ngoài khoảng cho phép")
    return o, chan

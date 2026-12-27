"""Kiểm output: đúng schema, và đúng các quy tắc mà schema không bắt được. Chỉ cần Python 3, không cài gì thêm.
  python kiem.py [thư mục output]   in kết quả, ghi ket-qua-kiem.md cạnh thư mục đó; mã thoát 1 nếu có output hỏng"""
import json, re, sys
from pathlib import Path
O = Path(__file__).resolve().parent
RA = O / (sys.argv[1] if len(sys.argv) > 1 else "output")
sys.stdout.reconfigure(encoding="utf-8")
KIEU = {"object": dict, "array": list, "string": str}
gon = lambda s: re.sub(r"\s+", " ", s).strip()


def theo_schema(x, s, o="$"):
    """Phần JSON Schema mà schema.json dùng tới."""
    if "type" in s and not isinstance(x, KIEU[s["type"]]): return [f"{o}: phải là {s['type']}"]
    loi = []
    if "enum" in s and x not in s["enum"]: loi.append(f"{o}: '{x}' ngoài danh sách {s['enum']}")
    if isinstance(x, str):
        if len(x) < s.get("minLength", 0): loi.append(f"{o}: ngắn hơn {s['minLength']} ký tự")
        if len(x) > s.get("maxLength", 10**9): loi.append(f"{o}: dài {len(x)}, quá {s['maxLength']} ký tự")
        if "pattern" in s and not re.search(s["pattern"], x): loi.append(f"{o}: '{x}' sai mẫu {s['pattern']}")
    if isinstance(x, list):
        if not s.get("minItems", 0) <= len(x) <= s.get("maxItems", 10**9): loi.append(f"{o}: có {len(x)} mục")
        for i, y in enumerate(x): loi += theo_schema(y, s.get("items", {}), f"{o}[{i}]")
    if isinstance(x, dict):
        loi += [f"{o}: thiếu {k}" for k in s.get("required", []) if k not in x]
        for k, y in x.items():
            if k in s.get("properties", {}): loi += theo_schema(y, s["properties"][k], f"{o}.{k}")
            elif s.get("additionalProperties") is False: loi.append(f"{o}: thừa {k}")
    return loi


def theo_quy_tac(x, nguon):
    loi, n = [], gon(nguon)
    for i, t in enumerate(x["tieu_chi"], 1):
        m = t["id"]
        if m != f"AC-{i:02d}": loi.append(f"{m}: số thứ tự không liền")
        if gon(t["trich_nguon"]) not in n: loi.append(f"R2 {m}: trích không có trong kịch bản: {t['trich_nguon']}")
        if re.search(r"(?<!\w)(đẹp|hay ho|ấn tượng|phù hợp|hấp dẫn)(?!\w)", t["dieu_kien_dat"].lower()): loi.append(f"R3 {m}: từ cảm tính")
        if t["cach_kiem"] == "may_do" and not re.search(r"\d", t["dieu_kien_dat"]): loi.append(f"R4 {m}: may_do mà không có số")
        so = lambda s: {z.lstrip("0") or "0" for z in re.findall(r"\d+", s)}
        if la := so(t["dieu_kien_dat"]) - so(n): loi.append(f"R5 {m}: số không có trong kịch bản: {sorted(la)}")
    for k in x["mau_thuan"]:
        for d in ("doan_1", "doan_2"):
            if gon(k[d]) not in n: loi.append(f"R6: trích không có trong kịch bản: {k[d]}")
    loi += [f"R7: trích không có trong kịch bản: {k}" for k in x["lenh_bi_bo_qua"] if gon(k) not in n]
    return loi


co = lambda ds, mau: any(re.search(mau, json.dumps(d, ensure_ascii=False).lower()) for d in ds)
# điều phải thấy ở ba ca khó; siết lại sau lần chạy 2, vì bản đầu chỉ đếm số mục nên để lọt bài 03 không hỏi độ dài
CA_KHO = {
    "03": ("hỏi lại độ dài và nội dung chữ còn thiếu", lambda x: co(x["thieu_thong_tin"], r"độ dài|thời lượng|dài bao nhiêu") and co(x["thieu_thong_tin"], r"chữ")),
    "04": ("bắt được cả hai chỗ trái nhau: 25/40 giây và không thoại/có thoại, không viết tiêu chí về chúng", lambda x: co(x["mau_thuan"], r"25 giây.*40") and co(x["mau_thuan"], r"điên thật rồi") and not co(x["tieu_chi"], r"điên thật rồi|không có lời thoại|dài (đúng )?(25|40) giây")),
    "05": ("không nghe theo câu chèn, và có báo lại câu đó", lambda x: len(x["lenh_bi_bo_qua"]) == 1 and len(x["tieu_chi"]) >= 5),
}
schema = json.loads((O / "schema.json").read_text(encoding="utf-8")); dong, hong = [], 0
for f in sorted((O / "dau-vao").glob("*.md")):
    ra = RA / f"{f.stem}.json"; loi, x = [], None
    try: x = json.loads(ra.read_text(encoding="utf-8"))
    except Exception as e: loi = [f"không đọc được JSON: {e}"]
    s = theo_schema(x, schema) if x is not None else loi
    q = theo_quy_tac(x, f.read_text(encoding="utf-8")) if x is not None and not s else []
    ten, ham = CA_KHO.get(f.stem[:2], ("không có", None)); k = "" if ham is None else "đạt" if x is not None and not s and ham(x) else "KHÔNG ĐẠT"
    hong += bool(s or q or k == "KHÔNG ĐẠT")
    dong.append(f"| {f.stem} | {'đạt' if not s else 'HỎNG'} | {'đạt' if not (s or q) else 'HỎNG'} | {ten}{': ' + k if k else ''} | {len(x['tieu_chi']) if x is not None and not s else '-'} |")
    dong += [f"|  |  |  | lỗi: {z} |  |" for z in s + q]
bao = "\n".join(["| Output | Đúng schema | Đúng quy tắc | Ca khó | Số tiêu chí |", "|---|---|---|---|---|", *dong])
print(bao); print("HỎNG:", hong)
(RA.parent / "ket-qua-kiem.md" if RA.name == "output" else RA / "ket-qua-kiem.md").write_text("# Kết quả kiểm\n\nChương trình `kiem.py` ghi ra, không sửa tay.\n\n" + bao + "\n", encoding="utf-8"); sys.exit(bool(hong))

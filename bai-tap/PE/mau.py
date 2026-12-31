"""Mẫu prompt là tệp có phiên bản: prompt/<id>/<bản>.md. Phần trước "=== user ===" là phần cố định, phần sau là phần thay đổi.
{{ten}}   biến không tin cậy: mã hóa & < > để dữ liệu không tự đóng thẻ.   {{{ten}}}   biến của chính mình (schema), chèn nguyên.
Thiếu biến, thừa biến, hay sửa tệp mà không tăng bản đều báo lỗi, không chạy tiếp.
  python mau.py khoa     ghi mã băm của bản mới vào khoa.json; bản đã có thì không cho đổi"""
import hashlib, json, re, sys
from pathlib import Path
O = Path(__file__).resolve().parent; KHOA = O / "khoa.json"; NGAT = "\n=== user ===\n"
BIEN = re.compile(r"\{\{\{(\w+)\}\}\}|\{\{(\w+)\}\}")


class LoiMau(Exception): pass


def bam(chu): return hashlib.sha256(chu.replace("\r\n", "\n").encode()).hexdigest()
def ma_hoa(v): return str(v).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def doc_khoa(): return json.loads(KHOA.read_text(encoding="utf-8")) if KHOA.exists() else {}


def doc(ma, ban):
    t = (O / f"prompt/{ma}/{ban}.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    if doc_khoa().get(f"{ma}@{ban}") != bam(t): raise LoiMau(f"{ma}@{ban}: nội dung khác mã băm đã khóa. Muốn sửa thì tạo bản mới")
    if t.count(NGAT) != 1: raise LoiMau(f"{ma}@{ban}: phải có đúng một dòng === user ===")
    return t


def dung(ma, ban, **bien):
    """Trả về {system, user, mau, ban, bam_mau, bam_prompt}."""
    t = doc(ma, ban); can = {a or b for a, b in BIEN.findall(t)}
    if can - set(bien): raise LoiMau(f"{ma}@{ban}: thiếu biến {sorted(can - set(bien))}")
    if set(bien) - can: raise LoiMau(f"{ma}@{ban}: thừa biến {sorted(set(bien) - can)}")
    if rong := sorted(k for k, v in bien.items() if v is None or not str(v).strip()): raise LoiMau(f"{ma}@{ban}: biến rỗng {rong}")
    # thay một lượt trên từng nửa: dữ liệu chứa {{x}} hay "=== user ===" không đổi được cấu trúc
    he, ng = (BIEN.sub(lambda m: str(bien[m[1]]) if m[1] else ma_hoa(bien[m[2]]), p).strip() for p in t.split(NGAT))
    return {"system": he, "user": ng, "mau": ma, "ban": ban, "bam_mau": bam(t), "bam_prompt": bam(he + NGAT + ng)}


if __name__ == "__main__" and sys.argv[1:] == ["khoa"]:
    sys.stdout.reconfigure(encoding="utf-8"); khoa = doc_khoa()
    for f in sorted((O / "prompt").glob("*/*.md")):
        k, h = f"{f.parent.name}@{f.stem}", bam(f.read_text(encoding="utf-8"))
        if khoa.setdefault(k, h) != h: sys.exit(f"{k}: bản đã khóa mà nội dung khác. Tạo tệp bản mới")
    KHOA.write_text(json.dumps(khoa, indent=1) + "\n", encoding="utf-8", newline="\n"); print(len(khoa), "bản đã khóa")

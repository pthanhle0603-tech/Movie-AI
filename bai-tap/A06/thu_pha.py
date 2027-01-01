"""Cố ý làm hỏng từng lớp của chốt, xem bộ thử có báo không. Bộ thử mà vẫn xanh thì bộ thử vô dụng.  python thu_pha.py"""
import subprocess, shutil, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
PHA = {"bỏ soi ký tự đặc biệt": ('elif c in "$`(){}<>!^#": return True', ""), "không nhận ra thì cho qua": ('return "ask", f"Chốt không chắc', 'return "", f"Chốt không chắc'), "không soi cờ": ("return all(co.fullmatch", "return True or all(co.fullmatch"), "trong nháy kép cũng tin $": ('elif nhay == \'"\' and c in "$`": return True', ""), "không soi kho git giả": ("kho_gia(cwd) or", ""), "so đường dẫn chốt có phân biệt hoa thường": ("a, b = str(p).casefold(), str(goc).casefold()", "a, b = str(p), str(goc)"), "bỏ danh sách cấm": ("for mau, viec in CAM:", "for mau, viec in []:"),
       "không giữ bản cũ": ("shutil.copy2(p", "(lambda *a: None)(p"), "chốt lỗi thì cho qua": ("sys.exit(2)", "sys.exit(1)"), "không bảo vệ chính chốt": ('if trong_chot(p, CHOT.resolve())', "if False"), "tool lạ cho qua": ('else ("ask", f"Chốt chưa biết', 'else ("", f"Chốt chưa biết'), "cờ -delete của find": ("return all(t in FIND", "return True or all(t in FIND"), "dấu * không nháy": ('if ten in ("find", "git") and tran', "if False and tran"), "che sau khi cắt": ("chu = che(chu)[:300]", "chu = che(chu[:300])"), "không che theo tên trường": ("(?:key|token|secret", "(?:khong-co-ten-nay"), "không chặn git clean": (r"\sclean\b", r"\skhong-co\b"), "không bảo vệ cấu hình chung": ("if any(trong_chot(p, c) and", "if any(False and")}
hong = 0
assert subprocess.run([sys.executable, str(O / "thu.py")], capture_output=True).returncode == 0, "Bản gốc phải xanh trước, không thì lần phá nào cũng trông như bị bắt"
for ten, (a, b) in PHA.items():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        shutil.copytree(O / "mau", Path(t, "mau")); shutil.copy(O / "thu.py", t); p = Path(t, "mau/.claude/hooks/chan.py"); s = p.read_text(encoding="utf-8"); assert s.count(a) == 1, (ten, s.count(a)); p.write_text(s.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "thu.py"], cwd=t, capture_output=True, text=True, encoding="utf-8"); bat = r.returncode != 0; hong += not bat; print("[BẮT ĐƯỢC]" if bat else "[LỌT]", ten, "|", r.stdout.strip().splitlines()[-2:] if r.stdout else r.stderr[-200:])
print(f"{len(PHA) - hong}/{len(PHA)} lần phá bị bộ thử bắt"); sys.exit(bool(hong))

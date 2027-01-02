"""Gỡ từng chốt trong một bản chép rồi chạy thu.py: bài thử phải đỏ. Còn xanh nghĩa là chốt đó không ai canh.   python thu_pha.py"""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
PHA = [
    ("host.py", '"tool_choice": {"type": "none" if cuoi else "auto"}', '"tool_choice": {"type": "any"}', "ép gọi tool"),
    ("host.py", '"none" if cuoi else "auto"', '"auto"', "lượt cuối vẫn auto"),
    ("host.py", "if luot == tran - 1: tin", "if False: tin", "không báo lượt cuối"),
    ("host.py", "if luot == tran - 1: tin", "if True: tin", "báo lượt cuối quá sớm"),
    ("host.py", "[strict(TOOL[t]) for t in s.ten_tool]", "[TOOL[t] for t in s.ten_tool]", "bỏ strict"),
    ("host.py", "for t in s.ten_tool]", "for t in TOOL]", "đưa hết tool cho mô hình"),
    ("host.py", "        if ten not in s.ten_tool: return", "        if ten not in TOOL: return", "chạy tool ngoài bộ"),
    ("host.py", "zip(lenh, kq)]", "zip(lenh[:1], kq)]", "chỉ trả một kết quả"),
    ("host.py", '"tool_use_id": k["id"]', '"tool_use_id": lenh[0]["id"]', "sai id"),
    ("host.py", "{\"role\": \"user\", \"content\": s.tra_ket_qua(lenh)}]", "*[{\"role\": \"user\", \"content\": [x]} for x in s.tra_ket_qua(lenh)]]", "tách kết quả thành nhiều tin"),
    ("host.py", "**({\"is_error\": True} if loi else {})", "**{}", "bỏ is_error"),
    ("host.py", " * (len(lenh) - len(vao))", " * 0", "lệnh quá số không có kết quả"),
    ("host.py", "if any(k[\"name\"] in GHI for k in vao): kq = [s.mot(k) for k in vao]", "if True: kq = [s.mot(k) for k in vao]", "lệnh đọc chạy lần lượt"),
    ("host.py", "            except Exception as e: s.vet", "            except ZeroDivisionError as e: s.vet", "tool ném lỗi lạ làm sập"),
    ("host.py", "        if sai := soat(TOOL[ten], vao):", "        if sai := []:", "không kiểm tham số"),
    ("host.py", "f\"{s.phien}:{k['id']}\"", "f\"{time.time_ns()}\"", "mỗi lệnh một khóa ngẫu nhiên"),
    ("host.py", "f\"{s.phien}:{k['id']}\"", "f\"{k['id']}\"", "khóa không có phiên"),
    ("host.py", "f\"{s.phien}:{k['id']}\"", "f\"{s.phien}:{ten}\"", "khóa theo tên tool"),
    ("host.py", "f\"{s.phien}:{k['id']}\"", "f\"{s.phien}:{ten}:{sorted(vao.items(), key=str)}\"", "khóa theo nội dung"),
    ("host.py", "for lan in range(s.lai + 1)", "for lan in range(1)", "không gửi lại"),
    ("host.py", "        if ten in GHI: return loi(\"khong_ro\"", "        if False: return loi(\"khong_ro\"", "không nói chưa rõ đã ghi"),
    ("host.py", "if sr == \"max_tokens\": s.ra *= 2", "if False: pass", "không tăng max_tokens"),
    ("host.py", "if sr in (\"max_tokens\", \"schema_enforcement_failed\"):", "if sr in (\"max_tokens\",):", "chạy phản hồi sai khuôn"),
    ("host.py", "if hong > 2: return ra(sr)", "if hong > 9: return ra(sr)", "gọi lại mãi khi bị cắt"),
    ("host.py", "or (sr == \"tool_use\") != bool(lenh)", "", "nhận phản hồi mâu thuẫn"),
    ("host.py", "if s.phai_goi and not da_goi and", "if False and not da_goi and", "không nhắc khi mô hình không gọi"),
    ("host.py", "and not nhac:", ":", "nhắc mãi"),
    ("host.py", "tran = max(tran + 1, luot + 2); ", "", "lượt nhắc ăn mất lượt gọi tool"),
    ("host.py", "hong += 1; tran += 1", "hong += 1", "lượt hỏng ăn mất lượt"),
    ("so_viec.py", "max(len(v[\"ghi_chu\"]) - bo, 0)", "len(v[\"ghi_chu\"]) - bo", "bỏ qua quá số thì ra ghi chú sai"),
    ("so_viec.py", "        with s.khoa_luong: return json", "        if True: return json", "đọc không khóa"),
    ("host.py", "max(tran + 1, luot + 2)", "tran + 1", "nhắc gọi tool mà lượt đó lại là none"),
    ("host.py", "\"khong_goi_tool\" if s.phai_goi and not da_goi else ", "", "không gọi tool mà báo xong"),
    ("host.py", "\"het_luot_tra_cuu\" if luot == tran else ", "", "hết lượt mà báo xong"),
    ("host.py", "**nguyen(vao)", "**vao", "400.0 làm hỏng tool"),
    ("host.py", "if ten == \"tao_viec\" else", "if False else", "chỉ nhầm tool để kiểm lại"),
    ("cong_cu.py", "[\"description\"] + gt + (", "[\"description\"] + (", "không nói giá trị được nhận"),
    ("cong_cu.py", "and not re.fullmatch(n[\"pattern\"], v)", "and False", "mã dính xuống dòng"),
    ("so_viec.py", "_KHOA.setdefault(str(s.tep.resolve()), threading.RLock())", "threading.RLock()", "mỗi đối tượng một khóa riêng"),
    ("so_viec.py", "if gon(v[\"tieu_de\"]) == gon(tieu_de)", "if bo_dau(v[\"tieu_de\"]).split() == bo_dau(tieu_de).split()", "mù và mũ bị coi là một"),
    ("so_viec.py", "if len(gc) > MOI_GHI_CHU: con", "if False: con", "giấu ghi chú cũ"),
    ("so_viec.py", "- dau - MOI_DOAN} ký tự. Phần", "} ký tự. Phần", "báo sai số ký tự còn lại"),
    ("host.py", "([{\"role\": \"assistant\", \"content\": khoi}] if khoi else [])", "[{\"role\": \"assistant\", \"content\": khoi}]", "gửi lại phản hồi rỗng"),
    ("host.py", "{\"role\": \"assistant\", \"content\": khoi}, {\"role\": \"user\", \"content\": s.tra", "{\"role\": \"assistant\", \"content\": lenh}, {\"role\": \"user\", \"content\": s.tra", "vứt khối thinking"),
    ("so_viec.py", "            if cu:\n", "            if False:\n", "khóa không có tác dụng"),
    ("so_viec.py", "if cu[\"bam\"] != bam: raise", "if False: raise", "khóa dùng lại cho lệnh khác"),
    ("so_viec.py", "if not khoa: raise", "if False: raise", "ghi không cần khóa"),
    ("so_viec.py", "        with s.khoa_luong:\n", "        if True:\n", "ghi cùng lúc không khóa"),
    ("so_viec.py", "if not sau_ma or so(v[\"ma\"]) > so(sau_ma)", "if not sau_ma or so(v[\"ma\"]) >= so(sau_ma)", "trang sau trùng một việc"),
    ("so_viec.py", "het = len(con) <= MOI_TRANG", "het = len(con) < MOI_TRANG", "lệch một ở trang cuối"),
    ("so_viec.py", "trang = con[:MOI_TRANG]", "trang = con", "không phân trang"),
    ("so_viec.py", "v[\"mo_ta\"][dau:dau + MOI_DOAN]", "v[\"mo_ta\"]", "không cắt mô tả"),
    ("so_viec.py", "\"tong_khop\": len(hop)", "\"tong_khop\": len(trang)", "tổng chỉ tính một trang"),
    ("so_viec.py", "            if cu: raise LoiTool(\"tieu_de\"", "            if False: raise LoiTool(\"tieu_de\"", "tạo trùng tiêu đề"),
    ("so_viec.py", "        if not trang_thai and not ghi_chu: raise", "        if False: raise", "lệnh ghi rỗng"),
    ("cong_cu.py", "if la := set(n) - DUOC: raise", "if la := set(): raise", "khóa lạ lọt vào strict"),
    ("cong_cu.py", "or set(n.get(\"required\", ())) != set(n[\"properties\"])", "", "required thiếu trường"),
    ("cong_cu.py", "        for c in n.get(\"anyOf\", []): loi += don(c)", "", "giới hạn trong anyOf gửi thẳng lên API"),
    ("cong_cu.py", "if them := don(c): c[", "if (them := don(c)) and False: c[", "giới hạn bị bỏ mà không nói cho mô hình"),
]


def mot(p):
    tep, cu, moi, ten = p
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        t = Path(d, "TC"); shutil.copytree(O, t, ignore=shutil.ignore_patterns("__pycache__", "nhat-ky")); shutil.copytree(O.parent / "du-lieu-viec", Path(d, "du-lieu-viec")); s = (t / tep).read_text(encoding="utf-8")
        if s.count(cu) != 1: return ten, f"chỗ gỡ khớp {s.count(cu)} lần"
        (t / tep).write_text(s.replace(cu, moi), encoding="utf-8")
        try: return ten, subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py"], cwd=t, capture_output=True, timeout=90).returncode != 0
        except subprocess.TimeoutExpired: return ten, True


if mot(("host.py", "NHIEU_NHAT = 12", "NHIEU_NHAT = 12 ", ""))[1]: sys.exit("Bản nguyên vẹn đã đỏ sẵn, kết quả gỡ chốt sẽ vô nghĩa")
with ThreadPoolExecutor(8) as ex: ra = list(ex.map(mot, PHA))
for ten, x in ra:
    if x is not True: print("LỌT:", ten, "" if x is False else x)
print(f"{sum(x is True for _, x in ra)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(x is not True for _, x in ra))

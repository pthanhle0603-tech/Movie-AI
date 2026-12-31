"""Những gì được phép ghi ra ngoài. Không che giá trị, mà không ghi giá trị: chỉ có tên trường đã khai, kiểu, độ dài, loại lỗi.
Tên tool lạ, tên trường lạ cũng là thứ người gọi tự viết, nên chỉ ghi độ dài."""
import json, logging, re, sys, traceback
TOOL = {"tim_viec", "xem_viec", "doi_trang_thai", "xoa_viec"}
TRUONG = {"ma", "tu_khoa", "trang_thai", "gioi_han"}
LOAI = {"khong_du_quyen", "host_tu_choi", "thieu", "truong_la", "sai_dang", "ngoai_khoang", "gia_tri_la", "sai_kieu", "sai_gia_tri", "khong_ton_tai", "cong_cu_la", "cong_cu_hong"}
KIEU = {str: "chuỗi", bool: "đúng sai", int: "số", float: "số", list: "danh sách", dict: "nhóm", type(None): "trống"}
# chỉ ghi giá trị của lệnh ĐÃ CHẠY, và chỉ khi nó thuộc một tập đóng, không chứa nổi một đoạn token
DONG = {"ma": lambda v: isinstance(v, str) and re.fullmatch(r"XP-[0-9]{2}", v), "trang_thai": lambda v: v in ("mo", "dang-lam", "cho-duyet", "xong"), "gioi_han": lambda v: type(v) is int and 1 <= v <= 10}


def dai(v): return len(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
def ten_tool(x): return x if x in TOOL else f"(tool lạ, dài {dai(x)})"


def tham_so(vao, da_chay=False):
    ra = []
    for k, v in (vao or {}).items():
        d = {"truong": k} if k in TRUONG else {"truong": "(trường lạ)", "dai_ten": dai(k)}
        d |= {"gia_tri": v} if da_chay and k in DONG and DONG[k](v) else {"kieu": KIEU.get(type(v), "khác"), "dai": dai(v)}; ra.append(d)
    return ra


def loi(nd):
    """Lấy từ câu báo lỗi đúng hai thứ: trường đã khai và loại lỗi đã biết."""
    try: ds = json.loads(nd)["loi"]; return [{"truong": x.get("truong") if x.get("truong") in TRUONG else None, "loai": x["loai"] if x.get("loai") in LOAI else "khac"} for x in ds]
    except (ValueError, KeyError, TypeError, AttributeError): return [{"truong": None, "loai": "khac"}]


def _vet_loi(e):
    """Kiểu lỗi và dòng mã, theo cả chuỗi nguyên nhân. Bỏ lời của lỗi, vì lời thường chép lại giá trị."""
    ra = []
    while e: ra.append(type(e).__name__ + "".join(f"\n    {f.filename.replace(chr(92), '/').rsplit('/', 1)[-1]}:{f.lineno} {f.name}" for f in traceback.extract_tb(e.__traceback__)[-6:])); e = e.__cause__ or e.__context__
    return "\n  do ".join(ra[:5])


def don_log():
    """Thư viện MCP tự ghi tên tool và lời của lỗi ra stderr. Bỏ hẳn lời, giữ mức, nơi ghi, kiểu lỗi và dòng mã."""
    tao = logging.getLogRecordFactory()
    def moi(*a, **k):
        r = tao(*a, **k); loi_ = r.exc_info[1] if r.exc_info else None
        r.msg, r.args, r.exc_info, r.stack_info = f"[{r.name}:{r.lineno}] đã bỏ nội dung" + (f"\n  {_vet_loi(loi_)}" if loi_ else ""), None, None, None; return r
    logging.setLogRecordFactory(moi); sys.excepthook = lambda k, e, tb: print(_vet_loi(e), file=sys.stderr)

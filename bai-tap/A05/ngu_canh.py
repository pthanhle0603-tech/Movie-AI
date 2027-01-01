"""Chọn phần thông tin ít nhất mà đủ cho mỗi lượt. Lắp thêm vào vòng lặp của A01, không sửa vòng lặp đó.

  NẠP KHI CẦN     sáu bản quy ước chỉ có mục lục trong lời hệ thống; mô hình gọi doc_quy_uoc mới nạp cả bản
  BỎ KẾT QUẢ CŨ   tệp đã sửa sau khi đọc, log CI đã có bản mới hơn, tệp đọc lại lần nữa: nội dung cũ thay bằng một dòng nói vì sao bỏ và cách lấy lại
  BÀN LÀM VIỆC    mỗi tệp và quy ước đang mở có đúng một bản, đọc mới từ đĩa ở mỗi lượt, kèm log CI gần nhất. Quá mức cho phép thì cất bản lâu không dùng nhất
  CẮT PHẦN XA     hội thoại vẫn dài thì bỏ hẳn các lượt xa, chỉ giữ đề bài và vài lượt gần nhất
  SỔ TAY          lời người dùng, từng quyết định sửa và lý do nằm trong tệp so-tay.json. Lượt nào cũng đọc lại TỪ TỆP rồi mới gửi

Vòng lặp vẫn giữ đủ hội thoại gốc để ghi nhật ký; chỉ bản gửi cho mô hình là bản đã dọn."""
import copy, hashlib, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "A01"))
from xuong_ci import XuongCI, _k
def uoc(*x): return len(json.dumps(x, ensure_ascii=False).encode()) // 2      # cùng cách ước lượng với A01


class SoTay:
    """Nằm ngoài dự án, agent không sửa trực tiếp được. Host ghi, không phải chờ mô hình nhớ ra mà ghi."""
    def __init__(s, tep, yeu_cau=None):
        s.tep = Path(tep); s.co_san = s.tep.exists()      # sổ có từ trước phiên này
        if not s.tep.exists(): s._ghi({"yeu_cau": yeu_cau, "quyet_dinh": [], "ghi_nho": [], "ci": "chưa chạy", "ci_bam": ""})
        elif yeu_cau is not None and s.doc()["yeu_cau"] != yeu_cau: raise ValueError(f"{s.tep.name} là sổ của một việc khác, không ghi đè")
    def doc(s): return json.loads(s.tep.read_text(encoding="utf-8"))
    def _ghi(s, d): tam = s.tep.with_suffix(".tam"); tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); os.replace(tam, s.tep)
    def them(s, muc, dieu): d = s.doc(); d[muc] = dieu if isinstance(d.get(muc, ""), str) else [*(x for x in d[muc] if x != dieu), dieu]; s._ghi(d)      # trùng thì dời xuống cuối: sửa qua, sửa lại rồi sửa qua lần nữa thì mục cuối vẫn là quyết định đang có hiệu lực
    def chu(s, bam=""):
        d = s.doc(); g = lambda ds, f: "".join(f"\n- {f(x)}" for x in ds) or " chưa có"
        return f"SỔ TAY, đọc từ {s.tep.name}. Lượt cũ có thể đã bị bỏ khỏi hội thoại, sổ này thì đủ.\nYêu cầu: {d['yeu_cau']}\nĐã quyết định và đã sửa:" + g(d["quyet_dinh"], lambda x: f"{x['tep']}: {x['vi_sao']}") + "\nGhi nhớ:" + g(d["ghi_nho"], str) + f"\nCI gần nhất: {d['ci']}" + (", nhưng từ đó có tệp đã đổi, phải chạy lại" if bam and d.get("ci_bam") and d["ci_bam"] != bam else "")


class XuongNho(XuongCI):
    """Xưởng của A01, thêm: sửa tệp phải nói vì sao, và host ghi lý do đó vào sổ ngay khi sửa được. Có quy_uoc thì thêm tool đọc quy ước."""
    def __init__(s, goc, so, quy_uoc=None):
        super().__init__(goc); s.so, s.quy_uoc, s.dang_mo, s.log, s.sua_sau, s.bam_luc_ci = so, quy_uoc or {}, [], "", 0, None; sua = next(k for k in s.khai if k["name"] == "sua_tep"); sua["input_schema"] = copy.deepcopy(sua["input_schema"])
        sua["input_schema"]["properties"]["vi_sao"] = {"type": "string", "minLength": 5, "maxLength": 300, "pattern": r"\S", "description": "một câu: sai gì, sửa theo quy tắc nào. Được ghi vào sổ"}; sua["input_schema"]["required"].append("vi_sao")
        if s.quy_uoc: s.khai.append({"name": "doc_quy_uoc", "description": "Đọc cả một bản quy ước trong mục lục.", "input_schema": {**_k(ten=""), "properties": {"ten": {"enum": sorted(s.quy_uoc)}}}})
        s.khai.append({"name": "ghi_nho", "description": "Ghi vào sổ một quy tắc hay con số sẽ cần lại, trước khi nó trôi khỏi hội thoại.", "input_schema": _k(dieu="một câu, đủ để dùng mà không cần đọc lại nguồn")})
    def bam_ma(s): return hashlib.sha256(repr([(t, (s.goc / t).read_bytes() if (s.goc / t).is_file() else None) for t in sorted(s.ma | s.bai)]).encode()).hexdigest()[:16]
    def ghi_ci(s, chu, tom): s.log, s.sua_sau, s.bam_luc_ci = chu, 0, s.bam_ma(); s.so.them("ci", tom); s.so.them("ci_bam", s.bam_luc_ci)
    def danh_gia(s, giay): dat, chu = super().danh_gia(giay); s.ghi_ci(chu, tom_ci(chu)); return dat, chu      # host tự chạy CI thì đó cũng là log mới nhất
    def mo(s, ten): s.dang_mo = [x for x in s.dang_mo if x != ten] + [ten]
    def ban(s, muc):
        """Nội dung đang mở, bản mới nhất trên đĩa, trong mức token cho phép. Vượt mức thì cất bản lâu không dùng nhất, nhưng luôn chừa bản vừa mở."""
        doc = lambda x: s.quy_uoc[x] if x in s.quy_uoc else (s.goc / x).read_text(encoding="utf-8")
        s.dang_mo = [x for x in s.dang_mo if x in s.quy_uoc or (s.goc / x).is_file()]
        while len(s.dang_mo) > 1 and sum(uoc(doc(x)) for x in s.dang_mo) > muc: s.dang_mo.pop(0)
        return "\n\n".join(x for x in ("ĐANG MỞ, nội dung hiện tại, không cần đọc lại:" + "".join(f"\n=== {x}\n{doc(x)}" for x in s.dang_mo) if s.dang_mo else "", (f"LOG CI GẦN NHẤT, đã cũ, sau log này đã sửa {s.sua_sau} chỗ:\n" if s.sua_sau else "LOG CI GẦN NHẤT, đã cũ, sau log này có người khác đổi tệp:\n" if s.log and s.bam_ma() != s.bam_luc_ci else "LOG CI GẦN NHẤT, chạy SAU lần sửa cuối, còn đúng với mã hiện tại:\n") + ("CI XANH, mọi bài thử đạt." if s.log.startswith("CI XANH") and not s.sua_sau else s.log) if s.log else "") if x)
    def goi(s, ten, ts, giay):
        if ten == "ghi_nho" and isinstance(ts.get("dieu"), str) and set(ts) == {"dieu"}: 
            if not 5 <= len(ts["dieu"].strip()) <= 400: return json.dumps({"loi": [{"truong": "dieu", "loai": "do_dai", "can": f"từ 5 đến 400 ký tự, đang {len(ts['dieu'].strip())}"}], "goi_lai": True, "lam_tiep": "Chưa ghi gì. Viết lại cho vừa rồi gọi lại."}, ensure_ascii=False), True
            s.so.them("ghi_nho", ts["dieu"].strip()); return "Đã ghi.", False
        if ten == "doc_quy_uoc" and ts.get("ten") in s.quy_uoc and set(ts) == {"ten"}: s.mo(ts["ten"]); return s.quy_uoc[ts["ten"]], False
        chu, loi = super().goi(ten, ts, giay)
        if ten in ("doc_tep", "sua_tep") and not loi: s.mo(ts["duong_dan"])
        if ten == "chay_ci" and not loi: s.ghi_ci(chu, tom_ci(chu))
        if ten == "sua_tep" and not loi: s.sua_sau += 1
        if ten == "sua_tep" and not loi: s.so.them("quyet_dinh", {"tep": ts["duong_dan"], "vi_sao": ts["vi_sao"]}); s.so.them("ci", "chưa chạy lại từ lần sửa cuối")
        return chu, loi


def tom_ci(log):
    hong = [d.split("(")[0].split(": ", 1)[1].strip() for d in log.splitlines() if d.startswith(("FAIL: ", "ERROR: "))]; return log.splitlines()[0] + (": " + ", ".join(dict.fromkeys(hong)) if hong else "")


def don(tin, dang_mo=(), giu=1, giu_luot=3, tran=2_500, cat=True):
    """Trả bản đã dọn, không đụng vào tin. dang_mo: những gì đã có trên bàn làm việc. giu: số kết quả tool gần nhất để nguyên. Quá tran token (ước lượng) thì cắt, chừa giu_luot lượt."""
    tin = copy.deepcopy(tin); goi = {}; ds = []
    for i, t in enumerate(tin):
        for k in t["content"] if isinstance(t["content"], list) else []:
            if k["type"] == "tool_use": goi[k["id"]] = (k["name"], k["input"])
            if k["type"] == "tool_result": ds.append((k, *goi[k["tool_use_id"]]))
            if k["type"] == "text" and t["role"] == "user" and "\nCI " in k["text"]: ds.append((k, "host_ci", {}))      # log do host chạy khi bác lời báo xong
    for vt, (k, ten, ts) in enumerate(ds):
        if k.get("is_error"): continue
        ch = "text" if ten == "host_ci" else "content"; dau, o = k[ch].split("\n", 1) if ten == "host_ci" else ("", k[ch])
        sau = [t for r, t, _ in ds[vt + 1:] if not r.get("is_error")]; noi = ts.get("duong_dan") or ts.get("ten")
        vi = "xem phần ĐANG MỞ" if ten in ("doc_tep", "doc_quy_uoc") and noi in dang_mo else None if vt >= len(ds) - giu else \
             f"đã cất cho gọn, cần thì gọi {ten} lại" if ten in ("doc_tep", "doc_quy_uoc") else None
        if ten in ("chay_ci", "host_ci"): vi = "đã có log mới hơn" if {"chay_ci", "host_ci"} & set(sau) else None if o.startswith("CI XANH") and "sua_tep" not in sau else "log vẫn đủ, nằm ở phần LOG CI GẦN NHẤT"      # log xanh mới nhất để nguyên: rút đi thì mô hình tưởng log bị cắt, chạy lại CI mãi
        moi = (dau + "\n" if dau else "") + (o.split("\n")[0][:60] + "\n" if ten in ("chay_ci", "host_ci") else "") + f"[đã bỏ {len(o)} ký tự: {vi}]"      # log CI giữ dòng kết luận XANH hay ĐỎ
        if vi and uoc(moi) < uoc(k[ch]): k[ch] = moi
    hong = {k["tool_use_id"] for k, _, _ in ds if k.get("is_error")}
    for t in tin[1:-2 * giu]:                                        # đoạn cũ và mới trong lệnh sửa đã xong: nội dung thật nằm trong tệp
        for k in t["content"] if isinstance(t["content"], list) else []:
            if k["type"] == "tool_use" and k["name"] == "sua_tep" and k["id"] not in hong: k["input"] = {a: b if a not in ("cu", "moi") or len(b) < 60 else f"[{len(b)} ký tự, đã áp dụng]" for a, b in k["input"].items()}
    if cat and uoc(tin) > tran and len(tin) > 1 + 2 * giu_luot:
        tu = len(tin) - 2 * giu_luot
        while tu > 1 and tin[tu]["role"] != "assistant": tu -= 1      # phần giữ lại phải bắt đầu bằng lời mô hình, nếu không thì kết quả tool đứng đầu bị mồ côi (tin của host có thể xen vào làm lệch cặp)
        tin[1:tu] = []
    return tin


class GonGang:
    """Bọc một mô hình: dọn hội thoại, chèn bàn làm việc và sổ tay trước mỗi lần gọi. xuong=None thì để nguyên, chỉ đo. co_so=False thì không chèn sổ."""
    def __init__(s, mo_hinh, xuong=None, co_so=True, muc_ban=5_000, **kw): s.mh, s.xuong, s.co_so, s.muc_ban, s.kw, s.nk = mo_hinh, xuong, co_so, muc_ban, kw, []; s.nen = getattr(mo_hinh, "nen", 0); s.ten = mo_hinh.ten
    def soan(s, tin):
        if not s.xuong or len(tin) == 1 and not s.xuong.so.co_san: return tin      # lượt đầu của việc mới thì đề bài đã đủ; phiên mở lại thì phải có sổ
        ban = s.xuong.ban(s.muc_ban); them = [x for x in (ban, s.co_so and s.xuong.so.chu(s.xuong.bam_ma())) if x]
        return [*don(tin, s.xuong.dang_mo, **s.kw), {"role": "user", "content": "\n\n".join(them)}] if them else don(tin, **s.kw)
    def goi(s, he, tin, khai, ra, giay):
        s.tin = tin; gui = s.soan(tin); p = s.mh.goi(he, gui, khai, ra, giay); s.nk.append({"luot": len(s.nk) + 1, "truoc": uoc(tin), "sau": uoc(gui), "vao_that": p.get("vao_mot", p.get("vao")), "goi_ngam": round((p.get("vao") or 0) / p["vao_mot"]) if p.get("vao_mot") else 1}); return p

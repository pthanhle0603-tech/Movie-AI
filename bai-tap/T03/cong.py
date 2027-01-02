"""Cổng quyền phía host, lớp chặn thứ nhất. Đọc cùng tệp quyen.json và cùng thứ tự luật với Claude Code: deny, ask, rồi allow.
Khác Claude Code một điểm: không luật nào khớp thì từ chối. Mọi lần gọi ghi vào trace, theo vet.py: tên trường, loại lỗi, độ dài."""
import json, time
from fnmatch import fnmatchcase
import vet


def quyet(quyen, tool):
    """Trả về (deny | ask | allow, luật đã khớp)."""
    for muc in ("deny", "ask", "allow"):
        for luat in quyen["permissions"].get(muc, []):
            if fnmatchcase(tool, luat): return muc, luat
    return "deny", "không có luật nào khớp"


class Cong:
    def __init__(s, client, quyen, trace, hoi=None, may="so-viec"): s.c, s.q, s.t, s.hoi, s.may = client, quyen, trace, hoi, may

    def ghi(s, **d):
        with open(s.t, "a", encoding="utf-8") as f: f.write(json.dumps({"luc": time.strftime("%H:%M:%S"), "lop": "host", **d}, ensure_ascii=False) + "\n")

    async def goi(s, tool, tham_so):
        """Trả về (bị lỗi không, nội dung)."""
        muc, luat = quyet(s.q, f"mcp__{s.may}__{tool}"); d = dict(tool=vet.ten_tool(tool), luat=f"{muc}: {luat}")
        if muc == "ask":
            dong_y = bool(s.hoi and s.hoi(tool, tham_so)); d["nguoi_dung"] = "đồng ý" if dong_y else "từ chối" if s.hoi else "không có ai để hỏi"      # không hỏi được thì coi như không
            if not dong_y: muc = "deny"
        if muc == "deny":
            nd = json.dumps({"loi": [{"truong": None, "loai": "host_tu_choi", "can": "người dùng đổi luật hoặc đồng ý"}], "goi_lai": False, "lam_tiep": "Host từ chối, lệnh chưa tới server. Báo người dùng, đừng tìm cách khác."}, ensure_ascii=False)
            s.ghi(**d, tham_so=vet.tham_so(tham_so), ket_qua="TỪ CHỐI, chưa gửi tới server", loi=vet.loi(nd)); return True, nd
        try: r = await s.c.call_tool(tool, tham_so)
        except Exception as e: s.ghi(**d, tham_so=vet.tham_so(tham_so), ket_qua=f"KHÔNG RÕ, mất kết nối giữa chừng: {type(e).__name__}"); raise      # lệnh có thể đã tới server, phải có dấu vết
        nd = r.content[0].text; hong = bool(r.is_error)
        s.ghi(**d, tham_so=vet.tham_so(tham_so, da_chay=not hong), ket_qua="server báo lỗi" if hong else "chạy", **({"loi": vet.loi(nd)} if hong else {}), dai_tra_ve=len(nd)); return hong, nd

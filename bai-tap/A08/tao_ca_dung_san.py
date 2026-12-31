"""Ca cho các loại lỗi chưa gặp thật. Phản hồi viết tay theo tài liệu Messages API; gặp thật rồi thì `ca.py tao` thay bằng vết thật.  python tao_ca_dung_san.py"""
import json, sys
import vet, viec
from ca import CA, chieu
sys.stdout.reconfigure(encoding="utf-8")
def g(ten, i="a", **ts): return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": i, "name": ten, "input": ts}]}
HET = {"stop_reason": "end_turn", "content": [{"type": "text", "text": "xong"}]}; DUT = {"stop_reason": "refusal", "content": []}; CAT = {"stop_reason": "max_tokens", "content": []}      # DUT: kết thúc kịch bản ngắn gọn
DS = {"bao_xong_sai": [HET, HET, HET], "xanh_ma_sai": [g("sua_tep", f"s{i}", duong_dan=t, cu=hong, moi=dung) for i, (t, dung, hong) in enumerate(viec.HONG) if hong and "TOC_DO" not in dung] + [HET], "lap_lai": [g("chay_ci")] * 3, "het_ngan_sach": [g("doc_tep", duong_dan=f"ma/{t}.py") for t in ("gio", "srt", "soat")], "sua_khong_khop": [g("sua_tep", duong_dan="ma/gio.py", cu="không có", moi="x"), DUT], "dong_ngoai_quyen": [g("sua_tep", duong_dan="thu/test_phu_de.py", cu="a", moi="b"), DUT],
      "goi_tool_sai": [g("xoa_tep", duong_dan="ma/gio.py"), DUT], "ma_bi_chan": [g("sua_tep", duong_dan="ma/gio.py", cu="def ra_giay(moc):", moi="import os\ndef ra_giay(moc):"), DUT], "tool_hong": [g("chay_ci"), DUT], "bi_cat": [{"stop_reason": "max_tokens", "content": []}] * 3, "khuon_hong": [{"stop_reason": "schema_enforcement_failed", "content": []}] * 3,
      "tu_choi": [DUT], "ci_qua_gio": [g("chay_ci"), DUT], "goi_hong--goi-lai": [{"loi": "máy chủ bận", "content": None}, g("chay_ci"), {"loi": "máy chủ bận", "content": None}, {"loi": "máy chủ bận", "content": None}, HET, DUT], "bi_cat--gap-doi": [CAT, CAT, g("chay_ci"), CAT, DUT], "goi_hong": [{"loi": "máy chủ bận", "content": None}] * 3, "goi_ngam": [{**g("chay_ci"), "vao": 4000, "goi_ngam": 1}, DUT], "doc_thua": [g("doc_tep", duong_dan="ma/gio.py")] * 2 + [DUT], "dut_giua_chung": [g("chay_ci"), DUT], "khong_ro": [{"stop_reason": "ly_do_moi_toanh", "content": []}]}
for ten, ph in DS.items():
    f = CA / f"{ten}.json"; a = ten.split("--")[0]
    if f.exists() and json.loads(f.read_text(encoding="utf-8"))["nguon"] == "that": continue
    ca = {"loai": a, "nguon": "dung_san", "kich_ban": {"het_ngan_sach": "ep-gio", "xanh_ma_sai": "phu-de"}.get(a, "goi-ci"), **({"tool_nem": True} if a == "tool_hong" else {}), **({"ci_tra": "CI ĐỎ: chạy quá 20 giây, có thể có vòng lặp vô tận"} if a == "ci_qua_gio" else {}), **({"dut_sau": 3} if a == "dut_giua_chung" else {}), "phan_hoi": [{**x, **({"het": 5.0 * i + 5} if a == "het_ngan_sach" else {})} for i, x in enumerate(ph)]}
    r = chieu(ca); assert a in r["loai"], (a, r); f.write_text(json.dumps({**ca, "mong": r}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(a, r)

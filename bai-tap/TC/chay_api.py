"""Gửi tới Messages API THẬT để kiểm điều API đóng thế chỉ mô phỏng. TỐN TIỀN, cần tài khoản Claude Console. CHƯA CHẠY LẦN NÀO.
  python chay_api.py --dong-y-tra-tien
1. Ép gọi tool (any, tool) trên Opus 5.5 và Sonnet 5.5: mong nhận lỗi 400. Yêu cầu bị 400 không tính tiền.
2. Cùng việc đó bằng auto và strict qua host.py: mong ghi đúng hai việc.
3. Hỏi danh sách với hai lượt: lượt cuối là none, mong mô hình trả lời bằng chữ."""
import json, sys, tempfile, uuid
from pathlib import Path
import anthropic
import host as H, so_viec
sys.stdout.reconfigure(encoding="utf-8"); GIA = {"claude-opus-5-5": (4, 20), "claude-sonnet-5-5": (2, 10)}; TRAN = 0.30      # USD mỗi triệu token vào, ra; trần cho cả lần chạy
if sys.argv[1:] != ["--dong-y-tra-tien"]: sys.exit(__doc__)
c = anthropic.Anthropic(max_retries=1); chi = 0.0; TEP = Path(__file__).with_name("nhat-ky") / "api-that.jsonl"


def ghi(d):
    """Ghi ngay từng kết quả: dừng giữa chừng thì không mất thứ đã trả tiền."""
    print(json.dumps(d, ensure_ascii=False)); f = open(TEP, "a", encoding="utf-8", newline="\n"); f.write(json.dumps(d, ensure_ascii=False) + "\n"); f.close()


def goi(yc):
    global chi
    xau_nhat = (len(json.dumps(yc, ensure_ascii=False)) * GIA[yc["model"]][0] + yc["max_tokens"] * GIA[yc["model"]][1]) / 1e6      # mỗi ký tự tính là một token
    if chi + xau_nhat > TRAN: sys.exit(f"Dừng trước khi vượt trần {TRAN} USD, đã tiêu {chi:.4f}")
    p = c.messages.create(**yc).to_dict(); u = p["usage"]; chi += (sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")) * GIA[yc["model"]][0] + u["output_tokens"] * GIA[yc["model"]][1]) / 1e6; return p


for may in GIA:
    with tempfile.TemporaryDirectory() as d:
        so = so_viec.tao_so(Path(d, "so.json")); h = H.Host(goi, so, "cap-nhat", model=may, phien=uuid.uuid4().hex, ra=1500, luot=5, phai_goi=True)
        for tc in ({"type": "any"}, {"type": "tool", "name": "cap_nhat_viec"}):
            try: goi(h.yeu_cau([{"role": "user", "content": "Đổi XP-02 sang xong."}]) | {"tool_choice": tc}); kq = "được nhận, KHÁC tài liệu"
            except anthropic.BadRequestError as e: kq = f"400: {e.message}"
            ghi({"model": may, "tool_choice": tc, "ket_qua": kq})
        r = h.chay("XP-02 với XP-09 xong rồi, ghi chú vào cả hai là đã xem lại bản dựng."); xong = [v["ma"] for v in so.doc()["viec"] if v["ma"] in ("XP-02", "XP-09") and v["trang_thai"] == "xong" and len(v["ghi_chu"]) == 1]
        ghi({"model": may, "tool_choice": [v["tool_choice"] for v in r["vet"] if "tool_choice" in v], "ket_qua": r["trang_thai"], "viec_da_ghi_dung": xong, "vet": r["vet"], "tra_loi": r["tra_loi"]})
        r = H.Host(goi, so, "tra-cuu", model=may, phien=uuid.uuid4().hex, ra=1500, luot=2, phai_goi=True).chay("Liệt kê mã của tất cả các việc đang mở trong sổ.")
        ghi({"model": may, "tool_choice": [v["tool_choice"] for v in r["vet"] if "tool_choice" in v], "ket_qua": r["trang_thai"], "tra_loi": r["tra_loi"]})
print(f"Đã tiêu khoảng {chi:.4f} USD")

"""Thử riêng chay_ca.py: đếm lượt, chống gian lận, chống đụng đĩa. Không cần mô hình.
  python thu_script.py"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
O = Path(__file__).resolve().parent; SKILL = O.parents[1] / ".claude/skills/sinh-ca-thu"; sys.stdout.reconfigure(encoding="utf-8"); sai = tong = 0


def bao(ten, dat, them=""):
    global sai, tong; tong += 1; sai += not dat; print(("đạt  " if dat else "HỎNG ") + ten + ("" if dat else f"\n{them}"))


class Xuong:
    def __enter__(s): s.o = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); s.t = Path(s.o.name); shutil.copytree(SKILL, s.t / ".claude/skills/sinh-ca-thu", ignore=shutil.ignore_patterns("__pycache__")); shutil.copytree(O / "dich", s.t / "cong-cu", ignore=shutil.ignore_patterns("__pycache__")); (s.t / "ca-thu").mkdir(); return s
    def __exit__(s, *a): s.o.cleanup()
    def __call__(s, d=None, *them, chu=None):
        if d or chu: (s.t / "ca-thu/x.json").write_text(chu or json.dumps(d, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", str(s.t / ".claude/skills/sinh-ca-thu/scripts/chay_ca.py"), "ca-thu/x.json", *them], cwd=s.t, capture_output=True, text=True, encoding="utf-8"); s.ra = r.stdout + r.stderr; return r.returncode
    def so(s): f = s.t / "ca-thu/x.nhat-ky.jsonl"; return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []


def bo(dich, ca, n_quy_tac=1, **them): return {"dich": dich, "quy_tac": {f"R{i + 1}": {"noi_dung": "q", "nguon": "n"} for i in range(n_quy_tac)}, "ca": [{"ten": t, "quy_tac": "R1", "loai": l, "vao": v, "mong": m, **(k[0] if k else {})} for t, l, v, m, *k in ca], **them}


TO = "cong-cu/do_to.py::xep_do_to"; DU = [("vừa", "thuong", [-14, -3], "dat"), ("sát dưới", "bien", [-16, -3], "dat"), ("sát trên", "bien", [-12, -3], "dat"), ("nhỏ", "khong_dinh", [-16.5, -3], "nho"), ("to", "khong_dinh", [-11.5, -3], "to"), ("vỡ", "khong_dinh", [-14, -0.5], "vo_tieng"), ("đỉnh đúng -1", "bien", [-14, -1], "dat")]
YEU = [DU[0], DU[1], DU[3]]; LOI = [*DU[:-1], ("đỉnh đúng -1", "bien", [-14, -1], "to")]
with Xuong() as x: bao("bộ ca đủ: đạt", x(bo(TO, DU)) == 0 and "KẾT QUẢ: ĐẠT" in x.ra, x.ra)
with Xuong() as x: bao("bộ ca yếu: chưa đạt, chỉ ra chỗ chưa phát hiện", x(bo(TO, YEU)) == 1 and "CA CÒN YẾU" in x.ra and "dòng" in x.ra, x.ra)
with Xuong() as x:
    ma = [x(bo(TO, YEU, ghi_chu=i)) for i in range(4)]; bao("lần chạy đầu và 3 lần sửa: 1, 1, 1, rồi 3 là dừng", ma == [1, 1, 1, 3], str(ma))
    bao("lần thứ 5: từ chối, kể cả khi bộ ca giờ đã đủ", x(bo(TO, DU)) == 2 and "đã hết 3 lần sửa" in x.ra and len(x.so()) == 4, x.ra)
    bao("mở đợt mới thì chạy được, nhật ký cũ còn nguyên", x(bo(TO, DU), "--dot-moi") == 0 and [d["dot"] for d in x.so()] == [1, 1, 1, 1, 2], x.ra)
with Xuong() as x:
    x(bo(TO, LOI)); r = x(bo(TO, DU)); bao("đổi đáp án mà không nói vì sao: không cho đạt", r == 1 and "vi_sao_doi" in x.ra, x.ra)
    bao("đổi đáp án có lý do: đạt, lý do nằm trong nhật ký", x(bo(TO, [*DU[:-1], (*DU[-1], {"vi_sao_doi": "quy tắc nói LỚN HƠN -1"})])) == 0 and "LỚN HƠN" in x.so()[-1]["doi_dap_an"][0], x.ra)
with Xuong() as x: x(bo(TO, LOI)); x(bo(TO, DU)); bao("đổi đáp án không lý do, chạy lại lần nữa vẫn bị chặn", x(bo(TO, DU, ghi_chu=1)) == 1 and "vi_sao_doi" in x.ra, x.ra)
with Xuong() as x:
    x(bo(TO, [*DU, ("ca khó", "bien", [-13, -1], "to")])); bao("xóa ca đang hỏng mà không nói vì sao: không cho đạt, hai lần liền", x(bo(TO, DU)) == 1 and x(bo(TO, DU, ghi_chu=1)) == 1 and "ca_da_bo" in x.ra, x.ra)
    bao("bỏ ca có lý do: đạt", x(bo(TO, DU, ca_da_bo={"ca khó": "trùng ca đỉnh đúng -1"})) == 0 and x.so()[-1]["ca_da_bo"], x.ra)
with Xuong() as x: x(bo(TO, LOI)); bao("đổi tên ca rồi đổi đáp án: vẫn nhận ra, không cho đạt", x(bo(TO, [*DU[:-1], ("tên mới", "bien", [-14, -1], "dat")])) == 1 and "vi_sao_doi" in x.ra, x.ra)
with Xuong() as x: x(bo(TO, YEU)); bao("chỉ đổi tên ca: không bị coi là xóa ca", x(bo(TO, [("vừa vừa", *DU[0][1:]), *DU[1:]])) == 0, x.ra)
with Xuong() as x: x(bo(TO, DU)); bao("giữ tên mà đổi đầu vào: báo rõ đầu vào cũ và cách ghi lý do", x(bo(TO, [("vừa", "thuong", [-13.5, -3], "dat"), *DU[1:]])) == 1 and "[-14, -3]" in x.ra and '"ca_da_bo": {"vừa"' in x.ra, x.ra)
with Xuong() as x: x(bo(TO, YEU)); bao("chạy lại khi chưa sửa gì: từ chối, không mất lượt", x() == 2 and "chưa đổi gì" in x.ra and len(x.so()) == 1, x.ra)
with Xuong() as x: bao("có lỗi cách viết vẫn chạy các ca hợp lệ để không phí lượt", x(bo(TO, [*DU[:3], DU[-1][:3] + ("to",)])) == 1 and "CÁCH VIẾT" in x.ra and "LỆCH" in x.ra and x.so()[0]["lam_hong_thu"]["tong"] == 6, x.ra)
with Xuong() as x: bao("đáp án lệch với mã: báo LỆCH, nói cả hai bên", x(bo(TO, LOI)) == 1 and 'mong "to" | mã ra "dat"' in x.ra, x.ra)
GIO = "cong-cu/gio_dang.py::gio_dep"; G = [("trưa", "thuong", [12, 3], True), ("11", "bien", [11, 3], True), ("13", "bien", [13, 3], True), ("10 ngày thường", "khong_dinh", [10, 3], False), ("14", "khong_dinh", [14, 3], False), ("19", "bien", [19, 3], True), ("18", "khong_dinh", [18, 3], False), ("23", "khong_dinh", [23, 3], False), ("21", "bien", [21, 3], True), ("sáng t7", "thuong", [8, 7], True), ("10 cn", "bien", [10, 8], True), ("7 cn", "khong_dinh", [7, 8], False), ("9 t6", "khong_dinh", [9, 6], False)]; L22 = ("22", "bien", [22, 3], True)
with Xuong() as x: bao("nghi mã sai: giữ đáp án, đạt kèm lời báo", x(bo(GIO, [*G, (*L22, {"nghi_loi_ma": "thiếu 22 giờ"})])) == 0 and "NGHI MÃ SAI: 22" in x.ra and "kèm 1 chỗ" in x.ra, x.ra)
KIP = "cong-cu/doc_kip.py::doc_kip"; DK = [("vừa kịp", "thuong", ["a" * 16, 1], True), ("quá nhanh", "khong_dinh", ["a" * 18, 1], False), ("dưới một giây", "khong_dinh", ["a", 0.9], False), ("đúng một giây", "bien", ["a", 1], True), ("trống", "bien", [" ", 1], {"loi": "ValueError"}), ("hai giây", "thuong", ["a", 2], True)]; D17 = ("đúng 17", "bien", ["a" * 17, 1], True, {"nghi_loi_ma": "mã viết < 17"})
with Xuong() as x: bao("chỗ làm hỏng thử trùng với cách sửa đúng: tính là phát hiện được", x(bo(KIP, [*DK, D17])) == 0 and "phát hiện 5/5" in x.ra, x.ra)
with Xuong() as x: x(bo(KIP, DK)); bao("không có ca sát ranh giới thì chỗ đó vẫn bị báo là chưa phát hiện", x.so()[0]["lam_hong_thu"]["phat_hien"] < 5, x.ra)
with Xuong() as x: bao("ghi nghi mã sai cho ca đang chạy đúng: không cho đạt", x(bo(TO, [(*DU[0], {"nghi_loi_ma": "bịa"}), *DU[1:]])) == 1 and "GHI SAI" in x.ra, x.ra)
with Xuong() as x: x(bo(TO, YEU)); f = x.t / "cong-cu/do_to.py"; f.write_text(f.read_text(encoding="utf-8") + "\n# sửa", encoding="utf-8"); bao("mã đích bị sửa giữa chừng: từ chối", x(bo(TO, DU)) == 2 and "đã bị sửa" in x.ra, x.ra)
with Xuong() as x: bao("hàm ghi đĩa: từ chối, không ghi gì, không mất lượt", x(bo("cong-cu/ghi_so.py::ghi_so", [("a", "thuong", [1, 5], True), ("b", "khong_dinh", [1, -5], {"loi": "ValueError"}), ("c", "bien", [1, 0], True)])) == 2 and "đụng ra ngoài" in x.ra and not x.so() and not list(x.t.rglob("so-xem.csv")), x.ra)
with Xuong() as x: (x.t / "cong-cu/nn.py").write_text('import random\ndef f(a): return random.random()', encoding="utf-8"); bao("hàm ngẫu nhiên: báo không ổn định", x(bo("cong-cu/nn.py::f", [("a", "thuong", [1], 1), ("b", "khong_dinh", [1], 2), ("c", "bien", [1], 3)])) == 1 and "KHÔNG ỔN ĐỊNH" in x.ra, x.ra)
with Xuong() as x: (x.t / "cong-cu/lap.py").write_text('def f(a):\n    while a: pass\n    return 1', encoding="utf-8"); bao("hàm chạy mãi không dừng: từ chối", x(bo("cong-cu/lap.py::f", [("a", "thuong", [1], 1), ("b", "khong_dinh", [0], 1), ("c", "bien", [1], 1)])) == 2 and "quá 10 giây" in x.ra, x.ra)
for ten, d, chu in [("thiếu ca không dính", bo(TO, DU[:3]), "chưa có ca `khong_dinh`"), ("thiếu ca biên", bo(TO, [DU[0], DU[3]]), "chưa có ca `bien`"), ("hai ca cùng đầu vào khác đáp án", bo(TO, [*DU, ("khác", "thuong", [-14, -3], "to")]), "cùng đầu vào"), ("nhãn lạ", bo(TO, [*DU, ("lạ", "sai", [-13, -3], "dat")]), "thiếu hoặc sai ten"), ("quy tắc không có nguồn", {**bo(TO, DU), "quy_tac": {"R1": {"noi_dung": "q"}}}, "thiếu noi_dung hoặc nguon"), ("bỏ qua quá nhiều chỗ", bo(TO, DU, bo_qua={str(i): "a" for i in range(6)}), "tối đa 5"), ("bỏ qua không lý do", bo(TO, DU, bo_qua={"a": " "}), "ghi lý do")]:
    with Xuong() as x: bao("cách viết: " + ten, x(d) == 1 and chu in x.ra, x.ra)
for ten, kw in [("JSON hỏng", {"chu": "{"}), ("không có dich", {"chu": "{}"}), ("không có ca", {"chu": json.dumps({"dich": TO})}), ("đích ngoài dự án", {"d": bo("../../x.py::f", DU)}), ("hàm không có", {"d": bo("cong-cu/do_to.py::khac", DU)})]:
    with Xuong() as x: bao("từ chối, không mất lượt: " + ten, x(**kw) == 2 and "TỪ CHỐI" in x.ra and not x.so(), x.ra)
print(f"Tổng {tong - sai}/{tong} đạt"); sys.exit(bool(sai))

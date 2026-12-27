"""Thử cong-cu/soat_skill.py với hồ sơ hỏng đủ kiểu. Không cần mô hình.  python thu_soat.py"""
import datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu")); sys.dont_write_bytecode = True; import soat_skill as s
sys.stdout.reconfigure(encoding="utf-8"); NAY = datetime.date(2027, 1, 10); sai = tong = 0
TOT = {"owner": "a", "version": '"1.1.0"', "status": "dang-dung", "review-by": '"2027-03-01"'}; LOG = "# x\n\n## 1.1.0 (2027-01-02)\n\n- Đánh giá: hơn, [kết quả](a.md)\n\n## 1.0.0 (2026-12-27)\n\n- a\n"


def md(them="", **k): h = {**TOT, **{a.replace("_", "-"): b for a, b in k.items()}}; return "---\nname: x\ndescription: d\nmetadata:\n" + "".join(f"  {a}: {b}\n" for a, b in h.items() if b is not None) + them + "---\n# X\n"


def bao(ten, loi, chu):
    global sai, tong; tong += 1; dat = not loi if chu is None else any(chu in l for l in loi); sai += not dat; print("đạt " if dat else "HỎNG", ten, "" if dat else loi)


bao("hồ sơ đủ", s.soat("x", md(), LOG, NAY), None); bao("hồ sơ đủ, xuống dòng kiểu Windows", s.soat("x", md().replace("\n", "\r\n"), LOG.replace("\n", "\r\n"), NAY), None)
for ten, chu, log, mong in [("không có chủ", md(owner=None), LOG, "owner"), ("không có hồ sơ", "---\nname: x\n---\n", LOG, "version"), ("phiên bản sai dạng", md(version="1.1"), LOG, "1.2.3"), ("changelog chưa ghi bản mới", md(version="1.2.0"), LOG, "CHANGELOG"), ("không có changelog", md(), "", "CHANGELOG"), ("trạng thái lạ", md(status="ok"), LOG, "status"),
                            ("thiếu ngày soát lại", md(review_by=None), LOG, "review-by"), ("quá ngày soát lại", md(review_by="2027-01-09"), LOG, "quá ngày"), ("changelog ghi ngày tương lai", md(), LOG.replace("2027-01-02", "2027-02-02"), "tương lai"),
                            ("sắp ngừng mà không có ngày", md(status="sap-ngung", replaced_by="y"), LOG, "retire-on"), ("sắp ngừng mà không nói dùng gì thay", md(status="sap-ngung", retire_on="2027-02-10"), LOG, "replaced-by"), ("tới ngày ngừng mà chưa ngừng", md(status="sap-ngung", retire_on="2027-01-09", replaced_by="y"), LOG, "tới ngày ngừng"), ("đã ngừng mà agent vẫn gọi được", md(status="da-ngung", retire_on="2027-01-01", replaced_by="y"), LOG, "disable-model-invocation"),
                            ("sắp ngừng, đủ hồ sơ", md(status="sap-ngung", retire_on="2027-02-10", replaced_by="y"), LOG, None), ("đã ngừng, đủ hồ sơ", md("disable-model-invocation: true\n", status="da-ngung", retire_on="2027-01-01", replaced_by="khong-co"), LOG, None)]: bao(ten, s.soat("x", chu, log, NAY), mong)
cu = md(version="1.0.0")
for ten, c, log, mong in [("đổi tệp, tăng số, có đánh giá", cu, LOG, None), ("skill mới", None, LOG, None), ("đổi tệp mà không tăng số", md(), LOG, "chưa tăng"), ("hạ phiên bản", md(version="1.10.0"), LOG, "chưa tăng"), ("tăng số mà không có link đánh giá", cu, LOG.replace("[kết quả](a.md)", "tốt"), "Đánh giá"), ("chỉ bản cũ có link đánh giá", cu, "## 1.1.0 (2027-01-02)\n\n- sửa\n\n## 1.0.0 (2026-12-27)\n\n- Đánh giá: [a](a)\n", "Đánh giá")]: bao(ten, s.soat_doi("x", c, md(), log), mong)
print(f"Tổng {tong - sai}/{tong} đạt"); sys.exit(bool(sai))

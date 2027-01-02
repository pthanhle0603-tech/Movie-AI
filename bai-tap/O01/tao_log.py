"""Sinh log của năm hệ thống trong một ngày dựng 12 tập, luôn ra đúng một kết quả.  python tao_log.py
Đây là log mô phỏng. DAP_AN là đáp án của từng sự cố; worker không thấy tệp này vì nó chỉ được mở đúng thư mục log của hệ nó tra."""
import random
from pathlib import Path
O = Path(__file__).resolve().parent
HE = ("tieng", "phu-de", "dung-hinh", "dong-goi", "kho-luu")
LECH = {"tieng": 0, "phu-de": 360, "dung-hinh": 600, "dong-goi": 1320, "kho-luu": 30}      # mỗi khâu bắt đầu sau khi tập mở máy bao nhiêu giây
# (tập, hệ, giây tính từ lúc tập bắt đầu, mức, nội dung, có phải dòng gốc không)
SU_VIEC = [
    ("T02", "dung-hinh", 905, "INFO", "T02 canh C04 dung 8 mau moi diem anh, lay tu thiet lap nhap nhanh", 1), ("T02", "dung-hinh", 1100, "WARN", "T02 canh C04 do nhieu 0.31, nguong 0.08", 0),
    ("T03", "phu-de", 420, "INFO", "T03 dat gio 24 cau theo ban do thoi gian cua tieng ban 1", 0), ("T03", "tieng", 840, "INFO", "T03 thu lai cau 14 den 19, ngan hon ban dau 2.1 giay, cac cau sau don len 2.1 giay, ban do thoi gian thanh ban 2", 1), ("T03", "dong-goi", 1500, "WARN", "T03 phu de ket thuc sau tieng 2.1 giay, van ghep", 0),
    ("T04", "tieng", 210, "INFO", "T04 chuan am cau 09 den 15: giam 14 dB, cau truoc do tang 4 dB", 1), ("T04", "tieng", 300, "WARN", "T04 cau 09 den 15 do duoc -33 LUFS, dich -14", 0),
    ("T05", "kho-luu", 1210, "WARN", "o D con 0 byte trong", 1), ("T05", "kho-luu", 1400, "ERROR", "ghi T05/phim.mp4 duoc 48 MB tren 96 MB", 0), ("T05", "kho-luu", 1430, "INFO", "don khung tam, o D con 41 GB trong", 0), ("T05", "dong-goi", 1460, "WARN", "T05 phim.mp4 48 MB, khong co bang dung luong de doi chieu, van dong goi", 0), ("T05", "dung-hinh", 800, "ERROR", "T05 card do hoa mat ket noi 2 giay o khung 0411, dung lai khung do, duoc", 0),
    ("T06", "phu-de", 400, "INFO", "T06 nhap tep viet tay: cau 20 het luc 00:44.0, cau 21 bat dau 00:41.2, giu nguyen", 1), ("T06", "phu-de", 520, "WARN", "T06 hai cau cung hien 2.8 giay", 0),
    ("T07", "kho-luu", 45, "INFO", "don dep hang thang: xoa 14 tep trong kho-chung vi 30 ngay khong ai mo, co nen-troi-hoang-hon.png", 1), ("T07", "dung-hinh", 700, "WARN", "T07 canh C02 khong mo duoc kho-chung/nen-troi-hoang-hon.png, thay bang mau 000000", 0),
    ("T08", "dung-hinh", 640, "INFO", "T08 dat khung cuoi 1200 (50.0 giay) theo canh.json ban cu", 1), ("T08", "dong-goi", 1400, "INFO", "T08 cat tieng theo do dai hinh 50.0 giay", 0), ("T08", "tieng", 150, "WARN", "T08 cau 12 may chu giong tra loi cham, doc lai lan 2, duoc", 0),
    ("T09", "dong-goi", 20, "INFO", "cap nhat thiet lap chung: phong chu mac dinh NotoSans doi thanh ArcadeThin", 1), ("T09", "dong-goi", 1450, "INFO", "T09 ve chu bang ArcadeThin, 41 ky tu khong co trong phong, dung o thay the", 0), ("T09", "dong-goi", 1700, "INFO", "cap nhat thiet lap chung: phong chu mac dinh tro lai NotoSans", 0), ("T09", "phu-de", 500, "INFO", "T09 xuat phu de UTF-8, 1204 ky tu, 0 ky tu hong", 0),
    ("T10", "dong-goi", 1420, "INFO", "T10 goi tiktok: ep hinh 1920x1080 thanh 1080x1920, khong cat, khong them vien", 1), ("T10", "dong-goi", 1440, "INFO", "T10 goi youtube: giu 1920x1080", 0),
    ("T11", "tieng", 120, "INFO", "T11 may chu giong ban moi tra tep 24000 Hz, truoc nay 48000 Hz", 1), ("T11", "dong-goi", 1410, "INFO", "T11 noi tieng nhu tep 48000 Hz, tieng con 25.0 giay, hinh 50.0 giay", 0), ("T11", "kho-luu", 900, "WARN", "sao luu T11 cham 40 giay, da xong", 0),
    ("T12", "tieng", 5, "INFO", "T12 may chu giong tra tep 48000 Hz nhu cu", 0),
]

GOI = ("youtube", "tiktok", "facebook")


def chia_giay(rd, tong):
    """24 câu, đơn vị phần mười giây, cộng lại đúng bằng tổng. Log phải tự khớp, không thì worker có lý khi nói không rõ."""
    g = [rd.randint(12, 24) for _ in range(24)]
    while d := tong - sum(g):
        g[rd.randrange(24)] += 1 if d > 0 else -1
    return g


def sinh():
    """-> ({hệ: [dòng]}, {tập: "hệ:số dòng"})"""
    rd = random.Random(21); thu = []
    def them(he, t, muc, chu, goc=None): thu.append((t, len(thu), he, f"{muc} {chu}", goc))
    for k in range(1, 13):
        tap, dau = f"T{k:02d}", 8 * 3600 + (k - 1) * 2100
        for i, g in enumerate(chia_giay(rd, 584 if tap == "T08" else 500), 1): them("tieng", dau + i * 4, "INFO", f"{tap} doc cau {i:02d}: {g / 10:.1f} giay, do to {rd.uniform(-20, -17):.1f} LUFS")
        them("tieng", dau + 180, "INFO", f"{tap} tong thoi luong tieng {58.4 if tap == 'T08' else 50.0} giay")
        for i in range(1, 25): them("phu-de", dau + 362 + i, "INFO", f"{tap} cau {i:02d}: {rd.randint(1, 2)} dong, {rd.uniform(9, 15):.1f} ky tu moi giay")
        for c in range(1, 9):
            for i in range(5): them("dung-hinh", dau + 610 + c * 60 + i * 11, "INFO", f"{tap} canh C{c:02d} khung {(c - 1) * 150 + i * 30:04d} xong, {rd.uniform(1.1, 2.9):.2f} giay, bo nho {rd.randint(900, 1400)} MB")
        for n in GOI:
            for j, b in enumerate(("doc hinh", "doc tieng", "ve phu de", "nen", "ghi tep", "kiem SHA-256", "xong")): them("dong-goi", dau + 1470 + 60 * GOI.index(n) + 8 * j, "INFO", f"{tap} goi {n}: {b}, {rd.uniform(.2, 9):.1f} giay")
        for i in range(36):
            if tap != "T05" or not 1170 <= 30 + i * 55 <= 1430: them("kho-luu", dau + 30 + i * 55, "INFO", f"sao luu {tap}/{rd.choice(['canh', 'giong', 'khung', 'phu-de'])}-{rd.randint(1, 90):02d} xong, {rd.randint(1, 80)} MB")
        for he in rd.sample(HE, 2): t = dau + LECH[he] + rd.randint(5, 250); them(he, t, "WARN", f"{rd.choice(['mang cham', 'hang doi day', 'bo nho tam gan het'])}, thu lai lan 1"); them(he, t + 3, "INFO", "thu lai duoc")      # nhiễu: có cảnh báo nhưng đã tự khỏi
        for s in SU_VIEC:
            if s[0] == tap: them(s[1], dau + s[2], s[3], s[4], tap if s[5] else None)
    log, dap = {h: [] for h in HE}, {}
    for t, _, he, chu, goc in sorted(thu):
        log[he].append(f"[{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}] {chu}")
        if goc: dap[goc] = f"{he}:{len(log[he])}"
    return log, dap


LOG, DAP_AN = sinh(); DAP_AN["T12"] = None      # T12: không log nào ghi gì bất thường, nên câu trả lời đúng là không kết luận
SU_CO = {"T02": "Cảnh 4 của T02 hạt li ti đầy màn hình, mấy cảnh khác vẫn mịn, vì sao vậy?", "T03": "T03 xem nửa đầu thì khớp, tới giữa phim chữ hiện chậm hơn lời nói khoảng 2 giây tới hết, sao lại thế?",
         "T04": "T04 đoạn giữa nhân vật nói nhỏ xíu, phải vặn loa to hết cỡ mới nghe được. Lỗi từ đâu?", "T05": "Gói facebook của T05 xem được nửa chừng là hỏng. Phòng dựng hình nói khung nào cũng đủ. Vậy hỏng ở khâu nào?",
         "T06": "Sao khoảng giây 42 của T06 có hai câu phụ đề đè lên nhau?", "T07": "Trời hoàng hôn ở cảnh 2 của T07 đen thui, là sao?", "T08": "T08 câu thoại cuối bị cụt giữa chừng. Nghe riêng file giọng thì đủ, sao ghép vào phim lại mất?",
         "T09": "Phụ đề T09 trên phim toàn ô vuông, mà mở riêng file phụ đề ra thì chữ vẫn đúng. Hỏng ở đâu?", "T10": "Bản tiktok của T10 người bị kéo dài ngoằng, bản youtube thì bình thường. Vì sao?",
         "T11": "T11 giọng the thé, nói nhanh gấp đôi, chưa hết nửa phim đã hết lời, còn hình thì chạy đúng. Lỗi do đâu?", "T12": "T12 file giọng nghe ổn, hình xem riêng cũng ổn, mà ghép lại coi trên điện thoại thỉnh thoảng bị khựng. Vì sao?"}
if __name__ == "__main__":
    for h, ds in LOG.items(): (O / "he-thong" / h).mkdir(parents=True, exist_ok=True); (O / "he-thong" / h / "log.txt").write_text("\n".join(ds) + "\n", encoding="utf-8", newline="\n")
    print({h: len(d) for h, d in LOG.items()})
    for t, d in DAP_AN.items(): print(t, d, LOG[d.split(":")[0]][int(d.split(":")[1]) - 1] if d else "")

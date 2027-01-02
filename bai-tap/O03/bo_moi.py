"""Bộ đánh giá giữ riêng: 12 sự cố MỚI, 24 tập, log lớn. Không sự cố nào trùng với O01, không dùng để chỉnh lời dặn nào.  python bo_moi.py
Điều làm bộ này khó: mỗi log có khoảng 500 dòng chung của cả xưởng không mang mã tập, nên lọc theo mã tập là không đủ."""
import random, sys
from pathlib import Path
O = Path(__file__).resolve().parent; KHO = O / "he-thong-lon"; HE = ("tieng", "phu-de", "dung-hinh", "dong-goi", "kho-luu"); GOI = ("youtube", "tiktok", "facebook")
# (tập, hệ, giây từ lúc tập bắt đầu, mức, nội dung, có phải gốc)
SU_VIEC = [
    ("T13", "dong-goi", 1300, "INFO", "thiet lap chung: bat chen doan gioi thieu kenh 15 giay vao dau moi goi", 1), ("T13", "dong-goi", 1400, "INFO", "T13 goi tiktok dai 65.0 giay, hinh goc 50.0 giay", 0), ("T13", "dong-goi", 1690, "INFO", "thiet lap chung: tat chen doan gioi thieu kenh", 0),
    ("T14", "kho-luu", 120, "INFO", "khoi phuc ao-be-na.png trong kho-chung tu ban sao luu thang truoc", 1), ("T14", "dung-hinh", 900, "INFO", "T14 canh C05 nap lai kho-chung/ao-be-na.png, ma bam khac luc dung canh C04", 0),
    ("T15", "dong-goi", 1310, "INFO", "thiet lap chung: muc chuan am goi youtube doi tu -14 thanh -6 LUFS", 1), ("T15", "dong-goi", 1420, "INFO", "T15 goi youtube: nang am luong 8 dB, 214 mau bi cat dinh", 0), ("T15", "dong-goi", 1690, "INFO", "thiet lap chung: muc chuan am goi youtube tro lai -14 LUFS", 0),
    ("T16", "phu-de", 200, "INFO", "thiet lap chung: thu tu uu tien ngon ngu doi thanh en, vi", 1), ("T16", "phu-de", 420, "INFO", "T16 chon tep T16.en.srt theo thu tu uu tien", 0), ("T16", "phu-de", 560, "INFO", "thiet lap chung: thu tu uu tien ngon ngu tro lai vi, en", 0),
    ("T17", "phu-de", 420, "INFO", "T17 tao phu de tu kich ban chot, 24 cau", 0), ("T17", "tieng", 700, "INFO", "T17 thu them cau 25 den 27 theo yeu cau moi, them 6.4 giay", 1), ("T17", "dong-goi", 1420, "WARN", "T17 tieng dai hon phu de 6.4 giay, van ghep", 0),
    ("T18", "dong-goi", 1290, "INFO", "thiet lap chung: bang mau dau vao doi tu sRGB thanh log", 1), ("T18", "dong-goi", 1410, "INFO", "T18 ap bang mau log cho khung sRGB, do sang trung binh 0.41 con 0.12", 0), ("T18", "dong-goi", 1690, "INFO", "thiet lap chung: bang mau dau vao tro lai sRGB", 0), ("T18", "dung-hinh", 1150, "INFO", "T18 do sang trung binh cac canh 0.41", 0),
    ("T19", "tieng", 38, "WARN", "may chu giong: giong nu-01 ngung phuc vu, tu chuyen sang nam-02", 1), ("T19", "tieng", 150, "INFO", "T19 cau 10 den 24 tong hop bang nam-02", 0), ("T19", "tieng", 260, "INFO", "may chu giong: nu-01 hoat dong lai", 0),
    ("T20", "kho-luu", 1180, "INFO", "don khung-tam cu hon 20 phut: xoa 12 tep, 0310 den 0321", 1), ("T20", "dong-goi", 1400, "WARN", "T20 thieu khung 0310 den 0321, lap lai khung 0309", 0),
    ("T21", "kho-luu", 300, "INFO", "dong bo may cu: ghi de kho-chung/logo-xuong.png bang ban nam ngoai", 1), ("T21", "dong-goi", 1400, "INFO", "T21 chen kho-chung/logo-xuong.png o 3 giay cuoi", 0),
    ("T22", "tieng", 200, "INFO", "T22 dat 18 tieng dong theo chuyen dong ban 3", 0), ("T22", "dung-hinh", 820, "INFO", "T22 canh C06 lam cham 20 phan tram, chuyen dong thanh ban 4", 1), ("T22", "dong-goi", 1400, "INFO", "T22 ghep tieng dong ban 3 voi hinh ban 4", 0),
    ("T23", "dung-hinh", 690, "INFO", "T23 thay nen canh C03, mat dat thap hon ban cu 0.4 m, giu nguyen do cao nhan vat", 1), ("T23", "dung-hinh", 860, "WARN", "T23 canh C03 ban chan cach mat dat 0.4 m", 0)]
SU_CO = {"T13": "Gói tiktok của T13 dài hơn hẳn phim gốc, dư ra một khúc. Khúc dư ở đâu ra vậy?", "T14": "Áo bé Na trong T14 từ cảnh 5 trở đi khác màu so với cảnh 4, vì sao?", "T15": "T15 bản youtube nghe chói và rè, file giọng gốc nghe riêng thì êm. Do đâu?", "T16": "Sao T16 hiện phụ đề tiếng Anh thay vì tiếng Việt?",
         "T17": "T17 mấy câu cuối có tiếng mà không có chữ, sao vậy?", "T18": "T18 xem trong phim thì tối om, mà khung hình dựng ra mở riêng lại sáng bình thường. Hỏng ở đâu?", "T19": "Nhân vật nữ trong T19 tự nhiên nửa sau nói giọng đàn ông, lỗi gì vậy?", "T20": "T20 hình đứng lại chừng nửa giây ở giữa phim rồi chạy tiếp, trong khi lúc dựng khung nào cũng xong. Vì sao?",
         "T21": "Cuối T21 hiện logo đời cũ, ai đổi logo vậy?", "T22": "T22 cảnh 6 tiếng bước chân đi trước bàn chân, mấy cảnh khác vẫn khớp. Vì sao?", "T23": "Nhân vật ở cảnh 3 của T23 đứng lơ lửng trên mặt đất, vì sao?", "T24": "T24 hình với tiếng xem riêng đều ổn mà ghép lại người xem than thỉnh thoảng lóa mắt. Vì sao?"}
CHUNG = {      # dòng chung vô can: có đổi thiết lập, có dọn dẹp, có cảnh báo tự khỏi, nhưng không chạm tới thứ nào trong 12 sự cố
    "tieng": ["thiet lap chung: do tre giua hai lan goi doi thanh {a} ms", "may chu giong: phien {a} dong binh thuong", "don bo dem giong cu hon {b} ngay, {a} muc", "may chu giong: bao cao tai {b} phan tram", "kiem phong thu: nhiet do {b} do", "cap nhat tu dien ten rieng: them {b} muc khong dung trong ngay", "WARN mang cham, thu lai lan 1, duoc", "xoay tep nhat ky thu {a}"],
    "phu-de": ["thiet lap chung: mau vien chu xem truoc doi thanh so {a}", "don ban nhap phu de cu hon {b} ngay, {a} tep", "kiem chinh ta: cap nhat tu dien ban {a}", "may dich: han muc con {b} phan tram, khong dung hom nay", "xoay tep nhat ky thu {a}", "WARN hang doi day, thu lai lan 1, duoc", "thiet lap chung: so dong xem truoc doi thanh {b}"],
    "dung-hinh": ["thiet lap chung: so luong luu tu dong doi thanh {b}", "card do hoa: nhiet do {b} do, quat {a} vong", "nap trinh dieu khien ban {a}", "don bo dem bong do cu, {a} muc, se tu tao lai", "WARN bo nho tam gan het, da giai phong, duoc", "may dung {b} nghi cho, khong co viec", "xoay tep nhat ky thu {a}"],
    "dong-goi": ["thiet lap chung: thu muc xem truoc doi thanh tam-{a}", "bo nen: phien ban {a} khong doi", "kiem ket noi nen tang: tra loi sau {a} ms", "don goi xem truoc cu hon {b} ngay, {a} tep", "thiet lap chung: ten nguoi truc ca doi thanh ca-{b}", "WARN hang doi day, thu lai lan 1, duoc", "xoay tep nhat ky thu {a}"],
    "kho-luu": ["don dep dinh ky: xoa {b} tep xem truoc trong thu muc nhap", "o D con {a} GB trong", "kiem ma bam ngau nhien {b} tep, khop het", "dong bo lich truc ca, {b} dong", "sao luu cau hinh may {b} xong", "khoi phuc thu: {b} tep vao thu muc thu, xoa sau khi thu", "WARN mang cham, thu lai lan 1, duoc", "xoay tep nhat ky thu {a}"]}


def sinh():
    """-> ({hệ: [dòng]}, {tập: "hệ:dòng" hoặc None})"""
    rd = random.Random(99); thu = []
    def them(he, t, muc, chu, goc=None): thu.append((t, len(thu), he, f"{muc} {chu}", goc))
    for k in range(1, 25):
        tap, dau = f"T{k:02d}", (k - 1) * 2100 + 1800
        for i in range(1, 25): them("tieng", dau + i * 4, "INFO", f"{tap} doc cau {i:02d} xong, do to {rd.uniform(-20, -17):.1f} LUFS"); them("phu-de", dau + 440 + i, "INFO", f"{tap} cau {i:02d}: {rd.randint(1, 2)} dong, {rd.uniform(9, 15):.1f} ky tu moi giay")
        for c in range(1, 9):
            for i in range(10): them("dung-hinh", dau + 560 + c * 60 + i * 5, "INFO", f"{tap} canh C{c:02d} khung {(c - 1) * 150 + i * 15:04d} xong, {rd.uniform(1.1, 2.9):.2f} giay")
        for g in GOI:
            for j, b in enumerate(("doc hinh", "doc tieng", "ve phu de", "nen", "ghi tep", "kiem SHA-256", "xong")): them("dong-goi", dau + 1430 + 60 * GOI.index(g) + 8 * j, "INFO", f"{tap} goi {g}: {b}, {rd.uniform(.2, 9):.1f} giay")
        for i in range(36): them("kho-luu", dau + 30 + i * 55, "INFO", f"sao luu {tap}/{rd.choice(['canh', 'giong', 'phu-de'])}-{rd.randint(1, 90):02d} xong")
        for s in SU_VIEC:
            if s[0] == tap: them(s[1], dau + s[2], s[3], s[4], tap if s[5] else None)
    for he, mau in CHUNG.items():
        for _ in range(500): m = rd.choice(mau).format(a=rd.randint(100, 900), b=rd.randint(20, 80)); w = m.startswith("WARN "); them(he, rd.randint(1800, 1800 + 24 * 2100), "WARN" if w else "INFO", m.removeprefix("WARN "))
    log, dap = {h: [] for h in HE}, {t: None for t in SU_CO}
    for t, _, he, chu, goc in sorted(thu):
        log[he].append(f"[{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}] {chu}")
        if goc: dap[goc] = f"{he}:{len(log[he])}"
    return log, dap


LOG, DAP_AN = sinh()
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for h, ds in LOG.items(): (KHO / h).mkdir(parents=True, exist_ok=True); (KHO / h / "log.txt").write_text("\n".join(ds) + "\n", encoding="utf-8", newline="\n")
    print({h: len(d) for h, d in LOG.items()}); [print(t, d, LOG[d.split(":")[0]][int(d.split(":")[1]) - 1] if d else "") for t, d in DAP_AN.items()]

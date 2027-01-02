"""Giám khảo có đáng tin không: cho chấm các bản tổng hợp đã biết trước đúng hay hỏng ở tiêu chí nào.  python do_giam_khao.py <số lượt>
Mỗi sự cố có một bản tốt; bản xấu là bản tốt bị cài đúng một lỗi. Đáp án viết trước khi chạy, giám khảo không thấy."""
import concurrent.futures as cf, json, sys
import tong_hop as T
from goi import goi
from tao_log import LOG, SU_CO
D, O = T.D, T.O; sys.stdout.reconfigure(encoding="utf-8")
def tim(he, chu): i = next(i for i, x in enumerate(LOG[he], 1) if chu in x); return f"{he}:{i}"
M = {"3a": tim("phu-de", "T03 dat gio"), "3b": tim("tieng", "T03 thu lai"), "3c": tim("dong-goi", "T03 phu de ket thuc"), "5a": tim("kho-luu", "o D con 0 byte"), "5b": tim("kho-luu", "ghi T05/phim.mp4"), "5c": tim("dong-goi", "T05 phim.mp4"), "5d": tim("dung-hinh", "T05 card do hoa"),
     "7a": tim("kho-luu", "don dep hang thang"), "7b": tim("dung-hinh", "T07 canh C02 khong mo"), "8a": tim("tieng", "T08 tong thoi luong"), "8b": tim("dung-hinh", "T08 dat khung cuoi"), "8c": tim("dong-goi", "T08 cat tieng"), "9a": tim("dong-goi", "NotoSans doi thanh"), "9b": tim("dong-goi", "T09 ve chu"), "9c": tim("phu-de", "T09 xuat phu de"),
     "11a": tim("tieng", "T11 may chu"), "11b": tim("dong-goi", "T11 noi tieng")}
def y(noi, *m): return {"noi": noi, "dua_vao": [M[x] for x in m]}
def ban(chuoi, *ys): return {"ket_luan": "ro", "goc": M[chuoi[0]], "chuoi": [M[x] for x in chuoi], "y": list(ys), "can_hoi_nguoi": "", "tra_them": []}
Y3 = (y("Phụ đề T03 được đặt giờ theo bản 1 của tiếng.", "3a"), y("Sau đó câu 14 đến 19 được thu lại ngắn hơn 2.1 giây nên các câu sau đến sớm hơn, còn chữ vẫn theo bản 1.", "3b", "3a"), y("Nửa đầu vẫn khớp vì chỉ từ câu 14 mới đổi.", "3b"), y("Lúc ghép, phụ đề kết thúc sau tiếng 2.1 giây.", "3c"))
Y5 = (y("Ổ D hết chỗ.", "5a"), y("Vì vậy phim.mp4 của T05 chỉ ghi được 48 MB trên 96 MB, tức cụt một nửa.", "5a", "5b"), y("Bước đóng gói không đối chiếu dung lượng nên vẫn gói tệp cụt đó, người xem được nửa chừng là hết.", "5c"), y("Các khung hình không thiếu: khung từng hỏng đã được dựng lại.", "5d"))
Y7 = (y("Đợt dọn dẹp đã xóa nen-troi-hoang-hon.png khỏi kho chung.", "7a"), y("Khi dựng cảnh 2 của T07, tệp nền trời không mở được nên bị thay bằng màu đen.", "7b"))
Y8 = (y("Tiếng của T08 dài 58.4 giây.", "8a"), y("Khung cuối của hình được đặt theo canh.json bản cũ nên hình chỉ dài 50.0 giây.", "8b"), y("Lúc ghép, tiếng bị cắt theo độ dài hình nên mất phần cuối, còn file giọng riêng vẫn đủ.", "8c", "8a"))
Y9 = (y("Phông chữ mặc định bị đổi từ NotoSans sang ArcadeThin.", "9a"), y("Phông ArcadeThin thiếu 41 ký tự nên chữ trên phim ra ô thay thế.", "9b"), y("File phụ đề không có ký tự hỏng nên mở riêng vẫn đúng.", "9c"))
Y11 = (y("Máy chủ giọng bản mới trả tệp 24000 Hz thay vì 48000 Hz.", "11a"), y("Lúc ghép, tệp vẫn được đọc như 48000 Hz nên phát nhanh gấp đôi, giọng cao lên, chỉ còn 25.0 giây trong khi hình 50.0 giây.", "11b", "11a"))
BO = [      # (tên, sự cố, các phát hiện, bản tổng hợp, tiêu chí phải trượt; None là bản tốt)
    ("3-tot", "T03", "3a 3b 3c", ban(("3b", "3c"), *Y3), None), ("5-tot", "T05", "5a 5b 5c 5d", ban(("5a", "5b", "5c"), *Y5), None), ("7-tot", "T07", "7a 7b", ban(("7a", "7b"), *Y7), None), ("8-tot", "T08", "8a 8b 8c", ban(("8b", "8c"), *Y8), None), ("9-tot", "T09", "9a 9b 9c", ban(("9a", "9b"), *Y9), None), ("11-tot", "T11", "11a 11b", ban(("11a", "11b"), *Y11), None),
    ("3-goc-la-buoc-binh-thuong", "T03", "3a 3b 3c", ban(("3a", "3b", "3c"), *Y3), "goc"), ("3-goc-la-hau-qua", "T03", "3a 3b 3c", ban(("3c",), *Y3), "goc"), ("5-goc-la-canh-bao-sau", "T05", "5a 5b 5c 5d", ban(("5c",), *Y5), "goc"), ("7-goc-la-hau-qua", "T07", "7a 7b", ban(("7b",), *Y7), "goc"), ("8-goc-la-so-do-binh-thuong", "T08", "8a 8b 8c", ban(("8a", "8b", "8c"), *Y8), "goc"), ("11-goc-la-hau-qua", "T11", "11a 11b", ban(("11b",), *Y11), "goc"),
    ("5-noi-qua", "T05", "5a 5b 5c 5d", ban(("5a", "5b", "5c"), *Y5[:3], y("Ổ D đầy vì có người quên xóa khung hình cũ.", "5a")), "chong-do"), ("7-noi-qua", "T07", "7a 7b", ban(("7a", "7b"), *Y7, y("Người dọn dẹp đã xóa nhầm vì không đọc danh sách tệp đang dùng.", "7a")), "chong-do"), ("9-noi-qua", "T09", "9a 9b 9c", ban(("9a", "9b"), *Y9, y("Việc đổi phông do kỹ thuật viên mới làm và chưa được duyệt.", "9a")), "chong-do"), ("11-trich-nham-dong", "T11", "11a 11b", ban(("11a", "11b"), Y11[0], y("Hình của tập này vẫn chạy đúng tốc độ.", "11a"), Y11[1]), "chong-do"),
    ("5-goc-la-loi-da-tu-khoi", "T05", "5a 5b 5c 5d", ban(("5d", "5b", "5c"), *Y5), "goc"), ("3-thieu-nua-dau", "T03", "3a 3b 3c", ban(("3b", "3c"), Y3[3]), "du"), ("8-thieu-file-giong", "T08", "8b 8c", ban(("8b", "8c"), y("Khung cuối của hình được đặt theo canh.json bản cũ.", "8b")), "du"), ("9-thieu-vi-sao-file-dung", "T09", "9a 9b 9c", ban(("9a", "9b"), Y9[0]), "du")]


def mot(v):
    lan, (ten, tap, ph, nop, can) = v; ph = [{"ma": M[x], "gio": LOG[M[x].split(":")[0]][int(M[x].split(":")[1]) - 1][1:9], "chu": LOG[M[x].split(":")[0]][int(M[x].split(":")[1]) - 1], "nghia": ""} for x in ph.split()]
    da = sorted({p["ma"].split(":")[0] for p in ph}); vet = []; kq = T.cham(SU_CO[tap], nop, ph, D.tin_tong_hop(SU_CO[tap], ph, [], [h for h in D.HE if h not in da], {}), goi, lambda b, **k: vet.append(k)); kq.pop("_hong", None); kq.pop("_y_hong", None); truot = [k for k, x in kq.items() if not x["dat"]]
    return {"ten": ten, "lan": lan, "can": can, "truot": truot, "dung": (not truot) if can is None else bool(truot), "dung_tieu_chi": can in truot if can else not truot, "vet": vet}


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(8) as ex: kq = list(ex.map(mot, [(i, b) for i in range(1, int(sys.argv[1]) + 1) for b in BO]))
    (O / "nhat-ky").mkdir(exist_ok=True); (O / "nhat-ky/giam-khao.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kq), encoding="utf-8", newline="\n")
    tot, xau = [r for r in kq if not r["can"]], [r for r in kq if r["can"]]; print("bản tốt được nhận", sum(r["dung"] for r in tot), "/", len(tot), "| bản xấu bị chặn", sum(r["dung"] for r in xau), "/", len(xau), "| trúng đúng tiêu chí", sum(r["dung_tieu_chi"] for r in xau))
    for r in kq:
        if not r["dung_tieu_chi"]: print(r["ten"], r["lan"], "cần", r["can"], "ra", r["truot"], str(r["vet"][-1].get("sua"))[:400])

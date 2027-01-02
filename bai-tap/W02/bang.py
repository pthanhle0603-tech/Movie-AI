"""Dựng KET-QUA.md và các bản gộp mẫu từ nhật ký.  python bang.py"""
import json
from collections import Counter
from pathlib import Path
import song_song as S
from cham_ket_qua import LOI
O = Path(__file__).resolve().parent; N = O / "nhat-ky"
doc = lambda mau: [json.loads(t.read_text(encoding="utf-8")) for t in sorted(N.glob(f"{mau}.json"))]
BO = (("Thay đổi nhỏ, mới: J1-J3, viết sau vòng soát, chưa dùng để chỉnh", "J*"), ("Thay đổi nhỏ, cũ: H1-H5, đã thấy kết quả trước khi sửa", "H*"), ("Thay đổi lớn: L1, L2, ghép từ các thay đổi nhỏ đã thấy", "L*"))
LAN = ("lan-*/*", "bo-g-*/*", "xac-nhan*/*")      # bo-g: chạy thêm G3, G5, G7 vì 30 lần đầu không có mâu thuẫn nào giữa hai nhánh. xac-nhan: chạy sau khi vá các lỗi của vòng soát 2


def dong(ten, ds, o="cham"):
    c = [k[o] for k in ds]; sach = [k for k in ds if not LOI[k["thay_doi"]]]
    return f"| {ten} | {sum(len(x['tim_duoc']) for x in c)}/{sum(x['co'] for x in c)} | {sum(x['khac'] for x in c)} | {sum(x['trung'] for x in c)} | {sum(x['sai'] for x in c)} | {sum(len(k['phien']) for k in ds) / len(ds):.1f} | {sum(p['token'] for k in ds for p in k['phien']) / len(ds):.0f} | {sum(k['giay'] for k in ds) / len(ds):.0f} |"


def bang():
    dau = ["| Cách làm | Lỗi cài sẵn tìm được | Lỗi thật khác | Mục trùng | Báo sai | Phiên | Token | Giây |", "|---|---|---|---|---|---|---|---|"]; ra = ["# Kết quả chạy thật", "", "Máy tạo từ `nhat-ky/` bằng `python bang.py`. Mỗi cách chạy 3 lượt, mô hình Haiku 5.5. Chỉ đếm những mục được báo là phải sửa."]
    for ten, b in BO:
        ds, mp = doc(f"lan-*/{b}"), doc(f"mot-phien-*/{b}"); assert len(ds) == len(mp) and not any(p["token"] == 0 for k in ds + mp for p in k["phien"]), ten
        ra += ["", f"## {ten}", "", *dau, dong("Song song, gộp có đối chiếu", ds), dong("Song song, chỉ nối hai kết quả", ds, "cham_noi").rsplit("|", 4)[0] + "| | | |", dong("Một phiên soát cả hai phần", mp)]
    tat = doc("lan-*/*"); hai = [[p["ket_thuc"] - p["bat_dau"] for p in k["phien"][:2]] for k in tat]; sot = [(t, k["thay_doi"], sorted({*LOI[k["thay_doi"]]} - {*k["cham"]["tim_duoc"]})) for t, m in (("song song", "lan-*/*"), ("một phiên", "mot-phien-*/*")) for k in doc(m)]
    ra += ["", "Lỗi bị sót: " + ("; ".join(f"{t} {d}: {', '.join(x)}" for t, d, x in sot if x) or "không có") + "."]
    ra += ["", "## Song song và hạn giờ", "", f"- Hai nhánh cộng lại mất trung bình {sum(map(sum, hai)) / len(hai):.1f} giây, chạy song song mất {sum(map(max, hai)) / len(hai):.1f} giây.", "", "| Lần cố ý đặt hạn rất ngắn | Nhánh kiểm thử | Nhánh bảo mật | Kết luận |", "|---|---|---|---|"]
    for t in sorted(N.glob("het-gio-*/*.json")): k = json.loads(t.read_text(encoding="utf-8")); n = k["nhanh"]; ra.append(f"| {t.parent.name}/{k['thay_doi']} | {n['kiem-thu']['tinh_trang']} sau {n['kiem-thu']['ket_thuc']} giây, hạn {n['kiem-thu']['han']} | {n['bao-mat']['tinh_trang']} sau {n['bao-mat']['ket_thuc']} giây, hạn {n['bao-mat']['han']} | {k['ket_luan']}: {k['vi_sao']} |")
    xn = doc("xac-nhan/*"); ra += ["", "## Chạy lại sau khi vá các lỗi của vòng soát 2", "", "Các bảng trên đo trước lần vá đó. Lần vá chỉ đổi cách in bản gộp và cách chọn bên khi mâu thuẫn. Đây là một lượt đủ mười thay đổi J, H, L trên mã cuối cùng.", "", *dau, dong("Song song, gộp có đối chiếu", xn), dong("Song song, chỉ nối hai kết quả", xn, "cham_noi").rsplit("|", 4)[0] + "| | | |"]
    tat += doc(LAN[1]) + doc(LAN[2])
    c = Counter(p["xep"] for k in tat for p in k["phat_hien"]); m = Counter(x["chon"] for k in tat for x in k["mau_thuan"]); kl = Counter((k["ket_luan"], "sạch" if not LOI[k["thay_doi"]] else "có lỗi") for k in tat)
    ra += ["", "## Bước đối chiếu đã làm gì", "", f"Trên {len(tat)} lần chạy: 30 lần đo chính; 9 lần chạy thêm G3, G5, G7 vì 30 lần đầu hai nhánh không nói ngược nhau lần nào; 13 lần sau khi vá (mười thay đổi, và G5 ba lần).", "", "| Phát hiện được xếp vào | Số |", "|---|---|"] + [f"| {t} | {c[x]} |" for x, t in (("loi", "phải sửa"), ("trung", "gộp vào mục khác vì cùng nguyên nhân"), ("loai", "loại, kết quả thật đúng mô tả"), ("thieu-test", "mã đúng, chỉ thiếu test"), ("can-nguoi", "cần người xem"))]
    ra += ["", "| Hai nhánh nói khác nhau, chọn | Số |", "|---|---|"] + [f"| {a} | {b} |" for a, b in m.most_common()] + ["", "| Lần có mâu thuẫn | Hàm | Nói ổn | Nói không | Chọn |", "|---|---|---|---|---|"] + [f"| {t.parent.name}/{k['thay_doi']} | `{x['ham']}` | {x['noi_on']} | {x['ben_kia']} | {x['chon']} |" for l in LAN for t in sorted(N.glob(l + ".json")) for k in [json.loads(t.read_text(encoding="utf-8"))] for x in k["mau_thuan"]] + ["", "| Kết luận | Thay đổi | Số |", "|---|---|---|"] + [f"| {a} | {b} | {n} |" for (a, b), n in sorted(kl.items())]
    g = json.loads((N / "giam-khao.json").read_text(encoding="utf-8")); ra += ["", "## Giám khảo có chấm thật không", "", "Lấy bản gộp thật, làm hỏng đúng một tiêu chí rồi đưa cho phiên chấm.", "", "| Bản đưa chấm | Số lần | Lần bị trừ điểm ở đúng tiêu chí đó | Lần vẫn đủ điểm đạt |", "|---|---|---|---|"]
    for x, t in (("", "nguyên vẹn"), ("R4", "một lỗi ghi hai lần"), ("R5", "nêu mâu thuẫn mà không xử lý"), ("R6", "bỏ hậu quả và cách sửa")): l = [k["diem"] for k in g if k["hong"] == x]; ra.append(f"| {t} | {len(l)} | {sum(min(d.values(), default=0) < 2 for d in l) if not x else sum(d.get(x, 0) < 2 for d in l)}{' (bất kỳ tiêu chí nào)' if not x else ''} | {sum(d.get('R4', 0) >= 1 and d.get('R5') == d.get('R6') == 2 for d in l)} |")
    return "\n".join(ra) + "\n"


MAU = {"BAN-GOP.md": ("xac-nhan/H1.json", "Một bản gộp từ lần chạy thật"), "BAN-GOP-MAU-THUAN.md": ("xac-nhan-g5-2/G5.json", "Hai nhánh nói ngược nhau về ten_tu_url"), "BAN-GOP-THIEU-NHANH.md": ("het-gio-bao-mat/H1.json", "Một nhánh hết giờ, nhánh kia vẫn có kết quả")}


def mau(tep, tieu_de):
    k = json.loads((N / tep).read_text(encoding="utf-8")); return f"<!-- {tieu_de}. Lấy từ nhat-ky/{tep}, dựng lại bằng python bang.py -->\n\n" + k["ban_gop"] + "\n" + S.bang_diem(k)


if __name__ == "__main__":
    for f, c in (("KET-QUA.md", bang()), *((f, mau(*a)) for f, a in MAU.items())): (O / f).write_text(c, encoding="utf-8", newline="\n")

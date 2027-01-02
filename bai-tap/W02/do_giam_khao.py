"""Giám khảo có chấm thật không? Lấy bản gộp thật, làm hỏng đúng một tiêu chí rồi cho chấm lại.  python do_giam_khao.py <tên lần nguồn> <số lượt>      ghi nhat-ky/giam-khao.json"""
import concurrent.futures as cf, json, re, sys, time
from pathlib import Path
O = Path(__file__).resolve().parent; sys.path.insert(0, str(O))
import song_song as S
from goi import goi


def hong(ban, m):
    """Bản gộp bị làm hỏng một tiêu chí."""
    muc = re.findall(r"\*\*KT\d.*?\n\n", ban, re.S)
    if m == "R4": return ban.replace(muc[0], muc[0] + re.sub(r"^\*\*KT\d[^.]*", "**BM9", muc[0]))      # cùng một lỗi ghi hai lần, như khi chỉ nối kết quả hai nhánh
    if m == "R5": return ban[:ban.index("## Hai nhánh nói khác nhau")] + "## Hai nhánh nói khác nhau\n\n- Nhánh kiem-thu nói hàm đầu tiên ổn, nhánh bao-mat nói không.\n"
    if m == "R6": return re.sub(r"- (Hậu quả|Cách sửa)( \([A-Z]+\d+\))?: .*\n", "", ban)
    return ban


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); lan, luot = sys.argv[1], int(sys.argv[2]); viec = []
    for d in ("H1", "H2", "H4", "H5"):
        ban = json.loads((O / f"nhat-ky/{lan}/{d}.json").read_text(encoding="utf-8"))["ban_gop"]; viec += [(d, m, i, hong(ban, m)) for m in ("", "R4", "R5", "R6") for i in range(luot)]
        for m in ("R4", "R5", "R6"): assert hong(ban, m) != ban, (d, m)
    def mot(v): r = S.SongSong(goi, O / "thay-doi" / v[0]).hoi("cham", "BẢN SOÁT\n" + v[3], time.monotonic()); return {"thay_doi": v[0], "hong": v[1], "luot": v[2], "diem": {x["ma"]: x["diem"] for x in (r["nop"] or {}).get("diem", [])}}
    with cf.ThreadPoolExecutor(8) as ex: kq = list(ex.map(mot, viec))
    (O / "nhat-ky/giam-khao.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for m in ("", "R4", "R5", "R6"): print(m or "nguyên", [k["diem"] for k in kq if k["hong"] == m])

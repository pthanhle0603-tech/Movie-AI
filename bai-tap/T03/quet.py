"""Bộ quét rò token. Không dùng chung mã với phần ghi trace: thước đo phải độc lập với thứ được đo.
Tìm MỌI đoạn dài từ 8 ký tự của token, ở đầu, giữa hay cuối, sau khi thử: bỏ dấu cách và dấu ngăn, đọc ngược, giải \\u và %, giải hex, giải base64, và hai lớp chồng nhau."""
import base64, re, urllib.parse
DOAN = 8
def _gon(x): return re.sub(r"[^A-Za-z0-9]", "", x).lower()


def _b64(khoi):
    khoi = khoi.replace("-", "+").replace("_", "/")
    for lech in range(4):                              # chuỗi có thể bị cắt ở bất kỳ đâu
        k = khoi[lech:]; k = k[:len(k) // 4 * 4]
        if k: yield base64.b64decode(k).decode("latin-1")


def cach_doc(chu, sau=2):
    """Mọi cách đọc của một đoạn chữ."""
    chu = str(chu); yield chu; yield chu[::-1]
    if not sau: return
    mo = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), urllib.parse.unquote(chu, errors="replace"))
    if mo != chu: yield from cach_doc(mo, sau - 1)
    lien = {re.sub(r"[\s\"',;:|.\\\[\]{}()]+", "", chu), re.sub(r"[^A-Za-z0-9+/]+", "", chu)}
    for x in {chu, *lien}:
        for m in re.finditer(r"[0-9a-fA-F]{16,}", x):
            for lech in (0, 1): h = m[0][lech:]; yield from cach_doc(bytes.fromhex(h[:len(h) // 2 * 2]).decode("latin-1"), sau - 1)
        for m in re.finditer(r"[A-Za-z0-9+/_-]{12,}", x):
            for y in _b64(m[0]): yield from cach_doc(y, sau - 1)


def lot(chu, token):
    """Đoạn dài nhất của token đọc ra được từ chu, tính bằng số ký tự. 0 là không lọt đoạn nào từ 8 ký tự."""
    dai = 0; dang = {(token, False), (token[::-1], False), (_gon(token), True)}
    for x in chu if isinstance(chu, set) else set(cach_doc(chu)):      # đưa sẵn tập cách đọc thì khỏi giải lại cho từng token
        for t, gon in dang:
            y = _gon(x) if gon else x
            for i in range(len(t) - DOAN + 1):
                while i + max(dai + 1, DOAN) <= len(t) and t[i:i + max(dai + 1, DOAN)] in y: dai = max(dai + 1, DOAN)
    return dai

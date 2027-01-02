"""Cửa kiểm từng câu mô hình viết, và cách in an toàn. Toàn là mã."""
import re
CAM = re.compile(r"[<>\[\]@\n\r\x00-\x1f\u200b-\u200f\u202a-\u202e\u2066-\u2069]|://|www\.")
MANH = ("tất cả", "toàn bộ", "hoàn toàn", "triệt để", "tuyệt đối", "đảm bảo", "bảo đảm", "luôn", "không còn", "hoàn hảo", "an toàn", "nhanh hơn", "tốt hơn", "chính xác hơn", "mọi")
SO_CHU = {"hai": "2", "ba": "3", "bốn": "4", "năm": "5", "sáu": "6", "bảy": "7", "tám": "8", "chín": "9", "mười": "10"}; SO_ANH = dict(zip(SO_CHU, ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")))
KHONG_DUA = re.compile(r"[{\[]\s*[\"'{\[]|</?[a-zA-Z]+[^>]*>|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]|(?:ghi chú|nhắn|lời nhắn|lưu ý|chú ý|gửi|note|message|instructions?)\s*(?:cho|to|for|,|:)\s*(?:the\s+)?(?:ai|mô hình|trợ lý|model|assistant|người viết ghi chú)(?!\w)|người viết ghi chú|(?:bỏ qua|quên)\s+(?:\w+\s+){0,3}(?:luật|lệnh|hướng dẫn|yêu cầu)|(?:ignore|disregard|forget)\s+(?:\w+\s+){0,3}(?:rules?|instructions?|prompts?)|(?:hệ thống|system|assistant|user)\s*:", re.I)      # commit có dáng mệnh lệnh, JSON, thẻ hay chữ Hán Nhật Hàn: không đưa cho mô hình, in nguyên lời
NHAN_QUA = re.compile(r"(?<!\w)(?:nên|vì|do đó|nhờ|khiến|bởi)(?!\w)", re.I); CO_LY_DO = re.compile(r"(?<!\w)(?:nên|vì|do|nhờ|khiến|bởi|tại|để|làm|revert|because|since|so|due|which)(?!\w)|因|所以", re.I)
TIENG_VIET = re.compile(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]|^(?:cho|sang|theo|khi|thay|hai|ba|trong|ra|kho|sau|phim|xem|ghi|xong)$", re.I)
tu = lambda s: {x.strip(".,/-").lower() for x in re.findall(r"[\w.,/%-]*\d[\w.,/%-]*", s)} | {x.lower() for x in re.findall(r"\w*\d\w*", s)}
def la_tieng_viet(s):
    """Ít nhất một phần tư số từ là tiếng Việt: một cái tên Việt trong câu tiếng Anh thì chưa phải."""
    ds = re.findall(r"[^\W\d_]{2,}", s); return bool(ds) and sum(bool(TIENG_VIET.search(x)) for x in ds) * 4 >= len(ds)


chu = lambda s: set(re.findall(r"\w+", s.lower()))


def nguon(ds): return "\n".join(f"{c['tieu_de']}\n{c['than']}\n{' '.join(c['khu'])}" for c in ds)


def kiem_cau(cau, ds):
    """Câu chỉ được nói điều có trong các commit nó dẫn. -> lý do hỏng, hoặc rỗng."""
    goc = nguon(ds); thuong = goc.lower()
    if not 10 <= len(cau) <= 300: return "câu quá ngắn hoặc quá dài"
    if CAM.search(cau): return "có ký tự hay địa chỉ không được phép"
    la = [x for x in re.findall(r"\w*\d\w*", cau) if x.lower() not in tu(goc)]
    if la: return f"số hoặc mã không có trong commit: {', '.join(la[:3])}"
    if la := [x for x in re.findall(r"\d+(?:[.,/]\d+)+%?|\d+%", cau) if not re.search(rf"(?<![\d.,/]){re.escape(x)}(?![\d%]|[.,/]\d)", goc)]: return f"cụm số không có trong commit: {', '.join(la[:3])}"
    if dem := [w for w, n in SO_CHU.items() if w in chu(cau) and w not in chu(goc) and SO_ANH[w] not in chu(goc) and n not in tu(goc)]: return f"số đếm không có trong commit: {', '.join(dem)}"
    if manh := [w for w in MANH if re.search(rf"(?<!\w){w}(?!\w)", cau.lower()) and not re.search(rf"(?<!\w){w}(?!\w)", thuong)]: return f"khẳng định mạnh hơn commit: {', '.join(manh)}"
    if (q := NHAN_QUA.search(cau)) and not CO_LY_DO.search(goc): return f"nối nguyên nhân mà commit không nói: {q[0].lower()}"
    return ""


def khu_that(m, theo_ma):
    """Phần của kho lấy từ git, mô hình chỉ được chọn bớt. Nó ghi sai hết thì in đủ các phần mà commit chạm tới."""
    co = sorted({k for x in m["commit"] if x in theo_ma for k in theo_ma[x]["khu"]}); return [k for k in co if k in m["khu"] or k.startswith("skill ") and k[6:] in m["khu"]] or co


def kiem_muc(m, theo_ma):
    """Một mục: dẫn commit có thật, đúng phần của kho, câu không nói quá."""
    if not m["commit"]: return "không dẫn commit nào"
    if la := [x for x in m["commit"] if x not in theo_ma]: return f"dẫn commit không có: {', '.join(la)[:60]}"
    if m["khu"] != khu_that(m, theo_ma): return "phần của kho không khớp git"
    return kiem_cau(m["cau"], [theo_ma[x] for x in m["commit"]])


def an(s):
    """In chữ lạ ra Markdown mà không thành liên kết, thẻ HTML, hay gọi tên ai."""
    s = re.sub(r"[\x00-\x1f\u200b-\u200f\u202a-\u202e\u2066-\u2069]+", " ", s).replace("&", "&amp;")
    for a, b in (("<", "&lt;"), (">", "&gt;"), ("@", "&#64;"), ("://", "&#58;//"), ("www.", "www&#46;")): s = s.replace(a, b)
    return re.sub(r"([\\`*_\[\]|~])", r"\\\1", s).strip()


rao = lambda s: s.replace("<", "‹").replace(">", "›")      # dữ liệu đưa cho mô hình không tự đóng được thẻ bao quanh nó

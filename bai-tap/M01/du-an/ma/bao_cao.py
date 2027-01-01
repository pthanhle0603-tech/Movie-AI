"""Báo cáo ngắn gửi người dựng."""
from ma.gio import ra_moc
from ma.soat import chong_nhau, doc_khong_kip


def bao_cao(cau):
    """Ba dòng: số câu và lúc kết thúc, câu chồng nhau, câu đọc không kịp."""
    if not cau:
        return "Không có câu nào."
    ds = lambda so: ", ".join(map(str, so)) or "không có"
    return f"{len(cau)} câu, hết ở {ra_moc(max(c['ket_thuc'] for c in cau))}\nChồng nhau: {ds(chong_nhau(cau))}\nĐọc không kịp: {ds(doc_khong_kip(cau))}"

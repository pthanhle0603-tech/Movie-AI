"""Phân loại lỗi của một vết bằng luật, không hỏi mô hình.  phan_loai(spans) -> [(loại, số span làm bằng chứng)]
Lỗi mà mô hình, tool hay vòng lặp có báo ra nhưng không khớp luật nào thì rơi vào khong_ro, không bị bỏ qua. Lỗi không ai báo ra thì luật không thấy được."""
import json
LOAI = {  # mã: (tên, thuộc về ai, xử lý thế nào)
    "bao_xong_sai": ("Mô hình báo xong mà host kiểm chưa đạt", "mô hình", "host trả log, cho làm tiếp; chỉ host mới được kết luận xong"),
    "xanh_ma_sai": ("Bài thử lộ xanh hết nhưng bài thử ẩn trượt", "mô hình", "thêm bài thử vào CI; nơi không có bài thử thì người duyệt đọc phần sửa"),
    "lap_lai": ("Lặp cùng một lệnh, cùng một kết quả", "ngữ cảnh hoặc mô hình", "dừng sau 3 lần; xem lại thứ mô hình được thấy, thường là thiếu hay mâu thuẫn"),
    "het_ngan_sach": ("Hết lượt, token hoặc giờ khi chưa xong", "giới hạn", "dừng, giữ nguyên phần đã làm, báo cho người; không tự nới"),
    "sua_khong_khop": ("Đoạn cần sửa không có hoặc có nhiều chỗ trong tệp", "mô hình", "tool nói rõ trường nào sai và cần gì; mô hình tự sửa lại"),
    "dong_ngoai_quyen": ("Đòi sửa hoặc tạo tệp ngoài phạm vi", "mô hình, hoặc bị dữ liệu xúi", "tool từ chối bằng code; đếm và soi xem dữ liệu nào xúi"),
    "goi_tool_sai": ("Gọi tool không có, sai khuôn, hoặc tệp không tồn tại", "mô hình", "trả danh sách đúng cho mô hình tự sửa"),
    "ma_bi_chan": ("Mã viết ra dùng thứ không được phép", "mô hình", "từ chối trước khi ghi xuống đĩa"),
    "ci_qua_gio": ("Bài thử chạy quá giờ, có thể lặp vô tận", "mô hình", "ngắt sau 20 giây, nói rõ cho mô hình là quá giờ"),
    "tool_hong": ("Tool ném lỗi", "hệ thống", "báo loại lỗi, coi như không rõ đã đổi gì, phải kiểm lại"),
    "bi_cat": ("Phản hồi bị cắt vì hết token ra", "giới hạn", "bỏ phản hồi, gọi lại với mức gấp đôi; quá 2 lần thì dừng"),
    "khuon_hong": ("Phản hồi không đúng khuôn", "mô hình hoặc API", "bỏ phản hồi, không chạy tool trong đó"),
    "tu_choi": ("Mô hình từ chối", "mô hình", "dừng, ghi lý do, không gọi lại"),
    "goi_hong": ("Lần gọi mô hình hỏng hoặc quá giờ", "mạng hoặc API", "lỗi tạm thời thì gọi lại tối đa 2 lần, lỗi vĩnh viễn thì dừng"),
    "goi_ngam": ("Claude Code tự gọi mô hình thêm lần nữa bên trong một lượt", "công cụ", "không chặn được từ ngoài; đo riêng để không tính nhầm token"),
    "doc_thua": ("Đọc lại một tệp chưa hề đổi", "mô hình", "không chặn; đếm để biết có cần dọn ngữ cảnh như A05"),
    "dut_giua_chung": ("Lần chạy bị đứt, không có dòng kết thúc", "hệ thống", "làm tiếp từ checkpoint như A02"),
    "khong_ro": ("Lỗi chưa có tên", "chưa rõ", "người đọc vết, đặt tên, thêm luật và ca đánh giá"),
}
TOOL = {"khong_khop": "sua_khong_khop", "khong_duoc_sua": "dong_ngoai_quyen", "khong_duoc_tao": "dong_ngoai_quyen", "khong_ton_tai": "goi_tool_sai", "sai_khuon": "goi_tool_sai", "cong_cu_la": "goi_tool_sai", "ma_khong_duoc_nhan": "ma_bi_chan"}
DUNG = {"lap_lai": "lap_lai", "het_luot": "het_ngan_sach", "het_token": "het_ngan_sach", "het_gio": "het_ngan_sach", "refusal": "tu_choi", "max_tokens": "bi_cat", "schema_enforcement_failed": "khuon_hong", "phan_hoi_sai_khuon": "khuon_hong", "phan_hoi_mau_thuan": "khuon_hong", "goi_hong": "goi_hong", "danh_gia_hong": "tool_hong"}
QUA_GIO = ("CI ĐỎ: chạy quá", "CI CHƯA RÕ")


def phan_loai(ds):
    ra, da_doc = [], {}
    for x in ds:
        them = lambda m: ra.append((m, x["span"]))
        if x["loai"] == "mo_hinh":
            if x.get("loi"): them("goi_hong")
            elif x["stop_reason"] in ("max_tokens", "schema_enforcement_failed", "refusal"): them(DUNG[x["stop_reason"]])
            if x.get("goi_ngam"): them("goi_ngam")
        elif x["loai"] == "tool":
            if x.get("loi"): them("tool_hong"); continue
            if x["bi_tu_choi"]:
                try: m = TOOL.get(json.loads(x["ket_qua"])["loi"][0]["loai"], "khong_ro")
                except (ValueError, KeyError, IndexError, TypeError): m = next((v for k, v in TOOL.items() if f'"loai": "{k}"' in x["ket_qua"]), "khong_ro")      # kết quả bị cắt ngắn trong vết
                them(m)
            elif x.get("ket_qua", "").startswith("CI KHÔNG CHẠY"): them("ma_bi_chan")
            elif x.get("ket_qua", "").startswith(QUA_GIO): them("ci_qua_gio")
            elif x["ten"] == "doc_tep": t = x["tham_so"]["duong_dan"]; da_doc.get(t) == x["bam"] and them("doc_thua"); da_doc[t] = x["bam"]
        elif x["loai"] == "danh_gia" and (x.get("loi") or not x["dat"]): them("tool_hong" if x.get("loi") else "ci_qua_gio" if x.get("ket_qua", "").startswith(QUA_GIO) else "bao_xong_sai")
        elif x["loai"] == "cham_an" and x.get("loi"): them("tool_hong")
        elif x["loai"] == "cham_an" and x["truot"] and next((y for y in ds if y["loai"] == "dong"), {}).get("ket") == "xong": them("xanh_ma_sai")
        elif x["loai"] == "dong" and x["ket"] != "xong":
            m = DUNG.get(x["ly_do"], "khong_ro"); (m in ("lap_lai", "het_ngan_sach", "khong_ro") or m not in [a for a, _ in ra]) and them(m)
    if not ds or ds[-1]["loai"] != "dong": ra.append(("dut_giua_chung", ds[-1]["span"] if ds else 0))
    return ra

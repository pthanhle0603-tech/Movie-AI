"""Vòng lặp agent: quan sát, gọi tool, đánh giá, dừng.

Mỗi lượt là một lần gọi mô hình. Tin nhắn theo khuôn Messages API (khối text, tool_use, tool_result).
Vòng lặp luôn kết thúc bằng một KẾT QUẢ có tên, không bao giờ thoát lặng lẽ:
  xong       việc đạt, do HOST kiểm chứ không phải mô hình tự nhận
  gioi_han   chạm giới hạn lượt, token, thời gian, hoặc lặp lại mà không tiến
  loi        phản hồi, lần gọi hay bộ kiểm không dùng được"""
import json, math, time
from dataclasses import dataclass


@dataclass(frozen=True)
class GioiHan:
    luot: int = 25              # số lần gọi mô hình, tính cả lần gọi lại
    token: int = 200_000        # tổng token vào (gồm cache) và ra
    giay: float = 300           # đồng hồ thật, tính cả lúc tool chạy
    ra_moi_luot: int = 4_000    # max_tokens của một lần gọi
    lap: int = 3                # cùng một lệnh hay cùng một chuỗi tới 4 bước, cùng kết quả, lặp bấy nhiêu vòng liền thì dừng
    goi_lai: int = 2            # số lần gọi lại liền nhau khi phản hồi bị cắt, sai khuôn, hay lỗi mạng
    ra_toi_da: int = 64_000     # gấp đôi max_tokens tới đây thì thôi

    def __post_init__(s):
        """Giới hạn đặt sai thì báo ngay lúc đặt. None, số âm hay vô cực nghĩa là không có giới hạn, nên không nhận."""
        for ten, nho in {"luot": 1, "token": 1, "ra_moi_luot": 1, "lap": 2, "goi_lai": 0, "ra_toi_da": 1}.items():
            if type(v := getattr(s, ten)) is not int or v < nho: raise ValueError(f"{ten} phải là số nguyên từ {nho}, nhận {v!r}")
        if type(s.giay) not in (int, float) or not math.isfinite(s.giay) or s.giay <= 0: raise ValueError(f"giay phải là số dương hữu hạn, nhận {s.giay!r}")


class LoiGoi(Exception):
    """Lần gọi mô hình hỏng. tam_thoi: gọi lại có thể được. token: số đã tốn, None là không biết."""
    def __init__(s, chu, tam_thoi=True, token=None): super().__init__(chu); s.tam_thoi, s.token = tam_thoi, token


# stop_reason -> cách xử lý. Có trong tài liệu nhưng không có ở đây thì rơi vào "lạ": dừng và báo.
XU_LY = {
    "tool_use": "chạy tool, trả kết quả",
    "end_turn": "host kiểm; chưa đạt thì trả lỗi cho mô hình làm tiếp",
    "max_tokens": "bỏ phản hồi bị cắt, không chạy tool trong đó, gọi lại với mức gấp đôi",
    "schema_enforcement_failed": "bỏ phản hồi, gọi lại",
    "pause_turn": "gửi lại nguyên phản hồi để mô hình làm tiếp",
    "refusal": "dừng, ghi lý do, không gọi lại",
    "model_context_window_exceeded": "dừng, báo hết ngữ cảnh",
    "stop_sequence": "dừng, báo lỗi: vòng lặp này không đặt stop_sequences",
}


def sai_khuon(p):
    """Phản hồi có dùng được không. Trả câu nói chỗ sai, hoặc None."""
    if not isinstance(p, dict): return "phản hồi không phải một đối tượng"
    if not isinstance(p.get("stop_reason"), (str, type(None))): return "stop_reason không phải chữ"
    for t in ("vao", "ra"):
        if type(p.get(t)) is not int or p[t] < 0: return f"thiếu số token {t}"
    khoi = p.get("content")
    if khoi is None: return None
    if not isinstance(khoi, list) or not all(isinstance(k, dict) and isinstance(k.get("type"), str) for k in khoi): return "content không phải danh sách khối"
    goi = [k for k in khoi if k["type"] == "tool_use"]
    for k in goi:
        if not (isinstance(k.get("id"), str) and isinstance(k.get("name"), str) and isinstance(k.get("input"), dict)): return "khối tool_use thiếu id, name hoặc input"
    return "hai khối tool_use trùng id" if len({k["id"] for k in goi}) < len(goi) else None


def chay(mo_hinh, tool, he, muc_tieu, danh_gia, gh=GioiHan(), ghi=lambda d: None, dong_ho=time.monotonic, ngu=time.sleep):
    """mo_hinh.goi(he, tin, khai, ra, giay) -> {stop_reason, content, vao, ra, [stop_details]}, hoặc ném LoiGoi
    tool.khai: danh sách khai báo; tool.goi(ten, tham_so, giay) -> (chữ, có_lỗi)
    danh_gia(giay) -> (đạt, chữ): host tự kiểm kết quả cuối"""
    tin = [{"role": "user", "content": muc_tieu}]
    dau, luot, tong, chua_ro, ra, cut, boi = dong_ho(), 0, 0, 0, min(gh.ra_moi_luot, gh.ra_toi_da), 0, 1.0
    dai = lambda *x: len(json.dumps(x, ensure_ascii=False).encode(errors="replace")) // 2      # ước lượng token của phần chữ, cố ý hơi dư
    them = dai(he, muc_tieu, tool.khai) + getattr(mo_hinh, "nen", 0)            # token vào của lượt tới. nen: phần bên gọi mô hình tự thêm vào
    lich, hong = [], 0                                                          # hong: số lần gọi hỏng liền nhau; cut: số phản hồi không trọn liền nhau
    con = lambda: gh.giay - (dong_ho() - dau)

    def dung(ket, ly_do, chi_tiet=""):
        k = {"viec": "dung", "ket": ket, "ly_do": ly_do, "chi_tiet": chi_tiet, "luot": luot, "token": tong, "giay": round(dong_ho() - dau, 1), "gioi_han": {"luot": gh.luot, "token": gh.token, "giay": gh.giay}}
        if chua_ro: k["lan_goi_khong_ro_token"] = chua_ro                      # các lần này đã trừ theo mức ước lượng cao nhất
        ghi(k); return k

    while True:
        # Xét giới hạn TRƯỚC mỗi lần gọi, kể cả lần gọi lại
        if luot >= gh.luot: return dung("gioi_han", "het_luot", f"đã dùng {luot}/{gh.luot} lượt")
        if con() <= 0: return dung("gioi_han", "het_gio", f"đã chạy quá {gh.giay} giây")
        uoc = math.ceil((them + ra) * boi)
        if tong + uoc > gh.token: return dung("gioi_han", "het_token", f"đã dùng {tong}, lượt tới cần tới khoảng {uoc}, giới hạn {gh.token}")

        luot += 1; ghi({"viec": "sap_goi", "luot": luot, "uoc": uoc})
        try: p = mo_hinh.goi(he, tin, tool.khai, ra, con())
        except Exception as e:
            if not isinstance(e, LoiGoi): e = LoiGoi(f"lỗi ngoài dự kiến khi gọi mô hình: {type(e).__name__}", tam_thoi=False)
            phi = uoc if e.token is None else e.token; boi = boi if e.token is None else max(boi, phi / (them + ra)); tong += phi; chua_ro += e.token is None; hong += 1      # không rõ đã tốn bao nhiêu thì tính mức cao nhất, không tính là 0
            ghi({"viec": "goi_hong", "luot": luot, "loi": str(e), "tam_thoi": e.tam_thoi, "phi": phi})
            if con() <= 0: return dung("gioi_han", "het_gio", "hết giờ giữa một lần gọi mô hình")
            if not e.tam_thoi or hong > gh.goi_lai: return dung("loi", "goi_hong", str(e))
            ngu(min(2 ** hong, max(con(), 0))); continue

        if sai := sai_khuon(p):
            tong += uoc; chua_ro += 1; ghi({"viec": "goi_hong", "luot": luot, "loi": sai, "tam_thoi": False, "phi": uoc}); return dung("loi", "phan_hoi_sai_khuon", sai)
        sr, khoi = p.get("stop_reason"), p.get("content") or []
        phi = p["vao"] + p["ra"]; boi = max(boi, phi / (them + ra)); mot = p.get("vao_mot"); them = (mot if type(mot) is int and 0 < mot < p["vao"] else p["vao"]) + p["ra"]; tong += phi; hong = 0      # boi: đã có lượt tốn gấp mấy lần ước lượng thì các lượt sau nhân lên chừng đó. vao_mot: cỡ ngữ cảnh của riêng một lần gọi, để không nhân hai lần
        ghi({"viec": "mo_hinh", "luot": luot, "stop_reason": sr, "noi_dung": khoi, "vao": p["vao"], "ra": p["ra"], "phi": phi, "tong_token": tong, "giay": round(dong_ho() - dau, 1)})

        if sr in ("max_tokens", "schema_enforcement_failed"):       # phản hồi không trọn: bỏ, không chạy gì trong đó
            cut += 1
            if cut > gh.goi_lai: return dung("loi", sr, f"{cut} lần liền không ra phản hồi trọn vẹn")
            if sr == "max_tokens":
                if ra >= gh.ra_toi_da: return dung("loi", sr, f"vẫn bị cắt dù đã cho ra tới trần {gh.ra_toi_da} token")
                ra = min(ra * 2, gh.ra_toi_da)
            ghi({"viec": "goi_lai", "vi": sr, "ra_moi_luot": ra}); continue
        cut = 0
        if sr == "refusal": return dung("loi", "refusal", json.dumps(p.get("stop_details"), ensure_ascii=False))
        if sr == "pause_turn" and not khoi: return dung("loi", "pause_turn", "phản hồi tạm dừng nhưng không kèm nội dung, không có gì để gửi lại")
        if sr == "pause_turn": tin.append({"role": "assistant", "content": khoi}); continue
        if sr not in ("tool_use", "end_turn"): return dung("loi", sr if sr in XU_LY else "stop_reason_la", XU_LY.get(sr, f"chưa có cách xử lý cho {sr!r}"))

        goi = [k for k in khoi if k.get("type") == "tool_use"]
        if (sr == "tool_use") != bool(goi): return dung("loi", "phan_hoi_mau_thuan", f"stop_reason {sr} nhưng có {len(goi)} khối tool_use")
        if khoi: tin.append({"role": "assistant", "content": khoi})

        if sr == "end_turn":                                        # mô hình nói xong; host mới là bên quyết định
            if con() <= 0: return dung("gioi_han", "het_gio", "mô hình báo xong nhưng không còn giờ để host kiểm")
            try: dat, chu = danh_gia(con())
            except Exception as e: return dung("loi", "danh_gia_hong", f"bộ kiểm của host hỏng: {type(e).__name__}")
            ghi({"viec": "danh_gia", "luot": luot, "dat": dat, "noi_dung": chu})
            if dat: return dung("xong", "dat", chu)
            nhan = [{"type": "text", "text": "Host kiểm lại, chưa đạt. Làm tiếp.\n" + chu}]; dau_vet = ("end_turn", chu)
        else:
            nhan, dau_vet = [], []
            for k in goi:
                if con() <= 0: return dung("gioi_han", "het_gio", f"hết giờ trước khi chạy {k['name']}")
                try: chu, loi = tool.goi(k["name"], k["input"], con())
                except Exception as e: chu, loi = f"Tool hỏng: {type(e).__name__}. Không chắc đã đổi gì chưa, hãy kiểm lại trước khi làm tiếp.", True      # chỉ nêu loại lỗi: câu lỗi có thể chứa đường dẫn hay khóa
                nhan.append({"type": "tool_result", "tool_use_id": k["id"], "content": chu, **({"is_error": True} if loi else {})}); dau_vet.append((k["name"], json.dumps(k["input"], sort_keys=True), chu))
                ghi({"viec": "tool", "luot": luot, "ten": k["name"], "tham_so": k["input"], "loi": loi, "ket_qua": chu})
        tin.append({"role": "user", "content": nhan})
        them += dai(nhan)
        lich = [*lich, dau_vet][-4 * gh.lap:]                       # chu kỳ 1: lặp y một lệnh. Chu kỳ 2 tới 4: đảo qua đảo lại, như sửa A, chạy CI, sửa về B, chạy CI
        for ky in range(1, 5):
            duoi = lich[-ky * gh.lap:]
            if len(duoi) == ky * gh.lap and all(x == duoi[i % ky] for i, x in enumerate(duoi)): return dung("gioi_han", "lap_lai", f"{gh.lap} lượt liền cùng một lệnh, cùng một kết quả" if ky == 1 else f"đảo qua đảo lại: {ky} bước y hệt nhau, {gh.lap} vòng liền")

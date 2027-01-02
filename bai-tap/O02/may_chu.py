"""Máy chủ nội bộ của xưởng, chạy HTTP thật trên máy này: phát log từng hệ và nhận phiếu sự cố. Gây lỗi theo kịch bản.
GET /log/<hệ>    nội dung log, kèm X-SHA256          POST /phieu    tạo phiếu; có Idempotency-Key thì cùng khóa chỉ ra một phiếu"""
import hashlib, json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
LOG = Path(__file__).resolve().parent.parent / "O01/he-thong"


class MayChu:
    """kich_ban = {"/log/tieng": ["503", "429:1", "treo:5", "nho-giot:8", "cut", "sai-bam", "ngat", "403", "mat-loi", "luon:503"]}: mỗi lần gọi lấy một lỗi, hết thì chạy bình thường."""
    def __init__(s, kich_ban=None, goc=LOG): s.goc = Path(goc); s.kb, s.phieu, s.khoa_phieu, s.nhat_ky, s.khoa = {k: list(v) for k, v in (kich_ban or {}).items()}, [], {}, [], threading.Lock()
    def loi(s, duong):
        with s.khoa:
            ds = s.kb.get(duong) or [None]
            return ds[0].removeprefix("luon:") if ds[0] and ds[0].startswith("luon:") else ds.pop(0)
    def tao(s, khoa, than):
        with s.khoa:
            if khoa and khoa in s.khoa_phieu:
                cu = s.khoa_phieu[khoa]; return (200, {"so": cu["so"], "da_co": True}) if cu["than"] == than else (409, {"loi": "khóa này đã dùng cho một phiếu khác nội dung"})
            p = {"so": len(s.phieu) + 1, "than": than}; s.phieu.append(p)
            if khoa: s.khoa_phieu[khoa] = p
            return 201, {"so": p["so"], "da_co": False}

    def __enter__(s):
        chu = s
        class X(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def gui(self, ma, than, dau=(), cat=False):
                self.send_response(ma); [self.send_header(*d) for d in dau]; self.send_header("Content-Length", str(len(than))); self.end_headers(); self.wfile.write(than[:len(than) // 2] if cat else than); self.close_connection = True
            def xu(self):
                n = int(self.headers.get("Content-Length") or 0); vao = self.rfile.read(n); l = chu.loi(self.path); kq = None
                if self.command == "POST" and l in (None, "mat-loi"): kq = chu.tao(self.headers.get("Idempotency-Key"), json.loads(vao))
                chu.nhat_ky.append({"goi": f"{self.command} {self.path}", "gay_loi": l, "phieu": kq and kq[1]})
                if l in ("ngat", "mat-loi"): self.close_connection = True; return      # đóng nối, không trả lời gì
                if l and l.startswith("treo:"): time.sleep(float(l[5:])); self.close_connection = True; return
                if l and l.startswith("429"): return self.gui(429, b"{}", [("Retry-After", l[4:] or "1")])
                if l and l.isdigit(): return self.gui(int(l), b"{}")
                if kq: return self.gui(kq[0], json.dumps(kq[1]).encode())
                p = chu.goc / self.path.removeprefix("/log/") / "log.txt"
                if not self.path.startswith("/log/") or ".." in self.path or not p.is_file(): return self.gui(404, b"{}")
                b = p.read_bytes()
                if l and l.startswith("nho-giot:"):      # mỗi .3 giây một byte
                    self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers()
                    for i in range(int(float(l[9:]) / .3)): self.wfile.write(b[i:i + 1]); self.wfile.flush(); time.sleep(.3)
                    self.close_connection = True; return
                self.gui(200, b, [("X-SHA256", hashlib.sha256(b if l != "sai-bam" else b"khac").hexdigest())], cat=l == "cut")
            do_GET = do_POST = xu
        s.may = ThreadingHTTPServer(("127.0.0.1", 0), X); s.may.daemon_threads = True; s.url = f"http://127.0.0.1:{s.may.server_port}"; threading.Thread(target=s.may.serve_forever, daemon=True).start(); return s
    def __exit__(s, *a): s.may.shutdown(); s.may.server_close()

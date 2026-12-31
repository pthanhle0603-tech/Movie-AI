"""Chạy một chương trình với hạn giờ giữ được thật: hết giờ thì tắt cả cây tiến trình.
subprocess.run(timeout=...) chỉ tắt tiến trình đầu rồi ngồi chờ ống dẫn đóng; tiến trình con còn sống thì chờ mãi. Ở đây đầu ra đi vào tệp nên không có ống nào để chờ."""
import os, signal, subprocess, tempfile


def tat_cay(p):
    if os.name == "nt": subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
    else:
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
    p.kill(); p.wait(5)


def chay_han_gio(lenh, giay, vao="", **kw):
    """-> (mã thoát, stdout, stderr). Quá giờ thì ném subprocess.TimeoutExpired: lúc đó cả cây tiến trình đã tắt, phần đã in nằm trong .output."""
    with tempfile.TemporaryFile() as fv, tempfile.TemporaryFile() as fr, tempfile.TemporaryFile() as fl:
        fv.write(vao.encode("utf-8")); fv.seek(0); p = subprocess.Popen(lenh, stdin=fv, stdout=fr, stderr=fl, start_new_session=os.name != "nt", **kw)
        doc = lambda f: (f.seek(0), f.read().decode("utf-8", "replace").replace("\r\n", "\n"))[1]
        try: ma = p.wait(giay)
        except subprocess.TimeoutExpired as e: tat_cay(p); e.output = doc(fr); raise
        except BaseException: tat_cay(p); raise
        return ma, doc(fr), doc(fl)

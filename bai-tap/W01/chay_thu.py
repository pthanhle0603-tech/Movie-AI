"""Chạy một tệp test với mã trong một thư mục, in kết quả từng ca dạng JSON.  python chay_thu.py <thư mục mã> <tệp test>"""
import importlib.util, json, sys, unittest
sys.path.insert(0, sys.argv[1]); s = importlib.util.spec_from_file_location("test_phieu", sys.argv[2]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
kq = []


class Ghi(unittest.TestResult):
    def _g(s, t, ket, e=None): kq.append({"ca": t.id().rsplit("_", 1)[1], "ket": ket, "vi": f"{e[0].__name__}: {e[1]}"[:400] if e else ""})
    def addSuccess(s, t): s._g(t, "dat")
    def addFailure(s, t, e): s._g(t, "sai", e)
    def addError(s, t, e): s._g(t, "loi", e)


unittest.defaultTestLoader.loadTestsFromModule(m).run(Ghi()); print(json.dumps(kq, ensure_ascii=False))

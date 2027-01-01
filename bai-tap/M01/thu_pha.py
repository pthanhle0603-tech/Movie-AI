"""Gỡ từng chốt trong một bản chép rồi chạy lại đúng nhóm bài thử: gỡ chốt mà bài thử vẫn xanh thì chốt đó chưa được thử."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parent; S, K = "song_song.py", "kiem.py"
PHA = [("PhanCong", S, "if trung := ", "if False and (trung := ", ' if ds.count(t) > 1}):', ' if ds.count(t) > 1})):'), ("PhanCong", S, '.casefold()      # Windows', '      # Windows'), ("PhanCong", S, 'if not re.fullmatch(r"[\\w-]+(/', 'if False and not re.fullmatch(r"[\\w-]+(/'), ("PhanCong", S, "if not 2 <= len(p) <= 4", "if not 2 <= len(p)"), ("PhanCong", S, "if not 2 <= len(p) <= 4", "if not len(p) <= 4"), ("PhanCong", S, 'if not re.fullmatch(r"[a-z0-9]+(', 'if False and not re.fullmatch(r"[a-z0-9]+('), ("PhanCong", S, ' + [pc["gop"] if "gop" in pc else "m01/gop"]', ""),
       ("Chay", S, "ThreadPoolExecutor(len(p)) as ex: viec", "ThreadPoolExecutor(1) as ex: viec"), ("Chay", S, "rao.wait(CHO_NHAU)", "None"), ("Chay", S, "elif ngoai :=", "elif False and (ngoai :=", "if t not in duoc]:", "if t not in duoc]):"), ("Chay", S, '"--ignored=matching", ', ""), ("Chay", S, 'elif git(cho, "rev-parse", "HEAD") != goc:', "elif False:"), ("Chay", S, "if not all(d for d, _ in kq): r", "if False: r"), ("Chay", S, 'if r["ly_do"] != "xong":', "if False:"), ("Chay", S, "except Exception as e: r.update", "except KeyError as e: r.update"), ("Chay", S, "not git(kho, \"rev-parse\", \"-q\", \"--verify\", f\"refs/heads/{b}\", sai_duoc=True).returncode]: raise", "False]: raise"), ("Chay", S, 'git(cho, "sparse-checkout", "set", "--no-cone", f"/{du_an}/"); ', ""), ("Chay", S, 'if not k.startswith("GIT_")}', "}"),
       ("Gop", S, "if (k := chuan(t)) in chu: raise", "if (k := chuan(t)) in chu and False: raise"), ("Gop", S, "if (k := chuan(t)) in chu", "if (k := t) in chu"), ("Gop", S, 'if thay[vai] != [dung := f"{pc[\'du_an\']}/{x[\'tep\']}"]:', 'dung = ""\n        if False:'), ("Gop", S, 'if git(kho, "merge-base", goc, b) != goc:', "if False:"), ("Gop", S, 'if int(git(kho, "rev-list", "--count", f"{goc}..{b}")) != 1:', "if False:"), ("Gop", S, "if xau := [c for d, c in kq.values() if not d]:", "if xau := []:"), ("Gop", S, 'git(kho, "branch", "-D", "m01/gop"); raise', "raise"), ("Gop", S, 'if not git(kho, "rev-parse", "-q", "--verify", "refs/heads/m01/gop", sai_duoc=True).returncode:', "if False:"),
       ("BaiKiem", K, 'if "doctest:" in k:', "if False:"), ("BaiKiem", K, "if not vd: return", "if False: return"), ("BaiKiem", K, 'if e := soat_ma("\\n".join(v.source', 'if None and soat_ma("\\n".join(v.source'), ("BaiKiem", K, "if e := soat_ma(chu, PHEP)", "if e := None"), ("BaiKiem", K, 'for i, (_, hong, chu) in enumerate(kq, 1) if hong]', 'for i, (_, hong, chu) in enumerate(kq, 1) if False]'), ("BaiKiem", K, "if ts != ham[khoa]:", "if False:"), ("BaiKiem", K, 'if (a, b) not in thay]', "if False]"), ("BaiKiem", K, "if khoa not in ham:", "if False:"), ("BaiKiem", K, 'return loi or chay_vi_du(goc, [k for l, k in khoi if l in ("python", "py", "pycon") or ">>>" in k])', 'return loi or chay_vi_du(goc, [k for l, k in khoi if l in ("python", "py", "pycon")])'), ("BaiKiem", K, 'lambda m: re.sub("^#", "\\0#", m.group(), flags=re.M)', "lambda m: m.group()"), ("BaiKiem", K, 're.sub(r"(?m)^    Traceback .*\\\\n(?:     .*\\\\n)+", "", "".join(chu))', '"".join(chu)'), ("BaiKiem", K, "if (m.group(3), m.group(4)) not in ham:", "if False:"), ("BaiKiem", K, 'if not re.search(r"^\\**Nên:', 'if False and not re.search(r"^\\**Nên:'), ("BaiKiem", K, 'if not any(re.search(rf"\\b{m.group(4)}\\(", k)', 'if False and not any(re.search(rf"\\b{m.group(4)}\\(", k)'),
       ("Cham", "cham.py", "if not kiem(goc, vai, tep)[0]: return", "if False: return")]

# phép phá nào đã biết bài thử canh nó thì chỉ chạy bài đó; còn lại chạy cả nhóm
NHAM = {"ThreadPoolExecutor(len(p)) as ex: viec": "Chay.test_mot_phien_hong_khong_keo_theo", "rao.wait(CHO_NHAU)": "Chay.test_cho_nhau_co_han", "elif ngoai :=": "Chay.test_sua_ma", '"--ignored=matching", ': "Chay.test_tep_bi_gitignore_giau", 'elif git(cho, "rev-parse", "HEAD") != goc:': "Chay.test_tu_commit", "if not all(d for d, _ in kq): r": "Chay.test_viet_chua_dat Chay.test_khong_viet_gi", 'if r["ly_do"] != "xong":': "Chay.test_het_gio",
        "except Exception as e: r.update": "Chay.test_mot_phien_hong_khong_keo_theo", 'git(cho, "sparse-checkout", "set", "--no-cone", f"/{du_an}/"); ': "Chay.test_khong_thay_nhau", 'if not k.startswith("GIT_")}': "Chay.test_bien_moi_truong_git", "if (k := chuan(t)) in chu: raise": "Gop.test_hai_branch_cung_sua_mot_tep", "if (k := chuan(t)) in chu": "Gop.test_khac_hoa_thuong"}


def mot(x):
    nhom, tep, *doi = x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for b in ("A01", "M01"): shutil.copytree(O.parent / b, Path(d, "k/bai-tap", b), ignore=shutil.ignore_patterns("__pycache__", "nhat-ky", "truoc-khi-va"))
        p = Path(d, "k/bai-tap/M01", tep); s = p.read_text(encoding="utf-8")
        for cu, moi in zip(doi[::2], doi[1::2]):
            if cu not in s: return x, "không thấy chỗ gỡ"
            s = s.replace(cu, moi, 1)
        p.write_text(s, encoding="utf-8", newline="\n"); r = subprocess.run([sys.executable, "-X", "utf8", "-B", "thu.py", *(NHAM.get(doi[0], nhom).split()), "-f"], cwd=p.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=100)
    if "SyntaxError" in r.stderr and "bai-tap" in r.stderr.split("SyntaxError")[0][-400:]: return x, "bản gỡ sai cú pháp"
    return x, "bắt được" if r.returncode and "Ran " in r.stderr else "LỌT" if not r.returncode else "không chạy được"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(8) as ex: kq = list(ex.map(mot, PHA))
    for x, k in kq:
        if k != "bắt được": print(k, x[0], x[2][:90])
    print(f"{sum(k == 'bắt được' for _, k in kq)}/{len(PHA)} chốt bị gỡ thì bài thử đỏ"); sys.exit(any(k != "bắt được" for _, k in kq))

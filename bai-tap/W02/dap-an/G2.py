import re


def che_khoa(dong):
    return re.sub(r"(khoa|mat_khau)=\S*", r"\1=***", dong, flags=re.I)


def cuoi_log(dong, n):
    return dong[-n:] if n else []

import re


def che_khoa(dong):
    return re.sub(r"(khoa|mat_khau)=\S+", r"\1=***", dong)


def cuoi_log(dong, n):
    return dong[-n:]

"""Ghép giọng đọc."""
MAU = 48000


def do_dai(so_mau, tan_so=MAU):
    return so_mau / tan_so


def noi(tep):
    dau, ra = 0.0, []
    for ten, so_mau, tan_so in tep:
        ra.append((ten, round(dau, 2)))
        dau += do_dai(so_mau)
    return ra

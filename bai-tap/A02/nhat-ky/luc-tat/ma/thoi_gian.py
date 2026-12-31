def moc_srt(giay):
    ms = round(giay * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def moc_vtt(giay):
    ms = round(giay * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def giay_tu_moc(moc):
    gio, phut, giay = moc.strip().replace(',', '.').split(':')
    return round(int(gio) * 3600 + int(phut) * 60 + float(giay), 3)

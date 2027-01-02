def o_csv(chu):
    if chu[:1] in ("=", "+", "-", "@"): chu = "'" + chu
    if any(x in chu for x in ',"\n\r'): chu = '"' + chu.replace('"', '""') + '"'
    return chu


def hang_csv(o):
    return ",".join(o_csv(x) for x in o)

def duoc_tai(url, mien):
    if not url.startswith("https://"): return False
    may = url[len("https://"):].split("/")[0]
    return may.endswith(mien)


def ten_tu_url(url):
    return url.split("?")[0].rsplit("/", 1)[-1]

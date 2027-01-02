def duoc_tai(url, mien):
    if not url.lower().startswith("https://"): return False
    import urllib.parse
    may = (urllib.parse.urlsplit(url).hostname or "").lower(); mien = mien.lower()
    return may == mien or may.endswith("." + mien)


def ten_tu_url(url):
    import urllib.parse
    return urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]

import html


def the_loi(chu):
    return f"<p>{html.escape(chu, quote=True)}</p>"


def dem_tu(chu):
    return len(chu.split())

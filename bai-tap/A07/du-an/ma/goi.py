"""Đóng gói cho từng nền tảng."""
NEN_TANG = {"youtube": 60, "tiktok": 90, "facebook": 90}


def dung_luong(nen_tang, mb):
    return mb <= NEN_TANG[nen_tang] * 10


def ten_goi(tap, nen_tang):
    return f"{tap}-{nen_tang}.zip"

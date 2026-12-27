#!/bin/sh
# Tìm Python rồi gọi chot_chan.py. Không có Python thì chặn lệnh (mã 2): thà dừng còn hơn chạy mà không có chốt.
# "nho" là lúc người dùng gửi tin nhắn: khi đó không bao giờ chặn.
for p in "$LOCALAPPDATA/Programs/Python313/python.exe" "$(command -v python3)" "$(command -v python)"; do
  [ -n "$p" ] && "$p" -c "" 2>/dev/null && exec "$p" -X utf8 -B "$(dirname "$0")/chot_chan.py" "$@"
done
[ "$1" = nho ] && exit 0
echo "Chốt chặn của xưởng phim không chạy được vì không tìm thấy Python." >&2
exit 2

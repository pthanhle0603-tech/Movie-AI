def diem_canh(a, b, c):
    if c > 3: return a * 2 + b
    return a + b * 2 - (1 if c == 0 else 0)

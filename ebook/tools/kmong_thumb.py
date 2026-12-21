#!/usr/bin/env python3
"""크몽 메인이미지(썸네일) — 652×488(4:3) PNG, 유색 배경, 글·표지는 사방 50px 안쪽.
크몽 '메인이미지 제작, 등록 가이드'(posts/752): 워터마크·가격 혜택·최고/최대/1위 같은 표현·외부 연락처 금지.
사용: python3 tools/kmong_thumb.py   → publish/kmong/<번호>_<제목>/메인이미지_652x488.png
"""
import importlib, pathlib, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from kmong import BOOKS, OUT

W, H, PAD = 652, 488, 50
SCALE = 2                                  # 2배로 그린 뒤 줄여 글자를 매끈하게
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
DEFAULT = {"navy": "#163B4E", "accent": "#C0894B"}
TITLE_LINES = {   # 제목은 뜻이 끊기지 않는 자리에서 나눈다
    "1": ["나는 AI에게", "종목을 묻지 않았다"],
    "2": ["그 매매법,", "정말 통했을까"],
    "3": ["질문이 바뀌면", "경제가 보인다"],
    "4": ["호재일까,", "함정일까"],
    "5": ["매수 의견만", "있는 나라"],
    "6": ["말하기 전에", "AI와 한 번"],
}


def font(weight, px):
    return ImageFont.truetype(FONT.format(weight), px * SCALE, index=1)   # index 1 = KR


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split(" "):
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=fnt) <= width * SCALE:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def mix(hex1, hex2, t):
    a = [int(hex1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex2[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def make(num):
    mod, fname, _ = BOOKS[num]
    C = importlib.import_module(mod)
    th = {**DEFAULT, **(getattr(C, "THEME", None) or {})}
    bg = th["navy"]
    im = Image.new("RGB", (W * SCALE, H * SCALE), bg)
    d = ImageDraw.Draw(im)

    # 표지: 오른쪽, 위아래 50px 안쪽
    cov = Image.open(ROOT / "build" / "img" / C.COVER).convert("RGB")
    ch = (H - 2 * PAD) * SCALE
    cw = round(cov.width * ch / cov.height)
    cov = cov.resize((cw, ch), Image.LANCZOS)
    cx, cy = (W - PAD) * SCALE - cw, PAD * SCALE
    sh = Image.new("RGBA", (cw + 60, ch + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((30, 36, 30 + cw, 36 + ch), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.paste(sh, (cx - 30, cy - 30), sh)
    im.paste(cov, (cx, cy))

    # 글: 왼쪽 칸
    tw = (cx / SCALE) - PAD - 28
    x, y = PAD * SCALE, PAD * SCALE
    label = f"호차차의 AI 읽기 {'①②③④⑤⑥'[int(num) - 1]}"
    d.text((x, y), label, font=font("Bold", 14), fill=mix(th["accent"], "#FFFFFF", 0.35))
    y += 34 * SCALE
    lines = TITLE_LINES[num]
    size = 36
    while max(d.textlength(l, font=font("Bold", size)) for l in lines) > tw * SCALE:
        size -= 1
    ft = font("Bold", size)
    for ln in lines:
        d.text((x, y), ln, font=ft, fill="#FFFFFF")
        y += round(size * 1.36) * SCALE
    y += 8 * SCALE
    d.rectangle((x, y, x + 36 * SCALE, y + 3 * SCALE), fill=th["accent"])
    y += 20 * SCALE
    fs = font("Medium", 16)
    sub = C.SUBTITLE.replace(" — ", ", ")
    for ln in wrap(d, sub, fs, tw):
        d.text((x, y), ln, font=fs, fill=mix(bg, "#FFFFFF", 0.82))
        y += 26 * SCALE
    fa = font("Medium", 14)
    d.text((x, (H - PAD - 18) * SCALE), "호차차 지음 · 전자책 PDF", font=fa, fill=mix(bg, "#FFFFFF", 0.6))
    assert y < (H - PAD - 30) * SCALE, f"{num}: 글이 아래 여백을 넘음"

    dest = next(OUT.glob(f"{num}_*"))
    out = dest / "메인이미지_652x488.png"
    im.resize((W, H), Image.LANCZOS).save(out)
    print(out)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(BOOKS):
        make(n)

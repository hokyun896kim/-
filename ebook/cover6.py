# -*- coding: utf-8 -*-
"""
6권 『AI 오답노트』 표지.
방향 5줄(design.md): 제품=AI가 틀린 실제 기록 26건 / 성격=솔직한·꼼꼼한·담백한 / 세계=학교 오답노트(모눈 종이·빨간 펜·연필)
                    / 결정적 장면=AI 답변 위에 그은 빨간 줄과 고쳐 쓴 숫자 / 시그니처=빨간 펜 취소선 + 손글씨 정정 숫자 하나.
①~⑤권과 겹치지 않게: 모눈 종이(연파랑 격자) + 연필 먹색 + 채점 빨강. 강조색은 빨간 펜 하나.
그림 속 문장은 9장 실제 기록(5권 검토 AI: "증가율은 약 53.8%이고, 54%를 넘지 않습니다" → 표의 원 숫자 1,200→1,850 = +54.2%).
필수 글자: 제목·저자명·출판사명(유페이퍼)·시리즈. 산출: build/img/book6_cover.png (1240×1835), _2x
손글씨: 나눔손글씨 펜(OFL, apt fonts-nanum-extra)
"""
import pathlib, cairosvg
from PIL import Image, ImageChops, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
IMG = ROOT / "build" / "img"; IMG.mkdir(parents=True, exist_ok=True)
W, H = 2480, 3670
SANS, SERIF, PEN = "Noto Sans CJK KR", "Noto Serif CJK KR", "Nanum Pen Script"
PAPER, GRID, GRID2, INK, GREY, RED = "#FBFAF4", "#DCE6EC", "#C5D4DE", "#1F2328", "#6B6F76", "#D21F2D"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SERIFB = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

def T(x, y, s, size, fill=INK, w=700, anchor="start", font=SANS, ls=0, op=1, rot=None):
    tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" opacity="{op}"{tr}>{s}</text>')

def tw(s, size, path=BOLD):
    return ImageFont.truetype(path, size, index=1).getlength(s)

def pen_line(x0, y0, x1, y1, sw=14):
    """손으로 그은 듯한 빨간 줄: 살짝 휘고 끝이 가늘다."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 10
    return (f'<path d="M{x0} {y0} Q{mx} {my} {x1} {y1}" stroke="{RED}" stroke-width="{sw}" fill="none" '
            f'stroke-linecap="round" opacity=".92"/>')

def build():
    b = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']
    # 모눈(5mm 느낌): 가는 선 + 다섯 칸마다 조금 진한 선
    for i, x in enumerate(range(0, W, 62)):
        b.append(f'<path d="M{x} 0 V{H}" stroke="{GRID2 if i % 5 == 0 else GRID}" stroke-width="{3 if i % 5 == 0 else 2}"/>')
    for i, y in enumerate(range(0, H, 62)):
        b.append(f'<path d="M0 {y} H{W}" stroke="{GRID2 if i % 5 == 0 else GRID}" stroke-width="{3 if i % 5 == 0 else 2}"/>')
    # 오답노트 왼쪽 여백선(빨간 세로줄 대신 연필 회색 — 빨강은 펜 하나만)
    b.append(f'<path d="M150 0 V{H}" stroke="{GREY}" stroke-width="3" opacity=".35"/>')

    # 머리글
    b.append(T(220, 210, "오답노트 · No. 06", 46, INK, 700, ls=4))
    b.append(T(2300, 210, "호차차의 AI 읽기 ⑥", 44, GREY, 700, "end"))
    b.append(f'<path d="M220 260 H2300" stroke="{INK}" stroke-width="4"/>')

    # 제목(명조, 왼쪽 정렬)
    b.append(T(210, 720, "AI", 380, INK, 700, font=SERIF, ls=-6))
    b.append(T(210, 1100, "오답노트", 380, INK, 700, font=SERIF, ls=-14))
    b.append(T(222, 1290, "다섯 권을 만들며 AI가 틀린 순간과", 66, INK, 500))
    b.append(T(222, 1385, "그걸 잡아낸 방법", 66, INK, 500))

    # ── 그림: AI 답변 카드 위의 빨간 펜 채점
    cx, cy, cw, ch = 300, 1680, 1880, 1100
    b.append(f'<rect x="{cx+16}" y="{cy+16}" width="{cw}" height="{ch}" fill="{GRID2}"/>')        # 종이 두께(평면 오프셋)
    b.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/>')
    b.append(f'<rect x="{cx+70}" y="{cy+70}" width="96" height="96" fill="{INK}"/>')
    b.append(T(cx + 118, cy + 136, "AI", 48, "#FFFFFF", 700, "middle"))
    b.append(T(cx + 200, cy + 136, "원고 검토 의견", 50, GREY, 500))
    b.append(T(cx + 90, cy + 290, "영업이익 증가율은", 92, INK, 500))
    s1 = "53.8%"; x1 = cx + 90; y1 = cy + 660
    b.append(T(x1, y1, "약", 92, INK, 500)); xa = x1 + tw("약 ", 92)
    b.append(T(xa, y1, s1, 120, INK, 700)); w1 = tw(s1, 120)
    b.append(T(xa + w1 + 10, y1, "이고,", 92, INK, 500))
    b.append(pen_line(xa - 16, y1 - 38, xa + w1 + 12, y1 - 50, 16))                            # 취소선
    b.append(T(xa + 10, y1 - 140, "54.2%", 190, RED, 400, font=PEN, rot=-4))                # 손글씨 정정
    b.append(T(xa + w1 + 330, y1 - 30, "← 1,200 → 1,850", 116, RED, 400, font=PEN, rot=-3))
    b.append(T(cx + 90, cy + 840, "54%를 넘지 않습니다.", 92, INK, 500))
    b.append(T(cx + 90, cy + 990, "실제 기록: 5권 원고 검토 중 AI 의견 (2026. 11. 25)", 40, GREY, 500))

    # ── 아래: 저자·출판사·스티커(빨간 펜 테두리)
    b.append(f'<path d="M220 3330 H2300" stroke="{INK}" stroke-width="4"/>')
    b.append(T(220, 3480, "호차차 지음", 72, INK, 700))
    aw = tw("호차차 지음", 72)
    b.append(f'<path d="M{220+aw+40} 3426 V3486" stroke="{GREY}" stroke-width="4"/>')
    b.append(T(220 + aw + 80, 3480, "유페이퍼", 52, GREY, 700, ls=4))
    st = "실제 오답 26건"; sw = tw(st, 48) + 90
    b.append(f'<rect x="{2300-sw}" y="3398" width="{sw}" height="112" fill="#FFFFFF" stroke="{RED}" stroke-width="6"/>')
    b.append(T(2300 - sw / 2, 3474, st, 48, RED, 700, "middle"))

    # 유페이퍼 검수: 밝은 가장자리는 테두리선
    b.append(f'<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="none" stroke="{INK}" stroke-width="12"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(b)}</svg>'
    big = IMG / "book6_cover_2x.png"
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(big), output_width=W, output_height=H)
    im = Image.open(big).convert("RGB")                      # 옅은 종이 질감
    noise = Image.effect_noise((W, H), 14).convert("RGB")
    im = ImageChops.blend(im, ImageChops.multiply(im, noise.point(lambda v: 225 + v * 30 // 255)), 0.25)
    im.save(big)
    out = IMG / "book6_cover.png"
    im.resize((1240, 1835), Image.LANCZOS).save(out)
    return out

if __name__ == "__main__":
    print(build())

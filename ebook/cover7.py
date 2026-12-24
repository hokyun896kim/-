# -*- coding: utf-8 -*-
"""
7번 작업(시리즈 ⑥) 『말하기 전에 AI와 한 번』 표지.
방향 5줄(design.md): 제품=어려운 대화를 AI 상대역과 미리 연습하는 법 / 성격=차분한·실전적인·따뜻한
                    / 세계=연극 리허설(대본지·무대 바닥 위치 테이프·큐카드)
                    / 결정적 장면=상대역 대사 한 줄 아래, 아직 비어 있는 내 대사 칸
                    / 시그니처=대본 한 장: “상대역” 대사에 그은 밑줄 + 비워 둔 “나” 칸.
①~⑥권(검정·금, 먹색·금, 크림·주황, 흰 종이·노랑, 검푸른·빨강, 모눈·빨간 펜)과 겹치지 않게:
대본지 아이보리 + 무대 바닥 짙은 청록, 강조는 바닥의 살구색 X 테이프 하나.
구도도 앞 책들(위 제목·아래 저자 한 줄)과 다르게: 위는 대본 한 장, 아래는 무대 바닥 위의 제목.
상대역 대사는 실제 연습 기록 plans/book7_연습기록/02_재택요청_카드.md ‘상대역 3’ 첫 두 문장 그대로.
필수 글자: 제목·부제·저자명·AI 활용 표시·출판사명(작가와)·시리즈. 산출: build/img/book7_cover.png (1240×1835), _2x
"""
import pathlib, cairosvg
from PIL import Image, ImageChops, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
IMG = ROOT / "build" / "img"; IMG.mkdir(parents=True, exist_ok=True)
W, H = 2480, 3670
SANS, SERIF = "Noto Sans CJK KR", "Noto Serif CJK KR"
PAPER, RULE = "#F5EFE0", "#E3D9C3"                  # 대본지 아이보리, 옅은 괘선
TEAL, TEAL2, FLOOR_LINE = "#123F42", "#2E5F61", "#1A4A4D"   # 짙은 청록(글자·바닥), 보조 청록, 바닥 널 이음
GREY = "#6A6457"                                      # 연필 회색(아이보리 위 5.2:1)
IVORY, IVORY2 = "#F5EFE0", "#C9D9D5"                 # 바닥 위 글자(청록 위 12:1 / 8:1)
APRICOT, APRICOT_D = "#EE9C72", "#D9845A"            # 위치 테이프(강조는 이것 하나)
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SERIFM = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc"
REC = ROOT / "plans" / "book7_연습기록" / "02_재택요청_카드.md"
LINE1, LINE2 = "취지는 아는데…", "월요일은 안 돼요."      # 상대역 3의 첫 두 문장

def T(x, y, s, size, fill=TEAL, w=700, anchor="start", font=SANS, ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')

def tw(s, size, path=BOLD, index=1):
    return ImageFont.truetype(path, size, index=index).getlength(s)

def tape(cx, cy, length, width, angle):
    """천 테이프 한 조각: 평평한 색, 양 끝은 손으로 찢은 듯 살짝 들쭉날쭉."""
    h, w2 = length / 2, width / 2
    j = [0, 9, -6, 7, -4, 0]                         # 찢긴 끝의 들쭉날쭉(고정값)
    right = " ".join(f"L{h - j[(i + 2) % 6]:.0f} {-w2 + i * width / 5:.0f}" for i in range(6))   # 위→아래
    left = " ".join(f"L{-h + j[i % 6]:.0f} {w2 - i * width / 5:.0f}" for i in range(6))         # 아래→위
    d = f"M{-h:.0f} {-w2:.0f} {right} {left} Z"
    return (f'<g transform="translate({cx} {cy}) rotate({angle})"><path d="{d}" fill="{APRICOT}"/>'
            f'<path d="M{-h+18} {-w2+14} H{h-18}" stroke="{APRICOT_D}" stroke-width="3" opacity=".55"/></g>')

def build():
    rec = REC.read_text(encoding="utf-8")
    assert f"{LINE1} {LINE2}" in rec, "표지 상대역 대사가 연습 기록 원문과 다릅니다"

    PAGE_B = 2020                                     # 대본지 아래 끝(그 아래는 무대 바닥)
    b = [f'<rect width="{W}" height="{H}" fill="{TEAL}"/>']
    # 무대 바닥: 널 이음 선(같은 청록 계열 평면 선, 그라데이션 없음)
    for x in range(-200, W + 400, 300):
        b.append(f'<path d="M{x} {PAGE_B} L{x - 160} {H}" stroke="{FLOOR_LINE}" stroke-width="6"/>')
    # 대본지 한 장
    b.append(f'<rect x="0" y="0" width="{W}" height="{PAGE_B}" fill="{PAPER}"/>')
    # 대본 펀치 구멍: 구멍 너머로 바닥 청록이 보인다
    for y in (420, 1010, 1600):
        b.append(f'<circle cx="128" cy="{y}" r="34" fill="{TEAL}"/>')
    b.append(f'<path d="M232 0 V{PAGE_B}" stroke="{RULE}" stroke-width="4"/>')        # 대본 왼쪽 여백선

    # 머리글(대본 쪽머리처럼)
    b.append(T(320, 220, "연습 대본", 46, TEAL, 700, ls=2))
    b.append(T(2260, 220, "호차차의 AI 읽기 ⑥", 44, GREY, 500, "end"))
    b.append(f'<path d="M320 272 H2260" stroke="{TEAL}" stroke-width="4"/>')
    b.append(T(320, 410, "장면 — 팀장에게 재택근무를 요청하는 자리", 50, GREY, 500))

    # 상대역 대사
    NX, DX = 320, 760                                 # 인물 이름 칸, 대사 칸
    b.append(T(NX, 690, "상대역", 64, TEAL, 700, ls=2))
    b.append(T(DX, 690, f"“{LINE1}", 112, TEAL, 500, font=SERIF))
    b.append(T(DX, 870, f"{LINE2}”", 112, TEAL, 500, font=SERIF))
    uw = tw(LINE2, 112, SERIFM, 1)
    b.append(f'<path d="M{DX - 6} 908 Q{DX + uw / 2} 920 {DX + uw + 8} 902" stroke="{TEAL2}" '
             f'stroke-width="9" fill="none" stroke-linecap="round"/>')               # 연필 밑줄

    # 내 대사: 비워 둔 칸 두 줄(연습할 자리)
    b.append(T(NX, 1160, "나", 64, TEAL, 700))
    for y in (1172, 1352):
        b.append(f'<path d="M{DX} {y} H2260" stroke="{TEAL}" stroke-width="5"/>')
    b.append(T(DX, 1440, "(여기에 내 첫 문장)", 46, GREY, 500))

    # 대본 괘선(아래쪽 빈 줄)과 출처 메모
    for y in (1620,):
        b.append(f'<path d="M{DX} {y} H2260" stroke="{RULE}" stroke-width="4"/>')
    b.append(T(320, 1880, "상대역 대사: Claude와 실제로 주고받은 연습 기록에서 (2026. 12. 7)", 40, GREY, 500))

    # ── 무대 바닥: 위치 테이프 X + 제목
    b.append(tape(1990, 2610, 470, 92, 38))
    b.append(tape(1990, 2610, 470, 92, -38))
    b.append(T(300, 2480, "말하기 전에", 270, IVORY, 700, ls=-6))
    b.append(T(300, 2790, "AI와 한 번", 270, IVORY, 700, ls=-6))
    b.append(T(306, 2990, "연봉 협상부터 전세 조건, 거절과 사과까지", 64, IVORY2, 500))
    b.append(T(306, 3086, "어려운 대화를 AI와 미리 연습하는 법", 64, IVORY2, 500))
    b.append(f'<path d="M300 3330 H2180" stroke="{IVORY2}" stroke-width="3" opacity=".6"/>')
    b.append(T(300, 3478, "호차차 지음", 72, IVORY, 700))
    aw = tw("호차차 지음", 72)
    # 작가와 AI 활용 도서 기준: 표지의 저자명 뒤·인근에 AI 활용 정도를 따로 표시(AI는 저자로 적지 않음)
    b.append(T(300 + aw + 44, 3478, "· 생성형 AI(Claude) 활용", 46, IVORY2, 500))
    b.append(T(2180, 3478, "작가와", 52, IVORY2, 700, ls=4, anchor="end"))

    # 밝은 가장자리(위쪽 대본지)는 테두리선
    b.append(f'<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="none" stroke="{TEAL}" stroke-width="12"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(b)}</svg>'
    big = IMG / "book7_cover_2x.png"
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(big), output_width=W, output_height=H)
    im = Image.open(big).convert("RGB")                      # 옅은 종이 질감
    noise = Image.effect_noise((W, H), 14).convert("RGB")
    im = ImageChops.blend(im, ImageChops.multiply(im, noise.point(lambda v: 225 + v * 30 // 255)), 0.2)
    im.save(big)
    out = IMG / "book7_cover.png"
    im.resize((1240, 1835), Image.LANCZOS).save(out)
    return out

if __name__ == "__main__":
    print(build())

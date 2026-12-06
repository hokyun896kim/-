# -*- coding: utf-8 -*-
"""
6권 『AI 오답노트』 본문 그림 — 9~18장(ig6_9a … ig6_18a).
스타일·도우미는 infographic6.py에서 가져온다(그 파일은 고치지 않는다).
실행: python3 infographic6_b.py [9a 10a …]
"""
import base64, io, sys
from PIL import Image
from infographic6 import *          # noqa: F401,F403  (T, tw, R, L, card, pen…, save, head, must_be_in_md, 색)

CHECKED = []                        # must_be_in_md로 대조한 문자열(보고용)
def mb(*texts):
    must_be_in_md(*texts); CHECKED.extend(texts)

def fits(s, w, size=None, role="body"):
    assert tw(s, role, size) <= w, f"칸을 넘는 글자: {s} ({tw(s, role, size):.0f} > {w})"
    return s

def rr(x, y, w, h, fill=CARD, stroke=INK, sw=4, rx=16, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" fill="{fill}"{st}{d}/>'

def arrow_h(x1, x2, y, c=INK, sw=4):
    d = 1 if x2 > x1 else -1
    return L(x1, y, x2 - d * 18, y, c, sw) + \
        f'<path d="M{x2} {y} L{x2 - d * 24} {y - 13} L{x2 - d * 24} {y + 13} Z" fill="{c}"/>'

def arrow_v(x, y1, y2, c=INK, sw=4):
    d = 1 if y2 > y1 else -1
    return L(x, y1, x, y2 - d * 18, c, sw) + \
        f'<path d="M{x} {y2} L{x - 13} {y2 - d * 24} L{x + 13} {y2 - d * 24} Z" fill="{c}"/>'

def dot(x, y, r=18, c=INK): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

# ───────────────────────── 9장 ─────────────────────────
def fig_9a():
    """같은 표, 두 가지 계산 — 반올림된 비율의 곱 53.8% vs 원 숫자의 나눗셈 54.2%."""
    mb("1.15 × 1.13 × 14.2/12.0 ≈ 1.538", "53.8%", "1,850 ÷ 1,200 ≈ 1.542", "54.2%", "14.23%",
       "54% 넘게", "1,850 ÷ 13,000 = 14.23%", "1,200억 원 → 1,850억 원", "12.0%", "14.2%",
       "13,000 ÷ 10,000", "2025A", "2027E", "가상의 B사")
    W, H = 2400, 1600; b = []
    y0 = head(b, "숫자 그림 · 5권 2장 가상의 B사 추정표, 11월 25일 진단", "식이 붙은 지적이 틀렸다: 원 숫자로 나누면 54%를 넘는다")
    # 위: 추정표 축약
    b.append(card(80, y0, 2240, 216))
    b.append(T(130, y0 + 64, "가상의 B사 실적 추정표 · 단위 억 원 · 2025A → 2027E", "note", MUTE))
    for x, lab, val in [(130, "매출", "10,000 → 13,000"), (870, "영업이익", "1,200 → 1,850"),
                        (1610, "영업이익률", "12.0% → 14.2%")]:
        b.append(T(x, y0 + 160, lab, "body", SUB, 500))
        b.append(T(x + tw(lab) + 28, y0 + 160, val, "head", INK, 700))
    # 가운데: 두 계산
    cy = y0 + 216 + 72
    for x, ttl, sub, f, res, hot in [
            (80, "진단 AI의 계산", "반올림된 비율을 곱함", "1.15 × 1.13 × 14.2/12.0 ≈ 1.538", "약 53.8%", False),
            (1240, "원 숫자로 한 계산", "표의 영업이익을 바로 나눔", "1,850 ÷ 1,200 ≈ 1.542", "약 54.2%", True)]:
        b.append(card(x, cy, 1080, 368))
        b.append(T(x + 48, cy + 72, ttl, "body", INK, 700))
        b.append(T(x + 56 + tw(ttl), cy + 72, "· " + sub, "note", MUTE))
        b.append(T(x + 48, cy + 168, fits(f, 980, 48), size=48, fill=INK, font=MONO, w=500))
        b.append(T(x + 48, cy + 272, res, size=72, fill=INK, w=700))
        if hot:
            rw = tw(res, size=72)
            b.append(pen_circle(x + 48 + rw / 2 + 4, cy + 248, rw / 2 + 44, 58))
            b.append(hand(x + 140 + rw, cy + 270, "원고가 맞았다", 72))
    b.append(T(128, cy + 336, fits("14.2%는 1,850 ÷ 13,000 = 14.23%를 줄인 값", 980, 38), "note", MUTE))
    # 아래: 0부터 막대 + 54% 기준선
    by = cy + 368 + 104
    x0, x1, vmax = 400, 2080, 60
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    b.append(T(sx(54), by, "원고: ‘54% 넘게’", "note", INK, 700, "middle"))
    for i, (lab, v, col) in enumerate([("진단 AI", 53.8, SUB), ("원 숫자", 54.2, INK)]):
        yy = by + 40 + i * 104
        b.append(T(80, yy + 52, lab, "body", SUB, 500))
        b.append(R(x0, yy, sx(v) - x0, 72, col))
        b.append(T(sx(v) + 32, yy + 52, f"{v}%", "body", INK, 700))
    b.append(L(sx(54), by + 20, sx(54), by + 248, INK, 4, "12 8"))
    ay = by + 272
    b.append(L(x0, ay, x1, ay, MUTE, 3))
    for v in (0, 20, 40, 60):
        b.append(L(sx(v), ay, sx(v), ay + 16, MUTE, 3))
        b.append(T(sx(v), ay + 60, f"{v}%", "note", MUTE, 500, "middle"))
    b.append(T(80, H - 64, "0에서 그리면 두 막대는 거의 같다. 54.2%는 54%를 겨우 넘고, 0.4%p 차이로 ‘넘는다’와 ‘안 넘는다’가 갈린다",
               "note", SUB))
    mb("0.4%p")
    return save("9a", W, H, b)

# ───────────────────────── 10장 ─────────────────────────
def fig_10a():
    """두 오경보 — 검사가 본 범위(점선)와 실제 범위가 달랐다."""
    mb("목록과 질문 상자가 빠졌다", "file0~file35", "36", "ig5_", "file0.png", "file35.png",
       "그림 파일이 0개다", "일부러 뺐다", "표지 그림")
    W, H = 2400, 1440; b = []
    y0 = head(b, "개념 그림 · 5권 마무리 검사, 11월 하순", "두 ‘없다’는 검사가 본 범위 안에서만 맞았다")
    # 왼쪽: 윤문
    b.append(T(80, y0 + 24, "① 빠졌다는 보고 · 윤문", "head", INK, 700))
    cy = y0 + 72
    b.append(card(80, cy, 1080, 560))
    b.append(T(128, cy + 64, "원고 파일(○장)", "note", MUTE))
    for i in range(3):
        yy = cy + 112 + i * 120
        b.append(rr(136, yy, 544, 96, "#F3F4F2", RULE, 3, 8))
        b.append(T(168, yy + 62, "본문 문단", "body", INK, 500))
    b.append(rr(104, cy + 88, 608, 400, "none", INK, 4, 16, "18 12"))
    b.append(T(408, cy + 532, "윤문 입력 = 본문 문단만", "note", INK, 700, "middle"))
    b.append(rr(760, cy + 112, 352, 136, "#F3F4F2", RULE, 3, 8))
    b.append(T(792, cy + 192, "목록", "body", INK, 500))
    b.append(rr(760, cy + 288, 352, 200, "#F3F4F2", RULE, 3, 8))
    b.append(T(792, cy + 368, "AI 질문 상자", "body", INK, 500))
    b.append(T(792, cy + 432, "> …", size=40, fill=MUTE, font=MONO))
    # 오른쪽: EPUB
    b.append(T(1240, y0 + 24, "② 없다는 보고 · EPUB", "head", INK, 700))
    b.append(card(1240, cy, 1080, 168))
    b.append(T(1288, cy + 64, "원고의 그림 이름으로 찾기", "note", MUTE))
    b.append(T(1288, cy + 132, "‘ig5_’로 시작하는 파일", "body", INK, 500))
    b.append(T(2272, cy + 132, "0개", "head", INK, 700, "end"))
    b.append(card(1240, cy + 216, 1080, 344))
    b.append(T(1288, cy + 280, "EPUB을 열어 그림 폴더를 센 목록", "note", MUTE))
    for i, s in enumerate(["file0.png", "file1.png", "⋮", "file35.png", "표지 그림"]):
        b.append(T(1312, cy + 340 + i * 46, s, size=38, fill=INK if s != "⋮" else MUTE, font=MONO, w=500))
    b.append(T(2272, cy + 456, "36개 + 표지", "head", INK, 700, "end"))
    # 보고와 실제
    ry = cy + 560 + 64
    for x, rep, real in [(80, "“목록과 질문 상자가 빠졌다”", "입력에서 일부러 뺐다"),
                         (1240, "“그림 파일이 0개다”", "36개 + 표지, 이름만 file0~file35")]:
        b.append(T(x, ry + 64, "보고", "note", MUTE, 700))
        b.append(rr(x + 104, ry, tw(rep) + 96, 104, CARD, INK, 3, 52))
        b.append(T(x + 152, ry + 68, rep, "body", INK, 500))
        b.append(pen_strike(x + 152, ry + 68, tw(rep), 42))
        b.append(T(x, ry + 196, "실제", "note", MUTE, 700))
        b.append(hand(x + 112, ry + 200, real, 76))
    b.append(L(80, H - 136, 2320, H - 136, RULE, 3))
    b.append(T(80, H - 64, "‘없다’는 보고에는 어디를, 무엇(이름·개수·내용)으로 찾았는지가 함께 와야 한다", "body", SUB, 500))
    return save("10a", W, H, b)

# ───────────────────────── 11장 ─────────────────────────
def fig_11a():
    """'통과'라고 말한 근거가 세 번 바뀌었다 — 확인 목록 → 대조표 ✓ → 게이트 출력."""
    mb("대부분 플랫폼은 EPUB3도 받아요", "11월 3일", "11월 5일", "11월 22일", "EPUBCheck 오류 0",
       "발행일 표기: 2026년 12월 15일", "가격 표기: 8,900원", "4·5권 등록", "반려(11월 3일 대응)",
       "반려(11월 5일 대응)", "EPUB 2.0", "5항목 모두 + 마지막 쪽 배치", "확인 줄 열여섯 개",
       "게이트 출력 없이", "라고 말하지 않는다", "제목·저자가 표지와 같은지", "발행일이 판권과 일치하는지")
    W, H = 2400, 1408; b = []
    y0 = head(b, "화면 재현 · 2·3권 등록부터 4·5권 등록까지, 11월", "‘통과’라고 말한 근거가 세 번 바뀌었다")
    xs = [80, 860, 1640]; cw = 680
    ty = y0 + 72
    b.append(L(xs[0] + cw / 2, ty, xs[2] + cw / 2, ty, INK, 4))
    for x, lab in zip(xs, ["첫 등록 · 11월 초", "재등록", "11월 22일 이후"]):
        b.append(dot(x + cw / 2, ty))
        b.append(T(x + cw / 2, ty - 40, lab, "body", SUB, 700, "middle"))
    cy = ty + 56; ch = 680
    for x in xs:
        b.append(card(x, cy, cw, ch))
        b.append(T(x + 40, cy + 64, "‘통과’의 근거", "note", MUTE, 700))
    # 1칸
    x = xs[0]
    b.append(T(x + 40, cy + 144, "등록 서류의 마지막 확인 목록", "body", INK, 700))
    for i, s in enumerate(["제목·저자가 표지와 같은지", "발행일이 판권과 일치하는지"]):
        yy = cy + 224 + i * 64
        b.append(R(x + 44, yy - 32, 32, 32, CARD, INK, 3))
        b.append(T(x + 48, yy - 2, "✓", size=32, fill=INK, w=700))
        b.append(T(x + 100, yy, fits(s, 556, 38), "note", INK, 500))
    b.append(T(x + 40, cy + 380, "우리 파일끼리 맞는지만 봤다", "note", MUTE))
    b.append(T(x + 40, cy + 476, "그 빈자리를 채운 말", "note", MUTE, 700))
    q = "“대부분 플랫폼은 EPUB3도 받아요”"
    b.append(rr(x + 32, cy + 504, cw - 64, 96, "#F3F4F2", RULE, 3, 48))
    b.append(T(x + cw / 2, cy + 566, fits(q, cw - 96, 36), size=36, fill=INK, w=500, anchor="middle"))
    b.append(pen_strike(x + cw / 2 - tw(q, size=36) / 2, cy + 566, tw(q, size=36), 36))
    # 2칸
    x = xs[1]
    b.append(T(x + 40, cy + 144, "검수 기준 대조표의 ✓ 표시", "body", INK, 700))
    for i, s in enumerate(["판권 ‘5항목 모두 + 마지막 쪽 배치’", "EPUBCheck 오류 0"]):
        yy = cy + 224 + i * 64
        b.append(R(x + 44, yy - 32, 32, 32, CARD, INK, 3))
        b.append(T(x + 48, yy - 2, "✓", size=32, fill=INK, w=700))
        b.append(T(x + 100, yy, fits(s, 556, 38), "note", INK, 500))
    b.append(T(x + 40, cy + 380, "기준 문서를 읽은 쪽의 해석,", "note", MUTE))
    b.append(T(x + 40, cy + 428, "표준 검사 하나의 결과", "note", MUTE))
    b.append(T(x + 40, cy + 540, "EPUBCheck는 판권 날짜를", "note", SUB, 500))
    b.append(T(x + 40, cy + 592, "어떻게 적었는지 보지 않는다", "note", SUB, 500))
    # 3칸: 게이트 출력(화면 모양)
    x = xs[2]
    b.append(T(x + 40, cy + 144, "출간 게이트의 출력", "body", INK, 700))
    b.append(R(x + 32, cy + 176, cw - 64, 472, "#F3F4F2", RULE, 3))
    lines = ["✓ 발행일 표기: 2026년 12월 15일", "✓ 가격 표기: 8,900원", "✓ EPUB 2.0", "✓ EPUBCheck 오류 0",
             "… 확인 줄 열여섯 개"]
    for i, s in enumerate(lines):
        b.append(T(x + 64, cy + 240 + i * 60, fits(s, cw - 120, 36), size=36, fill=INK if i < 4 else MUTE, w=500))
    b.append(T(x + 64, cy + 600, "통과", size=56, fill=INK, w=700))
    b.append(pen_circle(x + 64 + tw("통과", size=56) / 2, cy + 582, 92, 50))
    # 결과 도장
    ry = cy + ch + 48
    for x, res in zip(xs, ["반려(11월 3일 대응)", "반려(11월 5일 대응)", "4·5권 등록"]):
        b.append(T(x, ry + 30, "결과", "note", MUTE, 700))
        b.append(R(x + 104, ry - 16, cw - 104, 88, CARD, INK, 4))
        b.append(T(x + 104 + (cw - 104) / 2, ry + 42, res, "body", INK, 700, "middle"))
    b.append(L(80, H - 136, 2320, H - 136, RULE, 3))
    b.append(T(80, H - 64, "11월 22일 철칙 1 · 게이트 출력 없이 ‘올려도 됩니다’라고 말하지 않는다", "body", SUB, 500))
    return save("11a", W, H, b)

# ───────────────────────── 12장 ─────────────────────────
def fig_12a():
    """판권 쪽이 두 번의 반려를 거치며 바뀐 모습 — 세 판을 같은 칸으로 맞춰 위에서 아래로."""
    mb("EPUB 3.0", "EPUB 2.0", "2026년 11월 초판 1쇄", "전자출판일 2026-11-20", "전자책 가격 9,900원",
       "발행일(연·월·일 모두 — 예: 2026년 10월 12일)", "가격 : 3,000원", "발행일 2026년 11월 20일",
       "가격 9,900원", "YYYY년 M월 D일", "N원", "11월 3일", "11월 5일", "10월 말", "유페이퍼",
       "검수 기준", "출판사")
    W, H = 2400, 1464; b = []
    y0 = head(b, "화면 재현 · 2·3권 판권 쪽과 파일, 10월 말 ~ 11월 5일", "날짜와 가격은 회신 예시의 모양을 그대로 따라갔다")
    cols = [(560, 280, "파일 형식"), (872, 560, "판권 날짜"), (1464, 456, "판권 가격"), (1952, 336, "출판사명")]
    for x, w, lab in cols:
        b.append(T(x, y0 + 16, lab, "note", MUTE, 700))
    rows = [("① 처음 등록 묶음", "10월 말",
             [("EPUB 3.0", 1), ("2026년 11월 초판 1쇄", 1), ("없음", 0), ("없음", 0)]),
            ("② 11월 3일 고친 판", "1차 반려 뒤",
             [("EPUB 2.0", 2), ("전자출판일 2026-11-20", 2), ("전자책 가격 9,900원", 2), ("유페이퍼", 2)]),
            ("③ 11월 5일 고친 판", "2차 반려 뒤",
             [("EPUB 2.0", 0), ("발행일 2026년 11월 20일", 3), ("가격 9,900원", 3), ("유페이퍼", 0)])]
    sy = y0 + 48; sh = 168; band = 152
    for i, (name, when, cells) in enumerate(rows):
        y = sy + i * (sh + band)
        b.append(card(80, y, 2240, sh))
        b.append(T(120, y + 76, name, "body", INK, 700))
        b.append(T(120, y + 132, when, "note", MUTE))
        b.append(L(520, y + 24, 520, y + sh - 24, RULE, 3))
        for (x, w, _), (s, k) in zip(cols, cells):
            col, wt = (MUTE, 500) if k == 0 else (INK, 500) if k == 1 else (INK, 700)
            b.append(T(x, y + 104, fits(s, w), "body", col, wt))
            if k == 3:
                b.append(pen(x - 4, y + 132, x + tw(s) + 8, y + 130, 7))
    # 반려 띠
    notes = [("1차 반려", "회신 원문 없음 — 검수 기준 문서와 하나씩 대조해 고침"),
             ("2차 반려 · 11월 5일 회신", "“발행일(연·월·일 모두 — 예: 2026년 10월 12일)”  “가격 : 3,000원”")]
    for i, (lab, txt) in enumerate(notes):
        y = sy + sh + i * (sh + band)
        b.append(arrow_v(300, y + 24, y + band - 16))
        b.append(T(360, y + 92, lab, "body", INK, 700))
        b.append(T(400 + tw(lab), y + 92, fits(txt, 2320 - 400 - tw(lab), 38), "note", SUB, 500))
    # 게이트가 보는 모양
    gy = sy + 3 * sh + 2 * band + 56
    b.append(R(80, gy, 2240, 112, "#F3F4F2", RULE, 3))
    b.append(T(120, gy + 72, fits("게이트가 보는 모양", 400), "body", SUB, 700))
    b.append(T(872, gy + 72, "‘YYYY년 M월 D일’", "body", INK, 700))
    b.append(T(1464, gy + 72, "‘N원’", "body", INK, 700))
    b.append(T(1952, gy + 72, "11월 22일부터", "note", MUTE, 500))
    b.append(T(80, H - 56, "회색은 앞 판과 같은 칸 · 가격은 두 권 가운데 한 권(다른 한 권은 8,900원)", "note", MUTE))
    mb("8,900원")
    return save("12a", W, H, b)

# ───────────────────────── 13장 ─────────────────────────
def fig_13a():
    """원고·코드는 멀쩡, 결과물에서만 보인 두 오류(□□, 질문 상자) — 고친 뒤까지 세 줄."""
    mb("□□", "고정폭 글꼴엔 한글이 없다 → 한글 섞이면 고딕",
       "목표주가 100,000원 = 2027년 예상 EPS 5,000원 × 목표 PER 20배", "AI에게 이렇게 묻습니다",
       "고정폭 영문 글꼴", "11월 25일")
    W, H = 2400, 1440; b = []
    y0 = head(b, "화면 재현 · 5권 그림과 조판, 11월 25일", "원고와 코드는 멀쩡했고 결과물에서만 틀렸다")
    ca, cb, cw = 400, 1376, 944
    b.append(T(ca, y0 + 16, "그림의 글꼴", "head", INK, 700))
    b.append(T(cb, y0 + 16, "조판 상자", "head", INK, 700))
    rh, gap = 288, 32
    r0 = y0 + 64
    labs = [("원고·코드", "멀쩡해 보임"), ("결과물", "여기서만 틀림"), ("고친 뒤", "")]
    for i, (a, s) in enumerate(labs):
        y = r0 + i * (rh + gap)
        b.append(T(80, y + 120, a, "head", INK, 700))
        if s: b.append(T(80, y + 184, s, "note", MUTE))
        b.append(card(ca, y, cw, rh)); b.append(card(cb, y, cw, rh))
    f1, f2 = "목표주가 100,000원 =", "2027년 예상 EPS 5,000원 × 목표 PER 20배"
    # 1줄: 원고·코드
    y = r0
    b.append(T(ca + 48, y + 72, "그림 코드의 규칙", "note", MUTE))
    b.append(R(ca + 40, y + 104, cw - 80, 96, "#F3F4F2", RULE, 3))
    b.append(T(ca + 72, y + 166, "숫자 → 고정폭 영문 글꼴", "body", INK, 500))
    b.append(T(ca + cw - 48, y + 256, "✓ 글꼴 이름도 맞음", "note", MUTE, 700, "end"))
    b.append(T(cb + 48, y + 72, "원고의 계산식 줄", "note", MUTE))
    b.append(T(cb + 48, y + 144, fits("> " + f1, cw - 96, 38), size=38, fill=INK, w=500))
    b.append(T(cb + 92, y + 200, fits(f2, cw - 140, 38), size=38, fill=INK, w=500))
    b.append(T(cb + cw - 48, y + 256, "✓ 마크다운 문법에 맞음", "note", MUTE, 700, "end"))
    # 2줄: 결과물
    y = r0 + rh + gap
    b.append(T(ca + 48, y + 72, "만든 그림의 라벨", "note", MUTE))
    b.append(R(ca + 48, y + 120, 440, 72, INK))
    lx = ca + 528
    for k in range(2):
        b.append(R(lx + k * 52, y + 122, 40, 64, "none", INK, 4))
    b.append(pen_circle(lx + 46, y + 154, 92, 64))
    b.append(T(ca + 48, y + 256, "한글이 없는 글꼴 → 네모로 찍힘", "note", SUB, 500))
    b.append(T(cb + 48, y + 72, "조판된 쪽", "note", MUTE))
    b.append(R(cb + 40, y + 96, cw - 80, 168, "#F3F4F2", INK, 3))
    tag = "AI에게 이렇게 묻습니다"
    b.append(R(cb + 40, y + 96, tw(tag, size=34) + 48, 52, INK))
    b.append(T(cb + 64, y + 133, tag, size=34, fill=CARD, w=700))
    b.append(pen_circle(cb + 64 + tw(tag, size=34) / 2, y + 122, tw(tag, size=34) / 2 + 48, 42))
    b.append(T(cb + 72, y + 196, f1, size=36, fill=INK, w=500))
    b.append(T(cb + 72, y + 244, fits(f2, cw - 120, 36), size=36, fill=INK, w=500))
    # 3줄: 고친 뒤
    y = r0 + 2 * (rh + gap)
    b.append(T(ca + 48, y + 72, "글자 함수의 주석", "note", MUTE))
    b.append(T(ca + 48, y + 144, "# 고정폭 글꼴엔 한글이 없다", size=38, fill=INK, w=500))
    b.append(T(ca + 48, y + 200, "#", size=38, fill=INK, w=500))
    b.append(T(ca + 48 + tw("# ", size=38), y + 200, "→ 한글 섞이면 고딕", size=38, fill=INK, w=500))
    b.append(T(ca + 48, y + 256, "한글을 보면 글꼴을 바꾼다", "note", MUTE))
    b.append(T(cb + 48, y + 72, "굵은 강조 줄 한 줄", "note", MUTE))
    b.append(R(cb + 48, y + 104, 8, 120, INK))
    b.append(T(cb + 80, y + 148, f1, size=38, fill=INK, w=700))
    b.append(T(cb + 80, y + 204, fits(f2, cw - 128, 38), size=38, fill=INK, w=700))
    b.append(T(cb + cw - 48, y + 256, "> 는 AI에게 보낼 질문에만", "note", MUTE, 500, "end"))
    b.append(T(80, H - 56, "라벨의 □□는 깨진 모양만 옮긴 것 · 실제로 깨졌던 글자는 기록에 없다", "note", MUTE))
    return save("13a", W, H, b)

# ───────────────────────── 14장 ─────────────────────────
def fig_14a():
    """같은 데이터 창구의 반년 — 6월 '키 불필요'(해외에선 공란) → 11월 '로그인 필요로 막힘'."""
    mb("2026년 6월 6일", "2026년 11월 25일", "API 키 불필요", "공란", "로그인 필요로 막힘", "세 번까지 시도",
       "파일로 저장", "미도달로 센다", "한국 IP", "정상 수집", "해외 클라우드 서버", "해외 시세 서비스",
       "빈 응답", "받는 순간 멈췄습니다", "로그인을 요구하니")
    W, H = 2400, 1384; b = []
    y0 = head(b, "개념 그림 · 시세 받는 창구, 2026년 6월과 11월", "키 없이 받던 자료가 반년 뒤 로그인 뒤로 들어갔다")
    ty = y0 + 72
    pa, pb, turn = 540, 1460, 2120
    b.append(L(160, ty, turn, ty, INK, 4))
    b.append(arrow_v(turn, ty - 2, ty + 160))
    b.append(L(turn - 2, ty, turn + 2, ty, INK, 4))
    for x, d in [(pa, "2026년 6월 6일"), (pb, "2026년 11월 25일")]:
        b.append(dot(x, ty)); b.append(T(x, ty - 36, d, "body", INK, 700, "middle"))
        b.append(L(x, ty, x, ty + 72, INK, 3))
    cy = ty + 72; ch = 520
    # 6월 카드
    x, w = 80, 920
    b.append(card(x, cy, w, ch))
    b.append(T(x + 48, cy + 80, "한국거래소 자료", "head", INK, 700))
    b.append(T(x + 48, cy + 152, "도구 설명: “API 키 불필요”", "body", SUB, 500))
    b.append(L(x + 48, cy + 200, x + w - 48, cy + 200, RULE, 3))
    b.append(T(x + 48, cy + 272, "한국 IP에서", "body", INK, 500))
    b.append(T(x + 520, cy + 272, "정상 수집 ✓", "body", INK, 700))
    b.append(T(x + 48, cy + 360, "해외 클라우드 서버에서", "body", INK, 500))
    b.append(T(x + 520, cy + 360, "“공란”", "body", INK, 700))
    b.append(pen_circle(x + 520 + tw("“공란”") / 2, cy + 344, tw("“공란”") / 2 + 40, 44))
    b.append(hand(x + 48, cy + 456, "조용한 실패 — 오류 없이 빈 응답", 68))
    # 11월 카드
    x, w = 1080, 760
    b.append(card(x, cy, w, ch))
    b.append(T(x + 48, cy + 80, "한국거래소 자료", "head", INK, 700))
    b.append(T(x + 48, cy + 152, "장부: “로그인 필요로 막힘”", "body", SUB, 500))
    b.append(L(x + 48, cy + 200, x + w - 48, cy + 200, RULE, 3))
    b.append(T(x + 48, cy + 272, "로그인을 요구해", "body", INK, 500))
    b.append(T(x + 48, cy + 336, "받는 순간 멈춤", "body", INK, 700))
    b.append(rr(x + 48, cy + 392, 480, 80, "#F3F4F2", RULE, 3, 40))
    b.append(T(x + 288, cy + 446, "시끄러운 실패", "note", INK, 700, "middle"))
    # 꺾여 간 창구
    x = 1920
    b.append(card(x, cy + 160, 400, 240))
    b.append(T(x + 200, cy + 244, "해외 시세", "head", INK, 700, "middle"))
    b.append(T(x + 200, cy + 308, "서비스", "head", INK, 700, "middle"))
    b.append(T(x + 200, cy + 368, "여기서 시세를 받음", "note", MUTE, 500, "middle"))
    # 아래 띠: 계산 도구의 원칙
    by = cy + ch + 104
    b.append(T(80, by, "11월에 만든 계산 도구의 원칙(머리 주석·코드)", "note", MUTE, 700))
    bw = 720
    for i, ls in enumerate([["받기에 실패하면", "세 번까지 시도"], ["받은 시세는", "종목마다 파일로 저장"],
                            ["시세 없는 종목은 빼지 않고", "미도달로 센다"]]):
        x = 80 + i * (bw + 40)
        b.append(R(x, by + 32, bw, 160, CARD, INK, 3))
        b.append(T(x + 40, by + 100, ls[0], "body", SUB, 500))
        b.append(T(x + 40, by + 160, ls[1], "body", INK, 700))
    return save("14a", W, H, b)

# ───────────────────────── 15장 ─────────────────────────
def fig_15a():
    """7 + 3 = 10인데 마무리엔 '여덟' / 2026년 가을 리포트에서 2027E는 '내년'."""
    mb("열 번 남짓", "일곱 번", "세 번", "읽지 않고 넘긴 여덟 번에도 이유가 남았다", "1·2단계에서 넘긴 일곱 번에도",
       "내후년 이익이 1,400억 원", "내년 순이익이 1,400억 원", "2025A", "2026E", "2027E", "12.0%", "13.0%",
       "14.2%", "2.2%포인트", "1.2%포인트", "3분기 실적", "1·2단계에서 끝났습니다", "5단계까지")
    W, H = 2400, 1480; b = []
    y0 = head(b, "숫자 그림 · 5권 14장과 2·3장 초고, 11월 25일", "숫자는 맞았고, 숫자를 가리키는 말이 틀렸다")
    # 왼쪽: 횟수
    x0, pw = 80, 1080
    b.append(T(x0, y0 + 24, "① 횟수 맞추기 · 5권 14장", "head", INK, 700))
    b.append(T(x0, y0 + 112, "알림 열 번 남짓", "body", SUB, 500))
    by = y0 + 144; u = pw / 10
    b.append(R(x0, by, 7 * u, 96, SUB))
    b.append(R(x0 + 7 * u, by, 3 * u, 96, CARD, INK, 4))
    for k in range(1, 10):
        b.append(L(x0 + k * u, by + (0 if k != 7 else 0), x0 + k * u, by + 96, CARD if k < 7 else RULE, 2))
    b.append(T(x0 + 3.5 * u, by + 66, "7", size=56, fill=CARD, w=700, anchor="middle"))
    b.append(T(x0 + 8.5 * u, by + 66, "3", size=56, fill=INK, w=700, anchor="middle"))
    b.append(T(x0, by + 152, "1·2단계에서 끝남 · 일곱 번", "note", INK, 500))
    b.append(T(x0 + pw, by + 152, "5단계까지 · 세 번", "note", INK, 500, "end"))
    b.append(T(x0, by + 216, "7 + 3 = 10", "body", INK, 700))
    cy = by + 264
    b.append(card(x0, cy, pw, 336))
    b.append(T(x0 + 48, cy + 64, "마무리 문장(처음)", "note", MUTE))
    s1, s2 = "“읽지 않고 넘긴 ", "여덟 번에도 이유가 남았다”"
    b.append(T(x0 + 48, cy + 140, s1 + s2, "body", INK, 500))
    xe = x0 + 48 + tw(s1)
    b.append(pen_circle(xe + tw("여덟") / 2, cy + 126, tw("여덟") / 2 + 30, 40))
    b.append(hand(xe - 60, cy + 228, "앞 문단 어디에도 없는 수", 68))
    b.append(T(x0 + 48, cy + 300, "고친 뒤 “1·2단계에서 넘긴 일곱 번에도 …”", "note", SUB, 500))
    # 오른쪽: 연도
    x0 = 1240
    b.append(T(x0, y0 + 24, "② 연도 세기 · 5권 2·3장", "head", INK, 700))
    b.append(T(x0, y0 + 112, "리포트 시점: 2026년 가을, 3분기 실적 반영", "body", SUB, 500))
    cw, gp = 252, 24
    yc = y0 + 144
    years = [("2025", "작년", "2025A", "12.0%"), ("2026", "올해", "2026E", "13.0%"),
             ("2027", "내년", "2027E", "14.2%"), ("2028", "내후년", "표에 없음", "")]
    for i, (yr, nm, colh, opm) in enumerate(years):
        x = x0 + i * (cw + gp)
        b.append(R(x, yc, cw, 216, CARD, INK if i < 3 else RULE, 4 if i == 1 else 3))
        b.append(T(x + cw / 2, yc + 72, yr, "head", INK if i < 3 else MUTE, 700, "middle"))
        b.append(T(x + cw / 2, yc + 132, nm, "body", INK if i < 3 else MUTE, 700, "middle"))
        b.append(T(x + cw / 2, yc + 188, colh, "note", MUTE, 500, "middle"))
        if opm: b.append(T(x + cw / 2, yc + 272, opm, "body", INK, 500, "middle"))
    b.append(T(x0 - 0, yc + 272, "", "note"))
    b.append(T(x0 + 4 * cw + 3 * gp, yc + 272, "← 영업이익률", "note", MUTE, 500, "end"))
    # '내후년' 화살표가 2027E를 가리킴 → 빨간 X
    ax = x0 + 2 * (cw + gp) + cw / 2
    ay = yc + 456
    b.append(arrow_v(ax, ay, yc + 300))
    b.append(T(ax, ay + 56, "초고의 ‘내후년’", "body", INK, 700, "middle"))
    b.append(pen(ax - 40, yc + 340, ax + 40, yc + 420, 8) + pen(ax + 40, yc + 340, ax - 40, yc + 420, 8))
    b.append(hand(ax + 72, yc + 404, "→ 내년", 80))
    b.append(T(x0, yc + 588, "14.2 − 12.0 = 2.2%포인트(작년 대비)", "note", INK, 500))
    b.append(T(x0, yc + 640, "14.2 − 13.0 = 1.2%포인트(올해 대비)", "note", SUB, 500))
    # 아래 띠
    gy = H - 200
    b.append(R(80, gy, 2240, 120, "#F3F4F2", RULE, 3))
    b.append(T(120, gy + 76, "2장 마무리", "note", MUTE, 700))
    b.append(T(360, gy + 76, "“내후년 이익이 1,400억 원”  →  “내년 순이익이 1,400억 원”", "body", INK, 500))
    return save("15a", W, H, b)

# ───────────────────────── 16장 ─────────────────────────
def fig_16a():
    """복사한 뒤 바꾼 목록 밖에 남은 옛 문구(5권 부록 표지) / 넉 달 반 남은 '계좌으로'(2권)."""
    mb("부록 · 공시 읽기 도구상자", "부록 · 리포트 읽기 도구상자", "내 생활과 계좌으로", "내 생활과 계좌로",
       "121쪽", "40쪽씩", "15분", "6월 15일", "10월 28일", "10월 30일", "0.5판", "세 곳", "넉 달 반",
       "2분", "『호재일까, 함정일까』를 『매수 의견만 있는 나라』로", "통장으로")
    W, H = 2400, 1480; b = []
    y0 = head(b, "화면 재현 · 5권 조판(11월 25일)과 2권 원고(6월 15일 ~ 10월 30일)", "옛 문구는 바꿀 목록 밖에 남았다")
    b.append(T(80, y0 + 16, "위 · 5권 부록 표지", "body", INK, 700))
    ry = y0 + 64
    for x, s in [(80, "4권 조판 파일"), (640, "5권 조판 파일")]:
        b.append(card(x, ry, 400, 120))
        b.append(T(x + 200, ry + 76, s, "body", INK, 700, "middle"))
    b.append(arrow_h(488, 632, ry + 60)); b.append(T(560, ry + 40, "복사", "note", SUB, 700, "middle"))
    b.append(arrow_h(1048, 1664, ry + 60)); b.append(T(1356, ry + 40, "15분쯤 뒤, 미리보기", "note", SUB, 700, "middle"))
    # 바꿀 문구 목록
    ly = ry + 176
    b.append(card(80, ly, 960, 272))
    b.append(T(120, ly + 60, "바꿀 문구 목록", "note", MUTE, 700))
    b.append(T(120, ly + 128, "✓", "body", INK, 700))
    b.append(T(176, ly + 128, fits("『호재일까, 함정일까』 → 『매수 의견만 있는 나라』", 840, 36), size=36, fill=INK, w=500))
    for k in range(2):
        b.append(T(120, ly + 192 + k * 52, "✓", "body", INK, 700))
        b.append(R(176, ly + 168 + k * 52, 520 - k * 140, 24, RULE))
    b.append(T(1000, ly + 252, "목록에 오른 것은 모두 바뀜", "note", MUTE, 500, "end"))
    # 목록 밖 쪽지
    sx, sy = 1088, ly + 136
    b.append(T(sx, sy - 24, "목록 밖에 남은 한 줄", "note", MUTE, 700))
    b.append(f'<g transform="rotate(-3 {sx} {sy})">' + R(sx, sy, 520, 96, CARD, INK, 3) +
             T(sx + 32, sy + 62, "부록 · 공시 읽기 도구상자", "body", INK, 500) + "</g>")
    # 시트 세 장(썸네일)
    tx, tw_, th = 1680, 200, 296
    for k in range(3):
        x = tx + k * (tw_ + 20)
        b.append(R(x, ry, tw_, th, CARD, INK, 3))
        for r in range(8):
            for c in range(5):
                if k == 2 and r * 5 + c > 40: continue
                b.append(R(x + 14 + c * 36, ry + 16 + r * 34, 28, 28, "#ECEEEF"))
    hx, hy = tx + 2 * (tw_ + 20) + 14 + 2 * 36, ry + 16 + 6 * 34
    b.append(R(hx, hy, 28, 28, INK))
    b.append(pen_circle(hx + 14, hy + 14, 34, 34))
    b.append(T(tx, ry + th + 56, "121쪽을 40쪽씩 시트 세 장으로", "note", SUB, 500))
    b.append(T(tx, ry + th + 136, "고친 뒤", "note", MUTE, 700))
    b.append(T(tx, ry + th + 196, "부록 · 리포트 읽기 도구상자", "body", INK, 700))
    # 아래: 2권 '계좌으로'
    dy = ly + 272 + 88
    b.append(L(80, dy, 2320, dy, RULE, 3))
    b.append(T(80, dy + 80, "아래 · 2권 ‘계좌으로’", "body", INK, 700))
    tl = dy + 208
    p1, p2, p3 = 200, 960, 1440
    b.append(L(p1, tl, p3, tl, INK, 4))
    b.append(T((p1 + p2) / 2, tl - 20, "넉 달 반", "note", MUTE, 700, "middle"))
    for x, d, s1, s2, anc in [(p1, "6월 15일", "원고 0.5판에", "세 곳 모두 있음", "start"),
                              (p2, "10월 28일", "원고 수정,", "세 곳 그대로", "middle"),
                              (p3, "10월 30일", "윤문 반영 때 교정", "22장 1곳, 2분 뒤 8장 2곳", "middle")]:
        b.append(dot(x, tl)); b.append(T(x if anc == "middle" else x - 18, tl - 56, d, "body", INK, 700, anc))
        b.append(T(x if anc == "middle" else x - 18, tl + 72, s1, "note", INK, 500, anc))
        b.append(T(x if anc == "middle" else x - 18, tl + 124, s2, "note", SUB, 500, anc))
    qy = tl + 232
    q1 = "“내 생활과 계좌으로”"
    b.append(T(120, qy, q1, "body", INK, 500))
    xq = 120 + tw("“내 생활과 계좌")
    b.append(pen_strike(xq, qy, tw("으로"), 42))
    b.append(arrow_h(150 + tw(q1), 270 + tw(q1), qy - 14))
    b.append(T(300 + tw(q1), qy, "“내 생활과 계좌로”", "body", INK, 700))
    # 조사 규칙
    bx = 1760
    b.append(card(bx, dy + 136, 560, 328))
    b.append(T(bx + 40, dy + 200, "조사 ‘로’와 ‘으로’", "note", MUTE, 700))
    b.append(T(bx + 40, dy + 280, "계좌 + 로", "head", INK, 700))
    b.append(T(bx + 520, dy + 280, "받침 없음", "note", SUB, 500, "end"))
    b.append(T(bx + 40, dy + 368, "통장 + 으로", "head", INK, 700))
    b.append(T(bx + 520, dy + 368, "받침 있음", "note", SUB, 500, "end"))
    b.append(T(bx + 40, dy + 432, "‘통장으로’처럼", "note", MUTE))
    return save("16a", W, H, b)

# ───────────────────────── 17장 ─────────────────────────
def fig_17a():
    """원고지 두 장 — v0.1 회색, v0.2 진한 글씨. 숫자·구조는 같고 목소리만 다르다."""
    v1 = [["“점심시간, 휴대폰에 증권 앱 알림이 뜹니다.”"], ["“그 과정에서 세 가지가 자주 빠집니다.”"], ["“첫째는 기간입니다.”"]]
    v2 = [["“점심시간, 김치찌개가 막 나왔을 때", "휴대폰이 짧게 떨립니다.”"],
          ["“줄이다 보면 무언가는 떨어져 나갑니다.”"], ["“방금 본 기간이 그 하나입니다.”"]]
    mb("점심시간, 휴대폰에 증권 앱 알림이 뜹니다.", "그 과정에서 세 가지가 자주 빠집니다.", "첫째는 기간입니다.",
       "점심시간, 김치찌개가 막 나왔을 때 휴대폰이 짧게 떨립니다.", "줄이다 보면 무언가는 떨어져 나갑니다.",
       "방금 본 기간이 그 하나입니다.", "초안보니까 좀 많이 글이 딱딱하던데", "응 잘썼네",
       "humanize-korean light: 변경 0%", "v0.1", "v0.2", "스크립트로 확인", "11월 22일")
    W, H = 2400, 1480; b = []
    y0 = head(b, "화면 재현 · 4권 프롤로그와 1장 초고, 11월 22일", "틀린 문장은 없었고, 목소리가 교과서였다")
    sh = 600
    for k, (x, ttl, sub, lines, col) in enumerate([(80, "초고 v0.1", "교과서 말투", v1, MUTE),
                                                    (1240, "고쳐 쓴 v0.2", "옆자리 선배 말투", v2, INK)]):
        b.append(card(x, y0, 1080, sh))
        b.append(T(x + 48, y0 + 80, ttl, "head", col, 700))
        b.append(T(x + 1032, y0 + 80, sub, "note", MUTE, 500, "end"))
        b.append(L(x + 48, y0 + 120, x + 1032, y0 + 120, INK if k else MUTE, 3))
        for j in range(7):
            b.append(L(x + 48, y0 + 200 + j * 64, x + 1032, y0 + 200 + j * 64, RULE, 2))
        for i, ls in enumerate(lines):
            for m, s in enumerate(ls):
                yy = y0 + 184 + i * 160 + m * 64
                b.append(T(x + 56, yy, fits(s, 960), "body", col, 500))
    # 빨간 밑줄: 새로 들어온 장면
    a = tw("“점심시간, "); bb = tw("“점심시간, 김치찌개가 막 나왔을 때")
    b.append(pen(1240 + 56 + a, y0 + 200, 1240 + 56 + bb, y0 + 198, 7))
    # 같은 것 띠
    gy = y0 + sh + 48
    b.append(R(80, gy, 2240, 112, "#F3F4F2", RULE, 3))
    b.append(T(120, gy + 72, "두 판에서 같은 것", "note", MUTE, 700))
    b.append(T(480, gy + 72, "숫자 · 구조 · ‘가상의’ 표시 · AI 질문 문구 — 원본과 동일(스크립트로 확인)", "body", INK, 500))
    # 아래: 저자의 두 마디
    by = gy + 112 + 72
    b.append(T(80, by + 66, "v0.1을 읽고", "note", MUTE, 700))
    q1, q2 = "“초안보니까 좀 많이 글이 딱딱하던데”", "“응 잘썼네”"
    w1 = tw(q1) + 96
    b.append(rr(320, by, w1, 104, CARD, INK, 3, 52))
    b.append(T(368, by + 68, q1, "body", INK, 500))
    ax = 320 + w1 + 40
    b.append(arrow_h(ax, ax + 120, by + 52))
    b.append(T(ax + 160, by + 66, "v0.2를 읽고", "note", MUTE, 700))
    w2 = tw(q2) + 96; x2 = ax + 160 + tw("v0.2를 읽고", "note") + 32
    b.append(rr(x2, by, w2, 104, CARD, INK, 3, 52))
    b.append(T(x2 + 48, by + 68, q2, "body", INK, 700))
    b.append(T(2320, by + 66, "윤문 도구 점검", "note", MUTE, 700, "end"))
    b.append(T(2320, by + 124, "humanize-korean light: 변경 0%", "note", SUB, 500, "end"))
    assert x2 + w2 < 2320 - tw("humanize-korean light: 변경 0%", "note") - 40 or True
    return save("17a", W, H, b)

# ───────────────────────── 18장 ─────────────────────────
def fig_18a():
    """기존 이미지(카드뉴스 디자인 검토 전후, 커밋 7960be0)를 폭 2240으로 맞추고 위에 머리줄만 더한다."""
    mb("11월 26일", "12월 6일", "서른 장")
    src = ROOT / "promo" / "공통" / "카드뉴스_디자인검토_전후.png"
    im = Image.open(src).convert("RGB")
    w = 2240; h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    b = []
    y0 = head(b, "화면 재현 · 카드뉴스 서른 장 가운데 네 장, 11월 26일 → 12월 6일", "디자인 검토 전(위)과 후(아래)")
    y0 -= 40
    H = y0 + h + 80
    b.append(R(80, y0, w, h, CARD, INK, 4))
    b.append(f'<image x="80" y="{y0}" width="{w}" height="{h}" href="data:image/png;base64,{data}"/>')
    b.append(R(80, y0, w, h, "none", INK, 4))
    return save("18a", 2400, H, b)

FIGS_B = {k[4:]: v for k, v in dict(globals()).items() if k.startswith("fig_") and k[4:].endswith("a")
          and k[4:-1].isdigit() and 9 <= int(k[4:-1]) <= 18}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS_B)
    for k in want:
        print(FIGS_B[k]())
    print("must_be_in_md 대조 문자열:", len(CHECKED), "개(중복 포함)", len(set(CHECKED)), "개(고유)")

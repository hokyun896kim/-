# -*- coding: utf-8 -*-
"""
6권 『AI 오답노트』 본문 그림 2~8장(ig6_2a … ig6_8a).
스타일·도우미는 infographic6.py에서 가져온다(그 파일은 고치지 않는다).
실행: python3 infographic6_a.py [2a 3a ...]
"""
import sys
from infographic6 import *

CHECKED = []          # must_be_in_md로 검사한 문자열(보고용)
BAND = "#ECEFF1"      # 범위 띠·회색 줄(글자 아님)


def md(*texts):
    """원고 대조. 그림에서는 둥근 따옴표로 쓰되 원고가 곧은 따옴표면 그 표기로 찾는다."""
    for s in texts:
        alt = s.replace("‘", "'").replace("’", "'")
        try:
            must_be_in_md(s)
        except AssertionError:
            must_be_in_md(alt)
        CHECKED.append(s)


def wrap(s, width, role="body", size=None):
    """어절 단위 줄바꿈(폭 width px)."""
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if cur and tw(t, role, size) > width:
            out.append(cur); cur = w
        else:
            cur = t
    if cur: out.append(cur)
    return out


def pen_box(x, y, w, h, sw=6):
    """빨간 펜으로 그은 네모(네 변 따로)."""
    return pen(x, y, x + w, y, sw) + pen(x + w, y, x + w, y + h, sw) + \
        pen(x + w, y + h, x, y + h, sw) + pen(x, y + h, x, y, sw)


def pen_under(x, y, w, sw=7):
    return pen(x - 4, y, x + w + 4, y + 2, sw)


def arrow_r(x1, x2, y, c=INK, sw=4):
    """잉크 가로 화살표(직선)."""
    return L(x1, y, x2 - 6, y, c, sw) + \
        f'<path d="M{x2 - 26} {y - 14} L{x2} {y} L{x2 - 26} {y + 14} Z" fill="{c}"/>'


def arrow_d(x, y1, y2, c=INK, sw=4):
    return L(x, y1, x, y2 - 6, c, sw) + \
        f'<path d="M{x - 14} {y2 - 26} L{x} {y2} L{x + 14} {y2 - 26} Z" fill="{c}"/>'


def glass(cx, cy, r=18, c=MUTE):
    """돋보기 아이콘(연결선 아님)."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="5"/>'
            f'<path d="M{cx + r * .7:.0f} {cy + r * .7:.0f} L{cx + r * 1.6:.0f} {cy + r * 1.6:.0f}" '
            f'stroke="{c}" stroke-width="7" stroke-linecap="round"/>')


# ───────────────────────── 2장 ─────────────────────────
def fig_2a():
    """C사 공시 여덟 건(최초·정정 6·해제)을 날짜순으로 — 어느 카드에서도 조사표의 이름은 '없음'."""
    md("4권 9장", "C사", "□□ 외 3인", "중간 양수인 '□□ 외 3인'", "2024년", "2024년 4월 24일",
       "5월 17일", "6월 25일", "6월 28일", "7월 8일", "7월 30일", "8월 14일", "여덟 건",
       "양수도 계약의 대상자 변경", "양수인의 잔금 미지급", "최초 공시와 같은 이름",
       "원문에서 찾지 못한 고유명사는 본문에 쓰지 않는다", "원문에 없음", "여덟 건 모두에서 찾지 못함")
    W, H = 2400, 1504; b = []
    y0 = head(b, "화면 재현 · 4권 9장 사례, C사 최대주주 변경", "공시 여덟 건을 다 열어도 그 이름은 없었다")

    # 위 띠: 조사표 한 줄
    b.append(card(80, y0, 1360, 200))
    b.append(T(128, y0 + 64, "처음 받은 조사표", "note", MUTE))
    b.append(T(128, y0 + 152, "중간 양수인", "head", INK, 500))
    xs = 128 + tw("중간 양수인", "head") + 72
    nm = "□□ 외 3인"
    b.append(T(xs, y0 + 152, nm, "head", INK, 700))
    nw = tw(nm, "head")
    b.append(pen_circle(xs + nw / 2, y0 + 136, nw / 2 + 36, 50))
    b.append(hand(1504, y0 + 92, "이 이름, 원문 어디에?", 80))
    b.append(hand(1504, y0 + 176, "→ 여덟 건 모두에서 찾지 못함", 68))

    # 문서 카드 8장(날짜순)
    cy = y0 + 312
    b.append(T(80, cy - 32, "접수번호로 내려받은 원문 여덟 건 · 날짜순 · 카드마다 ‘□□ 외 3인’을 찾은 결과", "note", SUB))
    docs = [("최초 공시", "4월 24일"), ("정정", "5월 17일"), ("정정", "5월 17일"), ("정정", "6월 25일"),
            ("정정", "6월 28일"), ("정정", "7월 8일"), ("정정", "7월 30일"), ("해제 공시", "8월 14일")]
    cw, gap, ch = 256, 16, 320
    x0 = (W - (8 * cw + 7 * gap)) // 2
    centers = []
    for i, (kind, d) in enumerate(docs):
        x = x0 + i * (cw + gap)
        centers.append(x + cw // 2)
        b.append(card(x, cy, cw, ch))
        b.append(T(x + 28, cy + 56, kind, "note", MUTE, 700))
        b.append(T(x + 28, cy + 112, "2024년", "note", SUB))
        b.append(T(x + 28, cy + 168, d, "head", INK, 700))
        b.append(L(x + 28, cy + 200, x + cw - 28, cy + 200, RULE, 3))
        # 찾기 결과 도장(회색)
        b.append(R(x + 28, cy + 224, cw - 56, 72, "none", MUTE, 3))
        b.append(glass(x + 70, cy + 254, 15))
        b.append(T(x + 112, cy + 274, "없음", "note", MUTE, 700))

    # 메모 두 개(6월 25일, 8월 14일 카드 아래) — 세로 지시선
    my = cy + ch + 96
    memos = [(3, ["6월 25일 정정 사유", "“양수도 계약의 대상자 변경”"], "바뀐 상대의 이름은 없음"),
             (7, ["8월 14일 해제 공시", "양수인 표기: 최초 공시와 같은 이름", "해제 사유 “양수인의 잔금 미지급”"], None)]
    boxes = [(184, 1000), (1256, 1064)]
    for (idx, lines, tail), (bx, bw) in zip(memos, boxes):
        cx = centers[idx]
        bh = 64 + 60 * len(lines) + (60 if tail else 0)
        b.append(L(cx, cy + ch + 10, cx, my, INK, 3))
        b.append(R(bx, my, bw, bh, CARD, INK, 3))
        for j, s in enumerate(lines):
            b.append(T(bx + 40, my + 72 + 60 * j, s, "body" if j else "note", INK if j else MUTE, 700 if j else 500))
        if tail:
            b.append(T(bx + 40, my + 72 + 60 * len(lines), tail, "note", SUB))
    b.append(T(80, H - 72, "막는 장치: 원문에서 찾지 못한 고유명사는 본문에 쓰지 않는다 · 회사 이름은 가림", "body", SUB, 500))
    return save("2a", W, H, b)


# ───────────────────────── 3장 ─────────────────────────
def fig_3a():
    """정정 13건 — 한 줄로 읽은 목록(위)과 계약별 두 갈래(아래)."""
    md("4권 11장", "D사", "[기재정정] 단일판매ㆍ공급계약체결", "열세 번", "정정 13건", "2024년 9월 10일",
       "2026년 3월 20일", "98억 원", "2024-07-19", "최근 매출액 대비 25.45%", "2025-01-30", "2025-01-22",
       "2025-06-30", "2025-06-27", "2025-09-30", "2025-09-25", "2026-01-31", "2026-01-30",
       "국내 2차전지 제조업", "최종 이행 결과 미확인", "다른 계약(130.9억·268.6억·61억 등)",
       "2026-03-20", "61억 원 계약", "98억 계약", "그사이 회사 이름까지 바뀌어", "2025년", "2026년")
    W, H = 2400, 1528; b = []
    y0 = head(b, "개념 그림 · 4권 11장 사례, D사 공급계약", "제목이 같은 정정 13건, 계약은 하나가 아니었다")

    # 위: 한 줄로 읽으면
    b.append(T(80, y0 + 16, "한 줄로 읽으면", "head", INK, 700))
    b.append(T(80 + tw("한 줄로 읽으면   ", "head"), y0 + 16,
               "같은 제목 “[기재정정] 단일판매ㆍ공급계약체결” 정정 13건", "note", SUB))
    n, bw, g = 13, 152, 16
    bx0 = (W - (n * bw + (n - 1) * g)) // 2
    by = y0 + 56
    for i in range(n):
        x = bx0 + i * (bw + g)
        b.append(R(x, by, bw, 112, CARD, INK, 3))
        b.append(R(x + 20, by + 24, 72, 16, MUTE))
        b.append(R(x + 20, by + 56, bw - 40, 12, BAND))
        b.append(R(x + 20, by + 80, bw - 64, 12, BAND))
    b.append(T(bx0, by + 168, "2024년 9월 10일", "note", MUTE))
    b.append(T(bx0 + n * bw + (n - 1) * g, by + 168, "2026년 3월 20일", "note", MUTE, anchor="end"))
    # 회색 말풍선
    q = "98억 원 계약이 열세 번 고쳐졌다?"
    qw = tw(q, "body") + 80
    qx = (W - qw) // 2
    b.append(R(qx, by + 128, qw, 80, BAND, MUTE, 3))
    b.append(T(W // 2, by + 182, q, "body", SUB, 500, "middle"))

    # 아래: 계약별로 나누면 — 시간축(비례)
    ay = by + 300
    b.append(L(80, ay - 24, 2320, ay - 24, RULE, 3))
    b.append(T(80, ay + 48, "계약별로 나누면", "head", INK, 700))
    X0, X1 = 160, 2216                                   # 2024-07-01 ~ 2026-04-01 (21개월)
    def X(y, m, d): return X0 + ((y - 2024) * 12 + (m - 7) + (d - 1) / 30) / 21 * (X1 - X0)

    # 레인 1
    l1 = ay + 216
    b.append(T(80, l1 - 104, "98억 원 계약 · 최초 2024-07-19 · 최근 매출액 대비 25.45%", "body", INK, 700))
    # 레인 1 끝: 결말 빈칸
    ew = tw("최종 이행 결과 미확인", "note") + 64
    b.append(R(2320 - ew, l1 - 152, ew, 72, CARD, MUTE, 3))
    b.append(f'<rect x="{2320 - ew}" y="{l1 - 152}" width="{ew:.0f}" height="72" fill="none" stroke="{MUTE}" stroke-width="3" stroke-dasharray="10 8"/>')
    b.append(T(2320 - ew / 2, l1 - 104, "최종 이행 결과 미확인", "note", SUB, 500, "middle"))
    pts = [((2024, 7, 19), "2024-07-19", ["종료일", "2025-01-30"]),
           ((2025, 1, 22), "2025-01-22", ["→ 2025-06-30"]),
           ((2025, 6, 27), "2025-06-27", ["→ 2025-09-30"]),
           ((2025, 9, 25), "2025-09-25", ["→ 2026-01-31"]),
           ((2026, 1, 30), "2026-01-30", ["계약 상대 공개", "국내 2차전지 제조업"])]
    xa, xb = X(*pts[0][0]), X(*pts[-1][0])
    b.append(L(xa, l1, xb, l1, INK, 6))
    for (ymd, dlab, chg) in pts:
        x = X(*ymd)
        b.append(f'<circle cx="{x:.0f}" cy="{l1}" r="16" fill="{INK}"/>')
        last = ymd == (2026, 1, 30)
        b.append(T(x, l1 - 36, dlab, "note", MUTE, 500, "middle"))
        for j, s in enumerate(chg):
            b.append(T(X(2026, 3, 20) - 48 if last else x, l1 + 64 + 48 * j, s, "note", INK,
                       700 if j == len(chg) - 1 else 500, "end" if last else "middle"))
    # 레인 1의 빈자리(2026-03-20)
    xm = X(2026, 3, 20)
    b.append(f'<circle cx="{xm:.0f}" cy="{l1}" r="16" fill="{PAPER}" stroke="{MUTE}" stroke-width="3" stroke-dasharray="6 6"/>')

    # 두 레인 사이 표시
    b.append(T(80, l1 + 200, "그사이 회사 이름까지 바뀌어 목록으로는 묶어 보기 어려움", "note", MUTE))

    # 레인 2
    l2 = l1 + 360
    b.append(T(80, l2 - 72, "다른 계약(130.9억·268.6억·61억 등)", "body", SUB, 700))
    b.append(L(X(2024, 9, 10), l2, xm - 24, l2, MUTE, 4, "14 12"))
    b.append(T((X(2024, 9, 10) + xm) / 2, l2 - 16, "…", "body", MUTE, 700, "middle"))
    b.append(f'<circle cx="{xm:.0f}" cy="{l2}" r="16" fill="{SUB}"/>')
    b.append(T(xm - 56, l2 + 72, "2026-03-20 · 61억 원 계약", "note", INK, 700, "end"))
    # 빨간 펜: 레인 1에서 빠져 레인 2로 간 점
    b.append(pen_arrow(xm, l1 + 28, xm, l2 - 36, 6))
    b.append(pen_circle(xm, l2, 40, 40))
    b.append(hand(xm - 40, l1 + 232, "98억 계약의 정정이 아님", 72, "end"))

    # 연도 눈금
    ry = l2 + 152
    b.append(L(X0, ry, X1, ry, RULE, 3))
    for yy in (2025, 2026):
        x = X(yy, 1, 1)
        b.append(L(x, ry - 12, x, ry + 12, MUTE, 3))
        b.append(T(x, ry + 56, f"{yy}년", "note", MUTE, 500, "middle"))
    return save("3a", W, H, b)


# ───────────────────────── 4장 ─────────────────────────
def fig_4a():
    """질문 개수가 적힌 다섯 곳 × 시각 네 칸 — 원고와 어긋난 칸만 빨간 펜."""
    md("4권", "11월 22일 저녁", "초고 v0.4", "30분쯤 뒤", "11월 23일 아침", "원고 v1.0", "26분 뒤",
       "31", "37", "48", "59", "AI 질문 카드 31개 수록", "AI 질문 카드 37개 수록",
       "부록 · AI 질문 카드 31 / 유리·불리 체크리스트 48 / 용어 57", "12월 6일", "37과 59",
       "부록 A", "개수는 기억해서 적지 않고 낼 때마다 원고에서 다시 센다")
    W, H = 2400, 1496; b = []
    y0 = head(b, "숫자 그림 · 4권 질문 개수가 적힌 곳, 시각별", "원고는 37로 자랐는데 표지와 소개문은 31에 머물렀다")
    lx, lw = 80, 640
    cols = [("11월 22일 저녁", "초고 v0.4"), ("30분쯤 뒤", "정식 조판·표지"),
            ("11월 23일 아침", "원고 v1.0(부록 보강)"), ("26분 뒤", "제목 변경")]
    cw = (2320 - (lx + lw)) // 4
    rows = [("본문 질문", "‘>’로 시작하는 줄", ["37", "37", "37", "37"]),
            ("부록 A 질문 카드", "", ["31", "31", "37", "37"]),
            ("표지 스티커", "", ["—", "31", "31", "37"]),
            ("등록 소개문", "질문·체크리스트", ["—", "31·48", "31·48", "37·59"]),
            ("미리보기 PDF 목차", "질문·체크리스트", ["—", "31·48", "31·48", "31·48"])]
    ty = y0 + 8
    hh, rh = 136, 144
    b.append(R(lx, ty, 2240, hh + rh * len(rows), CARD, INK, 4))
    b.append(R(lx, ty, 2240, hh, "#F3F5F6"))
    for i, (a, c) in enumerate(cols):
        x = lx + lw + i * cw
        b.append(L(x, ty, x, ty + hh + rh * len(rows), RULE, 3))
        b.append(T(x + cw / 2, ty + 60, a, "body", INK, 700, "middle"))
        b.append(T(x + cw / 2, ty + 110, c, "note", MUTE, 500, "middle"))
    b.append(L(lx, ty + hh, lx + 2240, ty + hh, INK, 3))
    b.append(T(lx + 40, ty + 84, "숫자가 적힌 곳", "note", MUTE, 700))
    for r, (name, sub, vals) in enumerate(rows):
        y = ty + hh + r * rh
        if r: b.append(L(lx, y, lx + 2240, y, RULE, 3))
        b.append(T(lx + 40, y + (72 if sub else 88), name, "body", INK, 700))
        if sub: b.append(T(lx + 40, y + 120, sub, "note", MUTE))
        for i, v in enumerate(vals):
            x = lx + lw + i * cw
            col = MUTE if v == "—" else INK
            b.append(T(x + cw / 2, y + 96, v, size=56, fill=col, w=700, anchor="middle"))
    # 원고와 어긋난 칸: 3번째 칸의 줄 3~5(하나로 묶어), 4번째 칸의 줄 5
    x3 = lx + lw + 2 * cw
    y3 = ty + hh + 2 * rh
    b.append(pen_box(x3 + 16, y3 + 14, cw - 32, rh * 3 - 28))
    x4 = lx + lw + 3 * cw
    y5 = ty + hh + 4 * rh
    b.append(pen_box(x4 + 16, y5 + 14, cw - 32, rh - 28))
    by = ty + hh + rh * len(rows)
    b.append(hand(2320, by + 92, "12월 6일에야 37과 59로 고침", 72, "end"))
    b.append(T(80, by + 80, "빨간 네모: 그 시각 원고와 어긋난 칸", "note", MUTE))
    b.append(T(80, H - 72, "막는 장치: 개수는 기억해서 적지 않고 낼 때마다 원고에서 다시 센다", "body", SUB, 500))
    return save("4a", W, H, b)


# ───────────────────────── 5장 ─────────────────────────
def fig_5a():
    """고치기 전·후 대시보드 칸 + 같은 눈금의 수직선 두 개(허용 범위 띠)."""
    md("2026년 6월 6일", "코스피 3개월", "코스피 6개월", "+133%", "-151%", "±70% 이내", "−95% ~ +400%",
       "'—'", "10mo", "1y", "같은 호출, 같은 기간", "기준 지수 3개월·6개월 수익률", "개별 종목 3개월·6개월 수익률", "0")
    W, H = 2400, 1520; b = []
    y0 = head(b, "숫자 그림 · 시세 대시보드, 2026년 6월 6일", "범위를 벗어난 값은 숫자 대신 ‘—’로 띄운다")

    def screen(x, y, label, vals, mark=False):
        w, h = 1000, 312
        b.append(T(x, y + 8, label, "body", INK, 700))
        b.append(card(x, y + 40, w, h - 40))
        tiles = [("코스피 3개월", vals[0]), ("코스피 6개월", vals[1]), ("RS 6개월", vals[2])]
        tw_ = (w - 4 * 32) // 3
        for i, (t, v) in enumerate(tiles):
            tx = x + 32 + i * (tw_ + 32)
            b.append(R(tx, y + 72, tw_, 208, "#F3F5F6", RULE, 3))
            b.append(T(tx + 24, y + 128, t, "note", MUTE, 500))
            b.append(T(tx + 24, y + 240, v, size=72, fill=INK if v != "…" else MUTE, w=700))
            if mark and v == "+133%":
                vw = tw(v, size=72)
                b.append(pen_circle(tx + 24 + vw / 2, y + 214, vw / 2 + 28, 50))
    sy = y0 + 8
    screen(80, sy, "고치기 전 화면", ["…", "+133%", "-151%"], mark=True)
    screen(1320, sy, "고친 뒤 화면(가드가 걸린 모습)", ["…", "—", "—"])
    b.append(arrow_r(1112, 1288, sy + 200))

    # 수직선 두 개(같은 눈금: −100% ~ +450%)
    X0, X1, lo, hi = 160, 2240, -100, 450
    def X(v): return X0 + (v - lo) / (hi - lo) * (X1 - X0)
    def line(y, label, a, c, blab):
        b.append(T(80, y - 112, label, "body", INK, 700))
        b.append(R(X(a), y - 40, X(c) - X(a), 80, BAND))
        b.append(L(X(a), y - 40, X(a), y + 40, MUTE, 3)); b.append(L(X(c), y - 40, X(c), y + 40, MUTE, 3))
        b.append(L(X0, y, X1, y, INK, 4))
        b.append(L(X(0), y - 16, X(0), y + 16, INK, 4))
        b.append(T(X(0), y + 80, "0", "note", MUTE, 500, "middle"))
        b.append(T((X(a) + X(c)) / 2, y - 56, blab, "note", SUB, 700, "middle"))
    l1 = sy + 512
    line(l1, "기준 지수 6개월 수익률", -70, 70, "허용 ±70% 이내")
    b.append(f'<circle cx="{X(133):.0f}" cy="{l1}" r="18" fill="{RED}"/>')
    b.append(T(X(133), l1 - 40, "+133%", "body", RED, 700, "middle"))
    b.append(T(X(133) - 24, l1 + 80, "범위 밖 → 시장 칸과 모든 종목의 RS를 ‘—’로", "note", INK, 700))
    l2 = l1 + 304
    line(l2, "개별 종목 6개월 수익률", -95, 400, "허용 −95% ~ +400%")
    b.append(T(X1, l2 + 80, "범위 밖 → 그 종목의 RS 칸만 비움", "note", SUB, 500, "end"))

    # 원인 메모
    my = l2 + 160
    b.append(R(80, my, 2240, 136, CARD, RULE, 3))
    b.append(T(120, my + 56, "원인", "note", MUTE, 700))
    b.append(T(120, my + 108, "기준 지수 시세를 기간값 ‘10mo’로 받음 — 라이브러리가 모르는 값. "
               "고친 뒤: 종목과 같은 호출, 같은 기간(‘1y’)으로", "note", INK, 500))
    return save("5a", W, H, b)


# ───────────────────────── 6장 ─────────────────────────
def fig_6a():
    """검색 요약 화면(링크 10개 + 출처 없는 요약 네 줄) → 줄마다 원문 대조 결과."""
    s1 = "2025년 말 국내 증권사 31곳 가운데 28곳의 매도 의견 비율이 0%"
    s2 = "2015년 투자의견 비율 공시제 도입 첫해에는 국내 매도 비율이 5.1%였고, 이후 국내 매도 의견은 크게 줄었습니다."
    s3a, s3b = "국내 매도 비율 0.1% 안팎", "기사에 연도가 명시되어 있지 않아 정확한 연도는 확인되지 않습니다"
    s4a, s4b = "2026년 6월 말 기준으로 매도 비율이 3.3%", "집계 범위나 산정 방식이 다른 것으로 보입니다"
    md("5권 1장", "11월 25일", "기사 링크 열 개", s1, s2, s3a, s3b, s4a, s4b, "원문 확인", "보도 기준", "삭제",
       "같은 시기 0.4%(2015.6~9) 보도", "원문을 열기 전의 숫자는 '보도 기준'으로 적어 두고 숫자마다 집계 범위와 기준일을 붙인다")
    W, H = 2400, 1640; b = []
    y0 = head(b, "화면 재현 · 5권 1장 초고, 11월 25일 검색 요약", "출처 없이 한 덩어리로 온 숫자들, 원문을 열자 갈렸다")
    cx, cw = 80, 1440
    b.append(card(cx, y0, cw, 1080))
    b.append(T(cx + 48, y0 + 64, "검색 요약", "note", MUTE, 700))
    b.append(T(cx + cw - 48, y0 + 64, "기사 링크 열 개 · 제목·매체 가림", "note", MUTE, 500, "end"))
    # 링크 10개: 회색 줄(2열 × 5)
    for i in range(10):
        c, r = divmod(i, 5)
        lx = cx + 48 + c * 680
        ly = y0 + 104 + r * 32
        b.append(R(lx, ly, 24, 16, RULE))
        b.append(R(lx + 40, ly, 560 - (i * 37 % 160), 16, BAND))
    b.append(L(cx + 48, y0 + 280, cx + cw - 48, y0 + 280, RULE, 3))
    # 요약 네 줄
    tx, twid = cx + 48, cw - 96
    entries = [[s1], [s2], [s3a + " — " + s3b], [s4a + " — " + s4b]]
    ys = []
    y = y0 + 352
    for k, e in enumerate(entries):
        lines = wrap(e[0], twid, size=40)
        ys.append((y, len(lines)))
        for j, s in enumerate(lines):
            b.append(T(tx, y + j * 56, s, size=40, fill=INK, w=500))
        if k == 1:   # 5.1% 줄: 빨간 취소선
            for j, s in enumerate(lines):
                b.append(pen_strike(tx, y + j * 56, tw(s, size=40), 40))
        y += len(lines) * 56 + 72
    b.append(T(tx, y0 + 1040, "문장 끝에 출처 표시 없음 — 어느 기사의 숫자인지 요약만으로는 알 수 없다", "note", MUTE))

    # 오른쪽: 원문 대조 결과
    rx = 1600
    b.append(T(rx, y0 + 64, "원문을 연 뒤", "note", MUTE, 700))
    tags = [("원문 확인", INK, None),
            (None, None, None),
            ("연도 미상", SUB, "어느 해, 누구를 셌는지 모름"),
            ("집계 범위가 다른 숫자", SUB, "0.1%와 바로 비교할 수 없음")]
    for k, ((yy, n), (t, c, sub)) in enumerate(zip(ys, tags)):
        if k == 1:
            b.append(hand(rx, yy + 4, "원문 기사에 없음 → 삭제", 76))
            b.append(hand(rx, yy + 88, "같은 시기 0.4%(2015.6~9) 보도", 64))
            continue
        bw = tw(t, "body") + 56
        b.append(R(rx, yy - 44, bw, 64, CARD, c, 4))
        b.append(T(rx + 28, yy + 2, t, "body", c, 700))
        if sub: b.append(T(rx, yy + 72, sub, "note", MUTE))
    # 아래 띠
    by = y0 + 1144
    b.append(R(80, by, 2240, 104, "#F3F5F6", RULE, 3))
    b.append(T(120, by + 66, "막는 장치: 원문을 열기 전의 숫자는 ‘보도 기준’으로 적어 두고 숫자마다 집계 범위와 기준일을 붙인다", "note", INK, 700))
    return save("6a", W, H, b)


# ───────────────────────── 7장 ─────────────────────────
def fig_7a():
    """제목의 97% “매수” vs 본문 정의(유지·하향·상향 = 100%) + 초고 문장 빨간 펜."""
    md("97% “매수”", "97.16%", "1.51%", "1.33%", "73만5,162건", "2015~2024년", "2000~2024년", "자본시장연구원",
       "5권 1장", "직전 의견을 그대로 두고", "매수냐 중립이냐 매도냐", "100%",
       "열 편 가운데 아홉 편 넘게 '매수'를 붙이고 백 편 가운데 한두 편만 의견을 내리는 셈입니다.",
       "열 편 가운데 아홉 편 넘게 직전 의견을 그대로 두고")
    W, H = 2400, 1544; b = []
    y0 = head(b, "숫자 그림 · 5권 1장, 리포트 투자의견", "97.16%는 ‘매수’의 비율이 아니라 ‘유지’의 비율")
    # 위 단: 기사 제목
    b.append(T(80, y0 + 8, "기사 제목", "body", INK, 700))
    b.append(card(80, y0 + 40, 2240, 168))
    b.append(R(128, y0 + 108, 360, 28, BAND))
    b.append(T(536, y0 + 152, "97% “매수”", size=88, fill=INK, w=700))
    b.append(R(536 + tw("97% “매수”", size=88) + 48, y0 + 108, 600, 28, BAND))
    b.append(T(2272, y0 + 136, "나머지 문구·매체명 가림", "note", MUTE, 500, "end"))

    # 아래 단: 본문의 정의 — 100% 막대
    dy = y0 + 312
    b.append(T(80, dy, "본문의 정의: 직전 의견과 비교해 바뀌었는가", "body", INK, 700))
    bx, bw, by, bh = 160, 2080, dy + 128, 112
    seg = [(97.16, "유지", SUB), (1.51, "하향", MUTE), (1.33, "상향", "#8E949A")]
    x = bx
    xs = []
    for v, lab, c in seg:
        w = bw * v / 100
        b.append(R(x, by, w, bh, c))
        xs.append((x, w))
        x += w
    b.append(R(bx, by, bw, bh, "none", INK, 4))
    b.append(T(bx + 40, by + 74, "직전 의견 유지 97.16%", size=56, fill=CARD, w=700))
    # 하향(아래)·상향(위) 지시선: 꺾인 직선
    (hx, hw), (sx, sw) = xs[1], xs[2]
    hc, sc = hx + hw / 2, sx + sw / 2
    b.append(L(hc, by + bh, hc, by + bh + 56, INK, 3)); b.append(L(hc, by + bh + 56, 1880, by + bh + 56, INK, 3))
    b.append(T(1856, by + bh + 70, "하향 1.51%", "body", INK, 700, "end"))
    b.append(L(sc, by, sc, by - 48, INK, 3)); b.append(L(sc, by - 48, 1880, by - 48, INK, 3))
    b.append(T(1856, by - 34, "상향 1.33%", "body", INK, 700, "end"))
    b.append(T(bx, by + bh + 72, "세 칸을 더하면 100%", "note", SUB, 700))
    b.append(T(bx, by + bh + 128, "2015~2024년 리포트 · 자본시장연구원 연구(2000~2024년 리포트 73만5,162건 분석)", "note", MUTE))

    # 다른 자: 점선 빈 막대
    ey = by + bh + 232
    b.append(f'<rect x="{bx}" y="{ey}" width="{bw}" height="96" fill="none" stroke="{MUTE}" stroke-width="3" stroke-dasharray="14 10"/>')
    for k, lab in enumerate(["매수", "중립", "매도"]):
        b.append(T(bx + bw * (k + .5) / 3, ey + 62, lab, "body", MUTE, 500, "middle"))
        if k: b.append(L(bx + bw * k / 3, ey, bx + bw * k / 3, ey + 96, MUTE, 3, "8 8"))
    b.append(T(bx, ey + 152, "‘매수냐 중립이냐 매도냐’는 다른 기준 — 이 연구는 이 자로 재지 않았다", "note", SUB, 500))

    # 맨 아래: 초고 문장 빨간 펜
    fy = ey + 272
    b.append(L(80, fy - 64, 2320, fy - 64, RULE, 3))
    b.append(T(80, fy, "초고", "note", MUTE, 700))
    a = "열 편 가운데 아홉 편 넘게"
    s = "‘매수’를 붙이고"
    c = " 백 편 가운데 한두 편만 의견을 내리는 셈입니다."
    x = 80 + tw("초고   ", "note")
    b.append(T(x, fy, a, "body", INK, 500)); x2 = x + tw(a + " ", "body")
    b.append(T(x2, fy, s, "body", INK, 500)); sw_ = tw(s, "body")
    b.append(pen_strike(x2, fy, sw_, 42))
    b.append(T(x2 + sw_ + tw(" ", "body"), fy, c.strip(), "body", INK, 500))
    b.append(hand(x2, fy + 92, "→ 직전 의견을 그대로 두고", 80))
    return save("7a", W, H, b)


# ───────────────────────── 8장 ─────────────────────────
def fig_8a():
    """소개문 / 원고 / 생성기 세 칸 — 어미 차이와 멈춘 생성기."""
    md("『질문이 바뀌면 경제가 보인다』", "11월 26일", "등록 소개문", "프롤로그", "저자의 노트",
       "무엇과 무엇이 연결되어 있지?", "내 계좌에는 어떤 의미지?",
       "무엇과 무엇이 연결되어 있는가?", "마지막으로 내 계좌에는 어떤 의미인가.",
       "AssertionError: 원고에 없음: 무엇과 무엇이 연결되어 있지", "내 계좌에는 어떤 의미인가", "물음표 없이")
    W, H = 2400, 1288; b = []
    y0 = head(b, "화면 재현 · 『질문이 바뀌면 경제가 보인다』 카드뉴스, 11월 26일", "뜻은 같아도 어미가 다르면 생성기는 멈춘다")
    cw, g = 704, 64
    xs = [80, 80 + cw + g, 80 + 2 * (cw + g)]
    top, ch = y0 + 88, 624
    heads = [("등록 소개문", "책을 소개하는 글"), ("원고", "책 본문"), ("생성기", "카드 그리기 전 검사")]
    for x, (h, s) in zip(xs, heads):
        b.append(T(x, top - 32, h, "head", INK, 700))
        b.append(T(x + tw(h + "  ", "head"), top - 32, s, "note", MUTE))
    # 소개문 칸
    def quote_block(x, y, pre, diff, post, src, red):
        """pre + diff + post 를 두 줄로: 1줄 pre, 2줄 diff+post(어미 차이 밑줄)."""
        b.append(T(x, y, pre, "body", INK, 500))
        b.append(T(x, y + 64, diff + post, "body", INK, 700))
        dw = tw(diff, "body")
        if red: b.append(pen_under(x, y + 82, dw))
        else: b.append(L(x, y + 82, x + dw, y + 82, INK, 5))
        if src: b.append(T(x, y + 132, src, "note", MUTE))
    for x in xs: b.append(card(x, top, cw, ch))
    x = xs[0] + 48
    quote_block(x, top + 112, "“무엇과 무엇이 연결되어", "있지", "?”", None, True)
    quote_block(x, top + 400, "“내 계좌에는 어떤", "의미지", "?”", None, True)
    x = xs[1] + 48
    quote_block(x, top + 112, "“무엇과 무엇이 연결되어", "있는가", "?”", "프롤로그", False)
    quote_block(x, top + 400, "“마지막으로 내 계좌에는 어떤", "의미인가", ".”", "저자의 노트", False)
    # 칸 사이 ≠
    for yy in (top + 160, top + 448):
        b.append(T(xs[1] - g / 2, yy, "≠", "head", INK, 700, "middle"))
    # 터미널
    x = xs[2]
    b.append(R(x + 32, top + 48, cw - 64, 400, INK))
    lines = [("$ …", "#C9CED3"), ("AssertionError:", "#FFFFFF"), ("원고에 없음:", "#FFFFFF"),
             ("무엇과 무엇이", "#FFFFFF"), ("연결되어 있지", "#FFFFFF")]
    for j, (s, c) in enumerate(lines):
        b.append(T(x + 64, top + 120 + 64 * j, s, size=38, fill=c, w=500, font=MONO))
    b.append(R(x + 32, top + 488, cw - 64, 96, "#F3F5F6", MUTE, 3))
    b.append(T(x + cw / 2, top + 550, "카드 그리기 중단", "body", MUTE, 700, "middle"))
    # 아래: 고친 뒤
    by = top + ch + 112
    b.append(L(80, by - 64, 2320, by - 64, RULE, 3))
    b.append(T(80, by, "고친 뒤 카드 상자: “무엇과 무엇이 연결되어 있는가?” — 원고 표기 그대로", "body", INK, 700))
    b.append(T(80, by + 64, "검사 목록에는 ‘내 계좌에는 어떤 의미인가’가 물음표 없이 들어 있다(원고는 마침표, 카드는 물음표)", "note", SUB))
    return save("8a", W, H, b)


FIGS = {k[4:]: v for k, v in dict(globals()).items() if k.startswith("fig_") and k[4:] in
        ("2a", "3a", "4a", "5a", "6a", "7a", "8a")}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    for k in want:
        print(FIGS[k]())
    print(f"must_be_in_md 검사 문자열 {len(CHECKED)}개(중복 제외 {len(set(CHECKED))}개)")

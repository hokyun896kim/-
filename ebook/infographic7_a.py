# -*- coding: utf-8 -*-
"""
book7 『말하기 전에 AI와 한 번』 본문 그림 — 프롤로그·1~7장(ig7_p1, ig7_1a … ig7_7a).
스타일·도우미는 infographic7.py(고치지 않음). 명세: plans/book7_drafts/part1_그림.md, part2_그림.md
실행: python3 infographic7_a.py [p1 1a …]
"""
import itertools, math, sys
from infographic7 import *

M = 80                      # 바깥 여백
RIGHT = 2400 - M
VIRT = "가상의 상황 · 2026-12-07 AI(Claude) 상대역 연습 기록. 연습자 대사는 설명용 가상 대사"


# ───────────────────────── 도우미 ─────────────────────────
def LH(size): return int(size * 1.42)

def wrap(s, width, size):
    """한국어 어절(띄어쓰기) 단위 줄 나눔. 한 어절이 너무 길 때만 글자 단위로 자른다."""
    out, cur = [], ""
    for tok in str(s).split(" "):
        t = tok if not cur else cur + " " + tok
        if tw(t, size=size) <= width:
            cur = t; continue
        if cur: out.append(cur)
        cur = tok
        while tw(cur, size=size) > width:
            i = len(cur)
            while i > 1 and tw(cur[:i], size=size) > width: i -= 1
            out.append(cur[:i]); cur = cur[i:]
    if cur: out.append(cur)
    return out

def RR(x, y, w, h, r=20, fill=CARD, stroke=None, sw=3, dash=None):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{r}" fill="{fill}"{st}{d}/>'

def _bubble_path(x, y, w, h, r=24, tail=None):
    d = f"M{x+r} {y} H{x+w-r} Q{x+w} {y} {x+w} {y+r} V{y+h-r} Q{x+w} {y+h} {x+w-r} {y+h}"
    if tail == "r": d += f" H{x+w-40} L{x+w-32} {y+h+28} L{x+w-80} {y+h}"
    if tail == "l": d += f" H{x+80} L{x+32} {y+h+28} L{x+40} {y+h}"
    d += f" H{x+r} Q{x} {y+h} {x} {y+h-r} V{y+r} Q{x} {y} {x+r} {y} Z"
    return d

def bubble(x, y, w, text=None, size=40, fill=CARD, stroke=INK, tail=None, pad=28, color=INK,
           weight=500, lines=None, fit=False, align="l", sw=3, lh=None):
    """말풍선. (svg, h, lines, baselines, x_text) 반환."""
    lines = lines or wrap(text, w - 2 * pad, size)
    if fit:
        w = min(w, max(tw(l, size=size) for l in lines) + 2 * pad + 4)
        if align == "r": x = x - w     # x를 오른쪽 끝으로 받은 경우
    lh = lh or LH(size)
    h = 2 * pad + int(size * 1.08) + lh * (len(lines) - 1)
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    out = [f'<path d="{_bubble_path(x, y, w, h, 24, tail)}" fill="{fill}"{st} stroke-linejoin="round"/>']
    bys = []
    for i, l in enumerate(lines):
        by = y + pad + int(size * .88) + i * lh
        out.append(T(x + pad, by, l, size=size, fill=color, w=weight)); bys.append(by)
    return "".join(out), h, lines, bys, x + pad, w

def sub_x(x0, line, sub, size):
    i = line.index(sub)
    xa = x0 + tw(line[:i], size=size)
    return xa, xa + tw(sub, size=size)

def under(x0, by, line, sub, size, c=INK, sw=4, off=14):
    xa, xb = sub_x(x0, line, sub, size)
    return L(xa, by + off, xb, by + off, c, sw)

def head_poly(x2, y2, ang, c=INK, sw=4, hl=22):
    p1 = (x2 - hl * math.cos(ang - .5), y2 - hl * math.sin(ang - .5))
    p2 = (x2 - hl * math.cos(ang + .5), y2 - hl * math.sin(ang + .5))
    return (f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{x2:.1f} {y2:.1f} L{p2[0]:.1f} {p2[1]:.1f}" fill="none" '
            f'stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

def poly(pts, c=INK, sw=4, dash=None, arrow=True):
    """직각 꺾은선(가로·세로만) + 끝 화살촉."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    path = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    out = f'<path d="{path}" stroke="{c}" stroke-width="{sw}" fill="none" stroke-linejoin="round"{d}/>'
    if arrow:
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        out += head_poly(xb, yb, math.atan2(yb - ya, xb - xa), c, sw)
    return out

def ink_arrow(x1, y1, x2, y2, sw=6):
    """손으로 그은 먹색 화살표(가로·세로)."""
    a = math.atan2(y2 - y1, x2 - x1)
    return pen(x1, y1, x2, y2, sw, c=INK) + head_poly(x2, y2, a, INK, sw, 28)

def num_dot(cx, cy, n, r=28, fill=INK):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>' +
            T(cx, cy + 13, str(n), size=36, fill=CARD, w=700, anchor="middle"))

def stamp(cx, cy, text, c=INK, size=40, rot=-4, pad=24):
    w = tw(text, size=size) + 2 * pad; h = size + 2 * pad - 8
    return (f'<g transform="rotate({rot} {cx:.0f} {cy:.0f})">' +
            R(cx - w / 2, cy - h / 2, w, h, "none", c, 4) + R(cx - w / 2 + 8, cy - h / 2 + 8, w - 16, h - 16, "none", c, 2) +
            T(cx, cy + size * .36, text, size=size, fill=c, w=700, anchor="middle") + "</g>")

def foot(b, H, text, y=None):
    b.append(T(M, y or H - 56, text, size=36, fill=MUTE, w=500))


# ───────────────────────── 프롤로그 ─────────────────────────
def fig_p1():
    """세 단계 흐름: 상대역 카드 → 세 번 연습 → 한 번 복기 → 들고 갈 카드."""
    ask = "내 대사 중에 약했던 문장 3개와 그 이유, 그리고 다음 연습에서 쓸 더 나은 첫 문장을 알려 줘."
    must_be_in_md("상대역 카드", "세 번 연습", "한 번 복기", "들고 갈 카드", "부드러운 상대", "보통 상대", "까다로운 상대",
                  "약했던 문장", "연습 끝.", ask, "첫 문장, 핵심 숫자와 조건, 물러설 선, 예상 반론 세 개",
                  "역할", "원하는 것", "받는 압박", "말버릇", "절대 못 받는 조건", "양보할 수 있는 것", "같은 대본")
    W, H = 2400, 1376; b = []
    y0 = head(b, "개념 그림 · 이 책의 세 단계", "카드를 쓰고, 세 번 부딪히고, 한 장만 들고 간다")
    cw, gap = 488, 96
    xs = [M + i * (cw + gap) for i in range(4)]
    names = ["상대역 카드", "세 번 연습", "한 번 복기", "들고 갈 카드"]
    for i, (x, n) in enumerate(zip(xs, names)):
        b.append(num_dot(x + 28, y0 + 8, i + 1))
        b.append(T(x + 76, y0 + 26, n, "head", INK, 700))
    ct = y0 + 96

    # 칸 1: 상대역 카드(칸 이름만)
    x = xs[0]
    CH = 880
    b.append(card(x, ct, cw, CH))
    for i, lab in enumerate(["역할", "원하는 것", "받는 압박", "말버릇", "절대 못 받는 조건", "양보할 수 있는 것"]):
        ry = ct + 40 + i * 136
        b.append(T(x + 32, ry + 48, lab, size=40, fill=INK, w=700))
        b.append(L(x + 32, ry + 104, x + cw - 32, ry + 104, RULE, 3))

    # 칸 2: 같은 대본 → 세 상대
    x = xs[1]
    b.append(card(x, ct, cw, 200))
    b.append(T(x + 32, ct + 64, "같은 대본", size=40, fill=INK, w=700))
    for k, ln in enumerate([400, 340, 380]):
        b.append(L(x + 32, ct + 108 + k * 30, x + 32 + ln, ct + 108 + k * 30, RULE, 8))
    bx, bh = x + 112, 128
    bys = [ct + 296 + i * 176 for i in range(3)]
    b.append(L(x + 56, ct + 210, x + 56, bys[-1] + bh / 2, INK, 4))
    for i, (by, who) in enumerate(zip(bys, ["부드러운 상대", "보통 상대", "까다로운 상대"])):
        b.append(L(x + 56, by + bh / 2, bx, by + bh / 2, INK, 4))
        b.append(RR(bx, by, cw - 112, bh, 24, CARD, INK, 3))
        b.append(T(bx + 32, by + bh / 2 + 15, who, size=40, fill=INK, w=500))
        b.append(num_dot(x + 56, by + bh / 2, i + 1, 26))
    b.append(T(x + cw / 2, bys[-1] + bh + 76, "대본은 연습용", size=36, fill=MUTE, w=500, anchor="middle"))

    # 칸 3: 연습 끝 → 복기 요청
    x = xs[2]
    s, h, *_ = bubble(x, ct, cw, "“연습 끝.”", size=40, fill=GRID, stroke=None)
    b.append(s)
    b.append(ink_arrow(x + cw / 2, ct + h + 16, x + cw / 2, ct + h + 92, 5))
    my = ct + h + 112
    lines = ["“내 대사 중에 약했던 문장", "3개와 그 이유, 그리고", "다음 연습에서 쓸 더 나은", "첫 문장을 알려 줘.”"]
    assert " ".join(lines) == "“" + ask + "”"

    mh = 96 + LH(40) * len(lines) + 16
    b.append(card(x, my, cw, mh))
    b.append(T(x + 32, my + 60, "복기 요청", size=36, fill=MUTE, w=700))
    for i, l in enumerate(lines):
        b.append(T(x + 32, my + 132 + i * LH(40), l, size=40, fill=INK, w=500))
    oy = my + mh + 112
    b.append(ink_arrow(x + cw / 2, my + mh + 24, x + cw / 2, oy - 16, 5))
    b.append(RR(x, oy, cw, ct + CH - oy, 16, PAPER, SUB, 3, "12 10"))
    b.append(T(x + 32, oy + 58, "복기가 돌려주는 것", size=36, fill=MUTE, w=700))
    b.append(T(x + 32, oy + 120, "약했던 문장 3개와 이유", size=38, fill=INK, w=500))
    b.append(T(x + 32, oy + 176, "다음에 쓸 첫 문장", size=38, fill=INK, w=500))

    # 칸 4: 들고 갈 카드(큐카드)
    x = xs[3]
    b.append(card(x, ct, cw, CH))
    ry = ct + 40
    for lab, n in [("첫 문장", 2), ("핵심 숫자와 조건", 2), ("물러설 선", 1), ("예상 반론 세 개", 3)]:
        b.append(T(x + 32, ry + 48, lab, size=40, fill=INK, w=700))
        for k in range(n):
            yy = ry + 104 + k * 58
            if lab.startswith("예상"):
                b.append(T(x + 32, yy - 8, str(k + 1), size=36, fill=MUTE, w=700))
                b.append(L(x + 72, yy, x + cw - 32, yy, RULE, 3))
            else:
                b.append(L(x + 32, yy, x + cw - 32, yy, RULE, 3))
        ry += 104 + (n - 1) * 58 + 48
    b.append(tape(x + cw - 40, ct + 16, 176, 48, 32))

    # 칸 사이 화살표(손그림)
    ay = ct + 400
    for i in range(3):
        b.append(ink_arrow(xs[i] + cw + 18, ay, xs[i + 1] - 22, ay, 6))
    return save("p1", W, H, b)


# ───────────────────────── 1장 ─────────────────────────
def fig_1a():
    """같은 연습자 대사, 카드 없는 팀장(기록 01)과 카드 받은 팀장(기록 02)의 답."""
    rows = [
        ("첫 대사",
         "… 다음 달부터 일주일에 하루 재택근무를 해 보고 싶어서요.",
         "… 갑자기 무슨 일 있어요? …",
         "… 요즘 본부장님이 출근 얘기를 자주 하시는 거 알죠? …", None),
        ("세 번째 대사",
         "요일은 월요일이 좋을 것 같아요.\u00a0…",
         "월요일은 좀 곤란한데요. 주간회의가 월요일 아침이잖아요. … 수요일이나 금요일 같은 날.",
         "취지는 아는데… 월요일은 안 돼요. 주간 회의가 월요일이랑 목요일에 다 몰려 있잖아요.", None),
        ("네 번째 대사",
         "그럼 석 달만 시범으로 해 보고, 재택한 날 끝낸 일을 그날 저녁에 팀 메신저에 올리면 어떨까요?",
         "석 달 시범에 그날 저녁 보고라… 그렇게 하면 나도 위에 설명하기가 훨씬 편하겠네요. …",
         None, ["… 검토는 해 볼 수 있겠네요.", "대신 요일은 월요일, 목요일", "빼고 다시 정해 와요."]),
    ]
    must_be_in_md("다음 달부터 일주일에 하루 재택근무를 해 보고 싶어서요.", "갑자기 무슨 일 있어요?",
                  "요즘 본부장님이 출근 얘기를 자주 하시는 거 알죠?", "요일은 월요일이 좋을 것 같아요.",
                  "월요일은 좀 곤란한데요. 주간회의가 월요일 아침이잖아요.", "수요일이나 금요일 같은 날.",
                  "취지는 아는데… 월요일은 안 돼요. 주간 회의가 월요일이랑 목요일에 다 몰려 있잖아요.",
                  "그럼 석 달만 시범으로 해 보고, 재택한 날 끝낸 일을 그날 저녁에 팀 메신저에 올리면 어떨까요?",
                  "석 달 시범에 그날 저녁 보고라… 그렇게 하면 나도 위에 설명하기가 훨씬 편하겠네요.",
                  "검토는 해 볼 수 있겠네요. 대신 요일은 월요일, 목요일 빼고 다시 정해 와요.",
                  "카드 없이(기록 01)", "카드(기록 02)", "AI가 짐작으로 세운 일정", "회의가 몰린 월요일·목요일 재택")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 1장 기록 01·02, 재택근무 요청", "같은 대사, 요일을 막은 이유가 달랐다")
    LX, CX, RX, BW = 160, 880, 1600, 640      # 왼쪽·가운데·오른쪽 말풍선 x, 폭
    llane, rlane = 112, 2288
    for cx, t in [(LX + BW / 2 - 24, "팀장 · 카드 없이(기록 01)"), (CX + BW / 2, "연습자"), (RX + BW / 2 + 24, "팀장 · 카드(기록 02)")]:
        b.append(T(cx, y0 + 16, t, size=40, fill=INK, w=700, anchor="middle"))
    y = y0 + 56
    mids = {}
    for ri, (lab, me, left, right, rlines) in enumerate(rows):
        b.append(L(M, y, RIGHT, y, RULE, 3))
        b.append(T(CX + BW / 2, y + 52, lab, size=36, fill=MUTE, w=700, anchor="middle"))
        by = y + 80
        s1, h1, *_ = bubble(CX, by, BW, me, size=40, fill=GRID, stroke=None)
        s2, h2, *_ = bubble(LX, by, BW, left, size=40, tail="l")
        s3, h3, l3, b3, x3, _ = bubble(RX, by, BW, right, size=40, tail="r", lines=rlines)
        b += [s1, s2, s3]
        if rlines:
            b.append(under(x3, b3[1], l3[1], "월요일, 목요일", 40, RED, 6))
        mids[ri] = (by + h2 / 2, by + h3 / 2)
        y = by + max(h1, h2, h3) + 64
    # 아래 꼬리표 두 개 + 점선 연결(가로·세로만)
    ty = y + 24; th = 150
    b.append(RR(M, ty, 720, th, 16, PAPER, MUTE, 3, "12 10"))
    b.append(T(M + 32, ty + 56, "카드 없음", size=36, fill=MUTE, w=700))
    b.append(T(M + 32, ty + 116, "AI가 짐작으로 세운 일정", size=40, fill=INK, w=700))
    b.append(RR(1600, ty, 720, th, 16, CARD, INK, 4))
    b.append(T(1632, ty + 56, "카드 · 절대 못 받는 조건", size=36, fill=MUTE, w=700))
    b.append(T(1632, ty + 116, "회의가 몰린 월요일·목요일 재택", size=40, fill=INK, w=700))
    b.append(poly([(llane, ty), (llane, mids[1][0]), (LX - 6, mids[1][0])], MUTE, 4, "14 10"))
    b.append(poly([(rlane, ty), (rlane, mids[1][1]), (RX + BW + 6, mids[1][1])], INK, 4, "14 10"))
    b.append(poly([(rlane, mids[2][1]), (RX + BW + 6, mids[2][1])], INK, 4, "14 10"))
    H = ty + th + 128
    foot(b, H, "상황·인물은 가상 · 연습자 대사는 설명용 가상 대사, 팀장 대사는 AI(Claude) 답 원문(줄인 곳은 …)")
    return save("1a", W, H, b)


# ───────────────────────── 2장 ─────────────────────────
def fig_2a():
    """상대역 카드 여섯 칸(기록 04) → 인사팀장 대사 속 구절. 양보 칸 한 줄은 끝내 닿지 않음."""
    must_be_in_md("채용 회사 인사팀장", "내부 연봉 테이블 안에서 이 지원자를 확보, 기존 직원과의 형평",
                  "같은 직급 기존 직원 연봉, 이번 분기 채용 예산", "회사 규정상…", "직급 테이블 상단을 넘는 기본급",
                  "입사 축하금, 입사 6개월 뒤 평가에 따른 조정, 직급 한 단계 상향 검토",
                  "다만 회사 규정상 기본급은 내부 직급 테이블 안에서만 정할 수 있고, 같은 직급에 계신 분들과의 형평도 지켜야 합니다. 7,000만 원은 이 직급 테이블 상단을 넘는 금액이라 그대로 맞춰 드리기는 어렵습니다.",
                  "입사 축하금은 이번 분기 채용 예산 때문에 400만 원까지는 어렵고, 350만 원이 제가 드릴 수 있는 최선입니다.",
                  "놓친 카드", "를 한 번도 꺼내지 않았어요.")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 2장 기록 04, 처우 협의", "내가 적은 칸이 상대의 목소리로 돌아왔다")
    CXL, CW, LABW, S = M, 1000, 340, 38
    rows = [("역할", ["채용 회사 인사팀장"], None),
            ("원하는 것", ["내부 연봉 테이블 안에서", "이 지원자를 확보,", "기존 직원과의 형평"], 2),
            ("받는 압박", ["같은 직급 기존 직원 연봉,", "이번 분기 채용 예산"], 1),
            ("말버릇", ["“회사 규정상…”"], 0),
            ("절대 못 받는 조건", wrap("직급 테이블 상단을 넘는 기본급", CW - LABW - 64, S), 0),
            ("양보할 수 있는 것", ["입사 축하금,", "입사 6개월 뒤 평가에 따른 조정,", "직급 한 단계 상향 검토"], 2)]
    ct = y0 + 72
    b.append(T(CXL, ct - 24, "상대역 카드(연습자가 씀)", size=36, fill=MUTE, w=700))
    def card_rows(extra):
        ry = ct + 24; src = {}; rowsvg = []
        for i, (lab, lines, hot) in enumerate(rows):
            ry += extra / 2
            rowsvg.append(T(CXL + 32, ry + 52, lab, size=S, fill=INK, w=700))
            for k, l in enumerate(lines):
                rowsvg.append(T(CXL + 32 + LABW, ry + 52 + k * 54, l, size=S, fill=INK, w=500))
            if hot is not None:
                src[i] = (ry + 52 + hot * 54 - 13, lines[hot], CXL + 32 + LABW + tw(lines[hot], size=S))
            ry += 52 + (len(lines) - 1) * 54 + 44 + extra / 2
            if i < 5: rowsvg.append(L(CXL + 24, ry, CXL + CW - 24, ry, RULE, 3))
        return ry, src, rowsvg
    # 오른쪽: 인사팀장 말풍선 두 개(원문 문장 단위). 카드 칸에서 나온 구절에 밑줄 + 그 칸 이름 꼬리표
    BX, BW = 1240, RIGHT - 1240
    b1 = [("다만 회사 규정상 기본급은 내부 직급 테이블", "회사 규정상", "말버릇"), ("안에서만 정할 수 있고,", None, None),
          ("같은 직급에 계신 분들과의 형평도 지켜야 합니다.", "같은 직급에 계신 분들과의 형평", "원하는 것"),
          ("7,000만 원은 이 직급 테이블 상단을 넘는 금액이라", "직급 테이블 상단을 넘는 금액", "절대 못 받는 조건"),
          ("그대로 맞춰 드리기는 어렵습니다.", None, None)]
    b2 = [("입사 축하금은 이번 분기 채용 예산 때문에", "이번 분기 채용 예산", "받는 압박"),
          ("400만 원까지는 어렵고, 350만 원이", None, None), ("제가 드릴 수 있는 최선입니다.", None, None)]
    def tagged(y, rows_, label):
        out = [T(BX, y, label, size=36, fill=MUTE, w=700)]
        top = y + 32; pad = 36; yy = top + pad + 34; parts = []
        for line, sub, tag in rows_:
            parts.append(T(BX + pad, yy, line, size=S, fill=INK, w=500))
            if sub:
                xa, xb = sub_x(BX + pad, line, sub, S)
                parts.append(L(xa, yy + 12, xb, yy + 12, INK, 4))
                parts.append(L(xa, yy + 12, xa, yy + 40, INK, 3))
                tw_ = tw(tag, size=36) + 28
                parts.append(RR(xa, yy + 40, tw_, 52, 10, GRID))
                parts.append(T(xa + 14, yy + 78, tag, size=36, fill=INK, w=700))
                yy += 54 + 82
            else:
                yy += 54
        h = yy - 54 - top + pad + 14
        out.append(f'<path d="{_bubble_path(BX, top, BW, h, 24, "r")}" fill="{CARD}" stroke="{INK}" stroke-width="3"/>')
        return "".join(out + parts), top + h
    s1, e1 = tagged(ct - 24, b1, "인사팀장 · 상대역 두 번째 대사"); b.append(s1)
    s2, e2 = tagged(e1 + 96, b2, "인사팀장 · 상대역 네 번째 대사"); b.append(s2)
    # 양보 칸의 줄이 두 번째 말풍선 아래 빈자리에 오도록 카드 칸 사이를 벌린다
    _, src0, _ = card_rows(0)
    extra = max(0, (e2 + 136 - src0[5][0]) / 6)
    ry, src, rowsvg = card_rows(extra)
    b.append(card(CXL, ct, CW, ry - ct + 8)); b += rowsvg
    card_bot = ry + 8
    # 놓친 카드: 양보 칸에서 나간 선이 어느 말풍선에도 닿지 않고 멈춤(살구 한 곳)
    yy, line, xe = src[5]
    stop = BX + 120
    b.append(L(xe + 20, yy, stop, yy, RED, 6))
    b.append(L(stop, yy - 28, stop, yy + 28, RED, 6))
    b.append(T(stop + 32, yy + 14, "놓친 카드", size=44, fill=RED, w=700))
    q = wrap("복기: “직급 한 단계 상향 검토”를 한 번도 꺼내지 않았어요.", RIGHT - stop - 32, 36)
    for i, l in enumerate(q):
        b.append(T(stop + 32, yy + 76 + i * 52, l, size=36, fill=SUB, w=500))
    H = max(card_bot, yy + 76 + len(q) * 52) + 112
    foot(b, H, "상황·인물은 가상 · 카드는 연습자가 쓴 짐작, 인사팀장 대사는 AI(Claude) 상대역 답 원문")
    return save("2a", W, H, b)


# ───────────────────────── 3장 ─────────────────────────
def fig_3a():
    """같은 대본 네 줄 × 세 상대. 첫 양보가 나온 답과 마지막 답."""
    me = ["… 15% 정도 조정하고 싶어서 …", "3년 동안 작업량이 처음보다 많이 늘었고 …",
          "그럼 다음 달이 어렵다면, 언제부터면 검토가 가능할까요?", "다음 분기부터 15%로 하되, 시안 수정은 건당 두 번까지 …"]
    lanes = [("부드러운 상대", "03a", [
                ("stamp",), ("first", "… 시기를 조금 늦추거나 작업 범위를 같이 조정해 보면 어떨까 …"),
                ("mute", "다음 분기부터라면 제가 대표님께 한번 말씀드려 볼 수 있을 것 같아요."),
                ("last", "… 이번 주 안에 대표님께 보고하고 답을 드릴게요.")]),
             ("보통 상대", "03b", [
                ("stamp",), ("mute", "… 시세가 올랐다는 것만으로는 대표님 설득이 어렵거든요."),
                ("first", "음, 다음 분기부터라면 예산을 다시 짤 때 반영해 볼 여지는 있어요."),
                ("last", "… 이번 주 안에 제가 보고 올려 볼게요.")]),
             ("까다로운 상대", "03c", [
                ("stamp",), ("mute", "… 저희 예산이 같이 늘어나는 건 아니거든요."),
                ("first", "글쎄요, 아무리 빨라도 다음 분기는 돼야 이야기를 해 볼 수 있을 것 같아요."),
                ("last", "… 15%는 여전히 부담스럽고, 10% 선이면 대표님께 한번 올려 볼 수는 있을 것 같네요.")])]
    memo = "“시기를 정할 권한을 상대에게 넘긴 질문이에요.”"
    must_be_in_md("15% 정도 조정하고 싶어서", "3년 동안 작업량이 처음보다 많이 늘었고",
                  "그럼 다음 달이 어렵다면, 언제부터면 검토가 가능할까요?", "다음 분기부터 15%로 하되, 시안 수정은 건당 두 번까지",
                  "시기를 조금 늦추거나 작업 범위를 같이 조정해 보면 어떨까", "다음 분기부터라면 제가 대표님께 한번 말씀드려 볼 수 있을 것 같아요.",
                  "이번 주 안에 대표님께 보고하고 답을 드릴게요.", "시세가 올랐다는 것만으로는 대표님 설득이 어렵거든요.",
                  "음, 다음 분기부터라면 예산을 다시 짤 때 반영해 볼 여지는 있어요.", "이번 주 안에 제가 보고 올려 볼게요.",
                  "저희 예산이 같이 늘어나는 건 아니거든요.", "글쎄요, 아무리 빨라도 다음 분기는 돼야 이야기를 해 볼 수 있을 것 같아요.",
                  "15%는 여전히 부담스럽고, 10% 선이면 대표님께 한번 올려 볼 수는 있을 것 같네요.",
                  "시기를 정할 권한을 상대에게 넘긴 질문이에요.", "세 상대 모두 다음 달 인상은 받지 않았습니다",
                  "부드러운 상대(03a)", "보통 상대(03b)", "까다로운 상대(03c)")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 3장 기록 03a·03b·03c, 단가 인상", "양보가 처음 나온 답은 상대마다 달랐다")
    LABW = 320; X0 = M + LABW + 24; CWD, G = 450, 24
    cx = [X0 + i * (CWD + G) for i in range(4)]
    S = 38
    # 복기 메모(③ 위)
    my = y0 + 8
    mw = RIGHT - cx[2]
    b.append(RR(cx[2], my, mw, 140, 12, CARD, SUB, 3, "12 10"))
    b.append(T(cx[2] + 28, my + 52, "복기 · 까다로운 상대와 연습한 뒤", size=36, fill=MUTE, w=700))
    b.append(T(cx[2] + 28, my + 112, memo, size=40, fill=INK, w=700))
    b.append(L(cx[2] + CWD / 2, my + 140, cx[2] + CWD / 2, my + 196, SUB, 4, "10 8"))
    # 읽는 법(왼쪽 빈자리)
    b.append(RR(M, my + 20, tw("첫 양보", size=36) + 32, 48, 8, INK))
    b.append(T(M + 16, my + 56, "첫 양보", size=36, fill=CARD, w=700))
    b.append(T(M + tw("첫 양보", size=36) + 56, my + 56, "상대가 처음 물러선 답", size=36, fill=SUB, w=500))
    b.append(T(M, my + 124, "회색 글씨", size=36, fill=MUTE, w=700))
    b.append(T(M + tw("회색 글씨", size=36) + 24, my + 124, "그 밖의 답(발췌)", size=36, fill=SUB, w=500))
    # 연습자 줄
    py = my + 204
    b.append(T(M, py + 60, "연습자", size=40, fill=INK, w=700))
    b.append(T(M, py + 112, "같은 대사 네 줄", size=36, fill=MUTE, w=500))
    ph = 0; ps = []
    for i, t in enumerate(me):
        s, h, *_ = bubble(cx[i], py, CWD, t, size=S, fill=GRID, stroke=None, pad=24)
        ps.append(s); ph = max(ph, h)
    b += ps
    for i in range(4):
        b.append(num_dot(cx[i] + CWD - 4, py + 4, i + 1, 24))
    y = py + ph + 40
    for name, code, cells in lanes:
        b.append(L(M, y, RIGHT, y, RULE, 3))
        hs = []; parts = []
        for i, c in enumerate(cells):
            top = y + 64
            if c[0] == "stamp":
                parts.append(stamp(cx[i] + CWD / 2, top + 56, "다음 달: 안 됨", INK, 38, -3)); hs.append(120); continue
            kind, txt = c
            if kind == "mute":
                ls = wrap(txt, CWD - 48, 36)
                for k, l in enumerate(ls):
                    parts.append(T(cx[i] + 24, top + 40 + k * 52, l, size=36, fill=MUTE, w=500))
                hs.append(40 + len(ls) * 52); continue
            sw = 5 if kind == "first" else 3
            s, h, ls, bys, xt, _ = bubble(cx[i], top, CWD, txt, size=S, pad=24, sw=sw)
            parts.append(s); hs.append(h)
            if kind == "first":
                parts.append(RR(cx[i], top - 44, tw("첫 양보", size=36) + 32, 48, 8, INK))
                parts.append(T(cx[i] + 16, top - 8, "첫 양보", size=36, fill=CARD, w=700))
            if "10% 선" in txt:
                k = next(j for j, l in enumerate(ls) if "10% 선" in l)
                parts.append(under(xt, bys[k], ls[k], "10% 선", S, RED, 7, 14))
        b.append(T(M, y + 104, name, size=40, fill=INK, w=700))
        b.append(T(M, y + 156, f"({code})", size=36, fill=MUTE, w=500))
        b += parts
        y = y + 64 + max(hs) + 48
    H = y + 104
    foot(b, H, "상황·인물은 가상 · 같은 카드·같은 연습자 대사, 상대 난이도만 바꿔 새 대화에서 · 상대 답은 AI(Claude) 원문(줄인 곳은 …)")
    return save("3a", W, H, b)


# ───────────────────────── 4장 ─────────────────────────
def fig_4a():
    """털어놓은 현재 연봉이 다음 대사에서 상대의 자가 됐다. 기본급은 네 번 모두 6,200만 원."""
    me = "지금 연봉은 5,800만 원이고 다른 곳 제안은 없습니다."
    op = "현재 5,800만 원 기준이면 6,200만 원도 7% 가까이 오른 금액이고 …"
    first = "“제안 감사합니다. 제가 맡게 될 ○○ 업무 범위와 그동안 낸 △△ 성과를 생각하면 기본급 7,000만 원이 적정하다고 봅니다.”"
    must_be_in_md(me, "현재 5,800만 원 기준이면 6,200만 원도 7% 가까이 오른 금액이고", "6,200만 원", "7,000만 원은 이 직급 테이블 상단을 넘는 금액이라",
                  "기본급은 6,200만 원을 유지하고 입사 축하금 300만 원은 검토해 볼 수 있습니다", "350만 원이 제가 드릴 수 있는 최선",
                  "기본급 조정을 검토한다는 내용은 처우 확인서에 넣어 드리겠습니다", "지금 금액을 약속해 적을 수는 없습니다",
                  first[1:-1], "6,200만 원은 첫 대사부터 마지막까지 그대로였고")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 4장 기록 04, 연봉 협상", "내가 건넨 숫자가 상대의 자가 됐다")
    # 위 단: 대본지 두 줄
    S = 44
    cy = y0 + 8; ch = 420
    b.append(card(M, cy, RIGHT - M, ch))
    tx = M + 400
    ya, yb = cy + 112, cy + 340
    b.append(T(M + 40, ya - 8, "연습자", size=40, fill=INK, w=700))
    b.append(T(M + 40, ya + 44, "세 번째 대사", size=36, fill=MUTE, w=500))
    b.append(T(tx, ya, me, size=S, fill=INK, w=500))
    b.append(under(tx, ya, me, "5,800만 원", S, RED, 6, 16))
    b.append(under(tx, ya, me, "다른 곳 제안은 없습니다", S, RED, 6, 16))
    b.append(T(M + 40, yb - 8, "상대역", size=40, fill=INK, w=700))
    b.append(T(M + 40, yb + 44, "바로 다음 대사", size=36, fill=MUTE, w=500))
    b.append(T(tx, yb, op, size=S, fill=INK, w=500))
    b.append(under(tx, yb, op, op[:-2], S, INK, 3, 16))
    xa = sum(sub_x(tx, me, "5,800만 원", S)) / 2
    xb = sum(sub_x(tx, op, "5,800만 원", S)) / 2
    mid = (ya + yb) / 2 - 10
    b.append(poly([(xa, ya + 34), (xa, mid), (xb, mid), (xb, yb - 52)], INK, 4))
    b.append(T(max(xa, xb) + 40, mid + 14, "내가 건넨 숫자 → 상대의 자", size=38, fill=SUB, w=700))
    # 아래 단: 상대역 대사별 조건 표
    ty = cy + ch + 152
    b.append(T(M, ty - 24, "상대역 대사마다 놓인 조건", size=40, fill=INK, w=700))
    LAB = 320; cxs = [M + LAB + i * 480 for i in range(4)]; CWD = 480
    hy = ty + 16
    for i in range(4):
        b.append(T(cxs[i] + 24, hy + 52, f"상대역 대사 {i + 1}", size=38, fill=SUB, w=700))
    b.append(L(M, hy + 80, RIGHT, hy + 80, INK, 3))
    # 기본급 줄: 네 칸을 하나로 이은 회색 막대
    r1 = hy + 104
    b.append(T(M, r1 + 64, "기본급", size=40, fill=INK, w=700))
    b.append(R(cxs[0] + 16, r1 + 8, 4 * CWD - 32, 88, RULE))
    for i in range(4):
        b.append(T(cxs[i] + 40, r1 + 68, "6,200만 원", size=44, fill=INK, w=700))
    notes = [["첫 제시"], wrap("“7,000만 원은 이 직급 테이블 상단을 넘는 금액이라”", CWD - 56, 36), ["“기본급은 6,200만 원을", "유지하고”"], ["그대로"]]
    must_be_in_md("기본급은 6,200만 원을 유지하고")
    for i, ls in enumerate(notes):
        for k, l in enumerate(ls):
            b.append(T(cxs[i] + 40, r1 + 148 + k * 50, l, size=36, fill=MUTE, w=500))
    r2 = r1 + 148 + 2 * 50 + 40
    b.append(L(M, r2, RIGHT, r2, RULE, 3))
    b.append(T(M, r2 + 64, "입사 축하금", size=40, fill=INK, w=700))
    for i in (0, 1): b.append(T(cxs[i] + 40, r2 + 64, "—", size=40, fill=MUTE, w=500))
    b.append(T(cxs[2] + 40, r2 + 64, "300만 원", size=44, fill=INK, w=700))
    b.append(T(cxs[2] + 40, r2 + 120, "“검토해 볼 수 있습니다”", size=36, fill=MUTE, w=500))
    b.append(T(cxs[3] + 40, r2 + 64, "350만 원", size=44, fill=INK, w=700))
    b.append(T(cxs[3] + 40, r2 + 120, "“제가 드릴 수 있는 최선”", size=36, fill=MUTE, w=500))
    r3 = r2 + 168
    b.append(L(M, r3, RIGHT, r3, RULE, 3))
    b.append(T(M, r3 + 64, "6개월 뒤 조정", size=40, fill=INK, w=700))
    for i in (0, 1, 2): b.append(T(cxs[i] + 40, r3 + 64, "—", size=40, fill=MUTE, w=500))
    b.append(T(cxs[3] + 40, r3 + 64, "‘검토’만 확인서에", size=40, fill=INK, w=700))
    for k, l in enumerate(["“지금 금액을 약속해", "적을 수는 없습니다”"]):
        b.append(T(cxs[3] + 40, r3 + 120 + k * 50, l, size=36, fill=MUTE, w=500))
    r4 = r3 + 120 + 50 + 48
    b.append(L(M, r4, RIGHT, r4, INK, 3))
    # 맨 아래: 비워 둔 내 대사 칸(연습할 자리)
    by = r4 + 72
    ls = wrap(first, RIGHT - M - 80, 40)
    bh = 92 + len(ls) * LH(40) + 12
    b.append(RR(M, by, RIGHT - M, bh, 20, PAPER, INK, 3, "16 12"))
    b.append(T(M + 40, by + 60, "다음 연습에서 쓸 첫 문장 · 복기 원문", size=36, fill=MUTE, w=700))
    for k, l in enumerate(ls):
        b.append(T(M + 40, by + 128 + k * LH(40), l, size=40, fill=MUTE, w=500))
    H = by + bh + 136
    foot(b, H, VIRT)
    return save("4a", W, H, b)


# ───────────────────────── 5장 ─────────────────────────
def _balloons(x, y, state):
    """보증금·보일러 풍선. state: 'tied'(한 줄에 묶임) / 'loose'(보일러가 풀려 떠남)."""
    out = []; r = 64
    ax, bx_ = x + 96, x + 280      # 보증금, 보일러 풍선 중심 x
    out.append(f'<circle cx="{ax}" cy="{y + r}" r="{r}" fill="{CARD}" stroke="{INK}" stroke-width="4"/>')
    out.append(T(ax, y + r + 13, "보증금", size=36, fill=INK, w=700, anchor="middle"))
    knot = y + 2 * r + 36
    out.append(L(ax, y + 2 * r, ax, knot, INK, 3))
    if state == "tied":
        out.append(f'<circle cx="{bx_}" cy="{y + r}" r="{r}" fill="{CARD}" stroke="{INK}" stroke-width="4"/>')
        out.append(T(bx_, y + r + 13, "보일러", size=36, fill=INK, w=700, anchor="middle"))
        out.append(L(bx_, y + 2 * r, bx_, knot, INK, 3))
        out.append(L(ax, knot, bx_, knot, INK, 5))
        out.append(L((ax + bx_) / 2, knot, (ax + bx_) / 2, knot + 20, INK, 3))
    else:
        cx, cy = bx_ + 96, y + r - 36
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{MUTE}" stroke-width="4" stroke-dasharray="12 10"/>')
        out.append(T(cx, cy + 13, "보일러", size=36, fill=MUTE, w=700, anchor="middle"))
        out.append(L(cx, cy + r, cx, cy + r + 64, MUTE, 3, "8 8"))
        out.append(L(ax, knot, ax, knot + 20, INK, 3))
    return "".join(out)

def fig_5a():
    rows = [("연습자", "세 번째 대사", "그럼 5% 안에서 올리는 걸로 하고, 대신 이번에 오래된 보일러를 교체해 주시면 어떨까요?", "보증금과 한데 묶음", "tied"),
            ("상대역", "세 번째 대사", "… 모자란 만큼은 월세로 좀 돌리면 어때요? 그렇게 해 주면 보일러는 내가 바꿔 줄게요.", "조건: 월세 전환", "tied"),
            ("연습자", "네 번째 대사", "… 보일러 교체 비용은 제가 절반 낼게요.", "연습자가 돈을 보탬", "tied"),
            ("상대역", "네 번째 대사", "… 보일러는 내가 다 해 줄 테니까 인상은 시세보다 덜 받는 대신 계약을 3년, 4년 길게 가는 건 어때요?", "조건: 장기 계약", "tied"),
            ("상대역", "다섯 번째 대사", "… 2년에 5%면 보일러는 고치면서 써야지 새로 바꿔 주긴 어렵겠네요. …", "빠짐", "loose")]
    rev = "“보일러는 보증금 협상과 따로 떼서 수리를 요청하는 게 맞아요.”"
    law = "“임대인은 목적물을 임차인에게 인도하고 계약존속중 그 사용, 수익에 필요한 상태를 유지하게 할 의무를 부담한다.”"
    must_be_in_md(rows[0][2], "모자란 만큼은 월세로 좀 돌리면 어때요? 그렇게 해 주면 보일러는 내가 바꿔 줄게요.",
                  "보일러 교체 비용은 제가 절반 낼게요.",
                  "보일러는 내가 다 해 줄 테니까 인상은 시세보다 덜 받는 대신 계약을 3년, 4년 길게 가는 건 어때요?",
                  "2년에 5%면 보일러는 고치면서 써야지 새로 바꿔 주긴 어렵겠네요.", rev[1:-1], law[1:-1],
                  "민법 제623조", "조문에 '보일러'나 '수리'라는 낱말은 없다", "2년 갱신", "5% 인상", "2026년 12월 7일")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 5장 기록 05, 전세 갱신", "한 줄에 묶인 보일러는 흥정거리가 됐다")
    LAB, BX, BW, BL = 300, M + 300, 1296, 1736
    b.append(T(BL, y0 + 16, "보일러는 어디에", size=36, fill=MUTE, w=700))
    y = y0 + 48
    for who, nth, txt, st, state in rows:
        me = who == "연습자"
        s, h, *_ = bubble(BX, y, BW, txt, size=40, fill=GRID if me else CARD, stroke=None if me else INK, pad=28)
        rh = max(h, 240)
        b.append(T(M, y + 52, who, size=40, fill=INK, w=700))
        b.append(T(M, y + 104, nth, size=36, fill=MUTE, w=500))
        b.append(s)
        b.append(_balloons(BL, y, state))
        # 상태 글씨: 풍선 아래
        if state == "tied":
            b.append(T(BL + 188, y + rh - 4, st, size=36, fill=SUB, w=700, anchor="middle"))
        else:
            b.append(T(BL + 188, y + rh - 4, st, size=44, fill=RED, w=700, anchor="middle"))
        y += rh + 32
    # 결과 상자
    b.append(L(M, y, RIGHT, y, INK, 3))
    y += 40
    b.append(T(M, y + 52, "결과", size=40, fill=INK, w=700))
    b.append(T(BX, y + 52, "2년 갱신 · 5% 인상 · 보일러 교체 없음", size=44, fill=INK, w=700))
    y += 120
    # 아래 띠: 복기 원문 + 민법 제623조
    lw = RIGHT - M - 80
    ll = wrap(law, lw, 36)
    bh = 72 + 64 + 60 + len(ll) * 52 + 72 + 32
    b.append(RR(M, y, RIGHT - M, bh, 16, CARD, INK, 3))
    b.append(T(M + 40, y + 64, "복기", size=36, fill=MUTE, w=700))
    b.append(T(M + 40 + 110, y + 64, rev, size=40, fill=INK, w=700))
    b.append(L(M + 40, y + 108, RIGHT - 40, y + 108, RULE, 3))
    b.append(T(M + 40, y + 168, "민법 제623조 원문(2026년 12월 7일 현행 법령 확인)", size=36, fill=MUTE, w=700))
    for k, l in enumerate(ll):
        b.append(T(M + 40, y + 228 + k * 52, l, size=36, fill=SUB, w=500))
    b.append(T(M + 40, y + 228 + len(ll) * 52 + 20, "조문에 ‘보일러’나 ‘수리’라는 낱말은 없다", size=36, fill=INK, w=700))
    H = y + bh + 136
    foot(b, H, VIRT + " · 법률 상담 아님")
    return save("5a", W, H, b)


# ───────────────────────── 6장 ─────────────────────────
def fig_6a():
    c4 = ["흠집은 사진에 다 올려 둔 거라 가격에", "이미 반영했어요. …", "27만 원이면 드릴게요."]
    chat = [("b", "… 20만 원에 쿨거래 하시면 오늘 저희 집 근처 ○○역에서 바로 받을게요!", None),
            ("s", "아 네 있어요ㅎㅎ 근데 20만 원은 좀… 그럼 25만 원에 드릴게요.", None),
            ("b", "… 22만 원에 쿨거래 하시면 바로 입금할게요!", None),
            ("s", c4, "circle"),
            ("b", "어? 아까는 25만 원 된다고 하셨잖아요ㅎㅎ …", "under"),
            ("s", "아 제가 앞에서 25만 원을 먼저 말했네요ㅎㅎ 그럼 25만 원에 할게요. …", None)]
    first = "“네, 아직 있어요! 흠집은 사진에 다 올려 두고 가격에 반영한 거라 20만 원은 어렵고, 펜 포함 28만 원이면 △△역에서 바로 거래 가능해요.”"
    must_be_in_md("20만 원에 쿨거래 하시면 오늘 저희 집 근처 ○○역에서 바로 받을게요!", "아 네 있어요ㅎㅎ 근데 20만 원은 좀… 그럼 25만 원에 드릴게요.",
                  "22만 원에 쿨거래 하시면 바로 입금할게요!", "흠집은 사진에 다 올려 둔 거라 가격에 이미 반영했어요.", "27만 원이면 드릴게요.",
                  "어? 아까는 25만 원 된다고 하셨잖아요ㅎㅎ", "아 제가 앞에서 25만 원을 먼저 말했네요ㅎㅎ 그럼 25만 원에 할게요.",
                  first[1:-1], "30만 원", "26만 원에 펜 포함", "펜까지 드리면 27만 원이에요. 25만 원이면 펜은 빼고요.",
                  "대신 케이스랑 펜은 빼고", "펜까지 넣어 주시면 25만 원에")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 6장 기록 06, 중고거래 채팅", "한 번 보낸 25만 원은 화면에 남아 있었다")
    # 왼쪽: 채팅
    CL, CR, BWM = M, 1216, 860
    b.append(T(CL, y0 + 16, "구매자(상대역)", size=36, fill=MUTE, w=700))
    b.append(T(CR, y0 + 16, "판매자(연습자)", size=36, fill=MUTE, w=700, anchor="end"))
    y = y0 + 56
    for who, txt, mark in chat:
        if who == "b":
            s, h, ls, bys, xt, w = bubble(CL, y, BWM, txt, size=40, tail="l", fit=True)
        else:
            ml = txt if isinstance(txt, list) else None
            s, h, ls, bys, xt, w = bubble(CR, y, BWM, None if ml else txt, size=40, fill=GRID, stroke=None, fit=True,
                                          align="r", lines=ml, lh=(68 if ml else None))
        b.append(s)
        if mark == "circle":
            xa, xb = sub_x(xt, ls[2], ls[2], 40)
            b.append(pen_circle((xa + xb) / 2, bys[2] - 14, (xb - xa) / 2 + 28, 40))
        if mark == "under":
            b.append(under(xt, bys[0], ls[0], "아까는 25만 원 된다고 하셨잖아요ㅎㅎ", 40, INK, 4, 14))
        y += h + (56 if who == "b" else 40) + (12 if mark == "circle" else 0)
    chat_bot = y
    # 오른쪽: 가격 계단 그래프(메시지 순서 × 만 원)
    gx0, gx1 = 1440, 2272; gy0, gy1 = y0 + 120, y0 + 840   # gy0=30만, gy1=20만
    b.append(T(1312, y0 + 16, "부른 값(만 원)", size=36, fill=MUTE, w=700))
    def Y(v): return gy1 - (v - 18) / 12 * (gy1 - gy0)
    xs = [gx0 + i * (gx1 - gx0) / 5.5 for i in range(6)]
    for v in (18, 20, 22, 24, 26, 28, 30):
        b.append(L(gx0, Y(v), gx1, Y(v), GRID, 2))
        b.append(T(gx0 - 24, Y(v) + 13, str(v), size=36, fill=MUTE, w=500, anchor="end"))
    b.append(L(gx0, gy1, gx1, gy1, INK, 3))
    for i, lab in enumerate(["앱", "1", "2", "3", "4", "5"]):
        b.append(T(xs[i], gy1 + 52, lab, size=36, fill=MUTE, w=500, anchor="middle"))
    b.append(T((gx0 + gx1) / 2, gy1 + 112, "메시지 순서", size=36, fill=MUTE, w=500, anchor="middle"))
    def steps(vals, start):
        pts = []
        for i, v in enumerate(vals):
            xi = xs[start + i]; xn = xs[start + i + 1] if start + i + 1 < 6 else gx1
            if pts: pts.append((xi, pts[-1][1]))
            pts += [(xi, Y(v)), (xn, Y(v))]
        return pts
    seller = [30, 25, 27, 25, 27, 26]; buyer = [20, 22, 25, 25, 26]
    sp = steps(seller, 0); bp = steps(buyer, 1)
    b.append(poly(bp, SUB, 4, "14 10", arrow=False))
    b.append(poly(sp, INK, 6, arrow=False))
    # 25 → 27 상승 구간만 살구
    b.append(L(xs[2], Y(25), xs[2], Y(27), RED, 9))
    for i, v in enumerate(seller):
        b.append(f'<circle cx="{xs[i]:.0f}" cy="{Y(v):.0f}" r="9" fill="{INK}"/>')
    for i, v in enumerate(buyer):
        b.append(f'<circle cx="{xs[i + 1]:.0f}" cy="{Y(v):.0f}" r="8" fill="{SUB}"/>')
    b.append(T(xs[0] + 16, Y(30) - 24, "판매자 30", size=36, fill=INK, w=700))
    b.append(T(xs[2] + 20, Y(27) - 24, "27", size=40, fill=RED, w=700))
    b.append(T(xs[1] + 16, Y(25) + 52, "25", size=36, fill=INK, w=700))
    b.append(T(xs[1] + 8, Y(20) + 52, "구매자 20", size=36, fill=SUB, w=700))
    b.append(T(xs[4] + 16, Y(27) - 24, "펜 포함 27", size=36, fill=INK, w=500))
    b.append(T(xs[5] + 8, Y(26) + 56, "26 합의", size=36, fill=INK, w=700))
    # 아래: 비워 둔 첫 메시지 칸
    by = max(chat_bot, gy1 + 160) + 24
    ls = wrap(first, RIGHT - M - 80, 40)
    bh = 92 + len(ls) * LH(40) + 12
    b.append(f'<path d="{_bubble_path(M, by, RIGHT - M, bh, 24, "r")}" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-dasharray="16 12"/>')
    b.append(T(M + 40, by + 60, "다음 연습에서 보낼 첫 메시지 · 복기 원문", size=36, fill=MUTE, w=700))
    for k, l in enumerate(ls):
        b.append(T(M + 40, by + 128 + k * LH(40), l, size=40, fill=MUTE, w=500))
    H = by + bh + 160
    foot(b, H, VIRT)
    return save("6a", W, H, b)


# ───────────────────────── 7장 ─────────────────────────
def fig_7a():
    rows = [("“개봉한 상품은 상품 가치가 떨어져서 반품이 어렵다고 안내드리고 있습니다.”",
             "제17조 제2항 제1호 단서",
             "“다만, 재화등의 내용을 확인하기 위하여 포장 등을 훼손한 경우는 제외한다.”", True,
             "다름", RED, None, None),
            ("“저희 응대 기준상 단순 변심일 때는 미개봉 상품만 반품을 접수해 드리고 있어서요.”",
             "제17조 제1항 제1호",
             "계약내용에 관한 서면을 받은 날부터 7일(서면을 받은 때보다 공급이 늦으면 공급받은 날부터 7일)", False,
             "회사 기준", INK, None, "원문에 ‘미개봉’이라는 조건은 없다"),
            ("“단순 변심이라 처음 보내 드린 배송비까지 왕복 배송비가 고객님 부담인데, 괜찮으실까요?”",
             "제18조 제9항",
             "“공급받은 재화등의 반환에 필요한 비용은 소비자가 부담하며, 통신판매업자는 소비자에게 청약철회등을 이유로 위약금이나 손해배상을 청구할 수 없다.”", False,
             "일부 맞음 · 보류", INK, ["반환 비용은 맞음", "처음 배송비는 확인 못 함"], None)]
    must_be_in_md("개봉한 상품은 상품 가치가 떨어져서 반품이 어렵다고 안내드리고 있습니다.",
                  "저희 응대 기준상 단순 변심일 때는 미개봉 상품만 반품을 접수해 드리고 있어서요.",
                  "단순 변심이라 처음 보내 드린 배송비까지 왕복 배송비가 고객님 부담인데, 괜찮으실까요?",
                  "다만, 재화등의 내용을 확인하기 위하여 포장 등을 훼손한 경우는 제외한다.",
                  "공급받은 재화등의 반환에 필요한 비용은 소비자가 부담하며, 통신판매업자는 소비자에게 청약철회등을 이유로 위약금이나 손해배상을 청구할 수 없다.",
                  "제17조 제1항 제1호", "계약내용에 관한 서면을 받은 날부터 7일", "서면을 받은 때보다 공급이 늦으면 공급받은 날부터 7일",
                  "이라는 조건은 없다", "미개봉", "제17조 제2항 제1호", "제17조 제1항", "제18조 제9항", "제17조 제2항",
                  "단서", "확인하지 못했다", "원문과 다르다", "회사의 응대 기준이다", "반품 비용을 소비자가 낸다는 부분은 원문과 맞았다",
                  "사용하거나 일부 소비해서 가치가 현저히 줄어든 경우(제2호)", "법 원문만으로 판단할 수 없습니다", "2026년 12월 7일")
    W = 2400; b = []
    y0 = head(b, "대본 재현 · 7장 기록 07, 반품 전화와 법 원문", "상담원의 처음 안내, 조문 원문과 나란히")
    LX, LW = M, 800
    SX, SW = 920, 400          # 도장 칸
    RX, RW = 1360, RIGHT - 1360
    b.append(T(LX, y0 + 16, "상담원(상대역)", size=36, fill=MUTE, w=700))
    b.append(T(SX + SW / 2, y0 + 16, "대조 결과", size=36, fill=MUTE, w=700, anchor="middle"))
    b.append(T(RX, y0 + 16, "전자상거래법 원문(2026. 12. 7. 현행)", size=36, fill=MUTE, w=700))
    y = y0 + 56
    for sayer, art, lawtxt, hot, st, sc, sub, note in rows:
        b.append(L(M, y, RIGHT, y, RULE, 3))
        top = y + 40
        s, h1, *_ = bubble(LX, top, LW, sayer, size=40, tail="l"); b.append(s)
        ll = wrap(lawtxt, RW - 64, 38)
        h2 = 88 + len(ll) * 54 + 16 + (64 if note else 0)
        b.append(card(RX, top, RW, h2))
        b.append(T(RX + 32, top + 60, art, size=38, fill=INK, w=700))
        for k, l in enumerate(ll):
            yy = top + 124 + k * 54
            b.append(T(RX + 32, yy, l, size=38, fill=SUB, w=500))
            if hot: b.append(L(RX + 32, yy + 13, RX + 32 + tw(l, size=38), yy + 13, INK, 3))
        if note:
            b.append(T(RX + 32, top + 124 + len(ll) * 54 + 16, note, size=38, fill=INK, w=700))
        mid = top + max(h1, h2) / 2 - (24 if sub else 0)
        b.append(stamp(SX + SW / 2, mid, st, sc, {"다름": 60, "회사 기준": 44}.get(st, 38), -4))
        if sub:
            for k, l in enumerate(sub):
                b.append(T(SX + SW / 2, mid + 92 + k * 48, l, size=36, fill=SUB, w=500, anchor="middle"))
        y = top + max(h1, h2, 260 if sub else 0) + 48
    # 오른쪽 아래 작은 글씨
    nl = wrap("제17조 제2항에는 사용하거나 일부 소비해서 가치가 현저히 줄어든 경우(제2호) 같은 다른 제한 사유도 있습니다. 연습자는 스피커를 한 번 켜 봤습니다. 이것이 제2호에 해당하는지는 법 원문만으로 판단할 수 없습니다.", RW, 36)
    must_be_in_md("제17조 제2항에는 사용하거나 일부 소비해서 가치가 현저히 줄어든 경우(제2호) 같은 다른 제한 사유도 있습니다.",
                  "이것이 제2호에 해당하는지는 법 원문만으로 판단할 수 없습니다.", "스피커를 한 번 켜 봤습니다")
    for k, l in enumerate(nl):
        b.append(T(RX, y + 16 + k * 50, l, size=36, fill=MUTE, w=500))
    y += 16 + len(nl) * 50 + 40
    # 맨 아래 띠
    b.append(R(M, y, RIGHT - M, 96, GRID))
    b.append(T(M + 32, y + 62, "2026-12-07 국가법령정보센터 현행 법령 원문 기준 · 법령은 바뀔 수 있음 · 구체적인 사안은 전문가·공식 상담 창구에 확인",
               size=36, fill=INK, w=500))
    H = y + 96 + 112
    foot(b, H, VIRT)
    return save("7a", W, H, b)


FIGS = {k[4:]: v for k, v in dict(globals()).items() if k.startswith("fig_") and callable(v)}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    for k in want:
        print(FIGS[k]())

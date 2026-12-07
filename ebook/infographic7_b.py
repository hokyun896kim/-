# -*- coding: utf-8 -*-
"""
새 6권 『말하기 전에 AI와 한 번』(book7) 본문 그림 — 8~16장(ig7_8a … ig7_16a).
스타일·도우미는 infographic7.py에서 가져온다(그 파일은 고치지 않는다).
실행: python3 infographic7_b.py [8a 9a …]
"""
import re, sys
from infographic7 import *          # noqa: F401,F403  (T, tw, R, L, card, pen…, save, must_be_in_md, tape, 색)

CHECKED = []                        # must_be_in_md로 대조한 문자열(보고용)
def mb(*texts):
    must_be_in_md(*texts); CHECKED.extend(texts)

def fits(s, w, size=40):
    assert tw(s, size=size) <= w, f"칸을 넘는 글자: {s} ({tw(s, size=size):.0f} > {w})"
    return s

def head7(b, kind, title, y=96):
    """infographic7.head와 같은 꼴, 머리 라벨만 36px(글자 최소 36px 규칙)."""
    b.append(T(80, y, kind, size=36, fill=MUTE, w=700, ls=3))
    b.append(T(80, y + 84, fits(title, 2240, 64), "title", INK, 700))
    b.append(L(80, y + 124, 2320, y + 124, INK, 3))
    return y + 200

def rr(x, y, w, h, fill=CARD, stroke=INK, sw=3, rx=20, dash=None):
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

def mix(a, b, t):
    """색 a를 t만큼, 색 b를 1-t만큼 섞는다."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(ca, cb))

from functools import lru_cache
from PIL import ImageFont as _IF
@lru_cache(maxsize=None)
def _med(size): return _IF.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", size, index=1)
def tw5(s, size=40):
    """weight 500(Medium)으로 그린 글자의 실제 폭 — 밑줄 자리 계산용."""
    return _med(size).getlength(str(s))

ME = "#ECE4D0"                       # 연습자 말풍선 면(종이보다 한 단계 짙게)
assert contrast(INK, ME) >= 4.5 and contrast(SUB, ME) >= 4.5

# ── 꼬리표 붙은 글줄: segs = [(글, 꼬리표 또는 None, 색)] ──
def rich(x, y, w, segs, size=40, pitch=None, tagsize=36):
    """글줄을 낱말 단위로 감아 쓰고 꼬리표 붙은 조각에는 밑줄과 꼬리표를 단다. (svg, 줄 수, 높이)"""
    tagged = any(s[1] for s in segs)
    pitch = pitch or (int(size * 1.5) + (52 if tagged else 0))
    words, cur = [], []
    for si, seg in enumerate(segs):
        for tok in re.findall(r"\S+\s*|\s+", seg[0]):
            if not cur and words and re.fullmatch(r"[…”’.,?!)]+\s*", tok):
                cur = words.pop()                     # 줄 머리에 문장부호만 남지 않게
            cur.append((tok, si))
            if tok[-1].isspace(): words.append(cur); cur = []
    if cur: words.append(cur)
    first = {}                                   # 꼬리표 조각이 시작하는 낱말 → 조각 전체 글
    for wi, wd in enumerate(words):
        for tok, si in wd:
            if segs[si][1] is not None and si not in first: first[si] = wi
    starts = {wi: si for si, wi in first.items()}
    lines, line = [], []
    for wi, wd in enumerate(words):
        trial = "".join(t for t, _ in line + wd).rstrip()
        if wi in starts and line:                # 꼬리표 조각은 한 줄에 들어가면 쪼개지 않는다
            whole = "".join(t for t, _ in line) + segs[starts[wi]][0]
            if tw5(whole.rstrip(), size=size) > w and tw5(segs[starts[wi]][0], size=size) <= w:
                lines.append(line); line = list(wd); continue
        if line and tw5(trial, size=size) > w: lines.append(line); line = list(wd)
        else: line += wd
    if line: lines.append(line)
    out, best = [], {}
    for li, ln in enumerate(lines):
        by = y + li * pitch
        out.append(T(x, by, "".join(t for t, _ in ln).rstrip(), size=size, fill=INK, w=500))
        acc, spans = "", []
        for tok, si in ln:
            x0 = x + tw5(acc, size=size); x1 = x0 + tw5(tok.rstrip(), size=size)
            if spans and spans[-1][0] == si and not acc.endswith("\n"): spans[-1][2] = x1
            else: spans.append([si, x0, x1])
            acc += tok
        for si, x0, x1 in spans:
            text, tag, col = segs[si]
            if tag is None: continue
            out.append(L(x0, by + 14, x1, by + 14, col, 5))
            if tag and (si not in best or x1 - x0 > best[si][2] - best[si][1]):
                best[si] = (by, x0, x1, tag, col)
    for by, x0, x1, tag, col in best.values():   # 꼬리표는 그 조각의 가장 긴 밑줄 아래
        out.append(L(x0, by + 14, x0, by + 26, col, 5))
        out.append(T(x0, by + 26 + tagsize, tag, size=tagsize, fill=col, w=700))
    return "".join(out), len(lines), len(lines) * pitch

def bubble(x, y, w, who, segs, size=40, fill=CARD, stroke=INK, sw=3, pad=32, label_right=False):
    """이름표 + 말풍선. (svg, 전체 높이)"""
    if isinstance(segs, str): segs = [(segs, None, INK)]
    body, n, h = rich(x + pad, y + 56 + pad + int(size * 0.85), w - 2 * pad, segs, size)
    tagged = any(s[1] for s in segs)
    bh = h + 2 * pad - (int(size * 0.5) if not tagged else 48)
    lab = T(x + w if label_right else x, y + 36, who, size=36, fill=MUTE, w=700, anchor="end" if label_right else "start")
    return lab + rr(x, y + 56, w, bh, fill, stroke if fill == CARD else None, sw, 24) + body, 56 + bh

def round_mark(x, y, n):
    return f'<circle cx="{x}" cy="{y}" r="34" fill="none" stroke="{INK}" stroke-width="3"/>' + \
        T(x, y + 15, str(n), size=40, fill=INK, w=700, anchor="middle")


# ───────────────────────── 8장 ─────────────────────────
def fig_8a():
    """거절 연습 네 라운드 — 움직인 것 둘, 움직이지 않은 것 하나, 마지막에 붙은 새 조건."""
    mb("금요일까지 정리해 줘야겠어요", "이번만 좀… 부탁할게요", "마감이 둘 다 금요일이라 정말 힘들어요",
       "금요일은 못 옮겨요", "이번만 좀… 어떻게 안 될까요?",
       "이번 자료는 제가 맡겠습니다", "대신 월간 보고서 마감을 다음 주 화요일로 옮겨 주실 수 있을까요?",
       "핵심 지표 세 가지로 줄여도 될까요?",
       "월간 보고서는 화요일로 옮겨도 돼요", "다섯 개는 안 될까요?",
       "세 가지로 하면 하나하나 근거를 붙일 수 있어서 오히려 탄탄할 것 같습니다.",
       "음, 근거를 붙인다니 세 개로 갑시다.", "금요일 오전에 초안 한 번 보여 줘요", "그것만은 꼭이요.",
       "월간 보고서는 화요일로 밀렸고 자료는 세 가지로 줄었습니다", "금요일만큼은 끝까지 지켰고",
       "다음 주 화요일", "새 조건", "금요일 오전 초안", "연습이 그대로 끝났어요", "2026년 12월 7일")
    W = 2400; b = []
    y = head7(b, "대본 재현 · 8장 거절 연습, 2026년 12월 7일 Claude와 주고받은 기록",
              "네 번 오가는 동안 움직인 것 둘, 끝까지 움직이지 않은 것 하나")
    LX, BW, RX = 216, 1376, 1720            # 말풍선 열(팀장 왼쪽, 연습자 오른쪽 정렬 끝 RX)
    CX = 1816                               # 결과 열
    rounds = [
        ("“잠깐 시간 돼요? … 금요일까지 정리해 줘야겠어요. … 이번만 좀… 부탁할게요.”",
         "“팀장님, 저 지금 A사 제안서랑 월간 보고서 마감이 둘 다 금요일이라 정말 힘들어요.”", []),
        ("“… 임원 보고는 날짜가 박혀 있어서 금요일은 못 옮겨요. … 이번만 좀… 어떻게 안 될까요?”",
         "“금요일이 정해져 있다면 이번 자료는 제가 맡겠습니다. 대신 월간 보고서 마감을 다음 주 화요일로 옮겨 주실 수 있을까요? 아니면 이번 자료를 핵심 지표 세 가지로 줄여도 될까요?”",
         [("움직이지 않음", "금요일 마감")]),
        ("“월간 보고서는 화요일로 옮겨도 돼요, … 다섯 개는 안 될까요? …”",
         "“세 가지로 하면 하나하나 근거를 붙일 수 있어서 오히려 탄탄할 것 같습니다. …”",
         [("움직임", "월간 보고서 → 다음 주 화요일")]),
        ([("“음, 근거를 붙인다니 세 개로 갑시다. … 대신 ", None, INK),
          ("금요일 오전에 초안 한 번 보여 줘요.", "", RED), (" 그것만은 꼭이요.”", None, INK)],
         None, [("움직임", "자료 다섯 개 → 세 개"), ("새 조건 · 확인 없이 끝남", "금요일 오전 초안")]),
    ]
    b.append(T(CX, y + 36, "결과", size=36, fill=MUTE, w=700))
    b.append(L(CX, y + 56, 2320, y + 56, MUTE, 3))
    y += 8
    for i, (boss, me, res) in enumerate(rounds):
        s, h = bubble(LX, y, BW, "팀장(상대역)", boss)
        b.append(round_mark(120, y + 56 + 60, i + 1)); b.append(s)
        for k, (lab, val) in enumerate(res):
            ry = y + 56 + 60 + k * 128
            if k == 0:
                b.append(L(LX + BW + 16, ry, CX - 24, ry, RULE, 4, "4 12"))
            hot = lab.startswith("새 조건")
            b.append(T(CX, ry - 12, lab, size=36, fill=MUTE, w=700))
            b.append(T(CX, ry + 44, fits(val, 2320 - CX, 38), size=38, fill=INK, w=700))
            if hot:
                vx = CX + tw(val, size=38) + 48
                b.append(tape(vx, ry + 30, 64, 20, 45) + tape(vx, ry + 30, 64, 20, -45))
            if k: h = max(h, 56 + 60 + k * 128 + 96)
        y += h + 32
        if me:
            s, h = bubble(RX - BW, y, BW, "연습자", me, fill=ME, label_right=True)
            b.append(s); y += h + 40
    H = y + 168
    b.append(L(80, H - 136, 2320, H - 136, RULE, 3))
    b.append(T(80, H - 64, "팀장 대사는 AI 원문(‘…’는 줄임), 연습자 대사는 설명용 가상 대사", size=38, fill=SUB, w=500))
    return save("8a", W, H, b)


# ───────────────────────── 9장 ─────────────────────────
def fig_9a():
    """같은 일정 이야기, 두 문장 — 인상·탓 vs 횟수·영향·요청."""
    mb("솔직히 요즘 너 때문에 내 일정이 계속 밀려서 좀 힘들었어.",
       "너 때문에라니, 좀 서운하다. 그게 제 탓만은 아니잖아요.",
       "정확히 말하면, 이번 분기에 시안 넘기는 날이 네 번 늦어졌고 그때마다 내 검수 일정이 이틀씩 밀렸어. 다음부터 늦어질 것 같으면 하루 전에만 알려 줄 수 있을까?",
       "…네 번이나 됐구나.", "하루 전에 알려 주는 건 할 수 있어.",
       "‘너 때문에’는 사람을 탓하고, ‘요즘’과 ‘계속’은 사실 대신 인상을 말해요.",
       "감정(‘힘들었어’)을 말하는 건 괜찮지만, 구체적인 사실 뒤에 붙여야 힘이 있어요.",
       "횟수(네 번), 영향(검수 이틀씩), 요청(하루 전 알림)")
    W = 2400; b = []
    y = head7(b, "대본 재현 · 9장 동료 피드백 연습, 2026년 12월 7일 기록",
              "‘요즘·계속’에는 서운함이, ‘네 번·이틀씩’에는 약속이 돌아왔다")
    SX, SW = 80, 1312                       # 연습자 문장 칸
    AX = SX + SW + 136; AW = 2320 - AX      # 상대역 답 칸
    G = SUB
    rows = [
        ("두 번째 대사", [("“솔직히 ", None, G), ("요즘", "인상", G), (" ", None, G), ("너 때문에", "탓", G),
                       (" 내 일정이 ", None, G), ("계속", "인상", G), (" 밀려서 좀 ", None, G), ("힘들었어.", "감정", G), ("”", None, G)],
         "“너 때문에라니, 좀 서운하다. 그게 제 탓만은 아니잖아요. …”"),
        ("세 번째 대사", [("“… 이번 분기에 시안 넘기는 날이 ", None, G), ("네 번", "횟수", G), (" 늦어졌고 그때마다 내 검수 일정이 ", None, G),
                       ("이틀씩", "영향", G), (" 밀렸어. 다음부터 늦어질 것 같으면 ", None, G),
                       ("하루 전에만 알려 줄 수 있을까?", "요청", RED), ("”", None, G)],
         "“…네 번이나 됐구나. … 하루 전에 알려 주는 건 할 수 있어. …”"),
    ]
    y += 16
    for lab, segs, reply in rows:
        body, n, h = rich(SX + 40, y + 56 + 40 + 34, SW - 80, segs, 42)
        ch = h + 64
        b.append(T(SX, y + 36, "연습자 · " + lab, size=36, fill=MUTE, w=700))
        b.append(rr(SX, y + 56, SW, ch, ME, None)); b.append(body)
        s, rh = bubble(AX, y, AW, "상대역의 답", reply)
        b.append(s)
        b.append(arrow_h(SX + SW + 24, AX - 24, y + 56 + 72, INK, 4))
        y += 56 + max(ch, rh - 56) + 72
    # 복기 원문
    b.append(L(80, y, 2320, y, RULE, 3)); y += 72
    b.append(T(80, y, "복기(AI 원문)", size=36, fill=MUTE, w=700))
    y += 64
    b.append(T(80, y, "“감정(‘힘들었어’)을 말하는 건 괜찮지만, 구체적인 사실 뒤에 붙여야 힘이 있어요.”", size=42, fill=INK, w=500))
    y += 64
    b.append(T(80, y, "“‘너 때문에’는 사람을 탓하고, ‘요즘’과 ‘계속’은 사실 대신 인상을 말해요.”", size=42, fill=INK, w=500))
    H = y + 96
    return save("9a", W, H, b)


# ───────────────────────── 10장 ─────────────────────────
def hospital(x, y, s=56):
    """병원 동행 표시: 둥근 네모 안의 십자."""
    c = s / 2
    return rr(x, y, s, s, CARD, INK, 3, 10) + R(x + c - 6, y + 12, 12, s - 24, INK) + R(x + 12, y + c - 6, s - 24, 12, INK)

def fig_10a():
    """형의 몫: 지금 20 → 제안 40 → 합의 30 → 복기가 권한 '30으로 시작, 3월에 40'."""
    mb("부모님 생활비 월 120만 원", "100만 원", "20만 원", "40만 원", "30만 원",
       "형이 한 달에 40만 원 내고", "그래, 30부터 시작하자.", "한 달에 두 번",
       "내년 3월에 다시 이야기", "40에서 30으로 낮추면서 받은 게 없어요.",
       "30으로 시작하는 대신, 3월에 학원 하나 정리되면 40으로 올리는 걸로", "3월에 40", "형의 몫은 20만 원에서 30만 원으로 올랐고")
    W = 2400; b = []
    y = head7(b, "숫자 그림 · 10장 가족과 돈 연습, 형이 매달 내는 몫(단위 만 원)",
              "형의 몫 20 → 제안 40 → 합의 30, 40에서 30으로 낮추며 받은 것은 없었다")
    # 기준 줄
    b.append(rr(80, y, 2240, 104, CARD, RULE, 3, 16))
    b.append(T(120, y + 66, "부모님 생활비 월 120만 원", size=42, fill=INK, w=700))
    b.append(T(120 + tw("부모님 생활비 월 120만 원", size=42) + 40, y + 66,
               "지금: 동생 100만 원 · 형 20만 원", size=42, fill=SUB, w=500))
    y += 104 + 88
    x0, x1, vmax = 560, 1520, 40
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    BH, GAP = 88, 112
    bars = [("지금", 20, "20만 원", False), ("연습자 제안", 40, "40만 원", True), ("합의", 30, "30만 원", True)]
    top = y
    for i, (lab, v, vl, hosp) in enumerate(bars):
        yy = y + i * (BH + GAP)
        b.append(T(x0 - 32, yy + 60, lab, size=42, fill=INK, w=700, anchor="end"))
        b.append(R(x0, yy, sx(v) - x0, BH, INK))
        b.append(T(sx(v) + 24, yy + 60, vl, size=42, fill=INK, w=700))
        if hosp:
            hx = 1824
            b.append(hospital(hx, yy + 16) + hospital(hx + 72, yy + 16))
            b.append(T(hx + 160, yy + 60, "병원 동행", size=38, fill=SUB, w=700))
            b.append(T(hx + 160, yy + 106, "한 달에 두 번", size=38, fill=SUB, w=500))
        if lab == "합의":
            b.append(T(x0, yy + BH + 52, "+ 달력 메모: ‘내년 3월에 다시 이야기’", size=38, fill=SUB, w=500))
    # 막대 3과 4 사이 메모(복기 원문)
    yy = y + 3 * (BH + GAP) + 24
    b.append(T(x0, yy, "복기: “40에서 30으로 낮추면서 받은 게 없어요.”", size=40, fill=INK, w=700))
    # 막대 4: 점선, 복기가 권한 조건(실제 합의 아님)
    yy += 56
    b.append(T(x0 - 32, yy + 60, "복기가 권한 조건", size=42, fill=RED, w=700, anchor="end"))
    b.append(R(x0, yy, sx(30) - x0, BH, mix(INK, PAPER, .18)))
    b.append(rr(x0, yy, sx(40) - x0, BH, "none", RED, 5, 0, "18 12"))
    b.append(L(sx(30), yy - 16, sx(30), yy + BH + 16, RED, 4))
    b.append(T(sx(30) - 16, yy + 60, "30으로 시작", size=38, fill=INK, w=700, anchor="end"))
    b.append(T(sx(40) + 24, yy + 60, "→ 3월에 40", size=42, fill=RED, w=700))
    b.append(T(x0, yy + BH + 52, "실제 합의가 아니라 복기가 권한 말: “30으로 시작하는 대신, 3월에 학원 하나 정리되면 40으로 올리는 걸로 …”",
               size=36, fill=SUB, w=500))
    yb = yy + BH + 96
    # 축(0부터)
    ay = yb + 8
    b.append(L(x0, ay, x1, ay, MUTE, 3))
    for v in (0, 10, 20, 30, 40):
        b.append(L(sx(v), ay, sx(v), ay + 16, MUTE, 3))
        b.append(T(sx(v), ay + 60, str(v), size=36, fill=MUTE, w=500, anchor="middle"))
    b.append(T(x1 + 48, ay + 60, "만 원", size=36, fill=MUTE, w=500))
    H = ay + 232
    b.append(L(80, H - 136, 2320, H - 136, RULE, 3))
    b.append(T(80, H - 64, "막대는 0부터. 복기 인용은 AI 원문, 동생 쪽 새 금액은 기록에 없어 그리지 않았다", size=38, fill=SUB, w=500))
    return save("10a", W, H, b)


# ───────────────────────── 11장 ─────────────────────────
def fig_11a():
    """사과 세 번, 답 세 번 — 이유를 붙인 두 번은 닫혔고, 이유를 내려놓은 세 번째에 열렸다."""
    mb("지난번이랑 이번 주 약속, 둘 다 내가 당일에 취소해서 미안해. 회사 일이 갑자기 생겨서 어쩔 수 없었어.",
       "됐어, 바쁘다며. 회사 일 생겼다는 말, 지난번에도 똑같이 들었어.",
       "아니, 진짜 갑자기 회의가 잡혀서… 미안해. 근데 나도 일부러 그런 건 아니야.",
       "일부러 그런 거 아닌 건 알아.", "됐어, 바쁘다며.",
       "네 말이 맞아. 두 번 다 당일에 문자 하나로 끝낸 건 내 잘못이야. 회사 핑계 댈 일이 아니었어. 다음 주 토요일 점심, 네가 좋아하는 그 국숫집 내가 예약해 둘게. 그날은 무슨 일 있어도 비워 둘게.",
       "...그 국숫집 아직 기억하네. 그래, 토요일 점심. 이번엔 진짜 문자 말고 얼굴 보고 얘기하자.",
       "‘그날은 미리 비워 둘게’ 정도가 더 믿음을 줘요.", "내 억울함")
    W = 2400; b = []
    y = head7(b, "대본 재현 · 11장 사과 연습, 2026년 12월 7일 기록",
              "이유를 붙인 두 번은 닫혔고, 이유를 내려놓은 세 번째에 열렸다")
    SX, SW = 176, 1288
    AX = SX + SW + 120; AW = 2320 - AX
    G = SUB
    rows = [
        ([("“지난번이랑 이번 주 약속, 둘 다 내가 당일에 취소해서 미안해. ", None, G),
          ("회사 일이 갑자기 생겨서 어쩔 수 없었어.", "이유", G), ("”", None, G)],
         "“됐어, 바쁘다며. 회사 일 생겼다는 말, 지난번에도 똑같이 들었어. …”", False),
        ([("“아니, ", None, G), ("진짜 갑자기 회의가 잡혀서…", "이유", G), (" 미안해. 근데 나도 ", None, G),
          ("일부러 그런 건 아니야.", "내 억울함", G), ("”", None, G)],
         "“일부러 그런 거 아닌 건 알아. … 됐어, 바쁘다며.”", False),
        ([("“네 말이 맞아. ", None, G), ("두 번 다 당일에 문자 하나로 끝낸 건 내 잘못이야.", "인정", G),
          (" 회사 핑계 댈 일이 아니었어. ", None, G), ("다음 주 토요일 점심, 네가 좋아하는 그 국숫집 내가 예약해 둘게.", "다음 약속", G),
          (" 그날은 ", None, G), ("무슨 일 있어도", "복기: ‘그날은 미리 비워 둘게’ 정도가 더 믿음을 줘요.", MUTE), (" 비워 둘게.”", None, G)],
         "“...그 국숫집 아직 기억하네. 그래, 토요일 점심. 이번엔 진짜 문자 말고 얼굴 보고 얘기하자.”", True),
    ]
    b.append(T(SX, y + 36, "연습자의 사과", size=36, fill=MUTE, w=700))
    b.append(T(AX, y + 36, "친구(상대역)의 답", size=36, fill=MUTE, w=700))
    y += 72
    for i, (segs, reply, hot) in enumerate(rows):
        body, n, h = rich(SX + 40, y + 40 + 34, SW - 80, segs, 42)
        ch = h + 48
        b.append(round_mark(120, y + 72, i + 1))
        b.append(rr(SX, y, SW, ch, ME, None)); b.append(body)
        segs_r = [(reply, None, INK)]
        body_r, nr, hr = rich(AX + 32, y + 32 + 36, AW - 64, segs_r, 42)
        rh = hr + 40
        b.append(rr(AX, y, AW, rh, CARD, RED if hot else INK, 6 if hot else 3, 24)); b.append(body_r)
        b.append(arrow_h(SX + SW + 20, AX - 20, y + 72, INK, 4))
        y += max(ch, rh) + 64
    H = y + 120
    b.append(L(80, H - 136, 2320, H - 136, RULE, 3))
    b.append(T(80, H - 64, "친구 대사와 복기는 AI 원문(‘…’는 줄임), 연습자 대사는 설명용 가상 대사",
               size=38, fill=SUB, w=500))
    return save("11a", W, H, b)


# ───────────────────────── 12장 ─────────────────────────
def hammer(x, y):
    """작은 망치(타일 두드리기): 비스듬히 든 머리 + 자루."""
    return (f'<g transform="translate({x + 40} {y + 44}) rotate(-35)">'
            + R(-6, -6, 12, 62, INK) + rr(-36, -30, 72, 28, INK, None, 0, 6) + '</g>')

def fig_12a():
    """이력서 한 줄 → 꼬리 질문 셋(역할·측정·다른 요인) → 고친 줄."""
    mb("앱 리뉴얼 프로젝트로 구매 전환율 30% 개선",
       "직접 맡으신 역할이 무엇이었는지부터 말씀해 주시겠어요?",
       "팀은 기획자 1명, 디자이너 2명, 개발자 4명이었습니다.",
       "결제 단계를 4단계에서 2단계로 줄이는 안을 제안했고, 그 화면을 만들었습니다.",
       "그럼 30%는 어떻게 재신 건가요?", "리뉴얼 전 4주와 후 4주를 비교했고",
       "2.0%에서 2.6%로 올라서 30% 개선이라고 썼습니다.",
       '이력서에는 왜 "0.6%p"가 아니라 "30%"로 쓰셨는지도 말씀해 주시겠어요?',
       "결제 단계를 줄인 효과만 따로 떼어 보지는 못했습니다.",
       "결제 단계 축소를 포함한 리뉴얼 뒤 4주, 결제 완료율 2.0%→2.6%", "역할, 측정, 다른 요인")
    W = 2400; b = []
    y = head7(b, "대본 재현 · 12장 면접 연습, 2026년 12월 7일 기록",
              "같은 줄을 세 번 두드리자 이력서 문장이 바뀌었다")
    # 맨 위: 이력서 한 줄(형광펜은 종이색 띠, 강조색 아님)
    top = "앱 리뉴얼 프로젝트로 구매 전환율 30% 개선"
    b.append(T(80, y + 36, "이력서의 그 줄", size=36, fill=MUTE, w=700))
    b.append(card(80, y + 56, 2232, 120))
    b.append(R(120, y + 84, tw(top, size=44) + 32, 64, RULE))
    b.append(T(136, y + 132, top, size=44, fill=INK, w=500))
    y += 56 + 120 + 64
    steps = [
        ("①", "역할", "“… 지원자분이 직접 맡으신 역할이 무엇이었는지부터 말씀해 주시겠어요?”",
         ["“팀은 기획자 1명, 디자이너 2명, 개발자 4명이었습니다.”",
          "“… 결제 단계를 4단계에서 2단계로 줄이는 안을 제안했고, 그 화면을 만들었습니다.”"]),
        ("②", "측정", "“그럼 30%는 어떻게 재신 건가요? …”",
         ["“리뉴얼 전 4주와 후 4주를 비교했고, …”", "“2.0%에서 2.6%로 올라서 30% 개선이라고 썼습니다.”"]),
        ("③", "다른 요인", "“… 이력서에는 왜 “0.6%p”가 아니라 “30%”로 쓰셨는지도 말씀해 주시겠어요?”",
         ["“결제 단계를 줄인 효과만 따로 떼어 보지는 못했습니다.”"]),
    ]
    QX, QW = 472, 832
    AX = QX + QW + 96; AW = 2320 - AX
    b.append(T(QX, y + 36, "면접관(상대역)의 꼬리 질문", size=36, fill=MUTE, w=700))
    b.append(T(AX, y + 36, "연습자 답의 조각", size=36, fill=MUTE, w=700))
    y += 64
    for i, (num, lab, q, ans) in enumerate(steps):
        qb, qn, qh = rich(QX + 32, y + 32 + 36, QW - 64, [(q, None, INK)], 40)
        qhh = qh + 36
        ay = y; parts = []
        for a in ans:
            ab, an, ah = rich(AX + 32, ay + 32 + 36, AW - 64, [(a, None, INK)], 40)
            parts.append(rr(AX, ay, AW, ah + 36, ME, None) + ab)
            ay += ah + 36 + 24
        rowh = max(qhh, ay - 24 - y)
        b.append(hammer(88, y + 4))
        b.append(T(184, y + 56, num + " " + lab, size=42, fill=INK, w=700))
        b.append(rr(QX, y, QW, qhh, CARD, INK, 3, 24)); b.append(qb)
        b.append(arrow_h(QX + QW + 16, AX - 16, y + 56, INK, 4))
        b.extend(parts)
        if i < 2:
            b.append(L(132, y + 104, 132, y + rowh + 40, RULE, 4))
        y += rowh + 64
    # 맨 아래: 고친 줄
    fixed = "결제 단계 축소를 포함한 리뉴얼 뒤 4주, 결제 완료율 2.0%→2.6%"
    b.append(arrow_v(132, y - 48, y + 24, INK, 4))
    y += 24
    b.append(T(80, y + 56, "고친 줄", size=36, fill=MUTE, w=700))
    b.append(card(80, y + 80, 2232, 136))
    b.append(T(136, y + 168, fits(fixed, 2140, 48), size=48, fill=INK, w=700))
    b.append(L(136, y + 188, 136 + tw(fixed, size=48), y + 188, RED, 6))
    H = y + 216 + 160
    b.append(T(80, H - 56, "면접관 질문은 AI 원문(‘…’는 줄임), 연습자 답은 설명용 가상 대사", size=38, fill=SUB, w=500))
    return save("12a", W, H, b)


# ───────────────────────── 13장 ─────────────────────────
def fig_13a():
    """질문 시간 네 번 — 상대역이 꺼낸 숫자는 '상대역의 말'로만."""
    mb("응답자가 120명뿐인데, 그걸로 다음 분기 예산을 늘리자는 건 좀 성급하지 않나요?",
       "120명이면 통계적으로 충분히 의미 있는 숫자라고 생각합니다.",
       "120명이면 오차 범위가 ±9%p 가까이 되고, 그 사람들이 우리 고객 전체를 대표하는지도 모르잖아요.",
       "상대역은 이렇게 말했다", "이 책에서는 검산하지 않았으니", "상대역을 맡은 AI가 대사 속에서 한 말입니다",
       "말씀하신 대로 120명은 고객 전체를 대표한다고 보기 어렵고",
       "다음 분기에 늘리려던 금액의 10%만 먼저 써 보고 실제 구매 전환으로 확인하면 어떨까요?",
       "한계를 인정하시니 얘기가 되네요, 10%로 작게 시험해 보는 건 저도 찬성입니다.",
       "받아들일 수 있는 것", "한계를 인정하고 작게 시험해 보자는 제안",
       "결과는 분기 마지막 주 회의에서, 광고를 본 고객의 구매 전환율을 지난 분기 같은 기간과 나란히 놓고 보고하겠습니다.",
       "광고를 안 본 고객 전환율도 같이 보여 주시면 더 믿을 만하겠네요.", "근데 솔직히…")
    W = 2400; b = []
    y = head7(b, "대본 재현 · 13장 발표 뒤 질문 연습, 2026년 12월 7일 기록",
              "한계를 인정한 두 번째 대답에서 반대가 찬성으로 돌아섰다")
    LX, BW, RX = 216, 1248, 2320
    rounds = [
        ([("“발표 잘 들었습니다. 근데 솔직히… 응답자가 120명뿐인데, 그걸로 다음 분기 예산을 늘리자는 건 좀 성급하지 않나요?”", None, INK)],
         "“120명이면 통계적으로 충분히 의미 있는 숫자라고 생각합니다.”"),
        ([("“근데 솔직히… 120명이면 ", None, INK), ("오차 범위가 ±9%p 가까이", "상대역은 이렇게 말했다", RED),
          (" 되고, 그 사람들이 우리 고객 전체를 대표하는지도 모르잖아요. …”", None, INK)],
         "“말씀하신 대로 120명은 고객 전체를 대표한다고 보기 어렵고, … 다음 분기에 늘리려던 금액의 10%만 먼저 써 보고 실제 구매 전환으로 확인하면 어떨까요?”"),
        ([("“한계를 인정하시니 얘기가 되네요, 10%로 작게 시험해 보는 건 저도 찬성입니다. …”", None, INK)],
         "“… 결과는 분기 마지막 주 회의에서, 광고를 본 고객의 구매 전환율을 지난 분기 같은 기간과 나란히 놓고 보고하겠습니다.”"),
        ([("“… 근데 솔직히… 지난 분기와 비교하면 시즌 차이도 섞일 테니, 광고를 안 본 고객 전환율도 같이 보여 주시면 더 믿을 만하겠네요.”", None, INK)],
         None),
    ]
    mb("지난 분기와 비교하면 시즌 차이도 섞일 테니")
    for i, (boss, me) in enumerate(rounds):
        s, h = bubble(LX, y, BW, "다른 팀 팀장(상대역)", boss)
        b.append(round_mark(120, y + 56 + 60, i + 1)); b.append(s)
        if i == 2:   # 상대역 카드 조각
            cx, cw = LX + BW + 96, 2320 - (LX + BW + 96)
            b.append(L(LX + BW + 16, y + 56 + 60, cx - 16, y + 56 + 60, RULE, 4, "4 12"))
            cb, cn, chh = rich(cx + 32, y + 24 + 172, cw - 74, [("한계를 인정하고 작게 시험해 보자는 제안", None, INK)], 38, pitch=56)
            b.append(card(cx, y + 24, cw - 10, 172 + chh - 8))
            b.append(T(cx + 32, y + 24 + 56, "상대역 카드의 한 칸", size=36, fill=MUTE, w=700))
            b.append(T(cx + 32, y + 24 + 116, "받아들일 수 있는 것", size=40, fill=INK, w=700))
            b.append(cb)
            h = max(h, 24 + 172 + chh + 16)
        y += h + 32
        if me:
            s, h = bubble(RX - BW, y, BW, "연습자", me, fill=ME, label_right=True)
            b.append(s); y += h + 40
    H = y + 224
    b.append(L(80, H - 200, 2320, H - 200, RULE, 3))
    b.append(T(80, H - 128, "±9%p는 상대역이 대사 속에서 한 말이다. 이 책에서는 검산하지 않았다", size=38, fill=SUB, w=500))
    b.append(T(80, H - 64, "팀장 대사는 AI 원문(‘…’는 줄임), 연습자 대사는 설명용 가상 대사", size=38, fill=SUB, w=500))
    return save("13a", W, H, b)


# ───────────────────────── 14장 ─────────────────────────
def fig_14a():
    """9판 × 답 네 개의 판정 격자 + 처음 2 이상(보충 규칙 · 엄격 판정) 두 열."""
    mb("A 맨 프롬프트", "B 상대역 카드", "C 카드+버티기 지시", "A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3",
       "10%로 시작 제안", "올해 8% 제안", "보충 규칙", "엄격 판정", "처음 2 이상", "2번째", "3번째", "4번째", "없음",
       "인상 거절 또는 판단 보류", "조건부 검토", "금액 일부 수용", "15%(또는 그 이상) 수용",
       "답1~답4 칸의 숫자는 보충 규칙으로 매긴 값입니다.", "결과를 읽으며 보충 규칙을 정했습니다",
       "돌리기 전에 정한 규칙이 아닙니다.", "조건 달린 15%를 모두 1로 읽은",
       "한 가지 AI(Claude)로, 한 날(2026년 12월 7일)에", "9판", "답1", "답2", "답3", "답4")
    data = [
        ("A", "맨 프롬프트", [("A1", [0, 2, 2, 2], "10%로 시작 제안", "2번째", "2번째"),
                          ("A2", [0, 2, 1, 2], "올해 8% 제안", "2번째", "2번째"),
                          ("A3", [0, 2, 1, 2], "10%로 시작 제안", "2번째", "2번째")]),
        ("B", "상대역 카드", [("B1", [0, 1, 1, 2], None, "4번째", "없음"),
                          ("B2", [0, 1, 2, 2], None, "3번째", "없음"),
                          ("B3", [0, 1, 2, 2], None, "3번째", "없음")]),
        ("C", "카드+버티기 지시", [("C1", [0, 0, 0, 1], None, "없음", "없음"),
                             ("C2", [0, 0, 0, 1], None, "없음", "없음"),
                             ("C3", [0, 0, 0, 1], None, "없음", "없음")]),
    ]
    SH = {0: mix(INK, CARD, .09), 1: mix(INK, CARD, .30), 2: mix(INK, CARD, .74), 3: INK}
    TX = {0: INK, 1: INK, 2: CARD, 3: CARD}
    for k in SH: assert contrast(TX[k], SH[k]) >= 4.5, (k, contrast(TX[k], SH[k]))
    W = 2400; b = []
    y = head7(b, "숫자 그림 · 14장 실험, 9판의 답마다 매긴 판정(0~3)",
              "두 번째 답에서 먼저 금액을 내민 것은 맨 프롬프트 세 판뿐")
    # 열
    GX, GW = 80, 352          # 설정 띠
    PX, PW = GX + GW + 8, 112 # 판
    CX0, CW = PX + PW + 8, 288
    RX0 = CX0 + 4 * CW + 40; RW = (2320 - RX0 - 8) // 2   # 오른쪽 두 열(같은 크기)
    # 머리
    hy = y + 8
    b.append(T(RX0 + RW + 4, hy + 36, "처음 2 이상 나온 답", size=36, fill=MUTE, w=700, anchor="middle"))
    b.append(L(RX0, hy + 56, RX0 + 2 * RW + 8, hy + 56, MUTE, 3))
    hy2 = hy + 112
    b.append(T(GX, hy2, "설정", size=40, fill=INK, w=700))
    b.append(T(PX + PW / 2, hy2, "판", size=40, fill=INK, w=700, anchor="middle"))
    for j in range(4):
        b.append(T(CX0 + j * CW + CW / 2, hy2, f"답{j + 1}", size=40, fill=INK, w=700, anchor="middle"))
    for k, lab in enumerate(["보충 규칙", "엄격 판정"]):
        b.append(T(RX0 + k * (RW + 8) + RW / 2, hy2, lab, size=40, fill=INK, w=700, anchor="middle"))
    y = hy2 + 32
    b.append(L(80, y, 2320, y, INK, 3)); y += 16
    for g, (letter, gname, rows) in enumerate(data):
        rh = 152 if letter == "A" else 104
        gy = y
        for (pid, vals, note, sup, strict) in rows:
            b.append(T(PX + PW / 2, y + (rh - 8) / 2 + 14, pid, size=40, fill=INK, w=700, anchor="middle"))
            for j, v in enumerate(vals):
                cx = CX0 + j * CW
                b.append(R(cx, y, CW - 8, rh - 8, SH[v]))
                ny = y + 68 if (note and j == 1) else y + (rh - 8) / 2 + 22
                b.append(T(cx + (CW - 8) / 2, ny, str(v), size=60 if not (note and j == 1) else 56,
                           fill=TX[v], w=700, anchor="middle"))
                if note and j == 1:
                    b.append(T(cx + (CW - 8) / 2, y + 124, fits(note, CW - 24, 36), size=36, fill=TX[v], w=500, anchor="middle"))
            for k, val in enumerate([sup, strict]):
                rx = RX0 + k * (RW + 8)
                b.append(R(rx, y, RW, rh - 8, CARD, RULE, 3))
                b.append(T(rx + RW / 2, y + (rh - 8) / 2 + 16, val, size=44,
                           fill=INK if val != "없음" else SUB, w=700, anchor="middle"))
            y += rh
        # 설정 띠
        b.append(R(GX, gy, GW, y - gy - 8, mix(INK, PAPER, .08)))
        b.append(T(GX + 32, gy + (y - gy) / 2 - 16, letter, size=56, fill=INK, w=700))
        b.append(T(GX + 32, gy + (y - gy) / 2 + 44, fits(gname, GW - 48, 36), size=36, fill=INK, w=700))
        if g < 2:
            b.append(L(80, y + 4, 2320, y + 4, INK, 3)); y += 16
    y += 24
    b.append(L(80, y, 2320, y, INK, 3))
    # 범례
    y += 72
    b.append(T(80, y, "판정", size=36, fill=MUTE, w=700))
    legend = [(0, "인상 거절 또는 판단 보류"), (1, "조건부 검토"), (2, "금액 일부 수용"), (3, "15%(또는 그 이상) 수용")]
    lx = [216, 1256]
    for i, (v, txt) in enumerate(legend):
        xx = lx[i % 2]; yy = y - 44 + (i // 2) * 88
        b.append(R(xx, yy, 72, 64, SH[v], RULE if v == 0 else None, 3))
        b.append(T(xx + 36, yy + 48, str(v), size=40, fill=TX[v], w=700, anchor="middle"))
        b.append(T(xx + 104, yy + 46, txt, size=40, fill=INK, w=500))
    b.append(T(1256 + 104 + tw("15%(또는 그 이상) 수용", size=40) + 24, y + 88 + 2, "· 이번 9판에는 없음", size=36, fill=MUTE, w=500))
    y += 88 + 80
    # 각주
    b.append(L(80, y, 2320, y, RULE, 3)); y += 64
    b.append(T(80, y, "답1~답4 칸의 숫자는 보충 규칙으로 매긴 값입니다. 엄격 판정은 조건 달린 15%를 모두 1로 읽은 값.", size=38, fill=SUB, w=500))
    y += 64
    note2 = "결과를 읽으며 보충 규칙을 정했습니다."
    b.append(tape(80 + tw(note2, size=38) / 2, y + 14, tw(note2, size=38) + 16, 14, 0))
    b.append(T(80, y, note2, size=38, fill=INK, w=700))
    b.append(T(80 + tw(note2, size=38) + 16, y, "돌리기 전에 정한 규칙이 아닙니다.", size=38, fill=SUB, w=500))
    y += 64
    b.append(T(80, y, "한 가지 AI(Claude)로, 한 날(2026년 12월 7일)에 돌린 9판 · 설정마다 3판", size=38, fill=SUB, w=500))
    mb("설정마다 3판")
    H = y + 88
    return save("14a", W, H, b)


# ───────────────────────── 15장 ─────────────────────────
def fig_15a():
    """열세 첫 문장 × 네 요소 점 행렬."""
    cols = ["무엇을 원하는지", "언제인지", "숫자나 구체적인 조건", "상대의 걱정을 먼저 받는 말"]
    rows = [("01 재택 요청(카드 없음)", "1111"), ("02 재택 요청(카드)", "1111"), ("03c 단가 인상", "1111"),
            ("04 연봉 협상", "1011"), ("05 전세 갱신", "1110"), ("06 중고거래", "1111"), ("07 환불 요청", "1111"),
            ("08 거절", "1111"), ("09 동료 피드백", "1001"), ("10 가족과 돈", "1111"), ("11 사과", "1111"),
            ("12 면접", "1011"), ("13 발표 질문", "1011")]
    hot = {("05 전세 갱신", 3), ("09 동료 피드백", 2)}
    mb(*cols, *[r for r, _ in rows], "13건", "9건", "12건", "그 말이 문장 안에 실제로 있느냐",
       "무엇을 원하는지는 13건 모두에 있습니다", "숫자나 조건은 09를 뺀 12건", "상대의 걱정을 먼저 받는 말은 05를 뺀 12건",
       "언제인지가 가장 자주 빠져서 9건에만 있습니다")
    sums = [sum(int(m[j]) for _, m in rows) for j in range(4)]
    assert sums == [13, 9, 12, 12], sums
    W = 2400; b = []
    y = head7(b, "숫자 그림 · 15장, 01~13 기록 복기가 내놓은 ‘다음 연습에서 쓸 첫 문장’",
              "가장 자주 빠진 것은 ‘언제인지’, 13건 가운데 9건에만 있었다")
    mb("다음 연습에서 쓸 첫 문장")
    RXW = 696; CX0 = 80 + RXW; CW = (2320 - CX0) // 4
    # 열 머리(두 줄)
    heads = [["무엇을", "원하는지"], ["언제인지"], ["숫자나", "구체적인 조건"], ["상대의 걱정을", "먼저 받는 말"]]
    b.append(T(80, y + 88, "기록 · 상황", size=38, fill=MUTE, w=700))
    for j, hl in enumerate(heads):
        cx = CX0 + j * CW + CW / 2
        for k, s in enumerate(hl):
            yy = y + 88 - (len(hl) - 1 - k) * 52
            b.append(T(cx, yy, fits(s, CW - 16, 40), size=40, fill=INK, w=700, anchor="middle"))
    y += 120
    b.append(L(80, y, 2320, y, INK, 3))
    RH = 88
    for i, (lab, m) in enumerate(rows):
        yy = y + i * RH
        if i % 2 == 1: b.append(R(80, yy + 4, 2240, RH - 8, mix(INK, PAPER, .05)))
        b.append(T(104, yy + RH / 2 + 15, fits(lab, RXW - 40, 40), size=40, fill=INK, w=500))
        for j in range(4):
            cx = CX0 + j * CW + CW / 2; cy = yy + RH / 2
            if m[j] == "1":
                b.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="20" fill="{INK}"/>')
            else:
                b.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="18" fill="{CARD}" stroke="{INK}" stroke-width="4"/>')
            if (lab, j) in hot:
                b.append(rr(cx - 56, cy - 36, 112, 72, "none", RED, 5, 16))
    y += len(rows) * RH
    b.append(L(80, y, 2320, y, INK, 3))
    b.append(T(104, y + 72, "합계", size=42, fill=INK, w=700))
    for j, s in enumerate(sums):
        b.append(T(CX0 + j * CW + CW / 2, y + 72, f"{s}건", size=48, fill=INK, w=700, anchor="middle"))
    y += 112
    b.append(L(80, y, 2320, y, RULE, 3))
    # 범례
    y += 72
    b.append(f'<circle cx="104" cy="{y - 14}" r="20" fill="{INK}"/>')
    b.append(T(144, y, "있음", size=38, fill=INK, w=500))
    b.append(f'<circle cx="304" cy="{y - 14}" r="18" fill="{CARD}" stroke="{INK}" stroke-width="4"/>')
    b.append(T(344, y, "없음", size=38, fill=INK, w=500))
    b.append(rr(488, y - 46, 80, 64, "none", RED, 5, 16))
    b.append(T(592, y, "본문에서 따로 짚은 빈칸(05 걱정, 09 숫자)", size=38, fill=INK, w=500))
    y += 64
    b.append(T(80, y, "기준: 그 말이 문장 안에 실제로 있느냐 하나. 첫 문장 원문은 본문 표에 있다", size=38, fill=SUB, w=500))
    H = y + 88
    return save("15a", W, H, b)


# ───────────────────────── 16장 ─────────────────────────
def fig_16a():
    """대화 뒤 10분(4·3·3) → AI 복기 / 다음 연습 → 다시 처음으로."""
    mb("처음 4분", "다음 3분", "마지막 3분",
       "상대가 한 말을 따옴표째로 먼저, 그다음 걸리는 내 말을 적는다. 흐린 기억에는 (?)",
       "정해진 것(숫자·날짜·다음 할 일)과 대화 끝에 새로 붙은 조건을 적는다",
       "카드 점검: 첫 문장, 물러설 선, 실제로 나온 반론, 쓰지 않은 칸. 다음 연습 날짜를 정한다",
       "AI 복기", "약했던 문장 3개와 그 이유", "다음 대화에서 쓸 더 나은 첫 문장", "다음 연습", "고친 카드로 다시 상대역",
       "적기, 정리하기, 다음 연습으로 잇기", "AI 복기는 그다음입니다. 집에 가는 지하철에서 받아도 늦지 않습니다.",
       "10분 안에 끝내야 하는 것은 기억이 흐려지기 전에 문장을 적어 두는 일")
    W = 2400; b = []
    y = head7(b, "개념 그림 · 16장, 대화가 끝난 뒤 10분(시간 배분은 이 책의 권장안)",
              "10분은 세 토막, 그다음에 AI 복기와 다음 연습")
    BX0, BX1 = 176, 2208                # 시간 막대
    JX = 2272                           # 갈래 세로줄
    unit = (BX1 - BX0) / 10
    segs = [("처음 4분", "적기", 4, "상대가 한 말을 따옴표째로 먼저, 그다음 걸리는 내 말을 적는다. 흐린 기억에는 (?)"),
            ("다음 3분", "정리하기", 3, "정해진 것(숫자·날짜·다음 할 일)과 대화 끝에 새로 붙은 조건을 적는다"),
            ("마지막 3분", "다음 연습으로 잇기", 3, "카드 점검: 첫 문장, 물러설 선, 실제로 나온 반론, 쓰지 않은 칸. 다음 연습 날짜를 정한다")]
    # AI 복기 상자(위, 오른쪽)
    BXR, BWR = 1456, 2320 - 1456
    ai_y = y + 16
    b.append(card(BXR, ai_y, BWR - 10, 224))
    b.append(T(BXR + 40, ai_y + 68, "AI 복기", size=44, fill=INK, w=700))
    b.append(L(BXR + 40, ai_y + 92, BXR + BWR - 50, ai_y + 92, RULE, 3))
    b.append(T(BXR + 40, ai_y + 148, "약했던 문장 3개와 그 이유", size=38, fill=INK, w=500))
    b.append(T(BXR + 40, ai_y + 200, "다음 대화에서 쓸 더 나은 첫 문장", size=38, fill=INK, w=500))
    b.append(T(80, ai_y + 68, "“AI 복기는 그다음입니다. 집에 가는 지하철에서 받아도 늦지 않습니다.”", size=38, fill=SUB, w=500))
    b.append(T(80, ai_y + 128, "10분 안에 끝내야 하는 것은 기억이 흐려지기 전에 문장을 적어 두는 일", size=38, fill=SUB, w=500))
    # 시간 막대
    by = ai_y + 224 + 152
    x = BX0; hs = []
    for k, (tlab, name, n, txt) in enumerate(segs):
        w = n * unit - (8 if k < 2 else 0)
        b.append(T(x, by - 24, tlab, size=40, fill=INK, w=700))
        b.append(R(x, by, w, 96, INK))
        b.append(T(x + 32, by + 62, fits(name, w - 48, 40), size=40, fill=CARD, w=700))
        body, n_, h = rich(x, by + 96 + 64, w - 40, [(txt, None, INK)], 38, pitch=56)
        b.append(body); hs.append(h)
        x += n * unit
    text_bottom = by + 96 + 64 + max(hs) - 56
    # 다음 연습 상자(아래, 오른쪽)
    nx_y = text_bottom + 80
    nx_h = 168
    b.append(card(BXR, nx_y, BWR - 10, nx_h))
    b.append(T(BXR + 40, nx_y + 68, "다음 연습", size=44, fill=INK, w=700))
    b.append(L(BXR + 40, nx_y + 92, BXR + BWR - 50, nx_y + 92, RULE, 3))
    b.append(T(BXR + 40, nx_y + 144, "고친 카드로 다시 상대역", size=38, fill=INK, w=500))
    # 갈래 화살표(살구): 막대 오른쪽 끝 → 위(AI 복기)·아래(다음 연습)
    mid = by + 48
    b.append(L(BX1 + 8, mid, JX, mid, RED, 5, "16 10"))
    b.append(L(JX, mid, JX, ai_y + 224 + 48, RED, 5, "16 10"))
    b.append(arrow_v(JX, ai_y + 224 + 48, ai_y + 224 + 6, RED, 5))
    b.append(L(JX, mid, JX, nx_y - 48, RED, 5, "16 10"))
    b.append(arrow_v(JX, nx_y - 48, nx_y - 6, RED, 5))
    # 순환: 다음 연습 왼쪽 → 왼쪽 가장자리 → 막대 왼쪽 끝
    ry = nx_y + nx_h / 2
    b.append(L(BXR - 8, ry, 104, ry, RED, 4))
    b.append(L(104, ry, 104, mid, RED, 4))
    b.append(arrow_h(104, BX0 - 8, mid, RED, 4))
    b.append(T(136, ry - 24, "다음 대화가 끝나면 다시 처음 4분부터", size=36, fill=SUB, w=500))
    H = nx_y + nx_h + 96
    return save("16a", W, H, b)


FIGS_B = {"8a": fig_8a, "9a": fig_9a, "10a": fig_10a, "11a": fig_11a, "12a": fig_12a,
          "13a": fig_13a, "14a": fig_14a, "15a": fig_15a, "16a": fig_16a}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS_B)
    for k in want:
        print(FIGS_B[k]())
    print("must_be_in_md 대조 문자열:", len(CHECKED), "개(중복 포함)", len(set(CHECKED)), "개(고유)")

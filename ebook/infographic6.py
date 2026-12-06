# -*- coding: utf-8 -*-
"""
6권 『AI 오답노트』 본문 그림 — 오답노트 세계(모눈 종이·연필 먹색·빨간 펜 채점).
  · 아티팩트(artifact): AI 답변·조사표·PDF 줄·공시 목록처럼 '화면/문서' 자체를 재현하고 그 위에 빨간 펜으로 채점
  · 인포그래픽(chart): 숫자를 그린 그림. 정밀한 선, 막대는 0부터
  · 드로잉(sketch): 개념 그림(막는 장치 흐름 등). 손으로 그은 선
규칙(design.md): 강조색은 빨간 펜 하나(그림당 1~2곳), 글자 대비 4.5:1·선 3:1 자동 검사, 글자 역할 4단계,
                 사선 연결선·그림자·글로우 금지, 그림 속 숫자·인용은 source/book6.md에 있어야 한다(must_be_in_md).
                 손글씨(나눔손글씨 펜)는 빨간 펜 정정에만 쓴다.
산출: build/img/ig6_<id>.png (폭 2400px = 본문 118mm)
"""
import math, pathlib, random, re, sys, cairosvg
from PIL import ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
IMG = ROOT / "build" / "img"; IMG.mkdir(parents=True, exist_ok=True)
MD = re.sub(r"\s+", " ", (ROOT / "source" / "book6.md").read_text(encoding="utf-8"))
SANS, SERIF, MONO, PEN = "Noto Sans CJK KR", "Noto Serif CJK KR", "JetBrains Mono", "Nanum Pen Script"
F_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F_PEN = "/usr/share/fonts/truetype/nanum/NanumPen.ttf"
F_SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"

PAPER, GRID, INK, SUB, MUTE, RULE, CARD = "#FBFAF4", "#E3EAEE", "#1F2328", "#3F454D", "#5F656D", "#D3D8DC", "#FFFFFF"
RED, RED_SOFT = "#C8102E", "#FBE3E5"          # 빨간 펜(글자·선 겸용 — 종이 위 4.5:1 이상)
ROLE = {"title": 64, "head": 48, "body": 42, "note": 38}

def _lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True); return (la + .05) / (lb + .05)
for _c in (INK, SUB, MUTE, RED):
    assert contrast(_c, PAPER) >= 4.5 and contrast(_c, CARD) >= 4.5, _c
assert contrast(RULE, CARD) < 3   # 괘선은 일부러 옅게(글자 아님)

def must_be_in_md(*texts):
    for s in texts:
        assert re.sub(r"\s+", " ", s) in MD, f"원고에 없는 숫자/문구: {s}"

def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
_HAN = re.compile(r"[가-힣ㄱ-ㆎ]")
def T(x, y, s, role="body", fill=INK, w=500, anchor="start", font=SANS, size=None, ls=0, rot=None):
    if font == MONO and _HAN.search(str(s)): font = SANS
    tr = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot is not None else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-family="{font}" font-size="{size or ROLE[role]}" font-weight="{w}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}"{tr}>{esc(s)}</text>')
def tw(s, role="body", size=None, pen=False, serif=False):
    if serif: return ImageFont.truetype(F_SERIF, size or ROLE[role], index=1).getlength(str(s))
    if pen: return ImageFont.truetype(F_PEN, size or ROLE[role]).getlength(str(s))
    return ImageFont.truetype(F_BOLD, size or ROLE[role], index=1).getlength(str(s))
def R(x, y, w, h, fill="none", stroke=None, sw=3):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{fill}"{st}/>'
def L(x1, y1, x2, y2, c=INK, sw=3, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" stroke="{c}" stroke-width="{sw}" fill="none"{d}/>'
def card(x, y, w, h):   # 종이 위에 놓인 흰 문서(평면 오프셋으로 두께)
    return R(x + 10, y + 10, w, h, RULE) + R(x, y, w, h, CARD, INK, 4)

# ── 빨간 펜: 손으로 그은 선(결정적 난수)
_rnd = random.Random(66)
def _j(a=4): return _rnd.uniform(-a, a)
def pen(x1, y1, x2, y2, sw=7, c=RED):
    mx, my = (x1 + x2) / 2 + _j(5), (y1 + y2) / 2 + _j(5)
    return (f'<path d="M{x1+_j():.1f} {y1+_j():.1f} Q{mx:.1f} {my:.1f} {x2+_j():.1f} {y2+_j():.1f}" stroke="{c}" '
            f'stroke-width="{sw}" fill="none" stroke-linecap="round"/>')
def pen_strike(x, y, w, size):   # 글자 가운데를 지나는 취소선
    return pen(x - 10, y - size * .32, x + w + 10, y - size * .38, max(6, size // 7))
def pen_circle(cx, cy, rx, ry, sw=6):
    pts = [(cx + (rx + _j(5)) * math.cos(t / 22 * 2 * math.pi + .4), cy + (ry + _j(5)) * math.sin(t / 22 * 2 * math.pi + .4)) for t in range(25)]
    return f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}" stroke="{RED}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
def pen_arrow(x1, y1, x2, y2, sw=6):
    a = math.atan2(y2 - y1, x2 - x1); h = 30
    p1 = (x2 - h * math.cos(a - .5), y2 - h * math.sin(a - .5)); p2 = (x2 - h * math.cos(a + .5), y2 - h * math.sin(a + .5))
    return pen(x1, y1, x2, y2, sw) + pen(*p1, x2, y2, sw) + pen(*p2, x2, y2, sw)
def hand(x, y, s, size=64, anchor="start", rot=-2):   # 손글씨 정정(빨간 펜만)
    return T(x, y, s, size=size, fill=RED, w=400, anchor=anchor, font=PEN, rot=rot)

def save(name, W, H, body, grid=True):
    g = ""
    if grid:
        g = "".join(f'<path d="M{x} 0 V{H}" stroke="{GRID}" stroke-width="2"/>' for x in range(0, W, 48)) + \
            "".join(f'<path d="M0 {y} H{W}" stroke="{GRID}" stroke-width="2"/>' for y in range(0, H, 48))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>{g}{"".join(body)}</svg>')
    out = IMG / f"ig6_{name}.png"
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=W, output_height=H)
    return out

def head(b, kind, title, y=96):
    b.append(T(80, y, kind, size=34, fill=MUTE, w=700, ls=4))
    b.append(T(80, y + 84, title, "title", INK, 700))
    b.append(L(80, y + 124, 2320, y + 124, INK, 3))
    return y + 210

# ───────────────────────── 프롤로그 ─────────────────────────
def fig_p1():
    """4권 PDF의 실제 줄 — 단어 가운데서 넘어가는 줄 끝에 빨간 동그라미."""
    lines = ["프롤로그의 그 알림으로 돌아가 보겠습니", "다. A사가 매출의 절반을 넘는 대형 수주를",
             "따냈다는 소식이었습니다. 제목만 보면 회", "사의 1년 매출이 절반 넘게 불어날 것 같습", "니다."]
    must_be_in_md("프롤로그의 그 알림으로 돌아가 보겠습니", "제목만 보면 회", "불어날 것 같습", "145쪽에서 140쪽")
    W, H = 2400, 1360; b = []
    y0 = head(b, "화면 재현 · 4권 PDF, 2026년 11월 23일 이전", "설정은 ‘단어 단위’, 실제 쪽은 글자 단위로 끊겼다")
    cx, cy, cw = 120, y0 + 10, 1500
    b.append(card(cx, cy, cw, 820))
    size = 54
    for i, s in enumerate(lines):
        y = cy + 120 + i * 130
        b.append(T(cx + 70, y, s, size=size, fill=INK, font=SERIF, w=500))
        if i in (0, 2, 3):   # 단어 가운데서 넘어간 줄 끝(2행 '수주를/따냈다는'은 단어 경계라 정상)
            xe = cx + 70 + tw(s, size=size, serif=True)          # 줄 끝 글자 중심
            b.append(pen_circle(xe - size * .58, y - 18, 42, 46))
    b.append(T(cx + 70, cy + 780, "본문 10.6pt, 양끝 맞춤 — 줄 하나하나는 실제 PDF에서 옮김", "note", MUTE))
    # 오른쪽: 손글씨 메모 + 설정 파일 한 줄
    rx = 1720
    b.append(hand(rx, cy + 150, "‘습니 / 다’", 96))
    b.append(hand(rx, cy + 270, "‘회 / 사’ ‘같습 / 니다’", 84))
    b.append(hand(rx, cy + 390, "단어 가운데서", 76))
    b.append(hand(rx, cy + 470, "줄이 넘어감", 76))
    b.append(R(rx - 10, cy + 600, 610, 150, CARD, RULE, 3))
    b.append(T(rx + 20, cy + 660, "스타일 파일", "note", MUTE))
    b.append(T(rx + 20, cy + 722, "word-break: keep-all", size=40, fill=INK, font=MONO, w=500))
    b.append(hand(rx + 20, cy + 820, "↑ 적혀 있었지만 도구가 읽지 않음", 60))
    b.append(T(120, H - 60, "어절을 묶어 줄을 다시 나눈 뒤: 4권 145쪽에서 140쪽, 줄 첫머리 문장부호 0곳", "body", SUB, 500))
    return save("p1", W, H, b)

# ───────────────────────── 1장 ─────────────────────────
def fig_1a():
    """조사표의 '최초 144.635억'은 첫 번째 정정 뒤 금액 — 원문 세 건을 날짜순으로."""
    must_be_in_md("144.635억", "125.5억", "14.3%", "14,463,500,000원(16.4%)", "12,100,000,000원(13.7%)",
                  "2024년 6월 25일", "2025년 5월 19일")
    W, H = 2400, 1420; b = []
    y0 = head(b, "화면 재현 · 4권 4장 사례, B사 공급계약", "‘최초 금액’ 칸에 들어간 숫자는 넉 달 뒤의 숫자였다")
    # 위: 조사표 한 줄
    b.append(card(80, y0, 1300, 220))
    b.append(T(130, y0 + 70, "처음 받은 조사표", "note", MUTE))
    b.append(T(130, y0 + 160, "최초 계약금액", "head", INK, 500))
    xs = 130 + tw("최초 계약금액  ", "head")
    b.append(T(xs, y0 + 160, "144.635억", "head", INK, 700))
    b.append(pen_circle(xs + tw("144.635억", "head") / 2, y0 + 142, tw("144.635억", "head") / 2 + 40, 52))
    b.append(hand(1430, y0 + 110, "이건 ‘최초’가 아님", 72))
    b.append(hand(1430, y0 + 190, "6월 정정 뒤 금액", 72))
    # 아래: 원문 세 건(타임라인)
    ty = y0 + 520
    b.append(L(160, ty, 2240, ty, INK, 5))
    pts = [(420, "최초 공시", "125.5억 원", "매출액 대비 14.3%", False),
           (1200, "정정 ① 2024. 6. 25.", "144.6억 원", "매출액 대비 16.4%", True),
           (1980, "정정 ② 2025. 5. 19.", "121억 원", "매출액 대비 13.7%", False)]
    for x, lab, amt, pct, hot in pts:
        b.append(f'<circle cx="{x}" cy="{ty}" r="20" fill="{INK}"/>')
        b.append(T(x, ty - 60, lab, "body", SUB, 700, "middle"))
        b.append(card(x - 300, ty + 60, 600, 280))
        b.append(T(x, ty + 175, amt, size=72, fill=INK, w=700, anchor="middle"))
        b.append(T(x, ty + 270, pct, "body", SUB, 500, "middle"))
        if hot: b.append(pen_circle(x, ty + 200, 330, 175, 7))
    b.append(T(80, H - 70, "전자공시 원문을 접수번호로 받아 날짜순으로 늘어놓은 값 · 회사 이름은 가림", "note", MUTE))
    return save("1a", W, H, b)

FIGS = {k[4:]: v for k, v in dict(globals()).items() if k.startswith("fig_")}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    for k in want:
        print(FIGS[k]())

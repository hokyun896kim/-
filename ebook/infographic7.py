# -*- coding: utf-8 -*-
"""
새 6권 『말하기 전에 AI와 한 번』(book7) 본문 그림 — 리허설 세계(대본지 아이보리·짙은 청록·살구색 위치 테이프 한 점).
  · 아티팩트(artifact): AI 답변·조사표·PDF 줄·공시 목록처럼 '화면/문서' 자체를 재현하고 그 위에 빨간 펜으로 채점
  · 인포그래픽(chart): 숫자를 그린 그림. 정밀한 선, 막대는 0부터
  · 드로잉(sketch): 개념 그림(막는 장치 흐름 등). 손으로 그은 선
규칙(design.md): 강조색은 빨간 펜 하나(그림당 1~2곳), 글자 대비 4.5:1·선 3:1 자동 검사, 글자 역할 4단계,
                 사선 연결선·그림자·글로우 금지, 그림 속 숫자·인용은 source/book6.md에 있어야 한다(must_be_in_md).
                 손글씨(나눔손글씨 펜)는 빨간 펜 정정에만 쓴다.
산출: build/img/ig7_<id>.png (폭 2400px = 본문 118mm)
"""
import math, pathlib, random, re, sys, cairosvg
from PIL import ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
IMG = ROOT / "build" / "img"; IMG.mkdir(parents=True, exist_ok=True)
MD = re.sub(r"\s+", " ", (ROOT / "source" / "book7.md").read_text(encoding="utf-8"))
SANS, SERIF, MONO, PEN = "Noto Sans CJK KR", "Noto Serif CJK KR", "JetBrains Mono", "Nanum Pen Script"
F_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F_PEN = "/usr/share/fonts/truetype/nanum/NanumPen.ttf"
F_SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"

PAPER, GRID, INK, SUB, MUTE, RULE, CARD = "#F5EFE0", "#E9E1CF", "#123F42", "#2E4B4D", "#5E5A50", "#D8CEB8", "#FFFDF7"
RED, RED_SOFT = "#9A4824", "#F6DCCB"          # 살구(진한 쪽은 글자·선용, 4.5:1 이상) — 변수 이름은 6권 도우미 호환용
APRICOT = "#EE9C72"                            # 위치 테이프 면(글자 쓰지 말 것)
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

def save(name, W, H, body, grid=False):
    g = ""
    if grid:
        g = "".join(f'<path d="M{x} 0 V{H}" stroke="{GRID}" stroke-width="2"/>' for x in range(0, W, 48)) + \
            "".join(f'<path d="M0 {y} H{W}" stroke="{GRID}" stroke-width="2"/>' for y in range(0, H, 48))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>{g}{"".join(body)}</svg>')
    out = IMG / f"ig7_{name}.png"
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=W, output_height=H)
    return out

def head(b, kind, title, y=96):
    b.append(T(80, y, kind, size=36, fill=MUTE, w=700, ls=4))
    b.append(T(80, y + 84, title, "title", INK, 700))
    b.append(L(80, y + 124, 2320, y + 124, INK, 3))
    return y + 210


def tape(cx, cy, w=120, h=34, angle=-8):
    """위치 테이프 한 조각(살구) — 강조는 그림당 한두 곳만."""
    return (f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({angle})"><rect x="{-w/2:.0f}" y="{-h/2:.0f}" width="{w}" height="{h}" fill="{APRICOT}"/></g>')
def line_pair(x, y, who, text, w=1800, size=42, hot=False):
    """대본 한 줄: 왼쪽에 역할 이름, 오른쪽에 대사. hot이면 대사 아래 밑줄."""
    out = [T(x, y, who, size=36, fill=MUTE, w=700), T(x + 220, y, text, size=size, fill=INK, w=500)]
    if hot: out.append(L(x + 220, y + 16, x + 220 + min(tw(text, size=size), w), y + 16, RED, 5))
    return "".join(out)

FIGS = {}

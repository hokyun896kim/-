#!/usr/bin/env python3
"""크몽판 빌드 — 유페이퍼용 원고를 크몽 전자책 기준에 맞춰 다시 조판한다.

크몽 기준(전문가센터 '노하우·콘텐츠 제작 가이드', 2026-12-21 확인)
  · 글자 12pt, 줄 간격 1.5, A4 기본 여백
  · 표지·목차를 빼고 세로 A4 20쪽 이상
  · 이미지·사진·여백이 분량의 30% 미만
  · 제3자가 편집할 수 없게 수정 제한
  · 원본 쪽마다 워터마크(본문 식별을 해치지 않게), 첫 쪽이나 마지막 쪽에 저작권 안내 문구
  · 미리보기 이미지 최소 5장(목차 1 + 본문 4)

사용:  python3 tools/kmong.py            # 판매 6권 전부
       python3 tools/kmong.py 6 3        # 시리즈 번호로 골라서
       python3 tools/kmong.py --previews # 조판은 그대로 두고 미리보기만 다시
산출:  publish/kmong/<번호>_<제목>/  크몽판 PDF, 미리보기 PNG 5장, 메인이미지 652×488, 점검.md
"""
import os, sys, subprocess, pathlib, importlib, secrets, json, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "publish" / "kmong"

# 시리즈 번호 → (content 모듈, 파일용 제목, 크몽 분야 제안)
BOOKS = {
    "1": ("content",  "나는AI에게종목을묻지않았다", "투자·재테크"),
    "2": ("content3", "그매매법정말통했을까",       "투자·재테크"),
    "3": ("content2", "질문이바뀌면경제가보인다",   "투자·재테크"),
    "4": ("content4", "호재일까함정일까",           "투자·재테크"),
    "5": ("content5", "매수의견만있는나라",         "투자·재테크"),
    "6": ("content7", "말하기전에AI와한번",         "직무역량 또는 라이프"),
}

MARGIN_MM = 25.4          # 워드·구글 문서의 A4 기본 여백
FONT_PT, LINE = 12, 1.5
WATERMARK = "호차차 · 무단 복제·배포 금지"

NOTICE = [  # 크몽 가이드가 제시한 저작권 안내 문구(원문 그대로)
    "이 자료는 대한민국 저작권법의 보호를 받습니다.",
    "작성된 모든 내용의 권리는 작성자에게 있으며, 작성자의 동의 없는 사용이 금지됩니다.",
    "본 자료의 일부 혹은 전체 내용을 무단으로 복제/배포하거나 2차적 저작물로 재편집하는 경우, "
    "5년 이하의 징역 또는 5천만원 이하의 벌금과 민사상 손해배상을 청구합니다.",
]
NOTICE_LAW = [
    ("저작권법 제 30조(사적이용을 위한 복제)",
     "공표된 저작물을 영리를 목적으로 하지 아니하고, 개인적으로 이용하거나 가정 및 이에 준하는 한정된 범위 안에서 "
     "이용하는 경우에는 그 이용자는 이를 복제할 수 있다. 다만, 공중의 사용에 제공하기 위하여 설치된 복사기기에 의한 "
     "복제는 그러지 아니하다."),
    ("저작권법 제 136조(벌칙)의 ①",
     "다음 각 호의 어느 하나에 해당하는 자는 5년 이하의 징역 또는 5천만원 이하의 벌금에 처하거나 이를 병과할 수 있다. "
     "지적재산권 및 이 법에 따라 보호되는 재산적 권리(제93조에 따른 권리는 제외한다)를 복제, 공연, 공중송신, 전시, "
     "배포, 대여, 2차적 저작물 작성의 방법으로 침해한 자"),
    ("민법 제750조(불법행위의 내용)",
     "고의 또는 과실로 인한 위법행위로 타인에게 손해를 가한 자는 그 손해를 배상할 책임이 있다."),
]

# 판권 면에서 뺄 항목: 크몽은 외부 연락처를 금하고, 출판사·정가·발행일은 유페이퍼판 정보라 어긋난다.
DROP_KEYS = {"출판사명", "가격", "E-MAIL", "문의", "발행", "발행일"}


def kmong_css(cover_bg):
    m = MARGIN_MM
    return f"""
@page{{size:A4;margin:{m}mm {m}mm {m}mm}}
@page cover{{margin:0}}
.coverpage{{width:210mm;height:297mm;background-size:auto 100% !important;background-position:center !important;
 background-repeat:no-repeat !important;background-color:{cover_bg} !important}}
/* A4 문서처럼 장을 이어 싣는다: 장마다 새 쪽을 열면 장 끝 쪽이 반쯤 비어 여백 비율이 커진다 */
.chapopen{{page-break-before:auto !important;margin-top:16mm !important}}
.partpage,.partpage.hasnote{{page-break-before:auto !important;page-break-after:avoid !important;page-break-inside:avoid;
 margin-top:14mm;padding-top:12mm !important;border-top:1px solid var(--line);margin-bottom:8mm}}
.partpage + .chapopen{{margin-top:6mm !important}}
/* 긴 표·목록·상자는 쪽을 넘겨도 되게: 통째로 다음 쪽에 밀리면 쪽 아래가 빈다 */
table,table.gtbl,ul.bullets,ul.numlist,.callout,.prompt,.infobox,.rulecard,.endnote{{page-break-inside:auto !important}}
tr,li,.infobox li,.rulecard .rc-sec{{page-break-inside:avoid}}
.authorbio{{page-break-before:auto !important;margin-top:14mm;padding-top:10mm !important;border-top:1px solid var(--line)}}
.colophon{{padding-top:4mm}}
.kmong-notice{{margin:9mm 0 0;padding:6mm 7mm;border:1px solid var(--line);border-radius:8px;text-align:left}}
.kmong-notice h3{{margin:0 0 3mm;font-size:12pt}}
.kmong-notice p{{font-size:10pt;line-height:1.6;margin:0 0 2.4mm;text-align:left}}
.kmong-notice .law{{font-size:9pt;color:#5a554e;margin:0 0 2mm}}
.kmong-notice .law b{{font-family:"Noto Sans CJK KR";color:var(--navy2)}}
"""


def colophon_html_factory(C, esc):
    def colophon_html(el):
        rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>"
                       for k, v in el[1] if k not in DROP_KEYS)
        rows += "<tr><th>판</th><td>크몽 판매용 A4판</td></tr>"
        notice = "".join(f"<p>{esc(t)}</p>" for t in NOTICE)
        law = "".join(f'<p class="law"><b>※ {esc(h)}</b> {esc(t)}</p>' for h, t in NOTICE_LAW)
        import build_preview as B
        note = getattr(C, "COLOPHON_NOTE", B.COLOPHON_NOTE)
        return (f'<section class="colophon"><div class="ctitle">{esc(C.TITLE)}</div>'
                f'<table class="coltbl">{rows}</table>'
                f'<p class="cnote">{esc(note)}</p>'
                f'<div class="kmong-notice"><h3>저작권 안내</h3>{notice}{law}</div></section>')
    return colophon_html


def cover_edge_color(png):
    from PIL import Image
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = [im.getpixel((x, y)) for x in (2, w - 3) for y in range(0, h, max(1, h // 40))]
    r, g, b = (sum(p[i] for p in px) // len(px) for i in range(3))
    return f"#{r:02x}{g:02x}{b:02x}"


# ---------- 쪽 분석: 표지·목차·본문, 텍스트가 차지하는 높이 ----------
def analyze(doc, page_h_px, margin_px):
    top, bot = margin_px, page_h_px - margin_px
    H = bot - top
    pages = []

    def classes(box):
        el = getattr(box, "element", None)
        return (el.get("class") or "").split() if el is not None else []

    for i, pg in enumerate(doc.pages):
        kinds, spans, imgs, imgh = set(), [], 0, 0.0

        def walk(b, depth=0):
            nonlocal imgs, imgh
            cl = classes(b)
            for k in ("coverpage", "toc", "partpage", "chapopen", "colophon", "authorbio"):
                if k in cl:
                    kinds.add(k)
            tn = type(b).__name__
            if tn == "LineBox":
                if any(type(c).__name__ == "TextBox" or getattr(c, "children", None) for c in b.children):
                    y0, y1 = max(b.position_y, top), min(b.position_y + b.height, bot)
                    if y1 > y0 and has_text(b):
                        spans.append((y0, y1))
            if tn in ("InlineReplacedBox", "BlockReplacedBox"):
                imgs += 1
                y0, y1 = max(b.position_y, top), min(b.position_y + b.height, bot)
                if y1 > y0 and b.height > 20 * 96 / 25.4:   # 아이콘 말고 그림만(높이 20mm 넘는 것)
                    imgh += y1 - y0
            for c in getattr(b, "children", []) or []:
                walk(c, depth + 1)

        walk(pg._page_box)
        spans.sort()
        def merge(gap_mm):
            out = []
            for a, b in spans:
                if out and a - out[-1][1] <= gap_mm * 96 / 25.4:
                    out[-1][1] = max(out[-1][1], b)
                else:
                    out.append([a, b])
            return out
        merged = merge(10)               # 1cm 미만 틈(문단·제목·표 줄 사이)은 글 덩어리로 본다
        strict = merge(6)                # 엄격 기준: 6mm 미만만 글로 본다
        cov = sum(b - a for a, b in merged) / H
        cov_s = sum(b - a for a, b in strict) / H
        ends = [b for a, b in merged] + ([top + imgh] if imgh else [])
        tail = (bot - max(ends)) / H if merged else 1.0
        pages.append({"no": i + 1, "kinds": sorted(kinds), "text": round(min(cov, 1.0), 3), "text_strict": round(min(cov_s, 1.0), 3), "imgs": imgs,
                      "fig": round(min(imgh / H, 1.0), 3),
                      "tail": round(max(tail, 0), 3)})
    return pages


def has_text(box):
    if type(box).__name__ == "TextBox":
        return bool(box.text.strip())
    return any(has_text(c) for c in getattr(box, "children", []) or [])


# ---------- 한 권 빌드(하위 프로세스) ----------
def build_one(num):
    mod, fname, field = BOOKS[num]
    os.environ["BOOK"] = mod
    sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
    import build_preview as B
    from weasyprint import HTML
    C = B.C
    C.FONT_PT, C.LINE, C.PARA_EM = FONT_PT, LINE, 0.6
    C.PDF_OUT = f"kmong_{mod}.pdf"
    C.OUTBASE_PREVIEW = f"kmong_{mod}.html"
    C.EXTRA_CSS = getattr(C, "EXTRA_CSS", "") + kmong_css(cover_edge_color(ROOT / "build" / "img" / C.COVER))
    C.colophon_html = colophon_html_factory(C, B.esc)

    cap = {}
    _H = B.HTML
    class Cap:
        def __init__(s, *a, **k): s.h = _H(*a, **k)
        def render(s, *a, **k):
            d = s.h.render(*a, **k); cap["doc"] = d; return d
    B.HTML = Cap
    B.render()
    doc = cap["doc"]
    px = 96 / 25.4
    pages = analyze(doc, 297 * px, MARGIN_MM * px)

    raw = ROOT / "build" / C.PDF_OUT
    dest = OUT / f"{num}_{fname}"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*"):
        if not old.name.startswith("메인이미지"):
            old.unlink()

    # 워터마크 + 수정 제한
    from pypdf import PdfReader, PdfWriter
    from pypdf.constants import UserAccessPermissions as P
    wm_html = (f'<html><head><style>@page{{size:A4;margin:0}} body{{margin:0}}'
               f'.w{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-32deg);'
               f'font-family:"Noto Sans CJK KR";font-weight:700;font-size:30pt;color:#000;opacity:.055;'
               f'white-space:nowrap;letter-spacing:.06em}}</style></head>'
               f'<body><div class="w">{B.esc(WATERMARK)}</div></body></html>')
    wm_pdf = ROOT / "build" / "kmong_watermark.pdf"
    HTML(string=wm_html).write_pdf(str(wm_pdf))
    stamp = PdfReader(str(wm_pdf)).pages[0]
    w = PdfWriter(clone_from=PdfReader(str(raw)))
    for i, pg in enumerate(w.pages):
        if i == 0:
            continue                     # 표지는 그대로
        pg.merge_page(stamp, over=True)
    w.add_metadata({"/Title": C.TITLE, "/Author": C.AUTHOR, "/Subject": C.SUBTITLE})
    marked = ROOT / "build" / f"kmong_{mod}_marked.pdf"
    with open(marked, "wb") as f:
        w.write(f)
    w.encrypt(user_password="", owner_password=secrets.token_urlsafe(24),
              permissions_flag=P.PRINT | P.PRINT_TO_REPRESENTATION, algorithm="AES-256")
    final = dest / f"{fname}_크몽판.pdf"
    with open(final, "wb") as f:
        w.write(f)

    shots = make_previews(dest, marked, pages)

    # 점검표
    counted = [p for p in pages if not ({"coverpage", "toc"} & set(p["kinds"]))]
    nontext = 1 - sum(p["text"] for p in counted) / len(counted)
    nontext_s = 1 - sum(p["text_strict"] for p in counted) / len(counted)
    figshare = sum(p["fig"] for p in counted) / len(counted)
    tailshare = sum(p["tail"] for p in counted) / len(counted)
    worst = sorted(counted, key=lambda p: p["text"])[:5]
    blank = [p["no"] for p in counted if p["text"] < 0.02]
    size_mb = final.stat().st_size / 1e6
    res = {"num": num, "title": C.TITLE, "field": field, "pages": len(pages), "counted": len(counted),
           "toc_pages": [p["no"] for p in pages if "toc" in p["kinds"]], "nontext": round(nontext, 3), "nontext_strict": round(nontext_s, 3), "fig": round(figshare, 3), "tail": round(tailshare, 3), "pagedata": pages, "blank": blank,
           "size_mb": round(size_mb, 1), "previews": [f"미리보기_{l}.png" for l, _ in shots],
           "pdf": final.name}
    rd = PdfReader(str(final))
    res["encrypted"] = rd.is_encrypted
    (dest / "점검.md").write_text(report_md(res, worst), encoding="utf-8")
    (ROOT / "build" / f"kmong_{mod}.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))


def make_previews(dest, marked, pages):
    """미리보기 5장: 목차 첫 쪽 + 본문 4쪽(머리글 첫 쪽, 장 시작, 그림 있는 쪽, 글 가득한 쪽 — 쪽 순서대로)"""
    toc = [p for p in pages if "toc" in p["kinds"]]
    start = toc[-1]["no"] if toc else 1
    body = [p for p in pages if p["no"] > start and p["text"] > 0.05
            and not ({"coverpage", "toc", "colophon", "authorbio"} & set(p["kinds"]))]
    lo, hi = body[0]["no"], body[-1]["no"]
    picked = [body[0]["no"]]
    def near(frac, ok):
        t = lo + frac * (hi - lo)
        cand = [p for p in body if ok(p) and p["no"] not in picked] or [p for p in body if p["no"] not in picked]
        return min(cand, key=lambda p: abs(p["no"] - t))["no"]
    # 부록은 보통 뒤쪽 20%라 본문 쪽은 70% 안에서 고른다
    picked.append(near(0.25, lambda p: "chapopen" in p["kinds"]))
    picked.append(near(0.48, lambda p: p.get("fig", 0) >= 0.15 and p["text"] > 0.3))
    picked.append(near(0.70, lambda p: p["text"] > 0.8 and "chapopen" not in p["kinds"]))
    picked.sort()
    for old in dest.glob("미리보기_*.png"):
        old.unlink()
    shots = [("1_목차", toc[0]["no"] if toc else 2)] + [(f"{k + 2}_본문_{n}쪽", n) for k, n in enumerate(picked)]
    for label, n in shots:
        subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", "-f", str(n), "-l", str(n),
                        str(marked), str(dest / f"미리보기_{label}")], check=True)
    return shots


def redo_previews(num):
    """다시 조판하지 않고 미리보기만 새로 뽑는다(build/의 워터마크 PDF와 쪽 분석 결과를 쓴다)"""
    mod = BOOKS[num][0]
    js = ROOT / "build" / f"kmong_{mod}.json"
    res = json.loads(js.read_text(encoding="utf-8"))
    dest = OUT / f"{num}_{BOOKS[num][1]}"
    shots = make_previews(dest, ROOT / "build" / f"kmong_{mod}_marked.pdf", res["pagedata"])
    res["previews"] = [f"미리보기_{l}.png" for l, _ in shots]
    counted = [p for p in res["pagedata"] if not ({"coverpage", "toc"} & set(p["kinds"]))]
    worst = sorted(counted, key=lambda p: p["text"])[:5]
    (dest / "점검.md").write_text(report_md(res, worst), encoding="utf-8")
    js.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print(num, res["previews"])


def report_md(r, worst):
    ok = lambda b: "통과" if b else "**확인 필요**"
    lines = [
        f"# 크몽판 점검 — 『{r['title']}』", "",
        f"- 파일: `{r['pdf']}` ({r['size_mb']}MB)",
        f"- 크몽 분야 제안: {r['field']}", "",
        "| 크몽 기준 | 이 파일 | 판정 |", "|---|---|---|",
        f"| A4, 글자 12pt, 줄 간격 1.5, A4 기본 여백 | A4, 본문 12pt, 줄 간격 1.5, 여백 25.4mm | 통과 |",
        f"| 표지·목차 빼고 세로 A4 20쪽 이상 | 전체 {r['pages']}쪽, 표지·목차 뺀 {r['counted']}쪽 | {ok(r['counted'] >= 20)} |",
        f"| 이미지·사진·여백 30% 미만 | 추정 {r['nontext'] * 100:.0f}% (그림 {r['fig'] * 100:.0f}% + 여백 {(r['nontext'] - r['fig']) * 100:.0f}%), 엄격 기준 {r['nontext_strict'] * 100:.0f}% | {ok(r['nontext'] < 0.30)} |",
        f"| 수정 제한 | 암호화(AES-256), 인쇄만 허용·편집·복사 막음 | {ok(r['encrypted'])} |",
        f"| 원본 쪽 워터마크 | 표지를 뺀 모든 쪽에 옅은 사선 문구 ‘{WATERMARK}’ | 통과 |",
        f"| 첫 쪽 또는 마지막 쪽 저작권 안내 | 마지막 쪽에 크몽 가이드 문구 그대로 | 통과 |",
        f"| 파일 200MB 이하 | {r['size_mb']}MB | {ok(r['size_mb'] < 200)} |",
        f"| 외부 연락처 없음 | 판권 면에서 이메일·출판사·정가·발행일을 뺌 | 통과 |",
        "",
        "## 비텍스트 비율을 잰 방법",
        "표지와 목차를 뺀 쪽마다 본문 영역(A4에서 위아래 여백을 뺀 높이) 가운데 글이 차지한 높이를 쟀습니다. "
        "문단·제목·표 줄 사이의 1cm 미만 틈은 글로 보고, 그림과 1cm 이상 빈 곳(쪽 아래 빈 곳 포함)은 비텍스트로 "
        "셌습니다. 엄격 기준은 6mm 이상 틈을 모두 여백으로 센 값입니다. 크몽 심사 방식과 똑같지는 않으니 참고값입니다.",
        "",
        "글이 가장 적은 쪽: " + ", ".join(f"{p['no']}쪽({p['text'] * 100:.0f}%·{'/'.join(p['kinds']) or '본문'})" for p in worst),
        "",
        f"빈 쪽(글 2% 미만): {', '.join(map(str, r['blank'])) or '없음'}",
        "",
        "## 미리보기 이미지(크몽에 한 장씩 따로 올림)",
        *[f"- {p}" for p in r["previews"]],
    ]
    return "\n".join(lines) + "\n"


def main():
    nums = sys.argv[1:] or list(BOOKS)
    if nums and nums[0] == "--one":
        return build_one(nums[1])
    if nums and nums[0] == "--previews":
        for n in nums[1:] or list(BOOKS):
            redo_previews(n)
        return
    results = []
    for n in nums:
        print(f"== {n} {BOOKS[n][0]}", flush=True)
        subprocess.run([sys.executable, __file__, "--one", n], check=True, cwd=ROOT)
        results.append(json.loads((ROOT / "build" / f"kmong_{BOOKS[n][0]}.json").read_text(encoding="utf-8")))
    sys.path.insert(0, str(ROOT / "tools"))
    import kmong_thumb                   # 크몽 메인이미지 652×488
    for n in nums:
        kmong_thumb.make(n)
    for r in results:
        print(f"{r['num']} {r['title']}: {r['pages']}쪽(표지·목차 뺀 {r['counted']}) 비텍스트 {r['nontext'] * 100:.0f}%(그림 {r['fig'] * 100:.0f}%, 엄격 {r['nontext_strict'] * 100:.0f}%) "
              f"{r['size_mb']}MB 암호화={r['encrypted']}")


if __name__ == "__main__":
    main()

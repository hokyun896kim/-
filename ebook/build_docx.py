#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Word(.docx) 전자책 생성기  ―  「나는 AI에게 종목을 묻지 않았다」 (원고 v1.1)
content.parse() 가 만든 요소 목록을 Word 네이티브 표/스타일로 렌더링한다.
산출물: ebook/build/book.docx
"""
import math, pathlib, re
from docx import Document
from docx.shared import Pt, Mm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os, importlib
C = importlib.import_module(os.environ.get('BOOK','content'))
BODY_PT=getattr(C,'BODY_PT',10.5)

ROOTDIR = pathlib.Path(__file__).resolve().parent
BUILD = ROOTDIR / "build"; BUILD.mkdir(exist_ok=True)
IMG = BUILD / "img"
OUT = BUILD / C.DOCX_OUT

NAVY="163B4E"; NAVY2="21566E"; ACCENT="C0894B"; ACCENTD="9C6B33"
INK="232020"; MUTED="6E6A63"; LINE="DED8CC"
TINT="EEF3F2"; TINT2="F6F1E7"; GOODBG="EAF1ED"; BADBG="F7EEE8"; PROMPTBG="EEF3F2"
HEAD="맑은 고딕"; BODY="바탕"
CREAM="F6ECD6"; EDGE="DBC49A"
_T=getattr(C,"THEME",None)          # 책별 색 테마(표지 포인트 색)
if _T:
    NAVY,NAVY2,ACCENT,ACCENTD,TINT2,CREAM,EDGE=(_T[k].lstrip('#') for k in ("navy","navy2","accent","accentd","tint2","cream1","edge"))

# ---------- XML 헬퍼 ----------
def _set(el, tag, **a):
    e=OxmlElement(tag)
    for k,v in a.items(): e.set(qn(k), v)
    el.append(e); return e
def shade(cell,c):
    _set(cell._tc.get_or_add_tcPr(),'w:shd',**{'w:val':'clear','w:color':'auto','w:fill':c})
def run_shd(r,c):  # 런 배경색(필 라벨 흉내)
    _set(r._element.get_or_add_rPr(),'w:shd',**{'w:val':'clear','w:color':'auto','w:fill':c})
def cmar(cell,t=80,b=80,l=120,r=120):
    m=_set(cell._tc.get_or_add_tcPr(),'w:tcMar')
    for s,v in (('top',t),('bottom',b),('start',l),('end',r)):
        _set(m,f'w:{s}',**{'w:w':str(v),'w:type':'dxa'})
def borders(cell,color=LINE,sz=4,sides=('top','bottom','start','end')):
    bd=_set(cell._tc.get_or_add_tcPr(),'w:tcBorders')
    for s in sides: _set(bd,f'w:{s}',**{'w:val':'single','w:sz':str(sz),'w:space':'0','w:color':color})
def nobord(tbl):
    bd=_set(tbl._tbl.tblPr,'w:tblBorders')
    for s in ('top','left','bottom','right','insideH','insideV'):
        _set(bd,f'w:{s}',**{'w:val':'none','w:sz':'0','w:space':'0','w:color':'auto'})
def laccent(cell,color=NAVY,sz=26):
    bd=_set(cell._tc.get_or_add_tcPr(),'w:tcBorders')
    _set(bd,'w:start',**{'w:val':'single','w:sz':str(sz),'w:space':'0','w:color':color})
def vcenter(cell): _set(cell._tc.get_or_add_tcPr(),'w:vAlign',**{'w:val':'center'})

def run(p,text,font=BODY,size=10.5,bold=False,italic=False,color=INK):
    r=p.add_run(text); r.font.size=Pt(size); r.font.bold=bold; r.font.italic=italic
    r.font.color.rgb=RGBColor.from_string(color); r.font.name=font
    rf=r._element.get_or_add_rPr().get_or_add_rFonts()
    rf.set(qn('w:ascii'),font); rf.set(qn('w:hAnsi'),font); rf.set(qn('w:eastAsia'),font)
    return r
def para(doc,align=None,before=0,after=5,line=1.5,indent=None):
    p=doc.add_paragraph(); pf=p.paragraph_format
    if align is not None: p.alignment=align
    pf.space_before=Pt(before); pf.space_after=Pt(after)
    pf.line_spacing=line; pf.line_spacing_rule=WD_LINE_SPACING.MULTIPLE
    if indent is not None: pf.left_indent=Mm(indent)
    return p
def botborder(p,color=ACCENT,sz=16):
    _set(_set(p._p.get_or_add_pPr(),'w:pBdr'),'w:bottom',
         **{'w:val':'single','w:sz':str(sz),'w:space':'6','w:color':color})
def box(doc,fill,accent=None):
    t=doc.add_table(rows=1,cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    c=t.cell(0,0); shade(c,fill); cmar(c,110,110,150,150); borders(c,fill,2)
    if accent: laccent(c,accent,26)
    _set(t.rows[0]._tr.get_or_add_trPr(),'w:cantSplit')   # 박스가 쪽 사이에서 잘리지 않게
    return c
def spacer(doc,pt=2): doc.add_paragraph().paragraph_format.space_after=Pt(pt)

# ---------- 컴포넌트 ----------
def keysentence(doc,text,icon=''):
    c=box(doc,TINT2,ACCENT)
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.2
    run(p,"이 장의 핵심",font=HEAD,size=8.5,bold=True,color=ACCENTD)
    p2=c.add_paragraph(); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.45
    run(p2,text,font=HEAD,size=11,bold=True,color=NAVY); spacer(doc)

def opener(doc, icon, eyebrow, title, subtitle=None):
    # 그림이 있는 챕터 오프닝: 큰 일러스트 + (영문 eyebrow) + 제목 + 짧은 골드 선 + (부제)
    ip=IMG/f"hero_{icon}.png"
    p0=doc.add_paragraph(); p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.page_break_before=True; p0.paragraph_format.space_before=Pt(8); p0.paragraph_format.space_after=Pt(5)
    if icon and ip.exists(): p0.add_run().add_picture(str(ip), width=Mm(24))
    if eyebrow:
        pe=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=1); run(pe,eyebrow,font=HEAD,size=9,bold=True,color=ACCENT)
    h=doc.add_paragraph(style='Heading 2'); h.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run(h,title,font=HEAD,size=15,bold=True,color=NAVY)
    rr=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=2,after=(2 if subtitle else 7))
    rr.paragraph_format.left_indent=Mm(54); rr.paragraph_format.right_indent=Mm(54); botborder(rr,ACCENT,18)
    if subtitle:
        ps=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=1,after=7); run(ps,subtitle,font=HEAD,size=13,bold=True,color=NAVY)

def first_sentence_split(text):
    m=re.match(r'^([^"“”]{6,38}?[.?!])\s*(.*)$', text, re.S)
    if m and len(m.group(1))<=38: return m.group(1), m.group(2)
    return None, text

def ornament(doc):
    op=IMG/"ornament.png"
    p=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=3,after=4)
    if op.exists(): p.add_run().add_picture(str(op), width=Mm(34))
    else: run(p,"✦",color=ACCENT,size=11)

def body_para(doc,text,lead=False):
    p=para(doc,WD_ALIGN_PARAGRAPH.JUSTIFY)
    if lead and text:   # 장 첫 문단: 짧고 깔끔한 첫 문장만 굵게
        first,rest=first_sentence_split(text)
        if first:
            run(p,first,size=BODY_PT,bold=True,color=NAVY); run(p," "+rest,size=BODY_PT,color=INK)
        else:
            run(p,text,size=BODY_PT,color=INK)
    else:
        run(p,text,size=BODY_PT,color=INK)
def callout(doc,title,body):
    c=box(doc,TINT,NAVY)
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(3); p.paragraph_format.line_spacing=1.3
    run(p,"● ",size=8,bold=True,color=ACCENT,font=HEAD); run(p,title,font=HEAD,size=10.5,bold=True,color=NAVY)
    p2=c.add_paragraph(); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.4
    run(p2,body,size=9.8,color="3A4A46"); spacer(doc)
def compare(doc,headers,rows,good_right,caption=''):
    # 2열(라벨 열 제거) + 결론 캡션 — 모바일 가독성
    t=doc.add_table(rows=1+len(rows),cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for i,c in enumerate(t.rows[0].cells):
        shade(c,NAVY); cmar(c); vcenter(c)
        p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0)
        run(p,headers[i+1],font=HEAD,size=9.8,bold=True,color="FFFFFF")
    bgA,bgB=(BADBG,GOODBG) if good_right else (GOODBG,BADBG)
    for ri,(lab,a,b) in enumerate(rows,1):
        cs=t.rows[ri].cells
        for c in cs: cmar(c)
        shade(cs[0],bgA); shade(cs[1],bgB)
        run(cs[0].paragraphs[0],a,size=9.6,color="3A3631"); run(cs[1].paragraphs[0],b,size=9.6,color="3A3631")
        for c in cs: c.paragraphs[0].paragraph_format.space_after=Pt(0); c.paragraphs[0].paragraph_format.line_spacing=1.3
    for row in t.rows:
        for c in row.cells: c.width=Mm(58)
    if caption:
        cp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=2,after=0); run(cp,"→ "+caption,font=HEAD,size=9.4,bold=True,color=ACCENTD)
    spacer(doc)
def gtable(doc,rows,hdr):
    if not rows: return
    ncol=max(len(r) for r in rows); twocol=all(len(r)==2 for r in rows)
    t=doc.add_table(rows=len(rows),cols=ncol); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for ri,row in enumerate(rows):
        for ci in range(ncol):
            cell=t.cell(ri,ci); cmar(cell); txt=row[ci] if ci<len(row) else ""
            p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.3
            if hdr and ri==0:
                shade(cell,NAVY); run(p,txt,font=HEAD,size=9.3,bold=True,color="FFFFFF")
            elif (not hdr) and twocol and ci==0:
                shade(cell,"F3F0E9"); run(p,txt,font=HEAD,size=9.3,bold=True,color=NAVY)
            else:
                run(p,txt,size=9.3,color="3A3631")
    for ri,r in enumerate(t.rows):                # 표: 행이 잘리지 않고, 가능하면 표 전체를 한 쪽에
        trPr=r._tr.get_or_add_trPr(); _set(trPr,'w:cantSplit')
        if hdr and ri==0: _set(trPr,'w:tblHeader')
        if ri<len(t.rows)-1:
            for c in r.cells:
                for pp in c.paragraphs: pp.paragraph_format.keep_with_next=True
    spacer(doc)
def cards(doc,items):
    for i,(title,desc) in enumerate(items,1):
        t=doc.add_table(rows=1,cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; nobord(t)
        bc=t.cell(0,0); shade(bc,"ECE0C8"); vcenter(bc); cmar(bc,60,60,80,80); bc.width=Mm(8)
        bp=bc.paragraphs[0]; bp.alignment=WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after=Pt(0)
        run(bp,str(i),font=HEAD,size=9,bold=True,color=ACCENTD)
        cc=t.cell(0,1); cmar(cc,40,40,150,40); cc.width=Mm(107)
        p=cc.paragraphs[0]; p.paragraph_format.space_after=Pt(1); p.paragraph_format.line_spacing=1.2
        run(p,title,font=HEAD,size=10.5,bold=True,color=NAVY)
        p2=cc.add_paragraph(); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.3
        run(p2,desc,size=9.4,color="3A3631")
        spacer(doc,1)
def modebar(doc,modes):
    t=doc.add_table(rows=2,cols=len(modes)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; nobord(t)
    for i,(name,desc) in enumerate(modes):
        top=t.cell(0,i); shade(top,NAVY); cmar(top,60,40,30,30); vcenter(top)
        p=top.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(0)
        run(p,name,font=HEAD,size=9,bold=True,color="FFFFFF")
        bot=t.cell(1,i); shade(bot,"F3F0E9"); cmar(bot,40,60,20,20); borders(bot,LINE,2)
        p2=bot.paragraphs[0]; p2.alignment=WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.1
        run(p2,desc,font=HEAD,size=7.6,color="4A453F")
    w=Mm(116//len(modes))
    for row in t.rows:
        for c in row.cells: c.width=w
    spacer(doc)
def flow(doc,steps):
    for i,(title,desc) in enumerate(steps,1):
        t=doc.add_table(rows=1,cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; nobord(t)
        bc=t.cell(0,0); shade(bc,NAVY); vcenter(bc); cmar(bc,70,70,70,70); bc.width=Mm(10)
        bp=bc.paragraphs[0]; bp.alignment=WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after=Pt(0)
        run(bp,str(i),font=HEAD,size=11,bold=True,color="FFFFFF")
        cc=t.cell(0,1); cmar(cc,40,40,150,40); cc.width=Mm(106); vcenter(cc)
        p=cc.paragraphs[0]; p.paragraph_format.space_after=Pt(1); p.paragraph_format.line_spacing=1.2
        run(p,title,font=HEAD,size=10.5,bold=True,color=NAVY)
        p2=cc.add_paragraph(); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.25
        run(p2,desc,size=9.3,color="3A3631")
        spacer(doc,1)
def dodont(doc,label,items,kind):
    fill=BADBG if kind=="dont" else GOODBG
    col="A6433B" if kind=="dont" else "2F6F5E"; mark="✕" if kind=="dont" else "✓"
    c=box(doc,fill,col)
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(3); run(p,label,font=HEAD,size=10.5,bold=True,color=col)
    for t,d in items:
        pi=c.add_paragraph(); pi.paragraph_format.space_after=Pt(2); pi.paragraph_format.line_spacing=1.3
        run(pi,f"{mark} ",font=HEAD,size=9.5,bold=True,color=col)
        run(pi,t+" ",size=9.6,bold=True,color=NAVY); run(pi,"— "+d,size=9.4,color="4A453F")
    spacer(doc)

# ---------- 헤딩 ----------
def heading2(doc,text):
    h=doc.add_paragraph(style='Heading 2'); h.paragraph_format.page_break_before=True
    run(h,text,font=HEAD,size=15,bold=True,color=NAVY); botborder(h,ACCENT,16); return h
def part_page(doc,num,title,icon='',intro='',note=None):
    ip=IMG/f"{icon}.png"
    img_p=doc.add_paragraph(); img_p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    img_p.paragraph_format.page_break_before=True; img_p.paragraph_format.space_before=Pt(115); img_p.paragraph_format.space_after=Pt(10)
    if icon and ip.exists(): img_p.add_run().add_picture(str(ip), width=Mm(34))
    h=doc.add_paragraph(style='Heading 1'); h.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run(h,f"{num}부",font=HEAD,size=13,bold=True,color=ACCENT)
    h2=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=6,after=0); run(h2,title,font=HEAD,size=19,bold=True,color=NAVY)
    if intro:
        spacer(doc,6)
        c=box(doc,CREAM); borders(c,ACCENT,18,sides=('top',))
        pi=c.paragraphs[0]; pi.alignment=WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after=Pt(0); pi.paragraph_format.line_spacing=1.6
        run(pi,intro,font=BODY,size=11,italic=True,color=NAVY2)
    if note:                          # 부 표지 하단 안내 박스
        spacer(doc,6)
        c=box(doc,"FFFFFF"); borders(c,EDGE,8)
        lp=c.paragraphs[0]; lp.paragraph_format.space_after=Pt(3)
        run(lp,note[0],font=HEAD,size=8.5,bold=True,color=ACCENTD)
        np_=c.add_paragraph(); np_.paragraph_format.space_after=Pt(0); np_.paragraph_format.line_spacing=1.5
        run(np_,note[1],size=9.4,color="3B3833")

# ---------- 3권: 데이터·주의·배운 것 박스 / 규칙 카드 / 질문 전환 카드 ----------
IBSTYLE={"deep":("F1F4F6",None,"3D4A55",8.8),"caution":("FFF6F2",None,"3B3530",9.4),
         "learn":("FFFFFF",None,None,9.6),"note":(None,None,"3B3833",9.4)}
def infobox(doc,kind,label,items,ordered=False):
    fill,_,ink,sz=IBSTYLE.get(kind,IBSTYLE["note"])
    c=box(doc,fill or TINT2, NAVY2 if kind=="deep" else (ACCENT if kind=="caution" else None))
    if kind in ("caution","learn"): borders(c,ACCENT,10)
    first=c.paragraphs[0]; first.paragraph_format.space_after=Pt(3)
    if label:
        run(first,("! " if kind=="caution" else "")+label,font=HEAD,size=8.3,bold=True,
            color=NAVY2 if kind=="deep" else ACCENTD)
    for i,x in enumerate(items,1):
        p=first if (not label and i==1) else c.add_paragraph()
        p.paragraph_format.space_after=Pt(2); p.paragraph_format.line_spacing=1.45
        single=len(items)==1 and kind in ("learn","note")
        if not single: run(p,f"{i}.  " if ordered else "•  ",font=HEAD,size=sz,bold=True,
                           color=NAVY2 if kind=="deep" else ACCENT)
        if isinstance(x,tuple):
            run(p,x[0]+" ",font=HEAD,size=sz,bold=True,color=NAVY); run(p,x[1],size=sz,color=ink or INK)
        else:
            run(p,x,font=HEAD if kind=="learn" else BODY,size=sz,color=NAVY if kind=="learn" else (ink or INK))
    spacer(doc)
def rulecard(doc,secs,head=''):
    t=doc.add_table(rows=1+len(secs),cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    hc=t.cell(0,0); shade(hc,NAVY); cmar(hc,70,70,150,150); borders(hc,NAVY,12)
    run(hc.paragraphs[0],head or "규칙 카드",font=HEAD,size=8.6,bold=True,color="FFFFFF")
    for r,(label,items,ordered,text) in enumerate(secs,1):
        c=t.cell(r,0); shade(c,"FFFFFF"); cmar(c,90,90,150,150)
        borders(c,NAVY,12,sides=('start','end')); borders(c,"C9CFD6",4,sides=('top',))
        if r==len(secs): borders(c,NAVY,12,sides=('bottom',))
        main,_,sub=label.partition(" (")
        lp=c.paragraphs[0]; lp.paragraph_format.space_after=Pt(2)
        run(lp,main,font=HEAD,size=9.6,bold=True,color=NAVY)
        if sub: run(lp,"  ("+sub,font=HEAD,size=7.8,color=MUTED)
        for i,x in enumerate(items,1):
            p=c.add_paragraph(); p.paragraph_format.space_after=Pt(1); p.paragraph_format.line_spacing=1.4
            run(p,f"{i}. " if ordered else "•  ",font=HEAD,size=9.4,bold=True,color=ACCENT); run(p,x,size=9.4)
        if text:
            p=c.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.4; run(p,text,size=9.4)
    paras=[pp for row in t.rows for pp in row.cells[0].paragraphs]   # 카드가 쪽 사이에서 갈라지지 않게
    for pp in paras[:-1]: pp.paragraph_format.keep_with_next=True
    for row in t.rows: _set(row._tr.get_or_add_trPr(),'w:cantSplit')
    spacer(doc)
def qchange(doc,sit,before,after):
    c=box(doc,CREAM); borders(c,EDGE,8)
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(4)
    if sit: run(p,sit,font=HEAD,size=8.6,bold=True,color=ACCENTD)
    p1=c.add_paragraph() if sit else p; p1.paragraph_format.space_after=Pt(1)
    run(p1," 예전 질문 ",font=HEAD,size=7.5,bold=True,color="6E6A63"); run_shd(p1.runs[-1],"E4DEDA")
    run(p1,"   "+before,size=10,color="6E6A63")
    pa=c.add_paragraph(); pa.paragraph_format.space_after=Pt(1); run(pa,"   ↓",font=HEAD,size=11,bold=True,color=ACCENT)
    p2=c.add_paragraph(); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.45
    run_shd(run(p2," 바뀐 질문 ",font=HEAD,size=7.5,bold=True,color="FFFFFF"),ACCENT)
    run(p2,"   "+after,font=HEAD,size=10.6,bold=True,color=NAVY)
    spacer(doc)

# ---------- TOC ----------
def add_toc(doc):
    h=heading2(doc,"차례")
    tp=doc.add_paragraph()
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u')
    r=OxmlElement('w:r'); t=OxmlElement('w:t'); t.text="목차를 보려면 [참조 ▸ 목차 업데이트] 또는 F9"
    r.append(t); fld.append(r); tp._p.append(fld)
    s=doc.settings.element
    uf=OxmlElement('w:updateFields'); uf.set(qn('w:val'),'true'); s.insert(0,uf)

# ---------- 빌드 ----------
def build():
    if not (IMG/"heart.png").exists():
        import make_assets; make_assets.build()
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Mm(152); sec.page_height=Mm(225)
    sec.top_margin=Mm(20); sec.bottom_margin=Mm(20); sec.left_margin=Mm(18); sec.right_margin=Mm(18)
    nm=doc.styles['Normal']; nm.font.name=BODY; nm.font.size=Pt(BODY_PT)
    nm.element.rPr.rFonts.set(qn('w:eastAsia'),BODY)
    nm.paragraph_format.line_spacing=1.72; nm.paragraph_format.line_spacing_rule=WD_LINE_SPACING.MULTIPLE
    nm.paragraph_format.space_after=Pt(getattr(C,'PARA_AFTER',9))
    _set(nm.element.get_or_add_rPr(),'w:spacing',**{'w:val':'4'})  # 자간 살짝(≈0.2pt)
    for hn,sz in (('Heading 1',18),('Heading 2',15)):
        st=doc.styles[hn]; st.font.name=HEAD; st.font.size=Pt(sz); st.font.bold=True
        st.font.color.rgb=RGBColor.from_string(NAVY)
        st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),HEAD)

    for el in C.parse():
        t=el[0]
        if t=='cover':
            s0=doc.sections[0]
            s0.page_width=Mm(152); s0.page_height=Mm(225)
            s0.top_margin=s0.bottom_margin=s0.left_margin=s0.right_margin=Mm(0)
            cp=doc.add_paragraph(); cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before=Pt(0); cp.paragraph_format.space_after=Pt(0); cp.paragraph_format.line_spacing=1.0
            cov=IMG/C.COVER
            if cov.exists(): cp.add_run().add_picture(str(cov), width=Mm(152))
            ns=doc.add_section(WD_SECTION.NEW_PAGE)
            ns.page_width=Mm(152); ns.page_height=Mm(225)
            ns.top_margin=Mm(20); ns.bottom_margin=Mm(20); ns.left_margin=Mm(18); ns.right_margin=Mm(18)
        elif t=='disclaimer':
            heading2(doc,"일러두기")
            c=box(doc,"FFFFFF",NAVY); pp=c.paragraphs[0]; pp.paragraph_format.space_after=Pt(4)
            run(pp,"DISCLAIMER",font=HEAD,size=8.5,bold=True,color=ACCENTD)
            for d in el[1]:
                dp=c.add_paragraph(); dp.paragraph_format.space_after=Pt(4); dp.paragraph_format.line_spacing=1.45
                run(dp,d,size=9.8,color="48433D")
            kp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=30,after=4); run(kp,getattr(C,"READKEY","이 책의 핵심은 종목명이 아니라 ‘질문의 구조’입니다."),font=HEAD,size=12.5,bold=True,color=NAVY)
            gp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=0,line=1.5); gp.paragraph_format.left_indent=Mm(14); gp.paragraph_format.right_indent=Mm(14)
            run(gp,getattr(C,"READGUIDE","이 책은 순서대로 읽어도 좋지만, 6부와 부록은 필요할 때 다시 꺼내보는 실전 노트처럼 활용하셔도 좋습니다."),size=9.6,color=MUTED)
        elif t=='toc': add_toc(doc)
        elif t=='part': part_page(doc, el[1], el[2], el[3] if len(el)>3 else '', el[4] if len(el)>4 else '',
                                  el[5] if len(el)>5 else None)
        elif t=='h1big':
            kind=el[1]; icon=el[3] if len(el)>3 else ''
            if kind=='prologue': opener(doc, icon, '', '프롤로그', subtitle=el[2])
            elif kind=='epilogue': opener(doc, icon, '', '에필로그', subtitle=el[2])
            else: opener(doc, icon, 'APPENDIX', el[2])
        elif t=='chapter': opener(doc, el[3] if len(el)>3 else '', f"CHAPTER {el[1]}", f"{el[1]}장. {el[2]}")
        elif t=='keysentence': keysentence(doc, el[1], el[2] if len(el)>2 else '')
        elif t=='ornament': ornament(doc)
        elif t=='figure':
            fp=IMG/f"{el[1]}.png"
            if fp.exists():
                pic=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=3,after=1)
                shp=pic.add_run().add_picture(str(fp), width=Mm(116))
                if len(el)>2 and el[2]: shp._inline.docPr.set('descr', el[2])   # 대체텍스트(접근성)
                pic.paragraph_format.keep_with_next=True      # 그림과 캡션을 같은 쪽에
            if len(el)>2 and el[2]:
                cap=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=6)
                tag=el[3] if len(el)>3 and el[3] else "개념도"
                run(cap,f"{tag}  ",font=HEAD,size=7.5,bold=True,color=ACCENTD); run(cap,el[2],font=HEAD,size=8.5,color=MUTED)
        elif t=='callout': callout(doc, el[1], el[2])
        elif t=='compare': compare(doc, el[1], el[2], el[3], el[4] if len(el)>4 else '')
        elif t=='cards': cards(doc, el[1])
        elif t=='gtable': gtable(doc, el[1], el[2])
        elif t=='modebar': modebar(doc, el[1])
        elif t=='flow': flow(doc, el[1])
        elif t=='dodont': dodont(doc, el[1], el[2], el[3])
        elif t=='pullquote':
            qm=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=8,after=0,line=1.0); run(qm,"“",font="Georgia",size=30,bold=True,color=ACCENT)
            pq=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=0,after=2,line=1.4); run(pq,el[1],font=BODY,size=14,italic=True,bold=True,color=NAVY)
            rl=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=1,after=8); rl.paragraph_format.left_indent=Mm(58); rl.paragraph_format.right_indent=Mm(58); botborder(rl,ACCENT,16)
        elif t=='endnote':
            lines=el[1] if isinstance(el[1],(list,tuple)) else [el[1]]
            c=box(doc,CREAM); borders(c,EDGE,6)
            lp=c.paragraphs[0]; lp.alignment=WD_ALIGN_PARAGRAPH.CENTER; lp.paragraph_format.space_after=Pt(4)
            run_shd(run(lp,"  이 장의 정리  ",font=HEAD,size=8.5,bold=True,color="FFFFFF"),ACCENT)
            for i,s in enumerate(lines,1):
                ep=(c.paragraphs[0] if False else c.add_paragraph())
                ep.paragraph_format.space_after=Pt(2); ep.paragraph_format.line_spacing=1.45
                run(ep,f"{i}.  ",font=HEAD,size=10.5,bold=True,color=ACCENTD)
                run(ep,s,font=HEAD,size=10.5,bold=True,color=NAVY)
            spacer(doc)
        elif t=='apxnote':
            c=box(doc,TINT,NAVY2)
            ap=c.paragraphs[0]; ap.paragraph_format.space_after=Pt(0); ap.paragraph_format.line_spacing=1.5
            run(ap,"사용법  ",font=HEAD,size=8,bold=True,color=NAVY2); run(ap,el[1],size=9.6,color="3A4A46"); spacer(doc)
        elif t=='h3':
            p=para(doc,before=6,after=2); run(p,el[1],font=HEAD,size=11.5,bold=True,color=NAVY2)
            p.paragraph_format.keep_with_next=True
        elif t=='para':
            body_para(doc, el[1], el[2] if len(el)>2 else False)
        elif t=='bullets':
            for it in el[1]:
                bp=para(doc,after=2,indent=4); run(bp,"· ",bold=True,color=ACCENT); run(bp,it,size=10,color=INK)
        elif t=='numlist':
            for num,it in el[1]:
                bp=para(doc,after=2,indent=4); run(bp,f"{num}. ",bold=True,color=ACCENTD); run(bp,it,size=10,color=INK)
        elif t=='fill':
            fp=para(doc,before=2,after=2); run(fp,el[1]+" ",font=HEAD,size=9,color=MUTED); botborder(fp,LINE,6)
            fp.paragraph_format.keep_with_next=True; fp.paragraph_format.keep_together=True
        elif t=='writeline':
            wl=para(doc,before=1,after=3); wl.paragraph_format.left_indent=Mm(2); wl.paragraph_format.right_indent=Mm(2)
            botborder(wl, "C9C2B4", 6); wl.paragraph_format.keep_with_next=True; wl.paragraph_format.keep_together=True
        elif t=='cat':
            cp=para(doc,before=8,after=3); botborder(cp,ACCENT,12)
            run(cp,f" {el[1]}  ",font=HEAD,size=9,bold=True,color="FFFFFF")
            run(cp,el[2],font=HEAD,size=11.5,bold=True,color=NAVY)
        elif t=='q':
            qmode,num,text=el[1],el[2],el[3]
            qp=para(doc,before=5,after=2)
            run(qp,("Q"+num+" " if qmode else num+". "),font=HEAD,size=10.5,bold=True,color=ACCENTD)
            run(qp,text,font=HEAD,size=10.5,bold=True,color=INK); qp.paragraph_format.keep_with_next=True
        elif t=='prompt':
            c=box(doc,PROMPTBG,NAVY2); tp=c.paragraphs[0]; tp.paragraph_format.space_after=Pt(2)
            run(tp,el[2] if len(el)>2 and el[2] else "붙여넣을 프롬프트",font=HEAD,size=7.8,bold=True,color=NAVY2)
            for x in (el[1] if isinstance(el[1],(list,tuple)) else [el[1]]):
                bp=c.add_paragraph(); bp.paragraph_format.space_after=Pt(2); bp.paragraph_format.line_spacing=1.4
                if isinstance(el[1],(list,tuple)): run(bp,"›  ",font=HEAD,size=9.6,bold=True,color=ACCENT)
                run(bp,x,size=9.6,color="33433F")
            spacer(doc,1)
        elif t=='infobox': infobox(doc, el[1], el[2], el[3], el[4])
        elif t=='rulecard': rulecard(doc, el[1], el[2] if len(el)>2 else '')
        elif t=='qhead':
            ep=para(doc,before=14,after=0); run(ep,"이 장을 마치며",font=HEAD,size=7.5,bold=True,color=ACCENT)
            ep.paragraph_format.keep_with_next=True
            hp=para(doc,before=0,after=6); run(hp,el[1],font=HEAD,size=13,bold=True,color=NAVY)
            botborder(hp,ACCENT,12); hp.paragraph_format.keep_with_next=True
        elif t=='qchange': qchange(doc, el[1], el[2], el[3])
        elif t=='tnote':
            tp=para(doc,WD_ALIGN_PARAGRAPH.RIGHT,before=0,after=8); run(tp,f"자료 · {el[1]}",font=HEAD,size=7.5,color=MUTED)
        elif t=='closing':
            op=IMG/"ornament.png"
            ip=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=36,after=6)
            if op.exists(): ip.add_run().add_picture(str(op), width=Mm(30))
            cp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=0,line=1.6)
            cp.paragraph_format.left_indent=Mm(12); cp.paragraph_format.right_indent=Mm(12)
            run(cp,el[1],font=BODY,size=11.5,italic=True,bold=True,color=NAVY)
        elif t=='authorbio':
            heading2(doc,"지은이")
            nm=para(doc,before=2,after=3); run(nm,el[1],font=HEAD,size=14,bold=True,color=NAVY)
            bp=para(doc,after=0,line=1.8); run(bp,el[2],size=10.5,color="3A3631")
        elif t=='colophon':
            tp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=150,after=6); run(tp,C.TITLE,font=HEAD,size=13,bold=True,color=NAVY)
            for k,v in el[1]:
                rp=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=1,line=1.3)
                run(rp,k+"  ",font=HEAD,size=8.5,bold=True,color=MUTED); run(rp,v,size=9.5,color="3A3631")
            r1=para(doc,WD_ALIGN_PARAGRAPH.CENTER,before=6,after=2); run(r1,f"© {C.AUTHOR}. 무단 복제·전재·배포를 금합니다.",size=8.8,color=MUTED)
            r2=para(doc,WD_ALIGN_PARAGRAPH.CENTER,after=0,line=1.5); r2.paragraph_format.left_indent=Mm(12); r2.paragraph_format.right_indent=Mm(12)
            run(r2,getattr(C,"COLOPHON_NOTE","본 전자책은 특정 종목의 매수·매도 권유나 수익 보장을 위한 것이 아니며, 투자 교육·실전 기록을 목적으로 합니다. 투자의 최종 판단과 책임은 독자 본인에게 있습니다."),size=8.2,color="9A948A")

    cp=doc.core_properties
    cp.title=C.TITLE; cp.author=C.AUTHOR
    cp.subject=getattr(C,"DESCRIPTION",f"AI 투자 루틴과 개인투자자의 판단 구조화 기록 — {C.SUBTITLE}")
    cp.keywords=", ".join(getattr(C,"KEYWORDS",["AI 투자","주식투자","투자 루틴","섹터 분석","포트폴리오","개인투자자"]))
    doc.save(str(OUT)); print("[ok] DOCX →", OUT)

if __name__=="__main__": build()

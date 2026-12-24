# -*- coding: utf-8 -*-
"""
7번 작업(시리즈 ⑥) 『말하기 전에 AI와 한 번』 — 콘텐츠 파서(content6.py 기반). 장 끝 "### 한 줄 정리"는 정리 상자로.
구조: #N부. / #N장. / ### 상대는 무엇을 원하나·상대역 카드·연습 기록·복기·들고 갈 카드·AI에게 이렇게 맡깁니다(> 상자)·다시 그 자리로·한 줄 정리.
요소 스키마는 1권과 동일 → build_preview/docx/epub 재사용. 표지는 cover7.py.
"""
import re, pathlib
from content import split_blocks
from content import clean as _clean0
def clean(s):  # 굵게/기울임 마크 제거 포함
    return _clean0(s).replace("**","").replace("*","")

ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/"source"/"book7.md"

TITLE="말하기 전에 AI와 한 번"
SUBTITLE="연봉 협상부터 전세 조건, 거절과 사과까지 — 어려운 대화를 AI와 미리 연습하는 법"
KEYLINE="상대는 무엇을 원하나?"
PROJECT="호차차"; AUTHOR="호차차"; EMAIL="morningstar8590@kakao.com"
PUBDATE="2027-02-15"   # 가값 — 저자 확정 필요(등록 전)
PUBDATE_KO="2027년 2월 15일"   # 가값 — 저자 확정 필요. 작가와 등록 화면의 출간 예정일과 같게
EPUB_VERSION="epub2"   # 작가와는 버전 제한 없음(EPUB·PDF 50MB). 출간 게이트 기준 2.0 유지
PUBLISHER="작가와"; PRICE="8,900원"   # 작가와 검토: 표지·제목 쪽·판권·등록정보의 제목·저자 일치
# 작가와 AI 활용 도서 기준(레터 vol.29, 2026-10-12): 표지 저자명 인근·책 소개 상단·판권면에 AI 활용 영역과 사람의 검증 여부 표시
AI_NOTE=("이 책의 본문 초안과 도표, 표지 디자인에는 생성형 AI(Claude)를 활용했습니다. 연습 대화의 상대역·복기 대사는 "
         "AI가 생성한 기록을 그대로 옮겼습니다. 법령 인용은 국가법령정보센터 원문과 대조했고 저자가 기획하고 최종 원고를 확인했습니다.")
COLOPHON_NOTE=(AI_NOTE+" 책의 상황·인물·회사는 설명을 위해 만든 가상입니다. 개별 사안은 해당 기관이나 전문가에게 확인하시기 바랍니다.")
RIGHTS_NOTE="대화 연습 안내서(법률 상담 아님). 생성형 AI(Claude) 활용."
COVER="book7_cover.png"
PDF_OUT="book7_preview.pdf"; DOCX_OUT="book7.docx"; EPUB_OUT="book7.epub"
AUTHOR_BIO=("개인투자자이자 1인 출판 작가. 『나는 AI에게 종목을 묻지 않았다』, 『그 매매법, 정말 통했을까』, 『질문이 바뀌면 경제가 보인다』, 『호재일까, 함정일까』, 『매수 의견만 있는 나라』까지 다섯 권에서 AI에게 답이 아니라 재료와 질문을 받는 법을 다뤘다. "
 "이 책은 같은 태도를 말하기로 옮겨, AI에게 대신 말해 달라고 하지 않고 상대역을 맡기는 연습법을 실제로 주고받은 연습 기록과 함께 담았다. "
 "‘호차차의 AI 읽기’ 여섯 번째 이야기다.")
FONT_PT=11.2; LINE=1.85; PARA_EM=1.0      # 미리보기(PDF) 본문 키우기/단락 띄우기
BODY_PT=11.2; PARA_AFTER=10               # Word 본문
# 책별 메타데이터(검색 키워드/주제) — 2권은 ‘종목추천’이 아니라 ‘경제뉴스 읽기’
DESCRIPTION="연봉 협상·전세 조건·환불 요구·거절·사과·면접처럼 어려운 대화를 AI를 상대역으로 세워 미리 연습하고 복기하는 법"
KEYWORDS=["대화 연습","협상","연봉 협상","면접 준비","AI 활용","챗GPT","생성형 AI","말하기","거절","사과","직장 생활"]
# 쪽 나눔(3권과 같은 규칙): 문단은 쪽 경계에 3줄 이상씩, 박스·표·그림은 쪽을 넘기지 않음
EXTRA_CSS=("p,li{orphans:3;widows:3}"
           ".prompt,.keybox,.callout,figure.cfig,table.gtbl,.endnote{page-break-inside:avoid}"
           "h3{page-break-after:avoid}"
           ".keybox{display:block}"
           # 긴 표(7행 이상)·긴 목록은 쪽을 넘어가도 되게 — 행·항목 하나는 쪼개지 않는다(쪽 아래 큰 빈칸 방지)
           "table.gtbl.long{page-break-inside:auto} table.gtbl tr{page-break-inside:avoid}"
           "ul.bullets,ul.numlist{page-break-inside:auto} ul.bullets li,ul.numlist li{page-break-inside:avoid}"
           # 상대역 카드·들고 갈 카드 표는 첫 칸에 긴 문장이 올 수 있다 → 첫 칸 줄바꿈 허용(쪽 밖으로 넘치던 문제)
           "table.gtbl td:first-child{white-space:normal;min-width:22mm}"
           "table.gtbl td,table.gtbl th{overflow-wrap:anywhere} table.gtbl th{white-space:normal}"
           "table.gtbl{page-break-inside:auto}")
# 미리보기 샘플 PDF(sample_pdf.py): 표지~1장 + 구매 안내 쪽. 색은 표지(무대 바닥 청록 + 위치 테이프 살구)에 맞춤, 평면색
SAMPLE={
 "out":"book7_sample.pdf", "rerender":True,
 "lead":"“상대는 무엇을 원하나?”<br>머릿속 연습에서는 늘 내가 이깁니다.<br>나머지 이야기는 본문에서 이어집니다.",
 "toc":["프롤로그 · 1~16장 · 에필로그 · 부록","1부 AI를 상대역으로 세우기","2부 돈이 걸린 대화","3부 관계가 걸린 대화",
        "4부 평가받는 대화","5부 연습을 실전으로","부록 · 상대역 카드 / 반론 카드 / 연습·복기 양식 / 상대역 질문 모음 / 제도 메모"],
 "foot":"실제 AI 연습 기록 기반 · 대화 연습 안내서",
 "keywords":"대화 연습, 협상, AI 활용, 미리보기",
 "colors":{"g1":"#123F42","g2":"#123F42","g3":"#123F42","gold":"#EE9C72","goldl":"#F5BC9C",
           "glow":"rgba(0,0,0,0)","edge":"rgba(238,156,114,.5)","lead":"#F5EFE0","toc":"#F5EFE0","foot":"#C9D9D5"},
}
READKEY="이 책의 질문은 하나입니다. 상대는 무엇을 원하나."
READGUIDE="프롤로그와 1부의 연습법을 먼저 읽고, 2~4부는 앞둔 대화와 가까운 장부터 펼쳐도 됩니다. 5부와 부록 양식은 실제 대화 전날 한 번씩 보세요."
# 부(部) 표지에 들어갈 ‘한 줄 요약’ — 그 부 전체를 한 문장으로
PART_SUM={
 1:"그냥 두면 금방 져 주는 AI를 상대역 카드 한 장, 세 번의 연습, 한 번의 복기로 제대로 된 상대역으로 세운다.",
 2:"연봉·전세·중고거래·환불처럼 숫자와 조건이 오가는 대화는 기준 숫자와 물러설 선을 먼저 정하고 연습한다.",
 3:"거절·피드백·가족과 돈 이야기·사과처럼 관계가 걸린 대화에서 할 말을 하면서도 관계를 지키는 연습을 한다.",
 4:"면접과 발표 질문에서 꼬리 질문을 버티는 연습을 하고, AI 상대역이 정말 금방 져 주는지 직접 센다.",
 5:"실제 자리에는 대본이 아니라 카드 한 장을 들고 가고, 대화가 끝난 뒤 10분 복기로 다음 연습을 잇는다.",
}
CH2_FIGURE={}; CH2_FIGURE2={}; ROUTE=set(); FIG_AT={}   # 4권 그림은 추후 데이터 계약형 생성기로
THEME={"navy":"#123F42","navy2":"#2E5F61","accent":"#9A4824","accentd":"#7E3B1C",
       "tint2":"#FBE6D9","cream1":"#F7F2E6","cream2":"#EEE6D2","edge":"#DCCFB4"}   # 표지 무대 바닥 청록 + 위치 테이프 살구(글자용은 짙게: 흰 바탕 6.3:1, cream2 5.1:1)
DISCLAIMER=[
 "이 책에 나오는 상황·인물·회사는 모두 설명을 위해 만든 가상입니다. 저자의 실제 협상·면접 경험이 아닙니다.",
 "연습 대화는 AI(Claude)에게 상대역을 맡겨 실제로 주고받은 기록에서 옮겼습니다. 상대역과 복기 대사는 기록 그대로이고(줄인 곳은 ‘…’로 표시), 연습자 대사는 설명을 위해 미리 써 둔 대사입니다.",
 "전월세·청약철회 같은 법과 제도는 책에 적은 기준일의 공식 자료를 따랐습니다. 제도는 바뀔 수 있고 사정마다 적용이 다르니, 개별 사안은 해당 기관이나 전문가에게 확인하시기 바랍니다.",
 "본문 초안과 도표, 표지 디자인에는 생성형 AI(Claude)를 활용했고 저자가 기획하고 최종 원고를 확인했습니다.",
 "이 책은 상대를 속이거나 압박하는 기술을 다루지 않습니다. 연습의 목적은 내 말을 분명히 하고 상대의 사정을 미리 헤아리는 데 있습니다.",
]


_FIG=re.compile(r'^!\[(.*?)\]\(build/img/(.+?)\.png\)$')
def _fig(s):
    m=_FIG.match(s.strip())
    if not m: return None
    cap=m.group(1); mm=re.match(r'^(그림\s*[\d\-]+)\.\s*(.*)$', cap)
    return ('figure', m.group(2), clean(mm.group(2)) if mm else clean(cap), mm.group(1) if mm else '그림')

def _is_heading(b): return bool(re.match(r'^#{1,4}\s', b.strip()))

def _is_table(s):
    lines=[l for l in s.splitlines() if l.strip()]
    return len(lines)>=2 and sum(1 for l in lines if l.strip().startswith('|'))>=2

def _parse_table(s):
    rows=[]; header=False
    for l in s.splitlines():
        t=l.strip()
        if not t.startswith('|'): continue
        if re.fullmatch(r'[\|\-\:\s]+', t) and '-' in t:
            if rows: header=True
            continue
        rows.append([clean(c) for c in t.strip('|').split('|')])
    # 빈 열 제거(양끝)
    return rows, header

def _render_blocks(blocks):
    """일반 본문 블록 → 요소. 단락은 병합하지 않고 블록 하나=문단 하나(단락 띄우기)."""
    E=[]
    for b in blocks:
        s=b.strip()
        if not s: continue
        f=_fig(s)
        if f: E.append(f); continue
        if _is_table(s):
            rows,hdr=_parse_table(s); E.append(('gtable', rows, hdr)); continue
        if re.search(r'(?m)^\d+\.\s', s):
            E.append(('numlist',[(n,clean(x)) for n,x in re.findall(r'(?m)^(\d+)\.\s+(.+)$',s)])); continue
        if re.match(r'^[-*]\s+', s):
            E.append(('bullets',[clean(x) for x in re.findall(r'(?m)^[-*]\s+(.+)$',s)])); continue
        if s.startswith('>'):
            E.append(('prompt', clean(re.sub(r'(?m)^>\s?','',s)), 'AI에게 보내는 말')); continue
        E.append(('para', clean(s), False))
    return E

def _endnote_lines(blocks):
    text=" ".join(clean(b) for b in blocks)
    sents=[s.strip() for s in re.split(r'(?<=다\.)|(?<=요\.)', text) if s.strip()]
    out=[s for s in sents if len(s)>=6][:3]
    return out or ([text[:120]] if text else ["—"])

def _collect(blocks, k):
    """다음 헤딩 전까지의 본문 블록 모으기."""
    body=[]
    while k<len(blocks) and not _is_heading(blocks[k]):
        body.append(blocks[k]); k+=1
    return body, k

def parse():
    raw=SRC.read_text(encoding="utf-8")
    raw=re.sub(r'(?m)^#\s+(\d+)부\.\s*(.+)$', r'# PART \1\n\n## \2', raw)   # 'N부. 제목' → PART 형식
    lines=raw.split("\n")
    def first(pat, start=0):
        for i in range(start,len(lines)):
            if re.match(pat, lines[i]): return i
        return -1
    i_pro=first(r'^#\s+프롤로그')
    i_body=first(r'^#\s+PART\s', i_pro+1)
    i_epi=first(r'^#\s+에필로그', i_body+1)
    i_apx=first(r'^#\s+부록', i_epi+1)
    prologue_md="\n".join(lines[i_pro:i_body])
    body_md="\n".join(lines[i_body:i_epi])
    epi_md="\n".join(lines[i_epi:i_apx])
    apx_md="\n".join(lines[i_apx:])
    def sub_of(md):
        m=re.search(r'(?m)^##\s+(.+)$', md); return clean(m.group(1)) if m else ""
    E=[('cover',), ('disclaimer', DISCLAIMER), ('toc',)]
    E.append(('h1big','prologue',sub_of(prologue_md),'chat_q'))
    E += _prologue(prologue_md)
    E += _body(body_md)
    E.append(('h1big','epilogue',sub_of(epi_md),''))
    E += _prologue(epi_md)
    E += _appendix(apx_md)
    E.append(('closing', KEYLINE))
    E.append(('authorbio', AUTHOR, AUTHOR_BIO))
    E.append(('colophon', [("도서명",TITLE),("부제",SUBTITLE),("저자명",AUTHOR),("출판사명",PUBLISHER),
                           ("발행일",PUBDATE_KO),("가격",PRICE),("ISBN",""),("E-MAIL",EMAIL)]))   # 작가와: ISBN 칸은 비워 둔다(운영자가 발급 절차 확인)
    return E

def _prologue(md):
    blocks=[b for b in split_blocks(md) if b.strip()]
    E=[]; i=0; lead=[True]
    buf=[]
    def flush():
        if buf:
            t=" ".join(buf).strip()
            if t: E.append(('para', t, lead[0])); lead[0]=False
            buf.clear()
    for b in blocks:
        s=b.strip()
        if re.match(r'^#\s+(프롤로그|에필로그)', s) or re.match(r'^##\s', s): continue   # 제목/부제 헤딩 제거
        m=re.match(r'^###\s+(.+)', s)
        if m: flush(); E.append(('h3', clean(m.group(1)))); continue
        f=_fig(s)
        if f: flush(); E.append(f); continue
        if re.match(r'^[-*]\s+', s):
            flush(); E.append(('bullets',[clean(x) for x in re.findall(r'(?m)^[-*]\s+(.+)$',s)])); continue
        buf.append(clean(s))
        if len(" ".join(buf))>=300: flush()
    flush()
    return E

def _body(md):
    blocks=[b for b in split_blocks(md) if b.strip()]
    E=[]; k=0; n=len(blocks)
    pcount=[0]; pending=[]   # 장별 [(문단 임계값, figure 요소)]
    def setup(cn):
        pcount[0]=0; p=[]; t1,t2=FIG_AT.get(cn,(2,5))
        if cn in ROUTE: p.append((0,('figure',f'route_{cn}','',' ')))   # 첫 문단 앞
        if cn in CH2_FIGURE: nm,cap=CH2_FIGURE[cn]; p.append((t1,('figure',nm,cap)))
        if cn in CH2_FIGURE2: nm,cap=CH2_FIGURE2[cn]; p.append((t2,('figure',nm,cap)))
        pending[:]=p
    def place(force=False):
        rem=[]
        for th,el in pending:
            if force or pcount[0]>=th: E.append(el)
            else: rem.append((th,el))
        pending[:]=rem
    held=[]                      # '이 장의 정리'를 장 끝으로 미뤄 일관되게 마무리
    def flush():
        place(True)
        if held: E.extend(held); held.clear()
    while k<n:
        s=blocks[k].strip()
        m=re.match(r'^#\s+PART\s*(\d+)', s)
        if m:
            flush(); num=m.group(1); title=""
            if k+1<n and re.match(r'^##\s', blocks[k+1]):
                title=clean(re.sub(r'^##\s*','',blocks[k+1].strip())); k+=1
            E.append(('part', num, title, '', PART_SUM.get(int(num),''))); k+=1; continue
        m=re.match(r'^#\s+(\d+)장\.\s*(.+)', s)
        if m:
            flush()                          # 이전 장: 도식 보강 + 정리 박스 배치
            cn=int(m.group(1)); E.append(('chapter', cn, clean(m.group(2)), '')); setup(cn); k+=1; continue
        m=re.match(r'^#{2,3}\s+(.+)', s)     # 소제목(##/###)
        if m:
            label=clean(m.group(1)); body,k=_collect(blocks,k+1)
            if '마무리' in label: flush()    # 부(部) 마무리 앞에 장 정리를 먼저 둔다
            for el in _dispatch(label, body):
                (held if el and el[0]=='endnote' else E).append(el)
            continue
        f=_fig(s)
        if f: E.append(f); k+=1; continue
        if _is_table(s):
            rows,hdr=_parse_table(s); E.append(('gtable', rows, hdr)); k+=1; continue
        place()                              # 임계값 0(노선도)은 첫 문단 앞에
        E.append(('para', clean(s), False)); pcount[0]+=1
        place()                              # 임계값 도달한 도식 배치
        k+=1
    flush()
    return E

def _dispatch(label, body):
    """소제목 종류별 렌더 요소."""
    if label.startswith("핵심 질문") or label.startswith("이 장의 질문은"):
        out=[]
        if body: out.append(('keysentence', clean(body[0]), 'chat_q'))
        out += _render_blocks(body[1:]); return out
    if label.startswith("이 장의 역할"):
        out=[]
        if body: out.append(('callout', "이 장의 역할", clean(body[0])))
        out += _render_blocks(body[1:]); return out
    if label.startswith("한 줄 정리"):
        return [('endnote', _endnote_lines(body))]
    if label.startswith("프롬프트"):
        out=[('h3', label)]
        if body: out.append(('prompt', clean(body[0])))   # 첫 블록만 프롬프트
        out += _render_blocks(body[1:])                    # 나머지는 본문
        return out
    # 그 외(실습·6단계 프레임·바로 쓰는 질문·좋은 AI 질문·하루 10분·①②③·마무리·저자의 노트 등)
    return [('h3', label)] + _render_blocks(body)

def _appendix(md):
    blocks=[b for b in split_blocks(md) if b.strip()]
    E=[('h1big','appendix','부록 · 연습 도구상자','clipboard')]
    for b in blocks[1:]:
        s=b.strip()
        if _is_table(s):
            rows,hdr=_parse_table(s); E.append(('gtable', rows, hdr)); continue
        m=re.match(r'^##\s+(\d+)\.\s*(.+)', s)
        if m: E.append(('cat', m.group(1), clean(m.group(2)))); continue
        m=re.match(r'^#{1,2}\s+부록\s+([A-Z])\.\s*(.+)', s)
        if m: E.append(('cat', m.group(1), clean(m.group(2)))); continue
        m=re.match(r'^#{2,4}\s+(.+)', s)
        if m: E.append(('h3', clean(m.group(1)))); continue
        if re.match(r'^[-*]\s+', s):
            E.append(('bullets',[clean(x) for x in re.findall(r'(?m)^[-*]\s+(.+)$',s)])); continue
        if re.search(r'(?m)^\d+\.\s', s):
            E.append(('numlist',[(nn,clean(x)) for nn,x in re.findall(r'(?m)^(\d+)\.\s+(.+)$',s)])); continue
        if s.startswith('>'):
            E.append(('prompt', clean(re.sub(r'(?m)^>\s?','',s)), 'AI에게 보내는 말')); continue
        E.append(('para', clean(s), False))
    return E

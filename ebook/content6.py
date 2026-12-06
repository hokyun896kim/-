# -*- coding: utf-8 -*-
"""
6권 『AI 오답노트』 — 콘텐츠 파서(content5.py 기반). 장 끝 "### 오답 한 줄"은 정리 상자로.
구조: #PART / #N장 / ### 핵심 질문·이 장의 역할·이 장의 질문은…·6단계 프레임·프롬프트·실습·한 줄 정리.
요소 스키마는 1권과 동일 → build_preview/docx/epub 재사용.
"""
import re, pathlib
from content import split_blocks
from content import clean as _clean0
def clean(s):  # 굵게/기울임 마크 제거 포함
    return _clean0(s).replace("**","").replace("*","")

ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/"source"/"book6.md"

TITLE="AI 오답노트"
SUBTITLE="다섯 권을 만들며 AI가 틀린 순간과 그걸 잡아낸 방법"
KEYLINE="어디가 틀렸을 수 있지?"
PROJECT="호차차"; AUTHOR="호차차"; EMAIL="morningstar8590@kakao.com"
PUBDATE="2027-01-15"   # 가값 — 등록 전 저자 확정
PUBDATE_KO="2027년 1월 15일"   # 유페이퍼 검수 예시 표기(연·월·일 모두)
EPUB_VERSION="epub2"   # 유페이퍼는 EPUB 2.0만 받음
PUBLISHER="유페이퍼"; PRICE="8,900원"   # 유페이퍼 검수: 판권·표지·등록정보 일치
COVER="book6_cover.png"
PDF_OUT="book6_preview.pdf"; DOCX_OUT="book6.docx"; EPUB_OUT="book6.epub"
AUTHOR_BIO=("개인투자자이자 1인 출판 작가. AI와 함께 전자책 다섯 권을 기획하고 쓰고 조판하면서, AI가 틀린 순간과 그것을 잡아낸 방법을 날짜와 함께 기록해 왔다. "
 "AI를 정답 기계가 아니라 재료를 모으고 다시 계산하는 동료로 쓰되, 통과 여부는 사람의 감이 아니라 검사 결과로 판단하는 것이 원칙이다. "
 "『나는 AI에게 종목을 묻지 않았다』, 『그 매매법, 정말 통했을까』, 『질문이 바뀌면 경제가 보인다』, 『호재일까, 함정일까』, 『매수 의견만 있는 나라』에 이은 ‘호차차의 AI 읽기’ 여섯 번째 이야기다.")
FONT_PT=11.2; LINE=1.85; PARA_EM=1.0      # 미리보기(PDF) 본문 키우기/단락 띄우기
BODY_PT=11.2; PARA_AFTER=10               # Word 본문
# 책별 메타데이터(검색 키워드/주제) — 2권은 ‘종목추천’이 아니라 ‘경제뉴스 읽기’
DESCRIPTION="AI와 전자책 다섯 권을 만들며 실제로 기록한 AI 오답 26건과 그것을 막는 검사 장치"
KEYWORDS=["AI 활용","AI 오류","챗GPT","생성형 AI","팩트체크","할루시네이션","AI 글쓰기","전자책 만들기","업무 자동화","검증"]
# 쪽 나눔(3권과 같은 규칙): 문단은 쪽 경계에 3줄 이상씩, 박스·표·그림은 쪽을 넘기지 않음
EXTRA_CSS=("p,li{orphans:3;widows:3}"
           ".prompt,.keybox,.callout,figure.cfig,table.gtbl,.endnote{page-break-inside:avoid}"
           "h3{page-break-after:avoid}"
           ".keybox{display:block}"
           # 긴 표(7행 이상)·긴 목록은 쪽을 넘어가도 되게 — 행·항목 하나는 쪼개지 않는다(쪽 아래 큰 빈칸 방지)
           "table.gtbl.long{page-break-inside:auto} table.gtbl tr{page-break-inside:avoid}"
           "ul.bullets,ul.numlist{page-break-inside:auto} ul.bullets li,ul.numlist li{page-break-inside:avoid}"
           # 6권 표는 첫 칸에 긴 문장이 오는 경우가 많다 → 첫 칸 줄바꿈 허용(쪽 밖으로 넘치던 문제)
           "table.gtbl td:first-child{white-space:normal;min-width:22mm}"
           "table.gtbl td,table.gtbl th{overflow-wrap:anywhere} table.gtbl th{white-space:normal}"
           "table.gtbl{page-break-inside:auto}")
# 미리보기 샘플 PDF(sample_pdf.py): 표지~1장 + 구매 안내 쪽. 색은 표지(남색·파랑·금색)에 맞춤
SAMPLE={
 "out":"book6_sample.pdf", "rerender":True,
 "lead":"“어디가 틀렸을 수 있지?”<br>AI가 자신 있게 틀린 실제 기록 26건,<br>나머지 이야기는 본문에서 이어집니다.",
 "toc":["프롤로그 · 1~23장 · 에필로그 · 부록","1부 숫자를 섞거나 지어낸다","2부 그럴듯한 출처","3부 자신 있게 틀린 검사",
        "4부 규칙과 형식을 모른다","5부 글의 오답","6부 오답을 막는 장치","부록 · 오답 유형 체크리스트 / 질문 카드 / 내 오답노트 양식"],
 "foot":"실제 작업 기록 기반 · AI 활용 안내서",
 "keywords":"AI 오류, AI 활용, 팩트체크, 미리보기",
 "colors":{"g1":"#1F2328","g2":"#2A2F36","g3":"#353B43","gold":"#D21F2D","goldl":"#F0646E",
           "glow":"rgba(210,31,45,.20)","edge":"rgba(210,31,45,.5)","lead":"#F2F2EC","toc":"#F7F7F2","foot":"#B9BEC6"},
}
READKEY="이 책의 질문은 하나입니다. 어디가 틀렸을 수 있지."
READGUIDE="프롤로그를 먼저 읽고 1~5부는 내 일과 가까운 유형부터 펼쳐도 됩니다. 6부의 장치와 부록 체크리스트는 AI와 일하기 전에 한 번씩 보세요."
# 부(部) 표지에 들어갈 ‘한 줄 요약’ — 그 부 전체를 한 문장으로
PART_SUM={
 1:"AI가 가져온 숫자는 원문에 있어도 시점·범위·개수가 틀릴 수 있다.",
 2:"검색 요약과 기사 제목은 출처가 아니다. 원문의 정의 문장까지 가야 한다.",
 3:"검사하는 AI도 틀린다. 검사 결과는 원 숫자와 입력 범위로 다시 본다.",
 4:"규칙은 플랫폼과 도구가 정한다. 설정이 아니라 결과물로 확인한다.",
 5:"글과 그림의 오답은 읽는 사람의 눈에만 보인다. 그래서 기준을 먼저 세운다.",
 6:"오답은 의지가 아니라 장치로 막는다. 대조·계약·게이트·눈·두 번째 의견.",
}
CH2_FIGURE={}; CH2_FIGURE2={}; ROUTE=set(); FIG_AT={}   # 4권 그림은 추후 데이터 계약형 생성기로
THEME={"navy":"#1F2328","navy2":"#3A4048","accent":"#C8102E","accentd":"#9E0D24",
       "tint2":"#FBE3E5","cream1":"#F7F8F3","cream2":"#E8EBE0","edge":"#D9DDD0"}   # 표지와 같은 터미널 검푸른색 + 신호 빨강
DISCLAIMER=[
 "이 책은 저자가 AI(Claude)와 함께 기획하고 쓰고 조판했습니다. 책에 나오는 오답은 모두 그 과정에서 실제로 기록된 것입니다.",
 "AI가 한 말은 기록된 문장을 그대로 옮기거나 우리말로 옮겼습니다. 회사 이름은 A사·B사로 가렸고, ‘내 일에 옮기면’의 사례는 설명을 위한 예시입니다.",
 "특정 AI 서비스를 고르거나 순위를 매기지 않습니다. 서비스와 플랫폼 규칙은 바뀔 수 있으니 실제 작업 전에는 최신 안내를 확인하시기 바랍니다.",
 "책 속 투자 관련 숫자는 앞 책을 만들 때의 사례일 뿐 어떤 종목의 매수나 매도도 권하지 않습니다.",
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
            E.append(('prompt', clean(re.sub(r'(?m)^>\s?','',s)), 'AI에게 이렇게 묻습니다')); continue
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
                           ("발행일",PUBDATE_KO),("가격",PRICE),("E-MAIL",EMAIL)]))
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
    if label.startswith("한 줄 정리") or label.startswith("오답 한 줄"):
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
    E=[('h1big','appendix','부록 · 오답노트 도구상자','clipboard')]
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
            E.append(('prompt', clean(re.sub(r'(?m)^>\s?','',s)), 'AI에게 이렇게 묻습니다')); continue
        E.append(('para', clean(s), False))
    return E

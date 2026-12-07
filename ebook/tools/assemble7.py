# -*- coding: utf-8 -*-
"""새 6권 『말하기 전에 AI와 한 번』(book7) 원고 조립 + 자동 검사.
plans/book7_drafts/part1~5.md → source/book7.md
- part2 끝의 '# 부록 B'·'# 부록 E', part5의 '# 부록'·'# 부록 A'·'# 부록 C'를 떼어 부록을 A~E 순서로 다시 엮는다
- 부록 D는 본문 `>` 줄(AI에게 맡기는 문장)을 부별로 자동 수집
검사(실패하면 멈춤): 연결어미 뒤 쉼표(인용·표 제외) · 장당 '아니라' 2회 이상 · 분열문 · 느낌표 · 보류 표시 · 장 번호 연속
사용: cd ebook && python3 tools/assemble7.py [--check-only] [--force]"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "book7.md"; D = ROOT / "plans" / "book7_drafts"

HEAD = """**말하기 전에
AI와 한 번**

연봉 협상부터 전세 조건, 거절과 사과까지 — 어려운 대화를 AI와 미리 연습하는 법

원고 v0.1

# 이 책을 읽기 전에

이 책에 나오는 상황·인물·회사·숫자는 모두 설명을 위해 꾸민 가상의 것입니다. 장마다 실린 연습 대화는 저자가 AI(Claude)와 실제로 한 줄씩 주고받은 기록입니다. 연습자 쪽 대사는 설명을 위해 쓴 가상의 대사이고 상대역과 복기 쪽 대사는 AI가 답한 원문을 그대로 옮겼습니다(줄인 곳은 '…'로 표시).

법과 제도에 관한 설명은 표시한 기준일의 법령 원문을 따랐습니다. 법령은 바뀔 수 있고 사람마다 사정이 다르니, 실제 계약이나 분쟁에서는 국가법령정보센터의 현행 조문과 공식 상담 창구, 전문가의 도움을 받으시기 바랍니다.

이 책은 상대를 속이거나 압박하는 기술을 다루지 않습니다. 내가 원하는 것을 분명하게, 상대의 사정을 존중하며 말하는 연습을 다룹니다.
"""

def read(n):
    p = D / f"part{n}.md"
    if not p.exists(): sys.exit(f"아직 없는 파일: {p.name}")
    return p.read_text(encoding="utf-8").strip()

def cut(text, start_pat):
    """text에서 start_pat로 시작하는 '# ' 블록부터 끝까지 떼어 (앞, 뒤) 반환."""
    m = re.search(start_pat, text, re.M)
    return (text[:m.start()].rstrip(), text[m.start():].strip()) if m else (text, "")

p1, p2, p3, p4, p5 = (read(i) for i in range(1, 6))
p2_body, p2_apx = cut(p2, r"^# 부록 [BE]\.")
p5_body, p5_apx = cut(p5, r"^# 부록\s*$|^# 부록 [AC]\.")
apx = {}
for blk in re.split(r"(?m)^(?=# 부록 [A-E]\.)", p2_apx + "\n\n" + p5_apx):
    m = re.match(r"# 부록 ([A-E])\.", blk)
    if m: apx[m.group(1)] = blk.strip()
main = HEAD + "\n" + "\n\n".join([p1, p2_body, p3, p4, p5_body]) + "\n"

# 부록 D: 본문 `>` 질문을 부별로
qs, part, names = {}, None, {}
for line in main.splitlines():
    mp = re.match(r"^# (\d+)부\.\s*(.+)$", line)
    if mp: part = int(mp.group(1)); names[part] = mp.group(2).strip(); continue
    mc = re.match(r"^# (\d+)장\.", line)
    if mc and part: qs.setdefault(part, {"chs": [], "q": []})["chs"].append(int(mc.group(1))); continue
    if line.startswith(">") and part: qs.setdefault(part, {"chs": [], "q": []})["q"].append(line.strip())
Dd = ["# 부록 D. AI에게 상대역을 맡기는 문장 모음", "", "본문의 문장을 부별로 모았습니다. 괄호 안을 내 상황으로 바꿔 그대로 붙여 넣으면 됩니다.", ""]
nq = 0
for p in sorted(qs):
    chs = qs[p]["chs"]; Dd += [f"### {names[p]} ({chs[0]}~{chs[-1]}장)", ""]
    for q in qs[p]["q"]: Dd += [q, ""]; nq += 1
apx["D"] = "\n".join(Dd).rstrip()
missing = [k for k in "ABCDE" if k not in apx]
full = main + "\n# 부록\n\n" + "\n\n".join(apx[k] for k in "ABCDE" if k in apx) + "\n"

errs = []
for n, l in enumerate(full.splitlines(), 1):
    if l.startswith(("|", "`", "#")) or re.match(r"^\**(연습자|상대역|복기|나|형|팀장|친구|면접관|상담원|집주인|구매자|인사팀장|동료)[^:：]{0,12}[:：]", l): continue   # 기록 원문 대사 줄은 그대로 둔다
    lq = re.sub(r"“[^”]*”|\"[^\"]*\"|‘[^’]*’|<!--.*?-->", "", l)
    for mm in re.finditer(r"\S*(?:고|며|지만|면서|아서|어서),", lq):
        errs.append(f"{n}: 연결어미 뒤 쉼표 '{mm.group(0)}'")
    if re.search(r"중요한 것은|핵심은 .*입니다", lq): errs.append(f"{n}: 분열문")
    if "!" in lq.replace("<!--", "") and not l.startswith("!["): errs.append(f"{n}: 느낌표")
    if "보류:" in l: errs.append(f"{n}: 보류 표시")
    if l.startswith("![") and not re.match(r"^!\[그림 [\d\-]+\. .+\]\(build/img/ig7_\w+\.png\)$", l): errs.append(f"{n}: 그림 줄 형식")
chs = [int(x) for x in re.findall(r"(?m)^# (\d+)장\.", full)]
if chs != list(range(1, len(chs) + 1)): errs.append(f"장 번호: {chs}")
for blk in re.split(r"(?m)^# (?=\d+장\.)", main)[1:]:
    b = re.split(r"\n#\s+에필로그", blk)[0]
    b = "\n".join(re.sub(r"“[^”]*”|\"[^\"]*\"", "", x) for x in b.splitlines() if not x.startswith("|") and not re.match(r"^\**(연습자|상대역|복기)", x))
    c = b.count("아니라")
    if c > 1: errs.append(f"{blk[:16].strip()}: '아니라' {c}회")
nfig = len(re.findall(r"build/img/ig7_", full)); nchar = len(re.sub(r"\s", "", main))
print(f"장 {len(chs)}개 · 그림 {nfig}개 · 부록 D 문장 {nq}개 · 본문 {nchar:,}자 · 빠진 부록 {missing}")
if errs: print("검사 실패:"); print("\n".join(errs[:80])); sys.exit(1)
if "--check-only" not in sys.argv:
    if SRC.exists() and "\n# 부록\n" in SRC.read_text(encoding="utf-8") and "--force" not in sys.argv:
        sys.exit("이미 조립된 원고(조립 뒤 고친 내용이 지워짐). 덮어쓰려면 --force")
    SRC.write_text(full, encoding="utf-8"); print("저장:", SRC)

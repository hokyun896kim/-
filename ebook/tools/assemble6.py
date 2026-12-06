# -*- coding: utf-8 -*-
"""6권 원고 조립 + 자동 검사.
source/book6.md의 '프롤로그~1장'(머리) 뒤에 plans/book6_drafts/part1~6.md, epilogue.md, 부록(A·C 파일 + B 자동 수집)을 붙인다.
부록 B는 본문의 `>` 질문을 부별로 모은다(질문 문구는 그대로).
검사(실패하면 멈춤): 연결어미 뒤 쉼표 · 장당 'A가 아니라 B' 2회 이상 · '중요한 것은/핵심은' 분열문 · 느낌표 ·
                    그림 줄 형식 · 장 번호 연속 · 실명 금지어.
사용: cd ebook && python3 tools/assemble6.py [--check-only]"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "book6.md"; D = ROOT / "plans" / "book6_drafts"
BANNED = ["나래나노텍", "엑스플러스", "유일에너테크", "성원에너텍", "삼성바이오", "킹다비드", "팀플래닝", "케이엔씨", "VERKOR",
          "뉴데일리", "머니투데이", "메릴린치", "김준석", "62d40c13"]   # 실명·키(본문 금지)

head = SRC.read_text(encoding="utf-8")
cut = head.find("\n# 2장.")
if cut < 0:
    cut = head.find("\n# 2부.")
head = head[:cut] if cut > 0 else head
# 이미 조립된 파일이면 1장까지만 남긴다
m = re.search(r"\n# 1장\..*?(?=\n# \d+장\.|\n# \d+부\.|\n# 에필로그|\Z)", head, re.S)
head = head[:m.end()] if m else head

parts = [D / f"part{i}.md" for i in range(1, 7)]
missing = [p.name for p in parts if not p.exists()]
if missing: sys.exit(f"아직 없는 파일: {missing}")
body = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in parts)
epi = (D / "epilogue.md").read_text(encoding="utf-8").strip()
ac = (D / "appendix_AC.md").read_text(encoding="utf-8")
A, C = ac.split("## 3. 내 오답노트 양식")
A = A.replace("## 1. 오답 유형 체크리스트", "# 부록 A. 오답 유형 체크리스트").strip()
C = "# 부록 C. 내 오답노트 양식" + C.rstrip()

main = head.rstrip() + "\n\n" + body + "\n\n" + epi + "\n"
# 부록 B: 본문 `>` 질문을 부별로
groups, cur_part, cur_chs = [], None, []
qs = {}
part_name = {}
for line in main.splitlines():
    mp = re.match(r"^# (\d+)부\.\s*(.+)$", line)
    if mp: cur_part = int(mp.group(1)); part_name[cur_part] = mp.group(2).strip(); continue
    mc = re.match(r"^# (\d+)장\.", line)
    if mc and cur_part: qs.setdefault(cur_part, {"chs": [], "q": []})["chs"].append(int(mc.group(1))); continue
    if line.startswith(">") and cur_part:
        qs.setdefault(cur_part, {"chs": [], "q": []})["q"].append(line.strip())
B = ["# 부록 B. 틀렸을 수 있는 곳을 묻는 질문 카드", "",
     "본문의 질문을 부별로 모았습니다. AI에게 결과물이나 자료를 건넬 때 그대로 복사해 쓰시면 됩니다.", ""]
nq = 0
for p in sorted(qs):
    chs = qs[p]["chs"]
    B += [f"### {part_name[p]} ({chs[0]}~{chs[-1]}장)", ""]
    for q in qs[p]["q"]:
        B += [q, ""]; nq += 1
apx = "# 부록\n\n" + A + "\n\n" + "\n".join(B).rstrip() + "\n\n" + C + "\n"
full = main + "\n" + apx

# ── 검사
errs = []
for n, l in enumerate(full.splitlines(), 1):
    if l.startswith(("|", "`", "#")): continue
    lq = re.sub(r"“[^”]*”|\"[^\"]*\"|<!--.*?-->", "", l)          # 원문 인용·주석 안은 검사하지 않음
    for mm in re.finditer(r"\S*(?:고|며|지만|면서|아서|어서),", lq):
        if mm.group(0) not in ("그리고,", "그러고,"): errs.append(f"{n}: 연결어미 뒤 쉼표 '{mm.group(0)}'")
    if re.search(r"중요한 것은|핵심은 .*입니다", l): errs.append(f"{n}: 분열문")
    if "!" in lq.replace("<!--", "") and not l.startswith("!["): errs.append(f"{n}: 느낌표")
    if "보류:" in l: errs.append(f"{n}: 보류 표시 남음")
    if l.startswith("![") and not re.match(r"^!\[그림 [\d\-]+\. .+\]\(build/img/ig6_\w+\.png\)$", l): errs.append(f"{n}: 그림 줄 형식 {l[:60]}")
    for b in BANNED:
        if b in l: errs.append(f"{n}: 금지어 {b}")
chs = [int(x) for x in re.findall(r"(?m)^# (\d+)장\.", full)]
if chs != list(range(1, len(chs) + 1)): errs.append(f"장 번호가 연속이 아님: {chs}")
for blk in re.split(r"(?m)^# (?=\d+장\.)", full)[1:]:
    c = blk.split("\n# 에필로그")[0].split("\n# 6부.")[0].count("아니라")
    if c > 1: errs.append(f"{blk[:14].strip()}: '아니라' {c}회")
figs = re.findall(r"\(build/img/(ig6_\w+)\.png\)", full)
print(f"장 {len(chs)}개 · 그림 {len(figs)}개 · 질문 카드 {nq}개 · 본문 {len(re.sub(chr(92)+'s','',main)):,}자(공백 제외)")
if errs:
    print("검사 실패:"); print("\n".join(errs[:80])); sys.exit(1)
if "--check-only" not in sys.argv:
    if "\n# 부록\n" in SRC.read_text(encoding="utf-8") and "--force" not in sys.argv:
        sys.exit("이미 조립된 원고입니다(조립 뒤 고친 내용이 지워짐). 덮어쓰려면 --force")
    SRC.write_text(full, encoding="utf-8"); print("저장:", SRC)

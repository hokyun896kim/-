# -*- coding: utf-8 -*-
"""상대역 에이전트의 대화 기록(JSONL)에서 연습 대화를 원문 그대로 뽑아 md로 쓴다.
사용: python3 tools/rp_export.py <에이전트 출력 jsonl> <출력 md> "<제목>" ["<메모 줄>"]
- 사용자 턴: 감싸기 문구·'[사용자 메시지]' 표지를 떼고 본문만
- 상대역 턴: 에이전트가 보낸 답(SubagentHandback 내용) 원문 그대로"""
import json, re, sys, pathlib
src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
memo = sys.argv[4] if len(sys.argv) > 4 else ""
turns = []
for line in open(src, encoding="utf-8"):
    try: d = json.loads(line)
    except Exception: continue
    m = d.get("message", {}); role = m.get("role"); c = m.get("content")
    if role == "user":
        t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
        if "<system-reminder>" in t[:40] or not t.strip(): continue
        if "[사용자 메시지]" not in t: continue        # 하네스 안내문 등 연습 대사가 아닌 메시지는 뺀다
        t = re.sub(r"^.*\[사용자 메시지\]\s*", "", t, flags=re.S)
        t = re.sub(r"\s*Address this before completing your current task\.?\s*$", "", t).strip()
        turns.append(("사용자", t))
    elif role == "assistant" and isinstance(c, list):
        for x in c:
            if isinstance(x, dict) and x.get("type") == "tool_use" and "Handback" in x.get("name", ""):
                inp = x.get("input", {}); t = next((v for v in inp.values() if isinstance(v, str) and len(v) > 5), "")
                turns.append(("상대역", t.strip()))
            elif isinstance(x, dict) and x.get("type") == "text" and x.get("text", "").strip() and not any(k == "상대역" for k, _ in turns[-1:]):
                pass
md = [f"# {title}", "", "- 날짜: 2026-12-07 · 상대역: Claude(새 대화, 별도 에이전트) · 한 줄씩 주고받음(상대역은 다음 대사를 미리 보지 않음)",
      "- 연습자 대사는 설명용 가상 대사, 상대역·복기 대사는 AI 원문 그대로(에이전트 대화 기록에서 자동 추출)"]
if memo: md.append(f"- {memo}")
k = {"사용자": 0, "상대역": 0}
for who, t in turns:
    k[who] += 1
    md += ["", f"## {who} {k[who]}", t]
pathlib.Path(out).write_text("\n".join(md) + "\n", encoding="utf-8")
print(out, k)

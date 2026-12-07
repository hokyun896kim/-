# -*- coding: utf-8 -*-
"""연습 기록 덧붙이기: python3 tools/rp_log.py <파일> <사용자|상대역> <번호> <<< 본문"""
import sys, pathlib
f = pathlib.Path(sys.argv[1]); who, n = sys.argv[2], sys.argv[3]
f.open("a", encoding="utf-8").write(f"\n## {who} {n}\n{sys.stdin.read().strip()}\n")

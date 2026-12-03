#!/usr/bin/env python3
"""소스 분석 인덱스(web/src-index.json) 생성 — src/ 원본 트리를 영역별로 묶고
Elixir Bootlin 방식의 교차 참조(정의·사용 위치)를 계산한다.

웹 실행기의 '분석' 메뉴와 코드 뷰어가 쓴다. 원천: Kernel.org 원본 src/.
출력은 생성물이라 .gitignore에 둔다(워크플로·로컬에서 재생성).
"""

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

# 영역 순서 = 강의 전개 순서(부팅 → 커널 → 메모리 → 파일시스템 → 라이브러리 → 헤더)
AREAS = [
    ("boot", "부팅 — bootsect · setup · head"),
    ("init", "커널 초기화 — main"),
    ("kernel", "커널 코어 — sched · fork · signal · system_call"),
    ("kernel/blk_drv", "블록 장치 — hd · ll_rw_blk"),
    ("kernel/chr_drv", "문자 장치 — tty · keyboard · console"),
    ("kernel/math", "수학 에뮬레이션"),
    ("mm", "메모리 관리 — memory · page"),
    ("fs", "파일 시스템 — inode · namei · buffer · pipe"),
    ("lib", "라이브러리 — 래퍼 · errno"),
    ("include", "헤더"),
    ("include/linux", "헤더 — linux (sched · fs · mm)"),
    ("include/asm", "헤더 — asm (segment · system)"),
    ("include/sys", "헤더 — sys (unistd · types)"),
    ("tools", "빌드 도구"),
]

SKIP_DIRS = {"include/linux", "include/asm", "include/sys"}   # include/ 직속과 분리

# ── 교차 참조: 정의(함수·어셈블리 레이블)와 사용 위치 ──────────
C_DEF = re.compile(r'^[A-Za-z_][\w \t\*]*?\b([A-Za-z_]\w*)\s*\(')   # int copy_process(...
C_MACRO = re.compile(r'^#\s*define\s+([A-Za-z_]\w*)\s*\(')          # #define switch_to(n)
ASM_LABEL = re.compile(r'^([A-Za-z_]\w*)\s*:')                      # _system_call:
C_KEYWORDS = {"if", "else", "for", "while", "switch", "return", "case", "default",
              "do", "sizeof", "goto", "break", "continue"}
IDENT = re.compile(r'\b[A-Za-z_]\w*\b')


def scan_symbols(files):
    """files: [(path, text)] → {name: {"defs": [(path,line)], "refs": [(path,line)]}}"""
    defs = defaultdict(list)
    for path, text in files:
        lines = text.splitlines()
        is_asm = re.search(r'\.(s|S)$', path)
        for i, line in enumerate(lines):
            name = None
            if is_asm:
                m = ASM_LABEL.match(line)
                if m and m.group(1) not in C_KEYWORDS:
                    name = m.group(1)
            else:
                m = C_MACRO.match(line)
                if m:
                    name = m.group(1)
                else:
                    m = C_DEF.match(line)
                    # 함수 정의: 서명 뒤 (최대 6줄 안에) '{' 가 ';' 보다 먼저 나온다
                    if m and m.group(1) not in C_KEYWORDS and not line.rstrip().endswith(";"):
                        lookahead = lines[i:i + 6]
                        if any("{" in l for l in lookahead) and not any(
                                l.rstrip().endswith(";") for l in lookahead[:max(
                                    j for j, l in enumerate(lookahead) if "{" in l)]):
                            name = m.group(1)
            if name:
                defs[name].append((path, i + 1))
    names = set(defs)
    refs = defaultdict(list)
    for path, text in files:
        is_asm = re.search(r'\.(s|S)$', path)
        for i, line in enumerate(text.splitlines(), 1):
            for m in IDENT.finditer(line):
                n = m.group(0)
                # a.out 관례: 어셈블리는 C 심볼을 _밑줄 접두로 부르고(call _do_timer),
                # C는 어셈블리 레이블을 밑줄 없이 부른다(sys_call_table 의 sys_fork)
                if n not in names:
                    if is_asm and n.startswith("_") and n.lstrip("_") in names:
                        n = n.lstrip("_")
                    elif not is_asm and "_" + n in names:
                        n = "_" + n
                if n in names:
                    refs[n].append((path, i))
    symbols = {}
    for n in names:
        defset = set(defs[n])
        symbols[n] = {
            "defs": [{"path": p, "line": l} for p, l in defs[n]],
            "refs": [{"path": p, "line": l} for p, l in refs[n] if (p, l) not in defset],
        }
    return symbols


def main():
    groups = {key: [] for key, _ in AREAS}
    texts = []                      # 교차 참조 스캔용 (path, text)
    for p in sorted(SRC.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(SRC).as_posix()
        parts = rel.split("/")
        key = None
        # 더 긴 경로 접두사가 먼저 매칭되어야 한다 (kernel/blk_drv → kernel 흡수 방지)
        for cand, _ in sorted(AREAS, key=lambda a: -len(a[0])):
            if cand != "include" and rel.startswith(cand + "/"):
                key = cand
                break
        if key is None:
            key = "include" if parts[0] == "include" else "tools"
        text = p.read_text(errors="replace")
        texts.append((rel, text))
        groups[key].append({
            "path": rel,
            "lines": len(text.splitlines()),
        })
    areas = [{"key": k, "label": lbl, "files": groups[k]}
             for k, lbl in AREAS if groups[k]]
    total = sum(len(a["files"]) for a in areas)
    symbols = scan_symbols(texts)
    out = {"count": total, "areas": areas, "symbols": symbols}
    (ROOT / "web/src-index.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"web/src-index.json — {total} files, {len(areas)} areas, {len(symbols)} symbols")


if __name__ == "__main__":
    main()

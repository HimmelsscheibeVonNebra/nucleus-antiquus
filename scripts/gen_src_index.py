#!/usr/bin/env python3
"""소스 분석 인덱스(web/src-index.json) 생성 — src/ 원본 트리를 영역별로 묶는다.

웹 실행기의 '분석' 메뉴와 코드 뷰어가 쓴다. 원천: Kernel.org 원본 src/.
출력은 생성물이라 .gitignore에 둔다(워크플로·로컬에서 재생성).
"""

import json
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


def main():
    groups = {key: [] for key, _ in AREAS}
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
        groups[key].append({
            "path": rel,
            "lines": len(p.read_bytes().splitlines()),
        })
    areas = [{"key": k, "label": lbl, "files": groups[k]}
             for k, lbl in AREAS if groups[k]]
    total = sum(len(a["files"]) for a in areas)
    (ROOT / "web/src-index.json").write_text(
        json.dumps({"count": total, "areas": areas}, ensure_ascii=False, indent=1) + "\n")
    print(f"web/src-index.json — {total} files, {len(areas)} areas")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""회차별 설명 데이터(web/sessions.json) 생성.

원천: materials/practice-plan.md의 27회차 편성표 + materials/slide-plans/*.md(T01~T20).
자동 추출: 제목·파트·PPTX 슬러그(편성표), 핵심 질문·학습 목표(계획 §1).
수기 지정: 오늘의 경로(path), 웹 미션(missions), 읽는 소스 대표(sources), 웹 노트(webnote).
미션 명령은 lab 루트 이미지 셸에서 동작하는 기본 명령만 사용한다(GDB·커널 수정은 QEMU 실습).
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANS = ROOT / "materials/slide-plans"
TABLE = ROOT / "materials/practice-plan.md"
TOTAL = 27

# 오늘의 경로 — 계획 §3의 구조도 흐름 (이론 회차 슬러그 기준)
PATHS = {
    "01-overview": "부트 섹터 → setup → head.s → main → 셸",
    "02-protected-mode": "논리 주소 → 선택자·GDT → 선형 주소",
    "03-boot-init": "ROM → bootsect → setup → head.s → main",
    "05-interrupts-syscall": "write() → int 0x80 → sys_call_table → sys_write → iret",
    "06-libc-errno": "라이브러리 래퍼 → int 0x80 → 커널 → 반환값 −1 → errno",
    "07-scheduling": "IRQ 0 타이머 → _timer_interrupt → do_timer → schedule → switch_to",
    "08-fork": "sys_fork → verify_area → copy_process → copy_mem → copy_page_tables",
    "10-paging": "논리 주소 → LDT → 선형 주소 → 페이지 디렉터리·테이블 → 물리 주소",
    "11-page-fault-cow": "쓰기 접근 → 페이지 폴트(CR2·오류 코드) → page_fault → do_no_page/do_wp_page → 새 페이지",
    "13-exec": "execve → do_execve → namei·bread → copy_strings → change_ldt → eip[0]·eip[3] → main()",
    "14-exit-wait": "exit → do_exit → ZOMBIE → waitpid 회수",
    "15-signal": "kill → signal 비트 → ret_from_sys_call → do_signal → 핸들러/기본/무시",
    "17-buffer-cache": "bread → getblk(히트/미스) → ll_rw_block → hd 인터럽트 → end_request → wake_up",
    "18-filesystem": "\"/etc/rc\" → namei → inode → 블록 번호 → buffer.c",
    "19-fd": "open → fd → filp/inode → dup2가 복제하는 것은 번호다",
    "21-pipe": "파이프 write → 버퍼 → 파이프 read → 깨우기",
    "22-tty": "키보드 IRQ 1 → keyboard_interrupt → read_q → copy_to_cooked → tty_read → read()",
    "23-session": "setsid → 세션·프로세스 그룹 → 제어 터미널 → SIGINT 전달",
    "25-capstone": "키보드 → sh → fork → exec(ls) → namei/inode → buffer → hd → console",
    "26-kernel-lab": "새 시스템 콜 번호 → sys_call_table 등록 → 커널 함수 → 재빌드 → 부팅 → 호출 확인",
}
LAB_PATHS = {
    "04-lab-a-boot": "프로젝트 A — bootsect·setup·head에 체크포인트 출력 추가 (projects/a-boot)",
    "09-lab-b-syscall": "프로젝트 B — 새 시스템 콜을 커널에 추가하고 사용자 프로그램이 부른다 (projects/b-syscall)",
    "12-lab-c-cow": "프로젝트 C — Copy-on-Write 복사·재사용을 계측한다 (projects/c-cow)",
    "16-lab-d-wait": "프로젝트 D — 자식 종료와 waitpid 회수를 추적한다 (projects/d-wait)",
    "20-lab-e-dup2": "프로젝트 E — dup2(fd,fd) 의미론을 고친다 (projects/e-dup2)",
    "24-lab-f-noctty": "프로젝트 F — O_NOCTTY가 실제로 동작하게 만든다 (projects/f-noctty)",
    "27-lab-g-budget": "프로젝트 G — 스케줄러 정책 A/B 실험과 시간 예산 (projects/g-budget)",
}

SOURCES = {
    "01-overview": ["boot/setup.s 191-193", "boot/head.s 135-144 · 198-218", "init/main.c 104-149 · 168-209"],
    "02-protected-mode": ["include/linux/head.h", "boot/head.s", "include/asm/system.h", "include/linux/sched.h"],
    "03-boot-init": ["boot/bootsect.s", "boot/setup.s", "boot/head.s", "init/main.c"],
    "05-interrupts-syscall": ["kernel/system_call.s", "kernel/asm.s", "kernel/traps.c", "include/unistd.h"],
    "06-libc-errno": ["lib/ (래퍼·errno)", "include/errno.h", "kernel/system_call.s"],
    "07-scheduling": ["include/linux/sched.h", "kernel/sched.c", "kernel/system_call.s 176-197"],
    "08-fork": ["kernel/fork.c", "kernel/system_call.s", "mm/memory.c"],
    "10-paging": ["mm/memory.c", "boot/head.s 198-218", "include/linux/sched.h"],
    "11-page-fault-cow": ["mm/page.s", "mm/memory.c"],
    "13-exec": ["fs/exec.c", "include/a.out.h"],
    "14-exit-wait": ["kernel/exit.c", "kernel/system_call.s"],
    "15-signal": ["kernel/signal.c", "include/signal.h", "kernel/system_call.s"],
    "17-buffer-cache": ["fs/buffer.c", "kernel/blk_drv/ll_rw_blk.c", "kernel/blk_drv/hd.c"],
    "18-filesystem": ["include/linux/fs.h", "fs/namei.c", "fs/inode.c", "fs/open.c"],
    "19-fd": ["fs/open.c · fcntl.c", "include/linux/fs.h (filp)", "kernel/fork.c (fd 복제)"],
    "21-pipe": ["fs/pipe.c", "fs/read_write.c", "kernel/fork.c"],
    "22-tty": ["kernel/chr_drv/keyboard.S", "kernel/chr_drv/tty_io.c", "kernel/chr_drv/console.c"],
    "23-session": ["kernel/system_call.s (setsid)", "kernel/chr_drv/tty_io.c", "include/unistd.h"],
    "25-capstone": ["01~23 인용 (전체 경로 복습)"],
    "26-kernel-lab": ["include/unistd.h", "include/linux/sys.h", "kernel/system_call.s", "kernel/sched.c"],
}

# 웹 미션 — lab 루트 이미지 셸에서 동작하는 기본 명령만
MISSIONS = {
    "01-overview": [("ls /", "ls /", "루트 디렉터리 — 셸(/bin/sh)이 보는 파일 시스템의 시작"),
                    ("echo boot-ok", "echo boot-ok", "셸 생존 확인 — 이 출력 자체가 콘솔 write()의 결과")],
    "02-protected-mode": [("cat /etc/rc", "cat /etc/rc", "부팅 직후 init이 실행한 스크립트"),
                          ("cd /etc", "cd /etc", "디렉터리 이동(셸 내장) — 커널 공간으로 들어가지 않는다")],
    "03-boot-init": [("cat /etc/rc", "cat /etc/rc", "main() 초기화 뒤 init이 /etc/rc를 실행한 흔적"),
                     ("ls /etc", "ls /etc", "초기화가 만들어 둔 설정 파일들")],
    "05-interrupts-syscall": [("echo int-0x80", "echo int-0x80", "한 줄 출력이 int 0x80 → sys_write → iret를 지나는 순간")],
    "06-libc-errno": [("cat /no-such-file", "cat /no-such-file", "실패 출력 — 래퍼가 errno를 확인해 사용자에게 알리는 경로"),
                      ("cd /no-such-dir", "cd /no-such-dir", "셸 내장도 같은 errno 체계를 쓴다")],
    "07-scheduling": [("date", "date", "시간이 맞는 이유 — 10ms 타이머 틱(jiffies)이 쌓였다"),
                      ("프롬프트 대기 관찰", "", "셸이 잠든 동안 task는 INTERRUPTIBLE 상태다")],
    "08-fork": [("sh", "sh", "셸 안의 셸 — fork()로 만든 자식"),
                ("exit", "exit", "안쪽 셸 종료 — 부모(바깥 셸)로 돌아간다")],
    "10-paging": [("cp /etc/rc /tmp/rc10", "cp /etc/rc /tmp/rc10", "새 파일 = 새 페이지 할당(get_free_page)"),
                  ("cat /tmp/rc10", "cat /tmp/rc10", "같은 주소가 다른 물리 페이지로 변환된 사례")],
    "11-page-fault-cow": [("cp /etc/rc /tmp/rc11", "cp /etc/rc /tmp/rc11", "일단 공유로 시작하는 복사"),
                          ("cat /tmp/rc11", "cat /tmp/rc11", "읽기만 하면 분리 없이 공유 페이지로 충분")],
    "13-exec": [("ls /bin", "ls /bin", "exec가 교체해 넣는 실행 이미지들"),
                ("sh 후 exit", "sh", "같은 PID로 /bin/sh가 다시 실행되는 체험")],
    "14-exit-wait": [("exit", "exit", "셸 종료 → ZOMBIE → init의 wait 회수 → 새 셸 fork(프롬프트 재등장)")],
    "15-signal": [("Ctrl-C 직접 누르기", "", "프롬프트에서 실행 중인 명령을 Ctrl-C로 끊는다 — tty_intr → SIGINT 경로")],
    "17-buffer-cache": [("cat /etc/rc 두 번", "cat /etc/rc; cat /etc/rc", "두 번째 읽기는 버퍼 캐시 히트 — 디스크에 다시 가지 않는다")],
    "18-filesystem": [("ls /etc", "ls /etc", "\"/etc\" 문자열 → namei → inode → 블록 번호의 결과"),
                      ("cat /etc/rc", "cat /etc/rc", "경로 탐색 → inode → bread의 최종 출력")],
    "19-fd": [("echo hi > /tmp/fd19", "echo hi > /tmp/fd19", "> 리다이렉션 = open(creat)으로 새 fd 받아 쓰기"),
              ("cat /tmp/fd19", "cat /tmp/fd19", "같은 파일을 다른 fd로 다시 열어 읽기")],
    "21-pipe": [("ls /etc | cat", "ls /etc | cat", "파이프 — 왼쪽 출력이 오른쪽 입력으로 (fd 1→파이프→fd 0)")],
    "22-tty": [("a 입력 + Enter", "a", "누른 글자가 IRQ 1 → read_q → 셸 read()로 오는 순간"),
               ("echo tty0", "echo tty0", "출력은 tty_write → con_write → 화면(console.c)")],
    "23-session": [("sh 안의 sh", "sh", "셸 안에 셸 — 프로세스 트리·그룹 관계 관찰"),
                   ("exit 두 번", "exit", "안쪽부터 종료 — 세션 리더(바깥 셸)는 남는다")],
    "25-capstone": [("ls /", "ls /", "한 줄 명령이 지나는 전체 경로 — 키보드→sh→fork→exec→inode→buffer→hd→console")],
    "26-kernel-lab": [("ls /bin", "ls /bin", "수정 전 기준선 확인 — 커널 재빌드는 QEMU 실습 환경(scripts/build.sh)")],
}
LAB_MISSIONS = {
    "04-lab-a-boot": [("재시작 관찰", "", "전원/재시작 버튼으로 bootsect→setup→head의 부팅 출력을 반복 관찰 — 프로젝트 A가 붙일 체크포인트 자리를 찾아보라")],
    "09-lab-b-syscall": [("echo syscall", "echo syscall", "사용자 프로그램이 시스템 콜을 부르는 모습(관찰) — 새 시스템 콜 등록은 QEMU 실습에서")],
    "12-lab-c-cow": [("cp /etc/rc /tmp/cow12", "cp /etc/rc /tmp/cow12", "복사 후 읽기·쓰기 관찰 — 계측 코드를 넣을 현장 확인"),
                     ("cat /tmp/cow12", "cat /tmp/cow12", "공유·분리가 눈에 보이지 않는 이유를 설명할 수 있으면 통과")],
    "16-lab-d-wait": [("sh 후 exit", "sh", "자식 종료를 기다리는 모습 — waitpid 추적 실습의 웹 예비 관찰")],
    "20-lab-e-dup2": [("echo dup2 > /tmp/d20", "echo dup2 > /tmp/d20", "리다이렉션이 dup2로 만들어지는 흐름의 재료"),
                      ("cat /tmp/d20", "cat /tmp/d20", "fd가 가리키던 것을 확인 — dup2가 복제하는 것은 무엇인가")],
    "24-lab-f-noctty": [("sh 안의 sh", "sh", "제어 터미널이 물리는 구조 관찰 — O_NOCTTY 실습의 웹 예비 관찰")],
    "27-lab-g-budget": [("date", "date", "타이머 틱 기반 스케줄러의 시간이 흐른다 — 정책 A/B 실험은 QEMU 실습에서")],
}

WEBNOTES = {
    "01-overview": "웹 실행기는 QEMU 실습(scripts/run.sh)과 동일한 이미지를 쓴다. 부팅 메시지가 bootsect→setup→head.s→main이 남긴 흔적이다.",
    "02-protected-mode": "브라우저의 모든 글자도 결국 주소 변환을 지난 결과다. GDB 관찰은 QEMU 실습에서.",
    "03-boot-init": "전원/재시작 버튼으로 부팅 단계를 몇 번이고 다시 볼 수 있다.",
    "05-interrupts-syscall": "화면의 모든 입출력이 인터럽트·시스템 콜 경로의 살아 있는 예시다.",
    "06-libc-errno": "명령이 실패할 때 화면에 찍히는 한 줄이 errno 체계의 종착점이다.",
    "07-scheduling": "프롬프트가 떠 있는 동안에도 jiffies는 계속 쌓이고 있다.",
    "08-fork": "sh 안에 sh를 띄우는 것이 웹에서 관찰하는 fork의 결과다.",
    "10-paging": "새 파일을 만들 때 페이지가 할당된다 — 웹에서는 파일 복사로 간접 체험.",
    "11-page-fault-cow": "읽기만 하는 공유는 분리 없이 유지된다 — 쓰기 폴트 순간은 QEMU+GDB 실습에서.",
    "13-exec": "sh를 다시 띄우는 것 = 같은 PID에서 프로그램 이미지 교체.",
    "14-exit-wait": "exit 후 프롬프트가 다시 뜨는 것 — init의 wait·재생성 루프가 살아 움직이는 증거.",
    "15-signal": "Ctrl-C 한 번이 이 회차의 주제다 — 키보드에서 SIGINT까지.",
    "17-buffer-cache": "같은 파일을 두 번 읽어 봐라 — 두 번째가 빠르게 느껴진다면 그것이 버퍼 캐시다.",
    "18-filesystem": "문자열 \"/etc/rc\"가 디스크 블록이 되는 최종 결과를 화면에서 확인한다.",
    "19-fd": "> 리다이렉션 하나가 open·fd·close의 전체 의미론을 보여준다.",
    "21-pipe": "한 줄 파이프라인이 fd·버퍼·깨우기를 모두 지난다.",
    "22-tty": "키를 누르는 그 순간이 이 회차의 주제다.",
    "23-session": "셸 안의 셸로 세션·프로세스 그룹 관계를 손으로 만들어 본다.",
    "25-capstone": "ls / 한 줄로 지금까지의 모든 경로가 한 화면에서 재생된다.",
    "26-kernel-lab": "웹 실행기는 읽기 전용(-snapshot과 동일). 커널 수정·재빌드는 QEMU 실습 환경에서.",
}
LAB_NOTES = {
    "04-lab-a-boot": "프로젝트 A(부팅 체크포인트)의 웹 예비 관찰 — 실제 코드 수정은 QEMU 실습 환경에서.",
    "09-lab-b-syscall": "프로젝트 B(새 시스템 콜) — 웹에서는 호출하는 쪽(사용자 프로그램)의 모습만 관찰.",
    "12-lab-c-cow": "프로젝트 C(CoW 계측) — 웹에서는 복사·읽기의 겉모습만. 계측 커널은 QEMU 실습.",
    "16-lab-d-wait": "프로젝트 D(waitpid 추적) — 웹에서는 자식 생성·종료의 겉모습만.",
    "20-lab-e-dup2": "프로젝트 E(dup2 의미론) — 리다이렉션 재료를 웹에서 만들어 본다.",
    "24-lab-f-noctty": "프로젝트 F(O_NOCTTY) — 제어 터미널 구조를 웹에서 관찰.",
    "27-lab-g-budget": "프로젝트 G(스케줄러 실험) — 웹 실행기는 읽기 전용. 실험은 QEMU 실습 환경에서.",
}


def parse_table():
    rows = []
    for raw in TABLE.read_text().splitlines():
        line = raw.replace("**", "")          # 실습 행의 굵게 서식 제거
        m = re.match(r"\|+\s*(\d{2})\s*\|+\s*([A-G])\s*\|+\s*(T\d{2}|프로젝트 실습)\s*\|+\s*(.+?)\s*\|+\s*\[(.+?)\]", line)
        if m:
            no, part, src, title, slug_link = m.groups()
            slug = slug_link.split("]")[0].strip()
            rows.append((no, part, src, title, slug))
    return rows


def parse_plan(tno):
    n = int(tno[1:])
    matches = sorted(PLANS.glob(f"{n:02d}-*.md"))
    if not matches:
        return "", []
    text = matches[0].read_text()
    q = (re.search(r"핵심 질문\*\*[^:\n]*:\s*(.+)", text)
         or re.search(r"핵심 질문:\s*(.+)", text))
    # 백틱은 그대로 둔다 — app.js의 md()가 <code>로 렌더링한다.
    question = q.group(1).strip().strip("*").strip() if q else ""
    if not question:
        # 재편성판 계획 형식: "**핵심 질문** (원문 그대로, …)" 다음 첫 비어 있지 않은 줄
        m = re.search(r"핵심 질문\*\*[^\n]*\n+([^\n]+)", text)
        if m:
            line = m.group(1).strip()
            if line and not line.startswith(("|", "#", "-")):
                question = line.strip("*").strip()
    sec1 = text.split("## 1.")[1].split("## 2.")[0] if "## 1." in text else ""
    goals = [m.group(1).strip() for m in re.finditer(r"^\s*\d+\.\s+(.+)$", sec1, re.M)]
    goals = [g for g in goals if len(g) > 8][:4]
    return question, goals


def main():
    out = []
    for no, part, src, title, slug in parse_table():
        is_lab = src == "프로젝트 실습"
        if is_lab:
            entry = {
                "no": no, "slug": slug, "short": f"{part}부 실습", "part": f"{part}",
                "title": title, "question": "이 실습의 완료 조건을 웹 실행기로 어떻게 예비 관찰할까?",
                "goals": [], "path": LAB_PATHS[slug], "sources": [],
                "missions": [{"label": l, "cmd": c, "note": n} for l, c, n in LAB_MISSIONS[slug]],
                "webnote": LAB_NOTES[slug], "total": TOTAL,
            }
        else:
            question, goals = parse_plan(src)
            entry = {
                "no": no, "slug": slug, "short": title.split(":")[0].split("과")[0][:10],
                "part": f"{part}", "title": title, "question": question, "goals": goals,
                "path": PATHS.get(slug, ""), "sources": SOURCES.get(slug, []),
                "missions": [{"label": l, "cmd": c, "note": n} for l, c, n in MISSIONS.get(slug, [])],
                "webnote": WEBNOTES.get(slug, ""), "total": TOTAL,
            }
        out.append(entry)
    assert len(out) == TOTAL, f"편성표 파싱 {len(out)}행 ≠ {TOTAL}"
    (ROOT / "web/sessions.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"web/sessions.json — {len(out)} sessions")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""11회차 덱 — 종료와 대기 (output/11-exit-wait.pptx)

계획: materials/slide-plans/11-exit-wait.md + 00-additions.md (보강 2장 · §3 앞부분 명세 ·
§4 상태 변화도 2종·비트 그림 명세 · §5 캡처 6종 · §6 이해 확인 · §8 오해 금지).
옛 10회차(make_10_exit_signal.py)의 종료·대기 부분을 재구성·확장했다(그 파일은 읽기만).
유형→단계: 배경→S_BG · 코드→S_CODE · 상태도→S_STATE · 비교→S_CMP ·
시연/캡처→S_DEMO · 정답→S_ANS · 확인→S_QUIZ · 정리→S_WRAP.
신규 캡처 미확보 — materials/11-exit-wait/captures/ 확보 전까지 placeholder_output,
기존 캡처(01·06회차)는 '기존 기록' 라벨로 게시.

코드 패널은 로컬 src_panel()을 쓴다: deckkit.code_lines()가 '!'를 as86 주석으로
보고 C 파일의 `if (!p)` 등을 잘라 버리기 때문(deckkit 불변 — 보고만 함).
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A

SESSION = dict(
    no="11", total=50, slug="11-exit-wait",
    part_no="D", part="«프로그램의 일생»",
    title="11. 종료와 대기",
    question="자식이 죽으면 부모는 어떻게 아는가?",
    done=10,
    today_line="자원은 스스로 반납하고 껍데기는 부모가 거둔다 — exit·wait",
    next_lines=[
        "10 → 11   exec로 새 프로그램이 첫 명령부터 실행됐다 → 그 프로그램이 끝나면 부모는 어떻게 아는가 — 셸의 fork → exec → ? 빈칸",
        "11 → 12   오늘 SIGCHLD는 비트 하나(0x10000)였다 → 핸들러를 등록하면 그 비트는 누가, 어느 스택에서, 언제 함수 호출로 바뀌는가",
        "경계 — 시그널 처분·핸들러는 12회차 · 세션·SIGHUP(kill_session) 상세는 18회차 · sys_close의 뒤편은 15·16회차",
    ],
    road_note=("10단계 전부를 밟는다 — 상태도 19(자식)·25(부모) · 비교 17·21·24·26·30 · "
               "시연 36–42 · 정답 43 · 확인 46–47 · 정리 44·45·48. "
               "앞의 로드맵·구조도(03·04장)가 원 '20회차 지도' 슬라이드를 대신한다."),
    STRUCT=dict(
        teal=["proc", "lib", "main"],
        today=[("kernel/exit.c", "do_exit · sys_waitpid · release"),
               ("lib/_exit.c · wait.c", "_exit · waitpid 래퍼"),
               ("include/sys/wait.h", "WNOHANG · W* 매크로")],
        flow="_exit → sys_exit → do_exit → ZOMBIE·tell_father · waitpid → sys_waitpid → release",
        up="↑ 자식 pid · *stat_addr",
        user="sh · init — fork → exec → waitpid",
    ),
)

CHECKS = dict(
    captions={
        5: "src/init/main.c:189-205",
        8: "src/lib/_exit.c:10-13",
        9: "src/kernel/sched.c:53-56",
        10: "src/include/linux/sched.h:87-102",
        12: "src/kernel/exit.c:102-107",
        13: "src/kernel/exit.c:108-114",
        14: "src/kernel/exit.c:115-123",
        15: "src/kernel/exit.c:124-129",
        16: "src/kernel/exit.c:130-135",
        18: "src/kernel/exit.c:83-100",
        20: "src/kernel/exit.c:142-154",
        22: "src/kernel/exit.c:171-178",
        23: "src/kernel/exit.c:184-194",
        25: "src/kernel/sched.c:111-120",
        26: "src/kernel/signal.c:96-101",
        28: "src/include/sys/wait.h:6-18",
        31: "src/init/main.c:202-207",
        32: "src/kernel/sched.c:37-44",
        33: "src/kernel/sched.c:353-356",
        34: "src/kernel/sys.c:156-166",
    },
    required=[
        "TASK_ZOMBIE", "tell_father", "sys_waitpid", "release", "do_exit",
        "sys_exit", "(error_code&0xff)<<8", "1<<(SIGCHLD-1)", "0x10000",
        "WNOHANG", "WUNTRACED", "-ECHILD", "-EINTR", "TASK_INTERRUPTIBLE",
        "WIFEXITED", "WIFSIGNALED", "WTERMSIG", "WEXITSTATUS", "WIFSTOPPED",
        "cutime", "cstime", "kill_session", "father = 1", "show_stat",
        "child %d died with code %04x", "1<<(signr-1)", "#if 0", "좀비", "고아",
        "verify_area", "NR_TASKS", "goto repeat", "sys_getppid", "sys_times",
        "TASK_STOPPED", "기존 기록", "fflush", "stdio", "_exit(127)",
    ],
    prereq=[
        ("fork", "src/init/main.c:189-205"),
        ("task_struct", "src/kernel/exit.c:102-107"),
        ("TASK_ZOMBIE", "src/kernel/exit.c:142-154"),
        ("sys_exit", "src/include/sys/wait.h:6-18"),
        ("tell_father", "src/kernel/sched.c:111-120"),
    ],
    structure_nodes=["system_call.s", "exit.c", "wait.h", "main.c", "lib/"],
    capture_slides=[37, 39, 41],
)

CAP01 = K.ROOT / "materials/01-overview/captures/03-shell-commands.png"
CAP06 = K.ROOT / "materials/06-scheduling/captures/21-task-state-counter.png"
CODE_BG = 0x071A24


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈한다.
    ASCII 단어(식별자·파일명 등) 중간에서는 끊지 않는다."""
    out, line, w = [], "", 0.0
    for ch in text:
        if ch == "\n":
            out.append(line)
            line, w = "", 0.0
            continue
        cw = K.text_width(ch, size)
        if w + cw > width and line:
            brk = line.rfind(" ")
            if ch != " " and brk > 0 and line[brk + 1:] == line[brk + 1:].lstrip(" "):
                nxt = line[brk + 1:] + ch
                out.append(line[:brk].rstrip())
                line, w = nxt, K.text_width(nxt, size)
            else:
                out.append(line)
                line, w = ch, cw
        else:
            line += ch
            w += cw
    out.append(line)
    return "\n".join(out)


def para(d, p, x, y, w, h, text, size=16, color=K.PAPER, bold=False):
    """줄바꿈 후 높이가 넘치면 글자 크기를 줄인다."""
    while size > 10:
        wrapped = wrap_kr(text, w * 0.97, size)
        if wrapped.count("\n") + 1 <= h / (size * 35.3 * 1.25):
            break
        size -= 1
    d.text(p, x, y, w, h, wrap_kr(text, w * 0.97, size), size, color, bold)


LINE_H = 46   # 1/100 mm per pt — DejaVu Sans Mono 실측 줄 간격(약 1.3배) 기준

BLOCK_CONT = re.compile(r"^\s*\*(\s|/|$)")


def src_lines(path, start, end, limit):
    lines = (K.ROOT / path).read_text(errors="replace").splitlines()
    markers = ("!",) if path.startswith("src/boot/") else ("/*", "//")
    shown = []
    for i in range(start, end + 1):
        line = lines[i - 1].expandtabs(4)
        for m in markers:
            line = line.split(m, 1)[0]
        if BLOCK_CONT.match(line):
            line = ""
        entry = f"{i:3}  {line}".rstrip()
        if len(entry) > limit:
            entry = entry[:limit - 2].rstrip() + " …"
        shown.append(entry)
    return shown


def src_panel(d, p, path, start, end, x, y, w, h, size=13, caption_extra=""):
    """src/ 원본 줄 범위 패널 — 캡션 'src/<파일>:<시작>-<끝>', 높이·폭에 맞춰 글자 축소."""
    n = end - start + 1
    while size > 7:
        limit = int((w - 700) / (size * 21.5))
        longest = max(len(f"{i:3}  " + ((K.ROOT / path).read_text(errors="replace")
                                         .splitlines()[i - 1].expandtabs(4)
                                         .split("/*", 1)[0]).rstrip())
                      for i in range(start, end + 1))
        if 1150 + n * size * LINE_H + 250 <= h and longest <= limit:
            break
        size -= 1
    limit = int((w - 700) / (size * 21.5))
    shown = src_lines(path, start, end, limit)
    d.shape(p, x, y, w, h, CODE_BG)
    caption = f"{path}:{start}-{end}  / 인라인 주석 생략"
    if caption_extra:
        caption += f"  ·  {caption_extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1300, "\n".join(shown), size,
           K.PAPER, mono=True)


def pane(d, p, x, y, w, h, caption, body, size=12, cap=K.TEAL):
    d.shape(p, x, y, w, h, CODE_BG)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1150, w - 700, h - 1300, body, size, K.PAPER,
           mono=True)


def auto_pane(d, p, x, y, w, h, caption, text, start=12, cap=K.TEAL):
    lines = text.split("\n")

    def fits(s):
        return (1150 + len(lines) * s * LINE_H + 250 <= h
                and max(len(l) for l in lines) * s * 21.5 <= (w - 700))
    size = start
    while size > 8 and not fits(size):
        size -= 1
    pane(d, p, x, y, w, h, caption, text, size, cap)


def nbox(d, p, x, y, w, h, l1, l2=None, fill=K.PAPER, c1=K.INK, c2=None,
         edge=None, s1=15, s2=11):
    if fill is None:
        d.outline(p, x, y, w, h, edge or K.MUTED, 90)
    else:
        d.shape(p, x, y, w, h, fill)
        if edge:
            d.outline(p, x, y, w, h, edge, 160)
    c2v = c1 if c2 is None else c2
    s1v = K.fit_size(l1, s1, w - 500, min_size=9)
    ty = y + 220 if l2 else y + (h - 700) // 2
    d.text(p, x + 250, ty, w - 500, 750, l1, s1v, c1, True)
    if l2:
        longest = max(l2.split("\n"), key=len)
        d.text(p, x + 250, ty + 820, w - 500, h - (ty - y) - 900, l2,
               K.fit_size(longest, s2, w - 500, min_size=9), c2v)


def badge(d, p, x, y, w, text, fill=K.ORANGE, h=700, size=13):
    d.shape(p, x, y, w, h, fill)
    d.text(p, x + 150, y + (h - 520) // 2, w - 300, 520, text,
           K.fit_size(text, size, w - 300, min_size=9), K.INK, True)


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 320, w - 500, 500, tag,
           K.fit_size(tag, 15, w - 500, min_size=10), tag_color, True)
    para(d, p, x + 250, y + 950, w - 500, h - 1100, body, size, K.PAPER)


def qrow(d, p, x, y, w, h, tag, body, tag_color, size=14, tag_w=2200):
    """태그를 왼쪽 칸에 두는 가로형 상자 — 본문 줄 수를 더 확보한다."""
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, 130, h, tag_color)
    d.text(p, x + 380, y + 280, tag_w - 400, 700, tag, 18, tag_color, True)
    para(d, p, x + tag_w, y + 250, w - tag_w - 300, h - 400, body, size, K.PAPER)


def arrow(d, p, x, y, glyph="→", size=20, color=K.TEAL, w=700, h=700):
    d.text(p, x, y, w, h, glyph, size, color, True)


def capture_note(d, p, x, y, w, text):
    d.text(p, x, y, w, 600, text, K.fit_size(text, 11, w, min_size=9), K.MUTED)


# ── 본문 05–48 ────────────────────────────────────────────────
def populate(d):
    # ── 배경 05 ───────────────────────────────────────────────
    # 05 10회차 복습: 셸의 3단계
    p = d.slide("10회차 복습: 셸이 명령을 실행하는 3단계", K.S_BG,
                "init/main.c:189-205 — init도 같은 패턴(fork → execve(\"/bin/sh\") → wait 루프) · "
                "우측 캡처: 01회차 기존 기록(lab/ 빌드 · QEMU i386 · 수정 없음 · 2026-11-13)")
    src_panel(d, p, "src/init/main.c", 189, 205, 1100, 4300, 15600, 10300,
              caption_extra="init — 로그인 셸 fork → wait 루프")
    steps3 = [("① fork()", "자기 복제\n07회차", K.TEAL),
              ("② execve()", "프로그램 교체\n10회차", K.TEAL),
              ("③ ? — 오늘", "끝남을 아는 법", None)]
    for i, (t, sub, fill) in enumerate(steps3):
        x = 17300 + i * 5250
        if fill is None:
            nbox(d, p, x, 4300, 4800, 2400, t, sub, None, K.ORANGE, K.ORANGE, K.ORANGE, 16, 12)
        else:
            nbox(d, p, x, 4300, 4800, 2400, t, sub, fill, s1=16, s2=12)
        if i < 2:
            arrow(d, p, x + 4820, 5050, ">", 20, K.ORANGE if i == 1 else K.TEAL, 450)
    d.picture(p, str(CAP01), 17300, 7900, 15300, 4500, tag="기존 기록")
    capture_note(d, p, 17300, 12550, 15300,
                 "01회차 캡처 03-shell-commands.png — ls가 끝난 뒤에야 [/etc]# 프롬프트가 다시 나온다")
    para(d, p, 17300, 13150, 15300, 1400,
         "셸은 자식이 끝날 때까지 프롬프트를 내지 않는다 — 그 기다림이 waitpid, 오늘 주제다.",
         13, K.TEAL, True)
    d.banner(p, "fork(07) → exec(10) → exit·wait(11): 파트 D «프로그램의 일생»의 마지막 빈칸",
             14800, 18)

    # ── 사용자 예제·라이브러리 06–08 ───────────────────────────
    # 06 사용자 예제 1
    p = d.slide("사용자 예제 1: fork·exit·waitpid", K.S_CODE,
                "수업용 lab 추가 프로그램(원본 src 아님, 위치 제안 lab/userprog/11-ex1.c) · "
                "기대 출력은 코드 추론 — 시연 C(40–41장)에서 확인")
    auto_pane(d, p, 1100, 4300, 17500, 10300,
              "ex1.c — 수업용 예제 (원본 src 아님)",
              "#include <stdio.h>\n"
              "#include <unistd.h>\n"
              "#include <sys/wait.h>\n"
              "\n"
              "int main(void)\n"
              "{\n"
              "    int pid, r, st;\n"
              "\n"
              "    if ((pid = fork()) == 0)\n"
              "        exit(3);                 /* 자식: 곧바로 종료 */\n"
              "    r = waitpid(pid, &st, 0);    /* 부모: 기다림 */\n"
              "    printf(\"r=%d st=%04x\\n\", r, st);\n"
              "    printf(\"low=%d high=%d\\n\",\n"
              "           st & 0xff, (st >> 8) & 0xff);\n"
              "    return 0;\n"
              "}", start=13)
    d.example_tag(p, "예제 · 기대 출력은 코드 추론")
    auto_pane(d, p, 19200, 5500, 13400, 3300,
              "기대 출력 — 코드 추론 (실측 아님)",
              "r=<자식 pid> st=0300\n"
              "low=0 high=3", start=14)
    para(d, p, 19200, 9100, 13400, 5500,
         "오늘 따라갈 두 쌍\n"
         "· exit(3) → sys_exit → do_exit (07–16장)\n"
         "· waitpid() → sys_waitpid → release (20–25장)\n\n"
         "WIFEXITED를 쓰지 않는 이유: 0.11 헤더의 WIFEXITED는 괄호가 맞지 않아"
         "(wait.h:13) 그대로 쓰면 컴파일되지 않는다(28장). 대신 비트 연산을 직접 쓴다.", 14)
    d.banner(p, "st=0300 — 3이 왜 상위 바이트에 있는가? 답은 sys_exit의 <<8 (16장)", 14800, 18)

    # 07 예제의 호출 지도
    p = d.slide("예제의 호출 지도: 사용자에서 커널까지 두 줄", K.S_CODE,
                "lib/_exit.c:10-13 · lib/wait.c:11 · include/unistd.h:61, 67, 172-183 · "
                "include/linux/sys.h:74-75 · kernel/exit.c:137-142 — 04·05회차 진입 경로 복습")
    w, gap = 4700, 660
    rows = [
        ("exit 경로", [("exit(3)", "게스트 libc\n버퍼 정리 후 _exit"),
                     ("_exit(3)", "lib/_exit.c:10-13"),
                     ("int $0x80", "EAX=1 · EBX=3"),
                     ("sys_call_table[1]", "sys.h:74"),
                     ("sys_exit", "exit.c:137-140"),
                     ("do_exit(0x300)", "exit.c:102 — 돌아오지 않음")]),
        ("waitpid 경로", [("waitpid(pid,&st,0)", "사용자 예제"),
                        ("_syscall3", "lib/wait.c:11\nunistd.h:172-183"),
                        ("int $0x80", "EAX=7 · EBX=pid\nECX=&st · EDX=0"),
                        ("sys_call_table[7]", "sys.h:75"),
                        ("sys_waitpid", "exit.c:142"),
                        ("반환", "pid ≥ 0 그대로\n음수면 errno · -1")]),
    ]
    for r, (label, items) in enumerate(rows):
        y = 4700 + r * 3300
        d.text(p, 1100, y - 550, 9000, 500, label, 13, K.TEAL, True)
        for i, (t, sub) in enumerate(items):
            x = 1100 + i * (w + gap)
            last = i == len(items) - 1
            nbox(d, p, x, y, w, 2300, t, sub,
                 K.ORANGE if (last and r == 0) else (K.TEAL if last else K.PAPER),
                 s1=14, s2=11)
            if not last:
                arrow(d, p, x + w + 40, y + 750, "→", 18)
    src_panel(d, p, "src/include/linux/sys.h", 74, 75, 1100, 11300, 17000, 3300,
              size=11, caption_extra="번호 1 = sys_exit · 7 = sys_waitpid")
    para(d, p, 18800, 11300, 13800, 3300,
         "_exit에는 반환값을 검사하는 코드가 없다 — 돌아오지 않기 때문이다. "
         "do_exit는 마지막에 schedule()을 부르고, ZOMBIE는 다시 선택되지 않는다(16장). "
         "volatile void 선언이 그 표시다.", 14)

    # 08 라이브러리 쪽 코드
    p = d.slide("라이브러리 쪽 코드: _exit 한 줄, wait = waitpid(-1,…,0)", K.S_CODE,
                "lib/_exit.c:10-13 · lib/wait.c:11-16 · include/unistd.h:61, 67(__NR_exit=1, __NR_waitpid=7) · "
                "172-183(_syscall3, 05회차 복습)")
    src_panel(d, p, "src/lib/_exit.c", 10, 13, 1100, 4400, 15200, 3700,
              caption_extra="인라인 어셈블리 한 줄")
    src_panel(d, p, "src/lib/wait.c", 11, 16, 1100, 8400, 15200, 4300,
              caption_extra="wait()는 pid=-1, options=0")
    src_panel(d, p, "src/include/unistd.h", 172, 183, 16900, 4400, 15700, 7400,
              caption_extra="_syscall3 — 음수면 errno")
    para(d, p, 1100, 12900, 15200, 1800,
         "\"a\"(__NR_exit)=EAX 1, \"b\"(exit_code)=EBX — 출력 제약이 없다. "
         "되돌아올 값이 없으니까.", 14)
    para(d, p, 16900, 12000, 15700, 2700,
         "커널이 -ECHILD(-10)를 돌려주면 179행 검사에 걸려 errno=10, 반환 -1. "
         "-EINTR(-4)도 같은 길이다(23장).", 14)
    d.banner(p, "exit 쪽은 일방통행, waitpid 쪽은 왕복 — 번호 1과 7이 오늘의 두 입구", 14800, 18)

    # ── 배경 09–11 ─────────────────────────────────────────────
    # 09 왜 종료는 두 단계인가
    p = d.slide("왜 종료는 두 단계인가 — 자원 반납과 껍데기 수거", K.S_BG,
                "kernel/sched.c:53-56(union task_union, 06회차) · kernel/fork.c:77(get_free_page 한 장) · "
                "kernel/exit.c:19-33·102-135 — 첫 등장 용어: 좀비·수거(§7)")
    para(d, p, 1100, 4300, 31500, 1300,
         "태스크의 커널 스택은 자기 task_struct와 같은 4KB 페이지에 있다. do_exit는 바로 그 스택 위에서 "
         "실행되므로, 그 페이지를 스스로 해제하면서 실행을 계속할 수 없다.", 16)
    # 페이지 그림
    d.outline(p, 1100, 5900, 6800, 8600, K.PAPER, 90)
    d.text(p, 1300, 6000, 6400, 500, "한 페이지 4096 B", 12, K.TEAL, True)
    d.shape(p, 1300, 6600, 6400, 2400, 0x203D4B)
    d.text(p, 1500, 6750, 6000, 1000, "커널 스택\n↓ 위에서 아래로 자람", 13, K.PAPER, True)
    badge(d, p, 1300, 9100, 6400, "do_exit 실행 중 (esp)", K.ORANGE, 700, 12)
    d.text(p, 1500, 9900, 6000, 900, "⋮ 빈 공간", 13, K.MUTED)
    d.shape(p, 1300, 11000, 6400, 3300, K.TEAL)
    d.text(p, 1500, 11150, 6000, 3000,
           "task_struct\nstate · exit_code\npid · father\nutime · stime", 13, K.INK, True)
    nbox(d, p, 8400, 5900, 12200, 2600, "1단계 — 자원 반납 (스스로)",
         "do_exit (exit.c:102-133)\n페이지 테이블 · fd · inode · tty 반납 → ZOMBIE",
         K.TEAL, s1=16, s2=12)
    arrow(d, p, 14000, 8600, "↓", 22, K.ORANGE)
    nbox(d, p, 8400, 9400, 12200, 2600, "2단계 — 껍데기 수거 (남이)",
         "부모의 sys_waitpid → release (exit.c:176, 19-33)\ntask[i]=NULL · free_page(task_struct)",
         K.ORANGE, s1=16, s2=12)
    para(d, p, 8400, 12300, 12200, 2300,
         "남은 껍데기 = 좀비. 부모가 읽을 exit_code·utime·stime이 그 안에 있으므로 "
         "껍데기는 정보 보관소이기도 하다.", 14)
    src_panel(d, p, "src/kernel/sched.c", 53, 56, 21100, 5900, 11500, 3500,
              caption_extra="스택 = 같은 페이지")
    qbox(d, p, 21100, 9700, 11500, 4900, "좀비 (TASK_ZOMBIE = 3)",
         "자원은 반납했지만 task[] 슬롯·task_struct 페이지·exit_code를 가진 채 "
         "부모의 wait를 기다리는 상태. 버그가 아니라 설계다.", K.ORANGE, 14)
    d.banner(p, "반납과 수거를 나누면 ZOMBIE는 필연이 된다 — 19장 상태 변화도의 틀", 14800, 18)

    # 10 task_struct 오늘 필드
    p = d.slide("task_struct에서 오늘 쓰는 필드", K.S_CODE,
                "include/linux/sched.h:19-23(상태 5종) · 87-102(오늘 필드) · 83 signal은 비트 하나만(12회차) — "
                "구조체 전체 모양은 06회차")
    src_panel(d, p, "src/include/linux/sched.h", 19, 23, 1100, 4400, 11000, 3900,
              caption_extra="상태 5종")
    src_panel(d, p, "src/include/linux/sched.h", 87, 102, 12500, 4400, 11600, 10200,
              caption_extra="오늘 필드")
    d.text(p, 1100, 8550, 11000, 500, "오늘 색칠하는 필드", 13, K.TEAL, True)
    chips = ["state", "exit_code", "pid · father", "pgrp · session",
             "leader · tty", "utime · stime", "cutime · cstime",
             "pwd · root", "executable", "filp[NR_OPEN]"]
    for i, f in enumerate(chips):
        nbox(d, p, 1100 + (i % 2) * 5600, 9150 + (i // 2) * 1080, 5400, 950, f,
             None, K.TEAL, s1=13)
    para(d, p, 24500, 4400, 8100, 10200,
         "state — RUNNING → ZOMBIE (16·19장)\n"
         "exit_code — 부모에게 넘길 정수 (26–30장)\n"
         "pid · father — waitpid 탐색 조건 (20장), 고아 입양 father=1 (13장)\n"
         "pgrp — pid 0 · < -1 갈래 (21장)\n"
         "session · leader · tty — kill_session (15장)\n"
         "utime … cstime — times() (34장)\n"
         "pwd · root · executable · filp[] — 반납 대상 (14장)\n\n"
         "signal(83) — 오늘은 SIGCHLD 비트 하나 0x10000만 쓴다.", 13)

    # 11 호출 순서도
    p = d.slide("호출 순서도: sys_exit에서 schedule까지", K.S_BG,
                "kernel/exit.c:102-140 — 상태 변화도가 아니라 함수 호출 순서다 · "
                "12–16장이 이 순서대로 코드를 읽는다")
    steps = [
        ("sys_exit", "137-140", "(error_code&0xff)<<8"),
        ("do_exit", "102", "여기부터 — 아직 state=0"),
        ("free_page_tables ×2", "106-107", "코드·데이터 세그먼트 (12장)"),
        ("자식 father = 1", "108-114", "ZOMBIE 자식이면 init에 SIGCHLD (13장)"),
        ("sys_close ×NR_OPEN", "115-117", "열린 fd 전부 (14장)"),
        ("iput ×3", "118-123", "pwd · root · executable (14장)"),
        ("tty pgrp · 수학", "124-127", "리더면 tty pgrp=0 (15장)"),
        ("kill_session", "128-129", "리더면 세션 전체 SIGHUP (15장)"),
        ("state=ZOMBIE · exit_code", "130-131", "여기서부터 좀비 (16장)"),
        ("tell_father", "132", "부모의 SIGCHLD 비트 (18장)"),
        ("schedule", "133", "돌아오지 않는다"),
    ]
    for i, (name, ref, note) in enumerate(steps):
        y = 4300 + i * 900
        d.text(p, 1100, y + 120, 800, 600, f"{i + 1:02d}", 14, K.TEAL, True)
        hot = i in (8, 9)
        nbox(d, p, 1950, y, 8800, 780, name, None,
             K.ORANGE if hot else K.PAPER, s1=14)
        d.text(p, 10950, y + 190, 3400, 500, "exit.c:" + ref, 11, K.MUTED)
        d.text(p, 14400, y + 190, 7900, 600, note, 12, K.ORANGE if hot else K.PAPER)
    para(d, p, 22600, 4400, 10000, 9800,
         "읽기 로드맵\n\n"
         "12 주소 공간 반납\n13 고아 입양\n14 파일·inode\n15 tty·수학·세션\n"
         "16 좀비가 되고 알린다\n17 비교: 반납하는 것 / 안 하는 것\n"
         "18 tell_father · release\n19 상태 변화도\n\n"
         "134행 return (-1)은 'just to suppress warnings' — 도달하지 않는다.", 14)

    # ── do_exit 코드 12–16 ────────────────────────────────────
    # 12 주소 공간 반납
    p = d.slide("코드 1: 주소 공간 반납 — free_page_tables 두 번", K.S_CODE,
                "kernel/exit.c:102-107 · mm/memory.c:105-131(free_page_tables) · 89-99(free_page: mem_map 감소) — "
                "08회차 LDT·09회차 COW와 연결")
    src_panel(d, p, "src/kernel/exit.c", 102, 107, 1100, 4400, 19700, 5000,
              caption_extra="do_exit 진입 — 사용자 주소 공간부터")
    nbox(d, p, 1100, 9700, 6300, 2700, "ldt[1] — 코드",
         "선택자 0x0f\nget_base → 선형 시작\nget_limit(0x0f) → 길이", K.TEAL, s1=14, s2=11)
    nbox(d, p, 7800, 9700, 6300, 2700, "ldt[2] — 데이터·스택",
         "선택자 0x17\nget_base → 선형 시작\nget_limit(0x17) → 길이", K.TEAL, s1=14, s2=11)
    nbox(d, p, 14500, 9700, 6300, 2700, "free_page_tables",
         "페이지 테이블 + 물리 페이지\n해제 (memory.c:105-131)", K.PAPER, s1=14, s2=11)
    para(d, p, 1100, 12600, 19700, 2000,
         "09회차 COW로 부모와 공유하던 페이지는 free_page가 mem_map 참조 수만 줄인다"
         "(memory.c:96) — 부모의 메모리는 멀쩡하다.", 14)
    para(d, p, 21600, 4400, 11000, 10200,
         "106 — 코드 세그먼트 영역\n107 — 데이터·스택 영역\n\n"
         "0.11에서 두 세그먼트는 같은 64MB 선형 구간을 가리키므로(08회차) "
         "두 번째 호출은 이미 비워진 구간을 다시 훑는다.\n\n"
         "이 직후부터 사용자 공간은 없다. 남은 실행은 전부 커널 스택 — "
         "같은 task_struct 페이지 — 위에서 이뤄진다.", 14)
    d.banner(p, "가장 큰 자원(메모리)부터 반납 — 그래도 실행은 계속된다: 커널 스택은 사용자 공간이 아니다",
             14800, 17)

    # 13 고아 입양
    p = d.slide("코드 2: 고아 입양 — 내 자식의 father를 1로", K.S_CODE,
                "kernel/exit.c:108-114 — 112행 주석 'assumption task[1] is always init'(패널에선 생략) · "
                "첫 등장 용어: 고아·입양(§7)")
    src_panel(d, p, "src/kernel/exit.c", 108, 114, 1100, 4400, 19700, 5600,
              caption_extra="NR_TASKS 전체 훑기")
    para(d, p, 21600, 4400, 11000, 7000,
         "109 — 내가 부모인 태스크 전부\n"
         "110 — father = 1: init(pid 1)이 새 부모\n"
         "111-113 — 그 자식이 이미 ZOMBIE면 send_sig(SIGCHLD, task[1], 1)로 "
         "init의 비트를 켠다 — 지금 거둘 것이 있다고 알림\n\n"
         "살아 있는 자식은 나중에 자기가 죽을 때 tell_father(1)로 init에 직접 알린다(132).", 14)
    nbox(d, p, 1100, 10600, 6800, 1500, "죽는 프로세스", "do_exit 진행 중", K.PAPER, s1=14, s2=11)
    arrow(d, p, 8050, 10950, "→", 20, K.MUTED)
    nbox(d, p, 8900, 10600, 6800, 1500, "자식 (ZOMBIE)", "father = 죽는 pid",
         None, K.ORANGE, K.ORANGE, K.ORANGE, 14, 11)
    arrow(d, p, 15850, 10950, "→", 20, K.ORANGE)
    nbox(d, p, 16700, 10600, 6800, 1500, "father = 1", "init = task[1]",
         K.ORANGE, s1=14, s2=11)
    arrow(d, p, 23650, 10950, "+", 20)
    nbox(d, p, 24500, 10600, 8100, 1500, "init->signal |= 0x10000",
         "send_sig(SIGCHLD, task[1], 1)", K.TEAL, s1=13, s2=11)
    para(d, p, 1100, 12400, 31500, 2200,
         "init의 wait(&i)는 pid=-1 갈래라(init/main.c:187, 203) 입양된 아이도 거둔다 — "
         "33장 사용자 예제 3에서 getppid()가 1로 바뀌는 것을 본다.", 14)
    d.banner(p, "부모가 먼저 죽어도 좀비는 버려지지 않는다 — init(task[1])이 항상 거둔다", 14800, 18)

    # 14 파일과 inode
    p = d.slide("코드 3: 파일과 inode — sys_close와 iput", K.S_CODE,
                "kernel/exit.c:115-123 — sys_close는 15회차(f_count), iput은 14회차(i_count) · "
                "파이프 쓰기 끝 닫힘 → 읽는 쪽 EOF는 16회차")
    src_panel(d, p, "src/kernel/exit.c", 115, 123, 1100, 4400, 19700, 6400,
              caption_extra="열린 fd 전부 · inode 세 개")
    chips = [("filp[0..19]", "sys_close(i) — NR_OPEN=20"),
             ("pwd", "iput → NULL"), ("root", "iput → NULL"),
             ("executable", "iput → NULL (10회차 exec)")]
    for i, (t, s) in enumerate(chips):
        nbox(d, p, 1100 + i * 4950, 11100, 4800, 1700, t, s, K.TEAL, s1=14, s2=11)
    para(d, p, 21600, 4400, 11000, 8400,
         "115-117 — 열린 fd마다 sys_close(i). fork로 공유된 struct file이면 f_count만 "
         "줄어든다 — 형제·부모의 fd는 그대로(15회차).\n\n"
         "118-123 — 현재 디렉터리·루트·실행 파일 inode의 참조를 놓는다(14회차).\n\n"
         "이 순간 파이프의 마지막 쓰기 끝이 닫히면, 읽던 쪽은 0(EOF)을 받는다 — "
         "16회차의 '왜 close를 잊으면 영원히 잠드는가'의 반대편.", 14)
    para(d, p, 1100, 13050, 31500, 1500,
         "fd를 닫지 않고 죽어도 괜찮은 이유가 바로 이 루프다 — 커널이 대신 닫는다.", 14,
         K.TEAL, True)

    # 15 tty, 수학, 세션
    p = d.slide("코드 4: tty · 수학 보조 프로세서 · 세션", K.S_CODE,
                "kernel/exit.c:124-129 · 46-54(kill_session) — 세션·제어 터미널 상세는 18회차, "
                "SIGHUP 처분은 12회차")
    src_panel(d, p, "src/kernel/exit.c", 124, 129, 1100, 4400, 15600, 4300,
              caption_extra="리더·tty·FPU")
    src_panel(d, p, "src/kernel/exit.c", 46, 54, 1100, 8900, 15600, 5700,
              caption_extra="kill_session — 같은 session 전부")
    para(d, p, 17300, 4400, 15300, 10200,
         "124-125 — 세션 리더이고 제어 tty가 있으면 tty_table[tty].pgrp = 0: "
         "그 터미널은 이제 아무 그룹에도 Ctrl-C를 보내지 않는다.\n\n"
         "126-127 — 이 태스크가 FPU 상태의 마지막 주인이었다면 소유 표시를 지운다.\n\n"
         "128-129 — 리더면 kill_session(): 같은 session의 모든 태스크 signal에 "
         "1<<(SIGHUP-1) 비트를 켠다(52).\n\n"
         "그래서 로그인 셸이 끝나면 그 세션의 백그라운드 작업도 SIGHUP 기본 처분으로 "
         "끝난다 — 비트만 켜고, 실제 종료는 각자 다음 복귀 때(12회차).", 14)
    d.banner(p, "오늘은 한 줄로: 리더가 끝나면 세션 전체에 SIGHUP 비트 — 나머지는 18회차", 14800, 18)

    # 16 좀비가 되고 알린다
    p = d.slide("코드 5: 좀비가 되고 알린다 — 그리고 sys_exit의 <<8", K.S_CODE,
                "kernel/exit.c:130-135 · 137-140 — 130 state=TASK_ZOMBIE · 131 exit_code · 132 tell_father · "
                "133 schedule · 134 도달 불가")
    src_panel(d, p, "src/kernel/exit.c", 130, 135, 1100, 4400, 15600, 4900,
              caption_extra="마지막 여섯 줄")
    src_panel(d, p, "src/kernel/exit.c", 137, 140, 1100, 9600, 15600, 3700,
              caption_extra="sys_exit — 하위 8비트를 위로")
    para(d, p, 17300, 4400, 15300, 6200,
         "130 — state = TASK_ZOMBIE(3). state≠0 이므로 schedule()이 다시 고르지 않는다.\n"
         "131 — exit_code = code. 부모가 받을 정수.\n"
         "132 — tell_father(부모 pid): 부모 signal의 SIGCHLD 비트(18장).\n"
         "133 — schedule(): 다른 태스크로 넘어가고 돌아오지 않는다.\n"
         "134 — return (-1)은 컴파일러 경고 억제용.", 14)
    nbox(d, p, 17300, 10900, 7500, 2400, "이후 남는 것",
         "task_struct 페이지 · task[] 슬롯\nstate=3 · exit_code\nutime · stime",
         K.ORANGE, s1=15, s2=12)
    nbox(d, p, 25100, 10900, 7500, 2400, "없어진 것",
         "페이지 테이블 · fd · inode\n사용자 코드·데이터", None, K.MUTED,
         s1=15, s2=12)
    para(d, p, 1100, 13500, 15600, 1200,
         "exit(3) → (3&0xff)<<8 = 0x0300 — 06장 st=0300의 정체", 14, K.TEAL, True)
    d.banner(p, "ZOMBIE = 구조체만 남은 상태 — 실행할 코드도 페이지 테이블도 없다", 14800, 18)

    # ── 비교 17 ───────────────────────────────────────────────
    p = d.slide("비교: do_exit의 자원 처리 — 반납하는 것과 하지 않는 것", K.S_CMP,
                "kernel/exit.c:102-133 — 범위: do_exit가 손대는 자원 전부 + 손대지 않는 3가지 · "
                "아래 세 행(주황 테두리)이 좀비의 몸")
    rows = [
        ["자원", "줄", "처리", "남는 것"],
        ["페이지 테이블·물리 페이지", "106-107", "free_page_tables ×2", "없음 (COW 공유 페이지는 참조 수만 감소)"],
        ["자식들의 father", "108-114", "1(init)로 변경 · ZOMBIE 자식이면 init에 SIGCHLD", "자식은 계속 실행"],
        ["filp[] 열린 fd", "115-117", "sys_close(i)", "공유 struct file은 f_count>0이면 남음"],
        ["pwd · root · executable", "118-123", "iput 후 NULL", "inode는 i_count에 따라"],
        ["제어 tty의 pgrp", "124-125", "리더 && tty>=0 이면 pgrp=0", "—"],
        ["FPU 소유 표시", "126-127", "last_task_used_math = NULL", "—"],
        ["세션 구성원", "128-129", "리더면 kill_session: SIGHUP 비트", "구성원 종료는 각자 복귀 때"],
        ["state · exit_code", "130-131", "ZOMBIE(3) · code 기록", "부모가 읽을 때까지 보존"],
        ["부모의 signal", "132", "tell_father: SIGCHLD 비트", "부모가 깨어날 계기"],
        ["task_struct + 커널 스택 페이지", "—", "반납 안 함 — 그 위에서 실행 중", "release(19-33)가 해제"],
        ["task[] 슬롯", "—", "반납 안 함", "NR_TASKS=64 한도를 점유"],
        ["utime · stime", "—", "그대로", "부모 cutime/cstime에 합산(172-173)"],
    ]
    d.table(p, 1100, 4250, [7300, 2600, 10600, 11000], rows, row_h=790, size=13)
    d.outline(p, 1100, 4250 + 10 * 790, 31500, 3 * 790, K.ORANGE, 120)
    d.banner(p, "반납 목록에 '자기 자신'은 없다 — 그래서 남이 치워야 한다(18·22장)", 14700, 18)

    # 18 tell_father와 release
    p = d.slide("코드: tell_father와 release", K.S_CODE,
                "kernel/exit.c:83-100(tell_father) · 19-33(release) — 96-97행 주석 "
                "'This is not really OK. Must change it to make father 1'")
    src_panel(d, p, "src/kernel/exit.c", 83, 100, 1100, 4400, 15600, 10200,
              caption_extra="부모 pid 탐색 → SIGCHLD 비트")
    src_panel(d, p, "src/kernel/exit.c", 19, 33, 17300, 4400, 15300, 7300,
              caption_extra="release — 슬롯과 페이지 해제")
    para(d, p, 17300, 11900, 15300, 2800,
         "93 — 1<<(SIGCHLD-1) = 1<<16 = 0x10000. 94 return — 깨우지 않는다.\n"
         "98-99 — 부모를 못 찾으면 printk(\"BAD BAD - no father found\") 후 "
         "release(current): 자기 페이지를 스스로 해제하는 유일한 예외.\n"
         "release는 정상이라면 부모의 sys_waitpid(176)가 부른다.", 13)
    d.banner(p, "tell_father는 비트만 켠다 — 깨우기는 schedule()의 몫(25장), 수거는 release의 몫", 14800, 18)

    # 19 상태 변화도 ① 자식
    p = d.slide("상태 변화도: RUNNING → ZOMBIE → 소멸 (죽는 자식 쪽)", K.S_STATE,
                "include/linux/sched.h:4·19-23 · kernel/exit.c:102-135·171-178·19-33 — 부모 쪽 상태도는 25장 "
                "(다른 태스크라 한 장에 섞지 않는다) · Linux 0.11")
    states = [
        ("TASK_RUNNING (0)", "실행 중 · 실행 가능", K.TEAL, K.INK),
        ("do_exit 진행 중", "state는 여전히 0 · 자원 반납 중", K.PAPER, K.INK),
        ("TASK_ZOMBIE (3)", "exit_code 보존 · 슬롯·페이지 유지", K.ORANGE, K.INK),
        ("소멸", "task[i]=NULL · 페이지 해제", None, K.MUTED),
    ]
    bw, bg_ = 6900, 1300
    for i, (t, s, fill, col) in enumerate(states):
        x = 1100 + i * (bw + bg_)
        nbox(d, p, x, 4300, bw, 1700, t, s, fill, col, col, K.MUTED if fill is None else None,
             s1=16, s2=11)
        if i < 3:
            arrow(d, p, x + bw + 200, 4750, "→", 24, K.ORANGE if i == 1 else K.PAPER, 900, 900)
    trans = ["_exit · SIG_DFL 치명 시그널\n· die · oom → do_exit 진입",
             "exit.c:130\nstate = TASK_ZOMBIE",
             "부모 sys_waitpid의\nrelease (exit.c:176)"]
    for i, t in enumerate(trans):
        x = 1100 + i * (bw + bg_) + bw - 2200
        d.text(p, x + 1400, 6150, 5000, 1100, t, 11, K.ORANGE if i == 1 else K.PAPER)
    d.table(p, 1100, 7500, [6300, 6300, 6300, 6300, 6300], [
        ["데이터", "RUNNING", "do_exit 진행 중", "ZOMBIE", "소멸"],
        ["state", "0", "0", "3", "—"],
        ["task[] 슬롯", "점유", "점유", "점유", "NULL"],
        ["task_struct 페이지", "유지", "유지", "유지", "free_page"],
        ["페이지 테이블 · fd · inode", "있음", "106-123에서 반납", "없음", "없음"],
        ["exit_code", "—", "—", "보존", "부모 *stat_addr로"],
    ], row_h=800, size=13)
    nbox(d, p, 1100, 12500, 15400, 1900, "유지 조건 1 — 부모가 wait하지 않으면",
         "ZOMBIE 영구. 좀비마다 슬롯 하나 — NR_TASKS=64(sched.h:4)가 차면 fork 실패",
         None, K.PAPER, K.PAPER, K.MUTED, 14, 11)
    nbox(d, p, 17200, 12500, 15400, 1900, "유지 조건 2 — 부모가 먼저 죽으면",
         "father = 1 (exit.c:110) → init의 wait가 거둔다",
         None, K.PAPER, K.PAPER, K.MUTED, 14, 11)
    d.text(p, 29800, 14450, 2800, 400, "Linux 0.11", 10, K.MUTED)
    d.banner(p, "좀비는 메모리가 아니라 슬롯을 먹는다 — 64칸 중 하나", 14900, 17)

    # ── sys_waitpid 20–25 ─────────────────────────────────────
    # 20 탐색
    p = d.slide("코드: sys_waitpid 탐색 — 내 자식 + pid 필터", K.S_CODE,
                "kernel/exit.c:142-164 — 147 verify_area(09회차 COW 쓰기 검사) · 150 역순 탐색 · "
                "153 father 조건 · 155-164 pid 필터(21장 비교)")
    src_panel(d, p, "src/kernel/exit.c", 142, 154, 1100, 4400, 15600, 7900,
              caption_extra="verify_area · repeat · father 조건")
    src_panel(d, p, "src/kernel/exit.c", 155, 164, 17300, 4400, 15300, 6600,
              caption_extra="pid 필터 4갈래")
    para(d, p, 17300, 11200, 15300, 3400,
         "147 — 상태를 쓸 사용자 주소 4바이트를 미리 검사(COW 페이지면 복사).\n"
         "150-152 — &LAST_TASK부터 역순, 빈 슬롯·자기 자신 제외.\n"
         "153-154 — father != current->pid 이면 건너뜀: 내가 낳은 자식만.\n"
         "여기까지는 자식의 state를 아직 보지 않는다(22장).", 13)
    para(d, p, 1100, 12500, 15600, 2100,
         "148 repeat: — 잠에서 깨면 이 줄로 돌아와 처음부터 다시 훑는다(23장 goto repeat).",
         14, K.TEAL, True)

    # 21 비교: pid 인자
    p = d.slide("비교: waitpid의 pid 인자 — 4갈래 전부", K.S_CMP,
                "kernel/exit.c:153-164 — 범위: pid 인자 4갈래 전부 · 공통 전제 father == current->pid(153)")
    d.table(p, 1100, 4300, [4500, 4300, 9900, 12800], [
        ["pid 값", "줄", "추가 조건", "대상"],
        ["pid > 0", "155-157", "(*p)->pid == pid", "그 pid 하나 — 06장 예제 waitpid(pid,…)"],
        ["pid == 0", "158-160", "(*p)->pgrp == current->pgrp", "나와 같은 프로세스 그룹의 자식"],
        ["pid == -1", "161", "조건 없음 (161 조건이 거짓)", "모든 자식 — wait() = waitpid(-1,…,0)"],
        ["pid < -1", "161-163", "(*p)->pgrp == -pid", "그룹 -pid에 속한 자식"],
    ], row_h=1250, size=15)
    qbox(d, p, 1100, 10900, 15400, 3600, "모든 갈래의 공통 전제 (153)",
         "(*p)->father == current->pid — 남의 자식도, 손자도 못 거둔다. "
         "손자는 그 부모가 죽어 father=1이 되면 init이 거둔다.", K.TEAL, 14)
    qbox(d, p, 17200, 10900, 15400, 3600, "init의 wait(&i) = -1 갈래",
         "init/main.c:187·203 — 자기 셸 pid가 나올 때까지 반복하며 그 사이 입양된 "
         "고아·좀비도 모두 거둔다(33장).", K.TEAL, 14)
    d.banner(p, "pid 필터는 '누구를'만 정한다 — '언제 돌아오는가'는 options(24장)", 14700, 18)

    # 22 상태별 분기
    p = d.slide("코드: sys_waitpid 상태별 분기 — STOPPED · ZOMBIE · 그 외", K.S_CODE,
                "kernel/exit.c:165-182 — release를 부르는 곳은 ZOMBIE 갈래뿐(19장의 ZOMBIE → 소멸 전환) · "
                "cutime/cstime 합산은 34장")
    src_panel(d, p, "src/kernel/exit.c", 165, 170, 1100, 4400, 10000, 5000,
              caption_extra="TASK_STOPPED")
    src_panel(d, p, "src/kernel/exit.c", 171, 178, 11500, 4400, 10600, 6100,
              caption_extra="TASK_ZOMBIE — 수거")
    src_panel(d, p, "src/kernel/exit.c", 179, 182, 1100, 9700, 10000, 3400,
              caption_extra="default — 살아 있음")
    para(d, p, 22500, 4400, 10100, 9200,
         "STOPPED(166-170) — WUNTRACED가 없으면 건너뜀. 있으면 0x7f를 쓰고 pid 반환. "
         "단, 0.11에서 TASK_STOPPED를 대입하는 코드는 없다(24장).\n\n"
         "ZOMBIE(171-178) — 시간 합산 → pid·exit_code를 지역 변수에 보관 → release(*p) "
         "→ put_fs_long(code, stat_addr) → pid 반환.\n\n"
         "그 외(179-182) — flag=1: '살아 있는 자식이 있다' 표시 후 계속 훑는다.", 13)
    para(d, p, 11500, 10800, 10600, 2300,
         "174-175에서 값을 먼저 꺼내 두는 이유: 176 release가 그 페이지를 해제한다.",
         13, K.ORANGE, True)
    d.banner(p, "수거 = 정보를 꺼내고(174-175) → 껍데기를 버리고(176) → 사용자에게 쓴다(177)", 14800, 18)

    # 23 대기와 재시도
    p = d.slide("코드: sys_waitpid 대기와 재시도 — INTERRUPTIBLE · goto repeat · -EINTR", K.S_CODE,
                "kernel/exit.c:184-194 — 25장 부모 쪽 상태 변화도의 코드 모습 · -EINTR 상세(다른 시그널)는 12회차")
    src_panel(d, p, "src/kernel/exit.c", 184, 194, 1100, 4400, 19700, 7600,
              caption_extra="flag면 대기, 아니면 -ECHILD")
    para(d, p, 21500, 4400, 11100, 7600,
         "185-186 — WNOHANG이면 즉시 0\n"
         "187-188 — TASK_INTERRUPTIBLE로 바꾸고 schedule(): CPU 양보\n"
         "189 — 깨어나면 SIGCHLD 비트만 지운다: signal &= ~(1<<(SIGCHLD-1))\n"
         "190 — 남은 비트가 없으면 goto repeat\n"
         "192 — 다른 시그널이 있으면 -EINTR\n"
         "194 — flag=0, 즉 자식이 하나도 없으면 -ECHILD", 13)
    loop = [("repeat 탐색", "148-183"), ("살아 있는 자식", "flag=1 · WNOHANG면 0"),
            ("잠듦", "187 INTERRUPTIBLE"), ("깨어남", "189 SIGCHLD 비트 지움"),
            ("판정", "190 goto repeat · 192 -EINTR")]
    for i, (t, sub) in enumerate(loop):
        x = 1100 + i * 6400
        nbox(d, p, x, 12300, 5800, 2000, t, sub, K.PAPER, s1=15, s2=12)
        if i < 4:
            arrow(d, p, x + 5850, 12800, ">", 20, K.TEAL, 550)

    # 24 비교: options
    p = d.slide("비교: waitpid options — 0.11 헤더가 정의한 값 전부", K.S_CMP,
                "include/sys/wait.h:9-11 · kernel/exit.c:165-194 — 범위: 0 · WNOHANG(1) · WUNTRACED(2) · "
                "축: 자식들의 상태")
    d.table(p, 1100, 4300, [5300, 6800, 6100, 7000, 6300], [
        ["options", "살아 있는 자식만", "ZOMBIE 자식", "STOPPED 자식", "자식 없음"],
        ["0", "잠듦 (187-188)", "거둠 · pid", "건너뜀 (167-168)", "-ECHILD (194)"],
        ["WNOHANG (1)", "즉시 0 (185-186)", "거둠 · pid", "건너뜀", "-ECHILD"],
        ["WUNTRACED (2)", "잠듦", "거둠 · pid", "0x7f 기록 · pid (169-170)", "-ECHILD"],
    ], row_h=1350, size=15)
    d.outline(p, 1100 + 5300 + 6800 + 6100, 4300, 7000, 4 * 1350, K.MUTED, 90)
    qbox(d, p, 1100, 10000, 15400, 4500, "STOPPED 열은 도달 불가",
         "TASK_STOPPED는 sched.h:23에 정의되고 exit.c:166에서 검사되지만, 0.11 어디에서도 "
         "대입되지 않는다(06회차 사실). wait.h:9 주석 'WUNTRACED not supported'가 맞다.",
         K.ORANGE, 14)
    qbox(d, p, 17200, 10000, 15400, 4500, "WNOHANG의 0과 -ECHILD 구분",
         "0 = '자식은 있지만 아직 거둘 게 없다', -1/errno=ECHILD = '기다릴 자식이 아예 없다'. "
         "폴링 루프는 이 둘을 반드시 나눠 처리한다(Q4, 46장).", K.TEAL, 14)

    # 25 상태 변화도 ② 부모
    p = d.slide("상태 변화도(부모 쪽): 잠들고 깨어나기", K.S_STATE,
                "kernel/exit.c:187-190·93·133 · kernel/sched.c:111-120 — 19장과 다른 태스크(부모)의 상태도 · "
                "기존 기록: 06회차 캡처의 init(pid 1) state=1이 바로 이 잠")
    seq = [
        ("RUNNING (0)", "waitpid 호출\n살아 있는 자식뿐", K.TEAL),
        ("INTERRUPTIBLE (1)", "exit.c:187\nschedule()로 양보", K.PAPER),
        ("비트만 켜짐", "자식 tell_father\nsignal |= 0x10000 (93)", K.ORANGE),
        ("RUNNING (0)", "schedule() 앞부분\nsched.c:117-119", K.TEAL),
        ("repeat → 수거", "189 비트 지움 · 190 goto\nZOMBIE 발견 → release", K.TEAL),
    ]
    sw, sg = 5500, 1000
    for i, (t, s, fill) in enumerate(seq):
        x = 1100 + i * (sw + sg)
        nbox(d, p, x, 4300, sw, 2300, t, s, fill, s1=15, s2=11)
        if i < 4:
            arrow(d, p, x + sw + 150, 4950, "→", 22, K.ORANGE if i == 1 else K.PAPER)
    d.text(p, 1100 + 2 * (sw + sg), 6700, sw + 300, 900,
           "state는 아직 1 — 깨우지 않는다", 12, K.ORANGE, True)
    src_panel(d, p, "src/kernel/sched.c", 111, 120, 1100, 7700, 17000, 6900,
              caption_extra="schedule() 앞부분 — 깨우는 곳")
    para(d, p, 18800, 7700, 13800, 6900,
         "117-119 — signal에서 blocked를 뺀 비트가 하나라도 있고 INTERRUPTIBLE이면 "
         "RUNNING으로. SIGCHLD 비트(0x10000)가 바로 그 조건을 만든다.\n\n"
         "언제? 자식의 do_exit가 마지막에 schedule()을 부르므로(133) 바로 그 호출에서 "
         "부모가 깨어난다.\n\n"
         "다른 시그널이 함께 켜져 있으면 190 대신 192 -EINTR — 12회차.", 13)
    d.banner(p, "tell_father는 비트를 켜고, schedule()이 깨우고, sys_waitpid가 다시 찾는다 — 세 주체",
             14800, 17)

    # ── 종료 상태 정수 26–31 ───────────────────────────────────
    # 26 비교: exit_code를 만드는 곳
    p = d.slide("비교: exit_code를 만드는 곳 — do_exit 호출자 전부", K.S_CMP,
                "kernel/exit.c:139 · kernel/signal.c:96-101 · kernel/traps.c:84 · mm/memory.c:33-37 — "
                "memory.c:253은 #if 0(249-254) 안이라 제외 · 태스크 상태(19장)와 별개 축")
    d.table(p, 1100, 4300, [5000, 4300, 6700, 15500], [
        ["호출자", "줄", "넘기는 값", "언제 · 대표 사례"],
        ["sys_exit", "exit.c:139", "(error_code&0xff)<<8", "exit(n) — exit(3) → 0x0300"],
        ["do_signal (SIG_DFL)", "signal.c:100", "1<<(signr-1)", "치명 시그널 기본 처분 — SIGINT → 0x0002, SIGKILL → 0x0100"],
        ["die", "traps.c:84", "11 (주석 'play segment exception')", "0으로 나누기·#GP 등 CPU 예외 전부 → 0x000B"],
        ["oom", "memory.c:36", "SIGSEGV = 11", "물리 페이지 고갈 → 0x000B"],
    ], row_h=1150, size=14)
    src_panel(d, p, "src/kernel/signal.c", 96, 101, 1100, 10300, 10200, 4300,
              caption_extra="SIG_DFL → do_exit")
    src_panel(d, p, "src/mm/memory.c", 33, 37, 11700, 10300, 10200, 4300,
              caption_extra="oom")
    src_panel(d, p, "src/mm/memory.c", 249, 254, 22300, 10300, 10300, 4300,
              caption_extra="#if 0 — 컴파일 안 됨")
    d.text(p, 1100, 14800, 31500, 800,
           "세 모양: n<<8 · 비트 하나 1<<(signr-1) · 숫자 11 — 같은 int에 서로 다른 규칙으로 들어간다(27장)",
           16, K.ORANGE, True)

    # 27 그림: 16비트 세 모양
    p = d.slide("그림: exit_code 하위 16비트의 세 모양", K.S_BG,
                "kernel/exit.c:139 · kernel/signal.c:100 · kernel/traps.c:84 · include/sys/wait.h:6-7(_LOW/_HIGH) — "
                "칸 = 비트, 채움 = 1")
    cw, cx0 = 1120, 7300
    d.text(p, cx0, 4250, 8 * cw, 500, "상위 바이트 _HIGH — WEXITSTATUS", 12, K.TEAL, True)
    d.text(p, cx0 + 8 * cw + 400, 4250, 8 * cw, 500, "하위 바이트 _LOW — WTERMSIG(&0x7F)", 12,
           K.TEAL, True)
    for b in range(16):
        bit = 15 - b
        x = cx0 + b * cw + (400 if b >= 8 else 0)
        d.text(p, x, 4800, cw, 450, str(bit), 10, K.MUTED)
    samples = [
        ("exit(3)", "sys_exit: 3<<8", 0x0300, "0x0300"),
        ("SIGINT (2)", "do_signal: 1<<1", 0x0002, "0x0002"),
        ("SIGKILL (9)", "do_signal: 1<<8", 0x0100, "0x0100"),
        ("die · oom", "숫자 11", 0x000B, "0x000B"),
    ]
    for r, (name, how, val, hexs) in enumerate(samples):
        y = 5400 + r * 2050
        d.text(p, 1100, y, 6000, 600, name, 15, K.PAPER, True)
        d.text(p, 1100, y + 650, 6000, 500, how, 12, K.MUTED)
        for b in range(16):
            bit = 15 - b
            x = cx0 + b * cw + (400 if b >= 8 else 0)
            if val >> bit & 1:
                d.shape(p, x + 40, y, cw - 80, 1000, K.ORANGE if r == 2 else K.TEAL)
            else:
                d.outline(p, x + 40, y, cw - 80, 1000, K.MUTED, 40)
        d.text(p, cx0 + 16 * cw + 700, y + 150, 3500, 700, hexs, 18,
               K.ORANGE if r == 2 else K.PAPER, True)
    para(d, p, 1100, 13700, 31500, 1000,
         "SIGKILL의 비트(8)는 상위 바이트로 넘어간다 — 하위 바이트가 0이니 'exit(1)'과 구별할 수 없다(30장).",
         15, K.ORANGE, True)
    d.banner(p, "POSIX 해석: 하위 0이면 정상 종료(상위=코드), 하위 1–0x7E면 시그널 번호 — 0.11의 비트 인코딩은 그와 다르다",
             14900, 15, K.TEAL)

    # 28 wait.h 매크로 (1/2)
    p = d.slide("wait.h 매크로 전부 (1/2): 원문과 13행의 괄호", K.S_CODE,
                "include/sys/wait.h:6-18 — 9행 주석 'WUNTRACED not supported'는 패널에서 생략 · "
                "게스트 이미지 헤더 문자열도 같은 괄호 불일치(문자열 검사, 컴파일 미확인)")
    src_panel(d, p, "src/include/sys/wait.h", 6, 18, 1100, 4400, 18000, 8600,
              caption_extra="상태 해석 매크로")
    badge(d, p, 1100, 13200, 18000, "13행 WIFEXITED: 여는 괄호 3 · 닫는 괄호 2 → if (WIFEXITED(st)) 는 컴파일 오류",
          K.ORANGE, 900, 14)
    d.table(p, 19600, 4400, [5000, 8000], [
        ["매크로", "뜻 (0.11 정의)"],
        ["_LOW / _HIGH", "하위 / 상위 바이트 (6-7)"],
        ["WIFEXITED", "하위 바이트 == 0 (13, 괄호 불일치)"],
        ["WIFSTOPPED", "하위 바이트 == 0x7F (14)"],
        ["WEXITSTATUS", "(s>>8)&0xFF (15)"],
        ["WTERMSIG", "s & 0x7F (16)"],
        ["WSTOPSIG", "(s>>8)&0xFF (17)"],
        ["WIFSIGNALED", "하위 16비트가 1–255 (18, 다음 장)"],
    ], row_h=1050, size=13)
    para(d, p, 19600, 12950, 13000, 1700,
         "그래서 06장 예제는 (st&0xff)==0, (st>>8)&0xff를 직접 쓴다.", 13, K.TEAL, True)

    # 29 wait.h 매크로 (2/2) WIFSIGNALED
    p = d.slide("wait.h 매크로 (2/2): WIFSIGNALED를 손으로 계산하기", K.S_CODE,
                "include/sys/wait.h:16-18 — C 우선순위: 캐스트 > 뺄셈 > 비트 AND · 비교 <는 바깥 괄호 밖 · "
                "값은 코드 추론")
    src_panel(d, p, "src/include/sys/wait.h", 16, 18, 1100, 4400, 19000, 3300,
              caption_extra="WTERMSIG · WSTOPSIG · WIFSIGNALED")
    para(d, p, 20600, 4400, 12000, 3300,
         "((unsigned)s - 1) & 0xFFFF 가 0xFF보다 작으면 참 — 즉 하위 16비트가 1–255일 때. "
         "s=0이면 0xFFFF가 되어 거짓.", 14)
    d.table(p, 1100, 8000, [4600, 6600, 4600, 6800, 8900], [
        ["s", "(s-1) & 0xFFFF", "< 0xFF ?", "WTERMSIG(s&0x7F)", "읽히는 뜻"],
        ["0x0000", "0xFFFF", "거짓", "0", "정상 종료 0"],
        ["0x0002", "0x0001", "참", "2", "SIGINT로 죽음 — 맞다"],
        ["0x000B", "0x000A", "참", "11", "SIGSEGV로 죽음 — 맞다"],
        ["0x0080", "0x007F", "참", "0", "시그널 0? — SIGFPE가 사라짐"],
        ["0x0100", "0x00FF", "거짓", "0", "정상 종료 1 — SIGKILL이 사라짐"],
        ["0x0300", "0x02FF", "거짓", "0", "정상 종료 3"],
    ], row_h=900, size=14)
    d.banner(p, "WIFSIGNALED는 하위 바이트 쪽만 본다 — 시그널 비트가 상위로 넘어가면(9번 이상) 놓친다",
             14800, 17)

    # 30 비교: 실제 값 표
    p = d.slide("비교: 실제 값으로 풀어 보기 — 0.11의 해석은 어디서 어긋나는가", K.S_CMP,
                "kernel/exit.c:139 · signal.c:100 · traps.c:84 · wait.h:13-18 — 전부 코드 추론 · "
                "exit(3) · SIGKILL · SIGINT 행은 시연 C(40–41장)에서 실측 예정")
    d.table(p, 1100, 4250, [6400, 3900, 7700, 8100, 5400], [
        ["원인", "exit_code", "WIFEXITED · WEXITSTATUS", "WIFSIGNALED · WTERMSIG", "맞는가"],
        ["exit(0)", "0x0000", "참 · 0", "거짓", "✔"],
        ["exit(3)", "0x0300", "참 · 3", "거짓", "✔"],
        ["SIGHUP (1)", "0x0001", "거짓", "참 · 1", "✔"],
        ["SIGINT (2)", "0x0002", "거짓", "참 · 2", "✔ (1<<1=2인 우연)"],
        ["SIGQUIT (3)", "0x0004", "거짓", "참 · 4 (SIGILL)", "✘"],
        ["SIGFPE (8)", "0x0080", "거짓", "참 · 0", "✘"],
        ["SIGKILL (9)", "0x0100", "참 · 1", "거짓", "✘ exit(1)로 보임"],
        ["SIGSEGV (11, kill)", "0x0400", "참 · 4", "거짓", "✘"],
        ["SIGTERM (15)", "0x4000", "참 · 64", "거짓", "✘"],
        ["SIGSTOP (19)", "0x40000", "참 · 0", "거짓", "✘ exit(0)로 보임"],
        ["die · oom", "0x000B", "거짓", "참 · 11", "✔"],
    ], row_h=820, size=13)
    d.banner(p, "<<8 쪽은 POSIX 해석과 맞고, 시그널의 비트 인코딩은 1·2번만 우연히 맞는다", 14400, 18)

    # 31 init이 보여 주는 종료 코드
    p = d.slide("init이 보여 주는 종료 코드 — 컴파일러 없이 보는 길", K.S_CODE,
                "init/main.c:202-207 — %04x 형식 · 기대 출력은 코드 추론(시연 C에서 실측) · "
                "pid 값은 예시")
    src_panel(d, p, "src/init/main.c", 202, 207, 1100, 4400, 17500, 5200,
              caption_extra="로그인 셸이 끝나면")
    auto_pane(d, p, 19200, 4400, 13400, 5200,
              "기대 출력 — 코드 추론 (실측 아님)",
              "[/usr/root]# exit 3\n"
              "child 4 died with code 0300\n"
              "[/usr/root]# kill -9 $$\n"
              "child 7 died with code 0100", start=14)
    para(d, p, 1100, 10000, 31500, 4500,
         "203 — wait(&i)가 돌려준 pid가 자기가 띄운 로그인 셸일 때만 루프를 빠진다. 그 사이 거둔 고아는 조용히 지나간다.\n"
         "205 — printf(\"\\n\\rchild %d died with code %04x\\n\\r\", pid, i): exit_code를 그대로 16진 4자리로.\n"
         "206-207 — sync() 후 while(1)의 처음으로 — 새 로그인 셸을 fork한다.\n\n"
         "셸에서 exit 3 → 0300 (3<<8), kill -9 $$ → 0100 (1<<8) — 27장 그림이 콘솔에 그대로 찍힌다.", 14)

    # ── 사용자 예제 32–35 ─────────────────────────────────────
    # 32 좀비 만들기
    p = d.slide("사용자 예제 2: 좀비 만들기와 show_stat", K.S_CODE,
                "수업용 lab 추가 프로그램 zombie.c(원본 src 아님) · kernel/sched.c:26-44(show_task·show_stat) · "
                "kernel/chr_drv/keyboard.S:210-214(기능 키 → show_stat)")
    auto_pane(d, p, 1100, 4300, 15600, 6300,
              "zombie.c — 수업용 예제 (원본 src 아님)",
              "int main(void)\n"
              "{\n"
              "    int pid = fork();\n"
              "    if (pid == 0)\n"
              "        exit(0);        /* 자식: 즉시 → ZOMBIE */\n"
              "    printf(\"zombie child %d\\n\", pid);\n"
              "    for (;;)\n"
              "        pause();        /* 부모: wait 안 함 */\n"
              "}", start=13)
    src_panel(d, p, "src/kernel/sched.c", 37, 44, 17300, 4300, 15300, 4900,
              caption_extra="show_stat — task[] 전부")
    src_panel(d, p, "src/kernel/sched.c", 26, 35, 17300, 9500, 15300, 5100,
              caption_extra="show_task — pid=…, state=…")
    para(d, p, 1100, 10900, 15600, 3700,
         "관찰: QEMU 콘솔에서 기능 키(F1 등) → keyboard.S func → show_stat이 "
         "태스크마다 'pid=…, state=…'를 찍는다 — state=3 행이 좀비. GDB로는 p task[N]->state.\n"
         "부모를 kill하면 좀비의 father가 1이 되고, 이미 ZOMBIE라 init에 SIGCHLD(exit.c:113) → "
         "init의 wait가 거둔다.", 13)

    # 33 고아 만들기
    p = d.slide("사용자 예제 3: 고아 만들기와 init 입양", K.S_CODE,
                "수업용 lab 추가 프로그램 orphan.c(원본 src 아님) · kernel/sched.c:353-356(sys_getppid) · "
                "init/main.c:186-188·202-204 · 게스트 libc에 sleep이 없으면 바쁜 루프로 대체")
    auto_pane(d, p, 1100, 4300, 15600, 6600,
              "orphan.c — 수업용 예제 (원본 src 아님)",
              "int main(void)\n"
              "{\n"
              "    if (fork() == 0) {\n"
              "        printf(\"before ppid=%d\\n\", getppid());\n"
              "        sleep(2);    /* 부모가 먼저 끝나게 */\n"
              "        printf(\"after  ppid=%d\\n\", getppid());\n"
              "        exit(0);\n"
              "    }\n"
              "    exit(0);         /* 부모: 즉시 종료 */\n"
              "}", start=13)
    src_panel(d, p, "src/kernel/sched.c", 353, 356, 17300, 4300, 15300, 3600,
              caption_extra="getppid = father")
    auto_pane(d, p, 17300, 8200, 15300, 2700,
              "기대 출력 — 코드 추론 (실측 아님, pid 예시)",
              "before ppid=12\n"
              "after  ppid=1", start=14)
    para(d, p, 1100, 11200, 31500, 3400,
         "getppid()는 father를 그대로 돌려준다. 부모가 do_exit의 108-114를 지나면 자식의 father가 1로 바뀌므로 "
         "두 번째 출력은 1이다.\n"
         "init 쪽: main.c:187·203의 wait(&i)는 pid=-1 갈래라 입양된 고아가 끝나면 그것도 거두고, "
         "자기 셸 pid가 아니면 다시 wait한다. 그래서 고아는 좀비로 오래 남지 않는다.", 14)

    # 34 times()와 cutime
    p = d.slide("times()와 cutime/cstime — 자식 시간은 수거할 때 더해진다", K.S_CODE,
                "kernel/sched.c:314-317(do_timer) · kernel/sys.c:156-166(sys_times) · include/sys/times.h:6-11 · "
                "kernel/exit.c:172-173 · kernel/fork.c:89-90")
    src_panel(d, p, "src/kernel/sched.c", 314, 317, 1100, 4400, 15600, 3600,
              caption_extra="do_timer — 틱마다 한 칸")
    src_panel(d, p, "src/kernel/sys.c", 156, 166, 1100, 8300, 15600, 6300,
              caption_extra="sys_times — 네 값 복사, jiffies 반환")
    src_panel(d, p, "src/include/sys/times.h", 6, 11, 17300, 4400, 15300, 4300,
              caption_extra="struct tms")
    para(d, p, 17300, 9000, 15300, 5600,
         "utime/stime — 사용자/커널 모드 틱 수(HZ=100, 1틱=10ms). fork에서 0으로 시작(fork.c:89-90).\n\n"
         "cutime/cstime — sys_waitpid가 ZOMBIE를 거둘 때만 더해진다(exit.c:172-173). "
         "wait하지 않은 자식, 그리고 자식의 cutime(손자 시간)은 합산되지 않는다(코드 추론).", 13)

    # 35 cpu.c
    p = d.slide("사용자 예제 4: 자식 CPU 시간 재기", K.S_CODE,
                "수업용 lab 추가 프로그램 cpu.c(원본 src 아님) · 기대 출력은 코드 추론 · "
                "셸의 time 명령이 같은 값을 쓴다")
    auto_pane(d, p, 1100, 4300, 18500, 10300,
              "cpu.c — 수업용 예제 (원본 src 아님)",
              "#include <stdio.h>\n"
              "#include <sys/times.h>\n"
              "\n"
              "int main(void)\n"
              "{\n"
              "    struct tms t;\n"
              "    int pid, st;\n"
              "    volatile long i;\n"
              "\n"
              "    if ((pid = fork()) == 0) {\n"
              "        for (i = 0; i < 3000000; i++)\n"
              "            ;                 /* 사용자 모드 바쁜 루프 */\n"
              "        exit(0);\n"
              "    }\n"
              "    times(&t); printf(\"before cutime=%ld\\n\", t.tms_cutime);\n"
              "    waitpid(pid, &st, 0);\n"
              "    times(&t); printf(\"after  cutime=%ld\\n\", t.tms_cutime);\n"
              "    return 0;\n"
              "}", start=12)
    auto_pane(d, p, 20100, 4300, 12500, 3300,
              "기대 출력 — 코드 추론 (실측 아님)",
              "before cutime=0\n"
              "after  cutime=<양수 틱>", start=14)
    para(d, p, 20100, 7900, 12500, 6700,
         "before — 자식이 아직 ZOMBIE가 아니거나, 이미 ZOMBIE여도 수거 전이라 0.\n\n"
         "after — waitpid의 ZOMBIE 갈래가 자식 utime을 cutime에 더한 뒤.\n\n"
         "같은 자식이 끝났어도 wait 순간이 기준이다 — '부모가 알게 되는 시점'이 곧 회계 시점.", 14)

    # ── 시연 36–42 ────────────────────────────────────────────
    # 36 시연 A 계획
    p = d.slide("시연 A 계획: 자식 종료 → ZOMBIE → 부모 깨어남", K.S_DEMO,
                "lab/ make debug(QEMU -s -S) → gdb lab/tools/system · target remote :1234 · 원본 수정 없음 · "
                "lab 심볼은 _ 접두 없음(System.map: do_exit · tell_father · sys_waitpid · release)")
    auto_pane(d, p, 1100, 4300, 19700, 10300,
              "GDB — 중단점 · 관찰 명령",
              "(gdb) b do_exit\n"
              "(gdb) b tell_father\n"
              "(gdb) b sys_waitpid\n"
              "(gdb) c                     # 게스트 셸에서 ls 또는 ex1\n"
              "# do_exit 진입\n"
              "(gdb) p current->pid ; p current->father\n"
              "(gdb) p current->state ; p/x code\n"
              "# tell_father 진입 → 인자 pid = 부모\n"
              "(gdb) p pid ; finish\n"
              "(gdb) p/x task[N]->signal   # N = 부모 인덱스\n"
              "# ZOMBIE 대입 다음 줄에서\n"
              "(gdb) p current->state\n"
              "# sys_waitpid 안에서\n"
              "(gdb) b release ; c\n"
              "(gdb) p (*p)->state ; p/x (*p)->exit_code\n"
              "(gdb) finish ; p task[<자식 인덱스>]", start=12)
    para(d, p, 21500, 4300, 11100, 10300,
         "기대(코드 추론)\n"
         "· 자식 state 0 → 3\n"
         "· 부모 signal = 0x10000\n"
         "· ls면 exit_code 0x0, ex1이면 0x300\n"
         "· release 후 슬롯 0x0\n\n"
         "줄 번호 주의\n"
         "lab/kernel/exit.c는 src 105행(빈 줄)이 빠져 106행 이후가 1줄 당겨진다 "
         "(src 130 = lab 129). break exit.c:N은 lab 번호, 슬라이드 인용은 src 번호.\n\n"
         "대응: 19장(자식)·25장(부모) 상태도의 칸", 13)

    # 37 시연 A 캡처
    p = d.slide("시연 A 캡처: ZOMBIE 전환과 release", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 캡처 날짜(확보 시 기입) — 미확보: 예상 출력(실측 아님) · "
                "좌 = 19장 ZOMBIE 칸 · 우 = 19장 소멸 칸 · pid·주소는 예시")
    d.placeholder_output(p, 1100, 4100, 15400, 10500,
                         "(gdb) c          # 셸에서 ex1 실행\n"
                         "Breakpoint 1, do_exit (code=768)\n"
                         "(gdb) p current->pid ; p current->father\n"
                         "$1 = 9      $2 = 8\n"
                         "(gdb) p current->state ; p/x code\n"
                         "$3 = 0      $4 = 0x300\n"
                         "Breakpoint 2, tell_father (pid=8)\n"
                         "(gdb) finish ; p/x task[5]->signal\n"
                         "$5 = 0x10000      # 1<<16 SIGCHLD\n"
                         "(gdb) p current->state\n"
                         "$6 = 3            # TASK_ZOMBIE",
                         "01-do-exit-zombie.png")
    d.placeholder_output(p, 16900, 4100, 15700, 10500,
                         "Breakpoint 3, sys_waitpid (pid=9, ...)\n"
                         "(gdb) b release ; c\n"
                         "Breakpoint 4, release (p=...)\n"
                         "(gdb) up ; p (*p)->state\n"
                         "$7 = 3\n"
                         "(gdb) p/x (*p)->exit_code\n"
                         "$8 = 0x300        # exit(3)<<8\n"
                         "(gdb) finish ; p task[6]\n"
                         "$9 = (struct task_struct *) 0x0\n"
                         "# 슬롯 비움 — 소멸",
                         "02-waitpid-release.png")

    # 38 시연 B 계획
    p = d.slide("시연 B 계획: 좀비와 고아", K.S_DEMO,
                "zombie · orphan은 수업용 추가 바이너리 — 게스트 gcc 빌드 기본, 실패 시 호스트 크로스 컴파일 후 "
                "이미지 사본에 복사(run.sh는 -snapshot) · 그래도 안 되면 사전 캡처")
    auto_pane(d, p, 1100, 4300, 19700, 10300,
              "게스트 셸 · QEMU 콘솔 · GDB",
              "[/usr/root]# zombie &\n"
              "zombie child 10\n"
              "# QEMU 콘솔에서 기능 키(F1) → show_stat 출력\n"
              "#   state=3 행 = 좀비\n"
              "(gdb) p task[N]->state      # 3\n"
              "(gdb) p task[N]->father     # zombie의 pid\n"
              "[/usr/root]# kill <zombie pid>\n"
              "# 다시 F1 → state=3 행이 사라짐 (init이 거둠)\n"
              "\n"
              "[/usr/root]# orphan\n"
              "before ppid=<부모 pid>\n"
              "after  ppid=1", start=13)
    para(d, p, 21500, 4300, 11100, 10300,
         "관찰 대상\n"
         "· show_stat의 state=3 행 1개\n"
         "· 부모 종료 뒤 그 행이 사라짐\n"
         "· orphan의 ppid가 1로 바뀜\n\n"
         "대체\n"
         "· 기능 키 경로가 QEMU에서 안 되면 GDB p task[N]->state만\n"
         "· 빌드 실패 시 사전 캡처('기존 기록')\n\n"
         "기준선: 06회차 캡처(다음 장 좌측)는 좀비가 없는 평상시 task[] — "
         "init과 셸이 모두 state=1로 자고 있다.", 13)

    # 39 시연 B 캡처
    p = d.slide("시연 B 캡처: 평상시 task[]와 좀비 한 칸", K.S_DEMO,
                "좌: 06회차 기존 기록 21-task-state-counter.png(lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 2026-11-13) · "
                "우: 신규 캡처 03-zombie-show-stat.png · 04-orphan-father1.png 미확보")
    d.picture(p, str(CAP06), 1100, 5000, 15400, 8000, tag="기존 기록")
    para(d, p, 1100, 13300, 15400, 1400,
         "셸 프롬프트에서의 task[] — pid 1(init) state=1: wait 루프에서 INTERRUPTIBLE (25장의 잠)",
         12, K.MUTED)
    d.placeholder_output(p, 16900, 4100, 15700, 10500,
                         "# zombie & 실행 뒤 F1 (show_stat)\n"
                         "0: pid=0, state=0, …\n"
                         "1: pid=1, state=1, …   # init\n"
                         "2: pid=4, state=1, …   # 로그인 셸\n"
                         "3: pid=3, state=1, …   # update\n"
                         "4: pid=9, state=1, …   # zombie 부모\n"
                         "5: pid=10, state=3, …  # 좀비 자식\n"
                         "# kill 9 뒤 F1 → 4·5번 행 사라짐\n"
                         "# orphan: before ppid=12 / after ppid=1",
                         "03-zombie-show-stat.png")

    # 40 시연 C 계획
    p = d.slide("시연 C 계획: 종료 상태 인코딩", K.S_DEMO,
                "init 출력 경로는 컴파일러 없이 가능 — 기본안 · status 프로그램(수업용)은 선택 · "
                "lab/ QEMU i386 + GDB · 원본 수정 없음")
    auto_pane(d, p, 1100, 4300, 19700, 10300,
              "콘솔 · GDB",
              "# (1) 로그인 셸 종료\n"
              "[/usr/root]# exit 3\n"
              "# → init: child N died with code 0300\n"
              "# (2) 새 셸에서 자기 자신에게 SIGKILL\n"
              "[/usr/root]# kill -9 $$\n"
              "# → init: child N died with code 0100\n"
              "# (3) 선택: status 프로그램\n"
              "#   자식 exit(3) / kill(getpid(),SIGKILL)\n"
              "#   / kill(getpid(),SIGINT) → raw %04x 출력\n"
              "(gdb) b sys_waitpid\n"
              "# ZOMBIE 갈래에서\n"
              "(gdb) p/x (*p)->exit_code", start=13)
    para(d, p, 21500, 4300, 11100, 10300,
         "기대(코드 추론)\n"
         "· exit 3 → 0300\n"
         "· kill -9 → 0100\n"
         "· status: 0300 / 0100 / 0002\n\n"
         "확인되면 30장 표의 exit(3) · SIGKILL · SIGINT 행에 '실측' 표시, 나머지 행은 '코드 추론' 유지.\n\n"
         "로그인 셸을 끝내면 init이 곧바로 새 셸을 띄운다(main.c:189-201) — "
         "시연을 반복할 수 있다.", 13)

    # 41 시연 C 캡처
    p = d.slide("시연 C 캡처: init이 찍은 0300과 0100", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · 수정 없음 · 캡처 날짜(확보 시 기입) — 미확보: 예상 출력(실측 아님) · "
                "pid 값은 예시")
    d.placeholder_output(p, 1100, 4100, 15400, 10500,
                         "[/usr/root]# exit 3\n"
                         "\n"
                         "child 4 died with code 0300\n"
                         "[/usr/root]# kill -9 $$\n"
                         "\n"
                         "child 7 died with code 0100\n"
                         "[/usr/root]#",
                         "05-init-died-code.png")
    d.placeholder_output(p, 16900, 4100, 15700, 10500,
                         "[/usr/root]# status\n"
                         "exit(3)  -> 0300\n"
                         "SIGKILL  -> 0100\n"
                         "SIGINT   -> 0002\n"
                         "(gdb) p/x (*p)->exit_code\n"
                         "$1 = 0x100",
                         "06-status-raw.png")

    # 42 관찰 vs 추론
    p = d.slide("관찰 vs 추론 — 오늘 화면에서 무엇이 실측인가", K.S_DEMO,
                "공통 규격 §7 — 실제 관찰(캡처)과 코드 추론을 구분 · 신규 캡처 01–06 확보 시 이 표를 갱신")
    d.table(p, 1100, 4300, [15750, 15750], [
        ["실제 관찰 (캡처)", "코드 추론 (소스에서 계산)"],
        ["01회차 기존 기록: ls 뒤에 프롬프트가 돌아옴 (05장)", "state 0 → 3, 부모 signal = 0x10000 (19·25장)"],
        ["06회차 기존 기록: init·셸 state=1 (39장)", "exit_code 값 0x0300 · 0x0100 · 0x0002 (26–30장)"],
        ["(예정) GDB: do_exit · release 전후 (37장)", "WIFSIGNALED · WTERMSIG 해석 결과 (29–30장)"],
        ["(예정) show_stat의 state=3 행 (39장)", "cutime이 wait 시점에만 늘어남 (34–35장)"],
        ["(예정) init의 died with code 0300 · 0100 (41장)", "STOPPED 갈래 도달 불가 (24장)"],
    ], row_h=1200, size=14)
    para(d, p, 1100, 11800, 31500, 2800,
         "말할 때: '캡처에서 보이는 것'과 '코드를 읽으면 그렇게 된다'를 문장으로 구분한다. "
         "lab/ 줄 번호(GDB 화면)와 src/ 줄 번호(슬라이드 인용)를 섞지 않는다.", 15)

    # 43–44 libc 종료와 시스템 콜 종료 · exec 실패 자식의 오류 경로
    A.exit_stdio(d)

    # ── 정답 45 ───────────────────────────────────────────────
    p = d.slide("질문의 답: 자식이 죽으면 부모는 어떻게 아는가", K.S_ANS,
                "kernel/exit.c:130-132·93·171-178·110 · kernel/sched.c:117-119 · init/main.c:202-204 — "
                "19·25장 상태도를 네 줄로")
    ans = [("1 — 좀비로 남는다", "do_exit가 자원을 반납하고\nZOMBIE · exit_code 보관\n(exit.c:130-131)"),
           ("2 — 비트 하나", "tell_father가 부모 signal에\nSIGCHLD 비트 0x10000\n(exit.c:93)"),
           ("3 — 깨우기", "schedule()이 비트를 보고\n잠든 부모를 RUNNING으로\n(sched.c:117-119)"),
           ("4 — 수거", "sys_waitpid goto repeat\n→ release · exit_code를\n사용자 메모리에 (171-178)")]
    for i, (t, sub) in enumerate(ans):
        x = 1100 + i * 8000
        nbox(d, p, x, 4300, 7500, 3600, t, sub, K.ORANGE if i == 1 else K.PAPER, s1=17, s2=13)
        if i < 3:
            arrow(d, p, x + 7520, 5600, ">", 18, K.TEAL, 480)
    qbox(d, p, 1100, 8500, 15400, 3600, "부모가 없으면",
         "부모가 먼저 죽으면 father=1(exit.c:110) — init의 wait 루프(main.c:202-204)가 대신 거둔다.",
         K.TEAL, 14)
    qbox(d, p, 17200, 8500, 15400, 3600, "부모가 wait하지 않으면",
         "알림(비트)은 왔지만 수거가 없다 — ZOMBIE가 슬롯을 계속 차지한다(19장).",
         K.TEAL, 14)
    d.banner(p, "부모는 '알림'을 받는 게 아니라 깨어나서 직접 '찾는다' — 비트는 깨울 계기일 뿐", 12700, 20)

    # ── 정리 44–45 ────────────────────────────────────────────
    p = d.slide("현대 커널과의 차이 (1장)", K.S_WRAP,
                "'Linux 0.11에는 없다/다르다' 명시(00-common §1) · 상세 비교는 19회차")
    d.table(p, 1100, 4300, [15750, 15750], [
        ["Linux 0.11 (1991)", "현대 커널"],
        ["state 하나에 TASK_ZOMBIE(3)", "exit_state 분리: EXIT_ZOMBIE · EXIT_DEAD"],
        ["waitpid 하나 · 옵션 WNOHANG/WUNTRACED", "wait4 · waitid · pidfd(pidfd_open/waitid P_PIDFD)"],
        ["고아는 무조건 init(task[1])", "init 또는 subreaper(PR_SET_CHILD_SUBREAPER)"],
        ["시그널 종료 = 1<<(signr-1) — WTERMSIG 대부분 틀림", "하위 7비트에 시그널 번호 그대로 — 매크로와 일치"],
        ["SIGCHLD는 무시돼도 좀비가 남음", "SIGCHLD를 SIG_IGN하면 자동 수거"],
        ["슬롯 64개(NR_TASKS)", "pid_max까지 동적 할당"],
    ], row_h=1250, size=14)
    d.banner(p, "두 단계 종료(스스로 반납 + 부모가 수거)라는 뼈대는 그대로 — 바뀐 것은 해석과 편의", 13600, 18)

    p = d.slide("흔한 오해 다섯 가지", K.S_WRAP,
                "계획 §8 — 오해 ↔ 사실 · 근거 줄 번호 포함")
    myths = [
        ("'좀비는 버그다'", "부모에게 exit_code·시간을 넘기기 위한 설계 (exit.c:130-131, 172-175)."),
        ("'SIGCHLD가 부모를 깨운다'", "tell_father는 비트만 켠다(exit.c:93). 깨우는 것은 schedule()(sched.c:117-119)."),
        ("'exit하면 메모리가 다 사라진다'", "task_struct 페이지와 task[] 슬롯은 남는다 — release(19-33)까지."),
        ("'0.11의 WIFSIGNALED로 kill 원인을 안다'", "1<<(signr-1) 인코딩 때문에 대부분 틀린 값 (30장)."),
        ("'wait()은 모든 후손을 거둔다'", "내 자식만 — father == current->pid (exit.c:153)."),
    ]
    for i, (m, f) in enumerate(myths):
        x = 1100 + (i % 2) * 15950
        y = 4300 + (i // 2) * 3450
        qbox(d, p, x, y, 15550, 3200, "오해 — " + m, "사실 — " + f, K.ORANGE if i % 2 == 0 else K.TEAL, 14)
    qbox(d, p, 1100 + 15950, 4300 + 2 * 3450, 15550, 3200, "공통 뿌리",
         "알림(비트)과 깨우기(schedule)와 수거(release)가 서로 다른 주체·시점이다.", K.PAPER, 14)

    # ── 확인 46–47 ────────────────────────────────────────────
    quiz = [
        ("Q1", "do_exit()는 왜 자기 task_struct 페이지를 free_page하지 않는가?"),
        ("Q2", "부모가 waitpid(pid,&st,0)로 자고 있다. 자식의 tell_father가 실행된 직후 부모의 state는?"),
        ("Q3", "0.11에서 kill -9로 죽은 자식에 대해 부모가 받은 st는 무엇이고, wait.h 매크로로 어떻게 해석되는가?"),
        ("Q4", "waitpid(-1,&st,WNOHANG)이 0을 반환했다. 자식들의 상태는?"),
    ]
    p = d.slide("이해 확인 질문", K.S_QUIZ,
                "4문항 — 질문만 먼저, 정답과 근거 줄 번호는 다음 장(47)")
    for i, (t, q) in enumerate(quiz):
        qrow(d, p, 1100, 4300 + i * 2600, 31500, 2350, t, q, K.TEAL, 17)

    answers = [
        ("A1", "그 페이지 위의 커널 스택에서 지금 실행 중이고, 부모가 읽을 exit_code·utime·stime도 거기 있다. "
               "해제는 부모의 sys_waitpid → release()(exit.c:176, 19-33). 부모를 못 찾는 예외(98-99)만 release(current)."),
        ("A2", "아직 TASK_INTERRUPTIBLE(1). tell_father는 SIGCHLD 비트만 켠다(exit.c:93). "
               "다음 schedule() — 자식 do_exit의 133행 호출 — 이 sched.c:117-119에서 RUNNING으로 바꾼다."),
        ("A3", "do_exit(1<<(9-1)) → st=0x0100(signal.c:100). 하위 바이트 0이라 WIFEXITED 의도대로면 참, WEXITSTATUS=1, "
               "WIFSIGNALED는 0xFF<0xFF가 거짓(wait.h:15, 18) — 'exit(1)'처럼 보인다. WIFEXITED는 괄호 불일치(13)로 컴파일도 안 된다."),
        ("A4", "살아 있는(ZOMBIE도 STOPPED도 아닌) 자식이 최소 하나 있고 거둘 ZOMBIE는 없다 — flag=1(179-181), "
               "WNOHANG이면 즉시 0(185-186). 자식이 아예 없으면 -ECHILD(194) → errno=ECHILD, -1."),
    ]
    p = d.slide("이해 확인 정답", K.S_QUIZ,
                "정답과 근거 줄 번호 — src/ 기준 (계획 §6)")
    for i, (t, a) in enumerate(answers):
        qrow(d, p, 1100, 4300 + i * 2600, 31500, 2450, t, a, K.ORANGE, 14)

    # ── 정리 48 ───────────────────────────────────────────────
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "다음 12회차 — 핸들러는 누가, 어느 스택에서, 언제 호출하는가? · do_signal(signal.c:82) · "
                "ret_from_sys_call(system_call.s:101)")
    d.cards(p, [
        ("오늘 네 조각",
         "do_exit — 반납 후 ZOMBIE\ntell_father — 비트 0x10000\n"
         "sys_waitpid — 찾고·자고·수거\nexit_code — n<<8 · 비트 · 11"),
        ("12회차 예고",
         "오늘 SIGCHLD는\n비트 하나였다.\n\n핸들러를 등록하면\n그 비트는 누가, 어느 스택에서,\n"
         "언제 함수 호출로 바뀌는가?"),
        ("파트 D «프로그램의 일생»",
         "07 fork → 10 exec →\n11 exit·wait → 12 시그널\n\n«프로세스 생애» 축의\n마지막 한 장이 남았다"),
    ], y=4400, h=8600)
    d.banner(p, "자식의 죽음 = 비트 하나 — 12회차에서 그 비트가 함수 호출이 되는 길을 본다", 13600, 19)


if __name__ == "__main__":
    K.run(globals())

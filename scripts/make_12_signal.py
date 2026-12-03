#!/usr/bin/env python3
"""12회차 덱 — 시그널 (output/12-signal.pptx)

계획: materials/slide-plans/12-signal.md + 00-additions.md (보강 1장 · §3 앞부분 명세 ·
§4 시각자료 · §5 캡처 5종 · §6 이해 확인 · §8 오해 금지).
원천: materials/course-plan.md `# 12. 시그널`. 옛 10회차(종료·대기·시그널)
scripts/make_10_exit_signal.py 의 시그널 부분을 읽어 재구성했다(그 파일은 수정하지 않음).
유형→단계: 배경→S_BG · 코드→S_CODE · 상태도→S_STATE · 비교→S_CMP ·
시연/캡처→S_DEMO · 정답→S_ANS · 확인→S_QUIZ · 정리→S_WRAP.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A

SESSION = dict(
    no="12", total=47, slug="12-signal",
    part_no="D", part="«프로그램의 일생»",
    title="12. 시그널",
    question="핸들러는 누가, 어느 스택에서, 언제 호출하는가?",
    done=11,
    today_line="보내는 쪽은 비트 하나, 받는 쪽은 복귀 직전 — iret 목적지를 고쳐 쓰는 시그널",
    next_lines=[
        "11 → 12   tell_father 가 켠 SIGCHLD 비트(exit.c:93) → 그 비트에 사용자 함수를 걸면 누가 그 함수를 부르는가",
        "12 → 13   프로세스 축 마무리 → I/O 축 시작: read() 가 디스크에 실제로 접근하는 때는 언제인가 (버퍼 캐시)",
        "이후 연결 — 16 파이프(SIGPIPE) · 17 터미널(Ctrl-C → tty_intr) · 18 세션(SIGHUP · tty->pgrp)",
    ],
    road_note=("세 낱말에 오늘 답할 소스를 미리 놓는다 — 누가: do_signal(signal.c:104) · "
               "어느 스택: 사용자 스택 7~8워드(signal.c:105-117) · 언제: ret_from_sys_call"
                "(system_call.s:101-120). 답은 43장 '정답'에서 다시 만난다."),
    STRUCT=dict(
        teal=["proc", "entry"],
        today=[("kernel/exit.c", "send_sig·sys_kill"),
               ("kernel/sched.c", "alarm·깨우기"),
               ("kernel/system_call.s", "ret_from_sys_call"),
               ("kernel/signal.c", "do_signal")],
        flow="kill → send_sig(비트) → schedule 깨움 → ret_from_sys_call → do_signal → iret",
        up="↑ iret 목적지 = 핸들러",
        user="sig1.c — signal · kill · alarm · pause",
    ),
)

CHECKS = dict(
    captions={
        5: "src/kernel/exit.c:83-95",
        12: "src/include/linux/sched.h:78-92",
        13: "src/kernel/signal.c:48-61",
        14: "src/kernel/signal.c:63-80",
        17: "src/kernel/exit.c:35-44",
        18: "src/kernel/exit.c:73-79",
        21: "src/kernel/system_call.s:101-108",
        22: "src/kernel/system_call.s:109-120",
        23: "src/kernel/signal.c:82-85",
        24: "src/kernel/signal.c:93-103",
        25: "src/kernel/signal.c:104-118",
        30: "src/kernel/sched.c:23-24",
        31: "src/kernel/signal.c:15-26",
        33: "src/kernel/sched.c:338-346",
    },
    required=[
        "dangling else", "send_sig", "sys_kill", "do_signal", "ret_from_sys_call",
        "sa_restorer", "SA_ONESHOT", "SA_NOMASK", "SIG_DFL", "SIG_IGN", "bsfl", "btrl",
        "_BLOCKABLE", "sgetmask", "ssetmask", "sys_alarm", "sys_pause", "-EINTR",
        "SIGKILL", "SIGCHLD", "SIGALRM", "pending", "blocked", "put_fs_long",
        "verify_area", "tell_father", "kill_session", "tty_intr", "write_pipe",
        "math_emulate", "build/source-changes.patch", "lab/kernel/exit.c:73-79",
        "아무것도 보내지 않고", "-EINVAL", "exec.c:322-323", "fork.c:86",
        "___sig_restore", "7워드", "8워드", "사용자 스택", "코드 추론",
    ],
    prereq=[
        ("send_sig", "src/kernel/exit.c:73-79"),
        ("SA_NOMASK", "src/kernel/signal.c:104-118"),
        ("ret_from_sys_call", "src/kernel/signal.c:82-85"),
        ("blocked", "src/kernel/system_call.s:109-120"),
    ],
    structure_nodes=["system_call.s", "signal.c", "exit.c", "sched.c"],
    capture_slides=[37, 38, 40],
)


# ── 로컬 도우미 (deckkit 불변 — 10회차 스크립트의 도우미를 옮겨 왔다) ─────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈. ASCII 단어 중간은 끊지 않는다."""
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
    """줄바꿈 후 높이에 맞을 때까지 글자를 줄인다."""
    s = size
    while s > 10:
        wrapped = wrap_kr(text, w * 0.95, s)
        if wrapped.count("\n") + 1 <= max(1, (h - 100) // int(s * 52)):
            break
        s -= 1
    d.text(p, x, y, w, h, wrap_kr(text, w * 0.95, s), s, color, bold)


def pane(d, p, x, y, w, h, caption, body, size=12, cap=K.TEAL):
    d.shape(p, x, y, w, h, 0x071A24)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1050, w - 700, h - 1250, body, size, K.PAPER, mono=True)


def auto_pane(d, p, x, y, w, h, caption, text, start=13, cap=K.TEAL):
    lines = text.split("\n")

    def fits(s):
        return (1050 + len(lines) * s * 46 <= h - 150
                and max((K.text_width(l, s) for l in lines), default=0)
                <= (w - 800) * 1.05)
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
    s1v = K.fit_size(l1, s1, w - 400, min_size=9)
    ty = y + 180 if l2 else y + (h - int(s1v * 40)) // 2
    d.text(p, x + 200, ty, w - 400, int(s1v * 45), l1, s1v, c1, True)
    if l2:
        body_y = ty + int(s1v * 48)
        para(d, p, x + 200, body_y, w - 400, y + h - body_y - 60, l2, s2, c2v)


def arrow(d, p, x, y, glyph="→", size=22, color=K.TEAL, w=900, h=800):
    d.text(p, x, y, w, h, glyph, size, color, True)


def grid(d, p, x, y, widths, rows, heights, size=13):
    """표 — 셀마다 줄바꿈·축소. heights 는 행별 높이 목록(또는 정수)."""
    if isinstance(heights, int):
        heights = [heights] * len(rows)
    cy = y
    for r, row in enumerate(rows):
        head = r == 0
        h = heights[r]
        fill = K.TEAL if head else (0x183340 if r % 2 else 0x142E3A)
        cx = x
        for c, cell in enumerate(row):
            w = widths[c]
            d.shape(p, cx, cy, w, h, fill)
            s = size
            while s > 9:
                wrapped = wrap_kr(cell, (w - 440) * 0.95, s)
                if (wrapped.count("\n") + 1) * s * 50 <= h - 160:
                    break
                s -= 1
            d.text(p, cx + 220, cy + 110, w - 440, h - 160, wrapped, s,
                   K.INK if head else K.PAPER, head)
            cx += w
        cy += h
    return cy


def ban(d, p, text, size=19, y=14800):
    s = size
    while s > 12 and K.text_width(text, s) > 30500 * 1.75:
        s -= 1
    d.banner(p, wrap_kr(text, 30000, s), y, s)


def cards_sz(d, p, cards, y, h, t_size=17, b_size=14):
    gap, total = 600, 31500
    width = (total - gap * (len(cards) - 1)) // len(cards)
    for i, (title, body) in enumerate(cards):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL if i % 2 == 0 else K.ORANGE)
        tsize = min((K.fit_size(line, t_size, width - 1100, min_size=10)
                     for line in title.split("\n")), default=t_size)
        d.text(p, x + 550, y + 600, width - 1100, 1700, title, tsize, K.INK, True)
        para(d, p, x + 550, y + 2200, width - 1100, h - 2400, body, b_size, K.INK)


def src_panel(d, p, path, start, end, x, y, w, h, size=12, caption_extra=""):
    """d.code_panel 과 같은 모양·캡션. 차이: '*(&eip)'·'*p = *current' 처럼 '*'로
    시작하는 C 문장을 블록 주석 연속 줄로 오인해 지우지 않는다 (deckkit.code_lines 우회)."""
    lines = (K.ROOT / path).read_text().splitlines()
    limit = min(76, 18000 // int(size * 27.5))
    shown = []
    for i in range(start, end + 1):
        line = lines[i - 1].expandtabs(4)
        for marker in ("/*", "//"):
            line = line.split(marker, 1)[0]
        st = line.lstrip()
        if st.startswith("*") and (len(st) == 1 or st[1] in " \t/"):
            line = ""
        entry = f"{i:3}  {line}".rstrip()
        if len(entry) > limit:
            entry = entry[:limit - 2].rstrip() + " …"
        shown.append(entry)
    d.shape(p, x, y, w, h, 0x071A24)
    caption = f"{path}:{start}-{end}  / 인라인 주석 생략"
    if caption_extra:
        caption += f"  ·  {caption_extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, "\n".join(shown), size, K.PAPER, mono=True)


def code_c(d, p, x, y, w, h, caption, src, start=13):
    """수업용 사용자 예제 C 코드 패널 (원본 src 아님)."""
    auto_pane(d, p, x, y, w, h, caption, src, start)


# ── 본문 ─────────────────────────────────────────────────────
def populate(d):
    # 05 11회차 복습
    p = d.slide("11회차 복습: SIGCHLD는 비트였다", K.S_BG,
                "kernel/exit.c:83-95(tell_father) · 184-193(sys_waitpid 대기) · kernel/sched.c:117-119(깨우기)")
    d.code_panel(p, "src/kernel/exit.c", 83, 95, 1100, 4400, 15200, 8800, size=11,
                 caption_extra="tell_father — 부모의 SIGCHLD 비트")
    d.code_panel(p, "src/kernel/exit.c", 184, 193, 17000, 4400, 15600, 7000, size=11,
                 caption_extra="sys_waitpid — 깨면 SIGCHLD만 지운다")
    para(d, p, 17000, 11700, 15600, 2700,
         "① 자식의 do_exit → tell_father 가 부모 task_struct.signal 에 1<<(SIGCHLD-1) = 0x10000 (exit.c:93)\n"
         "② schedule() 이 그 비트를 보고 INTERRUPTIBLE 부모를 RUNNING 으로 (sched.c:117-119)\n"
         "③ waitpid 는 SIGCHLD 비트를 지우고, 다른 비트가 남았으면 -EINTR (189-192)", 13)
    ban(d, p, "11회차에서 SIGCHLD는 '부모를 깨우는 비트'였다 — 오늘: 그 비트에 사용자 함수를 걸면 누가 그 함수를 부르는가?")

    # 06 0.11의 시그널 — 플래그 32개
    p = d.slide("0.11의 시그널: 플래그 32개", K.S_BG,
                "include/linux/sched.h:83 · include/signal.h:6-10, 12-34, 36 — 번호 n = 비트 n−1 · pending 용어 첫 등장")
    names = {1: "HUP", 2: "INT", 3: "QUIT", 4: "ILL", 5: "TRAP", 6: "ABRT", 7: "UNUSED",
             8: "FPE", 9: "KILL", 10: "USR1", 11: "SEGV", 12: "USR2", 13: "PIPE",
             14: "ALRM", 15: "TERM", 16: "STKFLT", 17: "CHLD", 18: "CONT", 19: "STOP",
             20: "TSTP", 21: "TTIN", 22: "TTOU"}
    d.text(p, 1100, 4150, 31500, 550,
           "task_struct.signal — long 하나 (sched.h:83) · 칸 = 비트 번호 · 아래 = 시그널 번호·이름 (signal.h:12-34)",
           13, K.TEAL, True)
    hot = {2: K.ORANGE, 14: K.ORANGE, 17: K.ORANGE, 9: K.TEAL}
    for row in range(2):
        for i in range(16):
            bit = row * 16 + i
            sig = bit + 1
            x, y = 1100 + i * 1970, 4900 + row * 1850
            if sig in hot:
                d.shape(p, x, y, 1880, 1700, hot[sig])
                c1 = c2 = K.INK
            elif sig in names:
                d.outline(p, x, y, 1880, 1700, K.MUTED, 50)
                c1, c2 = K.PAPER, K.MUTED
            else:
                d.outline(p, x, y, 1880, 1700, 0x2A4653, 40)
                c1 = c2 = 0x5C7380
            d.text(p, x + 120, y + 120, 1640, 500, f"bit {bit}", 11, c1, True)
            d.text(p, x + 120, y + 700, 1640, 450, f"{sig}", 13, c1, True)
            lab = names.get(sig, "—")
            d.text(p, x + 120, y + 1180, 1640, 450, lab,
                   K.fit_size(lab, 10, 1640, min_size=8), c2)
    para(d, p, 1100, 8700, 15200, 5800,
         "SIGINT=2 → bit1 = 0x2 · SIGALRM=14 → bit13 = 0x2000 · SIGCHLD=17 → bit16 = 0x10000 "
         "(오늘 관찰할 값, ORANGE) · SIGKILL=9 → bit8 = 0x100 (TEAL, 30장)\n\n"
         "23~32번은 이름이 없다 — 비트 자리만 있다. 7번은 SIGUNUSED, 16번은 SIGSTKFLT.", 14)
    para(d, p, 17000, 8700, 15600, 5800,
         "큐가 없다 — 처리 전에 같은 시그널이 두 번 오면 한 번이다(비트 OR).\n"
         "데이터가 없다 — 누가 보냈는지 받는 쪽은 모른다(siginfo 없음).\n"
         "pending = 켜져 있지만 아직 처리 전인 비트.\n\n"
         "signal.h:36 원문: \"Ok, I haven't implemented sigactions, but trying to keep headers POSIX\" "
         "— 헤더만 POSIX 모양이다.", 14)
    ban(d, p, "0.11의 시그널은 메시지가 아니라 32비트 플래그 하나다 — 보내기 = 비트 켜기, 받기 = 비트 검사")

    # 07 사용자 예제 1
    p = d.slide("사용자 예제 1: 핸들러와 pause", K.S_CODE,
                "수업용 lab 추가 프로그램 sig1.c (원본 src 아님) · kernel/signal.c:56(SA_ONESHOT) · 기대 출력은 코드 추론")
    code_c(d, p, 1100, 4400, 16500, 10100,
           "sig1.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
           "#include <signal.h>\n#include <stdio.h>\n#include <unistd.h>\n\n"
           "void h(int n) { write(1, \"got\\n\", 4); }\n\n"
           "int main(void)\n{\n"
           "    signal(SIGINT, h);\n"
           "    printf(\"pid=%d\\n\", getpid());\n"
           "    pause();          /* 1번째 SIGINT 대기 */\n"
           "    printf(\"back\\n\");\n"
           "    pause();          /* 2번째 SIGINT 는? */\n"
           "    printf(\"never\\n\");\n"
           "    return 0;\n}", 13)
    para(d, p, 18300, 4400, 14300, 10100,
         "다른 셸에서: kill -2 <pid>\n\n"
         "기대(코드 추론):\n  got   ← 핸들러\n  back  ← pause() 가 0으로 반환\n\n"
         "두 번째 kill -2 는?\n"
         "sys_signal 이 SA_ONESHOT 을 고정(signal.c:56) → 첫 전달 때 sa_handler 가 SIG_DFL 로 "
         "돌아갔다(102-103) → 기본 처분 = 종료. never 는 찍히지 않는다.\n\n"
         "오늘 이 프로그램 하나로 '누가·어느 스택·언제'를 끝까지 따라간다(시연 A).", 14)
    ban(d, p, "signal() 로 건 핸들러는 0.11에서 '한 번용'이다 — 계속 받으려면 핸들러 안에서 다시 등록한다")

    # 08 사용자 예제 2
    p = d.slide("사용자 예제 2: alarm + pause = sleep", K.S_CODE,
                "수업용 sig2.c (원본 src 아님) · kernel/sched.c:338-346(sys_alarm) · signal.c:96-100(기본 처분) · 33장에서 상세")
    code_c(d, p, 1100, 4400, 16500, 7600,
           "sig2.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
           "void h(int n) { write(1, \"alarm\\n\", 6); }\n\n"
           "int main(void)\n{\n"
           "    signal(SIGALRM, h);\n"
           "    alarm(2);         /* 2초 = 200 jiffies */\n"
           "    pause();\n"
           "    printf(\"woke\\n\");\n"
           "    return 0;\n}", 13)
    para(d, p, 18300, 4400, 14300, 7600,
         "기대(코드 추론): 약 2초 뒤 alarm → woke.\n\n"
         "signal(SIGALRM, h) 줄을 지우면? SIGALRM 기본 처분 = 종료 — "
         "do_exit(1<<13) (signal.c:96-100). 종료 상태 해석은 11회차를 가리킨다.", 14)
    nbox(d, p, 1100, 12300, 31500, 2200,
         "0.11에는 sleep 시스템 콜이 없다 (include/unistd.h 의 __NR 목록)",
         "라이브러리 sleep() 은 일반적으로 이 조합(alarm + pause)으로 만든다 — 게스트 libc 구현은 미확인, 일반론으로만",
         K.INK, K.TEAL, K.PAPER, s1=15, s2=13)
    ban(d, p, "alarm 은 타이머 인터럽트가 아니라 schedule() 안의 비교로 SIGALRM 을 켠다 — 33장과 시연 B")

    # 09 사용자 예제 3
    p = d.slide("사용자 예제 3: kill과 waitpid", K.S_CODE,
                "수업용 sig3.c (원본 src 아님) · kernel/signal.c:100 do_exit(1<<(signr-1)) · 종료 상태 인코딩은 11회차")
    code_c(d, p, 1100, 4400, 16500, 9200,
           "sig3.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
           "int main(void)\n{\n"
           "    int pid, st;\n\n"
           "    if (!(pid = fork()))\n"
           "        for (;;) pause();   /* 자식: 대기 */\n"
           "    kill(pid, SIGTERM);\n"
           "    waitpid(pid, &st, 0);\n"
           "    printf(\"%04x\\n\", st);  /* 기대 4000 */\n"
           "    return 0;\n}", 13)
    para(d, p, 18300, 4400, 14300, 9200,
         "기대(코드 추론): 4000\n\n"
         "SIGTERM=15, 자식은 핸들러가 없다 → do_signal 의 SIG_DFL 갈래 → "
         "do_exit(1<<(15-1)) = do_exit(0x4000) → waitpid 가 exit_code 0x4000 을 그대로 돌려준다.\n\n"
         "현대식으로 '시그널 15로 죽음'(0x000f)이 아니라 'exit 0x40'처럼 읽힌다 — "
         "해석은 11회차에서 했다. 오늘은 경로만 본다.\n\n"
         "kill 이 반환된 순간 자식은 아직 살아 있다 — 비트만 켜졌다(17장).", 14)
    ban(d, p, "kill → 비트 · 자식의 다음 커널 복귀 → do_signal → do_exit → 부모 waitpid — 11회차와 오늘이 만나는 곳")

    # 10 사용자 예제 4
    p = d.slide("사용자 예제 4: SIGCHLD 핸들러", K.S_CODE,
                "수업용 sig4.c (원본 src 아님) · kernel/signal.c:97-98(SIGCHLD 기본 = 무시) · 자동 수거 코드는 0.11에 없음")
    code_c(d, p, 1100, 4400, 16500, 10100,
           "sig4.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
           "void h(int n)\n{\n"
           "    int st;\n"
           "    signal(SIGCHLD, h);       /* (1) ONESHOT → 재등록 */\n"
           "    while (waitpid(-1, &st, WNOHANG) > 0)\n"
           "        ;                     /* (2) 모인 좀비 전부 */\n"
           "}\n\n"
           "int main(void)\n{\n"
           "    signal(SIGCHLD, h);\n"
           "    if (!fork()) _exit(1);\n"
           "    if (!fork()) _exit(2);\n"
           "    for (;;) pause();\n}", 13)
    para(d, p, 18300, 4400, 14300, 10100,
         "0.11 특성 두 가지\n\n"
         "(1) signal() = SA_ONESHOT — 한 번 받으면 SIG_DFL 로 돌아간다 → 핸들러 안에서 다시 건다.\n\n"
         "(2) 비트라서 합쳐진다 — 두 자식이 거의 동시에 죽으면 SIGCHLD 는 한 번만 처리될 수 있다 "
         "→ WNOHANG 루프로 남은 좀비까지 거둔다.\n\n"
         "참고: SIG_DFL 인 SIGCHLD 는 do_signal 이 그냥 반환한다(signal.c:97-98). "
         "SIG_IGN 이어도 자동 수거는 없다 — 그런 코드가 0.11에 없다.", 14)
    ban(d, p, "핸들러 재등록 + WNOHANG 루프 — 둘 다 '0.11 시그널은 한 번용 비트'라는 사실에서 나온다")

    # 11 사용자 API → 시스템 콜 지도
    p = d.slide("사용자 API → 시스템 콜 지도", K.S_CODE,
                "include/unistd.h:87, 89, 97, 108, 127-129 · include/linux/sched.h:83-85, 92 · include/signal.h:55-66")
    grid(d, p, 1100, 4300, [7600, 2400, 6600, 7400, 7500], [
        ["libc 함수", "__NR", "sys_*", "바뀌는 task_struct 필드", "소스"],
        ["signal(sig, fn)", "48", "sys_signal", "sigaction[sig-1]", "kernel/signal.c:48-61"],
        ["sigaction(sig, &act, &old)", "67", "sys_sigaction", "sigaction[sig-1]", "kernel/signal.c:63-80"],
        ["kill(pid, sig)", "37", "sys_kill → send_sig", "대상의 signal", "kernel/exit.c:35-81"],
        ["alarm(sec)", "27", "sys_alarm", "alarm", "kernel/sched.c:338-346"],
        ["pause()", "29", "sys_pause", "state = INTERRUPTIBLE", "kernel/sched.c:144-149"],
        ["sgetmask() / ssetmask(m)", "68 / 69", "sys_sgetmask / sys_ssetmask", "blocked", "kernel/signal.c:15-26"],
        ["sigprocmask · sigpending · sigsuspend", "—", "없음", "—", "signal.h:63-65 선언만"],
    ], [950] + [960] * 6 + [1150], size=14)
    para(d, p, 1100, 12400, 31500, 2300,
         "게스트 이미지 문자열에 ___sig_restore · ___masksig_restore · ___sgetmask · ___ssetmask 심볼이 보인다 "
         "(문자열만 확인, 디스어셈블 미확인 — 27장·시연 A에서 x/8i 로 확인). "
         "커널 src/lib/ 에는 시그널 관련 파일이 없다.", 13, K.MUTED)
    ban(d, p, "사용자 호출 7종이 바꾸는 것은 결국 task_struct 의 네 필드 — signal · sigaction[32] · blocked · alarm")

    # 12 task_struct 필드와 오프셋
    p = d.slide("task_struct의 시그널 필드와 오프셋", K.S_CODE,
                "include/linux/sched.h:78-92 · kernel/system_call.s:48-59 — 어셈블리가 오프셋을 하드코딩한다")
    d.code_panel(p, "src/include/linux/sched.h", 78, 92, 1100, 4400, 15200, 8000, size=11,
                 caption_extra="\"hardcoded - don't touch\"")
    d.code_panel(p, "src/kernel/system_call.s", 48, 59, 17000, 4400, 15600, 8000, size=11,
                 caption_extra="ret_from_sys_call 이 쓰는 상수")
    segs = [("state", "0", 2600), ("counter", "4", 2600), ("priority", "8", 2600),
            ("signal", "12", 3200), ("sigaction[32]  16 … 527  (16바이트 × 32)", "16", 13500),
            ("blocked", "528 = 33*16", 4200)]
    x = 1100
    for name, off, w in segs:
        hl = name in ("signal", "blocked") or name.startswith("sigaction")
        nbox(d, p, x, 12700, w - 100, 1700, name, f"+{off}", K.TEAL if hl else None,
             K.INK if hl else K.MUTED, s1=13, s2=11)
        x += w
    ban(d, p, "구조체를 바꾸면 system_call.s 의 상수도 바꿔야 한다 — 20회차 커널 수정 실습의 경고", 17)

    # 13 sys_signal
    p = d.slide("등록 1: sys_signal", K.S_CODE,
                "kernel/signal.c:48-61 · include/unistd.h:153-156(음수 → errno) · include/errno.h:20(EPERM=1)")
    d.code(p, "src/kernel/signal.c", 48, 61, wrap_kr(
        "52-53 — 1~32 이고 SIGKILL 이 아니어야\n거부하면 -1 그대로 → libc 가 errno = 1 (EPERM)\n\n"
        "55 — sa_mask = 0\n56 — sa_flags = SA_ONESHOT | SA_NOMASK 고정\n"
        "57 — sa_restorer = 세 번째 인자\n\n"
        "사용자 signal(sig, fn) 은 인자가 둘 → libc 가 restorer 를 채워 넣는다(추론 — 11장 심볼 근거)\n\n"
        "58-60 — 이전 sa_handler 를 돌려준다", 9600, 14), size=13, expl_size=14)
    ban(d, p, "signal() = 'ONESHOT·NOMASK 고정 + 이전 핸들러 반환' — 프레임은 7워드가 된다(25장)")

    # 14 sys_sigaction
    p = d.slide("등록 2: sys_sigaction", K.S_CODE,
                "kernel/signal.c:63-80 · 28-46(save_old/get_new — 사용자 메모리 바이트 복사)")
    d.code_panel(p, "src/kernel/signal.c", 63, 80, 1100, 4400, 17500, 10100, size=11,
                 caption_extra="sigaction 본체")
    d.code_panel(p, "src/kernel/signal.c", 40, 46, 19200, 4400, 13400, 4400, size=11,
                 caption_extra="get_new — 16바이트")
    para(d, p, 19200, 9100, 13400, 5400,
         "70 — 이전 값을 tmp 에 보관\n"
         "71-72 — 사용자 구조체 16바이트를 sigaction[signum-1] 에 직접 복사\n"
         "73-74 — oldaction 이 있으면 save_old (verify_area 포함)\n"
         "75-78 — SA_NOMASK 면 sa_mask = 0, 아니면 자기 번호 비트를 sa_mask 에 추가 → "
         "핸들러 실행 중 같은 시그널 차단\n"
         "플래그는 사용자가 정한다 → ONESHOT 없이 등록 가능", 13)
    ban(d, p, "sigaction() 은 '구조체 통째 복사 + 자기 번호 마스크' — NOMASK 가 없으면 프레임은 8워드")

    # 15 비교: signal vs sigaction
    p = d.slide("비교: signal vs sigaction (범위: 핸들러 등록 시스템 콜 전부)", K.S_CMP,
                "kernel/signal.c:48-61 · 63-80 · 105 — 0.11 에서 sigaction[] 을 바꾸는 시스템 콜은 이 둘뿐 (exec 리셋은 32장)")
    grid(d, p, 1100, 4300, [6300, 12600, 12600], [
        ["축", "sys_signal (48)", "sys_sigaction (67)"],
        ["sa_flags", "SA_ONESHOT | SA_NOMASK 고정 (56)", "사용자 지정 (get_new 로 복사)"],
        ["sa_mask", "0 (55)", "사용자값 + 자기 번호 비트 (78) · SA_NOMASK 면 0 (76)"],
        ["restorer 출처", "세 번째 인자 restorer (57) — libc 가 채움", "구조체 필드 sa_restorer"],
        ["반환값", "이전 sa_handler (58-60)", "0 · 이전 구조체는 oldaction 에 (73-74)"],
        ["SIGKILL", "-1 (52-53)", "-1 (68-69)"],
        ["SIGSTOP", "허용", "허용 — 거부 목록에 없다"],
        ["결과 프레임", "7워드 (NOMASK → longs=7, 105)", "NOMASK 없으면 8워드 — blocked 저장 칸 추가"],
    ], [950] + [1150] * 7, size=14)
    ban(d, p, "두 입구, 한 저장소 — current->sigaction[32] · 차이는 플래그·마스크·restorer 출처", 18)

    # 16 비교: 처분
    p = d.slide("비교: 처분 (범위: sa_handler 값 전부)", K.S_CMP,
                "include/signal.h:45-46 · kernel/signal.c:93-118 · fs/exec.c:322-323 — 처분과 마스크(blocked)는 다른 축: 마스크는 31장")
    grid(d, p, 1100, 4300, [5200, 9400, 5800, 5900, 5200], [
        ["sa_handler", "do_signal 동작", "SIGCHLD", "SIGKILL · SIGSTOP", "설정 경로"],
        ["SIG_DFL (0, signal.h:45)",
         "SIGCHLD 외 전부 do_exit(1<<(signr-1)) (96-101) — SIGSTOP·SIGTSTP·SIGCONT 도 정지가 아니라 종료",
         "return — 아무 일 없음 (97-98)",
         "SIGKILL 은 항상 여기 · SIGSTOP 기본 = 종료",
         "초기값 · ONESHOT 리셋 · exec 리셋"],
        ["SIG_IGN (1, signal.h:46)",
         "바로 return (94-95) — 비트는 이미 내려왔다(22장 btrl)",
         "무시 — 자동 수거 없음",
         "SIGKILL 설정 불가(52·68) · SIGSTOP 가능",
         "sys_signal · sys_sigaction"],
        ["사용자 함수 주소",
         "ONESHOT 이면 먼저 NULL(102-103) → 프레임 구성(104-118) → 사용자 모드에서 실행",
         "핸들러 호출 (비트 1개당 1회)",
         "SIGKILL 불가 · SIGSTOP 핸들러 가능(비대칭)",
         "sys_signal · sys_sigaction"],
    ], [950, 2500, 2100, 2500], size=13)
    ban(d, p, "0.11의 SIG_DFL 은 'SIGCHLD면 무시, 나머지는 종료' 하나뿐 — 현대의 Term/Core/Stop 분류를 투영하지 않는다", 17)

    # 17 보내는 쪽
    p = d.slide("보내는 쪽: send_sig와 sys_kill", K.S_CODE,
                "kernel/exit.c:35-44(send_sig) · 60-72(sys_kill 앞 두 갈래) · kernel/sched.c:117-119(깨우는 곳)")
    d.code_panel(p, "src/kernel/exit.c", 35, 44, 1100, 4400, 15200, 6600, size=12,
                 caption_extra="범위·권한 검사 → 비트 OR")
    d.code_panel(p, "src/kernel/exit.c", 60, 72, 17000, 4400, 15600, 7600, size=11,
                 caption_extra="sys_kill — pid==0 · pid>0 갈래")
    para(d, p, 1100, 11300, 15200, 3300,
         "37-38 — p 가 NULL 이거나 sig 가 1~32 밖이면 -EINVAL → 존재 확인 관용구 kill(pid, 0) 은 0.11 에서 -EINVAL\n"
         "39-42 — priv ∨ euid 일치 ∨ suser() 면 비트 OR, 아니면 -EPERM", 13)
    para(d, p, 17000, 12300, 15600, 2300,
         "대상 탐색: task[63] → task[1] 역순, task[0] 제외 · 대상 pid 가 없으면 아무 일 없이 0 (ESRCH 없음)\n"
         "보내는 쪽은 대상을 깨우지 않는다 — 깨우기는 schedule()(sched.c:117-119)", 13)
    ban(d, p, "kill 이 반환된 순간에는 아무 일도 일어나지 않았다 — 대상의 signal 비트 하나가 켜졌을 뿐", 18)

    # 18 sys_kill dangling else
    p = d.slide("sys_kill 원본의 dangling else — src vs lab", K.S_CODE,
                "kernel/exit.c:73-79 (src) · lab/kernel/exit.c:73-79 (중괄호 추가 수정본, build/source-changes.patch) — 해석은 C 문법에 따른 코드 추론")
    d.code_panel(p, "src/kernel/exit.c", 73, 79, 1100, 4400, 15200, 4500, size=11,
                 caption_extra="원본 — 중괄호 없음")
    lab_lines = (K.ROOT / "lab/kernel/exit.c").read_text().splitlines()
    lab_txt = "\n".join(f"{i:3}  {lab_lines[i - 1].expandtabs(4)}".rstrip() for i in range(73, 80))
    auto_pane(d, p, 1100, 9100, 15200, 4300,
              "lab/kernel/exit.c:73-79 — 수정본 (실행·시연용) · 73행 끝 { · 76행 앞 }", lab_txt, 11, cap=K.MUTED)
    para(d, p, 1100, 13500, 15200, 1200,
         "lab: pid==-1 은 모든 태스크, else 는 pid<-1 갈래(의도대로). 대입식 if 의 괄호 한 겹은 경고 억제용 — 동작 같음.",
         12, K.MUTED)
    auto_pane(d, p, 17000, 4400, 15600, 7000,
              "컴파일러가 묶는 실제 구조 (src) — 다시 들여쓴 것",
              "} else if (pid == -1)\n"
              "    while (--p > &FIRST_TASK)\n"
              "        if (err = send_sig(sig,*p,0))\n"
              "            retval = err;\n"
              "        else             /* ← 이 if 에 붙음 */\n"
              "            while (--p > &FIRST_TASK)\n"
              "                if (*p && (*p)->pgrp == -pid)\n"
              "                    if (err = send_sig(sig,*p,0))\n"
              "                        retval = err;\n"
              "/* pid < -1 : 받아 줄 else 가 없다 */\n"
              "return retval;          /* 0 */", 12, cap=K.ORANGE)
    para(d, p, 17000, 11600, 15600, 3100,
         "C 규칙: else 는 가장 가까운, 아직 짝 없는 if 에 붙는다(dangling else). 들여쓰기는 컴파일러에게 의미가 없다. "
         "pid==-1 갈래의 while 본문이 if…else 한 문장이 되어 'pid<-1 그룹 갈래'를 삼켰다. "
         "시연은 lab 에서 하므로 결과가 src 와 다르다.", 13)
    ban(d, p, "원본 src 에서 kill(-pgrp, sig) 는 아무것도 보내지 않고 0 을 반환한다 — 그룹 전체 전달은 lab 수정본에서만", 17)

    # 19 비교: sys_kill pid 4갈래
    p = d.slide("비교: sys_kill pid 인자 (범위: 4갈래 전부)", K.S_CMP,
                "kernel/exit.c:60-81 · lab/kernel/exit.c:73-79 · build/source-changes.patch — src 열·lab 열의 빈 슬롯 해석은 코드 추론")
    grid(d, p, 1100, 4300, [3000, 5200, 10600, 7600, 5100], [
        ["pid", "주석상 의도", "src 원본 실제", "lab 실제", "반환 (src)"],
        ["0", "내 프로세스 그룹",
         "pgrp == current->pid 인 태스크 (66) — 내가 그룹 리더일 때만 '내 그룹'과 같다 · priv=1 권한 검사 생략",
         "동일", "대상 없으면 0"],
        ["> 0", "그 pid 하나", "그대로 (69-72)", "동일", "없으면 0 — ESRCH 없음"],
        ["-1", "모든 프로세스",
         "else 가 안쪽 if 에 붙음: 위에서부터 빈 슬롯마다 -EINVAL 누적 → 처음 성공한 태스크 하나 → "
         "그 아래에서는 pgrp == 1 (= -pid) 인 태스크만",
         "task[0] 외 전부(자기 포함) — 단 *p 검사가 없어 빈 슬롯마다 -EINVAL 누적",
         "대개 -EINVAL (빈 슬롯) — 보냈어도"],
        ["< -1", "그룹 -pid 전체",
         "아무것도 보내지 않고 0 반환 — 그 갈래가 위 else 에 흡수됨",
         "pgrp == -pid 인 태스크 (76-79)", "0"],
    ], [1000, 1500, 1200, 2600, 1900], size=14)
    ban(d, p, "src 기준으로 'kill(-pgrp) 가 그룹 전체에 간다'고 말하지 않는다 — 그룹 전달 경로는 Ctrl-C 의 tty_intr (17·18회차)", 17)

    # 20 비교: 비트를 켜는 코드 전부
    p = d.slide("비교: 비트를 켜는 코드 전부 (범위: src 의 signal |= 전부)", K.S_CMP,
                "grep -rn \"signal |=\" src/ → 8줄 · 시그널은 이 8곳에서만 생긴다")
    grid(d, p, 1100, 4300, [7600, 5000, 7500, 5700, 5700], [
        ["지점 (함수)", "시그널", "대상", "줄", "다루는 회차"],
        ["send_sig (sys_kill · 고아 입양 경유)", "임의", "지정 태스크", "kernel/exit.c:40", "오늘 17-19장"],
        ["kill_session", "SIGHUP", "같은 세션 전체", "kernel/exit.c:52", "11 · 18회차"],
        ["tell_father", "SIGCHLD", "부모", "kernel/exit.c:93", "11회차 · 오늘 05장"],
        ["schedule (alarm 만료)", "SIGALRM", "alarm 만료 태스크", "kernel/sched.c:114", "오늘 33장"],
        ["tty_intr (Ctrl-C · Ctrl-\\)", "SIGINT · SIGQUIT", "tty->pgrp 전체", "chr_drv/tty_io.c:119", "17 · 18회차"],
        ["write_pipe (독자 없음)", "SIGPIPE", "자기 자신", "fs/pipe.c:49", "16회차"],
        ["math_emulate", "SIGFPE", "자기 자신", "math/math_emulate.c:34", "참조만"],
        ["math_error", "SIGFPE", "FPU 마지막 사용자", "math/math_emulate.c:41", "참조만"],
    ], [950] + [1000] * 8, size=13)
    ban(d, p, "0으로 나누기 같은 CPU 예외는 시그널이 아니다 — die() → do_exit(11) (04회차). 0.11에서 SIGSEGV 비트를 켜는 코드는 없다", 16)

    # 21 받는 쪽: 언제
    p = d.slide("받는 쪽: 언제 검사하는가", K.S_CODE,
                "kernel/system_call.s:12-15(주석) · 101-108(검사 조건) · 189-197(타이머 합류)")
    auto_pane(d, p, 1100, 4400, 15200, 3300,
              "kernel/system_call.s:12-15 — Linus 주석 원문",
              "NOTE: This code handles signal-recognition, which\n"
              "happens every time after a timer-interrupt and after\n"
              "each system call. Ordinary interrupts don't handle\n"
              "signal-recognition, as that would clutter them up\n"
              "totally unnecessarily.", 12)
    d.code_panel(p, "src/kernel/system_call.s", 101, 108, 1100, 8000, 15200, 6500, size=11,
                 caption_extra="세 조건 — 아니면 3f(복원·iret)")
    d.code_panel(p, "src/kernel/system_call.s", 189, 197, 17000, 4400, 15600, 6400, size=11,
                 caption_extra="_timer_interrupt 꼬리")
    para(d, p, 17000, 11100, 15600, 3500,
         "① current != task[0] (102-104)\n② 돌아갈 CS == 0x0f — 사용자 코드 (105-106)\n"
         "③ 돌아갈 SS == 0x17 — 사용자 스택 (107-108)\n"
         "→ 커널 모드에서 사용자 모드로 돌아가기 직전에만. 계산만 하는 프로세스도 타이머 틱(10ms)마다 기회가 있다.", 13)
    ban(d, p, "'언제'의 답 — 시스템 콜·타이머 인터럽트 뒤, 커널에서 사용자 모드로 돌아가기 직전", 18)

    # 22 ret_from_sys_call 시그널 선택
    p = d.slide("코드: ret_from_sys_call 시그널 선택", K.S_CODE,
                "kernel/system_call.s:109-120 — 한 번에 한 개, 가장 작은 번호 우선")
    d.code_panel(p, "src/kernel/system_call.s", 109, 120, 1100, 4400, 15200, 7900, size=12,
                 caption_extra="signal & ~blocked")
    para(d, p, 17000, 4400, 15600, 7900,
         "109-112 — ebx = signal, ecx = ~blocked & signal : 마스크에 가려지지 않은 비트만\n"
         "113 — bsfl : 가장 낮은 켜진 비트 = 가장 작은 번호\n"
         "114 — 하나도 없으면 3f (pop 7개 · iret)\n"
         "115-116 — btrl 로 그 비트를 내리고 signal 에 다시 저장 — pending 은 여기서 사라진다\n"
         "117 — incl : 비트 번호 + 1 = signr\n"
         "118-120 — pushl %ecx ; call _do_signal ; popl %eax", 13)
    d.flow(p, [("signal & ~blocked", "후보 (109-112)"), ("bsfl", "최소 번호 (113)"),
               ("btrl", "비트 내림 (115)"), ("incl", "signr (117)"),
               ("call _do_signal", "한 개만 (119)")], y=12500, h=2100, title_size=14)
    ban(d, p, "예: signal = 0x10002, blocked = 0 → signr = 2 (SIGINT) 먼저 · SIGCHLD 는 다음 복귀 때 — '누가'의 첫 답: 공통 복귀 경로", 16)

    # 23 do_signal 인자
    p = d.slide("do_signal의 인자는 커널 스택 그 자체", K.S_CODE,
                "kernel/signal.c:82-85 · kernel/system_call.s:17-31(배치 주석) · 95(pushl %eax) · 118(pushl %ecx)")
    d.code_panel(p, "src/kernel/signal.c", 82, 85, 1100, 4400, 15200, 3600, size=12,
                 caption_extra="매개변수 13개")
    para(d, p, 1100, 8300, 15200, 6200,
         "C 함수의 매개변수는 호출자가 스택에 쌓은 값이다. ret_from_sys_call 이 call 하는 순간 "
         "스택 위에는 signr 아래로 시스템 콜 진입 때 쌓인 12슬롯이 그대로 있다.\n\n"
         "그래서 *(&eip) = … 와 *(&esp) -= … 는 지역 사본이 아니라 iret 이 꺼낼 슬롯을 고친다(gcc 가 인자 슬롯을 그대로 쓰는 것에 기대는 코드).\n\n"
         "eax 슬롯 = 방금 끝난 시스템 콜의 반환값(system_call.s:95). 04회차 스택 그림을 그대로 쓴다.", 13)
    slots = [("signr", "pushl %ecx (118)", K.ORANGE), ("eax", "0x00 — 반환값", None),
             ("ebx", "0x04", None), ("ecx", "0x08", None), ("edx", "0x0C", None),
             ("fs", "0x10", None), ("es", "0x14", None), ("ds", "0x18", None),
             ("eip", "0x1C — iret 목적지", K.TEAL), ("cs", "0x20", None),
             ("eflags", "0x24", None), ("esp", "0x28 OLDESP — 사용자 ESP", K.TEAL),
             ("ss", "0x2C OLDSS", None)]
    d.text(p, 17000, 4300, 15600, 500, "call _do_signal 순간의 커널 스택 (낮은 주소 → 위)", 12, K.TEAL, True)
    for i, (n, off, fill) in enumerate(slots):
        y = 4900 + i * 740
        if fill:
            d.shape(p, 17000, y, 5200, 680, fill)
            col = K.INK
        else:
            d.outline(p, 17000, y, 5200, 680, K.MUTED, 40)
            col = K.PAPER
        d.text(p, 17250, y + 130, 4800, 450, n, 12, col, True)
        d.text(p, 22500, y + 130, 10100, 450, off, 12, K.MUTED if not fill else K.PAPER)
    ban(d, p, "C 매개변수 = iret 프레임의 슬롯 — eip·esp 를 바꾸면 iret 이 돌아갈 곳이 바뀐다", 17)

    # 24 do_signal 처분 결정
    p = d.slide("코드: do_signal 처분 결정", K.S_CODE,
                "kernel/signal.c:93-103 — 처분(disposition) 용어 첫 등장 · do_exit 인코딩 해석은 11회차")
    d.code(p, "src/kernel/signal.c", 93, 103, wrap_kr(
        "94-95 — sa_handler == 1 (SIG_IGN) → return\n비트는 이미 내려왔으므로 그냥 소멸\n\n"
        "96-101 — sa_handler == 0 (SIG_DFL)\nSIGCHLD 면 return, 아니면 do_exit(1<<(signr-1))\n"
        "인자가 번호가 아니라 비트 값이다\n\n"
        "102-103 — SA_ONESHOT 이면 sa_handler = NULL\n핸들러로 가기 전에 지운다 — 핸들러 안에서 같은 시그널이 오면 이미 기본 처분",
        9600, 15), size=14, expl_size=15)
    ban(d, p, "처분 3갈래: 무시(return) · 기본(종료 또는 SIGCHLD 무시) · 핸들러(다음 장 — 프레임 구성)", 18)

    # 25 do_signal 프레임 구성
    p = d.slide("코드: do_signal 프레임 구성", K.S_CODE,
                "kernel/signal.c:104-118 — sa_restorer 첫 등장 · verify_area 는 사용자 스택 쓰기 전 COW 대비(09회차)")
    src_panel(d, p, "src/kernel/signal.c", 104, 118, 1100, 4400, 19700, 10000, size=12,
              caption_extra="프레임 구성")
    para(d, p, 21500, 4400, 11100, 10100,
         "104 — *(&eip) = sa_handler : iret 목적지 변경\n"
         "105 — longs = NOMASK ? 7 : 8\n106 — *(&esp) -= longs : 사용자 ESP 를 내린다\n"
         "107 — verify_area(esp, longs*4)\n"
         "109-117 — put_fs_long 으로 낮은 주소부터 sa_restorer, signr, [blocked], eax, ecx, edx, eflags, old_eip\n"
         "118 — blocked |= sa_mask\n\n"
         "ebx·esi·edi·ebp 는 저장하지 않는다 — C 호출 규약상 핸들러(피호출자)가 보존하므로(추론)", 14)
    ban(d, p, "signal() 등록 = 7워드(28바이트) · NOMASK 없는 sigaction() = 8워드(32바이트) — 다음 장 그림", 18)

    # 26 그림: 사용자 스택 전후
    p = d.slide("그림: 핸들러 호출 전후 사용자 스택", K.S_STATE,
                "kernel/signal.c:104-118 — 8워드(NOMASK 없음) 기준 · signal() 등록이면 blocked 칸이 없는 7워드, ESP = E−28 · Linux 0.11")
    d.text(p, 1100, 4200, 9800, 600, "① 시스템 콜 직전 — ESP = E", 15, K.TEAL, True)
    d.outline(p, 1400, 5200, 7000, 1100, K.MUTED, 50)
    d.text(p, 1650, 5450, 6500, 600, "… main 의 지역 변수 …", 13, K.MUTED)
    d.shape(p, 1400, 6400, 7000, 60, K.PAPER)
    d.text(p, 8600, 6050, 2300, 600, "← ESP = E", 13, K.PAPER, True)
    d.outline(p, 1400, 6600, 7000, 3200, 0x2A4653, 40)
    d.text(p, 1650, 7700, 6500, 600, "(빈 공간 — 아래로 자람)", 12, 0x5C7380)
    d.shape(p, 1100, 10300, 9800, 4200, K.INK)
    para(d, p, 1350, 10450, 9300, 3900,
         "커널 스택 쪽 변화\nEIP 슬롯 = sa_handler (104)\nOLDESP 슬롯 = E − 32 (106)\n\n"
         "iret 이 이 두 값을 꺼내 사용자 모드 핸들러로 간다", 13)
    d.text(p, 11600, 4200, 21000, 600, "② do_signal 직후 — ESP = E − 32 (8워드)", 15, K.ORANGE, True)
    cells = [("E−4", "old_eip", "원래 실행 위치 — 마지막 ret 목적지", K.PAPER),
             ("E−8", "eflags", "", K.PAPER), ("E−12", "edx", "", K.PAPER),
             ("E−16", "ecx", "", K.PAPER), ("E−20", "eax", "시스템 콜 반환값 (pause 면 0)", K.PAPER),
             ("E−24", "blocked (old)", "8워드일 때만 — NOMASK 아님 (111-112)", None),
             ("E−28", "signr", "핸들러의 첫 인자 = [esp+4]", K.ORANGE),
             ("E−32", "sa_restorer", "← ESP · 핸들러의 복귀 주소 = [esp]", K.ORANGE)]
    for i, (addr, name, note, fill) in enumerate(cells):
        y = 5000 + i * 1150
        d.text(p, 11600, y + 300, 2000, 500, addr, 12, K.MUTED, True)
        if fill is None:
            d.outline(p, 13700, y, 7000, 1080, K.MUTED, 60)
            col = K.MUTED
        else:
            d.shape(p, 13700, y, 7000, 1080, fill)
            col = K.INK
        d.text(p, 13950, y + 280, 6500, 550, name, 14, col, True)
        if note:
            d.text(p, 21000, y + 300, 11600, 550, note, 12, K.PAPER)
    ban(d, p, "'어느 스택'의 답 — 같은 사용자 스택, 7~8워드 아래. 0.11에는 별도 시그널 스택이 없다", 18)

    # 27 sa_restorer
    p = d.slide("sa_restorer: 두 번째 복귀는 사용자 몫", K.S_CODE,
                "kernel/signal.c:109-117(프레임) — restorer 코드는 커널 src/ 에 없다 · 게스트 libc 심볼은 이름만 확인(추정)")
    auto_pane(d, p, 1100, 4400, 15200, 10100,
              "restorer 가 해야 할 일 — 프레임에서 역산한 추정 (게스트 libc 미확인)",
              "# 핸들러의 ret 직후: ESP → signr\n"
              "# ___sig_restore  (7워드: signal())\n"
              "    addl $4,%esp     # signr 버림\n"
              "    popl %eax        # 반환값\n"
              "    popl %ecx\n"
              "    popl %edx\n"
              "    popfl            # eflags\n"
              "    ret              # → old_eip\n"
              "\n"
              "# ___masksig_restore (8워드)\n"
              "#   signr 버림 → 저장된 blocked 를\n"
              "#   ssetmask 로 복원 → 위와 같이\n"
              "#   eax·ecx·edx·eflags 복원 → ret", 13, cap=K.MUTED)
    para(d, p, 17000, 4400, 15600, 10100,
         "핸들러 h(int n) 는 평범한 C 함수다. 끝에서 ret 하면 [esp] = sa_restorer 로 간다.\n\n"
         "restorer 가 할 일(프레임에서 추론): signr 버리기 → (8워드면) blocked 복원 → "
         "eax·ecx·edx·eflags 복원 → ret 으로 old_eip.\n\n"
         "0.11 커널 원본과 src/lib/ 에는 restorer 가 없다(lib/ 에 signal 관련 파일 없음). "
         "게스트 libc 에 ___sig_restore · ___masksig_restore 두 이름이 보이므로 7·8워드 두 종류에 대응한다고 추정 "
         "— 시연 A 에서 x/8i 로 확인한다.\n\n"
         "현대 커널의 sigreturn 시스템 콜은 0.11 에 없다 — 복귀에 커널이 다시 관여하지 않는다.", 13)
    ban(d, p, "커널은 첫 번째 복귀(iret → 핸들러)만 만든다 — 두 번째 복귀(→ 원래 EIP)는 사용자 코드 sa_restorer 가 한다", 17)

    # 28 상태 변화도: 시그널 한 개의 생애
    p = d.slide("상태 변화도: 시그널 한 개의 생애", K.S_STATE,
                "kernel/exit.c:40 · system_call.s:109-117 · signal.c:93-118 — 태스크 state 와 별개 축 · Linux 0.11")
    nodes = [("없음", "비트 0", None),
             ("pending", "signal 비트 1", K.ORANGE),
             ("처리 중", "btrl → 비트 0\ndo_signal(signr)", K.TEAL),
             ("핸들러 실행 중", "사용자 모드\n사용자 스택 프레임", K.PAPER),
             ("복귀", "sa_restorer → 원래 EIP", K.TEAL)]
    for i, (t, sub, fill) in enumerate(nodes):
        x = 1100 + i * 6500
        nbox(d, p, x, 4400, 5400, 2100, t, sub, fill, K.INK if fill else K.MUTED,
             edge=K.MUTED if fill is None else None, s1=16, s2=11)
        if i < 4:
            arrow(d, p, x + 5550, 4900)
    tl = [("송신 8곳 (20장)\nsignal |= 1<<(n-1)", 4300),
          ("ret_from_sys_call\nbtrl (115-116)", 10800),
          ("처분 = 핸들러\nframe + iret", 17300),
          ("ret → restorer\n(사용자 코드)", 23800)]
    for text, x in tl:
        d.text(p, x, 6650, 5600, 1000, text, 11, K.PAPER)
    d.outline(p, 6600, 7900, 6400, 1500, K.MUTED, 60)
    para(d, p, 6800, 8000, 6000, 1350,
         "보류: blocked 에 있거나 커널 모드에 머무는 동안 — pending 유지", 11, K.MUTED)
    nbox(d, p, 13600, 7900, 4300, 1500, "IGN → 소멸", "return (94-95)", None, K.MUTED,
         edge=K.MUTED, s1=13, s2=10)
    nbox(d, p, 18100, 7900, 6000, 1500, "DFL → do_exit / SIGCHLD 무시", "96-101", None, K.MUTED,
         edge=K.MUTED, s1=12, s2=10)
    grid(d, p, 1100, 9700, [6000, 11500, 14000], [
        ["전환", "원인 (줄)", "변경 데이터"],
        ["없음 → pending", "send_sig·tell_father·kill_session·schedule·tty_intr·write_pipe·math_*",
         "대상 signal 비트 1개"],
        ["pending → 처리 중", "ret_from_sys_call (system_call.s:113-117)", "signal 비트 0 · signr 확정"],
        ["처리 중 → 핸들러", "do_signal (signal.c:102-118) → iret",
         "커널 스택 EIP·OLDESP · 사용자 스택 7~8워드 · sa_handler(ONESHOT) · blocked |= sa_mask"],
        ["핸들러 → 복귀", "ret → sa_restorer → ret", "레지스터·blocked 복원 — 커널 관여 없음"],
    ], [800, 1000, 1000, 1100, 900], size=12)
    ban(d, p, "유지 조건 — 커널 모드에 머무는 동안·blocked 인 동안 pending 은 그대로 남는다", 17)

    # 29 상태 변화도: 핸들러 동안의 실행 문맥
    p = d.slide("상태 변화도: 핸들러 동안의 실행 문맥", K.S_STATE,
                "kernel/system_call.s:80-128 · signal.c:104-118 — 04회차 CPL 상태도 양식 · ESP 는 signal() 등록(7워드) 기준 · Linux 0.11")
    st = [("사용자 코드", "CPL3 · EIP = X\nESP = E", K.PAPER),
          ("커널", "CPL0\nsys_* · do_signal", K.INK),
          ("핸들러 h", "CPL3 · EIP = h\nESP = E−28", K.ORANGE),
          ("sa_restorer", "CPL3\nESP = E−4 → E", K.TEAL),
          ("사용자 코드", "CPL3 · EIP = X\nESP = E", K.PAPER)]
    for i, (t, sub, fill) in enumerate(st):
        x = 1100 + i * 6500
        nbox(d, p, x, 4500, 5400, 2600, t, sub, fill, K.PAPER if fill == K.INK else K.INK,
             edge=K.TEAL if fill == K.INK else None, s1=17, s2=12)
        if i < 4:
            arrow(d, p, x + 5550, 5300)
    trans = ["int 0x80 / 타이머\nCPU 가 12슬롯 중\n5워드 push",
             "do_signal 이 EIP·ESP\n슬롯 수정 → iret",
             "h 의 ret\n[esp] = restorer",
             "restorer 의 ret\n[esp] = old_eip"]
    for i, t in enumerate(trans):
        d.text(p, 1100 + i * 6500 + 3600, 7400, 5800, 1500, t, 11, K.TEAL)
    grid(d, p, 1100, 9300, [6500, 8500, 8500, 8000], [
        ["화살표", "EIP", "ESP", "blocked"],
        ["사용자 → 커널", "X 가 커널 스택 EIP 슬롯에", "E 가 OLDESP 슬롯에", "그대로"],
        ["커널 → 핸들러 (iret)", "h (sa_handler)", "E − 28 (7워드) / E − 32 (8워드)", "|= sa_mask (118)"],
        ["핸들러 → restorer (ret)", "sa_restorer", "E − 24 (signr 칸 위)", "그대로"],
        ["restorer → 사용자 (ret)", "X (old_eip)", "E", "8워드면 저장값으로 복원"],
    ], [800, 1000, 1000, 1000, 1000], size=12)
    ban(d, p, "'누가 호출하는가'의 정확한 답 — 아무도 call 하지 않는다. 커널은 iret 목적지를 바꾸고, 복귀 주소는 커널이 넣어 둔 restorer", 16)

    # 30 SIGKILL 특례
    p = d.slide("SIGKILL 특례 — 있는 곳과 없는 곳", K.S_CODE,
                "kernel/signal.c:24, 52, 68, 118 · kernel/sched.c:23-24, 117 · kernel/system_call.s:109-112 — '없는 곳'의 결론은 코드 추론(시연 안 함)")
    d.text(p, 1100, 4200, 15200, 550, "있는 곳 (TEAL)", 15, K.TEAL, True)
    d.code_panel(p, "src/kernel/sched.c", 23, 24, 1100, 4900, 15200, 2900, size=12,
                 caption_extra="_BLOCKABLE")
    para(d, p, 1100, 8000, 15200, 6400,
         "· signal.c:52 · 68 — signal/sigaction 등록 거부 (-1)\n"
         "· signal.c:24 — ssetmask 가 SIGKILL 비트를 깎는다\n"
         "· sched.c:117 — 깨우기 판단: signal & ~(_BLOCKABLE & blocked) → SIGKILL·SIGSTOP 은 마스크와 무관하게 깨운다\n\n"
         "SIGSTOP 은 등록·마스크 모두 허용 — 비대칭", 13)
    d.text(p, 17000, 4200, 15600, 550, "없는 곳 (MUTED)", 15, K.MUTED, True)
    d.code_panel(p, "src/kernel/system_call.s", 109, 112, 17000, 4900, 15600, 3600, size=12,
                 caption_extra="blocked 를 그대로 쓴다")
    para(d, p, 17000, 8700, 15600, 5700,
         "· ret_from_sys_call 은 _BLOCKABLE 을 쓰지 않는다 (110-112)\n"
         "· do_signal:118 blocked |= sa->sa_mask — 검사 없음\n\n"
         "→ 다른 시그널을 sigaction 으로 등록하며 sa_mask 에 SIGKILL 비트를 넣으면, 그 핸들러가 도는 동안 "
         "SIGKILL 이 깨우기는 하지만 처리는 보류될 수 있다 (코드 추론, 시연에서 확인하지 않음)", 13)
    ban(d, p, "'SIGKILL 은 절대 막히지 않는다'는 0.11 에서 거의 맞지만 완전히 맞지는 않다 — sa_mask 경로가 열려 있다", 17)

    # 31 마스크
    p = d.slide("마스크: sgetmask/ssetmask와 blocked", K.S_CODE,
                "kernel/signal.c:15-26 · 118 · include/signal.h:41-43(SIG_BLOCK 등 정의만) — 처분과 다른 축")
    d.code_panel(p, "src/kernel/signal.c", 15, 26, 1100, 4400, 19700, 7000, size=10,
                 caption_extra="sgetmask · ssetmask")
    para(d, p, 22000, 4400, 10600, 10100,
         "blocked 에 켜진 시그널은 ret_from_sys_call 이 건너뛴다 → pending 으로 남는다\n\n"
         "blocked 가 바뀌는 곳 전부\n① ssetmask (24) — SIGKILL 제외\n② do_signal (118) — sa_mask OR\n"
         "③ restorer 의 복원 (사용자 코드)\n\n"
         "sigprocmask 시스템 콜은 없다 — SIG_BLOCK/UNBLOCK/SETMASK(signal.h:41-43) 는 이름만", 15)
    auto_pane(d, p, 1100, 11600, 19700, 2900, "사용자 예제 한 줄 — 수업용 (원본 src 아님)",
              "int old = ssetmask(1 << (SIGINT-1));   /* SIGINT 보류 */\n"
              "/* … 끊기면 안 되는 구간 … */\n"
              "ssetmask(old);       /* 다음 커널 복귀 때 처리 */", 12)
    ban(d, p, "IGN 은 '받고 버리기', blocked 는 '받아 두고 미루기' — 같은 표에 넣지 않는다", 18)

    # 32 비교: fork·exec
    p = d.slide("비교: fork·exec와 시그널 상태 (범위: 필드 4개 × 2)", K.S_CMP,
                "kernel/fork.c:81, 86-87 · fs/exec.c:322-323 — 확인: grep -n \"signal\\|alarm\\|blocked\" fs/exec.c kernel/fork.c")
    grid(d, p, 1100, 4300, [5500, 12000, 14000], [
        ["필드", "fork 후 자식", "exec 후"],
        ["signal (pending)", "0 — 물려주지 않는다 (fork.c:86)", "유지 — exec.c 에 대입 없음"],
        ["sigaction[32]", "복사 — *p = *current (fork.c:81)",
         "sa_handler 만 32개 모두 NULL (exec.c:322-323) — SIG_IGN 도 DFL 로 (POSIX 는 무시 유지) · sa_mask·sa_flags·sa_restorer 는 남음"],
        ["blocked", "복사 (fork.c:81)", "유지"],
        ["alarm", "0 (fork.c:87)", "유지 — 만료되면 새 프로그램이 SIGALRM 을 받는다"],
    ], [800, 850, 1700, 800, 1100], size=13)
    src_panel(d, p, "src/kernel/fork.c", 81, 87, 1100, 9900, 15200, 4600, size=10,
              caption_extra="fork")
    src_panel(d, p, "src/fs/exec.c", 322, 323, 17000, 9900, 15600, 2500, size=12,
              caption_extra="exec")
    para(d, p, 17000, 12600, 15600, 1800,
         "SIG_IGN 을 걸고 exec 해도(nohup 방식) 0.11 에서는 무시가 풀린다", 14, K.ORANGE, True)
    ban(d, p, "fork: 처분·마스크는 물려주고 pending·alarm 은 지운다 · exec: 처분만 지운다", 18)

    # 33 alarm 경로
    p = d.slide("alarm 경로: 타이머가 아니라 schedule", K.S_CODE,
                "kernel/sched.c:338-346 · 111-120 · init/main.c:148 · chr_drv/tty_io.c:239-246(VTIME 이 alarm 을 빌려 씀, 17회차)")
    d.code_panel(p, "src/kernel/sched.c", 338, 346, 1100, 4400, 15200, 6000, size=12,
                 caption_extra="sys_alarm")
    d.code_panel(p, "src/kernel/sched.c", 111, 120, 17000, 4400, 15600, 6500, size=11,
                 caption_extra="schedule() 앞부분")
    para(d, p, 1100, 10700, 15200, 3800,
         "344 — alarm = jiffies + HZ*seconds (HZ=100), 0 이면 취소\n"
         "342-343 — 이전 남은 초 (old − jiffies)/HZ 반환\n"
         "하드웨어 타이머를 따로 걸지 않는다 — 만료 시각을 숫자로 적어 둘 뿐", 13)
    para(d, p, 17000, 11100, 15600, 3400,
         "113-116 — schedule() 이 돌 때마다 모든 태스크: alarm && alarm < jiffies 면 SIGALRM 비트 + alarm=0\n"
         "117-119 — 이어서 INTERRUPTIBLE 이면 깨움\n"
         "다른 태스크가 없어도 task 0 의 for(;;) pause(); (main.c:148) 가 schedule() 을 계속 부른다(추론)", 12)
    ban(d, p, "SIGALRM 은 만료 시각이 아니라 '그 뒤 첫 schedule()' 에 켜진다 — 시연 B 에서 jiffies 로 확인", 18)

    # 34 비교: 인터럽트된 시스템 콜
    p = d.slide("비교: 인터럽트된 시스템 콜 (범위: 시그널과 만나는 잠자는 지점 6곳)", K.S_CMP,
                "kernel/exit.c:187-192 · sched.c:144-149 · chr_drv/tty_io.c:122-138, 249-255, 284-287, 298-301 · fs/pipe.c:22, 52 — -EINTR 첫 등장")
    grid(d, p, 1100, 4300, [5000, 8800, 4300, 13400], [
        ["지점", "잠자는 방법", "시그널로 깨나", "반환"],
        ["sys_waitpid", "INTERRUPTIBLE + schedule (187-188)", "예",
         "SIGCHLD 외 비트가 남으면 -EINTR (exit.c:189-192)"],
        ["sys_pause", "INTERRUPTIBLE + schedule (146-147)", "예",
         "항상 0 (sched.c:148) — POSIX 의 -1·EINTR 과 다르다"],
        ["tty_read", "sleep_if_empty → interruptible_sleep_on", "예",
         "읽은 게 없으면 -EINTR, 있으면 읽은 바이트 (284-287)"],
        ["tty_write", "sleep_if_full → interruptible_sleep_on", "예",
         "쓴 바이트 (298-301, 325)"],
        ["read_pipe", "sleep_on — UNINTERRUPTIBLE (pipe.c:22)", "아니오", "깨워 줄 쓰는 쪽을 기다린다 (16회차)"],
        ["write_pipe", "sleep_on — UNINTERRUPTIBLE (pipe.c:52)", "아니오", "깨워 줄 읽는 쪽을 기다린다 (16회차)"],
    ], [950] + [1000] * 6, size=13)
    para(d, p, 1100, 12100, 31500, 2500,
         "공통: SA_RESTART 가 없다(signal.h:37-39) — 재시작은 사용자 몫. "
         "주의: tty_read 는 current->signal 을 마스크 없이 보므로 blocked 인 pending 시그널도 읽기를 끊는다(코드 추론).", 13)
    ban(d, p, "-EINTR 은 '시그널 때문에 일을 끝내지 못하고 돌아왔다' — 0.11 에서는 waitpid·tty_read 두 곳뿐", 18)

    # 35 예고·참조
    p = d.slide("예고·참조: SIGPIPE, Ctrl-C, SIGHUP", K.S_BG,
                "fs/pipe.c:48-50 · chr_drv/tty_io.c:111-120, 200-208 · kernel/exit.c:46-54 — 상세는 16·17·18회차")
    cards_sz(d, p, [
        ("SIGPIPE — 16회차",
         "독자 없는 파이프에 쓰면 write_pipe 가 자기 자신에게 비트를 켠다(pipe.c:48-50).\n\n"
         "기본 처분이면 다음 커널 복귀 때 종료. 반환값은 쓴 만큼 또는 -1."),
        ("Ctrl-C — 17·18회차",
         "copy_to_cooked 의 ISIG 분기(tty_io.c:200-208) → tty_intr(111-120) 가 tty->pgrp 와 같은 "
         "모든 태스크에 INTMASK 비트.\n\nkill_pg 라는 함수는 0.11 에 없다."),
        ("SIGHUP — 11·18회차",
         "세션 리더가 죽으면 do_exit 가 kill_session(exit.c:46-54) 을 불러 같은 세션 전체에 비트.\n\n"
         "제어 터미널 이야기는 18회차."),
    ], y=4300, h=9800, t_size=18, b_size=14)
    ban(d, p, "오늘은 여기까지 — 모두 '비트 하나를 켤 뿐', 그 뒤는 오늘 본 ret_from_sys_call → do_signal 경로와 같다", 17)

    # 36 시연 A 계획
    p = d.slide("시연 A 계획: kill → do_signal → 사용자 스택 프레임", K.S_DEMO,
                "lab/ make debug · GDB target remote :1234 · lab 심볼은 _ 접두 없음(lab/System.map) · sig1 은 수업용 추가 바이너리")
    auto_pane(d, p, 1100, 4300, 19200, 10200, "GDB 명령 — 시연 A",
              "# 게스트: sig1 &        (pid 출력)\n"
              "# 게스트: kill -2 <pid>\n"
              "(gdb) b sys_kill\n(gdb) b do_signal\n(gdb) c\n"
              "(gdb) p pid ; p sig ; finish\n"
              "(gdb) p/x task[N]->signal        # 대상 슬롯 N\n"
              "(gdb) c                          # do_signal 진입\n"
              "(gdb) p signr ; p/x sa->sa_handler\n"
              "(gdb) p/x sa->sa_flags ; p/x sa->sa_restorer\n"
              "(gdb) p/x esp                    # 프레임 전\n"
              "(gdb) b signal.c:118 ; c         # lab 도 118행\n"
              "(gdb) p/x esp ; x/7wx esp\n"
              "(gdb) x/8i <sa_restorer 값>       # libc restorer\n"
              "(gdb) finish ; stepi …           # iret 통과\n"
              "(gdb) p/x $eip ; p/x $esp", 12)
    para(d, p, 21000, 4300, 11600, 10200,
         "기대 (코드 추론)\n\n"
         "signal = 0x2\nsignr = 2\nsa_flags = 0xC0000000 (ONESHOT|NOMASK)\n"
         "esp 가 28 감소\nx/7wx = [restorer, 0x2, eax, ecx, edx, eflags, old_eip]\n"
         "pause 중이었으면 eax = 0\niret 뒤 $eip = h\n콘솔: got → back\n\n"
         "대체: 핸들러 없는 ls 등에 kill -9 → sa_handler == 0 → do_exit\n"
         "빌드 실패 시 사전 캡처(기존 기록)", 13)
    ban(d, p, "26장 스택 그림의 칸과 x/7wx 값을 1:1 로 맞춘다 — signal() 등록이므로 blocked 칸이 없는 7워드", 17)

    # 37 시연 A 캡처
    p = d.slide("시연 A 캡처: 시그널 비트와 핸들러 프레임", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(sig1 은 수업용 추가 바이너리) · 캡처 날짜 기입 — 지금은 예상 출력(실측 아님)")
    d.placeholder_output(p, 1100, 4100, 15200, 10400,
                         "\n# 게스트: sig1 &   → pid=<P>\n"
                         "# 게스트: kill -2 <P>\n"
                         "(gdb) c\n"
                         "Breakpoint 1, sys_kill (pid=<P>, sig=2)\n"
                         "(gdb) finish\n"
                         "Value returned is $1 = 0\n"
                         "(gdb) p/x task[N]->signal\n"
                         "$2 = 0x2        # SIGINT pending\n"
                         "(gdb) c\n"
                         "Breakpoint 2, do_signal (signr=2, eax=0, …)",
                         "01-kill-signal-bit.png")
    d.placeholder_output(p, 16900, 4100, 15700, 10400,
                         "\n(gdb) p/x sa->sa_flags\n"
                         "$3 = 0xc0000000   # ONESHOT|NOMASK\n"
                         "(gdb) c        # signal.c:118\n"
                         "(gdb) x/7wx esp\n"
                         "<E-28>: <restorer> 0x00000002\n"
                         "        0x00000000 <ecx> <edx>\n"
                         "        <eflags>  <old_eip>\n"
                         "(gdb) p/x $eip   # iret 뒤\n"
                         "$4 = <h 의 주소>\n"
                         "# 콘솔: got / back",
                         "02-do-signal-frame.png")
    ban(d, p, "<…> 칸은 실측 때 채운다 — 주소값을 지어내지 않는다. 칸의 순서는 26장 그림과 같다", 17)

    # 38 시연 B
    p = d.slide("시연 B: alarm이 SIGALRM이 되는 순간 (계획+캡처)", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(sig2 수업용) · src sched.c:114 = lab 114행 · 캡처 날짜 기입 — 예상 출력(실측 아님)")
    auto_pane(d, p, 1100, 4300, 15200, 10200, "GDB 명령 — 시연 B",
              "(gdb) b sys_alarm\n"
              "# 게스트: sig2\n"
              "(gdb) p jiffies ; finish\n"
              "(gdb) p current->alarm      # jiffies+200\n"
              "(gdb) b sched.c:114 if (*p)->pid==<P>\n"
              "(gdb) c\n"
              "(gdb) p jiffies ; p/x (*p)->signal\n"
              "(gdb) b do_signal ; c\n"
              "(gdb) p signr               # 14\n\n"
              "# 느리면: watch -l task[N]->signal\n"
              "# 그래도 안 되면 사전 캡처(기존 기록)", 12)
    d.placeholder_output(p, 16900, 4300, 15700, 10200,
                         "\nBreakpoint 1, sys_alarm (seconds=2)\n"
                         "(gdb) p jiffies\n$1 = <J>\n"
                         "(gdb) p current->alarm\n$2 = <J+200>\n"
                         "Breakpoint 2, schedule () at sched.c:114\n"
                         "(gdb) p jiffies\n$3 = <J+201 이상>\n"
                         "(gdb) p/x (*p)->signal\n$4 = 0x2000    # SIGALRM\n"
                         "Breakpoint 3, do_signal (signr=14, …)",
                         "03-alarm-schedule.png")
    ban(d, p, "확인할 것: 비트가 켜지는 jiffies 는 alarm 값보다 크다 — '만료 시각'이 아니라 '그 뒤 첫 schedule()'", 17)

    # 39 시연 C 계획
    p = d.slide("시연 C 계획: -EINTR과 기본 처분", K.S_DEMO,
                "src exit.c:192 = lab exit.c:191 (lab 은 105행이 빠져 106행 이후 한 줄 당겨짐) · eintr.c 는 수업용 추가 프로그램")
    code_c(d, p, 1100, 4300, 15200, 6200, "eintr.c — 수업용 (원본 src 아님)",
           "void h(int n) { }\n"
           "int main(void)\n{\n"
           "    int st, r, c;\n"
           "    if (!(c = fork())) for (;;) pause();\n"
           "    signal(SIGALRM, h); alarm(1);\n"
           "    r = waitpid(c, &st, 0);\n"
           "    printf(\"r=%d errno=%d\\n\", r, errno);\n}", 12)
    auto_pane(d, p, 17000, 4300, 15600, 6200, "GDB 명령 — 시연 C",
              "(gdb) b exit.c:191      # lab 줄 (src 192)\n"
              "# 게스트: eintr\n"
              "(gdb) p/x current->signal   # 0x2000\n"
              "(gdb) c       # 콘솔 r=-1 errno=4\n\n"
              "# 보조: kill -9 <pid>\n"
              "(gdb) b do_signal ; c\n"
              "(gdb) p sa->sa_handler      # 0\n"
              "(gdb) step                  # do_exit", 12)
    para(d, p, 1100, 10800, 31500, 3700,
         "(1) eintr: 안 죽는 자식을 waitpid 로 기다리는 동안 SIGALRM → schedule 이 깨움 → SIGCHLD 만 지우고 비트가 남음 → -EINTR(192) → "
         "사용자에게 r = -1, errno = 4. 자식은 거두지 않았다.\n"
         "(2) kill -9 경로: 컴파일러 없이 가능하므로 최소 시연으로 항상 유지. 둘 다 안 되면 사전 캡처(기존 기록).", 14)
    ban(d, p, "34장 표의 waitpid 행과 SIGKILL 의 SIG_DFL 행(16장)에 '실측' 표시를 붙이는 시연", 18)

    # 40 시연 C 캡처
    p = d.slide("시연 C 캡처: -EINTR과 SIGKILL → do_exit", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(eintr 수업용) · 캡처 날짜 기입 — 예상 출력(실측 아님)")
    d.placeholder_output(p, 1100, 4100, 15200, 10400,
                         "\n# 게스트: eintr\n"
                         "Breakpoint 1, sys_waitpid (…)\n"
                         "    at exit.c:191\n"
                         "(gdb) p/x current->signal\n"
                         "$1 = 0x2000       # SIGALRM 남음\n"
                         "(gdb) c\n"
                         "# 콘솔\n"
                         "r=-1 errno=4",
                         "04-waitpid-eintr.png")
    d.placeholder_output(p, 16900, 4100, 15700, 10400,
                         "\n# 게스트: ls … & ; kill -9 <P>\n"
                         "Breakpoint 2, do_signal (signr=9, …)\n"
                         "(gdb) p sa->sa_handler\n"
                         "$2 = (void (*)(int)) 0x0   # SIG_DFL\n"
                         "(gdb) step\n"
                         "do_exit (code=256) at exit.c:…\n"
                         "# 256 = 0x100 = 1<<(9-1)",
                         "05-sigkill-do-exit.png")
    ban(d, p, "SIGKILL 은 do_exit(0x100) — 부모에게는 'exit 1' 처럼 보인다(11회차 해석을 가리키기만 한다)", 17)

    # 41 관찰 vs 추론
    p = d.slide("관찰 vs 추론 — 오늘 시연의 경계", K.S_DEMO,
                "공통 규격 §7 — 캡처 각주 5항목: lab/ 빌드 · QEMU i386 · GDB · 수정 없음/있음(내용) · 캡처 날짜")
    cards_sz(d, p, [
        ("관찰 (lab/ 시연·캡처)",
         "· sys_kill 뒤 대상 signal = 0x2\n· do_signal 의 signr · sa_flags · sa_restorer\n"
         "· x/7wx 사용자 스택 프레임\n· iret 뒤 $eip = 핸들러\n· x/8i 로 본 libc restorer\n"
         "· alarm 비트가 켜진 jiffies\n· waitpid r=-1 errno=4\n· kill -9 → do_exit(0x100)"),
        ("추론 (src/ 코드 읽기)",
         "· src sys_kill 의 dangling else 동작 (lab 과 다름 — 시연 불가)\n"
         "· sa_mask 로 SIGKILL 보류 가능성\n· tty_read 가 blocked 시그널에도 끊김\n"
         "· restorer 내부 (x/8i 전까지 추정)\n· ebx 등 미저장 이유(호출 규약)\n"
         "· task 0 의 pause 가 alarm 검사를 돌림"),
    ], y=4300, h=9800, t_size=18, b_size=14)
    ban(d, p, "src 와 lab 이 다른 곳(sys_kill)은 시연 결과로 src 를 설명하지 않는다", 18)

    # 42 EINTR 이후 재시도와 취소 정책
    A.eintr(d)

    # 43 질문의 답
    p = d.slide("질문의 답: 누가, 어느 스택에서, 언제", K.S_ANS,
                "kernel/signal.c:104-117 · kernel/system_call.s:101-120 — 핵심 질문 원문: 핸들러는 누가, 어느 스택에서, 언제 호출하는가?")
    cards_sz(d, p, [
        ("누가",
         "아무도 call 하지 않는다.\n\ndo_signal 이 iret 프레임의 EIP 를 핸들러로 바꾸고(signal.c:104) "
         "CPU 의 iret 가 그리로 '돌아간다'.\n\n핸들러의 복귀는 사용자 libc 의 sa_restorer 가 맡는다."),
        ("어느 스택에서",
         "같은 사용자 스택, 7~8워드 아래 (signal.c:105-117).\n\n[esp] = sa_restorer, [esp+4] = signr.\n\n"
         "별도 시그널 스택은 없다 — 사용자 모드(CPL3)에서 실행된다."),
        ("언제",
         "시스템 콜·타이머 인터럽트 뒤 사용자 모드로 돌아가기 직전 (system_call.s:101-120).\n\n"
         "한 번에 가장 작은 번호 하나 — signal & ~blocked 의 bsfl.\n\n보낸 순간이 아니다."),
    ], y=4300, h=9800, t_size=20, b_size=14)
    ban(d, p, "핸들러 = 커널이 iret 목적지를 바꿔 '돌아가게' 만든 사용자 함수", 19)

    # 43 현대 커널
    p = d.slide("현대 커널과의 차이 (1장)", K.S_BG,
                "현대 커널 참고 — src/ 인용 없음 · 비교 상세는 19회차")
    grid(d, p, 1100, 4300, [7000, 11500, 13000], [
        ["항목", "Linux 0.11", "현대 Linux"],
        ["시그널 표현", "32비트 비트맵 하나 · 큐 없음", "표준 시그널 + 큐잉되는 실시간 시그널, siginfo"],
        ["핸들러 복귀", "사용자 restorer 가 레지스터 일부 복원", "restorer + rt_sigreturn 시스템 콜로 전체 복원"],
        ["재시작", "없음 — 사용자 몫", "SA_RESTART · -ERESTARTSYS"],
        ["시그널 스택", "같은 사용자 스택", "sigaltstack 으로 별도 스택 가능"],
        ["정지", "SIGSTOP 기본 = 종료 (TASK_STOPPED 대입 없음)", "SIGSTOP/SIGCONT 실제 정지·재개"],
        ["마스크", "sgetmask/ssetmask", "sigprocmask · sigsuspend · sigpending"],
    ], [950] + [1150] * 6, size=14)
    ban(d, p, "'비트 켜기 → 복귀 직전 검사 → 사용자 스택 프레임' 골격은 지금도 같다 — 바뀐 것은 정보량과 복귀 방식", 17)

    # 44 흔한 오해
    p = d.slide("흔한 오해", K.S_WRAP,
                "근거: exit.c:40 · signal.c:94-95, 104-118 · system_call.s:110-112 · sched.c:148 · signal.c:96-101")
    myths = [
        ("kill 은 즉시 죽인다", "비트만 켠다 (exit.c:40). 처리는 대상의 다음 사용자 복귀 때."),
        ("SIG_IGN 은 시그널을 막는다", "비트는 켜졌다가 do_signal 에서 버려진다. 막는(미루는) 것은 blocked."),
        ("핸들러는 커널이 호출하고 커널 스택에서 돈다", "사용자 모드·사용자 스택. 커널은 iret 목적지만 바꾸고, 복귀는 restorer."),
        ("SIGKILL 은 어떤 경우에도 보류되지 않는다", "0.11 은 sa_mask 경로를 막지 않는다 (signal.c:118, 코드 추론)."),
        ("pause() 는 -1/EINTR 을 돌려준다", "0.11 sys_pause 는 항상 0 (sched.c:148)."),
        ("SIGSTOP 은 프로세스를 멈춘다", "0.11 기본 처분은 종료 (signal.c:96-101). TASK_STOPPED 대입 코드 없음."),
    ]
    for i, (m, a) in enumerate(myths):
        col, row = i % 2, i // 2
        x, y = 1100 + col * 16050, 4300 + row * 3400
        d.shape(p, x, y, 15450, 3200, K.INK)
        d.shape(p, x, y, 15450, 130, K.MUTED)
        para(d, p, x + 300, y + 350, 14850, 1000, "✗ " + m, 15, K.MUTED, True)
        para(d, p, x + 300, y + 1400, 14850, 1700, "→ " + a, 14, K.PAPER)

    # 45 이해 확인
    p = d.slide("이해 확인 질문", K.S_QUIZ,
                "4문항 — 질문 먼저, 클릭 후 정답 · 근거 줄 번호는 정답 안에")
    qs = [
        ("Q1", "kill(pid, SIGINT) 가 반환된 직후, 대상 프로세스는 이미 핸들러를 실행했는가?",
         "아니다. send_sig 는 p->signal 비트만 켠다(exit.c:40). 대상이 INTERRUPTIBLE 이면 다음 schedule() 이 깨우고"
         "(sched.c:117-119), 시스템 콜·타이머에서 사용자 모드로 돌아갈 때 ret_from_sys_call(system_call.s:109-119)이 do_signal 을 부른다."),
        ("Q2", "signal(SIGINT, h) 로 건 h 가 시작하는 순간 ESP 는 시스템 콜 직전보다 몇 바이트 아래이며 [esp]·[esp+4] 에는 무엇이 있는가?",
         "SA_NOMASK 고정(signal.c:56) → longs = 7(105) → 28바이트 아래. [esp] = sa_restorer(핸들러의 복귀 주소), "
         "[esp+4] = signr = 2(핸들러의 인자)(109-110)."),
        ("Q3", "signal(SIGKILL, h) 의 반환값과 errno 는? SIGKILL 은 0.11 에서 절대 보류되지 않는가?",
         "커널 -1(signal.c:52-53) → errno = 1(EPERM). ssetmask 는 SIGKILL 을 깎지만(24) do_signal 의 blocked |= sa_mask(118)는 "
         "검사가 없고 ret_from_sys_call 은 blocked 를 그대로 써서(system_call.s:110-112) 보류될 수 있다(코드 추론)."),
        ("Q4", "부모가 waitpid 로 자는 동안 SIGALRM 핸들러가 실행되었다. waitpid 의 반환과 자식 수거 여부는?",
         "SIGALRM 비트로 깨고 exit.c:189 에서 SIGCHLD 만 지운 뒤 비트가 남아 -EINTR(192) → -1, errno = 4. "
         "ZOMBIE 를 찾기 전이라 거두지 않았다. 재시작은 사용자 몫(SA_RESTART 없음)."),
    ]
    for i, (tag, q, a) in enumerate(qs):
        y = 4100 + i * 2650
        d.shape(p, 1100, y, 31500, 2550, K.INK)
        d.shape(p, 1100, y, 31500, 110, K.TEAL)
        d.text(p, 1350, y + 300, 1500, 600, tag, 16, K.TEAL, True)
        para(d, p, 2900, y + 250, 29400, 1000, q, 14, K.PAPER, True)
        para(d, p, 2900, y + 1250, 29400, 1250, "정답 — " + a, 11, K.MUTED)

    # 46 정리와 다음 회차
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "13회차 — 버퍼 캐시와 블록 장치 · 파트 E «파일·저장» 시작 · fs/buffer.c")
    cards_sz(d, p, [
        ("오늘 정리",
         "① 보내기 = 비트 켜기 — send_sig 등 8곳\n\n"
         "② 받기 = 사용자 복귀 직전 검사 — ret_from_sys_call, 한 번에 하나\n\n"
         "③ 핸들러 = iret 프레임 고쳐 쓰기 — 사용자 스택 7~8워드, 복귀는 restorer"),
        ("0.11 에서만 그런 것",
         "· src sys_kill 의 dangling else — kill(-pgrp) 는 아무것도 안 함\n"
         "· SIG_DFL = 종료 하나\n· exec 가 SIG_IGN 도 리셋\n· pause() 는 항상 0\n· sa_mask 로 SIGKILL 보류 가능"),
        ("13 예고 — 버퍼 캐시",
         "프로세스 축은 끝났다.\n\n이제 read() 가 디스크에 실제로 접근하는 때는 언제인가?\n\n"
         "fs/buffer.c · ll_rw_blk.c · hd.c"),
    ], y=4300, h=9800, t_size=18, b_size=14)
    ban(d, p, "핸들러는 누가, 어느 스택에서, 언제 — 아무도 call 하지 않고, 사용자 스택에서, 사용자 복귀 직전에", 18)


if __name__ == "__main__":
    K.run(globals())

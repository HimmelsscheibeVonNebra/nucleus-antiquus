#!/usr/bin/env python3
"""18회차 덱 — 세션·프로세스 그룹·제어 터미널 (output/18-session.pptx)

계획: materials/slide-plans/18-session.md (§2 표 47행 1:1 · §3 앞부분 명세 ·
§4 시각자료 · §5 캡처 3종(미확보 → 예상 출력 패널) · §6 이해 확인 · §8 오해 금지).
panic 경로(tty_ioctl.c:118-121)는 시연 금지 — 31·42장에 명시.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K

SESSION = dict(
    no="18", total=47, slug="18-session",
    part_no="F", part="«파이프·터미널»",
    title="18. 세션·프로세스 그룹·제어 터미널",
    question="Ctrl-C 한 번은 어떤 프로세스들에게 배달되며, 그 집합은 누가 정하는가?",
    done=17,
    today_line="Ctrl-C가 '누구에게' 가는가 — pgrp·session·tty 세 숫자와 "
               "tty_table[0].pgrp 하나",
    next_lines=[
        "17 → 18   17: 키 ^C가 copy_to_cooked → tty_intr까지 도착하는 길을 봤다 → 18: tty_intr가 고르는 '대상 집합'은 누가 정하는가",
        "18 → 19   18: 세션·그룹·전경 그룹 → 19: ls / | cnt 한 줄에서 셸이 만든 두 프로세스의 pgrp와 파이프가 함께 등장한다",
        "점선 연결 — 07: fork가 pgrp·session·tty를 복사한다 · 12: 시그널은 비트이고 do_signal이 처리한다",
    ],
    road_note=("오늘은 10단계 전부를 밟는다 — 상태도(18·19) · 비교(17·27·32·34) · 시연(35-42) · "
               "정답(43) · 확인(46).\n부제: 실행 중인 프로그램은 죽고 셸은 살아남는 이유는 커널의 "
               "어느 숫자에 있는가?"),
    STRUCT=dict(
        teal=["proc", "fs", "chr", "entry"],
        today=[("kernel/sys.c", "setsid · setpgid"),
               ("fs/open.c", "tty 특례"),
               ("tty_ioctl.c", "TIOCSPGRP"),
               ("tty_io.c", "tty_intr"),
               ("kernel/exit.c", "kill · kill_session")],
        flow="^C → tty_intr → pgrp == tty->pgrp 인 태스크 전부 signal |= 2",
        up="↑ 비트만 켠다",
        user="sh · 수업용 sess / pgkill / fgswap",
    ),
)

CHECKS = dict(
    captions={
        5: "src/kernel/chr_drv/tty_io.c:117-119",
        7: "src/include/linux/sched.h:86-96",
        8: "src/include/linux/sched.h:113-122",
        10: "src/kernel/sys.c:201-204",
        11: "src/kernel/fork.c:80-92",
        12: "src/init/main.c:189-200",
        13: "src/kernel/sys.c:206-214",
        14: "src/lib/setsid.c:7-10",
        15: "src/fs/open.c:162-175",
        16: "src/fs/char_dev.c:21-32",
        20: "src/kernel/chr_drv/tty_io.c:111-120",
        21: "src/kernel/sys.c:185-198",
        24: "src/kernel/exit.c:60-72",
        25: "src/kernel/exit.c:73-81",
        28: "src/kernel/exit.c:124-129",
        30: "src/fs/ioctl.c:35-45",
        31: "src/kernel/chr_drv/tty_ioctl.c:115-124",
    },
    required=[
        "tty_intr", "sys_setsid", "sys_setpgid", "sys_getpgrp", "sys_kill",
        "kill_session", "send_sig", "TIOCSPGRP", "TIOCGPGRP", "TIOCSCTTY",
        "tty_table[0].pgrp", "INIT_TASK", "leader", "session", "pgrp",
        "dangling else", "SIGHUP", "rw_tty", "rw_ttyx", "TASK_STOPPED",
        "시연 금지", "panic(\"tty_ioctl: dev<0\")", "수업용 lab 추가 프로그램",
        "원본 src 아님", "sess.c", "pgkill.c", "fgswap.c", "ps0",
        "kill(0)", "current->pid", "확인 전",
    ],
    prereq=[
        ("tty_intr", "src/kernel/chr_drv/tty_io.c:111-120"),
        ("세션 리더", "src/fs/open.c:162-175"),
        ("setsid", "src/fs/open.c:162-175"),
        ("sys_kill", "src/kernel/exit.c:73-81"),
    ],
    structure_nodes=["system_call.s", "sys.c", "open.c", "tty_io.c", "exit.c"],
    capture_slides=[37, 39, 41],
)

EXAMPLE = "수업용 lab 추가 프로그램 — 원본 src 아님"


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width 안에서 줄바꿈 (ASCII 단어 중간에서는 끊지 않음)."""
    out, line, w = [], "", 0.0
    for ch in text:
        if ch == "\n":
            out.append(line)
            line, w = "", 0.0
            continue
        cw = K.text_width(ch, size)
        if w + cw > width and line:
            brk = line.rfind(" ")
            if ch != " " and brk > 0:
                nxt = line[brk + 1:] + ch
                out.append(line[:brk].rstrip())
                line, w = nxt, K.text_width(nxt, size)
            else:
                out.append(line)
                line, w = ("" if ch == " " else ch), (0.0 if ch == " " else cw)
        else:
            line += ch
            w += cw
    out.append(line)
    return "\n".join(out)


def para(d, p, x, y, w, h, text, size=16, color=K.PAPER, bold=False):
    d.text(p, x, y, w, h, wrap_kr(text, w * 0.97, size), size, color, bold)


def pane(d, p, x, y, w, h, caption, body, size=12, cap=K.TEAL):
    d.shape(p, x, y, w, h, 0x071A24)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, body, size, K.PAPER, mono=True)


def mono_w(line, size):
    return sum(2 if ord(ch) >= 0x2E80 else 1 for ch in line) * size * 21.5


def auto_pane(d, p, x, y, w, h, caption, text, start=13, cap=K.TEAL):
    lines = text.split("\n")
    size = start
    while size > 8 and (1150 + len(lines) * size * 43 > h - 150
                        or max(mono_w(l, size) for l in lines) > w - 750):
        size -= 1
    pane(d, p, x, y, w, h, caption, text, size, cap)


def code_h(n, size):
    return 1450 + n * size * 46


def src_lines(path, start, end):
    """deckkit.code_lines 와 같은 주석 제거 + 공통 들여쓰기 축소, 말줄임 없음.

    deckkit.code_lines 는 '!'(as86 주석)를 모든 파일에 적용해 C 의 `if (!pid)` 를
    `if (` 로 잘라 버린다 — 그래서 '!' 는 .s 파일에만 적용한다."""
    lines = (K.ROOT / path).read_text().splitlines()
    markers = ("!", "/*", "//") if path.endswith(".s") else ("/*", "//")
    body = []
    for i in range(start, end + 1):
        line = lines[i - 1].expandtabs(4)
        for marker in markers:
            line = line.split(marker, 1)[0]
        if line.lstrip().startswith("*"):
            line = ""
        body.append((i, line.rstrip()))
    ind = min((len(l) - len(l.lstrip()) for _, l in body if l.strip()), default=0)
    return [f"{i:3}  {l[ind:]}".rstrip() for i, l in body], ind


def codep(d, p, path, start, end, x, y, w, maxh, top=14, extra=""):
    """원본 src 코드 패널 — maxh·w 안에 들어가는 가장 큰 글자. 반환: 패널 높이."""
    shown, ind = src_lines(path, start, end)
    n = len(shown)
    size = top
    while size > 9 and (code_h(n, size) > maxh
                        or max(mono_w(l, size) for l in shown) > w - 750):
        size -= 1
    h = min(maxh, code_h(n, size))
    d.shape(p, x, y, w, h, 0x071A24)
    caption = f"{path}:{start}-{end}  / 인라인 주석 생략"
    if ind:
        caption += " · 들여쓰기 축소"
    if extra:
        caption += f"  ·  {extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1350, "\n".join(shown), size, K.PAPER, mono=True)
    return h


def raw_lines(path, start, end):
    lines = (K.ROOT / path).read_text().splitlines()
    return [f"{i:3}  {lines[i - 1].expandtabs(4)}".rstrip() for i in range(start, end + 1)]


def raw_panel(d, p, path, start, end, x, y, w, h, extra="주석 포함 원문"):
    """주석을 지우지 않는 코드 패널 (INIT_TASK처럼 주석이 곧 의미인 곳)."""
    caption = f"{path}:{start}-{end}  / {extra}"
    auto_pane(d, p, x, y, w, h, caption, "\n".join(raw_lines(path, start, end)), start=13)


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
        s2v = min(K.fit_size(l, s2, w - 500, min_size=8) for l in l2.split("\n"))
        d.text(p, x + 250, ty + 820, w - 500, h - (ty - y) - 900, l2, s2v, c2v)


def cards_sz(d, p, cards, y, h, t_size=17, b_size=14):
    gap, total = 600, 31500
    width = (total - gap * (len(cards) - 1)) // len(cards)
    for i, (title, body) in enumerate(cards):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL if i % 2 == 0 else K.MUTED)
        tsize = min((K.fit_size(line, t_size, width - 1100, min_size=10)
                     for line in title.split("\n")), default=t_size)
        d.text(p, x + 550, y + 650, width - 1100, 1700, title, tsize, K.INK, True)
        d.text(p, x + 550, y + 2500, width - 1100, h - 2700,
               wrap_kr(body, (width - 1100) * 0.97, b_size), b_size, K.INK)


def badge(d, p, x, y, w, text, fill=K.TEAL, h=700, size=13):
    d.shape(p, x, y, w, h, fill)
    d.text(p, x + 150, y + (h - 520) // 2, w - 300, 520, text,
           K.fit_size(text, size, w - 300, min_size=9), K.INK, True)


def arrow(d, p, x, y, glyph, size=24, color=K.TEAL, w=1400, h=900):
    d.text(p, x, y, w, h, glyph, size, color, True)


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 300, 1200, 500, tag, 15, tag_color, True)
    para(d, p, x + 1500, y + 300, w - 1800, h - 400, body, size, K.PAPER)


# ── 수업용 예제 (원본 src 아님) ────────────────────────────────
SESS_C = """#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
int main(void) {
  printf("before: pid=%d ppid=%d pgrp=%d\\n", getpid(), getppid(), getpgrp());
  if (fork() == 0) {
    int s = setsid();
    printf("child : setsid=%d pgrp=%d\\n", s, getpgrp());
    printf("child : open(/dev/tty)=%d\\n", open("/dev/tty", O_RDWR));
    printf("child : open(/dev/tty0)=%d\\n", open("/dev/tty0", O_RDWR));
    pause();
    _exit(0);
  }
  sleep(1);
  return 0;
}"""

PGKILL_C = """#include <stdio.h>
#include <signal.h>
#include <unistd.h>
#include <sys/wait.h>
int main(void) {
  int a, b, r, st;
  if ((a = fork()) == 0) { setpgid(0, 0); pause(); _exit(0); }
  setpgid(a, a);                     /* 경쟁 회피 관용구 */
  if ((b = fork()) == 0) { setpgid(0, a); pause(); _exit(0); }
  setpgid(b, a);
  printf("kill(-%d)=%d\\n", a, kill(-a, SIGTERM));   /* 그룹 a 전체? */
  sleep(1);
  st = 0; r = waitpid(a, &st, WNOHANG); printf("A: waitpid=%d st=%04x\\n", r, st);
  st = 0; r = waitpid(b, &st, WNOHANG); printf("B: waitpid=%d st=%04x\\n", r, st);
  kill(a, SIGKILL); kill(b, SIGKILL);  /* 정리 */
  return 0;
}"""

FGSWAP_C = """#include <stdio.h>
#include <unistd.h>
#include <termios.h>
int main(void) {
  int c, old, now, st;
  ioctl(0, TIOCGPGRP, &old);
  printf("before tty pgrp=%d\\n", old);
  if ((c = fork()) == 0) { setpgid(0, 0); for (;;) pause(); }
  setpgid(c, c);
  ioctl(0, TIOCSPGRP, &c);             /* 전경 그룹 = 자식 */
  ioctl(0, TIOCGPGRP, &now);
  printf("now tty pgrp=%d  (press Ctrl-C)\\n", now);
  wait(&st);
  printf("child died, status=%04x\\n", st);
  ioctl(0, TIOCSPGRP, &old);           /* 복구 */
  printf("restored %d\\n", old);
  return 0;
}"""

DAEMON_C = """if (fork()) _exit(0);   /* ① 부모 퇴장 */
setsid();               /* ② 새 세션, tty = -1 */
if (fork()) _exit(0);   /* ③ 리더가 아니게 */
chdir("/");
close(0); close(1); close(2);
/* 이후 데몬 본업 … */"""

PS0 = """define ps0
  set $i = 0
  while $i < 64
    if task[$i]
      printf "%2d pid=%d fa=%d pgrp=%d sess=%d lead=%d tty=%d st=%d\\n", \\
        $i, task[$i]->pid, task[$i]->father, task[$i]->pgrp, \\
        task[$i]->session, task[$i]->leader, task[$i]->tty, task[$i]->state
    end
    set $i = $i + 1
  end
  printf "tty_table[0].pgrp=%d\\n", tty_table[0].pgrp
end"""


def populate(d):
    # ── 05 배경: 17회차의 마지막 줄 ───────────────────────────
    p = d.slide("17회차의 마지막 줄에서 출발", K.S_BG,
                "kernel/chr_drv/tty_io.c:117-119 — 17회차에서 ^C가 도착한 곳 · ISIG 분기(200-209)의 내부는 17회차 내용")
    codep(d, p, "src/kernel/chr_drv/tty_io.c", 117, 119, 1100, 4300, 19700, 4400, top=16)
    para(d, p, 1100, 9000, 19700, 5200,
         "17회차는 키 ^C가 copy_to_cooked의 ISIG 분기에서 tty_intr(tty, INTMASK)로 넘어가는 데서 끝났다.\n\n"
         "이 세 줄이 하는 일은 숫자 비교 하나다 — 슬롯 64개를 돌며 task[i]->pgrp 와 tty->pgrp 가 "
         "같으면 SIGINT 비트(mask = 2)를 켠다.", 16)
    qbox(d, p, 21600, 4300, 11000, 4600, "①",
         "task[i]->pgrp — 각 태스크의 그룹 번호는 누가 정했나?", K.TEAL, 16)
    qbox(d, p, 21600, 9300, 11000, 4600, "②",
         "tty->pgrp — 터미널의 '전경 그룹' 번호는 누가 정했나?", K.TEAL, 16)
    d.banner(p, "오늘은 이 두 숫자를 쓰는 코드를 src/ 에서 전부 찾는다 — 그 집합이 곧 Ctrl-C의 수신자다")

    # ── 06 배경: 네 개의 이름 ─────────────────────────────────
    p = d.slide("네 개의 이름 — 세션 · 프로세스 그룹 · 제어 터미널 · 전경 그룹", K.S_BG,
                "include/linux/sched.h:89·96 · tty_struct.pgrp — 그림의 pid 숫자는 설명용 예시(실측 아님)")
    d.outline(p, 1100, 4300, 17800, 10000, K.TEAL, 90)
    d.text(p, 1400, 4400, 17200, 550, "세션 session = 7 · 세션 리더 pid 7 (leader = 1) · 설명용 예시",
           13, K.TEAL, True)
    d.outline(p, 1500, 5200, 6800, 4100, K.MUTED, 60)
    d.text(p, 1700, 5300, 6400, 500, "그룹 pgrp = 7", 13, K.MUTED, True)
    nbox(d, p, 1900, 6100, 6000, 2700, "pid 7 · sh", "leader = 1 · tty = 0\n그룹 리더이기도 함\n(pgrp == pid)", s1=15, s2=12)
    d.outline(p, 8800, 5200, 9700, 4100, K.TEAL, 90)
    d.text(p, 9000, 5300, 9300, 500, "그룹 pgrp = 9 — 전경 그룹", 13, K.TEAL, True)
    nbox(d, p, 9200, 6100, 4300, 2700, "pid 9 · cat", "pgrp 9\nleader 0", s1=15, s2=12)
    nbox(d, p, 13800, 6100, 4300, 2700, "pid 10 · grep", "pgrp 9\nleader 0", s1=15, s2=12)
    nbox(d, p, 1900, 10000, 7600, 2000, "tty_table[0] — 콘솔", "pgrp = 9  (전경 그룹 번호)",
         K.TEAL, s1=15, s2=13)
    arrow(d, p, 9700, 10350, "→", 22, K.TEAL, w=1000)
    d.text(p, 10800, 10200, 7800, 1900,
           "^C → tty_intr → pgrp 9 인 태스크 전부\n(cat · grep). 셸 7은 비교에서 빠진다", 13, K.PAPER)
    d.text(p, 1500, 12400, 17200, 1700,
           "세션 하나 ↔ 제어 터미널 하나 · 터미널 하나 ↔ 전경 그룹 번호 하나\n"
           "그룹·세션은 '같은 숫자를 가진 태스크들'일 뿐 별도 객체가 없다", 13, K.MUTED)
    d.table(p, 19500, 4300, [4000, 4400, 4700], [
        ["개념", "0.11 필드", "값"],
        ["세션", "session", "리더의 pid"],
        ["세션 리더", "leader", "1 / 0"],
        ["프로세스 그룹", "pgrp", "그룹 번호"],
        ["그룹 리더", "(필드 없음)", "pgrp == pid"],
        ["제어 터미널", "tty", "minor · −1 = 없음"],
        ["전경 그룹", "tty_struct.pgrp", "그룹 번호 · 0 = 없음"],
    ], row_h=1150, size=13)
    para(d, p, 19500, 12550, 13100, 1800,
         "주의 — leader 는 '그룹 리더'가 아니라 세션 리더다(setsid만 1로 만든다).", 14, K.TEAL, True)
    d.banner(p, "0.11에서 이 넷은 객체가 아니라 숫자 필드다 — 집합은 '같은 숫자'로만 정의된다")

    # ── 07 코드: task_struct 필드 ─────────────────────────────
    p = d.slide("task_struct에서 오늘 쓰는 필드", K.S_CODE,
                "include/linux/sched.h:86-96 — 96행 주석 원문: \"-1 if no tty, so it must be signed\"")
    codep(d, p, "src/include/linux/sched.h", 86, 96, 1100, 4300, 17500, 10000, top=13)
    d.table(p, 19100, 4300, [2900, 4400, 6200], [
        ["필드", "의미", "값을 바꾸는 곳"],
        ["pid", "내 번호", "fork.c:83"],
        ["father", "부모의 pid 숫자", "fork.c:84 · exit.c:110"],
        ["pgrp", "프로세스 그룹", "fork 복사 · sys.c:195·211"],
        ["session", "세션 번호", "fork 복사 · sys.c:211"],
        ["leader", "세션 리더 1/0", "fork.c:88 · sys.c:210"],
        ["tty", "제어 터미널 minor", "sys.c:212 · open.c:166"],
    ], row_h=1150, size=13)
    para(d, p, 19100, 12600, 13500, 1800,
         "father 는 포인터가 아니라 pid 숫자 — 부모를 찾을 때마다 64슬롯을 다시 훑는다(tell_father).", 14)
    d.banner(p, "89행 한 줄 + 96행 한 줄 — 오늘의 모든 판정은 이 여섯 숫자로 끝난다")

    # ── 08 코드: INIT_TASK ────────────────────────────────────
    p = d.slide("모든 값의 시작: INIT_TASK", K.S_CODE,
                "include/linux/sched.h:113-122 — 주석이 곧 필드 순서표라 주석 포함 원문으로 인용")
    raw_panel(d, p, "src/include/linux/sched.h", 113, 122, 1100, 4300, 19700, 8200)
    for i, (t, sub) in enumerate([("pid 0", "117 첫 값"), ("father −1", "부모 없음"),
                                  ("pgrp 0", "그룹 0"), ("session 0", "세션 0"),
                                  ("leader 0", "리더 아님"), ("tty −1", "121 첫 값")]):
        x = 22000 + (i % 2) * 5400
        y = 4300 + (i // 2) * 2000
        nbox(d, p, x, y, 5200, 1800, t, sub, K.TEAL if t.startswith(("pgrp", "tty")) else K.PAPER,
             s1=16, s2=12)
    para(d, p, 22000, 10500, 10600, 3800,
         "task[0]은 세션 리더도 아니고 터미널도 없다. 이후 모든 태스크는 fork의 *p = *current 로 "
         "여기서 복사된다(07회차).", 14)
    para(d, p, 1100, 12700, 19700, 1900,
         "117 /* pid etc.. */ 0,-1,0,0,0 → pid, father, pgrp, session, leader\n"
         "121 /* fs info */ -1,0022,… → tty = −1, umask 0022", 14, K.MUTED)
    d.banner(p, "pgrp 0 · tty −1 — 이 두 초기값이 init과 /etc/rc 셸까지 그대로 내려간다")

    # ── 09 코드: 사용자 예제 1 sess.c ─────────────────────────
    p = d.slide("사용자 예제 1: sess.c", K.S_CODE,
                "수업용 lab 추가 프로그램(원본 src 아님) · 예정 위치 lab/userprog/18-sess.c · 실행 결과는 시연 B(38-39장)")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "sess.c — " + EXAMPLE, SESS_C, start=13)
    badge(d, p, 22000, 4300, 10600, EXAMPLE, K.TEAL)
    para(d, p, 22000, 5400, 10600, 9000,
         "이 프로그램이 오늘 따라갈 호출 다섯 개:\n\n"
         "· getpid / getppid / getpgrp — 필드 읽기 (10장)\n"
         "· fork — 무엇을 물려주나 (11장)\n"
         "· setsid — 새 세션·tty −1 (13장)\n"
         "· open(\"/dev/tty\") — major 5 (15-16장)\n"
         "· open(\"/dev/tty0\") — major 4, 제어 터미널 획득 (15장)\n\n"
         "결과를 먼저 예측해 두고, 시연 B에서 맞춰 본다.", 14)

    # ── 10 코드: getpgrp·getppid ──────────────────────────────
    p = d.slide("getpgrp · getppid는 필드 하나 읽기", K.S_CODE,
                "include/unistd.h:80·97·114·117·124-126 · include/linux/sys.h:83-85 · 05회차 _syscall0 → 04회차 int $0x80 경로 재사용")
    codep(d, p, "src/kernel/sys.c", 201, 204, 1100, 4300, 14800, 4300, top=14)
    codep(d, p, "src/kernel/sched.c", 348, 356, 1100, 8900, 14800, 5500, top=13)
    d.table(p, 16500, 4300, [3700, 2300, 4300, 5800], [
        ["사용자 호출", "__NR", "sys_call_table", "구현 (src/)"],
        ["getpid", "20", "sys_getpid", "sched.c:348"],
        ["kill", "37", "sys_kill", "exit.c:60"],
        ["ioctl", "54", "sys_ioctl", "fs/ioctl.c:30"],
        ["setpgid", "57", "sys_setpgid", "sys.c:181"],
        ["getppid", "64", "sys_getppid", "sched.c:353"],
        ["getpgrp", "65", "sys_getpgrp", "sys.c:201"],
        ["setsid", "66", "sys_setsid", "sys.c:206"],
    ], row_h=1050, size=13)
    para(d, p, 16500, 12900, 16100, 1500,
         "번호 → sys.h:83-85 의 칸 → 구현. 읽기 셋은 current-> 필드 하나를 돌려줄 뿐이다.", 14)
    d.banner(p, "pgrp를 '계산'하는 코드는 없다 — 누가 언제 써 넣었는지만 추적하면 된다")

    # ── 11 코드: fork 상속 ────────────────────────────────────
    p = d.slide("fork가 물려주는 것, 물려주지 않는 것", K.S_CODE,
                "kernel/fork.c:80-92 — 81행 주석 \"this doesn't copy the supervisor stack\" · 88행 \"process leadership doesn't inherit\"")
    codep(d, p, "src/kernel/fork.c", 80, 92, 1100, 4300, 19700, 10100, top=13)
    d.table(p, 22000, 4300, [3600, 7000], [
        ["처리", "필드"],
        ["복사 (81)", "pgrp · session · tty · fd"],
        ["새 값 (83-84)", "pid · father"],
        ["0으로 (86-88)", "signal · alarm · leader"],
    ], row_h=1300, size=13)
    para(d, p, 22000, 9800, 10600, 4600,
         "결론 — 자식은 부모와 같은 그룹 · 같은 세션 · 같은 제어 터미널(sigaction 도 복사).\n단 세션 리더는 아니다(88).\n\n"
         "그래서 셸이 띄운 명령은 아무것도 하지 않으면 셸과 같은 pgrp 로 시작한다.", 14)
    d.banner(p, "*p = *current 한 줄이 pgrp·session·tty 상속의 전부다 — 07회차의 그 줄")

    # ── 12 코드: init과 로그인 셸 ─────────────────────────────
    p = d.slide("init과 첫 로그인 셸의 숫자", K.S_CODE,
                "init/main.c:173-175(init의 open·dup) · 179-185(/etc/rc 셸) · 189-206(로그인 셸 루프) — 표의 pid는 코드 추론, 실측은 시연 A")
    codep(d, p, "src/init/main.c", 189, 200, 1100, 4300, 16500, 10100, top=12)
    d.table(p, 18100, 4300, [4300, 2000, 2000, 2000, 2000, 2200], [
        ["태스크", "pid", "pgrp", "sess", "lead", "tty"],
        ["task[0]", "0", "0", "0", "0", "−1"],
        ["init", "1", "0", "0", "0", "−1"],
        ["/etc/rc 셸", "2?", "0", "0", "0", "−1"],
        ["로그인 셸", "S", "S", "S", "1", "0"],
    ], row_h=1100, size=13)
    para(d, p, 18100, 10000, 14500, 4400,
         "init은 173행에서 /dev/tty0 을 열지만 leader = 0 → 제어 터미널 없음.\n"
         "/etc/rc 셸(179-185)도 setsid 없음 → 같은 숫자.\n"
         "로그인 셸 자식만 195 close → 196 setsid() → 197 open(\"/dev/tty0\") → 200 execve.\n"
         "pid 숫자(2?, S)는 시연 A의 ps0 로 확인한다.", 13)
    d.banner(p, "196-197 두 줄 — setsid 뒤 tty 를 처음 여는 순간 로그인 셸이 콘솔의 주인이 된다")

    # ── 13 코드: sys_setsid ───────────────────────────────────
    p = d.slide("sys_setsid 다섯 줄", K.S_CODE,
                "kernel/sys.c:206-214 · include/linux/kernel.h:21 suser() = (current->euid == 0)")
    codep(d, p, "src/kernel/sys.c", 206, 214, 1100, 4300, 19700, 8000, top=15)
    para(d, p, 22000, 4300, 10600, 10100,
         "208  leader 이고 root 가 아니면 −EPERM\n"
         "210  leader = 1\n"
         "211  session = pgrp = pid\n"
         "212  tty = −1  ← 제어 터미널을 놓는다\n"
         "213  새 pgrp 반환\n\n"
         "게스트 셸은 root — 리더가 두 번 불러도 −EPERM 이 나지 않는다.\n\n"
         "POSIX 의 '같은 번호의 그룹이 이미 있으면 EPERM' 검사는 없다.", 14)
    para(d, p, 1100, 12700, 19700, 1700,
         "212행 뒤에도 열린 fd 0/1/2 는 그대로다 — 막히는 것은 /dev/tty 와 Ctrl-C 수신(16장).", 14, K.TEAL)
    d.banner(p, "setsid = 세 숫자를 내 pid 로 + tty 를 −1 로 — 그 이상은 아무것도 하지 않는다")

    # ── 14 코드: lib/setsid.c ─────────────────────────────────
    p = d.slide("커널 lib에는 setsid 래퍼만", K.S_CODE,
                "lib/setsid.c:7-10 — init(main.c:196)이 쓰기 때문에 커널 안에 있다 · 05회차 _syscallN 매크로")
    codep(d, p, "src/lib/setsid.c", 7, 10, 1100, 4300, 19700, 4600, top=16)
    d.table(p, 1100, 9400, [6000, 6500, 7200], [
        ["래퍼", "커널 소스 lib/", "사용자 프로그램"],
        ["setsid", "있음 (setsid.c)", "게스트 libc"],
        ["setpgid · getpgrp", "없음", "게스트 libc"],
        ["ioctl · kill", "없음", "게스트 libc"],
    ], row_h=1150, size=13)
    auto_pane(d, p, 22000, 4300, 10600, 10100, "게스트 libc에 래퍼가 없을 때 (대안)",
              "#define __LIBRARY__\n#include <unistd.h>\n\n"
              "_syscall2(int,setpgid,\n  int,pid,int,pgid)\n"
              "_syscall3(int,ioctl,\n  int,fd,int,cmd,\n  long,arg)\n"
              "_syscall0(int,getpgrp)", start=13)
    d.banner(p, "커널 lib/ 는 커널 자신(init)을 위한 것 — 사용자 프로그램은 게스트 libc를 쓴다(05회차)")

    # ── 15 코드: sys_open tty 특례 ────────────────────────────
    p = d.slide("sys_open의 tty 특례", K.S_CODE,
                "fs/open.c:162-175 — 162행 주석 원문: \"ttys are somewhat special (ttyxx major==4, tty major==5)\"")
    codep(d, p, "src/fs/open.c", 162, 175, 1100, 4300, 19700, 10100, top=13)
    para(d, p, 22000, 4300, 10600, 10100,
         "164  major 4 (/dev/ttyx)\n"
         "165  leader && tty < 0 이면\n"
         "166    tty = MINOR\n"
         "167    tty_table[tty].pgrp = 내 pgrp\n\n"
         "169  major 5 (/dev/tty)\n"
         "170  tty < 0 이면 fd·file 되돌리고 −EPERM\n\n"
         "다른 세션이 이미 그 tty 를 갖고 있는지는 보지 않는다.", 14)
    d.banner(p, "0.11의 정의 — 제어 터미널 = 터미널 없는 세션 리더가 처음 연 tty")

    # ── 16 코드: char_dev rw_ttyx / rw_tty ────────────────────
    p = d.slide("/dev/ttyx와 /dev/tty — 읽기·쓰기 경로", K.S_CODE,
                "fs/char_dev.c:21-32 · crw_table 85-91 (4 = rw_ttyx, 5 = rw_tty)")
    codep(d, p, "src/fs/char_dev.c", 21, 32, 1100, 4300, 19700, 9000, top=13)
    d.table(p, 22000, 4300, [3200, 7400], [
        ["major", "crw_table 칸"],
        ["4 /dev/ttyx", "rw_ttyx — minor 그대로"],
        ["5 /dev/tty", "rw_tty — current->tty 로"],
    ], row_h=1200, size=13)
    para(d, p, 22000, 8300, 10600, 6100,
         "rw_ttyx(21-25)는 current->tty 를 보지 않는다.\n\n"
         "rw_tty(27-32)만 tty < 0 이면 −EPERM.\n\n"
         "→ setsid 뒤에도 fd 0/1/2(/dev/tty0, major 4)로 읽고 쓰기는 그대로 된다.", 14)
    para(d, p, 1100, 13500, 19700, 900,
         "/dev/tty 는 '내 제어 터미널'의 별명 — 별명은 tty ≥ 0 일 때만 풀린다.", 13, K.TEAL)
    d.banner(p, "setsid가 막는 것은 /dev/tty 와 Ctrl-C 수신뿐 — 터미널 입출력 자체가 아니다")

    # ── 17 비교 ②: 제어 터미널 open/ioctl 결과 ────────────────
    p = d.slide("비교 ②: 제어 터미널 관련 open/ioctl 결과", K.S_CMP,
                "범위 = fs/open.c:163-175 분기 전부 + tty_ioctl.c:165-166 TIOCSCTTY — '소유 검사' 열은 전부 없음")
    d.table(p, 1100, 4300, [1500, 6700, 3700, 3800, 4400, 3000, 8400], [
        ["", "조건", "결과", "current->tty", "tty_table[].pgrp", "소유 검사", "0.11에서 이 경우"],
        ["(a)", "major 4 · leader && tty<0", "열림 + 획득", "−1 → minor", "← 내 pgrp", "없음", "로그인 셸 (main.c:197)"],
        ["(b)", "major 4 · leader · tty≥0", "열림", "그대로", "그대로", "없음", "셸이 tty 를 다시 open"],
        ["(c)", "major 4 · leader 아님", "열림", "그대로", "그대로", "없음", "init(main.c:173) · rc 셸"],
        ["(d)", "major 5 · tty≥0", "열림", "그대로", "그대로", "없음", "셸 자식의 /dev/tty"],
        ["(e)", "major 5 · tty<0", "−EPERM", "그대로", "그대로", "—", "setsid 직후 /dev/tty"],
        ["(f)", "ioctl(TIOCSCTTY)", "−EINVAL", "그대로", "그대로", "—", "\"set controlling term NI\""],
    ], row_h=1150, size=13)
    para(d, p, 1100, 12500, 31500, 2000,
         "(a)만 상태를 바꾼다 — 그것도 이미 다른 세션의 전경 그룹이 있든 없든 덮어쓴다. "
         "(c) 때문에 init 과 /etc/rc 셸은 콘솔에 글을 쓰면서도 제어 터미널이 없다.", 15)
    d.banner(p, "획득 경로는 (a) 하나, 거부는 (e)·(f) 둘 — 남의 터미널인지 묻는 행은 없다")

    # ── 18 상태도 ①: 한 태스크의 4-튜플 ───────────────────────
    p = d.slide("상태 변화도 ①: 한 태스크의 (pgrp, session, leader, tty)", K.S_STATE,
                "fork.c:81·88 · sys.c:191-195·208-212 · open.c:165-167 · exit.c:124-129 — Linux 0.11 · 실패 전환은 상태를 바꾸지 않는 자기 루프")
    row1 = [("INIT_TASK", "(0, 0, 0, −1)\nsched.h:117·121"),
            ("fork 상속", "(부모 pgrp, 부모 sess, 0, 부모 tty)"),
            ("그룹 변경", "(g, 그대로, 0, 그대로)")]
    row2 = [("ZOMBIE", "부수: tty_table[tty].pgrp = 0\n세션 전체 SIGHUP"),
            ("제어 터미널 보유", "(pid, pid, 1, minor)\n부수: tty_table[minor].pgrp = pid"),
            ("세션 리더 · 터미널 없음", "(pid, pid, 1, −1)\nfd 0/1/2 는 그대로 열림")]
    for i, (t, sub) in enumerate(row1):
        nbox(d, p, 1100 + i * 11000, 4200, 9500, 2200, t, sub, K.PAPER, s1=15, s2=12)
    for i, (t, sub) in enumerate(row2):
        fill = K.MUTED if i == 0 else (K.TEAL if i == 1 else K.PAPER)
        nbox(d, p, 1100 + i * 11000, 7300, 9500, 2200, t, sub, fill, s1=15, s2=11)
    arrow(d, p, 10650, 4650, "→", 22, K.TEAL, w=1000)
    arrow(d, p, 21650, 4650, "→", 22, K.TEAL, w=1000)
    d.text(p, 1100, 6450, 10300, 500, "fork: *p=*current · leader=0 (fork.c:81·88)", 11, K.TEAL, True)
    d.text(p, 12100, 6450, 9900, 500, "setpgid(0,g) (sys.c:191-195)", 11, K.TEAL, True)
    arrow(d, p, 27300, 6420, "↓", 16, K.TEAL, w=700, h=700)
    d.text(p, 28000, 6450, 4600, 500, "setsid (sys.c:208-212)", 11, K.TEAL, True)
    arrow(d, p, 21650, 7850, "←", 22, K.TEAL, w=1000)
    arrow(d, p, 10650, 7850, "←", 22, K.TEAL, w=1000)
    d.text(p, 12100, 9550, 10000, 500, "← open major 4 (open.c:165-167)", 11, K.TEAL, True)
    d.text(p, 1100, 9550, 10500, 500, "← exit (exit.c:124-129) — 리더일 때", 11, K.TEAL, True)
    d.text(p, 23100, 9550, 9500, 500, "fork 상속 상태에서도 바로 setsid 가능", 11, K.MUTED)
    d.table(p, 1100, 10200, [4400, 11300, 15800], [
        ["전환", "부수 효과 · 유지 조건", "실패 (점선 자기 루프)"],
        ["setpgid", "대상의 pgrp 만 바뀜", "대상 leader −EPERM(191) · 다른 세션 −EPERM(193) · 없음 −ESRCH(198)"],
        ["setsid", "fd 0/1/2 유지 — rw_ttyx 로 계속 입출력", "leader && !suser() → −EPERM (208-209)"],
        ["open major 4", "tty_table[minor].pgrp = pgrp (167)", "실패 없음 — 조건이 안 맞으면 그냥 열림"],
        ["exit (leader)", "tty pgrp = 0 (125) · kill_session (129)", "—"],
    ], row_h=880, size=12)

    # ── 19 상태도 ②: tty_table[0].pgrp 의 생애 ─────────────────
    p = d.slide("상태 변화도 ②: tty_table[0].pgrp의 생애", K.S_STATE,
                "tty_io.c:59 초기값 · 쓰기 open.c:167 · tty_ioctl.c:172 · exit.c:125 · 읽기 tty_io.c:115·118 · tty_ioctl.c:169 — Linux 0.11")
    vals = [("0", "tty_io.c:59 초기값"), ("S", "로그인 셸 pid"), ("x", "누군가의 그룹"),
            ("S", "셸로 되돌림"), ("0", "Ctrl-C 무효"), ("S'", "새 셸 pid")]
    bw, gap = 4300, 1140
    for i, (v, sub) in enumerate(vals):
        x = 1100 + i * (bw + gap)
        fill = K.MUTED if v == "0" else K.PAPER
        nbox(d, p, x, 4300, bw, 1700, v, sub, fill, s1=20, s2=11)
        if i < 5:
            arrow(d, p, x + bw + 150, 4650, "→", 20, K.TEAL, w=900)
    labels = ["open (main.c:197 → open.c:167)", "TIOCSPGRP x (tty_ioctl.c:172)",
              "TIOCSPGRP S", "리더 exit (exit.c:125)", "init 이 새 셸 (main.c:189-200)"]
    for i, lab in enumerate(labels):
        x = 1100 + (i + 1) * (bw + gap) - gap // 2 - 300
        d.text(p, x, 6150 + (i % 2) * 550, bw + 1000, 500, lab, 10, K.TEAL, True)
    auto_pane(d, p, 1100, 7600, 19700, 6800,
              "호스트 grep -rn -e '->pgrp' -e '.pgrp' src/ — tty 쪽 줄만 (실제 출력)",
              "fs/open.c:167:  tty_table[current->tty].pgrp = current->pgrp;\n"
              "kernel/chr_drv/tty_ioctl.c:172:  tty->pgrp=get_fs_long(...);\n"
              "kernel/exit.c:125:  tty_table[current->tty].pgrp = 0;\n"
              "kernel/chr_drv/tty_io.c:115:  if (tty->pgrp <= 0)\n"
              "kernel/chr_drv/tty_io.c:118:  ... task[i]->pgrp==tty->pgrp)\n"
              "kernel/chr_drv/tty_ioctl.c:169:  put_fs_long(tty->pgrp, ...);\n"
              "(초기값 tty_io.c:59 \"0, /* initial pgrp */\" 는 주석으로 찾음)", start=12)
    para(d, p, 22000, 7600, 10600, 6800,
         "쓰는 곳 3 + 초기값 1\n읽는 곳 2 (tty_intr · TIOCGPGRP)\n\n"
         "값이 0 인 동안 Ctrl-C 는 아무에게도 가지 않는다(115-116).\n\n"
         "x 는 '아무 숫자나' — TIOCSPGRP 는 검사하지 않는다(31장).", 14)

    # ── 20 코드: tty_intr 다시 ────────────────────────────────
    p = d.slide("tty_intr 다시 보기: \"누구에게\"", K.S_CODE,
                "kernel/chr_drv/tty_io.c:111-120 · 깨우기는 sched.c:117-119(12회차) · sleep_on은 sched.c:151-161 UNINTERRUPTIBLE · 호출 지점 200-209는 17회차")
    codep(d, p, "src/kernel/chr_drv/tty_io.c", 111, 120, 1100, 4300, 19700, 8000, top=15)
    para(d, p, 22000, 4300, 10600, 10100,
         "115-116  pgrp ≤ 0 이면 return → init·rc 셸(pgrp 0)은 Ctrl-C 를 절대 받지 않는다.\n\n"
         "117-119  task[0] 부터 전 슬롯, pgrp 일치만 본다 — session·uid·권한 검사 없음.\n\n"
         "깨우기 없음 — 비트만 켠다. schedule()의 sched.c:117-119 가 INTERRUPTIBLE 만 깨운다.", 14)
    para(d, p, 1100, 12500, 19700, 1900,
         "파이프 sleep_on(fs/pipe.c:22·52)처럼 UNINTERRUPTIBLE 로 잠든 태스크는 Ctrl-C 로 바로 "
         "깨어나지 않는다 — 배달 ≠ 즉시 종료.", 13, K.TEAL)
    d.banner(p, "\"누구에게\"의 답 = task[i]->pgrp == tty->pgrp — 남은 일은 두 숫자의 출처")

    # ── 21 코드: sys_setpgid ──────────────────────────────────
    p = d.slide("sys_setpgid: Linus의 고백", K.S_CODE,
                "kernel/sys.c:176-199 — 주석 176-180은 원문 인용, 본문은 185-198 발췌")
    codep(d, p, "src/kernel/sys.c", 185, 198, 1100, 4300, 19700, 10100, top=13)
    quote = " ".join(l.split("*", 1)[1].strip() for l in raw_lines("src/kernel/sys.c", 177, 179))
    d.shape(p, 22000, 4300, 10600, 3900, K.INK)
    d.text(p, 22300, 4450, 10000, 500, "sys.c:177-179 주석 원문", 12, K.TEAL, True)
    para(d, p, 22300, 5050, 10000, 3100, "\"" + quote + "\"", 13, K.PAPER)
    para(d, p, 22000, 8500, 10600, 5900,
         "185-188  0 은 current->pid 로\n"
         "189-190  pid 로 슬롯 탐색\n"
         "191-192  대상이 세션 리더 → −EPERM\n"
         "193-194  다른 세션 → −EPERM\n"
         "195      pgrp = pgid\n"
         "198      못 찾음 → −ESRCH", 14)
    d.banner(p, "\"I also don't fully understand sessions/pgrp etc.\" — 검사 두 개뿐인 이유")

    # ── 22 코드: setpgid가 검사하지 않는 것 ───────────────────
    p = d.slide("setpgid가 검사하지 않는 것", K.S_CODE,
                "kernel/sys.c:189-195 — POSIX 규칙(자기 자신 또는 exec 전의 자식, 같은 세션의 기존 그룹)은 0.11 동작이 아니다")
    cards_sz(d, p, [
        ("검사함 (191-194)",
         "· 대상이 세션 리더가 아닐 것\n\n"
         "· 대상과 호출자가 같은 session 일 것\n\n"
         "이 둘을 통과하면 195행에서 바로 대입."),
        ("검사하지 않음",
         "· 대상이 나 또는 내 자식인지 — 같은 세션의 아무 프로세스나 바꾼다\n\n"
         "· pgid 가 이미 있는 그룹인지, 그 그룹이 같은 세션인지\n\n"
         "· 대상이 이미 exec 했는지"),
        ("그래서",
         "부모·자식 양쪽에서 setpgid(child, child) 를 부르는 관용구(23장)는 0.11 에서도 "
         "결과가 같다 — 순서 경쟁이 있어도 둘 다 성공.\n\n"
         "남의 프로세스를 내 그룹에 넣는 것도 가능."),
    ], y=4300, h=10100, t_size=18, b_size=14)
    d.banner(p, "0.11의 setpgid = '같은 세션이면 누구든, 아무 번호로나'")

    # ── 23 코드: 사용자 예제 2 pgkill.c ──────────────────────
    p = d.slide("사용자 예제 2: pgkill.c", K.S_CODE,
                "수업용 lab 추가 프로그램(원본 src 아님) · 예정 위치 lab/userprog/18-pgkill.c · WIFEXITED 대신 원시 status 출력(include/sys/wait.h:13 괄호 오류, 11회차)")
    auto_pane(d, p, 1100, 4300, 22800, 10100, "pgkill.c — " + EXAMPLE, PGKILL_C, start=12)
    badge(d, p, 24300, 4300, 8300, "수업용 — 원본 src 아님", K.TEAL)
    para(d, p, 24300, 5400, 8300, 9000,
         "자식 A: setpgid(0,0) — 그룹 A 의 첫 멤버.\n"
         "자식 B: setpgid(0,A) — 그룹 A 에 합류.\n\n"
         "kill(-A, SIGTERM) 의 기대: A·B 둘 다 종료, status 0x4000 = 1<<(15-1).\n\n"
         "원본 src 에서는? — 24-26장에서 코드로 판정한다.", 14)

    # ── 24 코드: sys_kill (1) ─────────────────────────────────
    p = d.slide("sys_kill (1): pid==0과 pid>0 — kill(0)의 기준은 내 pid", K.S_CODE,
                "kernel/exit.c:60-72 · 대조 sys_waitpid exit.c:158-160 — 12회차 표의 \"pid==0: 내 pgrp 전체\"를 여기서 정정")
    codep(d, p, "src/kernel/exit.c", 60, 72, 1100, 4300, 19700, 10100, top=13)
    para(d, p, 22000, 4300, 10600, 5200,
         "66  (*p)->pgrp == current->pid\n"
         "→ '내 그룹'이 아니라 '내 pid 가 번호인 그룹'.\n\n"
         "67  send_sig(…, 1) — priv = 1 이라 권한 검사 생략.\n\n"
         "65·69 while (--p > &FIRST_TASK) — task[0] 제외.", 14)
    d.table(p, 22000, 9800, [3800, 6800], [
        ["호출", "고르는 기준"],
        ["kill(0, sig)", "pgrp == current->pid (66)"],
        ["waitpid(0, …)", "pgrp == current->pgrp (159)"],
    ], row_h=1150, size=12)
    para(d, p, 22000, 13400, 10600, 1000, "그룹 리더(pgrp == pid)일 때만 둘이 같다.", 13, K.TEAL)

    # ── 25 코드: sys_kill (2) dangling else ───────────────────
    p = d.slide("sys_kill (2): 원본의 dangling else", K.S_CODE,
                "kernel/exit.c:73-81 — 들여쓰기는 원문 그대로 · lab/kernel/exit.c 는 중괄호를 넣어 고친 수정본(build/source-changes.patch)")
    codep(d, p, "src/kernel/exit.c", 73, 81, 1100, 4300, 19700, 7500, top=15)
    para(d, p, 22000, 4300, 10600, 10100,
         "눈으로 읽으면\n73 pid == −1 → 전체\n76 else → pid < −1 → 그룹\n\n"
         "C 문법으로 읽으면\n76행 else 는 가장 가까운 if, 즉 74행 if (err = send_sig(…)) 에 붙는다.\n\n"
         "→ pid < −1 갈래는 존재하지 않는다.", 14)
    para(d, p, 1100, 12100, 19700, 2300,
         "dangling else — 중괄호 없는 중첩 if 에서 else 가 가장 가까운 if 에 붙는 규칙. "
         "같은 파일의 sys_waitpid(158-163)는 중괄호가 있어 정상이다.", 13, K.TEAL)
    d.banner(p, "원본 src 에서 kill(-pgid, sig) 는 아무에게도 보내지 않고 0 을 반환한다")

    # ── 26 코드: 구문 트리 ────────────────────────────────────
    p = d.slide("구문 트리로 다시 읽기 — kill(-1)과 kill(-g)", K.S_CODE,
                "kernel/exit.c:73-80 · 결과 '원본'은 코드 추론(호스트에서 같은 구조의 축소 C로 재현 가능) · 'lab'은 lab/kernel/exit.c 수정본")
    auto_pane(d, p, 1100, 4300, 15400, 5800, "보이는 구조 (들여쓰기)",
              "else if (pid == -1)\n"
              "  while (--p > &FIRST_TASK)\n"
              "    if (err = send_sig(sig,*p,0))\n"
              "      retval = err;\n"
              "else            /* pid < -1 ? */\n"
              "  while (--p > &FIRST_TASK)\n"
              "    if (pgrp == -pid) send_sig…", start=12)
    auto_pane(d, p, 17200, 4300, 15400, 5800, "컴파일러가 보는 구조",
              "else if (pid == -1)\n"
              "  while (--p > &FIRST_TASK)\n"
              "    if (err = send_sig(sig,*p,0))\n"
              "      retval = err;\n"
              "    else        /* 74행 if 의 else */\n"
              "      while (--p > &FIRST_TASK)\n"
              "        if (pgrp == -pid) send_sig…\n"
              "/* pid < -1: 어느 갈래도 아님 */", start=12, cap=K.ORANGE)
    d.table(p, 1100, 10400, [5600, 14200, 11700], [
        ["호출", "원본 src (코드 추론)", "lab 수정본"],
        ["kill(-g, sig), g > 1", "어느 갈래도 아님 → 아무에게도 안 보냄 · 0 반환", "pgrp == g 인 태스크 전부"],
        ["kill(-1, sig)", "빈 슬롯 −EINVAL 기록 · 첫 성공 뒤 남은 슬롯 중 pgrp == 1 만", "task[0] 제외 전부 · 빈 슬롯 −EINVAL"],
    ], row_h=1300, size=12)

    # ── 27 비교 ①: 시그널 배달 단위 ──────────────────────────
    p = d.slide("비교 ①: 시그널 배달 단위", K.S_CMP,
                "범위 = 원본 src 에서 signal 비트를 켜는 모든 경로 (grep 'signal |=' · 'send_sig(') — 12회차 sys_kill 표를 '배달 단위' 축으로 재배치")
    d.table(p, 1100, 4200, [2400, 7400, 4900, 4300, 3700, 3300, 5500], [
        ["단위", "경로 (src/)", "선택 기준", "시그널", "권한 검사", "task[0]", "원본 vs lab"],
        ["자기 자신", "pipe.c:49 · math_emulate.c:34", "current", "SIGPIPE·SIGFPE", "없음", "—", "같음"],
        ["단일", "sys_kill pid>0 (exit.c:69-72)", "pid 일치", "지정", "send_sig", "제외", "같음"],
        ["단일", "exit.c:93·113 · sched.c:114", "부모·init·alarm 주인", "SIGCHLD·ALRM", "없음", "—", "같음"],
        ["그룹", "tty_intr (tty_io.c:117-119)", "tty->pgrp", "SIGINT·SIGQUIT", "없음", "포함(pgrp 0)", "같음"],
        ["그룹", "sys_kill 0 (exit.c:65-68)", "pgrp == 내 pid", "지정", "priv=1 생략", "제외", "같음"],
        ["그룹", "sys_kill <−1 (exit.c:76-79)", "pgrp == −pid", "지정", "send_sig", "제외", "원본 도달 불가"],
        ["세션", "kill_session (exit.c:46-54)", "session", "SIGHUP 고정", "없음", "제외", "같음"],
        ["전체", "sys_kill −1 (exit.c:73-75)", "모든 슬롯", "지정", "send_sig", "제외", "원본 왜곡"],
    ], row_h=1050, size=12)
    d.text(p, 1100, 13750, 31500, 700,
           "math_emulate.c:41 (last_task_used_math SIGFPE)도 단일 단위 · send_sig 권한 = priv / 같은 euid / suser (exit.c:39)",
           12, K.MUTED)
    d.banner(p, "원본에서 그룹 단위로 확실히 동작하는 경로는 tty_intr 하나뿐이다")

    # ── 28 코드: do_exit와 kill_session ───────────────────────
    p = d.slide("세션 리더의 퇴장: do_exit와 kill_session", K.S_CODE,
                "kernel/exit.c:124-129 · 46-54 · SIGHUP 기본 동작 signal.c:96-100 · init 의 \"child %d died\" main.c:205")
    codep(d, p, "src/kernel/exit.c", 124, 129, 1100, 4300, 15400, 5200, top=13)
    codep(d, p, "src/kernel/exit.c", 46, 54, 17200, 4300, 15400, 6200, top=13)
    para(d, p, 1100, 10000, 15400, 4400,
         "124-125 리더이고 tty 가 있으면 tty_table[tty].pgrp = 0\n"
         "128-129 리더면 kill_session()\n\n"
         "→ 로그인 셸이 끝나면 같은 세션의 백그라운드 작업도 SIGHUP 으로 끝난다.", 14)
    para(d, p, 17200, 10800, 15400, 3600,
         "같은 session 전부(task[0] 제외, 자기 자신 포함)에 SIGHUP 비트 — 권한 검사 없음.\n"
         "SIGHUP 기본 = do_exit(1<<0). setsid 로 나간 프로세스는 세션이 달라 살아남는다.", 13)
    d.banner(p, "리더 퇴장 = 터미널의 전경 그룹 0 + 세션 전체 SIGHUP → init 이 새 셸을 띄운다")

    # ── 29 코드: 사용자 예제 3 fgswap.c ──────────────────────
    p = d.slide("사용자 예제 3: fgswap.c — Ctrl-C 대상 바꾸기", K.S_CODE,
                "수업용 lab 추가 프로그램(원본 src 아님) · 예정 위치 lab/userprog/18-fgswap.c · include/termios.h:21-23 TIOCSCTTY 0x540E · TIOCGPGRP 0x540F · TIOCSPGRP 0x5410")
    auto_pane(d, p, 1100, 4300, 20300, 10100, "fgswap.c — " + EXAMPLE, FGSWAP_C, start=12)
    badge(d, p, 21800, 4300, 10800, EXAMPLE, K.TEAL)
    chain = [("ioctl(0, TIOCSPGRP, &c)", "unistd.h:114 __NR_ioctl 54"),
             ("sys_ioctl", "fs/ioctl.c:30-46 · major 4"),
             ("ioctl_table[4] = tty_ioctl", "fs/ioctl.c:24"),
             ("tty->pgrp = get_fs_long(arg)", "tty_ioctl.c:171-173")]
    for i, (t, sub) in enumerate(chain):
        nbox(d, p, 21800, 5300 + i * 1950, 10800, 1600, t, sub, K.PAPER, s1=13, s2=11)
        if i < 3:
            arrow(d, p, 26900, 6870 + i * 1950, "↓", 12, K.TEAL, w=600, h=450)
    d.text(p, 21800, 13250, 10800, 1100,
           "기대: Ctrl-C 에 자식만 종료 (status 0x0002 = 1<<(SIGINT-1)), 부모는 복구 출력", 12, K.TEAL)

    # ── 30 코드: sys_ioctl ────────────────────────────────────
    p = d.slide("ioctl의 길: sys_ioctl → tty_ioctl", K.S_CODE,
                "fs/ioctl.c:35-45 · ioctl_table 19-27 — 4(/dev/ttyx)·5(/dev/tty) 모두 tty_ioctl")
    codep(d, p, "src/fs/ioctl.c", 35, 45, 1100, 4300, 19700, 9000, top=13)
    d.table(p, 22000, 4300, [2600, 8000], [
        ["major", "ioctl_table 칸"],
        ["0-3", "NULL → −ENOTTY"],
        ["4", "tty_ioctl (/dev/ttyx)"],
        ["5", "tty_ioctl (/dev/tty)"],
        ["6-7", "NULL → −ENOTTY"],
    ], row_h=1050, size=13)
    para(d, p, 22000, 9900, 10600, 4500,
         "fd → filp → inode → i_zone[0](장치 번호) → MAJOR 로 칸을 고른다.\n\n"
         "같은 tty_ioctl 이 dev 의 major 를 보고 5 이면 current->tty 로 바꾼다 — 다음 장의 빈틈.", 13)
    d.banner(p, "TIOCSPGRP 는 '파일 디스크립터에 대한 ioctl' — tty fd 만 있으면 누구나 부를 수 있다")

    # ── 31 코드: TIOCSPGRP와 panic ────────────────────────────
    p = d.slide("TIOCSPGRP와 /dev/tty의 빈틈 — panic은 시연 금지", K.S_CODE,
                "kernel/chr_drv/tty_ioctl.c:115-124 · 165-173 · 대조 char_dev.c:29-30(rw_tty −EPERM) — panic 경로는 코드 추론으로만 설명")
    codep(d, p, "src/kernel/chr_drv/tty_ioctl.c", 115, 124, 1100, 4300, 15400, 7700, top=12)
    codep(d, p, "src/kernel/chr_drv/tty_ioctl.c", 165, 173, 17200, 4300, 15400, 7700, top=12)
    para(d, p, 1100, 12200, 15400, 2300,
         "118-121 /dev/tty(major 5) fd 로 ioctl 할 때 current->tty < 0 이면 panic.\n"
         "경로: /dev/tty open(tty ≥ 0) → setsid()(tty = −1) → 같은 fd 로 ioctl.", 12)
    para(d, p, 17200, 12200, 15400, 2300,
         "172 호출자 세션·권한·그룹 존재 여부를 보지 않고 아무 숫자나 대입.\n"
         "같은 상황의 read/write 는 rw_tty 가 −EPERM 으로 막는다.", 12)
    d.outline(p, 1100, 14650, 31500, 1900, K.ORANGE, 120)
    d.banner(p, "시연 금지 — /dev/tty fd + setsid() + ioctl → panic(\"tty_ioctl: dev<0\"): "
             "게스트 커널이 멈춘다. 코드로만 설명한다.", y=14850, size=18)

    # ── 32 비교: 셸이 살아남는 두 방식 ────────────────────────
    p = d.slide("셸은 왜 살아남는가: 가능한 두 방식", K.S_CMP,
                "kernel/signal.c:94-95 (SIG_IGN → return) · fs/exec.c:322-323 (exec 가 sa_handler 전부 NULL) · tty_ioctl.c:171-173 — 판정은 시연 A")
    cards_sz(d, p, [
        ("(가) 같은 그룹 + SIGINT 무시",
         "셸·명령이 같은 pgrp → tty_intr 가 둘 다에 비트를 켠다.\n\n"
         "셸: sa_handler == 1(SIG_IGN) → do_signal 94-95 에서 return.\n\n"
         "명령: exec 가 처분을 SIG_DFL 로 초기화(SIG_IGN 도) → 종료.\n\n"
         "부작용: cmd & 도 Ctrl-C 에 죽는다."),
        ("(나) 작업마다 그룹 + TIOCSPGRP",
         "셸이 fork 뒤 setpgid 로 작업 그룹을 만들고 TIOCSPGRP 로 전경 그룹을 바꾼다.\n\n"
         "셸은 전경 그룹 밖 → 비트 자체가 켜지지 않는다.\n\n"
         "작업이 끝나면 셸이 TIOCSPGRP 로 자기 그룹을 되돌려야 한다."),
        ("게스트 /bin/sh 는? — 확인 전",
         "커널은 둘 다 허용한다 — 정책은 셸의 몫.\n\n"
         "이미지 문자열에 _setpgid · _tcsetpgrp · \"Job control is enabled\" 흔적은 있지만 "
         "소스로는 판정할 수 없다.\n\n"
         "시연 A 에서 b sys_setpgid · b tty_ioctl if cmd==0x5410 으로 판정한 뒤에만 말한다."),
    ], y=4300, h=10100, t_size=17, b_size=13)
    d.banner(p, "커널은 정책을 정하지 않는다 — 숫자 비교만 하고, 어느 숫자를 쓸지는 셸이 정한다")

    # ── 33 코드: 데몬화 ───────────────────────────────────────
    p = d.slide("사용자 예제 4: 데몬화 패턴 (0.11 범위)", K.S_CODE,
                "수업용 예시 코드(원본 src 아님) · 근거 fork.c:88 · sys.c:208-212 · open.c:165 — umask·/dev/null 리다이렉션 등 현대 관용구는 언급만")
    auto_pane(d, p, 1100, 4300, 12600, 5600, "daemon 골격 — 수업용 예시", DAEMON_C, start=13)
    d.table(p, 14300, 4300, [2000, 16300], [
        ["줄", "0.11 근거"],
        ["①", "1차 fork 자식은 leader 아님 (fork.c:88) → setsid 성공"],
        ["②", "tty = −1 → Ctrl-C · 로그인 셸 SIGHUP 과 무관"],
        ["③", "leader 아님 → tty 를 열어도 open.c:165 불충족"],
        ["close", "fd 0/1/2 — 콘솔과의 마지막 연결"],
    ], row_h=1100, size=14)
    para(d, p, 1100, 10400, 31500, 3900,
         "③을 빼고 /dev/tty0 을 열면? — 데몬이 터미널 없는 세션 리더라 open.c:165-167 조건을 만족하고, "
         "콘솔의 전경 그룹(tty_table[0].pgrp)이 데몬의 pgrp 로 바뀐다. 이것이 시연 B 의 sess.c 가 "
         "일부러 하는 일이다.", 15)
    d.banner(p, "2차 fork 의 이유 — 0.11 에서도 '콘솔을 빼앗지 않기 위해서'")

    # ── 34 비교: 0.11에 없는 것 ───────────────────────────────
    p = d.slide("0.11에 없는 것: 작업 제어 정지와 배경 검사", K.S_CMP,
                "include/linux/sched.h:23 · exit.c:166 · tty_io.c:21 · tty.h:43 · signal.c:96-100 · signal.h:30-34 · tty_io.c:230-326 · tty_ioctl.c:165-166")
    d.table(p, 1100, 4300, [6200, 16300, 9000], [
        ["기능", "0.11 소스 사실", "결과"],
        ["정지 상태", "TASK_STOPPED 정의(sched.h:23)·검사(exit.c:166)만, 대입 없음", "정지 불가"],
        ["^Z", "TSTPMASK·SUSPEND_CHAR 정의만 (tty_io.c:21 · tty.h:43)", "^Z 는 그냥 글자"],
        ["SIGSTOP · SIGTSTP 송신", "SIG_DFL → do_exit(1<<(signr-1)) (signal.c:96-100)", "정지가 아니라 종료"],
        ["SIGCONT", "번호만 (signal.h:30)", "재개할 대상이 없음"],
        ["배경 그룹 read/write", "tty_read/write(230-326) pgrp 안 봄 · SIGTTIN/TTOU 번호만", "배경도 그대로 읽고 쓴다"],
        ["TIOCSCTTY · TIOCNOTTY", "TIOCSCTTY −EINVAL (tty_ioctl.c:165-166) · TIOCNOTTY 없음", "획득은 open 으로만"],
        ["소유 검사", "open.c:165 · tty_ioctl.c:172 어디에도 없음", "다른 세션이 빼앗을 수 있음"],
    ], row_h=1150, size=13)
    d.banner(p, "셸에 fg/bg 문자열이 있어도 커널에는 정지가 없다 — ^Z 로 멈추지 않는다")

    # ── 35 시연: 환경과 ps0 ───────────────────────────────────
    p = d.slide("시연 환경과 GDB 매크로 ps0", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 -s -S · GDB target remote :1234 · 심볼은 lab/System.map 에서 확인(_ 접두 없음) · lab sys_kill 은 원본과 다름")
    auto_pane(d, p, 1100, 4300, 20500, 10100, "GDB 매크로 ps0 — 64슬롯의 6필드 + tty_table[0].pgrp", PS0, start=12)
    para(d, p, 22300, 4300, 10300, 10100,
         "lab/System.map 에서 확인한 심볼\n"
         "tty_intr · sys_setsid · sys_setpgid · sys_kill · kill_session · tty_ioctl · task · tty_table\n\n"
         "구조체 디버그 정보가 없으면 p *task[N] 의 해당 필드 또는 x/ 오프셋 덤프로 대체.\n\n"
         "주의 — lab/kernel/exit.c 의 sys_kill 은 중괄호를 넣어 고친 수정본이다. 시연 C 의 kill(-A) "
         "결과는 원본과 다르다.", 13)

    # ── 36 시연 A ─────────────────────────────────────────────
    p = d.slide("시연 A: 부팅 직후 세션 표, 그리고 cat 실행 중", K.S_DEMO,
                "중단점 사용자 인자는 get_fs_long 전 사용자 주소 — finish 후 p tty->pgrp 로 확인 · exit 후 init 출력은 main.c:205")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — 시연 A 절차",
              "(gdb) target remote :1234\n"
              "(gdb) c                 # 셸 프롬프트까지 부팅\n"
              "^C\n"
              "(gdb) ps0               # ① 부팅 직후 표\n"
              "(gdb) b sys_setpgid\n"
              "(gdb) b tty_ioctl if cmd==0x5410\n"
              "(gdb) c                 # 게스트: cat\n"
              "  … 중단점에 걸리면 p current->pid · finish\n"
              "^C                      # cat 이 입력 대기 중\n"
              "(gdb) ps0               # ② cat 실행 중 표\n"
              "(gdb) c                 # 게스트: ^D 로 cat 종료, exit", start=12)
    para(d, p, 22000, 4300, 10600, 10100,
         "관찰\n"
         "· task0 · init · rc 계열: pgrp 0 · session 0 · leader 0 · tty −1\n"
         "· 로그인 셸: leader 1 · session = pgrp = pid · tty 0\n"
         "· tty_table[0].pgrp = 셸 pid?\n\n"
         "판정 (32장)\n"
         "· 중단점 미발생 · cat.pgrp = 셸 pid → (가)\n"
         "· 중단점 발생 · cat.pgrp = cat pid = tty_table[0].pgrp → (나)\n\n"
         "exit 후 \"child N died with code 0000\" 과 새 셸.", 13)

    # ── 37 캡처 A ─────────────────────────────────────────────
    p = d.slide("캡처 A — 부팅 직후 / cat 실행 중", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 원본 미수정 · 캡처 날짜 미정 — 아래는 코드 추론으로 만든 예상 출력, pid 숫자는 예시")
    d.placeholder_output(p, 1100, 4300, 19700, 10100,
                         "(gdb) ps0                  # ① 부팅 직후\n"
                         " 0 pid=0 fa=-1 pgrp=0 sess=0 lead=0 tty=-1 st=0\n"
                         " 1 pid=1 fa=0 pgrp=0 sess=0 lead=0 tty=-1 st=1\n"
                         " 3 pid=4 fa=1 pgrp=4 sess=4 lead=1 tty=0 st=1\n"
                         "tty_table[0].pgrp=4\n"
                         "(gdb) ps0                  # ② cat 실행 중\n"
                         " …\n"
                         " 3 pid=4 fa=1 pgrp=4 sess=4 lead=1 tty=0 st=1\n"
                         " 4 pid=7 fa=4 pgrp=? sess=4 lead=0 tty=0 st=1\n"
                         "tty_table[0].pgrp=?       # 4 → (가) / 7 → (나)",
                         "10-ps0-boot.png · 11-ps0-cat.png")
    para(d, p, 22000, 4300, 10600, 6000,
         "관찰 포인트\n"
         "· init(pid 1)의 pgrp 0 — Ctrl-C 대상이 될 수 없다\n"
         "· 로그인 셸 lead=1 · sess=pgrp=pid · tty=0\n"
         "· ② 의 cat pgrp 와 tty_table[0].pgrp", 13)
    d.shape(p, 22000, 10700, 10600, 3700, K.INK)
    d.outline(p, 22000, 10700, 10600, 3700, K.TEAL, 60)
    d.text(p, 22300, 10900, 10000, 600, "셸 방식 판정 (32장)", 15, K.TEAL, True)
    para(d, p, 22300, 11700, 10000, 2600,
         "확인 전 — 캡처 후 (가) 또는 (나)를 여기에 기록한다. 그 전에는 단정하지 않는다.", 13)

    # ── 38 시연 B ─────────────────────────────────────────────
    p = d.slide("시연 B: sess.c — setsid 전후와 터미널 빼앗기", K.S_DEMO,
                "watch 는 하드웨어 감시점 · 복구용 set var 는 'GDB 로 커널 변수 수정'임을 화면에 명시 · /dev/tty fd 로 ioctl 하는 변형은 시연 금지(31장)")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — 시연 B 절차",
              "(gdb) watch tty_table[0].pgrp\n"
              "(gdb) c                    # 게스트: ./sess\n"
              "  … 정지 1: sys_open (open.c:167)\n"
              "(gdb) bt\n"
              "(gdb) p current->pid\n"
              "(gdb) ps0\n"
              "(gdb) c                    # 게스트: Ctrl-C\n"
              "  … 정지 2: do_exit (exit.c:125) → 0\n"
              "(gdb) ps0\n"
              "# 복구가 필요하면 (GDB 로 커널 변수 수정)\n"
              "(gdb) set var tty_table[0].pgrp = <셸 pid>", start=12)
    para(d, p, 22000, 4300, 10600, 10100,
         "관찰\n"
         "· 감시점 1: current = sess 자식, leader 1, tty −1 → 0\n"
         "· Ctrl-C: tty_intr 가 sess 자식만 고른다\n"
         "· 감시점 2: 자식 do_exit → 값 0\n\n"
         "그 뒤 셸의 Ctrl-C 가 듣는가?\n"
         "tty_table[0].pgrp == 0 이면 아무 효과 없음(tty_io.c:115-116) — 셸이 TIOCSPGRP 로 "
         "되돌리는지 함께 기록한다.", 13)

    # ── 39 캡처 B ─────────────────────────────────────────────
    p = d.slide("캡처 B — 게스트 출력과 감시점 3회", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 원본 미수정 · 캡처 날짜 미정 — 예상 출력(코드 추론), P·C·S 는 pid 자리표시")
    d.placeholder_output(p, 1100, 4300, 19700, 10100,
                         "$ ./sess\n"
                         "before: pid=P ppid=S pgrp=S\n"
                         "child : setsid=C pgrp=C\n"
                         "child : open(/dev/tty)=-1        # sys.c:212, open.c:169-174\n"
                         "child : open(/dev/tty0)=3        # fd 0-2 상속 → 3\n"
                         "(gdb) Hardware watchpoint 1: tty_table[0].pgrp\n"
                         "Old value = S   New value = C    # sys_open\n"
                         "^C  (게스트)\n"
                         "Old value = C   New value = 0    # do_exit\n",
                         "20-sess-output.png · 21-watch-pgrp.png")
    para(d, p, 22000, 4300, 10600, 10100,
         "읽는 법\n\n"
         "· setsid 반환 = 자식 pid C (sys.c:213)\n"
         "· /dev/tty = −1: 방금 tty = −1 이 됐다\n"
         "· /dev/tty0 = 3: 이 open 이 콘솔을 빼앗는다 — 소유 검사 없음\n"
         "· Ctrl-C 후 0: 리더 퇴장(exit.c:125)\n\n"
         "'before' 의 pgrp 가 S 인지 P 인지는 셸 방식에 따라 다르다(시연 A).", 13)

    # ── 40 시연 C ─────────────────────────────────────────────
    p = d.slide("시연 C: pgkill과 fgswap", K.S_DEMO,
                "lab/ 수정본 sys_kill — 결과가 원본과 다르다(25-26장) · tty_intr 의 mask 2 = INTMASK (tty_io.c:19)")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — 시연 C 절차",
              "# (1) pgkill\n"
              "(gdb) b sys_kill\n"
              "(gdb) c                    # 게스트: ./pgkill\n"
              "(gdb) p pid                # 음수 -A\n"
              "(gdb) p sig ; ps0 ; c\n"
              "# (2) fgswap\n"
              "(gdb) b tty_ioctl if cmd==0x5410\n"
              "(gdb) b tty_intr\n"
              "(gdb) c                    # 게스트: ./fgswap\n"
              "(gdb) finish ; p tty_table[0].pgrp\n"
              "(gdb) c                    # 게스트: Ctrl-C\n"
              "(gdb) p tty->pgrp ; p mask", start=12)
    para(d, p, 22000, 4300, 10600, 10100,
         "관찰\n"
         "(1) pid = −A. lab 에서는 76-79 에 해당하는 루프가 실행되어 A·B 둘 다 SIGTERM 비트.\n\n"
         "원본에서는 같은 호출이 0 만 반환하고 아무도 죽지 않는다 — 25장 코드로 대조.\n\n"
         "(2) tty->pgrp 가 fgswap 자식 pid 로 바뀐 상태에서 Ctrl-C 가 자식만 고른다(mask = 2).", 13)

    # ── 41 캡처 C ─────────────────────────────────────────────
    p = d.slide("캡처 C — 그룹 kill과 전경 그룹 교체", K.S_DEMO,
                "lab/ 빌드(sys_kill 수정됨) · QEMU i386 · GDB · 캡처 날짜 미정 — 예상 출력(lab 실행 기준 코드 추론), 원본 결과는 코드 추론")
    d.placeholder_output(p, 1100, 4300, 19700, 10100,
                         "$ ./pgkill                  # lab 수정본 기준\n"
                         "kill(-A)=0\n"
                         "A: waitpid=A st=4000         # do_exit(1<<14)\n"
                         "B: waitpid=B st=4000\n"
                         "$ ./fgswap\n"
                         "before tty pgrp=G\n"
                         "now tty pgrp=C  (press Ctrl-C)\n"
                         "^C\n"
                         "child died, status=0002     # 1<<(SIGINT-1)\n"
                         "restored G",
                         "30-pgkill.png · 31-fgswap.png")
    d.table(p, 22000, 4300, [3000, 7600], [
        ["pgkill", "기대 결과"],
        ["lab", "A·B 종료 · st 4000"],
        ["원본 src", "kill=0 · 아무도 안 죽음"],
    ], row_h=1150, size=13)
    para(d, p, 22000, 8200, 10600, 6200,
         "status 읽기\n0x4000 = 1<<(SIGTERM−1) = 1<<14\n0x0002 = 1<<(SIGINT−1)\n"
         "(do_signal 의 do_exit(1<<(signr−1)), 11·12회차)\n\n"
         "각주: lab 의 sys_kill 은 원본과 다르게 수정됨 — 원본 결과는 코드 추론.", 13)

    # ── 42 시연: 관찰 vs 추론 ─────────────────────────────────
    p = d.slide("관찰 vs 추론 — 오늘 시연의 경계", K.S_DEMO,
                "공통 규격 §7 — 실제 관찰(캡처)과 코드 추론을 구분한다 · 현재 캡처 미확보: 37·39·41장은 예상 출력")
    cards_sz(d, p, [
        ("GDB 로 관찰하는 것",
         "· ps0 의 6필드와 tty_table[0].pgrp\n"
         "· setsid·open 이 바꾸는 순간(감시점)\n"
         "· tty_intr 의 tty->pgrp · mask\n"
         "· 게스트 셸의 작업 제어 여부(시연 A)\n"
         "· lab 수정본 kill(-A) 결과"),
        ("코드 추론으로만 말하는 것",
         "· 원본 src 의 kill(-g) = 0 반환 · 무효 (25-26장)\n"
         "· 원본 kill(-1) 왜곡\n"
         "· UNINTERRUPTIBLE 태스크의 Ctrl-C 지연\n"
         "· 리더 퇴장의 SIGHUP 연쇄 (부분 관찰만)"),
        ("시연 금지",
         "/dev/tty 를 연 뒤 setsid() 하고 그 fd 로 ioctl → "
         "panic(\"tty_ioctl: dev<0\") (tty_ioctl.c:118-121).\n\n"
         "게스트 커널이 멈춘다. 31장 코드로만 설명한다."),
    ], y=4300, h=10100, t_size=17, b_size=13)
    d.banner(p, "실측은 lab 수정본 위에서, 원본 src 의 다른 점은 줄 번호와 함께 추론으로 — 둘을 섞지 않는다")

    # ── 43 정답 ───────────────────────────────────────────────
    p = d.slide("질문의 답", K.S_ANS,
                "tty_io.c:117-119 · fork.c:81 · sys.c:195·211 · open.c:167 · tty_ioctl.c:172 · exit.c:125 — 셸 방식은 시연 A 결과로 기록")
    flow = [("^C", "키보드"), ("copy_to_cooked", "17회차 · ISIG"), ("tty_intr", "tty_io.c:111")]
    for i, (t, sub) in enumerate(flow):
        nbox(d, p, 1100 + i * 7400, 4200, 6400, 1800, t, sub, K.PAPER, s1=15, s2=11)
        arrow(d, p, 7550 + i * 7400, 4550, "→", 20, K.TEAL, w=900)
    nbox(d, p, 23300, 4200, 9300, 1800, "signal |= 2", "일치하는 태스크 전부", K.TEAL, s1=15, s2=11)
    eq = "task[i]->pgrp   ==   tty_table[0].pgrp"
    d.shape(p, 1100, 6300, 31500, 1500, K.TEAL)
    d.text(p, 1100 + (31500 - int(K.text_width(eq, 24))) // 2, 6600, 31000, 900, eq, 24, K.INK, True)
    cards_sz(d, p, [
        ("왼쪽 숫자를 정하는 곳",
         "fork 상속 — fork.c:81\nsetpgid — sys.c:195\nsetsid — sys.c:211"),
        ("오른쪽 숫자를 정하는 곳",
         "세션 리더의 첫 tty open — open.c:167\nTIOCSPGRP — tty_ioctl.c:172\n리더 exit → 0 — exit.c:125"),
        ("셸이 살아남는 이유",
         "시연 A 로 판정 — 확인 전.\n(가) 같은 그룹 + SIG_IGN 또는\n(나) 별도 그룹 + TIOCSPGRP"),
    ], y=8200, h=6200, t_size=16, b_size=14)
    d.banner(p, "커널은 정책을 정하지 않고 숫자 비교만 한다 — 집합을 정하는 것은 그 숫자를 쓴 사람이다")

    # ── 44 정리: 흔한 오해 ────────────────────────────────────
    p = d.slide("흔한 오해 바로잡기", K.S_WRAP,
                "계획 §8 — 0.11 기준 · 현대 커널 동작과 섞지 않는다")
    d.table(p, 1100, 4300, [13000, 18500], [
        ["오해", "0.11 사실 (근거)"],
        ["leader 는 그룹 리더다", "세션 리더다 — setsid 만 1로 만든다 (sys.c:210)"],
        ["Ctrl-Z 로 멈추고 fg 로 재개", "정지가 없다 — SIGSTOP/SIGTSTP 는 종료 (signal.c:96-100)"],
        ["kill(-pgid) 는 그룹 전체에", "원본은 dangling else 로 무효 · 0 반환 (exit.c:73-79)"],
        ["kill(0) 은 내 그룹 전체", "pgrp == current->pid 인 태스크 (exit.c:66)"],
        ["setsid 하면 터미널 입출력 불가", "fd 0/1/2 는 rw_ttyx 로 동작 — /dev/tty 만 −EPERM (char_dev.c:21-32)"],
        ["setpgid 는 나와 내 자식에게만", "같은 세션이면 누구든 (sys.c:189-195)"],
        ["Ctrl-C 면 그룹이 즉시 죽는다", "비트만 켠다 — UNINTERRUPTIBLE 은 안 깨움 (sched.c:117-119)"],
    ], row_h=1200, size=13)
    d.banner(p, "\"커널이 셸을 보호한다\"도 오해 — 커널은 pgrp 숫자만 비교한다")

    # ── 45 정리: 현대 커널 ────────────────────────────────────
    p = d.slide("현대 커널과의 차이 (1장)", K.S_WRAP,
                "개념만 — struct pid · signal_struct · tty->ctrl · disassociate_ctty · 고아 그룹 규칙의 상세 비교는 19회차")
    d.table(p, 1100, 4300, [6200, 11400, 13900], [
        ["항목", "Linux 0.11", "현대 Linux"],
        ["pgrp·session 표현", "task_struct 의 long 숫자", "struct pid 참조"],
        ["setpgid 허용 범위", "같은 세션이면 누구든, 아무 번호", "자신 또는 exec 전 자식 · 같은 세션의 기존 그룹"],
        ["제어 터미널 획득", "리더의 첫 open · 소유 검사 없음", "리더 + 소유자 없는 tty, 또는 TIOCSCTTY"],
        ["배경 그룹 read/write", "그대로 허용", "SIGTTIN / SIGTTOU"],
        ["^Z", "그냥 글자", "SIGTSTP → 정지, SIGCONT 재개"],
        ["리더 퇴장", "tty pgrp 0 + 세션 전체 SIGHUP", "전경 그룹 SIGHUP · 고아 그룹 SIGHUP+SIGCONT"],
    ], row_h=1250, size=13)
    d.banner(p, "0.11 = 숫자 대입과 비교뿐 · 현대 = 같은 개념 위에 검사와 정지를 얹었다")

    # ── 46 확인 ───────────────────────────────────────────────
    p = d.slide("이해 확인 질문", K.S_QUIZ,
                "4문항(계획 §6) — 정답은 강의 중 공개 · 근거 tty_io.c:115-119 · open.c:164-174 · exit.c:73-80 · exit.c:124-129")
    qs = [
        ("Q1", "로그인 셸에서 Ctrl-C 를 눌러도 init(pid 1)이 SIGINT 비트를 받지 않는 이유 두 가지는?",
         "정답 — init 의 pgrp 는 0(INIT_TASK 를 fork 가 복사, setsid 안 함)이고 tty_intr 는 tty->pgrp 와 같은 "
         "pgrp 만 고른다(117-119). 또 leader 가 아니라 /dev/tty0 을 열어도 제어 터미널을 얻지 않는다(open.c:165)."),
        ("Q2", "로그인 셸의 자식이 setsid() 직후 open(\"/dev/tty\") 하면? /dev/tty0 이면?",
         "정답 — /dev/tty 는 −1(EPERM): tty = −1 (sys.c:212) · open.c:169-174. /dev/tty0 은 성공하고 "
         "tty = 0, tty_table[0].pgrp = 자기 pgrp — 콘솔의 Ctrl-C 대상이 바뀐다. 소유 검사 없음."),
        ("Q3", "원본 src 커널에서 kill(-5, SIGTERM)(pgrp 5 에 둘)의 반환값과 효과는?",
         "정답 — 0 을 반환하고 아무에게도 보내지 않는다. 76행 else 가 74행 if 에 붙어 pid < −1 갈래가 없다"
         "(dangling else). lab 수정본은 둘 다 SIGTERM."),
        ("Q4", "로그인 셸이 exit 하면 같은 세션의 & 프로세스와 콘솔은?",
         "정답 — tty_table[0].pgrp = 0(exit.c:125), kill_session 으로 세션 전체 SIGHUP → 처리 안 하면 종료. "
         "고아는 father = 1. init 이 \"child N died\" 후 새 셸 → 새 pgrp. setsid 한 데몬은 무관."),
    ]
    for i, (tag, q, a) in enumerate(qs):
        y = 4200 + i * 2650
        qbox(d, p, 1100, y, 31500, 2550, tag, q, K.TEAL, 14)
        d.text(p, 2600, y + 1250, 29700, 1250, wrap_kr(a, 29400, 11), 11, K.MUTED)

    # ── 47 정리와 다음 회차 ───────────────────────────────────
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "19회차 — 종합: ls / | cnt 한 줄 · 게스트 이미지에 wc 가 없어 시연 명령은 19회차에서 정한다(여기서는 예고만)")
    cards_sz(d, p, [
        ("오늘 정리",
         "① Ctrl-C 대상 = pgrp == tty->pgrp 인 태스크 전부\n\n"
         "② 제어 터미널 = 터미널 없는 세션 리더가 처음 연 tty\n\n"
         "③ 리더 퇴장 = tty pgrp 0 + 세션 전체 SIGHUP\n\n"
         "④ 원본 kill(-pgid) 는 동작하지 않는다"),
        ("19 예고 — 종합",
         "ls / | cnt 한 줄 — 셸은 fork 를 몇 번 하고, 두 프로세스는 같은 pgrp 인가?\n\n"
         "파이프(16) · fd(15) · exec(10) · wait(11) · tty(17) · 오늘의 pgrp 가 한 줄에 모두 나온다."),
        ("떠나기 전 확인",
         "· 상태 변화도 ①의 다섯 전환을 줄 번호와 함께 말할 수 있는가\n"
         "· tty_table[0].pgrp 를 쓰는 세 곳은?\n"
         "· 셸 방식 (가)/(나) 를 시연 A 결과로 채웠는가"),
    ], y=4300, h=10100, t_size=17, b_size=13)
    d.banner(p, "파트 F «파이프·터미널» 끝 — 다음은 지금까지의 모든 숫자가 한 줄에 모이는 종합")


if __name__ == "__main__":
    K.run(globals())

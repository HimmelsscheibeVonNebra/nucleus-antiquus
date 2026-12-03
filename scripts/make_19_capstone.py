#!/usr/bin/env python3
"""19회차 덱 — 종합: 파이프라인 한 줄 `ls / | cnt`의 전체 경로와 현대 커널 비교
(output/19-capstone.pptx)

계획: materials/slide-plans/19-capstone.md (§2 표 49행 1:1 · §3 앞부분 명세 —
로드맵 01–18 완료·구조도 '전체 점등' · §4 큰 지도 2판·세 레인 상태도 ·
§5 캡처 3종(예상 출력 패널) · §6 이해 확인 · §8 오해 금지).
옛 14회차(scripts/make_14_capstone.py, `ls /`)를 파이프라인 `ls / | cnt`로 확장했다.

로컬 도우미 메모 (deckkit 불변):
- src_panel: deckkit.code_lines 는 C 파일에서도 '!'를 주석 표지로 잘라
  `while (!(size=...` 같은 줄이 사라진다. 이 덱은 '/* */'(+ .s의 '#')만 지우는
  자체 패널로 src/ 원본 줄을 읽는다. 캡션 형식은 같다: src/<파일>:<시작>-<끝>.
- tbl: 셀마다 줄바꿈·글자 크기를 맞추는 표 (deckkit.table 은 줄바꿈 셀이 넘친다).
- box: 부제가 여러 줄이어도 줄 단위로 크기를 맞추는 상자.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K

SESSION = dict(
    no="19", total=49, slug="19-capstone",
    part_no="G", part="«종합·실습»",
    title="19. 종합: 파이프라인 한 줄 `ls / | cnt`의 전체 경로와 현대 커널 비교",
    question="`ls / | cnt` 한 줄에 지금까지 배운 것이 어떻게 모두 등장하는가?",
    done=18,
    today_line="새 소스 없이 01–18의 '지도의 좌표'(파일:줄)를 `ls / | cnt` 한 줄의 경로로 꿴다",
    next_lines=[
        "18 → 19   18: Ctrl-C가 tty->pgrp의 모든 태스크에 간다 → 19: 그 pgrp 안에서 셸·ls·cnt 세 태스크가 파이프 하나로 엮인다",
        "19 → 20   19: 읽기로 지도를 완성했다 → 20: 지도의 테두리(sys_call_table)와 ⑭(schedule)를 직접 고치고 같은 GDB 방법으로 확인한다",
    ],
    road_note=("오늘은 10단계 전부를 밟는다 — 지도(09·29) · 상태도(30–31) · 비교(32–33, 41–44) · "
               "시연(34–40) · 정답(46) · 확인(47–48).\n"
               "두 부분: (1) `ls / | cnt` 전체 경로 지도 — 09–29장, (2) 현대 커널 비교(개념 수준) — 41–45장.\n"
               "게스트 이미지에 wc가 없어 16회차의 수업용 cnt(줄 수·바이트 수)를 쓴다 — 06–07장."),
    STRUCT=dict(
        teal=["proc", "mm", "fs", "blk", "chr", "entry", "main", "lib"],
        today=[],
        flow="키보드 → sh → pipe·fork·dup2 → exec → buffer·hd → 파이프 → 콘솔",
        up="↑ cnt의 write(1) → 화면",
        user="sh · ls · cnt — 세 태스크, 파이프 하나",
    ),
)

CHECKS = dict(
    captions={
        10: "src/kernel/chr_drv/tty_io.c:249-260",
        11: "src/kernel/system_call.s:80-100",
        12: "src/kernel/system_call.s:101-119",
        13: "src/fs/pipe.c:98-110",
        14: "src/kernel/fork.c:120-131",
        15: "src/mm/memory.c:225-237",
        16: "src/fs/fcntl.c:29-40",
        18: "src/fs/exec.c:319-333",
        19: "src/mm/memory.c:372-386",
        20: "src/fs/file_dev.c:24-38",
        21: "src/fs/buffer.c:267-281",
        22: "src/kernel/blk_drv/hd.c:257-267",
        23: "src/fs/pipe.c:41-53",
        24: "src/fs/inode.c:155-165",
        25: "src/kernel/chr_drv/tty_io.c:298-313",
        26: "src/kernel/exit.c:179-193",
        27: "src/kernel/chr_drv/tty_io.c:111-120",
        28: "src/kernel/sched.c:129-141",
    },
    required=[
        "wc", "cnt", "수업용", "원본 src 아님", "추론", "기존 기록", "실측 아님",
        "지도의 좌표", "int $0x80", "nr_system_calls", "ret_from_sys_call",
        "sys_pipe", "get_pipe_inode", "i_count", "f_count", "PIPE_HEAD", "PIPE_TAIL",
        "copy_process", "copy_page_tables", "do_wp_page", "un_wp_page",
        "sys_dup2", "dupfd", "sys_close", "iput", "close_on_exec",
        "do_execve", "sa_handler", "do_no_page", "open_namei", "file_read",
        "dir_entry", "getblk", "wait_on_buffer", "read_intr", "end_request",
        "unlock_buffer", "write_pipe", "read_pipe", "sleep_on",
        "TASK_UNINTERRUPTIBLE", "TASK_INTERRUPTIBLE", "TASK_ZOMBIE",
        "SIGPIPE", "EOF", "tty_write", "con_write", "set_cursor",
        "do_exit", "tell_father", "sys_waitpid", "release", "SIGCHLD",
        "tty_intr", "tty->pgrp", "setsid", "setpgid", "TIOCSPGRP", "sys_kill",
        "dangling else", "schedule", "switch_to", "ljmp", "do_timer",
        "VFS", "dentry", "페이지 캐시", "struct page", "mm_struct", "VMA",
        "EEVDF", "getdents", "상반부", "line discipline", "pipe2", "splice",
        "TASK_STOPPED", "sched_ext",
    ],
    prereq=[
        ("cnt.c", "src/fs/pipe.c:98-110"),
        ("sys_pipe", "src/fs/pipe.c:98-110"),
        ("copy_process", "src/kernel/fork.c:120-131"),
        ("sys_dup2", "src/fs/fcntl.c:29-40"),
        ("do_execve", "src/fs/exec.c:319-333"),
        ("write_pipe", "src/fs/pipe.c:41-53"),
        ("iput", "src/fs/inode.c:155-165"),
        ("tty_intr", "src/kernel/chr_drv/tty_io.c:111-120"),
    ],
    structure_nodes=["system_call.s", "keyboard.S", "tty_io.c", "console.c",
                     "fork.c", "memory.c", "page.s", "exec.c", "buffer.c",
                     "hd.c", "sched.c", "exit.c", "pipe.c", "fcntl.c"],
    capture_slides=[35, 37, 39],
)

INFER = 0xE8857A          # '추론' 태그 전용 (course-plan: 빨간 "추론" 태그)
UNINT = 0x31505E          # UNINTERRUPTIBLE 구간 채움 (상태도)
PANEL = 0x071A24
CAPNOTE = "lab/ 빌드 · QEMU i386 · GDB · 원본 커널 수정 없음 + 수업용 cnt · 캡처 날짜는 확보 시 기재"


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈한다 (ASCII 단어는 끊지 않음)."""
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


def lh(size):
    """글자 크기 size pt의 줄 높이 (1/100 mm, 여유 포함)."""
    return int(size * 44)


def para(d, p, x, y, w, h, text, size=16, color=K.PAPER, bold=False, min_size=10):
    """줄바꿈 후 높이 h에 들어갈 때까지 글자를 줄인다."""
    while True:
        wrapped = wrap_kr(text, w * 0.97, size)
        if wrapped.count("\n") * lh(size) + lh(size) <= h or size <= min_size:
            break
        size -= 1
    d.text(p, x, y, w, h, wrapped, size, color, bold)


def src_panel(d, p, path, start, end, x, y, w, h, size=13, extra=""):
    """src/ 원본 줄을 읽어 보여 주는 코드 패널 (주석만 지움 · 줄 번호 유지)."""
    raw = (K.ROOT / path).read_text(errors="replace").splitlines()
    in_block = False
    body = []
    for i in range(start, end + 1):
        s = raw[i - 1].expandtabs(4)
        out, j = "", 0
        while j < len(s):
            if in_block:
                k = s.find("*/", j)
                if k < 0:
                    j = len(s)
                    break
                in_block, j = False, k + 2
                continue
            k = s.find("/*", j)
            if k < 0:
                out += s[j:]
                break
            out += s[j:k]
            in_block, j = True, k + 2
        if path.endswith(".s") and "#" in out:
            out = out.split("#", 1)[0]
        body.append((i, out.rstrip()))
    n = len(body)
    while size > 8 and 1150 + n * lh(size) > h - 150:
        size -= 1
    limit = int((w - 700) / (size * 22.5))
    shown = []
    for i, line in body:
        entry = f"{i:3}  {line}"
        if len(entry) > limit:
            entry = entry[:limit - 2].rstrip() + " …"
        shown.append(entry)
    d.shape(p, x, y, w, h, PANEL)
    caption = f"{path}:{start}-{end}  / 주석 생략"
    if extra:
        caption += f"  ·  {extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1100, w - 700, h - 1250, "\n".join(shown), size,
           K.PAPER, mono=True)


def pane(d, p, x, y, w, h, caption, text, size=13, cap=K.TEAL):
    """임의 텍스트(사용자 예제·GDB 명령) 패널 — 높이·폭에 맞춰 글자를 줄인다."""
    lines = text.split("\n")
    while size > 8 and (1150 + len(lines) * lh(size) > h - 150 or
                        max(K.text_width(l, size) for l in lines) > (w - 700) * 1.05):
        size -= 1
    d.shape(p, x, y, w, h, PANEL)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1100, w - 700, h - 1250, text, size, K.PAPER, mono=True)


def box(d, p, x, y, w, h, l1, l2=None, fill=K.PAPER, c1=K.INK, c2=None,
        edge=None, s1=15, s2=11):
    """제목 1줄 + 부제(여러 줄 가능) 상자."""
    if fill is None:
        d.outline(p, x, y, w, h, edge or K.MUTED, 80)
    else:
        d.shape(p, x, y, w, h, fill)
        if edge:
            d.outline(p, x, y, w, h, edge, 140)
    s1v = K.fit_size(l1, s1, w - 400, min_size=9)
    if not l2:
        d.text(p, x + 200, y + (h - lh(s1v)) // 2, w - 400, lh(s1v) + 100, l1, s1v, c1, True)
        return
    s2v = s2
    while True:
        wrapped = wrap_kr(l2, (w - 400) * 0.97, s2v)
        nl = wrapped.count("\n") + 1
        if s2v <= 8 or 180 + lh(s1v) + 60 + nl * lh(s2v) <= h:
            break
        s2v -= 1
    d.text(p, x + 200, y + 160, w - 400, lh(s1v) + 50, l1, s1v, c1, True)
    d.text(p, x + 200, y + 200 + lh(s1v), w - 400, h - 260 - lh(s1v), wrapped, s2v,
           c1 if c2 is None else c2)


def badge(d, p, x, y, w, text, fill=K.TEAL, h=700, size=13):
    d.shape(p, x, y, w, h, fill)
    s = K.fit_size(text, size, w - 300, min_size=9)
    d.text(p, x + 150, y + (h - lh(s)) // 2, w - 300, lh(s) + 60, text, s, K.INK, True)


def tag(d, p, x, y, text, color=INFER, w=None, size=12):
    w = w or int(K.text_width(text, size) + 500)
    d.outline(p, x, y, w, 620, color, 70)
    d.text(p, x + 220, y + 110, w - 300, 480, text, size, color, True)


def chain(d, p, y, items, h=1500, gap=600, x=1100, total=31500, s1=13, s2=10,
          fill=K.PAPER):
    n = len(items)
    w = (total - (n - 1) * gap) // n
    for i, (t, sub) in enumerate(items):
        xi = x + i * (w + gap)
        box(d, p, xi, y, w, h, t, sub, fill, s1=s1, s2=s2)
        if i < n - 1:
            d.text(p, xi + w + (gap - 520) // 2, y + (h - 650) // 2, 560, 650,
                   "→", 14, K.TEAL, True)


def cards(d, p, items, y, h, t_size=17, b_size=14):
    gap = 600
    width = (31500 - gap * (len(items) - 1)) // len(items)
    for i, (title, body) in enumerate(items):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL)
        ts = K.fit_size(title, t_size, width - 900, min_size=11)
        d.text(p, x + 450, y + 450, width - 900, lh(ts) + 100, title, ts, K.INK, True)
        para(d, p, x + 450, y + 600 + lh(ts) + 250, width - 900,
             h - (850 + lh(ts) + 250), body, b_size, K.INK, min_size=10)


def tbl(d, p, x, y, widths, rows, row_h=1100, size=13, head_h=None, min_size=9):
    """셀마다 줄바꿈·크기 맞춤 표. rows[0] = 머리글."""
    cy = y
    for r, row in enumerate(rows):
        head = r == 0
        rh = (head_h or row_h) if head else row_h
        fill = K.TEAL if head else (0x183340 if r % 2 else 0x142E3A)
        cx = x
        for c, cell in enumerate(row):
            cw = widths[c]
            d.shape(p, cx, cy, cw, rh, fill)
            s = size
            while True:
                wrapped = wrap_kr(cell, (cw - 360) * 0.97, s)
                nl = wrapped.count("\n") + 1
                if nl * lh(s) <= rh - 160 or s <= min_size:
                    break
                s -= 1
            th = nl * lh(s)
            d.text(p, cx + 180, cy + max(60, (rh - th) // 2), cw - 360, th + 80,
                   wrapped, s, K.INK if head else K.PAPER, head)
            cx += cw
        cy += rh
    return cy


def qbox(d, p, x, y, w, h, label, body, color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, 160, h, color)
    d.text(p, x + 450, y + 200, 1400, 600, label, 16, color, True)
    para(d, p, x + 2000, y + 200, w - 2300, h - 300, body, size, K.PAPER)


# ── 큰 지도 (09·29·46장 공유 골격) ─────────────────────────────
MAP_TITLES = ["① 키 입력·tty_read", "② pipe()", "③ fork ×2", "③' COW 쓰기",
              "④ dup2·close", "⑤ exec ×2", "⑥ 폴트 적재", "⑦ ls: \"/\" 읽기",
              "⑧ 버퍼 캐시·hd", "⑨ 파이프 핑퐁", "⑩ EOF", "⑪ cnt → 콘솔",
              "⑫ exit·waitpid·SIGCHLD", "⑬ Ctrl-C·pgrp", "⑭ schedule"]
# 뱀 모양 배치: 0행 왼→오 ①–④, 1행 오→왼 ⑤–⑨, 2행 왼→오 ⑩–⑭
MAP_POS = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0),
           (4, 1), (3, 1), (2, 1), (1, 1), (0, 1),
           (0, 2), (1, 2), (2, 2), (3, 2), (4, 2)]


def big_map(d, p, subs, y0=5050, dh=2650, gy=560, s1=15, s2=12, hl=None):
    gx = 650
    w = (31500 - 4 * gx) // 5
    xs = [1100 + c * (w + gx) for c in range(5)]
    ys = [y0 + r * (dh + gy) for r in range(3)]
    d.outline(p, 1100, y0 - 780, 31500, 560, K.TEAL, 70)
    d.text(p, 1350, y0 - 700, 31000, 450,
           "테두리 — int $0x80 진입/복귀(04) · libc 래퍼·errno(05) · ret_from_sys_call → do_signal(12) : 모든 시스템 콜에서",
           11, K.TEAL, True)
    for i, (c, r) in enumerate(MAP_POS):
        if i == 14:
            fill, c1 = K.TEAL, K.INK
        elif i == 13:
            fill, c1 = None, K.PAPER
        else:
            fill, c1 = K.PAPER, K.INK
        if hl is not None and i in hl:
            fill, c1 = K.ORANGE, K.INK
        if fill is None:
            box(d, p, xs[c], ys[r], w, dh, MAP_TITLES[i], subs[i], None, K.PAPER,
                K.MUTED, edge=K.MUTED, s1=s1, s2=s2)
        else:
            box(d, p, xs[c], ys[r], w, dh, MAP_TITLES[i], subs[i], fill, c1, s1=s1, s2=s2)
    for i in range(14):
        (c1_, r1), (c2_, r2) = MAP_POS[i], MAP_POS[i + 1]
        if r1 == r2:
            gxs = xs[min(c1_, c2_)] + w
            d.text(p, gxs + (gx - 560) // 2, ys[r1] + dh // 2 - 330, 600, 650,
                   "→" if c2_ > c1_ else "←", 14, K.ORANGE, True)
        else:
            d.text(p, xs[c1_] + w // 2 - 250, ys[r1] + dh + (gy - 560) // 2 - 40, 600, 600,
                   "↓", 14, K.ORANGE, True)
    by = ys[2] + dh + 220
    d.outline(p, 1100, by, 31500, 560, K.TEAL, 70)
    d.text(p, 1350, by + 80, 27500, 450,
           "테두리 — 타이머 틱 IRQ0(06) · do_timer: --counter, cpl≠0이면 schedule — 어느 구간에나 끼어든다",
           11, K.TEAL, True)
    d.text(p, 29600, by + 90, 2900, 450, "Linux 0.11", 10, K.MUTED, True)
    return by + 560


def populate(d):
    # ── 04 구조도 뒤처리 — 종합 회차 '전체 점등' 각주 + fs 파이프 파일 라벨 ──
    page4 = d.pages.getByIndex(3)
    for i in range(page4.getCount()):
        sh = page4.getByIndex(i)
        try:
            txt = sh.getString()
        except Exception:
            continue
        if txt.startswith("Linux 0.11 · 오늘"):
            sh.setString("Linux 0.11 · 오늘 19회차 — 종합 회차는 누적 대신 '전체 점등': "
                         "`ls / | cnt` 경로가 지나는 하위 시스템 전부 진한 TEAL")
    d.shape(page4, 10340, 10650, 22260, 1500, K.TEAL)
    d.text(page4, 10600, 10760, 21800, 520,
           "fs/pipe.c · fcntl.c · open.c · read_write.c · file_dev.c · inode.c", 13, K.INK, True)
    d.text(page4, 10600, 11380, 21800, 600,
           "파이프·fd 경로 (15·16회차) · include/ — sched.h · fs.h · unistd.h · sys.h", 11, K.INK)

    # ── 05 오늘의 추적 규칙 (배경) ─────────────────────────────
    p = d.slide("오늘의 추적 규칙: 세 레인, 세 축", K.S_BG,
                "한 줄을 따라가며 세 가지만 기록한다 — 호출 순서도(실선)와 상태도(점선)를 구분한다는 02회차 약속 재확인")
    cards(d, p, [
        ("① 누가 RUNNING인가 — 세 레인",
         "셸(부모) · ls(왼쪽 자식) · cnt(오른쪽 자식).\nCPU는 한 번에 하나 — 전환은 schedule()뿐(⑭, 28장)."),
        ("② 어떻게 들어왔나 — 진입",
         "시스템 콜 int $0x80 · IRQ0 타이머 · IRQ1 키보드 · IRQ14 디스크 · 예외 14 페이지 폴트.\n다섯 종류뿐(32장)."),
        ("③ 무엇이 바뀌었나 — 데이터",
         "state · f_count · i_count · PIPE_HEAD/TAIL · b_lock · signal · exit_code.\n전환 표는 31장."),
    ], y=4400, h=5600, t_size=17, b_size=15)
    d.text(p, 1100, 10450, 31500, 600, "화살표 범례 — 09–33장 공통", 15, K.TEAL, True)
    for i, (g, t, s) in enumerate([("──▶", "실선 = 함수 호출", "같은 문맥에서 부른다: sys_read → read_pipe"),
                                   ("┈┈▶", "점선 = 잠듦 / 깨움", "sleep_on ↔ wake_up — 다른 태스크가 깨운다"),
                                   ("▽", "번개 = 하드웨어 인터럽트", "IRQ1 · IRQ14 · IRQ0 — CPU 밖에서 끼어든다")]):
        x = 1100 + i * 10700
        d.shape(p, x, 11200, 10100, 2300, K.INK)
        d.text(p, x + 300, 11380, 2000, 700, g, 18, K.ORANGE, True)
        d.text(p, x + 2300, 11420, 7600, 600, t, 15, K.PAPER, True)
        para(d, p, x + 300, 12250, 9500, 1150, s, 13, K.MUTED)
    d.banner(p, "한 줄, 세 태스크, 세 축 — 나머지는 전부 이 세 축으로 재배열된다", y=13900)

    # ── 06 전제: 게스트의 셸·ls·cnt (배경) ─────────────────────
    p = d.slide("전제: 게스트의 셸·ls·cnt — 관찰과 추론의 경계", K.S_BG,
                "왼쪽 화면은 01회차 사전 캡처(기존 기록 · lab/ 빌드 · QEMU i386 · 수정 없음). 오른쪽 표는 lab 이미지 정적 조회(호스트에서 Minix fs를 읽음) — 실행 확인 아님")
    d.picture(p, K.ROOT / "materials/01-overview/captures/02-echo-ls.png",
              1100, 5000, 13600, 7600, tag="기존 기록")
    para(d, p, 1100, 12750, 13600, 1100,
          "01회차 기록: `ls /` → bin dev etc image mnt tmp usr var (8개). 오늘은 이 출력을 터미널이 아니라 파이프로 보낸다.",
          12, K.MUTED)
    tbl(d, p, 15400, 4400, [4300, 12900], [
        ["대상", "정적 조회 결과 (실행 확인 아님)"],
        ["/bin/sh", "/bin/bash와 같은 inode · 283652바이트 · 문자열상 bash 1.12로 보임"],
        ["ls", "/usr/bin/ls · 문자열 \"GNU fileutils version 3.1\""],
        ["wc", "/bin · /usr/bin · /usr/local/bin 어디에도 없음"],
        ["있는 필터", "cat · head · tail · grep · sed · tr · more 등"],
        ["두 바이너리", "심벌 없는 a.out — 어떤 시스템 콜을 부르는지 소스로 알 수 없음"],
    ], row_h=1250, size=13)
    tag(d, p, 15400, 12150, "추론", INFER, 2000, 13)
    para(d, p, 17600, 12100, 15000, 1700,
         "셸·ls가 실제로 부르는 시스템 콜 목록은 시연 A 로그(34–35장)가 나오기 전까지 추론이다. "
         "소스를 본 것은 수업용 cnt 하나뿐.", 13, INFER)
    d.banner(p, "게스트에 wc가 없다 → 제목의 명령을 `ls / | cnt`로 정했다 (cnt = 16회차 수업용 프로그램)", y=14250, size=18)

    # ── 07 수업용 cnt (코드) ───────────────────────────────────
    p = d.slide("수업용 cnt: 무엇을 부르는지 아는 프로그램", K.S_CODE,
                "cnt.c는 수업용 lab 추가 프로그램(원본 src 아님) — 16회차와 같은 파일 · 게스트 gcc로 /usr/root/cnt 빌드(실행 확인 전, 실패 시 호스트 크로스 컴파일)")
    pane(d, p, 1100, 4400, 16000, 10000,
         "cnt.c — 수업용 lab 추가 프로그램(원본 src 아님) · wc 대용",
         "#include <unistd.h>\n"
         "#include <stdio.h>\n"
         "\n"
         "int main(void)\n"
         "{\n"
         "    char buf[512];\n"
         "    int n, i;\n"
         "    long lines = 0, bytes = 0;\n"
         "\n"
         "    while ((n = read(0, buf, sizeof buf)) > 0) {\n"
         "        bytes += n;\n"
         "        for (i = 0; i < n; i++)\n"
         "            if (buf[i] == '\\n') lines++;\n"
         "    }\n"
         "    printf(\"%ld %ld\\n\", lines, bytes);\n"
         "    return 0;\n"
         "}", size=13)
    d.text(p, 17800, 4400, 14800, 600, "왜 cat·head 대신 cnt인가", 16, K.TEAL, True)
    para(d, p, 17800, 5100, 14800, 3300,
         "· 출력(두 숫자)이 입력과 달라 \"파이프를 거쳤다\"가 화면에서 보인다.\n"
         "· 소스가 있어 호출 목록을 안다: read(0) 반복 → printf → exit.\n"
         "· read(0, buf, 512) — 512라는 요청 크기가 23장(핑퐁)에서 중요해진다.", 14)
    box(d, p, 17800, 8700, 7100, 2500, "확인 가능한 사실",
        "read(0)·exit 사용\n(소스를 보았다)", K.TEAL, s1=14, s2=12)
    box(d, p, 25500, 8700, 7100, 2500, "추론",
        "printf가 write(1)을\n언제 부르나 (stdio 버퍼)", None, INFER, INFER, edge=INFER, s1=14, s2=12)
    pane(d, p, 17800, 11500, 14800, 2900, "게스트에서 — PATH에 의존하지 않도록",
         "[/usr/root]# ls / | ./cnt", size=14)
    d.banner(p, "cnt만은 소스를 보았다 — 오늘 '사실'과 '추론'을 가르는 기준점", y=14650, size=18)

    # ── 08 셸의 파이프라인 표준 순서 (코드) ─────────────────────
    p = d.slide("셸이 파이프라인을 실행하는 표준 순서 (의사 코드)", K.S_CODE,
                "POSIX 셸의 일반형을 C 의사 코드로 — bash 1.12가 이 순서·이 호출을 그대로 쓰는지(PATH 탐색의 stat, setpgid·TIOCSPGRP 사용)는 시연 A 전까지 추론")
    pane(d, p, 1100, 4400, 19400, 10000,
         "의사 코드 — 셸(부모) 한 명이 하는 일 · 오른쪽 숫자 = 담당 회차",
         "pipe(fd);                       /* fd[0]=R fd[1]=W  16 */\n"
         "if (fork() == 0) {              /* 자식1 = ls      07 */\n"
         "    dup2(fd[1], 1);             /* fd1 → 파이프 W  15 */\n"
         "    close(fd[0]); close(fd[1]); /*                 15 */\n"
         "    execve(\"/usr/bin/ls\", …);   /*                 10 */\n"
         "}\n"
         "if (fork() == 0) {              /* 자식2 = cnt     07 */\n"
         "    dup2(fd[0], 0);             /* fd0 ← 파이프 R  15 */\n"
         "    close(fd[0]); close(fd[1]);\n"
         "    execve(\"./cnt\", …);         /*                 10 */\n"
         "}\n"
         "close(fd[0]); close(fd[1]);     /* 셸도 두 끝을!   16 */\n"
         "waitpid(…); waitpid(…);         /* 자식 둘 회수    11 */", size=12)
    tag(d, p, 21200, 4400, "추론 — 시연 A에서 확인", INFER, 7600, 13)
    tbl(d, p, 21200, 5300, [4800, 6600], [
        ["호출", "커널 도착점"],
        ["pipe", "sys_pipe (pipe.c:71)"],
        ["fork", "copy_process (fork.c:68)"],
        ["dup2", "sys_dup2 (fcntl.c:36)"],
        ["close", "sys_close (open.c:192)"],
        ["execve", "do_execve (exec.c:182)"],
        ["waitpid", "sys_waitpid (exit.c:142)"],
    ], row_h=1050, size=13)
    para(d, p, 21200, 12800, 11400, 1700,
         "커널에는 '파이프라인' 객체가 없다 — 셸이 파이프 하나와 자식 둘을 만들어 fd를 이어 붙인 결과일 뿐이다.",
         13, K.PAPER)

    # ── 09 큰 지도 1판 (구조) ──────────────────────────────────
    p = d.slide("큰 지도 (1판) — `ls / | cnt`의 열네 구간", K.S_MAP,
                "본문 10–28장은 이 지도의 박스 하나씩을 확대한다 · ⑬은 Ctrl-C를 눌렀을 때만(외곽선) · ⑭ schedule과 위·아래 테두리는 어느 구간에나 끼어든다")
    big_map(d, p, [
        "17회차\nkeyboard.S · tty_read", "16회차\nsys_pipe · get_pipe_inode",
        "07회차\nsys_fork · copy_process", "09회차\ndo_wp_page · un_wp_page",
        "15회차\nsys_dup2 · sys_close", "10회차\ndo_execve", "09회차\ndo_no_page",
        "14회차\nopen_namei · file_read", "13회차\nbread · do_hd_request",
        "16·06회차\nwrite_pipe ⇄ read_pipe", "16·15회차\niput · i_count != 2",
        "17회차\ntty_write · con_write", "11·12회차\ndo_exit · sys_waitpid",
        "18·12회차\ntty_intr · do_signal", "06회차\nsleep_on · wake_up · switch_to",
    ])

    # ── 10 ① 키 입력 → 셸의 read (코드) ───────────────────────
    p = d.slide("① 키 입력 → 셸의 read가 깨어남 (17)", K.S_CODE,
                "keyboard.S:37-77 · put_queue 88-110 → copy_to_cooked(tty_io.c:145-228, wake_up 227) → tty_read(230-288) · sleep_if_empty(122-128, interruptible_sleep_on 126)")
    chain(d, p, 4300, [
        ("▽ IRQ1 — 글자마다", "keyboard.S:37-77"),
        ("put_queue → read_q", "keyboard.S:88-110"),
        ("copy_to_cooked", "tty_io.c:145-228"),
        ("wake_up (227)", "secondary.proc_list"),
        ("tty_read → put_fs_byte", "셸 버퍼로 복사"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/kernel/chr_drv/tty_io.c", 249, 260, 1100, 6100, 16000, 7300,
              extra="tty_read 대기 루프")
    src_panel(d, p, "src/kernel/chr_drv/tty_io.c", 122, 128, 17800, 6100, 14800, 4600,
              extra="sleep_if_empty")
    box(d, p, 17800, 11000, 14800, 1300, "셸: TASK_INTERRUPTIBLE (126) → RUNNING (227)",
        None, K.ORANGE, s1=13)
    para(d, p, 17800, 12450, 14800, 1100,
         "진입: 글자마다 IRQ1(trap gate 0x21) · 셸의 read는 int $0x80 → sys_read의 S_ISCHR 분기(read_write.c:68-69) → rw_char.",
         12)
    tag(d, p, 1100, 13650, "추론", INFER, 1700, 12)
    para(d, p, 3000, 13600, 29600, 1000,
         "bash의 줄 편집기가 ICANON을 끄면 read가 글자 단위로 돌아온다 — \"한 번에 `ls / | cnt\\n`\"인지는 시연 A의 tty_read 로그로 확인한다.",
         12, INFER)

    # ── 11 시스템 콜 테두리 — 진입 (코드) ──────────────────────
    p = d.slide("시스템 콜 테두리 — 진입 (04·05)", K.S_CODE,
                "kernel/system_call.s:61 nr_system_calls = 72 · 80-100 _system_call · sched.c:411 set_system_gate(0x80,&system_call) — 지도의 위 테두리")
    src_panel(d, p, "src/kernel/system_call.s", 80, 100, 1100, 4400, 16000, 10200,
              size=12, extra="04회차")
    d.text(p, 17800, 4400, 14800, 600, "오늘 경로의 모든 시스템 콜이 이 21줄을 지난다", 15, K.TEAL, True)
    para(d, p, 17800, 5150, 14800, 4300,
         "81  cmpl $nr_system_calls-1 — 번호 검사(72개, 범위 밖은 bad_sys_call → -1)\n"
         "89–93  ds·es = 0x10(커널), fs = 0x17(사용자) — put_fs_byte·get_fs_byte가 쓰는 fs\n"
         "94  call _sys_call_table(,%eax,4) — 번호로 sys_xxx 호출\n"
         "97–100  state≠0 이거나 counter==0 이면 reschedule → schedule(⑭)",
         13)
    box(d, p, 17800, 9700, 14800, 2300, "사용자 쪽 — libc 래퍼 (05)",
        "_syscallN 매크로가 번호를 eax에 넣고 int $0x80\n음수 반환 → errno = -결과, 함수는 -1",
        K.PAPER, s1=14, s2=12)
    box(d, p, 17800, 12300, 14800, 1600, "sched.c:411 — set_system_gate(0x80, &system_call)",
        "DPL 3 — 사용자 모드에서 int $0x80 허용", K.TEAL, s1=12, s2=11)
    d.banner(p, "pipe·fork·dup2·close·execve·read·write·exit·waitpid — 전부 같은 입구", y=14750, size=18)

    # ── 12 시스템 콜 테두리 — 복귀 (코드) ──────────────────────
    p = d.slide("시스템 콜 테두리 — 복귀와 시그널, 오늘의 번호표 (04·12)", K.S_CODE,
                "kernel/system_call.s:101-119 ret_from_sys_call — 사용자 모드로 돌아갈 때만 시그널 검사 → do_signal(119) · 번호는 include/unistd.h:61-123")
    src_panel(d, p, "src/kernel/system_call.s", 101, 119, 1100, 4400, 16000, 10200,
              size=12, extra="12회차 시그널 배달")
    tbl(d, p, 17800, 4400, [3700, 2000, 9100], [
        ["시스템 콜", "번호", "오늘 누가 · 지도 구간"],
        ["read", "3", "셸(tty) ① · ls(디렉터리) ⑦ · cnt(파이프) ⑨"],
        ["write", "4", "ls → 파이프 ⑨ · cnt → tty ⑪"],
        ["pipe", "42", "셸 ②"],
        ["fork", "2", "셸 ×2 ③"],
        ["dup2 · close", "63 · 6", "두 자식 ④ · 셸 close ×2"],
        ["execve", "11", "두 자식 ⑤"],
        ["open", "5", "ls의 \"/\" ⑦"],
        ["exit · waitpid", "1 · 7", "두 자식 ⑫ · 셸 ×2 ⑫"],
    ], row_h=1000, size=12)
    para(d, p, 17800, 13500, 14800, 1100,
         "readdir·getdents 번호는 0.11에 없다 — ls는 디렉터리도 read(3)로 읽는다(20장).", 12, K.MUTED)

    # ── 13 ② pipe() (코드) ────────────────────────────────────
    p = d.slide("② pipe(): 파일 두 개, inode 하나, 페이지 하나 (16)", K.S_CODE,
                "sys_pipe(pipe.c:71-111): file_table 빈칸 2개(79-81) → filp[] 빈칸 2개(87-91) → get_pipe_inode(inode.c:228-242: i_size=페이지 234 · i_count=2 238 · i_pipe=1 240) → f_mode 1/2(106-107)")
    src_panel(d, p, "src/fs/pipe.c", 98, 110, 1100, 4400, 15600, 7200, extra="16회차")
    src_panel(d, p, "src/fs/inode.c", 238, 240, 1100, 11800, 15600, 2700, size=12,
              extra="get_pipe_inode")
    # 그림: filp[3] → file(R) → m_inode ← file(W) ← filp[4]
    box(d, p, 17400, 4500, 3200, 1500, "filp[3]", "셸 fd (예)", K.PAPER, s1=14, s2=10)
    box(d, p, 17400, 7200, 3200, 1500, "filp[4]", "셸 fd (예)", K.PAPER, s1=14, s2=10)
    box(d, p, 21400, 4500, 4300, 1500, "file (R)", "f_mode=1 · f_count=1", K.TEAL, s1=14, s2=10)
    box(d, p, 21400, 7200, 4300, 1500, "file (W)", "f_mode=2 · f_count=1", K.TEAL, s1=14, s2=10)
    for yy in (4950, 7650):
        d.text(p, 20650, yy, 700, 600, "→", 14, K.TEAL, True)
        d.text(p, 25780, yy, 700, 600, "→", 14, K.TEAL, True)
    box(d, p, 26500, 4500, 6100, 4200, "m_inode (파이프)",
        "i_count = 2\ni_pipe = 1 · i_mode = 0\ni_size = 페이지 주소\ni_zone[0] = PIPE_HEAD\ni_zone[1] = PIPE_TAIL",
        K.PAPER, s1=14, s2=11)
    d.outline(p, 17400, 9200, 15200, 1500, K.MUTED, 70)
    d.text(p, 17700, 9330, 14600, 500, "4KB 페이지 원형 버퍼 — 용량 PAGE_SIZE−1 = 4095바이트", 13, K.PAPER, True)
    d.text(p, 17700, 9930, 14600, 500, "TAIL(읽는 쪽) ──── 데이터 ──── HEAD(쓰는 쪽)  · fs.h:58-62", 12, K.MUTED, True)
    para(d, p, 17400, 11000, 15200, 2400,
         "fd 번호 3·4는 \"가장 작은 빈 칸\" 규칙의 예일 뿐(87-91) — bash가 다른 fd를 더 열어 두었으면 달라진다(추론).\n"
         "디스크에는 아무것도 없다: i_dev = 0, 이름도 없는 inode.", 13)
    d.banner(p, "파이프 = file 2 + m_inode 1 + 페이지 1 — i_count = 2는 \"살아 있는 file 구조체 수\"", y=14750, size=18)

    # ── 14 ③ fork ×2 (코드) ───────────────────────────────────
    p = d.slide("③ 셸이 두 번 fork한다 (07)", K.S_CODE,
                "_sys_fork(system_call.s:208-219) → copy_process(fork.c:68-133): counter=priority(85) · leader=0(88) · filp[i]->f_count++(120-122) · state=RUNNING(131) · copy_mem(39-61, nr*0x4000000 52)")
    src_panel(d, p, "src/kernel/fork.c", 120, 131, 1100, 4400, 16000, 6900, extra="07회차")
    tbl(d, p, 17800, 4400, [6200, 2900, 2900, 2800], [
        ["시점", "file(R)", "file(W)", "i_count"],
        ["pipe 직후", "1", "1", "2"],
        ["fork #1 (ls) 뒤", "2", "2", "2"],
        ["fork #2 (cnt) 뒤", "3", "3", "2"],
    ], row_h=1150, size=14)
    para(d, p, 17800, 9200, 14800, 2000,
         "120-122: 열린 fd마다 그 file의 f_count++ — 파이프의 두 file이 셸·자식1·자식2 세 곳에서 가리킨다.\n"
         "123-128: pwd·root·executable inode만 i_count++ — 파이프 inode는 아니다.", 13)
    box(d, p, 1100, 11600, 7700, 2700, "복사·상속되는 것",
        "task_struct 한 페이지 · LDT/TSS\nfd 표 · pgrp · session · tty", K.PAPER, s1=14, s2=12)
    box(d, p, 9400, 11600, 7700, 2700, "새로 정해지는 것",
        "pid · father = 셸\nleader = 0 (88) · counter = priority (85)", K.PAPER, s1=14, s2=12)
    box(d, p, 17800, 11600, 14800, 2700, "두 자식 모두 state = RUNNING (131)",
        "부모·자식 모두 int $0x80 복귀 지점에서 재개 — 누가 먼저 도는지는 schedule이 정한다(⑭)",
        K.ORANGE, s1=14, s2=12)
    d.banner(p, "fork는 f_count만 올린다 — 파이프 inode의 i_count는 2 그대로", y=14750, size=18)

    # ── 15 ③' COW (코드) ──────────────────────────────────────
    p = d.slide("③' fork 직후의 쓰기: Copy-on-Write (09)", K.S_CODE,
                "copy_page_tables(memory.c:150-189)가 쓰기 비트를 끄고 mem_map[]++(183) → 쓰기 시 예외 14 → page.s:28-32 → do_wp_page(247-259) → un_wp_page(221-238)")
    chain(d, p, 4300, [
        ("copy_page_tables", "쓰기 비트 끔 · mem_map[]++ 183"),
        ("자식이 스택에 씀", "dup2 인자 push 등"),
        ("▽ 예외 14", "오류 코드 bit0 = 1"),
        ("do_wp_page", "page.s:28-32 → 247-259"),
        ("un_wp_page", "복사하거나 비트만 켬"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/mm/memory.c", 225, 237, 1100, 6100, 16800, 7300, extra="09회차")
    src_panel(d, p, "src/mm/page.s", 28, 32, 18500, 6100, 14100, 3400, size=12,
              extra="한 입구, 두 갈래")
    para(d, p, 18500, 9800, 14100, 3600,
         "226-230: mem_map이 1이면(이미 혼자 쓰는 페이지) 쓰기 비트만 켠다.\n"
         "231-237: 공유 중이면 새 페이지를 받아 복사하고 원래 페이지 참조를 하나 내린다.\n"
         "부모 셸도 같은 이유로 폴트한다 — 몇 번인지는 시연 B(36–37장)에서 센다.",
         13)
    d.banner(p, "fork ×2 뒤 dup2·execve 전까지의 짧은 구간에도 COW 폴트가 난다 — 상태 변화 없음, 진입은 예외 14",
             y=13700, size=17)

    # ── 16 ④ dup2 / close (코드) ──────────────────────────────
    p = d.slide("④ 자식이 fd를 갈아 끼운다: dup2와 close (15)", K.S_CODE,
                "sys_dup2(fcntl.c:36-40) = sys_close(newfd) + dupfd(18-34: close_on_exec 해제 31 · f_count++ 32) · sys_close(open.c:192-208: --f_count가 0일 때만 iput 204-206)")
    src_panel(d, p, "src/fs/fcntl.c", 29, 40, 1100, 4400, 15600, 6600, extra="15회차")
    src_panel(d, p, "src/fs/open.c", 196, 207, 17200, 4400, 15400, 6600, extra="sys_close")
    box(d, p, 1100, 11300, 15600, 2400, "ls 자식: fd1 = tty → 파이프 W",
        "dup2(fd[1],1): tty file f_count−1 · W +1\nclose(fd[0]) R −1 · close(fd[1]) W −1", K.PAPER, s1=14, s2=12)
    box(d, p, 17200, 11300, 15400, 2400, "cnt 자식: fd0 = tty → 파이프 R",
        "dup2(fd[0],0): tty file f_count−1 · R +1\nclose(fd[0]) R −1 · close(fd[1]) W −1", K.PAPER, s1=14, s2=12)
    para(d, p, 1100, 13900, 31500, 800,
         "주의(15회차): 원본 sys_dup2는 검사보다 close가 먼저라 dup2(fd,fd)는 fd를 닫아 버리고 -EBADF를 돌려준다(38-39).",
         13, K.MUTED)
    d.banner(p, "dup2와 close는 f_count만 움직인다 — i_count는 file이 사라질 때만(204-206)", y=14750, size=18)

    # ── 17 ④' 참조 카운트 표 (배경) ────────────────────────────
    p = d.slide("④' 참조 카운트 표: 셸이 두 끝을 닫아야 하는 이유 (15·16)", K.S_BG,
                "두 단계 카운트: fd 표 → file(f_count) → inode(i_count). fork·dup은 f_count만, 마지막 close만 iput으로 i_count를 바꾼다 — 두 자식의 실행 순서는 타이밍에 따라 섞인다")
    tbl(d, p, 1100, 4400, [8600, 4200, 4200, 3600, 10900], [
        ["시점", "file(R) f_count", "file(W) f_count", "i_count", "누가 가리키나"],
        ["pipe 직후", "1", "1", "2", "셸 fd3(R) · fd4(W)"],
        ["fork ×2 뒤", "3", "3", "2", "셸 · ls · cnt 모두 fd3·fd4"],
        ["두 자식 dup2·close 뒤", "2", "2", "2", "R: 셸 fd3 · cnt fd0 / W: 셸 fd4 · ls fd1"],
        ["셸 close ×2 뒤", "1", "1", "2", "R: cnt fd0 / W: ls fd1"],
        ["ls exit 뒤", "1", "0 → 해제", "1", "W의 마지막 close → iput → wake_up"],
        ["cnt exit 뒤", "0 → 해제", "—", "0", "iput → free_page — 파이프 소멸"],
    ], row_h=1050, size=13)
    d.outline(p, 1100, 12000, 31500, 2400, INFER, 90)
    d.text(p, 1400, 12150, 30900, 600, "셸이 쓰기 끝(fd4)을 닫지 않으면", 16, INFER, True)
    para(d, p, 1400, 12800, 30900, 1500,
         "ls가 끝나도 W의 f_count가 1로 남아 sys_close가 204에서 돌아온다 → iput 없음 → i_count = 2 그대로 → "
         "read_pipe의 EOF 조건 i_count != 2(pipe.c:20)가 영원히 거짓 → cnt는 sleep_on에서 잠들고, 셸은 waitpid로 cnt를 기다린다.",
         13, K.PAPER)
    d.banner(p, "i_count = 살아 있는 file 구조체 수 — 2 / 1 / 0 세 값만 가진다", y=14700, size=18)

    # ── 18 ⑤ exec ×2 (코드) ───────────────────────────────────
    p = d.slide("⑤ 두 자식이 exec한다 (10)", K.S_CODE,
                "_sys_execve(system_call.s:200-205) → do_execve(exec.c:182-353): namei(199) · executable 교체(319-321) · sa_handler 32개 NULL(322-323) · close_on_exec(324-327) · free_page_tables(328-329) · eip[0]=a_entry(344)")
    src_panel(d, p, "src/fs/exec.c", 319, 333, 1100, 4400, 17000, 8800, extra="10회차")
    tbl(d, p, 18800, 4400, [6300, 7500], [
        ["exec가 바꾸는 것", "exec가 남기는 것"],
        ["주소 공간 (328-333)", "PID · father"],
        ["executable inode (321)", "fd 표 — dup2로 만든 fd0·fd1"],
        ["처리기 → SIG_DFL (322-323)", "pgrp · session · tty"],
        ["eip = a_entry (344)", "state = RUNNING"],
    ], row_h=1250, size=13)
    para(d, p, 18800, 10900, 13800, 2400,
         "324-327: close_on_exec 비트가 선 fd만 닫는다 — dupfd가 비트를 지웠으므로(fcntl.c:31) 파이프 fd0/fd1은 그대로 새 프로그램에 넘어간다.",
         13)
    box(d, p, 1100, 13400, 31500, 1200, "322-323 — 셸이 SIGINT를 무시해도 ls·cnt의 처리기는 SIG_DFL로 돌아간다 → ⑬ Ctrl-C에서 죽는 이유",
        None, K.ORANGE, s1=14)

    # ── 19 ⑥ 폴트 적재 (코드) ─────────────────────────────────
    p = d.slide("⑥ 첫 명령어에서 페이지 폴트 (09)", K.S_CODE,
                "iret → a_entry에서 예외 14 · traps.c:199 set_trap_gate(14) · page.s:28-32 bit0=0 → do_no_page(memory.c:365-397): executable(374) · share_page(378) · get_free_page(380) · bmap(385) · bread_page(386) · put_page(393)")
    chain(d, p, 4300, [
        ("iret → a_entry", "exec가 저장한 주소"),
        ("▽ 예외 14", "not-present"),
        ("do_no_page", "memory.c:365"),
        ("share_page", "378 — 같은 실행 파일?"),
        ("bmap ×4 → bread_page", "블록 4개 = 페이지 1"),
        ("put_page", "393 — 명령 재실행"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/mm/memory.c", 372, 386, 1100, 6100, 17000, 8400, extra="09회차")
    para(d, p, 18800, 6100, 13800, 4200,
         "374: 실행 파일 밖(end_data 이상)이면 빈 페이지만 준다 — 스택·bss.\n"
         "378: share_page — 같은 executable을 실행 중인 태스크가 있으면 그 페이지를 공유. "
         "ls와 cnt는 실행 파일이 달라 서로 공유하지 못한다.\n"
         "386: bread_page — 버퍼 캐시 경유(⑧). 미스면 디스크를 기다린다.", 13)
    box(d, p, 18800, 10600, 13800, 1700, "디스크 대기 동안 TASK_UNINTERRUPTIBLE",
        "bread_page → wait_on_buffer → sleep_on (sched.c:161)", K.ORANGE, s1=14, s2=11)
    para(d, p, 18800, 12600, 13800, 1800,
         "exec 직후 코드는 아직 메모리에 없다 — 페이지마다 이 폴트가 한 번씩. 횟수는 시연 B에서 센다.", 13, K.MUTED)

    # ── 20 ⑦ ls가 "/"를 읽는다 (코드) ─────────────────────────
    p = d.slide("⑦ ls가 \"/\"를 읽는다 (14)", K.S_CODE,
                "sys_open(open.c:138-185) → open_namei(namei.c:337-410, 디렉터리는 읽기 전용만 400) → dir_namei·get_dir(\"/\" = current->root) → iget · read(dirfd) → S_ISDIR(read_write.c:72-77) → file_read(file_dev.c:17-46)")
    src_panel(d, p, "src/fs/file_dev.c", 24, 38, 1100, 4400, 16400, 8600, extra="14회차 file_read")
    src_panel(d, p, "src/fs/read_write.c", 72, 78, 18200, 4400, 14400, 4200, size=11,
              extra="S_ISDIR 분기")
    src_panel(d, p, "src/include/linux/fs.h", 157, 160, 18200, 8800, 14400, 3000, size=11,
              extra="16바이트")
    for i, (t, col) in enumerate([("inode 2B", K.TEAL), ("name 14B", K.TEAL),
                                  ("inode 2B", K.MUTED), ("name 14B", K.MUTED)]):
        box(d, p, 18200 + i * 2900, 12000, 2700, 700, t, None, col, s1=11)
    d.text(p, 29900, 12100, 2800, 500, "… ×64/블록", 11, K.MUTED, True)
    para(d, p, 1100, 13200, 16400, 1400,
         "0.11에는 readdir·getdents 시스템 콜이 없다 — 디렉터리는 read()로 struct dir_entry 배열을 그대로 읽는다.", 13)
    tag(d, p, 18200, 13000, "추론", INFER, 1700, 12)
    para(d, p, 20100, 12950, 12500, 1600,
         "GNU ls는 libc의 opendir/readdir를 부른다 — 게스트 libc가 그것을 read()로 구현했다는 것은 커널에 다른 길이 없다는 데서 나온 추론.",
         11, INFER)

    # ── 21 ⑧ 버퍼 캐시 — 요청과 잠듦 (코드) ────────────────────
    p = d.slide("⑧ 버퍼 캐시 히트/미스 — 요청과 잠듦 (13)", K.S_CODE,
                "bread(buffer.c:267-281) → getblk(206-251) 해시 히트면 끝 · 미스면 ll_rw_block(ll_rw_blk.c:145-155) → make_request(88-143) → add_request(64-86, request_fn 75) → do_hd_request(hd.c:294-341) · wait_on_buffer(36-42)")
    chain(d, p, 4300, [
        ("bread", "buffer.c:267"),
        ("getblk", "hash_table[NR_HASH]"),
        ("ll_rw_block", "미스일 때만"),
        ("make_request·add_request", "(dev->request_fn)()"),
        ("do_hd_request·hd_out", "do_hd = read_intr (190)"),
        ("wait_on_buffer", "sleep_on(&bh->b_wait)"),
    ], h=1500, s1=11, s2=10)
    src_panel(d, p, "src/fs/buffer.c", 267, 281, 1100, 6100, 16400, 8400, extra="13회차")
    src_panel(d, p, "src/fs/buffer.c", 36, 42, 18200, 6100, 14400, 4100, size=12,
              extra="b_lock 동안 잠듦")
    para(d, p, 18200, 10500, 14400, 2400,
         "누가 여기를 지나나: ls의 \"/\" 디렉터리 블록(⑦), 두 자식의 실행 파일 페이지(⑥ bread_page), exec의 a.out 헤더.\n"
         "273-274: b_uptodate면 디스크에 가지 않는다.", 13)
    box(d, p, 18200, 13100, 14400, 1400, "잠든 태스크: TASK_UNINTERRUPTIBLE",
        "b_lock == 1인 동안 — Ctrl-C로도 깨지 않는다", K.ORANGE, s1=13, s2=11)

    # ── 22 ⑧ 완료 — IRQ14 (코드) ──────────────────────────────
    p = d.slide("⑧ 버퍼 캐시 완료 — IRQ14에서 깨어나기 (13)", K.S_CODE,
                "▽IRQ14 → _hd_interrupt(system_call.s:221-250) → read_intr(hd.c:250-267) → end_request(blk.h:109-125) → unlock_buffer(101-107, wake_up 106) · hd.c:346 set_intr_gate(0x2E)")
    chain(d, p, 4300, [
        ("▽ IRQ14", "0x2E — hd.c:346"),
        ("_hd_interrupt", "xchgl _do_hd → call"),
        ("read_intr", "hd.c:250-267"),
        ("end_request", "blk.h:109-125"),
        ("unlock_buffer", "wake_up(&bh->b_wait)"),
        ("잠든 bread 복귀", "b_uptodate = 1"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/kernel/blk_drv/hd.c", 257, 267, 1100, 6100, 16400, 7000, extra="13회차")
    src_panel(d, p, "src/kernel/blk_drv/blk.h", 101, 107, 18200, 6100, 14400, 4300, size=12,
              extra="깨움")
    para(d, p, 18200, 10700, 14400, 2300,
         "인터럽트는 잠든 태스크와 무관한 문맥에서 들어온다 — 그 순간 RUNNING인 누구(cnt일 수도 있다)의 커널 스택 위에서.\n"
         "wake_up은 state만 0으로 바꾼다; 실제로 도는 것은 다음 schedule.", 13)
    box(d, p, 1100, 13400, 31500, 1200,
        "\"read()가 디스크에 가는 때 = 캐시 미스일 때만\" — 13회차의 답이 ls의 디렉터리와 두 실행 파일 적재에 그대로 적용된다",
        None, K.TEAL, s1=14)

    # ── 23 ⑨ 파이프 핑퐁 (코드) ───────────────────────────────
    p = d.slide("⑨ 파이프 핑퐁: write_pipe ⇄ read_pipe (16·06)", K.S_CODE,
                "ls write(1) → sys_write i_pipe 분기(read_write.c:93-94) → write_pipe(pipe.c:41-69) · cnt read(0) → read_pipe(13-39) · 둘 다 sleep_on(&inode->i_wait) → TASK_UNINTERRUPTIBLE(sched.c:161)")
    src_panel(d, p, "src/fs/pipe.c", 41, 53, 1100, 4400, 15600, 6800, extra="ls 쪽 write_pipe")
    src_panel(d, p, "src/fs/pipe.c", 13, 23, 17000, 4400, 15600, 6000, extra="cnt 쪽 read_pipe")
    para(d, p, 1100, 11400, 15600, 2300,
         "46-52: 버퍼가 꽉 차면(4095) wake_up 후 읽는 쪽이 남았으면 sleep_on. 64-65: get_fs_byte로 ls 버퍼 → 파이프 페이지. 67: 끝에 wake_up.",
         12)
    para(d, p, 17000, 10600, 15600, 3100,
         "17: count > 0인 동안 반복 — cnt의 read(0, buf, 512)는 512바이트를 채우거나 쓰는 쪽이 모두 사라질 때까지 돌아오지 않는다.\n"
         "`ls /` 출력(약 34바이트, 추론)은 ls 종료 뒤 한 번에 반환되고, 다음 read가 0이다.",
         12)
    box(d, p, 1100, 13800, 31500, 900,
        "대기열은 inode의 i_wait 하나 — 읽는 쪽·쓰는 쪽이 같이 쓰고, 둘 다 UNINTERRUPTIBLE (tty 대기의 INTERRUPTIBLE과 대비)",
        None, K.ORANGE, s1=13)

    # ── 24 ⑩ EOF (코드) ───────────────────────────────────────
    p = d.slide("⑩ EOF는 어떻게 오는가 (16·15)", K.S_CODE,
                "ls do_exit → 모든 fd sys_close(exit.c:115-117) → W f_count 0 → iput(inode.c:157-165): wake_up(158) · --i_count(159) → cnt 깨어남 → PIPE_SIZE==0 이고 i_count != 2 → read 반환(pipe.c:18-21)")
    chain(d, p, 4300, [
        ("ls: do_exit", "exit.c:115-117 fd 전부 close"),
        ("sys_close(1)", "W f_count 1 → 0"),
        ("iput", "inode.c:157 — i_pipe"),
        ("wake_up (158)", "i_wait의 cnt"),
        ("--i_count (159)", "2 → 1"),
        ("cnt: read_pipe 20", "i_count != 2 → 반환"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/fs/inode.c", 155, 165, 1100, 6100, 15600, 6600, extra="16회차 iput")
    src_panel(d, p, "src/fs/pipe.c", 18, 23, 17000, 6100, 15600, 4000, size=12, extra="EOF 조건")
    para(d, p, 17000, 10300, 15600, 2400,
         "깨어난 cnt는 지금까지 읽은 바이트 수를 돌려준다 — 처음부터 비어 있었다면 0 = EOF. "
         "cnt의 while 루프가 끝나고 printf로 넘어간다.", 13)
    box(d, p, 1100, 13000, 31500, 1500, "반대 방향 — 읽는 쪽이 모두 닫힌 뒤 쓰면",
        "write_pipe 48-50: SIGPIPE 비트를 세우고 written ? written : -1 — -EPIPE가 아니다. 그것도 버퍼가 찼을 때만 검사한다.",
        None, K.PAPER, K.MUTED, edge=K.MUTED, s1=14, s2=12)

    # ── 25 ⑪ cnt → 화면 (코드) ────────────────────────────────
    p = d.slide("⑪ cnt의 write(1, …) → 화면 (17)", K.S_CODE,
                "cnt의 fd1은 fork로 복사된 셸의 tty fd · sys_write S_ISCHR(read_write.c:95-96) → rw_char → tty_write(tty_io.c:290-326, NLCR 309) → con_write(console.c:445-605, set_cursor 호출 604) → set_cursor(313-321)")
    chain(d, p, 4300, [
        ("printf → write(1)", "\"8 34\\n\" (예상)"),
        ("sys_write", "S_ISCHR 95-96"),
        ("tty_write", "get_fs_byte → write_q"),
        ("con_write", "VGA 0xb8000에 2바이트씩"),
        ("set_cursor", "console.c:313-321"),
    ], h=1500, s1=12, s2=10)
    src_panel(d, p, "src/kernel/chr_drv/tty_io.c", 298, 313, 1100, 6100, 16600, 8400, extra="17회차")
    para(d, p, 18400, 6100, 14200, 4000,
         "299: write_q가 차면 sleep_if_full — INTERRUPTIBLE(130-138).\n"
         "309-312: '\\n' 앞에 CR(13)을 끼운다 — 출력 후처리 O_NLCR.\n"
         "321: tty->write(tty) — 콘솔이면 con_write가 write_q를 화면으로 비운다.", 13)
    box(d, p, 18400, 10400, 14200, 1700, "같은 write(1)인데 갈래가 다르다",
        "ls의 fd1 = 파이프(i_pipe) · cnt의 fd1 = tty(S_ISCHR) — 33장", K.TEAL, s1=14, s2=11)
    tag(d, p, 18400, 12400, "추론", INFER, 1700, 12)
    para(d, p, 20300, 12350, 12300, 2000,
         "printf가 write(1)을 언제 부르나(줄 버퍼? exit 때 flush?)는 게스트 libc를 보기 전엔 추론.", 12, INFER)

    # ── 26 ⑫ exit ×2, waitpid ×2, SIGCHLD (코드) ───────────────
    p = d.slide("⑫ exit ×2, waitpid ×2, SIGCHLD (11·12)", K.S_CODE,
                "do_exit(exit.c:102-135): free_page_tables 106-107 · fd 닫기 115-117 · ZOMBIE 130 · tell_father 132(→ SIGCHLD 비트 93) · sys_waitpid(142-195): 회수 171-178 · INTERRUPTIBLE 187 · release(19-33)")
    src_panel(d, p, "src/kernel/exit.c", 179, 193, 1100, 4400, 16000, 8400, extra="11회차 sys_waitpid")
    src_panel(d, p, "src/kernel/exit.c", 128, 133, 17800, 4400, 14800, 3700, size=12, extra="do_exit 끝")
    src_panel(d, p, "src/kernel/signal.c", 94, 100, 17800, 8300, 14800, 4300, size=12, extra="SIG_DFL")
    para(d, p, 1100, 13000, 16000, 1700,
         "셸: 187에서 잠듦 → 자식의 tell_father가 SIGCHLD 비트 → schedule(sched.c:117-119)이 RUNNING으로 → 189 비트 지우고 repeat → ZOMBIE 회수. 자식이 둘이라 이 왕복이 두 번.",
         12)
    para(d, p, 17800, 12800, 14800, 1900,
         "SIGCHLD의 SIG_DFL은 무시(96-98). ZOMBIE = 3, 소멸은 release의 task[i]=NULL(27).\n"
         "WIFEXITED는 원본 wait.h:13 괄호 불균형 — 고쳐야 컴파일된다.", 12, K.MUTED)

    # ── 27 ⑬ Ctrl-C (코드) ────────────────────────────────────
    p = d.slide("⑬ Ctrl-C를 누르면: 프로세스 그룹 (18·12)", K.S_CODE,
                "IRQ1 → copy_to_cooked L_ISIG(tty_io.c:200-203) → tty_intr(111-120) · tty->pgrp = 로그인 셸 setsid(main.c:196) 뒤 /dev/tty0 open(open.c:165-167) · setpgid(sys.c:181-199) · TIOCSPGRP(tty_ioctl.c:171-173)")
    src_panel(d, p, "src/kernel/chr_drv/tty_io.c", 111, 120, 1100, 4400, 15600, 5600, extra="18회차")
    tag(d, p, 17200, 4400, "bash 1.12가 작업별 pgrp를 쓰는지 — 확인 전 (시연 C)", INFER, 15400, 12)
    tbl(d, p, 17200, 5250, [5000, 5200, 5200], [
        ["", "셸 pgrp 그대로", "작업 pgrp 분리"],
        ["SIGINT 받는 태스크", "셸 · ls · cnt 모두", "ls · cnt만"],
        ["셸이 할 일", "SIGINT를 무시·처리해야 산다", "setpgid + TIOCSPGRP"],
        ["0.11에 있나", "기본 — open.c:165-167", "있다: sys.c:181 · tty_ioctl.c:171"],
    ], row_h=1150, size=12)
    para(d, p, 1100, 10300, 15600, 4300,
         "ls·cnt: exec가 처리기를 SIG_DFL로 되돌렸으므로(exec.c:322-323) do_signal → do_exit(signal.c:100).\n"
         "단 파이프에서 sleep_on 중이면 UNINTERRUPTIBLE — schedule(117-119)은 INTERRUPTIBLE만 깨운다. "
         "상대의 wake_up·iput으로 깨어난 뒤 시스템 콜 복귀(ret_from_sys_call)에서야 죽는다.", 13)
    box(d, p, 17200, 10100, 15400, 2900, "셸이 kill(-pgrp, SIGINT)로 대신 죽이려 한다면",
        "원본 sys_kill(exit.c:60-81)은 dangling else 때문에\npid < -1 갈래(73-79)가 동작하지 않는다 · pid==0은\npgrp == current->pid로 비교(66). Ctrl-C(tty_intr)는 무관.",
        None, K.PAPER, K.MUTED, edge=INFER, s1=13, s2=11)
    para(d, p, 17200, 13200, 15400, 1300,
         "0.11에는 작업 정지가 없다 — TASK_STOPPED는 정의(sched.h:23)·검사(exit.c:166)뿐, 설정하는 곳이 없다.", 12, K.MUTED)

    # ── 28 ⑭ schedule (코드) ──────────────────────────────────
    p = d.slide("⑭ 그 사이 schedule은 몇 번? (06)", K.S_CODE,
                "schedule(sched.c:104-142) · sleep_on 151-165(UNINTERRUPTIBLE 161) · interruptible_sleep_on 167-186 · wake_up 188-193 · do_timer 305-336 · switch_to(sched.h:171-184 ljmp)")
    tbl(d, p, 1100, 4400, [5000, 6400, 4600], [
        ["호출 지점", "함수 · 줄", "오늘 경로에서"],
        ["interruptible_sleep_on", "sched.c:178", "셸 tty_read · waitpid(exit.c:188)"],
        ["sleep_on", "sched.c:162", "버퍼 대기 · read_pipe 22 · write_pipe 52"],
        ["do_exit 끝", "exit.c:133", "ls · cnt 종료"],
        ["release 안", "exit.c:29", "셸의 회수 ×2"],
        ["reschedule", "system_call.s:96-100", "state≠0 · counter==0"],
        ["do_timer", "sched.c:332-335", "cpl≠0일 때만"],
    ], row_h=1100, size=12)
    src_panel(d, p, "src/kernel/sched.c", 129, 141, 17800, 4400, 14800, 6900, extra="선택 규칙")
    para(d, p, 17800, 11500, 14800, 2000,
         "RUNNING 중 counter 최대 · 역순 스캔과 엄격한 > 때문에 같으면 높은 인덱스(06회차).\n"
         "141 switch_to → TSS ljmp.", 13)
    para(d, p, 1100, 12300, 16000, 2000,
         "ls와 cnt가 번갈아 RUNNING이 되는 핑퐁은 대부분 wake_up + 다음 schedule의 결과다 — 정확한 횟수는 타이머 틱에 달렸다(40장).",
         13)
    d.banner(p, "선택 규칙은 언제나 같다: RUNNING 중 counter 최대 → switch_to", y=14700, size=18)

    # ── 29 큰 지도 2판 (구조) ──────────────────────────────────
    p = d.slide("큰 지도 (2판: 좌표 기입) — 인쇄용", K.S_MAP,
                "각 박스: 파일:줄 좌표 · 진입 종류(syscall 번호 / IRQ / 예외 / 시그널) · 담당 회차 — 줄 번호는 src/ 원본, 실행은 lab/")
    big_map(d, p, [
        "keyboard.S:37-110 · tty_io.c:145-288\nIRQ1 + read(3) · 17",
        "pipe.c:71-111 · inode.c:228-242\npipe(42) · 16",
        "system_call.s:208-219 · fork.c:68-133\nfork(2) ×2 · 07",
        "memory.c:150-189 · 221-259\n예외 14 (bit0=1) · 09",
        "fcntl.c:18-40 · open.c:192-208\ndup2(63) · close(6) · 15",
        "system_call.s:200-205 · exec.c:182-353\nexecve(11) ×2 · 10",
        "page.s:14-32 · memory.c:365-397\n예외 14 (bit0=0) · 09",
        "open.c:138-185 · namei.c:337-410\nfile_dev.c:17-46 · open(5) read(3) · 14",
        "buffer.c:36-281 · ll_rw_blk.c:64-155\nhd.c:250-341 · IRQ14 · 13",
        "pipe.c:13-69 · read_write.c:66-67·93-94\nwrite(4) · read(3) · 16·06",
        "inode.c:150-165 · exit.c:115-117\npipe.c:18-21 · 16·15",
        "tty_io.c:290-326 · console.c:445-605\nwrite(4) · 17",
        "exit.c:19-195 · signal.c:82-119\nexit(1) · waitpid(7) · SIGCHLD · 11·12",
        "tty_io.c:111-120·200-207\nIRQ1 → SIGINT · 18·12",
        "sched.c:104-193 · sched.h:171-184\n상시 — 틱·잠듦·reschedule · 06",
    ], y0=5000, dh=2750, gy=470, s1=14, s2=10)

    # ── 30 상태 변화도: 세 레인 (상태도) ────────────────────────
    p = d.slide("상태 변화도: 셸·ls·cnt 세 레인", K.S_STATE,
                "시간축 하나 · RUNNING = TEAL · INTERRUPTIBLE = 외곽선 · UNINTERRUPTIBLE = 어두운 채움 · ZOMBIE = INK+테두리 · 소멸 = 점선 · 구간 길이는 개념도(실측 아님)")
    X0, X1 = 5600, 32600
    d.shape(p, X0, 4650, X1 - X0, 50, K.LINE)
    for tx, lab in [(9700, "Enter"), (11000, "pipe·fork×2"), (19300, "ls exit"),
                    (22300, "cnt exit"), (24400, "프롬프트")]:
        d.text(p, tx, 4150, 3000, 420, lab, 10, K.ORANGE, True)
        d.shape(p, tx, 4600, 40, 150, K.ORANGE)
    LH = 1500
    lanes = [("셸 (부모)", 4950), ("ls (자식1)", 6750), ("cnt (자식2)", 8550)]
    for name, y in lanes:
        d.outline(p, 1100, y, 4300, LH, K.TEAL, 70)
        d.text(p, 1300, y + 450, 4000, 600, name, 14, K.TEAL, True)

    def seg(x, w, y, kind, l1, l2=None):
        if kind == "R":
            box(d, p, x, y, w, LH, l1, l2, K.TEAL, K.INK, s1=12, s2=10)
        elif kind == "I":
            box(d, p, x, y, w, LH, l1, l2, None, K.PAPER, K.MUTED, edge=K.MUTED, s1=12, s2=10)
        elif kind == "U":
            box(d, p, x, y, w, LH, l1, l2, UNINT, K.PAPER, K.MUTED, s1=12, s2=10)
        elif kind == "Z":
            box(d, p, x, y, w, LH, l1, l2, K.INK, K.PAPER, K.MUTED, edge=K.PAPER, s1=12, s2=10)
        else:
            d.outline(p, x, y + 650, w, 200, K.MUTED, 30)
            d.text(p, x + 100, y + 150, w - 150, 450, l1, 10, K.MUTED, True)

    y = 4950
    seg(5600, 4050, y, "I", "INTERRUPTIBLE", "tty_read 126 — 줄 기다림")
    seg(9700, 3000, y, "R", "RUN", "pipe·fork·close")
    seg(12750, 6500, y, "I", "INTERRUPTIBLE", "waitpid 187 — ZOMBIE 자식 없음")
    seg(19300, 1800, y, "R", "RUN", "회수 ls")
    seg(21150, 1100, y, "I", "INT")
    seg(22300, 2050, y, "R", "RUN", "회수 cnt")
    seg(24400, 8200, y, "I", "INTERRUPTIBLE", "다음 줄 tty_read")
    y = 6750
    seg(11000, 2600, y, "R", "RUN", "dup2·exec")
    seg(13650, 3800, y, "U", "UNINT ⇄ RUN", "폴트·\"/\" 블록 대기")
    seg(17500, 1750, y, "R", "RUN", "write")
    seg(19300, 1800, y, "Z", "ZOMBIE", "exit 130")
    seg(21150, 2600, y, "X", "소멸 (release)")
    y = 8550
    seg(12000, 2300, y, "R", "RUN", "dup2·exec")
    seg(14350, 1700, y, "U", "UNINT", "폴트")
    seg(16100, 3150, y, "U", "UNINT", "read_pipe 22")
    seg(19300, 2950, y, "R", "RUN", "EOF·tty_write")
    seg(22300, 2050, y, "Z", "ZOMBIE")
    seg(24400, 2800, y, "X", "소멸 (release)")
    para(d, p, 1100, 10300, 31500, 1900,
         "전환 원인 — 셸 깨움: copy_to_cooked wake_up(tty_io.c:227) · SIGCHLD 비트(exit.c:93) + schedule 신호 검사(sched.c:117-119) │ "
         "ls UNINT⇄RUN: wait_on_buffer ↔ ▽IRQ14 unlock_buffer wake_up(blk.h:106) │ "
         "cnt 깨움: ls의 write_pipe wake_up(67) → 512 미달이면 다시 22에서 잠듦 → ls exit의 iput wake_up(inode.c:158)",
         12, K.MUTED)
    for i, (kind, lab) in enumerate([("R", "RUNNING"), ("I", "INTERRUPTIBLE — 시그널로 깨어남"),
                                     ("U", "UNINTERRUPTIBLE — wake_up만"), ("Z", "ZOMBIE — exit_code 보관")]):
        x = 1100 + i * 7950
        if kind == "R":
            d.shape(p, x, 12450, 700, 500, K.TEAL)
        elif kind == "I":
            d.outline(p, x, 12450, 700, 500, K.MUTED, 70)
        elif kind == "U":
            d.shape(p, x, 12450, 700, 500, UNINT)
        else:
            d.shape(p, x, 12450, 700, 500, K.INK)
            d.outline(p, x, 12450, 700, 500, K.PAPER, 60)
        d.text(p, x + 900, 12480, 6900, 500, lab, 12, K.PAPER, True)
    d.banner(p, "tty·waitpid 대기는 INTERRUPTIBLE, 디스크·파이프 대기는 UNINTERRUPTIBLE — Ctrl-C가 다르게 듣는 이유",
             y=13400, size=17)

    # ── 31 상태 변화도 2/2: 전환 표 (상태도) ─────────────────────
    p = d.slide("상태 변화도 (2/2): 전환의 원인·바뀐 데이터·유지 조건", K.S_STATE,
                "state 값: 0 RUNNING · 1 INTERRUPTIBLE · 2 UNINTERRUPTIBLE · 3 ZOMBIE · 4 STOPPED(설정하는 곳 없음) — include/linux/sched.h:19-23")
    tbl(d, p, 1100, 4300, [6000, 10600, 7400, 7500], [
        ["전환", "원인 (함수:줄)", "바뀐 데이터", "유지 조건"],
        ["셸 RUN → INT", "tty_read → sleep_if_empty → interruptible_sleep_on (tty_io.c:126)", "state=1 · proc_list", "줄 미완성 · secondary 비었음"],
        ["셸 INT → RUN", "Enter: copy_to_cooked → wake_up (tty_io.c:227)", "state=0", "—"],
        ["자식 탄생", "copy_process (fork.c:131)", "task[nr] · f_count++ · state=0", "—"],
        ["ls UNINT ⇄ RUN", "wait_on_buffer (buffer.c:40) ↔ ▽IRQ14 unlock_buffer (blk.h:106)", "b_lock · b_uptodate · state", "b_lock == 1"],
        ["cnt RUN → UNINT", "read_pipe → sleep_on (pipe.c:22 → sched.c:161)", "state=2 · i_wait", "파이프 비었고 i_count == 2"],
        ["cnt UNINT → RUN", "write_pipe wake_up (pipe.c:67) · iput wake_up (inode.c:158)", "PIPE_HEAD · i_count 2→1", "512 미달이면 다시 잠듦"],
        ["자식 RUN → ZOMBIE", "do_exit (exit.c:130-132)", "state=3 · exit_code · 부모 signal", "부모가 회수할 때까지"],
        ["셸 INT → RUN (회수)", "SIGCHLD 비트 + schedule 신호 검사 (sched.c:117-119)", "signal 비트 지움 (exit.c:189)", "ZOMBIE 자식 없으면 다시 187"],
        ["ZOMBIE → 소멸", "release (exit.c:19-33)", "task[i]=NULL · free_page", "—"],
    ], row_h=1080, size=11)

    # ── 32 비교 ① 진입 다섯 종류 (비교) ────────────────────────
    p = d.slide("비교 ①: 이 한 줄 동안의 커널 진입 다섯 종류", K.S_CMP,
                "게이트 종류·등록 위치·IF 자동 차단·스택 전환(CPL3→0일 때만 TSS esp0) — 04회차 구분을 오늘 경로에 적용")
    tbl(d, p, 1100, 4300, [5600, 7700, 4000, 5000, 9200], [
        ["진입", "게이트 · 등록", "IF 자동 차단", "스택 전환", "오늘 경로에서 언제"],
        ["시스템 콜 int $0x80", "system gate DPL3 · sched.c:411", "아니오", "항상 CPL3→0", "pipe·fork·dup2·close·execve·read·write·exit·waitpid"],
        ["타이머 IRQ0 (0x20)", "intr gate · sched.c:409", "예", "그때 CPL에 따라", "어디서나 — counter 소진 시 schedule"],
        ["키보드 IRQ1 (0x21)", "trap gate · console.c:683", "아니오", "그때 CPL에 따라", "글자마다 ① · Ctrl-C ⑬"],
        ["디스크 IRQ14 (0x2E)", "intr gate · hd.c:346", "예", "대개 다른 태스크 문맥", "캐시 미스 블록마다 ⑧"],
        ["예외 14 페이지 폴트", "trap gate · traps.c:199", "아니오", "CPL3→0", "not-present ⑥ · 쓰기 보호 COW ③' — 같은 입구, page.s:28-32 분기"],
    ], row_h=1350, size=12)
    d.shape(p, 1100, 12700, 31500, 1500, K.INK)
    para(d, p, 1400, 12850, 30900, 1300,
         "시그널은 '진입'이 아니다 — SIGCHLD·SIGINT·SIGPIPE는 비트만 세워 두고, 사용자 모드로 돌아가는 길(ret_from_sys_call, system_call.s:101-119)에서 do_signal로 처리된다.",
         14)
    d.banner(p, "다섯 종류가 한 줄 안에 섞여 일어난다 — 이해 확인 Q2", y=14500, size=18)

    # ── 33 비교 ② read/write 분기 + 데이터 흐름 (비교) ────────────
    p = d.slide("비교 ②: read/write는 fd 뒤의 inode로 갈라진다 + 바이트의 여정", K.S_CMP,
                "sys_read(read_write.c:66-80) · sys_write(93-102)가 inode 종류로 고르는 분기 전부 — 오늘 누가 어느 분기를 타나")
    tbl(d, p, 1100, 4300, [7600, 8300, 8200, 7400], [
        ["분기 (read 줄 / write 줄)", "오늘 누가", "대기 방식", "대기열"],
        ["i_pipe (66-67 / 93-94)", "ls fd1 쓰기 · cnt fd0 읽기", "sleep_on — UNINTERRUPTIBLE", "inode->i_wait (하나)"],
        ["S_ISCHR → rw_char (68-69 / 95-96)", "셸 fd0 읽기 · cnt fd1 쓰기", "interruptible_sleep_on", "secondary · write_q proc_list"],
        ["S_ISBLK (70-71 / 97-98)", "오늘은 없음", "버퍼 대기", "b_wait"],
        ["S_ISDIR·S_ISREG (72-78 / 99-100 REG만)", "ls의 \"/\" 디렉터리 fd", "wait_on_buffer — UNINT", "bh->b_wait"],
        ["그 밖 (79-80 / 101-102)", "FIFO 노드 등 — -EINVAL", "—", "—"],
    ], row_h=1050, size=12)
    d.text(p, 1100, 10800, 31500, 550, "바이트의 여정 — 사용자/커널 경계 복사(fs = 0x17)에 번호", 14, K.TEAL, True)
    chain(d, p, 11450, [
        ("\"/\" 블록", "hd → buffer"),
        ("❶ ls 버퍼", "put_fs_byte (file_read)"),
        ("❷ 파이프 페이지", "get_fs_byte (65)"),
        ("❸ cnt 버퍼", "put_fs_byte (35)"),
        ("❹ write_q", "get_fs_byte (tty_write)"),
        ("0xb8000", "con_write"),
    ], h=1500, s1=12, s2=10)
    para(d, p, 1100, 13150, 31500, 1400,
         "키 입력은 반대 방향: 키 → read_q → secondary → put_fs_byte → 셸 버퍼(①). ls의 출력은 화면에 가지 않는다 — 화면에 닿는 바이트는 cnt의 \"두 숫자\"뿐.",
         13)

    # ── 34 시연 A (시연) ───────────────────────────────────────
    p = d.slide("시연 A: 중단점 열두 개로 한 줄 녹화", K.S_DEMO,
                CAPNOTE + " — 멈추지 않고 로그만 남긴다 · lab 심벌명(_ 접두 유무)은 info functions로 먼저 확인")
    pane(d, p, 1100, 4300, 18600, 10300, "GDB — 열두 중단점 자동 계속 로깅",
         "(gdb) target remote :1234\n"
         "(gdb) set logging file build/gdb-19-pipe.txt\n"
         "(gdb) set logging on\n"
         "(gdb) b sys_pipe\n"
         "(gdb) commands\n"
         " > silent\n"
         " > printf \"sys_pipe   pid=%d\\n\", current->pid\n"
         " > c\n"
         " > end\n"
         "# 같은 형식으로 나머지 11개:\n"
         "#  sys_read sys_fork sys_dup2 sys_close\n"
         "#  do_execve file_read write_pipe read_pipe\n"
         "#  tty_write do_exit sys_waitpid\n"
         "(gdb) c        # 게스트: ls / | ./cnt", size=12)
    d.text(p, 20500, 4300, 12100, 600, "관찰 대상", 16, K.TEAL, True)
    para(d, p, 20500, 5000, 12100, 6000,
         "· 셸 pid: sys_pipe → sys_fork ×2 → sys_close ×2 → sys_waitpid ×2\n"
         "· 두 자식 pid: sys_dup2 · sys_close → do_execve\n"
         "· ls pid: file_read → write_pipe → do_exit\n"
         "· cnt pid: read_pipe(마지막 것은 ls의 do_exit 뒤) → tty_write → do_exit\n"
         "· 셸이 실제로 pipe·dup2를 부르는지 — 여기서 처음 '관찰'된다", 13)
    tag(d, p, 20500, 11300, "06·08장의 추론을 검증", INFER, 6500, 12)
    para(d, p, 20500, 12100, 12100, 2400,
         "bash가 sys_pipe/sys_dup2를 부르지 않는 것으로 나오면 그것이 관찰 결과다 — 08장 의사 코드를 고친다. "
         "키마다 sys_read가 걸려 로그가 넘치면 sys_read를 빼고 다시 녹화.", 12)

    # ── 35 시연 A 캡처 (캡처) ──────────────────────────────────
    p = d.slide("시연 A 캡처 — GDB 로그", K.S_DEMO,
                CAPNOTE + " — 아래는 예상 출력(실측 아님) · pid 값·순서는 실행마다 다를 수 있다")
    d.placeholder_output(p, 1100, 4300, 19000, 10300,
                         "sys_pipe     pid=4\n"
                         "sys_fork     pid=4   (×2)   # → ls 5, cnt 6\n"
                         "sys_dup2     pid=5\n"
                         "do_execve    pid=5          # close ×2 생략\n"
                         "sys_close    pid=4   (×2)   # 셸이 두 끝을 닫음\n"
                         "sys_waitpid  pid=4          # ★ 셸이 먼저 잠듦\n"
                         "do_execve    pid=6          # ★ 두 자식 교차\n"
                         "read_pipe    pid=6          # 빈 파이프 → 잠듦\n"
                         "file_read    pid=5\n"
                         "write_pipe   pid=5\n"
                         "do_exit      pid=5\n"
                         "read_pipe    pid=6          # EOF\n"
                         "tty_write    pid=6\n"
                         "do_exit      pid=6 → sys_waitpid pid=4",
                         "01-gdb-pipeline-log.png")
    d.text(p, 20900, 4300, 11700, 600, "각주 — 관찰이 추론을 교정하는 곳(★)", 15, K.TEAL, True)
    para(d, p, 20900, 5000, 11700, 9500,
         "★ 두 번째 fork 전에 첫 자식의 exec가 끼어들 수 있다 — 지도는 논리 순서, 로그는 시간 순서.\n\n"
         "★ sys_close가 예상보다 많을 수 있다 — bash가 다른 fd도 정리한다면.\n\n"
         "★ do_execve 앞의 PATH 탐색 흔적(stat 등)이 보일 수 있다 — ./cnt로 줄였다.\n\n"
         "캡처가 없으면 사전 녹화 build/gdb-19-pipe.txt를 '기존 기록'으로 게시.", 13)

    # ── 36 시연 B (시연) ───────────────────────────────────────
    p = d.slide("시연 B: 파이프 핑퐁과 참조 카운트", K.S_DEMO,
                CAPNOTE + " — 수치는 ls 출력 크기·스케줄 타이밍에 따라 다르다(경향만 결론)")
    pane(d, p, 1100, 4300, 19400, 10300, "GDB — 파이프 상태 + COW·폴트 횟수",
         "(gdb) b write_pipe\n"
         "(gdb) commands\n"
         " > silent\n"
         " > printf \"W pid=%d head=%d tail=%d icount=%d\\n\", \\\n"
         "     current->pid, inode->i_zone[0], \\\n"
         "     inode->i_zone[1], inode->i_count\n"
         " > c\n"
         " > end\n"
         "# read_pipe도 같은 형식 (\"R pid=…\")\n"
         "(gdb) set $wp=0\n"
         "(gdb) set $nf=0\n"
         "(gdb) b do_wp_page   # commands: set $wp=$wp+1; c\n"
         "(gdb) b do_no_page   # commands: set $nf=$nf+1; c\n"
         "(gdb) c      # ls / | ./cnt  → Ctrl-C\n"
         "(gdb) p $wp\n"
         "(gdb) p $nf\n"
         "# 이어서 큰 출력: ls -l /usr/bin | ./cnt", size=12)
    d.text(p, 21300, 4300, 11300, 600, "관찰 대상", 16, K.TEAL, True)
    para(d, p, 21300, 5000, 11300, 9500,
         "· HEAD/TAIL 변화 — write_pipe는 HEAD를, read_pipe는 TAIL을 민다\n"
         "· cnt가 먼저 빈 파이프에서 잠드는가\n"
         "· 마지막 read_pipe의 icount — 1이면 EOF\n"
         "· 큰 출력(한 페이지 초과 기대): write_pipe가 같은 호출 안에서 잠들었다 재개\n"
         "· $wp(COW) > 0 — fork 뒤 쓰기, $nf — 두 실행 파일의 적재", 13)

    # ── 37 시연 B 캡처 (캡처) ──────────────────────────────────
    p = d.slide("시연 B 캡처 — 작은 출력과 큰 출력", K.S_DEMO,
                CAPNOTE + " — 아래는 예상 출력(실측 아님) · head/tail 값과 횟수는 예시")
    d.placeholder_output(p, 1100, 4300, 19400, 10300,
                         "# ls / | ./cnt\n"
                         "R pid=6 head=0 tail=0 icount=2      # 비어 있음 → 잠듦\n"
                         "W pid=5 head=0 tail=0 icount=2      # 34바이트 씀\n"
                         "R pid=6 head=34 tail=0 icount=1     # ls 종료 뒤\n"
                         "8 34                                # cnt 출력\n"
                         "$wp = 수 회   $nf = 수십 회\n"
                         "\n"
                         "# ls -l /usr/bin | ./cnt\n"
                         "W pid=8 head=… tail=… icount=2      # 꽉 참 → 잠듦\n"
                         "R pid=9 head=… tail=… icount=2      # 512씩 비움\n"
                         "W pid=8 …                           # 같은 호출 재개\n"
                         "…\n"
                         "R pid=9 … icount=1                  # EOF",
                         "02-gdb-pipe-pingpong.png")
    d.text(p, 21300, 4300, 11300, 600, "읽는 법", 16, K.TEAL, True)
    para(d, p, 21300, 5000, 11300, 9500,
         "작은 출력: write_pipe 한두 번으로 끝나고 cnt의 read_pipe가 먼저 잠들었다 깨는 순서. "
         "\"8 34\"는 01회차 기록의 8개 이름(줄마다 하나)에서 계산한 예상값이다.\n\n"
         "큰 출력: write_pipe 안의 sleep_on 왕복 — 4095바이트에서 막힌다.\n\n"
         "정확한 횟수는 결론으로 말하지 않는다 — '경향'만.", 13)

    # ── 38 시연 C (시연) ───────────────────────────────────────
    p = d.slide("시연 C: Ctrl-C와 프로세스 그룹", K.S_DEMO,
                CAPNOTE + " — bash 1.12가 작업별 pgrp를 쓰는지 여기서 판정한다 · 18회차 경고: /dev/tty + setsid + ioctl은 panic, 시연 금지")
    pane(d, p, 1100, 4300, 18800, 10300, "GDB — pgrp 표와 SIGINT 배달",
         "# 게스트: cat | ./cnt   (cat은 tty read, cnt는 read_pipe)\n"
         "(gdb) ^C\n"
         "(gdb) p tty_table[0].pgrp\n"
         "(gdb) set $i=0\n"
         "(gdb) while $i < 10\n"
         " >  if task[$i]\n"
         " >   printf \"%d pid=%d pgrp=%d sess=%d st=%d\\n\", $i, \\\n"
         "      task[$i]->pid, task[$i]->pgrp, \\\n"
         "      task[$i]->session, task[$i]->state\n"
         " >  end\n"
         " >  set $i=$i+1\n"
         " > end\n"
         "(gdb) b tty_intr\n"
         "(gdb) b do_exit\n"
         "(gdb) c      # 게스트에서 Ctrl-C", size=12)
    d.text(p, 20700, 4300, 11900, 600, "관찰 대상", 16, K.TEAL, True)
    para(d, p, 20700, 5000, 11900, 5000,
         "· tty pgrp와 세 태스크의 pgrp가 같은가 — 작업 pgrp 분리 여부(27장 두 경우 표)\n"
         "· do_exit 순서: cat 먼저(INTERRUPTIBLE이라 즉시) → cnt는 cat 종료로 파이프가 닫혀 깨어난 뒤\n"
         "· exit_code = 1<<(SIGINT-1) = 2", 13)
    box(d, p, 20700, 10500, 11900, 3500, "왜 cat | ./cnt인가",
        "ls는 너무 빨리 끝난다 — cat은 키보드를 기다리며\n파이프라인을 살려 둔다. cnt가 EOF로 정상 출력 후\n죽는지 시그널로 먼저 죽는지는 타이밍에 달렸다.",
        None, K.PAPER, K.MUTED, edge=K.MUTED, s1=14, s2=12)

    # ── 39 시연 C 캡처 (캡처) ──────────────────────────────────
    p = d.slide("시연 C 캡처 — pgrp 표와 do_exit 순서", K.S_DEMO,
                CAPNOTE + " — 아래는 예상 출력(실측 아님) · 두 경우 중 어느 쪽인지가 이 캡처의 결론")
    d.placeholder_output(p, 1100, 4300, 19400, 10300,
                         "$1 = 4                       # tty_table[0].pgrp\n"
                         "1 pid=1 pgrp=0 sess=0 st=1\n"
                         "2 pid=4 pgrp=4 sess=4 st=1   # 셸 (waitpid)\n"
                         "3 pid=7 pgrp=? sess=4 st=1   # cat (tty_read)\n"
                         "4 pid=8 pgrp=? sess=4 st=2   # cnt (read_pipe)\n"
                         "\n"
                         "Breakpoint, tty_intr (tty=…, mask=2)\n"
                         "Breakpoint, do_exit (code=2)    # cat\n"
                         "Breakpoint, do_exit (code=…)    # cnt\n"
                         "\n"
                         "# pgrp=4 → 셸 pgrp 그대로 / pgrp=7 → 작업 분리",
                         "03-gdb-pgrp-ctrl-c.png")
    d.text(p, 21300, 4300, 11300, 600, "판정 각주 (캡처 후 기재)", 16, K.TEAL, True)
    para(d, p, 21300, 5000, 11300, 9500,
         "pgrp '?' 자리가 결론이다:\n"
         "· 4(셸과 같음) → 셸 pgrp 그대로 — 셸은 SIGINT를 무시·처리해서 살아남는다.\n"
         "· 7(cat의 pid) → 작업 pgrp 분리 — setpgid·TIOCSPGRP를 쓴다.\n\n"
         "cnt의 do_exit code가 2(SIGINT)인지 0(EOF 후 정상 종료)인지도 기록한다.\n\n"
         "판정이 안 나면 27장 두 경우 표에 '확인 전'을 그대로 둔다.", 13)

    # ── 40 관찰이 가르쳐 준 것 (정리) ──────────────────────────
    p = d.slide("관찰이 가르쳐 준 것 — 추론(지도) vs 관찰(로그)", K.S_WRAP,
                "시연 A·B·C 정리 — 지도는 논리 순서, 로그는 시간 순서 · '지도가 틀렸다'가 아니라 '시간 순서를 얹었다'")
    tbl(d, p, 1100, 4300, [9500, 11000, 11000], [
        ["추론 (지도)", "관찰 (로그)", "무엇을 배웠나"],
        ["pipe → fork → fork → exec → exec", "fork·exec가 셸과 두 자식 사이에서 교차", "순서 역전 — 셸은 두 자식을 기다려 주지 않는다"],
        ["폴트·핑퐁은 한두 번", "do_no_page는 페이지마다 · write_pipe는 버퍼마다", "반복 단위 — 페이지 4KB · 파이프 4095B"],
        ["셸은 pipe·dup2·close만", "PATH 탐색·pgrp 처리 흔적", "셸의 실제 시스템 콜은 관찰로만 안다"],
        ["요청-완료가 짝으로 이어진다", "타이머 틱이 아무 데나 끼어듦", "테두리(04·06)는 정말 어디에나 있다"],
        ["지도를 그리고 끝", "로그가 지도를 교정한다", "읽기 → 관찰 → 수정 — 20회차도 같은 절차"],
    ], row_h=1400, size=13)
    d.banner(p, "지도는 버리지 않는다 — 관찰로 좌표에 시간 순서를 얹는다", y=13300, size=19)

    # ── 41–44 비교 ③ (비교) ───────────────────────────────────
    HEAD = ["0.11 메커니즘 (파일:줄)", "현대 Linux 대응 개념", "바뀐 이유 (요구 사항)", "이 강좌"]
    W4 = [10600, 8700, 7000, 5200]

    p = d.slide("비교 ③-1: 읽는 규칙, 태스크와 문맥 전환", K.S_CMP,
                "개념 수준 선언 — 현대 커널 소스를 읽지 않았고 VM도 없다: 이름과 역할만 대응, 버전·줄 번호·수치는 말하지 않는다 · 평가('복잡하니 나쁘다') 없음")
    d.outline(p, 1100, 4300, 31500, 1100, K.TEAL, 80)
    d.text(p, 1400, 4500, 30900, 700,
           "규칙: 왼쪽은 src/ 좌표가 있는 사실, 가운데는 현대 개념의 이름뿐 · 41–44장 공통 4열", 14, K.TEAL, True)
    tbl(d, p, 1100, 5700, W4, [
        HEAD,
        ["task[64] 고정 배열 · 선형 탐색 (sched.h:4 · fork.c:135-147)", "pid 해시 · idr 기반 동적 태스크 관리", "태스크 수 · 생성·소멸 빈도", "0.11 코드"],
        ["switch_to — TSS ljmp (sched.h:171-184)", "소프트웨어 문맥 전환 (TSS는 최소 용도)", "전환 비용 · 64비트", "0.11 코드"],
        ["counter/priority 재계산 (sched.c:136-139)", "CFS · EEVDF 가중 공정 스케줄러", "반응성 · 공정성", "이름만"],
        ["단일 CPU — 락 없음", "per-CPU 런큐 · 락킹 · 선점", "SMP", "이름만"],
    ], row_h=1700, size=13)
    d.banner(p, "⑭ schedule — 고르는 규칙과 전환 방법이 바뀌었을 뿐 '다음에 누가 도나'라는 질문은 그대로", y=14500, size=17)

    p = d.slide("비교 ③-2: 주소 공간·폴트·COW", K.S_CMP,
                "fork.c:52 nr*0x4000000 · exec.c:161 · memory.c:183 · 221-259 · 386 — 원리는 같고 자료구조가 커졌다")
    tbl(d, p, 1100, 4300, W4, [
        HEAD,
        ["태스크당 64MB 고정 세그먼트 (fork.c:52 · exec.c:161)", "mm_struct + VMA 구간 목록", "큰 주소 공간 · 공유 라이브러리", "0.11 코드"],
        ["세그먼트 + 2단 페이징", "평탄 세그먼트 · 다단계 페이지 테이블", "64비트 · 큰 메모리", "0.11 코드"],
        ["mem_map[] 바이트 참조 카운트 (memory.c:183)", "struct page + 버디/슬랩 할당기", "메모리 규모 · 파편화", "struct page는 이름만"],
        ["do_no_page의 실행 파일 직접 bread_page (memory.c:386)", "페이지 캐시 기반 mmap 폴트", "캐시 통합 · mmap 일반화", "페이지 캐시는 이름만"],
        ["COW: do_wp_page / un_wp_page (221-259)", "같은 원리의 COW (익명 페이지 등)", "규모", "0.11 코드"],
    ], row_h=1700, size=13)
    d.banner(p, "③' ⑥ — 부재 폴트 → 채우기 → 첫 쓰기에 복사: 30년 넘게 같은 원리", y=14800, size=18)

    p = d.slide("비교 ③-3: 파일 시스템·fd·파이프", K.S_CMP,
                "fs.h:43-45 · buffer.c:31 · read_write.c:72-77 · pipe.c · inode.c:223·238 — 오늘의 ⑦⑧⑨⑩이 사는 곳")
    tbl(d, p, 1100, 4300, W4, [
        HEAD,
        ["Minix fs 하나 (namei.c · inode.c)", "VFS — inode/dentry/file 객체 + 연산 표", "여러 파일 시스템 공존", "VFS·dentry 이름만"],
        ["NR_OPEN 20 · NR_FILE 64 · NR_INODE 32 (fs.h:43-45)", "동적 할당 · 큰 한도", "열린 파일 수", "0.11 상수"],
        ["buffer_head 해시 블록 캐시 (buffer.c:31)", "페이지 캐시", "페이지 단위 통합", "0.11 코드"],
        ["디렉터리도 read() (read_write.c:72-77)", "getdents 계열 시스템 콜", "가변 엔트리 · 여러 fs", "0.11 코드"],
        ["파이프: 페이지 1장 링 · i_count==2로 상대 판정 (pipe.c · inode.c:238)", "전용 pipe 객체 · 여러 페이지 링 · 읽는 쪽/쓰는 쪽 수를 따로 셈", "처리량 · 의미론 정비", "0.11 코드"],
        ["파이프 대기 UNINTERRUPTIBLE · count를 채울 때까지 read · i_mode 0 (pipe.c:17-22 · inode.c:223)", "인터럽트 가능한 대기 · 있는 만큼 반환 · FIFO 타입", "POSIX 의미론", "0.11 코드"],
        ["(없음)", "pipe2 · O_CLOEXEC · splice 같은 확장", "보안 · 복사 줄이기", "이름만"],
    ], row_h=1150, size=12, head_h=1000)
    d.banner(p, "⑨ ⑩ — \"커널 버퍼 + 두 끝의 참조 카운트\"라는 파이프의 정의는 그대로", y=14800, size=18)

    p = d.slide("비교 ③-4: 블록 I/O·인터럽트·터미널·시그널·작업 제어", K.S_CMP,
                "hd.c:190·262 · tty_io.c · system_call.s:61 nr_system_calls=72 · sched.h:23 TASK_STOPPED — 함수 포인터 콜백과 PIC의 시대")
    tbl(d, p, 1100, 4300, W4, [
        HEAD,
        ["request[] + do_hd 콜백 (hd.c:190 · 262)", "블록 계층 — bio · 멀티큐", "병렬 장치 · 요청 융합", "0.11 코드"],
        ["PIC 8259 고정 벡터 · 인터럽트 안에서 copy_to_cooked", "APIC · IRQ 도메인 · 상반부/하반부", "다중 코어 · 응답성", "이름만"],
        ["콘솔 1 + rs 2 · VGA 직접 쓰기 (tty_io.c · console.c)", "tty 코어 · line discipline · pty", "다중·가상 터미널", "0.11 코드"],
        ["sys_call_table 72개 · int $0x80 (system_call.s:61)", "syscall/sysenter 빠른 진입 · 큰 표", "성능 · 호환", "0.11 코드"],
        ["시그널 비트 32개", "실시간 시그널 · 큐잉", "정보 전달", "0.11 코드"],
        ["세션·pgrp·TIOCSPGRP는 있으나 작업 정지 없음 (TASK_STOPPED 설정 없음)", "SIGTSTP·SIGTTIN·SIGTTOU + 권한 검사를 갖춘 작업 제어", "대화형 셸", "0.11 코드"],
    ], row_h=1450, size=12)
    d.banner(p, "20회차 예고 — 이 표의 sys_call_table에 항목 하나를 직접 추가한다", y=14800, size=18)

    # ── 45 다루지 않은 것과 바뀌지 않은 것 (정리) ─────────────────
    p = d.slide("다루지 않은 것과 바뀌지 않은 것", K.S_WRAP,
                "왼쪽: '0.11이 작아서 없음'과 '강좌 범위라서 안 다룸'을 구분 · 오른쪽: 30년 넘게 유지된 설계와 오늘 지도의 박스 번호")
    tbl(d, p, 1100, 4300, [7400, 7600], [
        ["0.11이 작아서 없음", "강좌 범위라서 안 다룸"],
        ["SMP · 락킹 · 선점", "모듈 · sched_ext (20회차 노트)"],
        ["네트워킹 · 소켓", "현대 fs (ext4 등)"],
        ["스왑", "UEFI · initramfs"],
        ["64비트", "ACPI · 장치 트리"],
        ["cgroup · namespace", "floppy·serial 세부"],
    ], row_h=1150, size=13)
    para(d, p, 1100, 11400, 15000, 3000,
         "모듈·sched_ext 회차는 현대 커널 VM이 필요해 20회차의 0.11 수정 실습으로 대체되었다 — 오늘 41–44장이 개념 수준에서만 대신한다.",
         12, K.MUTED)
    tbl(d, p, 16800, 4300, [11600, 4200], [
        ["바뀌지 않은 것 (한 문장)", "지도"],
        ["프로세스 = 주소 공간 + 커널 스택 + 상태", "③ ⑤ ⑫"],
        ["fd 번호로 파일·장치·파이프를 같은 read/write로", "① ⑦ ⑨ ⑪"],
        ["fork / exec / wait / exit 분업과 그 사이의 dup2", "③ ④ ⑤ ⑫"],
        ["파이프 = 커널 버퍼 + 두 끝의 참조 카운트", "② ⑨ ⑩"],
        ["시그널 = 비동기 통지 비트", "⑫ ⑬"],
        ["캐시 미스일 때만 장치로", "⑥ ⑧"],
        ["사용자/커널 경계는 게이트로만", "테두리"],
    ], row_h=1180, size=13)
    d.banner(p, "현대 커널도 오른쪽 일곱 문장으로 읽힌다 — 0.11이 교재인 이유", y=14100, size=18)

    # ── 46 핵심 질문의 답 (정답) ───────────────────────────────
    p = d.slide("핵심 질문의 답", K.S_ANS,
                "29장 지도 2판의 축소판 — 질문(02장)으로 돌아와 한 문장으로 답한다")
    seq = ["17", "16", "07", "09", "15", "10", "09", "14", "13", "16", "17", "11", "12"]
    labs = ["키 입력", "pipe", "fork×2", "COW", "dup2", "exec", "폴트", "\"/\"", "버퍼·hd",
            "핑퐁·EOF", "콘솔", "exit·wait", "SIGCHLD"]
    bw, gap = 2100, 330
    for i, (no, lab) in enumerate(zip(seq, labs)):
        x = 1100 + i * (bw + gap)
        box(d, p, x, 4300, bw, 1700, no, lab, K.PAPER, s1=16, s2=10)
        if i < len(seq) - 1:
            d.text(p, x + bw + 10, 4850, 330, 550, "→", 10, K.TEAL, True)
    d.text(p, 1100, 6200, 31500, 550,
           "테두리: 04 진입·복귀 · 05 래퍼·errno · 06 틱·schedule — 어디에나 │ Ctrl-C를 누르면 18", 13, K.TEAL, True)
    d.outline(p, 1100, 7000, 31500, 3200, K.ORANGE, 110)
    para(d, p, 1500, 7250, 30700, 2800,
         "\"`ls / | cnt`는 17→16→07→09→15→10→09→14→13→16→17→11→12 순으로 지나며(테두리에 04·05·06, Ctrl-C면 18), "
         "세 태스크가 파이프 inode 하나의 i_wait로 서로를 재우고 깨운다.\"",
         21, K.ORANGE, True)
    para(d, p, 1100, 10500, 31500, 2000,
         "EOF는 '데이터가 끝났다'는 표시가 아니라 '쓰기 끝 file이 모두 사라졌다(i_count != 2)'는 판정이다 — 셸이 두 끝을 닫아야 한 줄이 끝난다.",
         15)
    d.shape(p, 1100, 12700, 31500, 1700, K.INK)
    d.text(p, 1400, 12850, 3000, 600, "수강생에게", 15, K.TEAL, True)
    para(d, p, 4500, 12850, 27800, 1400,
         "현대 커널에서 같은 지도를 그리면 어느 박스가 가장 많이 쪼개질까? (답: ⑧ 버퍼 캐시·블록 계층과 ⑭ 스케줄러)",
         15)

    # ── 47 이해 확인 질문 (확인) ───────────────────────────────
    p = d.slide("이해 확인", K.S_QUIZ, "4문항 — 정답과 근거 줄 번호는 다음 장(48)")
    qs = [
        "셸이 pipe() 뒤 두 번 fork한 직후, 파이프 inode의 i_count와 쓰기 끝 file의 f_count는 각각 얼마인가? 셸이 쓰기 끝을 닫지 않으면 무슨 일이 생기는가?",
        "이 한 줄 동안 커널에 들어가는 방법은 몇 종류이고 각각 무엇인가?",
        "cnt가 빈 파이프에서 기다리는 상태와 셸이 waitpid에서 기다리는 상태는 같은가? Ctrl-C에 어떤 차이가 생기는가?",
        "셸이 SIGINT를 무시하도록 해 두었더라도 그 자식인 ls·cnt는 Ctrl-C로 죽는 이유는?",
    ]
    for i, q in enumerate(qs):
        qbox(d, p, 1100, 4300 + i * 2550, 31500, 2350, f"Q{i + 1}", q, K.TEAL, 16)

    # ── 48 이해 확인 정답 (확인) ───────────────────────────────
    p = d.slide("이해 확인 — 정답", K.S_QUIZ, "근거 줄 번호는 모두 src/ 원본 기준")
    ans = [
        "i_count = 2 그대로(inode.c:238; fork는 f_count만 올림, fork.c:120-122), 쓰기 끝 f_count = 3(셸+자식 둘). 셸이 닫지 않으면 ls가 끝나도 f_count가 0이 되지 않아 iput(open.c:204-206)이 불리지 않고, read_pipe의 i_count != 2(pipe.c:20)가 거짓으로 남아 cnt가 sleep_on에서 영원히 잔다.",
        "다섯 종류 — int $0x80 시스템 콜(sched.c:411), 타이머 IRQ0(409), 키보드 IRQ1(console.c:683), 디스크 IRQ14(hd.c:346), 페이지 폴트 예외 14(traps.c:199; no-page 적재와 COW가 같은 입구, page.s:28-32에서 분기).",
        "다르다. cnt는 sleep_on(pipe.c:22 → sched.c:161)으로 UNINTERRUPTIBLE, 셸은 TASK_INTERRUPTIBLE(exit.c:187). schedule은 신호가 있는 INTERRUPTIBLE만 깨우므로(sched.c:117-119), cnt는 파이프 쪽 wake_up으로 깨어난 뒤 ret_from_sys_call → do_signal(system_call.s:101-119)에서야 do_exit된다.",
        "do_execve가 32개 sa_handler를 모두 NULL(SIG_DFL)로 되돌리고(exec.c:322-323), SIG_DFL인 SIGINT는 do_signal에서 do_exit로 간다(signal.c:96-100). 단 SIGINT가 가는지는 tty->pgrp와 그들의 pgrp가 같은지에 달렸다(tty_io.c:111-120).",
    ]
    for i, a in enumerate(ans):
        qbox(d, p, 1100, 4300 + i * 2550, 31500, 2350, f"A{i + 1}", a, K.ORANGE, 13)

    # ── 49 정리와 다음 회차 예고 (정리) ─────────────────────────
    p = d.slide("정리와 다음 회차 예고 — 20. 커널 수정 실습", K.S_WRAP,
                "20회차 — 새 시스템 콜과 스케줄러 변경 · 파트 G «종합·실습» 마지막(20/20)")
    cards(d, p, [
        ("오늘 만든 것 ① 지도 2판 (29장)",
         "열네 구간 + ⑭ + 위·아래 테두리. 박스마다 파일:줄 · 진입 종류 · 담당 회차. 인쇄용."),
        ("② 세 레인 상태도 (30–31장)",
         "셸·ls·cnt를 같은 시간축에. INTERRUPTIBLE(tty·waitpid) vs UNINTERRUPTIBLE(디스크·파이프)."),
        ("③ 참조 카운트 표 (17장)",
         "file(R)·file(W)의 f_count와 i_count. EOF = 쓰기 끝 file이 모두 사라짐."),
    ], y=4300, h=5200, t_size=15, b_size=14)
    d.outline(p, 1100, 9900, 31500, 2600, K.ORANGE, 110)
    para(d, p, 1400, 10100, 30900, 2300,
         "20회차 — 이 지도의 테두리(sys_call_table)에 항목 하나를 추가하고 박스 ⑭(schedule)의 선택 규칙을 바꾼 뒤, "
         "오늘과 같은 GDB 방법(중단점 + commands 로깅)으로 확인한다: \"읽기\"에서 \"바꾸기\"로.",
         17, K.ORANGE, True)
    para(d, p, 1100, 12900, 31500, 1600,
         "준비물: 지도 2판 인쇄 · 시연 A의 GDB 로깅 절차(34장) · lab/ 빌드 환경 그대로. 현대 커널 비교는 오늘의 개념 수준(41–44장)에서 멈춘다.",
         14)


if __name__ == "__main__":
    K.run(globals())

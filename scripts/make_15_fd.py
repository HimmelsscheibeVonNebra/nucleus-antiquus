#!/usr/bin/env python3
"""15회차 덱 — 파일 디스크립터의 의미론 (output/15-fd.pptx)

계획: materials/slide-plans/15-fd.md + 00-additions.md (보강 3장 · §3 앞부분 명세 ·
§4 다이어그램 — 07 세 표·13 file_table 슬롯 상태도·39 리다이렉션 fd 표 상태도 ·
§5 캡처 3종(예상 출력 패널) · §6 이해 확인 · §8 오해 금지).

코드 패널은 로컬 도우미 cpanel()을 쓴다 — deckkit.code_lines()가 C 소스의 '!'를
as86 주석으로 잘라 버리므로(예: `if (!current->filp[fd])` → `if (`), C 주석만
지우는 자체 정리기를 둔다. deckkit 은 수정하지 않는다.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A
import uno

SESSION = dict(
    no="15", total=50, slug="15-fd",
    part_no="E", part="«파일·저장»",
    title="15. 파일 디스크립터의 의미론",
    question="fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가?",
    done=14,
    today_line="fd → filp[] → file_table[] → inode_table[] — 위치 f_pos는 가운데 칸에 산다",
    next_lines=[
        "14 → 15   14: 이름 → inode → 블록(디스크 쪽)을 봤다 → 15: fd → 열린 파일 → inode(프로세스 쪽)",
        "15 → 16   오늘의 dup2·fork 공유에 sys_pipe를 더하면 `ls / | cnt` — 16 파이프와 리다이렉션",
        "되짚기    07 copy_process · 10 do_execve · 11 do_exit의 fd 줄을 오늘 다시 읽는다 · 18 세션은 open.c tty 특례에서 출발",
    ],
    road_note=("14회차는 이름 → inode → 블록(디스크 쪽), 오늘은 fd → 열린 파일 → inode(프로세스 쪽).\n"
               "10단계 전부 — 상태도(13·39) · 비교(14·16·23·26·30·33·36) · 시연 A·B·C(17-42) · "
                "I/O·권한 보강(43-45) · 정답(46) · 확인(49).\n"
               "사용자 예제 fdshare.c·redir.c(수업용 lab 추가 프로그램, 원본 src 아님)에서 출발해 "
               "커널 줄로 내려간다."),
    STRUCT=dict(
        teal=["fs", "proc", "entry"],
        today=[("fs/open.c", "sys_open·sys_close"),
               ("fs/fcntl.c", "dupfd·dup2·fcntl"),
               ("fs/read_write.c", "lseek·read·write"),
               ("fs/file_dev.c·stat.c", "f_pos·O_APPEND·stat"),
               ("kernel/fork.c·exit.c", "filp 복사·close")],
        flow="fd → current->filp[fd] → file_table[i] (f_pos·f_count) → inode_table[j]",
        up="↑ fd 번호 · 읽은 바이트",
        user="fdshare · redir — open·dup2·fork·read",
    ),
)

CHECKS = dict(
    captions={
        8: "src/include/linux/fs.h:116-122",
        10: "src/lib/open.c:11-25",
        11: "src/fs/open.c:138-156",
        12: "src/fs/open.c:157-175",
        14: "src/fs/namei.c:45-53",
        15: "src/fs/namei.c:392-410",
        20: "src/fs/open.c:192-208",
        21: "src/fs/fcntl.c:18-34",
        22: "src/fs/fcntl.c:47-63",
        24: "src/fs/exec.c:318-327",
        25: "src/kernel/fork.c:120-128",
        29: "src/fs/read_write.c:25-34",
        31: "src/fs/read_write.c:55-67",
        32: "src/fs/read_write.c:88-103",
        34: "src/fs/file_dev.c:60-63",
        35: "src/fs/stat.c:21-33",
        37: "src/init/main.c:172-184",
    },
    required=[
        "filp", "file_table", "inode_table", "f_count", "f_pos", "f_mode", "f_flags",
        "f_inode", "i_count", "close_on_exec", "NR_OPEN", "NR_FILE", "NR_INODE",
        "sys_open", "sys_close", "sys_creat", "dupfd", "sys_dup2", "sys_dup", "sys_fcntl",
        "F_DUPFD", "F_GETFD", "F_SETFD", "F_GETFL", "F_SETFL", "F_SETLKW", "FD_CLOEXEC",
        "O_ACCMODE", "ACC_MODE", "O_CREAT", "O_EXCL", "O_NOCTTY", "O_TRUNC", "O_APPEND",
        "O_NONBLOCK", "O_NDELAY", "permission", "open_namei", "sys_lseek", "IS_SEEKABLE",
        "SEEK_CUR", "-ESPIPE", "-EBADF", "-EINVAL", "-EMFILE", "sys_read", "sys_write",
        "file_read", "file_write", "rw_char", "rw_ttyx", "block_read", "read_pipe",
        "sys_stat", "sys_fstat", "cp_stat", "st_rdev", "copy_process", "do_execve",
        "do_exit", "iput", "sys_pipe", "dup2(3,3)", "가장 작은 빈 번호", "fdshare.c",
        "redir.c", "fdump", "sys_access", "sys_umask", "sys_ustat", "-ENOSYS",
        "원본 src 아님", "코드 추론", "/etc/rc", "/dev/tty0", "cnt",
        "EINTR", "buffer+done", "0666 & ~0022", "15-copy.c",
    ],
    prereq=[
        ("file_table", "src/fs/open.c:138-156"),
        ("f_count", "src/fs/open.c:192-208"),
        ("dupfd", "src/fs/fcntl.c:47-63"),
        ("close_on_exec", "src/fs/exec.c:318-327"),
        ("IS_SEEKABLE", "src/fs/read_write.c:25-34"),
    ],
    structure_nodes=["open.c", "fcntl.c", "read_write.c", "file_dev.c", "fork.c",
                     "system_call.s", "filp", "file_table"],
    capture_slides=[19, 28, 41],
)

CODE_BG = 0x071A24
MONO_W = 21.5      # DejaVu Sans Mono 글자 폭 (1/100mm per pt)
MONO_LH = 50       # 고정폭 줄 높이 (1/100mm per pt)
CJK_LH = 53        # 본문 줄 높이 (1/100mm per pt)
SIZES = []         # (슬라이드, 종류, 글자 크기) — 생성 후 작은 글자 점검용


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈 — ASCII 단어 중간에서는 끊지 않는다."""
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


def para(d, p, x, y, w, h, text, size=16, color=K.PAPER, bold=False, min_size=10):
    """줄바꿈 후 높이 h에 들어갈 때까지 글자를 줄인다."""
    while True:
        wrapped = wrap_kr(text, w * 0.97, size)
        if wrapped.count("\n") * size * CJK_LH + size * CJK_LH <= h or size <= min_size:
            break
        size -= 1
    d.text(p, x, y, w, h, wrapped, size, color, bold)
    return size


def c_lines(path, start, end):
    """C 소스 줄을 읽어 /* */ 주석만 지운다(줄 번호 유지). '!' 는 건드리지 않는다."""
    lines = (K.ROOT / path).read_text(errors="replace").splitlines()
    in_c = False
    out = []
    for i, raw in enumerate(lines, 1):
        line = raw.expandtabs(4)
        res, j = "", 0
        while j < len(line):
            if in_c:
                k = line.find("*/", j)
                if k < 0:
                    break
                in_c, j = False, k + 2
            else:
                k = line.find("/*", j)
                if k < 0:
                    res += line[j:]
                    break
                res += line[j:k]
                in_c, j = True, k + 2
        if start <= i <= end:
            out.append(f"{i:3}  {res.rstrip()}".rstrip())
        if i >= end:
            break
    return out


def cpanel(d, p, path, start, end, x, y, w, h, extra="", max_size=14):
    """src 코드 패널 — 캡션 `src/<파일>:<시작>-<끝>`, 글자 크기 자동."""
    shown = c_lines(path, start, end)
    size = max_size
    longest = max(len(s) for s in shown)
    while size > 7 and (1150 + len(shown) * size * MONO_LH > h - 120
                        or longest * size * MONO_W > w - 700):
        size -= 1
    maxc = int((w - 700) / (size * MONO_W))
    shown = [s if len(s) <= maxc else s[:maxc - 2].rstrip() + " …" for s in shown]
    SIZES.append((d.count, "code", size))
    d.shape(p, x, y, w, h, CODE_BG)
    cap = f"{path}:{start}-{end}  / 주석 생략"
    if extra:
        cap += f"  ·  {extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, cap,
           K.fit_size(cap, 12, w - 700, min_size=8), K.TEAL)
    d.text(p, x + 350, y + 1100, w - 700, h - 1200, "\n".join(shown), size, K.PAPER,
           mono=True)


def pane(d, p, x, y, w, h, caption, text, start=13, cap=K.TEAL):
    """고정폭 텍스트 패널 (사용자 예제·GDB 명령) — 글자 크기 자동."""
    lines = text.split("\n")
    size = start
    while size > 7 and (1150 + len(lines) * size * MONO_LH > h - 120
                        or max(K.text_width(l, size) for l in lines) > (w - 700) * 1.05):
        size -= 1
    SIZES.append((d.count, "pane", size))
    d.shape(p, x, y, w, h, CODE_BG)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=8), cap)
    d.text(p, x + 350, y + 1100, w - 700, h - 1200, text, size, K.PAPER, mono=True)


def expected(d, p, x, y, w, h, body, name):
    """캡처 미확보 — '예상 출력 — 실측 아님' 패널 (check_deck 규칙)."""
    pane(d, p, x, y, w, h,
         f"예상 출력 — 실측 아님 · 캡처 예정: materials/15-fd/captures/{name}", body, 12)


def grid(d, p, x, y, widths, rows, row_h=1000, size=14, min_size=9, mute=(), hl=()):
    """여러 줄 셀 표 — 셀 글을 줄바꿈하고 표 전체 글자 크기를 맞춘다.
    mute: 회색 처리할 행 번호(본문 1부터) · hl: TEAL 글자로 강조할 행."""
    heights = row_h if isinstance(row_h, (list, tuple)) else [row_h] * len(rows)
    s = size
    while s > min_size:
        ok = True
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                n = wrap_kr(cell, (widths[c] - 420) * 0.97, s).count("\n") + 1
                if n * s * CJK_LH > heights[r] - 100:
                    ok = False
        if ok:
            break
        s -= 1
    SIZES.append((d.count, "grid", s))
    cy = y
    for r, row in enumerate(rows):
        head = r == 0
        fill = K.TEAL if head else (0x183340 if r % 2 else 0x142E3A)
        cx = x
        for c, cell in enumerate(row):
            d.shape(p, cx, cy, widths[c], heights[r], fill)
            txt = wrap_kr(cell, (widths[c] - 420) * 0.97, s)
            n = txt.count("\n") + 1
            ty = cy + max(50, (heights[r] - n * s * 50) // 2)
            if head:
                col = K.INK
            elif r in mute:
                col = K.MUTED
            elif r in hl:
                col = K.TEAL
            else:
                col = K.PAPER
            d.text(p, cx + 210, ty, widths[c] - 420, heights[r] - (ty - cy), txt, s, col,
                   head or (c == 0 and r not in mute))
            cx += widths[c]
        cy += heights[r]
    return cy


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
    ty = y + 180 if l2 else y + (h - s1v * 50) // 2
    d.text(p, x + 200, ty, w - 400, s1v * 55, l1, s1v, c1, True)
    if l2:
        para(d, p, x + 200, ty + s1v * 55 + 60, w - 400, h - (ty - y) - s1v * 55 - 120,
             l2, s2, c2v, min_size=8)


def badge(d, p, x, y, w, text, fill=K.ORANGE, h=700, size=13, color=K.INK):
    d.shape(p, x, y, w, h, fill)
    d.text(p, x + 150, y + (h - 520) // 2, w - 300, 520, text,
           K.fit_size(text, size, w - 300, min_size=9), color, True)


def glyph(d, p, x, y, g, size=24, color=K.TEAL, w=1000, h=900):
    d.text(p, x, y, w, h, g, size, color, True)


def link(d, p, x1, y1, x2, y2, color=K.TEAL, width=70):
    """직선 화살표 (LineShape + 끝 화살촉)."""
    s = d.doc.createInstance("com.sun.star.drawing.LineShape")
    p.add(s)
    pt = lambda a, b: uno.createUnoStruct("com.sun.star.awt.Point", a, b)
    s.PolyPolygon = ((pt(x1, y1), pt(x2, y2)),)
    s.LineColor = color
    s.LineWidth = width
    try:
        s.LineEndName = "Arrow"
        s.LineEndWidth = 300
    except Exception:
        pass
    return s


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 300, w - 500, 500, tag, 15, tag_color, True)
    para(d, p, x + 250, y + 850, w - 500, h - 950, body, size, K.PAPER)


def cards_sz(d, p, cards, y, h, t_size=17, b_size=14):
    gap, total = 600, 31500
    width = (total - gap * (len(cards) - 1)) // len(cards)
    for i, (title, body) in enumerate(cards):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL)
        tsize = min((K.fit_size(line, t_size, width - 1100, min_size=10)
                     for line in title.split("\n")), default=t_size)
        d.text(p, x + 550, y + 550, width - 1100, 1500, title, tsize, K.INK, True)
        para(d, p, x + 550, y + 2000, width - 1100, h - 2200, body, b_size, K.INK)


def fdcol(d, p, x, y, label, cells, w=3000, cell_h=650, sub=None):
    """프로세스 fd 표 한 열: cells = [(텍스트, 종류)], 종류 T=tty 칸 / O=out 칸 / -=빈칸."""
    d.text(p, x, y, w, 500, label, 12, K.TEAL, True)
    for i, (t, kind) in enumerate(cells):
        cy = y + 560 + i * (cell_h + 80)
        if kind == "-":
            d.outline(p, x, cy, w, cell_h, K.MUTED, 50)
            col = K.MUTED
        else:
            d.shape(p, x, cy, w, cell_h, K.TEAL if kind == "O" else K.PAPER)
            col = K.INK
        d.text(p, x + 150, cy + 130, w - 300, 450, t,
               K.fit_size(t, 12, w - 300, min_size=8), col, True)
    if sub:
        para(d, p, x, y + 560 + len(cells) * (cell_h + 80) + 60, w, 1300, sub, 11, K.MUTED,
             min_size=8)


# ── 본문 ─────────────────────────────────────────────────────
def populate(d):
    # 05 사용자 예제 1
    p = d.slide("사용자 예제 1: fork 전 open vs fork 후 open", K.S_CODE,
                "fdshare.c — 수업용 lab 추가 프로그램(원본 src 아님) · 위치 제안 lab/userprog/15-fdshare.c · 답은 27장")
    pane(d, p, 1100, 4200, 20200, 10300, "fdshare.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
         "#include <fcntl.h>\n#include <unistd.h>\n#include <stdio.h>\n#include <sys/wait.h>\n"
         "int main(void)\n{\n"
         "    char c; int fd, fd2, fd3, st;\n"
         "    /* (가) fork 전에 open */\n"
         "    fd = open(\"/etc/rc\", O_RDONLY);\n"
         "    if (!fork()) { read(fd,&c,1); read(fd,&c,1); _exit(0); }\n"
         "    wait(&st);\n"
         "    printf(\"A: %d\\n\", (int)lseek(fd, 0, SEEK_CUR));\n"
         "    /* (나) fork 후 자식이 따로 open */\n"
         "    if (!fork()) { fd2 = open(\"/etc/rc\", O_RDONLY);\n"
         "                   read(fd2,&c,1); read(fd2,&c,1); _exit(0); }\n"
         "    wait(&st);\n"
         "    fd3 = open(\"/etc/rc\", O_RDONLY);\n"
         "    printf(\"B: %d\\n\", (int)lseek(fd3, 0, SEEK_CUR));\n"
         "    return 0;\n}", 12)
    d.text(p, 22000, 4200, 10600, 600, "먼저 예측하자", 18, K.TEAL, True)
    nbox(d, p, 22000, 5000, 10600, 2700, "A = ?",
         "부모는 한 바이트도 읽지 않았다. 자식이 같은 fd로 두 번 read 했다.", K.PAPER, s1=20, s2=13)
    nbox(d, p, 22000, 7900, 10600, 2700, "B = ?",
         "자식은 자기 open으로 두 번 read 했다. 부모는 새로 open 했다.", K.PAPER, s1=20, s2=13)
    para(d, p, 22000, 10800, 10600, 3700,
         "lseek(fd, 0, SEEK_CUR) — 위치를 바꾸지 않고 현재 위치만 돌려준다(SEEK_CUR = 1, unistd.h:29).\n\n"
         "같은 파일 · 같은 read 횟수 · 다른 결과 — 차이는 open을 fork 앞에서 했느냐 뒤에서 했느냐뿐이다.",
         14)
    d.banner(p, "숫자를 적어 두고 시작한다 — 정답과 근거 줄은 27장, GDB 확인은 28장")

    # 06 무엇이 복사되고 무엇이 공유되는가
    p = d.slide("무엇이 복사되고 무엇이 공유되는가", K.S_BG,
                "가설 — 이후 슬라이드에서 소스 줄로 확인한다 (fork.c:81·120-122, file_dev.c:32)")
    cards_sz(d, p, [
        ("① fd 번호 — 프로세스마다",
         "current->filp[fd] 의 인덱스(0~19).\n\n번호 자체는 아무 상태도 없다. "
         "같은 3이라도 프로세스가 다르면 다른 표의 3번 칸이다."),
        ("② 열린 파일 — 위치를 가진다",
         "file_table[] 의 한 칸 = struct file.\n\n읽기·쓰기 위치 f_pos, 플래그 f_flags, "
         "참조 수 f_count 가 여기 있다."),
        ("③ inode — 파일 자체",
         "inode_table[] 의 한 칸 = m_inode (14회차).\n\n크기·블록 지도·권한. 같은 파일을 몇 번 "
         "열어도 메모리에는 한 칸(i_count 로 센다)."),
    ], y=4300, h=7600, t_size=17, b_size=15)
    para(d, p, 1100, 12200, 31500, 2400,
         "가설: fork는 ①을 복사하고, ②는 포인터만 복사한다 → 부모·자식의 같은 fd가 같은 ② 칸을 "
         "가리키므로 f_pos 하나를 같이 움직인다. 각자 open하면 ②가 두 칸이 되고 ③만 같다.", 16)
    d.banner(p, "질문을 세 층으로 쪼갠다 — 위치(f_pos)는 어느 층에 있는가?")

    # 07 세 개의 표
    p = d.slide("세 개의 표 — filp[20] → file_table[64] → inode_table[32]", K.S_BG,
                "include/linux/sched.h:102 · fs/file_table.c:9 · include/linux/fs.h:43-45 · inode_table은 14회차 · Linux 0.11")
    d.text(p, 1100, 4150, 7000, 500, "프로세스마다 filp[NR_OPEN=20]", 13, K.TEAL, True)
    d.text(p, 11200, 4150, 9000, 500, "시스템 전체 file_table[NR_FILE=64]", 13, K.TEAL, True)
    d.text(p, 22300, 4150, 6400, 500, "inode_table[NR_INODE=32]", 13, K.TEAL, True)
    d.text(p, 29300, 4150, 3300, 500, "디스크", 13, K.TEAL, True)
    procs = [("부모 P (가)", 4800), ("자식 C (가)", 7900), ("자식 C' (나)", 11000)]
    for name, y in procs:
        d.text(p, 1100, y - 50, 3000, 450, name, 11, K.MUTED, True)
        # fd 칸 4개 (가로)
        for i in range(4):
            fx = 4200 + i * 1300
            fill = K.PAPER if i < 3 else K.TEAL
            if name.startswith("자식 C'") and i == 3:
                fill = K.TEAL
            d.shape(p, fx, y - 100, 1150, 700, fill)
            d.text(p, fx + 100, y + 30, 950, 450, f"fd{i}", 11, K.INK, True)
    # C'는 fd 4 사용 (fd 3은 (가)의 상속 칸)
    d.shape(p, 4200 + 4 * 1300, 11000 - 100, 1150, 700, K.PAPER)
    d.outline(p, 4200 + 4 * 1300, 11000 - 100, 1150, 700, K.TEAL, 120)
    d.text(p, 4200 + 4 * 1300 + 100, 11030, 950, 450, "fd4", 11, K.INK, True)
    # file_table 칸
    nbox(d, p, 11200, 5600, 9000, 2400, "file_table[k] — /etc/rc",
         "f_count = 2 · f_pos 하나 (부모·자식 공유)", K.TEAL, s1=14, s2=12)
    nbox(d, p, 11200, 9900, 9000, 2100, "file_table[m] — /etc/rc",
         "f_count = 1 · f_pos 따로 (자식 C' 의 open)", K.PAPER, s1=14, s2=12)
    nbox(d, p, 11200, 12500, 9000, 1300, "file_table[t] — /dev/tty0 (fd 0·1·2)", None,
         None, K.MUTED, s1=12)
    nbox(d, p, 22300, 7300, 6400, 3000, "inode_table[j]",
         "/etc/rc · i_count = 2\n(열린 파일 칸 2개)", K.PAPER, s1=14, s2=12)
    nbox(d, p, 29300, 7600, 3300, 2400, "inode", "블록 (14·13회차)", None, K.MUTED, s1=13, s2=11)
    link(d, p, 9250, 5050, 11200, 6400)
    link(d, p, 9250, 8150, 11200, 7300)
    link(d, p, 10550, 11250, 11200, 11000)
    link(d, p, 20200, 6800, 22300, 8300)
    link(d, p, 20200, 10950, 22300, 9600)
    link(d, p, 28700, 8800, 29300, 8800, K.MUTED)
    para(d, p, 1100, 12450, 9800, 2100,
         "(가) fork: 두 프로세스의 fd3 → 같은 칸.\n(나) 각자 open: 다른 칸, 같은 inode.", 12, K.PAPER)
    d.banner(p, "위치 f_pos는 가운데 표(file_table)에 산다 — 공유되는 것은 이 칸이다")

    # 08 코드: struct file과 task_struct
    p = d.slide("코드: struct file과 task_struct의 파일 필드", K.S_CODE,
                "include/linux/fs.h:116-122 · include/linux/sched.h:97-102 · fs.h:24, 43-45 — f_pos는 struct file에만 있다")
    cpanel(d, p, "src/include/linux/fs.h", 116, 122, 1100, 4200, 15400, 4900, "struct file")
    cpanel(d, p, "src/include/linux/sched.h", 97, 102, 17100, 4200, 15500, 4900, "task_struct 파일 필드")
    grid(d, p, 1100, 9400, [5400, 10000, 16100], [
        ["필드", "어디에", "의미 (0.11)"],
        ["f_pos", "struct file", "다음 read/write 위치 — filp[]에도 inode에도 없다"],
        ["f_count", "struct file", "이 칸을 가리키는 filp[] 항목 수 (프로세스·fd 합)"],
        ["f_mode · f_flags", "struct file", "f_mode = i_mode 사본(12장) · f_flags = open 플래그"],
        ["close_on_exec", "task_struct", "비트마스크 — 비트 i = fd i (24장)"],
    ], row_h=900, size=13)
    d.banner(p, "NR_OPEN 20 · NR_INODE 32 · NR_FILE 64 (fs.h:43-45) · IS_SEEKABLE(x) = major 1~3 (fs.h:24, 29장)",
             size=16, color=K.TEAL)

    # 09 카운트 표
    p = d.slide("카운트 표: 누가 올리고 누가 내리는가", K.S_BG,
                "fs/open.c · fs/fcntl.c · kernel/fork.c:120-128 · kernel/exit.c:115-123 · fs/pipe.c:80-81 · fs/namei.c")
    grid(d, p, 1100, 4300, [4200, 14000, 13300], [
        ["카운트", "↑ 올리는 곳", "↓ 내리는 곳"],
        ["f_count\n(file_table 칸)",
         "sys_open:156 예약(+1) → 181 에서 1로 확정 · dupfd:32 (+1) · fork.c:120-122 (칸마다 +1) · "
         "sys_pipe pipe.c:81 (새 칸 2개)",
         "sys_close:204 (−1) — 0이 되면 iput(f_inode) 206 · do_exit(exit.c:115-117)·do_execve(exec.c:324-326)는 "
         "sys_close 경유"],
        ["i_count\n(inode_table 칸)",
         "open_namei 의 iget / new_inode — 열린 파일 칸 하나당 1 · fork.c:123-128 — pwd·root·executable 만",
         "마지막 close 의 iput(open.c:206) · exit.c:118-123 — pwd·root·executable iput"],
    ], row_h=[900, 3000, 3000], size=15)
    d.outline(p, 1100, 11600, 31500, 2600, K.TEAL, 90)
    para(d, p, 1500, 11850, 30700, 2200,
         "fork는 열린 파일의 i_count를 올리지 않는다 — 올라가는 것은 f_count 이다(fork.c:121-122). "
         "inode 쪽에서 보면 \"열린 파일 칸이 몇 개인가\"만 센다. 그래서 (가)의 /etc/rc inode는 i_count 1, "
         "(나)는 2.", 15, K.TEAL)
    d.banner(p, "두 카운트, 두 층 — f_count는 fd가 칸을, i_count는 칸이 inode를 붙잡은 수")

    # 10 래퍼와 번호
    p = d.slide("사용자에서 커널까지: 래퍼와 번호", K.S_CODE,
                "lib/open.c:11-25 · lib/dup.c:10 · lib/close.c:10 · include/unistd.h:63-123 — errno 변환은 05회차 규칙 그대로")
    cpanel(d, p, "src/lib/open.c", 11, 25, 1100, 4200, 16200, 10300, "가변 인자 mode → EDX")
    grid(d, p, 17900, 4200, [6600, 3000, 5100], [
        ["__NR_*", "번호", "unistd.h"],
        ["read · write", "3 · 4", "63-64"],
        ["open · close", "5 · 6", "65-66"],
        ["stat · lseek", "18 · 19", "78-79"],
        ["fstat", "28", "88"],
        ["dup", "41", "101"],
        ["fcntl", "55", "115"],
        ["dup2", "63", "123"],
    ], row_h=820, size=13)
    para(d, p, 17900, 11000, 14700, 3500,
         "open()만 손으로 쓴 래퍼 — 세 번째 인자가 가변이라 va_arg로 꺼내 EDX에 싣는다(17-20). "
         "dup·close는 _syscall1 한 줄(lib/dup.c:10, lib/close.c:10). 음수 반환이면 errno = -res, -1 반환(21-24).",
         13)
    d.banner(p, "번호만 다르고 길은 같다 — int $0x80 → sys_call_table[EAX] (04회차)")

    # 11 sys_open (1)
    p = d.slide("코드: sys_open (1) 슬롯 확보", K.S_CODE,
                "fs/open.c:138-156 — 가장 작은 빈 fd → close_on_exec 지움 → f_count==0 칸 → 먼저 예약")
    cpanel(d, p, "src/fs/open.c", 138, 156, 1100, 4200, 19000, 10300, "슬롯 확보")
    para(d, p, 20800, 4200, 11800, 10300,
         "144  mode &= 0777 & ~umask — 생성 권한에서 umask 비트 제거\n\n"
         "145-147  filp[]를 0부터 훑어 가장 작은 빈 fd\n"
         "148-149  없으면 -EINVAL (POSIX의 -EMFILE 아님)\n\n"
         "150  close_on_exec &= ~(1<<fd) — 새 fd는 exec에도 남는다\n\n"
         "151-155  file_table에서 f_count==0 칸 · 없으면 -EINVAL\n\n"
         "156  (current->filp[fd]=f)->f_count++ — 이름을 찾기 전에 칸을 먼저 예약한다", 14)
    d.banner(p, "\"가장 작은 빈 번호\" 규칙 — 리다이렉션의 열쇠가 이 세 줄(145-147)이다")

    # 12 sys_open (2)
    p = d.slide("코드: sys_open (2) 이름 → inode, 칸 채우기", K.S_CODE,
                "fs/open.c:157-185 — open_namei(14회차) · tty 특례(18회차) · f_mode = i_mode (179)")
    cpanel(d, p, "src/fs/open.c", 157, 175, 1100, 4200, 17400, 10300, "실패 되돌림 · tty 특례")
    cpanel(d, p, "src/fs/open.c", 176, 185, 19100, 4200, 13500, 6500, "칸 채우기")
    para(d, p, 19100, 10900, 13500, 3650,
         "157-161  open_namei 실패 → filp[fd]=NULL, f_count=0 (예약 되돌림)\n"
         "163-168  major 4 tty · 세션 리더 · tty 없음 → 제어 터미널 등록(18회차)\n"
         "169-175  major 5(/dev/tty)인데 tty 없음 → -EPERM\n"
         "179-183  f_mode = i_mode · f_flags · f_count=1 · f_inode · f_pos=0", 12)
    d.banner(p, "칸이 채워지는 순간 f_pos = 0 — 새 open은 언제나 독립된 위치에서 출발한다")

    # 13 상태도: file_table 슬롯
    p = d.slide("상태 변화도: file_table 슬롯 한 칸", K.S_STATE,
                "fs/open.c:156-161, 179-184, 204-206 · fs/fcntl.c:32 · kernel/fork.c:121-122 — 유지 조건: f_count>0이면 재사용 안 함(open.c:153, pipe.c:80)")
    states = [("비어 있음", "f_count = 0\n(f_inode·f_pos는 옛 값)", None),
              ("예약", "f_count = 1\n내용 아직 옛 값", K.PAPER),
              ("열림", "f_count = 1 · f_pos = 0\nf_inode 설정", K.TEAL),
              ("공유", "f_count ≥ 2\nf_pos 하나를 같이 씀", K.TEAL)]
    for i, (t, sub, fill) in enumerate(states):
        x = 1100 + i * 8100
        nbox(d, p, x, 4200, 6900, 2700, t, sub, fill,
             K.INK if fill else K.MUTED, None, s1=17, s2=12)
        if i < 3:
            glyph(d, p, x + 6950, 5000, "→", 24, K.ORANGE, w=1100)
    d.text(p, 7900, 7000, 3400, 500, "sys_open:156", 11, K.ORANGE, True)
    d.text(p, 16000, 7000, 3400, 500, "open.c:179-184", 11, K.ORANGE, True)
    d.text(p, 23700, 7000, 4200, 500, "dupfd:32 · fork.c:122", 11, K.ORANGE, True)
    nbox(d, p, 9200, 7600, 6900, 1500, "실패 되돌림 → 비어 있음",
         "open.c:158-159 · 171-173", None, K.MUTED, s1=12, s2=11)
    nbox(d, p, 22900, 7600, 9700, 1500, "close: −1 → f_count ≥ 1 이면 열림/공유 유지",
         "open.c:204-205 — 그대로 return 0", None, K.MUTED, s1=12, s2=11)
    nbox(d, p, 1100, 7600, 6900, 1500, "해제 → 비어 있음",
         "마지막 close: iput(f_inode) 206", None, K.MUTED, s1=12, s2=11)
    grid(d, p, 1100, 9450, [4600, 9600, 9200, 8100], [
        ["전환", "원인 (소스:줄)", "바뀌는 데이터", "유지 조건"],
        ["비어 있음→예약", "(filp[fd]=f)->f_count++ open.c:156", "f_count 0→1 · filp[fd]",
         "f_inode·f_pos 옛 값 그대로"],
        ["예약→열림", "f_mode … f_pos = 0 open.c:179-183", "f_mode·f_flags·f_inode·f_pos",
         "open_namei 성공 시만"],
        ["열림→공유", "dupfd:32 · fork.c:121-122", "f_count +1", "f_pos 하나 — 복사 아님"],
        ["공유→비어 있음", "sys_close:204 · 0이면 206 iput", "f_count −1 · i_count −1",
         "f_count>0 동안 재사용 안 함"],
    ], row_h=1000, size=13)

    # 14 비교: 접근 모드
    p = d.slide("비교: 접근 모드 (범위: O_ACCMODE 값 4가지 전부)", K.S_CMP,
                "fs/namei.c:21, 29-31, 40-54 · fs/open.c:179 · fs/read_write.c:66-67, 93-94 — 접근 모드는 open 때만 검사된다")
    grid(d, p, 1100, 4200, [5000, 2600, 6300, 17600], [
        ["접근 모드", "하위 2비트", "ACC_MODE → 요구", "permission 결과"],
        ["O_RDONLY (0)", "00", "\\004 → MAY_READ(4)", "r 비트 검사 — 읽기"],
        ["O_WRONLY (1)", "01", "\\002 → MAY_WRITE(2)", "w 비트 검사 — 쓰기"],
        ["O_RDWR (2)", "10", "\\006 → 6", "r·w 둘 다"],
        ["3 (정의 안 됨)", "11", "\\377 → 모든 비트", "(mode & mask & 7) == mask 불가 → suser()만 통과(51)"],
    ], row_h=850, size=13)
    cpanel(d, p, "src/fs/namei.c", 45, 53, 1100, 8650, 15000, 5900, "permission() 40-54 본체")
    para(d, p, 16700, 8650, 15900, 5900,
         "namei.c:21  #define ACC_MODE(x) (\"\\004\\002\\006\\377\"[(x)&O_ACCMODE]) — 문자열을 배열처럼 "
         "인덱싱해 요구 마스크를 얻는다.\n\n"
         "0.11 특이점: f_mode에는 접근 모드가 아니라 i_mode가 통째로 저장된다(open.c:179). "
         "sys_read/sys_write의 f_mode&1·&2(read_write.c:67, 94)는 pipe 전용 검사다 — "
         "O_RDONLY로 연 일반 파일의 write를 다시 막는 줄은 없다(코드 추론).", 13)
    d.banner(p, "2비트 값 네 가지 전부 — 넷째(3)는 root만 통과하는 0377 요구")

    # 15 open_namei 플래그 쪽
    p = d.slide("코드: open_namei의 플래그 쪽", K.S_CODE,
                "fs/namei.c:346-359, 392-410 · fs/open.c:189 — 이름 쪽은 14회차, 오늘은 flag가 닿는 줄만")
    cpanel(d, p, "src/fs/namei.c", 346, 359, 1100, 4200, 15000, 8400, "O_TRUNC·디렉터리 자체")
    cpanel(d, p, "src/fs/namei.c", 392, 410, 16700, 4200, 15900, 10300, "O_EXCL·permission·O_TRUNC")
    para(d, p, 1100, 12750, 15000, 1850,
         "346-347 O_TRUNC인데 접근 모드 0이면 O_WRONLY 강제 → creat = O_CREAT|O_TRUNC(open.c:189)가 쓰기 가능.\n"
         "352-359 \"/usr/\"처럼 이름이 빈 경로는 플래그가 없을 때만 — 아니면 -EISDIR.", 12)
    d.outline(p, 1100, 14700, 31500, 1900, K.TEAL, 90)
    para(d, p, 1400, 14800, 31000, 1700,
         "396-397 O_EXCL이면 -EEXIST — O_CREAT 없이도(0.11 특이 동작) · 400-404 디렉터리를 쓰기로 열거나 "
         "permission 실패 → -EPERM · 406-407 O_TRUNC → truncate", 14, K.TEAL, True)

    # 16 비교: 나머지 open 플래그
    p = d.slide("비교: 나머지 open 플래그 (범위: fcntl.h:11-17 전부)", K.S_CMP,
                "include/fcntl.h:6-17 · fs/namei.c · fs/file_dev.c · fs/fcntl.c:67-68 — '정의되었다'와 '검사된다'는 다르다")
    grid(d, p, 1100, 4200, [7000, 3300, 9600, 11600], [
        ["플래그 (값)", "판정", "검사·동작 위치", "비고"],
        ["O_CREAT (00100)", "커널이 검사", "open_namei namei.c:362, 370-390", "없으면 new_inode·add_entry로 생성"],
        ["O_EXCL (00200)", "커널이 검사", "namei.c:396-397", "있으면 -EEXIST — O_CREAT 없이도"],
        ["O_NOCTTY (00400)", "무시", "참조 코드 없음 (fcntl.h:6 주석)", "tty 등록(open.c:165)은 플래그와 무관"],
        ["O_TRUNC (01000)", "커널이 검사", "namei.c:346-347, 406-407", "접근 모드 없으면 O_WRONLY 강제"],
        ["O_APPEND (02000)", "커널이 검사", "file_write file_dev.c:60-61, 85 · fcntl.c:67-68", "쓰기 위치 = i_size, f_pos 갱신 안 함(34장)"],
        ["O_NONBLOCK = O_NDELAY (04000)", "저장만", "fcntl.c:67-68 (F_SETFL)", "어디서도 검사 안 함 — '비차단 지원'이라 말하지 않는다"],
    ], row_h=[800] + [1450] * 6, size=13)
    d.banner(p, "open 플래그 읽는 법 — 값(fcntl.h) → 검사 위치 → 판정(검사함 / 저장만 / 무시)")

    # 17 시연 환경
    p = d.slide("시연 환경 — lab/ QEMU i386 + GDB, fdump 명령", K.S_DEMO,
                "lab/System.map: sys_open·sys_lseek·dupfd·sys_dup2·file_table (_ 접두 없음) · lab/fs/open.c는 163행 중괄호 추가 → src 184 = lab 185")
    pane(d, p, 1100, 4200, 15400, 10300, "셸 · GDB 준비",
         "$ cd lab && make debug     # QEMU -s -S\n"
         "$ gdb tools/system\n"
         "(gdb) target remote :1234\n"
         "(gdb) source fdump.gdb\n"
         "(gdb) c                    # 셸 프롬프트까지\n\n"
         "# 줄 중단점은 먼저 확인\n"
         "(gdb) list sys_open\n"
         "#  src open.c:184 return (fd)\n"
         "#  = lab open.c:185", 12)
    pane(d, p, 17100, 4200, 15500, 10300, "fdump — file_table 사용 중 칸 출력 (.gdbinit)",
         "define fdump\n"
         "  set $i = 0\n"
         "  while $i < 64\n"
         "    if file_table[$i].f_count\n"
         "      printf \"slot %2d cnt=%d pos=%d ino=%d\",\\\n"
         "        $i, file_table[$i].f_count,\\\n"
         "        file_table[$i].f_pos,\\\n"
         "        file_table[$i].f_inode->i_num\n"
         "      printf \" mode=%o flags=%o\\n\",\\\n"
         "        file_table[$i].f_mode,\\\n"
         "        file_table[$i].f_flags\n"
         "    end\n"
         "    set $i = $i + 1\n"
         "  end\nend", 12)
    d.banner(p, "예제 fdshare·redir는 수업용 lab 추가 프로그램 — 게스트 gcc 빌드, 안 되면 호스트 빌드 후 이미지 복사",
             size=16)

    # 18 시연 A 계획
    p = d.slide("시연 A 계획: sys_open과 fd 슬롯", K.S_DEMO,
                "fs/open.c:138-185 — 중단점 sys_open, open.c:185(lab) · 게스트에서 cat /etc/rc")
    pane(d, p, 1100, 4200, 17000, 10300, "GDB — 시연 A 명령",
         "(gdb) b sys_open\n"
         "(gdb) b open.c:185        # lab 줄 (src 184)\n"
         "(gdb) c                   # 게스트: cat /etc/rc\n"
         "(gdb) p/o flag            # 0 = O_RDONLY\n"
         "(gdb) p current->filp[0]\n"
         "(gdb) p current->filp[1]\n"
         "(gdb) p current->filp[2]\n"
         "(gdb) c                   # 185행 도착\n"
         "(gdb) p fd\n"
         "(gdb) p f - file_table    # 슬롯 번호\n"
         "(gdb) p *f\n"
         "(gdb) p/o f->f_mode", 13)
    para(d, p, 18800, 4200, 13800, 10300,
         "관찰 대상\n\n"
         "· filp[0] == filp[1] == filp[2] — init의 dup(0) 두 번으로 같은 tty 칸(37장)\n\n"
         "· fd = 3 — 0·1·2가 차 있으므로 가장 작은 빈 번호\n\n"
         "· *f: f_count = 1, f_pos = 0, f_flags = 0\n\n"
         "· f_mode = 0100644 같은 i_mode 값 — 접근 모드가 아니다(14장)\n\n"
         "주의: 셸 구현에 따라 다른 open이 먼저 걸릴 수 있다 → flag와 f_inode->i_num으로 구분", 14)
    d.banner(p, "예측 — fd 3 · f_count 1 · f_pos 0 · f_mode = i_mode")

    # 19 시연 A 캡처
    p = d.slide("시연 A 캡처: sys_open이 고른 fd와 칸", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 원본 미수정 · 캡처 날짜 미정 — 실측 아님: 주소·슬롯·inode 번호는 실행·이미지마다 다름")
    expected(d, p, 1100, 4200, 20500, 10300,
             "(gdb) c\n"
             "Breakpoint 1, sys_open (filename=..., flag=0, mode=...)\n"
             "(gdb) p/o flag\n$1 = 0\n"
             "(gdb) p current->filp[0]\n$2 = (struct file *) 0x... <file_table>\n"
             "(gdb) p current->filp[1] == current->filp[0]\n$3 = 1\n"
             "(gdb) c\n"
             "Breakpoint 2, sys_open (...) at open.c:185\n"
             "(gdb) p fd\n$4 = 3\n"
             "(gdb) p f - file_table\n$5 = 5          # 예시\n"
             "(gdb) p *f\n"
             "$6 = {f_mode = 33188, f_flags = 0, f_count = 1,\n"
             "      f_inode = 0x..., f_pos = 0}\n"
             "(gdb) p/o f->f_mode\n$7 = 0100644", "19-a-sys-open.png")
    para(d, p, 22300, 4200, 10300, 10300,
         "읽는 법\n\n"
         "· $3 = 1 — fd 0과 1이 같은 칸: 칸 공유는 fork만의 일이 아니다(dup)\n\n"
         "· $4 = 3 — 145-147행 규칙\n\n"
         "· 33188 = 0100644 — 일반 파일·0644. f_mode는 i_mode 사본(179)\n\n"
         "· 슬롯 번호($5)는 예시 — 증감만 단정한다\n\n"
         "실행 실패 시 사전 캡처(기존 기록)로 대체", 14)

    # 20 sys_close
    p = d.slide("코드: sys_close", K.S_CODE,
                "fs/open.c:192-208 — 비트 먼저 지움 · 빈 fd는 -EINVAL · --f_count가 0일 때만 iput")
    cpanel(d, p, "src/fs/open.c", 192, 208, 1100, 4200, 17500, 10300, "sys_close")
    para(d, p, 19300, 4200, 13300, 10300,
         "196-197  fd ≥ NR_OPEN → -EINVAL\n\n"
         "198  close_on_exec 비트를 먼저 지운다 — fd가 비어 있어도\n\n"
         "199-200  빈 fd → -EINVAL (POSIX의 -EBADF 아님)\n\n"
         "201  filp[fd] = NULL — 이 프로세스의 연결만 끊는다\n\n"
         "202-203  f_count가 이미 0 → panic\n\n"
         "204-205  --f_count ≠ 0 → return 0: 다른 fd·프로세스가 아직 쓰는 중\n\n"
         "206  0이 되면 iput(f_inode) · f_inode·f_pos는 지우지 않고 남는다", 13)
    d.banner(p, "close는 '파일을 닫는다'가 아니라 '참조 하나를 놓는다' — 닫힘은 마지막 참조에서만")

    # 21 dupfd, dup, dup2
    p = d.slide("코드: dupfd, dup, dup2", K.S_CODE,
                "fs/fcntl.c:18-45 — 20-21 -EBADF · 22-23 arg≥20 -EINVAL · 24-28 arg부터 가장 작은 빈 fd · 29-30 -EMFILE · 31 비트 지움 · 32 같은 칸 f_count++")
    cpanel(d, p, "src/fs/fcntl.c", 18, 34, 1100, 4200, 16600, 10300, "dupfd")
    cpanel(d, p, "src/fs/fcntl.c", 36, 45, 18300, 4200, 14300, 6400, "sys_dup2 · sys_dup")
    d.outline(p, 18300, 10900, 14300, 3600, K.TEAL, 100)
    para(d, p, 18600, 11050, 13800, 3300,
         "dup2(3,3) — 38행 sys_close(3)이 먼저 fd 3을 닫고, dupfd(3,3)은 빈 filp[3]을 보고 -EBADF. "
         "oldfd가 잘못돼도 newfd는 이미 닫혔다.", 13, K.TEAL, True)
    d.banner(p, "dup = dupfd(fd, 0) · dup2 = close(newfd) + dupfd(oldfd, newfd) — 둘 다 칸 공유")

    # 22 sys_fcntl
    p = d.slide("코드: sys_fcntl", K.S_CODE,
                "fs/fcntl.c:47-75 · include/fcntl.h:23-33 — 헤더 주석은 코드와 뒤바뀌어 있다: 주석보다 코드")
    cpanel(d, p, "src/fs/fcntl.c", 47, 63, 1100, 4200, 16000, 10300, "공통 검사 · DUPFD · GETFD · SETFD")
    cpanel(d, p, "src/fs/fcntl.c", 64, 73, 17700, 4200, 14900, 6300, "GETFL · SETFL · 잠금 · default")
    pane(d, p, 17700, 10700, 14900, 3800, "src/include/fcntl.h:24-26, 33 — 주석 포함 원문",
         "#define F_GETFD  1  /* get f_flags */\n"
         "#define F_SETFD  2  /* set f_flags */\n"
         "#define F_GETFL  3  /* more flags (cloexec) */\n"
         "#define FD_CLOEXEC 1 /* for F_[GET|SET]FL */", 12)
    d.banner(p, "F_GETFD/F_SETFD는 close_on_exec 비트, F_GETFL/F_SETFL은 f_flags — 주석이 말하는 것과 반대")

    # 23 비교: fcntl 명령
    p = d.slide("비교: fcntl 명령 (범위: cmd 0-7 + default 전부)", K.S_CMP,
                "fs/fcntl.c:51-74 · include/fcntl.h:23-30 — 잠금 3종은 리터럴 -1 (래퍼를 거치면 errno=1은 코드 추론)")
    grid(d, p, 1100, 4200, [6400, 8200, 5400, 4200, 7300], [
        ["cmd (값)", "동작 · fcntl.c 줄", "대상", "반환값", "fork·dup 뒤 상대에게"],
        ["F_DUPFD (0)", "dupfd(fd, arg) · 55", "새 fd ≥ arg", "새 fd", "— (새 fd)"],
        ["F_GETFD (1)", "(close_on_exec>>fd)&1 · 57", "fd별 비트", "0 / 1", "안 보임 — fd별"],
        ["F_SETFD (2)", "arg&1로 설정·해제 · 59-63", "fd별 비트", "0", "안 보임 — fd별"],
        ["F_GETFL (3)", "return f_flags · 65", "공유 f_flags", "open 때 flag", "보임 — 같은 칸"],
        ["F_SETFL (4)", "APPEND·NONBLOCK만 · 67-68", "공유 f_flags", "0", "보임 — 같은 칸"],
        ["F_GETLK (5)", "구현 없음 · 70-71", "—", "-1", "—"],
        ["F_SETLK(6) · F_SETLKW(7)", "구현 없음 · 70-71", "—", "-1", "—"],
        ["그 외", "default · 72-73", "—", "-1", "—"],
    ], row_h=[800] + [1150] * 8, size=13)
    d.banner(p, "fd별 상태는 close_on_exec 비트 하나뿐 — 나머지는 모두 공유 칸(struct file)의 것")

    # 24 close_on_exec 일생
    p = d.slide("close_on_exec: 비트 하나의 일생", K.S_CODE,
                "fs/open.c:150, 198 · fs/fcntl.c:31, 58-63 · fs/exec.c:318-327 · kernel/fork.c:81 — exec 실패면 fd는 닫히지 않는다")
    cpanel(d, p, "src/fs/exec.c", 318, 327, 1100, 4200, 15000, 6300, "돌아올 수 없는 지점 이후")
    grid(d, p, 16700, 4200, [4600, 4300, 7000], [
        ["곳", "소스", "비트에 하는 일"],
        ["sys_open", "open.c:150", "해제 — 새 fd"],
        ["sys_close", "open.c:198", "해제 — 닫기 전에"],
        ["dupfd", "fcntl.c:31", "해제 — 새 fd"],
        ["fcntl F_SETFD", "fcntl.c:58-63", "설정 또는 해제"],
        ["do_execve", "exec.c:324-327", "적용 — sys_close 후 전체 0"],
        ["copy_process", "fork.c:81", "*p = *current — 그대로 복사"],
    ], row_h=880, size=13)
    para(d, p, 1100, 10800, 15000, 3700,
         "318행 \"point of no return\" 이후에만 비트가 적용된다. 그 앞에서 exec가 실패하면 fd는 그대로다. "
         "적용 뒤 327행이 마스크를 통째로 0으로 — 새 프로그램은 깨끗한 비트로 출발한다.", 14)
    para(d, p, 16700, 10600, 15900, 3900,
         "sys_pipe(pipe.c:87-91)는 비트를 지우지 않지만, 빈 fd의 비트는 close(198)·exec(327)가 "
         "이미 0으로 만들어 둔다(코드 추론).", 13, K.MUTED)
    d.banner(p, "다섯 곳 — 해제 3 · 설정/해제 1 · 적용 1, 그리고 fork는 마스크를 그대로 물려준다")

    # 25 fork/exit
    p = d.slide("코드: fork의 filp 복사와 exit의 close", K.S_CODE,
                "kernel/fork.c:81, 120-128 · kernel/exit.c:115-123 — 07·11회차 슬라이드의 같은 줄 재인용")
    cpanel(d, p, "src/kernel/fork.c", 120, 128, 1100, 4200, 15400, 6200, "copy_process")
    cpanel(d, p, "src/kernel/exit.c", 115, 123, 17200, 4200, 15400, 6200, "do_exit")
    para(d, p, 1100, 10650, 15400, 3800,
         "81  *p = *current — task_struct 통째 복사: filp[] 포인터 20개와 close_on_exec가 그대로.\n"
         "120-122 각 칸 f_count++ (칸은 새로 만들지 않는다)\n"
         "123-128 pwd·root·executable 의 i_count++", 13)
    para(d, p, 17200, 10650, 15400, 3800,
         "115-117 열린 fd 전부 sys_close — 공유 칸이면 f_count만 −1\n"
         "118-123 pwd·root·executable iput 세 번\n\n"
         "(가)에서 자식이 끝나면 /etc/rc 칸은 cnt 2 → 1, f_pos는 그대로 남는다.", 13)
    d.banner(p, "fork = 포인터 복사 + f_count++ · exit = 전부 sys_close — 칸과 위치는 살아남는다")

    # 26 비교: 새 fd 경로
    p = d.slide("비교: 새 fd를 만드는 경로 (범위: 커널 경로 전부)", K.S_CMP,
                "fs/open.c:138-190 · fs/fcntl.c:18-45 · fs/pipe.c:71-111 · kernel/fork.c:81, 120-122 — pipe 행은 16회차")
    grid(d, p, 1100, 4200, [6200, 4600, 6300, 4800, 5200, 4400], [
        ["경로", "칸", "fd 번호 규칙", "f_pos", "새 fd 비트", "f_count"],
        ["sys_open (+sys_creat)", "새 칸 1개", "가장 작은 빈 번호 (145-147)", "0 · 독립", "0 (150)", "새 칸 = 1"],
        ["dupfd (dup · dup2 · F_DUPFD)", "공유", "arg 이상 가장 작은 빈 번호 (24-28)", "공유", "0 (31)", "+1 (32)"],
        ["sys_pipe", "새 칸 2개", "작은 순 2개 (87-91)", "0 · 각자", "지우지 않음 (코드 추론)", "각 1"],
        ["copy_process (fork)", "공유", "번호 그대로", "공유", "부모 비트 그대로 (81)", "칸마다 +1 (122)"],
    ], row_h=[800, 1900, 1900, 1900, 1900], size=14, mute=(3,))
    d.banner(p, "새 칸을 만드는 길은 open·pipe 둘뿐 — dup와 fork는 칸을 나눠 쓴다(위치 공유)")

    # 27 예제 1의 답 + 시연 B 계획
    p = d.slide("사용자 예제 1의 답 + 시연 B 계획", K.S_DEMO,
                "kernel/fork.c:81, 120-122 · fs/file_dev.c:32 · fs/read_write.c:40-42, 52 — 시연 B: lab/ QEMU + GDB, fdshare.c(수업용)")
    nbox(d, p, 1100, 4200, 7600, 2600, "A = 2", "(가) 같은 칸 — 자식 read 두 번이 f_pos를 0→1→2",
         K.TEAL, s1=20, s2=13)
    nbox(d, p, 9100, 4200, 7600, 2600, "B = 0", "(나) 다른 칸 — 부모 새 open은 f_pos 0",
         K.PAPER, s1=20, s2=13)
    para(d, p, 1100, 7100, 15600, 7400,
         "근거 체인 (가)\n"
         "fork.c:81 filp[3] 포인터 복사 → 120-122 칸의 f_count 2 → 자식 sys_read → file_read가 "
         "filp->f_pos += chars (file_dev.c:32) → 부모 lseek(fd,0,SEEK_CUR)는 같은 칸의 f_pos를 돌려줌 "
         "(read_write.c:40-42, 52).\n\n"
         "(나) 자식의 open은 fd 4 — fd 3은 (가)에서 열린 채 상속됐으므로 가장 작은 빈 번호는 4. "
         "부모의 fd3 변수도 fd 4. 칸은 서로 다르고 inode는 같다(i_count 2).", 14)
    pane(d, p, 17400, 4200, 15200, 10300, "GDB — 시연 B 명령",
         "(gdb) b sys_read if fd>=3\n"
         "(gdb) b sys_lseek\n"
         "(gdb) c              # 게스트: ./fdshare\n"
         "# 정지마다\n"
         "(gdb) p current->pid\n"
         "(gdb) p current->filp[fd] - file_table\n"
         "(gdb) fdump\n\n"
         "# 조건 중단점이 느리면\n"
         "(gdb) b file_read\n"
         "(gdb) p filp - file_table\n"
         "(gdb) p filp->f_pos", 13)
    d.banner(p, "(가)는 칸 번호가 부모·자식 같음, (나)는 다름 — 이것이 화면에서 확인할 한 가지")

    # 28 시연 B 캡처
    p = d.slide("시연 B 캡처: file_table 덤프", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 원본 미수정 · fdshare.c는 수업용 추가 프로그램 · 캡처 날짜 미정 — 슬롯·pid·ino는 예시")
    expected(d, p, 1100, 4200, 20500, 10300,
             "# (가) 자식 pid 9 — 첫 sys_read(fd=3)\n"
             "(gdb) p current->filp[fd] - file_table\n$1 = 4\n"
             "(gdb) fdump\n"
             "slot  0 cnt=6 pos=0 ino=.. mode=20600 flags=2\n"
             "slot  4 cnt=2 pos=0 ino=.. mode=100644 flags=0\n"
             "# 두 번째 sys_read → slot 4 cnt=2 pos=1\n"
             "# 부모 pid 8 — sys_lseek(fd=3, 0, 1)\n"
             "(gdb) p current->filp[fd] - file_table\n$2 = 4\n"
             "(gdb) fdump\n"
             "slot  4 cnt=1 pos=2 ino=.. mode=100644 flags=0\n"
             "# (나) 부모 sys_lseek(fd=4, 0, 1)\n"
             "(gdb) p current->filp[fd] - file_table\n$3 = 6\n"
             "slot  6 cnt=1 pos=0 ino=..   # 같은 ino\n"
             "--- 게스트 화면 ---\nA: 2\nB: 0", "28-b-fdump.png")
    para(d, p, 22300, 4200, 10300, 10300,
         "읽는 법\n\n"
         "· (가) $1 = $2 — 부모·자식 같은 칸\n\n"
         "· pos 0 → 1 → 2 — 자식 read가 공유 칸을 움직임\n\n"
         "· 부모 lseek 때 cnt=1 — 자식 do_exit의 sys_close\n\n"
         "· (나) $3 ≠ 4 — 다른 칸, 같은 ino\n\n"
         "tty 칸 cnt 절댓값은 프로세스 수에 따라 다르다. 실패 시 사전 캡처(기존 기록).", 13)

    # 29 sys_lseek
    p = d.slide("코드: sys_lseek", K.S_CODE,
                "fs/read_write.c:25-53 · include/linux/fs.h:24 — 장치 파일 자신이 아니라 inode가 놓인 장치의 major를 본다")
    cpanel(d, p, "src/fs/read_write.c", 25, 34, 1100, 4200, 15600, 6000, "검사 두 단계")
    cpanel(d, p, "src/fs/read_write.c", 35, 53, 17300, 4200, 15300, 10300, "origin 0 / 1 / 2")
    para(d, p, 1100, 10450, 15600, 4100,
         "30-32 fd·f_inode·IS_SEEKABLE(MAJOR(i_dev)) — 하나라도 거짓이면 -EBADF\n"
         "33-34 i_pipe → -ESPIPE\n"
         "37·41·45 결과가 음수면 -EINVAL · 49-50 origin 3 이상 -EINVAL\n"
         "52 반환값 = 새 f_pos · i_size를 넘어도 허용 → 그 뒤 write가 구멍(14회차)", 13)
    d.banner(p, "lseek은 디스크를 건드리지 않는다 — 공유 칸의 f_pos 숫자 하나를 바꿀 뿐")

    # 30 비교: lseek 결과
    p = d.slide("비교: lseek 결과 (범위: 검사 분기 전부 × 파일 종류)", K.S_CMP,
                "fs/read_write.c:30-52 · fs/inode.c:223, 234 · fs/char_dev.c:21-25 · include/linux/fs.h:24")
    grid(d, p, 1100, 4200, [7800, 5400, 18300], [
        ["경우", "결과", "이유 (소스)"],
        ["잘못된 fd · f_inode 없음", "-EBADF", "read_write.c:30-32"],
        ["일반 파일·디렉터리 (루트 디스크, major 3)", "origin별 정상", "IS_SEEKABLE(3) 참 · 35-52"],
        ["블록 장치 파일 /dev/hd*", "정상 — 의미 있음", "block_read/block_write가 f_pos를 쓴다"],
        ["tty 장치 파일 /dev/tty0", "성공하나 무의미", "inode는 루트 디스크라 통과, rw_ttyx가 pos를 쓰지 않음(char_dev.c:21-25)"],
        ["pipe", "-EBADF (코드 추론)", "i_dev = 0 (inode.c:223 memset) → IS_SEEKABLE(0) 거짓 → 30-32에서 반환, 33-34의 -ESPIPE 미도달"],
        ["origin 0·1·2 결과가 음수", "-EINVAL", "37 · 41 · 45-46"],
        ["origin 3 이상", "-EINVAL", "default 49-50"],
    ], row_h=[800, 1000, 1500, 1000, 1500, 1500, 1000, 1000], size=13, hl=(5,))
    d.banner(p, "pipe에 lseek은 -ESPIPE가 아니라 -EBADF — 시연 B 환경에서 확인할 코드 추론")

    # 31 sys_read
    p = d.slide("코드: sys_read 분기", K.S_CODE,
                "fs/read_write.c:55-81 — 모든 분기가 &file->f_pos 또는 file을 넘긴다 = 위치는 열린 파일 칸의 것")
    cpanel(d, p, "src/fs/read_write.c", 55, 67, 1100, 4200, 15600, 7600, "공통 검사 · pipe")
    cpanel(d, p, "src/fs/read_write.c", 68, 81, 17300, 4200, 15300, 7600, "char · blk · dir/reg")
    para(d, p, 1100, 12000, 31500, 2600,
         "60-61 잘못된 fd → -EINVAL (-EBADF 아님) · 64 verify_area · 66-67 pipe만 f_mode&1 검사(sys_pipe가 1/2를 넣음) · "
         "68-69 S_ISCHR → rw_char(17회차) · 70-71 S_ISBLK → block_read(13회차) · 72-77 디렉터리·일반 파일: "
         "count를 i_size − f_pos로 자르고 file_read · inode->i_zone[0]은 장치 파일에서 장치 번호", 13)
    d.banner(p, "read 사다리 5갈래 — pipe · 문자 · 블록 · 디렉터리/일반 · 그 외 -EINVAL")

    # 32 sys_write
    p = d.slide("코드: sys_write와 rw_ttyx", K.S_CODE,
                "fs/read_write.c:83-103 · fs/char_dev.c:21-25 — 쓰기 사다리에는 S_ISDIR가 없다")
    cpanel(d, p, "src/fs/read_write.c", 88, 103, 1100, 4200, 18600, 10300, "sys_write 분기")
    pane(d, p, 20300, 4200, 12300, 4600, "src/fs/char_dev.c:21-25  / 긴 줄 접음",
         "21  static int rw_ttyx(int rw,unsigned minor,\n"
         "         char * buf,int count,off_t * pos)\n"
         "22  {\n"
         "23  return ((rw==READ)?tty_read(minor,buf,count):\n"
         "24          tty_write(minor,buf,count));\n"
         "25  }", 12)
    para(d, p, 20300, 9000, 12300, 5500,
         "88-89 잘못된 fd → -EINVAL\n"
         "93-94 pipe: f_mode&2 검사\n"
         "95-98 문자·블록 장치 — 읽기와 대칭\n"
         "99-100 S_ISREG만 file_write — 디렉터리 쓰기는 101-102 -EINVAL\n\n"
         "rw_ttyx는 pos 인자를 받기만 하고 tty_read/tty_write에 넘기지 않는다 — tty의 f_pos는 움직이지 않는다.", 13)
    d.banner(p, "write 사다리 4갈래 — 빠진 하나가 디렉터리 쓰기")

    # 33 비교: 파일 종류별 경로
    p = d.slide("비교: 파일 종류별 read/write 경로 (범위: sys_read의 분기 전부)", K.S_CMP,
                "fs/read_write.c:66-80, 93-102 · pipe 행은 16회차 예고(회색)")
    grid(d, p, 1100, 4200, [5200, 8600, 8200, 4000, 5500], [
        ["종류 (i_mode)", "sys_read (66-80)", "sys_write (93-102)", "f_pos 사용", "비고"],
        ["pipe (i_pipe)", "read_pipe — f_mode&1 (67)", "write_pipe — f_mode&2 (94)", "안 씀", "16회차"],
        ["문자 장치 S_ISCHR", "rw_char(READ, i_zone[0], …) 69", "rw_char(WRITE, …) 96", "tty는 안 씀", "17회차"],
        ["블록 장치 S_ISBLK", "block_read(i_zone[0], &f_pos…) 71", "block_write 98", "씀", "13회차 버퍼 캐시"],
        ["디렉터리 S_ISDIR", "file_read — count를 i_size로 73-74", "-EINVAL (사다리에 없음)", "씀", "읽기만"],
        ["일반 파일 S_ISREG", "file_read 77", "file_write 100", "씀", "오늘 본류"],
        ["그 외", "printk + -EINVAL 79-80", "printk + -EINVAL 101-102", "—", ""],
    ], row_h=1200, size=13, mute=(1,))
    d.banner(p, "f_pos를 실제로 쓰는 것은 블록 장치·디렉터리·일반 파일 — tty와 pipe는 무시한다")

    # 34 f_pos와 O_APPEND
    p = d.slide("코드: f_pos와 O_APPEND", K.S_CODE,
                "fs/file_dev.c:24-33, 56-63, 84-88 — 57-58 주석: \"append may not work when many processes are writing … madness\"")
    cpanel(d, p, "src/fs/file_dev.c", 24, 33, 1100, 4200, 15600, 6600, "file_read — f_pos 사용·갱신")
    cpanel(d, p, "src/fs/file_dev.c", 60, 63, 17300, 4200, 15300, 3600, "file_write 시작 위치")
    cpanel(d, p, "src/fs/file_dev.c", 84, 88, 17300, 8000, 15300, 3900, "끝 — O_APPEND가 아니면만")
    para(d, p, 1100, 11000, 15600, 3500,
         "25 f_pos/BLOCK_SIZE로 논리 블록 · 30-32 블록 안 오프셋, filp->f_pos += chars — 예제 1의 그 줄.", 14)
    para(d, p, 17300, 12100, 15300, 2500,
         "O_APPEND 쓰기는 pos = i_size에서 쓰고 f_pos를 갱신하지 않는다 → lseek(fd,0,SEEK_CUR)이 늘지 않는다.",
         13, K.TEAL, True)
    d.banner(p, "F_SETFL로 바꾼 O_APPEND는 같은 칸을 공유하는 모든 fd에 즉시 적용된다(f_flags 공유)")

    # 35 stat과 fstat
    p = d.slide("코드: stat과 fstat", K.S_CODE,
                "fs/stat.c:15-56 · include/sys/stat.h:6-18 — 이름으로(stat) vs fd로(fstat), 결과 형식은 같은 struct stat")
    cpanel(d, p, "src/fs/stat.c", 21, 33, 1100, 4200, 15600, 7400, "cp_stat — inode → struct stat 11필드")
    cpanel(d, p, "src/fs/stat.c", 40, 44, 17300, 4200, 15300, 4300, "sys_stat(36) 본체 — 경로")
    cpanel(d, p, "src/fs/stat.c", 52, 55, 17300, 8700, 15300, 3800, "sys_fstat(47) 본체 — fd")
    para(d, p, 17300, 12700, 15300, 1900,
         "같은 파일을 두 방법으로 보면 같은 st_ino. pipe에 fstat하면 st_size = 버퍼 페이지 주소"
         "(inode.c:234, 코드 추론, 16회차).", 12)
    para(d, p, 1100, 11800, 15600, 2800,
         "27 st_rdev = i_zone[0] — 장치 파일이면 장치 번호, 일반 파일이면 첫 데이터 블록 번호. "
         "32-33 임시 구조체를 put_fs_byte로 한 바이트씩 사용자에게.", 13)
    d.banner(p, "sys_stat = namei → cp_stat → iput (14회차) · sys_fstat = filp[fd]->f_inode → cp_stat (참조 수 변화 없음)",
             size=17)

    # 36 open.c 나머지
    p = d.slide("fs/open.c의 나머지: 이름으로 inode 속성 바꾸기", K.S_CMP,
                "fs/open.c:19-136 · kernel/sys.c:230-236 — 모두 namei 경로이고 fd를 쓰지 않는다: 'fd 쪽이 아니라 이름 쪽'")
    grid(d, p, 1100, 4200, [5800, 5000, 20700], [
        ["호출", "소스", "검사·동작"],
        ["sys_access", "open.c:47-73", "실제 uid/gid로 검사 · 그룹 일치 때도 >>= 6 (60, 원본 버그) · root는 실행 비트가 하나라도 있으면 허용(69-71)"],
        ["sys_chmod", "open.c:105-119", "소유자(euid) 또는 root · 하위 12비트만 교체"],
        ["sys_chown", "open.c:121-136", "root만"],
        ["sys_chdir · sys_chroot", "open.c:75-103", "디렉터리 확인 → 옛 pwd/root iput 후 교체 (i_count 이동)"],
        ["sys_utime", "open.c:24-41", "times 없으면 현재 시각 · 권한 검사 없음"],
        ["sys_umask", "kernel/sys.c:230-236", "mask & 0777 저장, 옛 값 반환 — sys_open:144가 사용"],
        ["sys_ustat", "open.c:19-22", "-ENOSYS (구현 없음, 05회차 13개 스텁 중 하나)"],
    ], row_h=[800, 2200, 1000, 1000, 1000, 1000, 1000, 1000], size=13)
    d.banner(p, "이름으로 inode를 찾아 속성만 바꾸고 놓는다 — 열린 파일 칸(file_table)은 생기지 않는다", size=17)

    # 37 init fd 0/1/2
    p = d.slide("init이 fd 0/1/2를 만드는 방법", K.S_CODE,
                "init/main.c:172-184, 194-200 · fs/open.c:145-147 · fs/fcntl.c:24-28 — 가장 작은 빈 번호 규칙")
    cpanel(d, p, "src/init/main.c", 172, 184, 1100, 4200, 15600, 7500, "init() — /dev/tty0 · /etc/rc")
    cpanel(d, p, "src/init/main.c", 194, 200, 17300, 4200, 15300, 4700, "로그인 셸 자식")
    fdcol(d, p, 17300, 9200, "173-175 직후", [("fd0 tty", "T"), ("fd1 tty", "T"), ("fd2 tty", "T")],
          w=4200, sub="칸 하나 f_count = 3")
    fdcol(d, p, 22300, 9200, "180-181 첫 자식", [("fd0 /etc/rc", "O"), ("fd1 tty", "T"), ("fd2 tty", "T")],
          w=4600, sub="close(0) 뒤 open → 0")
    para(d, p, 1100, 11900, 15600, 2700,
         "173 open(\"/dev/tty0\") → 빈 표라 fd 0 · 174-175 dup(0) 두 번 → fd 1, 2 (같은 칸).\n"
         "180-181 close(0) 뒤 open(\"/etc/rc\") → 가장 작은 빈 번호 0 → rc가 셸의 표준 입력.\n"
         "195-199 close 세 번 + setsid(18회차) 후 같은 세 줄.", 13)
    d.banner(p, "\"가장 작은 빈 번호\" 규칙(open.c:145-147, fcntl.c:24-28)만으로 표준 입력을 바꿨다", size=17)

    # 38 사용자 예제 2
    p = d.slide("사용자 예제 2: dup2로 `> out` 만들기", K.S_CODE,
                "redir.c — 수업용 lab 추가 프로그램(원본 src 아님) · /bin/echo 경로는 lab 이미지에서 확인(§11)")
    pane(d, p, 1100, 4200, 19000, 10300, "redir.c — 수업용 lab 추가 프로그램 (원본 src 아님)",
         "#include <fcntl.h>\n#include <unistd.h>\n#include <sys/wait.h>\n"
         "char *av[] = { \"echo\", \"hi\", 0 }, *ev[] = { 0 };\n"
         "int main(void)\n{\n"
         "    int fd, st;\n"
         "    fd = open(\"/tmp/out\", O_WRONLY|O_CREAT|O_TRUNC, 0644);\n"
         "    if (!fork()) {\n"
         "        dup2(fd, 1);       /* fd 1 → out 칸 */\n"
         "        close(fd);         /* fd 3 정리 */\n"
         "        execve(\"/bin/echo\", av, ev);\n"
         "        _exit(127);\n"
         "    }\n"
         "    close(fd);\n"
         "    wait(&st);\n"
         "    return 0;\n}\n"
         "$ ./redir ; cat /tmp/out\nhi", 12)
    para(d, p, 20800, 4200, 11800, 7000,
         "변형 1 — dup2 대신\nclose(1); dup(fd);\n가장 작은 빈 번호가 1이므로 같은 결과.\n\n"
         "변형 2 — fcntl(fd, F_SETFD, 1)을 fork 전에 넣으면 close(fd)를 빼도 exec 뒤 fd 3이 사라진다"
         "(exec.c:324-326).", 14)
    d.outline(p, 20800, 11400, 11800, 3100, K.TEAL, 90)
    para(d, p, 21100, 11550, 11200, 2800,
         "16회차 예고 — `ls / | cnt`는 여기서 open 대신 pipe를 쓰는 것뿐이다. echo는 fd 1이 무엇인지 모른다.",
         14, K.TEAL, True)

    # 39 상태도: 리다이렉션 fd 표
    p = d.slide("상태 변화도: 리다이렉션 중 자식의 fd 표", K.S_STATE,
                "fs/fcntl.c:38, 32 · fs/open.c:204 · fs/exec.c:324-327 · kernel/exit.c:115-117 — T = tty 칸, O = /tmp/out 칸")
    snaps = [("① fork 직후", [("0 T", "T"), ("1 T", "T"), ("2 T", "T"), ("3 O", "O")], "O cnt 2"),
             ("② sys_close(1)", [("0 T", "T"), ("1 —", "-"), ("2 T", "T"), ("3 O", "O")], "T −1"),
             ("③ dupfd(3,1)", [("0 T", "T"), ("1 O", "O"), ("2 T", "T"), ("3 O", "O")], "O cnt 3"),
             ("④ close(3)", [("0 T", "T"), ("1 O", "O"), ("2 T", "T"), ("3 —", "-")], "O cnt 2"),
             ("⑤ execve", [("0 T", "T"), ("1 O", "O"), ("2 T", "T"), ("3 —", "-")], "비트 없음 → 표 유지")]
    for i, (lab, cells, sub) in enumerate(snaps):
        x = 1100 + i * 6400
        fdcol(d, p, x, 4100, lab, cells, w=5000, cell_h=560, sub=sub)
        if i < 4:
            glyph(d, p, x + 5150, 5700, "→", 20, K.ORANGE, w=1000)
    grid(d, p, 1100, 9200, [4300, 8800, 9000, 9400], [
        ["전환", "원인 (소스:줄)", "바뀌는 데이터", "유지 조건"],
        ["①→②", "sys_close(1) · fcntl.c:38", "filp[1]=NULL · T −1 (open.c:204)", "검사 없이 먼저 닫음"],
        ["②→③", "dupfd(3,1) fcntl.c:31-32", "filp[1]=O · O f_count +1 · 비트 0", "가장 작은 빈 번호 ≥ 1 = 1"],
        ["③→④", "close(3) open.c:198-205", "filp[3]=NULL · O f_count −1", "O는 fd 1이 계속 붙잡음"],
        ["④→⑤→끝", "execve exec.c:324-327 · write(1) · do_exit", "O의 f_pos 증가 → 자식 종료 O=1 → 부모 close O=0 → iput",
         "fd 1이 바뀌어도 echo는 모름 · f_pos는 O의 것 하나"],
    ], row_h=[800, 1000, 1000, 1000, 1500], size=12)

    # 40 시연 C 계획
    p = d.slide("시연 C 계획: dup2 리다이렉션", K.S_DEMO,
                "fs/fcntl.c:18-45 · fs/open.c:192-208 — 중단점 sys_dup2, dupfd, sys_close · 게스트 ./redir (또는 echo hi > /tmp/out)")
    pane(d, p, 1100, 4200, 17000, 10300, "GDB — 시연 C 명령",
         "(gdb) b sys_dup2\n"
         "(gdb) b dupfd\n"
         "(gdb) c                 # 게스트: ./redir\n"
         "(gdb) p oldfd\n(gdb) p newfd\n"
         "(gdb) p current->filp[1] - file_table\n"
         "(gdb) fdump\n"
         "(gdb) c                 # dupfd 정지\n"
         "(gdb) finish\n"
         "(gdb) p current->filp[1] - file_table\n"
         "(gdb) p current->filp[1] == current->filp[3]\n"
         "(gdb) fdump\n"
         "(gdb) b sys_close\n(gdb) c ; fdump   # close(3) 뒤", 13)
    para(d, p, 18800, 4200, 13800, 10300,
         "관찰 대상\n\n"
         "· filp[1]의 칸 번호가 tty 칸 → /tmp/out 칸으로 바뀜\n\n"
         "· /tmp/out 칸 cnt 2 → 3 → 2, tty 칸 cnt −1\n\n"
         "· 게스트 화면: 콘솔에 출력 없음, cat /tmp/out → hi\n\n"
         "게스트 셸의 >가 dup2 대신 fcntl(F_DUPFD)나 close+dup를 쓰더라도 b dupfd 하나로 세 경로를 모두 잡는다"
         "(셋 다 dupfd를 지남).", 14)
    d.banner(p, "예측 — dupfd 반환 직후 filp[1] == filp[3]")

    # 41 시연 C 캡처
    p = d.slide("시연 C 캡처: filp[1]이 바뀌는 순간", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 원본 미수정 · redir.c는 수업용 추가 프로그램 · 캡처 날짜 미정 — 슬롯 번호는 예시")
    expected(d, p, 1100, 4200, 20500, 10300,
             "Breakpoint 1, sys_dup2 (oldfd=3, newfd=1)\n"
             "(gdb) p current->filp[1] - file_table\n$1 = 0          # tty 칸 (예시)\n"
             "(gdb) fdump\n"
             "slot  0 cnt=7 pos=0 ino=.. mode=20600 flags=2\n"
             "slot  5 cnt=2 pos=0 ino=.. mode=100644 flags=1101\n"
             "Breakpoint 2, dupfd (fd=3, arg=1)\n"
             "(gdb) finish\nValue returned is $2 = 1\n"
             "(gdb) p current->filp[1] == current->filp[3]\n$3 = 1\n"
             "(gdb) fdump\n"
             "slot  0 cnt=6 ...                 # tty −1\n"
             "slot  5 cnt=3 pos=0 ...           # out +1\n"
             "# close(3) 뒤: slot 5 cnt=2\n"
             "--- 게스트 화면 ---\n$ ./redir\n$ cat /tmp/out\nhi", "41-c-dup2.png")
    para(d, p, 22300, 4200, 10300, 10300,
         "읽는 법\n\n"
         "· $1 → $3: fd 1의 칸이 바뀌었다\n\n"
         "· flags=1101 (8진) = O_WRONLY|O_CREAT|O_TRUNC — open 때 flag 그대로(F_GETFL 값)\n\n"
         "· 콘솔에는 아무것도 안 나오고 파일에 hi\n\n"
         "실패 시 사전 캡처(기존 기록)로 대체", 14)

    # 42 관찰 vs 추론
    p = d.slide("관찰 vs 추론 — 오늘 시연의 경계", K.S_DEMO,
                "00-common §7 — 현재 캡처 미확보: 19·28·41장은 '예상 출력 — 실측 아님' 패널. 실측 후 이 표의 왼쪽만 채운다")
    grid(d, p, 1100, 4200, [15750, 15750], [
        ["시연에서 관찰할 것 (GDB·게스트 화면)", "코드에서 추론한 것 (오늘 시연 범위 밖)"],
        ["fd 3 선택 · filp[0..2] 같은 칸 (A)", "pipe에 lseek → -EBADF (-ESPIPE 미도달)"],
        ["fork 뒤 같은 칸 번호 · pos 0→1→2 · A: 2 / B: 0 (B)", "O_RDONLY로 연 일반 파일의 write를 다시 막는 줄이 없음"],
        ["filp[1] 칸 교체 · cnt 증감 · cat /tmp/out → hi (C)", "잠금 cmd의 -1 → 래퍼 거치면 errno=1"],
        ["f_mode = i_mode 값 (A)", "sys_pipe의 close_on_exec 비트 — 이미 0이라 무해"],
        ["슬롯·inode 번호 — 절댓값은 실행마다 다름", "O_NONBLOCK·O_NOCTTY 무동작 (참조 코드 없음)"],
    ], row_h=1350, size=14)
    d.banner(p, "증감과 같음/다름만 단정한다 — 숫자 자체는 실행 환경의 것")

    # 43–45 I/O 진행량 루프와 자격·권한 검사의 시점
    A.io_results(d)
    A.copy_loop(d)
    A.fd_permissions(d)

    # 46 질문의 답
    p = d.slide("질문의 답: fork 뒤 read 위치", K.S_ANS,
                "kernel/fork.c:81, 120-122 · fs/read_write.c:77 · fs/file_dev.c:32 — 각자 open은 칸 2개(f_pos 2개), inode 1개")
    nbox(d, p, 1100, 4400, 6200, 1600, "부모 filp[3]", None, K.PAPER, s1=15)
    nbox(d, p, 1100, 7000, 6200, 1600, "자식 filp[3]", None, K.PAPER, s1=15)
    nbox(d, p, 10000, 5300, 9800, 2600, "file_table[i]", "f_count = 2 · f_pos 하나", K.ORANGE,
         edge=K.PAPER, s1=17, s2=14)
    nbox(d, p, 23000, 5500, 9600, 2200, "inode_table[j]", "i_count = 1", K.PAPER, s1=16, s2=13)
    link(d, p, 7300, 5200, 10000, 6200, K.ORANGE, 90)
    link(d, p, 7300, 7800, 10000, 7000, K.ORANGE, 90)
    link(d, p, 19800, 6600, 23000, 6600, K.TEAL, 90)
    grid(d, p, 1100, 9200, [6500, 25000], [
        ["단계", "근거"],
        ["① 포인터 복사", "fork.c:81 *p = *current — filp[3]이 같은 칸을 가리킴"],
        ["② 칸 공유", "fork.c:120-122 f_count++ — 칸은 하나, f_pos도 하나"],
        ["③ 위치 이동", "sys_read → file_read (read_write.c:77) → filp->f_pos += chars (file_dev.c:32)"],
        ["④ 서로 보임", "다른 쪽의 read·lseek도 같은 f_pos를 읽고 쓴다 — dup·dup2도 같은 원리"],
    ], row_h=1000, size=14)
    d.banner(p, "답: fd는 복사되지만 그 fd가 가리키는 열린 파일(위치 f_pos)은 공유되기 때문이다")

    # 44 현대 커널과의 차이
    p = d.slide("현대 커널과의 차이 (짧게)", K.S_WRAP,
                "Linux 0.11 기준 vs 현대 Linux — 상세 비교는 19회차")
    grid(d, p, 1100, 4200, [6000, 12000, 13500], [
        ["항목", "Linux 0.11", "현대 커널"],
        ["fd 표", "고정 filp[20]", "동적 files_struct · fdtable"],
        ["열린 파일 표", "고정 file_table[64]", "struct file 동적 할당"],
        ["close-on-exec", "32비트 마스크 close_on_exec", "fd 비트맵 · O_CLOEXEC로 open 때 설정"],
        ["f_mode", "i_mode 사본 — read/write에서 재검사 없음", "FMODE_READ/WRITE — 매 read/write 검사"],
        ["dup2(fd,fd)", "fd를 닫고 -EBADF", "POSIX대로 fd 반환"],
        ["pipe에 lseek", "-EBADF (코드 추론)", "-ESPIPE"],
        ["O_NONBLOCK · 잠금", "저장만 · -1", "실제 동작 · F_SETLK 등 구현"],
        ["공유 f_pos 우회", "없음", "pread/pwrite"],
    ], row_h=1040, size=13)
    d.banner(p, "세 표 구조(fd → 열린 파일 → inode)는 그대로 — 바뀐 것은 크기와 검사의 엄격함")

    # 45 흔한 오해
    p = d.slide("흔한 오해", K.S_WRAP,
                "계획 §8 — 말하지 말아야 할 것 · 근거 줄은 각 행 오른쪽")
    grid(d, p, 1100, 4200, [11000, 20500], [
        ["오해", "0.11의 실제 (소스)"],
        ["\"fd는 파일이다\"", "프로세스 표의 인덱스일 뿐 — 위치는 struct file에 있다 (fs.h:121)"],
        ["\"fork하면 파일을 다시 연다\"", "칸을 공유하고 f_count만 올린다 (fork.c:120-122) · i_count는 그대로"],
        ["\"close하면 파일이 닫힌다\"", "f_count가 0이 될 때만 iput (open.c:204-206)"],
        ["\"f_mode가 읽기/쓰기 권한\"", "0.11은 i_mode 사본 (open.c:179) — 접근 모드는 open 때만 검사"],
        ["\"dup2(fd,fd)는 아무 일도 안 한다\"", "0.11에서는 fd를 닫고 -EBADF (fcntl.c:38)"],
        ["\"잘못된 fd면 -EBADF\"", "read·write·close는 -EINVAL, open이 넘치면 -EINVAL, dup은 -EMFILE"],
        ["\"append 뒤 위치는 파일 끝\"", "O_APPEND 쓰기는 f_pos를 갱신하지 않는다 (file_dev.c:85-88)"],
    ], row_h=1180, size=14)

    # 46 이해 확인
    p = d.slide("이해 확인 (정답 포함)", K.S_QUIZ,
                "4문항(계획 §6) — 근거: fork.c:81, 120-122 · fcntl.c:20-21, 38 · exec.c:324-326 · open.c:204-205 · read_write.c:30-34 · inode.c:223")
    qs = [
        ("Q1", "fd=open(\"f\",O_RDONLY) 후 fork, 자식이 read(fd,buf,10)으로 10바이트를 읽고 종료했다. "
               "부모의 lseek(fd,0,SEEK_CUR)은?",
         "정답 — 10. fork는 filp[] 포인터를 복사하고(fork.c:81) f_count만 올린다(120-122). file_read가 그 칸의 "
         "f_pos를 늘리고(file_dev.c:32) 부모의 lseek origin 1은 같은 f_pos를 돌려준다(read_write.c:40-42, 52)."),
        ("Q2", "0.11에서 dup2(3,3)을 호출하면?",
         "정답 — fd 3이 닫히고 -EBADF(사용자에게는 -1, errno 9). sys_dup2가 검사 없이 sys_close(newfd)부터 하고"
         "(fcntl.c:38) dupfd(3,3)이 빈 filp[3]을 보고 -EBADF(20-21). POSIX는 3을 반환해야 한다."),
        ("Q3", "fcntl(fd,F_SETFD,1) 후 fork, 자식만 execve했다. 자식과 부모의 fd는?",
         "정답 — 자식: close_on_exec가 그대로 복사(fork.c:81)되어 do_execve가 sys_close(exec.c:324-326). "
         "부모: 그대로 열려 있다 — 자식의 close는 공유 칸의 f_count를 2→1로 내릴 뿐(open.c:204-205)."),
        ("Q4", "pipe(p) 후 lseek(p[0],0,SEEK_CUR)의 결과는? -ESPIPE인가?",
         "정답 — 코드상 -EBADF. pipe inode는 memset으로 i_dev=0(inode.c:223) → IS_SEEKABLE(0) 거짓 → "
         "read_write.c:30-32에서 먼저 -EBADF, 33-34의 -ESPIPE에 도달하지 않는다(코드 추론)."),
    ]
    for i, (tag, q, a) in enumerate(qs):
        y = 4150 + i * 2650
        d.shape(p, 1100, y, 31500, 2550, K.INK)
        d.shape(p, 1100, y, 160, 2550, K.TEAL)
        d.text(p, 1500, y + 200, 1300, 700, tag, 18, K.TEAL, True)
        para(d, p, 3000, y + 150, 29300, 900, q, 14, K.PAPER, True, min_size=11)
        para(d, p, 3000, y + 1100, 29300, 1400, a, 12, K.MUTED, min_size=10)

    # 47 정리와 다음 회차
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "16회차 — 파이프와 리다이렉션 · 파트 F «파이프·터미널» 시작 · fs/pipe.c:71-111이 연결 고리")
    cards_sz(d, p, [
        ("오늘 정리",
         "세 표: filp[20] → file_table[64] → inode_table[32]\n\n"
         "두 카운트: f_count(fd → 칸) · i_count(칸 → inode)\n\n"
         "close_on_exec 다섯 곳: open · close · dupfd · F_SETFD · do_execve\n\n"
         "가장 작은 빈 번호 규칙 = 리다이렉션의 열쇠"),
        ("16 예고 — 파이프",
         "`ls / | cnt` 에서 ls의 출력은 어떻게 cnt의 입력이 되는가?\n\n"
         "오늘의 dup2 + fork 공유에 sys_pipe (pipe.c:71-111)를 더하면 된다.\n\n"
         "오늘 회색으로 둔 i_pipe 행과 f_mode 1/2가 주인공."),
        ("떠나기 전 확인",
         "· 예제 1의 A=2, B=0을 줄 번호로 설명할 수 있는가\n\n"
         "· 리다이렉션 fd 표 다섯 상태를 그릴 수 있는가(39장)\n\n"
         "· open·read·close·dup의 오류 번호가 POSIX와 어떻게 다른가"),
    ], y=4200, h=10200, t_size=18, b_size=14)
    d.banner(p, "fd는 번호, 위치는 열린 파일 칸 — 다음은 그 칸이 pipe일 때")


if __name__ == "__main__":
    K.run(globals())
    small = [f"{n}:{k}={sz}" for n, k, sz in SIZES
             if sz < {"code": 9, "pane": 9, "grid": 12}[k]]
    if small:
        print("작은 글자:", " ".join(small))

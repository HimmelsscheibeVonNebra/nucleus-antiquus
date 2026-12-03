#!/usr/bin/env python3
"""05회차 덱 — 시스템 프로그래밍 환경: libc 래퍼와 errno (output/05-libc-errno.pptx)

계획: materials/slide-plans/05-libc-errno.md + 00-additions.md (보강 2장 · §3 앞부분 명세 ·
§4 시각자료 · §5 캡처 · §6 이해 확인 · §8 오해 금지).
04(커널 진입 메커니즘)와 겹치지 않게 — 05는 사용자 API·오류 규약·테스트 도구.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A

SESSION = dict(
    no="05", total=49, slug="05-libc-errno",
    part_no="B", part="«실행의 길»",
    title="05. 시스템 프로그래밍 환경: libc 래퍼와 errno",
    question="내가 짠 C 프로그램의 open()은 누가 int 0x80으로 바꾸고, "
             "실패는 어떻게 errno가 되는가?",
    done=4,
    today_line="커널 진입 위에 얹힌 사용자 API — 래퍼 함수·번호·반환값·errno 규약을 연다",
    next_lines=[
        "04 → 05   04: int $0x80 진입과 iret 복귀를 봤다 → 05: 그 EAX 한 칸에 누가 번호를 싣고, 돌아온 음수를 누가 errno로 바꾸는가",
        "05 → 06   05: 시스템 콜은 결과를 들고 돌아온다 → 06: 돌아오지 못하고 기다리는 프로세스(pause·read)는 커널 안에서 무엇을 하는가 — sleep_on/schedule",
        "05 → 07·10·11·12·15·16·18   오늘의 '사용자 프로그램 먼저' 방식이 시스템 프로그래밍 축 전체의 출발점",
    ],
    road_note=("오늘은 10단계 전부를 밟는다 — 상태도(21·26) · stdio 보강(43·44) · 정답(45) · 확인(48).\n"
               "오늘부터 매 회차 짧은 사용자 프로그램(lab/userprog/, 수업용 추가분)을 먼저 보고 "
               "그 호출이 src/ 어디에 도착하는지 내려간다."),
    STRUCT=dict(
        teal=["entry", "main", "lib"],
        today=[("include/unistd.h", "_syscallN · __NR_*"),
               ("include/errno.h", "오류 번호표"),
               ("lib/open.c", "손으로 쓴 래퍼"),
               ("fs/open.c", "sys_open 실패 경로")],
        flow="open() → EAX=5 → int 0x80 → sys_open → -ENOENT → errno=2",
        up="↑ EAX=-2 → 래퍼가 errno로",
        user="사용자 프로그램 05-errno · 게스트 libc · init(lib/lib.a)",
    ),
)

CHECKS = dict(
    captions={
        9: "src/include/unistd.h:58-62",
        10: "src/include/errno.h:17-24",
        11: "src/lib/errno.c:7-7",
        12: "src/include/linux/sys.h:74-78",
        13: "src/include/unistd.h:133-144",
        14: "src/include/unistd.h:172-183",
        15: "src/lib/close.c:7-10",
        17: "src/lib/open.c:11-25",
        18: "src/lib/_exit.c:10-13",
        19: "src/lib/close.c:7-10",
        20: "src/kernel/system_call.s:94-95",
        22: "src/fs/open.c:150-161",
        23: "src/fs/namei.c:360-365",
        26: "src/init/main.c:172-175",
        27: "src/Makefile:54-61",
        31: "src/kernel/sys.c:41-44",
    },
    required=[
        "__LIBRARY__", "_syscall0", "_syscall1", "_syscall2", "_syscall3",
        "__NR_open", "errno = -__res", "extern int errno", "int errno;",
        "STDERR_FILENO", "-ENOSYS", "-ENOENT", "-EINVAL", "-ERROR", "bad_sys_call",
        "nr_system_calls = 72", "nr_system_calls = 74", "sys_ustat", "sys_rename",
        "open_namei", "NR_OPEN", "NR_FILE", "dupfd", "va_arg", "lib.a", "_exit",
        "perror", "lab/userprog", "EPERM", "ZMAGIC", "sys_call_table", "72",
        "f_count", "filp", "minix", "-4095", "fflush", "setbuf", "BA",
    ],
    prereq=[
        ("__LIBRARY__", "src/include/unistd.h:133-144"),
        ("errno", "src/lib/open.c:11-25"),
        ("sys_call_table", "src/kernel/system_call.s:94-95"),
        ("_syscall1", "src/lib/close.c:7-10"),
    ],
    structure_nodes=["system_call.s", "unistd.h", "errno.h", "lib/", "sys.h"],
    capture_slides=[37, 39, 41],
)


# ── 로컬 도우미 (deckkit 불변 — 04 스크립트와 같은 꼴) ─────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width 안에서 줄바꿈 — ASCII 단어 중간에서는 끊지 않는다."""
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
    d.text(p, x, y, w, h, wrap_kr(text, w * 0.97, size), size, color, bold)


MONO_W = 21.5   # DejaVu Sans Mono 한 글자 폭 (1/100 mm per pt)


def pane(d, p, x, y, w, h, caption, body, size=12, cap=K.TEAL):
    d.shape(p, x, y, w, h, 0x071A24)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, body, size, K.PAPER, mono=True)


def mono_width(line, size):
    return sum(size * 35.3 if ord(c) >= 0x2E80 else size * MONO_W for c in line)


def auto_pane(d, p, x, y, w, h, caption, text, start=13, cap=K.TEAL):
    lines = text.split("\n")

    def fits(s):
        return (1150 + len(lines) * s * 48 <= h - 300
                and max((mono_width(l, s) for l in lines), default=0) <= w - 800)
    size = start
    while size > 8 and not fits(size):
        size -= 1
    pane(d, p, x, y, w, h, caption, text, size, cap)


def c_lines(d, path, start, end, size):
    """deckkit.Deck.code_lines 와 같되 C·헤더·Makefile 에서는 '!' 를 주석으로 보지 않는다.

    deckkit 은 as86 주석 '!' 을 모든 파일에서 잘라 C 의 부정 연산자(if (!x))가
    사라진다 — deckkit 은 고치지 않고(수정 금지) 이 덱에서만 우회한다."""
    if path.endswith(".s"):
        return d.code_lines(path, start, end, size)
    lines = (K.ROOT / path).read_text().splitlines()
    limit = min(76, 18000 // int(size * 27.5))
    shown = []
    for i in range(start, end + 1):
        line = lines[i - 1].expandtabs(4)
        for marker in ("/*", "//"):
            line = line.split(marker, 1)[0]
        if line.lstrip().startswith("*"):
            line = ""
        entry = f"{i:3}  {line}".rstrip()
        if len(entry) > limit:
            entry = entry[:limit - 2].rstrip() + " …"
        shown.append(entry)
    return shown


def code_panel(d, p, path, start, end, x, y, w, h, size, extra=""):
    """deckkit.Deck.code_panel 과 같은 모양·캡션 — 줄 읽기만 c_lines."""
    shown = c_lines(d, path, start, end, size)
    d.shape(p, x, y, w, h, 0x071A24)
    caption = f"{path}:{start}-{end}  / 인라인 주석 생략"
    if extra:
        caption += f"  ·  {extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, "\n".join(shown), size, K.PAPER, mono=True)


def code(d, p, path, start, end, x, y, w, h, extra="", top=14, allow_trunc=False):
    """code_panel — 패널 폭·높이에 맞춰 글자 크기를 고른다 (줄바꿈·넘침 방지)."""
    size = top
    while size > 8:
        lines = c_lines(d, path, start, end, size)
        widest = max((mono_width(l, size) for l in lines), default=0)
        cut = (not allow_trunc) and any(l.endswith(" …") for l in lines)
        if widest <= w - 800 and 1450 + len(lines) * size * 48 <= h and not cut:
            break
        size -= 1
    code_panel(d, p, path, start, end, x, y, w, h, size, extra)


def mtable(d, p, x, y, widths, rows, row_h=1200, size=15):
    """d.table 과 같은 모양 — 여러 줄 칸은 가장 긴 줄 기준으로 글자 크기를 맞춘다.

    deckkit.table 은 칸 문자열 전체 길이로 fit_size 를 계산해 여러 줄 칸이
    지나치게 작아진다. 칸마다 줄 수에 맞춰 세로 가운데 정렬한다."""
    for r, row in enumerate(rows):
        head = r == 0
        fill = K.TEAL if head else (0x183340 if r % 2 else 0x142E3A)
        cx = x
        for c, cell in enumerate(row):
            d.shape(p, cx, y + r * row_h, widths[c], row_h, fill)
            lines = cell.split("\n")
            csize = min(K.fit_size(l, size, widths[c] - 560, min_size=10) for l in lines)
            th = int(len(lines) * csize * 42)
            d.text(p, cx + 280, y + r * row_h + max(80, (row_h - th) // 2),
                   widths[c] - 560, max(th, 600), cell, csize,
                   K.INK if head else K.PAPER, head)
            cx += widths[c]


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
        s2v = min((K.fit_size(t, s2, w - 500, min_size=9) for t in l2.split("\n")),
                  default=s2)
        d.text(p, x + 250, ty + 820, w - 500, h - (ty - y) - 900, l2, s2v, c2v)


def cards_sz(d, p, cards, y, h, t_size=17, b_size=14):
    gap, total = 600, 31500
    width = (total - gap * (len(cards) - 1)) // len(cards)
    for i, (title, body) in enumerate(cards):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL)
        tsize = min((K.fit_size(line, t_size, width - 1100, min_size=10)
                     for line in title.split("\n")), default=t_size)
        d.text(p, x + 550, y + 650, width - 1100, 1700, title, tsize, K.INK, True)
        d.text(p, x + 550, y + 2500, width - 1100, h - 2700,
               wrap_kr(body, (width - 1100) * 0.97, b_size), b_size, K.INK)


def arrow(d, p, x, y, glyph, size=24, color=K.TEAL, w=1400, h=900):
    d.text(p, x, y, w, h, glyph, size, color, True)


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 320, w - 500, 500, tag, 15, tag_color, True)
    para(d, p, x + 250, y + 950, w - 500, h - 1150, body, size, K.PAPER)


LAB_NOTE = "수업용 lab 추가 프로그램(원본 src 아님) · 제안 경로 lab/userprog/"

ERRNO_C = (
    "#include <stdio.h>\n"
    "#include <errno.h>\n"
    "#include <fcntl.h>\n"
    "#include <unistd.h>\n"
    "\n"
    "int main(void)\n"
    "{\n"
    "    char c;\n"
    "    int fd;\n"
    "    write(1, \"05-errno: press Enter\\n\", 22);\n"
    "    read(0, &c, 1);   /* 강사가 GDB 중단점 설정 */\n"
    "    errno = 0;\n"
    "    fd = open(\"/nonexist\", O_RDONLY);\n"
    "    printf(\"fd=%d errno=%d\\n\", fd, errno);\n"
    "    if (fd < 0)\n"
    "        perror(\"open /nonexist\");\n"
    "    return 0;\n"
    "}")

ENOSYS_C = (
    "/* lab/userprog/05-enosys.c */\n"
    "#include <stdio.h>\n"
    "\n"
    "static long raw0(long nr) /* 래퍼 없음 */\n"
    "{\n"
    "    long res;\n"
    "    __asm__ volatile (\"int $0x80\"\n"
    "        : \"=a\" (res) : \"0\" (nr));\n"
    "    return res;      /* errno 변환 없음 */\n"
    "}\n"
    "\n"
    "int main(void)\n"
    "{\n"
    "    printf(\"nr=38  (rename stub) : %ld\\n\", raw0(38));\n"
    "    printf(\"nr=200 (out of table): %ld\\n\", raw0(200));\n"
    "    return 0;\n"
    "}")


def populate(d):
    # ── 배경 05–06 ────────────────────────────────────────────
    # 05 04와 05의 경계
    p = d.slide("04와 05의 경계 — EAX 한 칸", K.S_BG,
                "include/unistd.h:133-144 · kernel/system_call.s:94-95 — _system_call 내부는 04에서 끝났다(오늘은 20장 1장만 재사용)")
    cards_sz(d, p, [
        ("04 — 커널 진입 메커니즘",
         "IDT 게이트 (type·DPL)\n\nint $0x80 이 쌓는 5워드 프레임\n\n"
         "_system_call · ret_from_sys_call\n\niret 가 되돌리는 것\n\n"
         "질문: 어떻게 들어가고 나오는가"),
        ("경계 = EAX 한 칸",
         "들어갈 때: 시스템 콜 번호\n  (__NR_open = 5)\n\n"
         "나올 때: 결과 하나\n  ≥0 성공 · 음수 = -EXXX\n\n"
         "EBX·ECX·EDX = 인자 최대 3개\n\n이 칸을 채우고 해석하는 쪽이\n오늘의 주인공"),
        ("05 — 사용자 API·오류 규약",
         "함수 이름 open/close/write …\n\n번호 __NR_* = 표의 칸\n\n"
         "반환값 -1 + errno 규약\n\nfd 0/1/2 관례 · perror 습관\n\n"
         "테스트 프로그램 작성·빌드·GDB"),
    ], y=4300, h=10200, t_size=18, b_size=16)
    d.banner(p, "오늘의 질문 — EAX 에 번호를 싣는 코드와 돌아온 음수를 errno 로 바꾸는 코드는 누구의 것인가",
             y=14750, size=18)

    # 06 오늘의 구조도 — 두 개의 길
    p = d.slide("오늘의 구조도 — 두 개의 길", K.S_BG,
                "Makefile:28,54-61 (LIBS = lib/lib.a → tools/system) · init/main.c:168 — 두 길은 같은 표에서 만난다")
    d.text(p, 1100, 4200, 31500, 600, "① 사용자 프로그램의 길 — 오늘의 주 경로", 16, K.TEAL, True)
    row1 = [("05-errno", "사용자 프로그램\n(lab 추가분)"),
            ("게스트 libc", "open() 래퍼\n(디스크 이미지 안)"),
            ("int $0x80", "EAX = 5\nEBX·ECX·EDX"),
            ("sys_call_table[5]", "include/linux/sys.h\n:74-86"),
            ("sys_open", "fs/open.c:138\n→ -ENOENT")]
    for i, (t, s) in enumerate(row1):
        x = 1100 + i * 6400
        nbox(d, p, x, 4900, 5600, 2300, t, s, K.TEAL, s1=15, s2=12)
        if i < 4:
            arrow(d, p, x + 5650, 5500, "→", 20, K.ORANGE, w=700)
    d.text(p, 1100, 7700, 31500, 600, "② 커널 이미지 안의 길 — init() 전용", 16, K.MUTED, True)
    row2 = [("init()", "init/main.c:168\nCPL 3 에서 실행"),
            ("lib/lib.a", "open.c · dup.c …\n커널 이미지에 링크"),
            ("int $0x80", "같은 진입\n같은 번호"),
            ("sys_call_table[5]", "같은 표"),
            ("sys_open", "같은 함수")]
    for i, (t, s) in enumerate(row2):
        x = 1100 + i * 6400
        nbox(d, p, x, 8400, 5600, 2300, t, s, None, K.MUTED, edge=K.MUTED, s1=15, s2=12)
        if i < 4:
            arrow(d, p, x + 5650, 9000, "→", 20, K.MUTED, w=700)
    para(d, p, 1100, 11200, 31500, 3300,
         "두 길의 차이는 '래퍼가 어디서 왔는가' 하나뿐이다. src/lib/ 는 커널 이미지(tools/system)에 "
         "링크되어 init() 만 쓰는 최소 라이브러리이고, 사용자 프로그램은 게스트 디스크의 별도 libc 와 "
         "링크된다 — 그 libc 의 정체는 이미지 문자열 수준만 확인했다(32장).", 16)
    d.banner(p, "int $0x80 아래는 하나 — 위쪽의 래퍼만 둘이다", y=14750, size=19)

    # ── 사용자 프로그램 먼저 07–08 ─────────────────────────────
    # 07 먼저 사용자 프로그램
    p = d.slide("먼저 사용자 프로그램 — 05-errno.c", K.S_CODE,
                LAB_NOTE + " — 게스트 gcc 빌드는 실행 확인 전(34장)")
    auto_pane(d, p, 1100, 4150, 19700, 10300,
              "lab/userprog/05-errno.c — 수업용 lab 추가 프로그램(원본 src 아님)",
              ERRNO_C, start=13)
    d.placeholder_output(p, 22000, 4150, 10600, 3900,
                         "05-errno: press Enter\n\nfd=-1 errno=2\nopen /nonexist: No such\n  file or directory",
                         "02-a-open-enoent-console.png")
    para(d, p, 22000, 8400, 10600, 6000,
         "이 15줄의 한 줄 open(\"/nonexist\", O_RDONLY) 이 오늘의 주인공이다.\n\n"
         "· 누가 이 호출을 int $0x80 으로 바꾸는가?\n"
         "· 커널은 무엇을 돌려주는가?\n"
         "· -1 과 errno=2 는 누가 만드는가?\n\n"
         "read(0,…) 는 시연 A 에서 GDB 중단점을 걸 시간을 벌기 위한 줄.", 14)

    # 08 이 프로그램이 의존하는 것
    p = d.slide("이 프로그램이 의존하는 것", K.S_BG,
                "include/unistd.h:223 · include/errno.h:17 · include/fcntl.h:8 — 선언은 src/include 에서 확인, 실체는 게스트 libc(확인 전)")
    d.table(p, 1100, 4300, [5200, 6500, 9800, 10000], [
        ["이름", "종류", "선언 (src/include)", "실체는 어디에"],
        ["open", "함수 — 시스템 콜 래퍼", "unistd.h:223 int open(const char *, int, ...)", "게스트 libc (src/lib/open.c 와 같은 꼴?)"],
        ["read · write", "함수 — 시스템 콜 래퍼", "unistd.h:226 · 247", "게스트 libc"],
        ["printf · perror", "함수 — 라이브러리 (시스템 콜 아님)", "stdio.h — src/include 에 없음", "게스트 libc — 내부에서 write(2·1, …)"],
        ["errno", "전역 변수", "errno.h:17 · unistd.h:187 extern int errno;", "게스트 libc 의 데이터 영역 (11장)"],
        ["O_RDONLY", "상수 (00)", "fcntl.h:8 #define O_RDONLY 00", "컴파일 때 숫자 0 으로 사라짐"],
    ], row_h=1350, size=14)
    para(d, p, 1100, 12700, 31500, 1800,
         "물음표로 남긴 칸이 오늘의 숙제다 — 선언은 src/ 에서 읽을 수 있지만 사용자 프로그램이 실제로 링크하는 "
         "라이브러리는 게스트 디스크 안에 있다. 시연 A 에서 확인할 것과 코드 추론을 구분한다.", 15)

    # ── 헤더 09–12 ────────────────────────────────────────────
    # 09 unistd.h의 두 얼굴
    p = d.slide("unistd.h 의 두 얼굴 — __LIBRARY__ 스위치", K.S_CODE,
                "include/unistd.h:58-185 (__LIBRARY__ 블록) · 187-251 (누구나) · 13-15 (fd 상수)")
    code(d, p, "src/include/unistd.h", 58, 62, 1100, 4150, 19700, 4500,
         extra="블록 시작 — 번호", top=13)
    code(d, p, "src/include/unistd.h", 185, 189, 1100, 8950, 19700, 4500,
         extra="블록 끝 — 누구나 보는 부분", top=13)
    code(d, p, "src/include/unistd.h", 13, 15, 22000, 4150, 10600, 3300, top=13)
    para(d, p, 22000, 7750, 10600, 6700,
         "#define __LIBRARY__ 를 먼저 쓴 파일만 58-185 를 본다 — __NR_* 72개와 _syscall0~3.\n\n"
         "사용자 프로그램은 보통 187 이후만 본다: extern int errno 와 open·close·write … 프로토타입.\n\n"
         "STDIN/STDOUT/STDERR_FILENO 0·1·2 는 '약속'일 뿐 — 실제로 만드는 코드는 26장.", 14)

    # 10 errno.h 번호표
    p = d.slide("errno.h — 번호표와 'minix와 같은 번호'", K.S_CODE,
                "include/errno.h:4-15 주석 · 17 extern · 19-58 번호 (1~39 + ERROR 99)")
    code(d, p, "src/include/errno.h", 17, 24, 1100, 4150, 15200, 5600, top=13)
    auto_pane(d, p, 1100, 10050, 15200, 4400, "errno.h:4-15 주석 (원문 발췌)",
              "I was forced to use the same numbers\n  as minix.\n"
              "We don't use the _SIGN cludge of minix,\n"
              "  so kernel returns must see to the\n  sign by themselves.", start=12)
    d.table(p, 16900, 4250, [3500, 4500, 7700], [
        ["번호", "이름", "오늘 어디서"],
        ["1", "EPERM", "bad_sys_call 의 -1 (28장)"],
        ["2", "ENOENT", "open(\"/nonexist\") (21장)"],
        ["9", "EBADF", "dupfd 의 잘못된 fd"],
        ["13", "EACCES", "open_namei 권한"],
        ["22", "EINVAL", "fd 표 가득·close(99)"],
        ["24", "EMFILE", "dup 빈칸 없음"],
        ["38", "ENOSYS", "스텁 13개 (31장)"],
        ["99", "ERROR", "이름 없는 오류 (28장)"],
    ], row_h=1050, size=13)
    para(d, p, 16900, 13800, 15700, 900,
         "커널 반환은 '스스로 부호를 맞춘다' = return -ENOENT 처럼 음수로.", 13, K.TEAL)

    # 11 errno는 어디 사는 변수인가
    p = d.slide("errno 는 어디 사는 변수인가", K.S_CODE,
                "선언 include/errno.h:17 · include/unistd.h:187 / 정의 lib/errno.c:7 — 0.11 에는 스레드가 없다")
    code(d, p, "src/include/errno.h", 17, 17, 1100, 4150, 10000, 2600, top=14)
    code(d, p, "src/include/unistd.h", 187, 187, 11850, 4150, 10000, 2600, top=14)
    code(d, p, "src/lib/errno.c", 7, 7, 22600, 4150, 10000, 2600, top=14)
    d.text(p, 1100, 6950, 10000, 500, "선언 ① — extern", 14, K.TEAL, True)
    d.text(p, 11850, 6950, 10000, 500, "선언 ② — extern", 14, K.TEAL, True)
    d.text(p, 22600, 6950, 10000, 500, "정의 — 메모리를 차지하는 단 한 줄", 14, K.ORANGE, True)
    nbox(d, p, 1100, 7900, 15400, 3000, "커널 이미지 안 (src/lib)",
         "int errno; 는 tools/system 의 데이터 영역에 하나\n— init() 의 래퍼만 쓴다 (lab/System.map: errno B)",
         None, K.TEAL, edge=K.TEAL, s1=16, s2=13)
    nbox(d, p, 17200, 7900, 15400, 3000, "사용자 프로그램 (게스트 libc)",
         "자기 a.out 데이터 영역에 errno 하나 — 프로세스마다 따로\n(게스트 libc 구현은 확인 전 · 시연 A)",
         K.TEAL, s1=16, s2=13)
    para(d, p, 1100, 11300, 31500, 3200,
         "errno 는 커널 변수가 아니다 — 사용자 공간 전역 변수다. 프로세스마다 주소 공간이 따로이므로 "
         "errno 도 프로세스마다 하나.\n0.11 에는 스레드가 없으므로 '스레드별 errno' 이야기는 하지 않는다(현대 차이는 47장 한 줄).", 15)

    # 12 __NR_open = 5
    p = d.slide("__NR_open = 5 — 번호 = 표의 칸", K.S_CODE,
                "include/unistd.h:60-66 · include/linux/sys.h:74-78 · kernel/system_call.s:61 nr_system_calls = 72")
    code(d, p, "src/include/unistd.h", 60, 66, 1100, 4150, 15200, 5600, extra="번호 0~6", top=13)
    code(d, p, "src/include/linux/sys.h", 74, 78, 16900, 4150, 15700, 5600,
         extra="sys_call_table[]", top=13,
         allow_trunc=True)
    for i, (nr, fn) in enumerate([("3", "sys_read"), ("4", "sys_write"), ("5", "sys_open"),
                                  ("6", "sys_close"), ("7", "sys_waitpid")]):
        bx = 1100 + i * 6400
        hot = nr == "5"
        nbox(d, p, bx, 10100, 5600, 1700, f"[{nr}] {fn}",
             "오늘 — __NR_open" if hot else "__NR 번호 == 칸 번호",
             K.ORANGE if hot else None, K.INK if hot else K.PAPER, edge=None if hot else K.MUTED,
             s1=15, s2=11)
        if i < 4:
            arrow(d, p, bx + 5650, 10500, "→", 18, K.TEAL, w=700)
    para(d, p, 1100, 12200, 31500, 2300,
         "unistd.h:60-131 의 번호 72개 = sys.h:74-86 표의 72칸 = system_call.s:61 nr_system_calls = 72. "
         "세 곳이 같은 순서여야 한다 — 번호 체계는 커널과 라이브러리 사이의 약속이고, 어긋나면 다른 함수가 불린다. "
         "(lab/ 수정본은 72·73 을 더해 74 — 35장)", 15)

    # ── 래퍼 13–19 ────────────────────────────────────────────
    # 13 _syscall0 / _syscall1
    p = d.slide("_syscall0 · _syscall1 — 차이는 \"b\" 하나", K.S_CODE,
                "include/unistd.h:133-144 · 146-157 — 공통 꼬리 140-143: if (__res >= 0) return; errno = -__res; return -1;")
    code(d, p, "src/include/unistd.h", 133, 144, 1100, 4150, 15450, 8800, extra="인자 0개", top=12)
    code(d, p, "src/include/unistd.h", 146, 157, 17150, 4150, 15450, 8800, extra="인자 1개 — EBX", top=12)
    para(d, p, 1100, 13150, 31500, 1500,
         "\"0\"(__NR_##name) — 번호를 출력 \"=a\" 와 같은 EAX 에 싣는다(04 복습). 새로 볼 것은 꼬리 4줄: "
         "__res 가 음수면 errno = -__res 하고 -1 을 반환한다 — errno 를 쓰는 곳은 여기다.", 15)

    # 14 _syscall2 / _syscall3
    p = d.slide("_syscall2 · _syscall3 — 인자는 최대 3개", K.S_CODE,
                "include/unistd.h:159-170 · 172-183 — _syscall4 이상은 없다 → Linux 0.11 시스템 콜 인자는 최대 3개")
    code(d, p, "src/include/unistd.h", 159, 170, 1100, 4150, 15450, 8000, extra="EBX·ECX", top=12)
    code(d, p, "src/include/unistd.h", 172, 183, 17150, 4150, 15450, 8000, extra="EBX·ECX·EDX", top=12,
         allow_trunc=True)
    d.table(p, 1100, 12400, [6000, 6375, 6375, 6375, 6375], [
        ["매크로", "EAX", "EBX", "ECX", "EDX"],
        ["_syscall0~3", "__NR_##name", "인자 1 (1~)", "인자 2 (2~)", "인자 3 (3)"],
    ], row_h=1000, size=14)

    # 15 lib/의 9개 래퍼 파일
    p = d.slide("lib/ 의 9개 래퍼 파일", K.S_CODE,
                "lib/*.c 7-10 · lib/wait.c:11-16 · ctype.c·string.c·malloc.c 는 시스템 콜이 아니다(malloc.c 는 get_free_page 기반 커널 할당기)")
    d.table(p, 1100, 4250, [5200, 6600, 7600], [
        ["파일", "방식", "만들어지는 함수"],
        ["write.c", "_syscall3", "write(fd, buf, count)"],
        ["close.c · dup.c", "_syscall1", "close(fd) · dup(fd)"],
        ["setsid.c", "_syscall0", "setsid()"],
        ["execve.c", "_syscall3", "execve(file, argv, envp)"],
        ["wait.c", "_syscall3 + C", "waitpid + wait(=waitpid(-1,…,0))"],
        ["open.c", "손으로 쓴 asm", "open(name, flag, ...) — 17장"],
        ["_exit.c", "손으로 쓴 asm", "_exit(code) — 18장"],
        ["errno.c", "변수 정의", "int errno; — 11장"],
    ], row_h=1100, size=13)
    code(d, p, "src/lib/close.c", 7, 10, 21000, 4150, 11600, 3800, top=14)
    code(d, p, "src/lib/wait.c", 11, 16, 21000, 8250, 11600, 4800, top=13)
    para(d, p, 21000, 13300, 11600, 1300,
         "파일 하나 = 함수 하나. 본문은 매크로 한 줄이다.", 13, K.TEAL)

    # 16 비교 ①
    p = d.slide("비교 ①: C 코드가 int $0x80 에 닿는 4가지", K.S_CMP,
                "범위 = Linux 0.11 에서 C 코드가 시스템 콜을 부르는 방법 — lib/*.c · init/main.c:23-26 · 시연 B(lab 추가분)")
    mtable(d, p, 1100, 4300, [7100, 8000, 5000, 5800, 5600], [
        ["방법", "어디에", "errno 변환", "인자 처리", "누가 쓰나"],
        ["① _syscallN 일반 래퍼", "lib/write.c close.c dup.c\nsetsid.c execve.c wait.c", "O", "고정 0~3개", "init() · 게스트 libc(추정)"],
        ["② 손으로 쓴 asm 래퍼", "lib/open.c (가변 인자)\nlib/_exit.c (반환 없음)", "open O\n_exit X", "va_arg / 1개", "init()"],
        ["③ static inline 전개", "init/main.c:23-26\nfork · pause · setup · sync", "O (전개 코드)", "고정", "main() — fork 뒤 스택 미사용(07)"],
        ["④ 직접 int $0x80", "수업 시연 B\nlab/userprog/05-enosys.c", "X — EAX 그대로", "직접 레지스터", "수업용 실험만"],
    ], row_h=1950, size=14)
    para(d, p, 1100, 14200, 31500, 900,
         "①~③ 은 모두 같은 꼬리(errno = -__res)를 갖는다. ④ 만 errno 를 건드리지 않는다 — 24장의 근거.", 15, K.TEAL)

    # 17 open()은 왜 매크로가 아닌가
    p = d.slide("open() 은 왜 매크로가 아닌가", K.S_CODE,
                "lib/open.c:11-25 · include/unistd.h:223 int open(const char * filename, int flag, ...);")
    code(d, p, "src/lib/open.c", 11, 25, 1100, 4150, 19700, 10300, top=13)
    para(d, p, 22000, 4150, 10600, 10300,
         "프로토타입이 가변 인자(...) — _syscall3 은 고정 3개짜리 함수를 만들므로 쓸 수 없다.\n\n"
         "16  va_start(arg, flag)\n"
         "17-20  int $0x80 — EAX=__NR_open, EBX=filename, ECX=flag, EDX=va_arg(arg,int)\n\n"
         "세 번째 값을 항상 EDX 에 싣는다 — 호출자가 2개만 넘겨도 스택의 쓰레기 값이 실린다. "
         "sys_open 은 O_CREAT 일 때만 mode 를 의미 있게 쓴다.\n\n"
         "21-24  같은 errno 규약 — errno = -res; return -1.", 14)

    # 18 _exit()
    p = d.slide("_exit() — 돌아오지 않는 호출", K.S_CODE,
                "lib/_exit.c:10-13 · init/main.c:208 \"NOTE! _exit, not exit()\" — src/lib 에는 exit() 가 없다")
    code(d, p, "src/lib/_exit.c", 10, 13, 1100, 4150, 19700, 4300, top=14)
    code(d, p, "src/init/main.c", 206, 209, 1100, 8750, 19700, 4300, top=14)
    para(d, p, 22000, 4150, 10600, 10300,
         "\"=a\" 출력이 없다 — 돌려받을 값이 없으니 errno 처리도 없다.\n\n"
         "volatile void = 당시 gcc 의 '반환하지 않음' 표기(현대의 noreturn).\n\n"
         "init() 의 끝은 _exit(0) — stdio 정리를 하는 exit() 는 src/lib 에 없다. "
         "사용자 프로그램의 exit() 는 게스트 libc 몫.\n\n"
         "결과 형태 (e) '돌아오지 않음' — 28장.", 14)

    # 19 _syscall1(int,close,int,fd) 손으로 전개
    p = d.slide("_syscall1(int,close,int,fd) 손으로 전개", K.S_CODE,
                "lib/close.c:7-10 + include/unistd.h:146-157 — 이후 회차의 모든 래퍼(fork·waitpid·pipe·setsid…)가 이 틀이다")
    code(d, p, "src/lib/close.c", 7, 10, 1100, 4150, 12000, 3800, top=14)
    para(d, p, 1100, 8300, 12000, 6200,
         "\"0\"(__NR_close) → EAX = 6\n\"b\"((long)fd) → EBX = fd\n\n"
         "04 의 write 전개(_syscall3)와 같은 틀 — 바뀐 것은 이름·번호·인자 개수뿐.\n\n"
         "close(99) 를 부르면? — 48장 Q1.", 15)
    auto_pane(d, p, 13700, 4150, 18900, 10300, "전개 결과 — 전처리기가 만든 C 코드 (손으로 씀)",
              "int close(int fd)\n"
              "{\n"
              "    long __res;\n"
              "    __asm__ volatile (\"int $0x80\"\n"
              "        : \"=a\" (__res)\n"
              "        : \"0\" (6), \"b\" ((long)(fd)));\n"
              "    if (__res >= 0)\n"
              "        return (int) __res;\n"
              "    errno = -__res;    /* 예: -22 → 22 */\n"
              "    return -1;\n"
              "}", start=15)

    # 20 커널 쪽 한 장 요약
    p = d.slide("커널 쪽 한 장 요약 — 04 재사용", K.S_BG,
                "kernel/system_call.s:80-95 · 121-128 — 04 슬라이드 43 왕복도 축소 · 오늘 새로 볼 점은 EAX 의 부호 하나")
    d.flow(p, [
        ("int $0x80", "EAX = 5\n(래퍼)"),
        ("_system_call", "system_call.s\n:80-94"),
        ("sys_call_table", "call\n(,%eax,4)"),
        ("pushl %eax", ":95 — 반환값\n프레임 EAX 슬롯"),
        ("popl %eax · iret", ":121-128\n사용자로"),
    ], y=4300, h=3300)
    code(d, p, "src/kernel/system_call.s", 94, 95, 1100, 8100, 15200, 3000, top=14)
    nbox(d, p, 16900, 8100, 15700, 3000, "EAX 에 실린 것은 '부호 있는' long",
         "커널 C 함수의 int 반환값 그대로 — 성공 ≥ 0, 실패 -EXXX\n어셈블리 경로는 값을 해석하지 않고 나른다",
         K.ORANGE, s1=16, s2=13)
    para(d, p, 1100, 11500, 31500, 3000,
         "_system_call 은 반환값을 해석하지 않는다 — 95행에서 저장하고 121행에서 꺼낼 뿐이다. "
         "그래서 -2 는 -2 그대로(0xfffffffe) 사용자 EAX 에 도착한다. 해석은 위쪽 래퍼의 몫(21장).\n"
         "IDT·프레임·iret 세부는 04 에서 끝났다 — 다시 해설하지 않는다.", 15)

    # ── 상태도 21 ─────────────────────────────────────────────
    p = d.slide("상태 변화도: open(\"/nonexist\") 실패 1회", K.S_STATE,
                "유지 조건 ① 실패한 호출은 fd 테이블을 원래대로 남긴다 ② 성공한 호출은 errno 를 바꾸지 않는다 · filp[3] 은 fd 0/1/2 가 열린 셸 자식 기준의 예(실제 번호는 시연 A)")
    top = [("① 사용자 — 래퍼 진입", "errno = 이전 값 (0)\nEAX = 5 · EBX = \"/nonexist\""),
           ("② sys_open 진입", "filp[3] = NULL\nfile_table[k].f_count = 0"),
           ("③ fd 예약", "filp[3] = f\nf_count = 1")]
    for i, (t, s) in enumerate(top):
        x = 1100 + i * 10800
        nbox(d, p, x, 4300, 9900, 2100, t, s, K.PAPER if i else K.TEAL, s1=15, s2=12)
        if i < 2:
            arrow(d, p, x + 9950, 4800, "→", 22, K.ORANGE, w=850)
    d.text(p, 2000, 6450, 9000, 500, "int $0x80 (lib/open.c:17)", 11, K.ORANGE, True)
    d.text(p, 12800, 6450, 9000, 500, "145-147 빈 칸 · 152-153 · 156", 11, K.ORANGE, True)
    arrow(d, p, 30400, 6350, "↓", 22, K.ORANGE, w=900, h=800)
    d.text(p, 23700, 6450, 6600, 500, "157 open_namei → namei.c:364", 11, K.ORANGE, True)
    bottom = [("⑥ 사용자 — 결과", "errno = 2\nopen() 반환 -1"),
              ("⑤ 사용자 EAX", "EAX = 0xfffffffe (-2)\nfilp[3] = NULL (되돌림 유지)"),
              ("④ 되돌림 — 실패 반환", "filp[3] = NULL · f_count = 0\n반환값 -2 (-ENOENT)")]
    for i, (t, s) in enumerate(bottom):
        x = 1100 + i * 10800
        nbox(d, p, x, 7100, 9900, 2100, t, s, K.ORANGE if i == 0 else K.PAPER, s1=15, s2=12)
        if i < 2:
            arrow(d, p, x + 9950, 7600, "←", 22, K.ORANGE, w=850)
    d.table(p, 1100, 9700, [3200, 11200, 9100, 8000], [
        ["전환", "원인 (src 줄)", "바뀌는 데이터", "유지되는 것"],
        ["①→②", "int $0x80 — lib/open.c:17 (04의 진입)", "CPL·스택 (04)", "errno — 아직 이전 값"],
        ["②→③", "fs/open.c:145-147 빈 fd · 152-153 · 156 예약", "filp[3]=f · f_count=1", "다른 fd 칸"],
        ["③→④", "open.c:157 open_namei → namei.c:364 · 158-160 되돌림", "filp[3]=NULL · f_count=0", "fd 테이블 = ② 와 같음"],
        ["④→⑤", "system_call.s:95 pushl · 121 popl · iret", "사용자 EAX = -2", "커널은 errno 를 모른다"],
        ["⑤→⑥", "lib/open.c:21-24 errno = -res; return -1", "errno = 2 · 반환 -1", "성공했다면 errno 불변"],
    ], row_h=850, size=13)

    # ── 실패 경로 22–25 ───────────────────────────────────────
    # 22 sys_open의 실패 경로
    p = d.slide("sys_open 의 실패 경로 — 예약하고, 실패하면 되돌린다", K.S_CODE,
                "fs/open.c:138-161 · include/linux/fs.h:43,45 NR_OPEN 20 · NR_FILE 64 — 0.11 은 두 표가 차도 EMFILE/ENFILE 이 아니라 -EINVAL")
    code(d, p, "src/fs/open.c", 144, 149, 1100, 4150, 15450, 5200, extra="빈 fd 찾기", top=13)
    code(d, p, "src/fs/open.c", 150, 161, 17150, 4150, 15450, 8600, extra="file_table · 되돌림", top=12)
    para(d, p, 1100, 9650, 15450, 4900,
         "144  mode 에 umask 적용\n"
         "145-147  가장 낮은 빈 fd — 26장 규칙\n"
         "148-149  fd ≥ NR_OPEN(20) → -EINVAL\n"
         "152-155  file_table 64칸 가득 → -EINVAL\n"
         "156  filp[fd] = f, f_count++ — 먼저 예약", 14)
    para(d, p, 17150, 13000, 15450, 1600,
         "157-161  open_namei 가 음수면 filp·f_count 를 되돌리고 i 를 그대로 반환 — 음수가 그대로 위로 간다.", 14, K.TEAL)

    # 23 -ENOENT가 만들어지는 곳
    p = d.slide("-ENOENT 가 만들어지는 곳 — open_namei", K.S_CODE,
                "fs/namei.c:337-365 — 경로 탐색 내부(dir_namei·find_entry)는 14회차 · \"/nonexist\" 가 360-364 로 가는 것은 코드 추론(시연 A 에서 확인)")
    code(d, p, "src/fs/namei.c", 350, 358, 1100, 4150, 15450, 7400, extra="상위 디렉터리", top=13)
    code(d, p, "src/fs/namei.c", 360, 365, 17150, 4150, 15450, 5600, extra="항목 없음", top=13)
    para(d, p, 1100, 11900, 15450, 2700,
         "350-351  상위 디렉터리 경로부터 실패 → -ENOENT\n"
         "\"/nonexist\" 의 상위는 \"/\" — 존재하므로 통과", 14)
    para(d, p, 17150, 10100, 15450, 4400,
         "360  find_entry — \"/\" 안에 \"nonexist\" 항목 찾기\n"
         "361-364  없고 O_CREAT 도 없으면 iput(dir) 후 return -ENOENT\n\n"
         "O_CREAT 가 있었다면 366 이후 새 inode 를 만든다(14회차).", 14)

    # 24 커널은 errno를 모른다
    p = d.slide("커널은 errno 를 모른다", K.S_BG,
                "호스트 셸 실측(2026-11-18, src/ 원본 대상 grep) — errno 에 대입하는 곳은 사용자 공간 래퍼 코드뿐")
    auto_pane(d, p, 1100, 4150, 19700, 6300,
              "호스트 셸 출력 — 실측 · $ grep -rn 'errno *=' src/",
              "$ cd src && grep -rn 'errno *=' .\n"
              "lib/open.c:23:\terrno = -res;\n"
              "include/unistd.h:142:errno = -__res; \\\n"
              "include/unistd.h:155:errno = -__res; \\\n"
              "include/unistd.h:168:errno = -__res; \\\n"
              "include/unistd.h:181:errno=-__res; \\", start=13)
    para(d, p, 1100, 10800, 19700, 3700,
         "kernel/ · fs/ · mm/ 의 sys_* 구현에는 errno 대입이 한 줄도 없다 — return -EXXX 만 있다. "
         "include <errno.h> 는 번호 이름을 쓰기 위해서일 뿐.", 15)
    para(d, p, 22000, 4150, 10600, 10300,
         "대입은 래퍼 매크로 전개 안에만 있다.\n\n"
         "init/main.c:23-26 의 인라인 래퍼도 커널 소스에 있지만 실행은 CPL 3 의 init — 사용자 코드다.\n\n"
         "결론: 'errno 설정'은 사용자 라이브러리의 책임.\n\n"
         "그래서 래퍼 없이 직접 int $0x80 하면(시연 B) errno 는 바뀌지 않는다 — EAX 의 음수를 스스로 해석해야 한다.", 14)

    # 25 errno 규약의 함정 3가지
    p = d.slide("errno 규약의 함정 3가지", K.S_BG,
                "include/unistd.h:140-143 · kernel/signal.c:15-18 (sys_sgetmask — 12회차에서 확인)")
    cards_sz(d, p, [
        ("① 성공 시 errno 는 그대로",
         "unistd.h:140-141 — 성공하면 errno 를 건드리지 않고 바로 반환.\n\n"
         "→ 반환값이 -1 일 때만 errno 를 읽는다. errno 가 0 이 아니라고 실패한 것이 아니다.\n\n"
         "05-errno.c 가 open 앞에서 errno = 0 하는 이유."),
        ("② 다른 호출이 덮어쓴다",
         "errno 는 전역 하나 — 실패한 호출 뒤 printf 등이 내부에서 또 시스템 콜을 하다 실패하면 값이 바뀐다.\n\n"
         "→ 실패 직후 int e = errno; 로 복사해 두고 쓴다."),
        ("③ 정상인 음수 반환",
         "래퍼는 __res >= 0 만 성공으로 본다 — 정상 결과가 음수면 오류로 오인.\n\n"
         "예(코드 추론): sys_sgetmask 가 비트 31 이 켜진 blocked 마스크를 돌려주면 -1 + 엉뚱한 errno.\n\n"
         "확인은 12회차."),
    ], y=4300, h=10200, t_size=18, b_size=16)

    # ── fd 관례·init 26–29 ────────────────────────────────────
    # 26 fd 0/1/2는 누가 만드는가
    p = d.slide("fd 0/1/2 는 누가 만드는가", K.S_STATE,
                "include/unistd.h:13-15 는 약속 · init/main.c:173-175 가 실제로 만든다 · fs/open.c:145-147 · fs/fcntl.c:24-28,44 — 셸 자식에서 195-199 반복 (fork 상속은 07·15)")
    code(d, p, "src/init/main.c", 172, 175, 1100, 4150, 15450, 4300, top=13)
    code(d, p, "src/fs/fcntl.c", 24, 30, 17150, 4150, 15450, 5300, extra="dupfd — 가장 낮은 빈 번호", top=12)
    states = [("{ }", "filp[] 비어 있음"), ("{0}", "open(\"/dev/tty0\") → 0"),
              ("{0,1}", "dup(0) → 1"), ("{0,1,2}", "dup(0) → 2 · f_count = 3")]
    for i, (t, s) in enumerate(states):
        x = 1100 + i * 8050
        last = i == 3
        nbox(d, p, x, 9900, 7200, 2200, t, s, K.ORANGE if last else K.PAPER, s1=20, s2=12)
        if i < 3:
            arrow(d, p, x + 7250, 10500, "→", 22, K.ORANGE, w=800)
    para(d, p, 1100, 12450, 31500, 2100,
         "sys_open(145-147)도 dupfd(24-28)도 0 부터 올라가며 첫 빈 칸을 고른다 → 아무것도 없는 init 에서 "
         "open → 0, dup → 1, dup → 2. 세 칸은 같은 struct file 을 가리킨다(f_count = 3). "
         "STDERR_FILENO = 2 가 perror 의 출력 대상이 되는 이유가 여기다.", 14)

    # 27 init()이 쓰는 호출 = lib/의 래퍼 목록
    p = d.slide("init() 이 쓰는 호출 = lib/ 의 래퍼 목록", K.S_CODE,
                "init/main.c:23-26 · 168-209 · lib/Makefile:2 \"some libs needed in the kernel\" · Makefile:28,54-61")
    d.table(p, 1100, 4250, [6600, 8400], [
        ["init() 의 호출", "어디서 오는가"],
        ["setup · fork · sync", "인라인 — main.c:23-26"],
        ["open (173·181·197)", "lib/open.c"],
        ["dup (174·175·198·199)", "lib/dup.c"],
        ["write (printf 157)", "lib/write.c"],
        ["close (180·195)", "lib/close.c"],
        ["execve (183·200)", "lib/execve.c"],
        ["wait (187·203)", "lib/wait.c"],
        ["setsid (196)", "lib/setsid.c"],
        ["_exit (182·184·200·208)", "lib/_exit.c"],
    ], row_h=960, size=13)
    code(d, p, "src/lib/Makefile", 27, 31, 16900, 4150, 15700, 4300, top=12)
    code(d, p, "src/Makefile", 54, 61, 16900, 8750, 15700, 5800, top=12)
    para(d, p, 1100, 14000, 15000, 600,
         "인라인이 아닌 것 = lib/ 래퍼 8개 + errno.c", 13, K.TEAL, True)

    # 28 비교 ② 결과 형태
    p = d.slide("비교 ②: 시스템 콜 결과의 모든 형태", K.S_CMP,
                "범위 = EAX 로 돌아오는 결과 형태 — kernel/sys.c:223 · fs/namei.c:509 · fs/file_dev.c:45 · kernel/system_call.s:72-74 · lib/_exit.c")
    mtable(d, p, 1100, 4300, [7000, 6200, 5200, 13100], [
        ["EAX 형태", "래퍼 반환값", "errno", "예 (src 줄)"],
        ["(a) ≥ 0 — 성공", "그대로", "불변", "open → fd · write → 바이트 수"],
        ["(b) -EXXX (-1 ~ -39)", "-1", "XXX", "open(\"/nonexist\") → -2 → errno 2"],
        ["(c) -ERROR = -99", "-1", "99 (이름 없음)", "sys_uname(NULL) sys.c:223 · namei.c:509 · file_dev.c:45"],
        ["(d) 번호 범위 밖 (eax > 71)", "-1", "1 — EPERM 처럼 보임", "bad_sys_call system_call.s:72-74 movl $-1,%eax"],
        ["(e) 돌아오지 않음", "—", "—", "_exit (lib/_exit.c) · 성공한 execve"],
    ], row_h=1500, size=14)
    para(d, p, 1100, 13500, 31500, 1100,
         "(d) 가 함정이다 — 표에 없는 번호는 ENOSYS 가 아니라 -1 → errno 1. perror 는 'Operation not permitted' 류를 찍을 것이다(추론).", 15)

    # 29 perror 스타일
    p = d.slide("perror 스타일 오류 처리 — 수업 프로그램 공통 습관", K.S_CODE,
                LAB_NOTE + " · 게스트 libc 의 perror 문구는 이미지 문자열만 확인(32장) — 시연 A 에서 출력으로 확인")
    auto_pane(d, p, 1100, 4150, 19700, 7000, "lab/userprog/ 공통 패턴 — 수업용(원본 src 아님)",
              "int fd;\n\n"
              "if ((fd = open(path, O_RDONLY)) < 0) {\n"
              "    perror(\"open\");   /* stderr = fd 2 */\n"
              "    _exit(1);\n"
              "}\n"
              "/* 성공했을 때 errno 는 읽지 않는다 */", start=15)
    para(d, p, 1100, 11500, 19700, 3000,
         "① 반환값으로 실패를 판단 → ② 즉시 perror(errno 를 문장으로) → ③ _exit(1).\n"
         "perror 가 fd 2 로 쓰는 이유는 26장 — init 이 0/1/2 를 같은 tty 로 만들어 물려준다.", 15)
    para(d, p, 22000, 4150, 10600, 10300,
         "perror 가 하는 일(게스트 libc, 추정)\n\n"
         "\"open\" + \": \" + 메시지[errno] → write(2, …)\n\n"
         "errno.h:14 \"NOTE! Remember to change strerror() if you change this file!\" — 번호표와 문장표는 짝이다.\n\n"
         "메시지가 없으면 대체: printf(\"errno=%d\\n\", errno).", 14)

    # ── 72개 표 30–32 ─────────────────────────────────────────
    # 30 비교 ③
    p = d.slide("비교 ③: sys_call_table 72개 범주 (1)", K.S_CMP,
                "범위 = sys_call_table 72개 전부 (include/linux/sys.h:74-86) — 상반부 4범주 45개")
    mtable(d, p, 1100, 4300, [6200, 17300, 2800, 5200], [
        ["범주", "번호와 이름", "개수", "다룰 회차"],
        ["초기화 전용", "0 setup", "1", "03"],
        ["프로세스 생명주기", "1 exit · 2 fork · 7 waitpid · 11 execve · 29 pause · 45 brk", "6", "07·10·11"],
        ["파일·디렉터리·fd", "3 read 4 write 5 open 6 close 8 creat 9 link 10 unlink 12 chdir 14 mknod\n"
                           "15 chmod 16 chown 18 stat 19 lseek 21 mount 22 umount 28 fstat 30 utime\n"
                           "33 access 36 sync 39 mkdir 40 rmdir 41 dup 42 pipe 54 ioctl 55 fcntl 61 chroot 63 dup2",
         "27", "13·14·15·16·17"],
        ["사용자·그룹 ID와 권한", "20 getpid 23 setuid 24 getuid 46 setgid 47 getgid 49 geteuid\n"
                              "50 getegid 60 umask 64 getppid 70 setreuid 71 setregid", "11", "07·15"],
    ], row_h=1800, size=13)
    para(d, p, 1100, 13500, 31500, 1200,
         "27개가 파일 관련 — 후반(13~17회차)의 비중 근거. 45 brk 는 실제 구현(kernel/sys.c:168-174) — 다음 장의 17 break(스텁)와 다른 칸.", 14)

    # 31 비교 ④
    p = d.slide("비교 ④: 72개 범주 (2)와 -ENOSYS 스텁 13개", K.S_CMP,
                "범위 = sys_call_table 72개 하반부 — 스텁 12개는 kernel/sys.c:16-49·77-100, ustat 만 fs/open.c:19-22 · 1+6+27+11+3+6+3+1+1+13 = 72")
    mtable(d, p, 1100, 4300, [5600, 11400, 2200, 3100], [
        ["범주", "번호와 이름", "개수", "회차"],
        ["프로세스 그룹·세션", "57 setpgid · 65 getpgrp · 66 setsid", "3", "18"],
        ["시그널·알람", "27 alarm 37 kill 48 signal\n67 sigaction 68 sgetmask 69 ssetmask", "6", "12"],
        ["시간 · 스케줄링", "13 time 25 stime 43 times · 34 nice", "3+1", "06"],
        ["시스템 정보", "59 uname (-ERROR 예, 28장)", "1", "05"],
        ["-ENOSYS 스텁", "17 break 26 ptrace 31 stty 32 gtty 35 ftime 38 rename\n"
                         "44 prof 51 acct 52 phys 53 lock 56 mpx 58 ulimit 62 ustat", "13", "05·20"],
    ], row_h=1700, size=14)
    code(d, p, "src/kernel/sys.c", 41, 44, 23700, 4150, 8900, 3600, top=13)
    code(d, p, "src/fs/open.c", 19, 22, 23700, 8050, 8900, 3600, top=11)
    para(d, p, 23700, 11950, 8900, 2500,
         "표 칸이 있다 ≠ 구현이 있다.\n'0.11 에는 rename 이 없다.'\n17 break 스텁 · 45 brk 구현.", 13, K.TEAL)

    # 32 비교 ⑤ 두 개의 라이브러리
    p = d.slide("비교 ⑤: 두 개의 라이브러리", K.S_CMP,
                "범위 = Linux 0.11 환경의 C 라이브러리 — src/lib/lib.a(커널 이미지) vs 게스트 libc(lab/hdc-0.11.img) · 게스트 쪽은 단정 금지")
    d.table(p, 1100, 4300, [5600, 11400, 14500], [
        ["축", "src/lib/lib.a", "게스트 libc"],
        ["어디에", "커널 이미지 tools/system 에 링크 (Makefile:28)", "디스크 이미지 lab/hdc-0.11.img 안 (/usr/lib/ 추정)"],
        ["누가 쓰나", "init() 만 — 커널 안의 사용자 모드 코드", "셸·ls·수업 프로그램 등 모든 사용자 프로그램"],
        ["시스템 콜 래퍼", "9개 파일 (15장)", "확인 전 — 시연에서 확인"],
        ["stdio", "없음 — main.c 의 printf 는 자체 static 함수", "있음(추정) — printf · perror"],
        ["확인 수준", "소스 전부 읽음", "이미지 문자열만 (아래 호스트 출력)"],
    ], row_h=1150, size=13)
    auto_pane(d, p, 1100, 11400, 31500, 3150,
              "호스트 셸 출력 — 실측(2026-11-18) · strings lab/hdc-0.11.img | grep …",
              "$ strings lab/hdc-0.11.img | grep -m2 -n 'No such file…\\|Function not…'\n"
              "4124:No such file or directory   4160:Function not implemented\n"
              "$ strings lab/hdc-0.11.img | grep -c '^_perror$'   →   20", start=13)

    # ── 도구 33–34 ────────────────────────────────────────────
    # 33 수업용 사용자 프로그램 규칙
    p = d.slide("수업용 사용자 프로그램 규칙 (제안)", K.S_BG,
                "lab/userprog/ 는 제안 경로 — 원본 src/ 와 섞지 않는다 · 캡처 보관 materials/NN-<slug>/captures/")
    cards_sz(d, p, [
        ("위치·이름",
         "lab/userprog/NN-<주제>.c\n\n예: 05-errno.c · 05-enosys.c\n이후 07-fork.c · 16-pipe.c …\n\n"
         "회차 번호로 시작 — 슬라이드와 짝"),
        ("첫 줄과 출력",
         "첫 줄 주석: '수업용 lab 추가 프로그램(원본 src 아님)'\n\n"
         "출력 첫 줄에 프로그램 이름 — 캡처만 봐도 무엇을 실행했는지 보인다"),
        ("오류 처리",
         "모든 시스템 콜 반환값 검사\n\n실패 시 perror + _exit(1) (29장)\n\n"
         "GDB 시연용은 read(0,…) 로 대기 지점을 둔다"),
        ("기록",
         "캡처: materials/NN-<slug>/captures/두자리순번-설명.png\n\n"
         "각주: lab/ 빌드 · QEMU i386 · GDB · 수정 여부 · 날짜"),
    ], y=4300, h=10200, t_size=18, b_size=15)

    # 34 빌드·실행 워크플로
    p = d.slide("빌드·실행 워크플로 — 세 가지 길", K.S_BG,
                "fs/exec.c:299-302 — ZMAGIC a.out 이 아니면 -ENOEXEC · scripts/run.sh 는 -snapshot (게스트에서 만든 파일은 종료 시 사라짐)")
    d.flow(p, [
        ("기본안 — 게스트 gcc", "게스트 셸에서\ngcc -o 05-errno 05-errno.c\n(실행 여부 확인 전)"),
        ("대체안 1 — 호스트 빌드", "호스트 크로스 빌드 →\n이미지 사본에 복사\nZMAGIC a.out 필수"),
        ("대체안 2 — 사전 캡처", "빌드 불가 시\n'기존 기록' 라벨로\n캡처 게시"),
    ], y=4300, h=3600, title_size=18)
    code(d, p, "src/fs/exec.c", 299, 302, 1100, 8300, 19700, 3600, top=12,
         allow_trunc=True)
    para(d, p, 1100, 12200, 19700, 2400,
         "-snapshot 이므로 게스트 안에서 만든 소스·바이너리는 QEMU 종료와 함께 사라진다 → 이미지 사본에 넣는 방법을 정해 둔다(계획 §11).", 14)
    auto_pane(d, p, 22000, 8300, 10600, 6300, "게스트 셸 — 기본안 절차(예정)",
              "# cd /usr/root\n# gcc -o 05-errno \\\n    05-errno.c\n# ./05-errno\n05-errno: press Enter",
              start=13)

    # ── 시연 35–42 ────────────────────────────────────────────
    # 35 시연 환경
    p = d.slide("시연 환경 — debug.sh · System.map · lab 은 74", K.S_DEMO,
                "호스트 셸 실측(2026-11-18) — lab/ 심볼은 _ 접두 없음 · lab/ 은 __NR_iam=72·__NR_whoami=73 추가 수정본 · 슬라이드의 72 는 src/ 기준")
    auto_pane(d, p, 1100, 4150, 19700, 10300, "호스트 셸 출력 — 실측",
              "$ tail -1 scripts/debug.sh\n"
              "exec \"$(dirname \"$0\")/run.sh\" -S -gdb tcp:127.0.0.1:1234\n\n"
              "$ grep -nE ' (sys_open|open_namei|…)$' lab/System.map\n"
              "50:0000761e t bad_sys_call\n"
              "52:0000762e T system_call\n"
              "116:00008fc4 T sys_rename\n"
              "185:0000b36c T sys_open\n"
              "278:0001080d T open_namei\n"
              "291:0001246c T sys_dup\n"
              "486:00020020 D sys_call_table\n"
              "588:00027fa8 B errno\n\n"
              "$ grep -n 'nr_system_calls =' {src,lab}/kernel/system_call.s\n"
              "src/kernel/system_call.s:61:nr_system_calls = 72\n"
              "lab/kernel/system_call.s:61:nr_system_calls = 74", start=12)
    para(d, p, 22000, 4150, 10600, 10300,
         "절차\n\n"
         "1. scripts/debug.sh — QEMU i386 를 -S(정지)·gdbstub :1234 로 기동\n"
         "2. GDB: file lab/tools/system → target remote :1234\n"
         "3. 중단점 이름은 System.map 그대로 (sys_open, _sys_open 아님)\n\n"
         "lab 경계 74 — 시연 B 의 '범위 밖' 번호는 200 을 쓴다. 72·73 은 lab 에서 sys_iam/sys_whoami 가 받는다.", 14)

    # 36 시연 A
    p = d.slide("시연 A: open(\"/nonexist\") → -2 → errno 2", K.S_DEMO,
                "fs/open.c:157-160 · fs/namei.c:364 — 셸의 다른 open 이 먼저 걸리지 않도록 Enter 직전에 중단점을 건다")
    auto_pane(d, p, 1100, 4150, 19700, 10300, "GDB — 시연 A (절차)",
              "# 게스트: ./05-errno   → \"press Enter\" 에서 대기\n"
              "(gdb) ^C\n"
              "(gdb) break sys_open\n"
              "(gdb) break open_namei\n"
              "(gdb) continue\n"
              "# 게스트에서 Enter\n"
              "Breakpoint 1, sys_open (...)\n"
              "(gdb) x/3xw $esp+4      # filename · flag · mode\n"
              "(gdb) continue          # → open_namei 정지\n"
              "(gdb) finish            # open_namei 반환 = -2\n"
              "(gdb) finish            # sys_open 반환 = -2\n"
              "(gdb) continue\n"
              "# 게스트 콘솔: fd=-1 errno=2 + perror 문구", start=13)
    para(d, p, 22000, 4150, 10600, 10300,
         "관찰 포인트\n\n"
         "· open_namei 가 -2 를 만든다 (23장)\n"
         "· sys_open 은 그 값을 그대로 반환 (22장 157-160)\n"
         "· 콘솔의 errno=2 — 부호를 뒤집은 것은 래퍼\n\n"
         "주의(코드 추론): 프로그램 실행 자체(execve)는 namei 를 쓰고 sys_open 을 거치지 않는다 — "
         "첫 정지는 프로그램의 open 일 가능성이 높다.", 14)

    # 37 캡처 A
    p = d.slide("캡처 A: 커널 반환값 -2 → 사용자 errno 2", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(사용자 프로그램 05-errno 는 lab 추가분) · 캡처 날짜 — 캡처 미확보, 예상 출력")
    d.placeholder_output(p, 1100, 4150, 15200, 10300,
                         "Breakpoint 2, open_namei (...)\n"
                         "(gdb) finish\n"
                         "Run till exit from open_namei\n"
                         "Value returned is $1 = -2\n"
                         "(gdb) finish\n"
                         "Run till exit from sys_open\n"
                         "Value returned is $2 = -2",
                         "01-a-open-enoent-gdb.png")
    d.placeholder_output(p, 17400, 4150, 15200, 7000,
                         "# ./05-errno\n"
                         "05-errno: press Enter\n\n"
                         "fd=-1 errno=2\n"
                         "open /nonexist: No such file\n"
                         "  or directory",
                         "02-a-open-enoent-console.png")
    nbox(d, p, 17400, 11500, 15200, 2900, "-2 (커널, EAX)  →  2 (사용자, errno)",
         "부호를 뒤집은 곳 = lib/open.c:23 과 같은 꼴의 게스트 libc 래퍼", K.ORANGE, s1=17, s2=13)

    # 38 시연 B
    p = d.slide("시연 B: 없는 시스템 콜 두 종류", K.S_DEMO,
                LAB_NOTE + " · kernel/sys.c:41-44 · kernel/system_call.s:72-74,81-82 — gcc 1.40 에서 %ld·인라인 asm 통과 여부 사전 확인")
    auto_pane(d, p, 1100, 4150, 19700, 10300,
              "lab/userprog/05-enosys.c — 수업용 lab 추가 프로그램(원본 src 아님)",
              ENOSYS_C, start=13)
    para(d, p, 22000, 4150, 10600, 10300,
         "GDB\n\n(gdb) break sys_rename\n(gdb) break bad_sys_call\n(gdb) continue\n# ./05-enosys\n\n"
         "관찰\n\n"
         "· nr=38 → sys_rename 정지 → finish -38 (표 안의 스텁)\n"
         "· nr=200 → bad_sys_call 정지 → 바로 iret, EAX = -1 (표를 보지도 않음)\n\n"
         "래퍼 규약을 적용했다면 errno 38 vs 1.", 13)

    # 39 캡처 B
    p = d.slide("캡처 B: -ENOSYS 와 bad_sys_call", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(05-enosys 는 lab 추가분, lab 경계 nr_system_calls = 74) · 캡처 날짜 — 캡처 미확보, 예상 출력")
    d.placeholder_output(p, 1100, 4150, 15200, 7600,
                         "# ./05-enosys\n"
                         "nr=38  (rename stub) : -38\n"
                         "nr=200 (out of table): -1",
                         "03-b-enosys-console.png")
    d.placeholder_output(p, 17400, 4150, 15200, 7600,
                         "Breakpoint 1, sys_rename ()\n"
                         "(gdb) finish\n"
                         "Value returned is $1 = -38\n"
                         "(gdb) continue\n"
                         "Breakpoint 2, bad_sys_call ()",
                         "03-b-enosys-console.png")
    d.banner(p, "번호가 표 안이면 -38 (ENOSYS) · 표 밖이면 -1 — errno 로 보면 1 = EPERM 처럼 보인다",
             y=12300, size=18)

    # 40 시연 C
    p = d.slide("시연 C: 부팅 중 fd 0/1/2 생성", K.S_DEMO,
                "init/main.c:173-175 · 180-181 — 사용자 프로그램 불필요 · 심볼·디버그 정보에 따라 p current->pid 가능 여부 확인")
    auto_pane(d, p, 1100, 4150, 19700, 10300, "GDB — 시연 C (절차)",
              "$ scripts/debug.sh          # -S: 첫 명령 전에 정지\n"
              "(gdb) file lab/tools/system\n"
              "(gdb) target remote :1234\n"
              "(gdb) break sys_open\n"
              "(gdb) break sys_dup\n"
              "(gdb) continue\n"
              "Breakpoint 1, sys_open (...)   # init 의 /dev/tty0\n"
              "(gdb) p current->pid           # 1 기대\n"
              "(gdb) finish                   # 0\n"
              "(gdb) continue ; finish        # sys_dup → 1\n"
              "(gdb) continue ; finish        # sys_dup → 2", start=13)
    para(d, p, 22000, 4150, 10600, 10300,
         "관찰 포인트\n\n"
         "· 0 → 1 → 2 — 26장 상태도의 실측\n"
         "· pid 1 = init\n\n"
         "이어서 /etc/rc 경로(180-181): close(0) 뒤 open(\"/etc/rc\") 가 다시 0 을 받는 것도 볼 수 있다 — "
         "'가장 낮은 빈 번호' 규칙의 두 번째 증거.", 14)

    # 41 캡처 C
    p = d.slide("캡처 C: init 의 0 → 1 → 2", K.S_DEMO,
                "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음 · 캡처 날짜 — 캡처 미확보, 예상 출력")
    d.placeholder_output(p, 1100, 4150, 19700, 10300,
                         "Breakpoint 1, sys_open (...)\n"
                         "(gdb) p current->pid\n"
                         "$1 = 1\n"
                         "(gdb) finish\n"
                         "Value returned is $2 = 0\n"
                         "Breakpoint 2, sys_dup (fildes=0)\n"
                         "(gdb) finish\n"
                         "Value returned is $3 = 1\n"
                         "Breakpoint 2, sys_dup (fildes=0)\n"
                         "(gdb) finish\n"
                         "Value returned is $4 = 2",
                         "04-c-init-fd012-gdb.png")
    para(d, p, 22000, 4150, 10600, 10300,
         "관찰 대상(§5)\n\n"
         "· sys_open 반환 0\n"
         "· sys_dup 반환 1, 2\n"
         "· fildes=0 — init 의 dup(0)\n\n"
         "lab/ 의 줄 번호·심볼은 src/ 와 다를 수 있다 — 슬라이드 인용은 src/ 기준.\n\n"
         "실패 시 대체: 사전 캡처(04-c-init-fd012-gdb.png)를 '기존 기록'으로.", 14)

    # 42 관찰 vs 추론
    p = d.slide("관찰 vs 추론 — 오늘 시연의 경계", K.S_DEMO,
                "00-common §7 — 화면에 찍힌 것만 관찰 · 오늘 실측은 호스트 셸 출력(24·32·35장), GDB·게스트 화면은 아직 예상 출력")
    qbox(d, p, 1100, 4150, 15400, 10300, "관찰 — 화면에서 본 것 (또는 볼 것)",
         "· 실측: errno 대입은 래퍼 코드뿐 (grep, 24장)\n"
         "· 실측: lab 심볼 _ 접두 없음 · lab nr_system_calls = 74 (35장)\n"
         "· 실측: 게스트 이미지에 'No such file or directory' 문자열 (32장)\n"
         "· 시연 예정: sys_open/open_namei 반환 -2, 콘솔 errno=2 (A)\n"
         "· 시연 예정: -38 / -1 (B) · init 의 0·1·2 (C)",
         K.TEAL, 14)
    qbox(d, p, 17000, 4150, 15600, 10300, "추론 — src/ 코드 읽기로 아는 것",
         "· \"/nonexist\" 가 namei.c:360-364 로 간다 (23장)\n"
         "· 실패한 open 이 filp·f_count 를 되돌린다 (22장 158-159)\n"
         "· 게스트 libc 의 open 래퍼가 lib/open.c 와 같은 꼴이다 — 확인 전\n"
         "· bad_sys_call 의 -1 이 perror 에서 EPERM 문구로 찍힌다\n"
         "· sys_sgetmask 의 음수 오인 (25장 ③ — 12회차)",
         K.ORANGE, 14)

    # 43–44 사용자 stdio와 커널 버퍼 캐시 구분 · 실제 게스트 실행
    A.stdio(d)

    # ── 정답 45 ───────────────────────────────────────────────
    p = d.slide("질문의 답 — open() 은 누가 바꾸고, errno 는 누가 만드는가", K.S_ANS,
                "lib/open.c:17-24 · include/linux/sys.h:74-75 · fs/open.c:157-160 · fs/namei.c:364 · kernel/system_call.s:95,121")
    d.flow(p, [
        ("open()", "게스트 libc\n(= lib/open.c 꼴)"),
        ("EAX = 5", "래퍼가 싣는다\nEBX·ECX·EDX\nlib/open.c:17-20"),
        ("int $0x80", "04 의 진입"),
        ("sys_call_table[5]", "sys.h:74-75\n→ sys_open"),
        ("open_namei", "namei.c:364\nreturn -ENOENT"),
    ], y=4150, h=3400, title_size=16)
    d.text(p, 1100, 7700, 31500, 600,
           "↓ 돌아오는 길 — open_namei 의 -ENOENT 가 다시 왼쪽부터", 14, K.ORANGE, True)
    d.flow(p, [
        ("sys_open", "open.c:157-160\n되돌리고 -2 반환"),
        ("EAX = -2", "system_call.s\n:95 → :121 → iret"),
        ("errno = 2", "lib/open.c:23\n래퍼가 부호 반전"),
        ("return -1", "lib/open.c:24"),
        ("perror", "\"open /nonexist: …\"\n→ fd 2"),
    ], y=8450, h=3400, title_size=16)
    d.banner(p, "바꾸는 것도 래퍼, errno 를 만드는 것도 래퍼 — 커널은 음수 하나(-ENOENT)만 돌려준다",
             y=12400, size=19)

    # ── 정리 44–47 ────────────────────────────────────────────
    # 44 흔한 오해
    p = d.slide("흔한 오해 바로잡기", K.S_WRAP,
                "계획 §8 — fs/open.c:148-149·154-155·196-200 · kernel/system_call.s:72-74 · kernel/sys.c · fs/open.c:19-22")
    cards_sz(d, p, [
        ("\"커널이 errno 를\n설정한다\"",
         "아니다 — 커널은 -EXXX 를 EAX 로 돌려줄 뿐.\nerrno 는 사용자 공간 래퍼가 쓴다(24장)."),
        ("\"src/lib 는\n0.11 의 libc 다\"",
         "아니다 — 커널 이미지에 링크되어 init() 만 쓰는 최소 라이브러리.\n사용자 프로그램은 게스트 libc(정체 확인 전)."),
        ("\"표에 칸이 있으면\n지원한다\"",
         "13개는 -ENOSYS 스텁 — rename·ptrace·ulimit·ustat …\nustat 은 fs/open.c 에 있어 빠뜨리기 쉽다."),
        ("\"오류 번호는\nPOSIX 와 같다\"",
         "fd 표·file_table 가득 → -EINVAL (EMFILE·ENFILE 아님), 잘못된 fd close → -EINVAL.\n"
         "범위 밖 번호 → -1 (ENOSYS 아님)."),
    ], y=4300, h=10200, t_size=17, b_size=16)

    # 45 현대 커널과의 차이
    p = d.slide("현대 커널과의 차이 — 규약은 같다", K.S_WRAP,
                "현대 Linux(x86-64, glibc) 와의 비교는 이 1장뿐 · 자세한 비교는 19회차 — Linux 0.11 설명에 현대 구현을 섞지 않는다")
    d.table(p, 1100, 4300, [6200, 12600, 12700], [
        ["축", "Linux 0.11", "현대 Linux"],
        ["커널의 실패 표현", "return -EXXX (EAX)", "같음 — return -EXXX (RAX)"],
        ["errno 설정 주체", "사용자 공간 래퍼 (_syscallN · lib/open.c)", "같음 — libc (glibc 등)"],
        ["오류로 보는 범위", "모든 음수 (__res >= 0 만 성공)", "-4095 .. -1 만 오류"],
        ["errno 의 수", "프로세스당 전역 하나 (스레드 없음)", "스레드마다 하나"],
        ["인자 최대", "3개 (_syscall3)", "6개"],
    ], row_h=1400, size=15)
    para(d, p, 1100, 13100, 31500, 1400,
         "\"커널은 음수, 라이브러리가 errno\" — 34년이 지나도 같은 약속이다. 바뀐 것은 경계의 세부뿐.", 16, K.TEAL)

    # 46 이해 확인 질문
    p = d.slide("이해 확인 질문", K.S_QUIZ,
                "4문항(계획 §6) · 근거: fs/open.c:196-197 · kernel/sys.c:41-44 · fs/fcntl.c:24-28,44 · kernel/system_call.s:72-74,81-82")
    qs = [
        ("Q1", "close(99) 를 호출하면 커널 반환값과 사용자가 보는 반환값·errno 는?",
         "정답 — sys_close 는 fd >= NR_OPEN(20) 이면 -EINVAL(-22) (open.c:196-197). _syscall1 래퍼가 "
         "errno = 22; return -1. POSIX 의 EBADF 가 아니다."),
        ("Q2", "직접 int $0x80 으로 eax=38 을 실행하면 errno 는 바뀌는가?",
         "정답 — 바뀌지 않는다. sys_rename(sys.c:41-44)은 -38 을 EAX 로 돌려줄 뿐, errno 에 쓰는 것은 "
         "래퍼의 errno = -__res(unistd.h:142 등)뿐이다."),
        ("Q3", "init() 의 두 dup(0) 이 1 과 2 를 돌려준다고 확신하는 근거는?",
         "정답 — 그 시점 filp[] 는 0 만 차 있고 dupfd 가 arg=0 부터 첫 빈 칸을 고른다(fcntl.c:44, 24-28). "
         "sys_open 도 같은 규칙(open.c:145-147)이라 첫 open 이 0."),
        ("Q4", "sys_rename 이 표에 있는데 왜 'rename 이 없다'인가? 번호 200 은 무엇이 다른가?",
         "정답 — return -ENOSYS 뿐인 스텁이라 표까지 가서 -38. 200 은 cmpl $nr_system_calls-1 / ja bad_sys_call"
         "(81-82)에서 걸려 표를 보지도 않고 -1(72-74) → errno 1(EPERM 처럼 보임)."),
    ]
    for i, (tag, q, a) in enumerate(qs):
        y = 4100 + i * 2680
        qbox(d, p, 1100, y, 31500, 2580, tag, q, K.TEAL, 14)
        d.text(p, 1450, y + 1780, 30800, 760, wrap_kr(a, 30500, 11), 11, K.MUTED)

    # 47 정리와 다음 회차
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "06회차 — 태스크와 스케줄링 · 파트 B «실행의 길» 계속 · lab/userprog/ 규칙은 다음 회차부터 계속 사용")
    cards_sz(d, p, [
        ("오늘 정리",
         "래퍼 = 번호 + 레지스터 + 부호 변환\n\n"
         "errno 는 사용자 공간 변수 — 커널은 음수만 돌려준다\n\n"
         "fd 0/1/2 는 init 이 만든 관례 (가장 낮은 빈 번호)\n\n"
         "72개 중 13개는 -ENOSYS 스텁"),
        ("06 예고 — 스케줄링",
         "pause() · read() 에서 기다리는 프로세스는 커널 안에서 무엇을 하고 있나?\n\n"
         "— sleep_on / schedule\n\nkernel/sched.c"),
        ("떠나기 전 확인",
         "· _syscall1 을 손으로 전개할 수 있는가 (19장)\n"
         "· -2 가 errno 2 가 되는 줄을 짚을 수 있는가 (21장)\n"
         "· 표 안 스텁(-38)과 표 밖(-1)을 구분하는가 (31·28장)\n\n"
         "시연 A·B·C 로 다시 확인"),
    ], y=4300, h=9900, t_size=18, b_size=16)
    d.banner(p, "open() 한 줄의 위쪽 절반(래퍼·errno)을 열었다 — 다음은 돌아오지 못하고 기다리는 프로세스", y=14500, size=18)


if __name__ == "__main__":
    K.run(globals())

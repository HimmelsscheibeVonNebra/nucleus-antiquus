#!/usr/bin/env python3
"""14회차 덱 — 파일 시스템: inode와 경로 탐색 (output/14-filesystem.pptx)

계획: materials/slide-plans/14-filesystem.md + 00-additions.md (보강 1장 · §3 앞부분 명세 ·
§4 다이어그램 — 18 탐색 커서·22 m_inode 슬롯·37 링크 수×참조 수 상태도 ·
16·26·39 비교표 · §5 캡처 3종(미확보 → 예상 출력 패널) · §6 이해 확인 · §8 오해 금지).
옛 12회차 제작분(scripts/make_12_filesystem.py)의 배경·경로 탐색·bmap 슬라이드를 재구성했고
fd·open 플래그·sys_read 분기는 15회차로 넘겼다. mkdir/link/unlink/rmdir/truncate는 신규.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A

SESSION = dict(
    no="14", total=49, slug="14-filesystem",
    part_no="E", part="«파일·저장»",
    title="14. 파일 시스템: inode와 경로 탐색",
    question='"/etc/rc"라는 문자열이 어떻게 디스크 블록이 되는가?',
    done=13,
    today_line='"/etc/rc" → inode → 블록 번호 · 이름을 만들고 지우는 mkdir·link·unlink·rmdir',
    next_lines=[
        "13 → 14   13회차 bread(dev, block)의 block — 그 번호를 namei·iget·bmap이 계산한다",
        "14 → 15   오늘 회색으로 둔 filp[fd] → file_table[] — fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가?",
        "10 exec의 namei · 11 do_exit의 iput — 지난 회차에 이름만 나온 함수가 오늘 본문",
    ],
    road_note=("13 버퍼 캐시 위에 14 파일 시스템 — 디스크 쪽(이름·inode·블록)만 다룬다. "
               "프로세스 쪽(fd·열린 파일·f_pos)은 15회차, 파이프 inode는 16회차."),
    STRUCT=dict(
        teal=["fs"],
        today=[("fs/namei.c", "namei·link·unlink"),
               ("fs/inode.c", "iget·bmap·iput"),
               ("fs/super.c", "mount_root"),
               ("fs/bitmap.c", "new_block·new_inode"),
               ("fs/file_dev.c", "file_read → bread")],
        flow='"/etc/rc" → namei·get_dir·find_entry → iget·read_inode → bmap → bread(13회차)',
        up="↑ inode·블록 번호",
        user='sh · cat /etc/rc · ln · rm · mkdir',
    ),
)

CHECKS = dict(
    captions={
        5: "src/include/unistd.h:98-100",
        7: "src/include/linux/fs.h:83-91",
        8: "src/include/linux/fs.h:93-105",
        9: "src/include/linux/fs.h:162-164",
        10: "src/fs/super.c:256-268",
        11: "src/fs/super.c:124-136",
        13: "src/fs/namei.c:237-248",
        14: "src/fs/namei.c:259-269",
        15: "src/fs/namei.c:133-149",
        16: "src/fs/namei.c:112-126",
        17: "src/fs/namei.c:278-294",
        19: "src/fs/inode.c:250-262",
        20: "src/fs/inode.c:300-312",
        21: "src/fs/inode.c:176-192",
        25: "src/fs/inode.c:77-88",
        28: "src/fs/bitmap.c:83-93",
        29: "src/fs/file_dev.c:24-33",
        32: "src/fs/namei.c:360-377",
        33: "src/fs/namei.c:186-200",
        34: "src/fs/namei.c:511-521",
        35: "src/fs/namei.c:763-777",
        36: "src/fs/namei.c:705-718",
        38: "src/fs/namei.c:642-659",
        40: "src/fs/truncate.c:47-64",
    },
    required=[
        "/etc/rc", "namei", "open_namei", "get_dir", "find_entry", "dir_namei", "match",
        "iget", "read_inode", "write_inode", "iput", "get_empty_inode", "bmap", "create_block",
        "i_zone", "dir_entry", "d_inode", "m_inode", "SUPER_MAGIC", "0x137F",
        "mount_root", "read_super", "s_firstdatazone", "s_imap", "s_zmap", "s_imount",
        "inode_table", "file_table", "i_count", "i_nlinks", "i_dirt", "MAY_EXEC", "permission",
        "new_block", "new_inode", "free_block", "free_inode", "add_entry", "file_read",
        "file_write", "bread", "brelse", "truncate", "free_ind", "free_dind", "구멍",
        "ROOT_INO", "NR_INODE", "NO_TRUNCATE", "sys_mkdir", "sys_mknod", "sys_link",
        "sys_unlink", "sys_rmdir", "empty_dir", "sys_rename", "-ENOSYS", "-EXDEV",
        "-ENOTEMPTY", "suser", "S_ISVTX", "umask", "do_execve", "dcache", "extent",
        "INODES_PER_BLOCK", "DIR_ENTRIES_PER_BLOCK", "find_first_zero", "clear_block",
        "262663", "15회차", "기존 기록", "names.c", "실측 아님",
    ],
    prereq=[
        ("bread", "src/fs/super.c:124-136"),
        ("dir_entry", "src/fs/namei.c:133-149"),
        ("i_zone", "src/fs/inode.c:77-88"),
        ("add_entry", "src/fs/namei.c:763-777"),
        ("i_nlinks", "src/fs/namei.c:705-718"),
    ],
    structure_nodes=["namei.c", "inode.c", "super.c", "bitmap.c", "file_dev.c",
                     "system_call.s"],
    capture_slides=[24, 31, 42],
)

CAP = "materials/14-filesystem/captures/"


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈한다. ASCII 단어 중간에서는 끊지 않는다."""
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


def slide(d, title, stage, note):
    assert K.text_width(note, 10) <= 2 * 29500 / 1.12, f"note too long: {title}"
    return d.slide(title, stage, note)


def para(d, p, x, y, w, h, text, size=16, color=K.PAPER, bold=False):
    d.text(p, x, y, w, h, wrap_kr(text, w * 0.95, size), size, color, bold)


def banner(d, p, text, y=14800, size=20, color=K.ORANGE):
    s = K.fit_size(text, size, 30500, min_size=15)
    if K.text_width(text, s) > 30500 / 1.12:
        text = wrap_kr(text, 30500 * 0.93, s)
    d.text(p, 1400, y, 30500, 1700, text, s, color, True)


def pane(d, p, x, y, w, h, caption, body, size=12, cap=K.TEAL):
    d.shape(p, x, y, w, h, 0x071A24)
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), cap)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, body, size, K.PAPER, mono=True)


def mono_fit(lines, w, h, start):
    def fits(s):
        return (1150 + len(lines) * s * 46 <= h - 150
                and max((len(l) * s * 21.5 for l in lines), default=0) <= w - 800)
    size = start
    while size > 8 and not fits(size):
        size -= 1
    return size


def auto_pane(d, p, x, y, w, h, caption, text, start=12, cap=K.TEAL):
    pane(d, p, x, y, w, h, caption, text, mono_fit(text.split("\n"), w, h, start), cap)


def ph_panel(d, p, x, y, w, h, body, name):
    """캡처 미확보 패널 — '예상 출력 — 실측 아님' + 캡처 예정 파일명."""
    d.shape(p, x, y, w, h, 0x071A24)
    cap = f"예상 출력 — 실측 아님 · 캡처 예정 {name}"
    d.text(p, x + 350, y + 250, w - 700, 600, cap,
           K.fit_size(cap, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450, body,
           mono_fit(body.split("\n"), w, h, 12), K.PAPER, mono=True)


def strip_c_comments(text):
    """C 주석(/* */, //)을 지우고 줄 구조는 유지한다. 문자열·문자 리터럴 안은 건드리지 않는다."""
    out, i, n, state = [], 0, len(text), None
    while i < n:
        ch, nx = text[i], text[i + 1] if i + 1 < n else ""
        if state == "block":
            if ch == "*" and nx == "/":
                state, i = None, i + 2
                continue
            if ch == "\n":
                out.append(ch)
            i += 1
            continue
        if state in ('"', "'"):
            out.append(ch)
            if ch == "\\":
                out.append(nx)
                i += 2
                continue
            if ch == state:
                state = None
            i += 1
            continue
        if ch == "/" and nx == "*":
            state, i = "block", i + 2
            continue
        if ch == "/" and nx == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch in ('"', "'"):
            state = ch
        out.append(ch)
        i += 1
    return "".join(out)


def c_lines(path, start, end, size):
    """deckkit.code_lines 대체 — deckkit은 '!'(as86 주석 표시)에서 줄을 잘라
    C의 '!' 연산자가 든 줄이 망가진다(보고 대상). 여기서는 C 주석만 지운다."""
    lines = strip_c_comments((K.ROOT / path).read_text()).splitlines()
    limit = min(76, 18000 // int(size * 27.5))
    shown = []
    for i in range(start, end + 1):
        entry = f"{i:3}  {lines[i - 1].expandtabs(4)}".rstrip()
        if len(entry) > limit:
            entry = entry[:limit - 2].rstrip() + " …"
        shown.append(entry)
    return shown


def code(d, p, path, a, b, x, y, w, size=9, extra=""):
    """코드 패널 (deckkit.code_panel과 같은 모양·캡션) — 높이는 줄 수로 계산."""
    h = 1750 + (b - a + 1) * size * 55
    assert y + h <= 14450, f"{path}:{a}-{b} panel bottom {y + h}"
    full = "src/" + path
    d.shape(p, x, y, w, h, 0x071A24)
    caption = f"{full}:{a}-{b}  / 인라인 주석 생략"
    if extra:
        caption += f"  ·  {extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450,
           "\n".join(c_lines(full, a, b, size)), size, K.PAPER, mono=True)
    return y + h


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
        d.text(p, x + 250, ty + 820, w - 500, h - (ty - y) - 900, l2,
               K.fit_size(l2.split("\n")[0], s2, w - 500, min_size=9), c2v)


def badge(d, p, x, y, w, text, fill=K.ORANGE, h=700, size=13):
    d.shape(p, x, y, w, h, fill)
    d.text(p, x + 150, y + (h - 520) // 2, w - 300, 520, text,
           K.fit_size(text, size, w - 300, min_size=9), K.INK, True)


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 320, w - 500, 500, tag, 15, tag_color, True)
    para(d, p, x + 250, y + 950, w - 500, h - 1150, body, size, K.PAPER)


def wtable(d, p, x, y, widths, rows, heights, size=13):
    """줄바꿈 표 — 셀 텍스트를 폭에 맞춰 감싼다. heights: 행별 높이(정수면 전 행 동일)."""
    if isinstance(heights, int):
        heights = [heights] * len(rows)
    heights = list(heights)
    for r, row in enumerate(rows):
        n = max(wrap_kr(c, (w - 440) * 0.93, size).count("\n") + 1 for c, w in zip(row, widths))
        heights[r] = max(heights[r], int(n * size * 44 + 330))
    assert y + sum(heights) <= 14450, f"table bottom {y + sum(heights)} {rows[0][0]} {heights}"
    cy = y
    for r, row in enumerate(rows):
        head = r == 0
        fill = K.TEAL if head else (0x183340 if r % 2 else 0x142E3A)
        cx = x
        for c, cell in enumerate(row):
            d.shape(p, cx, cy, widths[c], heights[r], fill)
            d.text(p, cx + 220, cy + 170, widths[c] - 440, heights[r] - 240,
                   wrap_kr(cell, (widths[c] - 440) * 0.93, size), size,
                   K.INK if head else K.PAPER, head)
            cx += widths[c]
        cy += heights[r]
    return cy


def lnx(d, p, y=14450):
    d.text(p, 29300, y, 3300, 450, "Linux 0.11", 9, K.MUTED)


# ── 본문 05–48 ────────────────────────────────────────────────
def populate(d):
    # 05 사용자 쪽 출발점
    p = slide(d, "사용자 쪽 출발점: 이름을 다루는 시스템 콜", K.S_CODE,
              "include/unistd.h:68-70, 78, 99-100 · fs/open.c:187-190 · fs/stat.c:40 — "
              "names.c는 수업용 lab 추가 프로그램(원본 src 아님)")
    auto_pane(d, p, 1100, 4300, 15200, 10100,
              "names.c — 수업용 lab 추가 프로그램 (원본 src/ 아님)",
              "#include <unistd.h>\n"
              "#include <fcntl.h>\n"
              "#include <sys/stat.h>\n"
              "#include <stdio.h>\n"
              "int main(void) {\n"
              "    struct stat st; int fd;\n"
              '    mkdir("/tmp/d", 0755);   /* root만 */\n'
              '    fd = creat("/tmp/d/a", 0644);\n'
              '    write(fd, "hi\\n", 3); close(fd);\n'
              '    link("/tmp/d/a", "/tmp/d/b");\n'
              '    unlink("/tmp/d/a");\n'
              '    stat("/tmp/d/b", &st);\n'
              '    printf("ino=%d nlink=%d size=%d\\n",\n'
              "        st.st_ino, st.st_nlink,\n"
              "        (int)st.st_size);\n"
              "    return 0;\n"
              "}", start=12)
    wtable(d, p, 16900, 4300, [3700, 4000, 8000], [
        ["호출", "번호 (unistd.h)", "커널 도착 함수"],
        ["mkdir", "39 (99)", "sys_mkdir — namei.c:463"],
        ["creat", "8 (68)", "sys_creat → sys_open → open_namei"],
        ["link", "9 (69)", "sys_link — namei.c:721"],
        ["unlink", "10 (70)", "sys_unlink — namei.c:663"],
        ["stat", "18 (78)", "sys_stat → namei (stat.c:40)"],
        ["rmdir", "40 (100)", "sys_rmdir — namei.c:587"],
    ], 880, size=12)
    code(d, p, "include/unistd.h", 98, 100, 16900, 10800, 15700, size=10,
         extra="38 rename은 -ENOSYS 스텁")
    banner(d, p, "모두 문자열을 받아 dir_namei 또는 namei부터 시작한다 — stat 출력 형식은 15회차")

    # 06 디스크 위의 배치
    p = slide(d, "디스크 위의 배치 (MINIX 1.0 형식)", K.S_BG,
              "fs/super.c:141-151 · fs/inode.c:303-304 · include/linux/fs.h:36-46, 55-56 — MINIX 1.0 형식 그대로")
    layout = [
        ("블록 0 — 부트 블록", None, None),
        ("블록 1 — 슈퍼 블록 · d_super_block (fs.h:146-155)",
         "s_ninodes · s_nzones · 비트맵 크기 · s_firstdatazone · s_magic", K.TEAL),
        ("블록 2 … — inode 비트맵 imap × s_imap_blocks", "비트맵 1블록 = 8192비트 — 사용 중 inode에 1", K.PAPER),
        ("다음 — 존 비트맵 zmap × s_zmap_blocks", "사용 중 데이터 블록(존)에 1", K.PAPER),
        ("inode 표 — d_inode 32B × INODES_PER_BLOCK(32)", "inode 번호는 이 표 안의 순번 (1부터)", K.ORANGE),
        ("s_firstdatazone … — 데이터 존", "파일 내용 · 디렉터리 엔트리 배열이 들어가는 곳", K.PAPER),
        ("… 마지막 블록 — 크기는 슈퍼 블록이 정한다", None, None),
    ]
    y = 4300
    for t, s, fill in layout:
        if fill is None:
            d.outline(p, 1100, y, 13600, 700, K.MUTED, 60)
            d.text(p, 1350, y + 130, 13100, 500, t, 12, K.MUTED)
            y += 780
        else:
            d.shape(p, 1100, y, 13600, 1150, fill)
            d.text(p, 1350, y + 90, 13100, 500, t, K.fit_size(t, 14, 13100), K.INK, True)
            d.text(p, 1350, y + 640, 13100, 450, s, 11, K.INK)
            y += 1230
    nbox(d, p, 15500, 4300, 17100, 1800, "s_magic != SUPER_MAGIC(0x137F) → 마운트 실패",
         "read_super 검사 — super.c:132-136 · fs.h:41", K.INK, K.TEAL, K.PAPER, s1=15, s2=12)
    nbox(d, p, 15500, 6300, 17100, 1800, "read_super — block=2에서 비트맵 bread 시작",
         "imap 블록 → zmap 블록 차례로 — super.c:141-151", K.INK, K.TEAL, K.PAPER, s1=15, s2=12)
    d.text(p, 14850, 6900, 700, 500, "◀", 16, K.TEAL, True)
    nbox(d, p, 15500, 8300, 17100, 2000, "read_inode 산식 — inode.c:303-304",
         "block = 2 + s_imap_blocks + s_zmap_blocks + (i_num-1)/32",
         K.INK, K.TEAL, K.PAPER, s1=15, s2=13)
    d.text(p, 14850, 8550, 700, 500, "◀", 16, K.TEAL, True)
    nbox(d, p, 15500, 10500, 17100, 1800, "존(zone) = 데이터 블록",
         "s_log_zone_size=0 — 존과 블록이 같다, 1024B", None, K.TEAL, K.TEAL, K.MUTED, s1=15, s2=12)
    para(d, p, 1100, 12350, 13600, 2100,
         "1블록 1024B — inode 32개(fs.h:55) · dir_entry 64개(fs.h:56). "
         "이 배치가 오늘 모든 산식의 기준이다.", 15)
    para(d, p, 15500, 12500, 17100, 1900,
         "부팅 때 본 \"N/M free blocks\"(10장)는 zmap 비트를, \"free inodes\"는 imap 비트를 센 결과다.",
         14, K.MUTED)
    lnx(d, p)
    banner(d, p, "문자열이 아니라 번호의 세계 — 슈퍼 블록이 배치를, inode 번호가 표 안 위치를 정한다")

    # 07 구조체: 디스크 형식
    p = slide(d, "구조체: 디스크 형식", K.S_CODE,
              "include/linux/fs.h:55-56, 83-91, 146-155, 157-160 · fs/super.c:248-249 — 디스크에 있는 그대로")
    code(d, p, "include/linux/fs.h", 83, 91, 1100, 4300, 15700, extra="d_inode 32B")
    code(d, p, "include/linux/fs.h", 146, 155, 17800, 4300, 14800, size=8, extra="d_super_block")
    code(d, p, "include/linux/fs.h", 157, 160, 1100, 10650, 15700, extra="dir_entry 16B")
    para(d, p, 17800, 10700, 14800, 3700,
         "d_inode 32B = mode 2 + uid 2 + size 4 + time 4 + gid 1 + nlinks 1 + zone[9] 18 — 시간은 i_time 하나.\n"
         "dir_entry 16B = inode 번호 2B + 이름 14B — 디렉터리는 이 배열.\n"
         "1블록에 inode 32개·엔트리 64개(fs.h:55-56) · 32B가 아니면 panic(super.c:248-249).", 12)
    banner(d, p, "디스크 형식은 세 가지 — 슈퍼 블록·inode·디렉터리 엔트리 · 이름은 dir_entry에만 있다")

    # 08 구조체: 메모리 형식
    p = slide(d, "구조체: 메모리 형식", K.S_CODE,
              "include/linux/fs.h:93-114, 124-144 · fs/inode.c:307-309 — 디스크의 i_time 자리가 메모리에서는 i_mtime")
    code(d, p, "include/linux/fs.h", 93, 105, 1100, 4300, 15200)
    code(d, p, "include/linux/fs.h", 106, 114, 16900, 4300, 15700, extra="메모리 전용")
    code(d, p, "include/linux/fs.h", 133, 138, 16900, 9300, 15700, extra="super_block 메모리부")
    d.shape(p, 1100, 12700, 7500, 1700, K.TEAL)
    d.text(p, 1350, 12820, 7000, 450, "d_inode와 같은 앞 32B", 14, K.INK, True)
    d.text(p, 1350, 13450, 7000, 450, "read_inode가 덮어씀 (307-309)", 11, K.INK)
    d.shape(p, 8800, 12700, 7500, 1700, K.PAPER)
    d.text(p, 9050, 12820, 7000, 450, "m_inode 확장 필드 (101-113)", 14, K.INK, True)
    d.text(p, 9050, 13450, 7000, 450, "i_dev·i_num·i_count·i_dirt …", 11, K.INK)
    banner(d, p, "read_inode:307-309 — 앞 32B만 덮어쓴다 · s_imap/s_zmap은 비트맵 버퍼를 계속 붙든다(11장)")

    # 09 오늘의 두 표와 15회차의 표
    p = slide(d, "오늘의 두 표와 15회차의 표", K.S_BG,
              "include/linux/fs.h:162-164 · fs/inode.c:15 · fs/super.c:27 — 오른쪽(디스크 쪽)만 진하게, 왼쪽은 15회차")
    boxes = [
        ("filp[fd]", "태스크마다 · NR_OPEN 20", None),
        ("file_table[64]", "열린 파일 · f_pos", None),
        ("inode_table[32]", "fs/inode.c:15 · i_count", K.TEAL),
        ("디스크", "inode 블록 · 데이터 블록", K.TEAL),
    ]
    for i, (t, s, fill) in enumerate(boxes):
        x = 1100 + i * 8000
        if fill is None:
            nbox(d, p, x, 4700, 6500, 2600, t, s, None, K.MUTED, K.MUTED, K.MUTED, s1=17, s2=12)
            badge(d, p, x + 3800, 4200, 2700, "15회차", K.MUTED, 600, 12)
        else:
            nbox(d, p, x, 4700, 6500, 2600, t, s, fill, s1=17, s2=12)
        if i < 3:
            d.text(p, x + 6650, 5500, 1200, 800, "→", 24,
                   K.MUTED if i < 1 else K.TEAL, True)
    nbox(d, p, 17100, 8000, 6500, 2400, "super_block[8]", "fs/super.c:27 · imap/zmap 버퍼",
         K.PAPER, s1=17, s2=12)
    d.text(p, 23750, 8700, 1200, 800, "↗", 24, K.TEAL, True)
    code(d, p, "include/linux/fs.h", 162, 164, 1100, 8000, 15200, size=10)
    para(d, p, 25100, 8000, 7500, 3000,
         "오늘의 범위 — 이름 → inode → 블록. 두 표 모두 전역 하나씩.", 14)
    para(d, p, 1100, 11700, 31500, 2600,
         "경계 문장: 오늘은 이름 → inode → 블록, 다음 시간(15회차)은 fd → 열린 파일 → inode. "
         "file_table과 filp는 회색으로 두고 f_pos·f_count·open 플래그는 언급만 한다.", 15)
    lnx(d, p)
    banner(d, p, "inode_table 32칸과 super_block 8칸 — 오늘 커널이 디스크 파일 시스템을 기억하는 전부")

    # 10 부팅 때 만들어진 초기 상태
    p = slide(d, "부팅 때 만들어진 초기 상태", K.S_CODE,
              "fs/super.c:242-281 · kernel/blk_drv/hd.c:157 — 13회차 sys_setup → mount_root · 오른쪽은 기존 기록 build/boot.png")
    code(d, p, "fs/super.c", 256, 268, 1100, 4300, 15200, extra="iget(ROOT_DEV, 1)")
    para(d, p, 1100, 12700, 15200, 1700,
         "248-249 d_inode 32B 검사 · 250-251 file_table 초기화(15회차) · "
         "265 i_count += 3 — s_isup·s_imount·pwd·root 네 곳이 참조.", 13)
    d.picture(p, str(K.ROOT / "build" / "boot.png"), 16900, 4800, 15700, 6900, tag="기존 기록")
    para(d, p, 16900, 11900, 15700, 2500,
         "\"46081/60000 free blocks\" · \"19232/20000 free inodes\" — 274·280줄 printk. "
         "기존 기록: lab/ 빌드 · QEMU i386 · 수정 있음(부팅 문구) · 2026-11-08.", 13)
    banner(d, p, "모든 경로 탐색의 출발점 — current->root = current->pwd = inode 1 (267-268)")

    # 11 read_super
    p = slide(d, "코드: read_super", K.S_CODE,
              "fs/super.c:100-165 — 빈 슬롯 → bread(dev,1) → magic 검사 → 비트맵 블록 bread · 0번 비트 예약(161-162)")
    code(d, p, "fs/super.c", 124, 136, 1100, 4300, 15200, extra="블록 1 · magic 0x137F")
    code(d, p, "fs/super.c", 141, 152, 16900, 4300, 15700, extra="block=2부터 비트맵")
    d.shape(p, 16900, 12000, 4400, 1900, K.PAPER)
    d.text(p, 17150, 12150, 3900, 450, "super_block", 13, K.INK, True)
    d.text(p, 17150, 12700, 3900, 450, "s_imap · s_zmap", 11, K.INK)
    for i in range(4):
        d.text(p, 21500 + i * 2800, 12100, 2700, 400, "→", 13, K.TEAL, True)
        d.shape(p, 21600 + i * 2800, 12500, 2500, 1100, K.TEAL)
        d.text(p, 21650 + i * 2800, 12650, 2400, 500, f"버퍼 {i}", 12, K.INK, True)
    para(d, p, 1100, 12650, 15200, 1800,
         "brelse하지 않고 보관 — 슈퍼 블록이 평생 붙드는 버퍼. "
         "s_imap[0]·s_zmap[0]의 0번 비트는 |= 1로 예약(161-162).", 13)
    banner(d, p, "비트맵은 디스크 블록 그 자체 — 버퍼 캐시 위에 올려 두고 커널이 비트를 직접 바꾼다")

    # 12 호출 순서도
    p = slide(d, '호출 순서도: namei("/etc/rc")', K.S_BG,
              "fs/namei.c:228-330 · fs/inode.c:244-312 — 상태 변화도가 아니라 호출 순서다 · 데이터 변화는 18·22장")
    chain = [
        ("namei (namei.c:303)", "경로 → inode 하나", K.PAPER, 850),
        ("dir_namei (namei.c:278)", "마지막 구성 요소 분리", K.PAPER, 850),
        ("get_dir (namei.c:228)", "'/' → current->root (inode 1)", K.PAPER, 850),
        ("구성 요소마다 반복", "find_entry(91) → bread(디렉터리 블록)\n"
         "iget(244) → read_inode(294) → bread(inode 블록)", K.ORANGE, 2400),
        ('find_entry("rc") → iget', "315·324 — de->inode = m", K.PAPER, 850),
        ("i_atime · i_dirt=1 → 반환", "namei.c:326-327", K.TEAL, 850),
    ]
    y = 4300
    for i, (l1, l2, fill, h) in enumerate(chain):
        if fill is K.ORANGE:
            nbox(d, p, 1100, y, 14000, h, l1, l2, fill, s1=16, s2=12)
        else:
            nbox(d, p, 1100, y, 14000, h, l1, None, fill, s1=15)
            d.text(p, 15600, y + 180, 6000, 700, l2, 12, K.MUTED)
        if i < len(chain) - 1:
            d.text(p, 7500, y + h - 60, 900, 450, "↓", 16, K.ORANGE, True)
        y += h + 300
    nbox(d, p, 22000, 4300, 10600, 1750, "13회차 — bread(dev, block)",
         "fs/buffer.c — 디스크 읽기는 모두 여기로", K.TEAL, s1=15, s2=12)
    para(d, p, 22000, 6300, 10600, 3300,
         "이 흐름 안의 bread 두 곳 — find_entry:129(디렉터리 블록) · read_inode:305(inode 블록). "
         "실제 디스크 I/O는 캐시 미스일 때만(13회차).", 14)
    para(d, p, 22000, 9700, 10600, 4700,
         "같은 길을 쓰는 곳 — open_namei(350) · do_execve(exec.c:199) · sys_stat(stat.c:40) · "
         "sys_chdir(open.c) · sys_link(729·736) · sys_unlink(671) · sys_mkdir(473) · sys_rmdir(597).", 14,
         K.MUTED)
    banner(d, p, "경로 탐색 = 디렉터리 블록 읽기와 inode 블록 읽기의 반복 — 그 둘뿐이다")

    # 13 get_dir 시작점
    p = slide(d, "코드: get_dir 시작점", K.S_CODE,
              "fs/namei.c:228-248 — root·pwd 검사 · 첫 글자 '/' 판정 · 참조 하나 빌림")
    code(d, p, "fs/namei.c", 237, 248, 1100, 4300, 19700, extra="248 i_count++ — 탐색 동안 붙든다")
    para(d, p, 22000, 4300, 10000, 5400,
         "root·pwd가 없으면 panic — 부팅 때 mount_root가 만든 것(10장).\n\n"
         "첫 글자가 '/' → current->root, 아니면 current->pwd — 절대·상대 경로가 여기서 갈린다. "
         "빈 문자열은 NULL.\n\n248 inode->i_count++ — 탐색하는 동안 회수되지 않게 참조 하나를 빌린다.", 14)
    d.text(p, 22000, 10000, 10000, 500, "경로 문자열은 사용자 공간에 있다 (4회차)", 13, K.TEAL, True)
    nbox(d, p, 22000, 10600, 10000, 1300, '사용자 DS — pathname "/etc/rc"', None, K.PAPER, s1=13)
    d.text(p, 22200, 11950, 9600, 400, "↓ get_fs_byte — %fs 세그먼트로 한 글자씩", 12, K.ORANGE, True)
    nbox(d, p, 22000, 12450, 10000, 1100, "커널 — 글자 단위로 판정", None, K.TEAL, s1=13)
    para(d, p, 22000, 13700, 10000, 800, "match()의 fs repe cmpsb도 같은 이유 (63-78).", 12, K.MUTED)
    banner(d, p, "get_fs_byte — 커널은 사용자 포인터를 직접 역참조하지 않는다 (4회차 fs 세그먼트)")

    # 14 get_dir 반복
    p = slide(d, "코드: get_dir 반복", K.S_CODE,
              "fs/namei.c:249-269 · permission(40-54) — 디렉터리인지·MAY_EXEC 검사 후 구성 요소별 반복")
    code(d, p, "fs/namei.c", 249, 258, 1100, 4300, 12800, extra="권한 검사")
    code(d, p, "fs/namei.c", 259, 269, 14700, 4300, 17900, extra="find_entry → iget")
    pairs = [
        ("빌림 — 248", "root.i_count +1", K.TEAL),
        ("find_entry — 129", "bread → bh b_count 1", K.PAPER),
        ("돌려줌 — 265-266", "brelse(bh) · iput(root)", K.PAPER),
        ("다시 빌림 — 267", "iget(idev, inr) → etc", K.ORANGE),
    ]
    for i, (t, s, fill) in enumerate(pairs):
        x = 1100 + i * 8050
        nbox(d, p, x, 11700, 7300, 2400, t, s, fill, s1=14, s2=12)
        if i < 3:
            d.text(p, x + 7400, 12400, 700, 600, "→", 20, K.TEAL, True)
    banner(d, p, "빌리고 → 돌려주고 → 다시 빌린다 · 257-258: 마지막 구성 요소는 처리하지 않고 반환")

    # 15 find_entry와 match
    p = slide(d, "코드: find_entry와 match", K.S_CODE,
              "fs/namei.c:91-153 · match(63-78) — 스캔 루프 발췌 · '..' 처리(112-126)는 다음 장 비교표")
    code(d, p, "fs/namei.c", 133, 149, 1100, 4300, 15200, size=8, extra="스캔 루프")
    code(d, p, "fs/namei.c", 67, 77, 16900, 4300, 15700, extra="match — fs ; repe ; cmpsb")
    para(d, p, 16900, 11600, 15700, 2800,
         "104-105 14자 초과는 잘림(NO_TRUNCATE 미정의, 27) · 107 entries = i_size/16 · "
         "127-130 i_zone[0] 블록 bread · 137 블록 끝마다 bmap(*dir, i/64) · "
         "67 de->inode==0 빈 칸은 건너뜀 · 144-146 버퍼를 잡은 채 반환.", 13)
    banner(d, p, "64칸씩 선형 탐색 — 찾으면 버퍼를 잡은 채 돌려주고, brelse는 호출자 몫(265·322)")

    # 16 비교: '..' 처리
    p = slide(d, "비교: find_entry의 '..' 처리 (세 경우 전부)", K.S_CMP,
              "fs/namei.c:112-126 — '..'를 특별 취급하는 경우 전부 · 그 밖의 이름은 블록 스캔으로만 찾는다")
    code(d, p, "fs/namei.c", 112, 126, 1100, 4300, 15200, extra="'..' 특수 처리")
    wtable(d, p, 16900, 4300, [3600, 5600, 6500], [
        ["경우", "조건 (줄)", "결과"],
        ["일반 디렉터리", "아래 두 조건 모두 아님", "블록 안 '..' 엔트리 그대로 → 부모 inode 번호"],
        ["프로세스의 root", "*dir == current->root (114)",
         "namelen = 1 (115) → '.'으로 바뀌어 자기 자신 — root 위로 못 올라감"],
        ["마운트된 FS의 루트", "i_num == ROOT_INO (116) · sb->s_imount 있음 (119-120)",
         "iput(*dir) → *dir = s_imount, i_count++ (121-123) → 마운트 지점의 '..'"],
    ], [900, 2100, 2700, 3200], size=12)
    para(d, p, 16900, 13300, 15700, 1100,
         "마운트 지점으로 내려갈 때는 iget이 i_mount를 보고 바꿔 탄다(19장).", 13, K.MUTED)
    lnx(d, p)
    banner(d, p, "'..' 하나에 세 갈래 — 일반 · 자기 root · 마운트 경계")

    # 17 dir_namei와 namei
    p = slide(d, "코드: dir_namei와 namei", K.S_CODE,
              "fs/namei.c:278-294, 313-329 — get_dir로 마지막 디렉터리, basename은 호출자의 find_entry가")
    code(d, p, "fs/namei.c", 278, 294, 1100, 4300, 15200, size=8, extra="마지막 '/' 뒤가 basename")
    code(d, p, "fs/namei.c", 313, 329, 16900, 4300, 15700, size=8, extra="'/usr/' 특례 · i_atime")
    banner(d, p, "호출처 — do_execve(exec.c:199) · sys_stat(stat.c:40) · sys_chdir · sys_mount(super.c:206·214)")

    # 18 상태도: 경로 탐색 커서
    p = slide(d, '상태 변화도: 경로 탐색 커서 "/etc/rc"', K.S_STATE,
              "fs/namei.c:228-330 · fs/inode.c:244-292 — 상태 = (현재 디렉터리 inode, 남은 문자열, 빌린 참조) · k·m은 기호")
    nodes = [
        ('(root #1, "etc/rc")', "root.i_count +1 (248)", "mount_root가 만든\ncurrent->root"),
        ('(etc #k, "rc")', "etc.i_count = 1", "find_entry·iget으로\n교체된 커서"),
        ("etc #k · basename", "namelen = 2", "dir_namei 반환 —\n문자열 끝(257-258)"),
        ("(rc #m)", "m.i_count = 1", "namei 반환 —\ni_atime 갱신(326)"),
    ]
    xs = [1100, 9400, 17700, 26000]
    for i, (title, ref, note) in enumerate(nodes):
        x = xs[i]
        fill = K.PAPER if i in (1, 2) else K.TEAL
        d.shape(p, x, 6600, 6400, 2500, fill)
        d.text(p, x + 250, 6700, 5900, 550, title, K.fit_size(title, 16, 5900), K.INK, True)
        d.text(p, x + 250, 7350, 5900, 500, ref, 13, K.INK)
        d.text(p, x + 250, 7900, 5900, 900, note, 11, K.INK)
        d.text(p, x, 9300, 6400, 800, "유지 조건 — 디렉터리 + MAY_EXEC", 11, K.TEAL, True)
    trans = [
        (7000, 'find_entry("etc", 3)', 'root.i_zone[0] 블록에서\n{inode=k, "etc"} 적중',
         "brelse(bh) 265 · iput(root) 266\niget(dev,k) 267 → 1", 8050),
        (15300, "get_dir — 문자열 끝", "'/'가 더 없으면 현재 inode\n반환 (257-258)",
         "참조 그대로 — etc.i_count=1\n버퍼 없음", 16350),
        (23600, 'find_entry("rc", 2)', 'etc.i_zone[0] 블록에서\n{inode=m, "rc"} 적중',
         "brelse 322 · iput(etc) 323\niget(dev,m) 324", 24650),
    ]
    for x, t1, t2, chg, ax in trans:
        d.text(p, x, 4300, 6900, 500, t1, 14, K.ORANGE, True)
        d.text(p, x, 4850, 6900, 1100, t2, 11, K.PAPER)
        d.text(p, ax, 7250, 900, 700, "→", 26, K.ORANGE, True)
        d.text(p, x, 10200, 6900, 500, "변경 데이터", 11, K.TEAL, True)
        d.text(p, x, 10650, 6900, 1100, chg, 11, K.PAPER)
    para(d, p, 1100, 12100, 31500, 2000,
         "구성 요소 하나가 처리될 때마다 커서의 inode가 바뀌고, 참조는 iput·iget 쌍으로 정확히 맞춰진다. "
         "실제 k·m 값은 시연 A(24장)에서만 — 루트 이미지마다 다르다.", 14)
    lnx(d, p)
    banner(d, p, '"/etc/rc"는 find_entry 두 번 — root와 etc의 디렉터리 블록을 하나씩 읽을 뿐', 14600, 18)

    # 19 iget
    p = slide(d, "코드: iget", K.S_CODE,
              "fs/inode.c:244-292 · get_empty_inode(194-226) — 빈 슬롯을 먼저 확보하고 선형 탐색")
    code(d, p, "fs/inode.c", 250, 262, 1100, 4300, 15200, size=8, extra="빈 슬롯 먼저 확보")
    code(d, p, "fs/inode.c", 263, 280, 16900, 4300, 15700, size=8, extra="i_mount → ROOT_INO로")
    d.text(p, 1100, 12000, 15200, 500, "inode_table[32] — 선형 탐색 (해시 없음)", 13, K.TEAL, True)
    for i in range(32):
        x = 1100 + i * 460
        if i == 7:
            d.shape(p, x, 12650, 430, 700, K.ORANGE)
        elif i == 15:
            d.shape(p, x, 12650, 430, 700, K.TEAL)
        elif i % 3:
            d.shape(p, x, 12650, 430, 700, K.PAPER)
        else:
            d.outline(p, x, 12650, 430, 700, K.MUTED, 40)
    d.text(p, 1100, 13500, 15200, 500,
           "주황 = 적중(i_count++ 262) · 청록 = i_mount → 재탐색 · 빈 칸 = empty", 11, K.PAPER)
    para(d, p, 16900, 12500, 15700, 1900,
         "못 찾으면 empty에 i_dev·i_num을 넣고 read_inode(287-290). 찾았으면 empty를 iput(281-282).", 13)
    banner(d, p, "32슬롯뿐 — 잠들 수 있는 get_empty_inode를 먼저 얻어 두고(250) 표를 다시 훑는다")

    # 20 read_inode · write_inode
    p = slide(d, "코드: read_inode와 write_inode", K.S_CODE,
              "fs/inode.c:294-338 — 같은 산식, 반대 방향 복사 · 06장 디스크 배치의 inode 표 위치")
    code(d, p, "fs/inode.c", 300, 312, 1100, 4300, 15200, extra="lock → 산식 → bread → 32B 복사")
    d.shape(p, 16900, 4300, 15700, 1900, K.TEAL)
    d.text(p, 17200, 4420, 15100, 700, "block = 2 + s_imap_blocks + s_zmap_blocks", 16, K.INK, True)
    d.text(p, 17200, 5150, 15100, 800, "        + (i_num-1)/32  ·  위치 (i_num-1)%32", 16, K.INK, True)
    code(d, p, "fs/inode.c", 327, 335, 16900, 6400, 15700, extra="write_inode — 반대 방향")
    para(d, p, 1100, 12700, 15200, 1700,
         "307-309 — 앞 32B만 덮어쓴다(08장). i_count·i_dev 등 메모리 필드는 그대로.", 13)
    para(d, p, 16900, 12800, 15700, 1600,
         "334 bh->b_dirt=1 · 335 i_dirt=0 — 실제 디스크 기록은 13회차 지연 쓰기.", 13)
    banner(d, p, "inode 번호는 순번, 블록 번호는 산식의 결과 — 두 번호를 혼동하지 않는다 (46장 오해 1)")

    # 21 iput
    p = slide(d, "코드: iput", K.S_CODE,
              "fs/inode.c:150-192 — 앞부분 특례(154-174)는 오른쪽 · 11회차 do_exit의 iput 세 번과 연결")
    code(d, p, "fs/inode.c", 176, 192, 1100, 4300, 15200, size=8, extra="분기 3갈래")
    steps = [
        ("i_pipe? — 157-166", "파이프 특례 — 16회차", None),
        ("i_dev==0? — 167-170", "감소만", None),
        ("S_ISBLK? — 171-174", "sync_dev(i_zone[0])", None),
        ("i_count>1 → 감소만", "176-179", K.PAPER),
        ("i_nlinks==0 → 회수", "truncate + free_inode — 180-183", K.ORANGE),
        ("i_dirt → write_inode", "후 goto repeat — 185-188", K.PAPER),
    ]
    d.text(p, 17200, 4150, 15400, 500, "iput 분기 결정 트리 (위에서부터)", 14, K.TEAL, True)
    y = 4700
    for t, s, fill in steps:
        if fill is None:
            d.outline(p, 17200, y, 15400, 1050, K.MUTED, 60)
            d.text(p, 17450, y + 140, 7000, 450, t, 13, K.MUTED, True)
            d.text(p, 25000, y + 140, 7400, 450, s, 12, K.MUTED)
        else:
            d.shape(p, 17200, y, 15400, 1050, fill)
            d.text(p, 17450, y + 140, 7000, 450, t, 13, K.INK, True)
            d.text(p, 25000, y + 140, 7400, 450, s, 12, K.INK)
        y += 1200
    para(d, p, 17200, y + 100, 15400, 2000,
         "11회차 do_exit이 pwd·root·executable에 iput 세 번. 오늘은 회수 분기(180-183)가 주인공 — 37장 상태도.", 13)
    banner(d, p, "i_count가 0이 되면 슬롯은 get_empty_inode의 재사용 후보 — 링크 수 0이면 디스크에서도 회수")

    # 22 상태도: m_inode 슬롯
    p = slide(d, "상태 변화도: m_inode 슬롯", K.S_STATE,
              "fs/inode.c:150-338 · fs/namei.c:248, 326-327, 713 — 열린 파일에 의한 공유는 15회차가 화살표를 더한다")
    st = [
        ("비어 있음", "i_count=0", None, K.MUTED),
        ("읽는 중", "i_lock=1", "read_inode 진행", K.ORANGE),
        ("메모리 상주", "i_count = 1", "단독 참조", K.TEAL),
        ("공유", "i_count >= 2", "iget 적중 · get_dir", K.TEAL),
        ("반납 중", "iput 진행", "write_inode · truncate", K.ORANGE),
    ]
    xs20 = [1100, 7750, 14400, 21050, 27700]
    for i, (t, s, s2, col) in enumerate(st):
        x = xs20[i]
        if col is K.MUTED:
            d.outline(p, x, 4500, 4900, 1800, K.MUTED, 70)
            d.text(p, x + 200, 4720, 4500, 500, t, 15, K.MUTED, True)
            d.text(p, x + 200, 5240, 4500, 600, s, 11, K.MUTED)
        else:
            d.shape(p, x, 4500, 4900, 1800, col)
            d.text(p, x + 200, 4720, 4500, 500, t, 15, K.INK, True)
            d.text(p, x + 200, 5240, 4500, 600, s, 11, K.INK)
        if s2:
            d.text(p, x + 200, 5780, 4500, 400, s2, 10, K.INK)
    badge(d, p, 15200, 3880, 3400, "* i_dirt=1 더러움", K.PAPER, 550, 11)
    badge(d, p, 21850, 3880, 3400, "* i_dirt=1 더러움", K.PAPER, 550, 11)
    tl = [
        (4100, "get_empty_inode\n194-226", "memset 0 · i_count=1"),
        (10750, "read_inode\n294-312", "32B 복사 · unlock"),
        (17400, "iget 적중 262\nget_dir 248", "i_count ++"),
        (24050, "iput — i_count>1\n감소만 (176-178)", "i_count −− → 상주로"),
    ]
    for x, t, c in tl:
        d.text(p, x, 6420, 4900, 800, t, 10, K.ORANGE, True)
        d.text(p, x, 7350, 4900, 500, c, 10, K.PAPER)
    for ax in (6300, 12950, 19600, 26250):
        d.text(p, ax, 5050, 800, 600, "→", 18, K.ORANGE, True)
    d.outline(p, 21050, 7900, 11550, 600, K.MUTED, 40)
    d.text(p, 21250, 7960, 11200, 450, "- - → 열린 파일(f_inode)·fork 공유 — 15회차", 11, K.MUTED)
    para(d, p, 1100, 8700, 31500, 1500,
         "더러움 원인 — file_write(77) · namei 326-327(atime) · unlink 713-714(i_nlinks--) · mkdir/link. "
         "반납 중 → 비어 있음 — i_nlinks==0이면 truncate+free_inode(180-183), i_dirt면 write_inode 후 repeat(185-188).",
         12, K.ORANGE, True)
    wtable(d, p, 1100, 10100, [4400, 9400, 9000, 8700], [
        ["전환", "원인 (inode.c)", "변경 데이터", "유지 조건"],
        ["비어 → 읽는 중", "get_empty_inode · iget 287-290", "i_dev·i_num · i_count=1", "i_count>0 슬롯은 재사용 안 함(205)"],
        ["읽는 중 → 상주", "read_inode 300-311", "디스크 inode 32B · i_lock=0", "잠금 중엔 wait_on_inode"],
        ["상주 ↔ 공유", "iget 262 · get_dir 248 · iput 176-178", "i_count ±1 · i_dirt=1", "i_count = 붙든 곳의 수"],
        ["상주 → 반납 → 비어", "iput 180-191", "write_inode · 회수 시 비트맵", "i_nlinks==0이면 디스크에서도 삭제"],
    ], 820, size=11)
    lnx(d, p, 14500)

    # 23 시연 A 계획
    p = slide(d, '시연 A 계획: namei("/etc/rc")', K.S_DEMO,
              "fs/namei.c:91-410 · fs/inode.c:244-292 — lab/ QEMU i386 + GDB · lab 심볼은 _ 접두 없음 · 줄 번호는 lab에서 list로 확인")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — /etc/rc 경로 탐색 계획",
              "(gdb) b open_namei ; c   # 게스트 셸: cat /etc/rc\n"
              "#  셸의 execve(\"/bin/cat\")가 먼저 namei로 bin·cat을 찾는다\n"
              "#  → open_namei 이후의 find_entry만 본다\n"
              "(gdb) b find_entry ; b iget ; c\n"
              "(gdb) p (*dir)->i_num     # 1 — root\n"
              "(gdb) p namelen           # 3 — \"etc\"\n"
              "#  x/s name 은 커널 DS 기준 — 엉뚱한 곳을 볼 수 있다\n"
              "(gdb) b namei.c:145 ; c   # 적중 직후\n"
              "(gdb) p *de               # {inode=k, name=\"etc\"}\n"
              "(gdb) c                   # iget(dev, k) → 다음 find_entry\n"
              "(gdb) p (*dir)->i_num ; p namelen   # k, 2\n"
              "(gdb) c ; p *de           # {inode=m, name=\"rc\"}\n"
              "(gdb) c                   # iget(dev, m)\n"
              "(gdb) finish              # open_namei 반환 직전까지\n"
              "(gdb) p *inode            # i_num=m · i_size · i_zone[0]=z", start=11)
    para(d, p, 22000, 4300, 10000, 10100,
         "관찰 포인트\n\n"
         "· find_entry 1회차 — root(i_num=1)에서 \"etc\" 적중 → k\n"
         "· 2회차 — etc(k)에서 \"rc\" 적중 → m\n"
         "· iget 진입 dev·nr\n"
         "· 결과 inode — i_mode·i_size·i_zone[0]=z\n\n"
         "18장 상태도의 기호 k·m·z를 이 값으로 채운다.\n\n"
         "값은 lab 루트 이미지 기준 — 다른 이미지에서는 다르다.", 14)
    banner(d, p, "fs 세그먼트 함정 — 경로 문자열은 x/s 대신 namelen·de->name(커널 버퍼)으로 확인")

    # 24 시연 A 캡처
    p = slide(d, "시연 A 캡처", K.S_DEMO,
              "lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 캡처 날짜(예정) — " + CAP +
              "01-03 · k·m·z는 예시 값(실측 아님)")
    ph_panel(d, p, 1100, 4300, 10100, 10100,
             "# 1회차 — root에서 \"etc\"\n"
             "(gdb) p (*dir)->i_num\n"
             "$1 = 1        # root\n"
             "(gdb) p namelen\n"
             "$2 = 3        # \"etc\"\n"
             "(gdb) b namei.c:145\n"
             "(gdb) c\n"
             "(gdb) p *de\n"
             "$3 = {inode = 6,\n"
             "      name = \"etc\"}\n"
             "#  k = 6 (예시)",
             "01-find-entry-etc.png")
    ph_panel(d, p, 11800, 4300, 10100, 10100,
             "# 2회차 — etc(k)에서 \"rc\"\n"
             "(gdb) c\n"
             "(gdb) p (*dir)->i_num\n"
             "$4 = 6        # etc\n"
             "(gdb) p namelen\n"
             "$5 = 2        # \"rc\"\n"
             "(gdb) c ; p *de\n"
             "$6 = {inode = 15,\n"
             "      name = \"rc\"}\n"
             "(gdb) p dev ; p nr\n"
             "$7 = 769 ; $8 = 15\n"
             "#  m = 15 (예시)",
             "02-find-entry-rc.png")
    ph_panel(d, p, 22500, 4300, 10100, 10100,
             "# open_namei 결과 inode\n"
             "(gdb) finish\n"
             "(gdb) p *inode\n"
             "$9 = {i_mode = 0100644,\n"
             "      i_size = 814,\n"
             "      i_num = 15,\n"
             "      i_zone = {165, ...},\n"
             "      i_count = 1, ...}\n"
             "#  z = i_zone[0] = 165\n"
             "#  (예시 — 실측 아님)\n"
             "#  18장 상태도에 대입",
             "03-open-namei-inode.png")
    para(d, p, 1100, 14600, 31500, 1600,
         "왼쪽부터 01·02·03 — 탐색한 디렉터리의 i_num(1 → k), 각 회차 de->inode(k → m), 결과 inode의 "
         "i_zone[0]=z. i_mode 0100644 = 일반 파일 · 0644.", 13)

    # 25 bmap
    p = slide(d, "코드: bmap — 직접·단일 간접·이중 간접", K.S_CODE,
              "fs/inode.c:72-148 — 파일 안 블록 번호를 i_zone 지도로 디스크 블록 번호로 · 구간 비교는 다음 장")
    code(d, p, "fs/inode.c", 77, 88, 1100, 4300, 15200, size=8, extra="block<7 직접")
    code(d, p, "fs/inode.c", 90, 107, 16900, 4300, 15700, size=8, extra="단일 간접 i_zone[7]")
    d.outline(p, 1100, 11550, 15200, 1000, K.ORANGE, 110)
    d.text(p, 1400, 11730, 14600, 700,
           "상한 7 + 512 + 512×512 블록 (79-80)", 15, K.ORANGE, True)
    d.text(p, 1400, 12650, 14600, 650,
           "create_block(145-148) = _bmap(create=1) — 비어 있으면 new_block", 13, K.PAPER)
    d.text(p, 1400, 13350, 14600, 650,
           "이중 간접 i_zone[8] — 같은 패턴이 한 단계 더 (109-137)", 13, K.PAPER)
    banner(d, p, "bmap = 읽기(create 0) · create_block = 쓰기(create 1) — 간접 블록도 bread로 읽는다")

    # 26 비교: bmap 구간
    p = slide(d, "비교: bmap 블록 번호 구간 (block 인자 전부)", K.S_CMP,
              "fs/inode.c:72-138 — _bmap의 block 인자가 가질 수 있는 구간 전부 · 경계 7 · 519 · 262663")
    wtable(d, p, 1100, 4300, [4600, 6400, 6200, 9800, 4500], [
        ["block 인자", "구간", "bread 횟수 (bmap 안)", "create=1일 때 새로 할당", "줄"],
        ["< 0", "오류", "—", "—", "panic 77-78"],
        ["0 … 6", "직접 i_zone[block]", "0회", "데이터 블록 1개", "81-88"],
        ["7 … 518", "단일 간접 i_zone[7]", "1회 (간접 블록)", "간접 블록(없으면) + 데이터 블록", "89-108"],
        ["519 … 262662", "이중 간접 i_zone[8]", "2회 (1차·2차)", "1차·2차 간접(없으면) + 데이터 블록", "109-137"],
        ["≥ 262663", "오류", "—", "—", "panic 79-80"],
    ], 1050, size=13)
    para(d, p, 1100, 10900, 31500, 3600,
         "bread 횟수는 bmap 자신이 부르는 것 — 데이터 블록을 실제로 읽는 bread는 호출자(file_read 등)가 1회 더. "
         "간접 블록도 버퍼 캐시를 지나므로 같은 파일을 이어 읽으면 대개 캐시 적중(13회차).\n"
         "create=0인데 칸이 0이면 0을 돌려준다 — file_read는 그 구간을 0으로 채운다: 구멍(hole).", 14)
    banner(d, p, "작은 파일(7 KiB 이하)은 직접 7칸으로 끝 — 간접 블록 읽기가 없다")

    # 27 그림: 파일 블록 지도
    p = slide(d, "그림: 파일 1개의 블록 지도", K.S_BG,
              "fs/inode.c:72-138 · include/linux/fs.h:83-91, 153 — 직접 7 · 간접 512 · 이중 간접 512×512")
    d.shape(p, 1100, 4300, 5300, 9600, K.PAPER)
    d.text(p, 1350, 4400, 4800, 500, "inode — i_zone[9]", 15, K.INK, True)
    for i in range(9):
        fill = K.ORANGE if i >= 7 else K.TEAL
        d.shape(p, 1200, 5050 + i * 980, 5100, 820, fill)
        lab = (f"i_zone[{i}] — 블록 번호" if i < 7 else
               "i_zone[7] — 간접 블록" if i == 7 else "i_zone[8] — 이중 간접")
        d.text(p, 1450, 5220 + i * 980, 4800, 500, lab, 11, K.INK, True)
    d.text(p, 7000, 4150, 5600, 500, "직접 — 7블록 · 7 KiB", 14, K.TEAL, True)
    for i in range(7):
        d.shape(p, 7000, 4700 + i * 1100, 5600, 950, K.TEAL)
        d.text(p, 7200, 4900 + i * 1100, 5200, 500, f"데이터 블록 (i_zone[{i}])", 12, K.INK, True)
    d.text(p, 13200, 4150, 8000, 500, "단일 간접 — 512블록 · 512 KiB", 14, K.ORANGE, True)
    nbox(d, p, 13200, 4700, 8000, 1700, "간접 블록 (i_zone[7])", "1024B = unsigned short × 512", K.ORANGE, s1=13, s2=11)
    d.text(p, 16700, 6450, 1400, 500, "↓", 20, K.ORANGE, True)
    nbox(d, p, 13200, 6900, 8000, 1700, "데이터 블록 512개", "번호표 배열 → 실제 블록", K.PAPER, s1=13, s2=11)
    d.text(p, 13200, 8950, 8000, 500, "이중 간접 — 512×512블록 · 256 MiB", 14, K.ORANGE, True)
    nbox(d, p, 13200, 9450, 8000, 1700, "1차 블록 (i_zone[8])", "u16 × 512 — 각 항목이 2차 블록", K.ORANGE, s1=13, s2=11)
    d.text(p, 16700, 11150, 1400, 500, "↓", 20, K.ORANGE, True)
    nbox(d, p, 13200, 11600, 8000, 1700, "2차 블록 → 데이터 512×512개", "block>>9 → block&511 (119·130)", K.PAPER, s1=13, s2=11)
    d.shape(p, 22000, 4700, 10600, 1500, K.TEAL)
    d.text(p, 22300, 4820, 10000, 550, "file_read: bmap(inode, f_pos/1024)", 16, K.INK, True)
    d.text(p, 22300, 5450, 10000, 500, "f_pos 0…1023 → 블록 0 → i_zone[0]", 13, K.INK)
    para(d, p, 22000, 6500, 10600, 4400,
         "최대 = 7 + 512 + 512×512 = 262,663 블록 ≈ 256.5 MiB (79-80).\n\n"
         "s_max_size — 슈퍼 블록의 상한 필드(mkfs가 기록). 작은 파일은 직접 7칸으로 끝난다.", 14)
    nbox(d, p, 22000, 11100, 10600, 1500, "s_log_zone_size = 0",
         "존 = 블록 = 1024B — 지도 단위와 I/O 단위가 같다", None, K.TEAL, K.TEAL, K.MUTED, s1=14, s2=11)
    para(d, p, 22000, 12900, 10600, 1400, "블록 번호는 unsigned short — 장치당 65535 블록이 한계.", 13, K.MUTED)
    lnx(d, p)
    banner(d, p, "파일 = 번호표 상자들의 연쇄 — inode 하나가 최대 약 256 MiB까지 가리킨다")

    # 28 new_block · new_inode
    p = slide(d, "코드: new_block·new_inode와 그 반대", K.S_CODE,
              "fs/bitmap.c:47-168 — 비트맵에서 첫 0비트를 찾아 1로 · 반대 방향 free_block(47-73)·free_inode(107-134)")
    code(d, p, "fs/bitmap.c", 83, 93, 1100, 4300, 15200, size=8, extra="zmap 첫 0비트")
    code(d, p, "fs/bitmap.c", 100, 104, 16900, 4300, 15700, extra="getblk 후 0으로 채움")
    code(d, p, "fs/bitmap.c", 159, 165, 16900, 8700, 15700, extra="new_inode — i_count=1 · i_nlinks=1")
    d.text(p, 1100, 11050, 15200, 500, "존 비트맵 s_zmap[i] — 첫 0비트가 곧 새 블록", 13, K.TEAL, True)
    for i, b in enumerate(["1", "1", "1", "0", "1", "1", "0", "…"]):
        x = 1100 + i * 1900
        d.shape(p, x, 11600, 1750, 900, K.ORANGE if i == 3 else K.PAPER)
        d.text(p, x + 200, 11750, 1350, 600, b, 16, K.INK, True)
    d.text(p, 5600, 12520, 900, 500, "▲ j", 12, K.ORANGE, True)
    para(d, p, 1100, 13050, 15200, 1400,
         "블록 번호 = j + i×8192 + s_firstdatazone − 1 (93) · 디스크를 읽지 않고 0으로 채워 b_uptodate=1.", 13)
    banner(d, p, "반대 방향 — free_block은 캐시 버퍼를 무효화하고 비트 해제 · free_inode는 i_nlinks≠0이면 panic(122-123)",
           size=18)

    # 29 file_read · file_write
    p = slide(d, "코드: file_read와 file_write — 블록을 고르는 줄", K.S_CODE,
              "fs/file_dev.c:17-90 — bmap/create_block → bread · filp->f_pos의 주인과 공유는 15회차")
    code(d, p, "fs/file_dev.c", 24, 33, 1100, 4300, 15200, extra="25 bmap(inode, f_pos/1024)")
    code(d, p, "fs/file_dev.c", 64, 78, 16900, 4300, 15700, extra="65 create_block · 71 b_dirt")
    d.outline(p, 1100, 11300, 15200, 1900, K.TEAL, 110)
    d.text(p, 1400, 11450, 14600, 500, "구멍(hole) — bmap이 0을 반환한 구간", 15, K.TEAL, True)
    d.text(p, 1400, 12000, 14600, 450, "bh = NULL(28-29) → 디스크를 읽지 않고 0으로 채움 (39-42)", 12, K.PAPER)
    d.text(p, 1400, 12500, 14600, 450, "쓰기는 반대로 create_block이 새 블록을 할당 (65)", 12, K.PAPER)
    para(d, p, 16900, 13650, 15700, 800, "부분 쓰기도 먼저 bread(67) · i_size 확장(75-78).", 13)
    banner(d, p, "71 bh->b_dirt = 1 — 13회차 지연 쓰기가 시작되는 바로 그 줄")

    # 30 시연 B 계획
    p = slide(d, "시연 B 계획: file_read → bmap → bread", K.S_DEMO,
              "fs/file_dev.c:17-46 · fs/inode.c:140-143 · fs/buffer.c — 문자열 → 블록의 마지막 고리 · 13회차 시연과 로그 공유 가능")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — 블록 번호 일치 계획",
              "(gdb) b file_read\n"
              "(gdb) c   # 같은 cat /etc/rc 이어서\n"
              "Breakpoint 1, file_read (inode=..., filp=...,\n"
              "    buf=..., count=...) at file_dev.c:17\n"
              "(gdb) p filp->f_pos    # 0\n"
              "(gdb) p count          # 읽기 요청량\n"
              "(gdb) b bmap ; b bread ; c\n"
              "(gdb) finish           # bmap(inode, 0)\n"
              "Value returned is z    # 디스크 블록 번호\n"
              "(gdb) c\n"
              "Breakpoint 3, bread (dev=..., block=z)\n"
              "(gdb) p block ; p/x dev\n"
              "#  bmap은 find_entry의 다음 블록 탐색에서도\n"
              "#  걸리므로 file_read 이후의 것만 본다", start=12)
    para(d, p, 22000, 4300, 10000, 10100,
         "관찰 포인트\n\n"
         "· file_read 진입 — f_pos=0, count\n"
         "· bmap 반환값 z = 시연 A(24장)의 rc i_zone[0]\n"
         "· bread 진입 block = z\n"
         "· dev — 루트 장치(이미지 설정에 따라 다름)\n\n"
         "이 일치가 \"/etc/rc\"라는 문자열이 디스크 블록이 되는 마지막 고리다 — 44장 답 체인의 마지막 두 칸.", 14)
    banner(d, p, "bmap의 반환값과 bread의 인자가 같은 숫자 — 오늘의 결론 미리 보기")

    # 31 시연 B 캡처
    p = slide(d, "시연 B 캡처: bmap과 bread의 블록 번호 일치", K.S_DEMO,
              "lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 캡처 날짜(예정) — " + CAP + "04 · 값은 예시(실측 아님)")
    ph_panel(d, p, 1100, 4300, 19700, 10100,
                         "(gdb) b file_read ; c\n"
                         "Breakpoint 1, file_read (..., count=1024)\n"
                         "(gdb) p filp->f_pos\n"
                         "$10 = 0\n"
                         "(gdb) b bmap ; b bread ; c\n"
                         "(gdb) finish             # bmap(inode, 0)\n"
                         "Value returned is $11 = 165\n"
                         "(gdb) c\n"
                         "Breakpoint 3, bread (dev=769, block=165)\n"
                         "(gdb) p/x dev\n"
                         "$12 = 0x301              # 루트 장치 (예시)\n"
                         "(gdb) p block\n"
                         "$13 = 165                # z와 일치\n"
                         "#  bmap 반환 165 == bread block 165\n"
             "#  == 24장 $9 의 i_zone[0]",
             "04-bmap-bread-block.png")
    para(d, p, 22000, 4300, 10000, 10100,
         "관찰 대상\n\n"
         "· f_pos=0 → 파일 블록 0\n"
         "· bmap 반환 z\n"
         "· bread(dev, block=z)\n\n"
         "세 숫자가 같다 — 문자열 \"/etc/rc\"가 디스크 블록 번호가 된 순간.\n\n"
         "실제 디스크 I/O 여부는 캐시 적중에 달렸다(13회차) — 직전 실행이 이미 읽었을 수 있다.", 14)
    banner(d, p, "z = 시연 A의 i_zone[0] = bmap 반환값 = bread 인자 — 한 숫자로 만난다")

    # 32 open_namei 이름 쪽
    p = slide(d, "코드: open_namei의 이름 쪽 — 파일 만들기", K.S_CODE,
              "fs/namei.c:337-391 — 엔트리 없음 + O_CREAT 경로만 · 엔트리가 있을 때의 플래그·권한(392-409)은 15회차")
    code(d, p, "fs/namei.c", 360, 377, 1100, 4300, 15200, size=8, extra="find_entry 실패 → new_inode")
    code(d, p, "fs/namei.c", 378, 391, 16900, 4300, 15700, extra="add_entry → de->inode")
    para(d, p, 16900, 13100, 15700, 1400,
         "346-349 umask 적용 · I_REGULAR · 350 dir_namei · 352-359 '/usr/' 특례.", 13)
    banner(d, p, "파일 만들기 = new_inode(번호 확보) + add_entry(이름 칸) + de->inode = i_num(385)")

    # 33 add_entry
    p = slide(d, "코드: add_entry", K.S_CODE,
              "fs/namei.c:155-220 — 빈 엔트리 재사용 · 블록이 끝나면 create_block으로 디렉터리를 늘린다")
    code(d, p, "fs/namei.c", 186, 200, 1100, 4300, 15200, extra="192 create_block")
    code(d, p, "fs/namei.c", 201, 214, 16900, 4300, 15700, extra="i_size 확장 · 이름 기록")
    para(d, p, 16900, 13100, 15700, 1400,
         "207 de->inode==0인 첫 칸 — unlink가 비운 칸도 재사용된다.", 13)
    banner(d, p, "161-163 주석: inode 칸은 0으로 남긴다 — 호출자가 잠들기 전에 채운다(385 · 530 · 769)")

    # 34 sys_mkdir
    p = slide(d, "코드: sys_mkdir", K.S_CODE,
              "fs/namei.c:463-538 — suser 필요 · '.'·'..' 기록 · i_nlinks=2 · 부모 i_nlinks++ · mknod는 같은 뼈대")
    code(d, p, "fs/namei.c", 511, 521, 1100, 4300, 15200, extra="'.'·'..' · i_nlinks=2")
    code(d, p, "fs/namei.c", 522, 537, 16900, 4300, 15700, extra="부모에 add_entry · 532")
    para(d, p, 1100, 11700, 15200, 2700,
         "471-472 suser 아니면 -EPERM · 489 new_inode · 494 i_size=32(엔트리 2개) · "
         "497 new_block → i_zone[0] · sys_mknod(412-461)는 '.'·'..' 대신 i_zone[0]=dev(444-445).", 13)
    banner(d, p, "새 디렉터리의 링크 2 = 부모의 엔트리 + 자기 '.' · 부모 +1 = 새 디렉터리의 '..'")

    # 35 sys_link
    p = slide(d, "코드: sys_link", K.S_CODE,
              "fs/namei.c:721-778 — namei(oldname) · 디렉터리 거부 · 장치가 다르면 -EXDEV · add_entry · i_nlinks++")
    y2 = code(d, p, "fs/namei.c", 729, 735, 1100, 4300, 15200, extra="디렉터리 하드 링크 금지")
    code(d, p, "fs/namei.c", 746, 750, 1100, y2 + 150, 15200, extra="-EXDEV")
    code(d, p, "fs/namei.c", 763, 777, 16900, 4300, 15700, extra="769 · 773")
    para(d, p, 16900, 13600, 15700, 900, "suser 검사 없음 · 이미 있으면 -EEXIST(756-762).", 13)
    banner(d, p, "link는 inode를 만들지 않는다 — 같은 i_num을 가리키는 엔트리 하나 + i_nlinks++(773)")

    # 36 sys_unlink
    p = slide(d, "코드: sys_unlink", K.S_CODE,
              "fs/namei.c:663-719 — find_entry → iget · sticky 검사 · 디렉터리 거부 · de->inode=0 · i_nlinks--")
    code(d, p, "fs/namei.c", 681, 698, 1100, 4300, 15200, size=8, extra="iget · S_ISVTX(691-698)")
    code(d, p, "fs/namei.c", 705, 718, 16900, 4300, 15700, extra="710 · 713 · 716")
    para(d, p, 16900, 13100, 15700, 1400,
         "699-704 디렉터리면 -EPERM(rmdir를 써야 함) · 705-709 링크 0 경고 후 1로 보정.", 13)
    banner(d, p, "unlink는 블록을 지우지 않는다 — 엔트리를 0으로, 링크 수를 1 줄일 뿐 · 회수는 iput의 몫")

    # 37 상태도: 링크 수 × 참조 수
    p = slide(d, "상태 변화도: 링크 수와 참조 수", K.S_STATE,
              "fs/namei.c:710-716, 769-773 · fs/inode.c:176-183 — 상태 = (i_nlinks, i_count) · 이름 a·b는 예")
    nodes = [
        ("(1, 0)", "디스크에만\n이름 a", None),
        ("(1, 1)", "open → iget\n메모리 적재", K.PAPER),
        ("(2, 1)", "link a → b\n이름 두 개", K.PAPER),
        ("(1, 1)", "unlink a\nb만 남음", K.PAPER),
        ("(0, 1)", "unlink b\n이름 없음·열린 채", K.TEAL),
        ("회수", "truncate +\nfree_inode", K.ORANGE),
    ]
    for i, (t, s, fill) in enumerate(nodes):
        x = 1100 + i * 5350
        if fill is None:
            d.outline(p, x, 4400, 4600, 2400, K.MUTED, 80)
            c = K.MUTED
        else:
            d.shape(p, x, 4400, 4600, 2400, fill)
            c = K.INK
        d.text(p, x + 250, 4550, 4100, 650, t, 20, c, True)
        d.text(p, x + 250, 5350, 4100, 1300, s, 12, c)
        if i < 5:
            d.text(p, x + 4620, 5100, 750, 700, "→", 20, K.ORANGE, True)
    para(d, p, 1100, 7000, 31500, 1000,
         "(0, 1)에서 — 기존 fd로 read는 된다 · 새 open은 이름이 없어 불가 · permission()은 i_nlinks==0이면 "
         "root도 거부(namei.c:44-46).", 13, K.TEAL, True)
    wtable(d, p, 1100, 8150, [4400, 8300, 9700, 9100], [
        ["전환", "원인 (줄)", "변경 데이터", "유지 조건"],
        ["(1,0) → (1,1)", "open → iget (inode.c:287-290)", "inode_table 슬롯 · i_count=1", "i_count ≥ 1 동안 슬롯 유지"],
        ["(1,1) → (2,1)", "sys_link — namei.c:769 · 773", "새 엔트리 {i_num, \"b\"} · i_nlinks++", "같은 장치 · 디렉터리 아님"],
        ["(2,1) → (1,1)", "sys_unlink a — 710 · 713", "de->inode=0 · i_nlinks--", "iput(716): i_count>1 → 감소만"],
        ["(1,1) → (0,1)", "sys_unlink b — 710 · 713", "마지막 이름 제거 · i_nlinks=0", "열린 fd가 i_count를 붙든다 (176-178)"],
        ["(0,1) → 회수", "마지막 close → iput 180-183", "존 비트맵·inode 비트맵 해제", "i_count==1 && i_nlinks==0"],
    ], 950, size=11)
    lnx(d, p, 14250)
    banner(d, p, "(0, 0)에는 머무를 수 없다 — 열린 곳이 없으면 unlink의 iput(716)이 그 자리에서 회수한다",
           14700, 18)

    # 38 sys_rmdir와 empty_dir
    p = slide(d, "코드: sys_rmdir와 empty_dir", K.S_CODE,
              "fs/namei.c:543-661 — suser 필요 · 누가 쓰고 있으면(i_count>1) 거부 · 비어 있어야 함")
    code(d, p, "fs/namei.c", 642, 659, 1100, 4300, 15200, size=8, extra="653 · 655")
    code(d, p, "fs/namei.c", 624, 635, 16900, 4300, 15700, extra="i_count>1 · '.' 삭제 거부")
    para(d, p, 16900, 12200, 15700, 2200,
         "그 앞 — 595-596 suser · 617-623 sticky · 636-641 -ENOTDIR. empty_dir(543-585)는 첫 두 칸이 "
         "'.'·'..'인지 보고 나머지 de->inode가 모두 0인지 확인.", 12)
    banner(d, p, "rmdir = 엔트리 0 + 대상 i_nlinks=0 + 부모 i_nlinks-- — 실제 회수는 마지막 iput(659)")

    # 39 비교: 엔트리를 바꾸는 시스템 콜
    p = slide(d, "비교: 디렉터리 엔트리를 바꾸는 시스템 콜 (전부 + rename)", K.S_CMP,
              "fs/namei.c:337-778 · kernel/sys.c:41-44 — namei.c에서 엔트리를 추가·삭제하는 경로 전부와 rename 스텁")
    yb = wtable(d, p, 1100, 4300, [5000, 2600, 3900, 6400, 3600, 2900, 7100], [
        ["시스템 콜", "suser", "부모 쓰기 검사", "엔트리 변화", "대상 i_nlinks", "부모 i_nlinks", "대표 오류"],
        ["open_namei + O_CREAT", "—", "366 -EACCES", "add_entry 378 · de->inode 385", "1 (new_inode)", "—", "-ENOENT · -ENOSPC"],
        ["sys_mknod", "필요 420", "428 -EPERM", "add_entry 448 · 455", "1", "—", "-EEXIST · -ENOSPC"],
        ["sys_mkdir", "필요 471", "479 -EPERM", "add_entry 522 · 530 + '.'·'..'", "2 (517)", "+1 (532)", "-EEXIST · -ENOSPC"],
        ["sys_link", "—", "751 -EACCES", "add_entry 763 · 769", "+1 (773)", "—", "-EXDEV · -EPERM(디렉터리)"],
        ["sys_unlink", "—", "677 -EPERM", "de->inode = 0 (710)", "−1 (713)", "—", "-EPERM(디렉터리·sticky)"],
        ["sys_rmdir", "필요 595", "603 -EPERM", "de->inode = 0 (650)", "0 (653)", "−1 (655)", "-ENOTEMPTY · -ENOTDIR"],
        ["sys_rename", "—", "—", "없음", "—", "—", "-ENOSYS (sys.c:41-44)"],
    ], 800, size=11)
    para(d, p, 1100, yb + 200, 31500, 1200,
         "0.11에서 mv는 link + unlink로만 가능하다(추론 — 게스트 mv 구현은 미확인). "
         "suser 요구는 mknod·mkdir·rmdir 셋뿐, link·unlink는 부모 쓰기 권한만 본다.", 13)
    banner(d, p, "이름의 추가는 add_entry 하나, 삭제는 de->inode = 0 하나 — 나머지는 링크 수 장부")

    # 40 truncate
    p = slide(d, "코드: truncate", K.S_CODE,
              "fs/truncate.c:11-64 — 커널 내부 함수 · 호출처 iput(inode.c:181)과 O_TRUNC(namei.c:406-407, 15회차)")
    code(d, p, "fs/truncate.c", 47, 64, 1100, 4300, 15200, size=8, extra="직접 7 · free_ind · free_dind")
    nbox(d, p, 16900, 4300, 15700, 1750, "i_zone[0..6] → free_block × 7", "truncate.c:53-57", K.TEAL, s1=15, s2=12)
    nbox(d, p, 16900, 6200, 15700, 1750, "i_zone[7] → free_ind", "간접 블록 안 512칸 해제 후 자신도 (11-27)",
         K.PAPER, s1=15, s2=12)
    nbox(d, p, 16900, 8100, 15700, 1750, "i_zone[8] → free_dind", "512칸마다 free_ind 후 자신도 (29-45)",
         K.PAPER, s1=15, s2=12)
    para(d, p, 16900, 10100, 15700, 4300,
         "51-52 일반 파일·디렉터리만 — 장치 파일의 i_zone[0]은 장치 번호라 건드리지 않는다.\n"
         "61-62 i_size=0 · i_dirt=1. free_block은 존 비트맵의 비트를 내린다(28장).\n"
         "0.11에는 truncate/ftruncate 시스템 콜이 없다 — sys_call_table에 없음.", 13)
    banner(d, p, "블록을 돌려주는 유일한 길 — 링크 0의 마지막 iput, 또는 open의 O_TRUNC")

    # 41 시연 C 계획
    p = slide(d, "시연 C 계획: ln / rm과 i_nlinks", K.S_DEMO,
              "fs/namei.c:663-778 — lab/ QEMU i386 + GDB · 게스트 셸이 root인지 먼저 확인 · 줄 번호는 lab에서 list로 확인")
    auto_pane(d, p, 1100, 4300, 19700, 10100, "GDB — link/unlink 계획",
              "# 게스트: echo hi > /tmp/a   (/tmp 없으면 mkdir /tmp)\n"
              "(gdb) b sys_link ; b sys_unlink ; c\n"
              "# 게스트: ln /tmp/a /tmp/b   (ln 없으면 names.c)\n"
              "(gdb) b namei.c:773 ; c\n"
              "(gdb) p oldinode->i_num        # n\n"
              "(gdb) p *de                    # {inode=n, \"b\"}\n"
              "(gdb) p oldinode->i_nlinks     # 1\n"
              "(gdb) next ; p oldinode->i_nlinks   # 2\n"
              "(gdb) c\n"
              "# 게스트: rm /tmp/a\n"
              "(gdb) b namei.c:710 ; c ; p *de   # {inode=n, \"a\"}\n"
              "(gdb) next ; p de->inode       # 0\n"
              "(gdb) b namei.c:716 ; c\n"
              "(gdb) p inode->i_nlinks ; p inode->i_count\n"
              "# 게스트: ls -i /tmp", start=12)
    para(d, p, 22000, 4300, 10000, 10100,
         "관찰 포인트\n\n"
         "· link — 새 엔트리 {inode=n, \"b\"}, i_nlinks 1 → 2\n"
         "· unlink — {inode=n, \"a\"} → inode=0, i_nlinks 2 → 1\n"
         "· i_count=1이면 iput 뒤 슬롯 반납 — 디스크 블록은 그대로\n"
         "· ls -i — 두 이름이 같은 번호 n\n\n"
         "truncate는 일어나지 않는다 — 37장 상태도의 (2,1) → (1,1) 구간.", 14)
    banner(d, p, "같은 inode 번호를 두 이름이 가리키다가 하나만 남는다 — 블록은 움직이지 않는다")

    # 42 시연 C 캡처
    p = slide(d, "시연 C 캡처: 엔트리와 링크 수", K.S_DEMO,
              "lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 캡처 날짜(예정) — " + CAP + "05-06 · /tmp·ln 유무는 이미지 의존")
    ph_panel(d, p, 1100, 4300, 19700, 10100,
             "(gdb) b namei.c:773 ; c\n"
             "(gdb) p oldinode->i_num\n"
             "$1 = 412                     # n (예시)\n"
             "(gdb) p *de\n"
             "$2 = {inode = 412, name = \"b\", '\\000' ...}\n"
             "(gdb) p oldinode->i_nlinks\n"
             "$3 = 1\n"
             "(gdb) next ; p oldinode->i_nlinks\n"
             "$4 = 2\n"
             "(gdb) b namei.c:710 ; c ; p *de\n"
             "$5 = {inode = 412, name = \"a\", '\\000' ...}\n"
             "(gdb) next ; p de->inode\n"
             "$6 = 0\n"
             "(gdb) b namei.c:716 ; c ; p inode->i_nlinks\n"
             "$7 = 1",
             "05-link-unlink-gdb.png")
    ph_panel(d, p, 21400, 4300, 11200, 10100,
             "[/usr/root]# echo hi > /tmp/a\n"
             "[/usr/root]# ln /tmp/a /tmp/b\n"
             "[/usr/root]# ls -i /tmp\n"
             "  412 a     412 b\n"
             "[/usr/root]# rm /tmp/a\n"
             "[/usr/root]# ls -i /tmp\n"
             "  412 b\n"
             "[/usr/root]# cat /tmp/b\n"
             "hi",
             "06-ls-i-guest.png")

    # 43 관찰 vs 추론
    p = slide(d, "관찰 vs 추론 — 시연이 보여 주는 것과 보여 주지 않는 것", K.S_DEMO,
              "00-common §7 — 캡처(관찰)와 코드 읽기(추론)를 구분한다 · 캡처는 현재 예상 출력 단계")
    qbox(d, p, 1100, 4300, 15200, 10100, "시연에서 관찰 (GDB·게스트 화면)",
         "· find_entry가 두 번 불리고 de->inode가 k, m으로 이어진다 (A)\n"
         "· open_namei 결과 inode의 i_zone[0] = z (A)\n"
         "· bmap 반환값 = bread의 block = z (B)\n"
         "· link 뒤 i_nlinks 2와 같은 번호의 두 이름 (C)\n"
         "· unlink 뒤 de->inode = 0, i_nlinks 1 (C)", K.TEAL, 15)
    qbox(d, p, 16900, 4300, 15700, 10100, "코드에서 추론 (오늘 시연으로 보지 않음)",
         "· (0,1) 상태의 지연 회수 — 마지막 iput의 truncate + free_inode\n"
         "· '..'의 마운트 경계 교체(119-124), 이중 간접 경로(작은 파일은 지나지 않음)\n"
         "· rmdir의 i_count>1 거부, mkdir의 suser 요구\n"
         "· rename이 -ENOSYS라서 mv가 link+unlink를 쓸 것이라는 점\n"
         "· 실제 디스크 I/O 횟수 — 캐시 상태에 달림", K.MUTED, 15)
    banner(d, p, "보이지 않는 것은 '추론'이라 말한다 — 값 k·m·n·z도 이미지마다 다르다")

    # 44 파일 내용 권한과 부모 디렉터리의 이름 변경 권한
    A.directory_permissions(d)

    # 45 질문의 답
    p = slide(d, '질문의 답: "/etc/rc" → 디스크 블록', K.S_ANS,
              "fs/namei.c · fs/inode.c · fs/file_dev.c — 12장 호출 순서도에 값(k·m·z)을 채운 최종판")
    steps = [
        ('문자열 "/etc/rc"', "사용자 공간 — get_fs_byte로 한 글자씩 (13장)", K.PAPER),
        ("'/' → current->root", "inode 1 — 부팅 때 mount_root가 (10장)", K.TEAL),
        ("bread(root.i_zone[0])", '64 dir_entry 중 "etc" → inode k (15장)', K.PAPER),
        ("read_inode(k)", "bread(2+imap+zmap+(k-1)/32) — etc inode (20장)", K.TEAL),
        ("bread(etc.i_zone[0])", 'dir_entry 중 "rc" → inode m', K.PAPER),
        ("read_inode(m)", "같은 산식 — rc inode · i_zone[9] 지도 확보", K.TEAL),
        ("bmap(m, f_pos/1024) = z", "파일 블록 0 → i_zone[0] (25·26장)", K.PAPER),
        ("bread(dev, z) → put_fs_byte", "file_read — 사용자 버퍼로 (29장)", K.ORANGE),
    ]
    for i, (t, s, fill) in enumerate(steps):
        col, row = i % 2, i // 2
        x = 1100 + col * 16100
        y = 4300 + row * 2350
        nbox(d, p, x, y, 14400 if col == 0 else 15500, 1950, f"{i + 1}  {t}", s, fill, s1=15, s2=11)
        if col == 0:
            d.text(p, 15700, y + 650, 1000, 600, "→", 22, K.ORANGE, True)
        elif row < 3:
            d.text(p, 8000, y + 1950, 1000, 450, "↓", 16, K.ORANGE, True)
    para(d, p, 1100, 13700, 31500, 800,
         "이름을 지우면 바뀌는 것은 3·5번의 엔트리뿐(시연 C) — inode와 블록은 마지막 iput까지 남는다.", 13, K.MUTED)
    banner(d, p, "디스크 접근은 모두 bread — 실제 I/O는 캐시 미스일 때뿐(13회차) · open은 디렉터리·inode 블록만")

    # 45 현대 커널과의 차이
    p = slide(d, "현대 커널과의 차이 (짧게)", K.S_WRAP,
              "현대 비교 — 'Linux 0.11에는 없다 / 다르다'만 짚는다 · 자세한 비교는 19회차")
    wtable(d, p, 1100, 4300, [11000, 10500, 10000], [
        ["Linux 0.11 (오늘)", "현대 커널", "비고"],
        ["inode_table[32] 고정 · iget 선형 탐색", "슬랩 캐시 + 해시 inode 캐시", "슬롯 고갈 시 0.11은 panic(215)"],
        ["namei 선형 디렉터리 탐색", "dcache + 경로 워크", "디렉터리마다 블록 스캔 → 캐시 적중"],
        ["14자 이름 · 16B 엔트리", "가변 길이 엔트리", "0.11은 14자 초과를 잘라 버린다"],
        ["i_zone[9] 직접·간접·이중 간접", "ext4 extent 트리", "블록 번호 나열 → 연속 범위"],
        ["rename = -ENOSYS", "원자적 rename(2)", "0.11의 mv는 link + unlink"],
        ["mkdir·rmdir·mknod는 suser", "부모 디렉터리 쓰기 권한", "0.11 의미로만 설명한다"],
    ], 1150, size=13)
    para(d, p, 1100, 12600, 31500, 1800,
         "뼈대는 같다 — 경로 → inode → 블록 매핑 → 블록 장치. 다른 것은 캐시 계층과 규모다.", 15)
    banner(d, p, "현대 자료를 읽을 때 — dcache·extent·rename(2)는 Linux 0.11에 없다")

    # 46 흔한 오해
    p = slide(d, "흔한 오해", K.S_WRAP,
              "fs/inode.c:303-309 · fs/read_write.c:72 · fs/namei.c:710-716 · fs/inode.c:180-183 — 오해 4개")
    qbox(d, p, 1100, 4300, 15200, 4900, "오해 1 — \"inode 번호가 블록 번호다\"",
         "아니다. 번호는 inode 표 안의 순번이고, 블록은 산식 2 + s_imap_blocks + s_zmap_blocks + "
         "(n-1)/32로 구한다(inode.c:303-309).", K.TEAL, 14)
    qbox(d, p, 16900, 4300, 15700, 4900, "오해 2 — \"디렉터리는 특별한 파일 종류다\"",
         "내용은 dir_entry 16B의 배열일 뿐이고 sys_read가 file_read로 읽는다(read_write.c:72). "
         "다른 점은 쓰기를 커널 함수(add_entry 등)만 한다는 것.", K.TEAL, 14)
    qbox(d, p, 1100, 9450, 15200, 4900, "오해 3 — \"open이 파일 내용을 읽는다\"",
         "open이 읽는 것은 디렉터리 블록과 inode 블록뿐. 데이터 블록은 read 때 file_read의 bread로 읽는다. "
         "\"open하면 디스크를 n번 읽는다\"고 단정하지 않는다.", K.TEAL, 14)
    qbox(d, p, 16900, 9450, 15700, 4900, "오해 4 — \"unlink가 파일을 지운다\"",
         "엔트리를 0으로 만들고 링크 수를 줄일 뿐(namei.c:710-713). 블록 회수는 i_count와 i_nlinks가 "
         "모두 다할 때 마지막 iput이 한다(inode.c:180-183).", K.TEAL, 14)
    banner(d, p, "번호 · 디렉터리 · open · unlink — 오늘 가장 헷갈리기 쉬운 네 지점")

    # 47 이해 확인
    p = slide(d, "이해 확인 (정답 포함)", K.S_QUIZ,
              "fs/inode.c:176-183, 303-309 · fs/namei.c:257-258, 287-292, 471-472, 494, 517, 532, 710-716")
    qbox(d, p, 1100, 4300, 15200, 4900, "Q1 · 정답",
         "Q. inode 번호 n의 디스크 inode가 들어 있는 블록 번호는?\n"
         "A. 2 + s_imap_blocks + s_zmap_blocks + (n-1)/32, 블록 안 위치는 (n-1)%32(inode.c:303-309). "
         "1블록 1024B에 32B inode 32개.", K.TEAL, 13)
    qbox(d, p, 16900, 4300, 15700, 4900, "Q2 · 정답",
         "Q. get_dir(\"/etc/rc\")가 반환하는 inode는? \"rc\"는 누가 처리하는가?\n"
         "A. etc 디렉터리의 inode — '/'가 더 없으면 현재 inode 반환(257-258). \"rc\"는 dir_namei가 "
         "basename으로 잘라(287-292) namei/open_namei의 find_entry가 처리(315·360).", K.TEAL, 13)
    qbox(d, p, 1100, 9450, 15200, 4900, "Q3 · 정답",
         "Q. P가 /tmp/a(링크 1)를 열어 둔 채 다른 셸이 rm /tmp/a를 했다. 데이터 블록은 언제 해제되는가?\n"
         "A. P가 마지막으로 닫을 때. unlink는 de->inode=0, i_nlinks--, iput만 하고(710-716) 그때 "
         "i_count>1이라 감소만(176-178). P의 마지막 iput에서 truncate+free_inode(180-183).", K.TEAL, 12)
    qbox(d, p, 16900, 9450, 15700, 4900, "Q4 · 정답",
         "Q. mkdir(\"/tmp/d\", 0755) 직후 d의 i_nlinks·i_size, /tmp의 i_nlinks는? 일반 사용자라면?\n"
         "A. d: i_nlinks=2(517), i_size=32(494). /tmp: i_nlinks++(532, d의 '..'). 일반 사용자는 "
         "쓰기 권한이 있어도 -EPERM(471-472).", K.TEAL, 12)
    banner(d, p, "네 문항 모두 오늘 코드에서 직접 보았다 — 20 · 14 · 37 · 34장")

    # 48 정리와 다음 회차
    p = slide(d, "정리와 다음 회차", K.S_WRAP,
              "15회차 — 파일 디스크립터의 의미론 · 오늘 회색으로 둔 filp[fd] → file_table[]가 주인공")
    d.cards(p, [
        ("오늘의 함수 체인",
         "namei → get_dir →\nfind_entry → iget →\nread_inode → bmap\n→ bread\n\n문자열이 블록 번호가\n되는 전 과정"),
        ("이름을 바꾸는 여섯 함수",
         "open_namei(O_CREAT)\nmknod · mkdir · link\nunlink · rmdir\n\n두 카운트:\ni_nlinks = 이름 수\ni_count = 붙든 곳 수"),
        ("15회차 예고",
         "fork 뒤 두 프로세스의\nread 위치는 왜 서로\n영향을 주는가?\n\nfilp[fd] → file_table[]\n와 f_pos가 주인공"),
    ], y=4400, h=8200)
    banner(d, p, '문자열 "/etc/rc" → inode → 블록 번호 — 13회차 bread가 받던 번호를 오늘 계산했다')


if __name__ == "__main__":
    K.run(globals())

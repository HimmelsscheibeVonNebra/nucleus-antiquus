#!/usr/bin/env python3
"""16회차 덱 — 파이프와 리다이렉션 (output/16-pipe.pptx)

계획: materials/slide-plans/16-pipe.md + 00-additions.md (보강 1장 · §3 앞부분 명세 ·
§4 시각자료 · §5 캡처 5종(미확보 → 예상 출력 패널) · §6 이해 확인 · §8 오해 금지).
사용자 예제(pipels.c · cnt.c · sigpipe.c)는 materials/course-plan.md `# 16.` 절의
수업용 lab 추가 프로그램이며 원본 src/ 가 아니다 — 별도 라벨의 패널로 그린다.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deckkit as K
import slide_additions as A

SESSION = dict(
    no="16", total=49, slug="16-pipe",
    part_no="F", part="«파이프·터미널»",
    title="16. 파이프와 리다이렉션",
    question="쓰는 쪽 fd 하나를 닫지 않으면 왜 read가 영원히 잠드는가?",
    done=15,
    today_line="파이프 = 이름 없는 inode + 페이지 1장 — 쓰기 file이 남으면 read는 안 깬다",
    next_lines=[
        "15 → 16   15: fd → file_table → inode 3단 구조와 dup2·fork의 f_count를 봤다 → 16: 같은 구조 위에 이름 없는 inode 하나를 놓으면 파이프가 된다",
        "16 → 17   16: cnt가 파이프에서 read_pipe로 잠든다 → 17: 같은 read가 키보드에서는 rw_char → tty_read로 간다",
        "함께 쓰는 이전 회차   06 sleep_on/wake_up · 07 fork의 fd 복사 · 12 SIGPIPE 기본 동작 · 15 dup2",
    ],
    road_note=("오늘은 10단계를 모두 밟는다 — 상태도(19·28) · 비교(25·26·27·31) · 시연(33–42) · "
               "바이트 스트림(43) · 정답(44) · 확인(48).\n답은 두 줄에 있다: pipe.c:20 의 숫자 2, open.c:204 의 --f_count."),
    STRUCT=dict(
        teal=["fs", "proc", "entry"],
        today=[("fs/pipe.c", "read/write_pipe"),
               ("fs/inode.c", "get_pipe_inode·iput"),
               ("fs/fcntl.c", "sys_dup2"),
               ("fs/open.c", "sys_close"),
               ("fs/read_write.c", "i_pipe 분기")],
        flow="write(p[1]) → write_pipe → [페이지 1장] → read_pipe → read(p[0])",
        up="↑ read() = 0 (EOF)",
        user="pipels · ls · cnt — pipe / fork / dup2 / close / exec",
    ),
)

CHECKS = dict(
    captions={
        6: "src/include/unistd.h:100-103",
        11: "src/fs/fcntl.c:36-40",
        12: "src/fs/pipe.c:78-85",
        13: "src/fs/pipe.c:86-97",
        14: "src/fs/inode.c:228-242",
        15: "src/include/linux/fs.h:94-110",
        17: "src/fs/open.c:196-207",
        18: "src/include/linux/fs.h:58-64",
        20: "src/fs/pipe.c:13-23",
        21: "src/fs/pipe.c:24-38",
        22: "src/fs/pipe.c:41-53",
        23: "src/fs/pipe.c:54-68",
        24: "src/kernel/sched.c:151-165",
        30: "src/kernel/signal.c:93-101",
        31: "src/fs/read_write.c:30-34",
    },
    required=[
        "i_count != 2", "sleep_on", "wake_up", "get_pipe_inode", "get_empty_inode",
        "PIPE_SIZE", "PIPE_HEAD", "PIPE_TAIL", "4095", "f_count", "i_count",
        "sys_pipe", "sys_dup2", "dupfd", "sys_close", "iput", "free_page", "i_pipe",
        "close_on_exec", "copy_process", "do_execve", "SIGPIPE", "0x1000", "exit 16",
        "EPERM", "-EBADF", "ESPIPE", "O_NONBLOCK", "TASK_UNINTERRUPTIBLE", "S_IFIFO",
        "수업용 lab 추가 프로그램(원본 src 아님)", "cnt", "pipels", "sigpipe",
        "PIPE_BUF", "R4", "W2", "exit 16",
    ],
    prereq=[
        ("file_table", "src/fs/pipe.c:78-85"),
        ("sleep_on", "src/fs/pipe.c:13-23"),
        ("i_count", "src/fs/inode.c:228-242"),
        ("dup2", "src/fs/fcntl.c:36-40"),
    ],
    structure_nodes=["pipe.c", "inode.c", "fcntl.c", "open.c", "read_write.c",
                     "system_call.s"],
    capture_slides=[5, 35, 37, 40, 41],
)

LABEL = "수업용 lab 추가 프로그램(원본 src 아님)"
CAPNOTE = "lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(프로그램은 lab 추가분) · 캡처 날짜: 미확보"

# ── 수업용 lab 추가 프로그램 (materials/course-plan.md `# 16.` 절 그대로) ──
USER = {
    "pipels.c": """\
/* pipels.c — 수업용 lab 추가 프로그램(원본 src 아님): ls | cnt(wc 대용) 를 손으로 만든다.
   인자 -k: 부모가 쓰기 끝을 10초 동안 닫지 않는다. */
#include <unistd.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
\tint p[2], st;
\tint keep = (argc > 1 && strcmp(argv[1], "-k") == 0);

\tif (pipe(p) < 0) { perror("pipe"); return 1; }
\tif (fork() == 0) {                 /* 왼쪽: ls */
\t\tdup2(p[1], 1);
\t\tclose(p[0]); close(p[1]);
\t\texecl("/usr/bin/ls", "ls", "/usr/bin", (char *)0);
\t\t_exit(127);
\t}
\tif (fork() == 0) {                 /* 오른쪽: wc 대신 cnt */
\t\tdup2(p[0], 0);
\t\tclose(p[0]); close(p[1]);  /* 이 close(p[1])을 빼면 영원히 잠든다 */
\t\texecl("/usr/root/cnt", "cnt", (char *)0);
\t\t_exit(127);
\t}
\tclose(p[0]);
\tif (keep)
\t\tsleep(10);                 /* 쓰기 끝을 쥐고 있는 동안 cnt는 read_pipe:22 */
\tclose(p[1]);
\twait(&st); wait(&st);
\treturn 0;
}
""",
    "cnt.c": """\
/* cnt.c — 수업용 lab 추가 프로그램(원본 src 아님): 게스트에 없는 wc 대용 */
#include <unistd.h>
#include <stdio.h>

int main(void)
{
\tchar buf[512];
\tint n, i;
\tlong lines = 0, bytes = 0;

\twhile ((n = read(0, buf, sizeof buf)) > 0) {
\t\tbytes += n;
\t\tfor (i = 0; i < n; i++)
\t\t\tif (buf[i] == '\\n') lines++;
\t}
\tprintf("%ld %ld\\n", lines, bytes);
\treturn 0;
}
""",
    "sigpipe.c": """\
/* sigpipe.c — 수업용 lab 추가 프로그램(원본 src 아님): 읽는 쪽이 먼저 죽으면.
   인자 -i: 쓰는 자식이 SIGPIPE를 무시한다. */
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include <errno.h>
#include <sys/wait.h>

int main(int argc, char **argv)
{
\tint p[2], st, i, n;
\tpid_t r, w;
\tchar buf[1024], msg[64];

\tpipe(p);
\tif ((r = fork()) == 0)
\t\t_exit(0);                  /* 읽는 쪽: 아무것도 읽지 않고 종료 */
\tclose(p[0]);                       /* 부모의 읽기 fd도 닫아야 읽기 file이 해제된다 */
\twaitpid(r, &st, 0);
\tif ((w = fork()) == 0) {
\t\tif (argc > 1) signal(SIGPIPE, SIG_IGN);
\t\tmemset(buf, 'x', sizeof buf);
\t\tfor (i = 0; i < 6; i++) {
\t\t\terrno = 0;
\t\t\tn = write(p[1], buf, sizeof buf);
\t\t\tsprintf(msg, "write#%d -> %d errno %d\\n", i, n, errno);
\t\t\twrite(2, msg, strlen(msg));
\t\t}
\t\t_exit(0);
\t}
\tclose(p[1]);
\twaitpid(w, &st, 0);
\tprintf("writer status=0x%x exited=%d code=%d\\n",
\t       st, WIFEXITED(st) != 0, WEXITSTATUS(st));
\treturn 0;
}
""",
}


# ── 로컬 도우미 (deckkit 불변) ─────────────────────────────────
def wrap_kr(text, width, size):
    """CJK 포함 텍스트를 width(1/100mm) 안에서 줄바꿈 — ASCII 단어 중간은 끊지 않는다."""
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
                line, w = ch.strip(), cw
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
    """DejaVu Sans Mono 폭 추정: ASCII 0.6em, CJK 1em."""
    em = size * 35.3
    return sum(em if ord(c) >= 0x2E80 else em * 0.6 for c in line)


def auto_pane(d, p, x, y, w, h, caption, text, start=13, cap=K.TEAL):
    lines = text.split("\n")

    def fits(s):
        return (1150 + len(lines) * s * 44 <= h - 150
                and max((mono_w(l, s) for l in lines), default=0) <= (w - 700))
    size = start
    while size > 8 and not fits(size):
        size -= 1
    pane(d, p, x, y, w, h, caption, text, size, cap)


def user_code(d, p, name, start, end, x, y, w, h, start_size=13, note=""):
    """수업용 lab 추가 프로그램 패널 — src/ 캡션 규칙과 구분되는 라벨·테두리."""
    src = USER[name].expandtabs(4).splitlines()
    # 주석 앞 정렬용 공백만 2칸으로 줄인다(코드 자체는 그대로)
    body = "\n".join(re.sub(r" {3,}/\*", "  /*", f"{i:3}  {src[i - 1]}").rstrip()
                     for i in range(start, end + 1))
    cap = f"{LABEL} · {name} {start}–{end}행"
    if note:
        cap += f" · {note}"
    auto_pane(d, p, x, y, w, h, cap, body, start_size, K.ORANGE)
    d.outline(p, x, y, w, h, K.ORANGE, 50)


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
        d.text(p, x + 250, ty + 780, w - 500, h - (ty - y) - 850,
               wrap_kr(l2, (w - 500) * 0.97, s2), s2, c2v)


def cards_sz(d, p, cards, y, h, t_size=17, b_size=14):
    gap, total = 600, 31500
    width = (total - gap * (len(cards) - 1)) // len(cards)
    for i, (title, body) in enumerate(cards):
        x = 1100 + i * (width + gap)
        d.shape(p, x, y, width, h, K.PAPER)
        d.shape(p, x, y, width, 150, K.TEAL if i % 2 == 0 else K.MUTED)
        tsize = min((K.fit_size(line, t_size, width - 1100, min_size=10)
                     for line in title.split("\n")), default=t_size)
        nlines = title.count("\n") + 1
        d.text(p, x + 550, y + 500, width - 1100, 1700, title, tsize, K.INK, True)
        by = y + 600 + nlines * tsize * 48
        d.text(p, x + 550, by, width - 1100, h - (by - y) - 200,
               wrap_kr(body, (width - 1100) * 0.97, b_size), b_size, K.INK)


def arrow(d, p, x, y, glyph, size=24, color=K.TEAL, w=1400, h=900):
    d.text(p, x, y, w, h, glyph, size, color, True)


def qbox(d, p, x, y, w, h, tag, body, tag_color, size=14):
    d.shape(p, x, y, w, h, K.INK)
    d.shape(p, x, y, w, 130, tag_color)
    d.text(p, x + 250, y + 320, w - 500, 500, tag, 15, tag_color, True)
    para(d, p, x + 250, y + 950, w - 500, h - 1150, body, size, K.PAPER)


def src_lines(path, start, end, size, width):
    """src/ 원본 줄을 그대로 읽는다 (deckkit.code_lines 대체).

    deckkit.code_lines 는 as86 주석 표지 '!' 를 C 파일에서도 잘라
    `if (inode->i_count != 2)` 가 `if (inode->i_count` 로 보인다 — deckkit 은 고치지 않고
    여기서 C 주석(/* … */, //)만 생략한다. 줄 폭 한도는 패널 폭에서 계산한다."""
    lines = (K.ROOT / path).read_text().splitlines()
    limit = int((width - 700) / (size * 35.3 * 0.64))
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


def src_panel(d, p, path, start, end, x, y, w, h, size=13, caption_extra=""):
    """deckkit.Deck.code_panel 과 같은 모양·캡션(`src/<파일>:<시작>-<끝>`)."""
    d.shape(p, x, y, w, h, 0x071A24)
    caption = f"{path}:{start}-{end}  / 인라인 주석 생략"
    if caption_extra:
        caption += f"  ·  {caption_extra}"
    d.text(p, x + 350, y + 250, w - 700, 600, caption,
           K.fit_size(caption, 12, w - 700, min_size=9), K.TEAL)
    d.text(p, x + 350, y + 1150, w - 700, h - 1450,
           "\n".join(src_lines(path, start, end, size, w)), size, K.PAPER, mono=True)


def code_x(d, p, path, start, end, explanation, size=13, expl_size=16):
    """src_panel(좌, 높이 고정) + 해설(우) — d.code 대신(같은 배치, 글자 크기 직접 지정)."""
    src_panel(d, p, path, start, end, 1100, 4150, 19700, 10250, size=size)
    d.text(p, 21300, 4250, 11300, 10000, explanation, expl_size)


def populate(d):
    # ── 05 배경 ───────────────────────────────────────────────
    p = d.slide("끝나지 않는 파이프라인", K.S_BG,
                "시연 B(36·37장)의 미리보기 — 캡처 미확보: 예상 출력(실측 아님) · pipels 는 수업용 lab 추가 프로그램")
    d.placeholder_output(p, 1100, 4150, 15200, 6900,
                         "$ ./pipels -k\n"
                         "                      # 10초 동안 아무것도 안 나온다\n"
                         "<줄 수> <바이트 수>   # 부모가 close(p[1]) 한 뒤에야\n"
                         "$\n\n"
                         "(gdb) bt              # 기다리는 동안 cnt\n"
                         "#0 schedule ()\n"
                         "#1 sleep_on (...)  sched.c:162\n"
                         "#2 read_pipe (...) pipe.c:22",
                         "20-b-sleep.png")
    para(d, p, 17000, 4150, 15600, 6900,
         "같은 프로그램에서 부모의 close(p[1]) 한 줄만 늦추면(-k) cnt 의 출력이 오지 않는다. "
         "그 한 줄을 아예 빼면 영원히 오지 않는다.\n\n"
         "질문 — cnt 는 어디서, 무엇을 기다리는가?\n"
         "ls 는 이미 끝났고 버퍼는 비었다. 그런데도 read 는 0(EOF)을 돌려주지 않는다.\n\n"
         "오늘의 답은 두 줄이다: pipe.c:20 의 숫자 2, open.c:204 의 --f_count.", 16)
    d.flow(p, [
        ("① 사용자 코드", "pipe·fork·dup2\nclose·exec"),
        ("② sys_pipe", "file 2칸 · fd 2칸\ninode 1개"),
        ("③ 두 카운트", "f_count · i_count"),
        ("④ 링 버퍼", "HEAD · TAIL\n용량 4095"),
        ("⑤ 대기 조건", "read_pipe\nwrite_pipe"),
        ("⑥ GDB", "잠든 reader와\n깨우는 iput"),
    ], y=11400, h=2900, title_size=16)

    # ── 06 pipe API ───────────────────────────────────────────
    p = d.slide("사용자 API: pipe(int fd[2])", K.S_CODE,
                "include/unistd.h:102 __NR_pipe = 42 · 225 선언 · 래퍼 본체는 게스트 libc · fs/pipe.c:85,96,102 가 실패 시 -1")
    src_panel(d, p, "src/include/unistd.h", 100, 103, 1100, 4150, 10100, 3700,
                 size=13, caption_extra="번호")
    src_panel(d, p, "src/include/unistd.h", 224, 226, 11700, 4150, 10100, 3700,
                 size=13, caption_extra="선언")
    src_panel(d, p, "src/fs/pipe.c", 108, 110, 22300, 4150, 10300, 3700,
                 size=11, caption_extra="채우는 순서")
    d.table(p, 1100, 8200, [6000, 12500, 13000], [
        ["결과", "사용자에게 보이는 값", "근거"],
        ["성공", "0 · fd[0] = 읽기 끝 · fd[1] = 쓰기 끝", "pipe.c:108–109 가 이 순서로 put_fs_long"],
        ["실패 (file·fd·inode 부족)", "-1 · errno = 1 (EPERM)", "커널이 -1 반환(85·96·102) → 래퍼 errno = -(-1)"],
        ["기대와 다른 점", "ENFILE·EMFILE 이 아니다", "05회차 libc 래퍼 규칙 · ENFILE 은 정의만"],
    ], row_h=1250, size=14)
    d.banner(p, "fd[0] 은 읽기 전용, fd[1] 은 쓰기 전용 — 방향은 struct file 의 f_mode(1/2)가 정한다(13장)")

    # ── 07 미니 셸 (1) ────────────────────────────────────────
    p = d.slide("미니 셸 코드 (1): pipe와 두 자식", K.S_CODE,
                f"{LABEL} — pipels.c 전체는 materials/course-plan.md `# 16.` 절 · 게스트 /usr/root/ 에서 빌드")
    user_code(d, p, "pipels.c", 9, 24, 1100, 4150, 19700, 10250, 13)
    para(d, p, 21300, 4150, 11300, 10250,
         "12 pipe(p) — fd 두 개를 얻는다.\n\n"
         "13–18 왼쪽 자식 = ls\n dup2(p[1], 1) 로 stdout 자리에 쓰기 끝을 꽂고, 원래 p[0]·p[1] 은 닫는다.\n\n"
         "19–24 오른쪽 자식 = cnt\n dup2(p[0], 0) 로 stdin 자리에 읽기 끝. 21행의 close(p[1]) 이 오늘의 주인공 — "
         "빼면 cnt 가 자기 자신의 쓰기 끝을 기다린다.\n\n"
         "execl 이 성공하면 돌아오지 않는다. fd 는 exec 를 넘어 그대로 간다(27장).", 14)

    # ── 08 미니 셸 (2) ────────────────────────────────────────
    p = d.slide("미니 셸 코드 (2): 부모와 cnt.c", K.S_CODE,
                "게스트 이미지에 wc 가 없다(/bin·/usr/bin 조회) → 줄·바이트 수를 세는 cnt.c 로 대신한다 · 두 파일 모두 lab 추가분")
    user_code(d, p, "pipels.c", 25, 31, 1100, 4150, 19700, 5600, 13, "부모")
    user_code(d, p, "cnt.c", 5, 18, 21300, 4150, 11300, 10250, 13)
    para(d, p, 1100, 10100, 19700, 4300,
         "부모는 파이프를 쓰지 않는다 — 두 끝을 모두 닫고 wait 두 번.\n"
         "-k 면 27행 sleep(10) 동안 쓰기 끝을 쥐고 있다 → 그동안 cnt 는 read_pipe:22.\n\n"
         "cnt 는 read 가 0 을 돌려줄 때까지 돈다(11행) — 0 = EOF 는 '쓰는 쪽이 모두 사라짐'.", 14)
    d.banner(p, "cnt 가 끝나려면 read 가 0 을 돌려줘야 한다 — 그 0 은 누가, 언제 만드는가?")

    # ── 09 호출 → 커널 함수 ───────────────────────────────────
    p = d.slide("호출 한 줄 → 커널 함수", K.S_CODE,
                "줄 번호는 모두 src/ 원본 · 래퍼(_syscallN)는 05회차 · fork 의 fd 복사는 07회차 · fd 3단 구조는 15회차")
    d.table(p, 1100, 4250, [4600, 6600, 7600, 12700], [
        ["사용자 호출", "커널 함수", "소스:줄", "파이프에 하는 일"],
        ["pipe(p)", "sys_pipe", "fs/pipe.c:71–111", "file 2칸 + fd 2칸 + get_pipe_inode"],
        ["fork()", "copy_process", "kernel/fork.c:120–122", "열린 file 마다 f_count++ (i_count 불변)"],
        ["dup2(a, b)", "sys_dup2 → dupfd", "fs/fcntl.c:36–40, 32", "b 를 먼저 close, a 의 file f_count++"],
        ["close(fd)", "sys_close", "fs/open.c:192–208", "--f_count, 0 이면 iput"],
        ["execl(...)", "do_execve", "fs/exec.c:324–327", "close-on-exec 표시된 fd 만 닫음"],
        ["wait(&st)", "sys_waitpid", "kernel/exit.c:175–177", "자식 exit_code 를 그대로 기록"],
    ], row_h=1250, size=14)
    para(d, p, 1100, 13200, 31500, 1300,
         "fd 를 지우는 커널 경로는 셋뿐이다 — close · exec(표시된 것만) · exit(전부, exit.c:115–117).", 15, K.TEAL, True)

    # ── 10 세 프로세스의 fd 표 ────────────────────────────────
    p = d.slide("세 프로세스의 fd 표", K.S_BG,
                "kernel/fork.c:120–122 · fs/fcntl.c:32 · fs/open.c:204 — 단계 순서는 설명용(실제로는 세 프로세스가 섞여 실행)")
    nbox(d, p, 1100, 4150, 9200, 1600, "부모 pipels", "fd0·1·2 = tty · p[0]·p[1] 닫음", None, K.MUTED, s1=14, s2=10)
    nbox(d, p, 1100, 5900, 9200, 1500, "ls (왼쪽 자식)", "fd1 → 쓰기 file", K.PAPER, s1=14, s2=12)
    nbox(d, p, 1100, 7550, 9200, 1500, "cnt (오른쪽 자식)", "fd0 → 읽기 file", K.PAPER, s1=14, s2=12)
    arrow(d, p, 10500, 5950, "→", 22)
    arrow(d, p, 10500, 7650, "→", 22)
    nbox(d, p, 12100, 5900, 8200, 1500, "쓰기 file · f_mode 2", "f_count 1 = ls 의 fd1", K.TEAL, s1=14, s2=12)
    nbox(d, p, 12100, 7550, 8200, 1500, "읽기 file · f_mode 1", "f_count 1 = cnt 의 fd0", K.TEAL, s1=14, s2=12)
    arrow(d, p, 20500, 6700, "→", 22)
    nbox(d, p, 22300, 5900, 10300, 3150, "파이프 inode 하나",
         "i_count 2 · i_pipe 1 · i_size = 페이지 주소 — 두 file 이 같은 inode 를 가리킨다", K.PAPER, s1=15, s2=12)
    d.table(p, 1100, 9300, [9000, 5300, 5300, 11900], [
        ["단계", "읽기 f_count", "쓰기 f_count", "누가 들고 있나"],
        ["pipe 직후", "1", "1", "부모 p[0] · p[1]"],
        ["fork 두 번", "3", "3", "부모 · ls · cnt 모두 두 끝"],
        ["자식들의 dup2", "4", "4", "ls 의 fd1 · cnt 의 fd0 추가"],
        ["자식들의 close ×2", "2", "2", "부모 두 끝 + ls fd1 · cnt fd0"],
        ["부모 close ×2", "1", "1", "cnt fd0 · ls fd1 만"],
    ], row_h=850, size=13)
    d.banner(p, "마지막 칸의 쓰기 f_count 1 = ls 의 fd1 하나뿐 — ls 가 끝나면 0 이 되고 그때 비로소 EOF", y=14600, size=18)

    # ── 11 dup2 ───────────────────────────────────────────────
    p = d.slide("리다이렉션은 dup2 하나", K.S_CODE,
                "fs/fcntl.c:18–40 — dupfd 는 arg 이상 첫 빈 칸을 고른다 · dup2(fd,fd) 함정은 15회차 복습")
    src_panel(d, p, "src/fs/fcntl.c", 24, 34, 1100, 4150, 15200, 7200, size=12,
                 caption_extra="dupfd")
    src_panel(d, p, "src/fs/fcntl.c", 36, 40, 16900, 4150, 15700, 3900, size=13,
                 caption_extra="sys_dup2")
    d.table(p, 16900, 8400, [4000, 11700], [
        ["셸 문법", "셸이 하는 일"],
        ["> out", "fd = open(out); dup2(fd, 1); close(fd)"],
        ["< in", "fd = open(in); dup2(fd, 0); close(fd)"],
        ["a | b", "a: dup2(p[1], 1) · b: dup2(p[0], 0)"],
    ], row_h=1000, size=13)
    para(d, p, 1100, 11700, 15200, 2800,
         "38 sys_close(newfd) 로 자리를 먼저 비운다 → dupfd 의 24–28 이 바로 그 newfd 를 고른다 → "
         "32 같은 file 을 꽂고 f_count++. 함정: dup2(fd, fd) 는 38 에서 fd 가 닫혀 39 가 -EBADF.", 13)
    d.banner(p, "리다이렉션 = fd 0/1 자리에 다른 file 을 꽂는 것 — 파일이든 파이프든 커널 코드는 같다")

    # ── 12 sys_pipe (1) ───────────────────────────────────────
    p = d.slide("sys_pipe (1): file 두 칸", K.S_CODE,
                "fs/pipe.c:78–85 · include/linux/fs.h:45 NR_FILE 64 — file 구조체 = 열림 하나(위치·모드를 가진 객체, 15회차)")
    code_x(d, p, "src/fs/pipe.c", 78, 85,
           "79–81 file_table 을 앞에서부터 훑어\nf_count == 0 인 칸을 찾으면\n바로 f_count++ 로 예약한다.\n\n"
           "82–83 한 칸만 찾았으면\n그 칸을 되돌린다.\n\n84–85 두 칸이 안 되면 -1.\n\n"
           "NR_FILE = 64 — 파이프 하나가\n전체 file 표의 2칸을 쓴다.", size=13, expl_size=17)
    d.banner(p, "file 두 개 — 하나는 읽기용, 하나는 쓰기용. 방향은 file 이 갖고 inode 는 하나를 같이 쓴다")

    # ── 13 sys_pipe (2) ───────────────────────────────────────
    p = d.slide("sys_pipe (2): fd 두 칸과 연결", K.S_CODE,
                "fs/pipe.c:86–110 — close-on-exec 비트는 건드리지 않는다 → 파이프 fd 는 exec 를 넘어 상속된다")
    src_panel(d, p, "src/fs/pipe.c", 86, 97, 1100, 4150, 15200, 8800, size=12,
                 caption_extra="fd 두 칸")
    src_panel(d, p, "src/fs/pipe.c", 98, 110, 16900, 4150, 15700, 8800, size=12,
                 caption_extra="inode 연결")
    para(d, p, 1100, 13150, 31500, 1500,
         "87–91 가장 낮은 빈 fd 두 개(stdout 을 닫아 두었다면 1 이 나올 수 있다) · 98 get_pipe_inode · "
         "104 두 file 이 같은 inode · 106–107 f_mode 1 = 읽기, 2 = 쓰기 · 108–109 사용자 배열에 기록.", 14)
    d.banner(p, "f_count 는 각각 1, inode 는 하나 — 이 순간 두 단계 카운트가 시작된다", y=14900, size=18)

    # ── 14 get_pipe_inode ─────────────────────────────────────
    p = d.slide("get_pipe_inode: 디스크 없는 inode", K.S_CODE,
                "fs/inode.c:194–242 — 디렉터리 항목이 없다 = 이름이 없다 = 다른 프로세스가 open 할 방법이 없다")
    src_panel(d, p, "src/fs/inode.c", 228, 242, 1100, 4150, 17200, 10250, size=12)
    src_panel(d, p, "src/fs/inode.c", 223, 224, 18900, 4150, 13700, 2900, size=13,
                 caption_extra="get_empty_inode 끝")
    para(d, p, 18900, 7400, 13700, 7000,
         "223 memset → i_dev = 0, i_mode = 0 — 장치도 종류도 없다.\n224 i_count = 1.\n\n"
         "234 i_size = get_free_page() — 크기 필드에 페이지 물리 주소.\n"
         "238 i_count = 2 /* sum of readers/writers */\n"
         "239 HEAD = TAIL = 0 · 240 i_pipe = 1.\n\n"
         "공유 수단은 fork 상속 하나뿐이다.", 14)

    # ── 15 m_inode 필드 재사용 ────────────────────────────────
    p = d.slide("m_inode 필드 재사용 지도", K.S_CODE,
                "include/linux/fs.h:93–114 · fs/inode.c:67 sync_inodes 는 i_pipe 이면 기록하지 않는다 — 파이프는 디스크에 안 쓴다")
    src_panel(d, p, "src/include/linux/fs.h", 94, 110, 1100, 4150, 13500, 10250, size=11)
    d.table(p, 15100, 4250, [3900, 5600, 8000], [
        ["필드", "일반 파일 (14회차)", "파이프일 때"],
        ["i_size", "파일 크기", "버퍼 페이지 주소"],
        ["i_zone[0]", "블록 번호", "PIPE_HEAD (0–4095)"],
        ["i_zone[1]", "블록 번호", "PIPE_TAIL (0–4095)"],
        ["i_wait", "잠금 대기", "reader·writer 대기 사슬 하나"],
        ["i_count", "참조 수", "file 구조체 수 (2/1/0)"],
        ["i_pipe", "0", "1 — read/write/iput/lseek 분기"],
    ], row_h=1150, size=13)
    para(d, p, 15100, 12500, 17500, 2000,
         "i_zone 은 unsigned short 배열 — HEAD/TAIL 이 들어가기에 충분하다. 새 구조체를 만들지 않고 "
         "디스크 inode 의 빈자리를 빌려 쓴 설계.", 13)

    # ── 16 두 단계 참조 카운트 ────────────────────────────────
    p = d.slide("두 단계 참조 카운트", K.S_BG,
                "올리는 곳: pipe.c:81 · fork.c:122 · fcntl.c:32 · open.c:156 (f_count) / inode.c:238 단 한 번 (파이프 i_count)")
    nbox(d, p, 1100, 4400, 8600, 3300, "fd 슬롯들",
         "부모·ls·cnt 의 filp[] — 여러 프로세스, 여러 번호", None, K.PAPER, s1=16, s2=13)
    d.text(p, 9900, 5100, 4300, 600, "f_count", 15, K.TEAL, True)
    arrow(d, p, 10300, 5700, "→", 26)
    nbox(d, p, 12300, 4400, 8600, 3300, "struct file ×2",
         "읽기 file · 쓰기 file — f_count = 그 file 을 가리키는 fd 수", K.TEAL, s1=16, s2=13)
    d.text(p, 21100, 5100, 4300, 600, "i_count", 15, K.TEAL, True)
    arrow(d, p, 21500, 5700, "→", 26)
    nbox(d, p, 23500, 4400, 9100, 3300, "파이프 inode ×1",
         "i_count = 살아 있는 file 구조체 수", K.PAPER, s1=16, s2=13)
    cards_sz(d, p, [
        ("f_count 가 바뀌는 곳",
         "+ sys_pipe:81 (예약)\n+ fork.c:122 (모든 열린 file)\n+ fcntl.c:32 (dup·dup2·F_DUPFD)\n"
         "− open.c:204 (close)\n− exec(표시된 것만) · exit(전부)"),
        ("파이프 i_count 가 바뀌는 곳",
         "= 2 : inode.c:238 단 한 번\n− 1 : iput:159 — file 의 f_count 가 0 이 될 때만\n\n"
         "fork 는 pwd·root·executable 만 i_count++ (fork.c:123–128) — 파이프 inode 는 아니다."),
    ], y=8100, h=5300, t_size=16, b_size=14)
    d.banner(p, "결론 — 파이프 i_count 는 2(양쪽 file 생존) / 1(한쪽 해제) / 0(해제) 세 값만 가진다", y=14700, size=18)

    # ── 17 close → iput ───────────────────────────────────────
    p = d.slide("close 하나가 iput까지 가는 조건", K.S_CODE,
                "fs/open.c:192–208 · fs/inode.c:150–166 — fd 하나 닫기 ≠ 파일 닫기")
    src_panel(d, p, "src/fs/open.c", 196, 207, 1100, 4150, 15200, 8300, size=12,
                 caption_extra="sys_close")
    src_panel(d, p, "src/fs/inode.c", 157, 165, 16900, 4150, 15700, 6600, size=12,
                 caption_extra="iput 파이프 특례")
    para(d, p, 16900, 11000, 15700, 3400,
         "158 wake_up — 잠든 상대를 깨워 재검사시킨다.\n159 --i_count, 아직 남았으면 반환.\n"
         "161 0 이면 free_page(i_size) — 버퍼 페이지 반납, 162–164 칸 초기화.", 14)
    para(d, p, 1100, 12700, 15200, 1800,
         "201 슬롯은 항상 비운다. 204 다른 fd 가 같은 file 을 가리키면 여기서 끝 — iput 에 가지 않는다.", 14)
    d.banner(p, "--f_count 가 0 이 되는 close 하나만 iput 에 도착한다 — 그 close 가 상대를 깨운다")

    # ── 18 링 버퍼 매크로 ─────────────────────────────────────
    p = d.slide("링 버퍼 매크로", K.S_CODE,
                "include/linux/fs.h:58–64 · include/linux/mm.h:4 · grep 은 제작 시 src/ 에서 실행한 결과")
    src_panel(d, p, "src/include/linux/fs.h", 58, 64, 1100, 4150, 19700, 5600, size=12)
    src_panel(d, p, "src/include/linux/mm.h", 4, 4, 21300, 4150, 11300, 2600, size=13)
    auto_pane(d, p, 21300, 7100, 11300, 7300, "grep -rn 'PIPE_EMPTY\\|PIPE_FULL\\|INC_PIPE' src/",
              "include/linux/fs.h:61:\n  #define PIPE_EMPTY ...\n"
              "include/linux/fs.h:62:\n  #define PIPE_FULL ...\n"
              "include/linux/fs.h:63:\n  #define INC_PIPE ...\n\n"
              "# 정의 3줄뿐 — pipe.c 는\n# 쓰지 않는다", start=12)
    para(d, p, 1100, 10100, 19700, 4400,
         "PIPE_SIZE = (HEAD − TAIL) & 4095 — 버퍼에 든 바이트 수.\n"
         "HEAD == TAIL 은 항상 '빈' 으로만 해석된다 → 한 칸을 비워 둔다 → 가득 = 4095 (4096 이 아니다).\n"
         "남은 공간 = (PAGE_SIZE−1) − PIPE_SIZE — write_pipe:46 의 식.", 15)

    # ── 19 상태도 2: HEAD/TAIL ────────────────────────────────
    p = d.slide("상태 변화도 2: HEAD/TAIL", K.S_STATE,
                "코드 추론으로 계산 · SIZE = (H−T)&4095 · 연속 구간: 쓰기 PAGE_SIZE−HEAD(pipe.c:54) · 읽기 PAGE_SIZE−TAIL(pipe.c:24) · Linux 0.11")
    states = [("① 빈", "H 0 · T 0\nSIZE 0", "다음 read 대기", K.PAPER),
              ("② 일부 참", "H 1000 · T 0\nSIZE 1000", "대기 없음", K.PAPER),
              ("③ 읽힘", "H 1000 · T 600\nSIZE 400", "대기 없음", K.PAPER),
              ("④ 가득", "H 599 · T 600\nSIZE 4095", "다음 write 대기(46)", K.TEAL),
              ("⑤ 다시 빈", "H 599 · T 599\nSIZE 0", "다음 read 대기(18)", K.PAPER)]
    bw, gap = 5500, 1000
    for i, (t, hv, nxt, fill) in enumerate(states):
        x = 1100 + i * (bw + gap)
        d.shape(p, x, 4400, bw, 3300, fill)
        d.text(p, x + 250, 4600, bw - 500, 700, t, 16, K.INK, True)
        d.text(p, x + 250, 5450, bw - 500, 1200, hv, 14, K.INK, mono=True)
        d.text(p, x + 250, 6850, bw - 500, 600, nxt, 12, K.INK)
        if i < 4:
            arrow(d, p, x + bw + 150, 5500, "→", 20, K.TEAL, w=800)
    trans = ["write 1000\n62–63: H += 1000",
             "read 600\n32–33: T += 600",
             "write 3695\n1회 3096(=4096−1000) → H=0\n2회 599 → H=599",
             "read 4095\n1회 3496(=4096−600) → T=0\n2회 599 → T=599"]
    for i, t in enumerate(trans):
        x = 1100 + i * (bw + gap) + bw // 2 + 200
        nbox(d, p, x, 8100, bw + gap - 400, 2600, t.split("\n")[0], "\n".join(t.split("\n")[1:]),
             None, K.TEAL, s1=13, s2=11)
    para(d, p, 1100, 11100, 31500, 3300,
         "④ 에서 H 는 T 바로 앞(599 < 600) — 한 칸 비워 둔 '가득'. 이때 남은 공간 (4096−1)−4095 = 0 → write 는 46 에서 잠든다.\n"
         "⑤ 에서 H == T → SIZE 0 → read 는 18 에서 잠든다(쓰는 file 이 있으면).\n"
         "경계를 넘는 쓰기·읽기는 연속 구간만큼 먼저 하고 &4095 로 0 에 감긴 뒤 나머지를 한다 — 그래서 바깥 while 이 필요하다.", 14)

    # ── 20 read_pipe (1) ──────────────────────────────────────
    p = d.slide("read_pipe 한 줄씩 (1): 기다림", K.S_CODE,
                "fs/pipe.c:13–23 — 20 의 원 주석 \"are there any writers?\" (패널은 인라인 주석 생략)")
    code_x(d, p, "src/fs/pipe.c", 13, 23,
           "18 버퍼가 빈 동안:\n\n19 먼저 wake_up — 가득 차서\n잠든 writer 가 있으면 깨운다.\n\n"
           "20 i_count != 2 이면\n21 return read — EOF(0) 또는\n지금까지 읽은 수.\n\n"
           "22 아니면 sleep_on(&i_wait).\n\n20 이 실제로 묻는 것:\n'쓰기 file 구조체가 아직 있나'",
           size=13, expl_size=16)
    d.banner(p, "쓰는 쪽 판정은 프로세스도 fd 도 아닌 숫자 하나 — i_count 가 2 인가")

    # ── 21 read_pipe (2) ──────────────────────────────────────
    p = d.slide("read_pipe 한 줄씩 (2): 복사", K.S_CODE,
                "fs/pipe.c:24–38 — put_fs_byte 로 사용자 버퍼(FS 세그먼트)에 한 바이트씩")
    code_x(d, p, "src/fs/pipe.c", 24, 38,
           "24 연속 구간 = PAGE_SIZE − TAIL\n25–28 count · size 로 자른다.\n\n"
           "31–33 TAIL 을 먼저 전진(&4095)\n34–35 옛 TAIL 위치부터\n(char*)i_size[size++] 복사.\n\n"
           "37 끝에서 wake_up.\n\n"
           "17 바깥 루프는 count > 0 —\n요청량을 다 채울 때까지 18 로\n돌아간다.",
           size=12, expl_size=16)
    d.banner(p, "데이터가 일부 있어도 쓰는 쪽이 살아 있으면 잠든다 — '있는 만큼 반환'은 현대 POSIX 이야기")

    # ── 22 write_pipe (1) ─────────────────────────────────────
    p = d.slide("write_pipe 한 줄씩 (1): 기다림과 SIGPIPE", K.S_CODE,
                "fs/pipe.c:41–53 — 48 의 원 주석 \"no readers\" · include/signal.h:25 SIGPIPE 13")
    code_x(d, p, "src/fs/pipe.c", 41, 53,
           "46 남은 공간이 0 일 때만\n대기 분기에 들어간다.\n\n47 wake_up — 잠든 reader 깨움.\n"
           "48 i_count != 2 이면\n49 current->signal |= 1<<12\n50 written ? written : -1\n\n"
           "52 아니면 sleep_on.\n\n공간이 남아 있으면 읽는 쪽이\n없어도 그냥 쓴다.",
           size=12, expl_size=16)
    d.banner(p, "독자 검사는 46 의 '가득 참' 분기 안에만 있다 — SIGPIPE 는 버퍼가 찬 뒤에야")

    # ── 23 write_pipe (2) ─────────────────────────────────────
    p = d.slide("write_pipe (2): 복사와 원자성", K.S_CODE,
                "fs/pipe.c:54–68 · include/unistd.h:48 _PC_PIPE_BUF 는 이름뿐 — pathconf 계열 시스템 콜 없음")
    code_x(d, p, "src/fs/pipe.c", 54, 68,
           "54 연속 구간 = PAGE_SIZE − HEAD\n61–63 HEAD 전진(&4095)\n64–65 get_fs_byte 로 복사.\n\n"
           "원자성: 0.11 커널은 커널 모드에서\n선점되지 않는다 → count ≤ 그 순간의\n빈 공간이면 한 번에 끝난다.\n\n"
           "더 크면 52 에서 잠든 사이 다른\nwriter 가 끼어들 수 있다.",
           size=12, expl_size=16)
    d.banner(p, "PIPE_BUF 보장은 없다 — '4095바이트 이하면 원자적'도 틀림, 기준은 그 순간의 빈 공간")

    # ── 24 sleep_on / wake_up ─────────────────────────────────
    p = d.slide("sleep_on/wake_up 복습 (06회차)", K.S_CODE,
                "kernel/sched.c:151–165 · 188–194 · 117–119 — Ctrl-C·kill 로 못 깨운다는 결론은 코드 추론(시연 B 보조로만 확인)")
    src_panel(d, p, "src/kernel/sched.c", 151, 165, 1100, 4150, 15200, 10250, size=12,
                 caption_extra="sleep_on")
    src_panel(d, p, "src/kernel/sched.c", 188, 194, 16900, 4150, 15700, 4900, size=12,
                 caption_extra="wake_up")
    src_panel(d, p, "src/kernel/sched.c", 117, 119, 16900, 9350, 15700, 2800, size=11,
                 caption_extra="schedule")
    para(d, p, 16900, 12350, 15700, 2200,
         "i_wait 하나에 reader·writer 가 한 사슬. wake_up 은 머리 하나만, 깨어난 쪽이 163–164 에서 앞 대기자를 깨운다. "
         "161 TASK_UNINTERRUPTIBLE → 117–119 는 INTERRUPTIBLE 만 시그널로 깨운다.", 12)
    d.banner(p, "파이프에서 잠든 태스크는 시그널로 깨울 수 없다 — 깨우는 것은 상대의 wake_up 과 iput 뿐", y=14800, size=18)

    # ── 25 비교 ①-a read ──────────────────────────────────────
    p = d.slide("비교 ①-a: read 쪽 대기·반환 조건 전부", K.S_CMP,
                "범위 = sys_read 진입 전 검사(read_write.c:60–67) + read_pipe 의 대기·반환 조건 전부(pipe.c:17–37)")
    d.table(p, 1100, 4250, [1800, 8600, 4300, 6000, 4300, 2500, 4000], [
        ["행", "조건", "대기", "반환값", "깨우는 대상", "시그널", "줄"],
        ["전1", "count == 0", "없음", "0", "—", "없음", "rw.c:62–63"],
        ["전2", "쓰기 file(f_mode 2)로 read", "없음", "-EIO", "—", "없음", "rw.c:67"],
        ["R1", "버퍼 빔 + 쓰는 file 있음(i_count 2)", "22 sleep_on", "(깨면 18 재검사)", "19 writer", "없음", "18–22"],
        ["R2", "버퍼 빔 + 쓰는 file 없음", "없음", "read (처음이면 0 = EOF)", "19 writer", "없음", "20–21"],
        ["R3", "데이터 ≥ 남은 count", "없음", "count", "37 writer", "없음", "24–37"],
        ["R4", "데이터 < count + 쓰는 file 있음", "복사 후 R1 로 잠듦", "부분 반환 없음", "19 writer", "없음", "17–22"],
        ["R5", "데이터 < count + 쓰는 file 없음", "없음", "부분 개수", "19 writer", "없음", "17–21"],
    ], row_h=1150, size=13)
    d.shape(p, 1100, 4250 + 6 * 1150, 300, 1150, K.ORANGE)
    para(d, p, 1100, 13600, 31500, 1000,
         "R4 — 0.11 특이점: 데이터가 일부 있어도 쓰는 쪽이 살아 있으면 요청량을 채울 때까지 반환하지 않는다(17 의 count > 0).", 14, K.TEAL, True)

    # ── 26 비교 ①-b write ─────────────────────────────────────
    p = d.slide("비교 ①-b: write 쪽 대기·반환 조건 전부", K.S_CMP,
                "범위 = sys_write 진입 전 검사(read_write.c:88–94) + write_pipe 의 대기·반환 조건 전부(pipe.c:45–67)")
    d.table(p, 1100, 4250, [1800, 8600, 4300, 6000, 4300, 2500, 4000], [
        ["행", "조건", "대기", "반환값", "깨우는 대상", "시그널", "줄"],
        ["전1", "count == 0", "없음", "0", "—", "없음", "rw.c:90–91"],
        ["전2", "읽기 file(f_mode 1)로 write", "없음", "-EIO", "—", "없음", "rw.c:94"],
        ["W1", "공간 ≥ count + 읽는 file 있음", "없음", "count", "67 reader", "없음", "54–67"],
        ["W2", "공간 ≥ count + 읽는 file 없음", "없음", "count (W1 과 같다)", "67", "없음", "46 통과"],
        ["W3", "공간 < count + 읽는 file 있음", "공간 0 에서 52", "count (이어 씀)", "47 reader", "없음", "46–52"],
        ["W4", "공간 0 + 읽는 file 없음", "없음", "written 또는 -1", "47", "SIGPIPE", "48–50"],
    ], row_h=1150, size=13)
    d.shape(p, 1100, 4250 + 4 * 1150, 300, 1150, K.ORANGE)
    para(d, p, 1100, 12500, 31500, 2000,
         "W2 — 0.11 특이점: 읽는 쪽이 없어도 버퍼가 4095 로 찰 때까지 write 는 성공한다. "
         "W4 의 -1 은 래퍼에서 errno = 1(EPERM) — EPIPE 가 아니다. 기본 동작이면 ret_from_sys_call 에서 "
         "do_exit(0x1000) 이라 사용자 코드는 반환값을 보지 못한다(30장).", 14)

    # ── 27 비교 ② fd 연산 ─────────────────────────────────────
    p = d.slide("비교 ②: fd 연산과 두 카운트", K.S_CMP,
                "범위 = fd 를 만들고·복제하고·없애는 연산 전부 — pipe.c:78–107 · fork.c:120–122 · fcntl.c:32,38 · open.c:204–206 · exec.c:324–327 · exit.c:115–117")
    d.table(p, 1100, 4250, [5600, 8300, 6400, 4800, 6400], [
        ["연산", "f_count", "파이프 i_count", "대기자 깨움", "소스 줄"],
        ["pipe", "새 file 2개, 각 1", "= 2", "없음", "pipe.c:81 · inode.c:238"],
        ["fork", "모든 열린 file +1", "불변", "없음", "fork.c:120–122"],
        ["dup · dup2 · F_DUPFD", "+1 (dup2 는 먼저 newfd close)", "불변", "dup2 의 close 가 할 수도", "fcntl.c:32, 38"],
        ["close", "−1, 0 이면 iput", "−1 (f_count 0 일 때만)", "iput:158 wake_up", "open.c:204–206"],
        ["exec", "표시된 fd 만 close, 나머지 상속", "불변(대개)", "close 와 같음", "exec.c:324–327"],
        ["exit", "열린 fd 전부 close", "0 까지 갈 수 있음", "close 와 같음", "exit.c:115–117"],
    ], row_h=1200, size=13)
    para(d, p, 1100, 12850, 31500, 1700,
         "fork 와 exec 는 i_count 를 바꾸지 않는다. exec 는 close-on-exec 표시가 없는 파이프 fd 를 그대로 넘긴다 → "
         "자식이 close 하지 않으면 exec 된 프로그램이 쓰기 끝을 평생 들고 있다.", 14, K.TEAL, True)

    # ── 28 상태도 1 ───────────────────────────────────────────
    p = d.slide("상태 변화도 1: 파이프 inode의 생애", K.S_STATE,
                "유지 조건: i_count 는 fd 수가 아니라 file 구조체 수 · 각 화살표 = 원인 함수:줄 / 바뀌는 값 · Linux 0.11")
    row1 = [("빈 inode_table 칸", "i_count 0", K.MUTED),
            ("생성됨", "i_count 2 · f_count 1/1 · fd 2개\nHEAD = TAIL = 0 · i_size = 페이지", K.PAPER),
            ("양쪽 열림·공유", "i_count 2 유지\nf_count 읽기 n · 쓰기 m", K.TEAL)]
    for i, (t, s, fill) in enumerate(row1):
        x = 1100 + i * 11000
        nbox(d, p, x, 4300, 9500, 2200, t, s, fill, K.INK, s1=16, s2=12)
        if i < 2:
            arrow(d, p, x + 9650, 4900, "→", 22, K.TEAL, w=1200)
    d.text(p, 1100, 6600, 10500, 1100,
           "sys_pipe:98 → get_empty_inode 224 (1)\n→ 234 페이지 · 238 (2) · 240 i_pipe", 11, K.TEAL)
    d.text(p, 12100, 6600, 10300, 1100,
           "fork: fork.c:122 f_count 만 증가\n↻ fork·dup2·close 반복 — f_count 만 증감", 11, K.TEAL)
    row2 = [("(a) 쓰는 쪽 없음", "i_count 1 · 남은 데이터는 읽히고\n빈 순간 read_pipe:20–21 → 0 / 읽은 수", K.PAPER),
            ("(b) 읽는 쪽 없음", "i_count 1 · 4095 까지 write 성공\n찬 순간 write_pipe:48–50 SIGPIPE", K.PAPER),
            ("해제", "i_count 0 · free_page(i_size)\ni_count·i_dirt·i_pipe = 0", K.MUTED)]
    for i, (t, s, fill) in enumerate(row2):
        x = 1100 + i * 11000
        nbox(d, p, x, 8700, 9500, 2300, t, s, fill, K.INK, s1=16, s2=12)
    d.text(p, 23100, 6600, 9500, 2000,
           "↙ (a) 쓰기 file 마지막 close\nopen.c:204 → 0 → 206 iput\n→ 158 wake_up · 159 i_count 2→1\n"
           "↙ (b) 읽기 file 마지막 close — 같은 경로", 11, K.ORANGE, True)
    arrow(d, p, 21100, 9300, "→", 22, K.TEAL, w=1200)
    d.text(p, 12100, 11150, 20500, 1000,
           "남은 file 의 마지막 close → iput:159 i_count 1→0 → 161 free_page · 162–164 초기화 → 해제", 12, K.TEAL, True)
    para(d, p, 1100, 12300, 31500, 2200,
         "'양쪽 열림' 상태 안에서 fork·dup2·close 가 아무리 반복돼도 i_count 는 2 에 머문다 — 바뀌는 것은 f_count 뿐. "
         "i_count 가 2 → 1 로 내려가는 유일한 순간이 '한쪽 file 의 f_count 가 0' 인 close 다.", 14)

    # ── 29 핵심 질문 추적 ─────────────────────────────────────
    p = d.slide("핵심 질문 추적: 남은 쓰기 fd는 누구 것인가", K.S_BG,
                "fs/pipe.c:20–22 · kernel/exit.c:35–44 send_sig 는 비트만 세운다 · kernel/sched.c:161 — (2)의 '재부팅 외 해제 불가'는 코드 추론, 시연하지 않음")
    cards_sz(d, p, [
        ("(1) 부모가 close(p[1]) 누락",
         "부모: wait 로 cnt 를 기다림\ncnt: read_pipe:22 에서 잠듦\n\n"
         "쓰기 f_count ≥ 1 (부모 fd) → iput 없음 → i_count 2 그대로.\n\n서로 기다린다."),
        ("(2) cnt 자식이 close(p[1]) 누락",
         "cnt 가 자기 자신의 쓰기 fd 를 기다린다.\n\n"
         "UNINTERRUPTIBLE 이라 Ctrl-C · kill -9 도 비트만 세우고(send_sig) 깨우지 못한다.\n\n"
         "재부팅 외 해제 불가 (코드 추론)."),
        ("(3) 무관한 자식이 상속",
         "pipe 뒤에 fork 된 다른 자식이 p[1] 을 들고 exec 했다.\n\n"
         "그 자식이 끝나거나 close 할 때까지 EOF 가 오지 않는다.\n\n"
         "셸이 fd 정리를 꼼꼼히 하는 이유."),
    ], y=4300, h=9300, t_size=16, b_size=14)
    d.banner(p, "'누가 쓰기 끝을 들고 있나'를 모든 프로세스의 모든 fd 에서 찾아야 한다 — f_count 가 그 합이다", y=14000, size=17)

    # ── 30 SIGPIPE exit 16 ────────────────────────────────────
    p = d.slide("SIGPIPE의 끝: 0.11에서는 \"exit 16\"", K.S_CODE,
                "kernel/signal.c:93–101 · system_call.s:119 · exit.c:175–177 · include/sys/wait.h:13,15 · errno.h:51 EPIPE 는 정의만 — 12회차 연결")
    src_panel(d, p, "src/kernel/signal.c", 93, 101, 1100, 4150, 14000, 6200, size=13,
                 caption_extra="do_signal 기본 동작")
    for i, (t, s) in enumerate([
            ("write_pipe:49", "signal |= 1<<(13−1)"),
            ("ret_from_sys_call:119", "call _do_signal (signr 13)"),
            ("do_signal:100", "do_exit(1<<12) = do_exit(0x1000)"),
            ("sys_waitpid:177", "status = 0x1000 그대로"),
            ("wait.h:13·15", "WIFEXITED 참 · WEXITSTATUS = 16")]):
        y = 4150 + i * 2000
        nbox(d, p, 15700, y, 16900, 1700, t, s, K.TEAL if i == 4 else K.PAPER, s1=14, s2=12)
    para(d, p, 1100, 10700, 14000, 3800,
         "SIG_IGN(handler 1)이면 94–95 에서 무시 → write 는 -1, errno = 1(EPERM).\n"
         "exec.c:322–323 이 모든 handler 를 NULL 로 되돌리므로 셸의 SIG_IGN 은 exec 된 프로그램에 남지 않는다.", 13)
    d.banner(p, "SIGPIPE 로 죽은 자식은 시그널 종료가 아니라 'exit 16' 으로 보고된다", y=14500, size=18)

    # ── 31 파이프에 없는 것들 ─────────────────────────────────
    p = d.slide("파이프에 없는 것들", K.S_CMP,
                "범위 = 일반 파일에는 되지만 0.11 파이프에서 다르게 동작하는 연산 — read_write.c:30–34, 79–80 · fcntl.c:67–68 · stat.c:23,27,28 · namei.c:443–445")
    src_panel(d, p, "src/fs/read_write.c", 30, 34, 1100, 4150, 31500, 3700, size=12,
              caption_extra="sys_lseek")
    para(d, p, 1100, 8000, 31500, 1100,
         "파이프 inode 의 i_dev = 0 → IS_SEEKABLE(0) 거짓(fs.h:24) → 30–32 에서 -EBADF · "
         "33–34 의 -ESPIPE 는 도달 불가", 14)
    d.table(p, 1100, 9300, [5600, 13700, 12200], [
        ["연산", "0.11 파이프에서", "근거"],
        ["lseek", "-EBADF (ESPIPE 아님)", "read_write.c:30–32"],
        ["fcntl(F_SETFL, O_NONBLOCK)", "성공하지만 f_flags 저장만 — pipe.c 는 안 읽음 → 항상 블록", "fcntl.c:67–68"],
        ["fstat", "st_mode 0 · st_size = 커널 페이지 주소 · st_rdev = HEAD", "stat.c:23, 27, 28"],
        ["이름 있는 파이프(FIFO)", "mknod 로 S_IFIFO 노드는 생기나 i_pipe 없음 → read 는 -EINVAL", "namei.c:443 · read_write.c:79–80"],
    ], row_h=1000, size=13)
    para(d, p, 1100, 14500, 31500, 1000,
         "게스트에 /usr/bin/mkfifo 가 있어도 이름 있는 파이프는 동작하지 않는다(코드 추론) · S_IFIFO 는 stat.h:25 에 정의만.", 13, K.MUTED)

    # ── 32 비용 ───────────────────────────────────────────────
    p = d.slide("파이프 하나의 비용", K.S_WRAP,
                "include/linux/fs.h:43–45 NR_OPEN 20 · NR_INODE 32 · NR_FILE 64 · fs/inode.c:161 free_page")
    d.table(p, 1100, 4300, [7500, 6000, 7000, 11000], [
        ["자원", "파이프 하나가 쓰는 양", "전체 한도", "어디서 잡고 어디서 놓나"],
        ["fd 슬롯", "2", "프로세스당 NR_OPEN 20", "pipe.c:87–91 · close"],
        ["file 구조체", "2", "시스템 NR_FILE 64", "pipe.c:79–81 · f_count 0"],
        ["inode 칸", "1", "시스템 NR_INODE 32", "get_empty_inode · iput:162"],
        ["물리 페이지", "1장 (4 KiB 중 4095 사용)", "메모리", "inode.c:234 · inode.c:161"],
    ], row_h=1400, size=15)
    para(d, p, 1100, 11700, 31500, 2600,
         "file 칸과 inode 칸은 시스템 전체가 나눠 쓴다 — 파이프 32 개면 file 표 64 칸이 모두 찬다.\n"
         "해제는 마지막 file 의 iput 에서 한 번에: 페이지 반납과 inode 칸 비우기가 같은 순간이다.", 15)
    d.banner(p, "fd 2 · file 2 · inode 1 · 페이지 1 — 쓰기 끝 하나를 잊으면 이 네 가지가 모두 남는다")

    # ── 33 시연 환경 ──────────────────────────────────────────
    p = d.slide("시연 환경", K.S_DEMO,
                "pipe.c·read_write.c·sched.c 는 src 와 lab 이 같은 파일(diff -q 차이 없음, 제작 시 확인) — 다른 파일은 함수 이름 중단점")
    d.table(p, 1100, 4250, [7200, 24300], [
        ["항목", "내용"],
        ["실행", "lab/ 빌드 · QEMU i386 -s -S · GDB target remote :1234 · 커널 원본 미수정"],
        ["줄 중단점", "pipe.c:22 · pipe.c:49 — src 줄 번호를 그대로 쓸 수 있다"],
        ["심볼", "밑줄 없음 — lab/System.map: get_pipe_inode · read_pipe · write_pipe · sys_pipe"],
        ["게스트 프로그램", "pipels.c · cnt.c · sigpipe.c — " + LABEL],
        ["빌드", "게스트 gcc(/usr/local/bin/gcc, 실행 확인 전) → 실패 시 호스트 크로스 컴파일 → 사전 캡처"],
        ["캡처 보관", "materials/16-pipe/captures/ — 현재 미확보, 이 덱은 예상 출력(실측 아님) 패널"],
    ], row_h=1250, size=14)
    para(d, p, 1100, 13300, 31500, 1300,
         "주의 — 게스트 셸 자체가 파이프를 쓰면 먼저 걸릴 수 있다. 정지할 때마다 p current->pid 로 대상인지 확인한다.", 14, K.TEAL)

    # ── 34 시연 A ─────────────────────────────────────────────
    p = d.slide("시연 A: 정상 파이프라인과 파이프 inode", K.S_DEMO,
                "fs/inode.c:228–242 · fs/pipe.c:13 — 기대값은 14·15장의 코드 읽기 결과와 대조한다")
    auto_pane(d, p, 1100, 4150, 19700, 10250, "GDB — 시연 A 절차",
              "(gdb) break get_pipe_inode\n(gdb) c\n# 게스트: ./pipels\n"
              "(gdb) p current->pid        # pipels 인지 확인\n"
              "(gdb) finish                # 반환값 = 새 inode\n"
              "(gdb) p *$\n(gdb) p/x $->i_size\n"
              "(gdb) p $->i_zone[0]\n(gdb) p $->i_zone[1]\n\n"
              "(gdb) break read_pipe\n(gdb) c\n"
              "(gdb) p inode->i_count\n(gdb) p count\n(gdb) delete\n(gdb) c", start=13)
    para(d, p, 21300, 4150, 11300, 10250,
         "관찰 대상\n\n"
         "· i_count = 2 (238)\n· i_pipe = 1 (240)\n· i_dev = 0 · i_mode = 0 (223)\n"
         "· i_size = 하위 12비트가 0 인 주소 — get_free_page\n· HEAD = TAIL = 0 (239)\n\n"
         "· cnt 가 읽기 시작할 때도 i_count 2\n· count = 512 (cnt 의 버퍼 크기)\n\n"
         "게스트 출력: /usr/bin 항목 수와 바이트 수 한 줄 — 숫자는 캡처 값을 그대로 쓴다.", 14)

    # ── 35 캡처 A ─────────────────────────────────────────────
    p = d.slide("캡처 A: 새 파이프 inode", K.S_DEMO, CAPNOTE)
    d.placeholder_output(p, 1100, 4150, 9800, 10250,
                         "$ ./pipels\n<줄 수> <바이트 수>\n$\n\n# cnt 의 한 줄 —\n# 값은 캡처 후 기입",
                         "10-a-pipe-inode.png")
    d.placeholder_output(p, 11400, 4150, 21200, 10250,
                         "(gdb) finish\nValue returned is $1 = (struct m_inode *) 0x…\n"
                         "(gdb) p $1->i_count\n$2 = 2\n(gdb) p $1->i_pipe\n$3 = 1\n"
                         "(gdb) p $1->i_dev\n$4 = 0\n(gdb) p/x $1->i_size\n$5 = 0x…000   # 4 KiB 정렬\n"
                         "(gdb) p $1->i_zone[0]\n$6 = 0\n(gdb) p $1->i_zone[1]\n$7 = 0",
                         "10-a-pipe-inode.png")

    # ── 36 시연 B ─────────────────────────────────────────────
    p = d.slide("시연 B: 쓰기 끝을 안 닫으면", K.S_DEMO,
                "fs/pipe.c:22 · fs/inode.c:157–159 · fs/open.c:204 — Ctrl-C 보조 시연은 리허설로 확인한 경우에만(17·18회차 주제)")
    auto_pane(d, p, 1100, 4150, 19700, 10250, "GDB — 시연 B 절차",
              "(gdb) break pipe.c:22\n(gdb) c\n# 게스트: ./pipels -k\n"
              "# ls 출력이 남아 있으면 c 를 몇 번 — 빈 버퍼에서 정지\n"
              "(gdb) p current->pid\n(gdb) p inode->i_count     # 2\n"
              "(gdb) p inode->i_zone[0]\n(gdb) p inode->i_zone[1]   # H == T\n\n"
              "(gdb) delete\n(gdb) break iput if inode->i_pipe\n(gdb) c\n"
              "# 약 10초 뒤 — 부모의 close(p[1])\n"
              "(gdb) p inode->i_count     # 2 (159 직전)\n(gdb) next\n(gdb) next\n"
              "(gdb) p inode->i_count     # 1\n(gdb) c", start=13)
    para(d, p, 21300, 4150, 11300, 10250,
         "확인할 것\n\n"
         "· 잠든 동안 i_count 2 — 쓰기 file 을 ls 와 부모가 가졌고 ls 가 죽어도 부모 것이 남는다.\n\n"
         "· ls 가 종료하며 fd1 을 닫을 때는 iput 에 오지 않는다 — open.c:204 에서 반환.\n\n"
         "· iput 정지는 부모의 close(p[1]) 때 한 번 — 2 → 1.\n\n"
         "· 그 직후 게스트에 cnt 출력.", 14)

    # ── 37 캡처 B ─────────────────────────────────────────────
    p = d.slide("캡처 B: 잠든 reader와 깨우는 iput", K.S_DEMO,
                CAPNOTE + " · 지연 10초는 lab 프로그램 인자(-k)")
    d.placeholder_output(p, 1100, 4150, 15200, 10250,
                         "Breakpoint 1, read_pipe (...)\n    at pipe.c:22\n"
                         "(gdb) p current->pid\n$1 = <cnt pid>\n"
                         "(gdb) p inode->i_count\n$2 = 2\n"
                         "(gdb) p inode->i_zone[0]\n$3 = <H>\n"
                         "(gdb) p inode->i_zone[1]\n$4 = <H>      # H == T",
                         "20-b-sleep.png")
    d.placeholder_output(p, 16900, 4150, 15700, 10250,
                         "Breakpoint 2, iput (inode=0x…)\n    at inode.c:…\n"
                         "(gdb) p current->pid\n$5 = <pipels pid>\n"
                         "(gdb) p inode->i_count\n$6 = 2\n(gdb) next\n(gdb) next\n"
                         "(gdb) p inode->i_count\n$7 = 1\n(gdb) c\n# 게스트: <줄 수> <바이트 수>",
                         "21-b-iput.png")

    # ── 38 sigpipe.c ──────────────────────────────────────────
    p = d.slide("시연 C 프로그램: sigpipe.c", K.S_DEMO,
                "include/sys/wait.h:13 WIFEXITED 는 괄호 짝이 맞지 않는다 — 게스트 헤더가 같으면 (st & 0xFF) == 0 으로 직접 쓴 판을 쓴다")
    user_code(d, p, "sigpipe.c", 16, 24, 1100, 4150, 15200, 7300, 13)
    user_code(d, p, "sigpipe.c", 25, 36, 16900, 4150, 15700, 7300, 13)
    para(d, p, 1100, 11750, 31500, 2900,
         "17–18 읽는 자식 r 은 아무것도 읽지 않고 _exit · 19 부모도 p[0] 을 닫는다 → 읽기 file f_count 0 → iput → i_count 1.\n"
         "21–31 쓰는 자식 w 는 1024 바이트씩 6번 write, 매번 결과를 stderr 로 · 인자가 있으면(-i) SIGPIPE 를 SIG_IGN.\n"
         "33–35 부모가 w 의 status 를 받아 출력.", 14)

    # ── 39 시연 C ─────────────────────────────────────────────
    p = d.slide("시연 C: 읽는 쪽이 먼저 죽으면", K.S_DEMO,
                "fs/pipe.c:46–50 · kernel/signal.c:93–101 — 간이 대체: yes | head -1 + break pipe.c:49 (출력으로는 안 보임)")
    auto_pane(d, p, 1100, 4150, 19700, 10250, "GDB — 시연 C 절차",
              "(gdb) break pipe.c:49\n(gdb) c\n# 게스트: ./sigpipe\n"
              "(gdb) p written                              # 1023\n"
              "(gdb) p count                                # 1\n"
              "(gdb) p (inode->i_zone[0]-inode->i_zone[1])&4095   # 4095\n"
              "(gdb) p inode->i_count                       # 1\n\n"
              "(gdb) break do_signal\n(gdb) c\n(gdb) p signr                                # 13\n(gdb) c\n\n"
              "# 이어서 게스트: ./sigpipe -i  (같은 중단점)", start=13)
    para(d, p, 21300, 4150, 11300, 10250,
         "계산으로 미리 맞춘다\n\n"
         "write#0–#2: 1024 × 3 = 3072\n남은 공간 4095 − 3072 = 1023\n\n"
         "write#3: 1023 바이트를 넣은 순간 공간 0 → 46 분기 → 48 i_count 1 → 49 SIGPIPE → 50 written = 1023\n\n"
         "count 는 1 남는다(1024 − 1023).\n\n기본 동작이면 사용자 코드로 못 돌아온다.", 14)

    # ── 40 캡처 C-1 ───────────────────────────────────────────
    p = d.slide("캡처 C-1: 기본 동작", K.S_DEMO, CAPNOTE)
    d.placeholder_output(p, 1100, 4150, 19700, 10250,
                         "$ ./sigpipe\n"
                         "write#0 -> 1024 errno 0\n"
                         "write#1 -> 1024 errno 0\n"
                         "write#2 -> 1024 errno 0\n"
                         "writer status=0x1000 exited=1 code=16\n$",
                         "30-c-default.png")
    para(d, p, 21300, 4150, 11300, 10250,
         "#3 줄이 없다\n\n1024 × 3 = 3072 바이트 뒤 네 번째 write 는 1023 바이트만 들어간 순간 SIGPIPE.\n\n"
         "ret_from_sys_call → do_signal → do_exit(0x1000) — write 의 반환값(1023)을 사용자 코드가 보지 못한다.\n\n"
         "status 0x1000 → 'exit 16'(30장).", 14)

    # ── 41 캡처 C-2 ───────────────────────────────────────────
    p = d.slide("캡처 C-2: SIG_IGN", K.S_DEMO, CAPNOTE)
    d.placeholder_output(p, 1100, 4150, 19700, 10250,
                         "$ ./sigpipe -i\n"
                         "write#0 -> 1024 errno 0\n"
                         "write#1 -> 1024 errno 0\n"
                         "write#2 -> 1024 errno 0\n"
                         "write#3 -> 1023 errno 0\n"
                         "write#4 -> -1 errno 1\n"
                         "write#5 -> -1 errno 1\n"
                         "writer status=0x0 exited=1 code=0\n$",
                         "31-c-ignore.png")
    para(d, p, 21300, 4150, 11300, 10250,
         "#3 -> 1023 — 부분 쓰기, pipe.c:50 의 written.\n\n"
         "#4·#5 -> -1 — 처음부터 공간 0, written 0 → -1 → 래퍼가 errno = 1.\n\n"
         "errno 1 은 EPERM — EPIPE(32)가 아니다.\n\n"
         "status 0x0 — 쓰는 자식은 _exit(0) 으로 정상 종료.", 14)

    # ── 42 관찰 vs 추론 ───────────────────────────────────────
    p = d.slide("관찰 vs 추론 — 오늘 시연의 경계", K.S_DEMO,
                "캡처 각주 5항목: lab/ 빌드 · QEMU i386 · GDB · 수정 없음/있음(내용) · 캡처 날짜 — 현재 캡처 미확보, 확보 후 관찰 열을 확정")
    qbox(d, p, 1100, 4150, 15400, 10250, "관찰 — 캡처로 확인할 것",
         "· 새 파이프 inode: i_count 2 · i_pipe 1 · i_dev 0 · i_size 4 KiB 정렬 (A)\n"
         "· pipe.c:22 에서 잠든 cnt, i_count 2, H == T (B)\n"
         "· 부모 close(p[1]) 때만 iput 정지, i_count 2 → 1, 직후 출력 (B)\n"
         "· written 1023 · SIZE 4095 · i_count 1 · signr 13 (C)\n"
         "· status 0x1000 / SIG_IGN 판 -1 errno 1 (C)", K.TEAL, 14)
    qbox(d, p, 17000, 4150, 15600, 10250, "추론 — src/ 코드 읽기로만 아는 것",
         "· UNINTERRUPTIBLE 이라 Ctrl-C · kill -9 로 못 깨운다 (sched.c:161, 117–119)\n"
         "· R4 — 부분 반환 없이 잠든다 (pipe.c:17)\n"
         "· W2 — 읽는 쪽 없이도 4095 까지 성공 (pipe.c:46)\n"
         "· lseek -EBADF · FIFO -EINVAL · O_NONBLOCK 무시\n"
         "· 상태도 2 의 HEAD/TAIL 숫자\n\n"
         "구분 규칙 — 화면에 찍힌 것만 관찰.", K.MUTED, 14)

    # 43 바이트 스트림·부분 I/O·메시지 경계 구분
    A.pipe_stream(d)

    # ── 44 질문의 답 ──────────────────────────────────────────
    p = d.slide("질문의 답", K.S_ANS,
                "fs/pipe.c:18–22 · fs/inode.c:238 · fs/open.c:204 · kernel/fork.c:122 · fs/fcntl.c:32 · fs/inode.c:158 · kernel/sched.c:161")
    d.flow(p, [
        ("① 빈 버퍼", "read_pipe:18\nPIPE_SIZE == 0"),
        ("② i_count != 2 ?", "pipe.c:20\n2 면 잠든다"),
        ("③ i_count 의 뜻", "inode.c:238\nfile 구조체 수"),
        ("④ 쓰기 file 해제", "open.c:204\nf_count 가 0 일 때만"),
    ], y=4300, h=3500, title_size=16)
    arrow(d, p, 1450, 7850, "↓", 20, K.TEAL, w=1400, h=850)
    d.flow(p, [
        ("⑤ f_count 의 뜻", "fork.c:122 · fcntl.c:32\n모든 프로세스의 모든 fd"),
        ("⑥ 하나라도 남으면", "iput 없음\n→ wake_up 없음"),
        ("⑦ 잠든 곳", "pipe.c:22 sleep_on\nUNINTERRUPTIBLE"),
        ("⑧ 영원히", "시그널도 못 깨움\nsched.c:117–119"),
    ], y=8700, h=3500, title_size=16)
    d.banner(p, "쓰기 fd 하나 = 쓰기 file 의 f_count 1 = i_count 2 유지 = 20 의 조건 거짓 = 영원한 sleep_on", y=12700, size=19)
    para(d, p, 1100, 14600, 31500, 1200,
         "답을 바꾸는 유일한 사건: 그 fd 를 가진 프로세스의 close · exec(표시된 경우) · exit.", 14, K.TEAL)

    # ── 44 흔한 오해 ──────────────────────────────────────────
    p = d.slide("흔한 오해 바로잡기", K.S_WRAP,
                "계획 §8 — 현대 POSIX·Linux 설명을 0.11 에 그대로 옮기지 않는다")
    cards_sz(d, p, [
        ("\"i_count 는 열린 fd 수\"", "아니다 — file 구조체 수. 파이프에서는 2 / 1 / 0 만 (inode.c:238)."),
        ("\"읽는 쪽이 죽으면 다음\nwrite 가 바로 SIGPIPE\"", "버퍼가 찰 때만 (pipe.c:46). 그전에는 성공한다 — W2."),
        ("\"read 는 있는 만큼\n돌려준다\"", "0.11 은 count 를 채울 때까지 잠든다 (pipe.c:17) — R4."),
    ], y=4300, h=4900, t_size=15, b_size=14)
    cards_sz(d, p, [
        ("\"Ctrl-C 로 언제든\n풀 수 있다\"", "sleep_on 은 TASK_UNINTERRUPTIBLE (sched.c:161). 풀렸다면 다른 프로세스가 쓰기 끝을 닫은 것."),
        ("\"SIGPIPE 사망은 시그널\n종료로 보고된다\"", "0.11 은 do_exit(0x1000) → WIFEXITED 참, exit 16."),
        ("\"O_NONBLOCK 이면\nEAGAIN\"", "fcntl 은 f_flags 에 저장만 (fcntl.c:67–68). pipe.c 는 보지 않는다."),
    ], y=9500, h=4900, t_size=15, b_size=14)

    # ── 45 현대 커널 ──────────────────────────────────────────
    p = d.slide("현대 커널과의 차이 (1장)", K.S_BG,
                "현대 Linux 는 참고만 — src/ 인용 없음 · 자세한 비교는 19회차")
    d.table(p, 1100, 4250, [6500, 12000, 13000], [
        ["축", "Linux 0.11 (1991)", "현대 Linux"],
        ["버퍼", "페이지 1장 링 · 용량 4095", "pipe_inode_info 페이지 링 · 기본 16장 64 KiB · F_SETPIPE_SZ"],
        ["원자성", "보장 크기 없음 (그 순간의 빈 공간)", "PIPE_BUF(4096) 이하 쓰기 원자적"],
        ["읽는 쪽 없음", "버퍼가 찰 때까지 성공 → SIGPIPE", "즉시 EPIPE + SIGPIPE"],
        ["read", "count 를 채울 때까지 잠듦", "있는 만큼 반환"],
        ["비차단·이름", "O_NONBLOCK 무시 · FIFO 동작 안 함", "EAGAIN · FIFO · pipe2(O_CLOEXEC)"],
        ["대기", "UNINTERRUPTIBLE", "시그널로 깨울 수 있음"],
    ], row_h=1200, size=14)
    para(d, p, 1100, 12900, 31500, 1600,
         "공통 — '쓰는 쪽 참조가 모두 사라져야 EOF' 규칙은 그대로다. 오늘의 핵심 질문은 지금도 유효하다.", 15, K.TEAL, True)

    # ── 46 ls | cnt 경로 ──────────────────────────────────────
    p = d.slide("ls | cnt 한 줄의 경로 (19회차 예고)", K.S_WRAP,
                "셸이 하는 일 / 커널이 하는 일 — 17(ls 출력이 터미널이 아니라 파이프로 감, isatty) · 19(종합)로 연결")
    d.text(p, 1100, 4100, 15000, 600, "셸 (사용자 공간)", 15, K.TEAL, True)
    d.flow(p, [
        ("pipe", "fd 2개"), ("fork ×2", "fd 복사"), ("dup2", "0/1 자리"),
        ("close", "남는 끝 정리"), ("exec", "ls · cnt"), ("wait ×2", "status"),
    ], y=4800, h=2500, title_size=16)
    d.text(p, 1100, 7700, 15000, 600, "커널 (src/)", 15, K.TEAL, True)
    d.flow(p, [
        ("sys_pipe", "pipe.c:71"), ("copy_process", "fork.c:122"),
        ("sys_dup2", "fcntl.c:36"), ("sys_close", "open.c:192"),
    ], y=8400, h=2400, title_size=16)
    d.flow(p, [
        ("do_execve", "exec.c:324"), ("write_pipe · read_pipe", "pipe.c:41 · 13"),
        ("iput", "inode.c:157"), ("do_exit", "exit.c:115"),
    ], y=11200, h=2400, title_size=16)
    d.banner(p, "19회차에서 이 두 줄을 시간축 하나로 합친다 — 지금까지 배운 것이 모두 등장한다", y=14300, size=18)

    # ── 47 이해 확인 ──────────────────────────────────────────
    p = d.slide("이해 확인 질문", K.S_QUIZ,
                "4문항(계획 §6) — 정답은 강의 중 공개 · 근거: pipe.c:17–22, 46–50 · open.c:204 · signal.c:96–100 · exit.c:177 · wait.h:13,15")
    qs = [
        ("Q1", "부모가 close(p[1]) 을 빠뜨렸다. ls 는 정상 종료했다. cnt 는 어디서 멈추고, 그때 i_count 는?",
         "정답 — pipe.c:22 sleep_on. 부모 fd 때문에 쓰기 f_count ≥ 1 → close 가 204 에서 반환, iput 없음 → "
         "i_count 2 그대로(20 거짓). 부모는 wait — 서로 기다린다."),
        ("Q2", "쓰는 쪽이 살아 있는 파이프에 10바이트가 있다. read(p[0], buf, 100) 은 무엇을 반환하는가?",
         "정답 — 즉시 반환하지 않는다. 10바이트 복사 후 17 의 count>0 루프로 18–22 에서 잠든다. "
         "90바이트가 더 오면 100, 쓰기 file 이 해제되면 지금까지 읽은 수."),
        ("Q3", "읽기 fd 가 모두 닫힌 파이프(10바이트 남음)에 write(p[1], buf, 100) 을 하면?",
         "정답 — 100 을 반환, SIGPIPE 없음. 남은 공간 4085 ≠ 0 이라 46 의 분기에 안 들어가고 독자 검사(48)는 그 안에만 있다."),
        ("Q4", "SIGPIPE 기본 동작으로 죽은 자식을 waitpid 로 받으면 status 는?",
         "정답 — 0x1000. do_signal 100 do_exit(1<<12), sys_waitpid:177 이 그대로 기록. "
         "하위 8비트 0 → WIFEXITED 참, WEXITSTATUS 16 — 'exit 16'."),
    ]
    for i, (tag, q, a) in enumerate(qs):
        y = 4100 + i * 2680
        qbox(d, p, 1100, y, 31500, 2580, tag, q, K.TEAL, 14)
        d.text(p, 1450, y + 1780, 30800, 760, wrap_kr(a, 30500, 11), 11, K.MUTED)

    # ── 48 정리와 다음 회차 ───────────────────────────────────
    p = d.slide("정리와 다음 회차", K.S_WRAP,
                "17회차 — 터미널 I/O · 파트 F «파이프·터미널» 계속 · fs/read_write.c:68–69 rw_char 가 연결 고리")
    cards_sz(d, p, [
        ("오늘 정리",
         "파이프 = 디스크 없는 inode + 페이지 1장 링 버퍼(4095)\n\n"
         "두 단계 카운트 — 판정은 i_count != 2\n\n"
         "잠듦은 UNINTERRUPTIBLE sleep_on, 깨움은 상대의 wake_up · iput\n\n"
         "SIGPIPE 는 버퍼가 찰 때만 — 결과는 exit 16"),
        ("17 예고 — 터미널 I/O",
         "cnt 는 파이프에서 읽을 때와 키보드에서 읽을 때 왜 다르게 기다리는가?\n\n"
         "sys_read 의 i_pipe 분기 대신 S_ISCHR 분기 → rw_char → tty_read."),
        ("떠나기 전 확인",
         "· 세 프로세스 fd 표를 그릴 수 있는가(10장)\n"
         "· f_count 와 i_count 가 각각 어디서 바뀌는가(16·27장)\n"
         "· R4 와 W2 를 설명할 수 있는가(25·26장)\n\n"
         "GDB 로 다시 확인 — 33–41장"),
    ], y=4300, h=9800, t_size=17, b_size=14)
    d.banner(p, "쓰기 끝 하나를 잊으면 read 는 영원히 잔다 — 다음은 같은 read 가 키보드 앞에서 기다리는 방식")


if __name__ == "__main__":
    K.run(globals())

# 16회차 상세 슬라이드 제작 계획 — 파이프와 리다이렉션

- 기준: materials/course-plan.md `# 16. 파이프와 리다이렉션` 절(신규 회차) · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/16-pipe.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성: `scripts/make_16_pipe.py` · 검사: `scripts/check_deck.py scripts/make_16_pipe.py`
- 장수: 원천 42장 → 상세 설계 48장 → **현재 49장** (바이트 스트림·I/O 반복 +1)
- 현재 보강: [00-additions.md](00-additions.md) §1–3의 16회차. 아래 세부 목록·그림은 보강 전 번호이며 현재 번호와 120분 운영안은 보강 사양을 따른다.
- 로드맵 위치: 파트 F «파이프·터미널» · 16/20 (파트 F의 첫 회차, 완료 01–15)

## 1. 회차 개요

**핵심 질문** (원문 그대로, 슬라이드 01·02·43에 사용)

쓰는 쪽 fd 하나를 닫지 않으면 왜 `read`가 영원히 잠드는가?

**학습 목표** (원문 계승)

1. `pipe → fork → dup2 → close → exec` 순서로 `ls | cnt`를 만드는 사용자 C 코드를 직접 쓰고, 각 호출이 `src/`의 어느 함수(`sys_pipe`, `copy_process`의 `f_count++`, `sys_dup2`, `sys_close`, `do_execve`의 close-on-exec 처리)로 가는지 줄 번호로 추적한다.
2. 파이프의 **두 단계 참조 카운트** — fd 슬롯 → `struct file`(`f_count`), `struct file` → 파이프 inode(`i_count`, 처음부터 2) — 를 그림으로 그리고, `read_pipe`의 `inode->i_count != 2`(`pipe.c:20`)가 "쓰기용 file 구조체가 해제되었는가"를 뜻한다는 것으로 핵심 질문에 답한다.
3. 페이지 1장짜리 링 버퍼를 `PIPE_HEAD`/`PIPE_TAIL`/`PIPE_SIZE`(`fs.h:58–60`)로 계산하고, 용량이 4095인 이유, `i_size`에 페이지 주소를 넣고 `i_zone[0]/[1]`을 HEAD/TAIL로 쓰는 필드 재사용을 설명한다.
4. `read_pipe`/`write_pipe`의 대기·반환 조건을 (버퍼 빈/참) × (상대 존재/부재) 전 조합으로 표에 채우고, 0.11의 특이점(요청량을 채울 때까지 잠드는 `read`, 버퍼가 찰 때까지 성공하는 `write`, `PIPE_BUF`·`O_NONBLOCK`·FIFO 없음)을 소스로 보인다.
5. GDB로 `read_pipe`의 `sleep_on`(`pipe.c:22`)에 멈춘 태스크와 파이프 inode의 `i_count`·HEAD·TAIL을 읽고, 마지막 쓰기 fd가 닫힐 때 `iput`(`inode.c:157–165`)이 그 태스크를 깨우는 순간을 관찰한다.

**읽을 소스 범위** (src/ 원본, 이 계획 작성 시 줄 번호 직접 확인)

| 파일 | 줄 | 내용 |
|---|---|---|
| `include/unistd.h` | 48, 102, 123, 225, 248 | `_PC_PIPE_BUF`(이름만), `__NR_pipe`=42, `__NR_dup2`=63, `pipe`/`dup2` 선언 |
| `fs/pipe.c` | 13–39 | `read_pipe` (17 루프, 18–23 대기, 20 `i_count != 2`, 22 `sleep_on`, 24–35 복사, 37 `wake_up`) |
| `fs/pipe.c` | 41–69 | `write_pipe` (46 공간 0일 때만 대기, 48 독자 검사, 49 SIGPIPE, 50 `written?written:-1`, 52 `sleep_on`, 54–65 복사) |
| `fs/pipe.c` | 71–111 | `sys_pipe` (78–85 file 2칸, 86–97 fd 2칸, 98–103 `get_pipe_inode`, 104–107 연결·`f_mode`, 108–109 `put_fs_long`) |
| `fs/inode.c` | 64–69, 150–166, 194–226, 228–242 | `sync_inodes`의 `!i_pipe`, `iput` 파이프 특례, `get_empty_inode`(223 memset, 224 i_count=1), `get_pipe_inode`(234, 238, 239, 240) |
| `include/linux/fs.h` | 24, 33, 43–45, 58–64, 93–114, 116–122 | `IS_SEEKABLE`, `MAJOR`, `NR_OPEN/NR_INODE/NR_FILE`, PIPE_* 매크로, `struct m_inode`, `struct file` |
| `include/linux/mm.h` | 4 | `PAGE_SIZE 4096` |
| `fs/read_write.c` | 25–34, 55–81, 83–94 | `sys_lseek`(30–32 `-EBADF`, 33–34 `-ESPIPE`), `sys_read`(66–67, 79–80), `sys_write`(93–94) |
| `fs/open.c` | 145–156, 192–208 | `sys_open`(가장 낮은 빈 fd), `sys_close`(198, 201, 204, 206) |
| `fs/fcntl.c` | 18–40, 64–69 | `dupfd`(24–28, 32), `sys_dup2`(38–39), `F_SETFL`(`O_NONBLOCK` 저장만) |
| `include/fcntl.h` | 16–17 | `O_NONBLOCK`, `O_NDELAY` |
| `kernel/fork.c` | 120–128 | `copy_process` f_count++ / pwd·root·executable i_count++ |
| `fs/exec.c` | 322–327 | handler NULL, close-on-exec fd만 close, 비트 초기화 |
| `kernel/exit.c` | 35–44, 115–117, 175–177 | `send_sig`, `do_exit`의 fd 전부 close, `sys_waitpid`의 exit_code 기록 |
| `kernel/sched.c` | 117–119, 151–165, 188–194 | 시그널로 깨우는 대상은 INTERRUPTIBLE뿐, `sleep_on`, `wake_up` |
| `kernel/system_call.s` | 101–128 | `ret_from_sys_call` (119 `call _do_signal`) |
| `kernel/signal.c` | 48–61, 93–101 | `sys_signal`, `do_signal` 기본 동작 `do_exit(1<<(signr-1))` |
| `include/signal.h` · `include/errno.h` · `include/sys/wait.h` · `include/sys/stat.h` | 25 · 20, 24, 48, 51 · 13, 15, 18 · 25, 34 | SIGPIPE 13, EPERM/EIO/ESPIPE/EPIPE, WIFEXITED/WEXITSTATUS/WIFSIGNALED, S_IFIFO/S_ISFIFO |
| `fs/namei.c` · `fs/stat.c` | 412–461 (443–445) · 15–34, 47–56 | `sys_mknod` 모드 저장, `cp_stat`(23, 27, 28)·`sys_fstat` |

**상태 변화도·비교 범위** (원천 계승)

- 상태 변화도 1(필수, 슬라이드 28): 파이프 inode 한 개의 생애 — 빈 칸 → 생성됨 → 양쪽 열림·공유 → 쓰는 쪽 없음 / 읽는 쪽 없음 → 해제.
- 상태 변화도 2(슬라이드 19): 링 버퍼 HEAD/TAIL 5상태 시나리오(빈 → 1000 → 400 → 가득 4095 → 빈).
- 비교 1(필수, 슬라이드 25·26 분할): `read_pipe`/`write_pipe`의 대기·반환 조건 전부(진입 전 2 + R1–R5 + W1–W4).
- 비교 2(슬라이드 27): fd를 만들고·복제하고·없애는 연산 전부와 두 카운트.
- 보조 비교(슬라이드 31): 일반 파일과 다르게 동작하는 연산(lseek, O_NONBLOCK, fstat, FIFO).

## 2. 보강 전 상세 슬라이드 목록 (현재 번호는 보강 사양 §1)

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 16. 파이프와 리다이렉션 | 표지 | 대제목·핵심 질문·Linux 0.11 배지·`16/20 · 파트 F «파이프·터미널»` | — | 표지 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 핵심 질문 큰 글씨, 10단계 전부 사용(상태도 19·28, 비교 25–27·31, 정답 43, 확인 47). 답은 `pipe.c:20`의 숫자 2와 `open.c:204`의 `--f_count` 두 줄에 있다고 예고 | fs/pipe.c:20 · fs/open.c:204 | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | §3 명세 | — | 로드맵 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | §3 명세 | — | 구조도 |
| 05 | 끝나지 않는 파이프라인 | 배경 | 시연 B 결과 미리보기(예상 출력 — 실측 아님): `close(p[1])` 한 줄을 빼면 출력이 오지 않는다. 질문: cnt는 어디서 무엇을 기다리는가? 오늘의 순서 6단계 | fs/pipe.c:22 | 예상 출력 패널(20-b-sleep.png 예정) |
| 06 | 사용자 API: `pipe(int fd[2])` | 코드 | `unistd.h:225` 선언, `__NR_pipe`=42(102). fd[0]=읽기 끝, fd[1]=쓰기 끝(`pipe.c:108–109`). 실패 시 커널이 -1(`pipe.c:85,96,102`) → 래퍼가 `errno`=1(EPERM) — ENFILE/EMFILE 아님(05회차 복습) | include/unistd.h:100–103, 224–226 · fs/pipe.c:108–109 | 코드 패널 2 |
| 07 | 미니 셸 코드 (1): `pipe`와 두 자식 | 코드 | `pipels.c` 앞부분 — "수업용 lab 추가 프로그램(원본 src 아님)" 라벨. 왼쪽 자식 `dup2(p[1],1); close×2; execl(ls)` / 오른쪽 자식 `dup2(p[0],0); close×2; execl(cnt)`. 167행 주석 "이 close(p[1])을 빼면 영원히 잠든다" 강조 | (lab 추가 프로그램) | 사용자 코드 패널 |
| 08 | 미니 셸 코드 (2): 부모와 `cnt.c` | 코드 | `pipels.c` 부모 부분(close×2, -k면 sleep(10), wait×2) + `cnt.c` 전체. 게스트 이미지에 `wc`가 없어 cnt(줄·바이트 수)를 쓴다는 각주 | (lab 추가 프로그램) | 사용자 코드 패널 2 |
| 09 | 호출 한 줄 → 커널 함수 | 코드 | 표: pipe→`sys_pipe`(pipe.c:71) / fork→`copy_process`(fork.c:120–122) / dup2→`sys_dup2`(fcntl.c:36–40) / close→`sys_close`(open.c:192–208) / execl→`do_execve`(exec.c:324–327) / wait→`sys_waitpid`(exit.c:175–177). "fd를 지우는 커널 경로는 close·exec(표시된 것만)·exit 셋뿐" | 표 안 각 줄 | 표 |
| 10 | 세 프로세스의 fd 표 | 배경 | 부모·ls·cnt의 `filp[]` → 읽기 file(f_mode 1)·쓰기 file(f_mode 2) → 파이프 inode 하나. 단계별 f_count: pipe 직후 1/1 → fork×2 3/3 → dup2 4/4 → 자식 close×2 2/2 → 부모 close 1/1. 마지막 칸의 쓰기 f_count 1 = ls의 fd1 하나 | kernel/fork.c:120–122 · fs/fcntl.c:32 · fs/open.c:204 | fd 표 그림 + 단계 표 |
| 11 | 리다이렉션은 `dup2` 하나 | 코드 | `> out`, `< in`, `|` = fd 0/1 자리에 다른 file을 꽂는 것. `sys_dup2` = `sys_close(newfd)`(38) + `dupfd`(가장 낮은 빈 칸 ≥ arg → 방금 비운 newfd, 32 `f_count++`). 함정: `dup2(fd,fd)`는 38에서 먼저 닫혀 39가 `-EBADF`(15회차) | fs/fcntl.c:24–34, 36–40 | 코드 패널 2 |
| 12 | `sys_pipe` (1): file 두 칸 | 코드 | `pipe.c:78–85` — `f_count==0` 칸을 찾으며 81에서 바로 `f_count++`로 예약, 한 칸뿐이면 82–83 되돌리고 -1. `NR_FILE`=64: 파이프 하나가 2칸 | fs/pipe.c:78–85 · include/linux/fs.h:45 | 코드 |
| 13 | `sys_pipe` (2): fd 두 칸과 연결 | 코드 | 86–97 가장 낮은 빈 fd 두 개, 실패 시 되돌림. 98–103 `get_pipe_inode`. 104–107 두 file이 같은 inode, `f_mode` 1/2. 108–109 사용자 배열 기록. close-on-exec는 건드리지 않음 | fs/pipe.c:86–97, 98–110 | 코드 패널 2 |
| 14 | `get_pipe_inode`: 디스크 없는 inode | 코드 | 223 memset → i_dev=0, i_mode=0, 224 i_count=1. 234 `i_size = get_free_page()`, 238 `i_count = 2`, 239 HEAD=TAIL=0, 240 `i_pipe=1`. 이름 없음 → fork 상속만이 공유 수단 | fs/inode.c:228–242 · fs/inode.c:223–224 | 코드 패널 2 |
| 15 | m_inode 필드 재사용 지도 | 코드 | `fs.h:94–110`에 파이프일 때 의미 덧씀: i_size→페이지 주소, i_zone[0]→HEAD, i_zone[1]→TAIL, i_wait→대기 사슬 하나, i_count→file 구조체 수, i_pipe→분기 플래그. `sync_inodes:67`은 파이프 건너뜀. 일반 파일 i_zone(블록 번호, 14회차)과 대조 | include/linux/fs.h:94–110 · fs/inode.c:67 | 코드 + 재사용 표 |
| 16 | 두 단계 참조 카운트 | 배경 | 2층 그림: [fd 슬롯] —f_count→ [file] —i_count→ [inode]. f_count 올리는 곳: pipe.c:81, fork.c:122, fcntl.c:32, open.c:156. 파이프 i_count는 inode.c:238 단 한 번. fork는 pwd/root/executable만 i_count++(123–128). 결론: 파이프 i_count ∈ {2,1,0} | fs/pipe.c:81 · kernel/fork.c:120–128 · fs/fcntl.c:32 · fs/open.c:156 · fs/inode.c:238 | 2층 그림 |
| 17 | `close` 하나가 `iput`까지 가는 조건 | 코드 | 201 슬롯 비움, 204 `if (--f_count) return 0;` → 0일 때만 206 `iput` → 158 `wake_up`, 159 `--i_count`, 161 `free_page`. "fd 하나 닫기 ≠ 파일 닫기" | fs/open.c:196–207 · fs/inode.c:157–165 | 코드 패널 2 |
| 18 | 링 버퍼 매크로 | 코드 | `fs.h:58–64`, `mm.h:4`. `PIPE_SIZE=(H-T)&4095`, H==T는 "빈"만 → 가득=4095. `write_pipe:46`의 `(PAGE_SIZE-1)-PIPE_SIZE`. PIPE_EMPTY/PIPE_FULL/INC_PIPE는 정의만(grep 결과) | include/linux/fs.h:58–64 · include/linux/mm.h:4 | 코드 + grep 패널 |
| 19 | 상태 변화도 2: HEAD/TAIL | 상태도 | 빈(0,0) → write 1000 → (1000,0) → read 600 → (1000,600) → write 3695(3096+599, 경계 감김) → 가득(599,600, SIZE 4095) → read 4095(3496+599) → 빈(599,599). 각 칸 H·T·SIZE와 다음 write/read 대기 여부 | fs/pipe.c:24–33, 54–63 · include/linux/fs.h:60 | 상태도(코드 추론) |
| 20 | `read_pipe` 한 줄씩 (1): 기다림 | 코드 | 18 버퍼가 빈 동안: 19 `wake_up`, 20 `i_count != 2`면 21 `return read`, 아니면 22 `sleep_on`. 20의 원 주석 "are there any writers?" = 실제로는 "쓰기 file 구조체가 아직 있나" | fs/pipe.c:13–23 | 코드 |
| 21 | `read_pipe` 한 줄씩 (2): 복사 | 코드 | 24 연속 구간 `PAGE_SIZE-TAIL`, 25–28 자름, 31–33 TAIL 먼저 전진, 34–35 `put_fs_byte`. 17 루프 `count>0` → 요청량을 다 채울 때까지 다시 18로 → 데이터가 일부 있어도 쓰는 쪽이 살아 있으면 잠든다 | fs/pipe.c:24–38 | 코드 |
| 22 | `write_pipe` 한 줄씩 (1): 기다림과 SIGPIPE | 코드 | 46 남은 공간 0일 때만 대기 분기: 47 `wake_up`, 48 `i_count != 2`면 49 SIGPIPE 비트, 50 `written?written:-1`, 아니면 52 `sleep_on`. 공간이 있으면 읽는 쪽이 없어도 그냥 쓴다 | fs/pipe.c:41–53 | 코드 |
| 23 | `write_pipe` (2): 복사와 원자성 | 코드 | 54 연속 구간 `PAGE_SIZE-HEAD`, 61–63 HEAD 전진, 64–65 `get_fs_byte`. 원자성 기준 = 그 순간의 빈 공간(커널 모드 비선점). PIPE_BUF 없음, `_PC_PIPE_BUF`(unistd.h:48)는 이름뿐 | fs/pipe.c:54–68 · include/unistd.h:48 | 코드 |
| 24 | `sleep_on`/`wake_up` 복습 (06회차) | 코드 | i_wait 하나에 reader·writer가 같은 사슬. wake_up은 머리 하나만, 깨어난 태스크가 163–164에서 앞 대기자를 깨움. 161 UNINTERRUPTIBLE → schedule:117–119는 INTERRUPTIBLE만 시그널로 깨움 → Ctrl-C·kill로 못 깨움(코드 추론) | kernel/sched.c:151–165, 188–194, 117–119 | 코드 패널 3 |
| 25 | 비교 ①-a: `read` 쪽 대기·반환 조건 | 비교 | 범위 = sys_read 진입 전 검사 + read_pipe 조건 전부. 행: count==0 / 쓰기 file로 read(-EIO) / R1–R5. 축: 대기 여부 · 반환값 · 깨우는 대상 · 시그널 · 줄. R4 강조(0.11 특이점) | fs/read_write.c:60–67 · fs/pipe.c:17–37 | 비교 표 |
| 26 | 비교 ①-b: `write` 쪽 대기·반환 조건 | 비교 | 범위 = sys_write 진입 전 검사 + write_pipe 조건 전부. 행: count==0 / 읽기 file로 write(-EIO) / W1–W4. W2 강조 | fs/read_write.c:88–94 · fs/pipe.c:45–67 | 비교 표 |
| 27 | 비교 ②: fd 연산과 두 카운트 | 비교 | 범위 = fd를 만들고·복제하고·없애는 연산 전부. 행: pipe / fork / dup·dup2·F_DUPFD / close / exec / exit. 축: f_count · i_count · 대기자 깨움 · 소스 줄. fork·exec는 i_count 불변, exec는 표시 없는 파이프 fd를 그대로 넘김 | fs/pipe.c:78–107 · kernel/fork.c:120–122 · fs/fcntl.c:32, 38 · fs/open.c:204–206 · fs/exec.c:324–327 · kernel/exit.c:115–117 | 비교 표 |
| 28 | 상태 변화도 1: 파이프 inode의 생애 | 상태도 | 빈 칸(i_count 0) → 생성됨(i_count 2, f_count 1/1, HEAD=TAIL=0) → 양쪽 열림·공유(fork/dup2/close 자기 화살표, i_count 2 유지) → (a) 쓰는 쪽 없음 / (b) 읽는 쪽 없음 → 해제(free_page). 화살표마다 함수:줄과 바뀌는 값 | fs/inode.c:224, 234, 238–240, 158–164 · kernel/fork.c:122 · fs/open.c:204–206 · fs/pipe.c:20–21, 48–50 | 상태도(필수) |
| 29 | 핵심 질문 추적: 남은 쓰기 fd는 누구 것인가 | 배경 | 세 경우: (1) 부모가 close(p[1]) 누락 → 부모 wait ↔ cnt read_pipe:22 서로 기다림 (2) cnt 자식이 close(p[1]) 누락 → 자기 자신을 기다림, UNINTERRUPTIBLE이라 kill -9도 못 깨움(코드 추론, 시연 안 함) (3) 무관한 자식이 상속 → 그 자식이 끝나야 EOF | fs/pipe.c:20–22 · kernel/exit.c:35–44 · kernel/sched.c:161 | 3경우 그림 |
| 30 | SIGPIPE의 끝: 0.11에서는 "exit 16" | 코드 | write_pipe:49 비트 → ret_from_sys_call:119 → do_signal 94–101 `do_exit(1<<12)`=0x1000 → sys_waitpid:177 → WIFEXITED 참, WEXITSTATUS=16. SIG_IGN이면 94–95 무시 → -1, errno=1(EPERM) — EPIPE(errno.h:51)는 반환 안 됨. exec.c:322–323이 handler를 NULL로 | kernel/signal.c:93–101 · kernel/system_call.s:119 · kernel/exit.c:175–177 · include/sys/wait.h:13, 15 | 코드 + 흐름 |
| 31 | 파이프에 없는 것들 | 비교 | 범위 = 일반 파일과 다른 연산. lseek → i_dev 0 → IS_SEEKABLE 거짓 → 30–32 -EBADF(33–34 -ESPIPE 도달 불가) / O_NONBLOCK 저장만(fcntl.c:67–68) / fstat st_mode 0·st_size 페이지 주소·st_rdev HEAD / FIFO: mknod 노드는 생기나 sys_read 79–80 -EINVAL | fs/read_write.c:30–34 · fs/fcntl.c:67–68 · fs/stat.c:23, 27, 28 · fs/namei.c:443–445 · fs/read_write.c:79–80 | 코드 + 비교 표 |
| 32 | 파이프 하나의 비용 | 정리 | fd 2칸(NR_OPEN 20), file 2칸(NR_FILE 64), inode 1칸(NR_INODE 32), 물리 페이지 1장(4 KiB 중 4095 사용). 해제는 마지막 file의 iput에서 한 번에(inode.c:161) | include/linux/fs.h:43–45 · fs/inode.c:161 | 표 |
| 33 | 시연 환경 | 시연 | lab QEMU i386 + GDB, 원본 미수정. pipe.c·read_write.c·sched.c는 src=lab(diff 없음) → `pipe.c:22` 줄 중단점 그대로. 심볼 밑줄 없음(System.map). 수업용 lab 추가 프로그램 3개(pipels·cnt·sigpipe), 게스트 gcc 실행 확인 전 → 호스트 크로스 컴파일 → 사전 캡처 | lab/System.map | 환경 표 |
| 34 | 시연 A: 정상 파이프라인과 파이프 inode | 시연 | `break get_pipe_inode` → `./pipels` → `finish` → `p *$`, `p/x $->i_size`, `p $->i_zone[0]`/`[1]`. `break read_pipe` → `p inode->i_count`, `p count`. `p current->pid`로 pipels인지 확인 | fs/inode.c:228–242 · fs/pipe.c:13 | GDB 명령 패널 |
| 35 | 캡처 A | 시연 | 게스트 출력 + GDB 로그(예상 출력 — 실측 아님). 관찰: i_size 4 KiB 정렬, i_count 2, i_pipe 1, i_dev 0, HEAD=TAIL=0 | — | 10-a-pipe-inode.png 예정 |
| 36 | 시연 B: 쓰기 끝을 안 닫으면 | 시연 | `break pipe.c:22` → `./pipels -k` → `p current->pid`, `p inode->i_count`(2), H==T. `delete`, `break iput if inode->i_pipe` → 부모의 close(p[1])에서만 정지 → `p inode->i_count`(2) → next → 1 → `c` 후 cnt 출력 | fs/pipe.c:22 · fs/inode.c:157–159 · fs/open.c:204 | GDB 명령 패널 |
| 37 | 캡처 B: 잠든 reader와 깨우는 iput | 시연 | 두 장 나란히(예상 출력): (좌) pipe.c:22 정지 i_count 2 H==T (우) iput 정지, 159 뒤 i_count 1. 출력 약 10초 지연 | — | 20-b-sleep.png · 21-b-iput.png 예정 |
| 38 | 시연 C 프로그램: `sigpipe.c` | 시연 | sigpipe.c 핵심부 — "수업용 lab 추가 프로그램(원본 src 아님)". 읽는 자식이 즉시 _exit, 부모 close(p[0]), 쓰는 자식이 1024바이트×6. -i면 SIG_IGN. WIFEXITED 괄호 오류(wait.h:13) 대비 `(st & 0xFF) == 0` 판 준비 | include/sys/wait.h:13 | 사용자 코드 패널 |
| 39 | 시연 C: 읽는 쪽이 먼저 죽으면 | 시연 | `break pipe.c:49` → `./sigpipe` → `p written`(1023), `p count`(1), SIZE 4095, `p inode->i_count`(1). `break do_signal` → `p signr`(13). 이어 `./sigpipe -i` | fs/pipe.c:46–50 · kernel/signal.c:93–101 | GDB 명령 패널 |
| 40 | 캡처 C-1: 기본 동작 | 시연 | 예상 출력: write#0..#2 -> 1024 세 줄, #3 줄 없음, `writer status=0x1000 exited=1 code=16`. 1024×3=3072, 4번째는 1023만 들어간 순간 SIGPIPE | — | 30-c-default.png 예정 |
| 41 | 캡처 C-2: SIG_IGN | 시연 | 예상 출력: #3 -> 1023, #4·#5 -> -1 errno 1, status=0x0. 1023 = pipe.c:50의 written, errno 1 = EPERM | — | 31-c-ignore.png 예정 |
| 42 | 관찰 vs 추론 — 오늘 시연의 경계 | 시연 | 관찰(캡처 확보 시): i_count 2→1, H==T, written 1023, signr 13, status 0x1000. 추론(src): UNINTERRUPTIBLE이라 kill로 못 깨움, FIFO -EINVAL, lseek -EBADF, R4 부분 반환 없음. 캡처 각주 5항목 | — | 2열 정리 |
| 43 | 질문의 답 | 정답 | read_pipe:18 빈 버퍼 → :20 i_count != 2? → i_count = file 구조체 수(inode.c:238) → 쓰기 file 해제는 f_count 0(open.c:204) → f_count = 모든 프로세스의 모든 fd 수(fork.c:122, fcntl.c:32) → 하나라도 남으면 iput 없음 → wake_up 없음 → sleep_on(UNINTERRUPTIBLE)에서 영원히 | 흐름 안 각 줄 | 답 흐름도 |
| 44 | 흔한 오해 바로잡기 | 정리 | i_count = fd 수(X) / 읽는 쪽이 죽으면 다음 write 즉시 SIGPIPE(X) / read는 있는 만큼(X) / Ctrl-C로 언제든(X) / SIGPIPE 사망은 시그널 종료로 보고(X, exit 16) / O_NONBLOCK이면 EAGAIN(X) | §8 | 카드 6 |
| 45 | 현대 커널과의 차이 (1장) | 배경 | 현대: pipe_inode_info 16페이지 64 KiB·F_SETPIPE_SZ, PIPE_BUF 4096 원자성, 즉시 EPIPE+SIGPIPE, read는 있는 만큼, O_NONBLOCK→EAGAIN, FIFO, pipe2(O_CLOEXEC), interruptible 대기. 공통: 쓰는 쪽 참조가 모두 사라져야 EOF | —(현대 커널 참고) | 비교 표 |
| 46 | `ls \| cnt` 한 줄의 경로 (19 예고) | 정리 | 셸 쪽(pipe→fork×2→dup2→close→exec→wait)과 커널 쪽(sys_pipe→copy_process→sys_dup2→sys_close→do_execve→write_pipe/read_pipe→iput→do_exit) 두 줄 시간축. 17(isatty)·19(종합) 연결 | 각 함수 | 두 줄 시간축 |
| 47 | 이해 확인 질문 | 확인 | §6의 4문항, 정답은 클릭 후 표시 | fs/pipe.c:17–22, 46–50 · fs/open.c:204 · kernel/signal.c:96–100 · kernel/exit.c:177 | — |
| 48 | 정리와 다음 회차 | 정리 | 정리 4줄 + 17 예고 "cnt는 파이프에서 읽을 때와 키보드에서 읽을 때 왜 다르게 기다리는가? — rw_char → tty_read" | — | 카드 3 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트: 완료 A–E(01–15) TEAL, 오늘 16(파트 F «파이프·터미널» 첫 회차) ORANGE, 이후 17–20 MUTED.
- 오늘 한 줄 문구: "파이프 = 디스크 없는 inode + 페이지 1장 — 쓰는 쪽 file이 남아 있는 한 read는 깨어나지 않는다"
- 15→16 연결 문구: "15: fd → file_table → inode 3단 구조와 dup2·fork의 f_count를 봤다 → 16: 같은 구조 위에 이름 없는 inode 하나를 놓으면 파이프가 된다"
- 16→17 연결 문구: "16: cnt가 파이프에서 read_pipe로 잠든다 → 17: 같은 read가 키보드에서는 rw_char → tty_read로 간다"
- 06(sleep_on/wake_up)·07(fork fd 복사)·12(SIGPIPE 기본 동작)에서 오는 연결은 세 번째 줄로 적는다.

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트: fs/(TEAL), kernel/(sched.c sleep_on, signal.c do_signal, fork.c, exit.c — TEAL), 진입(system_call.s ret_from_sys_call — TEAL).
- 오늘 파일 행: fs/pipe.c(read/write/sys_pipe) → fs/inode.c(get_pipe_inode·iput) → fs/fcntl.c(sys_dup2) → fs/open.c(sys_close) → fs/read_write.c(i_pipe 분기).
- 흐름(ORANGE): `write(p[1]) → sys_write → write_pipe → [페이지] → read_pipe → sys_read`, 위쪽 화살표 "↑ read() = 0 (EOF)".
- 사용자 공간 문구: "pipels · ls · cnt — pipe/fork/dup2/close/exec".
- 누적 강조: 지난 회차 영역(fs/·kernel/)은 이미 TEAL 범위에 포함.

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 02 | 오늘의 길 | 띠 도형 | 10단계 전부 사용 | 공통 프레임 |
| 03 | 20회차 로드맵 | 도형 | 완료 01–15, 오늘 16 | 공통 프레임 |
| 04 | 커널 구조도 | 도형 | §3 명세 | 공통 프레임 |
| 07·08·38 | 사용자 코드 패널 | 코드 패널(별도 라벨) | "수업용 lab 추가 프로그램(원본 src 아님)" 캡션, 파일 내 줄 번호(1부터). src/ 캡션 규칙과 구분 | 05회차 사용자 예제 패널 방식 |
| 10 | 세 프로세스의 fd 표 | 도형 | 프로세스 3열 filp → file 2개 → inode 1개 + 단계별 f_count 표 | 15회차 3단 구조 그림 확장 |
| 15 | m_inode 재사용 표 | 표 | 필드 / 일반 파일 / 파이프 | 14회차 inode 그림 |
| 16 | 두 단계 참조 카운트 | 도형 2층 | fd → file → inode, 증가 지점 줄 번호 | 신규 |
| 19 | HEAD/TAIL 상태도 | 상태 상자 5개 | H·T·SIZE 숫자 + 대기 여부 | 신규 |
| 25·26 | 대기·반환 조건 표 | 표 | 진입 전 2 + R1–R5 / 진입 전 2 + W1–W4 | 신규 |
| 27 | fd 연산 × 두 카운트 | 표 | 6행 × 4축 | 15회차 fd 연산 표 확장 |
| 28 | inode 생애 상태도 | 상태 상자 6개 + 분기 | 화살표마다 함수:줄 | 신규(필수) |
| 29 | 남은 쓰기 fd 3경우 | 카드 3 | 경우별 누가 무엇을 기다리는가 | 신규 |
| 43 | 답 흐름도 | 흐름 | 8단계 | 28 변형 |
| 46 | 두 줄 시간축 | 흐름 2행 | 셸 / 커널 | 19회차 예고 |

## 5. 캡처 목록 (강사 시연)

공통: `lab/`에서 QEMU `-s -S`, GDB `target remote :1234`, 커널 심볼 로드 후 셸까지 부팅. `fs/pipe.c`는 src와 lab이 같은 파일(`diff -q` 차이 없음, 제작 시 확인)이므로 `pipe.c:<줄>` 중단점을 그대로 쓴다. 다른 파일은 함수 이름 중단점. 심볼은 밑줄 없음(lab/System.map: `get_pipe_inode`, `read_pipe`, `write_pipe`, `sys_pipe` 확인). 현재 `materials/16-pipe/captures/`에 캡처가 없어 덱은 "예상 출력 — 실측 아님" 패널을 쓴다(가짜 PNG 금지).

| 시연 | 캡처 파일(materials/16-pipe/captures/) | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 10-a-pipe-inode.png | `break get_pipe_inode` → `./pipels` → `finish` → `p *$`, `p/x $->i_size`, `p $->i_zone[0]`, `[1]`; `break read_pipe` → `p inode->i_count`, `p count` | i_count 2, i_pipe 1, i_dev 0, i_mode 0, i_size 하위 12비트 0, HEAD=TAIL=0 | 사전 캡처(시연 전 제작, "기존 기록" 표시) |
| B | 20-b-sleep.png | `break pipe.c:22` → `./pipels -k` → `p current->pid`, `p inode->i_count`, `p inode->i_zone[0]`, `[1]` | i_count 2, H==T | 사전 캡처 |
| B | 21-b-iput.png | `delete`, `break iput if inode->i_pipe` → `c` → `p inode->i_count` → `next`×2 → `p inode->i_count` | 부모 close에서만 정지, 2 → 1, 직후 cnt 출력 | 사전 캡처 · sleep 없으면 바쁜 루프 판 |
| C | 30-c-default.png | `break pipe.c:49` → `./sigpipe` → `p written`, `p count`, `p (inode->i_zone[0]-inode->i_zone[1])&4095`, `p inode->i_count`; `break do_signal` → `p signr` | written 1023, count 1, SIZE 4095, i_count 1, signr 13, status 0x1000 | 사전 캡처 · 간이 대체 `yes \| head -1` + `break pipe.c:49` |
| C | 31-c-ignore.png | `./sigpipe -i` | #3 -> 1023, #4·#5 -> -1 errno 1, status 0x0 | 사전 캡처 |

## 6. 이해 확인 질문과 정답 (슬라이드 47)

1. **Q.** 미니 셸에서 부모가 `close(p[1])`을 빠뜨렸다. ls는 정상 종료했다. cnt는 어디서 멈추고, 그때 파이프 inode의 `i_count`는 몇인가? **A.** `read_pipe`의 `sleep_on`(`pipe.c:22`). 쓰기 file의 `f_count`가 부모의 fd 때문에 1 이상이라 `sys_close`가 204에서 반환하고 `iput`(206)에 가지 않으므로 `i_count`는 2 그대로, 20의 조건이 거짓이다. 부모는 `wait`로 cnt를 기다리므로 서로 기다린다.
2. **Q.** 쓰는 쪽이 살아 있는 파이프에 10바이트가 있다. `read(p[0], buf, 100)`은? **A.** 즉시 반환하지 않는다. 10바이트를 복사한 뒤 17의 `count>0` 루프로 돌아가 18–22에서 잠든다. 90바이트가 더 오거나(→100) 쓰기 file이 해제되어야(→ 지금까지 읽은 수) 반환한다.
3. **Q.** 읽기 fd가 모두 닫힌 파이프(10바이트 남음)에 `write(p[1], buf, 100)`을 하면? **A.** 100을 반환하고 SIGPIPE도 없다. 남은 공간 4085가 0이 아니므로 46의 대기 분기에 들어가지 않고, 독자 검사(48)는 그 분기 안에만 있다.
4. **Q.** SIGPIPE 기본 동작으로 죽은 자식을 `waitpid`로 받으면 `status`는? **A.** 0x1000. `do_signal`(`signal.c:96–100`)이 `do_exit(1<<(13-1))`, `sys_waitpid:177`이 그대로 기록. 하위 8비트 0 → `WIFEXITED` 참, `WEXITSTATUS`=16(`wait.h:13,15`) — "exit 16"으로 보인다.

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 슬라이드 |
|---|---|---|
| 파이프(pipe) | 디스크에 이름 없는 inode 하나 + 커널 페이지 1장으로 된 단방향 바이트 통로. 0.11에서는 fork 상속으로만 공유 | 05 |
| 읽기 끝 / 쓰기 끝 | `f_mode` 1 / 2인 두 `struct file`(pipe.c:106–107), 같은 inode를 가리킴 | 06 |
| 리다이렉션 | fd 0/1/2 자리에 다른 file을 `dup2`로 꽂는 것 | 11 |
| `i_pipe` | m_inode의 파이프 표시. sys_read/sys_write/iput/sys_lseek 분기 조건 | 14 |
| 링 버퍼 | HEAD(쓸 위치)·TAIL(읽을 위치)이 `&(PAGE_SIZE-1)`로 감기는 원형 버퍼, 용량 4095 | 15 |
| 두 단계 참조 카운트 | fd→file의 `f_count`, file→inode의 `i_count`(파이프에서는 file 구조체 수) | 16 |
| EOF(파이프) | 버퍼가 비고 쓰기 file이 해제된 상태에서 read가 0을 반환하는 것 | 20 |
| SIGPIPE | 13번 시그널. 0.11에서는 버퍼가 찬 상태에서 읽는 file이 없을 때 세워짐 | 22 |
| 부분 쓰기 / 원자성 | 한 번의 write가 다른 writer와 섞이지 않는 성질. 0.11은 크기 기준 보장이 없다 | 23 |
| close-on-exec | exec 때 닫을 fd 비트(`current->close_on_exec`). 파이프 fd는 기본적으로 표시 없음 | 27 |

## 8. 흔한 오해 / 말하지 말아야 할 것 (원천 계승)

- `i_count`를 "파이프를 연 프로세스 수"·"fd 수"로 말하지 말 것 — file 구조체 수, 2/1/0만.
- "읽는 쪽이 없으면 write가 즉시 EPIPE/SIGPIPE" 금지 — 버퍼가 찰 때까지 성공, errno는 EPERM(1), EPIPE는 정의만.
- "read는 있는 만큼 돌려준다"를 0.11에 적용하지 말 것(pipe.c:17).
- `PIPE_BUF`·"4 KiB 이하 쓰기는 원자적"을 0.11 사실로 말하지 말 것 — 기준은 그 순간의 빈 공간.
- O_NONBLOCK, FIFO, pipe2, F_SETPIPE_SZ, splice를 0.11 기능처럼 말하지 말 것.
- 파이프 lseek이 -ESPIPE라고 말하지 말 것 — -EBADF가 먼저(read_write.c:30–32).
- 파이프에서 잠든 프로세스를 "Ctrl-C로 끝낼 수 있다"고 단정하지 말 것(UNINTERRUPTIBLE). 풀리는 것처럼 보이면 다른 프로세스가 죽어 쓰기 끝이 닫혔는지 확인.
- PIPE_EMPTY/PIPE_FULL/INC_PIPE를 pipe.c가 쓰는 것처럼 인용하지 말 것.
- 터미널 쪽(rw_char, tty_read, isatty)과 Ctrl-C 전달 범위는 17·18회차. 오늘은 "파이프는 tty가 아니다"까지만.
- 인용 줄 번호는 src/ 기준. lab의 inode.c·fork.c·exit.c·fcntl.c·open.c·signal.c는 줄이 다를 수 있다.

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–05 | 7 | 핵심 질문, 로드맵(15 뒤·17 앞), 구조도, "끝나지 않는 ls \| cnt" |
| 06–11 | 18 | 사용자 쪽: pipe API, 미니 셸 코드 2장, 호출→커널 표, 세 프로세스 fd 표, dup2 |
| 12–17 | 19 | sys_pipe 2장, get_pipe_inode, m_inode 재사용, 두 단계 카운트, close→iput |
| 18–24 | 22 | 링 버퍼 매크로·상태도 2, read_pipe·write_pipe 4장, sleep_on/wake_up |
| 25–32 | 20 | 비교 ①-a·①-b·②, 상태도 1, 핵심 질문 추적, SIGPIPE, 없는 것들, 비용 |
| 33–42 | 22 | 시연 A/B/C + 캡처 + 관찰 vs 추론 |
| 43–46 | 8 | 질문의 답, 흔한 오해, 현대 커널, ls \| cnt 경로 |
| 47–48 | 4 | 이해 확인, 정리·17 예고 |

## 10. 기존 계획 대비 변경·증가

42장 → 48장(+6). 원천 42행 전부 계승.

| 구 번호 | 신규 번호 | 비고 |
|---|---|---|
| 01 | 01 | 표지 |
| 02 | 03 | 20회차 지도 → 로드맵 다이어그램(연결 문구는 §3) |
| (신규) | 02, 04 | 표준 앞부분(핵심 질문+오늘의 길, 구조도) |
| 03–04 | 05–06 | +2 |
| 05 | 07–08 | 분할: pipels.c 약 30줄 + cnt.c — 한 패널에 들어가지 않는 2스크린 |
| 06–21 | 09–24 | +3 |
| 22 | 25–26 | 분할: read 쪽 / write 쪽 — 11행 × 5축 표 |
| 23–34 | 27–38·39 | 23–29 → 27–33, 30–33 → 34–37, 34(시연 C) → 38(sigpipe.c 코드)·39(GDB 절차) 분할 |
| 35–36 | 40–41 | +5 |
| (신규) | 42 | 관찰 vs 추론(00-common §7) |
| 37–42 | 43–48 | +6, 유형 어휘 갱신(질문→확인) |

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- 게스트 gcc(`/usr/local/bin/gcc`) 실행 여부 → 실패 시 호스트 크로스 컴파일(ZMAGIC a.out) 후 이미지 사본에 복사, 그래도 안 되면 사전 캡처. `scripts/run.sh`의 `-snapshot` 때문에 게스트에서 만든 파일이 사라지는 점.
- 게스트 libc에 `sleep`, `execl`, `waitpid`, `signal`이 있는지. `sleep`이 없으면 바쁜 루프 판.
- 게스트 `include/sys/wait.h`의 WIFEXITED 괄호 오류 여부 → `(st & 0xFF) == 0` 판 준비.
- GDB `break iput if inode->i_pipe` 조건 중단점 동작, `finish` 후 `$` 값이 m_inode 포인터인지.
- ls가 종료하며 fd1을 닫을 때는 iput에 오지 않고 부모의 close(p[1]) 때만 걸리는지(시연 B 핵심 관찰).
- 캡처 보관처 `materials/16-pipe/captures/` 생성(course-plan의 `16-pipe-redirect` 경로 대신 슬러그 기준), 파일명은 §5.
- 캡처가 생기면 slides 35·37·40·41(및 05)의 예상 출력 패널을 실제 PNG로 교체(check_deck가 captures/*.png 존재 시 이미지 삽입을 요구).

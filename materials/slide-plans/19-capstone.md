# 19회차 상세 슬라이드 제작 계획 — 종합: 파이프라인 한 줄 `ls / | cnt`의 전체 경로와 현대 커널 비교

- 기준: materials/course-plan.md `# 19. 종합: 파이프라인 한 줄 `ls / | cnt`의 전체 경로와 현대 커널 비교` 절 · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/19-capstone.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 scripts/make_19_capstone.py · 검사 scripts/check_deck.py
- 장수: 기존 계획 42장 → 이 계획 49장 (+7)
- 로드맵 위치: 파트 G «종합·실습» · 19/20 (완료 01–18)
- 재사용: 옛 14회차(`ls /`) 계획 materials/slide-plans/14-capstone.md와 scripts/make_14_capstone.py의 지도·상태도·현대 비교 골격을 파이프라인(`ls / | cnt`)으로 확장. 옛 파일은 수정하지 않았다.

## 1. 회차 개요

- 핵심 질문: **`ls / | cnt` 한 줄에 지금까지 배운 것이 어떻게 모두 등장하는가?**
- 학습 목표 (course-plan 원문 계승):
  1. 셸 프롬프트에서 `ls / | cnt`를 치고 두 숫자(줄 수·바이트 수)가 화면에 나오기까지의 전체 경로를 **하나의 지도**로 그리고, 각 구간을 담당한 회차(04~18)와 핵심 함수(파일:줄)를 말한다.
  2. 셸·ls·cnt **세 태스크**의 상태(RUNNING/INTERRUPTIBLE/UNINTERRUPTIBLE/ZOMBIE)가 바뀌는 지점과 원인을 짚는다.
  3. 파이프 하나가 `file` 두 개 + `m_inode` 하나 + 페이지 하나로 만들어지고, fork·dup2·close·exit가 `f_count`/`i_count`를 바꾸어 cnt의 `read`가 0(EOF)을 돌려받는 과정을 참조 카운트 표로 설명한다.
  4. 시스템 콜·하드웨어 인터럽트(IRQ0/1/14)·예외(14, COW 포함)·시그널(SIGCHLD, SIGINT)이 같은 한 줄 안에서 언제 일어나는지 구분한다.
  5. 0.11 메커니즘의 현대 Linux 개념 수준 대응물을 이름으로 짝짓고, 바뀌지 않은 설계를 한 문장씩 말한다.
- **wc가 아니라 cnt인 이유**: lab 이미지 정적 조회에서 `/bin`·`/usr/bin`·`/usr/local/bin`에 `wc`가 없다. 16회차의 수업용 lab 추가 프로그램 `cnt.c`(원본 src 아님, 줄 수·바이트 수)를 그대로 쓴다 — 06·07장에 명시.
- 읽을 소스 범위: 새 범위 없음. course-plan `# 19.` 절의 "지도의 좌표" 표를 그대로 계승하며, 이 계획에서 쓰는 줄 번호는 모두 `src/`에서 sed/grep으로 재확인했다. 코드 패널로 직접 인용하는 범위:

| 슬라이드 | 인용 (src/) | 내용 |
|---|---|---|
| 10 | kernel/chr_drv/tty_io.c:249-260, 122-128 | `tty_read` 대기 루프, `sleep_if_empty`(126) |
| 11 | kernel/system_call.s:80-100 | `_system_call` (81 범위 검사, 94 호출, 97–100 reschedule) |
| 12 | kernel/system_call.s:101-119 | `ret_from_sys_call` → `do_signal` |
| 13 | fs/pipe.c:98-110, fs/inode.c:238-240 | `sys_pipe` 후반, `get_pipe_inode`의 `i_count=2`·`i_pipe=1` |
| 14 | kernel/fork.c:120-131 | `f_count++`(120-122), inode `i_count++`(123-128), `TASK_RUNNING`(131) |
| 15 | mm/memory.c:225-237, mm/page.s:28-32 | `un_wp_page`, 폴트 갈래 |
| 16 | fs/fcntl.c:29-40, fs/open.c:196-207 | `dupfd` 끝·`sys_dup2`, `sys_close` |
| 18 | fs/exec.c:319-333 | executable 교체·`sa_handler` NULL·close_on_exec·`free_page_tables` |
| 19 | mm/memory.c:372-386 | `do_no_page` |
| 20 | fs/file_dev.c:24-38, fs/read_write.c:72-78, include/linux/fs.h:157-160 | `file_read`, S_ISDIR 분기, `dir_entry` |
| 21 | fs/buffer.c:267-281, 36-42 | `bread`, `wait_on_buffer` |
| 22 | kernel/blk_drv/hd.c:257-267, kernel/blk_drv/blk.h:101-107 | `read_intr`, `unlock_buffer` |
| 23 | fs/pipe.c:41-53, 13-23 | `write_pipe`, `read_pipe` 대기부 |
| 24 | fs/inode.c:155-165, fs/pipe.c:18-23 | `iput` 파이프 갈래, EOF 조건 |
| 25 | kernel/chr_drv/tty_io.c:298-313 | `tty_write` (NLCR 309) |
| 26 | kernel/exit.c:179-193, 128-133; kernel/signal.c:94-100 | `sys_waitpid` 대기, `do_exit` 끝, SIG_DFL |
| 27 | kernel/chr_drv/tty_io.c:111-120 | `tty_intr` |
| 28 | kernel/sched.c:129-141 | `schedule` 선택 규칙 |

- 상태 변화도: 셸·ls·cnt 세 레인(30장)과 전환 표(31장). tty·waitpid 대기는 INTERRUPTIBLE, 디스크·파이프 대기는 UNINTERRUPTIBLE(`sleep_on`, sched.c:161).
- 비교: ① 커널 진입 다섯 종류(32), ② `sys_read`/`sys_write` inode 분기 전부 + 바이트의 여정(33), ③ 0.11 vs 현대 개념 수준 4장(41–44).

## 2. 전체 슬라이드 목록

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 19. 종합: 파이프라인 한 줄 `ls / \| cnt`의 전체 경로와 현대 커널 비교 | 표지 | 대제목·핵심 질문·`Linux 0.11` 배지·`19/20 · 파트 G «종합·실습»` | — | 표지 프레임(deckkit) |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 질문 원문, 10단계 전부 사용, 두 부분(지도 09–29 / 현대 비교 41–45), wc 부재와 cnt 예고 | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | 01–18 완료, 19 오늘, 20 이후 · 연결 문구 §3 | — | 로드맵 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | 전체 점등(모든 하위 시스템 TEAL) + fs 파이프·fd 파일 행 추가 · 흐름 화살표 | §3 | 구조도 + 뒤처리 각주 |
| 05 | 오늘의 추적 규칙: 세 레인, 세 축 | 배경 | 세 레인(셸·ls·cnt) / 진입 다섯 종류 / 바뀌는 데이터 · 화살표 범례(실선 호출·점선 잠듦/깨움·번개 IRQ) | — | 카드 3 + 범례 3 |
| 06 | 전제: 게스트의 셸·ls·cnt — 관찰과 추론의 경계 | 배경 | 정적 조회 표(/bin/sh=bash 1.12로 보임 283652B, ls=GNU fileutils 3.1, **wc 없음**, 있는 필터), 바이너리는 심벌 없는 a.out → 시스템 콜 목록은 **추론** 태그 | — | 01회차 캡처 `02-echo-ls.png`("기존 기록") |
| 07 | 수업용 cnt: 무엇을 부르는지 아는 프로그램 | 코드 | `cnt.c` 전문(수업용 lab 추가, 원본 src 아님), read(0,buf,512) 루프 · printf · return 0, 사실/추론(printf→write 시점) 구분, `ls / \| ./cnt` | (lab 예제) | 코드 패널 |
| 08 | 셸이 파이프라인을 실행하는 표준 순서 (의사 코드) | 코드 | pipe → fork(ls: dup2·close×2·execve) → fork(cnt) → 셸 close×2 → waitpid×2, 회차 번호 · 커널 도착점 표 · **추론** 태그 | pipe.c:71 · fork.c:68 · fcntl.c:36 · open.c:192 · exec.c:182 · exit.c:142 | 의사 코드 + 표 |
| 09 | 큰 지도 (1판) — 열네 구간 | 구조 | ①–⑬ + ⑭ schedule, 뱀 배치(3행×5), 위 테두리(04·05·12), 아래 테두리(06 틱), ⑬ 외곽선(Ctrl-C 때만) | course-plan 좌표 표 | 큰 지도 1판 |
| 10 | ① 키 입력 → 셸의 read가 깨어남 (17) | 코드 | IRQ1 → put_queue → copy_to_cooked → wake_up(227) → tty_read, 셸 INTERRUPTIBLE(126) → RUNNING · ICANON 추론 각주 | tty_io.c:249-260, 122-128, 227 · keyboard.S:37-77 · read_write.c:68-69 | 사슬 + 코드 2 |
| 11 | 시스템 콜 테두리 — 진입 (04·05) | 코드 | 81 번호 검사(72개), 89–93 세그먼트, 94 호출, 97–100 reschedule · libc 래퍼·errno · set_system_gate DPL3 | system_call.s:61, 80-100 · sched.c:411 | 코드 |
| 12 | 시스템 콜 테두리 — 복귀와 시그널, 오늘의 번호표 (04·12) | 코드 | ret_from_sys_call 시그널 검사 → do_signal · 오늘의 번호표(read 3 … dup2 63), readdir 번호 없음 | system_call.s:101-119 · unistd.h:61-123 | 코드 + 표 |
| 13 | ② pipe(): 파일 두 개, inode 하나, 페이지 하나 (16) | 코드 | file_table 2·filp 2·get_pipe_inode(i_size=페이지, i_count=2, i_pipe=1)·f_mode 1/2 · fd 3·4는 예(추론) · 4KB 링 버퍼 용량 4095 | pipe.c:71-111, 98-110 · inode.c:228-242 · fs.h:58-62 | filp→file→m_inode 그림 |
| 14 | ③ 셸이 두 번 fork한다 (07) | 코드 | f_count++(120-122) — 1→2→3, i_count 2 그대로 · pwd/root/executable만 i_count++ · leader=0(88) · state=RUNNING(131) | system_call.s:208-219 · fork.c:68-133, 120-131 | 카운트 표 |
| 15 | ③' fork 직후의 쓰기: Copy-on-Write (09) | 코드 | copy_page_tables 쓰기 비트 끔·mem_map++(183) → 예외 14 → do_wp_page → un_wp_page(226-230 비트만 / 231-237 복사) | memory.c:150-189, 221-259 · page.s:28-32 | 사슬 + 코드 2 |
| 16 | ④ 자식이 fd를 갈아 끼운다: dup2와 close (15) | 코드 | sys_dup2 = sys_close + dupfd(close_on_exec 해제 31, f_count++ 32) · sys_close(--f_count 0일 때만 iput) · ls/cnt 각각의 변화 · dup2(fd,fd) 함정 | fcntl.c:18-40 · open.c:192-208 | 코드 2 + 상자 2 |
| 17 | ④' 참조 카운트 표: 셸이 두 끝을 닫아야 하는 이유 (15·16) | 배경 | 시점별 R/W f_count·i_count(1·1·2 → 3·3·2 → 2·2·2 → 1·1·2 → ls exit 1·0·1 → cnt exit 0·—·0) · 셸이 W를 안 닫으면 cnt 영원히 잠듦 | pipe.c:20 · open.c:204-206 · inode.c:159 | 표 |
| 18 | ⑤ 두 자식이 exec한다 (10) | 코드 | executable 교체·sa_handler 32개 NULL·close_on_exec·free_page_tables · 바꾸는 것/남기는 것 표 · 파이프 fd 유지 | system_call.s:200-205 · exec.c:182-353, 319-333, 344 | 코드 + 표 |
| 19 | ⑥ 첫 명령어에서 페이지 폴트 (09) | 코드 | a_entry 폴트 → do_no_page(374 end_data, 378 share_page — ls·cnt 공유 불가, 380, 385, 386, 393) · UNINTERRUPTIBLE | traps.c:199 · page.s:28-32 · memory.c:365-397 | 사슬 + 코드 |
| 20 | ⑦ ls가 "/"를 읽는다 (14) | 코드 | open_namei(디렉터리는 읽기 전용 400) · readdir/getdents 없음 → read() → S_ISDIR → file_read · dir_entry 16B · libc opendir **추론** | open.c:138-185 · namei.c:337-410 · read_write.c:72-78 · file_dev.c:17-46 · fs.h:157-160 | 코드 3 + dir_entry 그림 |
| 21 | ⑧ 버퍼 캐시 히트/미스 — 요청과 잠듦 (13) | 코드 | bread → getblk → (미스) ll_rw_block → make_request → add_request → do_hd_request · wait_on_buffer(sleep_on) | buffer.c:267-281, 206-251, 36-42 · ll_rw_blk.c:64-155 · hd.c:294-341 | 사슬 + 코드 2 |
| 22 | ⑧ 버퍼 캐시 완료 — IRQ14에서 깨어나기 (13) | 코드 | IRQ14 → _hd_interrupt → read_intr → end_request → unlock_buffer(wake_up 106) · 인터럽트 문맥 | system_call.s:221-250 · hd.c:250-267, 346 · blk.h:101-125 | 사슬 + 코드 2 |
| 23 | ⑨ 파이프 핑퐁: write_pipe ⇄ read_pipe (16·06) | 코드 | write_pipe 46-52·65·67 / read_pipe 17-22·35·37 · read(0,buf,512)는 채우거나 쓰는 쪽이 사라질 때까지 · i_wait 하나 · 둘 다 UNINTERRUPTIBLE | read_write.c:93-94 · pipe.c:13-69 · sched.c:161 | 코드 2 |
| 24 | ⑩ EOF는 어떻게 오는가 (16·15) | 코드 | ls do_exit → sys_close → iput(wake_up 158, --i_count 159) → cnt read_pipe 20 반환 · 반대 방향 SIGPIPE·-1(-EPIPE 아님) | exit.c:115-117 · inode.c:150-165 · pipe.c:18-21, 48-50 | 사슬 + 코드 2 |
| 25 | ⑪ cnt의 write(1, …) → 화면 (17) | 코드 | S_ISCHR → rw_char → tty_write(sleep_if_full 299, NLCR 309) → con_write → set_cursor · ls fd1과 갈래 다름 · printf 시점 **추론** | read_write.c:95-96 · tty_io.c:290-326 · console.c:445-605, 313-321, 604 | 사슬 + 코드 |
| 26 | ⑫ exit ×2, waitpid ×2, SIGCHLD (11·12) | 코드 | sys_waitpid 187 INTERRUPTIBLE → SIGCHLD → 189 → 회수 · do_exit 130-133 · SIG_DFL SIGCHLD 무시 · ZOMBIE=3 · WIFEXITED 괄호 불균형 | exit.c:102-195, 179-193, 128-133, 19-33 · signal.c:94-100 · sched.c:117-119 | 코드 3 |
| 27 | ⑬ Ctrl-C를 누르면: 프로세스 그룹 (18·12) | 코드 | tty_intr — pgrp 같은 모든 태스크 · 두 경우 표(셸 pgrp 그대로 / 작업 분리, **확인 전**) · exec가 SIG_DFL로 · 파이프 대기는 UNINTERRUPTIBLE · sys_kill dangling else · TASK_STOPPED 설정 없음 | tty_io.c:111-120, 200-207 · main.c:196-200 · open.c:165-167 · sys.c:181-214 · tty_ioctl.c:171-173 · exit.c:60-81 | 코드 + 표 |
| 28 | ⑭ 그 사이 schedule은 몇 번? (06) | 코드 | 호출 지점 표(interruptible_sleep_on 178, sleep_on 162, do_exit 133, release 29, reschedule, do_timer 332-335) · 선택 규칙 · switch_to | sched.c:104-193, 129-141, 305-336 · sched.h:171-184 | 표 + 코드 |
| 29 | 큰 지도 (2판: 좌표 기입) — 인쇄용 | 구조 | 09장 골격에 박스마다 파일:줄·진입 종류(syscall 번호/IRQ/예외/시그널)·담당 회차 | course-plan 좌표 표 | 큰 지도 2판 |
| 30 | 상태 변화도: 셸·ls·cnt 세 레인 | 상태도 | 시간축 하나, 세 레인, R/INT/UNINT/ZOMBIE/소멸 표기, 전환 원인 한 줄 요약, 범례 | tty_io.c:126, 227 · exit.c:93, 130, 187 · sched.c:117-119, 161 · blk.h:106 · pipe.c:22, 67 · inode.c:158 | 세 레인 상태도 |
| 31 | 상태 변화도 (2/2): 전환의 원인·바뀐 데이터·유지 조건 | 상태도 | 9개 전환 표 · state 값 0/1/2/3/4 | sched.h:19-23 외 전환별 좌표 | 표 |
| 32 | 비교 ①: 이 한 줄 동안의 커널 진입 다섯 종류 | 비교 | 0x80 system gate / IRQ0 intr / IRQ1 trap / IRQ14 intr / 예외 14 trap · IF 차단·스택 전환·발생 시점 · 시그널은 진입 아님 | sched.c:409, 411 · console.c:683 · hd.c:346 · traps.c:199 · system_call.s:101-119 | 표 |
| 33 | 비교 ②: read/write는 fd 뒤의 inode로 갈라진다 + 바이트의 여정 | 비교 | 파이프/문자/블록/디렉터리·정규/그 밖 분기 × 오늘 누가·대기 방식·대기열 · 경계 복사 ❶–❹ | read_write.c:66-80, 93-102 · pipe.c:35, 65 | 표 + 사슬 |
| 34 | 시연 A: 중단점 열두 개로 한 줄 녹화 | 시연 | 12개 중단점 commands 로깅 · build/gdb-19-pipe.txt · 관찰 대상 · 06·08장 추론 검증 | (중단점 대상 함수) | GDB 명령 |
| 35 | 시연 A 캡처 — GDB 로그 | 캡처 | 예상 출력(실측 아님) 패널 · ★ 교차·close 수·PATH 탐색 각주 | (관찰) | `01-gdb-pipeline-log.png` 예정 |
| 36 | 시연 B: 파이프 핑퐁과 참조 카운트 | 시연 | write_pipe/read_pipe head·tail·icount 로깅, do_wp_page/do_no_page 카운트, 작은/큰 출력 | pipe.c · memory.c | GDB 명령 |
| 37 | 시연 B 캡처 — 작은 출력과 큰 출력 | 캡처 | 예상 출력(실측 아님) · "8 34"는 01회차 기록에서 계산한 예상값 · 경향만 결론 | (관찰) | `02-gdb-pipe-pingpong.png` 예정 |
| 38 | 시연 C: Ctrl-C와 프로세스 그룹 | 시연 | `cat \| ./cnt` · tty_table[0].pgrp, task[i] pid/pgrp/session/state · b tty_intr·do_exit · panic 경로 시연 금지 | tty_io.c:111-120 · exit.c:102 | GDB 명령 |
| 39 | 시연 C 캡처 — pgrp 표와 do_exit 순서 | 캡처 | 예상 출력(실측 아님) · pgrp '?' 자리로 두 경우 판정 · exit_code 2 | (관찰) | `03-gdb-pgrp-ctrl-c.png` 예정 |
| 40 | 관찰이 가르쳐 준 것 — 추론(지도) vs 관찰(로그) | 정리 | 순서 역전·반복 단위·셸의 실제 호출·틱·읽기→관찰→수정 | — | 표 |
| 41 | 비교 ③-1: 읽는 규칙, 태스크와 문맥 전환 | 비교 | 개념 수준 선언 · task[64]/TSS ljmp/counter·priority/단일 CPU ↔ 현대 개념 | sched.h:4, 171-184 · fork.c:135-147 · sched.c:136-139 | 4열 표 |
| 42 | 비교 ③-2: 주소 공간·폴트·COW | 비교 | 64MB 세그먼트·2단 페이징·mem_map·do_no_page bread_page·COW ↔ mm_struct/VMA·struct page·페이지 캐시 | fork.c:52 · exec.c:161 · memory.c:183, 221-259, 386 | 4열 표 |
| 43 | 비교 ③-3: 파일 시스템·fd·파이프 | 비교 | Minix fs·NR_*·buffer_head·디렉터리 read()·파이프 두 행·pipe2/O_CLOEXEC/splice | fs.h:43-45 · buffer.c:31 · read_write.c:72-77 · pipe.c:17-22 · inode.c:223, 238 | 4열 표 |
| 44 | 비교 ③-4: 블록 I/O·인터럽트·터미널·시그널·작업 제어 | 비교 | request[]+do_hd · PIC · 콘솔 · sys_call_table 72 · 시그널 32비트 · 작업 정지 없음 ↔ bio/멀티큐·APIC·상반부/하반부·line discipline·syscall·실시간 시그널·작업 제어 | hd.c:190, 262 · system_call.s:61 · sched.h:23 | 4열 표 |
| 45 | 다루지 않은 것과 바뀌지 않은 것 | 정리 | 왼쪽 두 열(작아서 없음 / 범위라서 안 다룸, 모듈·sched_ext는 20회차 노트), 오른쪽 일곱 문장 + 지도 박스 번호 | — | 표 2 |
| 46 | 핵심 질문의 답 | 정답 | 17→16→07→09→15→10→09→14→13→16→17→11→12(테두리 04·05·06, Ctrl-C면 18) · i_wait · EOF 정의 · 수강생 질문(답 ⑧과 ⑭) | — | 회차 띠 + 답 상자 |
| 47 | 이해 확인 | 확인 | §6 Q1–Q4 | — | 문항 4 |
| 48 | 이해 확인 — 정답 | 확인 | §6 A1–A4, 근거 줄 번호 | §6 | 정답 4 |
| 49 | 정리와 다음 회차 예고 — 20. 커널 수정 실습 | 정리 | 오늘 만든 것 3가지(지도 2판·세 레인 상태도·참조 카운트 표) · 20회차: sys_call_table 항목 추가 + ⑭ 선택 규칙 변경, 같은 GDB 방법 | — | 카드 3 + 예고 상자 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트 G «종합·실습» · 19/20. 완료(TEAL) 01–18, 오늘(ORANGE) 19, 이후(MUTED) 20.
- 오늘 한 줄 문구: "새 소스 없이 01–18의 '지도의 좌표'(파일:줄)를 `ls / | cnt` 한 줄의 경로로 꿴다"
- 18→19: "18: Ctrl-C가 tty->pgrp의 모든 태스크에 간다 → 19: 그 pgrp 안에서 셸·ls·cnt 세 태스크가 파이프 하나로 엮인다"
- 19→20: "19: 읽기로 지도를 완성했다 → 20: 지도의 테두리(sys_call_table)와 ⑭(schedule)를 직접 고치고 같은 GDB 방법으로 확인한다"

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트 방식: 종합 회차이므로 누적 대신 **전체 점등** — 진입(system_call.s)·proc·mm·fs·blk·chr·main·lib 전부 진한 TEAL. 사유를 하단 각주 문구로 교체해 명시.
- 추가 행(뒤처리): `fs/pipe.c · fcntl.c · open.c · read_write.c · file_dev.c · inode.c` — 파이프·fd 경로(15·16회차), `include/ — sched.h · fs.h · unistd.h · sys.h`.
- 오늘의 흐름(ORANGE): 키보드 → sh → pipe·fork·dup2 → exec → buffer·hd → 파이프 → 콘솔. 사용자 공간 문구 "sh · ls · cnt — 세 태스크, 파이프 하나", 위쪽 화살표 "cnt의 write(1) → 화면".

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 03 | 20회차 로드맵(19 강조) | 도형 | §3 | 공통 골격(deckkit) |
| 04 | 구조도 전체 점등 + 파이프·fd 행 | 도형 | §3 | 옛 14회차 전체 점등 + fs 행 |
| 05 | 세 축 카드·화살표 범례 | 도형 | 실선 호출 / 점선 잠듦·깨움 / 번개 IRQ | 옛 14회차 05·07장 |
| 09 · 29 · 46 | 큰 지도 1판·2판·축소 | 도형 | 15박스 뱀 배치(0행 ①②③③'④, 1행 ⑤–⑨ 역방향, 2행 ⑩–⑭), ⑬ 외곽선, ⑭ TEAL, 위 테두리 04·05·12, 아래 테두리 06. 2판은 박스마다 좌표·진입·회차 | 옛 14회차 9박스 지도 확장 |
| 13 | filp→file→m_inode 그림 + 4KB 링 | 도형 | filp[3]/[4] → file(R/W) → m_inode(i_count 2, i_pipe 1, i_mode 0, i_size, HEAD/TAIL) | 16회차 |
| 14 · 17 | 참조 카운트 표 | 표 | 시점 × R/W f_count, i_count, 가리키는 fd | 15·16회차 |
| 20 | dir_entry 16바이트 띠 | 도형 | inode 2B + name 14B × 64/블록 | 옛 14회차 16장 |
| 30 | 세 레인 상태도 | 도형 | 시간축 표식(Enter, pipe·fork×2, ls exit, cnt exit, 프롬프트) · R=TEAL 채움, INT=외곽선, UNINT=어두운 채움(0x31505E), ZOMBIE=INK+PAPER 테두리, 소멸=점선 · 구간 길이는 개념도 | 옛 14회차 두 레인 확장 |
| 31 | 전환 표 | 표 | 9개 전환 × 원인·데이터·유지 조건 | 옛 14회차 24장 |
| 33 | 바이트의 여정 | 도형 사슬 | "/" 블록 → ❶ ls 버퍼 → ❷ 파이프 페이지 → ❸ cnt 버퍼 → ❹ write_q → 0xb8000 | 옛 14회차 26장 |

## 5. 캡처 목록 (강사 시연)

캡처 보관: `materials/19-capstone/captures/` (00-common §7 슬러그 규칙. course-plan 본문의 `19-pipeline-overview`는 옛 이름 — 이 계획은 슬러그를 따른다). 현재 캡처 없음 → 35·37·39장은 deckkit `placeholder_output`("예상 출력 — 실측 아님") 패널. 06장은 01회차 기존 캡처를 "기존 기록"으로 사용.

| 시연 | 캡처 파일 | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 01-gdb-pipeline-log.png | `sys_read sys_pipe sys_fork sys_dup2 sys_close do_execve file_read write_pipe read_pipe tty_write do_exit sys_waitpid`에 commands/silent/printf pid/c · `set logging file build/gdb-19-pipe.txt` · 게스트 `ls / \| ./cnt` | 셸·두 자식의 호출 순서, 셸이 pipe·dup2를 실제로 부르는지, 교차 | build/gdb-19-pipe.txt("기존 기록") |
| B | 02-gdb-pipe-pingpong.png | write_pipe/read_pipe에 head·tail·icount printf, do_wp_page/do_no_page 카운트 · `ls / \| ./cnt` 후 `ls -l /usr/bin \| ./cnt` | 마지막 read_pipe icount=1, 큰 출력의 sleep 왕복, COW>0 | build/gdb-19-counts.txt |
| C | 03-gdb-pgrp-ctrl-c.png | `cat \| ./cnt` · `p tty_table[0].pgrp` · task[i] pid/pgrp/session/state · b tty_intr, b do_exit · 게스트 Ctrl-C | 작업 pgrp 분리 여부, do_exit 순서·exit_code | build/gdb-19-pgrp.txt · 판정 불가 시 27장 표에 "확인 전" 유지 |

모든 캡처 각주: `lab/ 빌드 · QEMU i386 · GDB · 원본 커널 수정 없음 + 수업용 cnt · 캡처 날짜`.

## 6. 이해 확인 질문과 정답 (질문 47장, 정답 48장)

1. **Q.** 셸이 `pipe()` 뒤 두 번 fork한 직후, 파이프 inode의 `i_count`와 쓰기 끝 file의 `f_count`는 각각 얼마인가? 셸이 쓰기 끝을 닫지 않으면? **A.** `i_count` 2 그대로(inode.c:238; fork는 f_count만, fork.c:120-122), 쓰기 끝 `f_count` 3. 닫지 않으면 ls가 끝나도 f_count가 0이 안 되어 `iput`(open.c:204-206)이 불리지 않고 `i_count != 2`(pipe.c:20)가 거짓 → cnt가 `sleep_on`에서 영원히 잔다.
2. **Q.** 이 한 줄 동안 커널 진입 방법은 몇 종류인가? **A.** 다섯 — int $0x80(sched.c:411), IRQ0(409), IRQ1(console.c:683), IRQ14(hd.c:346), 예외 14(traps.c:199; no-page와 COW가 같은 입구, page.s:28-32 분기).
3. **Q.** cnt의 빈 파이프 대기와 셸의 waitpid 대기는 같은 상태인가? Ctrl-C 차이는? **A.** 다르다. cnt는 `sleep_on`(pipe.c:22 → sched.c:161) UNINTERRUPTIBLE, 셸은 INTERRUPTIBLE(exit.c:187). schedule은 신호 있는 INTERRUPTIBLE만 깨우므로(sched.c:117-119) cnt는 파이프 쪽 wake_up 뒤 `ret_from_sys_call` → `do_signal`(system_call.s:101-119)에서야 `do_exit`.
4. **Q.** 셸이 SIGINT를 무시해도 ls·cnt가 Ctrl-C로 죽는 이유는? **A.** `do_execve`가 sa_handler 32개를 NULL(SIG_DFL)로(exec.c:322-323), SIG_DFL SIGINT는 `do_exit`(signal.c:96-100). 단 배달 여부는 `tty->pgrp`와 그들의 pgrp에 달렸다(tty_io.c:111-120).

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 슬라이드 |
|---|---|---|
| 지도의 좌표 | "파일:줄". 오늘은 새 코드 대신 좌표만 다시 쓴다 | 03 |
| 파이프라인 | `\|`로 이은 명령들. 셸이 파이프 하나와 자식 여럿으로 만든 결과 — 커널 객체가 아니다 | 08 |
| 참조 카운트 두 층 | fd 표 → file(`f_count`) → inode(`i_count`). fork·dup은 f_count만, 마지막 close만 i_count | 13–14, 17 |
| 핑퐁 | 생산자(ls)·소비자(cnt)가 같은 `i_wait`로 번갈아 재우고 깨우는 패턴 | 23 |
| 상반부/하반부, VFS/dentry, 페이지 캐시/struct page, VMA/mm_struct, EEVDF/CFS, line discipline | 현대 개념 이름(동작 설명 안 함) | 41–44 |

## 8. 흔한 오해 / 말하지 말아야 할 것

- 셸·ls의 시스템 콜 목록을 사실로 말하지 않는다 — 06·08장 **추론** 태그는 시연 A 로그 전까지 유지. 소스를 본 것은 cnt뿐.
- "게스트에 wc가 있다"고 말하지 않는다. cnt를 준비하지 못하면 `ls / | cat`으로 바꾸고 "cat의 시스템 콜은 추론"이라고 말한다.
- "0.11 파이프 read는 있는 만큼 돌려준다"고 말하지 않는다(pipe.c:17-23).
- 셸이 `kill(-pgrp, …)`로 작업 전체에 신호를 보낼 수 있다고 말하지 않는다 — 원본 sys_kill dangling else(exit.c:73-79).
- 파이프 대기가 Ctrl-C로 바로 풀린다고 말하지 않는다(pipe.c:22, 52 — sleep_on).
- fork가 파이프 inode의 i_count를 올린다고 말하지 않는다(fork.c:120-128).
- 읽는 쪽이 없는 파이프 쓰기가 `-EPIPE`라고 말하지 않는다(pipe.c:48-50 — SIGPIPE 비트 + -1).
- 0.11에 FIFO·작업 정지·O_NONBLOCK 파이프가 있다고 말하지 않는다(inode.c:223 i_mode 0, TASK_STOPPED 설정 없음).
- bash가 파이프라인마다 별도 pgrp를 만든다고 단정하지 않는다 — 시연 C로 판정.
- 시연 로그 순서를 "지도가 틀렸다"로 말하지 않는다 — 지도는 논리 순서, 로그는 시간 순서.
- 현대 커널 비교는 개념 이름 대응으로 제한 — 현대 소스의 파일·줄·버전·수치, 좋다/나쁘다 평가 없음.
- TASK_ZOMBIE는 3이다(sched.h:22). 옛 14회차 덱의 "state=4 ZOMBIE" 표기는 오기 — 이 덱은 3으로 바로잡았다.

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–04 | 5 | 핵심 질문, 로드맵, 구조도(전체 점등) |
| 05–09 | 10 | 추적 규칙, 전제(wc 부재·cnt·추론 경계), cnt 소스, 셸 의사 코드, 큰 지도 1판 |
| 10–28 | 45 | 지도 구간별 재방문(각 2–3분): 17→04/05→16→07→09→15→10→09→14→13→16/06→17→11/12→18→06 |
| 29–33 | 10 | 지도 2판, 세 레인 상태도·전환 표, 진입 비교, 분기 비교·바이트의 여정 |
| 34–40 | 20 | 시연 A/B/C와 캡처, 관찰 정리 |
| 41–45 | 20 | 현대 커널 비교 4장(개념 수준) + 다루지 않은 것·바뀌지 않은 것 |
| 46–49 | 10 | 핵심 질문의 답, 이해 확인, 정리·20회차 예고 |

단계별 분 배분은 course-plan 원안(5·10·45·10·20·20·10)과 같다.

## 10. 기존 계획 대비 변경·증가

course-plan 표 42행 → 49장. 원→새: 01→01 · 02(지도)→03+04 · (새 02 핵심 질문) · 03→05 · 04→06 · 05→07 · 06→08 · 07→09 · 08→10 · 09→11+12(분할) · 10→13 · 11→14 · 12→15 · 13→16 · 14→17 · 15→18 · 16→19 · 17→20 · 18→21+22(분할) · 19→23 · 20→24 · 21→25 · 22→26 · 23→27 · 24→28 · 25→29 · 26→30+31(분할) · 27→32 · 28→33 · 29→34 · 30→35 · 31→36 · 32→37 · 33→38 · (새 39 시연 C 캡처) · 34→40 · 35→41 · 36→42 · 37→43 · 38→44 · 39→45 · 40→46 · 41→47+48(분할) · 42→49.

| 구분 | 원 → 새 | 사유 |
|---|---|---|
| 표준 앞부분 | 01–02 → 01–04 | 00-common §2 (+2) |
| 시스템 콜 테두리 분할 | 09 → 11+12 | 진입 21줄과 복귀 19줄·번호표가 한 장에 안 들어감 (+1) |
| 버퍼 캐시 분할 | 18 → 21+22 | 요청 경로와 IRQ14 완료 경로 — 함수 10개 사슬 (+1) |
| 상태도 분할 | 26 → 30+31 | 세 레인 그림과 전환 표(원인·데이터·유지 조건) (+1) |
| 시연 C 캡처 | 33 → 38+39 | 캡처 슬라이드를 A·B와 같이 별도 장으로 (+1) |
| 이해 확인 분할 | 41 → 47+48 | 질문/정답 분리 (+1) |
| 유형 어휘 | 제목→표지, 지도→로드맵·구조, 그림→배경, 질문→확인, 40 정리→정답 | 00-common §3 |
| 표지 배경 캡처 | 01 → 06 | 표지 프레임은 이미지 자리가 없어 01회차 `02-echo-ls.png`(기존 기록)를 06장(전제)에 배치 |
| 계 | 42 → 49 (+7) | 00-common §5 목표 44–50 안 |

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- 게스트 gcc로 `cnt.c` 빌드 가능 여부(16회차와 공통). 안 되면 호스트 크로스 컴파일(ZMAGIC a.out) 후 이미지 사본에 복사; `run.sh`가 `-snapshot`이므로 이미지 사본 방식 필요. 그래도 안 되면 `ls / | cat`(추론 표기).
- 시연 A 중단점 12개의 lab 심벌명(`info functions sys_fork` 등, `_` 접두 유무).
- GDB commands/silent/printf 자동 계속 로깅이 QEMU gdbstub에서 멈추지 않는지.
- bash 1.12의 파이프라인 처리 순서(pipe→fork×2→dup2/close→execve→waitpid)와 setpgid/TIOCSPGRP 사용 여부 — 시연 A·C로 판정해 06·08·27장의 "추론/확인 전" 태그를 갱신.
- `ls /` 출력이 파이프일 때 한 줄에 하나(→ 예상 "8 34")인지 — 37장 예상값 확인.
- 캡처 3종을 `materials/19-capstone/captures/`에 넣으면 check_deck이 35·37·39장에 실제 이미지를 요구하므로, 그때 스크립트의 `placeholder_output`을 `d.picture`로 바꾼다.
- 사전 기록 `build/gdb-19-pipe.txt`, `build/gdb-19-counts.txt`, `build/gdb-19-pgrp.txt` 확보(현재 없음).

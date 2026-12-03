# 18회차 상세 슬라이드 제작 계획 — 세션·프로세스 그룹·제어 터미널

- 기준: materials/course-plan.md `# 18. 세션·프로세스 그룹·제어 터미널` 절(신규) · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/18-session.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 scripts/make_18_session.py · 검사 scripts/check_deck.py
- 장수: 기존 계획 40장 → 이 계획 47장 (+7)
- 로드맵 위치: 파트 F «파이프·터미널» · 18/20 (완료 01–17)

## 1. 회차 개요

**핵심 질문** (원문, 슬라이드 01·02·43)

Ctrl-C 한 번은 어떤 프로세스들에게 배달되며, 그 집합은 누가 정하는가? — 실행 중인 프로그램은 죽고 셸은 살아남는 이유는 커널의 어느 숫자에 있는가?

**학습 목표** (원천 계승)

1. `task_struct`의 `pid/father/pgrp/session/leader/tty` 여섯 필드와 `tty_struct.pgrp`가 각각 무엇을 뜻하고 누가 언제 바꾸는지(INIT_TASK → fork 상속 → setpgid/setsid → open → exit)를 상태 변화도로 그린다.
2. `getpgrp()/setsid()/setpgid()/ioctl(TIOCSPGRP)`를 `include/unistd.h` 번호 → `sys_call_table` → `kernel/sys.c`·`kernel/chr_drv/tty_ioctl.c` 구현까지 따라간다.
3. 제어 터미널을 얻는 조건(`fs/open.c:163–175`)과 잃는 경로(`setsid`, 리더 `do_exit`)를 빠짐없이 말한다.
4. 시그널 비트를 켜는 모든 경로를 "배달 단위"로 분류하고, 원본 `sys_kill`의 dangling else 때문에 `kill(-pgid, sig)`가 아무것도 하지 않는다는 사실과 `lab/` 수정본과의 차이를 설명한다.
5. 0.11에 없는 것(작업 제어 정지, SIGTTIN/SIGTTOU, TIOCSCTTY, 제어 터미널 소유 검사)을 소스 근거로 구분한다.

**읽을 소스 범위** (src/ 원본, 줄 번호는 제작 시 src/에서 직접 확인함)

| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/sched.h` | 86–96 | `long pid,father,pgrp,session,leader;`(89) · `int tty;`(96) |
| `include/linux/sched.h` | 113–122 | `INIT_TASK` — 117 `0,-1,0,0,0`, 121 tty −1 |
| `kernel/fork.c` | 80–92 | `*p = *current`(81), pid·father(83–84), signal=0(86), leader=0(88) |
| `kernel/sched.c` | 348–356 | `sys_getpid`/`sys_getppid` |
| `kernel/sys.c` | 176–199 | Linus 주석 + `sys_setpgid` |
| `kernel/sys.c` | 201–214 | `sys_getpgrp`, `sys_setsid` |
| `include/linux/kernel.h` | 21 | `suser()` = `euid == 0` |
| `lib/setsid.c` | 7–10 | `_syscall0(pid_t,setsid)` |
| `include/unistd.h` | 80, 97, 114, 117, 124–126 | 20 getpid · 37 kill · 54 ioctl · 57 setpgid · 64 getppid · 65 getpgrp · 66 setsid |
| `include/linux/sys.h` | 83–85 | 표의 `sys_setpgid` … `sys_setsid` |
| `init/main.c` | 168–207 | init의 open(173), rc 셸(179–185), 로그인 셸 루프(189–206) |
| `fs/open.c` | 162–175 | tty 특례 |
| `fs/char_dev.c` | 21–32, 85–91 | `rw_ttyx` / `rw_tty` / `crw_table` |
| `fs/ioctl.c` | 19–27, 30–46 | `ioctl_table` · `sys_ioctl` |
| `kernel/chr_drv/tty_ioctl.c` | 115–124, 165–173 | panic 경로 · TIOCSCTTY/TIOCGPGRP/TIOCSPGRP |
| `include/termios.h` | 21–23 | `TIOCSCTTY 0x540E` · `TIOCGPGRP 0x540F` · `TIOCSPGRP 0x5410` |
| `kernel/chr_drv/tty_io.c` | 17–21, 59, 111–120, 200–209 | MASK 매크로 · 초기 pgrp · `tty_intr` · ISIG 분기(17회차) |
| `kernel/exit.c` | 35–54, 60–81, 102–135, 158–163 | `send_sig` · `kill_session` · `sys_kill` · `do_exit` · `sys_waitpid` 비교 |
| `kernel/signal.c` | 93–101 | SIG_IGN return / SIG_DFL → `do_exit(1<<(signr-1))` |
| `fs/exec.c` | 322–323 | exec 시 `sa_handler` 전부 NULL |
| `include/signal.h` | 12–14, 29–34, 45–46 | 시그널 번호 · `SIG_DFL`/`SIG_IGN` |
| `kernel/sched.c` | 111–119, 151–161 | alarm·깨우기(INTERRUPTIBLE만) · `sleep_on` |

**상태 변화도·비교 범위**

- 상태 변화도 ①(18장): 한 태스크의 (pgrp, session, leader, tty) — INIT_TASK → fork 상속 → setpgid → setsid → open(major 4) → exit. 실패 루프(−EPERM/−ESRCH) 점선.
- 상태 변화도 ②(19장): `tty_table[0].pgrp` 값의 생애 — 쓰는 곳 3곳 + 초기값, 읽는 곳 2곳.
- 비교 ②(17장): 제어 터미널 관련 open/ioctl 결과 (a)–(f), "다른 세션 소유 검사" 열은 전부 없음.
- 비교 ①(27장): `signal` 비트를 켜는 모든 경로를 배달 단위(자기 자신/단일/그룹/세션/전체)로 분류.
- 보조 비교: 셸이 살아남는 두 방식(32장), 0.11에 없는 것(34장).

## 2. 전체 슬라이드 목록

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 18. 세션·프로세스 그룹·제어 터미널 | 표지 | 핵심 질문, Linux 0.11 배지, 18/20 · 파트 F | — | 표지 프레임 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 질문 원문, 10단계 전부 사용 | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | 01–17 완료, 18 오늘, 17→18·18→19 연결 문구 | — | 로드맵 도형 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | proc·fs·chr·entry 강조, 오늘 파일 5개, ^C 흐름 | — | 구조도 |
| 05 | 17회차의 마지막 줄에서 출발 | 배경 | `tty_intr` 117–119 세 줄, 질문 ① `task[i]->pgrp` 누가? ② `tty->pgrp` 누가? | kernel/chr_drv/tty_io.c:117-119 | 코드 패널 + 두 질문 상자 |
| 06 | 네 개의 이름 | 배경 | 세션 ⊃ 그룹 ⊃ 프로세스, 세션 ↔ 제어 터미널 ↔ 전경 그룹. 0.11 필드 대응, "그룹 리더 필드는 없다" | include/linux/sched.h:89, 96 | 중첩 상자 그림 + 대응표 |
| 07 | task_struct에서 오늘 쓰는 필드 | 코드 | 89행 5필드, 96행 tty(−1 = 없음, signed). `father`는 pid 숫자 | include/linux/sched.h:86-96 | 코드 + 필드 6개 색칠 |
| 08 | 모든 값의 시작: INIT_TASK | 코드 | 117 `0,-1,0,0,0`, 121 tty −1. task[0]은 리더 아님·터미널 없음 | include/linux/sched.h:113-122 | 주석 포함 원문 패널 |
| 09 | 사용자 예제 1: sess.c | 코드 | 수업용 lab 추가 프로그램(원본 src 아님). getpid/getppid/getpgrp → fork → setsid → open 두 번 | (lab/userprog/18-sess.c 예정) | 예제 코드 패널 |
| 10 | getpgrp·getppid는 필드 하나 읽기 | 코드 | 번호 65·64·20 → sys.h 83–85 → `current->pgrp`/`father` | kernel/sys.c:201-204 · kernel/sched.c:348-356 | 코드 두 패널 + 번호표 |
| 11 | fork가 물려주는 것, 물려주지 않는 것 | 코드 | `*p=*current` → pgrp·session·tty 복사, leader=0 | kernel/fork.c:80-92 | 코드 + 상속표 |
| 12 | init과 첫 로그인 셸의 숫자 | 코드 | 로그인 셸 루프 195–200, 표: task0/init/rc 셸/로그인 셸 기대값(코드 추론) | init/main.c:189-200 | 코드 + 4행 표 |
| 13 | sys_setsid 다섯 줄 | 코드 | 208 −EPERM 조건(root면 통과), 210–212, POSIX 검사 없음 | kernel/sys.c:206-214 | 코드 + 해설 |
| 14 | 커널 lib에는 setsid 래퍼만 | 코드 | `_syscall0(pid_t,setsid)`, 다른 래퍼는 게스트 libc, 없으면 `_syscall2` 직접 | lib/setsid.c:7-10 | 코드 + 대안 패널 |
| 15 | sys_open의 tty 특례 | 코드 | 164 major 4 → 165–167 획득, 169–174 major 5 −EPERM. 0.11의 제어 터미널 정의 | fs/open.c:162-175 | 코드 + 정의 배너 |
| 16 | /dev/ttyx와 /dev/tty — 읽기·쓰기 경로 | 코드 | `rw_ttyx`는 current->tty를 보지 않음, `rw_tty`만 −EPERM. setsid 뒤에도 fd 0/1/2 동작 | fs/char_dev.c:21-32 | 코드 + crw_table 4·5 |
| 17 | 비교 ②: 제어 터미널 관련 open/ioctl 결과 | 비교 | (a)–(f) 6행, 열: 조건/결과/tty 변화/tty_table pgrp 변화/소유 검사/실제 예 | fs/open.c:163-175 · tty_ioctl.c:165-166 | 표 |
| 18 | 상태 변화도 ①: 한 태스크의 (pgrp, session, leader, tty) | 상태도 | 상태 5개 + ZOMBIE, 전환 원인·줄, 실패 루프, 부수 효과 | fork.c:81,88 · sys.c:191-195,208-212 · open.c:165-167 · exit.c:124-129 | 상태 도형 + 전환표 |
| 19 | 상태 변화도 ②: tty_table[0].pgrp의 생애 | 상태도 | 0 → 셸 S → x → S → 0 → 새 셸. 쓰는 곳·읽는 곳 grep 결과 | tty_io.c:59 · open.c:167 · tty_ioctl.c:172 · exit.c:125 | 상태 띠 + grep 패널 |
| 20 | tty_intr 다시 보기: "누구에게" | 코드 | 115–116 pgrp≤0이면 return, 117–119 pgrp 일치만. 깨우기 없음(sched.c:117–119), UNINTERRUPTIBLE은 안 깨움 | kernel/chr_drv/tty_io.c:111-120 | 코드 + 해설 |
| 21 | sys_setpgid: Linus의 고백 | 코드 | 176–179 주석 인용, 185–198 본문 | kernel/sys.c:185-198 | 코드 + 주석 인용 |
| 22 | setpgid가 검사하지 않는 것 | 코드 | 검사함 2 / 검사 안 함 4. 부모·자식 양쪽 setpgid 결과 동일 | kernel/sys.c:189-195 | 2열 대조표 |
| 23 | 사용자 예제 2: pgkill.c | 코드 | 수업용. 자식 A·B 같은 그룹, `kill(-A, SIGTERM)`, WNOHANG 확인 | (lab/userprog/18-pgkill.c 예정) | 예제 코드 |
| 24 | sys_kill (1): pid==0과 pid>0 — kill(0)의 기준은 내 pid | 코드 | 66 `pgrp == current->pid`, priv=1. waitpid의 pid==0(159)과 대조. 12회차 표 정정 | kernel/exit.c:60-72 | 코드 + 대조 |
| 25 | sys_kill (2): 원본의 dangling else | 코드 | 73–79 원문 들여쓰기, 76 else는 74 if에 붙는다 | kernel/exit.c:73-81 | 코드 + 경고 |
| 26 | 구문 트리로 다시 읽기 — kill(-1)과 kill(-g) | 코드 | 보이는 구조 vs 실제 구조, 결과표(원본/lab) | kernel/exit.c:73-80 | 두 트리 도형 + 결과표 |
| 27 | 비교 ①: 시그널 배달 단위 | 비교 | 자기 자신/단일/그룹/세션/전체, 열: 기준 필드·시그널 고정·권한·task[0]·원본 vs lab | exit.c · tty_io.c:119 · pipe.c:49 · sched.c:114 · math_emulate.c:34,41 | 표 |
| 28 | 세션 리더의 퇴장: do_exit와 kill_session | 코드 | 124–129 tty pgrp 0 + kill_session, 46–54 세션 전체 SIGHUP | kernel/exit.c:124-129 · kernel/exit.c:46-54 | 코드 두 패널 |
| 29 | 사용자 예제 3: fgswap.c — Ctrl-C 대상 바꾸기 | 코드 | 수업용. TIOCGPGRP → 자식 그룹 → TIOCSPGRP → wait → 복구 | (lab/userprog/18-fgswap.c 예정) | 예제 코드 + 경로 |
| 30 | ioctl의 길: sys_ioctl → tty_ioctl | 코드 | fd → inode → major → ioctl_table[4/5] | fs/ioctl.c:35-45 | 코드 + 표 |
| 31 | TIOCSPGRP와 /dev/tty의 빈틈 — panic은 시연 금지 | 코드 | 172 검사 없는 대입, 118–121 panic 경로(코드 추론), read/write는 −EPERM | kernel/chr_drv/tty_ioctl.c:115-124 · tty_ioctl.c:165-173 | 코드 두 패널 + "시연 금지" 배지 |
| 32 | 셸은 왜 살아남는가: 가능한 두 방식 | 비교 | (가) SIG_IGN 같은 그룹 / (나) 작업별 그룹 + TIOCSPGRP. 판정 = 시연 A(캡처 전 "확인 전") | signal.c:94-95 · exec.c:322-323 · tty_ioctl.c:171-173 | 2열 카드 |
| 33 | 사용자 예제 4: 데몬화 패턴 (0.11 범위) | 코드 | fork→setsid→fork→chdir→close, 각 줄의 0.11 근거 | fork.c:88 · sys.c:212 · open.c:165 | 코드 + 근거표 |
| 34 | 0.11에 없는 것: 작업 제어 정지와 배경 검사 | 비교 | TASK_STOPPED 대입 없음, TSTPMASK·SUSPEND_CHAR 미사용, SIGSTOP→종료, SIGTTIN/TTOU 번호만, TIOCSCTTY −EINVAL | tty_io.c:21 · signal.c:96-100 · signal.h:31-34 | 표 |
| 35 | 시연 환경과 GDB 매크로 ps0 | 시연 | lab QEMU `-s -S`, 심볼, ps0 매크로, lab sys_kill 수정 각주 | — | 매크로 패널 |
| 36 | 시연 A: 부팅 직후 세션 표, 그리고 cat 실행 중 | 시연 | ps0 → cat → 중단점(sys_setpgid, TIOCSPGRP) → exit | — | GDB 명령 패널 |
| 37 | 캡처 A — 부팅 직후 / cat 중 | 캡처 | ps0 기대 출력(실측 아님), (가)/(나) 판정 칸 | — | 예상 출력 패널 |
| 38 | 시연 B: sess.c — setsid 전후와 터미널 빼앗기 | 시연 | `watch tty_table[0].pgrp`, ./sess, bt, Ctrl-C, 복구 방법 | — | GDB 명령 패널 |
| 39 | 캡처 B — 게스트 출력과 감시점 3회 | 캡처 | setsid=C, /dev/tty=−1, /dev/tty0=3, 감시점 open→exit→0 | — | 예상 출력 패널 ×2 |
| 40 | 시연 C: pgkill과 fgswap | 시연 | b sys_kill, b tty_ioctl if cmd==0x5410, b tty_intr | — | GDB 명령 패널 |
| 41 | 캡처 C — 그룹 kill과 전경 그룹 교체 | 캡처 | pgkill(lab) 4000, fgswap 0002, 원본은 코드 추론 | — | 예상 출력 패널 ×2 |
| 42 | 관찰 vs 추론 — 오늘 시연의 경계 | 시연 | 실측 대상 / 코드 추론만 / 시연 금지(panic) 3분류 | — | 3열 카드 |
| 43 | 질문의 답 | 정답 | ^C → copy_to_cooked(17) → tty_intr → `pgrp == tty_table[0].pgrp`. 왼쪽 숫자·오른쪽 숫자를 정하는 6곳 | 위 전부 | 등식 도형 |
| 44 | 흔한 오해 바로잡기 | 정리 | §8 핵심 6개 | — | 오해/사실 표 |
| 45 | 현대 커널과의 차이 (1장) | 정리 | struct pid, setpgid 제한, TIOCSCTTY, SIGTTIN/TTOU, ^Z 정지, 상세는 19회차 | — | 2열 표 |
| 46 | 이해 확인 질문 | 확인 | 4문항 + 정답 | §6 | 문항 상자 |
| 47 | 정리와 다음 회차 | 정리 | 정리 4줄 + 19 예고 | — | 카드 3장 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트 F «파이프·터미널»(16·17·18) 마지막 회차. 01–17 완료(TEAL), 18 오늘(ORANGE), 19·20 이후.
- 오늘 한 줄: "Ctrl-C가 '누구에게' 가는가 — pgrp·session·tty 세 숫자와 tty_table[0].pgrp 하나"
- 17 → 18: "17: 키 ^C가 copy_to_cooked → tty_intr까지 도착하는 길을 봤다 → 18: tty_intr가 고르는 '대상 집합'은 누가 정하는가"
- 18 → 19: "18: 세션·그룹·전경 그룹 → 19: `ls / | cnt` 한 줄에서 셸이 만든 두 프로세스의 pgrp와 파이프가 함께 등장한다"
- 점선 연결(문구로만): 07 fork 상속, 12 시그널 비트와 do_signal.

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트: proc(kernel/sys.c·exit.c), fs(open.c·ioctl.c·char_dev.c), chr(tty_io.c·tty_ioctl.c), entry(sys_call_table).
- 오늘 파일 상자: `kernel/sys.c`(setsid·setpgid) → `fs/open.c`(tty 특례) → `tty_ioctl.c`(TIOCSPGRP) → `tty_io.c`(tty_intr) → `kernel/exit.c`(kill·kill_session).
- 흐름(ORANGE): `^C → tty_intr → pgrp == tty->pgrp 인 태스크 전부 signal |= 2`.
- 누적 강조: 12(signal.c)·15(open.c)·17(tty_io.c) 영역.

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 06 | 네 개의 이름 | 도형(중첩 상자) | 세션 상자 안 그룹 2개, 그룹 안 프로세스, 세션 ↔ tty0, tty0.pgrp → 전경 그룹 | — |
| 18 | 상태 변화도 ① | 도형(상태 상자 6 + 화살표) | 4-튜플 상태, 전환 원인 줄 번호, 실패 점선 루프, 부수 효과 ORANGE 아닌 TEAL 문구 | 07 fork 상속 그림 |
| 19 | 상태 변화도 ② | 도형(값 띠) + grep 패널 | 0 → S → x → S → 0 → S' | — |
| 26 | 구문 트리 두 개 | 도형(들여쓰기 트리) | 보이는 구조 vs 컴파일러가 보는 구조 | 12 sys_kill 표 |
| 43 | 질문의 답 등식 | 도형 | `task[i]->pgrp == tty_table[0].pgrp` 좌우를 정하는 6곳 | 17 경로 그림 |

## 5. 캡처 목록 (강사 시연)

캡처 폴더: `materials/18-session/captures/` (deckkit 슬러그 규칙; course-plan의 `18-session-pgrp`는 이 이름으로 통일). 현재 캡처 없음 → 37·39·41장은 "예상 출력 — 실측 아님" 패널.

| 시연 | 캡처 파일 | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 10-ps0-boot.png, 11-ps0-cat.png | GDB Ctrl-C → `ps0`; `b sys_setpgid`, `b tty_ioctl if cmd==0x5410`; 게스트 `cat` | 로그인 셸 leader=1·session=pgrp=pid·tty=0, `tty_table[0].pgrp`, cat의 pgrp → (가)/(나) 판정 | 예상 출력 패널 |
| B | 20-sess-output.png, 21-watch-pgrp.png | `watch tty_table[0].pgrp` → `./sess` → `bt`, `ps0` → Ctrl-C | sys_open(open.c:167) 정지, 자식만 Ctrl-C, do_exit(exit.c:125) → 0 | 예상 출력 패널 |
| C | 30-pgkill.png, 31-fgswap.png | `b sys_kill`; `b tty_ioctl if cmd==0x5410`; `b tty_intr` | lab에서 kill(-A) 두 자식 종료(4000), fgswap 자식만 종료(0002) | 예상 출력 패널 |

시연 금지: `/dev/tty`를 연 뒤 `setsid()`하고 그 fd로 ioctl → `panic("tty_ioctl: dev<0")`(tty_ioctl.c:120–121). 31·42장에 명시.

## 6. 이해 확인 질문과 정답 (슬라이드 46)

1. **Q.** 로그인 셸에서 Ctrl-C를 눌러도 init(pid 1)이 SIGINT 비트를 받지 않는 이유 두 가지? **A.** init의 pgrp는 0(INIT_TASK `sched.h:117`을 fork가 복사, `fork.c:81`, setsid 안 함). `tty_intr`는 `tty->pgrp`와 같은 pgrp만 고르고(`tty_io.c:117–119`), `tty->pgrp<=0`이면 아무것도 안 한다(115–116). 또 init은 leader가 아니어서 `/dev/tty0`을 열어도 제어 터미널을 얻지 않는다(`open.c:165`).
2. **Q.** 로그인 셸의 자식이 `setsid()` 직후 `open("/dev/tty")`하면? `/dev/tty0`이면? **A.** `/dev/tty`는 −1(EPERM): `sys.c:212` tty=−1, `open.c:169–174`. `/dev/tty0`은 성공, `tty=0`, `tty_table[0].pgrp = 자기 pgrp`(`open.c:164–167`) — 소유 검사 없음.
3. **Q.** 원본 src에서 `kill(-5, SIGTERM)`의 반환값과 효과? **A.** 0, 아무에게도 안 보냄. `exit.c:76` else가 74행 if에 붙어 pid<−1 갈래가 없다. retval 초기값 0(63, 80). lab은 중괄호로 고쳐 동작.
4. **Q.** 로그인 셸이 `exit`하면 같은 세션의 `&` 프로세스와 콘솔은? **A.** `tty_table[0].pgrp = 0`(`exit.c:124–125`), `kill_session()`으로 세션 전체 SIGHUP(128–129, 46–54) → 처리하지 않으면 `do_exit`(`signal.c:96–100`). 고아는 father=1(108–110). init이 "child N died…"(main.c:205) 후 새 셸 → 새 pgrp. setsid한 데몬은 무관.

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 |
|---|---|---|
| 프로세스 그룹(`pgrp`) | 같은 번호를 가진 태스크 집합, 별도 객체 없음 | 06 |
| 그룹 리더 | `pgrp == pid`인 태스크 — 필드 없음 | 06 |
| 세션(`session`) | 로그인 하나 단위의 그룹 집합 | 06 |
| 세션 리더(`leader`) | setsid를 부른 태스크(leader=1), 상속 안 됨 | 06 |
| 제어 터미널(`tty`) | 세션이 소유한 터미널 minor(−1=없음) | 06 |
| 전경 프로세스 그룹(`tty_struct.pgrp`) | 터미널이 ^C/^\를 보낼 그룹 번호 | 06 |
| TIOCGPGRP/TIOCSPGRP | 전경 그룹 읽기/쓰기 ioctl(0x540F/0x5410) | 29 |
| dangling else | 중괄호 없는 중첩 if에서 else가 가장 가까운 if에 붙는 규칙 | 25 |
| SIGHUP | 세션(터미널) 끊김 시그널 1번, `kill_session`만 자동 송신 | 28 |
| 데몬화 | fork → setsid → fork 로 세션·터미널에서 떨어지는 관용구 | 33 |

## 8. 흔한 오해 / 말하지 말아야 할 것 (원천 계승)

- `leader`를 "프로세스 그룹 리더"로 설명하지 않는다 — 세션 리더다(`sys.c:210`).
- "커널이 셸을 보호한다"고 하지 않는다. 셸이 사는 방식은 시연 A 확인 전에는 단정하지 않는다(32·37·43장에 "확인 전" 칸).
- Ctrl-Z/fg를 0.11 동작으로 말하지 않는다. SIGSTOP/SIGTSTP는 **종료**(`signal.c:96–100`).
- 원본 `kill(-pgid)`가 동작한다고 하지 않는다. lab 결과는 수정본 결과임을 각주로.
- `kill(0)`을 "내 그룹 전체"라고만 하지 않는다(`exit.c:66`).
- "setsid하면 터미널 입출력을 못 한다"고 하지 않는다 — fd 0/1/2는 `rw_ttyx`로 동작.
- `/dev/tty` + setsid + ioctl 시연 금지(panic). 코드로만.
- POSIX setpgid 제한을 0.11 동작으로 말하지 않는다.
- "Ctrl-C면 그룹이 즉시 죽는다"고 하지 않는다 — 비트만 켜고, UNINTERRUPTIBLE은 깨우지 않는다.
- ISIG 분기·큐·에코 내부는 17회차. 오늘은 `tty_intr` 호출 지점만.
- "파이프라인 전체가 멈춘다"는 표현을 쓰지 않는다(정지가 없다).

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–05 | 7 | 질문, 로드맵(17 다음·19 앞), 구조도, tty_intr 세 줄에서 출발 |
| 06–14 | 21 | 개념, 필드·INIT_TASK, sess.c, getpgrp 경로, fork 상속, init·로그인 셸, setsid, lib 래퍼 |
| 15–20 | 18 | open tty 특례, /dev/tty 경로, 비교 ②, 상태도 ①②, tty_intr 재확인 |
| 21–28 | 22 | setpgid, pgkill.c, sys_kill 두 장 + 구문 트리, 비교 ①, do_exit·kill_session |
| 29–34 | 14 | fgswap.c, ioctl 경로, TIOCSPGRP·panic(시연 금지), 셸 생존 두 방식, 데몬화, 0.11 미지원 |
| 35–42 | 26 | 시연 A/B/C + 캡처, 관찰 vs 추론 |
| 43–47 | 12 | 질문의 답, 오해, 현대 커널, 이해 확인, 정리·19 예고 |

## 10. 기존 계획 대비 변경·증가

- 원천 40장(앞부분 3장) → 47장. 표준 앞부분 3 → 4장(+1).
- 추가: 16 `/dev/ttyx`와 `/dev/tty` 읽기·쓰기 경로(setsid 뒤 fd 0/1/2 오해 방지), 24 `sys_kill`(1) 60–72 코드(원천 22 "kill(0)"을 흡수), 26 구문 트리 전용 다이어그램, 30 `sys_ioctl` 경로, 42 관찰 vs 추론(공통 규격 §7), 44 흔한 오해 바로잡기 (+6).
- 원천 18 `sys_setpgid`는 176–199(24줄)를 한 패널에 넣을 수 없어 주석(176–179)은 인용문, 코드는 185–198로 발췌.
- 원천 03 "17회차의 마지막 줄"은 05로, 원천 27 "셸은 왜 살아남는가"는 유형을 정리 → 비교로 바꿨다(10단계 순서상 시연 앞).
- 캡처 폴더명은 deckkit 슬러그 규칙에 따라 `materials/18-session/captures/`.

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- `lab/System.map`의 `tty_intr`, `sys_setsid`, `sys_setpgid`, `sys_kill`, `kill_session`, `tty_ioctl`, `task`, `tty_table` 심볼과 `_` 접두 유무.
- lab 빌드에 구조체 디버그 정보가 있는지(ps0 매크로 동작) — 없으면 `x/` 오프셋 덤프.
- `lab/kernel/exit.c` `sys_kill` 중괄호 수정 위치(src 106행 이후 한 줄 차이)와 `build/source-changes.patch` 항목.
- 게스트 `/bin/sh`의 작업 제어 여부(시연 A) → 32·37·43장의 "확인 전" 칸을 실측으로 교체.
- 게스트 libc에 `setpgid`/`ioctl`/`getpgrp` 래퍼가 있는지, 없으면 `_syscall2/3` 직접 정의.
- 사용자 예제 위치 `lab/userprog/18-sess.c`, `18-pgkill.c`, `18-fgswap.c`, 이미지 사본에 넣는 방법(`-snapshot` 주의).
- 캡처 확보 후 `materials/18-session/captures/`에 PNG를 넣으면 check_deck는 37·39·41장에 실제 이미지를 요구한다 — 그때 placeholder를 `d.picture(...)`로 교체.

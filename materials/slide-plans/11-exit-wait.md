# 11회차 상세 슬라이드 제작 계획 — 종료와 대기

- 기준: materials/course-plan.md `# 11. 종료와 대기` 절 · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/11-exit-wait.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 `scripts/make_11_exit_wait.py` · 검사 `scripts/check_deck.py`
- 장수: 원천 41장 → 상세 설계 48장 → **현재 50장** (exit/_exit·exec 실패 +2)
- 현재 보강: [00-additions.md](00-additions.md) §1–4의 11회차. 아래 세부 목록·그림은 보강 전 번호이며 현재 번호와 120분 운영안은 보강 사양을 따른다.
- 로드맵 위치: 파트 D «프로그램의 일생» · 11/20
- 재사용: 옛 10회차(종료·대기·시그널) `scripts/make_10_exit_signal.py` · `materials/slide-plans/10-exit-signal.md`의 종료·대기 부분(순서도, do_exit 코드 장, 상태 변화도, sys_waitpid 3장, options 비교, 시연 A, 오해·확인 일부). 시그널 부분은 12회차 몫으로 남긴다.

## 1. 회차 개요

**핵심 질문** (원문, 슬라이드 01·02·43): 자식이 죽으면 부모는 어떻게 아는가?

**학습 목표** (원문 계승)

1. 사용자 프로그램의 `exit(3)` / `waitpid(pid,&st,0)` 한 쌍이 `lib/_exit.c`·`lib/wait.c` → `int $0x80` → `sys_exit`/`sys_waitpid`로 가는 경로를 소스 줄 번호로 추적한다.
2. `do_exit()`가 자원을 반납하는 순서(페이지 테이블 → 고아 입양 → fd → inode → tty·수학 → `kill_session` → ZOMBIE → `tell_father` → `schedule`)를 말하고, 자기 `task_struct` 페이지만은 반납하지 못해 `TASK_ZOMBIE`로 남는 이유와 그 껍데기를 누가 치우는지(`sys_waitpid` → `release`) 설명한다.
3. `sys_waitpid`의 `pid` 4갈래와 `options`(`0`/`WNOHANG`/`WUNTRACED`)를 범위 안에서 빠짐없이 비교하고, 부모가 잠들었다 깨어나는 경로(`tell_father`의 SIGCHLD 비트 → `schedule()`의 깨우기 → `goto repeat`)를 그린다.
4. 종료 상태 정수의 인코딩(`sys_exit`의 `<<8`, `do_signal`의 `1<<(signr-1)`, `die`/`oom`의 11)과 `include/sys/wait.h`의 매크로 전부를 실제 값으로 풀어, 0.11에서 어떤 해석이 맞고 어떤 해석이 어긋나는지 말한다.
5. 좀비·고아를 사용자 예제로 만들고, init(`init/main.c`)의 `wait` 루프가 고아를 거두는 방식과 `times()`의 `cutime/cstime`이 채워지는 시점을 설명한다.

**읽을 소스 범위** (src/ 기준, 원천 절 계승 + 이 계획에서 실제 인용한 범위 — 모두 src/에서 줄 확인)

| 파일 | 줄 | 내용 | 슬라이드 |
|---|---|---|---|
| `lib/_exit.c` | 10–13 | `_exit()` = `int $0x80`, `"a"(__NR_exit)`, `"b"(exit_code)` | 07·08 |
| `lib/wait.c` | 11–16 | `_syscall3(...waitpid...)`, `wait()` = `waitpid(-1,wait_stat,0)` | 08 |
| `include/unistd.h` | 61, 67, 103, 124, 172–183 | `__NR_exit`=1, `__NR_waitpid`=7, `__NR_times`=43, `__NR_getppid`=64, `_syscall3` | 07·08 |
| `include/linux/sys.h` | 74–75 | `sys_call_table[1]`=`sys_exit`, `[7]`=`sys_waitpid` | 07 |
| `include/linux/sched.h` | 4, 19–23, 87–102 | `NR_TASKS`=64, 상태 5종, 오늘 필드 | 10·19 |
| `kernel/sched.c` | 26–44, 53–56, 111–120, 314–317, 353–356 | `show_task`/`show_stat`, `union task_union`, `schedule()` 앞부분, `do_timer` 시간 회계, `sys_getppid` | 09·25·32·33·34 |
| `kernel/exit.c` | 19–33, 46–54, 83–100, 102–135, 137–140, 142–195 | `release`, `kill_session`, `tell_father`, `do_exit`, `sys_exit`, `sys_waitpid` | 12–23 |
| `kernel/signal.c` | 96–101 | `SIG_DFL` → `do_exit(1<<(signr-1))` (인코딩만) | 26 |
| `kernel/traps.c` | 84 | `die()` → `do_exit(11)` | 26 |
| `mm/memory.c` | 33–37, 89–99, 105–131, 249–254 | `oom`, `free_page`(mem_map 감소), `free_page_tables`, `#if 0` 블록 | 12·26 |
| `kernel/fork.c` | 77, 84, 89–90 | `get_free_page` 한 장, `father`, 시간 0 초기화 | 09·34 |
| `kernel/sys.c` | 156–166 | `sys_times` | 34 |
| `include/sys/times.h` | 6–11 | `struct tms` | 34 |
| `include/sys/wait.h` | 6–18 | `_LOW/_HIGH`, `WNOHANG`/`WUNTRACED`, W* 매크로 | 28·29 |
| `init/main.c` | 179–207 | `/etc/rc` fork → `wait`, 로그인 셸 루프, 205 `"child %d died with code %04x"` | 05·31·33 |
| `kernel/chr_drv/keyboard.S` | 210–214 | 기능 키 `func` → `show_stat` | 32 |

**상태 변화도 / 비교 범위** (원천 계승, 슬라이드 번호는 이 계획 기준)

- 상태 변화도 ① (필수, 19): 죽는 자식 — RUNNING → do_exit 진행 중(state 0) → ZOMBIE(3, `exit.c:130`) → 소멸(`release`, `exit.c:176`). 변경 데이터 표(state·슬롯·페이지·페이지 테이블·exit_code)와 유지 조건 2개.
- 상태 변화도 ② (보조, 25): 부모 — RUNNING → INTERRUPTIBLE(`exit.c:187`) → 비트만 켜짐(`exit.c:93`) → RUNNING(`sched.c:117–119`) → `goto repeat` → 수거. 두 상태도는 다른 태스크라 한 장에 섞지 않는다.
- 비교: 17 do_exit 자원 전부(반납/비반납), 21 `pid` 4갈래 전부, 24 `options` 3값 전부 × 자식 상태 4축, 26 `do_exit` 호출자 전부(4개, `#if 0` 제외), 30 실제 값 11행.
- 혼합 금지: 태스크 상태(19·25)와 종료 상태 정수(26–30)는 다른 슬라이드.

## 2. 보강 전 상세 슬라이드 목록 (현재 번호는 보강 사양 §1)

공통 프레임: 푸터 `Linux 0.11 커널 강좌 · 11/20 · 11-exit-wait` + `MM / 48`, 05번부터 10단계 미니 지도, 코드 캡션 `src/<파일>:<시작>-<끝>`.

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 11. 종료와 대기 | 표지 | 대제목, 핵심 질문, `Linux 0.11`/`1991` 배지, `Kernel.org 원본 src/ 기준 · 실행은 lab/ (QEMU i386)`, `11/20 · 파트 D «프로그램의 일생»` | — | 배지 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 질문 큰 글씨, 10단계 전부 밟음(상태도 19·25, 비교 17·21·24·26·30, 시연 36–42, 정답 43, 확인 46–47, 정리 44·45·48) | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | 01–10 완료 TEAL, 11 ORANGE, 12–20 MUTED, 오늘 문구·연결 문구(§3) | — | 로드맵 도형 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | 프로세스(kernel/)·init/main.c·lib/ 강조, 오늘 파일 3행, 흐름 화살표(§3) | — | 구조도 도형 |
| 05 | 10회차 복습: 셸이 명령을 실행하는 3단계 | 배경 | fork(07) → execve(10) → ?(오늘) 3칸, init의 로그인 셸 루프 코드, 01회차 셸 캡처(ls 뒤 프롬프트) | init/main.c:189–205 | 기존 기록 `materials/01-overview/captures/03-shell-commands.png` |
| 06 | 사용자 예제 1: fork·exit·waitpid | 코드 | 수업용 `ex1.c`(원본 아님): 자식 `exit(3)`, 부모 `waitpid` 후 `st`를 `%04x`, 하위/상위 바이트 직접 계산. 기대 `st=0300`(코드 추론). WIFEXITED 미사용 사유(wait.h:13) | include/sys/wait.h:13 | 코드 패널 + 기대 출력 패널 |
| 07 | 예제의 호출 지도 | 코드 | exit 줄: exit → _exit → int $0x80(EAX=1,EBX=3) → table[1] → sys_exit → do_exit(0x300). waitpid 줄: _syscall3 → EAX=7 → table[7] → sys_waitpid → 반환/errno. `_exit`이 반환을 검사하지 않는 이유 | lib/_exit.c:10–13 · lib/wait.c:11 · unistd.h:172–183 · sys.h:74–75 · exit.c:137–142 | 2행 화살표 도식 |
| 08 | 라이브러리 쪽 코드 | 코드 | `_exit` 인라인 어셈블리, `wait()`=`waitpid(-1,…,0)`, `_syscall3`의 errno 경로(-ECHILD → errno 10) | lib/_exit.c:10–13 · lib/wait.c:11–16 · unistd.h:172–183 | 코드 패널 3 |
| 09 | 왜 종료는 두 단계인가 | 배경 | 커널 스택 = task_struct 페이지 → 스스로 해제 불가 → 반납(do_exit)과 수거(release) 분리, 좀비 정의 | sched.c:53–56 · fork.c:77 · exit.c:19–33, 102–135 | 4KB 페이지 그림 |
| 10 | task_struct에서 오늘 쓰는 필드 | 코드 | 상태 5종, 87–102 필드, 필드↔슬라이드 대응, signal은 비트 하나만 | sched.h:19–23, 87–102 | 필드 칩 10개 |
| 11 | 호출 순서도: sys_exit에서 schedule까지 | 배경 | 11단계 호출 순서(상태도 아님 명시), 각 단계의 줄 번호와 읽는 슬라이드 | exit.c:102–140 | 순서도 |
| 12 | 코드 1: 주소 공간 반납 | 코드 | ldt[1]/0x0f, ldt[2]/0x17, free_page_tables, COW 공유 페이지는 mem_map만 감소, 이후 커널 스택만으로 실행 | exit.c:102–107 · memory.c:89–99, 105–131 | 상자 3 |
| 13 | 코드 2: 고아 입양 | 코드 | father=1, 이미 ZOMBIE면 `send_sig(SIGCHLD, task[1], 1)`, 주석 112, init의 -1 갈래 wait | exit.c:108–114 · main.c:187, 203 | 입양 도식 |
| 14 | 코드 3: 파일과 inode | 코드 | sys_close×NR_OPEN(15회차 f_count), iput×3(14회차), 파이프 EOF 예고(16회차) | exit.c:115–123 | 칩 4 |
| 15 | 코드 4: tty · 수학 · 세션 | 코드 | 리더 tty pgrp=0, last_task_used_math, kill_session = 세션 전체 SIGHUP 비트(상세 18회차) | exit.c:124–129, 46–54 | 코드 패널 2 |
| 16 | 코드 5: 좀비가 되고 알린다 | 코드 | 130 ZOMBIE, 131 exit_code, 132 tell_father, 133 schedule, 134 도달 불가, sys_exit `(error_code&0xff)<<8` → 0x0300 | exit.c:130–135, 137–140 | 남는 것/없어진 것 |
| 17 | 비교: do_exit의 자원 처리 | 비교 | 표 12행: 자원/줄/처리/남는 것, 아래 3행(task_struct 페이지·슬롯·utime/stime)이 반납 안 함 | exit.c:102–133, 172–173, 19–33 | 표 + 주황 테두리 |
| 18 | 코드: tell_father와 release | 코드 | SIGCHLD 비트 0x10000, 깨우지 않음, BAD BAD 예외 release(current), release 본체 | exit.c:83–100, 19–33 | 코드 패널 2 |
| 19 | 상태 변화도: RUNNING → ZOMBIE → 소멸 | 상태도 | 4상태, 전환 원인(진입·exit.c:130·release 176), 데이터 표 5행, 유지 조건(영구 ZOMBIE·father=1), NR_TASKS=64 | sched.h:4, 19–23 · exit.c:102–135, 171–178, 19–33 | 상태도 ① |
| 20 | 코드: sys_waitpid 탐색 | 코드 | verify_area(147), repeat, 역순, father 조건(153), pid 필터 패널 | exit.c:142–154, 155–164 | 코드 패널 2 |
| 21 | 비교: waitpid의 pid 인자 | 비교 | 4갈래 전부(줄·추가 조건·대상), 공통 전제 153, init의 -1 갈래 | exit.c:153–164 · main.c:187, 203 | 표 |
| 22 | 코드: 상태별 분기 | 코드 | STOPPED(0x7f, 도달 불가)·ZOMBIE(합산→보관→release→put_fs_long)·default(flag=1), 174–175를 먼저 꺼내는 이유 | exit.c:165–182 | 코드 패널 3 |
| 23 | 코드: 대기와 재시도 | 코드 | WNOHANG 즉시 0, INTERRUPTIBLE+schedule, 189 비트 지움, goto repeat / -EINTR, -ECHILD | exit.c:184–194 | 루프 도식 5칸 |
| 24 | 비교: waitpid options | 비교 | 0/WNOHANG/WUNTRACED × 살아 있음/ZOMBIE/STOPPED/자식 없음, STOPPED 열 도달 불가(TASK_STOPPED 대입 없음, wait.h:9), 0과 -ECHILD 구분 | wait.h:9–11 · exit.c:165–194 · sched.h:23 | 표 |
| 25 | 상태 변화도(부모 쪽) | 상태도 | 5칸 시퀀스, '비트만 켜짐' 단계에서 state는 아직 1, schedule 117–119가 깨움, 자식 do_exit의 133에서 바로 | exit.c:187–190, 93, 133 · sched.c:111–120 | 상태도 ② |
| 26 | 비교: exit_code를 만드는 곳 | 비교 | sys_exit / do_signal / die / oom 4행, memory.c:253 `#if 0` 제외 | exit.c:139 · signal.c:96–101 · traps.c:84 · memory.c:33–37, 249–254 | 표 + 패널 3 |
| 27 | 그림: exit_code 하위 16비트의 세 모양 | 배경 | 비트 칸 그림 4행: exit(3) 0x0300, SIGINT 0x0002, SIGKILL 0x0100(상위로 넘어감), die/oom 0x000B | exit.c:139 · signal.c:100 · traps.c:84 · wait.h:6–7 | 비트 그림 (신규) |
| 28 | wait.h 매크로 전부 (1/2) | 코드 | 6–18 원문, 13행 괄호 3/2 불일치 → `if (WIFEXITED(st))` 컴파일 오류, 매크로 뜻 표 | wait.h:6–18 | 코드 패널 + 표 |
| 29 | wait.h 매크로 (2/2): WIFSIGNALED | 코드 | 우선순위 풀이, s별 계산 표 6행(0x0080·0x0100에서 시그널이 사라짐) | wait.h:16–18 | 계산 표 (신규) |
| 30 | 비교: 실제 값으로 풀어 보기 | 비교 | 11행 ✔/✘ 표(코드 추론), exit(3)·SIGKILL·SIGINT는 시연 C에서 실측 예정 | exit.c:139 · signal.c:100 · traps.c:84 · wait.h:13–18 | 표 |
| 31 | init이 보여 주는 종료 코드 | 코드 | 202–207, `%04x`, exit 3 → 0300, kill -9 $$ → 0100(코드 추론) | main.c:202–207 | 기대 출력 패널 |
| 32 | 사용자 예제 2: 좀비 만들기와 show_stat | 코드 | `zombie.c`(수업용), 기능 키 → keyboard.S func → show_stat, state=3 행, 부모 kill 후 init 수거 | sched.c:26–44 · keyboard.S:210–214 · exit.c:110, 113 | 코드 패널 |
| 33 | 사용자 예제 3: 고아와 init 입양 | 코드 | `orphan.c`(수업용), getppid 2회 → 1, init의 wait | sched.c:353–356 · main.c:186–188, 202–204 · exit.c:108–114 | 기대 출력 패널 |
| 34 | times()와 cutime/cstime | 코드 | do_timer의 utime/stime, sys_times, struct tms, 합산은 수거 시에만(172–173), 손자 시간 불포함(추론) | sched.c:314–317 · sys.c:156–166 · times.h:6–11 · fork.c:89–90 | 코드 패널 3 |
| 35 | 사용자 예제 4: 자식 CPU 시간 재기 | 코드 | `cpu.c`(수업용), waitpid 전/후 tms_cutime 0 → 양수(추론) | sys.c:156–166 · exit.c:172–173 | 기대 출력 패널 |
| 36 | 시연 A 계획 | 시연 | b do_exit/tell_father/sys_waitpid/release, 관찰 목록, lab 줄 번호 1줄 차이 주의 | (lab/) | GDB 명령 패널 |
| 37 | 시연 A 캡처 | 캡처 | 01-do-exit-zombie / 02-waitpid-release — 미확보 시 예상 출력(실측 아님) | (lab/) | 캡처 2 (예정) |
| 38 | 시연 B 계획 | 시연 | zombie & → F1 show_stat → GDB state/father → kill → 행 사라짐, orphan | (lab/) | 명령 패널 |
| 39 | 시연 B 캡처 | 캡처 | 좌: 06회차 기존 기록(task[] 평상시, init state=1), 우: 03-zombie-show-stat 예상 출력 | (lab/) | 기존 기록 `materials/06-scheduling/captures/21-task-state-counter.png` + 예상 출력 |
| 40 | 시연 C 계획 | 시연 | exit 3 / kill -9 $$ / status 프로그램(선택), GDB p/x exit_code | (lab/) | 명령 패널 |
| 41 | 시연 C 캡처 | 캡처 | 05-init-died-code / 06-status-raw 예상 출력 | (lab/) | 캡처 2 (예정) |
| 42 | 관찰 vs 추론 | 시연 | 실측(기존 기록 2, 예정 3)과 코드 추론 대비 표, lab/src 줄 번호 혼용 금지 | — | 표 |
| 43 | 질문의 답 | 정답 | 4단계(좀비로 남음 → 비트 → schedule이 깨움 → goto repeat·release), 부모 없음/부모가 wait 안 함 | exit.c:130–131, 93, 171–178, 110 · sched.c:117–119 · main.c:202–204 | 4칸 도식 |
| 44 | 현대 커널과의 차이 (1장) | 정리 | exit_state 분리, wait4/waitid/pidfd, subreaper, 시그널 번호 그대로 기록, SIG_IGN 자동 수거, pid_max | — | 표 |
| 45 | 흔한 오해 다섯 가지 | 정리 | §8의 다섯 오해 ↔ 사실 + 공통 뿌리 | exit.c:93, 130–131, 153 · sched.c:117–119 | 2×3 상자 |
| 46 | 이해 확인 질문 | 확인 | Q1–Q4 (§6) | — | — |
| 47 | 이해 확인 정답 | 확인 | A1–A4 (§6) | §6 근거 줄 | — |
| 48 | 정리와 다음 회차 | 정리 | 네 조각(do_exit·tell_father·sys_waitpid·exit_code), 12회차 예고 질문, 파트 D 마무리 | signal.c:82 · system_call.s:101 | 카드 3 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트 D «프로그램의 일생» (10 · **11** · 12). 완료 01–10, 오늘 11, 이후 12–20.
- 오늘 한 줄 문구: "자원은 스스로 반납하고 껍데기는 부모가 거둔다 — exit·wait"
- 10 → 11: "exec로 새 프로그램이 첫 명령부터 실행됐다 → 그 프로그램이 끝나면 부모는 어떻게 아는가 — 셸의 fork → exec → ? 빈칸"
- 11 → 12: "오늘 SIGCHLD는 비트 하나(0x10000)였다 → 핸들러를 등록하면 그 비트는 누가, 어느 스택에서, 언제 함수 호출로 바뀌는가"
- 경계 문구: 시그널 처분·핸들러 12회차, 세션·SIGHUP(kill_session) 18회차, sys_close 뒤편 15·16회차.

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트: 프로세스(kernel/) 상자, init/main.c, lib/. 오늘 파일 행: `kernel/exit.c`(do_exit · sys_waitpid · release), `lib/_exit.c · wait.c`(래퍼), `include/sys/wait.h`(WNOHANG · W* 매크로).
- 오늘 흐름(ORANGE): `_exit → sys_exit → do_exit → ZOMBIE·tell_father · waitpid → sys_waitpid → release`, 위 방향 `↑ 자식 pid · *stat_addr`.
- 사용자 공간 문구: `sh · init — fork → exec → waitpid`. 누적 강조는 deckkit 구조도 규칙을 따른다.

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 05 | 셸 3단계 | 도형 3칸 + 캡처 | fork·execve TEAL, ③ ORANGE 외곽선 | 옛 10회차 05장 |
| 07 | 호출 지도 2행 | 도형 6×2 + 화살표 | exit 줄 끝(do_exit) ORANGE, waitpid 줄 끝(반환) TEAL | 신규 |
| 09 | 4KB 페이지 그림 | 도형 | 위 커널 스택(esp=do_exit 실행 중, ORANGE) · 아래 task_struct(TEAL) | 옛 10회차 06장 확장 |
| 11 | do_exit 호출 순서도 | 도형 11행 | 09·10단계(ZOMBIE·tell_father) 강조 | 옛 10회차 09장 |
| 13 | 고아 입양 도식 | 도형 4칸 | 죽는 프로세스 → ZOMBIE 자식 → father=1 → init 비트 | 옛 10회차 11장 |
| 17 | 자원 비교표 | 표 13행 | 비반납 3행 주황 테두리 | 신규 |
| 19 | 상태 변화도 ① | 도형 4상태 + 데이터 표 + 유지 조건 | 부모 쪽 서브 다이어그램은 25장으로 분리(옛 14장에서 변경) | 옛 10회차 14장 |
| 25 | 상태 변화도 ② | 도형 5칸 + 코드 패널 | '비트만 켜짐'(ORANGE) 아래 "state는 아직 1" | 옛 10회차 14장 하단 분리·확장 |
| 23 | 대기 루프 | 도형 5칸 | repeat → 살아 있음 → 잠듦 → 깨어남 → 판정 | 옛 10회차 17장 |
| 27 | 16비트 세 모양 | 비트 칸 16×4 | 상·하위 바이트 간격, SIGKILL 행 ORANGE | 신규 |
| 29 | WIFSIGNALED 계산표 | 표 7행 | s / (s-1)&0xFFFF / <0xFF / WTERMSIG / 뜻 | 신규 |
| 43 | 답 4단계 | 도형 4칸 | 2단계(비트) ORANGE | 옛 10회차 40장 재구성 |

## 5. 캡처 목록 (강사 시연)

| 시연 | 캡처 파일(materials/11-exit-wait/captures/) | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 01-do-exit-zombie.png | b do_exit, b tell_father; 셸에서 ex1 또는 ls | current pid/father/state 0→3, code=0x300, 부모 signal=0x10000 | 37장 예상 출력(실측 아님) |
| A | 02-waitpid-release.png | b sys_waitpid, b release, finish | (*p)->state=3, exit_code, release 후 task[N]=0x0 | 37장 예상 출력 |
| B | 03-zombie-show-stat.png | zombie & → QEMU 콘솔 F1 | show_stat의 state=3 행, kill 후 사라짐 | 39장: 06회차 기존 기록 + 예상 출력 |
| B | 04-orphan-father1.png | orphan 실행, GDB p task[N]->father | ppid 출력 부모 → 1 | 39장 예상 출력 문구 |
| C | 05-init-died-code.png | exit 3 · kill -9 $$ (컴파일러 불필요) | `child N died with code 0300` / `0100` | 41장 예상 출력 |
| C | 06-status-raw.png | status 프로그램(선택), b sys_waitpid → p/x exit_code | 0300 / 0100 / 0002 | 41장 예상 출력 |

캡처 각주: `lab/ 빌드 · QEMU i386 · GDB · 수정 없음 · 캡처 날짜`. 신규 캡처는 이 디렉터리에 넣으면 check_deck이 이미지 임베드를 요구하므로, 확보 시 37·39·41장을 `d.picture(...)`로 바꾼다. 기존 기록: 01회차 `03-shell-commands.png`(05장), 06회차 `21-task-state-counter.png`(39장), 둘 다 2026-11-13 lab/ 빌드·수정 없음.

## 6. 이해 확인 질문과 정답 (슬라이드 46 질문 · 47 정답)

1. **Q.** `do_exit()`는 왜 자기 `task_struct` 페이지를 `free_page`하지 않는가?
   **A.** 그 페이지 위의 커널 스택에서 지금 실행 중이고, 부모가 읽을 `exit_code`·`utime/stime`도 거기 있다. 해제는 부모의 `sys_waitpid` → `release()`(`exit.c:176`, `19–33`). 부모를 못 찾는 예외(`exit.c:98–99`)만 `release(current)`.
2. **Q.** 부모가 `waitpid(pid,&st,0)`로 자고 있다. 자식의 `tell_father`가 실행된 직후 부모의 `state`는?
   **A.** 아직 `TASK_INTERRUPTIBLE`(1). `tell_father`는 SIGCHLD 비트만 켠다(`exit.c:93`). 다음 `schedule()`(자식 `do_exit`의 133행 호출)이 `sched.c:117–119`에서 RUNNING으로 바꾼다.
3. **Q.** 0.11에서 `kill -9`로 죽은 자식에 대해 부모가 받은 `st`는 무엇이고, `wait.h` 매크로로 어떻게 해석되는가?
   **A.** `do_exit(1<<(9-1))`(`signal.c:100`) → `st`=0x0100. 하위 바이트 0이라 `WIFEXITED` 의도대로면 참, `WEXITSTATUS`=1, `WIFSIGNALED`는 `0xFF < 0xFF`가 거짓(`wait.h:15, 18`) — "exit(1)"처럼 보인다. `WIFEXITED`는 괄호 불일치(`wait.h:13`)로 그대로는 컴파일되지 않는다.
4. **Q.** `waitpid(-1,&st,WNOHANG)`이 0을 반환했다. 자식 상태는?
   **A.** 살아 있는(ZOMBIE도 STOPPED도 아닌) 자식이 최소 하나 있고 거둘 ZOMBIE는 없다: `flag=1`(`exit.c:179–181`), `WNOHANG`이면 즉시 0(`185–186`). 자식이 없으면 `-ECHILD`(`194`) → `errno=ECHILD`, -1.

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 슬라이드 |
|---|---|---|
| 좀비 (`TASK_ZOMBIE`=3) | 자원은 반납했지만 `task[]` 슬롯·`task_struct` 페이지·`exit_code`를 가진 채 부모의 wait를 기다리는 상태 | 09 |
| 수거 (reap) | 부모가 `sys_waitpid`에서 `release`로 좀비의 슬롯과 페이지를 해제하는 것 | 09 |
| 고아·입양 (`father=1`) | 부모가 먼저 종료하면 자식의 `father`를 init(pid 1)으로 바꾸는 것 (`exit.c:108–114`) | 13 |
| 종료 상태 / `exit_code` | 부모가 `stat_addr`로 받는 정수. `n<<8`, `1<<(signr-1)`, 11 세 모양 | 16 |
| 세션 리더 / SIGHUP 전파 | `leader`인 태스크가 끝나면 같은 `session` 전체에 SIGHUP 비트 (`kill_session`, 상세 18회차) | 15 |
| `WNOHANG` | 살아 있는 자식만 있어도 잠들지 않고 0을 반환하는 옵션 | 23 |
| `cutime`/`cstime` | 거둔 자식의 사용자/커널 틱 합 — wait 시점에 누적 | 34 |

## 8. 흔한 오해 / 말하지 말아야 할 것

- `tell_father`가 부모를 "깨운다"고 말하지 않는다. 비트 설정(`exit.c:93`)과 깨우기(`sched.c:117–119`)를 분리한다 (18·25·43·45장).
- `do_signal`의 `do_exit(1<<(signr-1))`을 현대 `WTERMSIG`와 같다고 단정하지 않는다. 30장 ✔/✘를 그대로 말하고 SIGINT가 맞는 것은 우연(1<<1=2)임을 밝힌다.
- `WIFEXITED`를 예제 코드에 쓰지 않는다(`wait.h:13` 괄호 불일치). 비트 연산을 직접 쓴다 (06·28장).
- `WUNTRACED`·`TASK_STOPPED` 경로를 "작업 제어 정지"로 설명하지 않는다. 0.11은 STOPPED를 만들지 않는다 (22·24장).
- `memory.c:253`의 `do_exit(SIGSEGV)`를 실행 경로로 인용하지 않는다(`#if 0`, 26장).
- 시그널의 처분·핸들러·`do_signal` 프레임은 12회차. 오늘은 "SIGCHLD = 비트 0x10000"과 "기본 처분이면 `do_exit`"까지만.
- 세션·프로세스 그룹·제어 터미널은 18회차. `kill_session`은 한 줄.
- 현대 커널(subreaper, `waitid`, `pidfd`)은 44장 한 장만.
- 좀비 수치(state=3, 0x10000)는 코드 추론, GDB/콘솔 캡처는 실제 관찰 — 42장에서 구분. lab/ 줄 번호와 src/ 줄 번호를 섞지 않는다.
- 다섯 오해(45장): 좀비는 버그 / SIGCHLD가 깨운다 / exit하면 메모리가 다 사라진다 / 0.11 WIFSIGNALED로 kill 원인을 안다 / wait은 모든 후손을 거둔다.

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–05 | 6 | 핵심 질문, 로드맵(10 exec 뒤, 12 시그널 앞), 구조도, 셸 3단계 빈칸 |
| 06–10 | 12 | 사용자 예제와 라이브러리 경로, 두 단계 종료의 이유, task_struct 필드 |
| 11–19 | 26 | do_exit 순서도와 코드 5장, 자원 비교, tell_father/release, 상태 변화도 ① |
| 20–25 | 17 | sys_waitpid 탐색·분기·대기, pid·options 비교, 상태 변화도 ② |
| 26–31 | 15 | 종료 상태 인코딩: 호출자 비교, 비트 그림, wait.h 2장, 값 표, init의 %04x |
| 32–35 | 11 | 좀비·고아·CPU 시간 사용자 예제, times() |
| 36–42 | 21 | 시연 A/B/C + 캡처, 관찰 vs 추론 |
| 43–45 | 7 | 질문의 답, 현대 비교, 흔한 오해 |
| 46–48 | 5 | 이해 확인, 정리·12회차 예고 |

## 10. 기존 계획 대비 변경·증가

- 원천 41장 중 01(제목)·02(20회차 지도)는 표준 앞부분 01–04(표지·질문·로드맵·구조도)로 대체(+2).
- 분할(밀도 높은 장): 원천 20(상태별 분기와 대기, 30줄) → 22 분기 · 23 대기(+1). 원천 24(wait.h 매크로) → 28 원문·괄호 · 29 WIFSIGNALED 계산(+1). 원천 40(이해 확인) → 46 질문 · 47 정답(+1).
- 다이어그램 전용: 27 "exit_code 16비트의 세 모양"(+1).
- 공통 규격 §7 필수: 42 "관찰 vs 추론"(+1).
- 원천 18(sys_waitpid 탐색 142–164, 23줄)은 한 장 안에서 패널 두 개(142–154, 155–164)로 나눴다.
- 옛 10회차 상태 변화도(부모 쪽을 같은 장 하단에 둠)는 원천 지시("한 장에 섞지 않는다")에 따라 19·25로 분리.
- 실제 터미널 화면: 신규 캡처가 없어 01·06회차 기존 캡처 2장을 "기존 기록"으로 게시(05·39장).

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- [x] lab 심볼(`lab/System.map`): `do_exit`, `tell_father`(static, `t`), `sys_waitpid`, `release`, `show_stat` — `_` 접두 없음.
- [ ] `lab/kernel/exit.c` 줄 차이(src 130 = lab 129) 실측 후 시연 A의 `break exit.c:N` 확정.
- [ ] QEMU에서 기능 키(F1) → `show_stat` 경로 동작 여부(시연 B). 안 되면 GDB `p task[N]->state`.
- [ ] 게스트 gcc로 `ex1`/`zombie`/`orphan`/`cpu`/`status` 빌드 가능 여부, 게스트 libc의 `exit`·`sleep`·`times` 존재. 실패 시 호스트 크로스 컴파일(ZMAGIC) 후 이미지 사본에 복사(`run.sh`는 `-snapshot`).
- [ ] 시연 C의 init 출력(`exit 3` → 0300, `kill -9 $$` → 0100) 실측 — 30장 해당 행에 "실측" 표시.
- [ ] 캡처 6종 확보 시 `materials/11-exit-wait/captures/`에 저장하고 37·39·41장을 이미지로 교체(check_deck이 이미지 임베드를 요구).
- 제작 메모: `deckkit.code_lines()`는 `!`를 as86 주석으로 잘라 C 코드(`if (!p)`, `WIFEXITED`)를 훼손하므로, 이 덱은 스크립트 안의 `src_panel()`(C/헤더는 `/*`·`//`만 제거)을 쓴다.

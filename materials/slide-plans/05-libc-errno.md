# 05회차 상세 슬라이드 제작 계획 — 시스템 프로그래밍 환경: libc 래퍼와 errno

- 기준: materials/course-plan.md `# 05. 시스템 프로그래밍 환경: libc 래퍼와 errno` 절(신규 회차) · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/05-libc-errno.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 스크립트 scripts/make_05_libc_errno.py
- 장수: 원천 40장 → 상세 설계 47장 → **현재 49장** (stdio 보강 +2)
- 현재 보강: [00-additions.md](00-additions.md) §1–4의 05회차. 아래 세부 목록·그림은 보강 전 번호이며 현재 번호와 120분 운영안은 보강 사양을 따른다.
- 로드맵 위치: 파트 B «실행의 길» · 05/20 (완료 01–04)

## 1. 회차 개요

**핵심 질문** (원문 그대로, 슬라이드 01·02·43)

내가 짠 C 프로그램의 `open()`은 누가 `int 0x80`으로 바꾸고, 실패는 어떻게 `errno`가 되는가?

**04회차와의 경계** — 04는 커널 진입 메커니즘(IDT 게이트, `int $0x80`이 쌓는 프레임, `_system_call`, `iret`). 05는 그 위의 사용자 API(래퍼 함수, `__NR_*`, 반환값·`errno` 규약, fd 0/1/2 관례, 오류 처리 습관)와 과정 내내 쓸 도구(사용자 테스트 프로그램 작성·빌드·실행·GDB 관찰). `_system_call` 내부는 04 그림을 1장(20)으로 재사용할 뿐 다시 해설하지 않는다. 이 회차는 07 fork · 10 exec · 11 wait · 12 signal · 15 fd · 16 pipe · 18 session으로 이어지는 "사용자 API → 커널 구현" 축의 출발점이다.

**학습 목표** (원문 계승)

1. `#define __LIBRARY__` + `_syscallN` 매크로가 `open`/`write`/`close` 같은 C 함수를 만들어 내는 과정을 전개하고, `__NR_*` 번호와 `sys_call_table` 인덱스가 같은 것임을 설명한다.
2. 커널은 실패를 음수 `-EXXX`로 EAX에 돌려주고, 래퍼가 `errno = -__res; return -1`로 바꾼다는 규약을 소스 줄로 설명하고, 예외(`bad_sys_call`의 -1, `-ERROR`=-99)를 말한다.
3. `src/lib/`가 커널 이미지(`tools/system`)에 링크되는 최소 라이브러리이며 그 래퍼 집합이 `init()`가 쓰는 호출과 일치함을 확인하고, 사용자 프로그램은 게스트 디스크의 별도 libc를 쓴다는 구분을 확인 가능한 범위에서 말한다.
4. `sys_call_table` 72개 항목 전체를 범주로 분류하고, 실제 구현과 `-ENOSYS` 스텁 13개를 구분한다.
5. 수업용 사용자 테스트 프로그램을 게스트에서 빌드·실행하고, GDB로 `sys_open`의 반환값(-2)과 사용자 쪽 `errno`(2)를 연결해 관찰한다.

**읽을 소스 범위** (src/ 기준, `cat -n`으로 재확인 2026-11-18)

| 파일 | 줄 | 내용 |
|---|---|---|
| `include/unistd.h` | 13–15 | `STDIN_FILENO 0` / `STDOUT_FILENO 1` / `STDERR_FILENO 2` |
| `include/unistd.h` | 58, 185 | `#ifdef __LIBRARY__` … `#endif` |
| `include/unistd.h` | 60–131 | `__NR_setup`=0 … `__NR_setregid`=71 (72개), 65 `__NR_open 5` |
| `include/unistd.h` | 133–144 / 146–157 / 159–170 / 172–183 | `_syscall0` / `_syscall1`(`"b"`) / `_syscall2`(`"b","c"`) / `_syscall3`(`"b","c","d"`), 공통 꼬리 `errno = -__res; return -1;` |
| `include/unistd.h` | 187, 223 | `extern int errno;` · `int open(const char * filename, int flag, ...);` |
| `include/errno.h` | 4–15, 17, 19–58 | minix 번호 주석 · `extern int errno;` · `ERROR 99`, `EPERM 1` … `ENOTEMPTY 39` |
| `include/fcntl.h` | 8 | `O_RDONLY 00` |
| `lib/errno.c` | 7 | `int errno;` |
| `lib/write.c` · `close.c` · `dup.c` · `setsid.c` · `execve.c` | 7–10 | `_syscallN` 한 줄 래퍼 |
| `lib/wait.c` | 11, 13–16 | `_syscall3(pid_t,waitpid,…)` + `wait()` = `waitpid(-1,wait_stat,0)` |
| `lib/open.c` | 11–25 | 가변 인자 `open()` — 손으로 쓴 래퍼 |
| `lib/_exit.c` | 10–13 | `volatile void _exit()` — 반환 검사 없음 |
| `lib/Makefile` | 2, 27–31 | "some libs needed in the kernel", `OBJS`, `lib.a` |
| `Makefile` | 28, 54–61 | `LIBS = lib/lib.a` → `tools/system` 링크 |
| `init/main.c` | 7–8, 11–26 | `__LIBRARY__`, 인라인 `_syscall0(int,fork)` 등과 이유 주석 |
| `init/main.c` | 151–160, 168–209 | `printf` → `write(1,…)` · `init()` 173–175 open/dup/dup, 195–200 셸 자식 |
| `include/linux/sys.h` | 74–86 | `sys_call_table[]` 72칸 |
| `kernel/system_call.s` | 61, 72–74, 80–95, 121–128 | `nr_system_calls = 72`, `bad_sys_call`, 범위 검사·`call`·`pushl %eax`, `popl %eax`…`iret` |
| `kernel/sys.c` | 16–49, 77–100, 168–174, 216–228 | `-ENOSYS` 스텁 12개, `sys_brk`(구현), `sys_uname` 223 `-ERROR` |
| `fs/open.c` | 19–22, 138–161, 192–200 | `sys_ustat` 스텁, `sys_open` 실패 경로, `sys_close` `-EINVAL` |
| `fs/namei.c` | 337–365, 509 | `open_namei` 350–351·360–364 `-ENOENT`, 509 `-ERROR` |
| `fs/fcntl.c` | 18–45 | `dupfd`(가장 낮은 빈 번호), `sys_dup2`, `sys_dup` |
| `include/linux/fs.h` | 43, 45 | `NR_OPEN 20`, `NR_FILE 64` |
| `fs/file_dev.c` | 45 | `-ERROR` 반환 예 |
| `kernel/signal.c` | 15–18 | `sys_sgetmask` — 음수로 보일 수 있는 정상 반환(코드 추론) |
| `fs/exec.c` | 299–302 | `ZMAGIC` a.out만 실행(`-ENOEXEC`) |

**상태 변화도 / 비교 범위** (원천 계승, 번호는 이 계획 기준)

- 상태 변화도(필수) 21: `open("/nonexist", O_RDONLY)` 1회 동안 사용자 `errno`·EAX / 커널 `current->filp[]` / `file_table` 항목 세 레인. 유지 조건: 실패한 호출은 fd 테이블을 원래대로 남긴다, 성공한 호출은 errno를 바꾸지 않는다.
- 보조 상태도 26: `init()`의 fd 테이블 `{}`→`{0}`→`{0,1}`→`{0,1,2}`(같은 `struct file`, `f_count=3`).
- 비교 ① 16: C 코드가 `int $0x80`에 닿는 4가지(일반 래퍼 / 손 래퍼 / `static inline` / 직접 `int $0x80`).
- 비교 ② 28: EAX로 돌아오는 결과 형태 5가지((a)≥0 (b)`-EXXX` (c)`-ERROR` (d)범위 밖 -1 (e)돌아오지 않음).
- 비교 ③④ 30–31: `sys_call_table` 72개 전부 범주 분류(합계 72, 스텁 13).
- 비교 ⑤ 32: 두 개의 라이브러리(`src/lib/lib.a` vs 게스트 libc).

## 2. 보강 전 상세 슬라이드 목록 (현재 번호는 보강 사양 §1)

공통 프레임: 푸터 `Linux 0.11 커널 강좌 · 05/20 · 05-libc-errno` + `MM / 47`, 본문(05번부터) 10단계 미니 지도, 코드 캡션 `src/<파일>:<시작>-<끝>`.

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 05. 시스템 프로그래밍 환경: libc 래퍼와 errno | 표지 | 핵심 질문, 배지, `05/20 · 파트 B «실행의 길»` | — | 배지 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 질문 원문, 10단계 전부 사용(상태도 21·26, 비교 16·28·30·31·32, 정답 43, 확인 46), "오늘부터 매 회차 짧은 사용자 프로그램을 먼저 보고 커널로 내려간다" | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | 01–04 완료, 05 오늘, §3 문구 | — | 로드맵 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | 진입부·`init/main.c`·`lib/` 강조, 오늘 파일 4개, 흐름 화살표 | — | 구조도 |
| 05 | 04와 05의 경계 — EAX 한 개 | 배경 | 왼쪽 04(IDT·`int $0x80`·프레임·`iret`) / 오른쪽 05(이름·번호·반환값·errno·fd 관례·테스트 도구) / 가운데 EAX(들어갈 때 번호, 나올 때 결과) | include/unistd.h:133–144 · kernel/system_call.s:94–95 | 3열 도식 |
| 06 | 오늘의 구조도 — 두 개의 길 | 배경 | 사용자 프로그램 → 게스트 libc → `int $0x80` → `sys_call_table` → `sys_*` / 커널 이미지 안 `lib/lib.a` → `init()` 두 경로를 다른 색으로 | Makefile:28,54–61 · init/main.c:168 | 2경로 도식 |
| 07 | 먼저 사용자 프로그램 | 코드 | `lab/userprog/05-errno.c`(수업용 lab 추가 프로그램, 원본 src 아님) 전체, 기대 출력 `fd=-1 errno=2`(실측 아님) | (lab 제안) | 코드 패널 |
| 08 | 이 프로그램이 의존하는 것 | 배경 | `open`/`printf`/`perror`/`errno`/`O_RDONLY` — 선언 헤더(`unistd.h:223`, `errno.h:17`, `fcntl.h:8`)와 실체 위치(게스트 libc, 확인 전) 표 | include/unistd.h:223 · include/errno.h:17 · include/fcntl.h:8 | 표 |
| 09 | `unistd.h`의 두 얼굴 | 코드 | 58–185 `__LIBRARY__` 블록(번호·매크로) vs 187–251(누구나 보는 errno·프로토타입) + 13–15 fd 상수 | include/unistd.h:58-62 · 185-189 · 13-15 | 코드 2패널 |
| 10 | `errno.h` — 번호표 | 코드 | 17–24 코드 + 주석 4–15 원문 요약("minix와 같은 번호", "커널 반환은 스스로 부호를 맞춘다") + 오늘 쓰는 번호 표(1·2·9·13·22·24·38·99) | include/errno.h:17-24 | 코드+표 |
| 11 | errno는 어디 사는 변수인가 | 코드 | 선언 `errno.h:17`·`unistd.h:187` / 정의 `lib/errno.c:7` 한 줄. 사용자 프로그램은 게스트 libc의 errno(확인 전), 프로세스마다 자기 데이터 영역에 하나. 0.11에는 스레드 없음 | lib/errno.c:7 · include/errno.h:17 · include/unistd.h:187 | 코드+선언/정의 도식 |
| 12 | `__NR_open = 5` — 번호 = 표의 칸 | 코드 | `unistd.h:60–66`과 `sys.h:74–75` 병치, 72개 = `nr_system_calls = 72` | include/unistd.h:60-66 · include/linux/sys.h:74-78 | 코드 2패널+칸 도식 |
| 13 | `_syscall0`·`_syscall1` | 코드 | 133–144 / 146–157: 차이는 `"b"` 제약 하나, 공통 꼬리 140–143 | include/unistd.h:133-144 · 146-157 | 코드 2패널 |
| 14 | `_syscall2`·`_syscall3` — 최대 3개 | 코드 | 159–170 / 172–183: `"c"`, `"d"` 추가. 4개 이상 매크로 없음 → 0.11 시스템 콜 인자 최대 3개 | include/unistd.h:159-170 · 172-183 | 코드 2패널+레지스터 표 |
| 15 | `lib/`의 9개 래퍼 파일 | 코드 | 파일별 방식 표(write/close/dup/setsid/execve/wait/open/_exit/errno), `ctype.c`/`string.c`/`malloc.c`는 시스템 콜 아님 | lib/close.c:7-10 · lib/wait.c:11-16 | 표+코드 |
| 16 | 비교 ①: C 코드가 `int $0x80`에 닿는 4가지 | 비교 | ① `_syscallN` ② 손 래퍼 ③ `static inline` ④ 직접 `int $0x80` × 위치/errno 변환/인자 처리/사용자 | lib/*.c · init/main.c:23–26 | 비교표 |
| 17 | `open()`은 왜 매크로가 아닌가 | 코드 | 가변 인자 프로토타입, 16 `va_start`, 20 `va_arg` 세 번째 값을 항상 EDX에, 21–24 같은 규약 | lib/open.c:11-25 | 코드 |
| 18 | `_exit()` — 돌아오지 않는 호출 | 코드 | `"=a"` 출력·errno 처리 없음, `volatile void`, `main.c:208` "NOTE! _exit, not exit()", src/lib에 `exit()` 없음 | lib/_exit.c:10-13 · init/main.c:206-209 | 코드 2패널 |
| 19 | `_syscall1(int,close,int,fd)` 손으로 전개 | 코드 | 전개된 C 전체, EAX=6, EBX=fd — 이후 모든 래퍼의 틀 | lib/close.c:7-10 | 코드+전개 패널 |
| 20 | 커널 쪽 한 장 요약 (04 재사용) | 배경 | `int $0x80` → `_system_call`(80–94) → `sys_call_table[eax]` → `pushl %eax`(95) → `popl %eax`(121) → `iret`. 새로 볼 점: EAX의 **부호 있는** 값 | kernel/system_call.s:94-95 | 흐름도(04 축소) |
| 21 | 상태 변화도: `open("/nonexist")` 실패 1회 | 상태도 | 3레인, 원인 줄(`lib/open.c:17`, `fs/open.c:145–147,156,157,158–159`, `namei.c:364`, `system_call.s:95,121`, `lib/open.c:23`), 유지 조건 2개 | lib/open.c · fs/open.c · fs/namei.c · kernel/system_call.s | 상태도 |
| 22 | `sys_open`의 실패 경로 | 코드 | 144 umask, 145–149 빈 fd(`NR_OPEN`=20 초과 `-EINVAL`), 151–155 `file_table`(`NR_FILE`=64 초과 `-EINVAL`), 156 예약, 157–161 되돌리고 `return i` | fs/open.c:144-149 · 150-161 | 코드 2패널 |
| 23 | `-ENOENT`가 만들어지는 곳 | 코드 | 350–351 상위 경로 실패, 360–364 항목 없음+`O_CREAT` 없음. "/nonexist"는 360–364(코드 추론, 시연 A 확인). 내부는 14회차 | fs/namei.c:350-365 | 코드 |
| 24 | 커널은 errno를 모른다 | 배경 | `grep -rn 'errno *=' src/` 결과: `lib/open.c:23`과 `unistd.h` 4곳뿐(호스트 셸 실측). 커널은 `return -EXXX`만. 직접 `int $0x80`은 errno 불변 | include/unistd.h:142 · lib/open.c:23 | 호스트 셸 출력 패널 |
| 25 | errno 규약의 함정 3가지 | 배경 | ① 성공 시 errno 불변 ② 다른 호출이 덮어씀 → 즉시 복사 ③ 정상 음수 반환이 오류로 오인(`sys_sgetmask`, 코드 추론, 12회차) | include/unistd.h:140-143 · kernel/signal.c:15-18 | 카드 3장 |
| 26 | fd 0/1/2는 누가 만드는가 | 상태도 | `unistd.h:13–15`는 약속, 실제는 `init/main.c:173–175`. 가장 낮은 빈 번호 규칙(`open.c:145–147`, `fcntl.c:24–28`). 보조 상태도 `{}`→`{0}`→`{0,1}`→`{0,1,2}`, 셸 자식에서 195–199 반복 | init/main.c:172-175 · fs/fcntl.c:24-30 | 코드+보조 상태도 |
| 27 | `init()`이 쓰는 호출 = `lib/`의 래퍼 목록 | 코드 | init 호출 목록 표(인라인 vs lib), `lib/Makefile:2` 주석, `Makefile:54–61` 링크 | src/lib/Makefile:27-31 · src/Makefile:54-61 | 표+코드 2패널 |
| 28 | 비교 ②: 시스템 콜 결과의 모든 형태 | 비교 | (a)–(e) × 래퍼 반환/errno/예 | kernel/sys.c:223 · namei.c:509 · file_dev.c:45 · system_call.s:72–74 · lib/_exit.c | 비교표 |
| 29 | perror 스타일 오류 처리 | 코드 | `if ((fd = open(...)) < 0) { perror("open"); _exit(1); }`, stderr=fd 2(26장), 게스트 libc `perror` 문구는 실행 전 | (lab 관례) | 코드 패널 |
| 30 | 비교 ③: `sys_call_table` 72개 범주 (1) | 비교 | 초기화 1 · 생명주기 6 · 파일·fd 27 · ID·권한 11, 다룰 회차 | include/linux/sys.h:74-86 | 범주표 |
| 31 | 비교 ④: 72개 범주 (2)와 `-ENOSYS` 스텁 13개 | 비교 | 그룹·세션 3 · 시그널 6 · 시간 3 · 스케줄링 1 · 정보 1 · 스텁 13, 17 `break` 스텁 vs 45 `brk` 구현, `ustat`만 `fs/open.c` | kernel/sys.c:41-44 · fs/open.c:19-22 | 범주표+코드 |
| 32 | 비교 ⑤: 두 개의 라이브러리 | 비교 | `src/lib/lib.a`(커널 이미지, init 전용, 래퍼 9) vs 게스트 libc(`lab/hdc-0.11.img`, 이미지 문자열 흔적만) — 단정 금지 | lib/Makefile:2 | 비교표 |
| 33 | 수업용 사용자 프로그램 규칙 (제안) | 배경 | `lab/userprog/NN-<주제>.c`, 첫 줄 주석, 출력 첫 줄 이름, 실패 시 perror+`_exit(1)`, 캡처 경로 | — | 규칙 카드 |
| 34 | 빌드·실행 워크플로 | 배경 | 기본안 게스트 gcc, `-snapshot` 주의, 대체안 1(호스트 → 이미지 사본, ZMAGIC), 대체안 2(사전 캡처) | fs/exec.c:299-302 | 흐름도+코드 |
| 35 | 시연 환경 | 시연 | `scripts/debug.sh`, `lab/System.map` 심볼(호스트 셸 실측: `_` 접두 없음), lab `nr_system_calls = 74` | — | 호스트 셸 출력 패널 |
| 36 | 시연 A: `open("/nonexist")` → -2 → errno 2 | 시연 | 절차·중단점(`sys_open`, `open_namei`)·관찰 포인트 | fs/open.c · fs/namei.c | GDB 절차 패널 |
| 37 | 캡처 A: 커널 반환값과 사용자 errno | 캡처 | GDB `Value returned … -2` + 콘솔 `fd=-1 errno=2` 나란히, -2 ↔ 2 화살표. 캡처 없음 → 예상 출력(실측 아님) | — | 예상 출력 2패널 |
| 38 | 시연 B: 없는 시스템 콜 두 종류 | 시연 | `05-enosys.c` 소스, `break sys_rename`·`bad_sys_call`, lab 경계 74 | kernel/sys.c:41–44 · system_call.s:72–74 | 코드 패널 |
| 39 | 캡처 B: `-ENOSYS`와 `bad_sys_call` | 캡처 | 콘솔 -38 / -1 + GDB 정지. 예상 출력(실측 아님) | — | 예상 출력 2패널 |
| 40 | 시연 C: 부팅 중 fd 0/1/2 생성 | 시연 | `break sys_open`·`sys_dup` → `finish` 0·1·2, pid 1 확인 | init/main.c:173–175 | GDB 절차 패널 |
| 41 | 캡처 C: init의 0 → 1 → 2 | 캡처 | `finish` 3회 반환값. 예상 출력(실측 아님) | — | 예상 출력 패널 |
| 42 | 관찰 vs 추론 | 시연 | 화면에서 본 것 vs 코드로 아는 것 | — | 2열 |
| 43 | 질문의 답 | 정답 | `open()` → EAX=5 → `int $0x80` → `sys_open` → `open_namei` `-ENOENT` → EAX=-2 → 래퍼 `errno=2; return -1` → `perror`. "바꾸는 것도 errno를 만드는 것도 래퍼" | lib/open.c:17-24 · fs/namei.c:364 | 흐름도 2행 |
| 44 | 흔한 오해 바로잡기 | 정리 | 커널이 errno 설정? / src/lib = 0.11의 libc? / 표 칸 = 구현? / 범위 밖 = ENOSYS? | §8 | 카드 4장 |
| 45 | 현대 커널과의 차이 (1장) | 정리 | 같은 규약(커널 `-errno`, libc가 errno), 차이: 스레드별 errno, `-4095..-1`만 오류, 인자 6개. 비교는 19회차 | — | 표 |
| 46 | 이해 확인 질문 | 확인 | §6 4문항 + 정답 | fs/open.c:196–197 · kernel/sys.c:41–44 · fs/fcntl.c:24–28,44 · system_call.s:72–74,81–82 | 문항 4칸 |
| 47 | 정리와 다음 회차 | 정리 | 정리 4줄, 06 예고("`pause()`·`read()`에서 기다리는 프로세스는 커널 안에서 무엇을 하나 — `sleep_on`/`schedule`"), `lab/userprog/` 규칙 계속 | — | 카드 3장 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치
- 파트 B «실행의 길» (04–07), 오늘 05.
- 오늘 한 줄 문구: "커널 진입 위에 얹힌 사용자 API — 래퍼 함수·번호·반환값·errno 규약을 연다"
- 연결 문구: "04 → 05  04: int $0x80 진입과 iret 복귀를 봤다 → 05: 그 EAX 한 칸에 누가 번호를 싣고, 돌아온 음수를 누가 errno로 바꾸는가" / "05 → 06  05: 시스템 콜은 결과를 들고 돌아온다 → 06: 돌아오지 못하고 기다리는 프로세스(pause·read)는 커널 안에서 무엇을 하는가 — sleep_on/schedule" / "05 → 07·10·11·12·15·16·18  오늘의 사용자 프로그램 방식이 시스템 프로그래밍 축 전체의 출발점"
- 완료 01–04, 이후 06–20.

### 슬라이드 04 커널 구조도 — 오늘 범위
- 하이라이트: 진입(`system_call.s`·`sys_call_table`), `init/main.c`, `lib/`.
- 오늘 파일 행: `include/unistd.h`(_syscallN·__NR_*), `include/errno.h`(오류 번호표), `lib/open.c`(손으로 쓴 래퍼), `fs/open.c`(sys_open 실패 경로).
- 흐름(ORANGE): `open() → EAX=5 → int 0x80 → sys_open → -ENOENT → errno=2`, 위쪽 `↑ EAX=-2 → 래퍼가 errno로`.
- 사용자 공간 문구: "사용자 프로그램 05-errno · 게스트 libc · init(lib/lib.a)".
- 누적 강조: 01–04의 boot/·init·진입부(프레임 공통 문구로 표기).

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 05 | 04/05 경계 3열 | 도식 | 04 / EAX / 05 | 신규 |
| 06 | 두 개의 길 | 경로 도식 | 사용자 경로(TEAL) vs init 경로(MUTED 외곽) | 04 구조도 변형 |
| 12 | 번호 = 칸 | 칸 도식 | [3] read [4] write [5] open [6] close, 5 강조 | 04 슬라이드 18 변형 |
| 16 | 진입 4가지 비교표 | 표 | 4행 × 4축 | 신규 |
| 20 | 왕복 축소 흐름도 | 흐름 | 6노드 | 04 슬라이드 43 축소 |
| 21 | open 실패 상태도 | 상태 다이어그램 | 6상태 + 전환 표 | 신규(필수) |
| 26 | fd 테이블 상태도 | 상태 다이어그램 | 4상태 | 신규 |
| 28 | 결과 형태 비교표 | 표 | 5행 | 신규 |
| 30–31 | 72개 범주표 | 표 | 10범주 합계 72 | 신규 |
| 32 | 두 라이브러리 비교 | 표 | 6축 | 신규 |
| 43 | 답 흐름도 | 흐름 2행 | 10노드 | 21 변형 |

## 5. 캡처 목록 (강사 시연)

공통: `scripts/debug.sh`(QEMU i386, `-S -gdb tcp:127.0.0.1:1234`), GDB `file lab/tools/system`(경로는 lab 빌드 확인) → `target remote :1234`. 심볼은 `lab/System.map` 기준(`sys_open`, `open_namei`, `bad_sys_call`, `sys_dup`, `sys_rename`, `errno` — `_` 접두 없음, 호스트에서 확인). 인용 줄 번호는 src/ 기준. 사용자 프로그램은 수업용 lab 추가 프로그램(원본 src 아님). 현재 `materials/05-libc-errno/captures/`에 캡처가 없으므로 캡처 슬라이드는 "예상 출력 — 실측 아님" 패널로 둔다.

| 시연 | 캡처 파일(materials/05-libc-errno/captures/) | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 01-a-open-enoent-gdb.png | `./05-errno` → Enter 대기 중 GDB Ctrl-C, `break sys_open`, `continue`, Enter → `finish`; `break open_namei` → `finish` | `Value returned` -2 | 사전 캡처(없으면 예상 출력 패널) |
| A | 02-a-open-enoent-console.png | (같은 실행) | 콘솔 `fd=-1 errno=2` + perror 문구 | 동일 |
| B | 03-b-enosys-console.png | `./05-enosys`, `break sys_rename`, `break bad_sys_call` | -38 / -1, 두 중단점 각 1회 | GDB `set $eax=38`(리허설 필수) |
| C | 04-c-init-fd012-gdb.png | `debug.sh` 정지 기동, `break sys_open`, `break sys_dup`, `continue`/`finish` | 0, 1, 2 | 사전 캡처 |

## 6. 이해 확인 질문과 정답 (슬라이드 46)

1. **Q.** `close(99)`의 커널 반환값과 사용자가 보는 반환값·errno는? **A.** `sys_close`는 `fd >= NR_OPEN`(20)이면 `-EINVAL`(-22)(`fs/open.c:196–197`). `_syscall1` 래퍼(`lib/close.c:10`, `unistd.h:153–156`)가 `errno = 22; return -1`. POSIX의 `EBADF`가 아니다.
2. **Q.** 직접 `int $0x80`으로 eax=38을 실행하면 errno는 바뀌는가? **A.** 아니다. `sys_rename`(`kernel/sys.c:41–44`)은 -38을 EAX로 돌려줄 뿐, errno에 쓰는 것은 래퍼의 `errno = -__res`(`unistd.h:142` 등)뿐이다.
3. **Q.** `init()`의 두 `dup(0)`이 1과 2를 돌려준다고 확신하는 근거는? **A.** 그 시점 `filp[]`는 0만 차 있고 `dupfd`가 `arg=0`부터 첫 빈 칸을 고른다(`fs/fcntl.c:44`, `24–28`). `sys_open`도 같은 규칙(`fs/open.c:145–147`)이라 첫 open이 0(`init/main.c:173–175`).
4. **Q.** `sys_rename`이 표에 있는데 왜 "0.11에는 rename이 없다"인가? 번호 200은 무엇이 다른가? **A.** `sys_rename`은 `return -ENOSYS;`뿐인 스텁 → 표 안 번호라 `call _sys_call_table`까지 가서 -38. 200은 `cmpl $nr_system_calls-1,%eax; ja bad_sys_call`(`system_call.s:81–82`)에서 걸려 -1(72–74) → errno=1(EPERM으로 보임).

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 슬라이드 |
|---|---|---|
| 래퍼(wrapper) 함수 | 번호·인자를 레지스터에 싣고 `int $0x80` 후 결과를 C 반환값·errno로 바꾸는 사용자 공간 함수 | 05 |
| `__LIBRARY__` | `unistd.h`의 `__NR_*`·`_syscallN`을 보이게 하는 스위치(58) | 09 |
| `_syscallN` | 인자 N개(0~3) 래퍼를 생성하는 매크로 | 13 |
| errno | 마지막으로 실패한 호출의 오류 번호, 사용자 공간 전역 변수. 성공 시 불변 | 07 |
| `-EXXX` 반환 규약 | 커널이 실패를 음수 오류 번호로 돌려주는 약속(`errno.h:11–12`) | 10 |
| `-ENOSYS` 스텁 | 표 칸은 있으나 38만 반환하는 함수, 0.11에 13개 | 31 |
| `bad_sys_call` | 표 범위 밖 번호에 -1을 돌려주는 진입 코드 | 28 |
| 표준 fd 0/1/2 | `init()`가 만들고 fork로 물려주는 관례 | 26 |
| perror 스타일 | 실패 직후 errno를 메시지로 stderr에 쓰는 습관 | 29 |
| `lab/userprog/` (제안) | 수업용 사용자 테스트 프로그램 디렉터리 | 33 |

## 8. 흔한 오해 / 말하지 말아야 할 것 (원천 전문 계승)

- "커널이 errno를 설정한다" 금지 — 커널은 `-EXXX`만, errno는 사용자 공간 래퍼가 쓴다.
- `src/lib/`를 "0.11의 libc"라 부르지 않는다 — 커널 이미지에 링크되어 `init()`이 쓰는 최소 라이브러리. 게스트 libc의 정체는 이미지 문자열 수준만 확인, 단정 금지.
- 13개 스텁을 "지원한다"고 말하지 않는다. `ustat`은 `fs/open.c`에 있어 빠지기 쉽다.
- 0.11 오류 번호를 POSIX와 같다고 가정하지 않는다: fd 테이블 가득 → `-EINVAL`(`open.c:148–149`), `file_table` 가득 → `-EINVAL`(154–155, `ENFILE`은 정의만), 잘못된 fd `close` → `-EINVAL`(196–200).
- 범위 밖 번호 = "ENOSYS"가 아니다 — `bad_sys_call`은 -1(errno 1=EPERM처럼 보임).
- 시스템 콜 인자 4개 이상 불가 — `_syscall3`까지.
- `_system_call`·IDT·`iret` 세부 재해설 금지(04). `open_namei` 내부(14), fd 공유·`dup2`(15), `setsid`(18), fork 인라인 상세(07)는 예고만.
- "스레드별 errno"·`__errno_location`을 0.11 설명에 섞지 않는다(현대 차이는 45장 1장만).
- lab 커널은 `__NR_iam`(72)·`__NR_whoami`(73) 추가 수정본(`nr_system_calls = 74`). 슬라이드의 72는 src 기준.
- 게스트 gcc 실행, 게스트 libc `perror` 문구, 사용자 프로그램 빌드 성공은 모두 실행 확인 전. 기대 출력을 관찰처럼 쓰지 않는다.

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–06 | 7 | 핵심 질문, 로드맵·구조도, 04와의 경계, 두 개의 길 |
| 07–12 | 14 | 사용자 프로그램 먼저, 헤더 3종, errno 변수, `__NR_open` |
| 13–20 | 22 | `_syscall0~3`, `lib/` 9개 파일, 비교 ①, `open.c`·`_exit.c`, close 전개, 커널 쪽 요약 |
| 21–25 | 16 | 상태 변화도, `sys_open`/`open_namei` 실패 경로, 커널은 errno를 모른다, 함정 3가지 |
| 26–29 | 12 | fd 0/1/2, `init()`과 `lib/`, 비교 ②, perror 스타일 |
| 30–32 | 10 | 72개 범주 표, 스텁 13개, 두 라이브러리 |
| 33–34 | 6 | `lab/userprog/` 규칙, 빌드·실행 워크플로 |
| 35–42 | 24 | 강사 시연 A/B/C + 캡처, 관찰 vs 추론 |
| 43–47 | 9 | 질문의 답, 오해, 현대 커널 1장, 이해 확인, 정리·06 예고 |

## 10. 기존 계획 대비 변경·증가

40장 → 47장(+7). 원천 40행 모두 계승.

| 구 번호 | 신규 번호 | 비고 |
|---|---|---|
| 01 | 01 | 표지 |
| 02 | 03 | "20회차 지도" → 로드맵(시스템 프로그래밍 축 연결은 §3 문구로) |
| (신규) | 02, 04 | 표준 앞부분(00-common §2) |
| 03, 04 | 05, 06 | +2 |
| 05–10 | 07–12 | +2 |
| 11 | 13–14 | 분할: `_syscall0/1` / `_syscall2/3` — 51줄 매크로 4개가 한 화면에 안 들어감(00-common §5) |
| 12–21 | 15–24 | +3 |
| 22 | 25 | 유형 `정리` → `배경`(본문 중간 개념 설명이므로 미니 지도 단계 정합) |
| 23–36 | 26–39 | +3 |
| 37 | 40 | 시연 C |
| (신규) | 41 | 캡처 C — 원천에 시연 C의 캡처 장이 빠져 있어 보강 |
| (신규) | 42 | 관찰 vs 추론(00-common §7) |
| 38 | 43 | 질문의 답 |
| (신규) | 44 | 흔한 오해 바로잡기(원천 "주의" 절을 슬라이드화) |
| 39 | 45–46 | 분할: 현대 커널 1장 / 이해 확인(4문항+정답 밀도) |
| 40 | 47 | 정리와 다음 회차 |

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- 게스트 gcc 실행 여부, `%ld`·인라인 asm 문법 통과 여부(gcc 1.40 계열) — 안 되면 `%d`·`int`로 낮추거나 호스트 크로스 빌드(ZMAGIC a.out).
- `scripts/run.sh`가 `-snapshot`이므로 `lab/userprog/` 소스·바이너리를 이미지 사본에 넣는 방법 결정.
- `lab/System.map` 심볼 확인 완료(호스트, 2026-11-18): `sys_open`, `open_namei`, `bad_sys_call`(t), `sys_dup`, `sys_rename`, `sys_call_table`, `errno`(B) — `_` 접두 없음.
- `lab/kernel/system_call.s:61` `nr_system_calls = 74` 확인 완료 → 시연 B의 범위 밖 번호는 200(72·73 사용 금지).
- 게스트 libc `perror` 메시지 문구("No such file or directory" 예상) — 실행 후 확인.
- 캡처 보관처 `materials/05-libc-errno/captures/` 생성 후 §5 파일명으로 저장하면 캡처 슬라이드(37·39·41)를 이미지로 교체.

# 12회차 상세 슬라이드 제작 계획 — 시그널

- 기준: materials/course-plan.md `# 12. 시그널` 절 · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/12-signal.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 `scripts/make_12_signal.py` · 검사 `scripts/check_deck.py scripts/make_12_signal.py`
- 장수: 원천 42장 → 상세 설계 46장 → **현재 47장** (EINTR 재시도 정책 +1)
- 현재 보강: [00-additions.md](00-additions.md) §1–3의 12회차. 아래 세부 목록·그림은 보강 전 번호이며 현재 번호와 120분 운영안은 보강 사양을 따른다.
- 로드맵 위치: 파트 D «프로그램의 일생» · 12/20 (완료 01–11)
- 재사용: 옛 10회차(종료·대기·시그널) `scripts/make_10_exit_signal.py`·`materials/slide-plans/10-exit-signal.md`의 시그널 부분(비트 그림, 검사 시점, ret_from_sys_call, 처분, 스택 그림, 생애 상태도, SIGKILL)을 읽어 재구성했다. 옛 파일은 수정하지 않았다(11회차 담당도 읽는다).

## 1. 회차 개요

**핵심 질문** (원문, 슬라이드 01·02·42): 핸들러는 누가, 어느 스택에서, 언제 호출하는가?

**학습 목표** (원천 절 계승)

1. `signal()`/`sigaction()`/`kill()`/`alarm()`/`pause()`/`sgetmask()`/`ssetmask()`가 각각 어떤 `sys_*`로 가서 `task_struct`의 어느 필드(`signal`, `sigaction[32]`, `blocked`, `alarm`)를 바꾸는지 짝지어 말한다.
2. 0.11 시그널이 32비트 비트맵 하나이며 "보내는 쪽은 비트만 켜고, 받는 쪽은 커널에서 사용자 모드로 돌아가는 순간(`ret_from_sys_call`)에만 한 개씩 처리한다"는 두 단계 구조임을 소스로 보인다.
3. `do_signal()`이 커널 스택의 iret 프레임(EIP·ESP)을 고쳐 쓰고 사용자 스택에 `sa_restorer`·`signr`·저장 레지스터를 쌓아, 핸들러가 사용자 모드에서 사용자 스택 위로 시작되고 `sa_restorer`가 원래 EIP로 되돌리는 과정을 그림으로 그린다.
4. 처분, `sys_kill`의 `pid` 4갈래(원본 dangling else 포함), 마스크, fork/exec 상속, 인터럽트된 시스템 콜의 반환값을 범위 안에서 빠짐없이 비교하고, SIGKILL 특례가 있는 곳과 없는 곳을 말한다.
5. `alarm()`이 타이머가 아니라 `schedule()` 안의 비교로 SIGALRM을 켜는 경로를 GDB로 확인한다.

**읽을 소스 범위** (src 기준 — 원천 절 표 그대로 계승, 줄 번호 재확인 완료)

| 파일 | 줄 | 내용 |
|---|---|---|
| include/signal.h | 6–10, 12–34, 36–39, 41–46, 48–53, 55–66 | 타입·번호표·플래그·`SIG_DFL/IGN`·`struct sigaction`·선언만 있는 POSIX 함수 |
| include/unistd.h | 87, 89, 97, 108, 127–129, 153–156 | `__NR_alarm/pause/kill/signal/sigaction/sgetmask/ssetmask`, errno 규칙 |
| include/linux/sched.h | 78–92 | `signal`(83), `sigaction[32]`(84), `blocked`(85), `alarm`(92) |
| kernel/system_call.s | 12–15, 17–31, 48–59, 95, 101–128, 189–197 | 주석·스택 배치·오프셋·`ret_from_sys_call`·타이머 합류 |
| kernel/signal.c | 15–26, 28–46, 48–61, 63–80, 82–119 | 마스크·복사·등록 2종·`do_signal` |
| kernel/exit.c | 35–44, 46–54, 60–81, 83–100, 184–193 | `send_sig`·`kill_session`·`sys_kill`·`tell_father`·`-EINTR` |
| lab/kernel/exit.c | 73–79 | 중괄호를 추가한 수정본 `sys_kill` (`build/source-changes.patch` `@@ -64,18`) |
| kernel/sched.c | 23–24, 111–120, 144–149, 167–186, 338–346 | `_BLOCKABLE`·alarm/깨우기·`sys_pause`·`interruptible_sleep_on`·`sys_alarm` |
| kernel/chr_drv/tty_io.c | 17–21, 111–138, 200–208, 239–255, 284–287, 298–301 | 마스크·`tty_intr`·잠자기·`-EINTR` |
| fs/pipe.c | 22, 48–52 | `sleep_on`, SIGPIPE |
| kernel/math/math_emulate.c | 34, 41 | SIGFPE |
| kernel/fork.c | 81, 86–87 | 상속·초기화 |
| fs/exec.c | 322–323 | 핸들러 리셋 |
| init/main.c | 148 | task 0 `for(;;) pause();` |

**상태 변화도·비교 범위**: 상태도 3장(26 스택 전후, 28 시그널 생애, 29 실행 문맥). 비교 7장(15 등록 2종, 16 처분 3값, 19 pid 4갈래, 20 송신 8곳, 32 필드 4×fork/exec, 34 잠자는 지점 6곳, 43 현대 비교). 처분(DFL/IGN/핸들러)과 마스크(blocked)는 같은 표에 넣지 않는다(16 vs 31).

## 2. 보강 전 상세 슬라이드 목록 (현재 번호는 보강 사양 §1)

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 12. 시그널 | 표지 | 핵심 질문, Linux 0.11 배지, 12/20 · 파트 D | — | 표준 표지 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 10단계 전부 강조 · 세 낱말에 답할 소스 미리 배치(do_signal:104 / 사용자 스택 105–117 / ret_from_sys_call 101–120) | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | §3 명세 | — | 20회차 7파트 로드맵 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | proc·entry TEAL, 오늘 파일 4개, ORANGE 흐름 | — | 구조도 |
| 05 | 11회차 복습: SIGCHLD는 비트였다 | 배경 | `tell_father`의 `1<<(SIGCHLD-1)`, `schedule` 깨움, waitpid `-EINTR` → "그 비트에 함수를 걸면?" | kernel/exit.c:83–95, 184–193 · sched.c:117–119 | 코드 2패널 |
| 06 | 0.11의 시그널: 플래그 32개 | 배경 | 32칸 비트 그림(번호 n = 비트 n−1, 이름 1–22), 큐 없음·데이터 없음, signal.h:36 주석 원문 | sched.h:83 · signal.h:12–34, 36 | 비트맵 그림 |
| 07 | 사용자 예제 1: 핸들러와 pause | 코드 | `sig1.c`(수업용): 핸들러+pause 2회 → got/back, 두 번째 SIGINT는 ONESHOT 때문에 종료 | signal.c:56, 102–103 | C 코드 패널 |
| 08 | 사용자 예제 2: alarm + pause = sleep | 코드 | `sig2.c`, 핸들러 없으면 종료, sleep 시스템 콜 없음 | sched.c:338–346 · signal.c:96–100 | C 코드 패널 |
| 09 | 사용자 예제 3: kill과 waitpid | 코드 | `sig3.c` 기대 `4000`(SIGTERM → do_exit(0x4000)), 해석은 11회차 | signal.c:100 | C 코드 패널 |
| 10 | 사용자 예제 4: SIGCHLD 핸들러 | 코드 | `sig4.c` 재등록 + WNOHANG 루프, SIGCHLD DFL=무시, 자동 수거 없음 | signal.c:97–98 | C 코드 패널 |
| 11 | 사용자 API → 시스템 콜 지도 | 코드 | 표 7행(libc / __NR / sys_* / 필드 / 소스), sigprocmask 등은 선언만, 게스트 libc 심볼 4개 | unistd.h:87–129 · signal.h:55–66 | 표 |
| 12 | task_struct의 시그널 필드와 오프셋 | 코드 | sched.h 78–92 + system_call.s 48–59, 오프셋 막대(signal 12, sigaction 16, blocked 528=33*16), 20회차 경고 | sched.h:78–92 · system_call.s:48–59 | 코드 2패널 + 오프셋 막대 |
| 13 | 등록 1: sys_signal | 코드 | 범위·SIGKILL 거부(-1 → errno 1), ONESHOT|NOMASK 고정, restorer 3번째 인자, 이전 핸들러 반환 | signal.c:48–61 · unistd.h:153–156 | 코드+해설 |
| 14 | 등록 2: sys_sigaction | 코드 | tmp 보관 → get_new 16바이트 → save_old → sa_mask 조정(75–78) | signal.c:63–80, 40–46 | 코드 2패널 |
| 15 | 비교: signal vs sigaction | 비교 | 축 7개: flags·mask·restorer·반환·SIGKILL·SIGSTOP·프레임(7/8워드) | signal.c:48–80, 105 | 비교표 |
| 16 | 비교: 처분 (sa_handler 값 전부) | 비교 | DFL/IGN/함수 × 동작·SIGCHLD·SIGKILL/SIGSTOP·설정 경로 | signal.h:45–46 · signal.c:93–118 · exec.c:322–323 | 비교표 |
| 17 | 보내는 쪽: send_sig와 sys_kill | 코드 | send_sig 범위·권한(kill(pid,0)=-EINVAL), sys_kill 앞 두 갈래, ESRCH 없음, 깨우기는 schedule | exit.c:35–44, 60–72 · sched.c:117–119 | 코드 2패널 |
| 18 | sys_kill 원본의 dangling else — src vs lab | 코드 | src 73–79 / lab 73–79 / 컴파일러가 묶는 실제 구조(재들여쓰기). else가 안쪽 `if (err = send_sig…)`에 붙어 pid<-1 갈래가 사라짐. lab은 `{ }` 2개 + 대입식 괄호 | exit.c:73–79 · lab/kernel/exit.c:73–79 · build/source-changes.patch | 3패널 대조 |
| 19 | 비교: sys_kill pid 인자 (4갈래 전부) | 비교 | pid / 의도 / src 실제 / lab 실제 / 반환. -1: src는 빈 슬롯 -EINVAL 누적 → 첫 성공 1개 → 그 아래 pgrp==1만; lab은 전부(자기 포함)지만 `*p` 검사 없어 -EINVAL 반환. <-1: src는 아무것도 안 보내고 0 | exit.c:60–81 · lab 73–79 | 비교표 |
| 20 | 비교: 비트를 켜는 코드 전부 | 비교 | `grep -rn "signal \|="` 8줄: send_sig·kill_session·tell_father·schedule·tty_intr·write_pipe·math_emulate·math_error. CPU 예외는 die() | exit.c:40, 52, 93 · sched.c:114 · tty_io.c:119 · pipe.c:49 · math_emulate.c:34, 41 | 비교표 |
| 21 | 받는 쪽: 언제 검사하는가 | 코드 | 주석 원문 12–15, 세 조건(task[0]·CS 0x0f·SS 0x17), 타이머 197 합류 | system_call.s:12–15, 101–108, 189–197 | 코드 2패널 + 주석 패널 |
| 22 | 코드: ret_from_sys_call 시그널 선택 | 코드 | signal & ~blocked → bsfl → btrl → incl → call _do_signal, 한 번에 하나 | system_call.s:109–120 | 코드 + 5단 흐름 |
| 23 | do_signal의 인자는 커널 스택 그 자체 | 코드 | 13 매개변수 ↔ 12슬롯 + signr, eip·esp 슬롯 강조, eax=반환값 | signal.c:82–85 · system_call.s:17–31, 95, 118 | 슬롯 그림 |
| 24 | 코드: do_signal 처분 결정 | 코드 | IGN return, DFL(SIGCHLD return / do_exit(1<<(signr-1))), ONESHOT은 핸들러 전에 NULL | signal.c:93–103 | 코드+해설 |
| 25 | 코드: do_signal 프레임 구성 | 코드 | eip=handler, longs 7/8, esp-=, verify_area, put_fs_long 순서, blocked|=sa_mask, ebx 등 미저장(추론) | signal.c:104–118 | 코드+해설 |
| 26 | 그림: 핸들러 호출 전후 사용자 스택 | 상태도 | 전: ESP=E / 후: E−4 old_eip … E−32 sa_restorer(8워드), 7워드면 blocked 없음·E−28; 커널 스택 EIP·OLDESP | signal.c:104–118 | 스택 2컷 |
| 27 | sa_restorer: 두 번째 복귀는 사용자 몫 | 코드 | restorer가 할 일(추정 의사 코드), src/lib에 없음, ___sig_restore/___masksig_restore 이름만 확인, sigreturn 없음 | signal.c:109–117 | 추정 패널(MUTED) |
| 28 | 상태 변화도: 시그널 한 개의 생애 | 상태도 | 없음 → pending → 처리 중 → 핸들러 → 복귀, 보류(blocked·커널 모드), IGN 소멸·DFL 분기, 전환표(원인·변경 데이터) | exit.c:40 · system_call.s:109–117 · signal.c:93–118 | 상태도 + 전환표 |
| 29 | 상태 변화도: 핸들러 동안의 실행 문맥 | 상태도 | 사용자 X → 커널 → 핸들러(CPL3, E−28) → restorer → X, EIP/ESP/blocked 변화표, "아무도 call하지 않는다" | system_call.s:80–128 · signal.c:104–118 | 04회차 양식 상태도 |
| 30 | SIGKILL 특례 — 있는 곳과 없는 곳 | 코드 | 있는 곳: 52·68·24·_BLOCKABLE(sched 117). 없는 곳: ret_from_sys_call 110–112, do_signal 118 → sa_mask로 보류 가능(코드 추론). SIGSTOP 비대칭 | sched.c:23–24, 117 · signal.c:24, 52, 68, 118 · system_call.s:109–112 | 2열 코드 |
| 31 | 마스크: sgetmask/ssetmask와 blocked | 코드 | blocked 변경 지점 3곳, sigprocmask 없음, 사용자 예제 한 줄 | signal.c:15–26, 118 · signal.h:41–43 | 코드 + 예제 패널 |
| 32 | 비교: fork·exec와 시그널 상태 | 비교 | 필드 4개 × fork/exec, exec가 SIG_IGN도 DFL로 | fork.c:81, 86–87 · exec.c:322–323 | 비교표 + 코드 2패널 |
| 33 | alarm 경로: 타이머가 아니라 schedule | 코드 | sys_alarm 계산·반환, schedule 113–119, task 0 pause, tty VTIME 참조 | sched.c:338–346, 111–120 · main.c:148 · tty_io.c:239–246 | 코드 2패널 |
| 34 | 비교: 인터럽트된 시스템 콜 (잠자는 지점 6곳) | 비교 | waitpid/pause/tty_read/tty_write/read_pipe/write_pipe × 잠자는 법·깨나·반환, SA_RESTART 없음, tty_read는 blocked 무시(추론) | exit.c:187–192 · sched.c:144–149 · tty_io.c:122–138, 249–255, 284–287, 298–301 · pipe.c:22, 52 | 비교표 |
| 35 | 예고·참조: SIGPIPE, Ctrl-C, SIGHUP | 배경 | 3카드: 16·17/18·11/18회차로 넘김, kill_pg 없음 | pipe.c:48–50 · tty_io.c:111–120, 200–208 · exit.c:46–54 | 카드 3장 |
| 36 | 시연 A 계획: kill → do_signal → 사용자 스택 프레임 | 시연 | GDB 명령 전체 + 기대(코드 추론): signal=0x2, signr=2, sa_flags=0xC0000000, esp −28, x/7wx 순서 | exit.c:60 · signal.c:82–118 | 명령 패널 |
| 37 | 시연 A 캡처 | 캡처 | 예상 출력(실측 아님) 2패널 — 주소는 `<…>`로 비움 | — | captures/01-kill-signal-bit.png · 02-do-signal-frame.png |
| 38 | 시연 B: alarm이 SIGALRM이 되는 순간 (계획+캡처) | 캡처 | 명령 패널 + 예상 출력: alarm=J+200, 비트 0x2000 켜질 때 jiffies>alarm, signr=14 | sched.c:114, 338–346 | captures/03-alarm-schedule.png |
| 39 | 시연 C 계획: -EINTR과 기본 처분 | 시연 | `eintr.c`, `b exit.c:191`(lab; src 192), 보조 kill -9 → do_exit | exit.c:189–192 · signal.c:96–100 | 코드·명령 패널 |
| 40 | 시연 C 캡처 | 캡처 | 예상 출력: r=-1 errno=4 / do_exit(code=256) | — | captures/04-waitpid-eintr.png · 05-sigkill-do-exit.png |
| 41 | 관찰 vs 추론 — 오늘 시연의 경계 | 시연 | 관찰 8항목 / 추론 6항목(src dangling else는 lab에서 시연 불가) | — | 2열 카드 |
| 42 | 질문의 답: 누가, 어느 스택에서, 언제 | 정답 | 누가 = 아무도 call 안 함(iret 목적지 변경), 어느 스택 = 같은 사용자 스택 7~8워드 아래, 언제 = 사용자 복귀 직전·최소 번호 하나 | signal.c:104–117 · system_call.s:101–120 | 3카드 |
| 43 | 현대 커널과의 차이 (1장) | 배경 | 표 6행: 표현·복귀·재시작·스택·정지·마스크 (상세 19회차) | — | 표 |
| 44 | 흔한 오해 | 정리 | 6개(즉시 죽임 / IGN=막기 / 커널이 호출 / SIGKILL 절대 / pause -1 / SIGSTOP 정지) | exit.c:40 · signal.c:94–118 · sched.c:148 | 6칸 |
| 45 | 이해 확인 질문 | 확인 | §6 4문항, 정답 포함 | §6 | 4행 |
| 46 | 정리와 다음 회차 | 정리 | 정리 3줄, 0.11 특이점, 13회차 예고(버퍼 캐시) | — | 3카드 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트 D «프로그램의 일생» 세 번째(10 exec · 11 종료·대기 · **12 시그널**). 완료 01–11 TEAL, 12 ORANGE, 13–20 MUTED.
- 오늘 한 줄: "보내는 쪽은 비트 하나, 받는 쪽은 복귀 직전 — iret 목적지를 고쳐 쓰는 시그널"
- 앞 → 오늘: "11 → 12 tell_father 가 켠 SIGCHLD 비트(exit.c:93) → 그 비트에 사용자 함수를 걸면 누가 그 함수를 부르는가"
- 오늘 → 뒤: "12 → 13 프로세스 축 마무리 → I/O 축 시작: read() 가 디스크에 실제로 접근하는 때는 언제인가 (버퍼 캐시)"
- 보조 연결: 16 파이프(SIGPIPE) · 17 터미널(Ctrl-C → tty_intr) · 18 세션(SIGHUP · tty->pgrp)

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트: `proc`(kernel/), `entry`(system_call.s). 오늘 파일 행: kernel/exit.c(send_sig·sys_kill) → kernel/sched.c(alarm·깨우기) → kernel/system_call.s(ret_from_sys_call) → kernel/signal.c(do_signal).
- 흐름(ORANGE): `kill → send_sig(비트) → schedule 깨움 → ret_from_sys_call → do_signal → iret`, 위쪽 화살표 "↑ iret 목적지 = 핸들러".
- 사용자 공간 문구: `sig1.c — signal · kill · alarm · pause`.
- 누적 강조: 04(진입·복귀), 06(schedule), 11(exit.c) 영역은 이미 다룬 영역으로 언급.

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 06 | signal 비트맵 32칸 | 도형 32칸 2행 | 비트 번호·시그널 번호·이름, SIGINT/ALRM/CHLD ORANGE, SIGKILL TEAL, 23–32 흐림 | 옛 10회차 21장(수정: SIGKILL=0x100) |
| 12 | task_struct 오프셋 막대 | 도형 6칸 | state 0 / counter 4 / priority 8 / signal 12 / sigaction 16–527 / blocked 528 | 신규 |
| 18 | dangling else 3패널 | 코드 패널 3 | src 원문 / 재들여쓰기(ORANGE 캡션) / lab 원문(MUTED) | 신규 |
| 22 | 시그널 선택 5단 흐름 | flow | signal&~blocked → bsfl → btrl → incl → call | 옛 10회차 26장 |
| 23 | 커널 스택 13슬롯 | 도형 열 | signr + eax…ss, eip·esp 강조 | 04회차 스택 그림 |
| 26 | 사용자 스택 전후 | 도형 2컷 | E−4 … E−32 8칸, blocked 칸 점선(7워드 시 없음) | 옛 10회차 30장(8칸 예시를 signal()=7워드로 바로잡음) |
| 28 | 시그널 생애 상태도 | 도형 + 표 | 5상태·보류·IGN/DFL 분기·전환표 | 옛 10회차 31장 |
| 29 | 실행 문맥 상태도 | 도형 + 표 | 5상태(CPL·EIP·ESP)·화살표 4개·변화표 | 04회차 CPL 상태도 양식 |
| 15·16·19·20·32·34·43 | 비교표 | 표 | §2 각 행 | 옛 10회차 23·28장 일부 |

## 5. 캡처 목록 (강사 시연)

캡처 경로는 check_deck 규칙에 맞춰 `materials/12-signal/captures/` (course-plan 원문의 `12-signals`는 슬러그와 달라 이 경로로 통일). 현재 캡처 없음 → 37·38·40장은 "예상 출력 — 실측 아님" 패널.

| 시연 | 캡처 파일 | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 01-kill-signal-bit.png | `b sys_kill`, `finish`, `p/x task[N]->signal` | signal=0x2 | kill -9 경로, 사전 캡처 |
| A | 02-do-signal-frame.png | `b do_signal`, `b signal.c:118`(lab 동일), `x/7wx esp`, `x/8i <restorer>`, iret 뒤 `$eip` | signr=2, sa_flags=0xC0000000, 7워드 프레임, restorer 코드 | 사전 캡처 |
| B | 03-alarm-schedule.png | `b sys_alarm`, `b sched.c:114 if (*p)->pid==<P>`(lab 114), `b do_signal` | alarm=J+200, 비트 0x2000 시점 jiffies, signr=14 | `watch -l task[N]->signal`, 사전 캡처 |
| C | 04-waitpid-eintr.png | `b exit.c:191`(lab; src 192) | current->signal=0x2000, 콘솔 r=-1 errno=4 | 사전 캡처 |
| C | 05-sigkill-do-exit.png | `kill -9 <pid>`, `b do_signal`, `step` | sa_handler=0 → do_exit(256) | 최소 시연(컴파일러 불필요) |

각주 필수: lab/ 빌드 · QEMU i386 · GDB · 커널 수정 없음(사용자 예제는 수업용 추가 바이너리) · 캡처 날짜.

## 6. 이해 확인 질문과 정답 (슬라이드 45)

1. **Q.** `kill(pid, SIGINT)`가 반환된 직후 대상은 이미 핸들러를 실행했는가? **A.** 아니다. `send_sig`는 비트만 켠다(exit.c:40). INTERRUPTIBLE이면 다음 `schedule()`이 깨우고(sched.c:117–119), 사용자 모드 복귀 때 `ret_from_sys_call`(system_call.s:109–119)이 `do_signal`을 부른다.
2. **Q.** `signal(SIGINT,h)`의 h가 시작할 때 ESP는 몇 바이트 아래이며 `[esp]`·`[esp+4]`는? **A.** NOMASK 고정(signal.c:56) → longs=7(105) → 28바이트. `[esp]`=sa_restorer, `[esp+4]`=signr=2(109–110).
3. **Q.** `signal(SIGKILL,h)`의 반환과 errno? SIGKILL은 절대 보류되지 않는가? **A.** -1(52–53) → errno 1(EPERM). ssetmask는 깎지만(24) `blocked |= sa_mask`(118)는 검사 없고 ret_from_sys_call은 blocked를 그대로 써서(110–112) 보류될 수 있다(코드 추론).
4. **Q.** waitpid 중 SIGALRM 핸들러가 실행됐다. 반환과 수거는? **A.** exit.c:189에서 SIGCHLD만 지운 뒤 비트가 남아 `-EINTR`(192) → -1, errno 4. 거두지 않았다. 재시작은 사용자 몫.

## 7. 처음 등장하는 용어

| 용어 | 정의 | 첫 등장 |
|---|---|---|
| pending 시그널 | `task_struct.signal`에 켜진, 아직 처리 전 비트 | 06 |
| `SA_ONESHOT` / `SA_NOMASK` | 한 번 쓰면 SIG_DFL로 / 핸들러 동안 마스크 저장·적용 안 함(7워드) | 07 / 13 |
| 처분(disposition) | `sa_handler`가 SIG_DFL(0)/SIG_IGN(1)/함수 주소 중 무엇인가 | 16 |
| dangling else | 중괄호 없는 중첩 if에서 else가 가장 가까운 짝 없는 if에 붙는 C 규칙 | 18 |
| `sa_restorer` | 핸들러가 ret할 사용자 코드 — 레지스터·마스크 복원 후 원래 EIP로 | 13(필드)·27(동작) |
| blocked / 시그널 마스크 | 켜진 비트의 시그널은 ret_from_sys_call이 건너뛰고 pending 유지 | 22·31 |
| 인터럽트된 시스템 콜(`-EINTR`) | 잠든 시스템 콜이 시그널 때문에 일을 끝내지 못하고 돌아옴 | 34 |
| alarm | `task_struct.alarm`의 만료 jiffies — schedule()이 비교 | 08·33 |

## 8. 흔한 오해 / 말하지 말아야 할 것 (원천 계승)

- "핸들러를 커널이 호출한다"고 말하지 않는다 — iret 목적지 변경, 사용자 모드·사용자 스택, 복귀는 restorer.
- 0.11 SIG_DFL은 "SIGCHLD면 무시, 나머지 종료" 하나. Term/Core/Stop 분류 투영 금지. SIGSTOP/SIGTSTP로 정지 시연 금지(TASK_STOPPED 대입 없음).
- `sigprocmask`·`sigsuspend`·`sigpending`·`SA_RESTART`·`sigaltstack`·실시간 시그널을 0.11에 있는 것처럼 쓰지 않는다.
- **`sys_kill`의 `pid==-1`/`pid<-1`은 src와 lab이 다르다.** "kill(-pgrp)가 그룹 전체에 간다"를 src 사실로 말하지 않는다. src에서 pid<-1은 아무것도 보내지 않고 0. dangling else 해석은 C 문법에 따른 코드 추론으로 표시(18·19장). lab의 pid==-1도 `*p` 검사가 없어 빈 슬롯마다 -EINVAL이 누적되므로 "보냈는데 -1/EINVAL"일 수 있다(코드 추론).
- 게스트 libc restorer·`signal()` 래퍼는 심볼 이름만 확인 — x/8i 전까지 "추정".
- Ctrl-C·tty_intr·제어 터미널은 17·18회차, SIGPIPE 상세는 16회차.
- `do_exit(1<<(signr-1))`의 종료 상태 해석은 11회차를 가리키기만 한다.
- 비트값(0x2, 0x2000 등)과 프레임 내용은 코드 추론, 캡처는 실측 — 구분. 예상 출력의 주소는 `<…>`로 비워 두고 지어내지 않는다. lab/ 줄 번호와 src/ 줄 번호를 섞지 않는다(lab exit.c는 106행 이후 −1).

## 9. 120분 운영안

| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–06 | 8 | 핵심 질문, 로드맵·구조도, 11회차 복습(SIGCHLD 비트), 플래그 32개 |
| 07–11 | 12 | 사용자 예제 4개와 시스템 콜 지도 |
| 12–16 | 14 | 필드·오프셋, sys_signal/sys_sigaction, 등록·처분 비교 |
| 17–20 | 12 | 보내는 쪽: send_sig/sys_kill, dangling else(src vs lab), pid 비교, 송신 지점 전부 |
| 21–29 | 26 | 받는 쪽: 검사 시점, ret_from_sys_call, do_signal 인자·처분·프레임, 스택 그림, restorer, 상태도 2장 |
| 30–35 | 16 | SIGKILL 특례, 마스크, fork/exec, alarm, 인터럽트된 시스템 콜, 예고 |
| 36–41 | 22 | 강사 시연 A/B/C + 캡처, 관찰 vs 추론 |
| 42–46 | 10 | 질문의 답, 현대 커널, 흔한 오해, 이해 확인, 정리·13회차 예고 |

## 10. 기존 계획 대비 변경·증가

- course-plan 42장 → 46장(+4).
  - 표준 앞부분: 원천 01(제목)·02(지도) → 01 표지·02 질문·03 로드맵·04 구조도(+2).
  - **sys_kill 분할(+1)**: 원천 16(pid 비교) 앞에 18 "dangling else — src vs lab" 코드 대조 1장 신설. 원천 16의 표는 19로 유지하되 lab 열에 "`*p` 검사 없음 → -EINVAL 누적"을 추가.
  - **관찰 vs 추론(+1)**: 00-common §7 규칙에 따라 41 신설.
  - 원천 41(질문)·이해 확인은 45 한 장(질문+정답), 원천 42는 46.
- 옛 10회차 자료 대비 바로잡은 점: SIGKILL 비트값 0x80 → 0x100, 시연 프레임을 signal() 등록에 맞게 8워드 → 7워드, sys_kill pid 표에 dangling else 반영(옛 표는 4갈래가 의도대로 동작하는 것처럼 썼다).
- 원천의 "그림: 사용자 스택"(23)·"상태도 2장"(25·26)·"SIGKILL"(27) 등은 번호만 +3 이동(26·28·29·30).

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- [x] lab 심볼: `sys_kill`, `sys_signal`, `sys_sigaction`, `do_signal`, `sys_alarm`, `sys_pause`, `schedule`, `tty_intr`(T), `ret_from_sys_call`(t) — `lab/System.map` 확인, `_` 접두 없음.
- [x] lab 줄: `signal.c` 118행 동일, `sched.c` 114행 동일, `exit.c` `return -EINTR` = 191행(src 192), `sys_kill` 73–79 중괄호 추가(`build/source-changes.patch`).
- [ ] 게스트 gcc로 `sig1`~`sig4`, `eintr` 빌드 가능 여부(불가 시 호스트 크로스 컴파일 ZMAGIC → 이미지 사본, 그래도 안 되면 사전 캡처 "기존 기록").
- [ ] 게스트 libc `signal()` 래퍼와 `___sig_restore`/`___masksig_restore` 디스어셈블(시연 A `x/8i`) — 27장 "추정" 표기를 실측으로 바꿀지 결정.
- [ ] 캡처 5종을 `materials/12-signal/captures/`에 저장하면 37·38·40장을 이미지로 교체(check_deck가 이미지 삽입을 요구하게 됨).

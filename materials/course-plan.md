# Linux 0.11 커널 강좌 — 27회차 PPTX 전체 설계

작성일 2026-11-08, 개정 2026-11-18(15회차 → 20회차 재편: 시스템 프로그래밍 축 추가). 이 문서는 **설계 문서**이다. 회차별 상세 설계는 아래 각 절에 있다.

> **현재 편성 (2026-11-19)**: 사용자 선택에 따라 각 부 직후에 별도 120분 프로젝트 실습을 추가했다. **27회차·54시간·PPTX 27개·1091장**. 현재 번호·전체 표·7개 실습의 18장 계획·시간 배분은 [27회차 편성 및 실습 계획](practice-plan.md), 실행 프로젝트는 [projects/](../projects/README.md)를 따른다. 아래의 기존 01~20 절과 비교표 번호는 원천 식별자 T01~T20으로 보존한다.

| 부 | 현재 회차 | 별도 실습 챕터 |
|---|---|---|
| A 입문·부팅 | 01–04 | 04 부팅 체크포인트 커널 |
| B 실행의 길 | 05–09 | 09 새 시스템 콜 |
| C 메모리 | 10–12 | 12 COW 복사·재사용 계측 |
| D 프로그램의 일생 | 13–16 | 16 자식 종료·waitpid 회수 추적 |
| E 파일·저장 | 17–20 | 20 dup2 자기 복제 수정 |
| F 파이프·터미널 | 21–24 | 24 O_NOCTTY 구현 |
| G 종합·실습 | 25–27 | 27 스케줄러 정책 A/B 프로젝트 |

> **현재 보강 (2026-11-19)**: [보강 제작 명세](slide-plans/00-additions.md)에 stdio 버퍼링·fork/exit, I/O 진행량·EINTR, 비선점·깨우기 유실, 권한 검사, 커널 버킷 할당기를 확정했다. 05·06·07·08·10·11·12·13·14·15·16회차에 16장을 추가하여 상세 제작 기준 **965장**이다. 아래 회차별 절은 원천 설계를 보존하고, 현재 슬라이드 번호·장수·120분 운영안은 보강 명세와 [상세 인덱스](slide-plans/README.md)를 따른다. 사용자 C 예제 4개는 `lab/userprog/`, 게스트 gcc 1.40 실행 실측은 `materials/shared/captures/`에 있다.

> **재편 메모 (2026-11-18)**: 기존 15회차는 커널 내부를 한 방향으로만 따라갔다. 이번 개정에서는 **"사용자 API(시스템 프로그래밍) → 커널 구현"**을 짝짓는 회차를 추가했다. 신규 회차는 05(libc·errno), 15(fd 의미론), 16(파이프), 18(세션·프로세스 그룹)이다. 너무 많은 내용이 몰렸던 기존 10회차(종료·대기·시그널)는 11·12로, 기존 12회차(파일 시스템)는 14·15로 나눴다. `output/`에 이미 있는 01~15 PPTX와 `materials/slide-plans/*.md`는 **옛 번호** 기준이므로 새 번호에 맞게 다시 만들어야 한다(아래 "옛 번호 → 새 번호" 표).

## 운영 원칙

- 회차별 산출물은 **PPTX 하나뿐** (`output/NN-<slug>.pptx`). ODP/HTML/PDF 등 다른 형식은 만들지 않는다 (`CLAUDE.md`).
- 회당 120분, 이론+실습(강사 시연) 통합. 과제·제출물·수강생 발표 없음.
- 읽기 기준은 `src/`(Kernel.org 원본), 실행·GDB 시연은 `lab/`(yuan-xy 수정본, QEMU i386). 슬라이드의 줄 번호는 `src/` 기준이며 `lab/` 줄 번호·심볼명(`_` 접두 유무)은 PPTX 제작 시 실제 빌드에서 확인한다.
- 모든 회차 공통 구성: 제목+핵심 질문 → 27회차 지도 → 배경 → 짧은 실제 코드 → **상태 변화도** → **모드·선택지 비교** → 실행(실제 QEMU/GDB 캡처) → 질문의 답 → 이해 확인 → 정리·다음 회차. 각 슬라이드 상단에 현재 단계 미니 지도. 별도 실습은 프로젝트 생성·직접 수정·빌드·검증을 포함한다.
- 시스템 프로그래밍 회차(05, 07, 10~12, 15, 16, 18, 19)는 **사용자 예제 프로그램(짧은 C 코드)을 먼저 보이고** 그 호출이 `src/` 어디에 도착하는지 따라간다. 예제는 수업용 lab 추가 프로그램이며 원본 `src/`가 아님을 각주로 밝힌다.
- 실제 관찰(캡처)과 코드 추론을 구분하고, 캡처에는 실행 환경·수정본 여부를 각주로 남긴다. 실행 실패 대비 사전 캡처를 준비한다.

## 원천 20개 이론·종합 챕터 (T 번호 — 현재 번호는 practice-plan.md)

| 회차 | 부 | 제목 | 핵심 질문 | 장수 | 주요 소스 |
|---|---|---|---|---|---|
| 01 | 기초 | CPU·어셈블리 입문과 부팅부터 셸까지 | 셸이 나오기 전에 누가 실행되는가? | 42 (기존) | boot/setup.s, boot/head.s, init/main.c |
| 02 | 기초 | x86 보호 모드와 소스 읽기 도구 | 선택자 하나가 어떻게 주소가 되는가? GDB로 커널을 멈추면 무엇이 보이는가? | 40 | include/linux/head.h, boot/head.s, include/asm/system.h, include/linux/sched.h |
| 03 | 기초 | 부팅과 커널 초기화 | 부트 섹터 512바이트에서 main()까지 CPU 상태는 어떻게 바뀌는가? | 40 | boot/bootsect.s, boot/setup.s, boot/head.s, init/main.c |
| 04 | 기초 | 인터럽트·예외·시스템 콜 | `write(1, ...)` 한 줄이 어떻게 커널 코드에 도착하고 돌아오는가? | 42 | kernel/system_call.s, kernel/asm.s, kernel/traps.c, include/unistd.h, include/linux/sys.h |
| 05 | 기초 | **[신규]** 시스템 프로그래밍 환경: libc 래퍼와 errno | 내가 짠 C 프로그램의 `open()`은 누가 `int 0x80`으로 바꾸고, 실패는 어떻게 `errno`가 되는가? | 40 | include/unistd.h, lib/*.c, include/errno.h, include/linux/sys.h, kernel/sys.c |
| 06 | 프로세스 | 태스크와 스케줄링 | 타이머 틱 한 번에 실행 중인 태스크가 어떻게 바뀌는가? | 42 | include/linux/sched.h, kernel/sched.c, kernel/system_call.s |
| 07 | 프로세스 | fork()와 프로세스 생성 | fork() 이후 부모와 자식은 어디에서 다시 실행되는가? | 42 | kernel/fork.c, kernel/system_call.s, mm/memory.c |
| 08 | 프로세스 | 주소 변환과 페이지 관리 | 같은 숫자 주소가 두 프로세스에서 왜 다른 메모리를 가리키는가? | 41 | mm/memory.c, boot/head.s, include/linux/sched.h |
| 09 | 프로세스 | 페이지 폴트와 Copy-on-Write | fork 뒤 자식이 변수를 바꾸면 부모의 값은 왜 그대로인가? | 40 | mm/page.s, mm/memory.c |
| 10 | 프로세스 | exec()와 프로세스 메모리 배치 | PID는 그대로인데 프로그램은 어떻게 바뀌는가? 새 프로그램의 힙은 어디서 자라는가? | 42 | fs/exec.c, include/a.out.h, kernel/sys.c(`sys_brk`) |
| 11 | 프로세스 | 종료와 대기 (기존 10 분할) | 자식이 죽으면 부모는 어떻게 아는가? | 41 | kernel/exit.c, include/sys/wait.h, lib/wait.c, lib/_exit.c |
| 12 | 프로세스 | 시그널 (기존 10 분할) | 핸들러는 누가, 어느 스택에서, 언제 호출하는가? | 42 | kernel/signal.c, kernel/system_call.s, kernel/sched.c, include/signal.h |
| 13 | 파일·I/O | 버퍼 캐시와 블록 장치 | read()가 디스크에 실제로 접근하는 때는 언제인가? | 38 | fs/buffer.c, kernel/blk_drv/ll_rw_blk.c, kernel/blk_drv/hd.c |
| 14 | 파일·I/O | 파일 시스템: inode와 경로 탐색 (기존 12 분할) | "/etc/rc"라는 문자열이 어떻게 디스크 블록이 되는가? | 41 | include/linux/fs.h, fs/super.c, fs/namei.c, fs/inode.c, fs/bitmap.c, fs/file_dev.c |
| 15 | 파일·I/O | **[신규]** 파일 디스크립터의 의미론 (기존 12 일부 이관) | fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가? | 42 | fs/open.c, fs/read_write.c, fs/fcntl.c, fs/stat.c, kernel/fork.c, fs/exec.c |
| 16 | 파일·I/O | **[신규]** 파이프와 리다이렉션 | 쓰는 쪽 fd 하나를 닫지 않으면 왜 `read`가 영원히 잠드는가? | 42 | fs/pipe.c, fs/inode.c, fs/read_write.c, fs/fcntl.c, kernel/sched.c |
| 17 | 파일·I/O | 터미널 I/O | 키보드에서 누른 글자가 read()까지 어떻게 전달되는가? | 42 | kernel/chr_drv/keyboard.S, tty_io.c, console.c, include/linux/tty.h |
| 18 | 파일·I/O | **[신규]** 세션·프로세스 그룹·제어 터미널 | Ctrl-C 한 번은 어떤 프로세스들에게 배달되며, 그 집합은 누가 정하는가? | 40 | kernel/sys.c, kernel/exit.c, fs/open.c, kernel/chr_drv/tty_io.c, tty_ioctl.c |
| 19 | 종합 | 종합: 파이프라인 한 줄 `ls / \| cnt`의 전체 경로와 현대 커널 비교 | `ls / \| cnt` 한 줄에 지금까지 배운 것이 어떻게 모두 등장하는가? | 42 | 01~18 인용 |
| 20 | 종합 | 커널 수정 실습: 새 시스템 콜과 스케줄러 변경 | 커널을 바꾸면 어디서 어떻게 확인하는가? | 42 | include/unistd.h, include/linux/sys.h, kernel/system_call.s, kernel/sched.c |

위 표의 원천 설계는 약 820장이며, 표준 프레임·분할·현재 보강을 반영한 상세 제작본은 965장이다. 20회차는 이전 계획의 "현대 커널 모듈·sched_ext" 두 회차를 대체한 실습이다. 현대 커널 VM 환경이 미선정이므로 Linux 0.11 안에서 수정·재빌드·검증까지 완결한다.

### 시스템 프로그래밍 축 (사용자 API → 커널)

| 사용자 API | 회차 | 커널 도착점 |
|---|---|---|
| 시스템 콜 래퍼, `errno`, `perror` | 05 | `_syscallN`(`unistd.h`), `lib/*.c`, `sys_call_table` |
| `fork`, `getpid`/`getppid` | 07 | `sys_fork` → `copy_process` |
| `execve`, `brk`/`malloc` | 10 | `do_execve`, `sys_brk`, `do_no_page` |
| `_exit`, `wait`/`waitpid`, 종료 상태 매크로 | 11 | `do_exit`, `sys_waitpid`, `release` |
| `signal`/`sigaction`, `kill`, `alarm`/`pause` | 12 | `send_sig`, `ret_from_sys_call`, `do_signal` |
| `open`/`close`/`read`/`write`/`lseek`/`dup`/`dup2`/`fcntl`/`stat` | 15 | `filp[]` → `file_table[]` → `inode_table[]` |
| `pipe`, 리다이렉션 `>` `\|` | 16 | `sys_pipe`, `read_pipe`/`write_pipe` |
| `setsid`/`setpgid`/`getpgrp`, 제어 터미널, Ctrl-C | 18 | `sys_setsid`, `tty->pgrp`, `tty_intr` |
| 셸 파이프라인 한 줄 (`ls / \| cnt`; 게스트 이미지에 `wc`가 없어 수업용 `cnt.c` 사용) | 19 | 위 전부 |

0.11에서 `-ENOSYS`만 돌려주는 시스템 콜 13개(`kernel/sys.c`의 `sys_ftime/break/ptrace/stty/gtty/rename/prof/acct/phys/lock/mpx/ulimit`, `fs/open.c`의 `sys_ustat`)와 0.11에 없는 기능(FIFO, 소켓, 공유 메모리, 실제 `O_NONBLOCK`, 작업 제어 정지)은 "지원하지 않음"으로만 다룬다.

### 옛 번호 → 새 번호

| 옛 | 01 | 02 | 03 | 04 | — | 05 | 06 | 07 | 08 | 09 | 10 | 10 | 11 | 12 | 12 | — | 13 | — | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **새** | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |

## 설계 단계에서 확인한 원본 소스 사실 (슬라이드에 반영)

- `TASK_STOPPED`는 정의·검사되지만 0.11 어디에서도 대입되지 않는다 (06, 11, 18).
- `schedule()`의 역순 스캔 + 엄격한 `>` 때문에 counter가 같으면 높은 인덱스의 태스크가 선택된다 (06).
- `E2BIG`은 정의만 있고 `fs/exec.c`는 쓰지 않으며, 실행 권한 없음은 `EACCES`가 아니라 `ENOEXEC`를 반환한다 (10).
- `sys_brk`는 조건이 맞지 않아도 오류 코드 없이 현재 `brk`를 돌려주며, `do_no_page`는 `end_data` 이상의 주소에 `brk`와 무관하게 빈 페이지를 준다 (10).
- `kill_pg`는 0.11에 없고 Ctrl-C 경로는 `tty_intr`이다 (12/17/18).
- `breada`가 `tmp` 대신 `bh`를 `ll_rw_block`에 넘기는 원본 버그 (13), `O_EXCL`을 `O_CREAT` 없이 검사하는 점 (15).
- `L_ECHOE/L_ECHOK/L_ECHOKE`, `SUSPEND_CHAR`는 정의만 있고 호출되지 않으며, `tty->stopped`는 쓰기만 하고 읽지 않는다; 원본 `config.h`는 핀란드 키보드를 선택한다 (17).
- 파이프는 페이지 1장 링 버퍼(용량 `PAGE_SIZE-1`)이며, `i_size`에 크기 대신 페이지 주소를 넣고 `i_count != 2`로 상대편 존재를 판정한다 (16).
- `-ENOSYS` 스텁은 13개다: `kernel/sys.c`의 12개 + `fs/open.c:19–22` `sys_ustat`. 17번 `break`는 스텁, 45번 `brk`는 실제 구현. 표 범위 밖 번호는 `bad_sys_call`(`system_call.s:72–74`)이 -1을 돌려줘 래퍼를 거치면 `errno=1`(EPERM)이 된다 (05).
- 0.11의 오류 번호는 POSIX와 다르다: fd/`file_table`이 차면 `open`은 `-EINVAL`(`open.c:148–149, 154–155`), 잘못된 fd의 `read`/`write`/`close`도 `-EINVAL`, `dup`은 `-EMFILE`. `ENFILE`은 정의만 있다 (05/15).
- `include/sys/wait.h:13` `WIFEXITED`는 괄호가 맞지 않아 그대로는 컴파일되지 않는다. `do_signal`의 `do_exit(1<<(signr-1))` 때문에 시그널 종료는 SIGHUP/SIGINT 외에는 `exit(n)`처럼 읽힌다(SIGKILL → 0x0100 = "exit 1", SIGPIPE → "exit 16") (11/12/16).
- 원본 `sys_kill`(`exit.c:73–79`)은 dangling else 때문에 `kill(-pgid)`가 아무에게도 보내지 않고 0을 반환하며, `kill(0)`은 `pgrp == current->pid`로 비교한다(66). `lab/`은 중괄호를 넣어 고친 수정본이라 시연 결과가 원본과 다르다 (12/18).
- `ssetmask`는 SIGKILL 비트를 깎지만 `do_signal:118`은 `sa_mask`를 검사 없이 `blocked`에 OR한다(코드 추론). `exec`는 SIG_IGN까지 SIG_DFL로 되돌린다(`exec.c:322–323`). `sys_pause`는 항상 0을 반환한다 (12).
- `sys_dup2`는 검사 전에 `newfd`를 먼저 닫는다(`fcntl.c:36–40`): `dup2(fd,fd)`는 fd를 닫고 `-EBADF`. `O_APPEND` 쓰기는 `f_pos`를 갱신하지 않는다(`file_dev.c:85–88`). `fcntl.h`의 `F_GETFD`/`F_GETFL` 주석이 코드와 뒤바뀌어 있다 (15).
- 파이프: `read_pipe`는 요청량을 채우거나 쓰는 쪽이 사라질 때까지 반환하지 않는다(`pipe.c:17–23`). 읽는 쪽이 없어도 버퍼가 찰 때까지 `write`는 성공하고 그 뒤에야 SIGPIPE. `sleep_on`(UNINTERRUPTIBLE)으로 자므로 Ctrl-C·`kill -9`로 깨우지 못한다(코드 추론). `lseek`은 `-ESPIPE`가 아니라 `-EBADF`(`read_write.c:30–32`), `ioctl`은 `-EINVAL`. `mknod`로 FIFO 노드는 만들어지지만 읽으면 `-EINVAL` (16).
- 제어 터미널 소유 검사가 없다: 세션 리더가 tty를 열면 기존 `tty->pgrp`를 그대로 가져가고(`open.c:164–167`), `TIOCSPGRP`(`tty_ioctl.c:171–173`)는 권한을 보지 않는다. `/dev/tty`를 연 뒤 `setsid()`하고 그 fd로 ioctl하면 `panic("tty_ioctl: dev<0")`(`tty_ioctl.c:118–121`) — 시연 금지 (18).
- `mkdir`/`rmdir`/`mknod`는 `suser` 필요(`namei.c:420, 471, 595`), `sys_access`는 그룹만 일치해도 6비트 시프트하는 원본 버그(`open.c:60`) (14/15).
- 기존 01 자료의 `setup.s:186-193` 인용은 `191-193`이 정확하다 (186-190은 주석).

## PPTX 제작 전 확인 목록 (lab/ 의존)

- `lab/` 빌드의 심볼명(`main` vs `_main`, `sys_call_table` vs `_sys_call_table`)과 줄 번호.
- QEMU gdbstub에서 `$cr3`, GDTR 노출 여부 — 안 되면 `monitor info registers`로 대체.
- 루트 이미지 안 `/etc/rc`의 inode·블록 번호(14), 시그널 핸들러·fork-write 테스트 프로그램(09/12).
- **게스트 gcc 실행 확인 (2026-11-19)**: gcc 1.40으로 `lab/userprog/05-stdio.c`, `07-stdio-fork.c`, `11-exit-flush.c`, `15-copy.c`를 스냅샷 `/tmp`에서 빌드·실행했다. 화면은 `materials/shared/captures/`, 재현은 `scripts/capture_userprog.py`. 다른 기존 제안 프로그램의 빌드 성공을 뜻하지는 않는다.
- 게스트 이미지에는 `wc`가 없다(/bin, /usr/bin, /usr/local/bin 정적 조회). `cat/head/tail/grep/sed/tr/more`는 있다. 16·19회차는 수업용 `cnt.c`를 쓰고, 빌드 실패 시 `ls / | cat`(추론 표기)으로 대체한다.
- 사용자 예제 위치 제안: `lab/userprog/NN-<주제>.c`. `scripts/run.sh`가 `-snapshot`으로 띄우므로 게스트에서 만든 파일은 QEMU 종료 시 사라진다 → 이미지 사본에 넣는 방법을 정한다. 호스트 빌드 시 ZMAGIC a.out이어야 한다.
- 게스트 bash 1.12의 파이프라인 처리 순서(pipe→fork×2→dup2/close→execve→waitpid)와 작업 제어 여부(`setpgid`/`TIOCSPGRP` 사용)를 GDB로 판정 (18/19). 게스트 libc의 `signal()` restorer(`___sig_restore`) 확인 (12).
- `lab/`과 `src/`의 줄 차이: `lab/kernel/exit.c`는 src 106행부터 한 줄 위(src 130 = lab 129), `lab/fs/open.c`는 163행 근처에 중괄호 추가. `lab/`은 `__NR_iam`=72·`__NR_whoami`=73 추가로 `nr_system_calls = 74` (05/11/15/20).
- 각 회차 사전 캡처 파일명 규칙: `materials/NN-<slug>/captures/`.

---

# 01. CPU·어셈블리 입문과 부팅부터 셸까지

> **상태**: 기존 42장 PPTX(이미 제작·검증됨)를 **그대로 유지**한다. 변경 사항은 두 가지뿐이다.
> 1. 2장(과정 지도)과 매 장 상단 미니 지도를 **16회차 → 20회차**(SPEC의 고정 표)로 갱신한다.
> 2. 기존 해설에서 "시연"으로 표시된 22장(QEMU 부팅, echo/ls)과 40장(셸 명령 짧은 시연)에 **실제 QEMU 캡처**(lab/ 환경, 각주 포함)를 추가한다. 사전 캡처가 있으면 "기존 기록"으로 표시한다.
> 아래 표는 기존 구조를 요약한 것이며 슬라이드를 새로 설계하지 않는다.

## 핵심 질문
셸이 나오기 전에 누가 실행되는가?

## 학습 목표
1. CPU는 C 문장이 아니라 기계어를 실행하며, 명령 하나가 레지스터·메모리·플래그 중 무엇을 바꾸는지 말할 수 있다.
2. as86(목적지, 원본)과 AT&T(원본, 목적지) 두 어셈블리 문법의 피연산자 순서 차이를 구분한다.
3. 실주소 모드와 보호 모드, CPL 0/3, PE/PG/IF가 서로 다른 축임을 안다.
4. BIOS → bootsect → setup → head → main() → task 0/init → 셸의 전체 경로를 학습자의 말로 요약한다.
5. 프로그램·프로세스·PID·fd의 일상어 정의와 fork/exec/wait의 역할을 말한다.

## 읽을 소스 범위 (원본 src 기준, grep -n/sed -n 확인)
| 파일 | 줄 | 내용 |
|---|---|---|
| boot/setup.s | 191-193 | `lmsw ax` / `jmpi 0,8` — 보호 모드 진입 (기존 노트의 186-193은 설명 주석 186-190 포함) |
| boot/head.s | 135-144 | after_page_tables: main 인수·복귀 주소 push, `jmp setup_paging` |
| boot/head.s | 198-218 | setup_paging: 페이지 디렉터리/테이블 생성, CR3·PG 설정 |
| init/main.c | 104-149 | main(): 메모리 크기 계산, 초기화 호출, sti, move_to_user_mode, 첫 fork, pause 루프 |
| include/asm/system.h | 1-17 | move_to_user_mode (iret 프레임), sti/cli |
| init/main.c | 168-209 | init(): setup, tty open/dup, rc 자식, 셸 fork/wait 루프 |
| include/fcntl.h | 전체 | O_RDONLY/O_WRONLY/O_RDWR 접근 모드 |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도**(28장): 단계별 PE/PG/CPL/IF — BIOS(0/0/—/1) → setup `cli`(IF=0) → `lmsw`(PE=1) → head `setup_paging`(PG=1) → main `sti`(IF=1) → `move_to_user_mode`(CPL=3). 전환 원인은 각 명령, 변경 데이터는 CR0·EFLAGS·CS 선택자. "IF는 표시 지점의 값"이라는 주의 유지.
- **모드 비교**(29장): 80386 CPU 모드 = real-address / protected / virtual-8086 — 세 가지 전부. 0.11 경로는 real→protected, VM86 미사용.
- **권한 비교**(30장): CPL 0/1/2/3 전부. 0.11 주 경로는 0과 3.
- **제어 비트 비교**(31장): PG 0/1, IF 0/1.
- **open 접근 모드 비교**(37장): O_RDONLY/O_WRONLY/O_RDWR.

## 120분 운영안 (기존 유지)
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 수업 목표와 20회차 지도 |
| 03–07 | 18 | CPU·메모리·레지스터와 명령 실행 |
| 08–11 | 17 | 어셈블리 읽기와 스택 상태 추적 |
| 12–18 | 25 | 보호의 필요, 주소 변환, 이벤트와 제어 비트 |
| 19–24 | 15 | 실행 환경, QEMU 부팅 시연(실제 캡처), BIOS와 커널 경로 |
| 25–33 | 20 | 원본 코드와 모드·상태 변화 연결 |
| 34–40 | 15 | 프로세스·fd, init과 셸, 짧은 시연(실제 캡처) |
| 41–42 | 5 | 이해 확인과 정리 |

## 슬라이드 계획 (기존 42장 요약)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 제목·핵심 질문 | "셸이 나오기 전에 누가 실행되는가?" 질문만 남기고 시작. | 제목 |
| 02 | 20회차 지도 (**갱신**) | SPEC 고정 표 20행, 01 강조. 상단 미니 지도도 20회차로 교체. | 지도 |
| 03–07 | CPU·메모리·레지스터·명령 실행 | CPU/RAM/디스크/장치 역할, bit/byte/16진수, 주소와 값, EAX/AX·EIP/CS·ESP/SS, 읽기→해석→실행 모델과 jump. | 배경 |
| 08–11 | 어셈블리 읽기와 스택 | .c/.s/.o와 컴파일·어셈블·링크, as86 vs AT&T 문법(`mov ax,#0x9000` / `movl $0x10,%eax`), mov/add 뒤 EAX·플래그 변화 상태도, pushl/popl/call/ret의 ESP 변화 상태도(설명용 예시임을 명시). | 코드·상태도 |
| 12–15 | 보호의 필요와 주소 변환 | 사용자 실수로부터 커널 보호, 실주소 모드 세그먼트×16 vs 보호 모드 설명표, 선택자는 설명표 색인, GDT/LDT/IDT 한 줄 소개, 선형↔물리 주소(초기 매핑은 identity). | 배경·비교 |
| 16–18 | 이벤트와 제어 비트 | 장치 인터럽트/예외/소프트웨어 인터럽트 구분, 문맥(실행 위치·스택·상태)과 iret, PE/PG/IF/CPL 참조표. | 배경 |
| 19–21 | 실행 환경과 전체 지도 | 호스트/QEMU(TCG)/게스트, src vs lab vs build, BIOS→bootsect→setup→head→main→init→sh 전체 제어 흐름 지도. | 배경·지도 |
| 22 | QEMU 부팅 시연 (**실제 캡처 추가**) | lab/에서 QEMU 부팅 후 "Loading system ..." → 셸 프롬프트 → `echo`/`ls` 출력 캡처. 각주: lab/(yuan-xy 기반 수정본), QEMU i386 TCG, 원본과의 차이. | 시연·캡처 |
| 23–24 | BIOS와 커널 경로 | legacy BIOS와 부트 섹터, bootsect/setup/head의 책임 분담, A20·PIC 용어 풀이. | 배경 |
| 25–27 | 원본 코드 읽기 | setup.s:191-193 (`mov ax,#1`/`lmsw`/`jmpi 0,8`) 3줄 상태 추적; head.s:198-218 setup_paging 명령별 분석(27장은 심화 참조 가능); head.s:135-144의 main 주소 push와 ret. | 코드 |
| 28 | 부팅 단계별 상태 변화도 | PE/PG/CPL/IF를 단계별로 비교. 표시 지점의 값임을 명시. | 상태도 |
| 29–31 | 모드·권한·제어 비트 비교 | 80386 real/protected/VM86 전부; CPL 0~3 전부; PG 0/1·IF 0/1 각각. 범위를 섞지 않는다. | 비교 |
| 32–33 | main()의 초기화와 사용자 전환 | main.c:126-137 초기화 호출을 범주로 묶음(메모리/트랩/장치/스케줄러), `sti`; system.h:1-14 move_to_user_mode의 iret 프레임(33장 심화 참조 가능) — 같은 task의 권한 변화이지 새 프로세스가 아님. | 코드 |
| 34–36 | 프로세스·fork·init | 프로그램/프로세스/PID 일상어, main.c:138-148 첫 fork와 task 0 pause 루프, main.c:168-209 init의 rc 자식과 셸 재생성 루프. | 배경·코드 |
| 37–39 | fd·open·exec | fd 0/1/2 관례, O_RDONLY/O_WRONLY/O_RDWR 비교, main.c:172-175 open/dup, execve는 PID 유지·성공 시 미반환. | 비교·코드 |
| 40 | 셸 명령 짧은 시연 (**실제 캡처 추가**) | 셸에서 `ls`, `echo`, 내장 명령 실행 캡처. 화면 결과와 소스 추론 구분. 각주에 환경 표기. | 시연·캡처 |
| 41 | 이해 확인 질문 | 8문항(정답 포함) — 아래 참조. | 질문 |
| 42 | 정리·다음 회차 예고 | 부팅→커널 초기화→init→셸 요약, 02회차(보호 모드·GDB) 예고. | 정리 |

## 강사 시연
- **A. QEMU 부팅부터 셸까지** (22장): `lab/`에서 `make run`(또는 프로젝트 스크립트)으로 QEMU 실행. 관찰 대상: BIOS 메시지 → "Loading system ..." → 커널 버퍼/메모리 출력 → 셸 프롬프트. 기대 출력: `init` printf의 "xxx buffers = yyy bytes buffer space", "Free mem: ..." 뒤 `#` 프롬프트. `echo hello`, `ls /` 실행. 실패 시 대체: `build/boot.png` 사전 캡처("기존 기록" 표시).
- **B. 셸 명령 짧은 시연** (40장): 내장 명령(`cd`)과 외부 명령(`ls`) 각 1회. 관찰 대상: 결과 화면만; fork/exec 여부는 소스 추론임을 명시. 대체: 사전 캡처.
- GDB는 이번 회차에서 사용하지 않는다(02회차부터).

## 이해 확인 질문과 정답 (41장, 기존 유지)
1. CPU가 직접 실행하는 것은? — 기계어(C 문자열이 아님).
2. `[0x1000]`의 값을 12로 바꾸면 주소도 바뀌는가? — 아니오. 주소와 값은 별개.
3. as86 `mov ax,#1`과 AT&T `movl $1,%eax`의 차이는? — 피연산자 순서가 반대(목적지,원본 / 원본,목적지).
4. 사용자 프로그램은 어느 CPU 모드에서 실행되는가? — 보호 모드(CPL 3). real mode가 아님.
5. 첫 fork의 부모(task 0)는 무엇을 하는가? — `for(;;) pause();` 루프 (main.c:148).
6. 셸은 누가 실행하는가? — init이 fork한 자식에서 execve("/bin/sh") (main.c:194-200).
7. exec 뒤 PID는? — 그대로 유지, 주소 공간과 실행 이미지만 교체.
8. 셸이 종료되면 누가 회수하는가? — init의 `wait` 루프 (main.c:202-206), 그 뒤 새 셸을 다시 fork.

## 처음 등장하는 용어
BIOS, 부트 섹터, 레지스터(EAX/AX, EIP/CS, ESP/SS), 플래그, 스택(push/pop), 실주소 모드/보호 모드, 세그먼트/선택자, GDT/LDT/IDT, 선형 주소/물리 주소, 인터럽트/예외/소프트웨어 인터럽트, 문맥, PE/PG/IF/CPL, IRQ/PIC, A20, QEMU/TCG, 프로세스/PID, fork/exec/wait, fd/tty, init.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- 실주소 모드를 "제한이 없는 모드"라고 부르지 않는다.
- "인터럽트는 모두 장치에서 온다"고 말하지 않는다(int 0x80 시스템 콜).
- iret가 범용 레지스터를 자동 복구한다고 말하지 않는다.
- 상태도의 레지스터 값 예시는 설명용이며 실측이 아님을 명시한다.
- move_to_user_mode는 새 프로세스 생성이 아니라 같은 task의 권한 변경이다.
- 첫 fork는 성공을 가정한다(main.c:138 주석 "we count on this going ok").
- 현대 x86-64 long mode, UEFI, SMM은 범위 밖. 현대 호스트 커널과 0.11을 혼동하지 않게 한다.
- 캡처는 lab/(수정본)에서 얻은 것이며 슬라이드 인용 줄 번호는 src/ 원본 기준임을 각주로 분리한다.

---

# 02. x86 보호 모드와 소스 읽기 도구

## 핵심 질문
선택자 하나가 어떻게 주소가 되는가? GDB로 커널을 멈추면 무엇이 보이는가?

## 학습 목표
1. 선택자(index/TI/RPL) → 설명표(GDT/LDT) 항목 → base/limit/권한 → 선형 주소 → (페이징) 물리 주소의 경로를 손으로 따라갈 수 있다.
2. 0.11의 GDT 초기 항목(head.s)과 task_struct 안의 LDT·TSS 항목(sched.h)을 64비트 값으로 해독한다.
3. IDT 게이트의 종류(인터럽트/트랩/태스크)와 DPL이 `set_intr_gate`/`set_trap_gate`/`set_system_gate` 매크로에서 어떻게 비트로 들어가는지 읽는다.
4. 권한 전환 시 스택이 TSS의 ss0/esp0로 바뀌고 CPU가 무엇을 push하는지 상태도로 설명한다.
5. VS Code + QEMU `-s -S` + GDB로 lab/ 커널을 `main`에서 멈추고 레지스터·스택·GDT 메모리를 직접 관찰한다.

## 읽을 소스 범위 (원본 src 기준, grep -n/sed -n 확인)
| 파일 | 줄 | 내용 |
|---|---|---|
| include/linux/head.h | 4-9 | `desc_struct {a,b}`, `desc_table[256]`, `extern idt,gdt,pg_dir` |
| include/linux/head.h | 11-18 | GDT_NUL/CODE/DATA/TMP, LDT_NUL/CODE/DATA 색인 |
| boot/head.s | 17-31 | startup_32: `movl $0x10,%eax` 세그먼트 로드, `lss _stack_start,%esp`, setup_idt/setup_gdt 호출 후 재로드 |
| boot/head.s | 78-93 | setup_idt: 256개 항목을 ignore_int 인터럽트 게이트(0x8E00)로 채우고 `lidt` |
| boot/head.s | 105-107 | setup_gdt: `lgdt gdt_descr` |
| boot/head.s | 222-229 | idt_descr / gdt_descr (limit 256*8-1, base) |
| boot/head.s | 232-238 | `_idt` 256×8 바이트, `_gdt` 4개 .quad(NULL, code 0x00c09a0000000fff, data 0x00c0920000000fff, TMP) + 252개 여유 |
| boot/setup.s | 205-224 | setup 단계의 임시 gdt(8Mb)·idt_48·gdt_48 — head.s와 대조용 |
| include/asm/system.h | 22-31 | `_set_gate`: `0x8000+(dpl<<13)+(type<<8)`, 선택자 0x0008 |
| include/asm/system.h | 33-40 | set_intr_gate(14,dpl0) / set_trap_gate(15,dpl0) / set_system_gate(15,dpl3) |
| include/asm/system.h | 42-50 | `_set_seg_desc` (세그먼트 설명자 비트 배치의 C 표현) |
| include/asm/system.h | 52-66 | `_set_tssldt_desc`, set_tss_desc(0x89), set_ldt_desc(0x82), limit 104 |
| include/linux/sched.h | 51-76 | `tss_struct` (esp0/ss0, cr3, eip, eflags, 범용·세그먼트 레지스터, ldt) |
| include/linux/sched.h | 103-106 | task_struct 안의 `ldt[3]`(0 nul, 1 cs, 2 ds&ss)와 `tss` |
| include/linux/sched.h | 123-133 | INIT_TASK의 ldt `{0x9f,0xc0fa00}`,`{0x9f,0xc0f200}`, tss `{0, PAGE_SIZE+&init_task, 0x10, ... 0x17 ..., _LDT(0), 0x80000000}` |
| include/linux/sched.h | 149-158 | FIRST_TSS_ENTRY 4, FIRST_LDT_ENTRY 5, `_TSS(n)`/`_LDT(n)`, ltr/lldt |
| include/linux/sched.h | 188-231 | `_set_base`/`_set_limit`/`_get_base`/`get_limit`(lsll) — 설명자 필드 조작 |
| kernel/sched.c | 58-72 | init_task, `user_stack[PAGE_SIZE>>2]`, `stack_start = {&user_stack[...], 0x10}` |
| kernel/sched.c | 385-412 | sched_init: GDT 4·5번에 TSS0/LDT0 설치, 나머지 클리어, `ltr(0)`,`lldt(0)` (상세는 03·06회차) |
| kernel/fork.c | 46-55 | copy_mem: `get_base(current->ldt[1])`, `set_base(p->ldt[1..2], ...)` — LDT가 태스크별인 이유 (예고만) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 1 — 세그먼트 레지스터의 두 부분**: 상태 = {보이는 선택자 값, 보이지 않는 캐시(base/limit/attr)}. 전환 원인: `lgdt`는 GDTR만 바꾸고 캐시는 **불변**; `mov %ax,%ds`/`jmpi`/`lss`가 설명표를 읽어 캐시를 갱신. head.s:24-31에서 setup_gdt 뒤 세그먼트를 **다시 로드**하는 이유. 유지 조건: 캐시는 다음 로드까지 유지(설명표를 메모리에서 바꿔도 즉시 반영 안 됨).
- **상태 변화도 2 — 권한 전환 시 스택**: 상태 = {CPL, SS:ESP, 스택 내용}. CPL3 → 인터럽트/`int` → CPU가 TSS.ss0/esp0 로드 → SS/ESP/EFLAGS/CS/EIP push(오류코드 포함 시 +1) → 핸들러 → `iret` → CPL3 복귀. 변경 데이터: SS/ESP/CS/EIP/EFLAGS. sched.h:53-54(esp0/ss0)와 fork.c:93-94를 근거로.
- **상태 변화도 3 — GDB 세션**: QEMU `-S` 정지(EIP=0xfff0, real mode) → `target remote` 연결 → `b main`/`c` → 중단(보호 모드, 페이징 ON) → `si`/`n`/`c`.
- **모드·선택지 비교 1 — 설명표(80386)**: GDT / LDT / IDT 전부. 각각 로드 명령(lgdt/lldt/lidt), 선택 방법(TI=0/TI=1/벡터 번호), 0.11 사용 여부(모두 사용), 관련 소스.
- **모드·선택지 비교 2 — IDT 게이트 종류(80386)**: 태스크 게이트(type 5) / 인터럽트 게이트(14) / 트랩 게이트(15) 전부. 전환 조건(IF 클리어 여부), 0.11 사용: 14·15만(system.h:33-40), 태스크 게이트 미사용. 콜 게이트는 IDT가 아닌 GDT/LDT용이라 범위 밖임을 한 줄로.
- **모드·선택지 비교 3 — 설명자 분류**: 코드/데이터(S=1) vs 시스템(S=0: TSS 0x89, LDT 0x82, 게이트). 0.11 사용 여부와 생성 매크로.
- 권한(CPL/DPL/RPL)은 세 가지 필드로만 비교하고 CPU 모드와 섞지 않는다.

## 120분 운영안
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문, 20회차 지도 |
| 03–07 | 15 | 1회차 복습(실주소 vs 보호 모드), 선택자 구조, 설명표 비교 |
| 08–14 | 20 | 설명자 해독: head.s GDT, LDT(INIT_TASK), TSS·LDT 시스템 설명자, 주소 변환 경로 |
| 15–19 | 15 | 게이트와 IDT, 권한(CPL/DPL/RPL), 스택과 권한 전환 상태도 |
| 20–24 | 15 | 도구 준비: lab/ 구조, VS Code, QEMU `-s -S`, GDB 연결 상태도 |
| 25–33 | 30 | 강사 시연 A/B/C (main 중단, 레지스터·스택, GDT 덤프 전후 비교) |
| 34–37 | 10 | 관찰 결과와 코드 추론의 대조, 선택자→주소 답 정리 |
| 38–40 | 10 | 이해 확인 질문, 정리·03회차 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 제목·핵심 질문 | "선택자 하나가 어떻게 주소가 되는가? GDB로 커널을 멈추면 무엇이 보이는가?" 두 질문을 오늘 끝에 답하겠다고 선언. | 제목 |
| 02 | 20회차 지도 | 고정 표, 02 강조. 01(입문)→02(도구·구조)→03(부팅 경로) 흐름 표시. | 지도 |
| 03 | 1회차 복습: 두 주소 모델 | 실주소 모드 `seg*16+off` vs 보호 모드 "선택자→설명자→base+off". 그림 두 개 나란히. | 배경 |
| 04 | 선택자 16비트 해부 | index(13비트)/TI(1)/RPL(2) 그림. 0.11 상수 4개 해독표: 0x08(idx1,GDT,0) 0x10(idx2,GDT,0) 0x0f(idx1,**LDT**,3) 0x17(idx2,**LDT**,3). 출처: head.s:18, system.h:3-6, sched.h:130. | 배경 |
| 05 | 설명표 비교: GDT / LDT / IDT | 80386의 세 표 전부. 로드 명령, 레지스터(GDTR/LDTR/IDTR), 선택 방식, 항목 크기 8바이트, 0.11 사용처(head.s:92,106 / sched.c:405 / head.s:92). | 비교 |
| 06 | GDTR·IDTR의 실제 값 | head.s:222-229 `idt_descr`/`gdt_descr` 코드: limit 256*8-1, base `_idt`/`_gdt`. setup.s:218-224의 임시 표(limit 0x800, base 0x9xxxx)와 대조 — "표는 두 번 만들어진다". | 코드 |
| 07 | head.s의 GDT 원문 | head.s:232-238 코드. NULL / 0x00c09a0000000fff / 0x00c0920000000fff / TMP / `.fill 252,8,0`. "252개 여유가 LDT·TSS 자리"(sched.h:150-151 주석). | 코드 |
| 08 | 세그먼트 설명자 64비트 해부 | 그림: base(32)·limit(20)·G·D/B·P·DPL·S·type. `0x00c09a0000000fff` 해독: base 0, limit 0xfff, G=1 → 16MB, P=1 DPL=0 S=1 type=0xA(code exec/read); 0x92 → data r/w. system.h:42-50 `_set_seg_desc`의 OR 식을 같은 그림에 대응. | 배경 |
| 09 | task_struct 안의 LDT | sched.h:103-104 `ldt[3]` 주석 "0 - zero 1 - cs 2 - ds&ss". INIT_TASK sched.h:125-126 `{0x9f,0xc0fa00}`/`{0x9f,0xc0f200}` 해독: limit 0x9f(G=1 → 640KB, 주석 sched.h:111), DPL=3, 코드/데이터. "왜 DPL 3인가"를 질문으로. | 코드 |
| 10 | 설명자 필드를 만지는 매크로 | sched.h:188-212 `_set_base`/`_set_limit`/`set_base`/`set_limit` — 흩어진 base 바이트(+2,+4,+7)를 `rorl`로 채우는 코드. fork.c:54-55에서 자식 LDT base를 바꾸는 한 줄(07회차 예고). | 코드 |
| 11 | 시스템 설명자: TSS·LDT | system.h:52-66 `_set_tssldt_desc`: limit 104, type 0x89(TSS available) / 0x82(LDT). sched.h:153-158 FIRST_TSS_ENTRY 4, `_TSS(n)=16n+32`, `_LDT(n)=16n+40` → TSS0 선택자 0x20, LDT0 0x28. sched.c:392-393, 404-405 `ltr(0)`,`lldt(0)`. | 코드 |
| 12 | 설명자 분류 비교 | S 비트 기준: 코드/데이터(S=1) vs 시스템(S=0: TSS, LDT, 게이트). 각 유형의 0.11 생성 매크로와 사용 여부. | 비교 |
| 13 | tss_struct와 "숨은 스택" | sched.h:51-76 구조체. esp0/ss0는 CPL0 진입 시 CPU가 자동 로드. INIT_TASK sched.h:128: esp0 = `PAGE_SIZE+&init_task`, ss0=0x10 → task_union의 페이지 끝(sched.c:53-58). | 코드 |
| 14 | 선택자 → 선형 → 물리: 전체 경로 | 그림: `0x17:0x1234` → LDTR → LDT[2] → base+0x1234 = 선형 → CR3/페이지 테이블 → 물리. 오늘은 선형까지, 페이징은 08회차. 커널 세그먼트(base 0)는 선형=오프셋. | 배경 |
| 15 | 상태 변화도 1: 세그먼트 레지스터의 두 부분 | 보이는 선택자 / 보이지 않는 캐시. `lgdt`는 캐시를 바꾸지 않음 → head.s:26-31 재로드 코드 인용(주석 "reload all the segment registers after changing gdt"). | 상태도 |
| 16 | IDT 게이트 64비트 해부 | 그림: 선택자(16)·offset(32)·P·DPL·type. system.h:22-31 `_set_gate`: `%0 = 0x8000+(dpl<<13)+(type<<8)`, eax=0x00080000 → 선택자 0x0008. head.s:79-82 setup_idt의 0x8E00과 동일 비트 확인. | 코드 |
| 17 | 게이트 종류 비교 (IDT, 80386) | 태스크(5)/인터럽트(14)/트랩(15) 전부. 차이: 인터럽트 게이트는 진입 시 IF 클리어. 0.11: system.h:33-40 → intr(14,dpl0)/trap(15,dpl0)/system(15,dpl3). 태스크 게이트 미사용. 콜 게이트는 IDT 밖. | 비교 |
| 18 | 권한: CPL / DPL / RPL | 세 필드 정의와 검사 규칙 한 줄씩(데이터 세그먼트: max(CPL,RPL) ≤ DPL; 게이트: CPL ≤ 게이트 DPL). `int $0x80`이 CPL3에서 되는 이유 = set_system_gate의 dpl 3 (sched.c:411). `int3`(traps.c:188)도 같은 이유. | 배경 |
| 19 | 상태 변화도 2: 권한 전환과 스택 | CPL3 실행 → 게이트 통과 → TSS.ss0/esp0 로드 → SS,ESP,EFLAGS,CS,EIP push → 핸들러(CPL0) → iret → 복귀. 변경 데이터 표기. system.h:1-14 move_to_user_mode가 이 프레임을 "거꾸로 만든다"는 1회차 연결. | 상태도 |
| 20 | lab/ 환경 지도 | src(원본, 인용 기준) vs lab(yuan-xy 기반, 현대 GCC·QEMU i386 실행본). 심볼 이름·줄 번호가 다를 수 있음을 경고. 빌드 산출물(Image, system/System.map). | 배경 |
| 21 | QEMU `-s -S` | `-s` = gdbstub :1234, `-S` = CPU 정지 상태로 시작. 정지 직후 상태(real mode, EIP 0xfff0, CS 0xf000)는 아직 BIOS 전. 재설정·종료 방법. | 배경 |
| 22 | GDB 연결과 기본 명령 | `target remote :1234`, `symbol-file`, `b main`, `c`, `info registers`, `x/8xw $esp`, `x/8xw &gdt`, `p/x $cr0`, `si`/`n`, `bt`. 각 명령이 "무엇을 읽는가"를 한 줄로. | 배경 |
| 23 | VS Code 연결 | launch.json(gdb remote :1234, program=system ELF) 핵심 항목과 Breakpoints·Registers·Memory 패널 캡처. 터미널 GDB와 같은 정보를 다르게 보여줄 뿐임을 명시. | 캡처 |
| 24 | 상태 변화도 3: GDB 세션 | QEMU 정지 → 연결 → 중단점 설정 → continue → 중단(멈춘 EIP·CPL) → step/continue → 종료. 각 상태에서 가능한 명령. | 상태도 |
| 25 | 시연 A-1: `b main` 도달 | 터미널 캡처: `Breakpoint 1, main () at init/main.c:NN`. 각주: lab/ 수정본, QEMU i386 TCG, 줄 번호는 lab 기준. | 시연·캡처 |
| 26 | 시연 A-2: `info registers` | 캡처: cs=0x0008, ds/es/fs/gs/ss=0x0010, eflags에서 IF=0, cr0 비트0(PE)·비트31(PG)=1, cr3=0. 04장 해독표와 대조. | 캡처 |
| 27 | 시연 A-3: `x/8xw $esp` | 캡처: 스택 최상단에 L6 복귀 주소와 0,0,0(head.s:136-140의 push). esp가 `user_stack` 끝 근처(sched.c:67-72)임을 `p &user_stack` 으로 확인. | 캡처 |
| 28 | 시연 B-1: GDT 베이스 찾기 | QEMU 모니터 `info registers`의 `GDT=` 줄(base·limit) 캡처 + GDB `p &gdt`가 같은 값인지 대조. GDB 원격에서 GDTR이 직접 안 보이면 모니터를 쓴다는 설명. | 캡처 |
| 29 | 시연 B-2: `x/8xw &gdt` (main 진입 시점) | 캡처 기대: `0x00000000 0x00000000 0x00000fff 0x00c09a00 0x00000fff 0x00c09200 0x00000000 0x00000000` — head.s:234-237 원문과 1:1 대조(리틀엔디언 순서 주의). | 캡처 |
| 30 | 시연 B-3: sched_init 이후 GDT | `b sched_init`→`finish` 뒤 `x/4xw &gdt[4]`: TSS0(type 0x89, limit 0x68)·LDT0(0x82) 설명자가 채워짐. 전후 비교 그림. sched.c:392-393 근거. | 캡처 |
| 31 | 시연 C-1: LDT 항목 읽기 | `p/x init_task.task.ldt` (또는 `x/6xw &init_task.task.ldt`): 0x9f/0xc0fa00, 0x9f/0xc0f200. 09장 해독과 대조. | 캡처 |
| 32 | 시연 C-2: IDT 항목 읽기 | `x/2xw &idt[0x80]` (sched_init 이후): 하위 워드 0x0008(선택자), 상위에 0xEF00(P=1,DPL=3,type 15) + system_call 주소. `x/2xw &idt[0x20]` 는 0x8E00(인터럽트 게이트). | 캡처 |
| 33 | 시연 C-3: 선택자 로드 추적 | head.s:18-22 위치에서 `si`로 `mov %ax,%ds` 전후 `info registers ds` 비교 — 값은 바뀌지만 base/limit는 GDB에 안 보임(캐시는 숨겨짐)을 체험. 대체: 사전 캡처. | 캡처 |
| 34 | 관찰 vs 추론 | 표: 캡처로 **본 것**(레지스터 값, 메모리 덤프) / 소스에서 **추론한 것**(캐시 갱신, CPU의 push 순서, 권한 검사). 혼동 금지. | 배경 |
| 35 | 답 1: 선택자가 주소가 되는 법 | 04·08·14장을 한 장으로: `0x17:off` → LDT[2].base + off. 0.11에서 task 0은 base 0, 자식은 fork.c:54-55에서 `nr*0x4000000`(07회차). | 정리 |
| 36 | 답 2: 멈춘 커널에서 보이는 것 | 레지스터(선택자·CR0·EFLAGS), 스택(복귀 주소), 설명표(메모리 덤프). 보이지 않는 것: 세그먼트 캐시, TLB. | 정리 |
| 37 | 다음 회차와의 연결 | 03회차는 이 표들이 "언제" 만들어지는지(setup.s 임시 GDT → head.s GDT → sched_init TSS/LDT), 04회차는 게이트를 "통과"하는 순간. | 지도 |
| 38 | 이해 확인 질문 | 6문항, 정답 포함(아래). | 질문 |
| 39 | 정리 | 선택자→설명자→base, 세 표, 게이트 3종, 권한 3필드, GDB 5명령. | 정리 |
| 40 | 03회차 예고 | "부트 섹터 512바이트에서 main()까지 CPU 상태는 어떻게 바뀌는가?" | 정리 |

## 강사 시연
- **A. main에서 멈추기** (25–27장)
  - 명령: 터미널1 `qemu-system-i386 ... -s -S` (lab/의 실행 스크립트 사용); 터미널2 `gdb lab/tools/system`(ELF) → `target remote :1234` → `b main` → `c`.
  - 중단점: `main` (init/main.c:104 원본 기준).
  - 관찰: `info registers` → cs 0x0008 / ds·es·fs·gs·ss 0x0010 / eflags IF=0 / cr0 PE=1·PG=1 / cr3=0; `x/8xw $esp` → L6 복귀 주소, 0, 0, 0.
  - 기대 출력: 위 값. cr0의 MP/EM/ET 비트는 FPU 유무에 따라 다르므로(head.s:43-61) 정확한 전체 값은 "관찰 결과"로만 말한다.
  - 대체: 사전 캡처 `build/gdb-main.txt`(기존 기록 표시).
- **B. GDT 덤프 전후 비교** (28–30장)
  - 명령: QEMU 모니터 `info registers`(GDT= 줄); GDB `p &gdt`, `x/8xw &gdt`; `b sched_init` → `c` → `finish` → `x/4xw &gdt[4]`.
  - 관찰: main 진입 시 항목 0–3만 유효(head.s:234-237), sched_init 뒤 항목 4(TSS0, 0x89)·5(LDT0, 0x82) 채워짐(sched.c:392-393).
  - 기대 출력: 29장 값; 항목 4의 상위 워드에 `0x..89..`, limit 0x68(=104, system.h:53).
  - 대체: 사전 캡처 두 장(전/후).
- **C. LDT·IDT·선택자 로드** (31–33장)
  - 명령: `p/x init_task.task.ldt`; `x/2xw &idt[0x80]`, `x/2xw &idt[0x20]`; head.s 초기 부분은 `b *0`(또는 lab의 startup 심볼)에서 `si` 반복 후 `info registers ds`.
  - 관찰: LDT 0x9f/0xc0fa00·0x9f/0xc0f200(sched.h:125-126); IDT[0x80] 상위 바이트 0xEF(P,DPL3,trap), IDT[0x20] 0x8E.
  - 대체: 사전 캡처. head.s 초기(페이징 전) 중단은 심볼 주소 0 근처라 GDB가 불안정할 수 있으므로 C-3는 선택 항목으로 두고 실패 시 캡처로 대체.
- 공통 각주: "lab/(yuan-xy/Linux-0.11 기반 수정본), QEMU i386, TCG. 줄 번호·심볼명은 lab 기준이며 슬라이드 인용은 src/ 원본."

## 이해 확인 질문과 정답
1. 선택자 0x17을 index/TI/RPL로 나누면? — index 2, TI=1(LDT), RPL=3. (0001 0111b)
2. `lgdt`를 실행하면 DS가 가리키는 세그먼트의 base가 바로 바뀌는가? — 아니오. 세그먼트 레지스터를 다시 로드해야 캐시가 갱신된다(head.s:26-31).
3. `0x00c09a0000000fff`에서 limit는 몇 바이트인가? — 0xfff+1 페이지 × 4KB = 16MB (G=1).
4. `set_system_gate`와 `set_trap_gate`의 유일한 차이는? — DPL 3 vs 0 (system.h:36-40). 둘 다 type 15(트랩 게이트).
5. CPL3에서 `int $0x80`으로 진입할 때 커널 스택 포인터는 어디서 오는가? — 현재 태스크 TSS의 ss0/esp0 (sched.h:53-54).
6. GDB `info registers`에서 보이지 않는 세그먼트 정보는? — 설명자 캐시(base/limit/attr). 선택자 값만 보인다.

## 처음 등장하는 용어
선택자(index/TI/RPL), 설명자(descriptor), GDTR/LDTR/IDTR, base/limit/G 비트, DPL/RPL/CPL, S 비트(시스템 설명자), TSS(esp0/ss0), 게이트(인터럽트/트랩/태스크), 세그먼트 캐시(숨은 부분), 선형 주소, `lgdt`/`lidt`/`lldt`/`ltr`, `lss`, gdbstub, `-s -S`, `target remote`, `x/8xw`, QEMU 모니터, System.map.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "선택자 = 주소"라고 말하지 않는다. 선택자는 표의 색인이다.
- 0x0f/0x17이 "GDT 1·2번"이라고 말하지 않는다. TI=1이므로 LDT 항목이다.
- GDB `info registers`의 cr0 전체 값을 미리 단정하지 않는다(FPU 유무로 MP/EM이 달라짐, head.s:43-61).
- 페이징(선형→물리)은 오늘 범위 밖. "0.11 사용자 주소 = 물리 주소"라고 말하지 않는다.
- lab/의 줄 번호·심볼(`main` vs `_main`)이 src/와 다를 수 있음을 숨기지 않는다.
- 세그먼트 캐시 갱신, CPU의 push 순서는 **코드 추론·아키텍처 문서 근거**이며 GDB로 직접 본 것이 아니다.
- 태스크 게이트·콜 게이트는 "존재하지만 0.11은 쓰지 않는다"까지만 말한다.
- x86-64의 세그먼테이션 축소는 19회차 비교로 미룬다.

---

# 03. 부팅과 커널 초기화

## 핵심 질문
부트 섹터 512바이트에서 main()까지 CPU 상태는 어떻게 바뀌는가?

## 학습 목표
1. BIOS → bootsect.s(0x7c00→0x90000) → setup.s(0x90200) → head.s(0x0) → main()의 메모리 배치와 적재 순서를 그림으로 그릴 수 있다.
2. 각 단계에서 PE / PG / IF / CPL 네 비트가 **어느 명령 때문에** 바뀌는지 줄 번호로 짚는다.
3. setup.s의 임시 GDT·A20·8259 재프로그래밍과 head.s의 IDT/GDT 재구성·페이징 설정이 "같은 표를 두 번 만드는" 이유를 설명한다.
4. main()의 초기화 함수 9개(mem_init … floppy_init)를 범주(메모리/게이트/장치/스케줄러)로 분류하고 각 함수가 **어떤 자료구조를 채우는지** 말한다.
5. `sti` → `move_to_user_mode` → 첫 `fork()` 까지의 상태 변화를 GDB로 확인한다.

## 읽을 소스 범위 (원본 src 기준, grep -n/sed -n 확인)
| 파일 | 줄 | 내용 |
|---|---|---|
| Makefile | 41-43 | `Image = build bootsect setup system` — 디스크 이미지 배치 |
| boot/bootsect.s | 34-43 | SETUPLEN 4, BOOTSEG 0x07c0, INITSEG 0x9000, SETUPSEG 0x9020, SYSSEG 0x1000, ROOT_DEV |
| boot/bootsect.s | 46-62 | 자기 자신을 0x90000으로 복사, `jmpi go,INITSEG`, 스택 0x9000:0xFF00 |
| boot/bootsect.s | 67-79 | load_setup: `int 0x13` 서비스 2로 setup 4섹터를 0x90200에 적재, 실패 시 재시도 |
| boot/bootsect.s | 92-110 | "Loading system ..." 출력(int 0x10), `read_it`로 system을 0x10000에 적재, `kill_motor` |
| boot/bootsect.s | 117-139 | 루트 장치 결정, `jmpi 0,SETUPSEG` |
| boot/bootsect.s | 151-196 | read_it: 64KB 경계 검사, 트랙 단위 읽기 루프 (강사 참조) |
| boot/bootsect.s | 249-253 | `.org 508` root_dev, `boot_flag 0xAA55` |
| boot/setup.s | 36-105 | BIOS에서 커서·확장 메모리(int 0x15 ah=0x88 → [2])·비디오·hd0/hd1 파라미터를 0x90000-0x901FF에 저장 |
| boot/setup.s | 109 | `cli` — IF=0 |
| boot/setup.s | 113-126 | system을 0x10000 → 0x00000으로 이동(do_move) |
| boot/setup.s | 130-134 | `lidt idt_48`, `lgdt gdt_48` |
| boot/setup.s | 138-144 | A20 활성화(8042) |
| boot/setup.s | 154-179 | 8259A 재프로그래밍: IRQ → 0x20-0x2F, 마스크 0xFF |
| boot/setup.s | 191-193 | `mov ax,#1` / `lmsw ax` / `jmpi 0,8` — PE=1, 32비트 코드로 |
| boot/setup.s | 205-224 | 임시 gdt(8Mb), idt_48(0,0), gdt_48 |
| boot/head.s | 17-36 | startup_32: 세그먼트 0x10, `lss _stack_start`, setup_idt/setup_gdt, 재로드, A20 검사 루프 |
| boot/head.s | 43-65 | CR0의 MP/EM 설정, check_x87 |
| boot/head.s | 78-93 | setup_idt: 256개 ignore_int 게이트, `lidt` |
| boot/head.s | 105-107 | setup_gdt: `lgdt` |
| boot/head.s | 114-133 | pg0~pg3(.org 0x1000-0x4000), tmp_floppy_area |
| boot/head.s | 135-144 | after_page_tables: 0,0,0,L6,_main push → `jmp setup_paging`; L6 무한루프 |
| boot/head.s | 150-170 | ignore_int: "Unknown interrupt" printk |
| boot/head.s | 198-218 | setup_paging: 5페이지 클리어, pg_dir[0..3]=pgN+7, 16MB identity 채움, CR3=0, CR0.PG=1, `ret` → main |
| boot/head.s | 222-238 | idt_descr/gdt_descr, _idt, _gdt |
| init/main.c | 23-26 | `static inline _syscall0(int,fork)` / pause / setup / sync — 스택을 쓰지 않는 이유 주석 11-22 |
| init/main.c | 58-60 | EXT_MEM_K(0x90002), DRIVE_INFO(0x90080), ORIG_ROOT_DEV(0x901FC) — setup.s가 남긴 값 읽기 |
| init/main.c | 104-137 | main(): memory_end/buffer_memory_end 계산, 초기화 9함수, `sti()`, `move_to_user_mode()` |
| init/main.c | 138-149 | 첫 `fork()`, 자식 `init()`, 부모 `for(;;) pause();` |
| include/asm/system.h | 1-14 | move_to_user_mode: 0x17/esp/eflags/0x0f/1f push → iret → ds·es·fs·gs=0x17 |
| include/asm/system.h | 16-17 | sti/cli |
| include/unistd.h | 133-145 | `_syscall0`: `int $0x80`, eax=__NR_name |
| mm/memory.c | 43-47, 57 | LOW_MEM 0x100000, PAGING_PAGES, MAP_NR, USED 100, mem_map[] |
| mm/memory.c | 399-411 | mem_init: 1MB 이상 페이지를 USED로 채운 뒤 [start_mem,end_mem)만 0으로 |
| kernel/traps.c | 181-208 | trap_init: 0-16 트랩/시스템 게이트, 17-47 reserved, IRQ2/IRQ13 마스크 해제, 39 parallel |
| kernel/blk_drv/ll_rw_blk.c | 157-165 | blk_dev_init: request[] 32개 dev=-1 |
| kernel/chr_drv/tty_io.c | 105-109 | tty_init: rs_init + con_init |
| kernel/chr_drv/serial.c | 37-44 | rs_init: 게이트 0x23/0x24, IRQ3/4 마스크 해제 |
| kernel/chr_drv/console.c | 683-684 | con_init 끝: 게이트 0x21 키보드, IRQ1 마스크 해제 |
| kernel/chr_drv/tty_io.c | 347-349 | chr_dev_init: 빈 함수 |
| init/main.c | 76-96 | time_init: CMOS 읽기 → startup_time |
| kernel/sched.c | 46 | LATCH = 1193180/HZ |
| kernel/sched.c | 53-72 | task_union, init_task, task[], user_stack, stack_start |
| kernel/sched.c | 385-412 | sched_init: GDT TSS0/LDT0, task[1..] NULL, NT 클리어, ltr/lldt, 8253 타이머, 게이트 0x20, IRQ0 해제, 게이트 0x80 |
| fs/buffer.c | 348-381 | buffer_init: 버퍼 헤더·데이터 블록 연결(640KB-1MB 구멍 건너뜀), hash_table 초기화 |
| kernel/blk_drv/hd.c | 343-349 | hd_init: 게이트 0x2E, IRQ2/14 해제 |
| kernel/blk_drv/floppy.c | 457-462 | floppy_init: 게이트 0x26, IRQ6 해제 |
| kernel/system_call.s | 80-94 | _system_call 진입(04회차 본편, 오늘은 fork가 도달하는 곳만) |
| kernel/system_call.s | 208-219 | _sys_fork → copy_process (07회차 예고) |
| kernel/sched.c | 144-149 | sys_pause: TASK_INTERRUPTIBLE + schedule() |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도(필수) — 단계별 PE/PG/IF/CPL + 실행 주소·스택**:
  | 단계 | PE | PG | IF | CPL | CS:EIP 위치 | 스택 | 전환 원인(줄) |
  |---|---|---|---|---|---|---|---|
  | BIOS → bootsect 진입 | 0 | 0 | 1 | — (real) | 0x07c0:0 | BIOS 것 | int 0x19 |
  | bootsect 이동 후 | 0 | 0 | 1 | — | 0x9000:go | 0x9000:0xFF00 | bootsect.s:56,61-62 |
  | setup 진입 | 0 | 0 | 1 | — | 0x9020:0 | 유지 | bootsect.s:139 |
  | setup `cli` | 0 | 0 | **0** | — | | | setup.s:109 |
  | setup `lmsw` | **1** | 0 | 0 | 0 | 0x9020:… | | setup.s:191-192 |
  | `jmpi 0,8` | 1 | 0 | 0 | 0 | 0x0008:0 | 아직 없음 | setup.s:193 |
  | head `lss _stack_start` | 1 | 0 | 0 | 0 | | 0x10:user_stack 끝 | head.s:23 |
  | head setup_paging | 1 | **1** | 0 | 0 | | | head.s:214-217 |
  | main() 진입 | 1 | 1 | 0 | 0 | 0x0008:main | L6,0,0,0 위 | head.s:218 `ret` |
  | `sti()` | 1 | 1 | **1** | 0 | | | main.c:136 |
  | move_to_user_mode | 1 | 1 | 1 | **3** | 0x000f:1f | 0x17:같은 esp | system.h:2-8 |
  | fork() 진입 | 1 | 1 | 0(게이트) → 1 | 0 → 3 | | TSS esp0 | main.c:138, unistd.h:137 |
  "변경되는 데이터"는 CR0·EFLAGS·CS/SS 선택자·ESP, "유지 조건"은 다음 전환 명령까지. IF는 표시 지점 값.
- **모드·선택지 비교 1 — 커널 적재 단계가 실행되는 세그먼트/주소**: bootsect(0x07c0→0x9000) / setup(0x9020) / system(0x1000→0x0000). 각 단계의 적재자(BIOS / bootsect / bootsect+setup 이동), 크기 제한(512B / 4섹터 / SYSSIZE 0x3000 클릭), 관련 줄.
- **모드·선택지 비교 2 — 하드웨어 IRQ 0~15 전체**: setup.s:176-179에서 전부 마스크한 뒤 초기화 함수가 **열어주는** IRQ만 표시: IRQ0 타이머(sched.c:410), IRQ1 키보드(console.c:684), IRQ2 캐스케이드(traps.c:205, hd.c:347), IRQ3/4 시리얼(serial.c:43), IRQ6 플로피(floppy.c:461), IRQ13 FPU(traps.c:206), IRQ14 HD(hd.c:348). 나머지(5,7,8-12,15)는 마스크 유지. 열린 IRQ와 설치된 게이트 번호(0x20+n)·게이트 종류(intr/trap)를 같은 표에.
- **모드·선택지 비교 3 — main()이 설치하는 게이트 종류**: set_trap_gate / set_intr_gate / set_system_gate 세 매크로 전부와 어느 함수가 어느 것을 쓰는지(traps.c:185-207, sched.c:409-411, hd.c:346, floppy.c:460, serial.c:39-40, console.c:683). 02회차의 게이트 비교를 "누가 언제"로 확장.

## 120분 운영안
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문, 20회차 지도 |
| 03–06 | 12 | 디스크 이미지 배치, 메모리 지도, 적재 단계 비교 |
| 07–11 | 18 | bootsect.s: 복사·setup 적재·system 적재·jmpi |
| 12–17 | 20 | setup.s: BIOS 파라미터·cli·이동·임시 GDT·A20·8259·lmsw |
| 18–23 | 18 | head.s: 세그먼트·스택·IDT/GDT 재구성·페이징·main 호출 프레임 |
| 24–30 | 20 | main(): 메모리 경계, 초기화 9함수 범주, IRQ 비교, sti, move_to_user_mode, 첫 fork |
| 31–36 | 17 | 상태 변화도 종합 + 강사 시연 A/B/C |
| 37–40 | 10 | 관찰 vs 추론, 이해 확인, 정리·04회차 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 제목·핵심 질문 | "부트 섹터 512바이트에서 main()까지 CPU 상태는 어떻게 바뀌는가?" 네 비트(PE/PG/IF/CPL)를 오늘의 추적 대상으로 제시. | 제목 |
| 02 | 20회차 지도 | 고정 표, 03 강조. 02(표 구조)→03(표가 만들어지는 때)→04(게이트 통과). | 지도 |
| 03 | 디스크 이미지의 배치 | Makefile:41-42 `tools/build bootsect setup system`. 그림: 섹터1 bootsect(510B+0xAA55, bootsect.s:249-253) / 섹터2-5 setup(SETUPLEN 4) / 섹터6- system. | 배경 |
| 04 | 메모리 지도 (적재 전후) | 그림: 0x7c00 → 0x90000(bootsect), 0x90200(setup), 0x10000(system) → 0x00000(이동 후), 0x90000-0x901FF(BIOS 파라미터), 0x9FF00(스택). bootsect.s:34-39 상수 인용. | 배경 |
| 05 | 적재 단계 비교 | 비교 1: bootsect/setup/system — 적재자, 주소, 크기 한계, 실행 모드(16비트 real / 16비트 real / 32비트 protected), 어셈블러(as86/as86/GNU as). | 비교 |
| 06 | 추적 대상 네 비트 다시 보기 | 1회차 18장 참조표 재게시: PE(CR0.0), PG(CR0.31), IF(EFLAGS.9), CPL(CS.RPL). 오늘 표의 열 머리글. | 배경 |
| 07 | bootsect.s: 자기 복사 | bootsect.s:46-62 코드. `rep movw` 256워드, `jmpi go,INITSEG`, 스택 0x9000:0xFF00. 상태: CS 0x07c0→0x9000, SS:SP 설정. | 코드 |
| 08 | bootsect.s: setup 적재 | bootsect.s:67-79 코드. `int 0x13` ah=2, 섹터 2부터 4개를 ES:BX=0x9000:0x0200에. 실패 시 리셋·재시도 무한루프(주석 21-23). | 코드 |
| 09 | bootsect.s: "Loading system ..." | bootsect.s:92-110 코드 + 메시지 원문(244-247). `int 0x10` ah=0x13. **QEMU 캡처**: 부팅 직후 이 문자열이 찍힌 화면(각주: lab, QEMU i386). | 코드·캡처 |
| 10 | bootsect.s: system 적재 루프 | bootsect.s:151-196 read_it 흐름도(강사 참조): 64KB 경계·트랙·헤드 처리. 코드 전체를 읽지 않고 "ES가 0x1000씩 전진"만 짚는다. | 코드 |
| 11 | bootsect.s: 루트 장치와 setup 점프 | bootsect.s:117-139: root_dev가 0이면 sectors 수로 플로피 종류 결정, `jmpi 0,SETUPSEG`. 상태: CS=0x9020, 여전히 real, IF=1. | 코드 |
| 12 | setup.s: BIOS에게 묻기 | setup.s:36-105 표: 커서→[0], 확장메모리(int 0x15 ah=0x88)→[2], 비디오→[4..12], hd0→[0x80], hd1→[0x90]. main.c:58-60이 같은 주소를 읽는다는 연결. | 코드 |
| 13 | setup.s: `cli`와 system 이동 | setup.s:109 `cli`(IF=0, 이제 BIOS 인터럽트 사용 불가) → setup.s:113-126 do_move: 0x10000→0x00000 64KB씩, 0x90000 직전까지. "왜 0으로 옮기는가"(head.s:10-12 주석). | 코드 |
| 14 | setup.s: 임시 GDT·IDT | setup.s:130-134 `lidt idt_48`(limit 0) / `lgdt gdt_48`; setup.s:205-224 원문: code/data 8Mb, base 0. 02회차 head.s GDT(16Mb)와 나란히 — "표는 두 번". | 코드 |
| 15 | setup.s: A20과 8259 | setup.s:138-144 A20(8042 0xD1/0xDF); setup.s:154-179 ICW1-4로 IRQ를 0x20-0x2F로 옮기고 마스크 0xFF. `.word 0x00eb,0x00eb` = jmp $+2 지연. | 코드 |
| 16 | setup.s: `lmsw`와 `jmpi 0,8` | setup.s:191-193 3줄. 상태: PE=1, 그 다음 far jump로 CS=0x0008(임시 GDT 1번), EIP=0 → 32비트 코드. 1회차 25-26장 복습. | 코드 |
| 17 | 상태도(중간): real → protected | BIOS~setup 끝까지의 PE/PG/IF/CPL 행만 표시. 전환 원인 줄 번호. "CPL은 real mode에서 정의되지 않음"을 '—'로. | 상태도 |
| 18 | head.s: 첫 32비트 명령 | head.s:17-23: ds/es/fs/gs=0x10, `lss _stack_start,%esp`(sched.c:67-72 user_stack 끝, ss=0x10). 상태: 커널 스택 생김. | 코드 |
| 19 | head.s: IDT/GDT 다시 만들기 | head.s:24-31, 78-93, 105-107. setup_idt는 256개 전부 ignore_int(0x8E00), setup_gdt는 `lgdt`뿐. 재로드 이유(02회차 상태도 1). 그 뒤 A20 검사 루프(33-36). | 코드 |
| 20 | head.s: CR0와 x87 | head.s:43-49, 54-65: `andl $0x80000011`(PG,PE,ET 보존), `orl $2`(MP), check_x87. CR0 전체 값이 FPU 유무로 달라짐 — 시연에서 관찰할 값. | 코드 |
| 21 | head.s: main 호출 프레임 | head.s:135-144 코드: `pushl $0`×3(main 인수), `pushl $L6`(복귀), `pushl $_main`, `jmp setup_paging`. setup_paging의 `ret`(218)이 `_main`을 pop → main 진입. "call이 아니라 ret로 들어간다". | 코드 |
| 22 | head.s: setup_paging | head.s:198-218 코드: pg_dir(0x0)~pg3 5페이지 클리어, pg_dir[0..3]=pgN+7, 0xfff007부터 거꾸로 채움(16MB identity), CR3=0, CR0.PG=1. 그림: pg_dir이 startup 코드를 덮어씀(head.s:10-12). 상태: PG=1. | 코드 |
| 23 | 상태도(중간): head.s 구간 | PE=1 유지, PG 0→1(217), IF 0 유지, CPL 0, 스택 생성(23), CS 0x0008 유지. | 상태도 |
| 24 | main(): setup이 남긴 값 읽기와 메모리 경계 | main.c:58-60, 110-122: ROOT_DEV, drive_info, memory_end=1MB+EXT_MEM_K, 상한 16MB, buffer_memory_end 1/2/4MB 규칙. 그림: [0,1MB) 커널 / [1MB,buffer_end) 버퍼 / [main_memory_start,memory_end) 페이지 풀. | 코드 |
| 25 | main(): 초기화 9함수 범주표 | main.c:126-135 순서대로: 메모리(mem_init) / 게이트(trap_init) / 장치 표(blk_dev_init, chr_dev_init=빈 함수, tty_init) / 시간(time_init) / 스케줄러(sched_init) / 버퍼(buffer_init) / 블록 장치(hd_init, floppy_init). 각 함수의 "채우는 자료구조" 한 칸씩. | 배경 |
| 26 | mem_init과 trap_init | memory.c:399-411: mem_map 전부 USED(100) → [start,end)만 0. traps.c:181-208: 0-16 개별, 17-47 reserved, 45 irq13, 39 parallel; IRQ2/13 해제. | 코드 |
| 27 | sched_init | sched.c:385-412: GDT 4·5번 TSS0/LDT0(02회차 30장 캡처 재사용), task[1..63]=NULL, NT 클리어, `ltr(0)`/`lldt(0)`, 8253 LATCH(sched.c:46), 게이트 0x20(timer), IRQ0 해제, 게이트 0x80(system_call, DPL3). | 코드 |
| 28 | 비교 2: IRQ 0~15 전체와 열리는 순서 | 표 16행: 마스크 초기값(setup.s:176-179 전부 1) → 어느 함수가 어느 비트를 0으로(traps/sched/con/rs/hd/floppy). 게이트 번호·종류. 미사용 IRQ 명시. | 비교 |
| 29 | 비교 3: main()이 설치하는 게이트 3종 | set_trap_gate(15,dpl0) / set_intr_gate(14,dpl0) / set_system_gate(15,dpl3) — 사용 함수·벡터 목록. "왜 timer는 intr, 키보드는 trap인가"는 04·17회차로 넘김(사실만 표시). | 비교 |
| 30 | buffer_init·hd_init·floppy_init | buffer.c:348-381: 헤더는 앞에서, 데이터는 buffer_end에서 거꾸로, 640KB-1MB 구멍 회피(372-373); hd.c:343-349, floppy.c:457-462: request_fn 등록 + 게이트 + IRQ 해제. 상세는 13회차. | 코드 |
| 31 | `sti()`와 move_to_user_mode | main.c:136-137, system.h:1-14, 16. iret 프레임 그림(0x17, esp, eflags, 0x0f, 1f). 상태: IF=1, CPL 0→3, CS 0x0008→0x000f, SS 0x10→0x17, ESP 값 그대로(같은 user_stack). | 코드 |
| 32 | 첫 fork()와 pause() | main.c:23-26 inline `_syscall0`(unistd.h:133-145 `int $0x80`), main.c:138-148. 왜 inline인가(main.c:11-22 주석: 커널 공간 fork는 COW 없음 → 스택 사용 금지). system_call.s:208-219 → copy_process는 07회차. sys_pause(sched.c:144-149). | 코드 |
| 33 | 상태 변화도(종합): 부트 섹터에서 fork까지 | 위 12행 표 전체. PE/PG/IF/CPL + CS:EIP + 스택 + 전환 원인 줄. 각 비트가 바뀌는 횟수를 세어 본다(PE 1회, PG 1회, IF 2회, CPL 1회). | 상태도 |
| 34 | 시연 A: QEMU `-S` 직후부터 setup까지 | 캡처: QEMU 모니터 `info registers`를 (1) 정지 직후, (2) `b *0x7c00` 중단, (3) `b *0x90200`(setup) 중단에서 — `CR0=00000010`(PE=0), EFL의 IF, CS 값 변화. 각주: 모니터 출력은 QEMU 형식. | 시연·캡처 |
| 35 | 시연 B: PE·PG 켜지는 순간 | GDB `b *0x0`(head 시작, 페이징 전) → `p/x $cr0` → `b *setup_paging+N`(`ret` 직전) → `si` → `p/x $cr0` 비트31. 모니터 `info registers`의 `CR0=8000xxxx` 대조. 대체: 사전 캡처. | 시연·캡처 |
| 36 | 시연 C: main → sti → 사용자 모드 → fork | `b main`, `b *(move_to_user_mode 직후 1f 라벨)` 또는 main.c:138 줄 중단 → `info registers`: eflags IF=1, cs=0x000f, ss=0x0017; `x/8xw $esp`. `si`로 `int $0x80` 통과 직후 cs=0x0008, esp=TSS esp0 근처. | 시연·캡처 |
| 37 | 관찰 vs 추론 | 캡처로 본 것(CR0, CS/SS, EFLAGS, 스택 덤프) / 추론한 것(BIOS 내부, int 0x13 동작, CPU 내부 캐시, iret의 권한 검사). lab과 src 차이(심볼·줄 번호). | 배경 |
| 38 | 이해 확인 질문 | 6문항, 정답 포함(아래). | 질문 |
| 39 | 정리 | 세 단계·두 번의 GDT·네 비트의 전환 횟수·main의 9함수·첫 fork. 핵심 질문의 답: "PE는 setup.s:192, PG는 head.s:217, IF는 setup.s:109에서 0·main.c:136에서 1, CPL은 system.h:8에서 3". | 정리 |
| 40 | 04회차 예고 | "write(1, ...) 한 줄이 어떻게 커널 코드에 도착하고 돌아오는가?" — 오늘 설치한 게이트 0x80을 통과하는 순간. | 정리 |

## 강사 시연
- **A. 실주소 모드 구간 관찰** (34장)
  - 명령: `qemu-system-i386 ... -s -S` + QEMU 모니터(`-monitor stdio` 또는 Ctrl-Alt-2). GDB `target remote :1234` → `b *0x7c00` → `c` → 모니터 `info registers`; `b *0x90200` → `c` → 모니터 `info registers`.
  - 관찰: `CR0=` 비트0=0, `EFL=` IF 비트(0x200), `CS =07c0`/`9020`, `SS:SP`.
  - 기대 출력: 0x7c00에서 CS=0x07c0(또는 BIOS에 따라 0000:7c00), 0x90200에서 CS=0x9020, 스택 0x9000:0xFF00(bootsect.s:61-62). IF=1(아직 cli 전).
  - 대체: 사전 캡처 3장(기존 기록 표시). 주의: BIOS(SeaBIOS)가 0x7c00으로 점프하는 방식은 BIOS 구현에 따라 CS:IP 표기가 다를 수 있음을 각주.
- **B. PE·PG 전환 순간** (35장)
  - 명령: `b *0x0`(head.s startup_32, setup.s:193 직후) → `c` → `p/x $cr0`(비트0=1, 비트31=0); `b *setup_paging`(lab 심볼) → `c` → `si`를 `ret`(head.s:218) 직전까지 → `p/x $cr0` → 비트31=1.
  - 관찰: CR0 비트0, 비트31; CR3=0; 그 다음 `si` 한 번으로 EIP가 `main`이 되는지(ret이 _main을 pop).
  - 기대 출력: cr0 하위 바이트 0x11 또는 0x13/0x15(FPU 여부, head.s:43-61), 페이징 후 0x8000xxxx. 전체 값은 관찰 결과로만.
  - 대체: 사전 캡처. 주소 0 근처는 페이징 후 pg_dir로 덮이므로(head.s:10-12) 중단점은 반드시 페이징 전에 소비하고 삭제(`d`).
- **C. main → 사용자 모드 → 첫 fork** (36장)
  - 명령: `b main` → `c` → `info registers`(cs 0x0008, IF=0) → `b init/main.c:138`(lab 줄 번호 확인) → `c` → `info registers`(cs 0x000f, ss 0x0017, IF=1) → `x/8xw $esp` → `si`로 `int $0x80` 진입 → `info registers`(cs 0x0008, esp가 init_task 페이지 끝 근처, sched.h:128 esp0).
  - 관찰: CPL 전환이 CS 하위 2비트로 보임; ESP가 move_to_user_mode 전후로 **같은 값**(system.h:2,4)이고 int 0x80 뒤에만 esp0로 바뀜.
  - 기대 출력: 위. `fork` 내부(copy_process)로는 들어가지 않고 `finish`로 빠져나와 eax(부모 0이 아님)만 확인.
  - 대체: 사전 캡처 3장.
- 공통 각주: "lab/(yuan-xy/Linux-0.11 기반 수정본), QEMU i386 TCG, SeaBIOS. 줄 번호·심볼은 lab 기준, 슬라이드 인용은 src/ 원본."

## 이해 확인 질문과 정답
1. bootsect가 자신을 0x90000으로 옮기는 이유는? — system을 0x10000부터 적재하고 setup이 다시 0x00000으로 옮길 때 자리를 비우기 위해(bootsect.s:10-11 주석, setup.s:113-126).
2. PE 비트를 1로 만드는 명령과 파일:줄은? — `lmsw ax`, setup.s:192. 그 직후 `jmpi 0,8`로 32비트 코드 세그먼트 진입(193).
3. GDT를 두 번 만드는 이유는? — setup.s:205-216 임시 표는 0x9xxxx에 있어 버퍼 영역에 덮일 수 있고 8Mb 한계; head.s:234-238이 커널 이미지 안의 16Mb 표로 교체(head.s:96-103 주석, 02회차).
4. main()은 call로 호출되는가? — 아니오. head.s:140 `pushl $_main` 뒤 setup_paging의 `ret`(218)이 pop하여 진입. 복귀 주소는 L6 무한루프(142-143).
5. IF가 0에서 1이 되는 지점은? — main.c:136 `sti()`. 그 전에는 setup.s:109 `cli` 이후 줄곧 0 (8259 마스크도 0xFF, setup.s:176-179).
6. move_to_user_mode 뒤 ESP 값은 바뀌는가? — 아니오. 현재 esp를 push했다가 iret으로 그대로 복원(system.h:2,4). SS만 0x10→0x17. 커널 스택(esp0)은 다음 인터럽트/시스템 콜 때 TSS에서 로드.

## 처음 등장하는 용어
부트 섹터 서명 0xAA55, `int 0x13`/`int 0x10`/`int 0x15`(BIOS 서비스), INITSEG/SETUPSEG/SYSSEG, `jmpi`, A20, 8042, 8259A(ICW, 마스크), `lmsw`, identity mapping, pg_dir/pg0~pg3, CR3, `lss`, user_stack/stack_start, task_union, mem_map, request[], buffer_head, LATCH/8253, `_syscall0`, inline 시스템 콜, COW(예고만).

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "CPL은 real mode에서 0"이라고 말하지 않는다. real mode에는 권한 수준이 없다('—').
- `lmsw` 직후 바로 32비트 코드가 실행된다고 말하지 않는다. `jmpi 0,8`로 CS를 다시 로드해야 한다(1회차 25장).
- setup.s:109 `cli` 전까지 IF=1이지만 "BIOS 인터럽트 핸들러가 setup에서도 계속 동작한다"고 말하지 않는다(cli 뒤 BIOS 사용 불가, setup.s:181-182 주석).
- head.s의 CR0 전체 값을 단정하지 않는다(FPU 유무, head.s:43-61). 관찰 결과로만 말한다.
- "main()이 반환하면 재부팅"이라고 말하지 않는다. L6 무한루프(head.s:142-143)에 머문다.
- 첫 fork의 실패 처리는 없다(main.c:138 주석). 실패 시 어떻게 되는지 추측해서 말하지 않는다.
- move_to_user_mode는 새 프로세스·새 스택을 만들지 않는다. task 0이 자기 user_stack을 CPL3에서 계속 쓴다.
- `chr_dev_init`은 빈 함수(tty_io.c:347-349)임을 숨기지 않는다.
- QEMU 모니터 `info registers`와 GDB `info registers`는 형식이 다르다. 캡처에 어느 쪽인지 표기한다.
- 0.11의 identity mapping을 "현대 커널도 같다"고 말하지 않는다(19회차 비교).

---

# 04. 인터럽트·예외·시스템 콜

## 핵심 질문
`write(1, ...)` 한 줄이 어떻게 커널 코드에 도착하고 돌아오는가?

## 학습 목표 (3~5개)
1. IDT 항목(게이트)이 "번호 → 커널 진입점 + 권한 조건"을 저장하는 표임을 설명하고, `set_intr_gate`/`set_trap_gate`/`set_system_gate`의 차이를 비트(type, DPL) 수준에서 말한다.
2. `int $0x80`이 CPU에 일으키는 상태 변화(CPL 3→0, SS:ESP 교체, 프레임 push)를 스택 그림으로 그린다.
3. `lib/write.c` → `_syscall3` → `_system_call` → `sys_call_table[4]` → `sys_write` → `ret_from_sys_call` → `iret`까지 호출 순서를 소스 줄 번호와 함께 추적한다.
4. 하드웨어 인터럽트(타이머·키보드), CPU 예외(0~16), 소프트웨어 인터럽트(0x80)가 **같은 IDT 메커니즘**을 쓰되 진입 코드(`asm.s`/`system_call.s`)와 복귀 경로가 다른 이유를 설명한다.
5. GDB에서 `system_call`에 멈춰 `int 0x80`이 쌓은 프레임(EIP/CS/EFLAGS/OLDESP/OLDSS)을 직접 읽는다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| `lib/write.c` | 7–10 | `#define __LIBRARY__` 후 `_syscall3(int,write,int,fd,const char *,buf,off_t,count)` 한 줄 |
| `include/unistd.h` | 60–64 | `__NR_setup`=0 … `__NR_write`=4 |
| `include/unistd.h` | 133–144 | `_syscall0` (`int $0x80`, `"=a"(__res)`, `"0"(__NR_##name)`) |
| `include/unistd.h` | 172–183 | `_syscall3` (`"b"`,`"c"`,`"d"` 로 인자 전달, 음수면 `errno=-__res; return -1`) |
| `include/linux/sys.h` | 74–86 | `fn_ptr sys_call_table[]` — 인덱스 4가 `sys_write` |
| `include/asm/system.h` | 22–31 | `_set_gate(gate_addr,type,dpl,addr)` — `0x8000+(dpl<<13)+(type<<8)`, 선택자 `0x0008` |
| `include/asm/system.h` | 33–40 | `set_intr_gate`(type 14, DPL 0) / `set_trap_gate`(15, 0) / `set_system_gate`(15, 3) |
| `include/asm/system.h` | 1–14 | `move_to_user_mode()` — iret로 처음 CPL 3로 내려가는 프레임 (복습용) |
| `boot/head.s` | 78–93 | `setup_idt` — 256개 항목 전부 `ignore_int`로 채우고 `lidt` |
| `boot/head.s` | 150–170 | `ignore_int` — "Unknown interrupt" 출력 후 iret |
| `boot/head.s` | 222–224, 232 | `idt_descr`, `_idt: .fill 256,8,0` |
| `kernel/traps.c` | 181–208 | `trap_init` — 0~16번 예외 게이트, 17~47 `reserved`, 45번 `irq13`, 39번 `parallel_interrupt` |
| `kernel/traps.c` | 63–85 | `die()` (68–70 printk) — EIP/EFLAGS/ESP 출력 후 `do_exit(11)` |
| `kernel/traps.c` | 87–100 | `do_double_fault`/`do_general_protection`/`do_divide_error` |
| `kernel/asm.s` | 19–51 | `_divide_error` + `no_error_code` 공통 경로(오류 코드 없는 예외) |
| `kernel/asm.s` | 97–129 | `_double_fault` + `error_code` 공통 경로(오류 코드 있는 예외) |
| `kernel/asm.s` | 131–145 | `invalid_TSS`/`segment_not_present`/`stack_segment`/`general_protection` 진입 |
| `mm/page.s` | 14–40 | `_page_fault` — CR2 읽어 `do_no_page`/`do_wp_page` 분기 (08·09회차 예고) |
| `kernel/sched.c` | 385–412 | `sched_init` — 409 `set_intr_gate(0x20,&timer_interrupt)`, 410 PIC 마스크 해제, 411 `set_system_gate(0x80,&system_call)` |
| `kernel/system_call.s` | 17–31 | `ret_from_system_call` 시점 스택 배치 주석 |
| `kernel/system_call.s` | 35–53 | `EAX`…`OLDSS` 오프셋, `state`/`counter`/`signal`/`blocked` task_struct 오프셋 |
| `kernel/system_call.s` | 61 | `nr_system_calls = 72` |
| `kernel/system_call.s` | 72–78 | `bad_sys_call`(eax=-1, iret), `reschedule`(ret_from_sys_call push 후 `jmp _schedule`) |
| `kernel/system_call.s` | 80–100 | `_system_call` — 범위 검사, ds/es/fs 설정, `call _sys_call_table(,%eax,4)`, state/counter 검사 |
| `kernel/system_call.s` | 101–128 | `ret_from_sys_call` — task[0]·CPL·SS 검사, 시그널 처리, pop 7개 후 `iret` |
| `kernel/system_call.s` | 176–197 | `_timer_interrupt` — `incl _jiffies`, EOI, `call _do_timer`, `jmp ret_from_sys_call` |
| `fs/read_write.c` | 83–103 | `sys_write` — fd 검사, pipe/char/blk/reg 분기 |
| `fs/char_dev.c` | 95 | `rw_char` 선언 지점(17회차에서 상세) |
| `init/main.c` | 137, 151–160 | `move_to_user_mode()`; `printf`가 `write(1,printbuf,…)` 호출 |
| `kernel/chr_drv/console.c` | 683–684 | 참고: 키보드 IRQ1 = `set_trap_gate(0x21,&keyboard_interrupt)` + PIC 마스크 |
| `kernel/chr_drv/serial.c` | 39–43 | 참고: 시리얼 IRQ3/4 = `set_intr_gate(0x24/0x23,…)` |
| `kernel/blk_drv/hd.c` | 346–348 | 참고: 하드디스크 IRQ14 = `set_intr_gate(0x2E,&hd_interrupt)` |
| `kernel/blk_drv/floppy.c` | 460–461 | 참고: 플로피 IRQ6 = `set_trap_gate(0x26,&floppy_interrupt)` |
| `kernel/signal.c` | 82 | `do_signal` 시그니처(12회차에서 상세; `ret_from_sys_call`에서 호출됨만 언급) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수 1장, 슬라이드 18)**: 한 태스크의 "실행 문맥" 상태 — `사용자(CPL3, SS=0x17)` → `[int 0x80]` → `커널 진입 프레임만 있음(CPL0, SS=0x10, ESP=tss.esp0 기준)` → `[push ds/es/fs/edx/ecx/ebx]` → `커널 C 호출 가능` → `[call sys_write]` → `C 함수 실행` → `[ret; pushl %eax]` → `ret_from_sys_call` → `[pop 7개 + iret]` → `사용자(CPL3)`. 각 화살표에 변하는 데이터(ESP, CS, DS, EAX)와 유지 조건(IF, 커널 스택 위치)을 적는다.
- **모드·선택지 비교 (필수 1장, 슬라이드 11)**: 범위 = "IDT에 넣을 수 있는 게이트 종류"로 한정. 선택지: 인터럽트 게이트(type 14) / 트랩 게이트(type 15) / 태스크 게이트(type 5). 비교 축: 0.11 사용 여부, IF 자동 클리어 여부, DPL, 사용하는 매크로, 관련 소스. 태스크 게이트는 "0.11은 사용 안 함"으로 명시.
- **보조 비교 (슬라이드 12)**: 범위 = "게이트 DPL" — DPL 0(사용자 `int n` 금지, #GP) vs DPL 3(허용). `set_system_gate`를 쓴 번호는 3,4,5,0x80 네 개뿐임을 `trap_init`/`sched_init`에서 확인.
- **보조 비교 (슬라이드 24)**: 범위 = "IDT 진입 후 레지스터 저장 코드" — `system_call.s`(syscall·timer) / `asm.s no_error_code` / `asm.s error_code` / `page.s` 네 경로의 push 목록·호출 규약·복귀 경로. CPU 모드·권한 비교와 섞지 않는다.

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문, 20회차 지도에서 위치(03 초기화 뒤, 05 libc·errno 앞) |
| 03–07 | 15 | 배경: 사용자 코드는 왜 커널 함수를 직접 못 부르는가, 이벤트 세 종류, IDT 복습 |
| 08–12 | 18 | 게이트 설명자 비트, `_set_gate` 매크로, 게이트 종류 비교, DPL 비교 |
| 13–17 | 20 | `write()` 사용자 쪽: `_syscall3` 전개, `__NR_write`, `int $0x80`이 쌓는 프레임 |
| 18–23 | 20 | 상태 변화도, `_system_call` 한 줄씩, `sys_call_table`, `sys_write`, `ret_from_sys_call`, iret |
| 24–28 | 15 | 예외·하드웨어 인터럽트 경로 비교: `asm.s`, `trap_init`, `timer_interrupt`, PIC |
| 29–36 | 20 | 강사 시연 A/B/C (GDB 프레임 관찰, `sys_write` 반환값, 0으로 나누기 예외) + 캡처 |
| 37–40 | 5 | 질문의 답, 오해 정리 |
| 41–42 | 2 | 이해 확인 질문, 정리·05 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 04. 인터럽트·예외·시스템 콜 | 제목과 핵심 질문 "`write(1, ...)` 한 줄이 어떻게 커널 코드에 도착하고 돌아오는가?". 오늘 끝에 GDB 화면으로 답한다고 예고. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 04 강조. 03(초기화: `trap_init`/`sched_init`이 IDT를 채움)과의 연결선, 05(같은 `int $0x80`을 사용자 프로그래머 쪽에서 본다: libc 래퍼·errno)와 06(타이머 인터럽트가 스케줄러를 부름)으로 이어지는 화살표. | 지도 |
| 03 | 왜 `call sys_write`가 안 되는가 | 사용자 CS=0x0f(LDT, CPL3)에서 커널 코드 세그먼트 0x08(DPL0)로의 far call은 #GP. CPL이 낮은 쪽으로 가려면 CPU가 허락한 통로(게이트)만 가능. 1~2회차의 CPL/DPL 표 재사용. | 배경 |
| 04 | 세 가지 진입 원인 | 하드웨어 인터럽트(장치·PIC, 번호 0x20~0x2F), CPU 예외(0~16, 명령 실행 중 발생), 소프트웨어 인터럽트(`int n` 명령, 0x80). 공통점: 번호 하나로 IDT를 찾는다. 차이: 발생 시점과 오류 코드 유무. | 배경 |
| 05 | IDT 한 항목 = 8바이트 게이트 | 2회차 IDT 복습. `boot/head.s:232` `_idt: .fill 256,8,0`, `idt_descr`(222–224), `setup_idt`(78–93)가 256개 전부 `ignore_int`로 채움. 그림: 선택자 0x0008 + 오프셋 + P/DPL/type 비트. | 코드 |
| 06 | `ignore_int`: 기본 핸들러 | `boot/head.s:150–170` 코드. "Unknown interrupt" 출력 후 iret. 수업 시작 시 모든 번호가 여기로 간다는 점 → 이후 `trap_init`/`sched_init`/장치 init이 덮어씀. | 코드 |
| 07 | 누가 언제 IDT를 덮어쓰는가 | `init/main.c:127` `trap_init()`, `:132` `sched_init()`, `tty_init`→`con_init`(`console.c:683`), `rs_init`(`serial.c:39–40`), `hd_init`(`hd.c:346`), `floppy_init`(`floppy.c:460`). 표: 번호 / 매크로 / 핸들러 / 파일:줄. | 코드 |
| 08 | `_set_gate` 매크로 해부 | `include/asm/system.h:22–31`. `"a"(0x00080000)` + `movw %dx,%ax` → 하위 4바이트 = 선택자 0x0008 ‖ 오프셋 하위 16비트. 상위 4바이트 = 오프셋 상위 16비트 ‖ `0x8000+(dpl<<13)+(type<<8)`. 비트 그림으로 P=1, DPL, type 위치 표시. | 코드 |
| 09 | 세 매크로의 차이는 두 숫자뿐 | `system.h:33–40`. `set_intr_gate` = (14,0), `set_trap_gate` = (15,0), `set_system_gate` = (15,3). type 14 vs 15 = 진입 시 IF 클리어 여부, DPL 0 vs 3 = 사용자 `int n` 허용 여부. | 코드 |
| 10 | 게이트 설명자 비트 배치 | 상위 워드 `0x8E00`(intr, DPL0) / `0x8F00`(trap, DPL0) / `0xEF00`(trap, DPL3) 계산 과정. `head.s:82`의 `$0x8E00`과 `_set_gate`의 식이 같은 값을 만든다는 것을 확인. | 코드 |
| 11 | 비교: IDT 게이트 종류 | 범위 = IDT에 넣을 수 있는 게이트. 표: 인터럽트 게이트(type 14) — 0.11 사용(0x20 타이머, 0x23/0x24 시리얼, 0x2E hd), 진입 시 IF=0 / 트랩 게이트(type 15) — 사용(예외 0~16, 0x21 키보드, 0x26 플로피, 0x80), IF 유지 / 태스크 게이트(type 5) — 0.11 미사용, TSS 전환. 각 행에 관련 소스 줄. | 비교 |
| 12 | 비교: 게이트 DPL 0 vs 3 | 범위 = 게이트 DPL. DPL0: 사용자 모드 `int n` 실행 시 #GP(13번) — 장치 IRQ·대부분 예외. DPL3: 허용 — `trap_init:188–190` int3/overflow/bounds, `sched_init:411` 0x80. 하드웨어 발생 인터럽트는 DPL 검사를 하지 않는다는 점 명시. | 비교 |
| 13 | 사용자 쪽 출발점: `lib/write.c` | `lib/write.c:7–10` 전체(4줄). `#define __LIBRARY__`가 `unistd.h:58`의 `#ifdef __LIBRARY__` 블록을 연다. `write`라는 함수는 매크로 전개 결과임을 보임. | 코드 |
| 14 | `_syscall3` 전개 | `include/unistd.h:172–183`. 전개 결과를 손으로 쓴 C 코드: `int write(int fd,const char *buf,off_t count){ long __res; asm("int $0x80":"=a"(__res):"0"(4),"b"(fd),"c"(buf),"d"(count)); ... }`. 레지스터 약속 표: EAX=번호, EBX/ECX/EDX=인자 1/2/3. | 코드 |
| 15 | `__NR_write = 4` 와 표의 4번 칸 | `unistd.h:60–64`와 `sys.h:74–75`를 나란히. `sys_call_table[4] == sys_write`. `system_call.s:61` `nr_system_calls = 72` = 표 길이(0~71, 마지막 `sys_setregid`=71, `unistd.h:131`). | 코드 |
| 16 | `int $0x80` 실행 순간 CPU가 하는 일 | 그림: IDT[0x80] 읽기 → DPL3 ≥ CPL3 통과 → TSS에서 ss0/esp0 로드(06회차의 `tss.esp0`) → 커널 스택에 SS, ESP, EFLAGS, CS, EIP 5개 push → CS=0x08, EIP=`_system_call`. 트랩 게이트이므로 IF 유지. | 배경 |
| 17 | 프레임 그림: `system_call.s:17–31` | 주석에 적힌 12개 슬롯을 그대로 그림으로. 위 5개(EIP~OLDSS)는 CPU가, 아래 7개(DS~EAX)는 코드가 push. `OLDESP = 0x28`, `OLDSS = 0x2C` 오프셋 정의(`:35–46`). GDB 시연에서 이 그림과 `x/12xw $esp`를 대조할 것 예고. | 코드 |
| 18 | 상태 변화도: 한 번의 시스템 콜 | 상태: 사용자 실행(CPL3, SS 0x17) → 커널 진입 프레임(CPL0, SS 0x10, 레지스터 미저장) → 커널 C 호출 가능(DS/ES=0x10, FS=0x17) → `sys_write` 실행 중 → 반환값 스택 저장(`pushl %eax`) → `ret_from_sys_call`(시그널 검사) → 사용자 실행. 각 전환의 원인 명령, 변경 데이터(ESP/CS/DS/EAX), 유지 조건(IF, 커널 스택 = task 페이지 끝). | 상태도 |
| 19 | `_system_call` 한 줄씩 (1) | `system_call.s:80–94`. 81–82 범위 검사→`bad_sys_call`(72–74, eax=-1). 83–88 push ds/es/fs/edx/ecx/ebx — "ebx,ecx,edx를 push하는 것이 C 인자 전달". 89–93 ds/es=0x10, fs=0x17. 94 `call _sys_call_table(,%eax,4)` = `sys_call_table[eax]()`. | 코드 |
| 20 | `sys_write`에 도착 | `fs/read_write.c:83–103`. 인자 `(fd,buf,count)` = 스택의 ebx/ecx/edx. fd 1 → `current->filp[1]` → 문자 장치면 `rw_char(WRITE,…)`(`:95–96`) → 17회차. 반환값은 EAX로 돌아옴. 오늘은 분기 조건만, 내부는 보지 않음. | 코드 |
| 21 | `_system_call` 한 줄씩 (2) | `system_call.s:95–100`. 95 `pushl %eax`(반환값 저장, 프레임 슬롯 EAX). 96–100 `current->state != 0` 또는 `counter == 0`이면 `reschedule`(76–78: ret_from_sys_call을 push하고 `jmp _schedule`) → 06회차 연결. | 코드 |
| 22 | `ret_from_sys_call` | `system_call.s:101–128`. 102–104 task[0]이면 건너뜀. 105–108 CS=0x0f, OLDSS=0x17 — "사용자에서 왔을 때만 시그널 처리". 109–120 `signal & ~blocked` 최하위 비트 → `do_signal`(12회차). 121–128 pop 7개 → `iret`. | 코드 |
| 23 | `iret`가 되돌리는 것 | iret는 EIP/CS/EFLAGS를 pop하고 CPL이 바뀌면 ESP/SS도 pop. 범용 레지스터는 되돌리지 않음 → 그래서 121–127의 pop이 먼저. EAX만은 `sys_write` 반환값으로 바뀐 채 돌아감 → `_syscall3`의 `__res`. | 코드 |
| 24 | 비교: 진입 후 레지스터 저장 코드 4종 | 범위 = IDT 진입 직후 저장 코드. `system_call.s _system_call`(ds/es/fs/edx/ecx/ebx, eax는 반환값 슬롯) / `_timer_interrupt`(176–183, eax까지 push) / `asm.s no_error_code`(19–39, 전 레지스터 + 가짜 오류코드 0) / `asm.s error_code`(97–117, CPU가 push한 오류코드를 eax로 교환) / `page.s`(14–27, CR2 push). 복귀: syscall·timer는 `ret_from_sys_call`, 나머지는 자체 pop+iret. | 비교 |
| 25 | `trap_init`: 예외 0~16 | `kernel/traps.c:181–208`. 표: 0 divide_error, 3/4/5 system_gate, 7 device_not_available(system_call.s:148), 13 general_protection, 14 page_fault(page.s), 16 coprocessor_error. 17~47을 `reserved`로 채운 뒤 45(irq13), 39(parallel)만 덮음(202–207). | 코드 |
| 26 | 오류 코드 있는 예외 vs 없는 예외 | `asm.s:19–51`(no_error_code: `pushl $0`으로 가짜 코드)과 `97–129`(error_code: `xchgl %eax,4(%esp)`). 둘 다 `lea 44(%esp)`로 프레임 포인터를 두 번째 인자로 → `do_xxx(long esp, long error_code)`(traps.c:87–100). 8/10/11/12/13/14가 오류 코드 있는 쪽. | 코드 |
| 27 | `die()`: 예외의 끝 | `traps.c:63–85`. esp[0..4] = EIP, CS, EFLAGS, ESP, SS 출력 → 17장 프레임 그림의 상위 5슬롯과 같은 배치. 마지막 `do_exit(11)`. 시연 C에서 실제 출력과 대조. | 코드 |
| 28 | 하드웨어 인터럽트: 타이머와 PIC | `sched.c:406–410` 8253 설정(LATCH=`1193180/HZ`, sched.c:46), `set_intr_gate(0x20,…)`, `outb(inb_p(0x21)&~0x01,0x21)` = IRQ0 마스크 해제. `system_call.s:176–197` `_timer_interrupt`: 189 `incl _jiffies`, 190–191 EOI(0x20→포트 0x20), 192–194 CS 하위 2비트 = CPL을 `do_timer` 인자로. 상세는 06회차. | 코드 |
| 29 | 시연 환경 | `lab/` QEMU i386 + GDB 원격(`target remote`). `src/` 줄 번호와 `lab/` 빌드 심볼은 별개임을 각주(심볼 접두 `_` 유무는 lab 빌드 기준). 실패 시 사전 캡처 사용. | 시연 |
| 30 | 시연 A: `break system_call` | 셸에서 `echo hi` 실행 → `system_call`에서 정지. `p/x $eax`(=4 기대), `p/x $ebx`(=1), `p/x $cs`(=0x8), `p/x $ss`(=0x10). | 시연 |
| 31 | 캡처 A-1: 진입 직후 레지스터 | GDB 로그 캡처. 각주: lab 빌드, 수정 없음, QEMU `-s -S`. 관찰: EAX=4=`__NR_write`, ECX=버퍼 주소(사용자 선형 주소), EDX=길이. | 캡처 |
| 32 | 캡처 A-2: `x/5xw $esp` | 진입 직후 커널 스택 5워드 = EIP, CS(0x0f), EFLAGS, OLDESP, OLDSS(0x17). 17장 그림과 나란히. "CS 하위 2비트 = 3 = 왔던 곳의 CPL"을 강조. | 캡처 |
| 33 | 시연 B: `sys_write` 반환과 `ret_from_sys_call` | `break sys_write` → `finish` → `p $eax`(쓴 바이트 수 기대). `break ret_from_sys_call` → `x/12xw $esp`로 12슬롯 전체 확인, EAX 슬롯 = 반환값. `stepi`로 `iret` 직후 `p/x $cs`=0x0f, `p/x $ss`=0x17. | 시연 |
| 34 | 캡처 B: iret 전후 | iret 직전/직후 레지스터 캡처 두 장 나란히. 변한 것: CS, SS, ESP, EIP. 안 변한 것: EAX(반환값). 각주: 환경·수정 여부. | 캡처 |
| 35 | 시연 C: 예외 — 0으로 나누기 | 사용자 프로그램(lab에 미리 넣은 `div0` 또는 셸에서 재현 가능한 것)으로 #DE 유발. `break do_divide_error` → `p/x *(long*)esp@5`로 EIP/CS/EFLAGS/ESP/SS, 콘솔의 `die()` 출력과 대조. 대체: 사전 캡처. | 시연 |
| 36 | 캡처 C: `divide error: 0000` | QEMU 콘솔 캡처(`traps.c:68–70` 출력 형식). EIP의 세그먼트 0x000f, SS 0x0017 확인. 각주: 테스트 프로그램은 lab 추가분(원본 src에 없음). | 캡처 |
| 37 | 질문의 답: `write(1,…)`의 왕복 | 한 장 흐름도: `write()`(lib) → `int $0x80` → IDT[0x80] → `_system_call` → `sys_call_table[4]` → `sys_write` → `pushl %eax` → `ret_from_sys_call` → `iret` → `__res`. 각 화살표에 파일:줄. | 정리 |
| 38 | 같은 메커니즘, 다른 세 입구 | 소프트웨어 `int 0x80`(사용자가 원함, DPL3) / 예외(CPU가 강제, 오류 코드 가능, `die`) / 하드웨어 IRQ(장치가 원함, PIC EOI 필요, 사용자 복귀 시 스케줄 가능). 오늘 본 소스를 세 열로 정리. | 정리 |
| 39 | 흔한 오해 바로잡기 | "`int 0x80`이 함수 호출이다"(아니다: 스택·CPL·세그먼트가 바뀐다), "iret가 모든 레지스터를 복원한다"(5개만), "트랩 게이트는 인터럽트 끔"(반대), "예외=에러"(page_fault는 정상 동작의 일부, 08·09회차). | 정리 |
| 40 | 현대 커널과의 연결(1장만) | x86-64 Linux는 `syscall` 명령과 MSR로 진입하지만 "번호→표→함수, 반환값→레지스터" 구조는 동일. 비교는 19회차에서. | 배경 |
| 41 | 이해 확인 질문 | 아래 "이해 확인 질문과 정답" 4문항. 정답은 클릭 후 표시. | 질문 |
| 42 | 정리와 다음 회차 | 오늘 정리 4줄. 05 예고: "오늘은 커널 쪽에서 `int $0x80`을 받았다. 내가 짠 C 프로그램의 `open()`은 누가 `int $0x80`으로 바꾸고, 음수 반환값은 어떻게 `errno`가 되는가?" — 오늘 본 `_syscall3`의 `errno=-__res`(`unistd.h:172–183`)가 연결 고리. (타이머 → `schedule()`의 `reschedule`(`system_call.s:96–100`)은 06회차.) | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
공통: `lab/`에서 QEMU를 `-s -S`(gdbstub, 시작 정지)로 띄우고 GDB에서 `target remote :1234`, 커널 심볼 로드. 부팅이 셸까지 간 뒤 중단점 설정. `src/` 줄 번호와 `lab/` 심볼 이름(`_` 접두 유무)은 다를 수 있으므로 시연 전 `info functions system_call`로 확인.

- **A. `int 0x80` 프레임 관찰**
  - 명령: `break system_call` → 게스트 셸에서 `echo hi` → 정지.
  - 관찰: `p/x $eax $ebx $ecx $edx`, `p/x $cs`, `p/x $ss`, `x/5xw $esp`.
  - 기대: EAX=0x4, EBX=0x1, CS=0x8, SS=0x10. 스택 5워드 중 두 번째(CS)=0xf, 다섯 번째(OLDSS)=0x17. (셸의 내부 동작에 따라 `write` 이전에 다른 시스템 콜이 먼저 걸릴 수 있음 → `cond`로 `$eax == 4` 조건 부여.)
  - 대체: 사전 캡처 `build/04-A-frame.png`(없으면 시연 전 만들어 둘 것).
- **B. 반환값과 iret**
  - 명령: `break sys_write`, `finish`, `p $eax`; `break ret_from_sys_call`, `x/12xw $esp`; `stepi` 반복으로 `iret` 통과, `p/x $cs`, `p/x $ss`, `p/x $esp`.
  - 기대: `finish` 후 EAX = 쓴 길이(예: 3 = "hi\n"). 12워드 중 첫 워드 = 같은 값. iret 후 CS=0xf, SS=0x17.
  - 대체: 사전 캡처 2장(iret 전/후).
- **C. 예외 경로(#DE)**
  - 명령: lab에 넣어 둔 0 나누기 사용자 프로그램 실행. `break do_divide_error` → `p/x ((long*)$esp)[2]`(esp 인자) 부근 5워드 덤프, `c`로 콘솔 `die()` 출력 확인.
  - 기대: 콘솔에 `divide error: 0000`, `EIP: 000f:...`, `ESP: 0017:...` 형식(`traps.c:68–70`), 이후 프로세스 종료(`do_exit(11)`), 셸 프롬프트 복귀.
  - 대체: 사전 캡처 콘솔 화면. 테스트 프로그램이 lab에 없으면 시연 C를 생략하고 캡처만 설명.

## 이해 확인 질문과 정답
1. **Q.** `set_system_gate(0x80,…)` 대신 `set_trap_gate(0x80,…)`를 쓰면 사용자 프로그램의 `write()`는 어떻게 되는가? **A.** 게이트 DPL이 0이 되어 CPL3에서의 `int $0x80`이 #GP(13번)를 일으킨다 → `general_protection` → `die()` → `do_exit(11)`. 시스템 콜이 아니라 프로세스 종료가 된다.
2. **Q.** `_system_call`에서 `pushl %ebx; pushl %ecx; pushl %edx` 순서가 아니라 `edx, ecx, ebx` 순으로 push하는 이유는? **A.** C 호출 규약에서 첫 인자가 가장 낮은 주소(ESP 바로 위)에 있어야 하므로 마지막에 push한 ebx가 `sys_write`의 `fd`, 그다음 ecx가 `buf`, edx가 `count`가 된다.
3. **Q.** `iret` 뒤 사용자 코드의 EAX에는 무엇이 있는가? **A.** `sys_write`의 반환값. `pushl %eax`(95)로 프레임의 EAX 슬롯에 저장했다가 `popl %eax`(121)로 꺼낸 값이며, `_syscall3`의 `"=a"(__res)`가 이를 받는다. 음수면 `errno = -__res`.
4. **Q.** 타이머 인터럽트(0x20)는 `set_intr_gate`, 키보드(0x21)는 `set_trap_gate`다. 진입 직후 EFLAGS.IF 값은 각각? **A.** 인터럽트 게이트는 진입 시 IF=0(다른 IRQ 차단), 트랩 게이트는 IF를 그대로 둔다(키보드 핸들러 중 타이머 인터럽트 가능). 소스: `system.h:33–37`, `sched.c:409`, `console.c:683`.

## 처음 등장하는 용어
- **게이트(gate)**: IDT 항목. 번호에 대응하는 진입 주소·코드 세그먼트·DPL·종류를 담는 8바이트.
- **인터럽트 게이트 / 트랩 게이트**: type 14 / 15. 진입 시 IF를 끄는지 여부만 다름.
- **태스크 게이트**: type 5, TSS 전환 방식. 0.11 미사용.
- **DPL(게이트의)**: 소프트웨어 `int n`을 허용하는 최대 CPL.
- **시스템 콜 번호(`__NR_*`)**: `sys_call_table` 인덱스.
- **`sys_call_table`**: 함수 포인터 배열(`fn_ptr`).
- **오류 코드(error code)**: 일부 예외에서 CPU가 추가로 push하는 32비트 값.
- **EOI**: PIC에 "처리 끝" 신호(포트 0x20에 0x20).
- **`jiffies`**: 타이머 틱 수. 06회차 핵심.
- **`ret_from_sys_call`**: 시스템 콜·타이머 공통 복귀 경로.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `int $0x80`을 "특별한 call"로 설명하지 말 것. 스택이 커널 스택(`tss.esp0`)으로 바뀌고 CPL이 바뀐다는 점이 본질.
- "트랩 게이트는 인터럽트를 끈다"는 반대. 인터럽트 게이트가 IF를 끈다.
- `iret`가 범용 레지스터를 복원한다고 말하지 말 것(1회차 노트와 일관).
- `sys_write`의 내부(`rw_char`, `tty_write`)는 17회차. 오늘은 "도착했다"까지만.
- `do_signal`/시그널 비트 연산(109–120)은 "사용자로 돌아가기 직전에만 검사한다"까지만. 상세는 12회차.
- `page_fault`를 예외 목록에 넣되 "오류"라고 부르지 말 것. 08·09회차에서 정상 동작의 일부로 다룸.
- 하드웨어 인터럽트는 게이트 DPL 검사를 받지 않는다. "DPL0이면 장치 인터럽트가 사용자 모드에서 안 들어온다"고 말하지 말 것.
- `lab/` 심볼명과 `src/` 줄 번호를 섞지 말 것. 캡처에는 lab 기준, 슬라이드 인용은 src 기준.
- 현대 x86-64의 `syscall`/`sysret`·`entry_64.S`를 오늘 설명하지 말 것(19회차).

---

# 05. 시스템 프로그래밍 환경: libc 래퍼와 errno

## 핵심 질문
내가 짠 C 프로그램의 `open()`은 누가 `int 0x80`으로 바꾸고, 실패는 어떻게 `errno`가 되는가?

> 04회차와의 경계: 04는 **커널 진입 메커니즘**(IDT 게이트, `int $0x80`이 쌓는 프레임, `_system_call`, `iret`)을 다뤘다. 05는 그 위에서 **사용자 프로그래머가 보는 API**(래퍼 함수, `__NR_*`, 반환값·`errno` 규약, fd 0/1/2 관례, 오류 처리 습관)와 이 과정 내내 쓸 **도구·작업 방식**(사용자 테스트 프로그램 작성·빌드·실행·GDB 관찰)을 다룬다. `_system_call` 내부는 04의 그림을 1장으로 재사용할 뿐 다시 해설하지 않는다.
> 이 회차는 이후 07 fork, 10 exec, 11 wait, 12 signal, 15 fd, 16 pipe, 18 session으로 이어지는 "사용자 API → 커널 구현" 축의 출발점이다.

## 학습 목표 (3~5개)
1. `#define __LIBRARY__` + `_syscallN` 매크로가 `open`/`write`/`close` 같은 C 함수를 만들어 내는 과정을 전개하고, `__NR_*` 번호와 `sys_call_table` 인덱스가 같은 것임을 설명한다.
2. 커널은 실패를 **음수 `-EXXX`** 로 EAX에 돌려주고, 래퍼가 `errno = -__res; return -1`로 바꾼다는 규약을 소스 줄로 설명하고, 이 규약의 예외(`bad_sys_call`의 -1, `-ERROR`=-99)를 말한다.
3. `src/lib/`가 **커널 이미지(`tools/system`)에 링크되는 최소 라이브러리**이며 그 래퍼 집합이 `init/main.c`의 `init()`가 쓰는 호출과 일치함을 확인하고, 사용자 프로그램은 게스트 디스크의 별도 libc를 쓴다는 구분을 확인 가능한 범위에서 말한다.
4. `sys_call_table` 72개 항목 전체를 범주로 분류하고, 실제 구현과 `-ENOSYS` 스텁 13개를 구분한다.
5. 수업용 사용자 테스트 프로그램을 게스트에서 빌드·실행하고, GDB로 `sys_open`의 반환값(-2)과 사용자 쪽 `errno`(2)를 연결해 관찰한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/unistd.h` | 13–15 | `STDIN_FILENO 0`, `STDOUT_FILENO 1`, `STDERR_FILENO 2` |
| `include/unistd.h` | 58, 185 | `#ifdef __LIBRARY__` … `#endif` — 번호와 매크로는 이 블록 안에서만 보인다 |
| `include/unistd.h` | 60–131 | `__NR_setup`=0 … `__NR_setregid`=71 (72개) |
| `include/unistd.h` | 133–144 | `_syscall0` — `"=a"(__res)`, `"0"(__NR_##name)`, 140–143 `if (__res >= 0) return; errno = -__res; return -1;` |
| `include/unistd.h` | 146–157 / 159–170 / 172–183 | `_syscall1`(`"b"`) / `_syscall2`(`"b","c"`) / `_syscall3`(`"b","c","d"`) |
| `include/unistd.h` | 187 | `extern int errno;` — `__LIBRARY__` 밖, 모든 사용자에게 보임 |
| `include/unistd.h` | 189–251 | 사용자용 프로토타입 목록. 223 `int open(const char * filename, int flag, ...);` |
| `include/errno.h` | 4–15 | "minix와 같은 번호", "커널 반환값은 스스로 부호를 맞춘다" 주석 |
| `include/errno.h` | 17, 19–58 | `extern int errno;`, `ERROR 99`, `EPERM 1` … `ENOENT 2` … `ENOSYS 38`, `ENOTEMPTY 39` |
| `lib/errno.c` | 7 | `int errno;` — 변수의 실체(정의)는 이 한 줄 |
| `lib/write.c` | 7–10 | `_syscall3(int,write,int,fd,const char *,buf,off_t,count)` (04 복습) |
| `lib/close.c` | 7–10 | `_syscall1(int,close,int,fd)` |
| `lib/dup.c` | 7–10 | `_syscall1(int,dup,int,fd)` |
| `lib/setsid.c` | 7–10 | `_syscall0(pid_t,setsid)` |
| `lib/execve.c` | 7–10 | `_syscall3(int,execve,const char *,file,char **,argv,char **,envp)` |
| `lib/wait.c` | 11, 13–16 | `_syscall3(pid_t,waitpid,…)` + `wait()`는 `waitpid(-1,wait_stat,0)` 호출 |
| `lib/open.c` | 11–25 | 가변 인자 `open()` — 매크로 대신 손으로 쓴 래퍼. 16 `va_start`, 17–20 `int $0x80` + `va_arg(arg,int)`, 21–24 같은 errno 규약 |
| `lib/_exit.c` | 10–13 | `volatile void _exit()` — 반환값 검사 없음(돌아오지 않는 호출) |
| `lib/Makefile` | 2, 27–31 | "some libs needed in the kernel", `OBJS`, `lib.a` |
| `Makefile` (최상위) | 28, 56–61 | `LIBS = lib/lib.a`가 `tools/system` 링크에 포함 |
| `init/main.c` | 7–8, 23–26 | `__LIBRARY__`; `static inline _syscall0(int,fork)` / `pause` / `_syscall1(int,setup,…)` / `sync` |
| `init/main.c` | 151–160 | 커널 내부 `printf` → `write(1, …)` |
| `init/main.c` | 168–209 | `init()`: 173–175 `open("/dev/tty0",O_RDWR,0); dup(0); dup(0);`, 180–184 `/etc/rc`, 195–200 `close(0..2); setsid(); open; dup; dup; execve` |
| `include/linux/sys.h` | 1–72, 74–86 | 72개 `extern` 선언과 `sys_call_table[]` |
| `kernel/system_call.s` | 61, 72–74, 80–82 | `nr_system_calls = 72`, `bad_sys_call`(`movl $-1,%eax; iret`), 범위 검사 |
| `kernel/system_call.s` | 94–95, 121 | `call _sys_call_table(,%eax,4)`, `pushl %eax`, `popl %eax` (04 그림 재사용) |
| `kernel/sys.c` | 16–49, 77–100 | `-ENOSYS` 스텁: `sys_ftime`/`break`/`ptrace`/`stty`/`gtty`/`rename`/`prof`, `sys_acct`/`phys`/`lock`/`mpx`/`ulimit` |
| `fs/open.c` | 19–22 | `sys_ustat` — 13번째 `-ENOSYS` 스텁 (`kernel/sys.c` 밖) |
| `kernel/sys.c` | 216–228 | `sys_uname` — 223 `if (!name) return -ERROR;` (errno 99) |
| `fs/open.c` | 138–185 | `sys_open`: 145–149 빈 fd 찾기(`NR_OPEN` 초과 시 `-EINVAL`), 152–155 `file_table`, 157–161 `open_namei` 실패 시 되돌림 후 `return i` |
| `fs/namei.c` | 337–339, 350–351, 360–365 | `open_namei`: `dir_namei` 실패 `-ENOENT`, `find_entry` 실패 + `O_CREAT` 없음 → `-ENOENT` |
| `fs/fcntl.c` | 18–45 | `dupfd`: `-EBADF`/`-EINVAL`/`-EMFILE`, 가장 낮은 빈 번호부터 탐색(24–28); `sys_dup2`, `sys_dup` |
| `include/linux/fs.h` | 43, 45 | `NR_OPEN 20`, `NR_FILE 64` |
| `fs/exec.c` | 299–302 | 참고: `ZMAGIC` a.out만 실행(`-ENOEXEC`) — 사용자 프로그램 빌드 형식 제약 근거 (10회차 상세) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수 1장, 슬라이드 18)**: `open("/nonexist", O_RDONLY)` 한 번 동안의 **세 가지 상태**(사용자 `errno`, EAX, 커널 `current->filp[]`)를 한 그림에.
  `사용자: errno=이전 값(래퍼는 성공 시 건드리지 않음), EAX=5` → `[int $0x80]` → `sys_open 진입: filp[3]=NULL` → `[145–147 빈 칸 탐색, 156 filp[3]=f, f_count=1]` → `fd 예약됨` → `[157 open_namei → namei.c:364 return -ENOENT]` → `[158–159 filp[3]=NULL, f_count=0 되돌림]` → `fd 반납, 반환값 -2` → `[pushl %eax(95) … popl %eax(121), iret]` → `사용자: EAX=0xfffffffe` → `[open.c:21–24 errno=-res]` → `errno=2, open() 반환 -1`.
  유지 조건: 실패한 호출은 fd 테이블을 원래대로 남긴다(누수 없음), 성공한 호출은 errno를 바꾸지 않는다. (`filp[3]`은 fd 0/1/2가 열린 셸 자식 기준의 예. 실제 번호는 시연에서 확인.)
- **보조 상태 변화도 (슬라이드 23)**: `init()`의 fd 테이블 — `{}` → `[open /dev/tty0]` → `{0}` → `[dup(0)]` → `{0,1}` → `[dup(0)]` → `{0,1,2}` (세 칸이 같은 `struct file`, `f_count=3`). 근거 `init/main.c:173–175`, `fs/open.c:145–147`, `fs/fcntl.c:24–32`.
- **모드·선택지 비교 1 (필수, 슬라이드 13)**: 범위 = "Linux 0.11에서 C 코드가 `int $0x80`에 도달하는 방법". 선택지(빠짐없이):
  1. `_syscallN` 매크로로 만든 일반 래퍼 — `lib/write.c`, `close.c`, `dup.c`, `setsid.c`, `execve.c`, `wait.c`
  2. 손으로 쓴 인라인 asm 래퍼 — `lib/open.c`(가변 인자), `lib/_exit.c`(반환 없음)
  3. 호출 지점에 `static inline`으로 전개한 래퍼 — `init/main.c:23–26`(fork/pause/setup/sync: fork 뒤 스택을 쓰지 않으려고, 주석 11–22)
  4. 래퍼 없이 직접 `int $0x80` — 수업용 lab 프로그램(시연 B)에서만 사용, errno 변환 없음
  비교 축: 어디에 있나 / errno 변환 여부 / 인자 개수 처리 / 누가 쓰나.
- **모드·선택지 비교 2 (필수, 슬라이드 25)**: 범위 = "시스템 콜 결과가 EAX로 돌아오는 모든 형태". 선택지: (a) 성공 ≥0 — 래퍼가 그대로 반환, errno 불변 / (b) `-EXXX`(1~39) — errno=XXX, 반환 -1 / (c) `-ERROR`(-99) — errno=99, `errno.h`의 다른 이름 없음(`sys_uname(NULL)`, `namei.c:509`, `file_dev.c:45`) / (d) 번호 범위 밖(`eax > 71`) — `bad_sys_call`이 `-1` → errno=1(=`EPERM`로 오인됨) / (e) 돌아오지 않음 — `exit`(`_exit.c`), 성공한 `execve`.
- **모드·선택지 비교 3 (필수, 슬라이드 27–28)**: 범위 = `sys_call_table` 72개 전부. 범주(번호):
  | 범주 | 번호와 이름 | 개수 | 다룰 회차 |
  |---|---|---|---|
  | 초기화 전용 | 0 setup | 1 | 03 |
  | 프로세스 생명주기 | 1 exit, 2 fork, 7 waitpid, 11 execve, 29 pause, 45 brk | 6 | 07·10·11 |
  | 파일·디렉터리·fd | 3 read, 4 write, 5 open, 6 close, 8 creat, 9 link, 10 unlink, 12 chdir, 14 mknod, 15 chmod, 16 chown, 18 stat, 19 lseek, 21 mount, 22 umount, 28 fstat, 30 utime, 33 access, 36 sync, 39 mkdir, 40 rmdir, 41 dup, 42 pipe, 54 ioctl, 55 fcntl, 61 chroot, 63 dup2 | 27 | 13·14·15·16·17 |
  | 사용자·그룹 ID와 권한 | 20 getpid, 23 setuid, 24 getuid, 46 setgid, 47 getgid, 49 geteuid, 50 getegid, 60 umask, 64 getppid, 70 setreuid, 71 setregid | 11 | 07·15 |
  | 프로세스 그룹·세션 | 57 setpgid, 65 getpgrp, 66 setsid | 3 | 18 |
  | 시그널·알람 | 27 alarm, 37 kill, 48 signal, 67 sigaction, 68 sgetmask, 69 ssetmask | 6 | 12 |
  | 시간 | 13 time, 25 stime, 43 times | 3 | 06 |
  | 스케줄링 | 34 nice | 1 | 06 |
  | 시스템 정보 | 59 uname | 1 | 05(오늘, -ERROR 예) |
  | **`-ENOSYS` 스텁** | 17 break, 26 ptrace, 31 stty, 32 gtty, 35 ftime, 38 rename, 44 prof, 51 acct, 52 phys, 53 lock, 56 mpx, 58 ulimit, 62 ustat | 13 | 05(오늘), 20 |
  합계 72. 스텁 위치: 12개 `kernel/sys.c`(16–49, 77–100), `ustat`만 `fs/open.c:19–22`. `break`(17)는 스텁이지만 `brk`(45)는 실제 구현(`kernel/sys.c:168–174`)임을 구분.

## 120분 운영안
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–04 | 5 | 핵심 질문, 20회차 지도에서 위치(04 진입 메커니즘 뒤, 06~18 사용자 API 축의 출발점) |
| 05–09 | 14 | 사용자 프로그램 예제 먼저: 10줄짜리 `open` 실패 프로그램과 출력 → "이 한 줄이 어디로 가나" 질문. 헤더 3종(`unistd.h`/`errno.h`/`fcntl.h`) |
| 10–17 | 25 | 래퍼의 정체: `__LIBRARY__`, `__NR_*`, `_syscall0~3` 전개, `lib/` 9개 파일, 가변 인자 `open.c`, `_exit.c`, 비교 1(진입 방법 4종) |
| 18–22 | 16 | 상태 변화도(open 실패 1회), `sys_open`/`open_namei` 실패 경로, `errno.h` 번호표, errno 규약의 함정(성공 시 불변, 전역 하나) |
| 23–26 | 12 | fd 0/1/2 관례와 `init()`의 open/dup, 보조 상태도, 결과 형태 비교 2, perror 스타일 |
| 27–29 | 10 | `sys_call_table` 72개 범주 표, `-ENOSYS` 스텁 13개, `lib/`(커널용) vs 게스트 libc(사용자용) |
| 30–31 | 6 | 수업용 lab 사용자 프로그램 규칙(`lab/userprog/` 제안)과 빌드·실행 워크플로 |
| 32–37 | 25 | 강사 시연 A/B/C + 캡처 |
| 38–40 | 7 | 질문의 답, 현대 커널 1장, 이해 확인, 정리·06 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 05. 시스템 프로그래밍 환경: libc 래퍼와 errno | 핵심 질문 원문. "오늘부터 매 회차 짧은 사용자 프로그램을 먼저 보고 커널로 내려간다"는 과정 방향 선언. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 05 강조. 04(진입 메커니즘)→05(사용자 API·오류 규약)→07 fork/10 exec/11 wait/12 signal/15 fd/16 pipe/18 session으로 이어지는 "시스템 프로그래밍 축"을 선으로 표시. | 지도 |
| 03 | 04와 05의 경계 | 왼쪽 04: IDT·`int $0x80`·프레임·`iret`. 오른쪽 05: 함수 이름·번호·반환값·errno·fd 관례·테스트 프로그램 도구. 가운데 공통 경계선 = EAX 한 개(들어갈 때 번호, 나올 때 결과). | 배경 |
| 04 | 오늘의 구조도 | 사용자 프로그램 → (게스트 libc) → `int $0x80` → `sys_call_table` → `sys_*`. 옆에 별도 상자: 커널 이미지 안의 `lib/lib.a` → `init()`. 두 경로를 다른 색으로. | 배경 |
| 05 | 먼저 사용자 프로그램 | `lab/userprog/05-errno.c`(수업용 lab 추가 프로그램, 원본 src 아님) 15줄: `open("/nonexist", O_RDONLY)` → `printf("fd=%d errno=%d\n", fd, errno)` → `perror("open /nonexist")`. 기대 출력 `fd=-1 errno=2`. | 코드 |
| 06 | 이 프로그램이 의존하는 것 | 함수 `open`/`printf`/`perror`, 변수 `errno`, 상수 `O_RDONLY`. 각각 어느 헤더에서 오고(`unistd.h:223`, `errno.h:17`, `fcntl.h:8`) 실체는 어디 있는지(게스트 libc) 질문으로 남김. | 배경 |
| 07 | `unistd.h`의 두 얼굴 | `include/unistd.h:58–185`는 `__LIBRARY__`일 때만 보이는 번호·매크로, `187–251`은 누구나 보는 `extern int errno`와 프로토타입. 사용자 프로그램은 보통 뒤쪽만 본다. | 코드 |
| 08 | `errno.h`: 번호표 | `include/errno.h:19–58` 표 요약(1 EPERM, 2 ENOENT, 9 EBADF, 13 EACCES, 22 EINVAL, 24 EMFILE, 38 ENOSYS 등 + `ERROR 99`). 주석 4–15: "minix와 같은 번호", "커널 반환은 스스로 부호를 맞춘다". | 코드 |
| 09 | errno는 어디 사는 변수인가 | 선언 `errno.h:17`, `unistd.h:187` / 정의 `lib/errno.c:7` `int errno;` 한 줄. 사용자 프로그램에서는 게스트 libc의 `errno`(확인 전, 시연 A에서 확인)이며 프로세스마다 자기 데이터 영역에 하나. 0.11에는 스레드가 없으므로 "스레드별 errno" 이야기는 하지 않음. | 코드 |
| 10 | `__NR_open = 5` | `unistd.h:65`와 `include/linux/sys.h:74–75`를 나란히: `sys_call_table[5] == sys_open`. 72개 번호(60–131) = 표 72칸 = `system_call.s:61` `nr_system_calls = 72`. | 코드 |
| 11 | `_syscall0~3` 네 매크로 | `unistd.h:133–183`. 차이는 레지스터 제약 개수뿐: 0개 / `"b"` / `"b","c"` / `"b","c","d"`. 공통 꼬리(140–143 등): `if (__res >= 0) return (type) __res; errno = -__res; return -1;`. 4개 이상 인자 매크로는 없음 → 0.11의 시스템 콜 인자는 최대 3개. | 코드 |
| 12 | `lib/`의 9개 래퍼 파일 | 표: `write.c`(`_syscall3`), `close.c`/`dup.c`(`_syscall1`), `setsid.c`(`_syscall0`), `execve.c`(`_syscall3`), `wait.c`(`_syscall3` waitpid + `wait`=`waitpid(-1,…,0)`), `open.c`(손으로), `_exit.c`(손으로), `errno.c`(변수). 나머지 `ctype.c`/`string.c`/`malloc.c`는 시스템 콜 아님(`malloc.c`는 `get_free_page` 기반 커널 할당기). | 코드 |
| 13 | 비교: C 코드가 `int $0x80`에 닿는 4가지 | 범위 = 0.11에서 C 코드가 시스템 콜을 부르는 방법. 표: ① `_syscallN` 일반 래퍼(lib 6개 파일, errno 변환 O) ② 손으로 쓴 래퍼(`open.c` 가변 인자, `_exit.c` 반환 없음) ③ `static inline` 전개(`init/main.c:23–26`, fork 뒤 스택 미사용 — 상세 07) ④ 직접 `int $0x80`(수업 시연 B, errno 변환 X, 커널 반환값 그대로). 축: 위치 / errno 변환 / 인자 처리 / 사용자. | 비교 |
| 14 | `open()`은 왜 매크로가 아닌가 | `lib/open.c:11–25`. 프로토타입이 `int open(const char *, int, ...)`(`unistd.h:223`)라 `_syscall3`로 만들 수 없음. 16 `va_start`, 20 `va_arg(arg,int)`로 세 번째 값을 **항상** EDX에 실음 — 호출자가 2개만 넘겨도 쓰레기 값이 들어가지만 `sys_open`은 `O_CREAT`일 때만 mode를 의미 있게 씀. 21–24 같은 errno 규약. | 코드 |
| 15 | `_exit()`: 돌아오지 않는 호출 | `lib/_exit.c:10–13`. `"=a"` 출력 없음, errno 처리 없음. `volatile void` = 당시 gcc의 "반환하지 않음" 표기. 대비: `init/main.c:208` 주석 "NOTE! _exit, not exit()". 0.11 `src/lib`에는 `exit()`(stdio 정리 포함 버전)가 없다. | 코드 |
| 16 | `_syscall1(int,close,int,fd)` 손으로 전개 | 전개 결과 C 코드 전체를 슬라이드에 씀. `"0"(__NR_close)`=6이 EAX, `"b"((long)fd)`가 EBX. 04의 `write` 전개와 같은 틀 → 이후 회차의 모든 래퍼도 같은 틀임을 강조. | 코드 |
| 17 | 커널 쪽 한 장 요약(04 재사용) | 04 슬라이드 37의 왕복 흐름도를 축소 재사용: `int $0x80` → `_system_call`(`system_call.s:80–94`) → `sys_call_table[eax]` → `pushl %eax`(95) → `popl %eax`(121) → `iret`. 오늘 새로 볼 점은 단 하나: EAX에 실린 **부호 있는** 값. | 배경 |
| 18 | 상태 변화도: `open("/nonexist")` 실패 1회 | 위 "상태 변화도" 정의 그대로. 세 줄 레인(사용자 errno·EAX / 커널 `filp[]` / `file_table` 항목). 화살표마다 원인 줄(`open.c:17`, `fs/open.c:145–147,156,157,158–159`, `namei.c:364`, `system_call.s:95,121`, `lib/open.c:23`). 유지 조건 2개 표시. | 상태도 |
| 19 | `sys_open`의 실패 경로 | `fs/open.c:138–161`. 144 umask 적용, 145–149 빈 fd(`NR_OPEN`=20 초과면 `-EINVAL`), 152–155 `file_table`(`NR_FILE`=64 초과면 `-EINVAL`), 156 예약, 157–161 실패 시 되돌리고 `return i`(음수 그대로 전달). | 코드 |
| 20 | `-ENOENT`가 만들어지는 곳 | `fs/namei.c:337–365`. 350–351 상위 디렉터리 경로 실패, 360–365 `find_entry` 실패 + `O_CREAT` 없음 → `return -ENOENT`. "/nonexist"는 360–364 경로(디렉터리 "/"는 존재, 항목 없음) — 코드 추론, 시연 A에서 확인. 내부(`dir_namei`, `find_entry`)는 14회차. | 코드 |
| 21 | 커널은 errno를 모른다 | `kernel/`·`fs/`·`mm/`의 `sys_*` 구현 어디에도 `errno` 대입은 없다(`return -EXXX`만; `grep -w errno`로 확인). 대입은 래퍼 매크로 전개 안에만 있다(`init/main.c:23–26`의 인라인 래퍼도 CPL3에서 실행되는 init용 사용자 코드). 사용자 공간의 래퍼가 부호를 뒤집어 저장. 결과: "errno 설정"은 사용자 라이브러리의 책임 — 그래서 직접 `int $0x80`(시연 B)은 errno를 바꾸지 않는다. | 배경 |
| 22 | errno 규약의 함정 3가지 | ① 성공 시 errno는 그대로(`unistd.h:140–141`) → 반환값이 -1일 때만 errno를 읽는다. ② 호출 사이에 다른 호출(`printf` 내부 `write` 등)이 errno를 덮을 수 있음 → 즉시 복사. ③ 정상 결과가 음수일 수 있는 호출은 오류로 오인됨 — 래퍼는 `__res >= 0`만 성공으로 본다(코드 추론: 예로 `sys_sgetmask`가 비트 31이 켜진 마스크를 반환하는 경우, `kernel/signal.c:15–18`; 12회차에서 확인). | 정리 |
| 23 | fd 0/1/2는 누가 만드는가 | `unistd.h:13–15` 상수는 "약속"일 뿐. 실제로 만드는 코드는 `init/main.c:173–175`: `open("/dev/tty0",O_RDWR,0)`→0, `dup(0)`→1, `dup(0)`→2. 이유: `sys_open`(145–147)과 `dupfd`(`fs/fcntl.c:24–28`) 모두 **가장 낮은 빈 번호**를 고름. 보조 상태도 `{}`→`{0}`→`{0,1}`→`{0,1,2}`. 셸 자식에서도 195–199에서 반복. fork로 상속되는 이유는 07·15회차. | 상태도 |
| 24 | `init()`이 쓰는 호출 = `lib/`의 래퍼 목록 | `init/main.c:168–209`가 부르는 것: setup·fork·sync(인라인, 23–26), open, dup, write(printf 경유, 157), close, execve, `_exit`, wait, setsid. 이 중 인라인이 아닌 것이 정확히 `lib/`의 래퍼 파일 집합과 일치. 결론: `lib/`는 "커널 안 사용자 모드 코드(init)를 위한 최소 libc". 근거 `lib/Makefile:2` 주석, 최상위 `Makefile:28,56–61`. | 코드 |
| 25 | 비교: 시스템 콜 결과의 모든 형태 | 범위 = EAX로 돌아오는 결과 형태. (a) ≥0 성공 (b) `-EXXX`(1~39) (c) `-ERROR`=-99(`kernel/sys.c:223`, `fs/namei.c:509`, `fs/file_dev.c:45`) (d) 번호 범위 밖 → `bad_sys_call`(`system_call.s:72–74`) `-1` → errno=1, 메시지는 "EPERM"처럼 보임 (e) 돌아오지 않음(`exit`, 성공한 `execve`). 각 행: 래퍼 반환값 / errno / 예. | 비교 |
| 26 | perror 스타일 오류 처리 | 수업 lab 프로그램 공통 습관: `if ((fd = open(...)) < 0) { perror("open"); _exit(1); }`. 메시지는 `stderr`(fd 2)로 — 왜 2인지 23장과 연결. 게스트 libc의 `perror`/메시지 문자열은 이미지 문자열상 존재 흔적만 확인(실행 전) → 시연 A에서 출력으로 확인, 없으면 `printf("errno=%d")` 대체. | 코드 |
| 27 | 비교: `sys_call_table` 72개 범주 (1) | 범주 표 상반부: 초기화 1, 프로세스 생명주기 6, 파일·fd 27, ID·권한 11. 각 칸에 다룰 회차 번호. "27개가 파일 관련" = 이 과정 후반(13~17)의 비중 근거. | 비교 |
| 28 | 비교: 72개 범주 (2)와 `-ENOSYS` 스텁 13개 | 하반부: 그룹·세션 3, 시그널 6, 시간 3, 스케줄링 1, 정보 1, **스텁 13**(17 break, 26 ptrace, 31 stty, 32 gtty, 35 ftime, 38 rename, 44 prof, 51 acct, 52 phys, 53 lock, 56 mpx, 58 ulimit, 62 ustat). 12개는 `kernel/sys.c`, `ustat`만 `fs/open.c:19–22`. 함정: 17 `break`는 스텁, 45 `brk`는 구현. "0.11에는 rename이 없다". | 비교 |
| 29 | 두 개의 라이브러리 | 표: `src/lib/lib.a` — 커널 이미지에 링크, 사용자 init만 사용, 래퍼 9개 / 게스트 libc — 디스크 이미지 `lab/hdc-0.11.img` 안, 사용자 프로그램이 링크. 확인 수준 표시: 게스트 쪽은 이미지 문자열(`_perror`, `_errno`, "Function not implemented", "gcc 1.40", `/usr/lib/`)만 확인, 실제 구성은 시연에서 확인. 단정 금지 각주. | 비교 |
| 30 | 수업용 사용자 프로그램 규칙 (제안) | `lab/userprog/` 디렉터리(제안). 파일명 `NN-<주제>.c`(예: `05-errno.c`, `05-enosys.c`, 이후 `07-fork.c`, `16-pipe.c`). 첫 줄 주석 "수업용 lab 추가 프로그램(원본 src 아님)". 출력 첫 줄에 프로그램 이름, 실패 시 perror + `_exit(1)`. 캡처는 `materials/NN-<slug>/captures/`. | 배경 |
| 31 | 빌드·실행 워크플로 | 기본안: 게스트 셸에서 `gcc -o 05-errno 05-errno.c` → `./05-errno`(게스트 gcc 실행 여부는 사전 확인 필요). 주의: `scripts/run.sh`는 `-snapshot`이라 게스트에서 만든 파일은 종료 시 사라짐 → 소스 반입 방법을 정해야 함. 대체안 1: 호스트에서 이미지 사본에 소스/바이너리 복사(실행 파일은 `ZMAGIC` a.out이어야 함, `fs/exec.c:299–302`). 대체안 2: 사전 캡처("기존 기록"). | 배경 |
| 32 | 시연 환경 | `scripts/debug.sh`(QEMU i386, `-S -gdb tcp:127.0.0.1:1234`), GDB `target remote :1234`, `lab/` 커널 심볼(`lab/System.map`: `sys_open`, `open_namei`, `bad_sys_call`, `system_call`, `errno` — `_` 접두 없음). lab/은 원본과 다름: **`__NR_iam`=72, `__NR_whoami`=73이 추가되어 `nr_system_calls = 74`**. | 시연 |
| 33 | 시연 A: `open("/nonexist")` → -2 → errno 2 | `05-errno` 실행(Enter 대기) → GDB `break sys_open` → Enter → 정지 → `finish` → `p (int)$eax` = -2. `continue` → 콘솔 `fd=-1 errno=2` + perror 메시지. | 시연 |
| 34 | 캡처 A: 커널 반환값과 사용자 errno | GDB 로그(`Value returned is $1 = -2`)와 QEMU 콘솔 출력 나란히. 각주: lab 빌드, 원본 미수정 커널, 사용자 프로그램은 lab 추가분. "-2(커널) ↔ 2(사용자)" 화살표. | 캡처 |
| 35 | 시연 B: 없는 시스템 콜 두 종류 | `05-enosys` 실행: 직접 `int $0x80`으로 eax=38(`rename` 스텁) → 반환 -38, eax=200(범위 밖) → 반환 -1. GDB `break sys_rename`, `break bad_sys_call`로 각각 정지 확인. 래퍼 규약을 적용하면 errno 38 vs 1. | 시연 |
| 36 | 캡처 B: `-ENOSYS`와 `bad_sys_call` | 콘솔 출력 + GDB 정지 화면. "번호가 표 안이면 -38, 표 밖이면 -1(errno로 보면 EPERM)" 강조. lab 경계는 74라는 각주. | 캡처 |
| 37 | 시연 C: 부팅 중 fd 0/1/2 생성 | 부팅 시작 정지 상태에서 `break sys_dup` → `continue` → `finish` 두 번: 반환 1, 2. `break sys_open` 첫 정지 후 `finish` = 0. 대체: 사전 캡처. | 시연 |
| 38 | 질문의 답 | 한 장 흐름: `open()`(게스트 libc 또는 `lib/open.c`) → EAX=5, EBX/ECX/EDX → `int $0x80` → `sys_open` → `open_namei` `-ENOENT` → EAX=-2 → 래퍼 `errno = 2; return -1` → `perror`. "누가 바꾸나 = 래퍼, 누가 errno를 만드나 = 래퍼(커널은 음수만)". | 정리 |
| 39 | 이해 확인 질문 + 현대 커널과의 차이(1단) | 4문항(아래). 하단 한 줄: 현대 Linux도 "커널은 `-errno` 반환, libc가 errno 설정" 규약은 같고, errno는 스레드별 변수이며 반환값 범위 `-4095..-1`만 오류로 본다(0.11 래퍼는 모든 음수). 비교는 19회차. | 질문 |
| 40 | 정리와 다음 회차 | 정리 4줄(래퍼 = 번호+레지스터+부호 변환 / errno는 사용자 변수 / fd 0/1/2는 init이 만든 관례 / 72개 중 13개는 스텁). 06 예고: "`pause()`·`read()`에서 기다리는 프로세스는 커널 안에서 무엇을 하고 있나? — `sleep_on`/`schedule`". `lab/userprog/` 규칙을 다음 회차부터 계속 사용. | 정리 |

## 강사 시연
공통: `scripts/debug.sh`로 QEMU(i386, `-S`, gdbstub `tcp:127.0.0.1:1234`) 기동, GDB에서 `file lab/tools/system`(경로는 lab 빌드 확인) → `target remote :1234`. 심볼 이름은 `lab/System.map` 기준(`sys_open`, `open_namei`, `bad_sys_call`, `sys_dup`; `_` 접두 없음). 슬라이드 인용 줄 번호는 `src/` 기준. 사용자 프로그램은 모두 "수업용 lab 추가 프로그램(원본 src 아님)". 캡처 저장: `materials/05-libc-errno/captures/`.

수업용 프로그램 초안 (제안 경로 `lab/userprog/`):
```c
/* lab/userprog/05-errno.c — 수업용 lab 추가 프로그램(원본 src 아님) */
#include <stdio.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>

int main(void)
{
	char c;
	int fd;

	write(1, "05-errno: press Enter\n", 22);
	read(0, &c, 1);          /* 강사가 GDB 중단점을 건 뒤 진행 */
	errno = 0;
	fd = open("/nonexist", O_RDONLY);
	printf("fd=%d errno=%d\n", fd, errno);
	if (fd < 0)
		perror("open /nonexist");
	return 0;
}
```
```c
/* lab/userprog/05-enosys.c — 수업용 lab 추가 프로그램(원본 src 아님) */
#include <stdio.h>

static long raw0(long nr)        /* 래퍼 없이 직접: errno 변환 없음 */
{
	long res;
	__asm__ volatile ("int $0x80" : "=a" (res) : "0" (nr));
	return res;
}

int main(void)
{
	printf("nr=38  (rename, -ENOSYS stub): %ld\n", raw0(38));
	printf("nr=200 (out of table)        : %ld\n", raw0(200));
	return 0;
}
```
(게스트 gcc 1.40 계열에서 `%ld`/인라인 asm 문법이 통하는지 사전 빌드로 확인. 안 되면 `%d`, `int`로 낮춘다.)

- **A. `open("/nonexist")` → `sys_open` -2 → 사용자 errno 2**
  - 명령: 게스트 셸 `./05-errno` → "press Enter" 대기 중 GDB에서 Ctrl-C, `break sys_open`, `continue` → 게스트에서 Enter.
  - GDB 중단점: `sys_open`(정지 후 `p/x $eax` 대신 인자 확인은 `info args`가 lab 빌드 디버그 정보에 따라 다름 → `x/3xw $esp+4`로 filename/flag/mode). `finish` → `Value returned`. 추가로 `break open_namei` → `finish`로 -2가 `open_namei`에서 나오는 것 확인.
  - 관찰: `sys_open` 반환값, 콘솔 출력.
  - 기대: `finish` 결과 -2(0xfffffffe); 콘솔 `fd=-1 errno=2`, 이어서 `open /nonexist: ` + ENOENT 메시지(게스트 libc 문구, 예상 "No such file or directory" — 이미지 문자열 근거, 실행 확인 전).
  - 주의: 셸이나 다른 프로세스의 `open`이 먼저 걸릴 수 있으므로 Enter 직전에 중단점을 건다. 프로그램 실행 자체(`execve`가 실행 파일을 여는 경로)는 `sys_open`을 거치지 않으므로(`fs/exec.c`는 `namei` 사용) 첫 정지는 프로그램의 `open`일 가능성이 높다 — 코드 추론, 시연에서 확인.
  - 대체 자료: 사전 캡처 `materials/05-libc-errno/captures/A-open-enoent-gdb.png`, `A-open-enoent-console.png`. 게스트 빌드 불가 시 "기존 기록" 표시.
- **B. 없는 시스템 콜: `-ENOSYS` 스텁 vs 범위 밖 번호**
  - 명령: `./05-enosys`.
  - GDB 중단점: `break sys_rename`, `break bad_sys_call`.
  - 관찰: 두 중단점이 각각 한 번씩 걸리는지, 콘솔의 두 값.
  - 기대: `sys_rename` 정지 → `finish` -38; `bad_sys_call` 정지(여기서는 `iret`로 바로 복귀, `system_call.s:72–74`); 콘솔 `nr=38 … : -38`, `nr=200 … : -1`. lab 커널은 `nr_system_calls = 74`이므로 72·73은 범위 밖 예로 쓰지 않는다(lab에서는 `sys_iam`/`sys_whoami`가 걸림).
  - 대체 자료: 사전 캡처 `B-enosys-console.png`. 사용자 프로그램 없이도 GDB에서 `system_call`에 정지 후 `set $eax=38`로 같은 경로를 보일 수 있음(셸의 실제 시스템 콜을 망가뜨리므로 마지막에만, 결과는 셸 쪽 오류로 나타남 — 사전 리허설 필요).
- **C. 부팅 중 fd 0/1/2 생성 (사용자 프로그램 불필요)**
  - 명령: `scripts/debug.sh`로 정지 상태 기동, `break sys_open`, `break sys_dup`, `continue`.
  - 관찰: 첫 `sys_open`(init의 `/dev/tty0`) `finish` 반환값, 이어지는 `sys_dup` 두 번의 반환값. 정지 시 `p current->pid`(심볼·디버그 정보 확인 필요)로 pid 1 확인.
  - 기대: 0, 1, 2 (`init/main.c:173–175`). 이후 `/etc/rc` 경로에서 `close(0)` 후 `open("/etc/rc")`가 다시 0을 받는 것(180–181)도 관찰 가능.
  - 대체 자료: 사전 캡처 `C-init-fd012-gdb.png`.

## 이해 확인 질문과 정답
1. **Q.** `close(99)`를 호출하면 커널이 돌려주는 값과 사용자가 보는 반환값·errno는? **A.** `sys_close`는 `fd >= NR_OPEN`(20)이면 `-EINVAL`(-22)을 반환한다(`fs/open.c:196–197`). `_syscall1` 래퍼(`lib/close.c:10`, `unistd.h:153–156`)가 `errno = 22; return -1`로 바꾼다. 현대 POSIX의 `EBADF`가 아니라는 점에 주의.
2. **Q.** 사용자 프로그램이 직접 `int $0x80`으로 eax=38을 실행하면 errno는 바뀌는가? **A.** 바뀌지 않는다. 커널(`kernel/sys.c:41–44` `sys_rename`)은 -38을 EAX로 돌려줄 뿐이고, errno에 쓰는 것은 사용자 공간 래퍼의 `errno = -__res`(`unistd.h:142` 등)뿐이다. 직접 호출하면 EAX의 -38을 스스로 해석해야 한다.
3. **Q.** `init()`에서 `open("/dev/tty0",O_RDWR,0)` 다음의 두 `dup(0)`이 1과 2를 돌려준다고 확신할 수 있는 근거는? **A.** 이 시점 init의 `filp[]`는 0만 차 있고, `dupfd`가 `arg=0`부터 올라가며 첫 빈 칸을 고르기 때문이다(`fs/fcntl.c:44`, `24–28`). `sys_open`도 같은 규칙(`fs/open.c:145–147`)이라 첫 open이 0을 받는다(`init/main.c:173–175`).
4. **Q.** `sys_call_table`에 `sys_rename`이 있는데 왜 "0.11에는 rename이 없다"고 하는가? 표에 없는 번호 200을 쓰면 무엇이 다른가? **A.** `sys_rename`은 `return -ENOSYS;`만 하는 스텁이다(`kernel/sys.c:41–44`) → 표 안의 번호이므로 `call _sys_call_table`까지 가서 -38. 번호 200은 `cmpl $nr_system_calls-1,%eax; ja bad_sys_call`(`system_call.s:81–82`)에서 걸려 표를 보지도 않고 `-1`(72–74) → 래퍼 기준 errno=1(EPERM으로 보임).

## 처음 등장하는 용어
- **래퍼(wrapper) 함수**: 시스템 콜 번호·인자를 레지스터에 싣고 `int $0x80`을 실행한 뒤 결과를 C 반환값·errno로 바꾸는 사용자 공간 함수.
- **`__LIBRARY__`**: `unistd.h`의 `__NR_*`·`_syscallN`을 보이게 하는 매크로 스위치(`unistd.h:58`).
- **`_syscallN`**: 인자 N개(0~3)짜리 래퍼 함수를 생성하는 매크로.
- **errno**: 마지막으로 실패한 호출의 오류 번호를 담는 사용자 공간 전역 변수. 성공 시 바뀌지 않는다.
- **`-EXXX` 반환 규약**: 커널 함수가 실패를 음수 오류 번호로 돌려주는 약속(`errno.h:11–12` 주석).
- **`-ENOSYS` 스텁**: 번호와 표 칸은 있으나 "구현 안 됨"(38)만 반환하는 함수. 0.11에 13개.
- **`bad_sys_call`**: 표 범위를 벗어난 번호에 -1을 돌려주는 진입 코드.
- **표준 fd 0/1/2 (`STDIN_FILENO`/`STDOUT_FILENO`/`STDERR_FILENO`)**: 커널이 강제하는 것이 아니라 `init()`가 만들고 fork로 물려주는 관례.
- **perror 스타일**: 실패 직후 errno를 메시지로 바꿔 stderr에 쓰는 오류 처리 습관.
- **`lab/userprog/` (제안)**: 이 과정의 수업용 사용자 테스트 프로그램 디렉터리.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "커널이 errno를 설정한다"고 말하지 말 것. 커널은 `-EXXX`를 EAX로 돌려줄 뿐이고 errno는 사용자 공간 래퍼가 쓴다.
- `src/lib/`를 "0.11의 libc"라고 부르지 말 것. 커널 이미지에 링크되어 `init()`이 쓰는 최소 라이브러리다. 사용자 프로그램은 게스트 디스크의 libc를 쓴다 — 단, 그 libc의 정체(버전, 구현)는 이미지 문자열 수준만 확인했으므로 단정하지 말 것.
- `rename`, `ptrace`, `ftime`, `ulimit`, `ustat` 등 13개 스텁을 "지원한다"고 말하지 말 것. 표 칸이 있다고 구현이 있는 것이 아니다. 특히 `ustat`은 `kernel/sys.c`가 아니라 `fs/open.c`에 있어 목록에서 빠지기 쉽다.
- 0.11의 오류 번호를 현대 POSIX와 같다고 가정하지 말 것: fd 테이블이 가득 차도 `sys_open`은 `EMFILE`이 아니라 `-EINVAL`(`fs/open.c:148–149`), `file_table`이 가득 차도 `ENFILE`이 아니라 `-EINVAL`(154–155; `ENFILE`은 정의만 있고 쓰이지 않음), 잘못된 fd의 `close`도 `-EINVAL`(196–200).
- 범위 밖 번호의 결과를 "ENOSYS"라고 말하지 말 것. `bad_sys_call`은 -1을 반환한다(errno로 보면 1=EPERM).
- 시스템 콜 인자가 4개 이상 가능하다고 말하지 말 것. 0.11 매크로는 `_syscall3`까지다.
- `_system_call`·IDT·`iret` 세부를 다시 해설하지 말 것(04). `sys_open`/`open_namei` 내부 경로 탐색(14), fd 공유·`dup2`·`fcntl` 의미론(15), `setsid`의 세션 의미(18), `fork`의 인라인 이유 상세(07)는 예고만.
- "스레드별 errno"·`__errno_location` 등 현대 libc 구현을 0.11 설명에 섞지 말 것. 현대 커널 차이는 39장 한 줄만.
- `lab/` 커널은 `__NR_iam`(72)·`__NR_whoami`(73)가 추가된 수정본(`nr_system_calls = 74`)이다. 슬라이드의 "72개"는 `src/` 기준이며, lab 캡처에 74가 보이면 각주로 구분할 것.
- 게스트 gcc 실행, 게스트 libc의 `perror` 메시지 문구, 사용자 프로그램 빌드 성공은 모두 **실행 확인 전**이다. 캡처 없이 기대 출력을 실제 관찰처럼 쓰지 말 것.

---

# 06. 태스크와 스케줄링

## 핵심 질문
타이머 틱 한 번에 실행 중인 태스크가 어떻게 바뀌는가?

## 학습 목표 (3~5개)
1. `task_struct`의 앞 세 필드(`state`, `counter`, `priority`)와 `tss`의 역할을 말하고, `task[NR_TASKS]`·`current`·`jiffies`가 어디에 정의되어 있는지 가리킨다.
2. `TASK_RUNNING / INTERRUPTIBLE / UNINTERRUPTIBLE / ZOMBIE / STOPPED` 다섯 상태의 전환 원인을 소스 줄 번호로 짚고, 0.11에서 실제로 `STOPPED`로 들어가는 코드가 없음을 확인한다.
3. `do_timer`가 `counter`를 1 줄여 0이 되면 **사용자 모드에서 온 경우에만** `schedule()`을 부르는 조건(`cpl`)을 설명한다.
4. `schedule()`의 선택 규칙(`state==RUNNING`이고 `counter` 최대)과 재충전 식 `counter = counter/2 + priority`를 손으로 계산한다.
5. `switch_to(n)`가 `ljmp`로 TSS 전환을 일으키며, 이때 CPU가 레지스터 전체를 TSS에 저장·복원함을 GDB로 확인한다(`current` 변화, `jiffies`, `current->counter`).

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/sched.h` | 4–5 | `NR_TASKS 64`, `HZ 100` |
| `include/linux/sched.h` | 19–23 | `TASK_RUNNING 0` … `TASK_STOPPED 4` |
| `include/linux/sched.h` | 51–76 | `struct tss_struct` — esp0/ss0, cr3, eip, eflags, eax…, 세그먼트, ldt, trace_bitmap, i387 |
| `include/linux/sched.h` | 78–107 | `struct task_struct` — 80–85 하드코딩 필드(state/counter/priority/signal/sigaction/blocked), 87–94 pid/father/시간, 96–102 fs 정보, 104 ldt[3], 106 tss |
| `include/linux/sched.h` | 113–134 | `INIT_TASK` — counter 15, priority 15, tss.esp0=`PAGE_SIZE+&init_task`, ss0=0x10, ldt 0x9f/0xc0fa00·0xc0f200 |
| `include/linux/sched.h` | 136–142 | `task[]`, `last_task_used_math`, `current`, `jiffies`, `CURRENT_TIME` |
| `include/linux/sched.h` | 144–147 | `add_timer`, `sleep_on`, `interruptible_sleep_on`, `wake_up` 선언 |
| `include/linux/sched.h` | 149–164 | `FIRST_TSS_ENTRY 4`, `_TSS(n)`, `_LDT(n)`, `ltr`, `lldt`, `str` |
| `include/linux/sched.h` | 165–184 | `switch_to(n)` — `cmpl %%ecx,_current`, `xchgl %%ecx,_current`, `ljmp %0`(TSS 선택자), `clts` |
| `kernel/sched.c` | 46 | `LATCH (1193180/HZ)` |
| `kernel/sched.c` | 53–72 | `union task_union`(task_struct + 4 KiB 스택), `init_task`, `jiffies`, `current`, `task[NR_TASKS]`, `user_stack`/`stack_start` |
| `kernel/sched.c` | 77–92 | `math_state_restore` (참고: `last_task_used_math`) |
| `kernel/sched.c` | 94–142 | `schedule()` — 111–120 alarm·시그널 깨우기, 124–140 선택 루프와 재충전, 141 `switch_to(next)` |
| `kernel/sched.c` | 144–149 | `sys_pause` — `TASK_INTERRUPTIBLE` 후 `schedule()` |
| `kernel/sched.c` | 151–165 | `sleep_on` — `*p = current`, `TASK_UNINTERRUPTIBLE`, 깨어난 뒤 `tmp->state=0` |
| `kernel/sched.c` | 167–186 | `interruptible_sleep_on` — `repeat:` 루프, `*p != current`면 다시 잠 |
| `kernel/sched.c` | 188–194 | `wake_up` — `(**p).state=0; *p=NULL` |
| `kernel/sched.c` | 266–303 | `timer_list`, `add_timer` (참고: 상대 jiffies 연결 리스트) |
| `kernel/sched.c` | 305–336 | `do_timer(long cpl)` — 314–317 utime/stime, 319–329 타이머 리스트, 332–335 counter 감소·cpl 검사·`schedule()` |
| `kernel/sched.c` | 338–346 | `sys_alarm` (jiffies 기준) |
| `kernel/sched.c` | 378–383 | `sys_nice` — priority 감소 |
| `kernel/sched.c` | 385–412 | `sched_init` — TSS0/LDT0 설명자, 나머지 task[] NULL, NT 클리어, `ltr(0)`/`lldt(0)`, 8253 설정, 0x20/0x80 게이트 |
| `kernel/system_call.s` | 48–53 | `state=0`, `counter=4`, `priority=8` 오프셋 (task_struct 앞부분과 일치) |
| `kernel/system_call.s` | 76–78 | `reschedule:` `pushl $ret_from_sys_call; jmp _schedule` |
| `kernel/system_call.s` | 95–100 | 시스템 콜 뒤 `state != 0` 또는 `counter == 0`이면 `reschedule` |
| `kernel/system_call.s` | 176–197 | `_timer_interrupt` — 189 `incl _jiffies`, 192–195 CPL 계산 후 `call _do_timer`, 197 `jmp ret_from_sys_call` |
| `kernel/exit.c` | 20–33 | `release()` — `task[i]=NULL; free_page; schedule()` |
| `kernel/exit.c` | 102–135 | `do_exit` — 130 `current->state = TASK_ZOMBIE`, 133 `schedule()` |
| `kernel/exit.c` | 165–182 | `sys_waitpid`의 `switch((*p)->state)` — `TASK_STOPPED`/`TASK_ZOMBIE` 분기 |
| `kernel/exit.c` | 184–193 | 자식이 아직 살아 있으면 `TASK_INTERRUPTIBLE`로 `schedule()` |
| `fs/buffer.c` | 40, 225, 260 | `sleep_on(&bh->b_wait)`, `sleep_on(&buffer_wait)`, `wake_up(&buffer_wait)` (UNINTERRUPTIBLE 예) |
| `kernel/chr_drv/tty_io.c` | 126, 136, 227 | `interruptible_sleep_on(&queue->proc_list)`, `wake_up(&tty->secondary.proc_list)` (INTERRUPTIBLE 예) |
| `fs/pipe.c` | 19, 22, 47, 52, 67 | `wake_up(&inode->i_wait)`/`sleep_on(&inode->i_wait)` — 파이프 생산자·소비자 (UNINTERRUPTIBLE 예, 16회차 예고) |
| `init/main.c` | 138–148 | `fork()` 후 task 0은 `for(;;) pause();` — idle 태스크 |
| `kernel/fork.c` | 82, 85, 131 | `copy_process`가 `TASK_UNINTERRUPTIBLE`→`TASK_RUNNING`으로 두는 순서 (07회차 예고) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수, 슬라이드 20–21)**: 범위 = `task_struct.state` 값. 상태: RUNNING(0) / INTERRUPTIBLE(1) / UNINTERRUPTIBLE(2) / ZOMBIE(3) / STOPPED(4). 전환 원인과 소스:
  - RUNNING→INTERRUPTIBLE: `sys_pause`(sched.c:146), `interruptible_sleep_on`(:177), `sys_waitpid`(exit.c:187)
  - RUNNING→UNINTERRUPTIBLE: `sleep_on`(sched.c:161); 생성 중 `copy_process`(fork.c:82)
  - INTERRUPTIBLE→RUNNING: 시그널 도착 시 `schedule()` 앞부분(sched.c:117–119), `wake_up`(:191), `interruptible_sleep_on`의 `(**p).state=0`(:180)
  - UNINTERRUPTIBLE→RUNNING: `wake_up`(:191), `sleep_on`의 `tmp->state=0`(:164), `copy_process` 마지막(fork.c:131)
  - RUNNING→ZOMBIE: `do_exit`(exit.c:130)
  - ZOMBIE→소멸: `sys_waitpid`→`release`(exit.c:176, 20–33)
  - STOPPED: 정의(sched.h:23)와 `waitpid`의 case(exit.c:166)만 있고 **진입 코드 없음** — "0.11에 미구현"으로 표시
  - 변경되는 데이터: `state`, `counter`(RUNNING 선택 시 매 틱 감소), 대기 큐 포인터 `*p`. 유지 조건: `schedule()`은 `state==0`인 태스크만 고른다.
- **"실행 중"은 상태 값이 아님**: `current`가 가리키는 태스크 = CPU 점유. `state`에 "실행 중" 값은 없고 RUNNING 중 하나가 `current`일 뿐 — 상태도에 별도 표기.
- **모드·선택지 비교 (필수, 슬라이드 16)**: 범위 = "`schedule()`이 호출되는 경로". 선택지: (a) 타이머 틱에서 `do_timer`→`schedule`(cpl≠0 조건, sched.c:332–335), (b) 시스템 콜 복귀 직전 `reschedule`(system_call.s:95–100, state≠0 또는 counter==0), (c) 태스크 자발 호출 — `sleep_on`/`interruptible_sleep_on`/`sys_pause`/`do_exit`/`sys_waitpid`(sched.c:162,178,147; exit.c:133,188), (d) `release()`(exit.c:29). 비교 축: 누가 부르는가(인터럽트/시스템 콜/커널 함수), 현재 태스크 상태, 복귀 지점(`ret_from_sys_call`인가 호출자 다음 줄인가). 선점 정책이나 CPU 모드와 섞지 않는다.
- **보조 비교 (슬라이드 24)**: 범위 = `sleep_on` vs `interruptible_sleep_on` — 상태 값, 시그널로 깨어나는가, 사용처(buffer.c vs tty_io.c), `repeat` 루프 유무.

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문, 지도(04의 `timer_interrupt`에서 이어짐) |
| 03–08 | 18 | 배경: 태스크란 무엇인가, `task_struct`·`tss_struct`, `task[]`/`current`/`jiffies`, task 0 |
| 09–15 | 22 | 타이머 경로: 8253·`sched_init`, `_timer_interrupt`, `do_timer`, `counter` 감소, cpl 조건 |
| 16–19 | 15 | `schedule()` 호출 경로 비교, `schedule()` 본문, 재충전 식 계산 |
| 20–24 | 17 | 상태 변화도 2장, `sleep_on`/`wake_up`, 비교 |
| 25–28 | 13 | `switch_to`·TSS 전환, `sched_init`의 ltr/lldt, 커널 스택과 `esp0` |
| 29–36 | 20 | 강사 시연 A/B/C + 캡처 |
| 37–40 | 7 | 질문의 답, 오해 정리, 현대 커널 한 줄 |
| 41–42 | 3 | 이해 확인, 정리·07 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 06. 태스크와 스케줄링 | 제목과 핵심 질문 "타이머 틱 한 번에 실행 중인 태스크가 어떻게 바뀌는가?". 04의 `_timer_interrupt`에서 `call _do_timer` 다음을 오늘 본다고 연결. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 06 강조. 04(인터럽트 진입)·05(libc·errno)→06(틱·스케줄)→07(fork가 두 번째 태스크를 만든다). 11(exit/wait: ZOMBIE)과의 점선, 16(파이프: 오늘의 `sleep_on`/`wake_up`을 생산자·소비자로 사용)과의 점선. | 지도 |
| 03 | 태스크란 커널이 기억하는 한 묶음 | CPU는 하나, 프로그램은 여럿. 각 프로그램의 "멈춘 지점 + 레지스터 + 메모리 + 파일" 묶음을 `task_struct` 하나에 둔다. 1회차 "프로세스"와 같은 것을 0.11 소스는 task라고 부름. | 배경 |
| 04 | `struct task_struct` 전체 | `sched.h:78–107` 전체를 한 화면에, 다섯 구역(80–85 하드코딩, 87–94 pid·시간, 96–102 fs, 104 ldt, 106 tss) 색 구분. "앞 세 필드는 `system_call.s:48–53`의 오프셋과 맞아야 한다"는 주석 강조. | 코드 |
| 05 | `state`, `counter`, `priority` | 80–82 세 줄. state 주석 `-1 unrunnable, 0 runnable, >0 stopped`와 실제 값(sched.h:19–23) 대조. counter = 남은 틱, priority = 재충전 기준. INIT_TASK(113–114)는 둘 다 15. | 코드 |
| 06 | `struct tss_struct` | `sched.h:51–76`. CPU가 태스크 전환 시 저장/복원하는 레지스터 전부 + esp0/ss0(04의 "커널 스택으로 전환" 출처) + cr3 + ldt. 그림: 104바이트 배치 요약. | 코드 |
| 07 | `task[]`, `current`, `jiffies`가 사는 곳 | `sched.c:53–72`. `union task_union` = task_struct와 4 KiB 커널 스택이 한 페이지. `init_task`, `current=&init_task.task`, `task[0]=…`, `jiffies=0`. 그림: 한 페이지 안에서 스택이 위에서 내려오는 모습. | 코드 |
| 08 | task 0은 무엇을 하는가 | `init/main.c:138–148` `fork()` 뒤 `for(;;) pause();`. `sched.c:100–102` 주석: task 0는 idle, 죽지 않고 잠들지 않음. `schedule()`에서 `next=0` 기본값(sched.c:126)이 "아무도 못 뛰면 task 0". | 코드 |
| 09 | 틱의 출처: 8253 | `sched.c:46` `LATCH=1193180/HZ`=11931, `:406–408` 모드 3 설정. HZ=100 → 10 ms마다 IRQ0. `:409` `set_intr_gate(0x20,…)`, `:410` PIC IRQ0 마스크 해제 — 04회차 게이트 표 재사용. | 코드 |
| 10 | `_timer_interrupt` 다시 읽기 | `system_call.s:176–197`. 189 `incl _jiffies`(여기서만 증가), 190–191 EOI, 192–194 `CS(%esp)&3`=CPL을 인자로 push, 195 `call _do_timer`, 197 `jmp ret_from_sys_call`. "복귀 경로가 시스템 콜과 같다"는 점이 스케줄 뒤 복귀를 가능하게 함. | 코드 |
| 11 | `do_timer` (1): 회계 | `sched.c:305–317`. `beepcount`, cpl에 따라 `utime`/`stime` 증가. 그림: 사용자 모드 중 틱 → utime, 커널 모드 중 틱 → stime. | 코드 |
| 12 | `do_timer` (2): 타이머 리스트 | `sched.c:319–331`. `next_timer->jiffies--`, 0 이하가 된 항목의 `fn()` 호출. `add_timer`(272–303)는 상대값 리스트라는 것만 한 줄. 플로피 모터용. | 코드 |
| 13 | `do_timer` (3): counter와 cpl 조건 | `sched.c:332–335` 네 줄. `if ((--current->counter)>0) return; current->counter=0; if (!cpl) return; schedule();`. 핵심: 커널 모드에서 틱이 오면 counter는 0이 돼도 `schedule()`을 **안 부른다** → 커널 코드는 선점되지 않음. | 코드 |
| 14 | 틱 한 번의 데이터 변화 | 표: 틱 전/후 `jiffies`, `current->counter`, `current->utime/stime`. counter가 1→0이 되는 틱에서만 `schedule()`. 시연 A에서 이 표를 실제 값으로 채운다 예고. | 배경 |
| 15 | 시스템 콜 끝에서도 스케줄 검사 | `system_call.s:95–100`. `state != 0`(시스템 콜 안에서 잠들었다 깨어난 경우) 또는 `counter == 0`이면 `reschedule`(76–78) → `ret_from_sys_call`을 반환 주소로 push하고 `jmp _schedule`. `schedule()`의 `ret`가 곧 `ret_from_sys_call`로 감. | 코드 |
| 16 | 비교: `schedule()`이 불리는 네 경로 | 범위 = `schedule()` 호출 지점. (a) `do_timer`(sched.c:335, cpl≠0·counter==0) / (b) `reschedule`(system_call.s:78) / (c) 자발적: `sleep_on`(:162), `interruptible_sleep_on`(:178), `sys_pause`(:147), `do_exit`(exit.c:133), `sys_waitpid`(exit.c:188) / (d) `release`(exit.c:29). 축: 호출자 종류, 호출 직전 `current->state`, `schedule()` 반환 후 어디로 가는가. | 비교 |
| 17 | `schedule()` (1): 깨우기 | `sched.c:104–120`. 역순 순회(`&LAST_TASK`→`&FIRST_TASK`, task 0 제외). alarm 만료 → SIGALRM 비트. `signal & ~(_BLOCKABLE & blocked)` 있고 INTERRUPTIBLE이면 RUNNING. `_S`/`_BLOCKABLE`(23–24). | 코드 |
| 18 | `schedule()` (2): 고르기 | `sched.c:124–135`. `c=-1, next=0`. RUNNING이고 `counter > c`인 태스크 → `next`. 역순 순회(`task[63]`→`task[1]`)에 `>`(strict)이므로 동률이면 **먼저 만난 인덱스 큰 쪽이 남는다**. `if (c) break;` — c==0이면 모두 counter 0 → 재충전. | 코드 |
| 19 | `schedule()` (3): 재충전 식 | `sched.c:136–139`. `counter = counter>>1 + priority` — **모든** 태스크(잠든 것 포함). 손계산 표: priority 15, counter 0/3/8인 세 태스크 → 15/16/19. 잠든 태스크는 깨어날 때 유리해짐(I/O 바운드 우대). 그다음 `switch_to(next)`(141). | 코드 |
| 20 | 상태 변화도 (1): 다섯 상태와 전환 | 상태 원 5개 + "current(실행 중)"는 RUNNING 안의 표시. 화살표마다 원인 함수와 줄: RUNNING→INTERRUPTIBLE(`sys_pause` 146, `interruptible_sleep_on` 177, `sys_waitpid` exit.c:187), RUNNING→UNINTERRUPTIBLE(`sleep_on` 161), →RUNNING(`wake_up` 191, `schedule` 117–119, `sleep_on` 164, `interruptible_sleep_on` 180), RUNNING→ZOMBIE(exit.c:130), ZOMBIE→소멸(`release` exit.c:27–28). STOPPED는 점선 + "진입 코드 없음". | 상태도 |
| 21 | 상태 변화도 (2): 변경 데이터와 유지 조건 | 표: 상태별로 변하는 데이터(`state`, `counter`(RUNNING·current일 때만 감소), 대기 큐 `*p`, `exit_code`(ZOMBIE)), 유지 조건(`schedule()`은 state==0만 선택, ZOMBIE는 `waitpid` 전까지 `task[]`에 남음), 재충전은 상태 무관. 호출 순서도(슬라이드 16)와 다른 그림임을 명시. | 상태도 |
| 22 | `sleep_on`과 `wake_up` | `sched.c:151–165`, `188–194`. `tmp=*p; *p=current;` — 대기 큐가 "포인터 하나 + 각자의 스택 변수 tmp"로 이어진 리스트. `wake_up`은 머리 하나만 깨우고, 깨어난 쪽이 `tmp->state=0`으로 다음을 깨움(164). 그림: 세 태스크가 `bh->b_wait`에 잠든 모양. | 코드 |
| 23 | `interruptible_sleep_on` | `sched.c:167–186`. `repeat:` — 깨어났는데 `*p != current`(내가 머리가 아님)이면 머리를 깨우고 다시 잠. 시그널로 깨어날 수 있으므로 `schedule()` 앞부분(117–119)과 짝. 사용처 `tty_io.c:126,136`. | 코드 |
| 24 | 비교: `sleep_on` vs `interruptible_sleep_on` | 범위 = 잠드는 두 함수. 축: 설정 상태(2 vs 1), 시그널로 깸(아니오/예), 깨어난 뒤 재검사(없음/`repeat`), 사용처(`buffer.c:40,225` 디스크 I/O / `tty_io.c:126,136` 키 입력 대기). | 비교 |
| 25 | `switch_to(n)` 매크로 | `sched.h:171–184`. `cmpl %%ecx,_current; je 1f` 같은 태스크면 아무것도 안 함. `movw %%dx,%1` — `__tmp.b`에 `_TSS(n)` 선택자. `xchgl %%ecx,_current` — `current` 갱신. `ljmp %0` — `__tmp`(오프셋 무시, 선택자만)로 far jump = TSS 전환. 이후 `clts` 조건. | 코드 |
| 26 | `ljmp`가 TSS로 가면 CPU가 하는 일 | 그림: 현재 레지스터 전부(EIP 포함 = `ljmp` 다음 줄) → `current` 이전 태스크의 TSS에 저장; 새 TSS에서 전부 로드; TR 갱신; LDTR 갱신(tss.ldt); CR3 — 0.11은 모두 `&pg_dir`(sched.h:128). "커널 스택도 바뀐다"(ss/esp 복원). 다시 선택되면 `ljmp` 다음 줄부터. | 배경 |
| 27 | `sched_init`: TSS/LDT 설명자와 ltr | `sched.c:385–412`. 392–393 task 0의 TSS/LDT를 GDT 4·5번에. 394–401 나머지 63개 슬롯 0으로. 403 NT 플래그 클리어(iret가 태스크 복귀로 해석되지 않게). 404–405 `ltr(0)`, `lldt(0)`. `_TSS(n)`=(n<<4)+(4<<3)(sched.h:155). | 코드 |
| 28 | 커널 스택과 `tss.esp0` | 04회차 `int 0x80` 시 CPU가 TSS의 ss0/esp0를 읽는다고 했다 → 그 값이 `PAGE_SIZE+(long)&init_task`(sched.h:128) / `copy_process`의 `PAGE_SIZE+(long)p`(fork.c:93, 07회차). 태스크마다 커널 스택이 자기 페이지 끝. `union task_union` 그림 재사용. | 코드 |
| 29 | 시연 환경 | lab QEMU `-s -S` + GDB. 중단점이 타이머 틱마다 걸리므로 `cond`·`ignore`·`display`를 미리 설정. 심볼명은 lab 빌드 기준 확인. 실패 시 사전 캡처. | 시연 |
| 30 | 시연 A: `break do_timer`, `jiffies`와 `counter` | `display jiffies`, `display current->pid`, `display current->counter`, `display $cpl`은 없으므로 `p/x *(long*)($esp+4)`(cpl 인자). `c` 5~6회 반복 → jiffies +1, counter -1 관찰. | 시연 |
| 31 | 캡처 A: 틱 연속 관찰 | GDB 로그: 연속 틱에서 jiffies 1씩 증가, 같은 pid의 counter 1씩 감소. 각주: lab 빌드, 수정 없음, 게스트는 셸 프롬프트 대기 중(대부분 task 0 또는 셸). 14장 표를 이 값으로 채움. | 캡처 |
| 32 | 시연 B: `counter`가 0이 되는 순간 | `break schedule`로 바꾸고 `bt` → 호출자가 `do_timer`인지 `reschedule`/`sleep_on`인지 확인(슬라이드 16 비교 연결). `p task[1]->state`, `p task[1]->counter` 등 살아 있는 태스크 나열(`p *task[i]`의 state/counter/priority/pid만). | 시연 |
| 33 | 캡처 B: `bt`와 태스크 표 | `bt` 출력(`schedule ← do_timer ← timer_interrupt` 또는 `schedule ← sys_pause ← system_call`)과 각 task의 state/counter/priority. 각주 포함. | 캡처 |
| 34 | 시연 C: `switch_to` 전후 `current` | `break schedule` 뒤 `finish`가 안 되는 이유(ljmp로 다른 태스크로 감) 설명. 대신 `watch current`(hw watchpoint) 또는 `switch_to`의 `ljmp` 주소에 `break` 후 `stepi` → `p current->pid`, `p/x $esp`(커널 스택이 다른 페이지로), `info registers tr`은 QEMU gdbstub이 안 줄 수 있음 → 대체는 `p/x $cs`와 `$esp` 상위 비트. | 시연 |
| 35 | 캡처 C: 전환 전/후 | 두 캡처 나란히: `current->pid`, `$esp`, `$eip`. 전환 후 `$eip`가 `ljmp` 다음 명령(`cmpl %%ecx,_last_task_used_math`)인 점. 각주: 환경·수정 여부. 셸 외에 둘째 태스크가 필요하면 백그라운드 명령 하나 실행. | 캡처 |
| 36 | 관찰 vs 추론 구분 | 오늘 실제 본 것: jiffies 증가, counter 감소, bt, current 변화. 소스로 추론한 것: TSS 내부 저장 순서(CPU 동작, GDB로 직접 안 보임), 재충전 값(틱 수가 많아 시연 시간 내 반복 재현은 어려움). | 캡처 |
| 37 | 질문의 답: 틱 한 번의 경로 | IRQ0 → IDT[0x20] → `_timer_interrupt`(`jiffies++`) → `do_timer(cpl)` → `counter--` → (0이고 cpl=3) `schedule()` → 깨우기 → 고르기/재충전 → `switch_to(next)` → `ljmp` TSS → 새 태스크의 `ljmp` 다음 줄 → … → 그 태스크의 `ret_from_sys_call` → `iret`. 각 단계에 파일:줄. | 정리 |
| 38 | 왜 커널 모드에서는 안 바꾸는가 | `do_timer`의 `if (!cpl) return;`(334). 0.11 커널은 비선점: 커널 안에서는 스스로 `schedule()`을 부를 때만 전환. 장점(락 불필요) / 비용(긴 커널 작업 중 응답 지연). 현대 커널의 선점은 19회차에서. | 정리 |
| 39 | 흔한 오해 바로잡기 | "schedule은 타이머만 부른다"(아니다, 슬라이드 16), "counter는 우선순위다"(남은 틱; priority가 기준), "STOPPED 상태가 있다"(정의만), "task 0도 schedule 대상"(루프는 `p > &FIRST_TASK`로 제외, next=0은 기본값), "switch_to가 레지스터를 직접 저장한다"(CPU가 TSS에). | 정리 |
| 40 | 현대 커널 한 줄 | 현대 Linux는 TSS 전환 대신 소프트웨어 문맥 전환, CFS 등 정책도 다름. 하지만 "틱 → 회계 → 필요 시 선택 → 전환"의 골격과 `state` 개념은 같다. 상세는 19회차. | 배경 |
| 41 | 이해 확인 질문 | 아래 4문항, 정답 클릭 후 표시. | 질문 |
| 42 | 정리와 다음 회차 | 정리 4줄. 07 예고: "`task[1]`은 누가 어떻게 만들었나? `copy_process`가 TSS의 `eax`를 0으로 두면 자식은 `fork()`에서 0을 받는다 — `switch_to`가 TSS를 통째로 복원하기 때문". | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
공통: lab QEMU `-s -S`, GDB `target remote :1234`. 부팅 완료(셸 프롬프트) 후 중단점. 틱 중단점은 10 ms마다 걸리므로 관찰 뒤 반드시 `delete`. 심볼명은 lab 빌드 기준(`info functions do_timer`로 확인).

- **A. 틱마다 `jiffies`·`counter`**
  - 명령: `break do_timer`, `display jiffies`, `display current->pid`, `display current->counter`, `display/x *(long*)($esp+4)`(cpl), `c` ×6.
  - 기대: jiffies가 1씩 증가. 같은 pid가 연속이면 counter가 1씩 감소. 프롬프트 대기 중이면 `current->pid`=0(task 0, `pause` 루프)이고 cpl=3인 경우가 많음. counter가 0에 도달한 틱 다음 정지에서 pid가 바뀔 수 있음.
  - 대체: 사전 캡처 로그 1장.
- **B. `schedule()`의 호출자와 태스크 표**
  - 명령: `delete`, `break schedule`, `c`, `bt`, `p task[0]->state`, `p task[1]->pid`, `p task[1]->state`, `p task[1]->counter`, `p task[1]->priority`(존재하는 인덱스까지).
  - 기대: `bt`에 `do_timer`/`timer_interrupt` 또는 `sys_pause`/`system_call`(task 0가 pause에서 부름). task 1(init)은 `waitpid`로 INTERRUPTIBLE(=1), 셸은 tty 입력 대기로 INTERRUPTIBLE(=1)인 경우가 보통.
  - 대체: 사전 캡처 2장.
- **C. `switch_to` 전후**
  - 명령: `schedule`에 멈춘 뒤 `disassemble`로 `ljmp` 주소를 찾아 `break *<addr>`, `c`, `p current->pid`, `p/x $esp`, `stepi`, `p current->pid`, `p/x $esp`, `p/x $eip`. 둘째 태스크 확보용으로 게스트 셸에서 `sleep` 류 명령이나 루프를 백그라운드로 실행해 둔다(lab 이미지에 있는 명령으로 사전 확인).
  - 기대: `stepi` 후 pid와 `$esp`(다른 4 KiB 페이지)가 바뀜. `$eip`는 `ljmp` 바로 다음 명령.
  - 대체: QEMU gdbstub에서 `stepi`가 `ljmp` 태스크 전환을 한 번에 넘기지 못하거나 멈추면, `break *<ljmp 다음 주소>`로 다시 시도. 그래도 실패하면 사전 캡처 2장.

## 이해 확인 질문과 정답
1. **Q.** 셸이 `read()` 안에서 키 입력을 기다리는 동안 타이머 틱이 100번 왔다. 셸의 `counter`는 얼마나 줄었는가? **A.** 0. `do_timer`는 `current->counter`만 줄이고(sched.c:332), 잠든 셸은 `current`가 아니다. 오히려 다른 태스크들이 모두 0이 되어 재충전이 일어나면 셸의 counter는 `counter/2 + priority`로 **늘어난다**(136–139).
2. **Q.** 커널이 `sys_write` 중일 때 틱이 와서 `counter`가 0이 됐다. 즉시 `schedule()`이 불리는가? **A.** 아니다. `do_timer`의 `if (!cpl) return;`(334) 때문에 커널 모드에서는 돌아간다. 대신 `sys_write`가 끝난 뒤 `system_call.s:99–100`의 `cmpl $0,counter; je reschedule`에서 `schedule()`로 간다.
3. **Q.** task 0의 `pause()`는 왜 영원히 잠들지 않는가? **A.** `sys_pause`가 `state=TASK_INTERRUPTIBLE`로 두고 `schedule()`을 불러도, `schedule()`의 선택 루프는 `c==0`일 때 `next=0`을 유지하므로(125–126) 뛸 태스크가 없으면 task 0로 `switch_to(0)`(현재와 같으면 아무것도 안 함)하고 `sys_pause`가 그냥 반환한다. `main.c:142–146` 주석.
4. **Q.** `switch_to(n)`에서 `ljmp`의 목적지 오프셋(`__tmp.a`)은 왜 설정하지 않는가? **A.** 선택자가 TSS 설명자를 가리키면 CPU는 오프셋을 무시하고 TSS 전환을 수행한다. 새 EIP는 목적지 TSS의 `eip` 필드에서 온다. `sched.h:171–177`.

## 처음 등장하는 용어
- **태스크(task)**: 0.11 소스에서 프로세스를 부르는 이름. `task_struct` 하나.
- **`current`**: CPU를 점유 중인 태스크 포인터.
- **`jiffies`**: 부팅 후 타이머 틱 수(HZ=100).
- **틱(tick)**: 8253이 만드는 10 ms 주기 IRQ0.
- **`counter` / `priority`**: 남은 시간 조각(틱) / 재충전 기준값.
- **타임 슬라이스**: counter가 가리키는 연속 실행 허용량.
- **대기 큐(`struct task_struct **p`)**: 잠든 태스크를 잇는 포인터 하나짜리 리스트.
- **TSS 전환**: 세그먼트 선택자가 TSS를 가리키는 far jump로 CPU가 레지스터를 저장·복원하는 x86 기능.
- **`esp0`/`ss0`**: 권한 0으로 진입할 때 쓸 커널 스택.
- **비선점(non-preemptive) 커널**: 커널 모드 실행 중에는 타이머가 태스크를 바꾸지 않음.
- **좀비(ZOMBIE)**: 종료했지만 부모가 `waitpid`로 거두기 전까지 `task[]`에 남은 상태.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `TASK_STOPPED`로 들어가는 코드가 0.11에 없다. "SIGSTOP으로 멈춘다"고 말하지 말 것(정의와 `waitpid`의 case만 있음: sched.h:23, exit.c:166).
- "실행 중"은 `state` 값이 아니다. RUNNING 여러 개 중 `current` 하나가 CPU를 갖는다.
- `counter`를 "우선순위"라고 부르지 말 것. `priority`는 재충전량, `counter`는 남은 틱.
- 재충전 식은 **모든** 태스크(잠든 것 포함)에 적용된다. "RUNNING 태스크만 재충전"이라고 말하지 말 것(136–139는 상태 검사 없음).
- `schedule()`은 타이머 외에도 여러 곳에서 불린다(슬라이드 16). "타이머 인터럽트 핸들러 = 스케줄러"로 축약하지 말 것.
- `switch_to`가 레지스터를 "코드로" 저장한다고 말하지 말 것. `ljmp` 한 명령으로 CPU가 TSS에 저장·복원한다. 현대 커널의 소프트웨어 전환과 다르다.
- `tss.cr3`가 태스크마다 다르다고 말하지 말 것. 0.11은 모두 `pg_dir` 하나(sched.h:128)이고 주소 분리는 LDT base(07·08회차).
- `add_timer`/플로피 타이머는 "`do_timer`가 호출하는 부가 리스트"까지만. 플로피 드라이버는 13회차.
- 시연 A의 pid·counter 값은 실행마다 다르다. 캡처 값을 "항상 이렇다"고 말하지 말 것.
- CFS·O(1) 스케줄러 등 현대 정책 설명은 19회차. 오늘은 한 줄 비교만.

---

# 07. fork()와 프로세스 생성

## 핵심 질문
fork() 이후 부모와 자식은 어디에서 다시 실행되는가?

## 학습 목표 (3~5개)
1. `fork()`가 `_syscall0` → `int $0x80` → `sys_call_table[2]` → `_sys_fork`(어셈블리) → `find_empty_process` → `copy_process`로 이어지는 경로를 04회차 프레임 그림 위에 겹쳐 그린다.
2. `copy_process`의 17개 인자가 전부 **`_system_call`과 `_sys_fork`가 push한 스택 값**임을 확인하고, 인자 이름과 스택 슬롯을 1:1로 대응시킨다.
3. `copy_process`가 새 `task_struct`를 한 페이지에 만들고 TSS를 채우는 순서를 읽으며, `tss.eax = 0`, `tss.eip = eip`, `tss.esp = esp`가 "자식이 `fork()` 직후 사용자 코드에서 0을 받는" 메커니즘임을 06회차 TSS 전환과 연결해 설명한다.
4. fork에서 **복사되는 것**(task_struct 본문, LDT base, 페이지 테이블 항목)과 **공유되는 것**(`struct file`·inode는 카운트 증가, 물리 페이지는 읽기 전용 공유)을 구분하고, 각 항목의 소스 줄을 가리킨다.
5. GDB에서 `copy_process`에 멈춰 부모·자식 두 `task_struct`를 비교하고 `task[nr]->tss.eax == 0`을 눈으로 확인한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/unistd.h` | 62 | `__NR_fork 2` |
| `include/unistd.h` | 133–144 | `_syscall0` — `int $0x80`, 반환값 `"=a"(__res)` |
| `include/linux/sys.h` | 74 | `sys_call_table` 세 번째 항목 `sys_fork` |
| `init/main.c` | 12–24 | 주석 + `static inline _syscall0(int,fork)` — main에서 fork가 inline이어야 하는 이유(스택 사용 금지) |
| `init/main.c` | 137–140 | `move_to_user_mode(); if (!fork()) { init(); }` — 최초 fork |
| `init/main.c` | 179–188 | `init()`의 `if (!(pid=fork())) {…execve…} if (pid>0) while (pid != wait(&i))` — 반환값으로 부모/자식 분기 |
| `kernel/system_call.s` | 80–94 | `_system_call` — push ds/es/fs/edx/ecx/ebx, `call _sys_call_table(,%eax,4)` (04 복습) |
| `kernel/system_call.s` | 208–219 | `_sys_fork` — `call _find_empty_process`, 음수면 ret, `push %gs; pushl %esi; pushl %edi; pushl %ebp; pushl %eax(nr)`, `call _copy_process`, `addl $20,%esp` |
| `kernel/system_call.s` | 17–31 | 스택 배치 주석 — `copy_process` 인자 `ebx…ss`의 출처 |
| `kernel/fork.c` | 22 | `long last_pid=0` |
| `kernel/fork.c` | 24–37 | `verify_area` (참고: 09회차 COW 쓰기 검증) |
| `kernel/fork.c` | 39–61 | `copy_mem` — `get_limit(0x0f/0x17)`, 분리 I&D 금지 panic, `new_base = nr*0x4000000`, `set_base(ldt[1]/[2])`, `copy_page_tables` 실패 시 `free_page_tables` + `-ENOMEM` |
| `kernel/fork.c` | 68–71 | `copy_process` 시그니처 17개 인자 |
| `kernel/fork.c` | 77–81 | `get_free_page()` → `task[nr]=p` → `*p = *current` (구조체 통째 복사, 커널 스택은 미복사) |
| `kernel/fork.c` | 82–91 | state=UNINTERRUPTIBLE, pid, father, `counter=priority`, signal/alarm/leader 0, 시간 0, `start_time=jiffies` |
| `kernel/fork.c` | 92–112 | TSS 채우기 — 93 `esp0 = PAGE_SIZE+(long)p`, 94 `ss0=0x10`, 95 `eip=eip`, 96 `eflags`, **97 `eax = 0`**, 98–104 ecx/edx/ebx/esp/ebp/esi/edi, 105–110 세그먼트 `& 0xffff`, 111 `ldt=_LDT(nr)`, 112 `trace_bitmap` |
| `kernel/fork.c` | 113–114 | 수학 코프로세서 상태 저장 (참고) |
| `kernel/fork.c` | 115–119 | `copy_mem` 실패 시 `task[nr]=NULL; free_page(p); -EAGAIN` |
| `kernel/fork.c` | 120–128 | 공유 카운트 — `filp[i]->f_count++`, `pwd/root/executable->i_count++` |
| `kernel/fork.c` | 129–132 | GDT에 TSS/LDT 설명자 등록, `state = TASK_RUNNING` ("do this last"), `return last_pid` |
| `kernel/fork.c` | 135–147 | `find_empty_process` — `last_pid` 증가·중복 검사(`repeat`), 빈 `task[i]` 인덱스(1부터) 반환, 없으면 `-EAGAIN` |
| `include/linux/sched.h` | 51–76 | `tss_struct` (05 복습) — `copy_process` 92–112이 채우는 필드 |
| `include/linux/sched.h` | 155–156 | `_TSS(n)`, `_LDT(n)` — GDT 인덱스 계산 |
| `include/linux/sched.h` | 171–184 | `switch_to` — 자식이 처음 실행될 때 TSS 복원 경로 (05 복습) |
| `include/linux/sched.h` | 211–212, 226 | `set_base`, `set_limit`, `get_base` |
| `include/linux/sched.h` | 128 | INIT_TASK의 `tss.cr3 = &pg_dir` — 자식도 같은 값(`*p=*current`) |
| `mm/memory.c` | 150–189 | `copy_page_tables(from,to,size)` — 참고만: 158–159 4 MiB 정렬 panic, 163–171 디렉터리 항목·새 페이지 테이블, 172 `nr = (from==0)?0xA0:1024`, 177 `this_page &= ~2`(읽기 전용), 179–184 `mem_map[]++`와 부모도 읽기 전용, 187 `invalidate()` |
| `mm/memory.c` | 39 | `invalidate()` 매크로 (CR3 재로드) |
| `include/linux/fs.h` | 107, 119 | `m_inode.i_count`, `file.f_count` |
| `include/errno.h` | 30–31 | `EAGAIN 11`, `ENOMEM 12` |
| `kernel/exit.c` | 106–123 | 참고(대칭): `do_exit`가 `free_page_tables`, `sys_close`, `iput`로 fork의 복사·공유를 되돌리는 순서 (11회차) |
| `kernel/sched.c` | 104–142 | `schedule()` — 자식이 처음 선택되는 경로 (05 복습) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수, 슬라이드 23)**: 범위 = "새 태스크 슬롯 `task[nr]`의 생애 초기". 상태: `비어 있음(task[nr]==NULL)` → `[find_empty_process가 nr 반환]` `예약됨(아직 NULL)` → `[get_free_page, task[nr]=p]` `페이지 확보` → `[*p=*current; state=UNINTERRUPTIBLE]` `부모 복사본(실행 불가)` → `[TSS 채움, copy_mem, 카운트 증가, GDT 등록]` `자식 준비` → `[state=TASK_RUNNING]` `실행 가능` → `[schedule → switch_to(nr)]` `자식 실행 중(사용자 모드, eax=0)`. 실패 전환: `copy_mem` 실패 → `task[nr]=NULL; free_page` → `비어 있음`. 각 화살표에 변경 데이터(`task[]`, `state`, `tss.*`, `ldt[].base`, `f_count`, `i_count`, GDT 항목)와 유지 조건(UNINTERRUPTIBLE 동안 `schedule()`이 고르지 않음).
- **부모 쪽 상태 (슬라이드 24)**: 부모는 `copy_process` 내내 RUNNING·`current`. `sys_fork` 반환 후 `ret_from_sys_call`로 `iret` → 사용자 모드, EAX=last_pid. 자식과 부모의 "다시 실행되는 지점"을 한 그림에.
- **모드·선택지 비교 (필수, 슬라이드 25)**: 범위 = "fork 시 자식이 받는 각 자원의 처리 방식". 선택지(처리 방식): ① 값 복사(`*p=*current`로 복사 후 일부 덮어씀) ② 새로 만듦 ③ 참조 공유 + 카운트 증가 ④ 페이지 테이블 복사 + 물리 페이지 읽기 전용 공유. 행(자원): `task_struct` 본문·시그널·시간(①, fork.c:81–91) / 커널 스택·TSS·pid·LDT base(②, 77–112, copy_mem 52–55) / `filp[]`·`pwd`·`root`·`executable`(③, 120–128) / 사용자 코드·데이터 페이지(④, copy_mem 56, memory.c:177–184). 축: 소스 줄, 자식이 바꾸면 부모에 보이는가, 해제 시점(`do_exit` 대칭 줄). CPU 모드·태스크 상태와 섞지 않는다.
- **보조 비교 (슬라이드 27)**: 범위 = "`fork()` 반환값" — 부모(EAX=`last_pid`>0, fork.c:132) / 자식(EAX=0, `tss.eax`=0, fork.c:97) / 실패(EAX<0 → `_syscall0`이 `errno=-__res; return -1`, 원인 `find_empty_process`/`get_free_page`/`copy_mem`).

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문, 지도(05 TSS 전환·04 프레임 위에 올라감) |
| 03–07 | 15 | 배경: `fork()` 사용법과 두 번 반환, main.c의 최초 fork, `_syscall0`·`sys_fork` 진입 |
| 08–12 | 20 | `_sys_fork` 어셈블리, 17개 인자와 스택 슬롯 대응, `find_empty_process` |
| 13–19 | 25 | `copy_process` 한 구역씩: 페이지 확보·복사, TSS, `copy_mem`, 공유 카운트, GDT, RUNNING |
| 20–22 | 10 | `copy_page_tables` 참고(결과만), 자식이 0을 받는 메커니즘 |
| 23–27 | 15 | 상태 변화도 2장, 자원 처리 비교, 반환값 비교 |
| 28–36 | 22 | 강사 시연 A/B/C + 캡처 |
| 37–40 | 5 | 질문의 답, 오해 정리, 현대 커널 한 줄 |
| 41–42 | 3 | 이해 확인, 정리·08 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 07. fork()와 프로세스 생성 | 제목과 핵심 질문 "fork() 이후 부모와 자식은 어디에서 다시 실행되는가?". 답은 "둘 다 `int $0x80` 다음 명령, 단 EAX가 다르다"임을 끝에 GDB로 보인다고 예고. | 제목 |
| 02 | 20회차 지도 | 07 강조. 04(프레임), 06(TSS·`switch_to`)가 재료, 05(libc 래퍼)로 사용자 쪽 `fork()` 호출을 본다. 08·09(페이지 테이블·COW)는 오늘 `copy_mem`에서 "결과만" 보고 넘기는 부분. 10(exec)·11(exit/wait)은 fork의 뒤, 15(fd 공유)·16(파이프)은 오늘의 `filp` 복사·`f_count++`를 다시 쓴다. | 지도 |
| 03 | `fork()`의 약속 | 사용자 관점: 한 번 부르면 두 번 돌아온다. 부모에게 자식 pid, 자식에게 0, 실패 -1. `init/main.c:179–188` 코드로 `if (!(pid=fork()))` 패턴. "같은 코드, 같은 지점, 다른 값". | 배경 |
| 04 | 최초의 fork: main.c | `init/main.c:137–140`. `move_to_user_mode()` 직후 task 0이 `fork()` → task 1(`init()`). `main.c:12–24` 주석: fork가 inline이어야 하는 이유(task 0의 사용자 스택이 자식과 공유되므로 함수 호출로 스택을 쓰면 안 됨). | 코드 |
| 05 | `_syscall0(int,fork)` | `unistd.h:133–144` 전개: `int fork(void){ long __res; asm("int $0x80":"=a"(__res):"0"(2)); …}`. `__NR_fork=2`(unistd.h:62) → `sys.h:74`의 세 번째 `sys_fork`. 04회차 `_syscall3`과 차이는 인자 없음뿐. | 코드 |
| 06 | 04회차 프레임 다시 | `system_call.s:17–31` 12슬롯 그림 재게시. `_system_call:80–94`가 push한 ds/es/fs/edx/ecx/ebx + CPU가 push한 eip/cs/eflags/esp/ss. "이 스택이 자식의 TSS 재료가 된다"고 예고. | 코드 |
| 07 | `sys_fork`는 C 함수가 아니다 | `sys.h:3` `extern int sys_fork();`지만 정의는 `system_call.s:208–219`. 이유: `copy_process`에 넘길 레지스터(gs, esi, edi, ebp)가 `_system_call`에서 push되지 않았으므로 어셈블리에서 추가 push 필요. | 코드 |
| 08 | `_sys_fork` 한 줄씩 | `system_call.s:208–219`. 209 `call _find_empty_process` → eax=nr. 210–211 음수면 `1: ret`(실패). 212–216 `push %gs; pushl %esi; pushl %edi; pushl %ebp; pushl %eax`. 217 `call _copy_process`. 218 `addl $20,%esp`(5개 정리). 219 `ret` → `_system_call:95`의 `pushl %eax`. | 코드 |
| 09 | 17개 인자 = 스택 17슬롯 | `fork.c:68–71` 시그니처와 스택 그림을 나란히. `nr,ebp,edi,esi,gs`(sys_fork가 push) / `none`(= `call _copy_process`의 복귀 주소가 아니라 **`_system_call`의 `call _sys_call_table`이 남긴 복귀 주소**) / `ebx,ecx,edx,fs,es,ds`(_system_call push) / `eip,cs,eflags,esp,ss`(CPU push). C 함수는 그저 스택을 인자로 읽는다. | 코드 |
| 10 | `none`의 정체 | `_sys_fork`는 `call`로 들어왔으므로 `_system_call:94`의 복귀 주소가 ebx 아래에 있다. `copy_process`는 이를 `none`으로 받아 무시. 그림으로 `call` 두 번(`_sys_call_table` → `_sys_fork`, `_sys_fork` → `_copy_process`)의 복귀 주소 위치. | 코드 |
| 11 | `find_empty_process` | `fork.c:135–147`. `last_pid`(22) 증가, 음수 넘침 시 1. `repeat`: 살아 있는 task 중 같은 pid가 있으면 다시 증가. 그다음 `task[1..63]` 중 NULL인 첫 인덱스 반환. pid와 슬롯 번호 nr이 다른 값임을 강조. `-EAGAIN`(errno.h:30). | 코드 |
| 12 | pid vs nr | 표: pid(전역 증가, 사용자에게 보이는 번호) / nr(`task[]` 인덱스 1~63, TSS·LDT GDT 위치 `_TSS(nr)`, 선형 주소 base `nr*0x4000000`). 같은 pid 1이라도 재부팅마다 nr이 같고, pid 100번대도 nr은 작을 수 있음. | 배경 |
| 13 | `copy_process` (1): 페이지 하나 = task_struct + 커널 스택 | `fork.c:77–81`. `get_free_page()`(memory.c:63) → 4 KiB. `task[nr]=p`. `*p = *current` — 구조체 대입 한 줄로 부모 전부 복사. 주석 "doesn't copy the supervisor stack": 자식 커널 스택은 비어 있다 → 자식은 커널 안의 어디로도 "돌아갈" 곳이 없고 **TSS의 eip/esp로 곧장 사용자 모드로 간다**. | 코드 |
| 14 | `copy_process` (2): 덮어쓰는 필드 | `fork.c:82–91`. `state=TASK_UNINTERRUPTIBLE`(아직 고르지 말 것), `pid=last_pid`, `father=current->pid`, `counter=priority`(05: 새 태스크는 꽉 찬 타임 슬라이스), `signal=0`, `alarm=0`, `leader=0`, 시간 0, `start_time=jiffies`. 복사된 채 남는 것: `priority`, `blocked`, `sigaction[]`, uid/gid, `umask`, `tty`, `close_on_exec`. | 코드 |
| 15 | `copy_process` (3): TSS 채우기 | `fork.c:92–112`. `esp0 = PAGE_SIZE+(long)p`(커널 스택 = 자기 페이지 끝, 05의 esp0), `ss0=0x10`. `eip=eip`(int 0x80 다음 명령), `eflags`, **`eax=0`**, 나머지 레지스터 = 스택 값 그대로, `esp=esp`(부모의 사용자 ESP), 세그먼트 `&0xffff`, `ldt=_LDT(nr)`, `trace_bitmap=0x80000000`. 그림: 04 프레임 슬롯 → TSS 필드 화살표. | 코드 |
| 16 | 왜 `tss.eax = 0`이 "자식은 0을 받는다"가 되는가 | 06회차 `switch_to`: `ljmp`로 TSS 전환 시 CPU가 TSS의 eax…eip…esp를 전부 로드. 자식이 처음 선택되면 레지스터 = TSS 값 → EIP는 `int $0x80` 다음, CS=0x0f(사용자), EAX=0. `_syscall0`의 `"=a"(__res)`가 0을 읽어 `return 0`. 부모는 `ret_from_sys_call`의 `popl %eax`로 `last_pid`. | 코드 |
| 17 | `copy_process` (4): `copy_mem` | `fork.c:39–61`. `get_limit(0x0f)`/`(0x17)` 현재 LDT 한계, `get_base(current->ldt[1]/[2])`. 48–51 코드·데이터 base가 다르면 panic. 52 `new_base = nr*0x4000000`(64 MiB × nr). 53–55 `p->start_code`, `set_base(ldt[1])`, `set_base(ldt[2])`. 56 `copy_page_tables(old,new,data_limit)` 실패 시 되돌리고 `-ENOMEM`. | 코드 |
| 18 | 자식의 주소 공간은 "번호 × 64 MiB" | 그림: 선형 주소 공간 4 GiB에 nr별 64 MiB 칸. 부모 nr=1 → 0x4000000, 자식 nr=2 → 0x8000000. 사용자 코드의 주소 0은 LDT base 덕에 서로 다른 선형 주소. 08회차 핵심 질문("같은 숫자 주소가 두 프로세스에서 왜 다른 메모리")의 절반이 여기 있음을 짚고, 페이징은 07로 넘김. | 배경 |
| 19 | `copy_process` (5): 공유 카운트·GDT·RUNNING | `fork.c:120–132`. `filp[i]->f_count++`(fs.h:119), `pwd/root/executable->i_count++`(fs.h:107) — 포인터는 `*p=*current`로 이미 복사됐고 **같은 객체**를 가리키므로 카운트만. 129–130 GDT에 TSS/LDT 설명자(`set_tss_desc`/`set_ldt_desc`, system.h:65–66). 131 `state=TASK_RUNNING` "do this last". 132 `return last_pid`. | 코드 |
| 20 | `copy_page_tables`: 결과만 (참고) | `mm/memory.c:150–189`. 오늘 읽는 범위: 163–171(새 페이지 테이블 한 장 `get_free_page`, 디렉터리 항목 `|7`), 172(`from==0`이면 0xA0개 = task 0의 640 KiB만), 177 `this_page &= ~2`(쓰기 금지), 179–184(`mem_map[]++`, 부모 항목도 쓰기 금지로 바꿈), 187 `invalidate()`. 내부 비트 의미는 07, 쓰기 시 일어나는 일은 08. | 코드 |
| 21 | 복사된 것은 "표", 공유된 것은 "페이지" | 그림: 부모 페이지 테이블 → 자식 페이지 테이블(새 페이지, 항목 복사) → 둘 다 같은 물리 페이지를 R/O로. `mem_map` 카운트 2. "fork는 메모리를 복사하지 않는다"의 정확한 의미. 09회차에서 자식이 쓸 때 어떻게 되는지. | 배경 |
| 22 | 자식의 첫 실행 경로 | 05 `schedule()`: 자식 counter=priority(가득)이므로 곧 선택될 가능성 높음 → `switch_to(nr)` → `ljmp` → CPU가 자식 TSS 로드 → CS:EIP = 0x0f:(int 0x80 다음) → `_syscall0` 뒷부분 `if (__res>=0) return 0`. 자식은 `ret_from_sys_call`을 **거치지 않는다**(커널 스택이 비어 있으므로). | 코드 |
| 23 | 상태 변화도: `task[nr]` 슬롯의 탄생 | 상태 6개(비어 있음 → 예약 → 페이지 확보 → 부모 복사본·UNINTERRUPTIBLE → 자식 준비 → RUNNING → 자식 실행 중). 각 화살표에 원인 코드(fork.c 줄), 변경 데이터(`task[nr]`, `state`, `tss.*`, `ldt[].base`, `f_count`, `i_count`, GDT), 유지 조건(UNINTERRUPTIBLE 동안 `schedule()` 선택 제외). 실패 화살표: 115–118 → 비어 있음. | 상태도 |
| 24 | 두 태스크가 다시 실행되는 지점 | 한 그림에 부모·자식. 부모: `copy_process` return → `_sys_fork ret` → `_system_call:95 pushl %eax` → `ret_from_sys_call` → `iret` → 사용자, EAX=pid. 자식: (나중에) `switch_to` → TSS → 사용자, EAX=0. 공통: 같은 EIP, 같은 ESP 값(단 선형 주소는 base가 달라 다른 페이지 테이블을 통함), 같은 EFLAGS. 상태도와 구분되는 "호출 순서도". | 상태도 |
| 25 | 비교: 자식이 받는 자원의 처리 방식 | 범위 = fork 시 자원 처리. 행: task_struct 본문(값 복사, 81) / 커널 스택·TSS·pid·LDT base(새로 만듦, 77,92–112,52–55) / `filp[]`·`pwd`·`root`·`executable`(참조 공유+카운트, 120–128) / 사용자 페이지(테이블 복사+R/O 공유, 56, memory.c:177–184). 열: 소스 줄, 자식이 바꾸면 부모에 보이는가(아니오/아니오/**예**: f_pos 공유/09회차 전까지 쓰기 불가), 해제 대칭(`do_exit` exit.c:106–107, 115–123; `release` 20–33). | 비교 |
| 26 | `f_count`가 뜻하는 것 | `struct file`(fs.h:116–119)은 열린 파일 하나의 오프셋(`f_pos`)을 가짐. 부모·자식이 같은 `struct file`을 가리키므로 한쪽이 `write`하면 다른 쪽 `f_pos`도 움직임. `do_exit`의 `sys_close`(exit.c:115–117)가 카운트를 줄임. 15회차에서 inode와 함께 다시. | 코드 |
| 27 | 비교: `fork()` 반환값 세 가지 | 범위 = 반환값. 부모: `last_pid`(fork.c:132 → EAX 슬롯 → `popl %eax`). 자식: 0(fork.c:97 `tss.eax`). 실패: `-EAGAIN`(find_empty_process 146, get_free_page 실패 79, copy_mem 실패 118) → `_syscall0:142–143` `errno=11; return -1`. 열: 값, 출처 줄, 사용자 코드 분기(`main.c:179–186`). | 비교 |
| 28 | 시연 환경 | lab QEMU `-s -S` + GDB. `copy_process`는 셸이 명령을 실행할 때마다 호출되므로 게스트 셸에서 `ls` 한 번이 트리거. 심볼명은 lab 빌드 기준. 실패 시 사전 캡처. | 시연 |
| 29 | 시연 A: `break copy_process`, 인자 확인 | 게스트 `ls` → 정지. `info args`로 nr, eip, cs, eflags, esp, ss, eax 없음 확인(인자에 eax 없음!). `p/x cs`=0xf, `p/x ss`=0x17, `p/x eip`(사용자 주소, `int 0x80` 다음). `p nr`, `p last_pid`. | 시연 |
| 30 | 캡처 A: `info args` | 17개 인자 값 캡처. 09장 스택 그림과 대조: `none`은 커널 주소(`_system_call` 안), `cs`=0xf/`ss`=0x17는 사용자. 각주: lab 빌드, 수정 없음. | 캡처 |
| 31 | 시연 B: 두 `task_struct` 비교 | `finish`(copy_process 반환, 반환값 = pid) 직후: `p *current`와 `p *task[nr]`를 pid/father/state/counter/priority/start_time/filp[0] 필드만 추려 비교(`p current->pid`, `p task[<nr>]->pid`, `p task[<nr>]->father`, `p task[<nr>]->state`, `p task[<nr>]->filp[0]`, `p current->filp[0]`). | 시연 |
| 32 | 캡처 B-1: 부모·자식 필드 대조 | 두 열 표로 캡처: pid 다름, father = 부모 pid, state 둘 다 0, counter(자식 = priority), `filp[0]` **같은 포인터**, `filp[0]->f_count` 증가. 각주 포함. | 캡처 |
| 33 | 시연 B-2: `tss.eax == 0`, `tss.eip` | `p task[<nr>]->tss.eax`(0), `p/x task[<nr>]->tss.eip`, `p/x task[<nr>]->tss.esp`, `p/x task[<nr>]->tss.cs`(0xf), `p/x task[<nr>]->tss.esp0`(= task 페이지 + 0x1000), `p/x task[<nr>]->tss.ldt`, `p/x task[<nr>]->ldt[2]`(base 비트에 nr*0x4000000). `p/x current->tss.eax`는 아직 전환 전 값이라 의미 없음을 설명. | 시연 |
| 34 | 캡처 B-2: 자식 TSS | 캡처. `tss.eax=0`, `tss.eip`=시연 A의 `eip` 인자와 동일, `tss.esp0`=`task[nr]`+4096. 각주 포함. | 캡처 |
| 35 | 시연 C: 자식이 처음 실행되는 순간 | `break *<tss.eip 값>`(사용자 주소; 부모도 같은 EIP를 지나므로 걸릴 때마다 `p/x $eax` 확인: 한 번은 pid, 한 번은 0). `p/x $cs`=0xf, `p/x $eax`. 부모·자식 중 누가 먼저 걸리는지는 실행마다 다름을 미리 말함. | 시연 |
| 36 | 캡처 C: 같은 EIP, 다른 EAX | 두 번 정지 캡처: 같은 `$eip`, `$eax`=pid / 0. 질문에 대한 실물 답. 각주: 환경·순서는 실행마다 다름. 관찰(EIP·EAX 값)과 추론(TSS 로드 순서)을 구분. | 캡처 |
| 37 | 질문의 답 | "둘 다 `int $0x80` 다음 명령에서. 부모는 `ret_from_sys_call`→`iret`로, 자식은 `switch_to`→TSS 복원으로 도착하며, 차이는 EAX(pid vs 0)와 LDT base(선형 주소)뿐." 경로 두 줄 + 파일:줄. | 정리 |
| 38 | fork가 하지 않는 일 | 메모리 복사(페이지 테이블만), 커널 스택 복사(비움), `struct file` 복사(공유), 프로그램 교체(10 exec). 각각 어디서 하는지 회차 번호로. | 정리 |
| 39 | 흔한 오해 바로잡기 | "자식은 `copy_process`에서 반환해 돌아온다"(아니다, 자식은 커널 스택이 없어 TSS에서 곧장 사용자로), "fork는 메모리를 복제한다"(R/O 공유), "pid = task 인덱스"(별개), "`*p=*current`가 전부 복사하니 파일도 복사된다"(포인터 복사 = 공유). | 정리 |
| 40 | 현대 커널 한 줄 | 현대 Linux `fork`/`clone`은 `copy_process`라는 이름이 남아 있고 COW도 같지만, 자식의 첫 실행은 `ret_from_fork` 커널 스택 프레임으로 돌아간다(TSS 전환 아님). 비교는 19회차. | 배경 |
| 41 | 이해 확인 질문 | 아래 4문항. | 질문 |
| 42 | 정리와 다음 회차 | 정리 4줄. 08 예고: "`nr*0x4000000` base와 `copy_page_tables`가 만든 표 — 같은 숫자 주소가 두 프로세스에서 왜 다른 메모리를 가리키는가?" 09 예고: "`this_page &= ~2` 뒤 자식이 쓰면?" | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
공통: lab QEMU `-s -S`, GDB `target remote :1234`, 셸 프롬프트까지 부팅 후 중단점. 트리거는 게스트 셸에서 `ls`(셸이 fork → exec). 심볼명은 lab 빌드 기준(`info functions copy_process`).

- **A. `copy_process` 인자**
  - 명령: `break copy_process`, 게스트 `ls`, `info args`, `p/x cs`, `p/x ss`, `p/x eip`, `p/x esp`, `p nr`, `p last_pid`.
  - 기대: `cs=0xf`, `ss=0x17`, `eip`·`esp`는 사용자 공간 값(작은 주소, 셸 바이너리 내부), `nr`은 비어 있던 작은 인덱스(예: 2~4), `last_pid` = 곧 자식 pid. 인자 목록에 `eax`가 없음.
  - 대체: 사전 캡처 1장.
- **B. 부모·자식 `task_struct`와 자식 TSS**
  - 명령: `finish`(Value returned = pid), 그 뒤 `set $c = task[<nr>]`, `p $c->pid`, `p $c->father`, `p current->pid`, `p $c->state`, `p $c->counter`, `p $c->priority`, `p $c->filp[0]`, `p current->filp[0]`, `p $c->filp[0]->f_count`, `p $c->tss.eax`, `p/x $c->tss.eip`, `p/x $c->tss.esp`, `p/x $c->tss.cs`, `p/x $c->tss.esp0`, `p/x $c`, `p/x $c->tss.ldt`.
  - 기대: `father == current->pid`, `state == 0`, `counter == priority`, `filp[0]` 두 값이 같은 주소, `f_count` ≥ 2, `tss.eax == 0`, `tss.eip` == 시연 A의 `eip`, `tss.esp0 == (long)$c + 0x1000`, `tss.ldt == (nr<<4)+(5<<3)`.
  - 대체: 사전 캡처 2장(필드 대조, TSS).
- **C. 같은 EIP, 다른 EAX**
  - 명령: `break *<시연 B의 tss.eip>`, `delete` 나머지, `c` → `p/x $eax`, `p/x $cs`, `c` → 다시 `p/x $eax`.
  - 기대: 두 번 정지, 같은 `$eip`, `$cs=0xf`, `$eax`가 한 번은 pid(양수), 한 번은 0. 순서는 스케줄러에 달림(자식 counter가 가득이라 자식이 먼저인 경우가 많으나 보장 아님).
  - 대체: 사용자 주소 중단점이 QEMU gdbstub에서 다른 태스크(같은 선형 주소를 쓰는 다른 프로세스)에도 걸릴 수 있음 → `$eax`·`current->pid`로 걸러낸다. 실패 시 사전 캡처 2장.

## 이해 확인 질문과 정답
1. **Q.** `copy_process`의 인자에 `eax`가 없는데 자식의 EAX는 어떻게 정해지는가? 부모의 반환 EAX는? **A.** 자식: `p->tss.eax = 0`(fork.c:97)을 직접 쓴다. 부모: `copy_process`가 `last_pid`를 반환(132) → `_sys_fork ret` → `_system_call:95 pushl %eax` → `ret_from_sys_call:121 popl %eax` → `iret`.
2. **Q.** `*p = *current`(fork.c:81) 한 줄이 복사하는 것과 복사하지 않는 것을 하나씩. **A.** 복사: `task_struct` 전체(pid, filp 포인터, ldt, tss 포함, 이후 일부 덮어씀). 미복사: 같은 페이지 뒤쪽의 커널 스택(주석 "doesn't copy the supervisor stack") — 그래서 자식은 커널 안에서 돌아갈 곳이 없고 TSS로 바로 사용자 모드.
3. **Q.** 부모가 fork 직후 `write(fd,…)`를 두 번 하면 자식의 `fd` 오프셋은? **A.** 같이 움직인다. `filp[fd]`가 같은 `struct file`을 가리키고(`*p=*current`로 포인터 복사, 120–122는 `f_count`만 증가) `f_pos`가 그 안에 있다(fs.h:116–119).
4. **Q.** `copy_mem`이 `nr*0x4000000`을 base로 쓰는데, 자식이 사용자 주소 0x1000을 읽으면 선형 주소는? 이 주소에 대응하는 물리 페이지는 부모와 같은가? **A.** 선형 주소 = `nr*0x4000000 + 0x1000`. 물리 페이지는 **같다**(`copy_page_tables`가 항목을 복사하고 `this_page &= ~2`로 양쪽 R/O, memory.c:177–180). 쓰기 전까지 공유. 쓰면 09회차.

## 처음 등장하는 용어
- **`copy_process`**: 새 task_struct를 만들고 TSS·LDT·공유 카운트를 채우는 fork의 본체.
- **`find_empty_process`**: 새 pid와 빈 `task[]` 인덱스(nr)를 정함.
- **nr(태스크 번호)**: `task[]` 인덱스. pid와 다름.
- **`last_pid`**: 마지막으로 발급한 pid.
- **`copy_mem`**: LDT base 설정 + 페이지 테이블 복사 호출.
- **LDT base `nr*0x4000000`**: 태스크별 64 MiB 선형 주소 칸.
- **`copy_page_tables`**: 페이지 테이블 복사(물리 페이지는 공유). 08·09회차 상세.
- **`mem_map`**: 물리 페이지별 참조 카운트 배열.
- **`f_count` / `i_count`**: `struct file` / inode 공유 카운트.
- **`tss.esp0`**: 자식이 다음에 커널로 들어올 때 쓸 커널 스택(자기 페이지 끝).
- **`-EAGAIN` / `-ENOMEM`**: fork 실패 코드(errno.h:30–31).

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "자식도 `copy_process`에서 반환한다"고 말하지 말 것. 자식의 커널 스택은 비어 있고(fork.c:81 주석), 첫 실행은 `switch_to`의 TSS 복원으로 사용자 모드에 바로 도착한다.
- "fork가 메모리를 복사한다"고 말하지 말 것. 페이지 **테이블**을 복사하고 물리 페이지는 R/O로 공유(memory.c:177–184). 복사는 쓰기 시점(09회차).
- `copy_page_tables`의 비트 의미(P/RW/US, `|7`)와 `mem_map`·`LOW_MEM` 조건은 08회차. 오늘은 "항목 복사 + 쓰기 금지 + 카운트 증가"까지만.
- pid와 `task[]` 인덱스 nr을 섞지 말 것. GDT 위치·선형 base는 nr로, 사용자가 보는 번호는 pid.
- `*p = *current`를 "얕은 복사"라고만 말하면 포인터 필드(`filp[]`, `pwd` 등)가 공유된다는 결과를 반드시 덧붙일 것.
- `tss.cr3`는 자식도 부모와 같은 `pg_dir`(sched.h:128 값이 복사됨). "프로세스마다 페이지 디렉터리"는 0.11에 없다(08회차에서 다시).
- `verify_area`/`write_verify`(fork.c:24–37)는 COW 쓰기 검증이므로 09회차. 오늘은 파일에 있다는 것만.
- 시연 C에서 부모·자식 정지 순서는 실행마다 다르다. 캡처 순서를 규칙처럼 말하지 말 것.
- `main.c:12–24`의 inline 이유(task 0 사용자 스택 공유)는 간단히만. task 0의 특수성(스택 `user_stack`, sched.c:67–72)은 05에서 다룸.
- 현대 커널의 `clone` 플래그·`ret_from_fork`는 19회차.

---

# 08. 주소 변환과 페이지 관리

## 핵심 질문
같은 숫자 주소가 두 프로세스에서 왜 다른 메모리를 가리키는가?

## 학습 목표 (3~5개)
1. 논리 주소(선택자:오프셋) → 선형 주소 → 물리 주소의 3단계 변환을 Linux 0.11 기준으로 손으로 계산할 수 있다.
2. 0.11이 태스크 번호 `nr`마다 선형 공간을 64MB 단위(`nr * 0x4000000`)로 나누어 쓰는 방식과, 그 값이 LDT 베이스·`start_code`에 어떻게 기록되는지 설명할 수 있다.
3. `boot/head.s`의 `setup_paging`이 만든 페이지 디렉터리·4개 페이지 테이블(16MB identity mapping)과 PTE 하위 비트 P/RW/US의 의미를 읽을 수 있다.
4. `mm/memory.c`의 `mem_map[]`이 물리 페이지 상태(미사용 0 / 사용 중 n / 커널 영역 USED)를 어떻게 추적하며 `get_free_page`·`free_page`·`copy_page_tables`·`put_page`가 그것을 어떻게 바꾸는지 설명할 수 있다.
5. GDB에서 CR3·페이지 디렉터리·페이지 테이블 항목을 직접 덤프해 한 주소를 물리 주소로 변환하고, 두 태스크의 같은 논리 주소가 다른 물리 페이지에 닿는 것을 확인할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| boot/head.s | 15-16 | `_pg_dir` 심볼 = 물리 주소 0 (startup_32 바로 앞) |
| boot/head.s | 108-124 | `pg0`~`pg3` 페이지 테이블 4개(.org 0x1000~0x4000) |
| boot/head.s | 135-141 | `after_page_tables`: `pushl $_main` 후 `jmp setup_paging` |
| boot/head.s | 198-219 | `setup_paging`: 5페이지 0으로 채움, pg_dir[0..3]=pgN+7, 뒤에서부터 `0xfff007`로 PTE 채움, CR3=0, CR0.PG=1 |
| boot/head.s | 234-238 | `_gdt`: 커널 코드/데이터 세그먼트(베이스 0, 16MB) |
| include/linux/head.h | 4-9 | `desc_struct`, `extern unsigned long pg_dir[1024]` |
| include/linux/sched.h | 88 | `start_code,end_code,end_data,brk,start_stack` |
| include/linux/sched.h | 104-106 | `ldt[3]`(0 null, 1 cs, 2 ds&ss), `tss` |
| include/linux/sched.h | 113-131 | `INIT_TASK`: ldt `{0x9f,0xc0fa00}`,`{0x9f,0xc0f200}` (베이스 0, 640KB), tss.cr3=`&pg_dir` |
| include/linux/sched.h | 153-158 | `_TSS(n)`, `_LDT(n)`, `ltr`, `lldt` — GDT에서 태스크별 TSS/LDT 위치 |
| include/linux/sched.h | 188-231 | `_set_base`/`set_base`/`set_limit`/`_get_base`/`get_base`/`get_limit` (디스크립터 비트 분해·조립) |
| kernel/fork.c | 39-61 | `copy_mem`: `nr * 0x4000000`을 새 코드/데이터 베이스로, `p->start_code`, `copy_page_tables` 호출 |
| kernel/fork.c | 81, 111, 115-118, 129-131 | `*p = *current`, `tss.ldt=_LDT(nr)`, copy_mem 실패 처리, GDT에 TSS/LDT 등록 |
| kernel/sched.c | 385-405 | `sched_init`: task 0의 TSS/LDT 디스크립터 설치, `ltr(0)`, `lldt(0)` |
| include/asm/system.h | 65-66 | `set_tss_desc`/`set_ldt_desc` |
| init/main.c | 112-126 | `memory_end`, `buffer_memory_end`, `main_memory_start` 계산 후 `mem_init` 호출 |
| mm/memory.c | 39-57 | `invalidate()`, `LOW_MEM`, `PAGING_MEMORY/PAGES`, `MAP_NR`, `USED`, `mem_map[]` |
| mm/memory.c | 63-83 | `get_free_page`: `scasb`로 mem_map 뒤에서부터 0 탐색, 1로 표시, 페이지 0 채움 |
| mm/memory.c | 89-99 | `free_page`: `mem_map[]--`, 0을 또 해제하면 panic |
| mm/memory.c | 105-131 | `free_page_tables`: 4MB 단위, 테이블 내 모든 PTE의 페이지 해제 후 테이블 페이지 해제 |
| mm/memory.c | 150-189 | `copy_page_tables`: 디렉터리 항목 단위 복사, PTE의 RW 비트 제거(`&= ~2`), `mem_map[]++` |
| mm/memory.c | 197-219 | `put_page`: 디렉터리 항목 없으면 테이블 할당, `page|7` 기록 |
| mm/memory.c | 399-411 | `mem_init`: 전부 USED로 채운 뒤 `start_mem..end_mem` 범위만 0 |
| mm/memory.c | 413-430 | `calc_mem`: 빈 페이지 수, `pg_dir[i]`별 사용 페이지 수 출력 |

## 상태 변화도 / 모드·선택지 비교 범위
- 상태 변화도 ①: **물리 페이지 한 장의 상태** (`mem_map[n]` 값 기준) — `USED(100)`: 커널·버퍼 영역, 할당 불가 / `0`: 미사용 / `1`: 한 태스크가 소유 / `≥2`: 여러 태스크가 공유. 전환 원인: `mem_init`, `get_free_page`, `free_page`, `copy_page_tables`, (09회차에서) `un_wp_page`.
- 상태 변화도 ②: **태스크의 선형 공간 상태** — 생성 전(디렉터리 항목 0) → `copy_mem`으로 베이스 `nr*64MB` 배정 + 페이지 테이블 복사(P=1,RW=0) → 실행 중 `put_page`로 페이지 추가(P=1,RW=1) → `free_page_tables`로 전부 0.
- 비교 ①: **주소의 종류** (범위: 0.11에서 한 메모리 접근이 거치는 주소 3가지 — 논리/선형/물리). 각각 누가 만들고, 어느 표로 변환되며, 어느 소스가 설정하는지.
- 비교 ②: **PTE 하위 비트 값** (범위: 0.11 커널이 실제로 쓰는 PTE 하위 3비트 조합 전부 — `0`, `5`(P+US, 읽기 전용 공유), `7`(P+RW+US)). 다른 조합(예: US=0 커널 전용)은 0.11이 만들지 않음을 명시.
- 비교 ③: **세그먼트 디스크립터 출처** (범위: CPU가 선택자를 해석할 때 참조하는 표 2가지 — GDT(커널 0x08/0x10, TSSn/LDTn)와 LDT(0x0f/0x17)). 1~2회차 내용을 주소 변환 1단계로 재배치.

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문과 20회차 지도 |
| 03–08 | 18 | 배경: 3단계 주소, 선택자→베이스(LDT), 선형 주소 비트 분해, 페이지 디렉터리/테이블 |
| 09–14 | 20 | 코드: head.s setup_paging, PTE 비트, 64MB 분할(copy_mem), INIT_TASK/LDT 디스크립터 |
| 15–22 | 22 | 코드: mem_map, mem_init, get_free_page, free_page, put_page, copy_page_tables, free_page_tables |
| 23–27 | 15 | 상태 변화도 2장 + 비교 3장 |
| 28–35 | 25 | 강사 시연 A/B/C (CR3·pg_dir 덤프, 손 변환, 두 태스크 비교) + 캡처 해설 |
| 36–38 | 8 | 질문의 답: 같은 주소가 왜 다른 메모리인가 (2단 설명) |
| 39–41 | 7 | 이해 확인 질문, 정리·다음 회차 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 08. 주소 변환과 페이지 관리 | 제목과 핵심 질문. 부제: "`int x;` 의 주소 `0x1234`가 셸과 `ls`에서 서로 다른 RAM 셀인 이유". | 제목 |
| 02 | 20회차 지도 — 지금 위치 | 20회차 표에 08 강조. 07(fork)에서 이어지고 09(COW)·10(exec)이 오늘의 표를 그대로 쓴다고 예고. 이후 모든 슬라이드 상단에 "배경→코드→상태→시연→답" 미니 지도. | 지도 |
| 03 | 1회차에서 본 그림을 다시: 주소는 세 번 바뀐다 | 1회차 15장(선형/물리 구분)을 확장. 프로그램이 쓰는 숫자(논리) → 세그먼트 베이스 더한 값(선형) → 페이지 표로 찾은 RAM 위치(물리). 세 상자와 두 화살표 그림. | 배경 |
| 04 | 1단계: 선택자 0x17이 베이스가 되는 과정 | 0x17 = index 2, TI=1(LDT), RPL=3. CPU는 현재 LDT의 2번 항목에서 베이스·리밋을 읽는다. 2회차에서 본 디스크립터 8바이트 그림에 베이스 비트가 흩어져 있는 모습(`_get_base`가 조립하는 이유). | 배경 |
| 05 | 2단계: 선형 주소 32비트의 분해 | [31:22] 디렉터리 인덱스(10비트) / [21:12] 테이블 인덱스(10비트) / [11:0] 페이지 내 오프셋(12비트). 예: `0x04001234` → dir 16, table 1, offset 0x234. 1024×1024×4KB = 4GB 그림. | 배경 |
| 06 | 2단계 계속: CR3 → 디렉터리 → 테이블 → 페이지 | CR3가 디렉터리 물리 주소. 디렉터리 항목(PDE)에서 테이블 물리 주소, 테이블 항목(PTE)에서 페이지 물리 주소. 0.11은 CR3=0 고정(`tss.cr3=&pg_dir`, `pg_dir`=0). 그림에 "0.11은 디렉터리 하나를 모든 태스크가 공유"를 표기. | 배경 |
| 07 | 0.11 소스의 관용구: `(addr>>20)&0xffc`, `(addr>>10)&0xffc` | `>>22`로 인덱스를 구해 `*4`하는 것과 `>>20 & 0xffc`가 같은 값임을 비트 그림으로. 테이블 쪽도 동일. memory.c에서 이 식이 반복됨(115, 160-161, 207, 256-257)을 미리 보여 코드 읽기 부담을 줄인다. | 배경 |
| 08 | 왜 64MB씩인가: 태스크 번호가 곧 선형 공간 위치 | `nr * 0x4000000`(fork.c:52). 64MB = 디렉터리 항목 16개. 태스크 0은 0~64MB(실제 640KB), 1은 64MB~, 2는 128MB~ … 최대 64개. 그림: 4GB 선형 공간을 64MB 칸으로 나눈 띠. 오늘 질문의 절반이 여기서 풀린다고 예고. | 배경 |
| 09 | 코드: head.s setup_paging (1/2) 테이블 채우기 | `boot/head.s:198-212` 발췌. `rep stosl`로 5페이지를 0으로, `_pg_dir`에 `pg0+7`…`pg3+7`, `0xfff007`에서 0x1000씩 빼며 뒤에서부터 PTE 기록. 결과 그림: pg0[0]=0x000007, pg3[1023]=0xfff007 — 16MB identity mapping. | 코드 |
| 10 | 코드: head.s setup_paging (2/2) 켜기 | `boot/head.s:213-219`. `xorl %eax; movl %eax,%cr3` (디렉터리=물리 0), `orl $0x80000000,%eax; movl %eax,%cr0`, `ret`가 135-141에서 밀어 둔 `_main`으로 간다. 1회차 27장과 중복이므로 "이제 비트의 의미를 다 안다" 톤으로 짧게. | 코드 |
| 11 | PTE 한 항목의 비트: P / RW / US | 32비트 PTE 그림: [31:12] 페이지 물리 주소, bit0 P, bit1 R/W, bit2 U/S. `+7` = 111b = 존재·쓰기 가능·사용자 접근 가능. `&~2`는 R/W만 끈다. 다음 회차 COW가 이 1비트로 동작한다고 예고. | 코드 |
| 12 | 코드: 태스크 0의 LDT — INIT_TASK | `include/linux/sched.h:113-131` 중 ldt 부분 `{0x9f,0xc0fa00},{0x9f,0xc0f200}` 해독: 베이스 0, 리밋 0x9f(G=1이므로 640KB), 코드 DPL3(0xfa)·데이터 DPL3(0xf2). `tss.cr3=&pg_dir`. "태스크 0의 논리 주소 = 선형 주소" 인 이유. | 코드 |
| 13 | 코드: fork.c copy_mem — 자식에게 새 칸 배정 | `kernel/fork.c:39-61` 전체. `get_limit(0x0f)/0x17`, `get_base(current->ldt[1])`, `nr*0x4000000`, `p->start_code`, `set_base(ldt[1]/[2])`, `copy_page_tables(old,new,limit)`. 실패 시 `free_page_tables`. 그림: 부모 칸→자식 칸. | 코드 |
| 14 | 코드: 디스크립터에서 베이스 꺼내기/넣기 | `sched.h:188-198`(`_set_base`), `214-226`(`_get_base`), `228-231`(`get_limit`은 `lsll` 명령). 베이스 32비트가 바이트 2,3,4,7에 흩어진 그림과 매크로의 `movb`가 그 바이트를 모으는 대응. 읽기만 하고 암기하지 않는다고 안내. | 코드 |
| 15 | 코드: mem_map — 물리 페이지 장부 | `mm/memory.c:43-57`. `LOW_MEM 0x100000`, `PAGING_PAGES 3840`(15MB/4KB), `MAP_NR(addr)=(addr-1MB)>>12`, `USED 100`, `static unsigned char mem_map[3840]`. 1MB 아래는 장부에 없음(커널·BIOS 영역, 공유해도 세지 않음). 그림: 16MB 물리 메모리 띠와 바이트 배열의 대응. | 코드 |
| 16 | 코드: mem_init — 장부 초기화 | `mm/memory.c:399-411` + `init/main.c:112-126`. 전부 USED로 채운 뒤 `main_memory_start..memory_end`만 0. main.c에서 memory_end(최대 16MB)와 buffer_memory_end(1/2/4MB) 결정. QEMU 기본(16MB)에서 버퍼 4MB → 장부에서 할당 가능한 구간은 4MB~16MB. | 코드 |
| 17 | 코드: get_free_page — "첫 번째(사실은 마지막)" 빈 페이지 | `mm/memory.c:63-83` 인라인 어셈블리를 줄 단위로: `std; repne scasb`로 mem_map 끝에서 0 탐색, `movb $1,1(%edi)`로 1 표시, `sall $12; addl LOW_MEM`으로 물리 주소, `rep stosl`로 4KB 0 채움, 없으면 0 반환. 반환값은 **물리 주소**임을 강조. | 코드 |
| 18 | 코드: free_page — 감소시키고, 0이면 panic | `mm/memory.c:89-99`. `addr<LOW_MEM`이면 무시(커널 영역), `HIGH_MEMORY` 이상이면 panic, `mem_map[n]--`가 0이 아니면 반환, 이미 0이었으면 "trying to free free page". 공유 카운트가 여기서 줄어든다. | 코드 |
| 19 | 코드: put_page — 선형 주소에 물리 페이지 붙이기 | `mm/memory.c:197-219`. `page_table=(address>>20)&0xffc` → PDE 없으면 `get_free_page()`로 테이블 만들고 `|7`, 있으면 테이블 주소. `page_table[(address>>12)&0x3ff] = page|7`. 그림: 디렉터리 항목 생성 분기. "no need for invalidate" 주석의 이유(새 항목 추가는 TLB에 없던 것). | 코드 |
| 20 | 코드: copy_page_tables (1/2) — 디렉터리 단위 복사 | `mm/memory.c:150-172`. 4MB 정렬 검사, `from_dir/to_dir` 계산, `to_dir`에 이미 있으면 panic, 새 테이블 `get_free_page()`, `*to_dir = table|7`, `nr = (from==0)?0xA0:1024` (태스크 0에서 복사할 땐 160페이지=640KB만). | 코드 |
| 21 | 코드: copy_page_tables (2/2) — PTE 복사와 공유 카운트 | `mm/memory.c:173-189`. `this_page &= ~2`(RW 제거) 후 자식 PTE에 기록, `this_page > LOW_MEM`이면 **부모 PTE도** 읽기 전용으로 바꾸고 `mem_map[]++`. 마지막 `invalidate()`(CR3 재적재=TLB 비움). 그림: 부모/자식 PTE가 같은 물리 페이지를 가리키고 카운트 2. | 코드 |
| 22 | 코드: free_page_tables — 4MB 단위로 전부 반납 | `mm/memory.c:105-131`. 정렬 검사, `from==0` panic, 디렉터리 항목마다 테이블 1024개 PTE의 페이지 `free_page`, 테이블 페이지 자체도 `free_page`, PDE=0, `invalidate()`. exit(11회차)·exec(10회차)가 호출. | 코드 |
| 23 | 상태 변화도 ①: 물리 페이지 한 장의 일생 | 상태: `USED`(커널/버퍼, 영구) / `0` 미사용 / `1` 단독 소유 / `n≥2` 공유. 전환: `mem_init`→USED 또는 0, `get_free_page` 0→1, `copy_page_tables` 1→2 (RW=0으로), `free_page` n→n-1, 1→0. 변경 데이터: `mem_map[MAP_NR]` 바이트 1개 + 해당 PTE. 유지 조건: 카운트는 PTE 개수와 일치해야 하며 1MB 아래는 세지 않음. | 상태도 |
| 24 | 상태 변화도 ②: 태스크 선형 공간의 상태 | 상태: 비어 있음(PDE 16개 모두 0) → 배정됨(`copy_mem`: LDT 베이스=nr×64MB, 테이블 복사, 모든 PTE RW=0) → 사용 중(`put_page`/09회차 폴트로 PTE 추가·RW=1) → 해제됨(`free_page_tables`). 전환 원인·변경 데이터(ldt[1],ldt[2],start_code,pg_dir[16nr..16nr+15],mem_map). 호출 순서도가 아니라 상태 표임을 명시. | 상태도 |
| 25 | 비교 ①: 논리 / 선형 / 물리 주소 | 범위: 한 접근이 거치는 주소 3가지 전부. 열: 누가 만드나(컴파일러·링커 / CPU 세그먼트 유닛 / CPU 페이징 유닛), 변환 표(LDT·GDT / pg_dir+pg_table / 없음), 0.11에서 설정하는 코드(fork.c:52-55 / head.s:198-212·memory.c put_page / mem_init), GDB에서 보는 법(`p/x current->start_code` / `x/` 선형 / `x/` 물리는 identity 매핑 덕분에 커널 선형으로 읽음). | 비교 |
| 26 | 비교 ②: 0.11이 실제로 만드는 PTE 하위 비트 조합 | 범위: PTE 하위 3비트 조합 중 0.11 커널이 생성하는 값 전부. `0`(부재: free_page_tables, 초기 상태), `5`=101b(P+US, RW=0: copy_page_tables 173-180 결과, try_to_share), `7`=111b(P+RW+US: head.s 0xfff007, put_page, un_wp_page). 사용 여부·전환 조건·관련 소스. "US=0(커널 전용) 페이지는 0.11에 없다 — 커널 보호는 세그먼트 DPL이 담당"을 명시. | 비교 |
| 27 | 비교 ③: 선택자가 참조하는 표 — GDT와 LDT | 범위: CPU가 선택자를 해석할 때 쓰는 표 2개 전부. GDT: 0x08 커널 코드, 0x10 커널 데이터(베이스 0, 16MB, head.s:234-238), `_TSS(n)`/`_LDT(n)`(sched.h:155-156). LDT: 0x0f 코드, 0x17 데이터(태스크별, 베이스 nr×64MB). 어느 쪽이 `lldt`로 바뀌는지(switch_to의 ljmp가 TSS의 ldt 필드로 교체). | 비교 |
| 28 | 시연 준비: lab 환경과 심볼 이름 | `lab/`은 yuan-xy 빌드(GNU as)라 심볼에 `_`가 없음(`pg_dir`, `mem_map`, `task`, `current`). `make debug` → `gdb tools/system` → `target remote :1234`. 캡처 각주 양식: "QEMU i386, lab 빌드, 소스 수정 없음". | 시연 |
| 29 | 시연 A-1: CR3와 페이지 디렉터리 읽기 | 셸 프롬프트까지 부팅 후 GDB Ctrl-C. `monitor info registers`에서 CR3=00000000, CR0에 PG(0x80000000) 켜짐. `x/4wx 0` → `0x00001007 0x00002007 0x00003007 0x00004007` 기대. `x/wx 0x40`(pg_dir[16], 태스크 1)·`x/wx 0x80`(pg_dir[32], 태스크 2)가 0이 아닌 값. | 시연 |
| 30 | 캡처 A-1: info registers / x/4wx 0 | 실제 GDB 출력 캡처. 하단 각주: 실행 환경·수정 없음. 옆에 손 계산: 0x1007 → 테이블 물리 주소 0x1000, 비트 7=P+RW+US. "head.s:203-206의 결과를 지금 눈으로 확인" 표기. | 캡처 |
| 31 | 시연 A-2: 한 주소를 손으로 변환하기 | 대상 태스크 고르기: `p task[2]->pid`, `p/x task[2]->start_code`(기대 0x8000000), `p task[2]->executable->i_num`. 사용자 논리 주소 0 → 선형 0x8000000 → dir 32 → `x/wx 0x80` → 테이블 주소 T → `x/wx T` → PTE → 물리 주소 F. 검증: `x/16xb F` 와 `x/16xb 0x8000000`의 바이트가 같다(둘 다 a.out 텍스트 첫 바이트). | 시연 |
| 32 | 캡처 A-2: 두 경로로 읽은 같은 16바이트 | GDB 캡처 2개 나란히(물리 F로 읽은 것, 선형으로 읽은 것). 각주에 "물리 주소로 읽을 수 있는 이유 = 커널이 0~16MB를 identity 매핑(head.s:198-212)"을 적고, 이것은 관찰 결과이고 "같은 내용"은 추론이 아닌 캡처라고 구분. | 캡처 |
| 33 | 시연 B: 두 태스크의 같은 논리 주소 비교 | 태스크 1(init: `p/x task[1]->start_code` = 0x4000000, `x/wx 0x40`)과 태스크 2(셸)에 대해 논리 주소 0의 PTE를 각각 구함. 기대: 태스크 1은 물리 0x0(커널 head.s 코드, copy_page_tables의 `nr=0xA0` 특례로 커널 저지대 공유), 태스크 2는 ≥ 4MB 영역의 페이지. "숫자 0이 두 번 나오지만 PTE가 다르다" 를 표로. | 시연 |
| 34 | 캡처 B: 태스크 1 vs 태스크 2 PTE | 두 PTE 캡처와 `mem_map` 조회: `p mem_map[(F-0x100000)>>12]`(셸 페이지 기대 1 또는 공유 시 ≥2), 태스크 1 페이지는 <LOW_MEM이라 장부에 없음(`free_page`가 무시하는 이유). 각주: 관찰값은 부팅 시점마다 다를 수 있음. | 캡처 |
| 35 | 시연 C(선택): calc_mem 호출로 장부 요약 보기 | `call calc_mem()` → 콘솔에 "N pages free (of 3840)", "Pg-dir[16] uses k pages", "Pg-dir[32] uses k pages". 실패(함수 호출 중 트랩)하면 사전 캡처로 대체. 기대: 태스크마다 디렉터리 인덱스 16·32·48…에만 항목이 있음 = 64MB 간격. | 시연 |
| 36 | 질문의 답 (1): 선택자는 같아도 LDT가 다르다 | 두 프로세스 모두 CS=0x0f, DS=0x17이지만 `lldt`로 걸린 LDT가 다르고 그 베이스가 nr×64MB로 다르다 → 선형 주소부터 다르다. 그림: 같은 0x1234가 0x4001234와 0x8001234로 갈라짐. | 정리 |
| 37 | 질문의 답 (2): 선형이 달라서 PDE/PTE도 다르다 | 디렉터리 인덱스 16과 32는 서로 다른 페이지 테이블 → 서로 다른 물리 페이지. 단, fork 직후엔 같은 물리 페이지를 RW=0으로 공유(카운트 2) — "다른 메모리"가 되는 순간은 09회차. 현대 리눅스는 LDT 대신 프로세스마다 CR3(디렉터리)를 바꾼다는 한 줄 대비. | 정리 |
| 38 | 오늘 코드가 쓰는 데이터 한 장 요약 | `ldt[1..2]`(베이스/리밋), `start_code`, `pg_dir[1024]`(물리 0), 페이지 테이블(물리 0x1000~0x4000 + get_free_page로 만든 것), `mem_map[3840]`, `HIGH_MEMORY`. 어느 함수가 어느 데이터를 쓰는지 교차표. | 정리 |
| 39 | 이해 확인 질문 | 아래 "이해 확인 질문과 정답" 4문항을 먼저 질문만, 클릭 후 정답. | 질문 |
| 40 | 이해 확인 정답 | 정답과 근거 줄 번호. | 질문 |
| 41 | 정리·다음 회차 예고 | 오늘의 세 표(LDT, pg_dir, mem_map). 09회차: "fork 뒤 자식이 변수를 바꾸면 부모의 값은 왜 그대로인가?" — 오늘 본 `&~2`와 `mem_map[]++`가 폴트 핸들러에서 어떻게 풀리는지. 미리 볼 파일: mm/page.s, memory.c 221-272. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
### A. CR3·페이지 디렉터리·페이지 테이블 덤프와 손 변환
- 환경: `lab/`에서 `make debug`(QEMU `-s -S`), 다른 터미널에서 `gdb tools/system`, `target remote :1234`, `c`. 셸 프롬프트가 나오면 GDB에서 Ctrl-C.
- 명령·관찰:
  1. `monitor info registers` → CR0에 PG 비트(0x80000000), CR3=0x00000000. (대체: `p/x $cr3`는 gdbstub 버전에 따라 없을 수 있음.)
  2. `x/4wx 0` → 기대 `0x00001007 0x00002007 0x00003007 0x00004007` (head.s:203-206).
  3. `p task[2]->pid`, `p/x task[2]->start_code` → 기대 `0x8000000` (fork.c:52-53). 셸이 task[2]가 아니면 `p *task[1]@6` 식으로 `executable != 0`인 슬롯을 찾는다.
  4. `x/wx 0x80` → 태스크 2의 PDE (값 끝이 7). 테이블 주소 T = 값 & 0xfffff000.
  5. `x/wx T` → 논리 주소 0의 PTE. 물리 주소 F = 값 & 0xfffff000. 하위 비트가 5인지 7인지 읽는다(공유 여부).
  6. `x/16xb F` 와 `x/16xb 0x8000000` 비교 → 같은 바이트열 기대.
  7. `p mem_map[(F-0x100000)>>12]` → 1(단독) 또는 2 이상(같은 실행 파일을 다른 태스크가 공유 중).
- 중단점: 없음(정지 상태 관찰). 
- 대체 자료: 위 1~7의 사전 캡처 PNG 7장(각주: QEMU i386 TCG, lab 빌드, 수정 없음).

### B. 두 태스크의 같은 논리 주소 비교
- 명령: `p/x task[1]->start_code`(0x4000000), `x/wx 0x40` → T1, `x/wx T1` → 태스크 1의 논리 0 PTE(기대 물리 0x00000000, 하위 비트 5 — copy_page_tables 177의 `&~2`). 태스크 2는 A의 결과 재사용.
- 관찰 대상: 두 PTE의 상위 20비트가 다름. `x/8xb 0`(커널 head.s 첫 바이트, `movl $0x10,%eax` = `b8 10 00 00 00`)과 `x/8xb 0x4000000`이 같은지 확인.
- 기대 출력: 태스크 1 = 커널 코드 공유(1MB 아래라 mem_map 미집계), 태스크 2 = 4MB 이상 영역의 개별 페이지.
- 대체 자료: 사전 캡처 2장.

### C. (선택) calc_mem()
- 명령: GDB에서 `call calc_mem()`. 출력은 QEMU 콘솔(printk).
- 기대 출력: `NNNN pages free (of 3840)`, `Pg-dir[16] uses k pages`, `Pg-dir[32] uses k pages` …(인덱스는 16의 배수만).
- 실패 조건: 함수 호출 중 인터럽트/스택 문제로 멈추면 `Ctrl-C` 후 `return` 하고 사전 캡처로 대체.

## 이해 확인 질문과 정답
1. **Q.** 태스크 번호 3의 사용자 논리 주소 `0x1000`은 선형 주소 얼마인가? 디렉터리 인덱스는?  
   **A.** 베이스 3×0x4000000 = 0xC000000, 선형 0xC001000. 디렉터리 인덱스 = 0xC001000>>22 = 48, 테이블 인덱스 1. (fork.c:52, 슬라이드 05·08)
2. **Q.** `get_free_page()`의 반환값은 선형 주소인가 물리 주소인가? 커널이 그 값을 바로 포인터처럼 쓸 수 있는 이유는?  
   **A.** 물리 주소(memory.c:70-71 `sall $12; addl LOW_MEM`). 커널 세그먼트 베이스가 0이고 0~16MB가 identity 매핑이라 선형=물리로 바로 접근 가능.
3. **Q.** `copy_page_tables`가 자식 PTE뿐 아니라 부모 PTE에서도 RW 비트를 끄는 이유는? 어느 줄인가?  
   **A.** 둘 중 누가 먼저 쓰든 폴트가 나서 복사(COW)가 일어나게 하려고. memory.c:177 `this_page &= ~2`, 180 `*from_page_table = this_page`. 단 LOW_MEM 아래 페이지는 부모 쪽을 바꾸지 않는다(179 조건).
4. **Q.** `mem_map[]`에 1MB 아래 페이지가 없는데, `free_page(0x5000)`을 부르면 어떻게 되는가?  
   **A.** `addr < LOW_MEM`이면 그냥 반환(memory.c:91). 커널·BIOS 영역은 장부 밖이고 해제되지 않는다.

## 처음 등장하는 용어
- 논리 주소 / 선형 주소 / 물리 주소 (logical / linear / physical address)
- 페이지 디렉터리(PDE), 페이지 테이블(PTE), CR3, identity mapping
- P / R/W / U/S 비트, TLB와 `invalidate()`(CR3 재적재)
- `mem_map`, `LOW_MEM`, `MAP_NR`, `USED`, `HIGH_MEMORY`
- 64MB 태스크 슬롯(`nr * 0x4000000`), `start_code`
- `get_free_page`, `free_page`, `put_page`, `copy_page_tables`, `free_page_tables`

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "0.11도 프로세스마다 페이지 디렉터리를 바꾼다"고 말하지 않는다. 0.11은 CR3=0 하나를 전 태스크가 공유하고 LDT 베이스(64MB 칸)로 구분한다. 현대 리눅스와의 차이는 37장에서 한 줄만.
- `get_free_page`가 주는 값을 "가상 주소"라고 부르지 않는다. 물리 주소이며, 커널이 바로 접근하는 것은 identity 매핑 때문이다.
- `mem_map` 카운트가 "참조 중인 프로세스 수"라고 단정하지 않는다. 정확히는 그 물리 페이지를 가리키는 PTE 수(1MB 이상 영역에 한함)다.
- `copy_page_tables`가 "메모리를 복사한다"고 말하지 않는다. 복사되는 것은 페이지 테이블(PTE)뿐이고 데이터 페이지는 공유된다. 실제 복사는 09회차의 `un_wp_page`.
- 태스크 0의 리밋 640KB와 `copy_page_tables`의 `nr=0xA0` 특례를 "버그"라고 하지 않는다. 의도된 설계(memory.c:142-148 주석).
- `invalidate()`를 "캐시 비우기"라고 하지 않는다. TLB(주소 변환 캐시)만 비운다.
- 시연 캡처의 PTE 값·mem_map 값은 부팅마다 달라질 수 있다. 슬라이드의 기대값은 "형태"이고, 구체 숫자는 캡처에 있는 것을 읽는다.

---

# 09. 페이지 폴트와 Copy-on-Write

## 핵심 질문
fork 뒤 자식이 변수를 바꾸면 부모의 값은 왜 그대로인가?

## 학습 목표 (3~5개)
1. 페이지 폴트(#PF, 벡터 14)가 발생했을 때 CPU가 남기는 정보(CR2, 에러 코드 P/W/U 비트)와 `mm/page.s`가 그것을 `do_no_page`/`do_wp_page`로 나누는 기준을 설명할 수 있다.
2. `do_wp_page` → `un_wp_page`가 공유 페이지(`mem_map[n]≥2`, RW=0)를 새 페이지로 복사하고 카운트를 줄이는 과정을 PTE·mem_map 값 변화로 추적할 수 있다.
3. `do_no_page`의 세 갈래(빈 페이지 / 다른 태스크와 공유 / 실행 파일에서 읽기)를 구분하고, 0.11의 "요구 적재(demand loading)"가 exec와 어떻게 연결되는지 설명할 수 있다.
4. 80386에서 커널(ring 0) 쓰기가 R/W 비트를 무시하기 때문에 `write_verify`/`verify_area`가 필요한 이유를 설명할 수 있다.
5. GDB에서 fork 직후 첫 쓰기 폴트를 잡아 `mem_map` 카운트와 PTE가 복사 전후로 바뀌는 것을 관찰할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| kernel/traps.c | 57, 199 | `void page_fault(void)` 선언, `set_trap_gate(14,&page_fault)` |
| mm/page.s | 12-40 | `_page_fault`: 에러 코드와 eax 교환, 세그먼트 설정, CR2 push, `testl $1,%eax`로 `_do_no_page`/`_do_wp_page` 분기, `iret` |
| mm/memory.c | 33-37 | `oom()`: "out of memory" 출력 후 `do_exit(SIGSEGV)` |
| mm/memory.c | 39-40, 54-55 | `invalidate()`(CR3 재적재), `copy_page(from,to)`(`rep movsl` 1024회) |
| mm/memory.c | 49-50 | `CODE_SPACE(addr)` (do_wp_page에서 `#if 0`으로 꺼져 있음) |
| mm/memory.c | 150-189 | `copy_page_tables` (복습: 177 `&= ~2`, 180 부모 PTE 갱신, 183 `mem_map[]++`) |
| mm/memory.c | 221-238 | `un_wp_page`: 카운트 1이면 RW만 켬, 아니면 새 페이지 할당·카운트 감소·PTE 교체·`copy_page` |
| mm/memory.c | 247-259 | `do_wp_page`: `#if 0` CODE_SPACE 검사, PTE 주소 계산 후 `un_wp_page` |
| mm/memory.c | 261-272 | `write_verify`: PDE 없으면 통과, PTE가 "present+non-writable"(하위 2비트 == 1)이면 `un_wp_page` |
| mm/memory.c | 274-282 | `get_empty_page`: `get_free_page`+`put_page`, 실패 시 `oom` |
| mm/memory.c | 292-334 | `try_to_share`: 상대 태스크 PTE가 clean(bit6 D=0)·present이면 양쪽 RW=0으로 공유, `mem_map[]++` |
| mm/memory.c | 344-363 | `share_page`: `executable->i_count<2`면 포기, 같은 executable 태스크 탐색 |
| mm/memory.c | 365-397 | `do_no_page`: 세 갈래 분기, `bmap`×4, `bread_page`, bss 부분 0 채움, `put_page` |
| mm/memory.c | 197-219 | `put_page` (복습) |
| kernel/fork.c | 20, 24-37 | `write_verify` extern, `verify_area`: 논리→선형(`get_base(ldt[2])`) 후 페이지마다 `write_verify` |
| fs/read_write.c | 64 | `sys_read`가 `verify_area(buf,count)` 호출 — 커널 쓰기 전에 COW 강제 |
| kernel/sys.c | 108, 159, 224 | `verify_area` 다른 호출처(sys_time, sys_times, sys_uname) |
| fs/buffer.c | 296-315 | `bread_page`: 블록 4개를 한 페이지에 읽음 |
| fs/inode.c | 140-143 | `bmap`: 파일 블록 → 디스크 블록 |
| include/signal.h | 23 | `SIGSEGV 11` |
| init/main.c | 11-20 | 주석: 커널 공간에서의 fork는 execve 전까지 COW가 없음(저지대 페이지) → main()이 스택을 쓰지 않는 이유 |
| include/linux/sched.h | 88, 100 | `start_code,end_code,end_data`, `executable` |

## 상태 변화도 / 모드·선택지 비교 범위
- 상태 변화도 ①: **한 선형 페이지(PTE)의 상태** — `부재(P=0)` → `존재·쓰기 가능(7)` → fork로 `존재·읽기 전용·공유(5, count≥2)` → 쓰기 폴트로 `존재·쓰기 가능·단독(7, count=1)` (상대 쪽은 count-1) / `부재`에서 읽기·쓰기 폴트로 `존재(7)` 또는 `공유(5)`. 전환 원인은 CPU 폴트 + 핸들러, 변경 데이터는 PTE 1개 + `mem_map` 1~2바이트 + (복사 시) 4KB 페이지 내용.
- 상태 변화도 ②: **fork→쓰기 시나리오의 부모·자식·mem_map 3자 상태** — (부모 PTE, 자식 PTE, count) 가 (7,—,1) → (5,5,2) → 자식 쓰기 → (5,7′,1 / 새 페이지 1) → 부모 쓰기 → (7,7′,1/1). 
- 비교 ①: **페이지 폴트 에러 코드 비트 조합** (범위: 하위 3비트 P/W/U 8가지 전부 — 사용자/커널 × 읽기/쓰기 × 부재/보호). 각 조합이 0.11에서 발생하는지, 어느 핸들러로 가는지, 커널 모드 쓰기 위반이 386에서 아예 폴트가 안 나는 사실.
- 비교 ②: **`do_no_page`의 세 갈래** (범위: 부재 페이지를 채우는 방법 3가지 전부 — 빈 페이지 / 다른 태스크와 공유 / 디스크에서 읽기). 선택 조건(`executable` 유무, `tmp >= end_data`, `share_page` 성공)·관련 소스.
- 비교 ③: **쓰기 폴트를 일으키는 주체** (범위: 2가지 — 사용자 코드의 쓰기 → CPU #PF → do_wp_page / 커널의 사용자 메모리 쓰기 → 폴트 없음 → `verify_area`가 `write_verify`로 선제 처리). 

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문과 지도 |
| 03–08 | 17 | 배경: 폴트는 예외다, CR2·에러 코드, 08회차 복습(5와 7, count), 요구 적재 개념 |
| 09–14 | 22 | 코드: traps.c 등록, page.s, do_wp_page, un_wp_page, write_verify/verify_area |
| 15–20 | 20 | 코드: do_no_page, get_empty_page, share_page/try_to_share, bread_page·bss 0 채움 |
| 21–26 | 16 | 상태 변화도 2장 + 비교 3장 + fork 시나리오 표 |
| 27–34 | 25 | 강사 시연 A/B (fork 후 첫 쓰기 폴트, mem_map 전후; do_no_page 요구 적재) + 캡처 |
| 35–37 | 8 | 질문의 답 |
| 38–40 | 7 | 이해 확인·정리·예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 09. 페이지 폴트와 Copy-on-Write | 제목과 핵심 질문. 부제: "복사하지 않고 복사한 척하기". | 제목 |
| 02 | 20회차 지도 — 지금 위치 | 08(주소 변환)의 PTE·mem_map 표를 그대로 사용, 10(exec)이 오늘의 do_no_page를 호출한다는 연결. 미니 지도 범례. | 지도 |
| 03 | 복습: 08회차 끝의 상태 | fork 직후 그림: 부모 PTE=5, 자식 PTE=5, 같은 물리 페이지, `mem_map=2`. "여기서 자식이 `x=1`을 실행하면?" 질문으로 시작. | 배경 |
| 04 | 폴트는 4회차에서 본 예외의 하나다 | IDT 벡터 14, 트랩 게이트(traps.c:199). 4회차 인터럽트 프레임 그림에 **에러 코드 4바이트가 추가**된 모양. 복귀 시 `iret` 전에 에러 코드를 걷어내야 함 → page.s 15·33의 트릭 예고. | 배경 |
| 05 | CPU가 남기는 두 가지 정보: CR2와 에러 코드 | CR2 = 폴트를 낸 선형 주소. 에러 코드 bit0 P(0=부재,1=보호 위반), bit1 W/R(1=쓰기), bit2 U/S(1=사용자 모드). 그림: 3비트 표. "핸들러는 이 둘만으로 무엇을 할지 정한다". | 배경 |
| 06 | 80386의 함정: ring 0 쓰기는 R/W 비트를 무시한다 | 386에는 CR0.WP가 없다(486부터). 커널이 사용자 버퍼에 쓸 때(read()의 buf) 공유 페이지여도 폴트가 나지 않아 부모 페이지를 덮어쓸 수 있음 → 커널이 먼저 `verify_area`로 흉내 내야 함. 오늘 비교 ③의 근거. | 배경 |
| 07 | 요구 적재(demand loading): 없으면 그때 가져온다 | memory.c:7-21 Linus 주석(01.12.91, 02.12.91). exec는 헤더만 읽고 `current->executable`에 inode만 남김(exec.c:11-18 주석) → 실제 코드/데이터는 부재 폴트 때 디스크에서. "30개 /bin/sh를 6MB에서" 일화. | 배경 |
| 08 | 오늘 읽을 함수 지도 | page.s → do_wp_page → un_wp_page / do_no_page → {get_empty_page, share_page→try_to_share, bread_page+put_page} / verify_area → write_verify → un_wp_page. 호출 그래프(상태도와 구분 표기). | 배경 |
| 09 | 코드: page.s — 에러 코드를 eax와 바꾸는 트릭 | `mm/page.s:14-27`. `xchgl %eax,(%esp)`로 에러 코드를 eax에, eax를 스택에 보관(push 한 번 절약). ds/es/fs=0x10. `movl %cr2,%edx; pushl %edx; pushl %eax` → C 인자 (error_code, address). 스택 그림. | 코드 |
| 10 | 코드: page.s — 어느 핸들러로 가는가 | `mm/page.s:28-40`. `testl $1,%eax`: P=0 → `_do_no_page`, P=1 → `_do_wp_page`. `addl $8,%esp`로 인자 제거, pop 순서, `iret`. **W/U 비트는 보지 않음**을 강조(비교 ①에서 다룸). | 코드 |
| 11 | 코드: do_wp_page — PTE 주소 계산 | `mm/memory.c:247-259`. `#if 0` CODE_SPACE 검사(estdio가 코드 영역에 쓰기 때문에 꺼 둠, 250-251 주석). PDE=`*(address>>20&0xffc)`, PTE 주소=`(PDE&0xfffff000)+((address>>10)&0xffc)` → `un_wp_page(&PTE)`. 08회차 관용구 재등장. | 코드 |
| 12 | 코드: un_wp_page — 두 갈래 | `mm/memory.c:221-238`. (a) `old_page>=LOW_MEM && mem_map==1` → `*table_entry |= 2; invalidate()` (복사 없음: 상대가 이미 복사해 갔거나 fork 전 상태). (b) 그 외 → `get_free_page()`, `mem_map[old]--`, `*table_entry = new|7`, `invalidate()`, `copy_page(old,new)`. 그림: 복사 전/후 PTE·count. | 코드 |
| 13 | 코드: write_verify / verify_area — 폴트 없는 COW | `mm/memory.c:261-272` + `kernel/fork.c:24-37`. verify_area: 논리→선형(`+get_base(current->ldt[2])`), 4KB마다 write_verify. write_verify: PDE 없으면 통과(부재는 나중에 do_no_page가 처리), PTE 하위 2비트가 `01`(present, non-writable)이면 un_wp_page. 호출처 `fs/read_write.c:64`. | 코드 |
| 14 | 코드: copy_page와 invalidate | `mm/memory.c:54-55`, `39-40`. `rep movsl` 1024회 = 4KB. `movl $0,%cr3` = TLB 전체 무효화. un_wp_page가 PTE를 바꾼 뒤 invalidate를 **먼저** 하고 복사하는 순서(235-237) — 복사 중엔 새 페이지가 이미 매핑됨. | 코드 |
| 15 | 코드: do_no_page (1/3) — 어디서 온 폴트인가 | `mm/memory.c:365-377`. `address &= 0xfffff000`, `tmp = address - current->start_code`(태스크 내 오프셋). `!executable || tmp >= end_data` → `get_empty_page(address)` 후 return (스택·bss·힙: 0으로 채운 빈 페이지). | 코드 |
| 16 | 코드: get_empty_page | `mm/memory.c:274-282`. `get_free_page` + `put_page`, 실패 시 `free_page(tmp)`(0이어도 무시됨, 91행) 후 `oom()` → `do_exit(SIGSEGV)`. "메모리 부족 = 프로세스 죽음" 정책. | 코드 |
| 17 | 코드: do_no_page (2/3) — 같은 프로그램을 돌리는 다른 태스크와 공유 | `mm/memory.c:378-379` + `344-363` share_page: `executable->i_count<2`면 포기, task[] 역순 탐색, 같은 executable이면 try_to_share. 연결: exec.c가 inode를 `current->executable`에 두는 이유. | 코드 |
| 18 | 코드: try_to_share — clean 페이지만 공유 | `mm/memory.c:292-334`. 상대 PDE/PTE 계산(start_code 오프셋 더함), `(phys_addr & 0x41) != 0x01` → bit6(Dirty)=1이면 공유 안 함, LOW_MEM~HIGH_MEMORY 범위 확인, 내 PDE 없으면 테이블 생성, 양쪽 PTE RW=0(`&= ~2`), `mem_map[]++`. 그림: 두 태스크의 PTE가 하나의 페이지를 공유(5,5,count+1). | 코드 |
| 19 | 코드: do_no_page (3/3) — 디스크에서 4블록 읽기 | `mm/memory.c:380-397`. `block = 1 + tmp/BLOCK_SIZE`(헤더 1블록 건너뜀), `bmap`×4, `bread_page(page, i_dev, nr)`(fs/buffer.c:296-315), `end_data` 넘는 꼬리를 0으로(387-392), `put_page`. 실패 시 `free_page`+`oom`. | 코드 |
| 20 | 코드로 본 "폴트 뒤 재실행" | iret 후 CPU는 **같은 명령**을 다시 실행한다(폴트는 fault형 예외: 저장된 EIP가 폴트 명령 자신). page.s가 레지스터를 모두 복원하는 이유. 4회차 트랩/폴트 구분 복습 한 줄. | 코드 |
| 21 | 상태 변화도 ①: 선형 페이지(PTE) 한 칸의 상태 | 상태: `부재(0)` / `단독 RW(7, count 1)` / `공유 RO(5, count≥2)` / `RO지만 단독(5, count 1)`. 전환: put_page(부재→7), copy_page_tables·try_to_share(7→5, count+1), 쓰기 폴트 un_wp_page(b)(5,n→새 7, 상대 count-1), un_wp_page(a)(5,count1→7), free_page_tables(→0). 변경 데이터·유지 조건(PTE 수 = count) 표. | 상태도 |
| 22 | 상태 변화도 ②: fork 뒤 쓰기 시나리오의 3자 상태 | 열: 부모 PTE / 자식 PTE / 물리 페이지 A count / 물리 페이지 B count. 행: fork 전 (7,—,1,—) → fork 후 (5,5,2,—) → 자식 쓰기 폴트 (5,7→B,1,1) → 부모 쓰기 폴트 (7,7→B,1,1: un_wp_page (a)갈래, 복사 없음). 각 행의 전환 원인 줄 번호. | 상태도 |
| 23 | 비교 ①: 에러 코드 P/W/U 8가지 | 범위: 3비트 조합 전부. 표: (U,W,P) → 의미 → 0.11에서 발생? → 가는 곳. (1,0,0) 사용자 읽기 부재 → do_no_page / (1,1,0) 사용자 쓰기 부재 → do_no_page / (1,1,1) 사용자 쓰기 보호 → do_wp_page(COW) / (1,0,1) 사용자 읽기 보호 → 0.11 PTE는 모두 US=1이라 발생하지 않음 / (0,0,0)·(0,1,0) 커널이 사용자 메모리 접근 중 부재 → do_no_page(예: 아직 적재 안 된 버퍼를 read가 채울 때) / (0,1,1) 커널 쓰기 보호 → **386에서는 폴트 자체가 없음** → verify_area / (0,0,1) 발생 없음. page.s가 P만 본다는 사실을 표 하단에. | 비교 |
| 24 | 비교 ②: 부재 페이지를 채우는 세 갈래 | 범위: do_no_page의 모든 선택지. 빈 페이지(조건 `!executable || tmp>=end_data`, 374-376, 내용 0) / 공유(`share_page` 성공, 378, 내용 다른 태스크 페이지, RO) / 디스크(380-396, 내용 a.out 블록 4개 + 꼬리 0). 각 갈래가 mem_map에 미치는 영향(+1 신규 / 기존 +1 / +1 신규). | 비교 |
| 25 | 비교 ③: 쓰기 위반을 처리하는 두 경로 | 범위: 사용자 쓰기 / 커널의 사용자 공간 쓰기. 사용자: CPU #PF → page.s → do_wp_page → un_wp_page. 커널: 폴트 없음 → 시스템 콜 진입부 verify_area(fork.c:24-37) → write_verify → un_wp_page. 둘 다 `un_wp_page`로 수렴. 호출처 목록(read_write.c:64, sys.c:108/159/224). | 비교 |
| 26 | 숫자로 보는 fork + 자식 쓰기 | 08회차 시연 환경 기준 예시 표: 셸(부모) 페이지 k개 → fork 후 자식 PTE k개 추가, mem_map 각 +1 → 자식이 스택 한 페이지에 쓰면 그 페이지만 count 2→1, 새 페이지 count 1. "복사된 페이지 수 = 실제로 쓴 페이지 수". 실제 수치는 캡처 값으로 바꿀 것임을 각주. | 코드 |
| 27 | 시연 준비: 어떤 쓰기가 첫 폴트를 내는가 | fork에서 돌아온 직후 사용자 코드의 첫 `push`/`call`이 스택 페이지에 쓴다 → 부모든 자식이든 fork 직후 **스택 페이지**가 첫 COW 대상. 따라서 셸에서 아무 명령을 쳐도 `do_wp_page`가 즉시 걸린다. 테스트 프로그램 없이도 시연 가능. (선택) 게스트 gcc로 `cow.c`(전역 변수 쓰기 전후 `getpid`) 컴파일. | 시연 |
| 28 | 시연 A-1: fork 직후 쓰기 폴트 잡기 | GDB: `b un_wp_page`, `c`. 셸에 `ls` 입력. 정지 시 `p current->pid`, `p/x *table_entry`(기대 하위 비트 5), `p/x (*table_entry & 0xfffff000)`=A, `p mem_map[(A-0x100000)>>12]`(기대 2), `bt`로 `do_wp_page ← page_fault` 확인, `p/x $cr2` 또는 `up` 후 `p/x address`. | 시연 |
| 29 | 캡처 A-1: 복사 전 | GDB 로그 캡처. 각주: QEMU i386 TCG, lab 빌드, 수정 없음. 옆에 상태도 ②의 "(5,5,2)" 행을 표시. | 캡처 |
| 30 | 시연 A-2: un_wp_page 통과 후 | `finish` 후 같은 PTE 재조회: `p/x *(unsigned long*)<PTE 주소>`(기대 하위 비트 7, 상위 주소 B≠A), `p mem_map[(A-0x100000)>>12]`(기대 1), `p mem_map[(B-0x100000)>>12]`(기대 1). `x/4wx A`와 `x/4wx B` 내용 동일(복사 직후). 이어서 `c` → 상대 태스크의 쓰기 폴트에서 (a)갈래(`|= 2`, 복사 없음)인지 확인. | 시연 |
| 31 | 캡처 A-2: 복사 후 | 두 번째 캡처. 상태도 ② "(5,7→B,1,1)" 행 표시. "어느 쪽(부모/자식)이 먼저 폴트를 냈는지는 스케줄 순서에 따라 다름"을 각주로. | 캡처 |
| 32 | 시연 B: 요구 적재 — do_no_page 관찰 | `b do_no_page`, 셸에서 새 명령(예: `ls`) → exec 직후 첫 정지. `p/x address`, `p/x current->start_code`, `p address - current->start_code`(기대 0 = 엔트리 페이지), `p error_code`(기대 4 또는 6: U=1,P=0), `p current->executable->i_num`. `finish` 후 PTE가 7이 되고 `x/8xb address`에 a.out 코드. 다음 정지는 스택(`tmp >= end_data` 갈래). | 시연 |
| 33 | 캡처 B: 부재 폴트 두 종류 | 코드 페이지(디스크 갈래)와 스택 페이지(빈 페이지 갈래) 캡처 2장. 비교 ②의 행과 연결. 각주: lab 소스 줄 번호는 src와 다를 수 있음. | 캡처 |
| 34 | 시연 C(선택): 커널 쓰기는 폴트가 없다 | `b write_verify`, 셸에서 `cat`에 입력 → `read()` 경로의 `verify_area`가 호출되는 것을 `bt`로 확인(sys_read ← system_call). 실패 시 사전 캡처. | 시연 |
| 35 | 질문의 답 (1): 부모의 값이 그대로인 이유 | fork는 PTE만 복사하고 둘 다 RO(5)로. 자식의 쓰기 → #PF(U=1,W=1,P=1) → do_wp_page → un_wp_page (b)갈래 → 자식 PTE만 새 페이지 B로. 부모 PTE는 여전히 A. 그림 한 장. | 정리 |
| 36 | 질문의 답 (2): 그래서 fork는 싸다 | 복사되는 것은 "쓴 페이지"뿐. exec가 곧 따라오면(10회차) 대부분 페이지는 복사되지 않고 free_page_tables로 반납. 현대 커널도 같은 원리(단, WP 비트가 있어 커널 쓰기도 폴트). | 정리 |
| 37 | 오늘 코드가 쓰는 데이터 요약 | CR2, 에러 코드, PTE 하위 비트(0/5/7)와 bit6 Dirty, `mem_map`, `current->start_code/end_data/executable`. 함수×데이터 교차표. | 정리 |
| 38 | 이해 확인 질문 | 4문항 질문만. | 질문 |
| 39 | 이해 확인 정답 | 정답과 근거 줄 번호. | 질문 |
| 40 | 정리·다음 회차 예고 | 10회차 "PID는 그대로인데 프로그램은 어떻게 바뀌는가?" — 오늘 본 do_no_page가 exec 직후 프로그램을 실제로 적재한다. 미리 볼 파일: fs/exec.c, include/a.out.h. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
### A. fork 뒤 첫 쓰기 폴트에서 mem_map 전후 관찰
- 환경: `lab/` `make debug`, `gdb tools/system`, `target remote :1234`, `c`, 셸 프롬프트 확인.
- 중단점: `b un_wp_page` (`do_wp_page`보다 PTE 포인터 `table_entry`를 바로 볼 수 있어 편함. `b do_wp_page`로 잡은 뒤 `p/x address`, `p error_code`를 먼저 보여 주고 `s`로 내려가도 됨).
- 절차:
  1. 셸에 `ls` 입력 → 셸이 fork → 정지.
  2. `p current->pid` (부모 셸 pid 또는 자식 pid — 스케줄 순서에 따라 다름), `bt` (기대: `un_wp_page ← do_wp_page ← page_fault`).
  3. `p/x *table_entry` → 기대 `0x....005` (P+US, RW=0). A = 값 & 0xfffff000.
  4. `p mem_map[(A-0x100000)>>12]` → 기대 2.
  5. `finish` → 돌아온 뒤 `p/x *(unsigned long*)$PTE`(3에서 `p table_entry`로 주소를 적어 둔다) → 기대 `0x....007`, 새 주소 B≠A.
  6. `p mem_map[(A-0x100000)>>12]` → 1, `p mem_map[(B-0x100000)>>12]` → 1.
  7. `c` → 다음 un_wp_page 정지(상대 태스크의 같은 논리 페이지일 수 있음). `p/x *table_entry` → 하위 5, `p mem_map[...]` → 1 → `finish` 후 같은 주소에 하위 7(복사 없음, (a)갈래).
- 기대 출력 요지: 복사 전 (5, count 2) → 복사 후 (7, 새 페이지, count 1/1) → 상대는 (5,count1) → (7) 제자리 승격.
- 대체 자료: 위 2~7의 사전 캡처 4장. 각주에 "lab 빌드, 수정 없음, 값은 부팅마다 다름".

### B. 요구 적재(do_no_page) 관찰
- 중단점: `b do_no_page` (A의 중단점은 `delete` 또는 `disable`).
- 절차: 셸에 명령 입력 → exec 직후 정지. `p/x address`, `p/x current->start_code`, `p (address & 0xfffff000) - current->start_code` → 기대 0 (엔트리 `a_entry`=0의 페이지). `p error_code` → 기대 4(U=1,W=0,P=0) 또는 6(쓰기). `p current->executable->i_num`. `finish` → `x/8xb address`에 코드 바이트. `c` → 다음 정지에서 `tmp >= end_data` 갈래(스택) 확인: `p/x address`가 64MB 칸 끝 근처(`start_code + 0x4000000 - ...`).
- 대체 자료: 사전 캡처 2장(코드 페이지·스택 페이지).

### C. (선택) write_verify 경로
- 중단점: `b write_verify`. 셸에서 `cat` 실행 후 한 줄 입력 → read()의 verify_area → 정지. `bt`에 `verify_area ← sys_read ← system_call` 기대. 각주: 줄 번호는 lab 기준.
- 대체 자료: 사전 캡처 1장.

## 이해 확인 질문과 정답
1. **Q.** `page.s`는 에러 코드의 어느 비트만 보고 핸들러를 고르는가? W 비트는 어디서 쓰이는가?  
   **A.** bit0 P만 (`testl $1,%eax`, page.s:28). W/U 비트는 0.11 핸들러가 쓰지 않는다. do_wp_page는 "present인데 폴트" = 쓰기 보호 위반으로 가정한다.
2. **Q.** `un_wp_page`가 복사 없이 `|= 2`만 하는 경우는 언제인가?  
   **A.** 페이지가 LOW_MEM 이상이고 `mem_map[]==1`일 때(memory.c:226-229). 상대 태스크가 이미 자기 복사본으로 갈아탔거나, 공유가 끝난 경우.
3. **Q.** `read(fd, buf, n)`에서 buf가 fork로 공유 중인 페이지에 있으면 커널은 어떻게 부모 페이지를 보호하는가?  
   **A.** 386은 ring 0 쓰기에 R/W 비트를 적용하지 않으므로 폴트가 나지 않는다. `sys_read`가 먼저 `verify_area(buf,count)`(read_write.c:64) → `write_verify` → `un_wp_page`로 미리 분리한다.
4. **Q.** exec 직후 프로그램의 첫 명령 페이지는 메모리에 있는가? 없다면 누가 언제 채우는가?  
   **A.** 없다. 첫 명령 fetch가 부재 폴트(P=0)를 내고 `do_no_page`가 `bmap`/`bread_page`로 a.out 블록 4개를 읽어 `put_page`한다(memory.c:380-394).

## 처음 등장하는 용어
- 페이지 폴트(#PF, 벡터 14), CR2, 에러 코드 P/W/U
- Copy-on-Write(COW), 쓰기 보호 폴트, 요구 적재(demand loading)
- `do_no_page`, `do_wp_page`, `un_wp_page`, `write_verify`, `verify_area`, `get_empty_page`, `share_page`, `try_to_share`
- Dirty 비트(PTE bit6), `oom()`, `SIGSEGV`
- `bmap`, `bread_page`, `BLOCK_SIZE`(1024)

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "fork가 메모리를 복사한다"고 말하지 않는다. fork는 PTE를 복사하고, 데이터 페이지 복사는 첫 쓰기 폴트 때 `un_wp_page`가 한다.
- "부모는 원본, 자식은 복사본"이라고 단정하지 않는다. 먼저 쓰는 쪽이 새 페이지를 받는다(스케줄 순서에 따라 부모가 먼저일 수도 있다). 캡처의 pid로 확인시킨다.
- 에러 코드의 W/U 비트로 0.11이 분기한다고 말하지 않는다. P 비트만 본다.
- "커널이 사용자 페이지에 쓰면 폴트가 나서 COW가 된다"고 말하지 않는다. 386에는 CR0.WP가 없어 폴트가 없고, `verify_area`가 대신한다. 현대 CPU/커널과의 차이를 36장에서 한 줄만.
- `do_wp_page`의 `#if 0` CODE_SPACE를 "코드 영역 쓰기는 막힌다"고 설명하지 않는다. 꺼져 있다(249-254).
- `try_to_share`의 `0x41` 검사에서 bit6을 "Accessed"라고 하지 않는다. Dirty 비트다(Accessed는 bit5).
- `oom()`이 "메모리를 회수한다"고 말하지 않는다. 메시지 출력 후 프로세스를 SIGSEGV로 종료할 뿐이다(memory.c:33-37).
- 시연의 `mem_map` 값·물리 주소는 환경에 따라 달라진다. 캡처 각주에 lab 빌드·수정 여부를 반드시 적는다.

---

# 10. exec()와 프로세스 메모리 배치

## 핵심 질문
PID는 그대로인데 프로그램은 어떻게 바뀌는가? 새 프로그램의 힙은 어디서 자라는가?

## 학습 목표 (3~5개)
1. `execve()` 한 호출이 `lib/execve.c`의 `int $0x80` → `system_call.s`의 `_sys_execve` → `fs/exec.c`의 `do_execve`에 도달하고, 커널 스택에 저장된 EIP/ESP를 **덮어써서** 돌아가는 경로를 설명할 수 있다.
2. a.out 헤더(`struct exec`)의 필드와 0.11이 받아들이는 형식(ZMAGIC만)·거부 조건(ENOEXEC 등)을 읽고, 실행 파일 하나가 어느 검사에서 걸리는지 말할 수 있다.
3. "돌이킬 수 없는 지점"(exec.c:318) 이후 `free_page_tables`·`change_ldt`·`create_tables`가 주소 공간을 비우고 새 LDT 리밋과 인자 페이지만 남기는 과정을 태스크 데이터 변화로 추적할 수 있다.
4. exec가 코드를 읽지 않는다는 점(요구 적재)과, 새 프로그램의 첫 명령이 09회차의 `do_no_page`로 적재된다는 연결을 설명할 수 있다.
5. exec가 정한 `end_code`/`end_data`/`brk`/`start_stack` 배치 위에서 사용자 `malloc`이 `brk()`로 힙 경계를 옮기는 규칙(`sys_brk`의 두 조건)과, 실제 힙 페이지는 `brk` 검사 없이 `do_no_page`의 빈 페이지로 채워진다는 0.11의 특징을 설명할 수 있다.
6. GDB에서 `do_execve`를 멈춰 LDT 베이스/리밋·`eip[0]`·`eip[3]`·`executable`이 바뀌고 `pid`는 그대로임을 관찰할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| lib/execve.c | 7-10 | `_syscall3(int,execve,const char *,file,char **,argv,char **,envp)` |
| include/unistd.h | 71, 172-184 | `__NR_execve 11`, `_syscall3` 매크로(`int $0x80`, eax=번호, ebx/ecx/edx 인자, 음수면 errno) |
| include/linux/sys.h | 12, 74-76 | `sys_execve` 선언, `sys_call_table[]`에서 11번 |
| kernel/system_call.s | 35-46 | 커널 스택 프레임 오프셋 `EAX..OLDSS` (EIP=0x1C, CS=0x20, EFLAGS=0x24, OLDESP=0x28) |
| kernel/system_call.s | 80-93 | `_system_call`: 인자 push, ds/es=0x10, fs=0x17, `call _sys_call_table(,%eax,4)` |
| kernel/system_call.s | 200-205 | `_sys_execve`: `lea EIP(%esp),%eax; pushl %eax; call _do_execve` — 저장된 EIP의 **주소**를 넘김 |
| include/a.out.h | 6-15 | `struct exec`: a_magic, a_text, a_data, a_bss, a_syms, a_entry, a_trsize, a_drsize |
| include/a.out.h | 17-19, 21-28 | `N_MAGIC`, `OMAGIC 0407`, `NMAGIC 0410`, `ZMAGIC 0413` |
| include/a.out.h | 30-34, 40, 42-45, 92-93 | `N_BADMAG`, `_N_HDROFF`, `N_TXTOFF`(ZMAGIC이면 SEGMENT_SIZE), `PAGE_SIZE 4096`, `SEGMENT_SIZE 1024` → 텍스트는 파일 1024바이트부터 |
| include/linux/fs.h | 49 | `BLOCK_SIZE 1024` (exec.c:305 검사와 일치) |
| fs/exec.c | 7-18 | `#!` 처리는 tytso, 요구 적재 주석 |
| fs/exec.c | 39 | `MAX_ARG_PAGES 32` (인자+환경 최대 128KB) |
| fs/exec.c | 46-70 | `create_tables`: 새 사용자 스택에 envp/argv 포인터 배열과 argc·argv·envp를 쌓고 sp 반환 |
| fs/exec.c | 75-85 | `count`: NULL까지 포인터 개수 |
| fs/exec.c | 104-152 | `copy_strings`: 사용자/커널 문자열을 page[] 꼭대기부터 거꾸로 복사, from_kmem 0/1/2 |
| fs/exec.c | 154-177 | `change_ldt`: 코드 리밋=텍스트 페이지 올림, 데이터 리밋=64MB, fs=0x17 재적재, 인자 페이지를 64MB 끝에 put_page |
| fs/exec.c | 182-203 | `do_execve` 진입: supervisor 호출 panic, page[] 초기화, `namei`, argc/envc |
| fs/exec.c | 204-220 | `restart_interp`: 정규 파일 검사(EACCES), setuid/setgid, 실행 권한(ENOEXEC) |
| fs/exec.c | 221-225 | 첫 블록 `bread`, 헤더 복사 |
| fs/exec.c | 226-297 | `#!` 해석: 인터프리터 이름/인자 파싱, argv 재구성, `namei(interp)` 후 `goto restart_interp` |
| fs/exec.c | 298-309 | ZMAGIC·재배치 없음·크기 검사, `N_TXTOFF != BLOCK_SIZE` 검사 |
| fs/exec.c | 310-317 | 스크립트가 아니면 여기서 envp/argv 복사 |
| fs/exec.c | 318-333 | 돌이킬 수 없는 지점: executable 교체, sigaction 초기화, close_on_exec, `free_page_tables`×2, math, `change_ldt` |
| kernel/sys.c | 168-174 | `sys_brk`: `end_code ≤ 새 경계 < start_stack-16KB`일 때만 `brk` 갱신, 항상 현재 `brk` 반환 |
| include/unistd.h | 105 | `__NR_brk` 45 |
| mm/memory.c | 373-377 | `do_no_page`: `address-start_code >= end_data`이면 `get_empty_page` — `brk`와 비교하지 않음 |
| fs/exec.c | 334-346 | `create_tables`, brk/end_data/end_code, start_stack, euid/egid, 마지막 데이터 페이지 꼬리 0 채움, `eip[0]=a_entry`, `eip[3]=p` |
| fs/exec.c | 347-352 | `exec_error2`(iput) / `exec_error1`(인자 페이지 해제) |
| include/errno.h | 21, 26, 27, 31, 32 | `ENOENT 2`, `E2BIG 7`, `ENOEXEC 8`, `ENOMEM 12`, `EACCES 13` |
| kernel/exit.c | 102-107, 122-123 | `do_exit`도 같은 `free_page_tables` 두 줄과 `iput(executable)` 사용 |
| init/main.c | 162-165, 179-184, 190-200 | init이 자식에서 `execve("/bin/sh", ...)` 하는 두 곳 |
| mm/memory.c | 105-131, 365-397 | `free_page_tables`(복습), `do_no_page`(exec 직후 첫 적재) |
| kernel/fork.c | 52-55 | 베이스는 fork 때 정해지고 exec는 바꾸지 않음(change_ldt 162-166이 같은 베이스를 다시 씀) |

## 상태 변화도 / 모드·선택지 비교 범위
- 상태 변화도 ①: **한 태스크의 "프로그램 상태"** — `구(舊) 프로그램 실행 중` → (execve 진입, 검사 통과 전: 실패 시 원상 복귀 가능) `검사 중` → (318 이후) `주소 공간 비움: executable=새 inode, 페이지 테이블 0, LDT 리밋 새 값, 인자 페이지 32장만 매핑` → (iret) `새 프로그램 첫 명령 fetch` → (do_no_page) `코드 페이지 적재됨`. 전환 원인·변경되는 데이터(`executable`, `ldt[1..2]`, `pg_dir[16nr..]`, `brk/end_code/end_data/start_stack`, `sigaction`, `filp`(close_on_exec), `euid/egid`, 커널 스택의 EIP/ESP)·유지되는 데이터(`pid`, `father`, `pwd/root`, `uid/gid`, `ldt` **베이스**, `tss`의 나머지, 나머지 fd).
- 상태 변화도 ②: **인자 문자열의 위치 변화** — 사용자(구 주소 공간) 문자열 → `copy_strings`로 커널 물리 페이지 `page[31..]` 꼭대기부터 → `change_ldt`로 새 주소 공간 64MB 끝에 매핑 → `create_tables`가 그 아래에 포인터 배열·argc 쌓음 → `eip[3]=p`로 새 ESP.
- 비교 ①: **실행 파일 형식** (범위: `a.out.h`가 정의한 매직 3가지 + `#!` 스크립트 + 그 외 전부). OMAGIC(0407, 거부), NMAGIC(0410, 거부), ZMAGIC(0413, 유일하게 허용: 헤더 1KB 뒤 페이지 정렬 텍스트 → 요구 적재 가능), `#!`(인터프리터로 재시작, 1회만), 나머지(ENOEXEC).
- 비교 ②: **do_execve의 오류 반환 경로** (범위: exec.c가 실제로 반환하는 errno 전부 — ENOENT, EACCES, ENOEXEC, ENOMEM — 와 "정의만 있고 쓰이지 않는" E2BIG). 각 조건·줄·되돌릴 수 있는지(모두 318 이전).
- 비교 ③: **`copy_strings`의 `from_kmem` 3가지** (범위: 0/1/2 전부). 문자열·포인터 배열이 각각 사용자/커널 공간인 경우와 fs 레지스터 조작, 어느 호출에서 쓰이는지(311-312: 0 / 273: 1 / 276, 279: 2).

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–02 | 5 | 핵심 질문과 지도 |
| 03–08 | 17 | 배경: 라이브러리 → 시스템 콜 → sys_execve, 커널 스택 프레임과 eip 포인터, a.out 파일 그림 |
| 09–15 | 24 | 코드: 헤더·매직, do_execve 진입과 검사, #! 처리, copy_strings |
| 16–22 | 22 | 코드: 돌이킬 수 없는 지점, free_page_tables, change_ldt, create_tables, eip/esp 덮어쓰기, 첫 폴트 |
| 23–27 | 15 | 상태 변화도 2장 + 비교 3장 |
| 28–35 | 22 | 강사 시연 A/B/C (do_execve 정지, LDT·eip 변화, #! 재시작) + 캡처 |
| 36–39 | 10 | 질문의 답, 사용자 힙(`brk`) |
| 40–42 | 5 | 이해 확인·정리·예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약 | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 10. exec()와 프로세스 메모리 배치 | 제목과 핵심 질문. 부제: "같은 몸, 다른 프로그램". | 제목 |
| 02 | 20회차 지도 — 지금 위치 | 07 fork → 08 주소 변환 → 09 COW → **10 exec** → 11 종료·12 시그널. 1회차에서 본 `init → fork → execve("/bin/sh")`(main.c:179-184)가 오늘의 입구. 미니 지도 범례. | 지도 |
| 03 | 셸이 명령을 실행하는 두 호출 | `fork()` 뒤 자식이 `execve(path, argv, envp)`. 07회차 fork 그림에 exec 상자 추가. "fork는 몸을 복제, exec는 몸 안의 프로그램을 교체". | 배경 |
| 04 | 코드: 사용자 쪽 — lib/execve.c 10줄 | `lib/execve.c:7-10` 전체 + `unistd.h:172-184` 매크로 전개: eax=11(`__NR_execve`, unistd.h:71), ebx=file, ecx=argv, edx=envp, `int $0x80`, 음수면 `errno=-res; return -1`. 4회차 write()와 같은 틀. | 배경 |
| 05 | 코드: system_call.s — 프레임과 sys_execve | `system_call.s:35-46` 오프셋 표와 `80-93` 진입부(복습), `200-205` `_sys_execve`: `lea EIP(%esp),%eax` = 저장된 EIP의 **주소**를 첫 인자로. 그림: 커널 스택 프레임에서 `eip[0]`=EIP, `eip[1]`=CS, `eip[2]`=EFLAGS, `eip[3]`=OLDESP. 오늘의 마지막 두 줄(344-345)이 여기 쓴다고 예고. | 배경 |
| 06 | a.out 파일은 어떻게 생겼나 | 그림: [헤더 32B][패딩 → 1024B][텍스트 a_text][데이터 a_data][심볼…]. 메모리 배치: 텍스트 0부터, 데이터 그 뒤, bss a_bss, 스택은 64MB 끝에서 아래로. `a_entry`(보통 0). ZMAGIC = "텍스트가 1KB 경계에서 시작해 블록 단위로 읽기 좋음". | 배경 |
| 07 | 0.11 사용자 주소 공간 한 장 | 논리 0 ~ 64MB. [텍스트][데이터][bss][brk→힙 ↑] … [↓스택][인자·환경 페이지 ≤32장]64MB. `end_code`, `end_data`, `brk`, `start_stack`이 각각 어디를 가리키는지. 08회차 64MB 칸과 동일 그림. | 배경 |
| 08 | 오늘 읽을 함수 지도 | execve(라이브러리) → _system_call → _sys_execve → do_execve → {namei, bread, copy_strings, free_page_tables, change_ldt→put_page, create_tables} → iret → #PF → do_no_page. 호출 순서도(상태도와 구분). | 배경 |
| 09 | 코드: struct exec와 매직 | `a.out.h:6-15`, `21-28`. 필드 설명, `0413` 8진수 = 0x10B. `N_TXTOFF`(42-45): ZMAGIC이면 `_N_HDROFF+32` = `SEGMENT_SIZE`(92-93, 1024) → `BLOCK_SIZE`와 같아야 함(exec.c:305). | 코드 |
| 10 | 코드: do_execve 진입 | `fs/exec.c:182-203`. 인자 `eip`(커널 스택 포인터), `tmp`, filename/argv/envp(사용자 포인터, fs로 읽음). `(0xffff & eip[1]) != 0x000f` → 커널 모드 호출 panic(1회차 move_to_user_mode 뒤 CS=0x0f와 연결). `p = 128KB-4`. `namei`(14회차 예고) → ENOENT. `count`로 argc/envc. | 코드 |
| 11 | 코드: 권한 검사와 setuid | `fs/exec.c:204-220`. `S_ISREG` 아니면 EACCES. `e_uid/e_gid`(S_ISUID/S_ISGID면 파일 소유자). `i>>=6`/`>>=3`로 소유자/그룹/기타 비트 선택, 실행 비트 없고 (어떤 x비트도 없거나 non-suser)면 **ENOEXEC**(EACCES가 아님에 주목). | 코드 |
| 12 | 코드: 헤더 읽기와 형식 검사 | `fs/exec.c:221-225`, `298-309`. `bread(i_dev, i_zone[0])`로 첫 블록 → `ex` 복사. ZMAGIC 아님 / 재배치 정보 있음 / text+data+bss > 48MB / 파일 크기 부족 → ENOEXEC. `N_TXTOFF != BLOCK_SIZE` → printk 후 ENOEXEC. | 코드 |
| 13 | 코드: #! 스크립트 (1/2) — 파싱 | `fs/exec.c:226-256`. `b_data[0..1]=="#!"`이고 `!sh_bang`일 때만. 버퍼 1022바이트, 첫 줄, 공백 건너뜀, 인터프리터 경로·이름(`/` 뒤)·선택 인자 분리. 빈 줄이면 ENOEXEC. | 코드 |
| 14 | 코드: #! 스크립트 (2/2) — argv 재구성과 재시작 | `fs/exec.c:257-297`. 처음 한 번만 envp/argv[1..] 복사(261-264), 그 위에 스크립트 파일명(from_kmem=1), 인터프리터 인자·이름(from_kmem=2)을 **역순**으로 얹어 argv = [interp, i_arg, script, 원래 argv[1..]]. `set_fs(get_ds())` 후 `namei(interp)`, `goto restart_interp`. sh_bang=1이라 두 번째 #!은 처리하지 않음(중첩 불가). | 코드 |
| 15 | 코드: copy_strings — 거꾸로 채우는 128KB | `fs/exec.c:104-152`. argc부터 역순, 각 문자열 길이 세고(`len`), `p`를 줄이며 `page[p/PAGE_SIZE]`가 없으면 `get_free_page`, 바이트 단위 `get_fs_byte`. from_kmem에 따른 `set_fs` 토글. 반환값 p = 남은 공간 오프셋. 그림: page[31] 꼭대기에서 왼쪽으로 자라는 문자열. | 코드 |
| 16 | 코드: 돌이킬 수 없는 지점 | `fs/exec.c:318-327`. 주석 "point of no return". `iput(구 executable)`, `executable = inode`, 32개 `sa_handler = NULL`(시그널 핸들러는 구 프로그램의 주소이므로), `close_on_exec` 비트가 켜진 fd `sys_close`. 이 뒤로는 오류 반환 없음. | 코드 |
| 17 | 코드: 주소 공간 비우기 | `fs/exec.c:328-332`. `free_page_tables(get_base(ldt[1]), get_limit(0x0f))`, 데이터도 동일 — 08회차 함수가 모든 PTE·페이지·테이블을 반납(공유 페이지는 count만 감소). `last_task_used_math` 정리. `do_exit`(exit.c:106-107)와 같은 두 줄임을 대비. | 코드 |
| 18 | 코드: change_ldt — 리밋만 바뀌고 베이스는 그대로 | `fs/exec.c:154-177`. `code_limit = (a_text+4095)&~4095`, `data_limit = 0x4000000`, `code_base = get_base(ldt[1])`(fork 때 nr×64MB, fork.c:52-55) 를 **그대로** 다시 set_base, `set_limit`×2. `pushl $0x17; pop %fs`(새 리밋 반영). 인자 페이지를 `data_base + 64MB - 4KB×k`에 `put_page`(page[i]가 있는 것만). 반환 data_limit. | 코드 |
| 19 | 코드: create_tables — 새 스택 꼭대기 | `fs/exec.c:46-70` + `333-334`. `p += 64MB - 128KB` 로 p를 새 논리 주소로 환산. 4바이트 정렬, envp 배열(envc+1), argv 배열(argc+1), `envp, argv, argc` 순으로 push(56-58). 문자열을 훑으며 포인터 채움. 그림: 스택 꼭대기 레이아웃 [argc][argv][envp][argv[0..]][NULL][envp[0..]][NULL][문자열…]64MB. | 코드 |
| 20 | 코드: 태스크 필드 갱신과 꼬리 0 채움 | `fs/exec.c:335-343`. `end_code=a_text`, `end_data=a_text+a_data`, `brk=+a_bss`, `start_stack=p&~0xfff`, `euid/egid`. 341-343: `a_text+a_data`부터 페이지 끝까지 `put_fs_byte(0,…)` → 이 쓰기가 **첫 do_no_page**(디스크 갈래, 09회차 380-396)를 일으켜 마지막 데이터 페이지가 적재되고 bss 앞부분이 0이 됨. | 코드 |
| 21 | 코드: 마법의 두 줄 — eip[0], eip[3] | `fs/exec.c:344-346`. `eip[0] = ex.a_entry`(커널 스택의 저장된 EIP), `eip[3] = p`(저장된 ESP). `return 0` → `_sys_execve`의 `ret` → `ret_from_sys_call` → `iret`가 **새 EIP/ESP**로 복귀. CS/SS는 0x0f/0x17 그대로지만 LDT 리밋이 달라짐. 그림: 프레임의 두 칸이 덮어써진 모습. | 코드 |
| 22 | 코드: 첫 명령은 아직 메모리에 없다 | iret 후 CS:EIP=0x0f:a_entry fetch → PTE 부재 → #PF(U=1,P=0) → `do_no_page`(memory.c:365-397): `tmp=0 < end_data`, `share_page`(같은 /bin/sh가 떠 있으면 공유!), 아니면 `bmap`×4+`bread_page`. 09회차 시연 B와 동일 장면. | 코드 |
| 23 | 상태 변화도 ①: 태스크의 프로그램 상태 | 상태 5개: 구 프로그램 실행 / 검사 중(복귀 가능) / 주소 공간 비움(318~333) / 새 프레임 준비(334~346) / 새 프로그램 첫 폴트. 각 전환의 원인(줄)과 변경 데이터 vs 유지 데이터 표(pid·father·pwd·root·uid·LDT 베이스·열린 fd(비 close-on-exec)는 유지). 호출 순서도 아님을 명시. | 상태도 |
| 24 | 상태 변화도 ②: 인자 문자열의 네 위치 | (1) 구 사용자 공간 → (2) 커널 물리 페이지 page[] 꼭대기(copy_strings) → (3) 새 공간 64MB 끝에 매핑(change_ldt put_page, 물리 페이지 이동 없음) → (4) 그 아래 포인터 배열과 argc(create_tables). 변경 데이터: page[32], PTE 32개, 새 스택 메모리. 유지 조건: 문자열은 한 번만 복사됨. | 상태도 |
| 25 | 비교 ①: 실행 파일 형식 — 받아들이는 것과 거부하는 것 | 범위: a.out 매직 3가지 + #! + 기타. 열: 매직 값, 메모리 배치 특성, 0.11 처리(ZMAGIC만 허용: 299행 / OMAGIC·NMAGIC: ENOEXEC / #!: 1회 재시작 226-297 / 기타: ENOEXEC), 이유(요구 적재는 블록 정렬된 텍스트가 필요). ELF는 1991년에 없음(현대 비교 한 줄). | 비교 |
| 26 | 비교 ②: 오류 반환 경로 전부 | 범위: do_execve가 반환하는 errno. ENOENT(199-200 파일 없음, 290-293 인터프리터 없음) / EACCES(205-208 정규 파일 아님, 221-224 첫 블록 읽기 실패) / ENOEXEC(216-220 실행 권한 없음, 243-246 #! 빈 줄, 299-304 형식, 305-309 TXTOFF) / ENOMEM(281-284, 313-316 copy_strings 0). 모두 318 이전 → 구 프로그램으로 복귀, 라이브러리가 errno 설정. **E2BIG**: errno.h:26에 정의만 있고 exec.c는 쓰지 않음(인자 초과는 128KB 페이지 부족 → ENOMEM 경로). | 비교 |
| 27 | 비교 ③: copy_strings의 from_kmem 0/1/2 | 범위: 3가지 전부. 문자열 위치 / 포인터 배열 위치 / fs 조작 시점(115-116, 118-123, 136-143) / 호출처(0: 262-263·311-312 사용자 argv, 1: 273 커널에 있는 `&filename` 배열+사용자 문자열, 2: 276·279 인터프리터 이름·인자 모두 커널 buf). | 비교 |
| 28 | 시연 준비 | lab 심볼: `do_execve`, `sys_execve`, `change_ldt`(static이지만 -g로 보임), `current`. 줄 번호는 lab 소스 기준이므로 `list do_execve` 로 확인 후 중단점. 사용자 문자열은 `x/s (char*)current->start_code + (long)filename` 으로 읽는다(fs 세그먼트 보정). | 시연 |
| 29 | 시연 A-1: do_execve 진입 시점 | `b do_execve`, 셸에 `ls` 입력 → 정지. `p current->pid`(자식 pid), `x/s (char*)current->start_code+(long)filename`(기대 "/bin/ls" 또는 "/usr/bin/ls"), `p/x current->ldt[1]`, `p/x current->ldt[2]`, `p/x current->ldt[1].a & 0xffff`(코드 리밋, 페이지 단위: 셸의 텍스트 크기), `p current->executable->i_num`(셸 inode), `p/x eip[0]`, `p/x eip[3]`(셸의 복귀 EIP/ESP). | 시연 |
| 30 | 캡처 A-1: 진입 시점 값 | GDB 캡처. 각주: QEMU i386 TCG, lab 빌드, 수정 없음. 옆에 "바뀔 값 / 그대로일 값" 체크리스트. | 캡처 |
| 31 | 시연 A-2: 마법의 두 줄 전후 | `b exec.c:<eip[0]= 줄>`(src 344에 해당, lab에서 `list`로 확인), `c`. 정지 시 `p/x ex`(a_magic=0x10b, a_text, a_data, a_bss, a_entry), `p/x current->ldt[1].a & 0xffff`(새 코드 리밋 = (a_text+4095)>>12), `p/x current->ldt[2].a & 0xffff`(0x4000 = 64MB/4KB), `p current->executable->i_num`(바뀜), `p current->pid`(그대로), `p/x eip[0]`(아직 셸 값) → `next` 2회 → `p/x eip[0]`(= a_entry), `p/x eip[3]`(64MB 바로 아래, 예 0x3ffffxx). | 시연 |
| 32 | 캡처 A-2: eip[0]/eip[3] 전후 | 전/후 캡처 2장. 상태도 ①의 "새 프레임 준비" 행 표시. `x/4wx eip[3] + current->start_code`로 [argc][argv][envp] 확인(선형 주소 보정) — 캡처 포함. | 캡처 |
| 33 | 시연 B: iret 뒤 첫 폴트 | `b do_no_page` 추가 후 `c`. 정지 시 `p/x address - current->start_code` → 기대: 341-343 꼬리 0 채움이 먼저면 `end_data` 페이지, 아니면 0(엔트리). `bt`. `finish` 후 `x/8xb current->start_code`에 새 프로그램 코드. 그 다음 `c` → 사용자 모드에서 첫 명령 실행 중 `Ctrl-C`, `p/x $eip`(작은 값), `p/x $cs`(0xf). | 시연 |
| 34 | 캡처 B: 같은 pid, 다른 코드 | A-1의 pid와 같은 pid에서 `x/8xb`가 다른 바이트(셸 vs ls)임을 나란히. 각주: 공유 중이면 share_page로 적재되어 디스크 읽기 없이 PTE 5일 수 있음(관찰과 추론 구분). | 캡처 |
| 35 | 시연 C(선택): #! 스크립트의 재시작 | 게스트에서 `echo '#!/bin/sh' > /tmp/t.sh; echo 'echo hi' >> /tmp/t.sh; chmod +x /tmp/t.sh`. `b exec.c:<S_ISREG 검사 줄>`(src 205). `/tmp/t.sh` 실행 → 같은 do_execve 호출 안에서 중단점 2회: 두 번째에 `p sh_bang`=1, `p argc`(+1 이상), `x/s`로 inode가 /bin/sh임을 확인(`p inode->i_num`). 실패 시 사전 캡처. | 시연 |
| 36 | 질문의 답 (1): PID가 그대로인 이유 | exec는 `task[nr]` 구조체를 만들지도 지우지도 않는다. 바뀌는 것은 그 구조체 안의 `executable`, `ldt` 리밋, `end_code/end_data/brk/start_stack`, `sigaction`, 일부 fd, 그리고 **커널 스택에 저장된 EIP/ESP**. pid·father·pwd·root·uid는 손대지 않음(318-346에 없음). | 정리 |
| 37 | 질문의 답 (2): 프로그램이 바뀌는 실제 순간 | `free_page_tables`로 구 페이지가 사라지고(08), `eip[0]=a_entry`로 복귀 지점이 바뀌고(iret), 첫 fetch의 #PF를 `do_no_page`가 새 inode에서 채운다(09). 세 회차가 한 줄로 이어지는 그림. 현대 커널: ELF 로더 + mmap이지만 "폴트로 적재"는 같다 한 줄. | 정리 |
| 38 | 오늘 코드가 쓰는 데이터 요약 | `struct exec ex`, `page[32]`, `p`, `eip[]`, `current->{executable, ldt, end_code, end_data, brk, start_stack, sigaction, close_on_exec, euid, egid}`. 함수×데이터 교차표. | 정리 |
| 39 | 사용자 힙: `brk()`와 `malloc` | 시스템 프로그래밍 관점. 사용자 예제(수업용 lab 추가 프로그램): `sbrk`/`malloc`으로 1MB 확보 후 첫 바이트 쓰기. 커널 쪽: `kernel/sys.c:168-174` `sys_brk`의 두 조건(아래 `end_code`, 위 `start_stack-16384` — 스택과 16KB 간격)과 "실패해도 오류 코드 없이 현재 `brk`를 돌려준다"는 반환 규약. 그 뒤 처음 쓰는 힙 페이지는 #PF → `do_no_page`(`memory.c:373-377`)가 `end_data` 이상이면 `get_empty_page` — `brk`를 검사하지 않으므로 경계는 사실상 장부일 뿐. 07장 주소 공간 그림 위에 `brk` 화살표 이동을 겹친다. 게스트 libc의 `malloc`이 실제로 `brk`를 부르는지는 lab에서 확인(추론 표시). | 코드 |
| 40 | 이해 확인 질문 | 4문항 질문만. | 질문 |
| 41 | 이해 확인 정답 | 정답과 근거 줄 번호. | 질문 |
| 42 | 정리·다음 회차 예고 | fork(07)·주소(08)·COW(09)·exec(10) 묶음 완료. 11회차 "자식이 죽으면 부모는 어떻게 아는가?" — 오늘 본 `do_exit`의 같은 두 줄(exit.c:106-107)로 연결. 오늘의 `sigaction` 초기화는 12회차(시그널)에서 다시. 미리 볼 파일: kernel/exit.c. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
### A. do_execve에서 LDT 리밋·executable·eip/esp 변화 관찰 (pid 불변)
- 환경: `lab/` `make debug`, `gdb tools/system`, `target remote :1234`, `c`, 셸 프롬프트.
- 중단점: `b do_execve`; 이후 `list do_execve`로 lab 줄 번호를 확인해 `eip[0] = ex.a_entry` 줄(src exec.c:344 상당)에 `b exec.c:<줄>`.
- 절차·관찰·기대:
  1. 셸에 `ls` → `do_execve` 정지. `p current->pid` → N. `x/s (char*)current->start_code+(long)filename` → `"/bin/ls"`류. `p/x current->ldt[1].a & 0xffff` → 셸 텍스트 페이지 수. `p current->executable->i_num` → 셸 inode. `p/x eip[0]`, `p/x eip[3]` → 셸의 복귀 EIP·ESP.
  2. `c` → 344 상당 줄 정지. `p/x ex` → `a_magic = 0x10b`(0413), `a_entry = 0`(보통). `p/x current->ldt[1].a & 0xffff` → `(ex.a_text+4095)>>12`와 일치. `p/x current->ldt[2].a & 0xffff` → 0x4000. `p current->executable->i_num` → 새 inode. `p current->pid` → N (동일). `p/x get_base`에 해당하는 값: `p/x ((current->ldt[1].a>>16) | ((current->ldt[1].b&0xff)<<16) | (current->ldt[1].b&0xff000000))` → N번 슬롯 × 64MB, 1과 동일(베이스 불변).
  3. `next`×2 → `p/x eip[0]` = a_entry, `p/x eip[3]` = 0x3ffffxx 근처. `x/4wx (long)eip[3] + current->start_code` → `[argc][argv][envp]...`(argc=1 또는 인자 수+1).
- 대체 자료: 사전 캡처 3장(진입, 344 직전, next 후).

### B. iret 뒤 첫 do_no_page와 새 코드 확인
- 중단점: `b do_no_page`(A의 중단점은 유지해도 됨). `c`.
- 관찰: `p/x address - current->start_code`(0 또는 end_data 페이지), `p error_code`, `bt`(`do_no_page ← page_fault`; 341-343 쓰기라면 `put_fs_byte` 경로가 아니라 커널 쓰기이므로 U=0 에러 코드 — 비교 ①의 커널 부재 케이스를 실제로 봄). `finish` → `x/8xb current->start_code` → A-1 시점의 바이트와 다름.
- 기대 출력: 같은 pid, 다른 코드 바이트. 공유(share_page) 시 PTE 하위 5.
- 대체 자료: 사전 캡처 2장.

### C. (선택) #! 스크립트
- 게스트: `/tmp/t.sh` 생성(`#!/bin/sh`, `echo hi`), `chmod +x`.
- 중단점: `b exec.c:<S_ISREG 줄>`(src 205 상당). 스크립트 실행 → 2회 정지. 2회차에서 `p sh_bang`=1, `p argc`, `p inode->i_num`(= /bin/sh의 inode). `finish`가 아니라 `c`로 진행해 `hi` 출력 확인.
- 대체 자료: 사전 캡처 1장.

## 이해 확인 질문과 정답
1. **Q.** `do_execve`의 첫 인자 `eip`는 무엇을 가리키며, `eip[3]`은 무엇인가?  
   **A.** `_sys_execve`가 `lea EIP(%esp)`로 넘긴 커널 스택의 저장된 EIP 위치(system_call.s:201-202). 프레임 오프셋(35-46)상 `eip[1]`=CS, `eip[2]`=EFLAGS, `eip[3]`=OLDESP(사용자 ESP). 344-345가 이 둘을 덮어쓴다.
2. **Q.** exec 뒤에도 LDT **베이스**가 그대로인 이유는? 바뀌는 것은 무엇인가?  
   **A.** 베이스(nr×64MB)는 태스크 슬롯이 정하며 fork.c:52-55에서 고정. `change_ldt`(exec.c:162-167)는 같은 베이스를 다시 쓰고 리밋만 바꾼다(코드: 텍스트 페이지 올림, 데이터: 64MB).
3. **Q.** exec가 성공했는데도 `/bin/ls`의 코드가 아직 메모리에 없다. 언제, 누가 읽는가?  
   **A.** `do_execve`는 헤더 1블록만 `bread`(221-225)한다. iret 뒤 첫 명령 fetch(또는 341-343의 꼬리 0 채움 쓰기)가 부재 폴트를 내고 `do_no_page`(memory.c:365-397)가 `executable` inode에서 블록 4개를 읽는다.
4. **Q.** 실행 권한이 없는 파일을 exec하면 0.11은 어떤 errno를 돌려주는가? 파일이 디렉터리라면?  
   **A.** 실행 비트 없음 → ENOEXEC(exec.c:216-219, EACCES가 아님). 정규 파일이 아니면(디렉터리) → EACCES(205-207). 둘 다 318 이전이라 구 프로그램으로 돌아가고 라이브러리가 errno를 설정한다.

## 처음 등장하는 용어
- `execve`, `_syscall3`, `sys_execve`, `do_execve`
- a.out, `struct exec`, OMAGIC/NMAGIC/ZMAGIC, `N_TXTOFF`, `SEGMENT_SIZE`
- `#!`(shebang), 인터프리터, `restart_interp`
- `copy_strings`, `from_kmem`, `MAX_ARG_PAGES`, `change_ldt`, `create_tables`
- 돌이킬 수 없는 지점(point of no return), `close_on_exec`, setuid/setgid(`S_ISUID/S_ISGID`)
- `end_code`, `end_data`, `brk`, `start_stack`
- `sys_brk`, 힙(heap), `sbrk`/`malloc`(사용자 라이브러리)

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "exec가 새 프로세스를 만든다"고 말하지 않는다. `task[nr]`·pid는 그대로이며 내용물만 교체된다.
- "exec가 프로그램을 메모리에 읽어 들인다"고 말하지 않는다. 0.11의 exec는 헤더 1KB만 읽고, 코드·데이터는 폴트가 날 때 `do_no_page`가 읽는다.
- "exec가 LDT를 새로 만든다"고 말하지 않는다. 베이스는 그대로, 리밋만 바뀐다.
- 실행 권한 없음의 errno를 EACCES라고 말하지 않는다. 0.11은 ENOEXEC를 돌려준다(216-219). 현대 리눅스(EACCES)와 다르다.
- E2BIG를 0.11 exec의 오류로 소개하지 않는다. `errno.h:26`에 정의만 있다. 128행 `p-len<0`은 `p`가 unsigned라 실질적으로 걸리지 않으며 인자 초과는 페이지 할당 실패 → ENOMEM으로 나타난다(코드 추론, 실험 아님).
- `#!` 처리를 "재귀적으로 인터프리터를 찾는다"고 하지 않는다. `sh_bang` 때문에 한 번만 처리한다(226, 261).
- "ELF"를 0.11 맥락에서 쓰지 않는다. 비교 ① 말미의 한 줄 대비만.
- 시연 캡처의 inode 번호·주소·리밋 값은 lab 디스크 이미지에 따라 다르다. 각주에 환경과 수정 여부를 적는다. lab 줄 번호는 src와 다를 수 있으므로 슬라이드의 줄 번호는 src 기준임을 명시한다.
- "`brk` 밖의 주소를 쓰면 커널이 막는다"고 말하지 않는다. 0.11의 `do_no_page`는 `end_data` 이상이면 `brk`와 무관하게 빈 페이지를 준다(`memory.c:374-376`). 막는 것은 LDT 리밋(64MB)뿐이다.
- `sys_brk`가 실패 시 `-ENOMEM`을 준다고 말하지 않는다. 조건이 안 맞으면 기존 `brk`를 그대로 돌려줄 뿐이다(`sys.c:170-173`).
- `src/lib/malloc.c`는 커널 내부용 버킷 할당기(`get_free_page` 기반)이며 사용자 `malloc`이 아니다.

---

# 11. 종료와 대기

## 핵심 질문
자식이 죽으면 부모는 어떻게 아는가?

## 학습 목표 (3~5개)
1. 사용자 프로그램의 `exit(3)` / `waitpid(pid,&st,0)` 한 쌍이 `lib/_exit.c`·`lib/wait.c` → `int $0x80` → `sys_exit`/`sys_waitpid`로 가는 경로를 소스 줄 번호로 추적한다.
2. `do_exit()`가 자원을 반납하는 순서(페이지 테이블 → 고아 입양 → fd → inode → tty·수학 → `kill_session` → ZOMBIE → `tell_father` → `schedule`)를 말하고, 자기 `task_struct` 페이지만은 반납하지 못해 `TASK_ZOMBIE`로 남는 이유와 그 껍데기를 누가 치우는지(`sys_waitpid` → `release`) 설명한다.
3. `sys_waitpid`의 `pid` 4갈래와 `options`(`0`/`WNOHANG`/`WUNTRACED`)를 범위 안에서 빠짐없이 비교하고, 부모가 잠들었다 깨어나는 경로(`tell_father`의 SIGCHLD 비트 → `schedule()`의 깨우기 → `goto repeat`)를 그린다.
4. 종료 상태 정수의 인코딩(`sys_exit`의 `<<8`, `do_signal`의 `1<<(signr-1)`, `die`/`oom`의 11)과 `include/sys/wait.h`의 매크로 전부를 실제 값으로 풀어, 0.11에서 어떤 해석이 맞고 어떤 해석이 어긋나는지 말한다.
5. 좀비·고아를 사용자 예제로 만들고, init(`init/main.c`)의 `wait` 루프가 고아를 거두는 방식과 `times()`의 `cutime/cstime`이 채워지는 시점을 설명한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `lib/_exit.c` | 10–13 | `_exit()` = `int $0x80`, `"a"(__NR_exit)`, `"b"(exit_code)` |
| `lib/wait.c` | 11 | `_syscall3(pid_t,waitpid,pid_t,pid,int *,wait_stat,int,options)` |
| `lib/wait.c` | 13–16 | `wait()` = `waitpid(-1,wait_stat,0)` |
| `include/unistd.h` | 61, 67, 103, 124 | `__NR_exit`=1, `__NR_waitpid`=7, `__NR_times`=43, `__NR_getppid`=64 |
| `include/unistd.h` | 172–183 | `_syscall3` — 음수 반환이면 `errno=-__res; return -1` (05회차 복습) |
| `include/linux/sys.h` | 74–75 | `sys_call_table[1]`=`sys_exit`, `[7]`=`sys_waitpid` |
| `include/linux/sched.h` | 19–23 | 태스크 상태 5종 (`TASK_ZOMBIE`=3, `TASK_STOPPED`=4) |
| `include/linux/sched.h` | 87, 89, 93, 96, 98–102 | `exit_code`, `pid/father/pgrp/session/leader`, `utime/stime/cutime/cstime`, `tty`, `pwd/root/executable/close_on_exec/filp[]` |
| `kernel/exit.c` | 19–33 | `release()` — `task[i]=NULL; free_page((long)p); schedule()` |
| `kernel/exit.c` | 46–54 | `kill_session()` — 같은 session 전체에 SIGHUP 비트 (상세 18회차) |
| `kernel/exit.c` | 83–100 | `tell_father()` — 부모 `signal`에 SIGCHLD 비트, 못 찾으면 `release(current)` |
| `kernel/exit.c` | 102–135 | `do_exit()` 전체 |
| `kernel/exit.c` | 137–140 | `sys_exit()` — `do_exit((error_code&0xff)<<8)` |
| `kernel/exit.c` | 142–195 | `sys_waitpid()` — 탐색(150–164), 상태 분기(165–182), 대기·재시도(184–194) |
| `kernel/sched.c` | 111–120 | `schedule()` 앞부분 — "시그널 받은 INTERRUPTIBLE → RUNNING" (117–119) |
| `kernel/sched.c` | 305–317 | `do_timer()` — `cpl`에 따라 `utime++`/`stime++` |
| `kernel/sched.c` | 353–356 | `sys_getppid()` = `current->father` |
| `kernel/sched.c` | 26–44 | `show_task`/`show_stat` — 태스크마다 `pid`, `state` 출력 |
| `kernel/chr_drv/keyboard.S` | 210–214 | 기능 키 처리 `func`가 `_show_stat` 호출 (시연 B 보조) |
| `kernel/sys.c` | 156–166 | `sys_times()` — `utime/stime/cutime/cstime` 복사, `jiffies` 반환 |
| `include/sys/times.h` | 6–11 | `struct tms` |
| `include/sys/wait.h` | 6–18 | `_LOW/_HIGH`, `WNOHANG`/`WUNTRACED`(9 주석 "not supported"), `WIFEXITED`…`WIFSIGNALED` |
| `kernel/signal.c` | 96–101 | `SIG_DFL` 처분 → `do_exit(1<<(signr-1))` (인코딩만 인용, 시그널 상세 12회차) |
| `kernel/traps.c` | 63–85 | `die()` — 84 `do_exit(11)` |
| `mm/memory.c` | 33–37 | `oom()` → `do_exit(SIGSEGV)` |
| `mm/memory.c` | 249–254 | `#if 0` 안의 `do_exit(SIGSEGV)` — 컴파일되지 않음(인용 시 주의) |
| `kernel/fork.c` | 81, 84, 89–90 | `*p=*current`, `father=current->pid`, `utime/stime/cutime/cstime=0` |
| `init/main.c` | 179–188 | init의 첫 fork(`/etc/rc`) → `while (pid != wait(&i))` |
| `init/main.c` | 189–207 | 셸 재생성 루프, 202–204 `wait` 루프, 205 `"child %d died with code %04x"` |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수, 슬라이드 17): 프로세스 생애 후반** — `TASK_RUNNING` → (원인: `_exit`/치명 시그널의 `SIG_DFL`/`die`/`oom`) → `do_exit 진행 중`(여전히 `state=0`, 자원 반납 중) → `TASK_ZOMBIE`(`exit.c:130`, `state=3`, `exit_code` 보존, `task[]` 슬롯·`task_struct` 페이지 유지) → (부모의 `sys_waitpid`가 `release`, `exit.c:176`) → 소멸(슬롯 NULL, 페이지 해제). 변경 데이터: 페이지 테이블, `filp[]`, `pwd/root/executable`, `state`, `exit_code`, `task[i]`. 유지 조건: 부모가 wait하지 않으면 ZOMBIE 영구; 부모가 먼저 죽으면 `father=1`(`exit.c:110`)로 바뀌어 init이 거둔다.
- **상태 변화도 (보조, 슬라이드 22): 부모 쪽** — `RUNNING`(waitpid 호출) → `TASK_INTERRUPTIBLE`(`exit.c:187`) → (자식 `tell_father`가 SIGCHLD 비트, `exit.c:93`) → `schedule()`이 `RUNNING`으로(`sched.c:117–119`) → `exit.c:189` SIGCHLD 비트 지움 → 다른 시그널 없으면 `goto repeat`, 있으면 `-EINTR`. 두 상태도는 다른 태스크의 것이므로 한 장에 섞지 않는다.
- **모드·선택지 비교 1 (슬라이드 19, 범위: `sys_waitpid`의 `pid` 인자 4갈래 전부)**: `pid>0`(그 pid), `pid==0`(`pgrp==current->pgrp`), `pid==-1`(모든 자식), `pid<-1`(`pgrp==-pid`). 공통 전제: `father==current->pid`(`exit.c:153`).
- **모드·선택지 비교 2 (슬라이드 21, 범위: 0.11 헤더가 정의한 `options` 값 전부)**: `0`, `WNOHANG`(1), `WUNTRACED`(2). 비교 축: 살아있는 자식만 있을 때 / ZOMBIE 자식 / STOPPED 자식 / 자식 없음.
- **모드·선택지 비교 3 (슬라이드 23, 범위: `do_exit()`를 부르는 호출자 전부)**: `sys_exit`(`exit.c:139`), `do_signal`(`signal.c:100`), `die`(`traps.c:84`), `oom`(`memory.c:36`). `memory.c:253`은 `#if 0` 안이라 제외. 비교 축: `exit_code` 값의 모양, 언제 발생, 대표 사례.
- **모드·선택지 비교 4 (슬라이드 24, 범위: `include/sys/wait.h`의 상태 해석 매크로 전부)**: `WIFEXITED`, `WEXITSTATUS`, `WIFSIGNALED`, `WTERMSIG`, `WIFSTOPPED`, `WSTOPSIG`(+ 보조 `_LOW`/`_HIGH`).
- **보조 비교 (슬라이드 15, 범위: `do_exit()`가 손대는 자원 전부)**: 반납하는 것과 반납하지 않는 것(`task_struct` 페이지·커널 스택·`task[]` 슬롯).
- 혼합 금지: 태스크 상태(RUNNING/ZOMBIE)와 종료 상태 정수(`exit_code` 비트)는 별도 슬라이드.

## 120분 운영안
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–03 | 5 | 핵심 질문, 20회차 지도(10 exec 뒤, 12 시그널 앞), 셸의 fork→exec→wait 빈칸 |
| 04–08 | 13 | 사용자 예제(fork·exit·waitpid)와 라이브러리 경로, 종료가 두 단계인 이유, task_struct 필드 |
| 09–17 | 27 | `do_exit` 한 덩어리씩, 자원 반납 비교, `tell_father`/`release`, 생애 후반 상태 변화도 |
| 18–22 | 17 | `sys_waitpid` 탐색·분기·대기, pid·options 비교, 부모 깨어남 상태도 |
| 23–26 | 15 | 종료 상태 인코딩: 호출자 비교, wait.h 매크로 전부, 실제 값 표, init의 `%04x` 출력 |
| 27–30 | 12 | 좀비·고아 사용자 예제, init 입양 루프, `times()`와 `cutime` |
| 31–36 | 20 | 강사 시연 A/B/C + 캡처 |
| 37–39 | 6 | 질문의 답, 현대 커널 비교 1장, 흔한 오해 |
| 40–41 | 5 | 이해 확인, 정리·12회차 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 11. 종료와 대기 | 제목과 핵심 질문 "자식이 죽으면 부모는 어떻게 아는가?" 아래에 오늘 추적할 두 쌍: `exit()`↔`sys_exit`/`do_exit`, `waitpid()`↔`sys_waitpid`. 끝에 GDB 화면과 init의 `child … died with code` 출력으로 답한다고 예고. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 11 강조. 07 fork → 10 exec → **11 exit/wait** → 12 시그널로 "프로세스 생애" 축 완성. 12회차와의 경계: 오늘은 SIGCHLD를 "비트 하나"로만 쓰고, 처분·핸들러는 12회차. | 지도 |
| 03 | 10회차 복습: 셸의 3단계 | fork(07) → exec(10) → **?** 빈칸. 셸은 자식이 끝날 때까지 프롬프트를 내지 않는다(그 "끝남"을 알려주는 장치가 오늘 주제). init도 같은 패턴: `init/main.c:189–204`(fork → `execve("/bin/sh")` → `wait` 루프). | 배경 |
| 04 | 사용자 예제 1: fork·exit·waitpid | 수업용 lab 추가 프로그램(원본 src 아님) `ex1.c` 약 15줄: `if ((pid=fork())==0) exit(3); r = waitpid(pid,&st,0); printf("r=%d st=%04x\n", r, st);`. 0.11 헤더의 `WIFEXITED`는 괄호 불일치(`wait.h:13`)라 예제에서 쓰지 않고 `(st&0xff)==0`, `(st>>8)&0xff`를 직접 쓴다고 각주. 기대 출력 `st=0300`은 코드 추론(시연 C에서 확인). | 코드 |
| 05 | 예제의 호출 지도 | 사용자 → 커널 화살표 두 줄. `exit(3)`(libc, 버퍼 정리) → `_exit`(`lib/_exit.c:10–13`) → `int $0x80`, EAX=1, EBX=3 → `sys_call_table[1]`(`sys.h:74`) → `sys_exit`(`exit.c:137–140`) → `do_exit(0x300)`. `waitpid` → `_syscall3`(`lib/wait.c:11`, `unistd.h:172–183`) → EAX=7 → `sys_waitpid`(`exit.c:142`). `_exit`은 반환값 검사 코드가 없는 이유: 돌아오지 않는다. | 코드 |
| 06 | 라이브러리 쪽 코드 | `lib/_exit.c:10–13` 인라인 어셈블리 한 줄, `lib/wait.c:11–16`(`wait()` = `waitpid(-1,…,0)`). `__NR_exit`=1, `__NR_waitpid`=7(`unistd.h:61, 67`). 05회차의 `_syscall` 매크로 복습: 커널이 `-ECHILD`(-10)를 돌려주면 `errno=10`, 반환 -1. | 코드 |
| 07 | 왜 종료는 두 단계인가 | 태스크의 커널 스택은 자기 `task_struct`와 같은 4KB 페이지(06회차 `union task_union`, `sched.c:53–56`). `do_exit`는 그 스택 위에서 실행되므로 그 페이지를 스스로 해제할 수 없다. → "자원 반납(스스로, `do_exit`)"과 "껍데기 수거(남이, `release`)" 분리. 남은 껍데기 = 좀비. 부모가 `exit_code`를 읽어야 하므로 껍데기는 정보 보관소 역할도 한다. | 배경 |
| 08 | task_struct에서 오늘 쓰는 필드 | `sched.h:19–23` 상태 5종, `87` `exit_code`, `89` `pid,father,pgrp,session,leader`, `93` `utime,stime,cutime,cstime`, `96` `tty`, `98–102` `pwd/root/executable/close_on_exec/filp[]`. 그림: 구조체에서 오늘 필드만 색칠. `signal`(83)은 비트 하나만 쓴다고 표시(12회차). | 코드 |
| 09 | 호출 순서도: do_exit | `sys_exit` → `do_exit` → `free_page_tables`×2 → 자식 `father=1` → `sys_close`×`NR_OPEN` → `iput`×3 → tty pgrp·`last_task_used_math` → (리더면) `kill_session` → `state`/`exit_code` → `tell_father` → `schedule()`. "호출 순서도"이며 상태 변화도가 아님을 명시. | 배경 |
| 10 | 코드 1: 주소 공간 반납 | `exit.c:106–107`. `get_base(current->ldt[1])`/`get_limit(0x0f)`(코드), `ldt[2]`/`0x17`(데이터·스택). 08회차 LDT·`free_page_tables`, 09회차 COW 공유 페이지는 참조 카운트만 줄어듦. 이 직후부터 사용자 공간은 없다 — 커널 스택(같은 task_struct 페이지)으로만 계속 실행. | 코드 |
| 11 | 코드 2: 고아 입양 | `exit.c:108–114`. 내 자식 전부 `father=1`. 그중 이미 ZOMBIE인 자식이 있으면 `send_sig(SIGCHLD, task[1], 1)`로 init을 찌른다(주석 112 "assumption task[1] is always init"). 살아 있는 자식은 나중에 자기가 죽을 때 `tell_father(1)`로 init에 알린다. | 코드 |
| 12 | 코드 3: 파일과 inode | `exit.c:115–123`. 열린 fd 전부 `sys_close(i)`(15회차: 공유 `struct file`의 `f_count` 감소), `iput(pwd/root/executable)` 후 NULL(14회차 inode). 이 시점에 파이프 쓰기 끝이 닫히면 읽는 쪽이 EOF를 본다(16회차 예고). | 코드 |
| 13 | 코드 4: tty, 수학, 세션 | `exit.c:124–129`. 세션 리더이고 제어 tty가 있으면 `tty_table[...].pgrp=0`; `last_task_used_math` 정리; 리더면 `kill_session()`(`exit.c:46–54`)이 같은 `session`의 모든 태스크에 SIGHUP 비트. 로그인 셸이 끝나면 그 세션의 백그라운드 작업도 SIGHUP 기본 처분으로 종료되는 이유. 세션·제어 터미널 상세는 18회차. | 코드 |
| 14 | 코드 5: 좀비가 되고 알린다 | `exit.c:130–134`. `state=TASK_ZOMBIE` → `exit_code=code` → `tell_father(current->father)` → `schedule()`. ZOMBIE는 `state!=0`이라 `schedule()`이 다시 고르지 않으므로 `return (-1)`(134)에는 도달하지 않는다(주석 "just to suppress warnings"). | 코드 |
| 15 | 비교: do_exit의 자원 처리 (범위: do_exit가 손대는 자원 전부) | 표: 자원 / 줄 / 처리 / 남는 것. 페이지 테이블·물리 페이지(106–107, 해제) · 자식들의 부모(108–114, 1로 변경) · `filp[]`(115–117, `sys_close`) · `pwd/root/executable`(118–123, `iput`) · tty `pgrp`(124–125) · FPU 소유(126–127) · 세션 구성원(128–129, SIGHUP) · `state/exit_code`(130–131) · 부모의 SIGCHLD 비트(132). **반납하지 않는 것**: `task_struct`+커널 스택 페이지, `task[]` 슬롯, `utime/stime`(부모가 읽음). | 비교 |
| 16 | 코드: tell_father와 release | `exit.c:83–100`: `task[i]->pid==pid`인 부모를 찾아 `signal |= 1<<(SIGCHLD-1)`(=0x10000). 못 찾으면 `printk("BAD BAD - no father found")` 후 `release(current)` — 자기 페이지를 스스로 해제하는 유일한 예외(주석 96–97도 "not really OK"). `exit.c:19–33` `release`: `task[i]=NULL; free_page((long)p); schedule()`. | 코드 |
| 17 | 상태 변화도: RUNNING → ZOMBIE → 소멸 | 상태: RUNNING / do_exit 진행 중(state 여전히 0) / ZOMBIE(3) / 소멸. 전환 원인: `_exit`·`SIG_DFL`의 치명 시그널·`die`·`oom` / `exit.c:130` / 부모 `sys_waitpid`의 `release`(`exit.c:176`). 변경 데이터와 유지 조건(부모 wait 없으면 영구 ZOMBIE, 부모 먼저 종료 시 `father=1`). 각 칸 아래 "슬롯 점유 여부"(ZOMBIE까지 점유 → `NR_TASKS`=64 한도를 좀비가 먹는다, `sched.h:4`). | 상태도 |
| 18 | 코드: sys_waitpid 탐색 | `exit.c:142–164`. `verify_area(stat_addr,4)`(147, 09회차 COW와 연결) → `&LAST_TASK`에서 역순, 자기 자신 제외, `father==current->pid`만. 그 다음 `pid` 필터(155–164). 자식 상태는 아직 보지 않는다. | 코드 |
| 19 | 비교: waitpid의 pid 인자 (범위: 4갈래 전부) | 표: 값 / 조건 줄 / 대상. `pid>0`: `(*p)->pid==pid`(155–157). `pid==0`: `pgrp==current->pgrp`(158–160). `pid==-1`: 필터 없음(161 조건이 거짓). `pid<-1`: `pgrp==-pid`(161–163). 모든 갈래의 공통 전제: 내 자식(`exit.c:153`) — 남의 자식·손자는 못 거둔다. `wait()`는 `-1` 갈래. | 비교 |
| 20 | 코드: 상태별 분기와 대기 | `exit.c:165–194`. `TASK_STOPPED`: `WUNTRACED` 없으면 건너뜀, 있으면 `0x7f` 기록 후 pid 반환. `TASK_ZOMBIE`: `cutime+=utime`, `cstime+=stime`(172–173), pid·`exit_code` 보관, `release(*p)`, `put_fs_long(code,stat_addr)`, pid 반환. 그 외: `flag=1`. 끝까지 돌고 `flag`면 `WNOHANG` 검사 → `TASK_INTERRUPTIBLE` + `schedule()` → 깨어나면 SIGCHLD 비트를 지우고 다른 비트 없으면 `goto repeat`, 있으면 `-EINTR`(12회차). 자식이 하나도 없으면 `-ECHILD`(194). | 코드 |
| 21 | 비교: waitpid options (범위: 0.11 헤더가 정의한 값 전부) | 표: 행 `0` / `WNOHANG`(1, `wait.h:10`) / `WUNTRACED`(2, `wait.h:11`), 열 "살아있는 자식만" / "ZOMBIE 자식" / "STOPPED 자식" / "자식 없음". `0`: 잠듦(187–188) / 거둠 / 건너뜀 / `-ECHILD`. `WNOHANG`: 즉시 0(185–186) / 거둠 / 건너뜀 / `-ECHILD`. `WUNTRACED`: 잠듦 / 거둠 / `0x7f` 기록(166–170) / `-ECHILD`. 각주: `TASK_STOPPED`는 0.11 어디에서도 대입되지 않아(06회차 사실) STOPPED 열은 도달 불가 — `wait.h:9` 주석 "WUNTRACED not supported"가 맞다. | 비교 |
| 22 | 상태 변화도(부모 쪽): 잠들고 깨어나기 | 부모: RUNNING → INTERRUPTIBLE(`exit.c:187`) → [자식의 `tell_father`가 SIGCHLD 비트, `exit.c:93`] → [다음 `schedule()`이 비트를 보고 RUNNING, `sched.c:117–119`] → `exit.c:189` 비트 지움 → `goto repeat`로 ZOMBIE 자식 발견 → `release`. 핵심: `tell_father`는 부모를 **깨우지 않는다**. 비트를 켤 뿐이고, 깨우는 것은 `schedule()`이다. 자식의 `do_exit`가 마지막에 `schedule()`을 부르므로(133) 그 호출에서 바로 깨어난다. | 상태도 |
| 23 | 비교: exit_code를 만드는 곳 (범위: do_exit 호출자 전부) | 표: 호출자 / 줄 / 넘기는 값 / 사례. `sys_exit`: `(n&0xff)<<8`(`exit.c:139`) — `exit(3)`→0x0300. `do_signal` SIG_DFL: `1<<(signr-1)`(`signal.c:100`) — SIGINT→0x0002, SIGKILL→0x0100. `die`: `11`(`traps.c:84`, 주석 "play segment exception") — 0으로 나누기·#GP 등 CPU 예외 모두. `oom`: `SIGSEGV`=11(`memory.c:36`). 각주: `memory.c:253`의 `do_exit(SIGSEGV)`는 `#if 0`(249–254) 안이라 실행되지 않는다. | 비교 |
| 24 | wait.h 매크로 전부 | `include/sys/wait.h:6–18` 원문 인용. `_LOW`/`_HIGH`(6–7, 하위/상위 바이트), `WIFEXITED(s)` = `(!((s)&0xFF)` — **여는 괄호 3개, 닫는 괄호 2개로 괄호가 맞지 않는다**(13행): `if (WIFEXITED(st))`는 컴파일 오류. `WIFSTOPPED`: 하위 바이트==0x7F. `WEXITSTATUS`/`WSTOPSIG`: `(s>>8)&0xFF`. `WTERMSIG`: `s&0x7F`. `WIFSIGNALED`: `((unsigned)s-1 & 0xFFFF) < 0xFF` — 연산자 우선순위상 `((s-1)&0xFFFF) < 0xFF`, 즉 하위 16비트가 1~255일 때 참. 게스트 이미지의 헤더 문자열도 동일한 괄호 불일치(문자열 검사로 확인, 컴파일 미확인). | 코드 |
| 25 | 실제 값으로 풀어 보기 | 표(코드 추론, 시연 C에서 일부 실측): 원인 / `exit_code` / WIFEXITED·WEXITSTATUS / WIFSIGNALED·WTERMSIG / 맞는가. `exit(0)` 0x0000 → 정상 0 ✔. `exit(3)` 0x0300 → 정상 3 ✔. SIGHUP(1) 0x0001 → 시그널 1 ✔. SIGINT(2) 0x0002 → 시그널 2 ✔(1<<1=2인 우연). SIGQUIT(3) 0x0004 → 시그널 **4**(SIGILL) ✘. SIGFPE(8) 0x0080 → WIFSIGNALED 참, WTERMSIG **0** ✘. SIGKILL(9) 0x0100 → **정상 종료 1**로 보임 ✘. SIGTERM(15) 0x4000 → 정상 64 ✘. SIGALRM(14) 0x2000 → 정상 32 ✘. SIGSTOP(19) 0x40000 → 정상 **0** ✘. `die`/`oom` 0x000B → 시그널 11 ✔. 결론: `<<8` 쪽은 POSIX 해석과 맞고, `do_signal`의 비트 인코딩은 번호 1·2만 우연히 맞는다. | 비교 |
| 26 | init이 보여 주는 종료 코드 | `init/main.c:202–205`: 로그인 셸이 끝나면 `printf("\n\rchild %d died with code %04x\n\r",pid,i)` 후 `sync()`, 새 셸 fork. 셸에서 `exit 3` → `0300`, `kill -9 $$` → `0100`(코드 추론, 시연 C에서 실측). 컴파일러 없이도 인코딩을 눈으로 확인하는 경로. | 코드 |
| 27 | 사용자 예제 2: 좀비 만들기 | 수업용 lab 추가 프로그램 `zombie.c`: 자식은 즉시 `exit(0)`, 부모는 `wait` 없이 `for(;;) pause();`(또는 긴 루프). 관찰: GDB `p task[N]->state` = 3, 또는 QEMU 콘솔에서 기능 키(F1 등) → `keyboard.S:210–214` `func` → `show_stat`(`sched.c:37–44`)가 태스크마다 `pid=…, state=…` 출력(state=3 행이 좀비). 부모를 Ctrl-C로 끝내면 좀비의 `father`가 1로 바뀌고(`exit.c:110`), 이미 ZOMBIE라 init에 SIGCHLD(113) → init의 `wait`가 거둔다. | 코드 |
| 28 | 사용자 예제 3: 고아 만들기와 init 입양 | 수업용 `orphan.c`: 자식은 `printf getppid()` → `sleep`(alarm+pause 또는 루프) → 다시 `getppid()`; 부모는 바로 `exit(0)`. 기대: 처음 부모 pid, 나중 1(`sched.c:353–356` `sys_getppid`=`father`). init 쪽: `init/main.c:186–188`, `202–204`의 `wait(&i)`는 pid 무관(-1)이라 입양된 고아도 거두며, 자기 셸 pid가 아니면 그냥 다시 wait한다. | 코드 |
| 29 | times()와 cutime/cstime | `sched.c:314–317` `do_timer(cpl)`: 사용자 모드 틱이면 `utime++`, 커널이면 `stime++`(단위 틱, `HZ`=100). `kernel/sys.c:156–166` `sys_times`: 네 값 복사, 반환값 `jiffies`. `cutime/cstime`은 **`sys_waitpid`가 ZOMBIE를 거둘 때만** 더해진다(`exit.c:172–173`) — wait 안 한 자식, 그리고 자식의 `cutime`(손자 시간)은 합산되지 않는다(코드 추론). `fork.c:89–90`에서 0으로 시작. | 코드 |
| 30 | 사용자 예제 4: 자식 CPU 시간 재기 | 수업용 `cpu.c`: 자식은 바쁜 루프 후 `exit(0)`; 부모는 `times(&t)` 두 번(waitpid 전/후) 출력. 기대(코드 추론): waitpid 전 `tms_cutime`=0, 후 >0. 셸의 `time` 명령이 이 값을 쓴다는 연결. | 코드 |
| 31 | 시연 A 계획: 자식 종료 → ZOMBIE → 부모 깨어남 | 중단점 `do_exit`, `tell_father`, `sys_waitpid`, `release`. 게스트 셸에서 `ls`(또는 `ex1`). 관찰: `current->pid/father/state`, `tell_father` 후 부모 `signal`=0x10000, `exit.c:130` 통과 후 `state`=3, `sys_waitpid` 안 `(*p)->exit_code`, `release` 후 `task[N]`=0. 명령 목록은 아래 "강사 시연 A". | 시연 |
| 32 | 시연 A 캡처 | GDB 로그 2장(`materials/11-exit-wait/captures/01-do-exit-zombie.png`, `02-waitpid-release.png`). 17·22장 상태도의 칸과 대응 표시. 각주: lab/ QEMU i386 + GDB, 원본 수정 없음(lab `exit.c`는 src와 줄 번호 1줄 차이 — 아래 시연 공통 주의). 캡처 없으면 "기존 기록" 대체 자료 표시. | 캡처 |
| 33 | 시연 B 계획: 좀비와 고아 | `zombie`/`orphan` 실행. GDB: `p task[N]->state`, `p task[N]->father`; 콘솔: 기능 키로 `show_stat` 출력. 부모 Ctrl-C 후 `father`가 1로 바뀌는 것과 init의 `wait` 반환. | 시연 |
| 34 | 시연 B 캡처 | QEMU 콘솔 `show_stat` 출력(state=3 행) + GDB `p task[N]->father` 변화 캡처(`03-zombie-show-stat.png`, `04-orphan-father1.png`). 각주: 예제는 수업용 추가 바이너리. | 캡처 |
| 35 | 시연 C 계획: 종료 상태 인코딩 | (1) 셸에서 `exit 3` → init 출력 `child N died with code 0300`. (2) 새 셸에서 `kill -9 $$` → `0100`. (3) 빌드 가능하면 `status` 프로그램(자식 `exit(3)` / `kill(getpid(),SIGKILL)` / `kill(getpid(),SIGINT)`)이 raw 상태를 `%04x`로 출력. GDB `b sys_waitpid` 안에서 `p/x (*p)->exit_code`. | 시연 |
| 36 | 시연 C 캡처 | 콘솔 캡처(`05-init-died-code.png`, `06-status-raw.png`): `0300`, `0100`, `0002`. 25장 표의 해당 행에 "실측" 표시, 나머지 행은 "코드 추론" 표시 유지. | 캡처 |
| 37 | 질문의 답: 자식이 죽으면 부모는 어떻게 아는가 | 네 줄: (1) 자식은 `do_exit`에서 자원을 반납하고 ZOMBIE로 남아 `exit_code`를 보관한다(`exit.c:130–131`). (2) `tell_father`가 부모 `signal`의 SIGCHLD 비트를 켠다(`exit.c:93`). (3) `schedule()`이 그 비트를 보고 INTERRUPTIBLE 부모를 RUNNING으로(`sched.c:117–119`). (4) 부모는 `sys_waitpid`의 `goto repeat`로 ZOMBIE를 찾아 `release`하고 `exit_code`를 사용자 메모리에 쓴다(`exit.c:171–178`). 부모가 없으면 init이 대신(`exit.c:110`, `main.c:202–204`). | 정리 |
| 38 | 현대 커널과의 차이 (1장) | `TASK_ZOMBIE` → `EXIT_ZOMBIE`/`EXIT_DEAD`(exit_state 분리), `wait4`/`waitid`/`pidfd`, 고아 입양 대상은 init 또는 subreaper, 종료 상태 인코딩은 `WTERMSIG`가 맞도록 시그널 번호를 그대로 기록, `SIGCHLD`가 `SIG_IGN`이면 자동 수거. 0.11에는 이런 장치가 없다. 비교 상세는 19회차. | 배경 |
| 39 | 흔한 오해 | (1) "좀비는 버그다" — 부모에게 `exit_code`를 넘기기 위한 설계. (2) "SIGCHLD가 부모를 깨운다" — 비트만 켜고, 깨우는 것은 `schedule()`. (3) "exit하면 메모리가 다 사라진다" — `task_struct` 페이지는 남는다. (4) "0.11의 WIFSIGNALED/WTERMSIG로 kill 원인을 알 수 있다" — 대부분 틀린 값. (5) "wait()은 모든 후손을 거둔다" — 내 자식만(`exit.c:153`). | 정리 |
| 40 | 이해 확인 질문 | 아래 4문항. 질문만 먼저, 클릭 후 정답. | 질문 |
| 41 | 정리와 다음 회차 | 정리: `do_exit`(반납과 ZOMBIE), `tell_father`(비트), `sys_waitpid`(수거와 상태 전달), 상태 정수 인코딩. 12회차 예고: "오늘 SIGCHLD는 비트 하나였다. 핸들러를 등록하면 그 비트는 누가, 어느 스택에서, 언제 함수 호출로 바뀌는가?" — `do_signal`(`signal.c:82`)과 `ret_from_sys_call`(`system_call.s:101`). | 정리 |

## 강사 시연
공통: `lab/`에서 `make debug`(QEMU `-s -S`) 후 GDB `target remote :1234`, `lab/tools/system` 심볼 로드. 원본 `src/` 미수정. lab 심볼명은 `_` 접두 없음(`lab/System.map`: `do_exit`, `tell_father`, `sys_waitpid`, `release`, `show_stat` 확인). **줄 번호 주의**: `lab/kernel/exit.c`는 src 105행(빈 줄)이 빠져 있어 src 106행 이후가 lab에서 1줄 당겨진다(src 130 = lab 129). `break exit.c:N`은 lab 기준 번호로, 슬라이드 인용은 src 기준으로. 사용자 예제는 게스트 gcc로 빌드를 기본안으로 하고, 실패 시 호스트 크로스 컴파일 후 이미지에 복사, 그래도 안 되면 사전 캡처("기존 기록")를 쓴다. 캡처 경로 `materials/11-exit-wait/captures/`.

**A. 자식 종료 → ZOMBIE → 부모 깨어남**
- 명령: `b do_exit`, `b tell_father`, `b sys_waitpid`, `c`. 게스트 셸에서 `ls`(셸이 자식을 기다림) 또는 `ex1`.
- 관찰: `do_exit` 진입 `p current->pid`, `p current->father`, `p current->state`(0), `p/x code`. `tell_father` 진입 `p pid`(부모 pid) → `finish` → 부모 인덱스 N에 대해 `p/x task[N]->signal`. `do_exit`의 ZOMBIE 대입 다음 줄에서 `p current->state`. `sys_waitpid`에서 `b release` 후 `p (*p)->state`, `p/x (*p)->exit_code`, `finish` 후 `p task[<자식 인덱스>]`.
- 기대(코드 추론): `state` 0 → 3, 부모 `signal` = 0x10000(1<<16), `ls` 정상 종료면 `exit_code`=0x0, `ex1`이면 0x300, release 후 슬롯 0x0.
- 대체: 사전 캡처 `01-do-exit-zombie.png`, `02-waitpid-release.png`("기존 기록" 라벨).

**B. 좀비와 고아**
- 명령: 게스트에서 `zombie &` 실행 → QEMU 콘솔에서 기능 키 입력(`show_stat` 출력) → GDB `p task[N]->state`(3). 이어 부모를 끝낸 뒤(`kill`) 다시 기능 키, `p task[N]` 확인. `orphan` 실행 시 두 번의 `getppid()` 출력.
- 기대(코드 추론): `show_stat` 출력에 `state=3` 행 1개; 부모 종료 후 해당 행 사라짐(init이 거둠); `orphan` 출력은 `ppid=<부모>` → `ppid=1`.
- 대체: 기능 키 경로가 QEMU에서 동작하지 않으면 GDB `call show_stat()` 대신 `p task[N]->state`만 사용. 빌드 실패 시 사전 캡처.

**C. 종료 상태 인코딩**
- 명령: 로그인 셸에서 `exit 3` → init 콘솔 출력 확인. 새 셸에서 `kill -9 $$`. 가능하면 `status` 프로그램 실행. GDB: `b sys_waitpid`, ZOMBIE 분기에서 `p/x (*p)->exit_code`.
- 기대(코드 추론): `child N died with code 0300`, `child N died with code 0100`, `status` 출력 `0300 / 0100 / 0002`.
- 대체: init 출력 캡처는 컴파일러 없이 가능하므로 이것을 기본, `status` 프로그램은 선택.

## 이해 확인 질문과 정답
1. **Q.** `do_exit()`는 왜 자기 `task_struct` 페이지를 `free_page`하지 않는가?
   **A.** 그 페이지 위의 커널 스택에서 지금 실행 중이고, 부모가 읽을 `exit_code`·`utime/stime`도 거기 있기 때문. 해제는 부모의 `sys_waitpid` → `release()`(`exit.c:176`, `19–33`). 부모를 못 찾는 예외(`exit.c:98–99`)만 `release(current)`.
2. **Q.** 부모가 `waitpid(pid,&st,0)`로 자고 있다. 자식의 `tell_father`가 실행된 직후 부모의 `state`는?
   **A.** 아직 `TASK_INTERRUPTIBLE`(1). `tell_father`는 `signal`의 SIGCHLD 비트만 켠다(`exit.c:93`). 다음 `schedule()`(자식 `do_exit`의 133행 호출)이 `sched.c:117–119`에서 RUNNING으로 바꾼다.
3. **Q.** 0.11에서 `kill -9`로 죽은 자식에 대해 부모가 받은 `st`는 무엇이고, `wait.h`의 매크로로 어떻게 해석되는가?
   **A.** `do_signal`이 `do_exit(1<<(9-1))`(`signal.c:100`)이므로 `st`=0x0100. 하위 바이트가 0이라 `WIFEXITED` 의도대로면 참, `WEXITSTATUS`=1, `WIFSIGNALED`는 `(0x100-1)&0xFFFF=0xFF`이 `<0xFF`가 아니므로 거짓(`wait.h:15, 18`). 즉 "exit(1)로 정상 종료"처럼 보인다. 게다가 `WIFEXITED`는 괄호가 맞지 않아(`wait.h:13`) 그대로 쓰면 컴파일되지 않는다.
4. **Q.** `waitpid(-1,&st,WNOHANG)`이 0을 반환했다. 자식 상태는?
   **A.** 살아 있는(ZOMBIE도 STOPPED도 아닌) 자식이 최소 하나 있고 거둘 ZOMBIE는 없다: `default`에서 `flag=1`(`exit.c:179–181`), `WNOHANG`이면 즉시 0(`185–186`). 자식이 아예 없으면 `-ECHILD`(`194`) → 라이브러리가 `errno=ECHILD`, -1.

## 처음 등장하는 용어
- **좀비(`TASK_ZOMBIE`=3)**: 자원은 반납했지만 `task[]` 슬롯·`task_struct` 페이지·`exit_code`를 가진 채 부모의 wait를 기다리는 상태.
- **수거(reap)**: 부모가 `sys_waitpid`에서 `release`로 좀비의 슬롯과 페이지를 해제하는 것.
- **고아·입양(`father=1`)**: 부모가 먼저 종료하면 자식의 `father`를 init(pid 1)으로 바꾸는 것(`exit.c:108–114`).
- **종료 상태(exit status) / `exit_code`**: 부모가 `stat_addr`로 받는 정수. 0.11에서는 `sys_exit`의 `n<<8`, 시그널의 `1<<(signr-1)`, 예외의 11 세 모양.
- **`WNOHANG`**: 기다릴 자식이 살아 있어도 잠들지 않고 0을 반환하는 옵션.
- **`cutime`/`cstime`**: 거둔 자식의 사용자/커널 틱 합. wait 시점에 누적.
- **세션 리더 / SIGHUP 전파**: `leader`가 1인 태스크가 끝나면 같은 `session` 전체에 SIGHUP(`kill_session`). 상세는 18회차.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `tell_father`가 부모를 "깨운다"고 말하지 않는다. 비트 설정(`exit.c:93`)과 깨우기(`sched.c:117–119`)를 분리해서 말한다.
- `do_signal`의 `do_exit(1<<(signr-1))`을 현대 `WTERMSIG`와 같다고 단정하지 않는다. 25장 표의 ✔/✘를 그대로 말하고, SIGINT가 맞는 것은 우연(1<<1=2)임을 밝힌다.
- `WIFEXITED`를 예제 코드에 쓰지 않는다(`wait.h:13` 괄호 불일치). 대신 비트 연산을 직접 쓴다.
- `WUNTRACED`·`TASK_STOPPED` 경로를 "작업 제어 정지"로 설명하지 않는다. 0.11은 STOPPED 상태를 만들지 않는다(`wait.h:9`).
- `memory.c:253`의 `do_exit(SIGSEGV)`를 실행 경로로 인용하지 않는다(`#if 0`).
- 시그널의 처분·핸들러·`do_signal` 프레임은 12회차. 오늘은 "SIGCHLD = 비트 0x10000"과 "기본 처분이면 `do_exit`"까지만.
- 세션·프로세스 그룹·제어 터미널 설명은 18회차로 미룬다. `kill_session`은 "리더가 끝나면 세션 전체에 SIGHUP 비트" 한 줄.
- 현대 커널의 subreaper, `waitid`, `pidfd`는 38장 한 장만.
- 좀비 상태 수치(state=3, 0x10000)는 코드 추론이고, GDB/콘솔 캡처는 실제 관찰임을 각주로 구분한다. lab/ 줄 번호와 src/ 줄 번호를 섞지 않는다.

---

# 12. 시그널

## 핵심 질문
핸들러는 누가, 어느 스택에서, 언제 호출하는가?

## 학습 목표 (3~5개)
1. `signal()`/`sigaction()`/`kill()`/`alarm()`/`pause()`/`sgetmask()`/`ssetmask()` 사용자 호출이 각각 어떤 `sys_*`로 가서 `task_struct`의 어느 필드(`signal`, `sigaction[32]`, `blocked`, `alarm`)를 바꾸는지 짝지어 말한다.
2. 0.11 시그널이 32비트 비트맵 하나이며 "보내는 쪽은 비트만 켜고, 받는 쪽은 커널에서 사용자 모드로 돌아가는 순간(`ret_from_sys_call`)에만 한 개씩 처리한다"는 두 단계 구조임을 소스로 보인다.
3. `do_signal()`이 커널 스택의 iret 프레임(EIP·ESP)을 고쳐 쓰고 사용자 스택에 `sa_restorer`·`signr`·저장 레지스터를 쌓아, 핸들러가 **사용자 모드에서 사용자 스택 위로** 시작되고 `sa_restorer`가 원래 EIP로 되돌리는 과정을 그림으로 그린다.
4. 처분(`SIG_DFL`/`SIG_IGN`/핸들러), `sys_kill`의 `pid` 4갈래, 마스크, fork/exec 상속, 인터럽트된 시스템 콜의 반환값을 각각 정해진 범위 안에서 빠짐없이 비교하고, SIGKILL 특례가 어디에 구현되었는지(그리고 어디에는 없는지) 말한다.
5. `alarm()`이 타이머가 아니라 `schedule()` 안의 비교로 SIGALRM을 켜는 경로를 GDB로 확인한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/signal.h` | 6–10 | `sig_atomic_t`, `sigset_t`(32비트), `_NSIG`=32 |
| `include/signal.h` | 12–34 | 시그널 번호 1~22 (`SIGHUP`…`SIGTTOU`, `SIGUNUSED`=7, `SIGSTKFLT`=16) |
| `include/signal.h` | 36–39 | 주석 "I haven't implemented sigactions" + `SA_NOCLDSTOP`/`SA_NOMASK`/`SA_ONESHOT` |
| `include/signal.h` | 41–46 | `SIG_BLOCK`… (헤더만), `SIG_DFL`=0, `SIG_IGN`=1 |
| `include/signal.h` | 48–53 | `struct sigaction` (`sa_handler`, `sa_mask`, `sa_flags`, `sa_restorer`) |
| `include/unistd.h` | 87, 89, 97, 108, 127–129 | `__NR_alarm`=27, `__NR_pause`=29, `__NR_kill`=37, `__NR_signal`=48, `__NR_sigaction`=67, `__NR_sgetmask`=68, `__NR_ssetmask`=69 |
| `include/linux/sched.h` | 83–85, 92 | `signal`, `sigaction[32]`, `blocked`, `alarm` |
| `kernel/system_call.s` | 12–15 | 주석: 시그널 인식은 타이머 인터럽트 후와 시스템 콜 후에만 |
| `kernel/system_call.s` | 17–31, 35–46 | `ret_from_system_call` 스택 배치 주석과 오프셋 상수 |
| `kernel/system_call.s` | 48–59 | task_struct 오프셋(`signal`=12, `sigaction`=16, `blocked`=33*16), sigaction 내부 오프셋 |
| `kernel/system_call.s` | 101–128 | `ret_from_sys_call` — task[0]·CS·SS 검사(102–108), 시그널 선택(109–120), pop·iret(121–128) |
| `kernel/system_call.s` | 176–197 | `_timer_interrupt` — 197 `jmp ret_from_sys_call` |
| `kernel/signal.c` | 15–26 | `sys_sgetmask`/`sys_ssetmask` (24: SIGKILL 비트 제거) |
| `kernel/signal.c` | 28–46 | `save_old`/`get_new` — 사용자 메모리 바이트 복사 |
| `kernel/signal.c` | 48–61 | `sys_signal` — `SA_ONESHOT|SA_NOMASK`, restorer 3번째 인자, 이전 핸들러 반환 |
| `kernel/signal.c` | 63–80 | `sys_sigaction` — 구조체 복사, `SA_NOMASK` 아니면 자기 번호를 `sa_mask`에 |
| `kernel/signal.c` | 82–119 | `do_signal` — 처분(93–103), ONESHOT(102–103), 프레임 구성(104–118) |
| `kernel/exit.c` | 35–44 | `send_sig` — 범위·권한 검사 후 비트 OR |
| `kernel/exit.c` | 60–81 | `sys_kill` — 네 갈래(원본의 괄호 문제 포함) |
| `kernel/exit.c` | 52, 93, 113 | 다른 송신 지점: `kill_session`(SIGHUP), `tell_father`(SIGCHLD), 고아 입양(SIGCHLD) |
| `kernel/exit.c` | 184–192 | `sys_waitpid` 대기 후 `-EINTR` |
| `kernel/sched.c` | 23–24 | `_S(nr)`, `_BLOCKABLE` = SIGKILL·SIGSTOP 제외 |
| `kernel/sched.c` | 111–120 | `schedule()` 앞부분 — alarm 만료 → SIGALRM(113–116), 시그널로 INTERRUPTIBLE 깨우기(117–119) |
| `kernel/sched.c` | 144–149 | `sys_pause` — 항상 0 반환 |
| `kernel/sched.c` | 167–186 | `interruptible_sleep_on` |
| `kernel/sched.c` | 338–346 | `sys_alarm` |
| `kernel/chr_drv/tty_io.c` | 122–138 | `sleep_if_empty`/`sleep_if_full` — `!current->signal` 조건 |
| `kernel/chr_drv/tty_io.c` | 249–255, 284–287 | `tty_read`: 시그널이면 루프 탈출, 읽은 게 없으면 `-EINTR` |
| `kernel/chr_drv/tty_io.c` | 298–301 | `tty_write`: 시그널이면 탈출, 쓴 만큼 반환 |
| `kernel/chr_drv/tty_io.c` | 17–21, 111–120, 200–208 | `*MASK`, `tty_intr`, ISIG 분기 (17·18회차 참조만) |
| `fs/pipe.c` | 22, 49–52 | 파이프는 `sleep_on`(비인터럽트), 독자 없음 → 자기에게 SIGPIPE (16회차 예고) |
| `kernel/math/math_emulate.c` | 34, 41 | SIGFPE 비트 (송신 지점 목록용) |
| `kernel/fork.c` | 81, 86–87 | `*p=*current`(sigaction·blocked 상속), `signal=0`, `alarm=0` |
| `fs/exec.c` | 322–323 | exec 시 `sa_handler`만 32개 모두 NULL |
| `init/main.c` | 148 | task 0의 `for(;;) pause();` (alarm 검사가 자주 일어나는 이유) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (필수, 슬라이드 25): 시그널 한 개의 생애** — 없음 → [송신: `send_sig`/`tell_father`/`kill_session`/`schedule`의 alarm/`tty_intr`/`write_pipe`/수학 에뮬] → pending(`signal` 비트 1) → [`blocked`에 있으면 그대로 유지] → [`ret_from_sys_call`이 `btrl`로 비트 0, `system_call.s:115–116`] → `do_signal` 처분 결정 → (IGN) 소멸 / (DFL) `do_exit` 또는 SIGCHLD 무시 / (핸들러) 사용자 스택 프레임 → `iret` → 핸들러 실행(사용자 모드) → `ret` → `sa_restorer` → 원래 EIP. 변경 데이터: `signal`, `blocked`, 커널 스택의 EIP·OLDESP 슬롯, 사용자 스택 7~8워드, `sa_handler`(ONESHOT). 유지 조건: 커널 모드에 머무는 동안·마스크된 동안 pending 유지.
- **상태 변화도 (보조, 슬라이드 26): 핸들러 동안 태스크의 실행 문맥** — 사용자 코드(EIP=X) → [int 0x80 / 타이머] → 커널 → [`do_signal`이 프레임 수정] → `iret` → 핸들러(사용자, ESP=old−28/32) → [`ret`] → restorer(사용자) → [restorer의 `ret`] → 사용자 코드(EIP=X, 레지스터 복원). 04회차 상태도 양식 재사용.
- **모드·선택지 비교 1 (슬라이드 13, 범위: 0.11의 핸들러 등록 시스템 콜 전부 = `sys_signal`, `sys_sigaction`)**: 축 = 플래그, `sa_mask`, restorer 출처, 반환값, SIGKILL 거부.
- **모드·선택지 비교 2 (슬라이드 14, 범위: `sa_handler` 값 전부)**: `SIG_DFL`(0), `SIG_IGN`(1), 사용자 함수 주소. 각 행에서 SIGCHLD 예외와 SIGKILL/SIGSTOP 취급.
- **모드·선택지 비교 3 (슬라이드 16, 범위: `sys_kill`의 `pid` 인자 4갈래 전부)**: `0`, `>0`, `-1`, `<-1` — "주석상 의도 / src 원본 실제 / lab 실제" 세 열.
- **모드·선택지 비교 4 (슬라이드 17, 범위: 원본 src에서 `signal` 비트를 켜는 코드 전부)**: `send_sig`(exit.c:40), `kill_session`(52), `tell_father`(93), `schedule` alarm(sched.c:114), `tty_intr`(tty_io.c:119), `write_pipe`(pipe.c:49), `math_emulate`/`math_error`(math_emulate.c:34, 41). `grep -n "signal |="` 결과 전부.
- **모드·선택지 비교 5 (슬라이드 29, 범위: 시그널 관련 task_struct 필드 4개 × fork/exec)**: `signal`, `sigaction[]`, `blocked`, `alarm`.
- **모드·선택지 비교 6 (슬라이드 31, 범위: 시그널과 만나는 0.11의 잠자는 지점 6곳)**: `sys_waitpid`, `sys_pause`, `tty_read`, `tty_write`, `read_pipe`, `write_pipe`. 축 = 잠자는 함수, 시그널로 깨는가, 반환값.
- 혼합 금지: 처분(DFL/IGN/핸들러)과 마스크(blocked)는 다른 축이다. 같은 표에 넣지 않는다.

## 120분 운영안
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–04 | 6 | 핵심 질문, 20회차 지도, 11회차 복습(SIGCHLD 비트), 0.11 시그널의 정체 |
| 05–09 | 14 | 사용자 예제 4개(핸들러+pause, alarm, kill, SIGCHLD)와 시스템 콜 지도 |
| 10–14 | 14 | task_struct 필드·오프셋, `sys_signal`/`sys_sigaction`, 등록 비교, 처분 비교 |
| 15–17 | 10 | 보내는 쪽: `send_sig`/`sys_kill`, pid 비교(원본 괄호 문제), 송신 지점 전부 |
| 18–26 | 26 | 받는 쪽: 검사 시점, `ret_from_sys_call`, `do_signal` 인자·처분·프레임, 스택 그림, restorer, 상태도 2장 |
| 27–32 | 18 | SIGKILL 특례, 마스크, fork/exec 상속, alarm 경로, 인터럽트된 시스템 콜, SIGPIPE·Ctrl-C 참조 |
| 33–37 | 22 | 강사 시연 A/B/C + 캡처 |
| 38–42 | 10 | 질문의 답, 현대 커널 1장, 흔한 오해, 이해 확인, 정리·13회차 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 12. 시그널 | 제목과 핵심 질문 "핸들러는 누가, 어느 스택에서, 언제 호출하는가?" 세 낱말 "누가/어느 스택/언제"에 오늘 답할 소스(`do_signal`, 사용자 스택, `ret_from_sys_call`)를 미리 배치. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 12 강조. 11(종료와 대기)에서 이어지고 13(버퍼 캐시)부터 I/O 축. 16(파이프: SIGPIPE), 17(터미널: Ctrl-C), 18(세션: SIGHUP·tty pgrp)과의 연결선. | 지도 |
| 03 | 11회차 복습: SIGCHLD는 비트였다 | `tell_father`의 `signal |= 1<<(SIGCHLD-1)`(`exit.c:93`), `schedule()`이 깨움(`sched.c:117–119`), `sys_waitpid`의 `-EINTR`(`exit.c:189–192`). "그 비트에 함수를 걸면?"이 오늘. | 배경 |
| 04 | 0.11의 시그널: 플래그 32개 | `sched.h:83` `long signal` 하나. 번호 n ↔ 비트 n−1. 번호표 `signal.h:12–34`(1 SIGHUP … 22 SIGTTOU, 7은 `SIGUNUSED`). 큐 없음: 같은 시그널 두 번 = 한 번. 데이터 없음: 누가 보냈는지 모름. `signal.h:36` 주석 "I haven't implemented sigactions"(헤더만 POSIX 흉내)도 인용. | 배경 |
| 05 | 사용자 예제 1: 핸들러와 pause | 수업용 lab 추가 프로그램(원본 src 아님) `sig1.c`: `void h(int n){ write(1,"got\n",4); }` / `signal(SIGINT,h); printf("pid=%d\n",getpid()); pause(); printf("back\n");`. 다른 셸에서 `kill -2 <pid>`. 기대(코드 추론): `got` → `back`. 두 번째 SIGINT는? `SA_ONESHOT`(`signal.c:56`) 때문에 기본 처분 → 종료. | 코드 |
| 06 | 사용자 예제 2: alarm + pause = sleep | `sig2.c`: `signal(SIGALRM,h); alarm(2); pause();`. 핸들러가 없으면 SIGALRM 기본 처분으로 프로세스가 죽는다(`signal.c:96–100`). 0.11에는 `sleep` 시스템 콜이 없다 — 라이브러리의 sleep은 이 조합으로 만든다(게스트 libc 구현은 미확인, 일반론으로만). | 코드 |
| 07 | 사용자 예제 3: kill과 waitpid | `sig3.c`: 자식은 `for(;;) pause();`, 부모는 `kill(pid,SIGTERM); waitpid(pid,&st,0); printf("%04x\n",st);`. 기대 `4000`(11회차 25장의 인코딩 — SIGTERM=15 → 1<<14). | 코드 |
| 08 | 사용자 예제 4: SIGCHLD 핸들러 | `sig4.c`: `void h(int n){ int st; while (waitpid(-1,&st,WNOHANG)>0) ; signal(SIGCHLD,h); }`. 두 가지 0.11 특성: (1) ONESHOT이라 핸들러 안에서 다시 등록, (2) 비트라 자식 둘이 거의 동시에 죽어도 SIGCHLD는 한 번 → `WNOHANG` 루프. 참고: `SIG_DFL`인 SIGCHLD는 `do_signal`이 그냥 반환(`signal.c:97–98`), `SIG_IGN`이어도 자동 수거는 없다(0.11에 그런 코드 없음). | 코드 |
| 09 | 사용자 API → 시스템 콜 지도 | 표: libc 함수 / `__NR` / `sys_*` / 바뀌는 필드. `signal`(48) `sys_signal` `sigaction[n-1]` · `sigaction`(67) `sys_sigaction` 같음 · `kill`(37) `sys_kill` 대상 `signal` · `alarm`(27) `sys_alarm` `alarm` · `pause`(29) `sys_pause` `state` · `sgetmask`(68)/`ssetmask`(69) `blocked`. `sigprocmask/sigpending/sigsuspend`는 `signal.h:55–66`에 선언만 있고 대응 시스템 콜이 없다. 게스트 이미지 문자열에 `___sig_restore`, `___masksig_restore`, `___sgetmask`, `___ssetmask` 심볼이 보인다(문자열 확인, 디스어셈블 미확인). | 코드 |
| 10 | task_struct의 시그널 필드와 오프셋 | `sched.h:83–85` `signal`, `sigaction[32]`, `blocked`, `92` `alarm`. 어셈블리가 하드코딩하는 오프셋 `system_call.s:48–59`: `signal`=12, `sigaction`=16("MUST be 16"), `blocked`=33*16(=4+4+4+4+32×16), `sa_handler`=0…`sa_restorer`=12. 구조체를 바꾸면 이 상수도 바꿔야 한다(20회차 커널 수정 실습 경고). | 코드 |
| 11 | 등록 1: sys_signal | `signal.c:48–61`. `signum` 1~32이고 SIGKILL이 아니어야 함. `sa_mask=0`, `sa_flags=SA_ONESHOT|SA_NOMASK` 고정, `sa_restorer`=세 번째 인자 → 사용자 `signal(sig,fn)`은 인자가 둘이므로 libc가 restorer를 채워 넣는다(추론; 9장 심볼 근거). 반환값 = 이전 `sa_handler`. 거부 시 `-1`을 그대로 반환 → libc가 `errno=1`(EPERM)로 해석(`unistd.h:153–156` 규칙, `errno.h:20`). | 코드 |
| 12 | 등록 2: sys_sigaction | `signal.c:63–80`. 이전 값 `tmp` 보관 → `get_new`(40–46)로 사용자 구조체 16바이트를 `sigaction[signum-1]`에 직접 복사 → `oldaction`이 있으면 `save_old`(28–38, `verify_area` 포함). `SA_NOMASK`면 `sa_mask=0`, 아니면 자기 번호 비트를 `sa_mask`에 추가(75–78) → 핸들러 실행 중 같은 시그널 차단. 플래그는 사용자가 정함 → ONESHOT 없이 등록 가능. | 코드 |
| 13 | 비교: signal vs sigaction (범위: 핸들러 등록 시스템 콜 전부) | 표 2행. 축: `sa_flags`(ONESHOT\|NOMASK 고정 / 사용자 지정), `sa_mask`(0 / 사용자값 + 자기 번호, NOMASK면 0), restorer(3번째 인자 / 구조체 필드), 반환(이전 핸들러 / 0, 이전 구조체는 `oldaction`), SIGKILL(둘 다 -1, `52`·`68`), SIGSTOP(둘 다 허용). 결과로 생기는 프레임 크기: signal → 7워드, NOMASK 없는 sigaction → 8워드(슬라이드 22). | 비교 |
| 14 | 비교: 처분 (범위: sa_handler 값 전부) | 표: `SIG_DFL`(0, `signal.h:45`) — SIGCHLD면 무시, 그 외 **전부** `do_exit(1<<(signr-1))`(`signal.c:96–101`): SIGSTOP·SIGTSTP·SIGCONT도 정지가 아니라 종료. `SIG_IGN`(1, `signal.h:46`) — 비트는 이미 내려졌고 `do_signal`이 바로 반환(94–95). 핸들러 주소 — 프레임 구성 후 사용자 모드에서 실행(104–118), ONESHOT이면 처분이 DFL로 돌아감(102–103). 설정 경로: `sys_signal`·`sys_sigaction`·exec 리셋(`exec.c:322–323`). | 비교 |
| 15 | 보내는 쪽: send_sig와 sys_kill | `exit.c:35–44` `send_sig`: `p`가 NULL이거나 `sig`가 1~32 밖이면 `-EINVAL` → `kill(pid,0)`(존재 확인 관용구)은 0.11에서 `-EINVAL`. `priv || euid 일치 || suser()`면 비트 OR, 아니면 `-EPERM`. `exit.c:60–81` `sys_kill`: 대상 탐색은 `task[0]` 제외 역순. 보내는 쪽은 대상을 깨우지 않는다 — 깨우는 것은 `schedule()`(`sched.c:117–119`). 대상이 없는 pid면 아무 일 없이 0 반환(`ESRCH` 없음). | 코드 |
| 16 | 비교: sys_kill pid 인자 (범위: 4갈래 전부) | 표: 갈래 / 의도 / **src 원본 실제** / lab 실제. `pid==0`: 내 그룹 / `pgrp == current->pid`(66) — 내가 그룹 리더일 때만 "내 그룹"과 같다 / lab 동일. `pid>0`: 그 pid / 그대로(69–72) / 동일. `pid==-1`: 전부 / 73–76의 `while … if … else while …`에서 `else`가 바로 앞 `if (err = send_sig(...))`에 붙는다(C의 dangling else): 빈 슬롯마다 `-EINVAL` 누적, 첫 성공 뒤 안쪽 루프가 `pgrp==1`인 태스크만 골라 보낸다(코드 추론) / lab은 중괄호를 추가해 의도대로 동작(`build/source-changes.patch`). `pid<-1`: `pgrp==-pid` / **아무것도 보내지 않고 0 반환**(그 코드가 위 `else`에 흡수됨) / lab은 의도대로. 각주: 시연은 lab에서 하므로 src와 결과가 다를 수 있음. | 비교 |
| 17 | 비교: 비트를 켜는 코드 전부 (범위: src의 `signal |=` 전부) | 표: 지점 / 시그널 / 대상 / 줄. `send_sig`(sys_kill·고아 입양 경유) / 임의 / 지정 / `exit.c:40`. `kill_session` / SIGHUP / 세션 전체 / `exit.c:52`. `tell_father` / SIGCHLD / 부모 / `exit.c:93`. `schedule` / SIGALRM / alarm 만료 태스크 / `sched.c:114`. `tty_intr` / SIGINT·SIGQUIT / tty pgrp / `tty_io.c:119`. `write_pipe` / SIGPIPE / 자신 / `pipe.c:49`. `math_emulate`·`math_error` / SIGFPE / 자신·FPU 소유자 / `math_emulate.c:34, 41`. 참고: 0으로 나누기 같은 CPU 예외는 시그널이 아니라 `die()` → `do_exit(11)`(04회차). | 비교 |
| 18 | 받는 쪽: 언제 검사하는가 | `system_call.s:12–15` 주석: 타이머 인터럽트 후와 시스템 콜 후에만(다른 장치 인터럽트는 검사 안 함). `101–108`: `current==task[0]`이면 건너뜀, 돌아갈 곳이 `CS==0x0f`·`OLDSS==0x17`(사용자 모드)일 때만. `_timer_interrupt`도 `197`에서 같은 라벨로 합류. → "언제"의 답: **커널에서 사용자 모드로 돌아가기 직전**. 계산만 하는 프로세스도 타이머 틱마다 검사 기회가 있다. | 코드 |
| 19 | 코드: ret_from_sys_call 시그널 선택 | `system_call.s:109–120`: `signal & ~blocked` → `bsfl`(최하위 비트 = 가장 작은 번호 우선) → 없으면 `3f` → `btrl`로 그 비트 내림, 저장 → `incl`로 번호 → `pushl %ecx; call _do_signal; popl %eax`. 한 번에 한 개만, 나머지는 다음 복귀 때. "누가"의 첫 답: 커널의 공통 복귀 경로가 `do_signal`을 부른다. | 코드 |
| 20 | do_signal의 인자는 커널 스택 그 자체 | `signal.c:82–85`의 13개 매개변수 `signr, eax, ebx, ecx, edx, fs, es, ds, eip, cs, eflags, esp, ss` ↔ `system_call.s:17–31` 배치 + `pushl %ecx`(signr). C 매개변수가 곧 iret 프레임의 슬롯이므로 `*(&eip)=…`, `*(&esp)-=…`가 iret 목적지를 바꾼다. `eax` 슬롯 = 방금 끝난 시스템 콜의 반환값(`system_call.s:95`). 04회차 스택 그림 재사용. | 코드 |
| 21 | 코드: do_signal 처분 결정 | `signal.c:93–103`. `sa_handler==1` → return. `==0` → SIGCHLD면 return, 아니면 `do_exit(1<<(signr-1))`(인코딩 특이점은 11회차 25장). ONESHOT이면 `sa_handler=NULL`(102–103) — 핸들러로 가기 **전에** 지운다. | 코드 |
| 22 | 코드: do_signal 프레임 구성 | `signal.c:104–118`. `*(&eip)=sa_handler`; `longs` = NOMASK면 7, 아니면 8(105); `*(&esp)-=longs`; `verify_area(esp,longs*4)`(사용자 스택 페이지 COW 대비, 09회차); `put_fs_long`으로 낮은 주소부터 `sa_restorer, signr, [blocked], eax, ecx, edx, eflags, old_eip`; 마지막에 `blocked |= sa_mask`(118). `ebx`·`esi`·`edi`·`ebp`는 저장하지 않는다 — C 호출 규약상 핸들러가 보존해야 하는 레지스터이기 때문(추론). | 코드 |
| 23 | 그림: 핸들러 호출 전후 사용자 스택 | 왼쪽: 시스템 콜 직전 사용자 스택(ESP=E). 오른쪽: `do_signal` 후 ESP=E−32(8워드) — `[E−32]=sa_restorer`(핸들러의 복귀 주소), `[E−28]=signr`(핸들러 첫 인자), `[E−24]=old blocked`, `eax, ecx, edx, eflags`, `[E−4]=old_eip`. 커널 스택 쪽: EIP 슬롯=핸들러, OLDESP 슬롯=E−32. → "어느 스택"의 답: **같은 사용자 스택**(별도 시그널 스택 없음). | 상태도 |
| 24 | sa_restorer: 두 번째 복귀는 사용자 몫 | 핸들러 `ret` → `sa_restorer`. restorer가 할 일(프레임에서 추론): `signr` 버리기, (8워드면) 저장된 `blocked`를 `ssetmask`로 복원, `eax/ecx/edx/eflags` 복원, `ret`으로 `old_eip`. 0.11 커널 원본·`src/lib`에는 restorer가 없다(`grep` 확인: `lib/`에 signal 관련 파일 없음). 게스트 libc에는 `___sig_restore`/`___masksig_restore` 이름이 보이므로 7·8워드 두 종류에 대응하는 것으로 추정(디스어셈블은 시연 A에서 `x/8i`로 확인). 현대 `sigreturn` 시스템 콜이 0.11에는 없다. | 코드 |
| 25 | 상태 변화도: 시그널 한 개의 생애 | 상태: 없음 / pending / 마스크로 보류 / 처리 중(비트 0) / 핸들러 실행 중 / 복귀. 전환 원인: 17장 송신 지점 / `ret_from_sys_call:115` / 처분값 / iret / `ret`→restorer. 변경 데이터: `signal`, `blocked`, 커널 스택 EIP·OLDESP, 사용자 스택, `sa_handler`(ONESHOT). 유지 조건: 커널 모드에 머무는 동안·`blocked`인 동안 pending. | 상태도 |
| 26 | 상태 변화도: 핸들러 동안의 실행 문맥 | 사용자 X → [int 0x80/타이머] → 커널(CPL0) → [`do_signal` 프레임 수정] → [iret] → 핸들러(CPL3, ESP=E−28/32) → [ret] → restorer(CPL3) → [ret] → X(CPL3, ESP=E). 각 화살표에 바뀌는 EIP·ESP·`blocked`. "누가 호출하는가"의 정확한 답: **아무도 call하지 않는다** — 커널은 iret 목적지를 바꿀 뿐이고, 복귀 주소는 커널이 사용자 스택에 넣은 restorer. | 상태도 |
| 27 | SIGKILL 특례 — 있는 곳과 없는 곳 | 있는 곳: `signal.c:52`, `68`(등록 거부), `24`(`ssetmask`가 SIGKILL 비트 제거), `sched.c:24, 117`(`_BLOCKABLE`: 깨우기 판단에서 SIGKILL·SIGSTOP은 마스크 무시). 없는 곳: `ret_from_sys_call`(`system_call.s:110–112`)은 `blocked`를 그대로 쓰고, `do_signal:118`은 사용자가 준 `sa_mask`를 검사 없이 OR → `sigaction`의 `sa_mask`에 SIGKILL 비트를 넣으면 핸들러 실행 동안 SIGKILL이 보류될 수 있다(코드 추론, 시연에서 확인하지 않음). SIGSTOP은 등록·마스크 모두 허용되는 비대칭. | 코드 |
| 28 | 마스크: sgetmask/ssetmask와 blocked | `signal.c:15–26`. `blocked`가 켜진 시그널은 `ret_from_sys_call`이 건너뛰고 pending으로 남는다. 마스크가 바뀌는 지점 전부: `ssetmask`(24), `do_signal`(118, `sa_mask` OR), restorer의 복원(사용자 코드). `SIG_BLOCK/SIG_UNBLOCK/SIG_SETMASK`(`signal.h:41–43`)는 정의만 있고 `sigprocmask` 시스템 콜은 없다. 사용자 예제 한 줄: `int old=ssetmask(1<<(SIGINT-1)); … ssetmask(old);`(libc 래퍼 존재는 9장 심볼 근거). | 코드 |
| 29 | 비교: fork·exec와 시그널 상태 (범위: 필드 4개 × 2) | 표: 필드 / fork 후 자식 / exec 후. `signal`: 0(`fork.c:86`) / 유지(exec.c에 대입 없음). `sigaction[]`: 복사(`fork.c:81`) / `sa_handler`만 NULL(`exec.c:322–323`) — **SIG_IGN도 DFL로 돌아간다**(POSIX는 무시 유지), `sa_mask`/`sa_flags`/`sa_restorer`는 남음. `blocked`: 복사(81) / 유지. `alarm`: 0(`fork.c:87`) / 유지. 확인 방법: `grep -n "signal\|alarm\|blocked" fs/exec.c kernel/fork.c`. | 비교 |
| 30 | alarm 경로: 타이머가 아니라 schedule | `sched.c:338–346` `sys_alarm`: `alarm = jiffies + HZ*seconds`(0이면 취소), 이전 남은 초 `(old-jiffies)/HZ` 반환. `sched.c:111–116`: `schedule()`이 돌 때마다 모든 태스크에 대해 `alarm && alarm < jiffies`면 SIGALRM 비트 + `alarm=0`, 이어 117–119가 INTERRUPTIBLE이면 깨움. 따라서 만료 시각이 아니라 **그 뒤 첫 `schedule()`**에 켜진다. 다른 태스크가 없을 때는 task 0의 `for(;;) pause();`(`main.c:148`)가 `schedule()`을 계속 부른다(추론). `tty_read`도 VTIME에 `alarm`을 빌려 쓴다(`tty_io.c:239–246`, 17회차). | 코드 |
| 31 | 비교: 인터럽트된 시스템 콜 (범위: 시그널과 만나는 잠자는 지점 6곳) | 표: 지점 / 잠자는 방법 / 시그널로 깨나 / 반환. `sys_waitpid`: INTERRUPTIBLE+schedule / 예 / SIGCHLD 외 비트면 `-EINTR`(`exit.c:189–192`). `sys_pause`: INTERRUPTIBLE / 예 / **항상 0**(`sched.c:148`, POSIX의 -1·EINTR과 다름). `tty_read`: `interruptible_sleep_on` / 예 / 읽은 게 없으면 `-EINTR`, 있으면 읽은 바이트(`tty_io.c:284–287`). `tty_write`: 같음 / 예 / 쓴 바이트(298–301, 325). `read_pipe`·`write_pipe`: `sleep_on`(UNINTERRUPTIBLE) / **아니오**(`pipe.c:22, 52`). 공통: `SA_RESTART`가 없어(`signal.h:37–39`) 재시작은 사용자 몫. 주의: `tty_read`는 `current->signal`을 마스크 없이 보므로 blocked인 pending 시그널도 읽기를 끊는다(코드 추론). | 비교 |
| 32 | 예고·참조: SIGPIPE, Ctrl-C, SIGHUP | SIGPIPE: 독자 없는 파이프에 쓰면 `write_pipe`가 **자기 자신**에 비트(`pipe.c:48–50`) → 기본 처분이면 종료(16회차). Ctrl-C: `copy_to_cooked`의 ISIG 분기(`tty_io.c:200–208`) → `tty_intr`(111–120)가 `tty->pgrp` 전체에 비트(17회차 터미널 I/O, 18회차 프로세스 그룹). SIGHUP: 세션 리더 종료 시 `kill_session`(11회차·18회차). 오늘은 "모두 비트 하나를 켤 뿐"까지. | 배경 |
| 33 | 시연 A 계획: kill → do_signal → 사용자 스택 프레임 | `sig1` 실행 후 `kill -2 <pid>`. 중단점 `sys_kill`, `do_signal`. 관찰: 대상 `signal` 비트, `signr`, 프레임 구성 후 `esp`와 `x/7wx esp`, iret 직후 EIP = 핸들러. 명령은 아래 "강사 시연 A". | 시연 |
| 34 | 시연 A 캡처 | GDB 로그(`materials/12-signal/captures/01-kill-signal-bit.png`, `02-do-signal-frame.png`). 23장 스택 그림의 칸과 `x/7wx` 값 1:1 대응. 각주: lab/ QEMU i386 + GDB, 원본 커널 미수정, `sig1`은 수업용 추가 바이너리. | 캡처 |
| 35 | 시연 B: alarm이 SIGALRM이 되는 순간 (계획+캡처) | `sig2` 실행. 중단점 `sys_alarm`, 조건부 `b sched.c:<lab의 114행 해당> if (*p)->pid==<pid>`, `do_signal`. 관찰: `current->alarm`과 `jiffies`, 만료 직후 `(*p)->signal`에 0x2000, 이어 `do_signal`의 `signr`=14. 오른쪽 절반에 GDB 로그 캡처(`03-alarm-schedule.png`): `alarm` = 설정 시 `jiffies`+200, 비트가 켜지는 시점의 `jiffies` 차이 → 30장 "만료 시각이 아니라 다음 schedule()"을 실측으로 확인. | 시연 |
| 36 | 시연 C 계획: -EINTR과 기본 처분 | (1) 수업용 `eintr.c`: SIGALRM 핸들러 등록, `alarm(1)`, 안 죽는 자식을 `waitpid` → 반환 -1, `errno`=4. 중단점 `exit.c` 192행(lab 191행). (2) 대체·보조: 핸들러 없는 경로 `kill -9 <pid>` → `do_signal`에서 `sa_handler==0` → `do_exit` 진입. | 시연 |
| 37 | 시연 C 캡처 | 콘솔 `r=-1 errno=4` + GDB `exit.c:192` 정지 화면(`04-waitpid-eintr.png`), `kill -9` 경로의 `do_exit` 진입(`05-sigkill-do-exit.png`). 31장 표의 해당 행에 "실측" 표시. | 캡처 |
| 38 | 질문의 답: 누가, 어느 스택에서, 언제 | 누가: 커널은 핸들러를 call하지 않는다 — `do_signal`이 iret 프레임의 EIP를 핸들러로 바꾸고(`signal.c:104`) CPU의 `iret`가 그리로 "돌아간다". 어느 스택: 같은 사용자 스택, 7~8워드 아래(`signal.c:105–117`). 언제: 시스템 콜·타이머 인터럽트 후 사용자 모드로 돌아가기 직전, 한 번에 가장 작은 번호 하나(`system_call.s:101–120`). 핸들러의 복귀는 사용자 libc의 restorer가 맡는다. | 정리 |
| 39 | 현대 커널과의 차이 (1장) | 비트맵 32개 → 표준 시그널 + 큐잉되는 실시간 시그널, `siginfo`; restorer + `rt_sigreturn` 시스템 콜로 레지스터 전체 복원; `SA_RESTART`·`-ERESTARTSYS`; `sigaltstack`(별도 시그널 스택); `SIGSTOP/SIGCONT` 실제 정지; `sigprocmask`. 비교 상세는 19회차. | 배경 |
| 40 | 흔한 오해 | (1) "kill은 즉시 죽인다" — 비트만 켠다. (2) "SIG_IGN은 시그널을 막는다" — 비트는 켜졌다가 `do_signal`에서 버려진다; 막는 것은 `blocked`. (3) "핸들러는 커널이 호출하고 커널 스택에서 돈다" — 사용자 모드·사용자 스택, 복귀는 restorer. (4) "SIGKILL은 어떤 경우에도 보류되지 않는다" — 0.11은 `sa_mask` 경로를 막지 않는다. (5) "pause()는 -1/EINTR을 돌려준다" — 0.11은 0. (6) "SIGSTOP은 멈춘다" — 0.11 기본 처분은 종료. | 정리 |
| 41 | 이해 확인 질문 | 아래 4문항. 질문만 먼저, 클릭 후 정답. | 질문 |
| 42 | 정리와 다음 회차 | 정리 3줄(비트 켜기 / 복귀 시 검사 / 프레임 고쳐 쓰기). 13회차 예고: "프로세스 축은 끝났다. 이제 `read()`가 디스크에 실제로 접근하는 때는 언제인가?" — 버퍼 캐시(`fs/buffer.c`)와 블록 장치. | 정리 |

## 강사 시연
공통: `lab/`에서 `make debug` 후 GDB `target remote :1234`, `lab/tools/system` 심볼 로드. 원본 `src/` 미수정. lab 심볼은 `_` 접두 없음(`lab/System.map`에서 `do_signal`, `sys_kill`, `sys_signal`, `sys_sigaction`, `sys_alarm`, `sys_pause`, `schedule`, `tty_intr`, `ret_from_sys_call`(지역 심볼 `t`) 확인). **차이 주의**: lab `exit.c`는 src 105행이 빠져 106행 이후 1줄 당겨지고, `sys_kill`의 `pid==-1`/`pid<-1` 갈래는 중괄호가 추가되어 src와 동작이 다르다(슬라이드 16). lab `nr_system_calls`=74(src 72). 사용자 예제(`sig1`~`sig4`, `eintr`)는 수업용 추가 프로그램으로, 게스트 gcc 빌드를 기본안, 실패 시 호스트 크로스 컴파일 후 이미지 복사, 그래도 안 되면 사전 캡처("기존 기록"). 캡처 경로 `materials/12-signal/captures/`.

**A. kill → do_signal → 사용자 스택 프레임**
- 명령: 게스트에서 `sig1 &`(pid 출력), `kill -2 <pid>`. GDB: `b sys_kill`, `b do_signal`, `c`.
- 관찰: `sys_kill`에서 `p pid`, `p sig` → `finish` → `p/x task[N]->signal`. `do_signal` 진입 `p signr`, `p/x sa->sa_handler`, `p/x sa->sa_flags`, `p/x sa->sa_restorer`, `p/x esp`(프레임 구성 전). `signal.c:118`(lab 줄 확인) 직전에서 `p/x esp`, `x/7wx esp`. 이어 `x/8i <sa_restorer 값>`으로 libc restorer 코드 확인. `finish` 후 `stepi`로 `iret` 통과 → `p/x $eip`(핸들러), `p/x $esp`.
- 기대(코드 추론): `signal`=0x2, `signr`=2, `sa_flags`=0xC0000000(ONESHOT|NOMASK), esp가 28 감소, `x/7wx` = `[restorer, 0x2, eax, ecx, edx, eflags, old_eip]`; `sig1`이 `pause` 중이었으면 `eax`=0(`sys_pause` 반환값). 콘솔에 `got`, `back`.
- 대체: 핸들러 없는 경로 `ls` 등에 `kill -9` → `do_signal`에서 `sa_handler==0` → `do_exit`. 빌드 실패 시 사전 캡처.

**B. alarm → schedule → SIGALRM**
- 명령: `b sys_alarm` → `sig2` 실행 → `p jiffies`, `finish` 후 `p current->alarm`. 이어 `schedule`의 SIGALRM 대입 줄(src `sched.c:114`, lab 줄 확인)에 조건부 중단점, `p jiffies`, `p/x (*p)->signal`. `b do_signal` → `p signr`.
- 기대(코드 추론): `alarm` = 설정 시 `jiffies`+200, 중단 시 `jiffies` ≥ `alarm`+1, `signal`에 0x2000, `signr`=14.
- 대체: 조건부 중단점이 느리면 `watch -l task[N]->signal`(하드웨어 감시점) 사용, 그래도 안 되면 사전 캡처.

**C. -EINTR과 기본 처분**
- 명령: `eintr` 실행(`signal(SIGALRM,h); alarm(1); waitpid(child,&st,0)`). GDB: `b exit.c:<lab의 src192 해당 행>`.
- 관찰: 중단 시 `p/x current->signal`(SIGCHLD 외 비트), 이후 콘솔 `r=-1 errno=4`. 보조로 `kill -9 <pid>` → `b do_signal` → `p sa->sa_handler`(0) → `step`으로 `do_exit` 진입.
- 기대(코드 추론): 중단 시 SIGALRM 비트(0x2000)가 남아 있음 → `-EINTR`; 핸들러 실행 후 사용자 쪽 반환 -1, `errno`=4.
- 대체: 사전 캡처. `kill -9` 경로는 컴파일러 없이 가능하므로 이것을 최소 시연으로 유지.

## 이해 확인 질문과 정답
1. **Q.** `kill(pid, SIGINT)`가 반환된 직후, 대상 프로세스는 이미 핸들러를 실행했는가?
   **A.** 아니다. `send_sig`는 `p->signal` 비트만 켠다(`exit.c:40`). 대상이 INTERRUPTIBLE이면 다음 `schedule()`이 깨우고(`sched.c:117–119`), 그 대상이 시스템 콜·타이머에서 사용자 모드로 돌아갈 때 `ret_from_sys_call`(`system_call.s:109–119`)이 `do_signal`을 부른다.
2. **Q.** `signal(SIGINT,h)`로 등록한 핸들러 `h`가 실행되는 순간의 ESP는 시스템 콜 직전 사용자 ESP보다 몇 바이트 아래이며, `[esp]`와 `[esp+4]`에는 무엇이 있는가?
   **A.** `sys_signal`이 `SA_NOMASK`를 고정하므로(`signal.c:56`) `longs`=7(`signal.c:105`) → 28바이트 아래. iret 직후 `[esp]`=`sa_restorer`(핸들러의 복귀 주소), `[esp+4]`=`signr`=2(핸들러의 인자)(`signal.c:109–110`).
3. **Q.** `signal(SIGKILL, h)`의 반환값과 그 뒤 `errno`는? 그리고 SIGKILL은 0.11에서 절대 보류되지 않는가?
   **A.** 커널이 `-1`을 반환(`signal.c:52–53`)하고 libc 규칙상 `errno = -(-1) = 1`(EPERM). `ssetmask`는 SIGKILL 비트를 지우지만(`signal.c:24`), `do_signal`의 `blocked |= sa_mask`(`signal.c:118`)는 검사하지 않고 `ret_from_sys_call`은 `blocked`를 그대로 쓰므로(`system_call.s:110–112`), 다른 시그널을 `sigaction`으로 등록할 때 `sa_mask`에 SIGKILL을 넣으면 그 핸들러 실행 동안 보류될 수 있다(코드 추론).
4. **Q.** 부모가 `waitpid`로 자는 동안 SIGALRM 핸들러가 실행되었다. `waitpid`는 무엇을 반환하고 자식은 거둬졌는가?
   **A.** `schedule()`이 SIGALRM 비트로 깨우고, `exit.c:189`에서 SIGCHLD만 지운 뒤 다른 비트가 남아 있으므로 `-EINTR`(192) — 사용자에게는 -1, `errno`=4. ZOMBIE를 찾기 전에 반환했으므로 거두지 않았다. 핸들러는 그 반환 직후 `ret_from_sys_call`에서 실행되며, 프레임의 `eax` 슬롯(-4)이 restorer를 거쳐 그대로 `_syscall3`의 `__res`가 된다. 재시작은 사용자 코드 몫(0.11에 `SA_RESTART` 없음).

## 처음 등장하는 용어
- **pending 시그널**: `task_struct.signal`에 켜진 비트. 아직 처리 전.
- **처분(disposition)**: `sa_handler`가 `SIG_DFL`(0)/`SIG_IGN`(1)/함수 주소 중 무엇인가.
- **blocked / 시그널 마스크**: `task_struct.blocked`; 켜진 비트의 시그널은 `ret_from_sys_call`이 건너뛰고 pending으로 남는다.
- **`sa_restorer`**: 핸들러가 `ret`할 때 돌아갈 사용자 코드. 레지스터·마스크를 복원하고 원래 EIP로 간다.
- **`SA_ONESHOT` / `SA_NOMASK`**: 한 번 쓰면 기본 처분으로 되돌림 / 핸들러 동안 마스크를 저장·적용하지 않음(프레임 7워드).
- **인터럽트된 시스템 콜(`-EINTR`)**: 잠든 시스템 콜이 시그널 때문에 일을 끝내지 못하고 돌아오는 것.
- **alarm**: `task_struct.alarm`에 저장된 만료 `jiffies`. `schedule()`이 비교해 SIGALRM을 켠다.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "핸들러를 커널이 호출한다"고 말하지 않는다. iret 목적지를 바꾸는 것이고, 실행은 사용자 모드·사용자 스택에서, 복귀는 restorer가 한다.
- 0.11의 `SIG_DFL`은 "SIGCHLD면 무시, 나머지는 종료" 하나뿐이다. 현대 Term/Core/Stop/Ign 분류를 0.11에 투영하지 않는다. SIGSTOP/SIGTSTP로 "정지"를 시연하지 않는다(`TASK_STOPPED` 대입 코드 없음).
- `sigprocmask`, `sigsuspend`, `sigpending`, `SA_RESTART`, `sigaltstack`, 실시간 시그널이 0.11에 있는 것처럼 쓰지 않는다(헤더 선언만 있거나 아예 없음).
- `sys_kill`의 `pid==-1`/`pid<-1`은 src와 lab의 동작이 다르다. "kill(-pgrp, sig)가 그룹 전체에 간다"를 src 기준 사실로 말하지 않는다. 슬라이드 16의 dangling else 해석은 C 문법에 따른 코드 추론으로 표시한다.
- 게스트 libc의 restorer·`signal()` 래퍼 구현은 심볼 이름만 확인했다. 내부 동작은 시연 A의 `x/8i`로 확인하기 전까지 "추정"으로 표시한다.
- Ctrl-C·`tty_intr`·제어 터미널은 17·18회차 참조로만, SIGPIPE의 파이프 쪽 상세는 16회차.
- `do_exit(1<<(signr-1))`의 종료 상태 해석은 11회차 25장을 가리키기만 하고 다시 풀지 않는다.
- 시그널 비트값(0x2, 0x2000 등)과 프레임 내용은 코드 추론이고, GDB/콘솔 캡처는 실제 관찰임을 각주로 구분한다. lab/ 줄 번호와 src/ 줄 번호를 섞지 않는다.

---

# 13. 버퍼 캐시와 블록 장치

## 핵심 질문
read()가 디스크에 실제로 접근하는 때는 언제인가?

## 학습 목표 (3~5개)
1. 파일 시스템이 디스크를 직접 읽지 않고 항상 `bread()` → `getblk()`를 거쳐 **버퍼 캐시**를 통과하며, 실제 디스크 접근은 `b_uptodate==0`일 때만 `ll_rw_block()`으로 일어남을 코드로 보일 수 있다.
2. `struct buffer_head`의 네 플래그 `b_uptodate`/`b_dirt`/`b_lock`/`b_count`가 각각 누구에 의해 언제 바뀌는지 상태 변화도로 설명할 수 있다.
3. 요청(`struct request`)이 `make_request` → `add_request`에서 어떻게 큐에 들어가고(`IN_ORDER` 엘리베이터), `do_hd_request`가 어떻게 컨트롤러에 명령을 내리며, `hd_interrupt` → `read_intr`가 어떻게 데이터를 옮기고 `end_request`로 버퍼를 깨우는지 호출 순서로 추적할 수 있다.
4. 동기화 지점(`wait_on_buffer`, `lock_buffer`, `sleep_on`/`wake_up`)이 "인터럽트는 데이터만 바꾸고 플래그는 호출자가 바꾼다"는 원칙(`buffer.c:7–13`)으로 어떻게 배치되었는지 말할 수 있다.
5. 읽기 요청 종류(READ/READA/WRITE/WRITEA)와 큐 삽입 정책의 선택지를 범위 안에서 빠짐없이 비교할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/fs.h` | 26–29 | `READ`/`WRITE`/`READA`/`WRITEA` |
| `include/linux/fs.h` | 33–34, 47–49 | `MAJOR`/`MINOR`, `NR_HASH` 307, `NR_BUFFERS`, `BLOCK_SIZE` 1024 |
| `include/linux/fs.h` | 68–81 | `struct buffer_head` |
| `fs/buffer.c` | 7–13 | 설계 원칙 주석 |
| `fs/buffer.c` | 30–34 | `start_buffer`, `hash_table`, `free_list`, `buffer_wait`, `NR_BUFFERS` |
| `fs/buffer.c` | 36–42 | `wait_on_buffer()` |
| `fs/buffer.c` | 44–82 | `sys_sync()`, `sync_dev()` |
| `fs/buffer.c` | 128–129 | `_hashfn`/`hash` 매크로 |
| `fs/buffer.c` | 131–174 | `remove_from_queues`, `insert_into_queues`, `find_buffer` |
| `fs/buffer.c` | 183–196 | `get_hash_table()` |
| `fs/buffer.c` | 205–251 | `BADNESS`, `getblk()` |
| `fs/buffer.c` | 253–261 | `brelse()` |
| `fs/buffer.c` | 267–281 | `bread()` |
| `fs/buffer.c` | 296–346 | `bread_page()`, `breada()` (참조) |
| `fs/buffer.c` | 348–381 | `buffer_init()` |
| `kernel/blk_drv/blk.h` | 15, 23–33 | `NR_REQUEST` 32, `struct request` |
| `kernel/blk_drv/blk.h` | 40–48 | `IN_ORDER`, `struct blk_dev_struct` |
| `kernel/blk_drv/blk.h` | 78–98 | 하드디스크용 `DEVICE_*` 매크로, `CURRENT`, `do_hd` 선언 |
| `kernel/blk_drv/blk.h` | 109–136 | `end_request()`, `INIT_REQUEST` |
| `kernel/blk_drv/ll_rw_blk.c` | 21–40 | `request[]`, `wait_for_request`, `blk_dev[]` |
| `kernel/blk_drv/ll_rw_blk.c` | 42–57 | `lock_buffer`/`unlock_buffer` |
| `kernel/blk_drv/ll_rw_blk.c` | 64–86 | `add_request()` |
| `kernel/blk_drv/ll_rw_blk.c` | 88–143 | `make_request()` |
| `kernel/blk_drv/ll_rw_blk.c` | 145–165 | `ll_rw_block()`, `blk_dev_init()` |
| `kernel/blk_drv/hd.c` | 25, 34–35, 56–65 | `MAJOR_NR` 3, `MAX_ERRORS`, `hd[]` 파티션 표, `port_read`/`port_write` |
| `kernel/blk_drv/hd.c` | 71–160 | `sys_setup()` — 파티션 표를 `bread(0x300+drive*5, 0)`로 읽음 (135–153) |
| `kernel/blk_drv/hd.c` | 180–200 | `hd_out()` — `do_hd = intr_addr` 후 포트에 명령 |
| `kernel/blk_drv/hd.c` | 242–292 | `bad_rw_intr`, `read_intr`, `write_intr`, `recal_intr` |
| `kernel/blk_drv/hd.c` | 294–341 | `do_hd_request()` |
| `kernel/blk_drv/hd.c` | 343–349 | `hd_init()` — IDT 0x2E, PIC 마스크 해제 |
| `kernel/system_call.s` | 221–250 | `hd_interrupt` — EOI, `xchgl _do_hd`, `call *%edx` |
| `kernel/sched.c` | 151–165, 188–194 | `sleep_on()`, `wake_up()` |
| `init/main.c` | 126–137 | `blk_dev_init` → `buffer_init` → `hd_init` → `sti` 순서 |
| `boot/bootsect.s` | 43 | `ROOT_DEV = 0x306` |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 (buffer_head 한 개)**: 상태를 (`b_uptodate`, `b_dirt`, `b_lock`, `b_count`) 4-튜플로 본다. 주요 상태: `free`(0,0,0,0, `b_dev=0`) → `claimed`(0,0,0,1; `getblk` 243–249) → `reading`(0,0,1,1; `make_request:105`) → `uptodate`(1,0,0,1; `end_request:113–114`) → `dirty`(1,1,0,n; `file_write` 등이 `b_dirt=1`) → `writing`(1,0,1,n; `add_request:71`이 `b_dirt=0`, `lock_buffer`) → `released`(1,0,0,0; `brelse:258`) → 재사용 시 `getblk`가 `BADNESS` 최소 버퍼 선택. 전환 원인·변경 데이터·유지 조건을 각 화살표에 적는다.
- **상태 변화도 (request 한 개)**: `dev=-1`(빈 슬롯) → 채워짐(`make_request:133–141`) → 큐 삽입/즉시 실행(`add_request`) → `CURRENT`(컨트롤러 명령 발행) → 섹터별 인터럽트로 `nr_sectors` 감소 → `end_request`가 `dev=-1`, `CURRENT=next`.
- **모드·선택지 비교 1 (범위: `ll_rw_block`의 `rw` 값 전부)**: `READ`/`WRITE`/`READA`/`WRITEA`(`fs.h:26–29`). 잠긴 버퍼 처리, 큐 부족 시 동작, 호출처.
- **모드·선택지 비교 2 (범위: `add_request`가 새 요청을 넣을 수 있는 자리 전부)**: (a) 큐 비어 있음 → 즉시 `request_fn` 호출, (b) `IN_ORDER` 조건을 만족하는 중간 자리, (c) 꼬리. `IN_ORDER`의 세 비교 키(cmd, dev, sector)와 READ 우선 규칙.
- **모드·선택지 비교 3 (범위: `make_request`가 요청 슬롯을 찾는 시작점)**: READ는 `request+NR_REQUEST`(32개 전부), WRITE는 `request+21`(앞 2/3)만.
- 혼합 금지: 버퍼 상태(플래그)와 요청 큐 정책을 한 슬라이드에 섞지 않는다.

## 120분 운영안
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–02 | 4 | 핵심 질문과 지도 |
| 03–08 | 16 | 배경: 왜 캐시인가, 블록·섹터·장치 번호, 메모리 배치, `buffer_head` 필드, `buffer_init` |
| 09–16 | 24 | `bread`/`getblk`/`brelse` 코드, 해시·free list 그림, 플래그 상태 변화도, 동기화 원칙 |
| 17–18 | 8 | 시연 A (bread 두 번: 첫 번째는 디스크, 두 번째는 캐시 적중) |
| 19–27 | 24 | 요청 큐: `ll_rw_block`→`make_request`→`add_request`, `IN_ORDER` 비교, `do_hd_request`, `hd_interrupt`→`read_intr`→`end_request` |
| 28–31 | 14 | 시연 B (`do_hd_request` → 인터럽트 → `b_uptodate` 0→1), 시연 C (쓰기 경로와 `sync`) |
| 32–36 | 14 | 질문의 답, 전체 그림, 현대 커널 비교, 흔한 오해 |
| 37–38 | 6 | 이해 확인과 정리 |
| 예비 | 10 | 질의응답, 시연 재시도 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 13. 버퍼 캐시와 블록 장치 | 제목과 핵심 질문. 부제: "read() 한 번에 디스크는 몇 번 도는가 — 0번, 1번, 그 이상?" | 제목 |
| 02 | 20회차 지도 — 13회차 위치 | 20회차 표. 05~12의 프로세스 축이 끝나고 13(버퍼)·14(파일 시스템)·15(fd)·16(파이프)·17(tty)의 I/O 축이 시작됨. 14회차의 `namei`가 오늘 `bread`를 부른다는 화살표. | 지도 |
| 03 | 디스크와 메모리의 속도 차이 | 배경: 1991년 IDE 디스크 탐색 ms 단위 vs 메모리 ns 단위. 같은 블록을 읽는 요청은 매우 흔함(디렉터리, inode 블록, 비트맵). 그래서 "읽은 적 있으면 메모리에서 준다"는 캐시. | 배경 |
| 04 | 단위 정리: 섹터, 블록, 장치 번호 | 섹터 512B(하드웨어), 블록 1024B = 2섹터(`fs.h:49`, `make_request:136–137`의 `<<1`과 `nr_sectors=2`). 장치 번호 `MAJOR`/`MINOR`(`fs.h:33–34`), 하드디스크 major 3(`hd.c:25`), 루트 `0x306`(`bootsect.s:43`) = 2번째 드라이브 1번 파티션. | 배경 |
| 05 | 메모리 지도에서 버퍼 영역 | 3회차 지도 재사용: 커널 `end` ~ `buffer_memory_end`(`init/main.c:117–122`) 사이. `buffer_init(buffer.c:348–381)`: 헤더는 `end`에서 위로, 데이터 블록은 끝에서 아래로, 640K~1M 구멍 건너뜀(`372–373`). 결과 `NR_BUFFERS`. 부팅 캡처의 "N buffers = M bytes buffer space" 줄과 연결. | 코드 |
| 06 | struct buffer_head | `fs.h:68–81` 전체. `b_data`(1024B 포인터), `b_blocknr`, `b_dev`, 플래그 4개, `b_wait`(잠든 태스크), 해시 체인 `b_prev/b_next`, free list `b_prev_free/b_next_free`. 그림: 헤더 하나와 그 데이터 블록. | 코드 |
| 07 | 네 플래그의 뜻 | 표. `b_uptodate`: 데이터가 디스크 내용과 같은가. `b_dirt`: 메모리가 디스크보다 새로운가. `b_lock`: I/O 진행 중이라 손대면 안 되는가. `b_count`: 지금 쓰는 사람 수. 각각 "누가 1로, 누가 0으로"를 다음 슬라이드들에서 채운다. | 배경 |
| 08 | 두 개의 자료구조: 해시 테이블과 free list | `buffer.c:128–129` `hash(dev,block) = hash_table[(dev^block)%307]`. `buffer.c:131–164` 제거/삽입: 해시 체인은 "찾기", free list는 "재사용 순서"(LRU 비슷: 삽입은 항상 꼬리). 그림: 307개 버킷과 원형 free list에 같은 헤더가 두 번 연결됨. | 코드 |
| 09 | 코드: bread | `buffer.c:267–281`. `getblk`로 헤더 확보 → `b_uptodate`면 즉시 반환(디스크 0번) → 아니면 `ll_rw_block(READ,bh)` + `wait_on_buffer` → 다시 `b_uptodate` 검사 → 실패면 `brelse` 후 NULL. 핵심 질문에 대한 첫 답: "`b_uptodate`가 0일 때만". | 코드 |
| 10 | 코드: getblk 전반부 (찾기와 고르기) | `buffer.c:205–227`. `get_hash_table`(183–196: 찾고 `b_count++` 후 `wait_on_buffer`, 깨어난 뒤 재확인) → 없으면 free list 순회에서 `b_count==0` 중 `BADNESS = dirt*2 + lock` 최소 선택, 0이면 즉시 중단 → 하나도 없으면 `sleep_on(&buffer_wait)`. | 코드 |
| 11 | 코드: getblk 후반부 (확정) | `buffer.c:228–251`. `wait_on_buffer` → `b_count` 재검사 → `b_dirt`면 `sync_dev` 후 재검사 → 자는 동안 누가 같은 블록을 넣었는지 `find_buffer` 재확인 → `b_count=1, b_dirt=0, b_uptodate=0` → 해시 체인 옮김. "goto repeat가 네 번"인 이유 = 잠들 때마다 세상이 바뀐다. | 코드 |
| 12 | 코드: brelse와 wait_on_buffer | `buffer.c:253–261`: `wait_on_buffer` 후 `b_count--`, 0 미만이면 panic, `wake_up(&buffer_wait)`. `buffer.c:36–42`: `cli` → `while(b_lock) sleep_on(&b_wait)` → `sti`. `sleep_on`(`sched.c:151–165`)이 `*p`를 체인으로 쓰는 방식 6회차 복습. | 코드 |
| 13 | 상태 변화도: buffer_head 플래그 | 4-튜플 상태도. free(0,0,0,0) —getblk 243–245→ claimed(0,0,0,1) —make_request 105 lock_buffer→ reading(0,0,1,1) —end_request 113–114→ uptodate(1,0,0,1) —brelse→ cached(1,0,0,0) —getblk 적중→ (1,0,0,1) —쓰기 `b_dirt=1`→ dirty(1,1,0,n) —add_request 71 + lock→ writing(1,0,1,n) —end_request→ (1,0,0,n). 각 전환에 원인 함수와 바뀌는 필드, 유지 조건(`b_count>0`이면 재사용 대상 아님; `b_lock`이면 플래그 변경 금지). | 상태도 |
| 14 | 동기화 원칙: 인터럽트는 데이터만 | `buffer.c:7–13` 주석 인용. 인터럽트 핸들러(`read_intr`)는 `port_read`로 `b_data`만 채우고, 플래그는 `end_request`(인터럽트 문맥이지만 블록 계층의 코드) 한 곳에서만. `wait_on_buffer`의 `cli/sti`가 필요한 이유: `b_lock` 검사와 `sleep_on` 사이에 인터럽트가 `unlock`하면 영원히 잠듦. | 배경 |
| 15 | sync: 더러운 버퍼는 언제 디스크로 가는가 | `buffer.c:44–57` `sys_sync`(inode 먼저, 전체 버퍼 순회), `59–82` `sync_dev`(장치 하나, 두 번 순회). 호출처: `getblk:232`(더러운 버퍼 재사용 전), `iput`(14회차), `sys_umount`. 0.11에는 주기적 flush 데몬이 없다 — 명시. | 코드 |
| 16 | bread_page와 breada (참조) | `buffer.c:296–315` 4블록 동시 요청 후 대기(10회차 `do_no_page`가 사용), `322–346` 미리읽기. `breada:336`의 `ll_rw_block(READA,bh)`가 `tmp`가 아닌 `bh`를 넘기는 원본 그대로의 코드를 보여주고 "원본의 오타로 보이며 lab에서는 수정하지 않았다"고 각주. | 코드 |
| 17 | 시연 A 계획: 같은 블록 두 번 읽기 | 중단점 `bread`, `ll_rw_block`. 셸에서 `cat /etc/rc`를 두 번. 관찰: 첫 번째 `bread`에서 `p bh->b_uptodate`=0 → `ll_rw_block` 진입. 두 번째는 `getblk` 반환 직후 `b_uptodate`=1 → `ll_rw_block` 미진입, `b_count` 값. | 시연 |
| 18 | 시연 A 캡처 | GDB 로그 두 묶음(첫 실행/두 번째 실행)과 `info breakpoints`의 hit count 차이. 각주: lab/ QEMU i386 + GDB, 원본 미수정, 부팅 직후 상태(캐시 비어 있음)에서 시작. | 캡처 |
| 19 | 블록 계층의 자료구조 | `blk.h:23–33` `struct request`(dev=-1이면 빈 슬롯, sector, nr_sectors, buffer, waiting, bh, next), `blk.h:45–48` `blk_dev_struct`(request_fn, current_request), `ll_rw_blk.c:21–40` `request[32]`와 `blk_dev[7]` 초기값. `hd_init:345`가 `request_fn=do_hd_request` 등록. 그림: `blk_dev[3].current_request` → 연결 리스트. | 코드 |
| 20 | 코드: ll_rw_block과 make_request 전반부 | `ll_rw_blk.c:145–155` major 검사. `88–109`: READA/WRITEA는 잠겨 있으면 포기, `lock_buffer`, 이미 `b_uptodate`(READ)거나 `!b_dirt`(WRITE)면 unlock 후 리턴 — 두 번째 "디스크에 안 가는 지점". | 코드 |
| 21 | 코드: make_request 후반부 (슬롯 찾기) | `ll_rw_blk.c:110–143`. READ는 32개 전체, WRITE는 앞 21개에서 역순으로 `dev<0` 탐색. 없으면 READA/WRITEA는 포기, 아니면 `sleep_on(&wait_for_request)`. 슬롯 채움: `sector = b_blocknr<<1`, `nr_sectors=2`, `buffer=b_data`, `bh=bh`. | 코드 |
| 22 | 비교: ll_rw_block의 rw 값 (범위: 4종 전부) | 표. `READ`(0)/`WRITE`(1)/`READA`(2)/`WRITEA`(3) (`fs.h:26–29`). 잠긴 버퍼: READ/WRITE 대기, READA/WRITEA 포기(`96–97`). 슬롯 없음: 대기 vs 포기(`125–128`). 슬롯 범위: READ 32개, WRITE 21개(`115–118`). 호출처: `bread`/`sync`/`breada`. WRITEA는 0.11에서 호출처 없음을 명시. | 비교 |
| 23 | 코드: add_request | `ll_rw_blk.c:64–86`. `cli`; `req->bh->b_dirt=0`(큐에 들어가는 순간 "더러움"을 버림 — 이후 쓰기는 새 dirt); 큐 비면 `current_request=req; sti; request_fn()`; 아니면 `IN_ORDER` 조건을 만족하는 자리까지 전진 후 삽입. | 코드 |
| 24 | 비교: 큐 삽입 정책 (범위: add_request의 삽입 위치 3가지) | (a) 빈 큐 → 즉시 실행(`72–77`). (b) `tmp` 뒤에 삽입: `(IN_ORDER(tmp,req) \|\| !IN_ORDER(tmp,tmp->next)) && IN_ORDER(req,tmp->next)`(`78–82`) — 한 방향으로 오르다 꺾이는 지점을 허용하는 단방향 엘리베이터. (c) 꼬리(`for` 종료). `IN_ORDER`(`blk.h:40–43`) 키: cmd(READ<WRITE 우선), dev, sector. 단 삽입 지점 탐색은 `tmp->next`가 있는 동안이라 첫 요소(`CURRENT`) 앞에는 절대 넣지 않음. | 비교 |
| 25 | 코드: do_hd_request | `hd.c:294–341`. `INIT_REQUEST`(`blk.h:127–136`: 큐 비면 return, 잠금 검사) → `MINOR`로 파티션 → `hd[dev].start_sect` 더함 → `divl` 두 번으로 sec/head/cyl → reset/recalibrate 처리 → WRITE면 `hd_out(…, WIN_WRITE, &write_intr)` + DRQ 폴링 + 첫 섹터 `port_write`; READ면 `hd_out(…, WIN_READ, &read_intr)`만 하고 **리턴**. "리턴한다"가 핵심: CPU는 다른 일을 하러 간다. | 코드 |
| 26 | 코드: hd_out과 hd_interrupt | `hd.c:180–200`: `do_hd = intr_addr` 후 포트 7개에 outb, 마지막 `outb(cmd, ++port)`. `system_call.s:221–250`: 레지스터 저장, EOI(0xA0, 0x20), `xchgl _do_hd,%edx`로 핸들러를 꺼내면서 NULL로, 없으면 `unexpected_hd_interrupt`, `call *%edx`. `hd_init:346`의 IDT 0x2E = IRQ14. | 코드 |
| 27 | 코드: read_intr와 end_request | `hd.c:250–267`: `win_result` 오류면 `bad_rw_intr`; `port_read(HD_DATA, CURRENT->buffer, 256)`(256워드=512B), `buffer+=512`, `sector++`, `nr_sectors` 남으면 `do_hd=&read_intr`로 재무장 후 리턴; 0이면 `end_request(1)` + `do_hd_request()`(다음 요청 시작). `blk.h:109–125` `end_request`: `b_uptodate=uptodate`, `unlock_buffer`(→`wake_up(&b_wait)`), `wake_up(&waiting)`, `wake_up(&wait_for_request)`, `dev=-1`, `CURRENT=next`. | 코드 |
| 28 | 호출 순서도: bread 한 번의 전체 경로 | 왼쪽 열(프로세스 문맥): `bread` → `getblk` → `ll_rw_block` → `make_request`(lock) → `add_request` → `do_hd_request` → `hd_out` → 리턴 → `wait_on_buffer` → `sleep_on` → `schedule`. 오른쪽 열(인터럽트 문맥, 2회): `hd_interrupt` → `read_intr` → `port_read` …(2번째) → `end_request` → `wake_up`. 다시 왼쪽: 깨어남 → `b_uptodate` 확인 → 반환. 상태 변화도(13)와 다른 "순서도"임을 명시. | 배경 |
| 29 | 시연 B 계획: 인터럽트 후 b_uptodate 반전 | 중단점 `do_hd_request`, `read_intr`, `end_request`(inline이므로 `hd.c:265` 줄 번호로), 그리고 `bread` 복귀 지점(`buffer.c:277`). 관찰: `do_hd_request`에서 `p *CURRENT`(sector, nr_sectors=2, `bh->b_lock`=1, `bh->b_uptodate`=0), `read_intr` 두 번 hit(`p CURRENT->nr_sectors` 2→1→0), `end_request` 직후 `p CURRENT->bh->b_uptodate`=1, `b_lock`=0, `buffer.c:277`에서 `p bh->b_uptodate`=1. | 시연 |
| 30 | 시연 B 캡처 | GDB 로그: `info registers eip`가 인터럽트 문맥(`read_intr`)에 있을 때 `p current->pid`가 "우연히 실행 중이던" 태스크(종종 task 0)임을 보여 "인터럽트는 누구의 문맥도 아니다"를 실제 관찰로. `b_uptodate` 0→1 전후. 각주: lab/ QEMU, `-drive if=ide`, 원본 미수정; 인터럽트 중단점은 타이밍에 따라 `write_intr`가 먼저 걸릴 수 있어 조건부 중단 사용. | 캡처 |
| 31 | 시연 C 계획·캡처: 쓰기와 sync | 셸에서 `echo x > /tmp/f`(14회차 `file_write`가 `b_dirt=1`). 중단점 `sys_sync`, `add_request`. 관찰: `sync` 전 `b_dirt=1`, `add_request:71`에서 0으로, 이어 `write_intr`. 시간 부족 시 사전 캡처로 대체하고 "0.11은 `sync`를 부르지 않으면 더러운 버퍼가 디스크로 가지 않는다(재사용 시 제외)"만 강조. | 시연 |
| 32 | 질문의 답: read()가 디스크에 접근하는 때 | 세 관문을 모두 통과할 때만: (1) `getblk`가 해시에서 못 찾거나 찾았어도 `b_uptodate==0`(`bread:273`), (2) `make_request`의 `rw==READ && b_uptodate` 재검사(`106`), (3) 요청 슬롯이 있을 때 — 그제야 `do_hd_request`가 포트에 명령. 그 외에는 모두 메모리 복사. 그리고 "접근한다"의 실제 뜻은 "명령을 내리고 잠든다; 데이터는 인터럽트가 가져온다". | 정리 |
| 33 | 전체 그림: 계층과 경계 | 3층 그림: 파일 시스템(14회차: `bread`를 부름) / 버퍼 캐시(`buffer.c`: 블록 단위, 장치 무관) / 블록 장치 드라이버(`ll_rw_blk.c` + `hd.c`: 섹터·포트). 경계를 넘는 호출은 `ll_rw_block` 하나, 돌아오는 통로는 `end_request`의 `wake_up` 하나. | 배경 |
| 34 | 현대 커널과의 차이 (짧게) | 1024B 고정 버퍼 → 페이지 캐시 + bio; 32개 request 배열 → 블록 멀티큐; 단방향 엘리베이터 → mq-deadline/BFQ; `sync` 수동 → writeback 스레드와 dirty ratio; PIO `insw` → DMA. 19회차에서 다시. | 배경 |
| 35 | 흔한 오해 | (1) "`bread`가 디스크를 읽는다" — 보통은 안 읽는다. (2) "`read_intr`가 프로세스를 깨운다" — `end_request`의 `wake_up`이 `state=0`으로 바꿀 뿐, 실행은 다음 `schedule`. (3) "`b_dirt=1`이면 곧 디스크에 써진다" — `sync`나 재사용 전까지 메모리에만. (4) "요청 큐는 FIFO" — `IN_ORDER` 엘리베이터이고 READ가 WRITE보다 앞선다. | 배경 |
| 36 | 수치 참고 (코드 추론) | `NR_HASH` 307, `NR_REQUEST` 32(쓰기는 21), 블록 1024B, 섹터 2개/블록, `MAX_ERRORS` 7, 부팅 캡처의 실제 `NR_BUFFERS`. "추론"과 "캡처"를 열로 분리. | 코드 |
| 37 | 이해 확인 (정답 포함) | 아래 4문항. | 질문 |
| 38 | 정리와 다음 회차 | 오늘 함수 6개(`bread`, `getblk`, `brelse`, `ll_rw_block`, `do_hd_request`, `read_intr`)와 플래그 4개를 한 장에. 다음 14회차: "/etc/rc라는 문자열이 어떻게 디스크 블록이 되는가?" — 오늘의 `bread(dev, block)`에서 `block`이 어디서 오는지. | 정리 |

## 강사 시연
**A. 같은 블록 두 번 읽기 — 캐시 적중**
- 환경: `lab/` QEMU i386 + GDB, 원본 미수정. 부팅 직후(캐시가 거의 비어 있음)에서 시작.
- 명령: `b bread`, `b ll_rw_block`, `c`. 게스트 셸 `cat /etc/rc`. 한 번 더 `cat /etc/rc`.
- 관찰: 첫 실행 — `bread` 진입 `p dev`, `p block`; `finish`를 쓰지 말고 `n`으로 `buffer.c:273`까지 가서 `p bh->b_uptodate`=0, `c`하면 `ll_rw_block` hit. 두 번째 실행 — 같은 `block`에서 `p bh->b_uptodate`=1, `p bh->b_count`, `ll_rw_block` hit 없음(`info breakpoints` hit count 비교).
- 기대 출력: 첫 번째 `$ = 0 '\000'` 후 `ll_rw_block` 중단, 두 번째 `$ = 1 '\001'` 후 바로 다음 `bread`.
- 대체: 사전 캡처 로그 2개(첫 실행/두 번째). `cat`이 inode·디렉터리 블록도 읽어 `bread` hit가 여러 번임을 미리 말함.

**B. do_hd_request → hd_interrupt → b_uptodate 0→1**
- 명령: `b do_hd_request`, `b read_intr`, `b hd.c:265`(`end_request(1)` 직전), `b buffer.c:277`. 게스트에서 아직 읽지 않은 파일 `cat /usr/...`(또는 부팅 직후 첫 `ls /`).
- 관찰: `do_hd_request`에서 `p *CURRENT`, `p *CURRENT->bh`(`b_lock=1`, `b_uptodate=0`); `p current->pid`(요청한 프로세스). `read_intr` 1회차 `p CURRENT->nr_sectors`=2, 2회차 =1, `p current->pid`(인터럽트 시점에 실행 중이던 태스크 — 요청자와 다를 수 있음). `hd.c:265`에서 `n` 후 `p CURRENT->bh->b_uptodate`... 주의: `end_request` 안에서 `CURRENT`가 `next`로 바뀌므로 그 전에 `set $bh = CURRENT->bh` 해 두고 `p $bh->b_uptodate`, `p $bh->b_lock`. `buffer.c:277`에서 `p bh->b_uptodate`=1.
- 기대 출력: `b_uptodate` 0 → 1, `b_lock` 1 → 0, `nr_sectors` 2 → 1 → 0.
- 대체: 인터럽트 중단점이 QEMU IDE 타이밍으로 불안정하면 `read_intr`에 `if CURRENT->nr_sectors==1` 조건을 달거나 사전 캡처 사용.

**C. 쓰기 경로와 sync (시간 여유 시)**
- 명령: `b add_request`, `b write_intr`. 게스트 `echo x > /tmp/f; sync`.
- 관찰: `add_request` 진입 `p req->bh->b_dirt`=1, 한 줄 뒤 0; `p req->cmd`=1; `write_intr` hit.
- 대체: 사전 캡처.

## 이해 확인 질문과 정답
1. **Q.** `bread(dev, b)`가 디스크 명령을 내리지 않고 돌아오는 두 지점의 조건은?
   **A.** (1) `getblk`가 돌려준 버퍼의 `b_uptodate`가 1(`buffer.c:273–274`). (2) 그 사이에 다른 프로세스가 읽기를 끝내 `make_request`의 재검사 `rw==READ && bh->b_uptodate`(`ll_rw_blk.c:106–109`)에 걸림.
2. **Q.** `do_hd_request()`는 READ 명령을 내린 뒤 무엇을 하는가? 데이터는 누가 메모리에 넣는가?
   **A.** `hd_out`으로 포트에 명령만 쓰고 **리턴**한다(`hd.c:337–338`). 데이터는 IRQ14 → `hd_interrupt`(`system_call.s:221–250`) → `read_intr`(`hd.c:250–267`)의 `port_read`가 섹터마다 512B씩 `CURRENT->buffer`로 옮긴다.
3. **Q.** `b_dirt`는 누가 1로 만들고 누가 0으로 만드는가?
   **A.** 1: 버퍼를 고친 파일 시스템 코드(예: `file_write`, `new_block`, `write_inode`; 14회차). 0: `add_request`가 쓰기 요청을 큐에 넣는 순간(`ll_rw_blk.c:70–71`), `getblk`가 새로 할당할 때(`buffer.c:244`), `invalidate_buffers`(`95`).
4. **Q.** 큐에 WRITE 요청이 가득 찰 수 있는가?
   **A.** 아니다. WRITE는 `request[0..20]`(앞 2/3)만 탐색하고(`ll_rw_blk.c:115–118`), 나머지 11개는 READ 전용이다. 또 `IN_ORDER`에서 `cmd` 비교로 READ가 WRITE보다 앞에 삽입된다(`blk.h:40–43`).

## 처음 등장하는 용어
- **버퍼 캐시(buffer cache)**: 디스크 블록의 메모리 복사본과 그 메타데이터(`buffer_head`) 집합.
- **블록 / 섹터**: 1024B 파일 시스템 단위 / 512B 하드웨어 단위. 0.11은 1블록 = 2섹터.
- **`b_uptodate` / `b_dirt` / `b_lock` / `b_count`**: 디스크와 같음 / 디스크보다 새로움 / I/O 중 / 사용자 수.
- **해시 체인 / free list**: `(dev,block)`으로 찾는 연결 / 재사용 순서를 위한 원형 연결.
- **요청(request) 큐**: 장치별 `current_request`로 시작하는 `struct request` 연결 리스트.
- **엘리베이터(elevator) 정렬**: 섹터 번호 순으로 요청을 삽입해 헤드 이동을 줄이는 정책(`IN_ORDER`).
- **미리읽기(read-ahead, READA)**: 지금 필요하지 않은 블록을 미리 요청하되 자원 부족이면 포기.
- **PIO(`insw`/`outsw`)**: CPU가 포트에서 워드 단위로 직접 옮기는 입출력. DMA 아님.
- **IRQ14 / 0x2E**: 하드디스크 인터럽트 선과 그 IDT 벡터(`hd_init`).

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `getblk`는 LRU라고 단정하지 않는다. free list 꼬리 삽입 + `BADNESS` 최소 선택이며, "오래된 것부터"는 근사 설명임을 말한다.
- `end_request`는 `blk.h`의 `extern inline`이라 심볼 중단점이 안 걸릴 수 있다. 줄 번호 중단점(`hd.c:265`)을 쓰고, 캡처 각주에 적는다.
- `breada:336`의 `ll_rw_block(READA,bh)`는 원본 그대로이며 lab에서 고치지 않았다. "버그"라고 단정하기보다 "tmp를 의도한 것으로 보인다"로 말한다.
- `add_request`의 삽입 탐색은 `tmp->next`가 있는 동안만 돌므로 현재 실행 중인 요청 앞에는 끼어들지 않는다. "항상 섹터 순 정렬"이라고 말하지 않는다.
- 0.11에는 주기적 writeback이 없다. "커널이 알아서 쓴다"고 말하지 않는다. `sync`, 버퍼 재사용(`getblk:231–232`), `iput`의 `sync_dev`(14회차)만이 경로다.
- 인터럽트 문맥에서 `current`는 요청자가 아니라 "그때 실행 중이던 태스크"다. 시연 B 캡처에서 이를 실제 관찰로 보여주되, 어느 태스크가 잡힐지는 실행마다 다르다고 말한다.
- 상태 변화도의 4-튜플 값은 코드 추론이며, 캡처에서 관찰된 값만 "관찰"로 표기한다.

---

# 14. 파일 시스템: inode와 경로 탐색

## 핵심 질문
"/etc/rc"라는 문자열이 어떻게 디스크 블록이 되는가?

## 학습 목표 (3~5개)
1. MINIX 1.0 파일 시스템의 디스크 배치(부트 블록, 슈퍼 블록, inode 비트맵, 존 비트맵, inode 표, 데이터 존)와 그 메모리 상대(`super_block`, `m_inode`)를 그리고, inode 번호 n에서 inode 블록 번호를 산식으로 구할 수 있다.
2. `namei("/etc/rc")`가 `get_dir` → `find_entry` → `iget` → `read_inode` → `bread`를 반복하며 루트 inode 1번에서 시작해 `rc`의 inode 번호를 얻는 과정을 한 단계씩 추적하고, 각 단계의 `i_count` 증감 쌍을 말할 수 있다.
3. `bmap()`이 파일 내 블록 번호를 `i_zone[0..6]`(직접), `i_zone[7]`(단일 간접), `i_zone[8]`(이중 간접)으로 디스크 블록 번호로 바꾸는 규칙과 상한(7+512+512²)을 설명하고, `file_read`/`file_write`가 그 결과를 `bread`에 넘기는 지점을 짚을 수 있다.
4. `mkdir`/`link`/`unlink`/`rmdir`가 디렉터리 엔트리(`de->inode`)와 링크 수(`i_nlinks`)를 어떻게 바꾸는지 소스로 비교하고, 링크 수와 참조 수(`i_count`)가 모두 0이 될 때에만 `truncate`+`free_inode`가 일어나는 이유를 설명할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/fs.h` | 36–46 | `NAME_LEN` 14, `ROOT_INO` 1, `I_MAP_SLOTS`/`Z_MAP_SLOTS` 8, `SUPER_MAGIC` 0x137F, `NR_OPEN` 20, `NR_INODE` 32, `NR_FILE` 64, `NR_SUPER` 8 |
| `include/linux/fs.h` | 55–56 | `INODES_PER_BLOCK`(=32), `DIR_ENTRIES_PER_BLOCK`(=64) |
| `include/linux/fs.h` | 83–91 | `struct d_inode` (32B, 디스크 형식; 시간 필드 이름이 `i_time`) |
| `include/linux/fs.h` | 93–114 | `struct m_inode` (메모리 형식: 앞 32B는 `d_inode`와 같은 배치) |
| `include/linux/fs.h` | 124–155 | `struct super_block`, `struct d_super_block` |
| `include/linux/fs.h` | 157–164 | `struct dir_entry`(16B), `inode_table[]`, `file_table[]`, `super_block[]` 선언 |
| `include/sys/stat.h` | 20–34 | `S_IFMT`…`S_ISVTX`, `S_ISREG`/`S_ISDIR`/`S_ISCHR`/`S_ISBLK`/`S_ISFIFO` |
| `include/unistd.h` | 65, 68–70, 74, 78, 99–100 | `__NR_open` 5, `__NR_creat` 8, `__NR_link` 9, `__NR_unlink` 10, `__NR_mknod` 14, `__NR_stat` 18, `__NR_mkdir` 39, `__NR_rmdir` 40 |
| `fs/super.c` | 27–29 | `super_block[NR_SUPER]`, `ROOT_DEV` |
| `fs/super.c` | 56–72 | `get_super()` |
| `fs/super.c` | 100–165 | `read_super()` — 블록 1 읽기, magic 검사, 비트맵 블록 2.. 읽기 |
| `fs/super.c` | 242–281 | `mount_root()` — `iget(ROOT_DEV, ROOT_INO)`, `pwd`/`root`, free 개수 출력 |
| `kernel/blk_drv/hd.c` | 157 | `sys_setup`이 `mount_root()` 호출 |
| `fs/inode.c` | 15 | `inode_table[NR_INODE]` |
| `fs/inode.c` | 72–148 | `_bmap()`, `bmap()`, `create_block()` |
| `fs/inode.c` | 150–192 | `iput()` — `i_nlinks==0`이면 `truncate`+`free_inode`(180–183) |
| `fs/inode.c` | 194–226 | `get_empty_inode()` |
| `fs/inode.c` | 244–292 | `iget()` — 표 검색, 마운트 지점 건너뛰기, `read_inode` |
| `fs/inode.c` | 294–338 | `read_inode()`, `write_inode()` — inode 번호 → 블록 번호 산식 |
| `fs/namei.c` | 21, 27, 29–31 | `ACC_MODE`, `NO_TRUNCATE`(주석 처리됨), `MAY_EXEC/WRITE/READ` |
| `fs/namei.c` | 40–54 | `permission()` — 링크 수 0인 inode는 root도 거부(44–46) |
| `fs/namei.c` | 63–78 | `match()` — fs 세그먼트 `repe cmpsb` |
| `fs/namei.c` | 91–153 | `find_entry()` — `..` 특수 처리, 디렉터리 블록 순회 |
| `fs/namei.c` | 165–220 | `add_entry()` — 빈 엔트리 찾기, 필요하면 `create_block`으로 디렉터리 확장 |
| `fs/namei.c` | 228–270 | `get_dir()` — `/` 또는 pwd에서 시작, 구성 요소별 반복 |
| `fs/namei.c` | 278–294 | `dir_namei()` — 마지막 구성 요소 분리 |
| `fs/namei.c` | 303–330 | `namei()` |
| `fs/namei.c` | 337–391 | `open_namei()`의 이름 쪽 절반 — `dir_namei`, 엔트리 없음 + `O_CREAT` → `new_inode` + `add_entry` (플래그 비교는 15회차) |
| `fs/namei.c` | 412–461 | `sys_mknod()` (참조, `suser` 필요) |
| `fs/namei.c` | 463–538 | `sys_mkdir()` — `suser` 필요, `.`/`..` 기록, `i_nlinks=2`, 부모 `i_nlinks++` |
| `fs/namei.c` | 543–585 | `empty_dir()` |
| `fs/namei.c` | 587–661 | `sys_rmdir()` — `suser` 필요, `i_count>1`이면 거부 |
| `fs/namei.c` | 663–719 | `sys_unlink()` — `de->inode=0`, `i_nlinks--` |
| `fs/namei.c` | 721–778 | `sys_link()` — 디렉터리 거부, 장치 다르면 `-EXDEV`, `i_nlinks++` |
| `kernel/sys.c` | 41–44 | `sys_rename()` — `-ENOSYS` 스텁 |
| `fs/truncate.c` | 11–64 | `free_ind()`, `free_dind()`, `truncate()` |
| `fs/file_dev.c` | 17–46 | `file_read()` — `bmap` + `bread` + `put_fs_byte` |
| `fs/file_dev.c` | 48–90 | `file_write()` — `create_block` + `b_dirt=1` |
| `fs/bitmap.c` | 47–73 | `free_block()` |
| `fs/bitmap.c` | 75–105 | `new_block()` — 존 비트맵에서 첫 0비트, `getblk` + `clear_block` |
| `fs/bitmap.c` | 107–134 | `free_inode()` |
| `fs/bitmap.c` | 136–168 | `new_inode()` — inode 비트맵에서 첫 0비트 |
| `init/main.c` | 179–183 | init 자식의 `close(0); open("/etc/rc", O_RDONLY, 0)` (오늘의 경로 예) |
| `fs/exec.c` | 199 | `do_execve`가 `namei(filename)` 사용 (10회차 연결) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 1 (경로 탐색 커서)**: 상태 = (현재 디렉터리 inode, 남은 문자열, 빌린 참조). `("/" → root inode 1, "etc/rc")` → `find_entry("etc")` → `(etc inode, "rc")` → `dir_namei` 반환 → `find_entry("rc")` → `rc` inode 번호 → `iget`. 각 단계에서 `i_count`가 오르내리는 쌍(`inode->i_count++` `namei.c:248` / `iput(inode)` `266`)과 `find_entry`가 잡은 버퍼의 `brelse`(`265`, `322`)를 함께 표시.
- **상태 변화도 2 (`m_inode` 슬롯 한 개)**: `비어 있음`(`i_count=0`) → `읽는 중`(`get_empty_inode` → `i_dev/i_num` 설정, `read_inode`의 `lock_inode`) → `메모리 상주`(`i_count≥1`, `i_lock=0`) → `공유`(`i_count` 증가: `iget` 적중 `inode.c:262`, `get_dir:248`) → `더러움`(`i_dirt=1`: `file_write`, `namei:326–327`의 atime, `unlink`의 `i_nlinks--`) → `반납`(`iput`: `i_count>1`이면 감소만 `176–178`; 1이고 `i_nlinks==0`이면 `truncate`+`free_inode` `180–183`; `i_dirt`면 `write_inode` 후 `goto repeat` `185–188`) → `비어 있음`. 전환 원인·변경 데이터·유지 조건을 표기. 열린 파일(`f_inode`)·`fork`가 만드는 공유는 15회차에서 이 그림에 화살표를 더한다.
- **상태 변화도 3 (링크 수 × 참조 수)**: 한 파일을 (`i_nlinks`, `i_count`) 쌍으로 본다. `(1, 0)` 디스크에만 있음 → `open`: `(1, 1)` → `link`: `(2, 1)` → `unlink` 두 번: `(0, 1)` — 이름은 없지만 열린 파일로 읽기 가능 → 마지막 `close`(→`iput`): `i_count` 1, `i_nlinks` 0 → `truncate`+`free_inode` → 소멸. 대조: `(0, 0)`에는 머무를 수 없음(`unlink`의 `iput(inode)` `namei.c:716`이 바로 회수).
- **모드·선택지 비교 1 (범위: `_bmap`의 `block` 인자 구간 전부)**: `block<0`(panic `inode.c:77–78`) / `0..6` 직접(`81–88`) / `7..518` 단일 간접(`89–108`) / `519..7+512+512²-1` 이중 간접(`109–137`) / `≥7+512+512²`(panic `79–80`). 각 구간에서 `bread` 횟수(0, 1, 2)와 `create=1`일 때 새로 할당되는 블록.
- **모드·선택지 비교 2 (범위: 디렉터리 엔트리를 추가·삭제하는 시스템 콜 전부 + 스텁)**: `open_namei`(`O_CREAT`), `sys_mknod`, `sys_mkdir`, `sys_link`, `sys_unlink`, `sys_rmdir`, `sys_rename`(`-ENOSYS`, `kernel/sys.c:41–44`). 열: `suser` 필요 여부, 부모 디렉터리 권한 검사, 엔트리 변화(`add_entry` / `de->inode=0`), 대상 `i_nlinks` 변화, 부모 `i_nlinks` 변화, 대표 오류.
- **모드·선택지 비교 3 (범위: `find_entry`의 `..` 처리 경우 전부, `namei.c:112–126`)**: 일반 디렉터리(엔트리 그대로) / 프로세스의 root(`current->root`: `namelen=1`로 바꿔 `.`) / 마운트된 파일 시스템의 루트(`i_num==ROOT_INO`이고 `s_imount` 있음: 마운트 지점 inode로 교체 후 그 디렉터리의 `..`).
- 혼합 금지: inode 슬롯 상태와 링크 수 상태는 별도 슬라이드. `open()` 플래그·fd·`file_table`은 15회차로 미룬다(오늘은 `open_namei`의 이름 쪽만).

## 120분 운영안
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–03 | 6 | 핵심 질문, 지도, 사용자 예제(이름을 다루는 시스템 콜) |
| 04–09 | 14 | 배경: 디스크 배치, 구조체, 두 표, 부팅 시 `mount_root`가 만든 초기 상태 |
| 10–15 | 18 | 경로 탐색: `get_dir`/`find_entry`/`dir_namei`/`namei` 코드와 탐색 커서 상태도 |
| 16–18 | 10 | `iget`/`read_inode`/`iput`과 inode 슬롯 상태도 |
| 19–20 | 8 | 시연 A (`namei` → `/etc/rc`의 inode 번호와 `i_zone[0]`) |
| 21–26 | 18 | `bmap`과 구간 비교, `new_block`/`new_inode`, `file_read`/`file_write`, 시연 B (`file_read` → `bmap` → `bread`) |
| 27–34 | 20 | 이름 바꾸기: `open_namei`(O_CREAT), `add_entry`, `mkdir`, `link`/`unlink`, 링크 수 상태도, `rmdir`, 비교, `truncate` |
| 35–36 | 6 | 시연 C (`ln`/`rm` → `i_nlinks`와 `de->inode`) |
| 37–39 | 8 | 질문의 답(문자열 → 블록 전체 경로), 현대 비교, 흔한 오해 |
| 40–41 | 6 | 이해 확인과 정리 |
| 예비 | 6 | 질의응답 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 14. 파일 시스템: inode와 경로 탐색 | 제목과 핵심 질문. 부제: "13회차의 `bread(dev, block)` — 그 `block`은 누가 정하는가". 오늘은 디스크 쪽(이름과 블록), 다음 15회차는 프로세스 쪽(열린 파일과 fd)이라는 경계를 한 줄로. | 제목 |
| 02 | 20회차 지도 — 14회차 위치 | 20회차 표. 13(버퍼 캐시) 위에 14(파일 시스템)가 올라가고 15(fd)·16(파이프)·17(터미널)이 그 위에 놓임. 10회차(exec)의 `namei`와 11회차(exit)의 `iput`이 오늘 함수임을 화살표로. | 지도 |
| 03 | 사용자 쪽 출발점: 이름을 다루는 시스템 콜 | 수업용 lab 추가 프로그램(원본 src 아님) `names.c` 10줄: `mkdir("/tmp/d",0755); fd=creat("/tmp/d/a",0644); write(fd,"hi\n",3); close(fd); link("/tmp/d/a","/tmp/d/b"); unlink("/tmp/d/a"); stat("/tmp/d/b",&st); printf("ino=%d nlink=%d size=%d\n",…)`. 오른쪽에 각 호출의 번호(`unistd.h`: creat 8, link 9, unlink 10, stat 18, mkdir 39, rmdir 40)와 도착 함수(`namei.c`의 `sys_mkdir`/`sys_link`/`sys_unlink`, `open.c`의 `sys_creat`→`open_namei`). "모두 문자열을 받아 `dir_namei` 또는 `namei`부터 시작한다"를 강조. `stat`의 출력 형식 자체는 15회차. | 코드 |
| 04 | 디스크 위의 배치 (MINIX 1.0 형식) | 그림: 블록 0 부트, 1 슈퍼 블록, 2.. inode 비트맵(`s_imap_blocks`개), 존 비트맵(`s_zmap_blocks`개), inode 표, `s_firstdatazone`부터 데이터. `read_super`의 `block=2` 시작(`super.c:141–151`)과 `read_inode`의 산식 `2 + s_imap_blocks + s_zmap_blocks + (i_num-1)/32`(`inode.c:303–304`)를 그림 위에 겹쳐 표시. | 배경 |
| 05 | 구조체: 디스크 형식 | `fs.h:83–91` `d_inode` 32B(`i_zone[9]`, 시간은 `i_time` 하나), `fs.h:146–155` `d_super_block`, `fs.h:157–160` `dir_entry` 16B = inode 번호 2B + 이름 14B. 1블록에 inode 32개, 디렉터리 엔트리 64개(`fs.h:55–56`). `mount_root:248–249`의 `sizeof(d_inode)==32` 검사. | 코드 |
| 06 | 구조체: 메모리 형식 | `fs.h:93–114` `m_inode` = `d_inode` 앞부분(`i_time` 자리가 `i_mtime`) + `i_wait/i_atime/i_ctime/i_dev/i_num/i_count/i_lock/i_dirt/i_pipe/i_mount…`. `read_inode:307–309`가 `*(struct d_inode *)inode = …`로 앞 32B만 덮어쓰는 이유. `fs.h:124–144` `super_block`의 `s_imap[8]/s_zmap[8]`(비트맵 버퍼를 계속 붙들고 있음), `s_isup/s_imount`. | 코드 |
| 07 | 오늘의 두 표와 15회차의 표 | `fs.h:162–164`: `inode_table[32]`(`inode.c:15`), `super_block[8]`(`super.c:27`). 그림 오른쪽 끝(디스크 쪽)만 진하게: `super_block[]` → `inode_table[]` → 디스크. 왼쪽 `filp[fd]` → `file_table[]`는 회색 상자 + "15회차". 경계 문장: "오늘은 이름 → inode → 블록, 다음 시간은 fd → 열린 파일 → inode". | 배경 |
| 08 | 부팅 때 만들어진 초기 상태 | `mount_root`(`super.c:242–281`): `file_table` 초기화(`250–251`), `read_super(ROOT_DEV)`, `iget(ROOT_DEV, 1)`, `i_count += 3`(`265`: isup/imount/pwd/root 네 곳에서 참조), `current->pwd = current->root = mi`, free 블록·inode 세기(`269–280`). 부팅 캡처의 "N/M free blocks" 줄과 연결. 13회차의 `sys_setup` → `mount_root` 호출(`hd.c:157`). | 코드 |
| 09 | 코드: read_super | `super.c:100–165`. 빈 `super_block[]` 슬롯 찾기 → `bread(dev,1)` → `d_super_block` 복사 → `s_magic != 0x137F`면 실패(`132–136`) → 비트맵 블록을 `bread`로 차례로 읽어 `s_imap[i]/s_zmap[i]`에 **brelse하지 않고** 보관 → `s_imap[0]->b_data[0] \|= 1`, `s_zmap[0]->b_data[0] \|= 1`(0번은 예약, `161–162`). | 코드 |
| 10 | 호출 순서도: namei("/etc/rc") | 세로 호출 순서: `namei` → `dir_namei` → `get_dir` → [`find_entry` → `bread` ×n, `iget` → `read_inode` → `bread`] ×구성요소 → `find_entry("rc")` → `iget` → 반환. 같은 순서를 `open_namei`(open), `do_execve`(`exec.c:199`), `sys_stat`이 공유함을 오른쪽 주석으로. 13회차 `bread` 상자를 작게 반복. "상태 변화도가 아니라 호출 순서"라고 명시. | 배경 |
| 11 | 코드: get_dir 시작점 | `namei.c:228–248`. `root`/`pwd` 존재 검사(`237–240`), 첫 글자가 `/`면 `current->root`, 아니면 `current->pwd`, 빈 문자열은 NULL. `inode->i_count++`(참조 하나 빌림, `248`). `get_fs_byte`로 사용자 공간 문자열을 한 글자씩 읽는 이유(4회차 fs 세그먼트). | 코드 |
| 12 | 코드: get_dir 반복 | `namei.c:249–269`. 디렉터리인지·`MAY_EXEC` 권한(`permission`, `40–54`) 검사 → `/`까지 이름 길이 세기 → 문자열 끝이면 현재 inode 반환(마지막 요소는 처리하지 않음, `257–258`) → `find_entry` → `inr`/`idev` 보관 → `brelse(bh)`, `iput(inode)` → `iget(idev, inr)`. 참조 수가 "빌리고 돌려주고 다시 빌리는" 쌍으로 맞춰지는 것을 색으로 표시. | 코드 |
| 13 | 코드: find_entry와 match | `namei.c:91–153`. 이름 길이 14 초과 시 잘림(`104–105`, `NO_TRUNCATE` 미정의 `27`), `entries = i_size/16`, `..` 특수 처리(`112–126`; 세 경우 비교는 표 3줄로: 일반 / 자기 root에서는 `.` / 마운트 지점 root에서는 `s_imount`로 교체), `i_zone[0]`부터 `bread`, 블록 끝나면 `bmap(*dir, i/64)`로 다음 블록(`137–138`), `match`(`63–78`: `de->inode==0`인 빈 엔트리는 건너뜀, `fs ; repe ; cmpsb`)로 비교, 찾으면 **버퍼를 잡은 채** 반환(호출자가 `de->inode`를 읽고 `brelse`). | 코드 |
| 14 | 코드: dir_namei와 namei | `namei.c:278–294`: `get_dir`로 마지막 디렉터리 얻고, 문자열을 다시 훑어 마지막 `/` 뒤를 `basename`, 길이를 `namelen`으로. `namei.c:303–330`: `namelen==0`이면(`/usr/`) 디렉터리 자체 반환, 아니면 `find_entry` → `iget` → `i_atime` 갱신·`i_dirt=1`. 호출처: `do_execve`(`exec.c:199`), `sys_chdir`·`sys_chmod`·`sys_stat` 등(`open.c`, `stat.c:40`), `sys_mount`(`super.c:206,214`). | 코드 |
| 15 | 상태 변화도: 경로 탐색 커서 "/etc/rc" | 상태 (dir inode, 남은 문자열, 빌린 참조): `(root#1, "etc/rc", root.i_count+1)` →`find_entry("etc",3)`: `bread(dev, root.i_zone[0])`에서 `dir_entry{inode=k, "etc"}` → `iput(root)`, `iget(dev,k)` → `(etc#k, "rc", etc.i_count=1)` → 문자열 끝 → `dir_namei` 반환 `(etc#k, basename="rc", namelen=2)` → `find_entry("rc")` → `iput(etc)`, `iget(dev, m)` → `rc#m`. 전환 원인·변경 데이터(`i_count`, 버퍼 `b_count`)·유지 조건(각 단계에서 디렉터리여야 하고 `MAY_EXEC`). 실제 k, m 값은 시연 A에서 채움. | 상태도 |
| 16 | 코드: iget | `inode.c:244–292`. `get_empty_inode`를 **먼저** 확보(잠들 수 있으므로, `250`), `inode_table` 선형 탐색(`dev,nr` 일치), `wait_on_inode` 후 재확인, `i_count++`(`262`), `i_mount`면 그 슈퍼 블록의 루트(`ROOT_INO`)로 바꿔 다시 탐색(`263–280`), 못 찾으면 `empty`에 `i_dev/i_num` 넣고 `read_inode`(`287–290`). 32개 슬롯뿐임을 강조. | 코드 |
| 17 | 코드: read_inode·write_inode와 iput | `inode.c:294–312`: `lock_inode`, `get_super`, 블록 산식, `bread`, 32B 복사, `brelse`, `unlock`. `write_inode:314–338`은 반대 방향 복사 후 `b_dirt=1`(`334`). `inode.c:150–192` `iput`: pipe 특례(16회차), `i_dev==0` 특례, 블록 장치면 `sync_dev`, `i_count>1`이면 감소만, `i_nlinks==0`이면 `truncate`+`free_inode`(`180–183`), `i_dirt`면 `write_inode` 후 `goto repeat`. 11회차 `do_exit`의 `iput` 세 번과 연결. | 코드 |
| 18 | 상태 변화도: m_inode 슬롯 | 상태: 비어 있음 / 읽는 중(`i_lock`) / 상주 / 공유(`i_count≥2`) / 더러움 / 반납 중 / 회수(`truncate`+`free_inode`). 전환 원인: `get_empty_inode:194–226`, `read_inode`, `iget` 적중, `file_write`·`namei:326–327`, `iput`. 변경 데이터: `i_dev/i_num`, `i_count`, `i_lock`, `i_dirt`, 디스크 inode 블록(`write_inode:331–334`가 `b_dirt=1`). 유지 조건: `i_count>0`이면 `get_empty_inode`가 재사용하지 않음(`205`). 열린 파일에 의한 공유 화살표는 점선 + "15회차". | 상태도 |
| 19 | 시연 A 계획: namei("/etc/rc") | 중단점 `find_entry`, `iget`, `namei`(또는 `open_namei`). 게스트 셸에서 `cat /etc/rc`. 관찰: `find_entry` 진입마다 `p namelen`, `p (*dir)->i_num`; `namei.c:145`에서 `p *de`; `iget` 진입 `p nr`; 최종 inode `p *inode`로 `i_num`, `i_size`, `i_zone[0]`. 문자열은 fs 세그먼트라 `x/s name`이 엉뚱한 곳을 볼 수 있음을 미리 안내. | 시연 |
| 20 | 시연 A 캡처 | GDB 로그: `find_entry` 1회차 `(*dir)->i_num=1`, `de->inode=<k>`, `de->name="etc"`; 2회차 `(*dir)->i_num=<k>`, `de->inode=<m>`, `name="rc"`; 반환 inode `i_num=<m>`, `i_mode`, `i_size`, `i_zone[0]=<z>`. 각주: lab/ QEMU i386 + GDB, 원본 미수정, 루트 이미지에 따라 k·m·z 값이 다름. 슬라이드 15의 상태도에 이 값을 채워 넣는다. | 캡처 |
| 21 | 코드: bmap — 직접·단일 간접·이중 간접 | `inode.c:72–148`. `block<7` → `i_zone[block]`; `<7+512` → `i_zone[7]`이 가리키는 블록의 `unsigned short[512]`에서 읽음; 그 이상 → `i_zone[8]` → 2단계(`block>>9`, `block&511`). `create` 인자가 1이면 `new_block`으로 채움(`create_block`, `145–148`). 간접 블록도 `bread`로 읽으므로 버퍼 캐시의 혜택을 받음. | 코드 |
| 22 | 비교: bmap 블록 번호 구간 (범위: `_bmap`의 block 인자 전부) | 표 5행: `<0` panic(`77–78`) / `0..6` 직접, `bread` 0회 / `7..518` 단일 간접, `bread` 1회 / `519..262662` 이중 간접, `bread` 2회 / `≥262663` panic(`79–80`). 각 행에 `create=1`일 때 새로 할당되는 것(데이터 블록, 간접 블록). 아래 그림: 파일 1개의 블록 지도(7 KiB / +512 KiB / +256 MiB)와 `s_max_size`. | 비교 |
| 23 | 코드: new_block·new_inode와 그 반대 | `bitmap.c:75–105`: `s_zmap[i]`에서 `find_first_zero`, `set_bit`, `b_dirt=1`(비트맵 버퍼), 블록 번호 = `j + i*8192 + s_firstdatazone - 1`, `getblk` 후 `clear_block`, `b_uptodate=1, b_dirt=1`(디스크를 읽지 않고 0으로 채움). `bitmap.c:136–168`: 같은 방식으로 inode 번호, `i_count=1, i_nlinks=1, i_dirt=1`. 반대 방향 `free_block:47–73`(캐시에 남은 버퍼를 무효화하고 비트 해제), `free_inode:107–134`(`i_nlinks`가 0이 아니면 panic `122–123`). | 코드 |
| 24 | 코드: file_read와 file_write — 블록을 고르는 줄 | `file_dev.c:17–46`: `bmap(inode, f_pos/1024)`(`25`) → 0이면 구멍(0으로 채움, `39–42`), 아니면 `bread` → `put_fs_byte` 루프 → `brelse`. `file_dev.c:48–90`: `create_block(inode, pos/1024)`(`65`, 없으면 할당), `bread`(부분 쓰기 때문에 읽음), `b_dirt=1`(`71`), `i_size` 확장(`75–78`). 13회차 `b_dirt`가 1이 되는 바로 그 줄. `filp->f_pos`가 어디서 오고 누가 공유하는지는 15회차로 넘김(줄만 표시). | 코드 |
| 25 | 시연 B 계획: file_read → bmap → bread | 중단점 `file_read`, `bmap`, `bread`. 같은 `cat /etc/rc`에서 계속 `c`. 관찰: `file_read` 진입 `p filp->f_pos`, `p count`; `bmap` `finish` 반환값(디스크 블록 번호) = 시연 A의 `i_zone[0]`; `bread` 진입 `p block`이 같은 값, `p/x dev`. 이것이 "문자열 → 블록"의 마지막 고리. | 시연 |
| 26 | 시연 B 캡처 | GDB 로그: `f_pos=0`, `bmap`의 `$ = <z>`와 `bread`의 `block=<z>`가 일치, `dev=0x3xx`(루트 장치). 각주: lab/ QEMU, 원본 미수정. `bmap` 중단점은 `find_entry`의 다음 블록 탐색에서도 걸릴 수 있으므로 `file_read` 이후의 것만 본다. | 캡처 |
| 27 | 코드: open_namei의 이름 쪽 — 파일 만들기 | `namei.c:337–391` 중 이름 관련 줄만: `dir_namei`(`350`), `namelen==0` 특례(`352–359`), `find_entry` 실패 + `O_CREAT`(`361–362`) → 부모에 `MAY_WRITE`(`366`) → `new_inode`(`370`) → `i_uid=euid`, `i_mode`(umask 적용 `348–349`) → `add_entry`(`378`) → `de->inode = i_num; bh->b_dirt=1`(`385–386`). 엔트리가 있을 때의 플래그·권한 처리는 15회차라고 표시. | 코드 |
| 28 | 코드: add_entry | `namei.c:165–220`. `i_zone[0]` 블록부터 순회, `de->inode==0`인 첫 빈 엔트리를 재사용; 블록이 끝나면 `create_block(dir, i/64)`(`192`)로 디렉터리를 늘림; 엔트리 번호가 `i_size`를 넘으면 `i_size=(i+1)*16`(`201–206`); 이름 14바이트를 `get_fs_byte`로 채우고 `b_dirt=1`. 161–163 주석: "inode 칸은 0으로 남긴다 — 호출자가 잠들기 전에 채워야 함". | 코드 |
| 29 | 코드: sys_mkdir | `namei.c:463–538`. `suser()` 아니면 `-EPERM`(`471–472`). `dir_namei` → 이미 있으면 `-EEXIST` → `new_inode` → `i_size=32`(`494`) → `new_block`으로 `i_zone[0]`(`497`) → 그 블록에 `.`(자기 `i_num`)와 `..`(부모 `i_num`)를 씀(`511–516`) → `i_nlinks=2`(`517`) → `i_mode = I_DIRECTORY \| (mode & 0777 & ~umask)`(`520`) → 부모에 `add_entry` → 부모 `i_nlinks++`(`532`). `sys_mknod`(`412–461`)는 같은 뼈대에서 `.`/`..` 대신 `i_zone[0]=dev`(`444–445`). | 코드 |
| 30 | 코드: sys_link와 sys_unlink | `sys_link`(`namei.c:721–778`): `namei(oldname)`, 디렉터리면 `-EPERM`(`732–735`), `dir_namei(newname)`, 장치가 다르면 `-EXDEV`(`746–750`), 이미 있으면 `-EEXIST`, `add_entry` → `de->inode = oldinode->i_num`(`769`) → `i_nlinks++`(`773`). `sys_unlink`(`663–719`): `find_entry` → `iget`, sticky 디렉터리(`S_ISVTX`) 검사(`691–698`), 디렉터리면 `-EPERM`(`699–704`), `de->inode = 0`(`710`), `i_nlinks--`(`713`), `iput(inode)`(`716`). "unlink는 블록을 지우지 않는다 — 회수는 `iput`의 몫". | 코드 |
| 31 | 상태 변화도: 링크 수와 참조 수 | 상태 = (`i_nlinks`, `i_count`). `(1,0)` → open `(1,1)` → `link` `(2,1)` → `unlink` ×2 `(0,1)` → 마지막 `close`→`iput` → `inode.c:180–183` `truncate`+`free_inode` → 소멸. 전환 원인(`namei.c:773`, `713`, `inode.c:176–183`), 변경 데이터(`de->inode`, `i_nlinks`, 존 비트맵, inode 비트맵), 유지 조건(`i_count>1`이면 `iput`은 감소만). `(0,1)` 상태에서 기존 fd로 `read`는 되지만 새 `open`은 이름이 없어 불가, `permission`은 `i_nlinks==0`이면 root도 거부(`namei.c:44–46`). | 상태도 |
| 32 | 코드: sys_rmdir와 empty_dir | `namei.c:587–661`. `suser` 필요(`595–596`), sticky 검사(`617–623`), 다른 장치이거나 `i_count>1`(누군가의 pwd 등)이면 `-EPERM`(`624–629`), `.` 자신 삭제 거부(`630–635`), 디렉터리 아님 `-ENOTDIR`, `empty_dir`(`543–585`: 첫 두 엔트리가 `.`/`..`인지 확인 후 나머지 `de->inode`가 모두 0인지) 실패 시 `-ENOTEMPTY` → `de->inode=0`, 대상 `i_nlinks=0`(`653`), 부모 `i_nlinks--`(`655`) → `iput`이 회수. | 코드 |
| 33 | 비교: 디렉터리 엔트리를 바꾸는 시스템 콜 (범위: namei.c의 엔트리 추가·삭제 전부 + rename) | 표 7행: `open_namei`+`O_CREAT` / `sys_mknod` / `sys_mkdir` / `sys_link` / `sys_unlink` / `sys_rmdir` / `sys_rename`. 열: `suser` 필요(mknod·mkdir·rmdir만 필요: `420`, `471`, `595`), 부모 `MAY_WRITE` 검사, 엔트리 변화(`add_entry` / `de->inode=0`), 대상 `i_nlinks`(1 / 1 / 2 / +1 / −1 / 0), 부모 `i_nlinks`(— / — / +1 / — / — / −1), 대표 오류. `sys_rename`은 `-ENOSYS`(`kernel/sys.c:41–44`): 0.11에서 `mv`는 link+unlink로만 가능(추론, 게스트 `mv` 구현은 미확인). | 비교 |
| 34 | 코드: truncate | `truncate.c:47–64`. 일반 파일·디렉터리만(`51–52`), 직접 블록 7개 `free_block`, `free_ind(i_zone[7])`(`11–27`: 간접 블록 안의 512칸을 해제 후 자신도 해제), `free_dind(i_zone[8])`(`29–45`: 2단계), `i_size=0`, `i_dirt=1`. 호출처 두 곳: `iput`(링크 0, `inode.c:181`)과 `open_namei`의 `O_TRUNC`(`namei.c:406–407`, 15회차). 0.11에는 `truncate`/`ftruncate` 시스템 콜이 없다(`sys_call_table`에 없음). | 코드 |
| 35 | 시연 C 계획: ln/rm과 i_nlinks | 게스트에서 `echo hi > /tmp/a` 후 GDB 중단점 `sys_link`, `sys_unlink`, `namei.c:769`, `namei.c:710`. 게스트 `ln /tmp/a /tmp/b`(게스트에 `ln`이 없으면 슬라이드 03의 `names.c`), `rm /tmp/a`. 관찰: `sys_link` 끝에서 `p oldinode->i_num`, `p oldinode->i_nlinks`(1→2), `p *de`; `sys_unlink`의 `710` 직전 `p *de`, `713` 뒤 `p inode->i_nlinks`(2→1); 게스트 `ls -i /tmp`로 b의 번호가 a와 같았음을 확인. | 시연 |
| 36 | 시연 C 캡처 | GDB 로그 두 묶음: link 시 새 엔트리 `{inode=n, name="b"}`, `i_nlinks=2`; unlink 시 `{inode=n, name="a"}` → `inode=0`, `i_nlinks=1`. 게스트 화면 `ls -i` 캡처. 각주: lab/ QEMU, 원본 미수정, `/tmp` 존재·`ln` 유무는 이미지 의존. 실패 시 사전 캡처(기존 기록). | 캡처 |
| 37 | 질문의 답: "/etc/rc" → 디스크 블록 | 한 장 요약 체인: 문자열 `/` → `current->root`(inode 1, 부팅 때 `mount_root`) → `root.i_zone[0]` 블록을 `bread` → 64개 `dir_entry` 중 `"etc"` → inode k → `read_inode`가 `2+imap+zmap+(k-1)/32` 블록을 `bread` → `etc.i_zone[0]` 블록에서 `"rc"` → inode m → `read_inode` → `bmap(m, f_pos/1024)` = 데이터 블록 z → `file_read`가 `bread(dev, z)`. 디스크 접근은 모두 `bread`를 통해서만, 실제 I/O는 캐시 미스일 때만(13회차). 이름을 지우면 바뀌는 것은 첫 화살표들(엔트리)뿐이라는 것을 시연 C와 연결. | 정리 |
| 38 | 현대 커널과의 차이 (짧게) | 고정 32개 inode 표 → 슬랩 캐시 + 해시; `namei` 선형 디렉터리 탐색 → dcache; 14자 이름·16B 엔트리 → 가변 길이; `i_zone[9]` → ext4 extent; `rename` 없음 → 원자적 `rename(2)`; `mkdir`의 `suser` 요구 → 부모 디렉터리 쓰기 권한. 19회차에서 다시. | 배경 |
| 39 | 흔한 오해 | (1) "inode 번호가 블록 번호" — 번호는 inode 표 안의 순번이고 블록은 산식으로 구한다. (2) "디렉터리는 특별한 파일 종류" — `file_read`로 읽을 수 있는 엔트리 배열이다(`read_write.c:72`). (3) "open이 파일 내용을 읽는다" — 디렉터리 블록과 inode 블록만 읽고 데이터 블록은 `read` 때 읽는다. (4) "unlink가 파일을 지운다" — 엔트리를 0으로 만들고 링크 수를 줄일 뿐, 블록 회수는 마지막 `iput`이 한다. | 배경 |
| 40 | 이해 확인 (정답 포함) | 아래 4문항. | 질문 |
| 41 | 정리와 다음 회차 | 오늘 함수 체인(`namei` → `iget` → `read_inode` → `bmap` → `bread`)과 엔트리를 바꾸는 여섯 함수, 두 카운트(`i_nlinks`/`i_count`). 다음 15회차: "fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가?" — 오늘 회색으로 둔 `filp[fd]` → `file_table[]` 두 상자와 `file_read`의 `filp->f_pos`가 주인공. | 정리 |

## 강사 시연
공통: `lab/`에서 QEMU i386을 gdbstub로 띄우고(`make debug`) GDB에서 `target remote :1234`, `tools/system` 심볼 로드. lab 빌드 심볼은 `_` 접두가 없다(`System.map`: `find_entry`, `sys_unlink`, `inode_table`). `src/` 줄 번호와 `lab/` 줄 번호는 다를 수 있으므로 `b namei.c:145`처럼 줄 번호 중단점은 시연 전에 `list`로 확인한다.

**A. namei("/etc/rc") — 디렉터리 엔트리에서 inode 번호까지**
- 환경: `lab/` QEMU i386 + GDB, 원본 미수정. 루트 이미지의 실제 inode 번호는 이미지에 따라 다름.
- 명령: `b find_entry`, `b iget`, `b open_namei`, `c`. 게스트 셸 `cat /etc/rc`. (`cat`은 `open`을 쓰므로 `open_namei` 경로로 들어간다. `dir_namei`→`get_dir`→`find_entry` 흐름은 `namei`와 동일. 셸 자신의 `execve("/bin/cat")`가 먼저 `namei`로 `/bin`, `cat`을 찾으므로 그 두 번은 넘기고 `open_namei` 이후의 것을 본다.)
- 관찰: `find_entry` 1회차 `p (*dir)->i_num`=1, `p namelen`=3; 반환 직전 `namei.c:145`에 중단점을 두고 `p *de`(inode=k, name="etc"). 2회차 `(*dir)->i_num`=k, `namelen`=2, `p *de`(inode=m, name="rc"). `iget` 진입 `p dev`, `p nr`. `open_namei` 반환 직전 `p *inode`(`i_num=m`, `i_size`, `i_zone[0]=z`).
- 기대 출력: 두 번의 `find_entry`, `de->inode` 값 k, m; `i_zone[0]` 값 z.
- 대체: 사전 캡처(기존 기록). 문자열은 fs 세그먼트(사용자 공간)에 있어 GDB `x/s name`이 커널 DS 기준으로 엉뚱한 곳을 가리킬 수 있음 → `namelen`과 `de->name`(커널 버퍼)으로 확인.

**B. file_read → bmap → bread 블록 번호 일치**
- 명령: `b file_read`, 같은 `cat`에서 `c`. `file_read`에 멈춘 뒤 `b bmap`, `b bread` 추가 후 `c`.
- 관찰: `file_read` 진입 `p filp->f_pos`=0, `p count`; `bmap`에서 `finish` 반환값 z; 이어지는 `bread` `p block`=z, `p/x dev`(루트 장치, 이미지 설정에 따라 다름).
- 기대 출력: `bmap` 반환값 = 시연 A의 `i_zone[0]` = `bread`의 `block`.
- 대체: 사전 캡처. 13회차 시연과 같은 로그를 공유해도 됨.

**C. link/unlink — 엔트리와 링크 수**
- 준비: 게스트 `echo hi > /tmp/a` (`/tmp`가 없으면 `mkdir /tmp`; mkdir은 root만 가능하므로 게스트 셸이 root인지 먼저 확인).
- 명령: `b sys_link`, `b sys_unlink`, 게스트 `ln /tmp/a /tmp/b`, `rm /tmp/a`. `sys_link`에서 `finish` 직전까지 `next`, `sys_unlink`에서 `de->inode = 0` 줄 전후로 `next`.
- 관찰: link: `p oldinode->i_num`(n), `p oldinode->i_nlinks` 1→2, `p *de`=`{inode=n, name="b"}`. unlink: `p *de` `{inode=n, name="a"}` → `{inode=0, …}`, `p inode->i_nlinks` 2→1, `p inode->i_count`(1이면 `iput` 후 슬롯 반납, 디스크 블록은 유지). 게스트 `ls -i /tmp`.
- 기대 출력: 같은 inode 번호 n을 두 이름이 가리키다가 하나만 남음. 블록 회수(`truncate`)는 일어나지 않음.
- 대체: 게스트에 `ln`이 없으면 슬라이드 03의 `names.c`(수업용 lab 추가 프로그램)를 게스트 gcc로 빌드해 실행; 게스트 gcc 실패 시 호스트 크로스 컴파일 후 이미지에 복사; 그래도 안 되면 사전 캡처(기존 기록). 캡처 경로 `materials/14-filesystem/captures/`.

## 이해 확인 질문과 정답
1. **Q.** inode 번호 n의 디스크 inode가 들어 있는 블록 번호는?
   **A.** `2 + s_imap_blocks + s_zmap_blocks + (n-1)/32`, 블록 안 위치는 `(n-1)%32`(`inode.c:303–309`). 1블록 1024B에 32B inode 32개(`fs.h:55`).
2. **Q.** `get_dir("/etc/rc")`가 반환하는 inode는 무엇이며, "rc"는 누가 처리하는가?
   **A.** `etc` 디렉터리의 inode. `get_dir`는 `/`가 더 없으면 현재 inode를 반환한다(`namei.c:257–258`). "rc"는 `dir_namei`가 `basename`으로 잘라(`287–292`) `namei`/`open_namei`의 `find_entry`가 처리한다(`315`, `360`).
3. **Q.** 프로세스 P가 `/tmp/a`(링크 1개)를 열어 둔 상태에서 다른 셸이 `rm /tmp/a`를 했다. 데이터 블록은 언제 해제되는가?
   **A.** P가 마지막으로 닫을 때. `sys_unlink`는 `de->inode=0`, `i_nlinks--`만 하고 `iput`한다(`namei.c:710–716`). 그때 `i_count>1`이므로 감소만 한다(`inode.c:176–178`). P의 마지막 `iput`에서 `i_count==1`, `i_nlinks==0`이 되어 `truncate`+`free_inode`(`180–183`).
4. **Q.** `mkdir("/tmp/d", 0755)` 직후 `d`의 `i_nlinks`와 `i_size`, 그리고 `/tmp`의 `i_nlinks`는 어떻게 바뀌는가? 일반 사용자가 호출하면?
   **A.** `d`: `i_nlinks=2`(`namei.c:517`, 부모의 엔트리 + 자기 `.`), `i_size=32`(엔트리 2개, `494`). `/tmp`: `i_nlinks++`(`532`, `d`의 `..`). 일반 사용자는 쓰기 권한이 있어도 `-EPERM`(`suser` 검사, `471–472`).

## 처음 등장하는 용어
- **슈퍼 블록(super block)**: 파일 시스템 전체 정보(inode 수, 존 수, 비트맵 크기, 첫 데이터 존, magic). 디스크 블록 1.
- **inode(i-node)**: 파일 하나의 메타데이터와 블록 지도. 이름은 없음. 디스크 형식 `d_inode`, 메모리 형식 `m_inode`.
- **존(zone)**: MINIX 용어로 데이터 블록. 0.11에서 `s_log_zone_size=0`이라 존 = 블록.
- **비트맵(imap/zmap)**: inode와 존의 사용 여부 비트. 슈퍼 블록 바로 뒤에서 시작해 메모리의 `s_imap[]/s_zmap[]` 버퍼에 상주.
- **디렉터리 엔트리(`dir_entry`)**: 16B = inode 번호 2B + 이름 14B. 디렉터리 파일은 이 엔트리의 배열이며 `inode==0`이면 빈 칸.
- **경로 탐색(path lookup, `namei`)**: 문자열을 구성 요소로 잘라 디렉터리를 차례로 읽어 inode를 얻는 일.
- **직접/간접/이중 간접 블록**: `i_zone[0..6]` / `i_zone[7]` / `i_zone[8]`.
- **구멍(hole)**: `bmap`이 0인 구간. 읽으면 0, 쓰면 할당.
- **하드 링크(hard link)**: 같은 inode 번호를 가리키는 또 하나의 디렉터리 엔트리. `link()`가 만든다.
- **링크 수(`i_nlinks`)와 참조 수(`i_count`)**: 각각 "디스크의 이름 개수"와 "메모리에서 이 inode를 붙든 곳의 개수". 둘 다 0이 되어야 회수된다.
- **마운트 지점(`i_mount`, `s_imount`)**: 다른 파일 시스템의 루트로 바꿔 타는 inode.
- **sticky 비트(`S_ISVTX`)**: 설정된 디렉터리에서는 소유자(또는 root)만 엔트리를 지울 수 있다(`namei.c:691–698`).

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `find_entry`는 버퍼를 잡은 채 반환한다. 호출자가 `brelse`를 잊으면 `b_count`가 새므로, "반환 즉시 해제"라고 말하지 않는다.
- `iget`은 선형 탐색이며 32개뿐이다. 성능 논의 시 "해시"라고 말하지 않는다(버퍼 캐시만 해시).
- 이름 14자 초과는 오류가 아니라 잘림(`NO_TRUNCATE` 미정의, `namei.c:27`, `104–105`, `add_entry:177–178`). `unistd.h:8`의 `_POSIX_NO_TRUNC` 주석과 모순됨을 사실로만 말한다.
- `mkdir`·`rmdir`·`mknod`는 0.11에서 **root만** 가능하다(`namei.c:420`, `471`, `595`). 현대 의미("부모에 쓰기 권한만 있으면 됨")로 설명하지 않는다. `link`·`unlink`는 `suser` 검사가 없다.
- `rename`은 `-ENOSYS` 스텁이다(`kernel/sys.c:41–44`). "원자적 이름 바꾸기"를 0.11 기능으로 말하지 않는다.
- `unlink`는 블록을 해제하지 않는다. 회수는 `iput`의 `i_nlinks==0` 분기(`inode.c:180–183`)에서만 일어난다.
- `truncate`/`ftruncate` 시스템 콜은 0.11에 없다. `truncate()`는 커널 내부 함수(`iput`, `O_TRUNC`)로만 쓰인다.
- 시연 캡처의 inode 번호(k, m, n)와 블록 번호(z)는 lab 루트 이미지의 값이며 다른 이미지에서는 다르다. 상태 변화도에는 기호로 두고 캡처에서만 숫자를 보인다.
- 데이터 블록 "접근"은 모두 `bread`를 통하므로 실제 디스크 I/O 여부는 13회차 규칙을 따른다. "open하면 디스크를 n번 읽는다"는 수치를 단정하지 않는다.
- fd·`file_table`·`f_pos`·open 플래그는 15회차 범위다. 오늘 슬라이드에서 `f_mode`나 `O_EXCL` 의미를 설명하지 않는다.

---

# 15. 파일 디스크립터의 의미론

## 핵심 질문
fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가?

## 학습 목표 (3~5개)
1. `current->filp[fd]` → `file_table[]` → `inode_table[]` 3단 구조를 그리고, 각 단의 참조 카운트(`f_count`, `i_count`)를 누가 올리고 누가 내리는지 소스 줄로 표를 만들 수 있다.
2. 사용자 예제 "fork 전 open 공유 vs fork 후 각자 open"의 `f_pos` 결과를 예측하고, `copy_process`의 `filp` 복사(`fork.c:120–122`)와 `file_read`의 `f_pos` 갱신(`file_dev.c:32`)으로 그 이유를 설명할 수 있다.
3. `sys_open`/`sys_close`/`dup`/`dup2`/`fcntl`/`lseek`/`stat`/`fstat`의 동작을 코드로 읽고, fd 번호 선택 규칙("가장 작은 빈 번호")과 0.11 특이 동작(`dup2(fd,fd)`가 fd를 닫음, pipe에 `lseek`이 `-EBADF`, `f_mode`에 `i_mode` 저장)을 소스로 구분할 수 있다.
4. `close_on_exec` 비트가 설정·해제·적용되는 다섯 곳(`open`, `close`, `dupfd`, `fcntl F_SETFD`, `do_execve`)을 짚고, `dup2`로 표준 출력을 파일로 바꾸는 리다이렉션(`>`)을 fd 표 상태 변화로 그릴 수 있다.
5. `open()` 접근 모드·플래그와 `sys_read`/`sys_write`의 파일 종류별 분기를 "커널이 검사함/저장만/무시"로 비교할 수 있다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/fs.h` | 24 | `IS_SEEKABLE(x)` = major 1~3 |
| `include/linux/fs.h` | 43–46 | `NR_OPEN` 20, `NR_INODE` 32, `NR_FILE` 64 |
| `include/linux/fs.h` | 116–122 | `struct file` (`f_mode`, `f_flags`, `f_count`, `f_inode`, `f_pos`) |
| `fs/file_table.c` | 9 | `struct file file_table[NR_FILE];` |
| `include/linux/sched.h` | 97–102 | `umask`, `pwd`, `root`, `executable`, `close_on_exec`, `filp[NR_OPEN]` |
| `include/fcntl.h` | 6–17 | 헤더 주석 "NOCTTY, NDELAY isn't implemented yet", `O_ACCMODE` … `O_NDELAY` |
| `include/fcntl.h` | 19–33 | `F_DUPFD`…`F_SETLKW`, `FD_CLOEXEC` (주석이 서로 뒤바뀜: `F_GETFD` "get f_flags", `F_GETFL` "more flags (cloexec)") |
| `include/unistd.h` | 27–30 | `SEEK_SET` 0, `SEEK_CUR` 1, `SEEK_END` 2 |
| `include/unistd.h` | 63–66, 78–79, 88, 101, 115, 123 | `__NR_read` 3, `write` 4, `open` 5, `close` 6, `stat` 18, `lseek` 19, `fstat` 28, `dup` 41, `fcntl` 55, `dup2` 63 |
| `lib/open.c` | 11–25 | 사용자 `open()` 래퍼 — 가변 인자 `mode`를 EDX로 |
| `lib/dup.c` | 10 | `_syscall1(int,dup,int,fd)` |
| `lib/close.c` | 10 | `_syscall1(int,close,int,fd)` |
| `fs/open.c` | 138–185 | `sys_open()` — 가장 작은 빈 fd, `close_on_exec` 지움, `file_table` 슬롯, `open_namei`, tty 특례, `f_*` 채우기 |
| `fs/open.c` | 187–190 | `sys_creat()` = `sys_open(O_CREAT\|O_TRUNC)` |
| `fs/open.c` | 192–208 | `sys_close()` — `f_count` 감소, 0이면 `iput` |
| `fs/open.c` | 19–136 | 나머지: `sys_ustat`(`-ENOSYS`), `sys_utime`, `sys_access`, `sys_chdir`, `sys_chroot`, `sys_chmod`, `sys_chown` |
| `kernel/sys.c` | 230–236 | `sys_umask()` |
| `fs/namei.c` | 21, 29–31, 40–54 | `ACC_MODE`, `MAY_*`, `permission()` |
| `fs/namei.c` | 346–349, 352–359, 392–410 | `open_namei()`의 플래그 쪽: `O_TRUNC` → `O_WRONLY` 강제, 디렉터리 열기, `O_EXCL`, 쓰기 모드 디렉터리 거부, `O_TRUNC` → `truncate` |
| `fs/fcntl.c` | 18–34 | `dupfd()` — `arg` 이상에서 가장 작은 빈 fd, `close_on_exec` 지움, `f_count++` |
| `fs/fcntl.c` | 36–45 | `sys_dup2()`, `sys_dup()` |
| `fs/fcntl.c` | 47–75 | `sys_fcntl()` — `F_DUPFD`/`F_GETFD`/`F_SETFD`/`F_GETFL`/`F_SETFL`/잠금 |
| `fs/exec.c` | 318–327 | `do_execve` 돌아올 수 없는 지점: `close_on_exec` 비트 fd를 `sys_close`, 비트 전체 0 |
| `kernel/fork.c` | 81, 120–128 | `*p = *current`(`filp`·`close_on_exec` 복사), 각 `filp[i]->f_count++`, `pwd/root/executable`의 `i_count++` |
| `kernel/exit.c` | 115–123 | `do_exit`: 모든 fd `sys_close`, `pwd/root/executable` `iput` |
| `fs/read_write.c` | 25–53 | `sys_lseek()` — `IS_SEEKABLE`, `i_pipe` → `-ESPIPE`, origin 0/1/2 |
| `fs/read_write.c` | 55–81 | `sys_read()` — 종류별 분기 |
| `fs/read_write.c` | 83–103 | `sys_write()` |
| `fs/file_dev.c` | 25, 30–32, 60–63, 84–88 | `file_read`/`file_write`의 `f_pos` 사용·갱신, `O_APPEND` |
| `fs/char_dev.c` | 21–25 | `rw_ttyx` — `pos`를 쓰지 않음 |
| `include/sys/stat.h` | 6–18 | `struct stat` |
| `fs/stat.c` | 15–56 | `cp_stat()`, `sys_stat()`, `sys_fstat()` |
| `fs/pipe.c` | 71–111 | `sys_pipe()` — 참조만(`f_mode` 1/2, 16회차) |
| `fs/inode.c` | 223, 234 | `get_empty_inode`의 `memset`(pipe inode `i_dev=0`), `get_pipe_inode`의 `i_size = 페이지 주소` |
| `init/main.c` | 173–175, 179–184, 195–199 | init의 `open("/dev/tty0")`+`dup(0)`×2 → fd 0/1/2, `/etc/rc`를 fd 0으로, 로그인 셸 직전의 재구성 |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 1 (`file_table` 슬롯 한 개)**: `비어 있음`(`f_count=0`) → `예약`(`sys_open:156` `filp[fd]=f; f_count++`, `f_inode` 아직 이전 값) → [`open_namei` 실패 → `filp[fd]=NULL; f_count=0`(`158–159`), tty 특례 실패(`171–173`) → 비어 있음] → `열림`(`179–183`: `f_mode=i_mode, f_flags, f_count=1, f_inode, f_pos=0`) → `공유`(`f_count≥2`: `dupfd:32`, `fork.c:121–122`) → `감소`(`sys_close:204`) → `해제`(`f_count`가 0이 되는 `close`에서 `iput(f_inode)` `206`) → 비어 있음. 변경 데이터: `f_count`, `f_pos`, `f_inode->i_count`. 유지 조건: `f_count>0`이면 `sys_open`(`153`)·`sys_pipe`(`pipe.c:80`)가 재사용하지 않음.
- **상태 변화도 2 (한 프로세스의 fd 표: `cmd > out` 리다이렉션)**: 상태 = `filp[0..3]`이 가리키는 슬롯과 각 `f_count`. `[T,T,T,-]`(T=tty 슬롯) → `open("out")` → `[T,T,T,O]`(O.f_count=1) → `fork` → 자식 `[T,T,T,O]`(T·O의 `f_count` +1) → 자식 `dup2(3,1)`: 내부 `sys_close(1)`(T −1) → `dupfd(3,1)`(O +1) → `[T,O,T,O]` → `close(3)` → `[T,O,T,-]` → `execve`(close_on_exec 비트 없음 → 그대로) → `echo`의 `write(1,…)`가 O로 → 종료 시 `do_exit`가 모두 `sys_close`. 전환 원인·변경 데이터(`filp[]`, `f_count`, `close_on_exec`)·유지 조건(`filp[1]`이 바뀌어도 `f_pos`는 O의 것 하나).
- **모드·선택지 비교 1 (범위: `open()` 접근 모드 `O_ACCMODE` 2비트의 값 전부)**: `O_RDONLY`(0), `O_WRONLY`(1), `O_RDWR`(2), `3`(정의되지 않은 조합) — `ACC_MODE` 표 `"\004\002\006\377"`(`namei.c:21`)가 네 값에 각각 `MAY_READ`/`MAY_WRITE`/둘 다/`0377`로 대응.
- **모드·선택지 비교 2 (범위: `include/fcntl.h:11–17`의 나머지 플래그 전부)**: `O_CREAT`, `O_EXCL`, `O_NOCTTY`, `O_TRUNC`, `O_APPEND`, `O_NONBLOCK`(=`O_NDELAY`). 커널이 검사하는 위치(`open_namei`/`file_write`), 저장만(`fcntl:67–68`), 무시(`fcntl.h:6`).
- **모드·선택지 비교 3 (범위: `sys_fcntl`의 `cmd` 값 전부, `fcntl.h:23–30` + default)**: `F_DUPFD`(0), `F_GETFD`(1), `F_SETFD`(2), `F_GETFL`(3), `F_SETFL`(4), `F_GETLK`/`F_SETLK`/`F_SETLKW`(5–7), 그 외. 각각 읽고 쓰는 대상(`filp[]`, `close_on_exec` 비트, `f_flags`)과 반환값.
- **모드·선택지 비교 4 (범위: 새 fd를 만드는 커널 경로 전부)**: `sys_open`(`sys_creat` 포함), `dupfd`(`dup`/`dup2`/`F_DUPFD`), `sys_pipe`, `copy_process`(fork). 열: 새 `file_table` 슬롯 여부, fd 번호 규칙, `f_pos` 공유 여부, 새 fd의 `close_on_exec`, `f_count` 변화.
- **모드·선택지 비교 5 (범위: `sys_lseek`의 결과 경우 전부)**: 검사 순서대로 — 잘못된 fd/`f_inode` 없음/`IS_SEEKABLE` 거짓(`-EBADF`, `30–32`), `i_pipe`(`-ESPIPE`, `33–34`), origin 0/1/2(음수 결과면 `-EINVAL`), 그 외 origin(`-EINVAL`). 파일 종류별 실제 결과: 디스크 위 일반 파일·디렉터리(정상), 디스크 위 tty 장치 파일(성공하나 `rw_ttyx`가 `pos`를 무시), pipe(`i_dev=0`이라 `IS_SEEKABLE(0)` 거짓 → `-EBADF`, `-ESPIPE`에 도달하지 않음).
- **모드·선택지 비교 6 (범위: `sys_read`의 `i_mode` 분기 전부)**: pipe / `S_ISCHR` / `S_ISBLK` / `S_ISDIR`·`S_ISREG` / 그 외(`-EINVAL`). `sys_write`에서는 `S_ISDIR`가 빠지는 차이. pipe 행은 16회차 예고로 회색.
- 혼합 금지: `file_table` 슬롯 상태와 fd 표 상태는 별도 슬라이드. open 플래그·fcntl 명령·lseek 결과는 각각 별도 비교 표.

## 120분 운영안
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–02 | 4 | 핵심 질문과 지도 |
| 03–08 | 16 | 사용자 예제 1(fork와 f_pos), 3단 구조, `struct file`·`task_struct` 필드, 카운트 표, 래퍼와 번호 |
| 09–16 | 22 | `sys_open` 두 장, `file_table` 슬롯 상태도, 접근 모드·플래그 비교, 시연 A |
| 17–23 | 20 | `sys_close`, `dup`/`dup2`/`fcntl`과 비교, `close_on_exec`, fork·exit, 새 fd 경로 비교 |
| 24–25 | 8 | 사용자 예제 1의 답과 시연 B (`file_table` 덤프) |
| 26–33 | 22 | `lseek`과 비교, `sys_read`/`sys_write` 분기와 비교, `f_pos`와 `O_APPEND`, `stat`/`fstat`, `open.c` 나머지, init의 fd 0/1/2 |
| 34–37 | 12 | 사용자 예제 2(`dup2` 리다이렉션), fd 표 상태도, 시연 C |
| 38–40 | 8 | 질문의 답, 현대 비교, 흔한 오해 |
| 41–42 | 6 | 이해 확인과 정리 |
| 예비 | 2 | 질의응답 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 15. 파일 디스크립터의 의미론 | 제목과 핵심 질문. 부제: "14회차는 이름 → inode → 블록(디스크 쪽), 오늘은 fd → 열린 파일 → inode(프로세스 쪽)". | 제목 |
| 02 | 20회차 지도 — 15회차 위치 | 20회차 표. 14(inode·경로) 위에 15(fd)가 올라가고 16(파이프와 리다이렉션)·18(세션)이 오늘의 `dup2`·fd 상속을 그대로 씀. 07회차 `copy_process`와 10회차 `do_execve`, 11회차 `do_exit`의 fd 관련 줄을 화살표로. | 지도 |
| 03 | 사용자 예제 1: fork 전 open vs fork 후 open | 수업용 lab 추가 프로그램(원본 src 아님) `fdshare.c`: (가) `fd=open("/etc/rc",O_RDONLY); if(!fork()){read(fd,&c,1);read(fd,&c,1);_exit(0);} wait(&st); printf("A: %d\n",(int)lseek(fd,0,SEEK_CUR));` (나) `if(!fork()){fd2=open("/etc/rc",O_RDONLY);read(fd2,&c,1);read(fd2,&c,1);_exit(0);} wait(&st); fd3=open("/etc/rc",O_RDONLY); printf("B: %d\n",(int)lseek(fd3,0,SEEK_CUR));`. 청중에게 A, B 값을 먼저 예측하게 함(정답 A=2, B=0은 24장에서 공개). | 코드 |
| 04 | 무엇이 복사되고 무엇이 공유되는가 | 질문을 세 층으로 나눔: fd 번호(프로세스마다), 열린 파일(위치 `f_pos`를 가짐), inode(파일 자체). "fork는 첫 층을 복사하고, 둘째 층은 포인터만 복사한다"를 가설로 제시하고 이후 소스로 확인할 것을 예고. | 배경 |
| 05 | 세 개의 표 | 그림: 프로세스마다 `filp[20]`(`sched.h:102`) → 시스템 전체 `file_table[64]`(`file_table.c:9`) → `inode_table[32]`(14회차) → 디스크. 두 프로세스가 같은 `file_table` 칸을 가리키는 경우(fork·dup)와 서로 다른 칸이 같은 inode를 가리키는 경우(각자 open)를 한 그림에. | 배경 |
| 06 | 코드: struct file과 task_struct의 파일 필드 | `fs.h:116–122` `struct file`: `f_mode`, `f_flags`, `f_count`, `f_inode`, `f_pos`. `sched.h:97–102`: `umask`, `pwd`, `root`, `executable`, `close_on_exec`(비트마스크, 비트 i = fd i), `filp[NR_OPEN]`. `NR_OPEN 20`·`NR_FILE 64`(`fs.h:43–45`). `f_pos`가 `struct file`에 있고 `filp[]`나 inode에 없다는 점을 강조. | 코드 |
| 07 | 카운트 표: 누가 올리고 누가 내리는가 | 표 2단. `f_count` ↑: `sys_open:156/181`, `dupfd:32`, `fork.c:121–122`, `sys_pipe`(`pipe.c:81`); ↓: `sys_close:204`(0이면 `iput` `206`), `do_exit`·`do_execve`는 `sys_close` 경유. `i_count` ↑: `open_namei`의 `iget`/`new_inode`(열린 파일 하나당 1), `fork.c:123–128`(`pwd/root/executable`만); ↓: 마지막 `close`의 `iput`, `exit.c:118–123`. **fork는 열린 파일의 `i_count`를 올리지 않는다**(`f_count`만). | 배경 |
| 08 | 사용자에서 커널까지: 래퍼와 번호 | `lib/open.c:11–25`(가변 인자 `mode`를 `va_arg`로 EDX에), `lib/dup.c:10`, `lib/close.c:10`의 `_syscall1`. 번호 표: read 3, write 4, open 5, close 6, stat 18, lseek 19, fstat 28, dup 41, fcntl 55, dup2 63(`unistd.h`). 음수 반환 → `errno` 변환은 05회차 규칙 그대로. | 코드 |
| 09 | 코드: sys_open (1) 슬롯 확보 | `open.c:138–156`. `mode &= 0777 & ~umask`(`144`), `filp[]`에서 **가장 작은** 빈 fd(`145–147`), 없으면 `-EINVAL`(`148–149`; `-EMFILE` 아님), `close_on_exec &= ~(1<<fd)`(`150`), `file_table`에서 `f_count==0` 칸(`151–155`), `(current->filp[fd]=f)->f_count++`를 **먼저** 해서 칸을 예약(`156`). | 코드 |
| 10 | 코드: sys_open (2) 이름 → inode, 칸 채우기 | `open.c:157–185`. `open_namei`(14회차) 실패면 예약 되돌림(`157–161`). tty 특례(`162–175`): major 4이고 세션 리더이며 tty 없음 → 제어 터미널로 등록(18회차), major 5(`/dev/tty`)인데 tty 없음 → `-EPERM`. 블록 장치면 `check_disk_change`. `f_mode=i_mode`(`179`), `f_flags=flag`, `f_count=1`, `f_inode`, `f_pos=0` → `return fd`. | 코드 |
| 11 | 상태 변화도: file_table 슬롯 | 상태: 비어 있음 / 예약(`f_count=1`, 내용 미설정) / 열림 / 공유(`f_count≥2`) / 해제 중. 전환 원인: `sys_open:156`, `157–161` 실패 되돌림, `179–184`, `dupfd:32`, `fork.c:122`, `sys_close:204–206`. 변경 데이터: `f_count`, `f_pos`, `f_inode`와 그 `i_count`. 유지 조건: `f_count>0`이면 재사용 안 함. | 상태도 |
| 12 | 비교: 접근 모드 (범위: O_ACCMODE 값 4가지 전부) | 표. `O_RDONLY`(0) → `MAY_READ`(4); `O_WRONLY`(1) → `MAY_WRITE`(2); `O_RDWR`(2) → 6; `3` → `0377`(모든 비트 요구 → root가 아니면 사실상 거부, `permission:51`의 `suser()`면 통과). 근거 `namei.c:21` `ACC_MODE`와 `permission`(`40–54`)의 `(mode & mask & 7) == mask`. 그리고 `f_mode`에는 `i_mode`가 저장되는 0.11 특이점(`open.c:179`): 접근 모드는 open 시점에만 검사되고 `sys_read`/`sys_write`는 pipe가 아니면 다시 보지 않음(`read_write.c:66–67`, `93–94`). | 비교 |
| 13 | 코드: open_namei의 플래그 쪽 | 14회차에서 이름 쪽을 본 함수의 나머지 줄: `O_TRUNC`인데 접근 모드 없으면 `O_WRONLY` 강제(`namei.c:346–347`; 그래서 `creat`=`O_CREAT\|O_TRUNC`(`open.c:189`)가 쓰기 가능), `namelen==0`(디렉터리 자체)은 플래그가 없을 때만 허용(`352–359`), 엔트리 있음: `O_EXCL`이면 `-EEXIST`(`396–397`, `O_CREAT` 없이도), 디렉터리를 쓰기로 열면 `-EPERM`(`400–404`), `permission(inode, ACC_MODE(flag))`, `O_TRUNC`면 `truncate`(`406–407`, 14회차). | 코드 |
| 14 | 비교: 나머지 open 플래그 (범위: fcntl.h:11–17 전부) | 표. `O_CREAT`: `open_namei:362`, 없으면 생성. `O_EXCL`: `396`, 있으면 `-EEXIST`. `O_TRUNC`: `346`, `406–407`. `O_APPEND`: `file_write:60–61, 85`, `fcntl:67–68`. `O_NONBLOCK`/`O_NDELAY`: `fcntl:67–68`이 저장만 하고 어디서도 검사 안 함. `O_NOCTTY`: 어디서도 참조 안 함(`fcntl.h:6` 주석, `open.c:165`의 tty 등록은 플래그와 무관). 각 행에 "커널이 검사함/저장만/무시" 표시. | 비교 |
| 15 | 시연 A 계획: sys_open과 fd 슬롯 | 중단점 `sys_open`, `open.c:184`(lab 줄 번호 확인). 게스트에서 `cat /etc/rc`. 관찰: 진입 `p/o flag`, `p current->filp[0]`, `[1]`, `[2]`(같은 tty 슬롯 주소), `open.c:184`에서 `p fd`, `p f - file_table`, `p *f`(`f_count=1`, `f_pos=0`, `f_flags`, `f_inode->i_num`). | 시연 |
| 16 | 시연 A 캡처 | GDB 로그: `filp[0]==filp[1]==filp[2]`(init의 `dup`으로 같은 칸), `fd=3`, `f - file_table`=슬롯 번호, `*f`. 각주: lab/ QEMU i386 + GDB, 원본 미수정; 슬롯 번호와 inode 번호는 실행마다·이미지마다 다름. | 캡처 |
| 17 | 코드: sys_close | `open.c:192–208`. `fd>=NR_OPEN`이면 `-EINVAL`, `close_on_exec` 비트를 **먼저** 지움(`198`), 빈 fd면 `-EINVAL`(`199–200`; `-EBADF` 아님), `filp[fd]=NULL`, `f_count==0`이면 panic, `--f_count`가 0이 아닐 때는 그대로 반환(`204–205`) — 다른 fd·프로세스가 아직 쓰는 중. 0이 되면 `iput(f_inode)`(`206`). `f_inode`·`f_pos`는 지우지 않고 남겨 둠. | 코드 |
| 18 | 코드: dupfd, dup, dup2 | `fcntl.c:18–34` `dupfd(fd,arg)`: `fd` 유효성(`-EBADF`), `arg>=NR_OPEN`이면 `-EINVAL`, `arg`부터 위로 가장 작은 빈 fd, 없으면 `-EMFILE`, 새 fd의 `close_on_exec` 지움(`31`), `filp[arg]=filp[fd]; f_count++`(`32`) — **새 `file_table` 칸을 만들지 않음**. `sys_dup`=`dupfd(fd,0)`(`42–45`). `sys_dup2`=`sys_close(newfd); dupfd(oldfd,newfd)`(`36–40`): 검사 없이 먼저 닫으므로 `dup2(3,3)`은 fd 3을 닫고 `-EBADF`, `oldfd`가 잘못돼도 `newfd`는 이미 닫힘. | 코드 |
| 19 | 코드: sys_fcntl | `fcntl.c:47–75`. 공통 `-EBADF` 검사(`51–52`). `F_DUPFD` → `dupfd(fd,arg)`. `F_GETFD` → `(close_on_exec>>fd)&1`. `F_SETFD` → `arg&1`로 비트 설정/해제. `F_GETFL` → `f_flags`(접근 모드 포함 open 때 값 그대로). `F_SETFL` → `O_APPEND\|O_NONBLOCK` 두 비트만 교체(`67–68`). 잠금 3종과 default → `-1`(음수 errno가 아니라 리터럴 -1). 헤더 주석의 뒤바뀜(`fcntl.h:24–26`, `32`)을 "주석보다 코드" 예로. | 코드 |
| 20 | 비교: fcntl 명령 (범위: cmd 0–7 + default 전부) | 표 8행: `F_DUPFD`(0) 새 fd / `F_GETFD`(1) 비트 읽기 / `F_SETFD`(2) 비트 쓰기 / `F_GETFL`(3) `f_flags` 읽기 / `F_SETFL`(4) `O_APPEND`·`O_NONBLOCK`만 / `F_GETLK`(5) / `F_SETLK`(6) / `F_SETLKW`(7) → `-1` / 기타 → `-1`. 열: 대상(프로세스의 `close_on_exec` vs 공유되는 `f_flags`), 반환값, fork·dup 후 다른 쪽에 보이는가(`f_flags`는 공유 칸이라 보임, `close_on_exec`는 fd별이라 안 보임). | 비교 |
| 21 | close_on_exec: 비트 하나의 일생 | 다섯 곳을 한 줄씩: 해제 `sys_open:150`, `sys_close:198`, `dupfd:31`; 설정·해제 `fcntl F_SETFD:58–63`; 적용 `do_execve:324–327`(비트가 선 fd를 `sys_close`한 뒤 마스크 전체 0, 돌아올 수 없는 지점 `318` 이후). fork에서는 `*p = *current`(`fork.c:81`)로 마스크가 그대로 복사됨. "exec가 실패하면 fd는 닫히지 않는다"(`318` 이전 실패 경로). | 코드 |
| 22 | 코드: fork의 filp 복사와 exit의 close | `fork.c:81` 구조체 통째 복사 → `filp[]` 포인터 20개가 같은 칸을 가리킴 → `120–122` 각 칸 `f_count++` → `123–128` `pwd/root/executable` `i_count++`. 반대쪽 `exit.c:115–117` 모든 fd `sys_close`, `118–123` `iput` 세 번. 07회차·11회차 슬라이드의 같은 줄을 작게 재인용. | 코드 |
| 23 | 비교: 새 fd를 만드는 경로 (범위: 커널 경로 전부) | 표 4행: `sys_open`(+`sys_creat`) — 새 칸, 가장 작은 fd, `f_pos=0` 독립, `close_on_exec` 0 / `dupfd`(`dup`·`dup2`·`F_DUPFD`) — 칸 공유, `arg` 이상 가장 작은 fd, `f_pos` 공유, 0 / `sys_pipe` — 새 칸 2개, 작은 순 2개, 독립(16회차) / `copy_process` — 칸 공유, fd 번호 그대로, `f_pos` 공유, 부모 비트 그대로. 열 끝: `f_count` 변화(+1 / +1 / 1씩 / 칸마다 +1). | 비교 |
| 24 | 사용자 예제 1의 답 + 시연 B 계획 | A=2: (가)에서 자식의 `filp[3]`은 부모와 같은 칸 → `file_read`가 `filp->f_pos += chars`(`file_dev.c:32`) → 부모가 `lseek(fd,0,SEEK_CUR)`(`read_write.c:40–42`)로 2를 봄. B=0: (나)는 각자 `sys_open` → 다른 칸, 같은 inode(`i_count` 2). 시연 B: 중단점 `sys_read if fd==3`, `sys_lseek`; GDB 사용자 명령 `fdump`(아래 강사 시연)로 `file_table`의 사용 중 칸 출력. | 시연 |
| 25 | 시연 B 캡처: file_table 덤프 | (가) 자식의 첫 `sys_read`: `/etc/rc` 칸 `cnt=2 pos=0`; 두 번째: `pos=1`; 부모 `sys_lseek`: `cnt=1 pos=2`(자식 종료로 감소). (나) 부모 `sys_lseek`: 다른 칸 번호, `pos=0`, 같은 `ino`. 각주: lab/ QEMU, 원본 미수정, `fdshare.c`는 수업용 추가 프로그램, 슬롯 번호는 실행마다 다름. 실패 시 사전 캡처(기존 기록). | 캡처 |
| 26 | 코드: sys_lseek | `read_write.c:25–53`. 검사 `fd`·`f_inode`·`IS_SEEKABLE(MAJOR(f_inode->i_dev))`(`30–32`) — 장치 파일 자신이 아니라 **inode가 놓인 장치**의 major를 봄(`fs.h:24`, 1~3). `i_pipe`면 `-ESPIPE`(`33–34`). origin 0: `offset<0`이면 `-EINVAL`; 1: `f_pos+offset<0`이면 `-EINVAL`; 2: `i_size+offset`; 그 외 `-EINVAL`. 반환값 = 새 `f_pos`. `i_size`를 넘어도 허용 → 그 뒤 `write`가 구멍을 만듦(14회차). | 코드 |
| 27 | 비교: lseek 결과 (범위: 검사 분기 전부 × 파일 종류) | 표. 행: 잘못된 fd → `-EBADF` / 일반 파일·디렉터리(루트 디스크, major 3) → origin별 정상 / tty 장치 파일 `/dev/tty0`(inode는 루트 디스크) → 성공하나 `rw_ttyx`가 `pos`를 쓰지 않아 무의미(`char_dev.c:21–25`) / pipe → `i_dev=0`(`inode.c:223` memset)이라 `IS_SEEKABLE(0)` 거짓 → **`-EBADF`**, `33–34`의 `-ESPIPE`에는 도달하지 않음(코드 추론, 시연 확인 대상) / origin 3 이상 → `-EINVAL`. | 비교 |
| 28 | 코드: sys_read / sys_write 분기 | `read_write.c:55–81`, `83–103`. 공통 검사(잘못된 fd는 `-EINVAL`, `60–61`) → `i_pipe`(`f_mode&1`/`&2`: pipe만 `sys_pipe`가 1/2를 넣음) → `S_ISCHR`(→`rw_char`, 17회차) → `S_ISBLK`(→`block_read`, 13회차) → `S_ISDIR\|\|S_ISREG`(읽기만; `count`를 `i_size - f_pos`로 자름, `73–76`) → `file_read`. 쓰기는 `S_ISREG`만 `file_write`. 모든 분기가 `&file->f_pos` 또는 `file`을 넘김 = 위치는 열린 파일 칸의 것. `inode->i_zone[0]`이 장치 파일에서는 장치 번호라는 재사용. | 코드 |
| 29 | 비교: 파일 종류별 read/write 경로 (범위: sys_read의 분기 전부) | 표. pipe(`i_pipe`): `read_pipe`/`write_pipe`, `f_mode&1/&2` 검사 — 회색 + "16회차". 문자 장치: `rw_char(READ/WRITE, i_zone[0], …)`. 블록 장치: `block_read/block_write`(버퍼 캐시 직접). 디렉터리: 읽기만 `file_read`, 쓰기는 `-EINVAL`. 일반 파일: `file_read/file_write`. 그 외: `printk` + `-EINVAL`. 각 행에 소스 줄(`read_write.c:66–80`, `93–102`)과 "`f_pos`를 쓰는가" 열(tty는 안 씀). | 비교 |
| 30 | 코드: f_pos와 O_APPEND | `file_dev.c:25`(`f_pos/BLOCK_SIZE`로 블록), `30–32`(`f_pos += chars`), `60–63`(`O_APPEND`면 `pos=i_size`), `84–88`(`O_APPEND`가 **아니면**만 `f_pos=pos`). 결론: `O_APPEND` 쓰기 뒤 `f_pos`는 그대로라 `lseek(fd,0,SEEK_CUR)`이 늘지 않음; 57–58 주석("many processes … madness")이 말하는 경합. `F_SETFL`로 바꾼 `O_APPEND`는 같은 칸을 공유하는 모든 fd에 즉시 적용. | 코드 |
| 31 | 코드: stat과 fstat | `stat.c:15–34` `cp_stat`: inode → `struct stat`(`sys/stat.h:6–18`) 11개 필드를 임시 구조체에 채워 `put_fs_byte`로 복사; `st_rdev = i_zone[0]`(`27`)은 일반 파일에서는 첫 데이터 블록 번호. `sys_stat`(`36–45`) = `namei` → `cp_stat` → `iput`(경로, 14회차; `namei`가 `i_atime`을 갱신해 inode를 더럽힘). `sys_fstat`(`47–56`) = `filp[fd]->f_inode` → `cp_stat`(fd, 참조 수 변화 없음). 같은 파일을 두 방법으로 본 결과가 같은 `st_ino`. pipe에 `fstat`하면 `st_mode=0`, `st_size`=버퍼 페이지 주소(`inode.c:234`, 코드 추론, 16회차). | 코드 |
| 32 | fs/open.c의 나머지: 이름으로 inode 속성 바꾸기 | 표 한 장. `sys_access`(`47–73`): **실제** uid/gid로 검사, 그룹 일치 때도 `>>= 6`(`60`, 원본 버그), root는 실행 비트가 하나라도 있으면 허용(`69–71`). `sys_chmod`(`105–119`): 소유자(euid) 또는 root, 하위 12비트만. `sys_chown`(`121–136`): root만. `sys_chdir`/`sys_chroot`(`75–103`): `pwd`/`root`를 `iput` 후 교체(`i_count` 이동). `sys_utime`(`24–41`), `sys_umask`(`kernel/sys.c:230–236`, `& 0777`, 옛 값 반환), `sys_ustat`(`19–22`, `-ENOSYS`). 모두 `namei` 경로이고 fd를 쓰지 않음 — "fd 쪽이 아니라 이름 쪽"이라 짧게. | 비교 |
| 33 | init이 fd 0/1/2를 만드는 방법 | `main.c:173–175`: `open("/dev/tty0",O_RDWR,0)` → 빈 표이므로 fd 0, `dup(0)` 두 번 → fd 1, 2(같은 칸, `f_count=3`). `179–184`: 첫 자식이 `close(0)` 후 `open("/etc/rc")` → 가장 작은 빈 fd = 0 → `/etc/rc`가 셸의 표준 입력(이것이 rc 스크립트 실행 방식). `195–199`: 로그인 셸 자식은 `close` 세 번 + `setsid`(18회차) 후 같은 세 줄을 반복. "가장 작은 빈 번호" 규칙(`open.c:145–147`, `fcntl.c:24–28`)이 리다이렉션의 열쇠. | 코드 |
| 34 | 사용자 예제 2: dup2로 `> out` 만들기 | 수업용 lab 추가 프로그램(원본 src 아님) `redir.c`: `fd=open("/tmp/out",O_WRONLY\|O_CREAT\|O_TRUNC,0644); if(!fork()){ dup2(fd,1); close(fd); execve("/bin/echo",av,ev); _exit(127);} close(fd); wait(&st);` 실행 후 `cat /tmp/out`. 변형 두 줄: `dup2` 대신 `close(1); dup(fd);`(가장 작은 빈 번호 규칙), `fcntl(fd,F_SETFD,1)`을 넣으면 `close(fd)`를 빼도 exec 후 fd 3이 사라짐. 16회차의 `ls \| wc`는 여기서 `open` 대신 `pipe`를 쓰는 것뿐이라고 예고. | 코드 |
| 35 | 상태 변화도: 리다이렉션 중 fd 표 | 상태 = 자식의 `filp[0..3]`과 칸별 `f_count`: `[T,T,T,O]`(fork 직후, O=2) → `dup2(3,1)` 안 `sys_close(1)` `[T,-,T,O]`(T −1) → `dupfd(3,1)` `[T,O,T,O]`(O=3) → `close(3)` `[T,O,T,-]`(O=2) → `execve` (비트 없음, 표 유지) → `echo`의 `write(1)` → O의 `f_pos` 증가 → 자식 `do_exit` (O=1) → 부모 `close(fd)` (O=0 → `iput`). 전환 원인(`fcntl.c:38`, `32`, `open.c:204`, `exec.c:324–327`), 변경 데이터, 유지 조건(fd 1을 바꿔도 프로그램 `echo`는 모름). | 상태도 |
| 36 | 시연 C 계획: dup2 리다이렉션 | 중단점 `sys_dup2`, `dupfd`, `sys_close`. 게스트에서 `redir`(또는 게스트 셸 `echo hi > /tmp/out` — 셸이 `dup2`/`fcntl(F_DUPFD)`/`close+dup` 중 무엇을 쓰는지는 lab에서 확인). 관찰: `sys_dup2` 진입 `p oldfd`, `p newfd`, `p current->filp[1]`; `dupfd` 반환 직전 `p current->filp[1] == current->filp[3]`; `fdump`로 칸별 `cnt`. | 시연 |
| 37 | 시연 C 캡처 | GDB 로그: `filp[1]`이 tty 칸 주소 → `/tmp/out` 칸 주소로 바뀜, `/tmp/out` 칸 `cnt` 2→3→2, tty 칸 `cnt` 1 감소. 게스트 화면: 콘솔에는 출력 없음, `cat /tmp/out` → `hi`. 각주: lab/ QEMU, 원본 미수정, `redir.c`는 수업용 추가 프로그램. 실패 시 사전 캡처(기존 기록). | 캡처 |
| 38 | 질문의 답: fork 뒤 read 위치 | 한 장 그림: 부모 `filp[3]`·자식 `filp[3]` → 같은 `file_table[i]`(`f_count=2`, `f_pos` 하나) → `inode_table[j]`(`i_count=1`). 근거 체인: `fork.c:81`(포인터 복사) → `120–122`(`f_count++`) → `read_write.c:77` → `file_dev.c:32`(`f_pos` 갱신). 대조: 각자 `open`은 칸 2개(`f_pos` 2개), inode 하나(`i_count=2`). 같은 원리로 `dup`/`dup2`도 위치를 공유. | 정리 |
| 39 | 현대 커널과의 차이 (짧게) | 고정 `filp[20]`·`file_table[64]` → 동적 `files_struct`·`fdtable`, `struct file` 동적 할당; `close_on_exec` 32비트 마스크 → fd 비트맵; `f_mode`에 `i_mode` → `FMODE_READ/WRITE`로 매 read/write 검사; `dup2(fd,fd)`는 POSIX대로 fd 반환; pipe `lseek` → `-ESPIPE`; `O_NONBLOCK`·`O_CLOEXEC`·`F_SETLK` 실제 동작; `pread`/`pwrite`로 공유 `f_pos` 우회. 19회차에서 다시. | 배경 |
| 40 | 흔한 오해 | (1) "fd는 파일이다" — 프로세스 표의 인덱스일 뿐, 위치는 `struct file`에 있다. (2) "fork하면 파일을 다시 연다" — 칸을 공유하고 `f_count`만 올린다. (3) "`close`하면 파일이 닫힌다" — `f_count`가 0이 될 때만 `iput`. (4) "`f_mode`가 읽기/쓰기 권한" — 0.11은 `i_mode` 사본. (5) "`dup2(fd,fd)`는 아무 일도 안 한다" — 0.11에서는 fd를 닫는다. | 배경 |
| 41 | 이해 확인 (정답 포함) | 아래 4문항. | 질문 |
| 42 | 정리와 다음 회차 | 세 표·두 카운트·`close_on_exec` 다섯 곳·"가장 작은 빈 번호" 규칙 한 장. 다음 16회차: "`ls / \| wc`에서 `ls`의 출력은 어떻게 `wc`의 입력이 되는가?" — 오늘의 `dup2`와 `fork` 공유에 `sys_pipe`(`pipe.c:71–111`)를 더하면 된다. 오늘 회색으로 둔 `i_pipe` 행과 `f_mode` 1/2가 주인공. | 정리 |

## 강사 시연
공통: `lab/`에서 `make debug`로 QEMU i386 gdbstub를 띄우고 GDB에서 `target remote :1234`, `tools/system` 심볼 로드. lab 심볼은 `_` 접두가 없다(`System.map`: `file_table`, `dupfd`, `sys_dup2`, `sys_lseek`). `src/`와 `lab/`의 `fs/open.c`는 163행에 중괄호가 추가되어 그 뒤 줄 번호가 다를 수 있으므로 `b open.c:184` 같은 줄 중단점은 `list sys_open`으로 먼저 확인한다. 예제 프로그램 `fdshare.c`, `redir.c`는 수업용 lab 추가 프로그램(원본 src 아님): 게스트 gcc 빌드를 기본안으로, 실패 시 호스트 크로스 컴파일 후 `lab/hdc-0.11.img`에 복사, 그래도 안 되면 사전 캡처(기존 기록). 캡처 경로 `materials/15-fd/captures/`.

GDB 사용자 명령(시연 B·C 공통, `.gdbinit`에 미리 넣음):
```
define fdump
  set $i = 0
  while $i < 64
    if file_table[$i].f_count
      printf "slot %2d cnt=%d pos=%d ino=%d mode=%o flags=%o\n", $i, file_table[$i].f_count, file_table[$i].f_pos, file_table[$i].f_inode->i_num, file_table[$i].f_mode, file_table[$i].f_flags
    end
    set $i = $i + 1
  end
end
```

**A. sys_open → fd 슬롯**
- 명령: `b sys_open`, `b open.c:184`(lab 줄 확인), `c`. 게스트 `cat /etc/rc`.
- 관찰: 진입 `p/o flag`(0 = O_RDONLY), `p current->filp[0]`, `p current->filp[1]`, `p current->filp[2]`(같은 주소 기대), 184행에서 `p fd`, `p f - file_table`, `p *f`(`f_count=1`, `f_pos=0`, `f_inode->i_num`).
- 기대 출력: `fd=3`, `f_count=1`, `f_mode`가 `0100644` 같은 `i_mode` 값(접근 모드가 아님).
- 대체: 사전 캡처(기존 기록). `cat` 실행 전 셸의 `execve`가 `sys_open`을 부르지 않으므로 첫 정지가 `/etc/rc`일 것으로 추론하나, 셸 구현에 따라 다른 `open`이 먼저 걸릴 수 있음 → `p flag`와 `x/s` 대신 `open_namei` 반환 inode 번호로 구분.

**B. fork 공유 vs 각자 open — file_table 덤프**
- 명령: `b sys_read if fd>=3`, `b sys_lseek`, `c`. 게스트 `./fdshare`. ((나)의 자식은 (가)에서 연 fd 3을 상속하므로 새 fd는 4다.)
- 관찰: (가) 자식의 `sys_read` 정지마다 `fdump`, `p current->pid`, `p current->filp[3] - file_table`; 부모 `sys_lseek` 정지 시 `fdump`, `p current->filp[3] - file_table`(자식과 같은 값). (나) 자식의 `sys_read`와 부모 `sys_lseek`에서 `p current->filp[fd] - file_table`가 서로 다름, 같은 `ino`.
- 기대 출력: (가) 같은 칸 `cnt=2`, `pos` 0→1→2, 부모 lseek 시 `cnt=1 pos=2`, 화면 `A: 2`. (나) 다른 칸, 부모 칸 `pos=0`, 화면 `B: 0`.
- 대체: 사전 캡처(기존 기록). `sys_read`의 조건 중단점이 느리면 `b file_read`로 바꾸고 `p filp - file_table`, `p filp->f_pos`.

**C. dup2 리다이렉션**
- 명령: `b sys_dup2`, `b dupfd`, `c`. 게스트 `./redir` (또는 `echo hi > /tmp/out`).
- 관찰: `sys_dup2` 진입 `p oldfd`, `p newfd`, `p current->filp[1] - file_table`, `fdump`; `dupfd`에서 `finish` 후 `p current->filp[1] - file_table`(= `filp[3]`의 칸), `fdump`(out 칸 `cnt` +1, tty 칸 −1). 이어 `b sys_close`로 `close(3)` 후 `fdump`.
- 기대 출력: `filp[1]`의 칸 번호가 tty 칸에서 `/tmp/out` 칸으로 바뀜, 게스트 `cat /tmp/out` → `hi`.
- 대체: 사전 캡처(기존 기록). 게스트 셸의 `>`가 `dup2`가 아닌 `fcntl(F_DUPFD)`나 `close`+`dup`이면 `b dupfd` 하나로 세 경로를 모두 잡을 수 있음(셋 다 `dupfd`를 지남).

## 이해 확인 질문과 정답
1. **Q.** `fd=open("f",O_RDONLY)` 후 `fork`, 자식이 `read(fd,buf,10)`으로 10바이트를 읽고 종료했다. 부모의 `lseek(fd,0,SEEK_CUR)`은?
   **A.** 10. `fork`는 `filp[]` 포인터를 복사하고(`fork.c:81`) 칸의 `f_count`만 올린다(`120–122`). `file_read`가 그 칸의 `f_pos`를 늘리고(`file_dev.c:32`), 부모의 `lseek` origin 1은 같은 `f_pos`를 반환한다(`read_write.c:40–42, 52`).
2. **Q.** 0.11에서 `dup2(3,3)`을 호출하면?
   **A.** fd 3이 닫히고 `-EBADF`(사용자에게는 -1, errno 9). `sys_dup2`가 검사 없이 `sys_close(newfd)`부터 하고(`fcntl.c:38`) 이어지는 `dupfd(3,3)`이 빈 `filp[3]`을 보고 `-EBADF`를 반환한다(`20–21`). POSIX는 3을 반환해야 한다.
3. **Q.** `fcntl(fd,F_SETFD,1)` 후 `fork`, 자식만 `execve`했다. 자식과 부모의 fd는 각각 어떻게 되는가?
   **A.** 자식: `copy_process`가 `close_on_exec`를 그대로 복사(`fork.c:81`)하므로 `do_execve`가 그 fd를 `sys_close`(`exec.c:324–326`). 부모: 그대로 열려 있다 — 자식의 `sys_close`는 공유 칸의 `f_count`를 2→1로 내릴 뿐 `iput`하지 않는다(`open.c:204–205`).
4. **Q.** `pipe(p)` 후 `lseek(p[0],0,SEEK_CUR)`의 결과는? `-ESPIPE`인가?
   **A.** 코드상 `-EBADF`. pipe inode는 `get_empty_inode`의 `memset`으로 `i_dev=0`(`inode.c:223`)이고 `get_pipe_inode`는 이를 바꾸지 않으므로 `IS_SEEKABLE(MAJOR(0))`가 거짓(`fs.h:24`) → `read_write.c:30–32`에서 먼저 `-EBADF`; `33–34`의 `-ESPIPE`에는 도달하지 않는다(코드 추론, 시연 B 환경에서 확인 가능).

## 처음 등장하는 용어
- **파일 디스크립터(fd)**: 프로세스의 `filp[]` 인덱스(0~19). 그 자체는 아무 상태도 갖지 않는다.
- **열린 파일(open file, `struct file`)**: `file_table[]`의 한 칸. 위치 `f_pos`, 플래그 `f_flags`, 참조 수 `f_count`, 대상 `f_inode`. POSIX의 "open file description".
- **참조 수(`f_count`)**: 이 칸을 가리키는 `filp[]` 항목 수(프로세스·fd 합계). 0이 되면 `iput`.
- **fd 복제(dup)**: 새 fd 번호가 같은 칸을 가리키게 하는 것. 위치와 플래그를 공유.
- **close-on-exec**: fd별 비트. 설정된 fd는 `execve` 성공 시 닫힌다.
- **리다이렉션**: 프로그램이 모르게 fd 0/1/2가 가리키는 칸을 바꾸는 것(`dup2` 또는 "가장 작은 빈 번호" 규칙).
- **SEEK_SET/SEEK_CUR/SEEK_END**: `lseek` origin 0/1/2 — 시작/현재 위치/`i_size` 기준.
- **umask**: 새 파일 모드에서 지울 권한 비트(`open.c:144`, `namei.c:348`, `namei.c:520`).
- **`struct stat`**: 커널 inode의 사용자용 사본. `stat`은 이름으로, `fstat`은 fd로 얻는다.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `f_mode`에 `i_mode`가 저장된다(`open.c:179`). 현대 커널의 `f_mode`(FMODE_READ 등)와 같다고 말하지 않는다. 읽기/쓰기 허용은 `open_namei`의 `permission` 검사 시점에만 확인되며 이후 `sys_read`/`sys_write`는 pipe 외에는 모드를 다시 보지 않는다. (pipe의 `f_mode` 1/2만 예외, `pipe.c:106–107`.)
- `O_NONBLOCK`과 `O_NOCTTY`는 정의만 있고 커널이 검사하지 않는다(`fcntl.h:6`; `F_SETFL`은 `O_NONBLOCK`을 저장만 함, `fcntl.c:67–68`). "비차단 I/O를 지원한다"고 말하지 않는다.
- `O_EXCL`은 `O_CREAT` 없이도 작동하는 0.11 특이 동작(`namei.c:396`)이다. POSIX 의미로 설명하지 않는다.
- 파일 잠금(`F_GETLK`/`F_SETLK`/`F_SETLKW`)은 구현되지 않았다(`fcntl.c:70–71`, 리터럴 `-1` 반환; 래퍼가 `-res`를 errno로 쓰면 errno=1이 되는 것은 코드 추론). 지원한다고 말하지 않는다.
- `dup2(fd,fd)`가 fd를 그대로 둔다고 말하지 않는다(`fcntl.c:38`).
- fd가 넘칠 때 `open`은 `-EINVAL`(`open.c:148–149`), `dup`은 `-EMFILE`(`fcntl.c:29–30`)로 서로 다르다. 잘못된 fd에 `read`/`write`/`close`는 `-EBADF`가 아니라 `-EINVAL`(`read_write.c:60–61`, `88–89`, `open.c:199–200`)이다. errno를 POSIX 표대로 단정하지 않는다.
- pipe에 대한 `lseek`의 `-ESPIPE` 분기(`read_write.c:33–34`)는 코드상 도달하지 않는다(위 4번). 시연으로 확인하기 전에는 "코드 추론"으로 표시한다.
- `O_APPEND` 쓰기는 `f_pos`를 갱신하지 않는다(`file_dev.c:85–88`). "append 후 위치는 파일 끝"이라고 말하지 않는다.
- `fork`가 열린 파일의 inode `i_count`를 올린다고 말하지 않는다. 올라가는 것은 `f_count`이고, `i_count`는 `pwd/root/executable`만 올린다(`fork.c:120–128`).
- `sys_access`는 실제 uid로 검사하며 그룹 일치 때도 6비트 이동하는 원본 버그가 있다(`open.c:57–60`). 그룹 권한 검사가 정확하다고 말하지 않는다.
- `fcntl.h`의 `F_GETFD`/`F_GETFL`/`FD_CLOEXEC` 주석은 코드와 뒤바뀌어 있다(`fcntl.h:24–26`, `32`). 헤더 주석을 근거로 설명하지 않는다.
- `sys_pipe`는 재사용하는 칸의 `f_flags`를 초기화하지 않는다(`pipe.c:104–107`에 `f_flags` 없음). 16회차에서 다루며 오늘은 pipe 동작을 설명하지 않는다.
- 시연의 슬롯 번호·inode 번호·`f_count` 절댓값(특히 tty 칸)은 실행 중인 프로세스 수와 이미지에 따라 다르다. 증감만 단정한다.

---

# 16. 파이프와 리다이렉션

## 핵심 질문
쓰는 쪽 fd 하나를 닫지 않으면 왜 `read`가 영원히 잠드는가?

## 학습 목표 (3~5개)
1. `pipe → fork → dup2 → close → exec` 순서로 `ls | cnt`를 만드는 사용자 C 코드를 직접 쓰고, 각 호출이 `src/`의 어느 함수(`sys_pipe`, `copy_process`의 `f_count++`, `sys_dup2`, `sys_close`, `do_execve`의 close-on-exec 처리)로 가는지 줄 번호로 추적한다.
2. 파이프의 **두 단계 참조 카운트** — fd 슬롯 → `struct file`(`f_count`: fd·fork·dup 참조 수), `struct file` → 파이프 inode(`i_count`: file 구조체 수, 처음부터 2) — 를 그림으로 그리고, `read_pipe`의 `inode->i_count != 2`(`pipe.c:20`)가 "쓰기용 file 구조체가 해제되었는가"를 뜻한다는 것으로 핵심 질문에 답한다.
3. 페이지 1장짜리 링 버퍼를 `PIPE_HEAD`/`PIPE_TAIL`/`PIPE_SIZE`(`fs.h:58–60`)로 계산하고, 용량이 4096이 아니라 4095인 이유, `i_size`에 페이지 주소를 넣고 `i_zone[0]/[1]`을 HEAD/TAIL로 쓰는 필드 재사용을 설명한다.
4. `read_pipe`/`write_pipe`의 대기·반환 조건을 (버퍼 빈/참) × (상대 존재/부재) 전 조합으로 표에 채우고, 0.11의 특이점 — `read`는 요청 바이트를 다 채우거나 쓰는 쪽이 사라질 때까지 반환하지 않음, 읽는 쪽이 없어도 버퍼가 찰 때까지는 `write`가 성공함, `PIPE_BUF` 원자성 보장·`O_NONBLOCK`·FIFO가 없음 — 을 소스로 보인다.
5. GDB로 `read_pipe`의 `sleep_on`(`pipe.c:22`)에 멈춘 태스크와 파이프 inode의 `i_count`·HEAD·TAIL을 읽고, 마지막 쓰기 fd가 닫힐 때 `iput`(`inode.c:157–165`)이 그 태스크를 깨우는 순간을 관찰한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/unistd.h` | 102, 123 | `__NR_pipe` = 42, `__NR_dup2` = 63 |
| `include/unistd.h` | 225, 248 | `int pipe(int * fildes);`, `int dup2(int oldfd, int newfd);` 선언 (래퍼 본체는 게스트 libc) |
| `include/unistd.h` | 48 | `_PC_PIPE_BUF` 이름만 정의 — pathconf 계열 시스템 콜은 없음 |
| `fs/pipe.c` | 13–39 | `read_pipe` — 17 바깥 루프(count>0), 18–23 빈 버퍼 대기(19 `wake_up`, 20 `i_count != 2`, 21 `return read`, 22 `sleep_on`), 24–28 복사량 결정, 31–35 TAIL 갱신 후 `put_fs_byte` 복사, 37 `wake_up` |
| `fs/pipe.c` | 41–69 | `write_pipe` — 46 빈 공간 0일 때만 대기, 48 독자 검사, 49 `SIGPIPE` 비트, 50 `written?written:-1`, 52 `sleep_on`, 54–65 HEAD 갱신·`get_fs_byte` 복사, 67 `wake_up` |
| `fs/pipe.c` | 71–111 | `sys_pipe` — 78–85 `file_table` 2칸, 86–97 fd 2칸, 98–103 `get_pipe_inode`, 104–107 `f_inode`/`f_pos`/`f_mode`(1=읽기, 2=쓰기), 108–109 `put_fs_long` |
| `fs/inode.c` | 194–226 | `get_empty_inode` — 223 `memset(inode,0,…)`(i_dev=0, i_mode=0), 224 `i_count = 1` |
| `fs/inode.c` | 228–242 | `get_pipe_inode` — 234 `i_size=get_free_page()`, 238 `i_count = 2`, 239 HEAD=TAIL=0, 240 `i_pipe = 1` |
| `fs/inode.c` | 150–166 | `iput` — 157–165 pipe 특례: 158 `wake_up(&inode->i_wait)`, 159 `--i_count`, 161 `free_page(inode->i_size)` |
| `fs/inode.c` | 64–69 | `sync_inodes` — 67 `i_dirt && !i_pipe`만 기록(파이프는 디스크에 안 씀) |
| `include/linux/fs.h` | 24, 33 | `IS_SEEKABLE(x)` = 1~3, `MAJOR(a)` |
| `include/linux/fs.h` | 43, 45 | `NR_OPEN 20`, `NR_FILE 64` |
| `include/linux/fs.h` | 58–64 | `PIPE_HEAD`=`i_zone[0]`, `PIPE_TAIL`=`i_zone[1]`, `PIPE_SIZE`, `PIPE_EMPTY`, `PIPE_FULL`, `INC_PIPE` |
| `include/linux/fs.h` | 93–114 | `struct m_inode` — 96 `i_size`, 100 `i_zone[9]`(unsigned short), 102 `i_wait`, 107 `i_count`, 110 `i_pipe` |
| `include/linux/fs.h` | 116–122 | `struct file` — `f_mode`, `f_flags`, `f_count`, `f_inode`, `f_pos` |
| `include/linux/mm.h` | 4 | `PAGE_SIZE 4096` |
| `fs/read_write.c` | 25–34 | `sys_lseek` — 30–32 `IS_SEEKABLE(MAJOR(i_dev))` 실패 시 `-EBADF`, 33–34 `i_pipe`면 `-ESPIPE` |
| `fs/read_write.c` | 60–67 | `sys_read` — 60–63 공통 검사(count 0이면 0), 66–67 `i_pipe` → `(f_mode&1)?read_pipe:-EIO` |
| `fs/read_write.c` | 88–94 | `sys_write` — 93–94 `(f_mode&2)?write_pipe:-EIO` |
| `fs/read_write.c` | 79–80 | 어느 종류도 아니면 `printk("(Read)inode->i_mode=%06o")` + `-EINVAL` (FIFO 노드가 여기로 옴) |
| `fs/open.c` | 145–156 | `sys_open` — 가장 낮은 빈 fd, `file_table` 빈 칸 (15회차 복습) |
| `fs/open.c` | 192–208 | `sys_close` — 198 close-on-exec 비트 해제, 201 슬롯 NULL, 204 `--f_count`, 206 `iput` |
| `fs/fcntl.c` | 18–34 | `dupfd` — 24–28 `arg` 이상 첫 빈 칸, 32 `f_count++` |
| `fs/fcntl.c` | 36–40 | `sys_dup2` — 38 `sys_close(newfd)` 먼저, 39 `dupfd(oldfd,newfd)` |
| `fs/fcntl.c` | 64–69 | `F_GETFL`/`F_SETFL` — `O_NONBLOCK`을 `f_flags`에 저장만 함 |
| `include/fcntl.h` | 16–17 | `O_NONBLOCK 04000`, `O_NDELAY` |
| `kernel/fork.c` | 120–128 | `copy_process` — 120–122 열린 file마다 `f_count++`, 123–128 pwd/root/executable만 `i_count++` |
| `fs/exec.c` | 322–327 | `do_execve` — 322–323 모든 `sa_handler = NULL`, 324–326 close-on-exec fd만 닫음, 327 비트 초기화 |
| `kernel/exit.c` | 115–117 | `do_exit` — 열린 fd 전부 `sys_close` |
| `kernel/exit.c` | 175–177 | `sys_waitpid` — `exit_code`를 그대로 `stat_addr`에 씀 |
| `kernel/exit.c` | 35–44 | `send_sig` — `signal` 비트만 세움 |
| `kernel/sched.c` | 151–165 | `sleep_on` — 159–160 대기 사슬, 161 `TASK_UNINTERRUPTIBLE`, 163–164 앞 대기자 깨우기 |
| `kernel/sched.c` | 188–194 | `wake_up` — 사슬 머리 하나만 RUNNING, `*p=NULL` |
| `kernel/sched.c` | 117–119 | `schedule` — 시그널로 깨우는 대상은 `TASK_INTERRUPTIBLE`뿐 |
| `kernel/system_call.s` | 101–128 | `ret_from_sys_call` — 119 `call _do_signal` |
| `kernel/signal.c` | 48–61, 94–101 | `sys_signal`(56 `SA_ONESHOT|SA_NOMASK`), `do_signal` 기본 동작 `do_exit(1<<(signr-1))` |
| `include/signal.h` | 25 | `SIGPIPE 13` |
| `include/errno.h` | 20, 24, 48, 51 | `EPERM 1`, `EIO 5`, `ESPIPE 29`, `EPIPE 32`(정의만, 0.11 커널은 반환하지 않음) |
| `include/sys/wait.h` | 13, 15, 18 | `WIFEXITED`, `WEXITSTATUS`, `WIFSIGNALED` |
| `include/sys/stat.h` | 25, 34 | `S_IFIFO`, `S_ISFIFO` — 정의만 |
| `fs/namei.c` | 412–461 | `sys_mknod` — 443 `i_mode = mode` 그대로 저장, 444–445 장치일 때만 `i_zone[0]=dev` |
| `fs/stat.c` | 15–34, 47–56 | `cp_stat`(23 `st_mode=i_mode`, 27 `st_rdev=i_zone[0]`, 28 `st_size=i_size`), `sys_fstat` |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 1 (필수, 슬라이드 24): 파이프 inode 한 개의 생애.**
  `빈 inode_table 칸(i_count 0)` → `[sys_pipe:98 → get_pipe_inode: get_empty_inode 224 i_count=1, 234 페이지 할당, 238 i_count=2, 240 i_pipe=1]` → **생성됨**(i_count 2, 읽기 file f_count 1, 쓰기 file f_count 1, fd 2개, HEAD=TAIL=0) → `[fork: fork.c:122 f_count만 증가]` → **양쪽 열림·공유**(i_count 여전히 2, f_count 읽기 n·쓰기 m) → `[dup2/close: f_count만 증감, 0이 안 되는 한 i_count 불변]` → (같은 상태 유지) → 분기:
  (a) `[쓰기 file의 마지막 fd close → sys_close:204 f_count 0 → 206 iput → 158 wake_up, 159 i_count 2→1]` → **쓰는 쪽 없음**(남은 데이터는 읽히고, 빈 순간 `read_pipe:20–21`이 지금까지 읽은 수/0 반환) /
  (b) `[읽기 file의 마지막 fd close]` → **읽는 쪽 없음**(버퍼가 4095로 찰 때까지 write 성공, 찬 순간 `write_pipe:48–50` SIGPIPE) →
  `[남은 file의 마지막 fd close → iput 159 i_count 1→0 → 161 free_page(i_size), 162–164 i_count/i_dirt/i_pipe=0]` → **해제**(inode 칸·페이지 반납).
  각 화살표에 바뀌는 데이터(`f_count`, `i_count`, `i_wait`, `i_size`)와 유지 조건("i_count는 fd 수가 아니라 file 구조체 수")을 적는다.
- **상태 변화도 2 (슬라이드 16): 링 버퍼 HEAD/TAIL.** 한 시나리오(코드 추론으로 계산, SIZE=`(H-T)&4095`):
  `빈(H=0,T=0,SIZE 0)` → `[write 1000: 62–63]` → `일부 참(H=1000,T=0,SIZE 1000)` → `[read 600: 32–33]` → `일부 참(H=1000,T=600,SIZE 400)` → `[write 3695 = 남은 공간 전부: 1회차 54 연속 구간 4096-1000=3096 → H=4096&4095=0, 2회차 599 → H=599]` → `가득(H=599,T=600,SIZE 4095 — H가 T 바로 앞)` (이때 다음 write는 46에서 대기) → `[read 4095: 1회차 24 연속 구간 4096-600=3496 → T=0, 2회차 599 → T=599]` → `빈(H=599,T=599,SIZE 0)` (이때 다음 read는 18에서 대기). 표시 원칙: H==T는 항상 "빈"으로만 해석되므로 한 칸을 비워 두며, 가득은 SIZE 4095.
- **모드·선택지 비교 1 (필수, 슬라이드 22): 범위 = `read_pipe`/`write_pipe`의 대기·반환 조건 전부** (진입 전 `sys_read`/`sys_write` 검사 포함). 선택지(행):
  - 진입 전: `count==0` → 0 (`read_write.c:62–63`, `90–91`) / 읽기 file로 write·쓰기 file로 read → `-EIO`(67, 94).
  - R1 버퍼 빔 + 쓰는 file 있음(i_count 2) → 19 `wake_up` 후 22 `sleep_on`(UNINTERRUPTIBLE), 깨면 18 재검사.
  - R2 버퍼 빔 + 쓰는 file 없음(i_count≠2) → 21 `return read` (처음이면 0 = EOF).
  - R3 데이터 ≥ 남은 count → 복사 후 37 `wake_up`, count 반환(상대 유무 무관).
  - R4 데이터 < count + 쓰는 file 있음 → 있는 만큼 복사 후 17 루프 → R1로 가서 **잠든다**(부분 반환 없음).
  - R5 데이터 < count + 쓰는 file 없음 → 있는 만큼 복사 후 R2 → 부분 개수 반환.
  - W1 공간 ≥ count + 읽는 file 있음 → 한 번에 복사, count 반환(중간에 잠들지 않음).
  - W2 공간 ≥ count + 읽는 file 없음 → **W1과 똑같이 성공**. 독자 검사는 46의 공간 0 분기 안에만 있다.
  - W3 공간 < count + 읽는 file 있음 → 채울 수 있는 만큼 쓰고, 공간 0이 되면 47 `wake_up`, 52 `sleep_on` → 깨어나 이어 씀(그 사이 다른 writer가 끼어들 수 있음).
  - W4 공간 0(처음부터 또는 W3 도중) + 읽는 file 없음 → 49 SIGPIPE 비트, 50 `written`>0이면 written, 아니면 `-1`(`errno`=1 EPERM). 기본 동작이면 `ret_from_sys_call`에서 `do_exit(0x1000)` → 반환값을 사용자 코드가 보지 못함.
  비교 축: 대기 여부, 반환값, 깨우는 대상, 시그널, 소스 줄.
- **모드·선택지 비교 2 (슬라이드 23): 범위 = fd를 만들고·복제하고·없애는 연산 전부와 두 카운트.** `pipe`(새 file 2개 f_count 1씩, i_count=2) / `fork`(모든 file f_count+1, i_count 불변, `fork.c:120–122`) / `dup`·`dup2`·`F_DUPFD`(f_count+1, dup2는 먼저 newfd close, `fcntl.c:32,38`) / `close`(f_count−1, 0이면 `iput`: i_count−1 + `wake_up`) / `exec`(close-on-exec 표시된 fd만 close, 나머지는 **그대로 상속**, `exec.c:324–327`) / `exit`(전부 close, `exit.c:115–117`). 비교 축: `f_count` 변화, `i_count` 변화, 대기자 깨움 여부, 소스 줄.
- **보조 비교 (슬라이드 27): 범위 = 일반 파일에는 되지만 0.11 파이프에서 다르게 동작하는 연산** — `lseek`(-EBADF; 33–34의 `-ESPIPE`는 도달 불가), `fcntl(F_SETFL, O_NONBLOCK)`(저장만, `pipe.c`는 `f_flags`를 보지 않음), `fstat`(`st_mode`=0, `st_size`=커널 페이지 주소, `st_rdev`=HEAD), 이름 있는 파이프(`mknod` S_IFIFO → 노드는 생기나 `sys_read`의 어느 분기에도 안 걸려 `-EINVAL`).

## 120분 운영안
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–03 | 6 | 핵심 질문, 20회차 지도(15 fd 의미론 뒤, 17 터미널 앞), "끝나지 않는 `ls \| cnt`" 장면 |
| 04–08 | 18 | 사용자 쪽: `pipe()` API, 미니 셸 코드, 호출→커널 진입점 표, 세 프로세스의 fd 표 그림, 리다이렉션 = `dup2` |
| 09–14 | 20 | `sys_pipe`, `get_pipe_inode`, m_inode 필드 재사용, 두 단계 참조 카운트, `close`가 `iput`까지 가는 조건 |
| 15–21 | 24 | 링 버퍼 매크로·상태도 2, `read_pipe`·`write_pipe` 한 줄씩, 원자성, `sleep_on`/`wake_up` 복습 |
| 22–28 | 20 | 비교 1(대기·반환 조건), 비교 2(fd 연산과 두 카운트), 상태도 1(inode 생애), 핵심 질문 추적, SIGPIPE 경로, 파이프에 없는 것들, 자원 정리 |
| 29–36 | 22 | 강사 시연 A/B/C + 캡처 |
| 37–40 | 6 | 질문의 답, 흔한 오해, 현대 커널 1장, 파이프라인 전 경로(19 예고) |
| 41–42 | 4 | 이해 확인 질문, 정리·17 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 16. 파이프와 리다이렉션 | 제목과 핵심 질문 "쓰는 쪽 fd 하나를 닫지 않으면 왜 `read`가 영원히 잠드는가?". 답은 `pipe.c:20`의 숫자 2와 `open.c:204`의 `--f_count` 두 줄에 있다고 예고. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 16 강조. 06(`sleep_on`/`wake_up`), 07(fork의 fd 복사), 12(SIGPIPE 기본 동작), 15(fd→file→inode 3단 구조, `dup2`)에서 오는 선, 17(터미널 I/O)·19(파이프라인 종합)로 가는 선. | 지도 |
| 03 | 끝나지 않는 파이프라인 | 시연 B의 결과 화면 미리보기(캡처 예정, 없으면 "기존 기록" 표기): 같은 프로그램에서 `close(p[1])` 한 줄을 빼면 출력이 오지 않는다. 질문: wc는 어디서, 무엇을 기다리는가? 오늘의 순서: 사용자 코드 → `sys_pipe` → 두 카운트 → 링 버퍼 → 대기 조건 → GDB. | 배경 |
| 04 | 사용자 API: `pipe(int fd[2])` | `unistd.h:225` 선언, `__NR_pipe`=42(102). 성공 시 0, `fd[0]`=읽기 끝, `fd[1]`=쓰기 끝(커널은 `pipe.c:108–109`에서 이 순서로 채움). 실패 시 -1. 반환값 규칙은 05회차 libc 래퍼 복습: 커널이 -1을 돌려주므로(`pipe.c:85,96,102`) `errno`=1(EPERM)이 된다 — ENFILE/EMFILE이 아님. | 코드 |
| 05 | 미니 셸 코드: `ls \| cnt` 손으로 만들기 | 아래 "강사 시연"의 `pipels.c` 전체(약 30줄) — "수업용 lab 추가 프로그램(원본 src 아님)". 왼쪽 자식: `dup2(p[1],1); close(p[0]); close(p[1]); execl(ls)`. 오른쪽 자식: `dup2(p[0],0); close×2; execl(cnt)`. 부모: `close×2; wait×2`. 게스트 이미지에 `wc`가 없어 lab 추가 `cnt`(줄·바이트 수)를 쓴다는 각주. | 코드 |
| 06 | 호출 한 줄 → 커널 함수 | 표: `pipe`→`sys_pipe`(pipe.c:71) / `fork`→`copy_process`(fork.c:120–122 `f_count++`) / `dup2`→`sys_dup2`(fcntl.c:36–40) / `close`→`sys_close`(open.c:192–208) / `execl`→`do_execve`(exec.c:324–327 close-on-exec만 닫음) / `wait`→`sys_waitpid`(exit.c:175–177). "fd를 지우는 커널 경로는 close·exec(표시된 것만)·exit 셋뿐". | 코드 |
| 07 | 세 프로세스의 fd 표 | 그림: 부모·ls·wc의 `filp[0..4]` → `file_table`의 읽기 file(f_mode 1)·쓰기 file(f_mode 2) → 파이프 inode 하나. 단계별 칸: pipe 직후(f_count 1/1) → fork 두 번(3/3) → 자식들의 dup2(4/4) → 각자 close 두 번(1/1 — wc의 fd0, ls의 fd1) → 부모 close(1/1 유지). 마지막 칸에서 쓰기 file의 f_count 1 = ls의 fd1 하나뿐임을 강조. | 배경 |
| 08 | 리다이렉션은 `dup2` 하나 | 셸의 `> out`, `< in`, `\|`는 모두 "fd 0/1 자리에 다른 file을 꽂는 것". `sys_dup2` = `sys_close(newfd)`(fcntl.c:38) + `dupfd`(18–34, `arg` 이상 첫 빈 칸이므로 방금 비운 newfd가 선택됨, 32 `f_count++`). 함정: `oldfd==newfd`면 38에서 먼저 닫혀 39가 `-EBADF` — fd가 사라진다(15회차 연결). | 코드 |
| 09 | `sys_pipe` (1): file 두 칸 | `pipe.c:78–85`. `f_count==0`인 칸을 찾으며 바로 `f_count++`(81)로 예약 → 한 칸만 찾았으면 되돌리고(82–83) -1. "file 구조체 = 열림 하나 = 위치·모드를 가진 객체"(15회차). `NR_FILE`=64(fs.h:45): 파이프 하나가 2칸 소비. | 코드 |
| 10 | `sys_pipe` (2): fd 두 칸과 연결 | `pipe.c:86–97` 가장 낮은 빈 fd 두 개(stdout을 닫아 두었다면 1이 나올 수 있음), 실패 시 되돌림. 98–103 `get_pipe_inode`. 104–107 두 file이 **같은 inode**를 가리키고 `f_mode` 1(읽기)/2(쓰기). 108–109 사용자 배열에 fd 기록. close-on-exec는 건드리지 않음(파이프 fd는 exec를 넘어 상속). | 코드 |
| 11 | `get_pipe_inode`: 디스크 없는 inode | `inode.c:228–242`. `get_empty_inode`(194–226)가 223 `memset`으로 0 → `i_dev=0`, `i_mode=0`, 224 `i_count=1`. 234 `i_size = get_free_page()` — **크기 필드에 페이지 물리 주소**. 238 `i_count = 2 /* sum of readers/writers */`. 239 HEAD=TAIL=0, 240 `i_pipe=1`. 디렉터리 항목 없음 = 이름 없음 = 다른 프로세스가 `open`할 방법 없음 → fork 상속만이 공유 수단. | 코드 |
| 12 | m_inode 필드 재사용 지도 | `fs.h:93–114` 구조체 그림에 파이프일 때 의미를 덧씀: `i_size`→버퍼 페이지 주소, `i_zone[0]`→HEAD, `i_zone[1]`→TAIL(unsigned short, 0~4095), `i_wait`→읽기·쓰기 대기 사슬 하나, `i_count`→file 구조체 수, `i_pipe`→분기 플래그. `sync_inodes`(64–69)는 67에서 파이프를 건너뜀. 일반 파일의 `i_zone`(블록 번호, 14회차)과 대조. | 코드 |
| 13 | 두 단계 참조 카운트 | 그림 2층: [fd 슬롯들] —f_count→ [file] —i_count→ [inode]. 올리는 곳: `f_count` ← `sys_pipe:81`, `fork.c:122`, `fcntl.c:32`, `open.c:156`. `i_count`(파이프) ← `inode.c:238` 단 한 번. fork는 pwd/root/executable inode만 `i_count++`(fork.c:123–128) — 파이프 inode는 아니다. 결론: 파이프 `i_count`는 **2(양쪽 file 생존) / 1(한쪽 file 해제) / 0(해제)** 세 값만 가진다. | 배경 |
| 14 | `close` 하나가 `iput`까지 가는 조건 | `open.c:192–208`: 201 슬롯 비움, 204 `if (--filp->f_count) return 0;` → 다른 fd가 같은 file을 가리키면 여기서 끝. 0이 됐을 때만 206 `iput` → `inode.c:157–165`: 158 `wake_up(&i_wait)`(잠든 상대를 깨워 재검사시킴), 159 `--i_count`. "fd 하나 닫기 ≠ 파일 닫기". | 코드 |
| 15 | 링 버퍼 매크로 | `fs.h:58–64`, `mm.h:4` PAGE_SIZE 4096. `PIPE_SIZE = (HEAD-TAIL)&4095`. HEAD==TAIL을 "빈"으로만 쓰므로 가득 = 4095(`PIPE_FULL`). `write_pipe:46`의 `(PAGE_SIZE-1)-PIPE_SIZE`가 남은 공간. `PIPE_EMPTY`/`PIPE_FULL`/`INC_PIPE`는 정의만 있고 src 어디에서도 쓰이지 않음(grep 결과 화면). | 코드 |
| 16 | 상태 변화도 2: HEAD/TAIL | 위 "상태 변화도 2" 시나리오를 원형 그림 5칸으로: 빈(0,0) → 일부 참(1000,0) → 읽힘(1000,600) → 경계를 넘어 감기며 가득(599,600; 연속 구간 `PAGE_SIZE-HEAD`만큼 먼저 쓰고 `&4095`로 0부터) → 다시 빈(599,599). 각 칸에 H, T, SIZE 숫자와 다음 write/read가 대기하는지 표시. | 상태도 |
| 17 | `read_pipe` 한 줄씩 (1): 기다림 | `pipe.c:17–23`. 18 버퍼가 빈 동안: 19 먼저 `wake_up`(가득 차 잠든 writer가 있으면 깨움), 20 `i_count != 2`면 21 `return read`(EOF 또는 부분), 아니면 22 `sleep_on(&inode->i_wait)`. 20의 주석 "are there any writers?" — 실제로 묻는 것은 "쓰기 file 구조체가 아직 있나". | 코드 |
| 18 | `read_pipe` 한 줄씩 (2): 복사 | `pipe.c:24–37`. 24 연속 구간 `PAGE_SIZE-TAIL`, 25–28 count·size로 자름, 31–33 TAIL 먼저 전진, 34–35 `((char *)inode->i_size)[size++]`를 `put_fs_byte`로 사용자 버퍼에. 37 끝에서 `wake_up`. 17 바깥 루프 조건이 `count>0`이므로 **요청한 바이트를 다 채울 때까지** 다시 18로 → 데이터가 일부 있어도 쓰는 쪽이 살아 있으면 잠든다(현대 POSIX와 다름). | 코드 |
| 19 | `write_pipe` 한 줄씩 (1): 기다림과 SIGPIPE | `pipe.c:45–53`. 46 남은 공간이 **0일 때만** 대기 분기: 47 `wake_up`, 48 `i_count != 2`면 49 `current->signal \|= (1<<(SIGPIPE-1))`, 50 `return written?written:-1`, 아니면 52 `sleep_on`. 공간이 남아 있으면 읽는 쪽이 없어도 그냥 쓴다. | 코드 |
| 20 | `write_pipe` (2): 복사와 원자성 | `pipe.c:54–67`. 54 연속 구간 `PAGE_SIZE-HEAD`, 61–63 HEAD 전진, 64–65 `get_fs_byte`. 원자성: 0.11 커널은 커널 모드에서 선점되지 않으므로 count ≤ 현재 남은 공간이면 한 번에 끝나 끼어들기 없음. 남은 공간보다 크면 52에서 잠든 사이 다른 writer가 끼어들 수 있음. 보장 크기 상수(`PIPE_BUF`)는 src에 없고 `_PC_PIPE_BUF`(unistd.h:48)는 이름뿐. "4095바이트 이하면 원자적"도 틀림 — 기준은 **그 순간의 빈 공간**. | 코드 |
| 21 | `sleep_on`/`wake_up` 복습 (06) | `sched.c:151–165`, `188–194`. `i_wait` 하나에 reader와 writer가 같은 사슬로 줄 선다. `wake_up`은 머리 하나만 깨우고, 깨어난 태스크가 163–164에서 앞 대기자를 깨운다. 161 `TASK_UNINTERRUPTIBLE` → `schedule:117–119`는 시그널이 있어도 INTERRUPTIBLE만 깨움 → **파이프에서 잠든 태스크는 Ctrl-C·kill로 깨울 수 없다**(코드 추론, 시연 B 보조로 확인). | 코드 |
| 22 | 비교: 대기·반환 조건 전부 | 범위 = `read_pipe`/`write_pipe`의 대기·반환 조건(진입 전 검사 포함). 위 "모드·선택지 비교 1"의 11행 표(진입 전 2, R1–R5, W1–W4). 축: 대기 여부 / 반환값 / 깨우는 대상 / 시그널 / 줄. R4와 W2 행을 색으로 강조(0.11 특이점). | 비교 |
| 23 | 비교: fd 연산과 두 카운트 | 범위 = fd를 만들고·복제하고·없애는 연산 전부. 행: pipe / fork / dup·dup2·F_DUPFD / close / exec / exit. 축: `f_count` / `i_count` / 대기자 깨움 / 소스 줄. 핵심 행: fork와 exec는 i_count를 바꾸지 않고, exec는 close-on-exec가 아닌 파이프 fd를 그대로 넘긴다 → 자식이 `close`하지 않으면 exec된 프로그램이 쓰기 끝을 평생 들고 있다. | 비교 |
| 24 | 상태 변화도 1: 파이프 inode의 생애 | 위 "상태 변화도 1" 그대로. 상태 5개(빈 칸 → 생성 → 양쪽 열림·공유 → 쓰는 쪽 없음 / 읽는 쪽 없음 → 해제), 화살표마다 원인 함수:줄, 바뀌는 값(`f_count`, `i_count`, `i_size`), 유지 조건. "양쪽 열림" 상태 안에서 fork/dup2/close가 아무리 반복돼도 i_count는 2에 머문다는 자기 화살표. | 상태도 |
| 25 | 핵심 질문 추적: 남은 쓰기 fd는 누구 것인가 | 세 경우 그림. (1) 부모가 `close(p[1])`을 빠뜨림 → 부모는 `wait`, wc는 `read_pipe:22` → 서로 기다림. (2) wc 자식이 `close(p[1])`을 빠뜨림 → wc가 **자기 자신**의 쓰기 fd를 기다림. UNINTERRUPTIBLE이라 Ctrl-C·`kill -9`도 깨우지 못함(`send_sig`는 비트만 세움, exit.c:35–44) → 재부팅 외 해제 불가(코드 추론, 시연은 하지 않음). (3) 파이프 생성 후 fork된 다른 무관한 자식이 들고 있음 → 그 자식이 끝나야 EOF. | 배경 |
| 26 | SIGPIPE의 끝: 0.11에서는 "exit 16" | `write_pipe:49` 비트 → `ret_from_sys_call`(system_call.s:119) → `do_signal:94–101` 기본 동작 `do_exit(1<<(13-1))` = `do_exit(0x1000)` → `sys_waitpid:177`이 0x1000을 그대로 기록 → `wait.h:13,15` 기준 `WIFEXITED` 참, `WEXITSTATUS`=16. 시그널 종료처럼 보이지 않는다(12회차 연결). `SIG_IGN`(handler 1)이면 94–95에서 무시 → write가 -1, `errno`=1(EPERM) — EPIPE(errno.h:51)는 반환되지 않음. `exec.c:322–323`이 모든 handler를 NULL로 되돌리므로 셸의 SIG_IGN은 exec된 프로그램에 남지 않음. | 코드 |
| 27 | 파이프에 없는 것들 | 범위 = 일반 파일에는 되지만 파이프에서 다른 연산. `lseek`: `i_dev`=0 → `IS_SEEKABLE(0)` 거짓(fs.h:24) → 30–32에서 `-EBADF`, 33–34 `-ESPIPE`는 도달 불가. `O_NONBLOCK`: `fcntl.c:67–68` 저장만, `pipe.c`는 `f_flags`를 읽지 않음 → 항상 블록. `fstat`: `st_mode`=0, `st_size`=커널 페이지 주소, `st_rdev`=HEAD(stat.c:23,27,28). FIFO: `S_IFIFO` 정의(stat.h:25)는 있고 `mknod`(namei.c:443)가 그 모드로 노드를 만들 수는 있지만 `i_pipe`가 없어 `sys_read`는 79–80 `printk`+`-EINVAL`. 게스트의 `/usr/bin/mkfifo`가 있어도 이름 있는 파이프는 동작하지 않는다(코드 추론). | 비교 |
| 28 | 파이프 하나의 비용 | 표: fd 2칸(NR_OPEN 20 중), file 2칸(NR_FILE 64 중), inode 1칸(NR_INODE 32 중, fs.h:44), 물리 페이지 1장(4 KiB, 그중 4095바이트 사용). 해제는 마지막 file의 `iput`에서 한 번에(inode.c:161). | 정리 |
| 29 | 시연 환경 | lab QEMU i386 + GDB(`target remote :1234`), 원본 미수정. `fs/pipe.c`는 src와 lab이 동일 파일(diff 없음) → 줄 번호 중단점(`pipe.c:22`)을 그대로 쓸 수 있음. 심볼은 lab 빌드에서 `read_pipe`/`write_pipe`/`sys_pipe`/`get_pipe_inode`(밑줄 없음, System.map). 수업용 lab 추가 프로그램 3개(`pipels.c`, `cnt.c`, `sigpipe.c`)를 게스트 gcc(`/usr/local/bin/gcc`, 실행 확인 전)로 빌드; 실패 시 호스트 크로스 컴파일 후 이미지 복사; 그래도 안 되면 사전 캡처. 캡처 경로 `materials/16-pipe/captures/`. | 시연 |
| 30 | 시연 A: 정상 파이프라인과 파이프 inode | 게스트 `./pipels` → `cnt` 출력. GDB: `break get_pipe_inode` → `finish` → `p *$`(i_count 2, i_pipe 1, i_dev 0), `p/x $->i_size`(페이지 주소), `p $->i_zone[0]`, `[1]`. `break read_pipe` → `p inode->i_count`. | 시연 |
| 31 | 캡처 A | 게스트 출력 + GDB 로그. 각주: lab 빌드, 원본 미수정, 프로그램은 lab 추가분. 관찰: i_size가 4 KiB 정렬된 주소(하위 12비트 0), i_count 2. | 캡처 |
| 32 | 시연 B: 쓰기 끝을 안 닫으면 | 게스트 `./pipels -k`(부모가 `p[1]`을 10초간 쥔 뒤 닫음). GDB: `break pipe.c:22` → `p current->pid`, `p inode->i_count`(2), `p inode->i_zone[0]-inode->i_zone[1]`(0 = 빈 버퍼). `delete`, `break iput if inode->i_pipe` → `c` → 10초 뒤 정지 → `p inode->i_count`(2, 159 직전) → `next`×2 → 1. `c` 후 게스트에 cnt 출력. | 시연 |
| 33 | 캡처 B: 잠든 reader와 깨우는 iput | GDB 로그 두 장 나란히: (좌) `pipe.c:22` 정지, i_count 2, H==T. (우) `iput` 정지, 158 `wake_up` 후 i_count 1. 게스트 화면: 출력이 약 10초 늦게 나옴. 각주: 지연 시간은 lab 프로그램 인자, 커널 수정 없음. | 캡처 |
| 34 | 시연 C: 읽는 쪽이 먼저 죽으면 | 게스트 `./sigpipe`(읽는 자식이 아무것도 읽지 않고 종료, 쓰는 자식이 1024바이트씩 6번 write). GDB: `break pipe.c:49` → `p written`(1023), `p (inode->i_zone[0]-inode->i_zone[1])&4095`(4095), `p inode->i_count`(1). `break do_signal` → `p signr`(13). 이어서 `./sigpipe -i`(SIG_IGN). | 시연 |
| 35 | 캡처 C-1: 기본 동작 | 게스트 출력: `write#0..#2 -> 1024` 세 줄 뒤 #3 줄 없음, `writer status=0x1000 exited=1 code=16`. "1024×3 = 3072, 4번째는 1023바이트만 들어간 순간 SIGPIPE → 사용자 코드로 못 돌아옴". | 캡처 |
| 36 | 캡처 C-2: SIG_IGN | `#3 -> 1023`, `#4 -> -1 errno 1`, `#5 -> -1 errno 1`, `status=0x0`. 반환값 1023은 부분 쓰기(pipe.c:50의 `written`), errno 1은 EPIPE가 아닌 EPERM. | 캡처 |
| 37 | 질문의 답 | 한 장 흐름: `read_pipe:18` 빈 버퍼 → `:20` `i_count != 2`? → i_count는 file 구조체 수(inode.c:238) → 쓰기 file이 해제되려면 `f_count`가 0(open.c:204) → `f_count`는 그 file을 가리키는 **모든 프로세스의 모든 fd** 수(fork.c:122, fcntl.c:32) → 하나라도 남으면 `iput` 없음 → `wake_up`도 없음 → `sleep_on`(UNINTERRUPTIBLE)에서 영원히. | 정리 |
| 38 | 흔한 오해 바로잡기 | "i_count는 열린 fd 수"(아니다: file 구조체 수, 2/1/0만), "읽는 쪽이 죽으면 다음 write가 바로 SIGPIPE"(버퍼가 찰 때만), "read는 있는 만큼 돌려준다"(0.11은 count를 채울 때까지 잠듦), "Ctrl-C로 언제든 풀 수 있다"(UNINTERRUPTIBLE), "SIGPIPE 사망은 시그널 종료로 보고된다"(0.11은 exit 16), "O_NONBLOCK이면 EAGAIN"(무시됨). | 정리 |
| 39 | 현대 커널과의 차이 (1장) | 현대 Linux: `pipe_inode_info`의 페이지 링(기본 16페이지·64 KiB, `F_SETPIPE_SZ`), PIPE_BUF(4096) 이하 쓰기 원자성 보장, 읽는 쪽이 없으면 즉시 `EPIPE`+SIGPIPE, `read`는 있는 만큼 반환, `O_NONBLOCK`→`EAGAIN`, FIFO 지원, `pipe2(O_CLOEXEC)`, 대기는 interruptible. 공통: "쓰는 쪽 참조가 모두 사라져야 EOF" 규칙은 그대로 → 오늘의 핵심 질문은 지금도 유효. | 배경 |
| 40 | `ls \| cnt` 한 줄의 경로 (19 예고) | 셸이 하는 일(pipe→fork×2→dup2→close→exec→wait)과 커널이 하는 일(sys_pipe→copy_process→sys_dup2→sys_close→do_execve→write_pipe/read_pipe→iput→do_exit)을 두 줄 시간축으로. 17(ls 출력이 터미널이 아니라 파이프로 감 — `isatty` 판단)과 19(종합)로 연결. | 정리 |
| 41 | 이해 확인 질문 | 아래 "이해 확인 질문과 정답" 4문항. 정답은 클릭 후 표시. | 질문 |
| 42 | 정리와 다음 회차 | 오늘 정리 4줄: 파이프 = 디스크 없는 inode + 페이지 1장 링 버퍼 / 두 단계 카운트, 판정은 `i_count != 2` / 잠듦은 UNINTERRUPTIBLE `sleep_on`, 깨움은 상대의 `wake_up`·`iput` / SIGPIPE는 버퍼가 찰 때만. 17 예고: "`cnt`는 파이프에서 읽을 때와 키보드에서 읽을 때 왜 다르게 기다리는가? — `rw_char` → `tty_read`". | 정리 |

## 강사 시연
공통: `lab/`에서 QEMU를 `-s -S`로 띄우고 GDB `target remote :1234`, 커널 심볼 로드, 게스트 셸 프롬프트까지 부팅 후 중단점 설정. `fs/pipe.c`는 src와 lab이 같은 파일이므로(`diff -q` 차이 없음) `pipe.c:<줄>` 중단점은 이 문서의 줄 번호를 그대로 쓴다. 다른 파일(`inode.c`, `fork.c` 등)은 lab에 괄호 추가 등 차이가 있으므로 함수 이름 중단점을 쓴다. 심볼은 lab 빌드 기준 밑줄 없음(`System.map`: `get_pipe_inode`, `read_pipe`, `write_pipe`, `sys_pipe`).

수업용 lab 추가 프로그램(원본 src 아님). 게스트 `/usr/root/`에 두고 게스트 gcc로 빌드(`gcc -o pipels pipels.c` 등). 게스트 이미지 `/usr/bin`에는 `ls`, `cat`, `head`, `yes`는 있으나 `wc`가 없다(이미지 디렉터리 목록으로 확인) → `cnt.c`로 대신한다.

```c
/* pipels.c — 수업용 lab 추가 프로그램(원본 src 아님): ls | cnt(wc 대용) 를 손으로 만든다.
   인자 -k: 부모가 쓰기 끝을 10초 동안 닫지 않는다. */
#include <unistd.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
	int p[2], st;
	int keep = (argc > 1 && strcmp(argv[1], "-k") == 0);

	if (pipe(p) < 0) { perror("pipe"); return 1; }
	if (fork() == 0) {                 /* 왼쪽: ls */
		dup2(p[1], 1);
		close(p[0]); close(p[1]);
		execl("/usr/bin/ls", "ls", "/usr/bin", (char *)0);
		_exit(127);
	}
	if (fork() == 0) {                 /* 오른쪽: wc 대신 cnt */
		dup2(p[0], 0);
		close(p[0]); close(p[1]);  /* 이 close(p[1])을 빼면 영원히 잠든다 */
		execl("/usr/root/cnt", "cnt", (char *)0);
		_exit(127);
	}
	close(p[0]);
	if (keep)
		sleep(10);                 /* 쓰기 끝을 쥐고 있는 동안 cnt는 read_pipe:22 */
	close(p[1]);
	wait(&st); wait(&st);
	return 0;
}
```

```c
/* cnt.c — 수업용 lab 추가 프로그램(원본 src 아님): 게스트에 없는 wc 대용 */
#include <unistd.h>
#include <stdio.h>

int main(void)
{
	char buf[512];
	int n, i;
	long lines = 0, bytes = 0;

	while ((n = read(0, buf, sizeof buf)) > 0) {
		bytes += n;
		for (i = 0; i < n; i++)
			if (buf[i] == '\n') lines++;
	}
	printf("%ld %ld\n", lines, bytes);
	return 0;
}
```

```c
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
	int p[2], st, i, n;
	pid_t r, w;
	char buf[1024], msg[64];

	pipe(p);
	if ((r = fork()) == 0)
		_exit(0);                  /* 읽는 쪽: 아무것도 읽지 않고 종료 */
	close(p[0]);                       /* 부모의 읽기 fd도 닫아야 읽기 file이 해제된다 */
	waitpid(r, &st, 0);
	if ((w = fork()) == 0) {
		if (argc > 1) signal(SIGPIPE, SIG_IGN);
		memset(buf, 'x', sizeof buf);
		for (i = 0; i < 6; i++) {
			errno = 0;
			n = write(p[1], buf, sizeof buf);
			sprintf(msg, "write#%d -> %d errno %d\n", i, n, errno);
			write(2, msg, strlen(msg));
		}
		_exit(0);
	}
	close(p[1]);
	waitpid(w, &st, 0);
	printf("writer status=0x%x exited=%d code=%d\n",
	       st, WIFEXITED(st) != 0, WEXITSTATUS(st));
	return 0;
}
```
주의: `include/sys/wait.h:13`의 `WIFEXITED` 정의는 괄호 짝이 맞지 않는다(`(!((s)&0xFF)`). 게스트 libc 헤더가 같으면 컴파일 오류가 나므로 `(st & 0xFF) == 0`으로 직접 쓰는 판을 준비한다.

- **A. 정상 파이프라인과 파이프 inode**
  - 명령: GDB `break get_pipe_inode`, `c` → 게스트 `./pipels` → 정지 → `finish` → `p *$`, `p/x $->i_size`, `p $->i_zone[0]`, `p $->i_zone[1]`. 이어 `break read_pipe`, `c` → `p inode->i_count`, `p count`. `delete`, `c`.
  - 관찰 대상: 새 파이프 inode의 `i_count`, `i_pipe`, `i_dev`, `i_mode`, `i_size`; cnt가 읽기 시작할 때의 i_count.
  - 기대 출력: `i_count = 2`, `i_pipe = 1`, `i_dev = 0`, `i_mode = 0`, `i_size` = 하위 12비트가 0인 주소, HEAD=TAIL=0. 게스트에 `/usr/bin` 항목 수와 바이트 수 한 줄(`ls /usr/bin | cat | ...`과 같은 값인지 별도 확인 불가하므로 숫자는 캡처 값을 그대로 씀). 게스트 셸 자체가 파이프를 쓰는 동작을 하면 먼저 걸릴 수 있으므로 정지 시 `p current->pid`로 pipels인지 확인.
  - 대체 자료: 사전 캡처 `materials/16-pipe/captures/A-pipe-inode.png`(없으면 시연 전 제작, "기존 기록"으로 표시).
- **B. 쓰기 끝을 안 닫으면: 잠든 reader와 깨우는 iput**
  - 명령: GDB `break pipe.c:22`, `c` → 게스트 `./pipels -k` → 정지(cnt가 잠들기 직전; ls가 먼저 출력해 버퍼가 비지 않았다면 여러 번 `c` 후 빈 버퍼에서 정지) → `p current->pid`, `p inode->i_count`, `p inode->i_zone[0]`, `p inode->i_zone[1]`. `delete`, `break iput if inode->i_pipe`, `c` → (ls가 종료하며 fd1을 닫을 때는 부모 쪽 참조가 남아 `open.c:204`에서 반환하므로 iput에 오지 않는다 — 실제로 **부모의 close(p[1]) 때만** 걸리는지 확인) → `p inode->i_count`(2) → `next` 두세 번 → `p inode->i_count`(1) → `c`.
  - 관찰 대상: 잠든 동안 i_count가 2로 유지됨(쓰기 fd를 ls와 부모 두 프로세스가 가졌다가 ls가 죽어도 부모 것이 남음), 10초 뒤 iput에서 1로 바뀌는 순간, 그 직후 cnt 출력.
  - 기대 출력: 정지 시 `i_count = 2`, `i_zone[0] == i_zone[1]`. iput 정지는 약 10초 후 1회, `i_count` 2 → 1. 게스트 출력이 10초 늦게 나타남. (보조, 선택) 정지 중 게스트에서 Ctrl-C를 눌러도 cnt가 즉시 끝나지 않음을 보이려면 별도 리허설로 확인 후에만 사용 — 셸·pgrp 처리에 따라 부모가 먼저 죽어 쓰기 끝이 닫히는 방식으로 풀릴 수 있다(17·18회차 주제).
  - 대체 자료: 사전 캡처 2장(`B-sleep.png`, `B-iput.png`). `sleep`이 게스트 libc에 없으면 `for` 바쁜 루프로 대체한 판을 준비.
- **C. 읽는 쪽이 먼저 죽으면: SIGPIPE**
  - 명령: GDB `break pipe.c:49`, `c` → 게스트 `./sigpipe` → 정지 → `p written`, `p count`, `p (inode->i_zone[0]-inode->i_zone[1])&4095`, `p inode->i_count`. `break do_signal`, `c` → `p signr`, `c`. 이어서 `./sigpipe -i`로 같은 중단점, 반환 이후 게스트 출력 확인.
  - 관찰 대상: SIGPIPE 직전의 부분 쓰기량과 가득 찬 버퍼, `do_signal`의 signr, 부모가 받은 status.
  - 기대 출력: `written = 1023`, `count = 1`, SIZE = 4095, `i_count = 1`, `signr = 13`. 게스트: 기본판은 `write#0..#2 -> 1024 errno 0` 세 줄 후 `writer status=0x1000 exited=1 code=16`. `-i`판은 `#3 -> 1023 errno 0`, `#4`·`#5 -> -1 errno 1`, `status=0x0`.
  - 대체 자료: 사전 캡처 `C-default.png`, `C-ignore.png`. (간이 대체) 게스트 셸에서 `yes | head -1` — `head`가 끝난 뒤 `yes`가 4095바이트를 채우고서야 죽는다(출력으로는 보이지 않으므로 GDB `break pipe.c:49`와 함께 쓸 때만 의미 있음).

## 이해 확인 질문과 정답
1. **Q.** 미니 셸에서 부모가 `close(p[1])`을 빠뜨렸다. ls는 정상 종료했다. cnt는 어디서 멈추고, 그때 파이프 inode의 `i_count`는 몇인가? **A.** `read_pipe`의 `sleep_on`(`pipe.c:22`)에서 멈춘다. 쓰기 file의 `f_count`가 부모의 fd 때문에 1 이상이라 `sys_close`가 204에서 반환하고 `iput`(206)에 가지 않으므로 `i_count`는 2(`inode.c:238`에서 정한 값) 그대로이고, 20의 `i_count != 2`가 거짓이다. 부모는 `wait`로 cnt를 기다리므로 서로 기다린다.
2. **Q.** 쓰는 쪽이 살아 있는 파이프에 10바이트가 들어 있다. `read(p[0], buf, 100)`은 무엇을 반환하는가? **A.** 0.11에서는 즉시 반환하지 않는다. 10바이트를 복사한 뒤 바깥 루프(`pipe.c:17`, `count>0`)로 돌아가 버퍼가 비었으므로 18–22에서 잠든다. 90바이트가 더 오거나(→100) 쓰기 file이 해제되어야(→ 20–21에서 지금까지 읽은 수) 반환한다.
3. **Q.** 읽기 fd가 모두 닫힌 파이프(버퍼에 10바이트 남음)에 `write(p[1], buf, 100)`을 하면? **A.** 100을 반환하고 SIGPIPE도 없다. 남은 공간 `4095-10`이 0이 아니므로 46의 대기 분기에 들어가지 않고, 독자 검사(48)는 그 분기 안에만 있다. 버퍼가 4095바이트로 찬 뒤의 write에서야 49의 SIGPIPE가 세워진다.
4. **Q.** SIGPIPE 기본 동작으로 죽은 자식을 부모가 `waitpid`로 받으면 `status`는? **A.** 0x1000. `do_signal`(`signal.c:96–100`)이 `do_exit(1<<(13-1))`을 부르고 `exit_code`가 그대로 `sys_waitpid:177`에서 기록된다. 하위 8비트가 0이므로 `WIFEXITED` 참, `WEXITSTATUS`=16(`wait.h:13,15`) — 시그널 종료가 아니라 "exit 16"으로 보인다.

## 처음 등장하는 용어
- **파이프(pipe)**: 디스크에 이름이 없는 inode 하나와 커널 페이지 1장으로 된 단방향 바이트 통로. 0.11에서는 fork 상속으로만 공유.
- **읽기 끝 / 쓰기 끝**: `f_mode` 1 / 2인 두 `struct file`(`pipe.c:106–107`). 같은 inode를 가리킨다.
- **링 버퍼(ring buffer)**: HEAD(쓸 위치)·TAIL(읽을 위치)이 `&(PAGE_SIZE-1)`로 감기는 원형 버퍼. 용량 4095.
- **`i_pipe`**: m_inode의 파이프 표시. `sys_read`/`sys_write`/`iput`/`sys_lseek`의 분기 조건.
- **두 단계 참조 카운트**: fd→file의 `f_count`, file→inode의 `i_count`. 파이프에서 `i_count`는 file 구조체 수.
- **EOF(파이프)**: 버퍼가 비고 쓰기 file이 해제된 상태에서 `read`가 0을 반환하는 것.
- **SIGPIPE**: 13번 시그널. 0.11에서는 버퍼가 찬 상태에서 읽는 file이 없을 때 세워짐.
- **리다이렉션(redirection)**: fd 0/1/2 자리에 다른 file을 `dup2`로 꽂는 것.
- **close-on-exec**: exec 때 닫을 fd 비트(`current->close_on_exec`). 파이프 fd는 기본적으로 표시 없음.
- **부분 쓰기 / 원자성**: 한 번의 write가 다른 writer의 데이터와 섞이지 않는 성질. 0.11은 크기 기준 보장이 없다.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `i_count`를 "파이프를 연 프로세스 수"나 "fd 수"로 말하지 말 것. file 구조체 수이며 파이프에서는 2/1/0만 가진다. 프로세스·fd 수는 `f_count`.
- "읽는 쪽이 없으면 write가 즉시 EPIPE/SIGPIPE"라고 말하지 말 것. 0.11은 버퍼가 찰 때까지 성공하며, 반환 errno는 EPERM(1)이다. `EPIPE`는 errno.h에 정의만 있다.
- "read는 있는 만큼 돌려준다"는 현대 POSIX 설명을 0.11에 적용하지 말 것(`pipe.c:17`).
- `PIPE_BUF`·"4 KiB 이하 쓰기는 원자적"을 0.11 사실로 말하지 말 것. 기준은 그 순간의 빈 공간.
- `O_NONBLOCK`, FIFO(이름 있는 파이프), `pipe2`, `F_SETPIPE_SZ`, `splice`를 0.11 기능처럼 말하지 말 것. `fcntl(F_SETFL, O_NONBLOCK)`은 성공하지만 아무 효과가 없다.
- 파이프에 `lseek`이 `-ESPIPE`를 낸다고 말하지 말 것 — 소스상 `-EBADF`가 먼저다(`read_write.c:30–32`). ESPIPE 줄(33–34)은 도달 불가.
- 파이프에서 잠든 프로세스를 "Ctrl-C로 끝낼 수 있다"고 단정하지 말 것. `sleep_on`은 UNINTERRUPTIBLE이다. 시연에서 Ctrl-C로 풀리는 것처럼 보이면 그것은 다른 프로세스(부모)가 죽어 쓰기 끝이 닫혔기 때문인지 확인하고 설명한다.
- `PIPE_EMPTY`/`PIPE_FULL`/`INC_PIPE`를 `pipe.c`가 쓰는 것처럼 인용하지 말 것(정의만 있음).
- 터미널 쪽(`rw_char`, `tty_read`, `isatty`)과 세션·pgrp에 따른 Ctrl-C 전달 범위는 17·18회차. 오늘은 "파이프는 tty가 아니다"까지만.
- 슬라이드 인용 줄 번호는 `src/` 기준. lab의 `inode.c`·`fork.c`·`exit.c`·`fcntl.c`·`open.c`·`signal.c`는 src와 줄이 다를 수 있다(`pipe.c`, `read_write.c`, `sched.c`는 동일).

---

# 17. 터미널 I/O

## 핵심 질문
키보드에서 누른 글자가 read()까지 어떻게 전달되는가?

## 학습 목표 (3~5개)
1. 키보드 IRQ1 → `keyboard_interrupt` → 스캔 코드 변환 → `put_queue`(read_q)까지의 인터럽트 경로를 어셈블리 수준에서 설명한다.
2. `tty_struct`의 세 큐(read_q / secondary / write_q)와 head/tail 원형 버퍼 매크로(INC/DEC/EMPTY/FULL/LEFT/CHARS)의 의미를 읽는다.
3. `copy_to_cooked`가 수행하는 정규(canonical) 처리(ICRNL, ERASE/KILL, ECHO, ISIG → `tty_intr`)를 코드로 확인하고, 0.11이 실제로 참조하는 termios 플래그와 선언만 된 플래그를 구분한다.
4. `tty_read`가 `sleep_if_empty`로 잠들고 `wake_up(&secondary.proc_list)`로 깨어나는 상태 변화를 설명한다.
5. `tty_write` → `con_write`로 글자가 VGA 텍스트 메모리에 쓰이는 출력 경로와, `printk`가 같은 경로를 쓴다는 사실을 확인한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| include/linux/tty.h | 14–34 | `TTY_BUF_SIZE`, `struct tty_queue`, INC/DEC/EMPTY/LEFT/LAST/FULL/CHARS/GETCH/PUTCH 매크로 |
| include/linux/tty.h | 36–43 | INTR_CHAR/QUIT_CHAR/ERASE_CHAR/KILL_CHAR/EOF_CHAR/START/STOP/SUSPEND_CHAR |
| include/linux/tty.h | 45–55 | `struct tty_struct`(termios, pgrp, stopped, write 함수 포인터, 세 큐), `tty_table[]` |
| include/linux/tty.h | 57–63 | `INIT_C_CC` 기본 제어 문자(^C=\003, DEL=\177, ^U=\025, ^D=\004 …) |
| kernel/chr_drv/keyboard.S | 21–30 | `size=1024`, head/tail/proc_list/buf 오프셋(tty_queue 구조와 일치해야 함), `mode`/`leds`/`e0` |
| kernel/chr_drv/keyboard.S | 37–77 | `_keyboard_interrupt`: inb $0x60, e0/e1 처리, `call key_table(,%eax,4)`, 0x61 포트 ack, EOI(0x20), `call _do_tty_interrupt`, iret |
| kernel/chr_drv/keyboard.S | 88–110 | `put_queue`: `_table_list[0]`(콘솔 read_q)에 바이트 저장, head 전진, 가득 차면 폐기, proc_list 태스크 state=0 |
| kernel/chr_drv/keyboard.S | 111–127 | ctrl/alt/unctrl/unalt → `mode` 비트 설정 |
| kernel/chr_drv/keyboard.S | 236–241 | `func_table`(F1 = ESC [ [ A …) |
| kernel/chr_drv/keyboard.S | 245–261 | `key_map`(KBD_FINNISH; config.h:19가 FINNISH 선택) |
| kernel/chr_drv/keyboard.S | 453–484 | `do_self`: key_map/shift_map/alt_map 선택, Ctrl/Caps 변환(−32, −64), `call put_queue` |
| kernel/chr_drv/keyboard.S | 502–509 | `key_table` 앞부분(스캔 코드 → 처리 루틴, 0x1D=ctrl) |
| kernel/chr_drv/keyboard.S | 530–540 | break 코드(≥0x80) 대부분 `none` |
| kernel/chr_drv/tty_io.c | 28–49 | `_L_FLAG/_I_FLAG/_O_FLAG`와 L_CANON, L_ISIG, L_ECHO, L_ECHOCTL, I_CRNL, I_NLCR, I_UCLC, I_NOCR, O_POST, O_NLCR, O_CRNL, O_NLRET, O_LCUC 매크로 |
| kernel/chr_drv/tty_io.c | 51–92 | `tty_table[]` 초기값: 콘솔 iflag=ICRNL, oflag=OPOST\|ONLCR, lflag=ISIG\|ICANON\|ECHO\|ECHOCTL\|ECHOKE; rs1/rs2는 변환 없음, B2400\|CS8 |
| kernel/chr_drv/tty_io.c | 99–103 | `table_list[]`(keyboard.S가 `_table_list`로 참조) |
| kernel/chr_drv/tty_io.c | 105–109 | `tty_init` → rs_init, con_init |
| kernel/chr_drv/tty_io.c | 111–120 | `tty_intr`: pgrp가 같은 모든 task의 `signal`에 마스크 OR |
| kernel/chr_drv/tty_io.c | 122–138 | `sleep_if_empty` / `sleep_if_full`(cli, `interruptible_sleep_on(&queue->proc_list)`) |
| kernel/chr_drv/tty_io.c | 145–228 | `copy_to_cooked`: read_q → secondary, CR/NL 변환, KILL/ERASE/STOP/START, ISIG(INTR/QUIT), `secondary.data++`(줄 수), ECHO → write_q, 끝에 `wake_up(&tty->secondary.proc_list)` |
| kernel/chr_drv/tty_io.c | 230–288 | `tty_read`: VTIME/VMIN, `sleep_if_empty(&tty->secondary)`, `put_fs_byte`, EOF/줄 단위 반환, 시그널 시 `-EINTR` |
| kernel/chr_drv/tty_io.c | 290–326 | `tty_write`: `sleep_if_full(&tty->write_q)`, OPOST/ONLCR(NL→CR NL), `tty->write(tty)`, 남으면 `schedule()` |
| kernel/chr_drv/tty_io.c | 342–345 | `do_tty_interrupt(tty)` → `copy_to_cooked(tty_table+tty)` |
| kernel/chr_drv/console.c | 39–47 | `ORIG_X/Y`, `ORIG_VIDEO_MODE/COLS/EGA_BX`(setup.s가 0x90000에 남긴 값) |
| kernel/chr_drv/console.c | 58–76 | 정적 변수: video_mem_start/end, origin, pos, x, y, state, attr |
| kernel/chr_drv/console.c | 445–500 | `con_write` 앞부분: `CHARS(write_q)`만큼 `GETCH` 후 state 0에서 인쇄 가능 문자를 `movw %ax,(pos)`로 VGA 메모리에 기록, 10/13/ERASE/8/9/7 처리, ESC → state 1 |
| kernel/chr_drv/console.c | 600–616 | `con_write` 끝: `set_cursor()` |
| kernel/chr_drv/console.c | 617–689 | `con_init`: 비디오 종류 판별(0xb0000/0xb8000), `set_trap_gate(0x21,&keyboard_interrupt)`, PIC 마스크 해제(`outb_p(inb_p(0x21)&0xfd,0x21)`), 0x61 포트 키보드 리셋 |
| kernel/chr_drv/serial.c | 53–59 | `rs_write`: 큐가 비어 있지 않으면 UART 송신 인터럽트 활성화(대비용) |
| kernel/chr_drv/tty_ioctl.c | 39–44 | `flush`: head=tail |
| kernel/chr_drv/tty_ioctl.c | 46–54 | `wait_until_sent`/`send_break` = 미구현(빈 함수) |
| kernel/chr_drv/tty_ioctl.c | 56–74 | `get_termios`/`set_termios`(바이트 복사, `change_speed`) |
| kernel/chr_drv/tty_ioctl.c | 115–204 | `tty_ioctl`: MAJOR 5(/dev/tty)는 `current->tty`, TCGETS/TCSETS/TCSETSF/TCFLSH/TIOCGPGRP/TIOCSPGRP/TIOCINQ 구현, 나머지 `-EINVAL` |
| fs/char_dev.c | 16–32 | `rw_ttyx`(minor 지정) / `rw_tty`(`current->tty`, 없으면 `-EPERM`) |
| fs/char_dev.c | 85–104 | `crw_table[]`(MAJOR 4=ttyx, 5=tty), `rw_char` 디스패치 |
| fs/read_write.c | 55–80 | `sys_read`: `S_ISCHR` → `rw_char(READ,inode->i_zone[0],…)` |
| fs/read_write.c | 83–96 | `sys_write`: `S_ISCHR` → `rw_char(WRITE,…)` |
| fs/open.c | 165–170 | open 시 리더 프로세스의 `current->tty` 설정과 `tty_table[].pgrp = current->pgrp` |
| kernel/sched.c | 110–120 | `schedule()` 앞부분: 시그널 받은 TASK_INTERRUPTIBLE을 RUNNING으로 |
| kernel/sched.c | 167–186 | `interruptible_sleep_on` |
| kernel/sched.c | 188–193 | `wake_up` |
| kernel/system_call.s | 101–119 | `ret_from_sys_call`: 사용자 모드 복귀 시 `signal` 비트 검사 → `do_signal` |
| kernel/printk.c | 21–41 | `printk`: vsprintf 후 fs=ds로 바꾸고 `_tty_write(0,…)` 호출 |
| include/termios.h | 83–106, 169–183 | iflag/oflag/lflag 상수(선언된 전체 목록 — 비교 슬라이드용) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 ①(데이터)**: 한 글자의 위치 — `[키보드 컨트롤러 0x60] → read_q(raw) → secondary(cooked) → 사용자 버퍼(put_fs_byte)`, 그리고 에코 분기 `→ write_q → VGA 메모리`. 각 전환의 원인(IRQ1 / do_tty_interrupt / tty_read 루프 / con_write), 변경되는 데이터(head, tail, secondary.data, pos/x/y), 유지 조건(FULL이면 폐기, EMPTY면 대기).
- **상태 변화도 ②(태스크)**: read()를 부른 셸 태스크 — `TASK_RUNNING → TASK_INTERRUPTIBLE(secondary.proc_list에 매달림) → TASK_RUNNING`. 전환 원인: `sleep_if_empty` / `wake_up(&secondary.proc_list)` 또는 시그널(`schedule()` 110–120행). 유지 조건: `EMPTY(secondary) || (L_CANON && !secondary.data && LEFT>20)`.
- **모드·선택지 비교 ①**: 범위 = `include/termios.h`에 선언된 c_iflag/c_oflag/c_lflag 플래그 전체. 각 플래그에 대해 `tty_io.c`가 실제로 검사하는지(grep 근거), 콘솔 초기값에 켜져 있는지, 어느 함수에서 쓰이는지.
- **모드·선택지 비교 ②**: 범위 = `tty_ioctl`의 cmd 전체(TCGETS…TIOCSSOFTCAR). 구현/부분 구현/`-EINVAL` 분류.
- **모드·선택지 비교 ③**: 범위 = 0.11 문자 장치 MAJOR 0~7(`crw_table[]`). 핸들러가 있는 것(1, 4, 5)과 NULL.

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–03 | 5 | 핵심 질문, 지도, 15회차 복습(파일 read가 장치 read로 갈라지는 지점) |
| 04–08 | 15 | 배경: 터미널·tty·raw/cooked, 원형 버퍼, tty_struct의 세 큐 |
| 09–15 | 25 | 코드 ①: keyboard_interrupt → key_table → do_self → put_queue, do_tty_interrupt |
| 16–22 | 25 | 코드 ②: copy_to_cooked의 정규 처리, tty_read, sleep/wake, 시그널(^C) |
| 23–26 | 10 | 상태 변화도 2장, 비교 ①(termios 플래그) |
| 27–31 | 20 | 강사 시연 A/B/C(GDB로 키 하나의 여정, ^C → -EINTR, stty 없이 ioctl로 ECHO 끄기) |
| 32–37 | 12 | 출력 경로: tty_write, con_write, printk, con_init, 비교 ②③ |
| 38–40 | 5 | 핵심 질문의 답, 전체 경로 재조립 |
| 41–42 | 3 | 이해 확인, 정리·다음 회차 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약(2~3문장, 어떤 코드·그림·캡처가 들어가는지) | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 17. 터미널 I/O | 제목과 핵심 질문 "키보드에서 누른 글자가 read()까지 어떻게 전달되는가?". 배경에 QEMU 콘솔에서 `ls` 타이핑 중인 캡처(lab, 수정 없음). | 제목 |
| 02 | 20회차 지도와 오늘의 위치 | 20회차 표에서 17 강조. 13·14(블록 장치·파일 시스템)와 오늘(문자 장치)의 대비, 15(fd)에서 남긴 `S_ISCHR` 분기가 입구, 18(세션·프로세스 그룹: Ctrl-C를 누구에게 배달하는가)과 19(종합)로 이어짐을 화살표로 표시. | 지도 |
| 03 | 15회차에서 남긴 갈림길 | `sys_read`(fs/read_write.c:55–80)에서 `S_ISCHR` 분기가 `rw_char`로 간다는 코드 6줄. 파일 read와 장치 read가 같은 fd 인터페이스를 쓰지만 아래가 다르다는 그림. | 코드 |
| 04 | 터미널이란 무엇인가 | 1991년 PC의 "콘솔" = 키보드 + VGA 텍스트 화면, "rs" = 직렬 포트(0x3f8/0x2f8). 0.11의 tty 3개(tty_table[0..2])를 표로. 현대 가상 터미널·pty는 다루지 않음을 명시. | 배경 |
| 05 | raw와 cooked: 두 번 저장되는 글자 | 키보드가 보내는 것은 글자가 아니라 스캔 코드. 커널이 (1) 스캔 코드 → ASCII, (2) 줄 편집(백스페이스·^U)과 ^C 해석을 한 뒤에야 read()에 준다는 개념도. "cooked"라는 용어를 소개. | 배경 |
| 06 | 원형 버퍼 1024바이트 | `struct tty_queue`(tty.h:16–22)와 INC/EMPTY/LEFT/FULL/CHARS(24–30) 코드. head=쓰는 쪽, tail=읽는 쪽, `& (TTY_BUF_SIZE-1)`로 감는 그림. FULL은 LEFT==0, 즉 한 칸은 항상 비워 둔다는 점. | 코드 |
| 07 | tty_struct의 세 큐 | `struct tty_struct`(tty.h:45–53) 코드. read_q(인터럽트가 씀) / secondary(copy_to_cooked가 씀, tty_read가 읽음) / write_q(tty_write가 씀, con_write가 비움)의 역할 그림. `write` 함수 포인터가 콘솔은 `con_write`, rs는 `rs_write`. | 코드 |
| 08 | 콘솔 tty의 초기 termios | `tty_table[0]`(tty_io.c:51–65) 코드: iflag=ICRNL, oflag=OPOST\|ONLCR, lflag=ISIG\|ICANON\|ECHO\|ECHOCTL\|ECHOKE, `INIT_C_CC`(tty.h:63). rs 두 개는 변환 플래그가 0(66–91). 이 값들이 오늘 모든 분기의 기준. | 코드 |
| 09 | 키보드 인터럽트가 걸리기까지 | `con_init`(console.c:683–684): `set_trap_gate(0x21,&keyboard_interrupt)`와 PIC 마스크 비트1 해제. 4회차 IDT 그림을 재사용하여 IRQ1 → 벡터 0x21 → `_keyboard_interrupt`. | 코드 |
| 10 | keyboard_interrupt 읽기 (1) | keyboard.S:37–53. 레지스터·ds/es 저장, `inb $0x60`으로 스캔 코드, 0xe0/0xe1 접두 처리, `call key_table(,%eax,4)`. 스캔 코드가 함수 테이블 인덱스라는 그림. | 코드 |
| 11 | keyboard_interrupt 읽기 (2) | keyboard.S:54–77. 0x61 포트 bit7 토글(키보드 ack), EOI `outb %al,$0x20`, `pushl $0; call _do_tty_interrupt`, 복원 후 `iret`. 인터럽트 안에서 C 함수(copy_to_cooked)를 호출한다는 점과 tty_io.c:328–341 주석 소개. | 코드 |
| 12 | key_table과 do_self | key_table(502–509) 발췌(0x1D=ctrl, 나머지 do_self)와 break 코드는 `none`(530–540). `do_self`(453–484): mode 비트로 key_map/shift_map/alt_map 선택, Ctrl이면 `subb $64` → 'c'(0x63)가 ^C(0x03)가 되는 계산을 표로. | 코드 |
| 13 | put_queue: read_q에 넣기 | keyboard.S:88–110 전체. `_table_list`(tty_io.c:99–103)의 첫 항목=콘솔 read_q, `buf(%edx,%ecx)`에 저장, `andl $size-1`, tail과 같아지면 폐기(`je 3f`), head 갱신, proc_list가 있으면 state=0. head/tail 오프셋(21–26행)이 tty.h 구조와 손으로 맞춰진 점을 주의 표시. | 코드 |
| 14 | 조합 키와 modifier 상태 | ctrl/alt/unctrl/unalt(111–127)가 `mode` 바이트를 켜고 끔. F1~F12는 `func_table`(236–241)의 ESC [ [ A 4바이트 시퀀스가 put_queue로 들어감. 원본 config.h:19가 `KBD_FINNISH`를 선택함을 각주(lab 수정본 키맵은 확인 필요). | 코드 |
| 15 | do_tty_interrupt → copy_to_cooked | tty_io.c:342–345. 인터럽트 문맥에서 바로 cooked 처리로 넘어가는 호출 순서도: IRQ1 → keyboard_interrupt → put_queue → do_tty_interrupt(0) → copy_to_cooked(&tty_table[0]). 호출 순서도이지 상태도가 아님을 명시. | 코드 |
| 16 | copy_to_cooked (1) 루프와 CR/NL | tty_io.c:145–160. `while(!EMPTY(read_q) && !FULL(secondary))`, `GETCH`, 13→10(ICRNL), IGNCR, INLCR, IUCLC. 콘솔은 ICRNL만 켜져 있으므로 Enter(13)가 10으로 바뀜. | 코드 |
| 17 | copy_to_cooked (2) 줄 편집 | tty_io.c:161–199. ICANON일 때 KILL(^U)은 secondary.head를 줄 시작까지 DEC, ERASE(DEL=127)는 한 칸 DEC, 에코는 write_q에 127을 넣음. STOP/START는 `tty->stopped`만 바꿈(콘솔 출력에서 stopped를 검사하는 곳은 없음 — grep 결과 각주). | 코드 |
| 18 | copy_to_cooked (3) ISIG와 ^C | tty_io.c:200–209와 `tty_intr`(111–120). ^C가 `INTR_CHAR`와 같으면 `tty_intr(tty,INTMASK)` → pgrp가 같은 모든 task의 `signal`에 SIGINT 비트 OR, 글자는 secondary에 넣지 않고 `continue`. 12회차의 `ret_from_sys_call`(system_call.s:101–119) → `do_signal`로 연결. | 코드 |
| 19 | copy_to_cooked (4) 줄 카운트·에코·깨우기 | tty_io.c:210–228. 10 또는 EOF면 `secondary.data++`(완성된 줄 수), ECHO면 write_q에 넣고 `tty->write(tty)` 즉시 호출(제어문자는 ECHOCTL로 ^X 표기), `PUTCH(c,secondary)`, 루프 끝에 `wake_up(&tty->secondary.proc_list)`. | 코드 |
| 20 | tty_read (1) 잠들기 조건 | tty_io.c:230–260. VTIME/VMIN 처리(기본 VMIN=1, VTIME=0 → 그 분기 생략), `current->signal`이면 break, `EMPTY(secondary) || (L_CANON && !data && LEFT>20)`이면 `sleep_if_empty(&secondary)`. 정규 모드에서는 줄이 완성될 때까지 글자가 있어도 안 돌려준다는 점. | 코드 |
| 21 | tty_read (2) 복사와 반환 | tty_io.c:261–288. `GETCH(secondary,c)`, 10/EOF면 `data--`, EOF이고 ICANON이면 즉시 반환(길이 0 가능 → 사용자에겐 EOF), `put_fs_byte(c,b++)`, 정규 모드는 한 줄이라도 읽었으면 break. 시그널로 깨어나 0바이트면 `-EINTR`. | 코드 |
| 22 | sleep_if_empty와 wake_up | tty_io.c:122–128와 sched.c:167–186, 188–193 나란히. `cli()` 후 `while(!signal && EMPTY) interruptible_sleep_on(&proc_list)`. `wake_up`은 proc_list가 가리키는 한 태스크의 state=0. put_queue의 `movl $0,(%ecx)`(keyboard.S:106)도 같은 일을 read_q.proc_list에 하지만 0.11에서 read_q에 잠드는 코드는 없음(grep 근거 각주). | 코드 |
| 23 | 상태 변화도 ①: 글자 한 개의 위치 | 상태: 컨트롤러(0x60) → read_q → secondary → 사용자 버퍼; 분기 write_q → VGA. 전환 원인·변경 데이터(read_q.head / read_q.tail·secondary.head / secondary.tail·secondary.data / pos·x) ·유지 조건(FULL이면 폐기, EMPTY면 대기, FULL(secondary)이면 read_q에 남음). | 상태도 |
| 24 | 상태 변화도 ②: read()를 부른 태스크 | RUNNING → INTERRUPTIBLE(secondary.proc_list=current) → RUNNING. 전환 원인 3가지: wake_up(copy_to_cooked 끝), 시그널 보유 시 schedule()(sched.c:117–119), (VTIME 사용 시) alarm. 6·12회차 상태도와 같은 표기. 유지 조건: 줄 미완성 && 시그널 없음. | 상태도 |
| 25 | 비교 ①: termios 플래그 — 선언 vs 실제 참조 | 범위: include/termios.h 83–106(iflag), 169–183(lflag), oflag 99–106 전체. 표 열: 플래그 / tty_io.c가 검사(매크로 28–49행 + 사용처) / 콘솔 초기값. 참조됨: ICRNL·INLCR·IGNCR·IUCLC, OPOST·ONLCR·OCRNL·ONLRET·OLCUC, ISIG·ICANON·ECHO·ECHOCTL. 매크로만 있고 미사용: ECHOE·ECHOK·ECHOKE(정의 35–38행, 호출 없음). 미참조: IXON·IXOFF·ISTRIP·INPCK·PARMRK·ECHONL·NOFLSH·TOSTOP·IEXTEN 등. "선언됐다 ≠ 동작한다". | 비교 |
| 26 | 비교 ①-보충: c_cc 제어 문자 | tty.h:36–43의 8개 매크로 중 copy_to_cooked가 쓰는 것(INTR, QUIT, ERASE, KILL, EOF, START, STOP)과 선언만 된 것(SUSPEND — grep 결과 사용처 없음). 기본값 `INIT_C_CC` 해석표. | 비교 |
| 27 | 시연 A: 키 하나의 여정 (GDB) | 중단점 `keyboard_interrupt`, `copy_to_cooked`, `tty_read`. 셸 프롬프트에서 'a' 한 번. 각 중단점에서 `p tty_table[0].read_q.head/tail`, `p tty_table[0].secondary.head/tail/data`를 찍어 head가 1 전진 → secondary로 이동 → tty_read는 아직 잠든 채(줄 미완성)임을 기대 출력으로. | 시연 |
| 28 | 시연 A 캡처 | GDB 로그 캡처(lab, 수정 없음, `-S -s`). 각주: `keyboard_interrupt`는 어셈블리 심벌이라 `break`는 되지만 소스 줄 표시가 없음; 심벌 이름의 밑줄 접두 여부는 lab 툴체인 기준으로 확인. | 캡처 |
| 29 | 시연 B: Enter와 깨어남, ^C와 -EINTR | (1) Enter 입력 후 `copy_to_cooked` 끝(227행)에 중단점 → `p tty_table[0].secondary.data`=1, `p task[n]->state`가 0으로. (2) `cat` 실행 후 ^C: `tty_intr`에 중단점, `p task[n]->signal`의 SIGINT 비트, 이어서 `do_signal` 중단점. 기대: cat 종료, 프롬프트 복귀. | 시연 |
| 30 | 시연 B 캡처 | QEMU 화면 + GDB 로그. 코드 추론(시그널이 secondary에 들어가지 않음)과 관찰(cat이 죽고 ^C 글자 자체는 read로 전달되지 않음)을 구분해 표기. | 캡처 |
| 31 | 시연 C: ioctl로 ECHO 끄기 | 작은 사용자 프로그램(TCGETS → `c_lflag &= ~ECHO` → TCSETS → read 1줄 → 복원). tty_ioctl.c:126–133 경로. 기대: 입력이 화면에 안 보이다가 Enter 후 출력. 사전 캡처 대체 가능(stty 바이너리가 lab 루트 FS에 있는지 확인 필요). | 시연 |
| 32 | 출력 경로: write() → tty_write | sys_write(read_write.c:83–96) → rw_char → rw_ttyx → `tty_write`(tty_io.c:290–326). OPOST/ONLCR: '\n' 앞에 13 삽입(cr_flag), `sleep_if_full(&write_q)`, `tty->write(tty)`, 남으면 `schedule()`. | 코드 |
| 33 | con_write: VGA 텍스트 메모리에 쓰기 | console.c:445–470. `CHARS(write_q)`만큼 GETCH, state 0에서 `movw %ax,(pos)`(문자+attr 2바이트), pos+=2, x++, 줄 끝이면 `lf()`. 10→lf, 13→cr, 127→del, 8→백스페이스, 9→탭, 7→sysbeep. 끝에 `set_cursor()`(600–616). ESC 시퀀스 state 1/2는 범위 밖(간단 언급). | 코드 |
| 34 | con_init: 화면 종류와 인터럽트 등록 | console.c:617–689. setup.s가 0x90000에 남긴 ORIG_* (39–47)로 MDA/CGA/EGA 판별 → video_mem_start 0xb0000/0xb8000, 우상단에 "EGAc" 같은 표시 문자열, `gotoxy(ORIG_X,ORIG_Y)`, 키보드 게이트·PIC·0x61 리셋. 3회차 부팅 캡처의 우상단 문자열과 연결. | 코드 |
| 35 | printk도 같은 길 | printk.c:21–41: vsprintf 후 `push %fs; push %ds; pop %fs`로 fs를 커널 데이터로 바꾸고 `_tty_write(0, buf, i)` 호출. 20회차에서 printk를 쓸 때 "tty_write는 잠들 수 있다"(sleep_if_full)는 주의의 근거. | 코드 |
| 36 | 비교 ②: tty_ioctl의 명령 | 범위: tty_ioctl.c:125–203의 모든 case. 구현(TCGETS/TCSETS/TCSETSW/TCSETSF, TCGETA/TCSETA*, TCFLSH, TIOCGPGRP/TIOCSPGRP, TIOCOUTQ, TIOCINQ), 부분(TCSBRK — wait_until_sent/send_break가 빈 함수 46–54), 미구현 `-EINVAL`(TCXONC, TIOCEXCL/NXCL, TIOCSCTTY, TIOCSTI, TIOCGWINSZ/SWINSZ, TIOCM*, TIOCG/SSOFTCAR). | 비교 |
| 37 | 비교 ③: 문자 장치 MAJOR 0~7 | 범위: char_dev.c:85–93 `crw_table[]`. 1=rw_memory(그 안에서도 ram/mem/kmem은 -EIO, 3=null, 4=port만 동작), 4=rw_ttyx, 5=rw_tty(current->tty 없으면 -EPERM); 0,2,3,6,7은 NULL → `-ENODEV`. open.c:165–170의 리더 tty 결속도 함께. | 비교 |
| 38 | rs 콘솔과의 차이(짧게) | serial.c:53–59 `rs_write`는 큐에 글자가 있으면 UART 인터럽트만 켬(비동기). con_write는 호출 즉시 다 그림(동기). 같은 tty_write가 `tty->write` 포인터 하나로 두 장치를 다룬다는 점만 짚음. rs_io.s 상세는 범위 밖. | 배경 |
| 39 | 핵심 질문의 답 | 전체 경로를 한 장에: IRQ1 → keyboard_interrupt → key_table/do_self → put_queue(read_q.head++) → do_tty_interrupt → copy_to_cooked(secondary.head++, data++, echo→write_q→con_write) → wake_up → tty_read(secondary.tail++, put_fs_byte) → sys_read 반환. 각 화살표에 파일:줄. | 정리 |
| 40 | 오늘 만난 "0.11다운" 선택들 | 큐 오프셋을 어셈블리에 수동 기입(keyboard.S:21–26), 인터럽트 안에서 copy_to_cooked 직접 호출, wake_up은 태스크 하나만, 가득 차면 조용히 폐기(put_queue), ECHOE/ECHOK 매크로 미사용. 19회차 현대 커널 비교 예고. | 정리 |
| 41 | 이해 확인 | 아래 "이해 확인 질문과 정답" 4문항. 정답은 클릭 후 표시. | 질문 |
| 42 | 정리와 다음 회차 | 세 큐·두 상태도·플래그 표 요약. 18회차: "Ctrl-C는 왜 파이프라인 전체에 가고 셸은 살아남는가?" — 오늘 본 `tty_intr`의 `tty->pgrp`를 누가 정하는지(세션·프로세스 그룹·제어 터미널). 19회차 종합에서 오늘의 tty_read/tty_write가 파이프라인 지도의 시작과 끝이 된다. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
- **A. 키 하나의 여정**
  - 명령: `scripts/run.sh`(QEMU `-S -s`) 후 GDB에서 `target remote :1234`, `b keyboard_interrupt`, `b copy_to_cooked`, `b tty_read`, `c`. 셸 프롬프트가 뜨면 QEMU 창에서 'a' 한 번.
  - 관찰: 첫 중단(keyboard_interrupt)에서 `p tty_table[0].read_q.head`, `p tty_table[0].read_q.tail`; `finish` 대신 `b put_queue` 추가 후 `p/x $al`(스캔 코드 0x1E) → put_queue 통과 뒤 `read_q.head`가 +1; copy_to_cooked 중단 → `n`으로 루프 한 바퀴 뒤 `p tty_table[0].secondary.head`, `p tty_table[0].secondary.data`(0 유지), `p tty_table[0].write_q.head`(에코로 +1); tty_read 중단점은 셸이 이미 잠들어 있어 이번에는 안 걸리고, Enter 후에 `tty_read` 루프 재진입(258–259행 `sleep_if_empty`·`continue` 이후)에서 걸림.
  - 기대 출력: head 값이 각 단계에서 정확히 1씩 전진, data는 Enter 전 0 / 후 1.
  - 대체: 사전 캡처 `build/gdb-13-keystroke.txt`(기존 기록으로 표시). 주의: 키 입력은 QEMU 창 포커스 필요; GDB가 멈춘 동안 누른 키의 break 코드가 뒤늦게 도착해 keyboard_interrupt가 두 번 걸림(두 번째는 `none`).
- **B. ^C → SIGINT → -EINTR**
  - 명령: 셸에서 `cat` 실행(stdin 대기). GDB `b tty_intr`, `b do_signal`. QEMU 창에서 Ctrl-C.
  - 관찰: `tty_intr`에서 `p tty->pgrp`, `p mask`(INTMASK=1<<1=2), 이후 `p task[2]->signal`(cat의 task 번호는 `p current->pid`로 확인) 비트1; `do_signal`에서 `p signr`=2. 이어서 cat이 종료되고 셸이 프롬프트를 다시 그림.
  - 기대 출력: `cat` 종료, 셸 프롬프트. secondary에는 ^C가 들어가지 않음(`p tty_table[0].secondary.head`가 변하지 않음).
  - 대체: 사전 캡처 `build/gdb-13-sigint.txt`. cat이 lab 루트 FS에 없으면 `sh`의 read 대기(빈 프롬프트)에 대해 같은 절차.
- **C. ioctl(TCSETS)로 ECHO 끄기**
  - 명령: lab 게스트 안에서 컴파일 가능한 환경이면 20줄짜리 C 프로그램(tcgetattr 대신 `ioctl(0,TCGETS,&t)`), 아니면 사전 빌드 바이너리를 루트 FS에 넣어 실행.
  - 관찰: 입력 중 화면에 글자가 안 나타남 → Enter → 프로그램이 읽은 줄을 출력 → 복원 후 다시 에코됨. GDB는 `b set_termios`에서 `p/x tty->termios.c_lflag` 전후 비교.
  - 기대 출력: c_lflag 0xa0b(ISIG|ICANON|ECHO|ECHOCTL|ECHOKE = 01|02|010|01000|04000 = 0xa0b) → ECHO 비트(010) 꺼진 0xa03.
  - 대체: 사전 캡처 `build/qemu-13-noecho.png`. 게스트에 컴파일러가 없고 바이너리 투입 절차가 준비되지 않았으면 코드 설명만.

## 이해 확인 질문과 정답
1. **Q.** 'a' 키를 눌렀다 뗐다. `keyboard_interrupt`는 몇 번 실행되고, `read_q.head`는 몇 번 전진하는가? **A.** 두 번(make 0x1E, break 0x9E). head는 한 번만 전진 — break 코드의 key_table 항목은 `none`(keyboard.S:530–540)이라 put_queue를 부르지 않는다.
2. **Q.** 정규 모드에서 "ab"까지 치고 Enter를 아직 안 눌렀다. `read()`는 2바이트를 돌려주는가? **A.** 아니다. tty_read(256–257행)는 `L_CANON && !secondary.data && LEFT>20`이면 `sleep_if_empty`로 다시 잠든다. secondary.data는 10 또는 EOF가 들어올 때만 증가(210–211행).
3. **Q.** ^C를 누르면 'c'(0x03)는 secondary에 들어가는가? 그 글자를 read()가 받는가? **A.** 들어가지 않는다. ISIG가 켜져 있으면 copy_to_cooked(200–204행)가 `tty_intr`만 호출하고 `continue`한다. read 중이던 태스크는 시그널 때문에 깨어나(sched.c:117–119) 0바이트면 `-EINTR`(tty_io.c:285–286)을 돌려받는다.
4. **Q.** `termios.h`에 `ECHOE`가 있고 tty_io.c:35에 `L_ECHOE` 매크로도 있다. ECHOE를 끄면 백스페이스 에코가 달라지는가? **A.** 달라지지 않는다. `L_ECHOE`는 정의만 되고 어디서도 호출되지 않는다(grep). ERASE 에코는 `L_ECHO`만 본다(182–187행).

## 처음 등장하는 용어
- 스캔 코드(scan code): 키보드 컨트롤러가 키 하나의 누름(make)/뗌(break)에 대해 보내는 1바이트 코드. 글자 코드가 아니다.
- raw / cooked(정규, canonical) 모드: 줄 편집·제어 문자 해석을 커널이 하는지(ICANON) 여부.
- termios / c_iflag·c_oflag·c_lflag·c_cc: 터미널 동작을 정하는 플래그 묶음과 제어 문자 배열.
- 원형 버퍼(ring buffer)와 head/tail: 고정 크기 배열을 끝에서 처음으로 감아 쓰는 큐.
- 에코(echo): 입력 글자를 커널이 화면에 되돌려 그리는 것. 셸이 하는 일이 아니다.
- pgrp / 전경 프로세스 그룹: 같은 tty에 묶인 태스크 집합. `tty_intr`가 시그널을 보내는 범위.
- VGA 텍스트 메모리(0xb8000): 문자·속성 2바이트씩 80×25로 배열된 화면 메모리.
- EOI(End Of Interrupt): PIC에 처리 완료를 알리는 `outb 0x20, 0x20`.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- "키보드 인터럽트가 read()를 직접 깨운다"고 말하지 않는다. 깨우는 것은 `copy_to_cooked` 끝의 `wake_up(&secondary.proc_list)`이며, put_queue의 state=0(106행)은 read_q.proc_list에 대한 것으로 0.11에서는 사용되지 않는 경로다.
- "wake_up은 기다리는 모든 태스크를 깨운다"고 말하지 않는다. 0.11의 wake_up은 proc_list가 가리키는 태스크 하나의 state만 0으로 만들고, 나머지는 interruptible_sleep_on의 `goto repeat`(sched.c:176–179) 연쇄로 깨어난다.
- termios.h의 플래그 목록을 "0.11이 지원하는 기능 목록"으로 소개하지 않는다. 비교 슬라이드 25의 표가 기준이다.
- 콘솔 출력이 인터럽트 기반이라고 말하지 않는다. con_write는 호출 즉시 VGA 메모리에 동기로 쓴다. 인터럽트 기반인 것은 rs(serial.c:53–59)뿐이다.
- `tty->stopped`(^S/^Q)가 콘솔 출력을 실제로 멈춘다고 말하지 않는다. 값만 바뀌고 읽는 곳이 어디에도 없다(grep `stopped` 결과: tty_io.c:60 초기값, 192·196 대입뿐).
- 원본은 KBD_FINNISH 키맵(config.h:19)이라, US 키보드 기준 기호 위치 설명과 다를 수 있다. lab 수정본의 키맵 설정을 먼저 확인하고 말한다.
- 현대 리눅스의 line discipline, pty, 가상 콘솔 전환은 19회차 비교에서 개념만 언급하고 오늘은 다루지 않는다.

---

# 18. 세션·프로세스 그룹·제어 터미널

## 핵심 질문
Ctrl-C 한 번은 **어떤 프로세스들**에게 배달되며, 그 집합은 누가 정하는가? — 실행 중인 프로그램은 죽고 셸은 살아남는 이유는 커널의 어느 숫자에 있는가?

> 질문 다듬기 근거: 0.11 커널은 Ctrl-C를 `tty_table[n].pgrp`와 `pgrp`가 같은 태스크 전부에 보낸다(`kernel/chr_drv/tty_io.c:115–119`). 셸이 살아남는 방식은 (가) 셸이 같은 그룹에 있으면서 SIGINT를 무시하거나, (나) 셸이 작업마다 그룹을 따로 만들고 `TIOCSPGRP`로 전경 그룹을 바꾸는 것 두 가지가 모두 커널상 가능하다. 게스트 이미지(`lab/hdc-0.11.img`)의 `/bin/sh`가 어느 쪽인지는 소스로 알 수 없으므로(이미지 문자열에 `_setpgid`, `_tcsetpgrp`, "Job control is enabled" 흔적은 있음) **시연 A에서 GDB로 확인한 뒤에만** 말한다. "파이프라인 전체가 멈춘다"는 표현은 쓰지 않는다(0.11은 정지가 없다, 슬라이드 29).

## 학습 목표 (3~5개)
1. `task_struct`의 `pid/father/pgrp/session/leader/tty` 여섯 필드와 `tty_struct.pgrp`가 각각 무엇을 뜻하고 누가 언제 바꾸는지(INIT_TASK 초기값 → fork 상속 → setpgid/setsid → open → exit)를 상태 변화도로 그린다.
2. 사용자 프로그램의 `getpgrp()/setsid()/setpgid()/ioctl(TIOCSPGRP)` 호출을 `include/unistd.h` 번호 → `sys_call_table` → `kernel/sys.c`·`kernel/chr_drv/tty_ioctl.c` 구현까지 따라간다.
3. 제어 터미널을 얻는 조건(`fs/open.c:163–175`: 세션 리더, `tty<0`, major 4)과 잃는 경로(`setsid`, 리더 `do_exit`)를 빠짐없이 말한다.
4. 0.11 원본에서 시그널 비트를 켜는 모든 경로를 "배달 단위"(자기 자신 / 단일 pid / 프로세스 그룹 / 세션 / 전체)로 분류하고, 원본 `sys_kill`의 dangling else 때문에 `kill(-pgid, sig)`가 아무것도 하지 않는다는 사실과 `lab/` 수정본과의 차이를 설명한다.
5. 0.11에 **없는** 것(작업 제어 정지, SIGTTIN/SIGTTOU, TIOCSCTTY, 제어 터미널 소유 검사)을 소스 근거로 구분한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준)
| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/sched.h` | 4, 7–8 | `NR_TASKS 64`, `FIRST_TASK task[0]`, `LAST_TASK task[NR_TASKS-1]` |
| `include/linux/sched.h` | 89, 96 | `long pid,father,pgrp,session,leader;` / `int tty; /* -1 if no tty, so it must be signed */` |
| `include/linux/sched.h` | 113–134 (117, 121) | `INIT_TASK`: 117 `0,-1,0,0,0` = pid 0, father −1, pgrp 0, session 0, leader 0; 121 tty −1 |
| `kernel/fork.c` | 81, 83–84, 86, 88 | `*p = *current`(pgrp·session·tty 그대로 복사), pid·father 새로, `signal=0`, `leader = 0 /* process leadership doesn't inherit */` |
| `kernel/sched.c` | 348–356 | `sys_getpid` = `current->pid`, `sys_getppid` = `current->father` |
| `kernel/sys.c` | 176–199 | 주석 "I also don't fully understand sessions/pgrp etc." + `sys_setpgid` (0→current->pid, leader면 −EPERM, session 다르면 −EPERM, 못 찾으면 −ESRCH) |
| `kernel/sys.c` | 201–204 | `sys_getpgrp` = `current->pgrp` |
| `kernel/sys.c` | 206–214 | `sys_setsid`: `leader && !suser()` → −EPERM; leader=1; session=pgrp=pid; tty=−1 |
| `include/linux/kernel.h` | 21 | `suser()` = `current->euid == 0` |
| `lib/setsid.c` | 7–10 | `_syscall0(pid_t,setsid)` — 커널 lib의 유일한 세션 관련 래퍼(init용) |
| `include/unistd.h` | 80, 97, 114, 117, 124–126 | `__NR_getpid 20`, `__NR_kill 37`, `__NR_ioctl 54`, `__NR_setpgid 57`, `__NR_getppid 64`, `__NR_getpgrp 65`, `__NR_setsid 66` |
| `include/unistd.h` | 216–217, 228, 249–251 | `ioctl`, `kill`, `setpgid`, `getppid`, `getpgrp`, `setsid` 원형 |
| `include/linux/sys.h` | 83–85 | 표의 `sys_setpgid`, `sys_getppid`, `sys_getpgrp`, `sys_setsid` 위치 |
| `init/main.c` | 173–175 | init(pid 1)이 `/dev/tty0` open + dup 두 번 — leader가 아니므로 제어 터미널 획득 안 함 |
| `init/main.c` | 179–185 | `/etc/rc` 셸: setsid 없음 → pgrp 0, session 0, tty −1 상속 |
| `init/main.c` | 189–206 | 로그인 셸 루프: 195 close 0/1/2, **196 `setsid()`**, 197 `open("/dev/tty0")`, 200 execve `-/bin/sh`, 205 "child %d died with code %04x" |
| `fs/open.c` | 162–175 | tty 특례: major 4이고 `leader && tty<0`이면 `tty=MINOR`, `tty_table[tty].pgrp = current->pgrp`; major 5이고 `tty<0`이면 −EPERM |
| `fs/char_dev.c` | 21–32, 85–91 | `rw_ttyx`(minor 그대로) / `rw_tty`(`current->tty<0`이면 −EPERM, 아니면 `current->tty`로) / `crw_table` 4·5번 |
| `fs/ioctl.c` | 19–27, 30–46 | `ioctl_table` 4·5번 = `tty_ioctl`; `sys_ioctl`이 major로 분기 |
| `kernel/chr_drv/tty_ioctl.c` | 115–124 | `tty_ioctl`: major 5면 `dev=current->tty`, `dev<0`이면 **`panic("tty_ioctl: dev<0")`** |
| `kernel/chr_drv/tty_ioctl.c` | 165–173 | `TIOCSCTTY` → −EINVAL("NI"), `TIOCGPGRP` → `tty->pgrp` 복사, `TIOCSPGRP` → `tty->pgrp = get_fs_long(arg)`(검사 없음) |
| `include/termios.h` | 21–23 | `TIOCSCTTY 0x540E`, `TIOCGPGRP 0x540F`, `TIOCSPGRP 0x5410` |
| `kernel/chr_drv/tty_io.c` | 17–21 | `ALRMMASK/KILLMASK/INTMASK/QUITMASK/TSTPMASK` — TSTPMASK는 정의만, 사용처 없음 |
| `kernel/chr_drv/tty_io.c` | 51–59 | `tty_table[0]` 초기값, 59 `0, /* initial pgrp */` |
| `kernel/chr_drv/tty_io.c` | 111–120 | `tty_intr`: `pgrp<=0`이면 return(115–116), 같은 pgrp 모든 태스크 `signal |= mask`(117–119) |
| `kernel/chr_drv/tty_io.c` | 200–209 | `copy_to_cooked`의 ISIG 분기(17회차 내용, 오늘은 호출 지점만) |
| `kernel/chr_drv/tty_io.c` | 230–288, 290–326 | `tty_read`/`tty_write` — `pgrp`·`session`을 보지 않음(배경 그룹 검사 없음) |
| `kernel/exit.c` | 35–44 | `send_sig`: 권한(priv / 같은 euid / suser) 후 비트 OR |
| `kernel/exit.c` | 46–54 | `kill_session`: 같은 `session`의 모든 태스크(task[0] 제외)에 SIGHUP 비트 |
| `kernel/exit.c` | 56–81 | 주석 "XXX need to check permissions…" + `sys_kill` — 66 `pgrp == current->pid`, **73–79 dangling else** |
| `kernel/exit.c` | 102–135 (108–114, 124–125, 128–129, 132) | `do_exit`: 자식 father=1, 리더면 `tty_table[tty].pgrp = 0`, 리더면 `kill_session()`, `tell_father` |
| `kernel/exit.c` | 142–164 (158–163) | 비교용: `sys_waitpid`의 `pid==0`은 `current->pgrp`, `pid<-1`은 `-pid`와 비교(중괄호 있음, 정상) |
| `kernel/signal.c` | 93–101 | `do_signal`: `sa_handler==1`(SIG_IGN) → return; 0(SIG_DFL) → SIGCHLD 외 전부 `do_exit(1<<(signr-1))` |
| `fs/exec.c` | 322–323 | exec 시 32개 `sa_handler`를 모두 NULL로 — SIG_IGN도 초기화 |
| `include/signal.h` | 12–14, 29–34, 45–46 | SIGHUP 1/SIGINT 2/SIGQUIT 3, SIGCHLD 17 … SIGTSTP 20, SIGTTIN 21, SIGTTOU 22, `SIG_DFL 0`, `SIG_IGN 1` |
| 비교용 `lab/kernel/exit.c` | `sys_kill` | lab 수정본은 73–79에 중괄호를 넣어 **동작이 원본과 다름**(`build/source-changes.patch`의 exit.c 항목) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도 ① (필수, 슬라이드 15): 한 태스크의 (pgrp, session, leader, tty) 4-튜플.**
  상태와 전환:
  `INIT_TASK (0, 0, 0, −1)` —[fork: `*p=*current`, leader=0 (fork.c:81, 88)]→ `상속 상태 (부모 pgrp, 부모 session, 0, 부모 tty)` —[setpgid(0,g): leader 아님·같은 session (sys.c:191–195)]→ `(g, 그대로, 0, 그대로)` —[setsid: leader 아니거나 suser (sys.c:208–212)]→ `세션 리더, 터미널 없음 (pid, pid, 1, −1)` —[open major 4, leader && tty<0 (open.c:165–167)]→ `제어 터미널 보유 (pid, pid, 1, minor)` + 부수 효과 `tty_table[minor].pgrp = pid` —[exit (exit.c:124–129)]→ `ZOMBIE` + 부수 효과 `tty_table[minor].pgrp = 0`, 같은 session 전체 SIGHUP.
  각 화살표에 변경 데이터와 유지 조건(예: setsid 뒤에도 fd 0/1/2는 열린 채 유지되고 `rw_ttyx` 경로로 읽고 쓸 수 있음 — `char_dev.c:21–25`는 `current->tty`를 보지 않는다)을 적는다. 실패 전환(−EPERM, −ESRCH)은 점선 자기 루프.
- **상태 변화도 ② (보조, 슬라이드 16): `tty_table[0].pgrp` 값의 생애.**
  `0 (tty_io.c:59)` —[로그인 셸이 setsid 후 open (main.c:196–197 → open.c:167)]→ `셸 pid S` —[누군가 TIOCSPGRP x (tty_ioctl.c:171–173)]→ `x` —[다시 TIOCSPGRP S]→ `S` —[세션 리더 exit (exit.c:124–125)]→ `0` —[init이 새 셸 fork (main.c:189–200)]→ `새 셸 pid`. 쓰는 곳은 이 셋(+초기값)뿐, 읽는 곳은 `tty_intr`(115, 118)과 `TIOCGPGRP`(169)뿐임을 grep 결과로 함께 보인다. 값이 0인 동안 Ctrl-C는 아무에게도 가지 않는다(115–116).
- **모드·선택지 비교 ① (필수, 슬라이드 23): 범위 = "0.11 원본에서 태스크의 `signal` 비트를 켜는 모든 코드 경로"를 대상 선택 단위로 분류.** (12회차의 `sys_kill` pid 4갈래 표는 다시 만들지 않고, 그 표를 "배달 단위" 축으로 재배치한다.)
  - 자기 자신: `fs/pipe.c:49` SIGPIPE, `kernel/math/math_emulate.c:34` SIGFPE, `kernel/sched.c:113–115` SIGALRM(자기 alarm 만료).
  - 단일 태스크(지정 pid/포인터): `sys_kill` pid>0(`exit.c:69–72`), `tell_father` SIGCHLD(`exit.c:93`), 고아 좀비 → `task[1]` SIGCHLD(`exit.c:113`), `math_emulate.c:41` last_task_used_math.
  - 프로세스 그룹: `tty_intr`(기준 `tty->pgrp`, 권한 검사 없음, `tty_io.c:117–119`), `sys_kill` pid==0(기준 **`current->pid`**, priv=1, `exit.c:65–68`), `sys_kill` pid<−1(기준 `-pid`, `exit.c:76–79` — **원본에서는 도달 불가**).
  - 세션: `kill_session`(기준 `current->session`, SIGHUP 고정, 리더 exit 때만, 권한 검사 없음, `exit.c:46–54`).
  - 전체: `sys_kill` pid==−1(`exit.c:73–75` — 원본에서는 dangling else 때문에 "처음 성공한 한 태스크 + 그 아래 슬롯 중 pgrp==1인 태스크"로 왜곡).
  비교 축: 선택 기준 필드 / 시그널 번호 고정 여부 / 권한 검사(`send_sig` 경유 여부) / task[0] 포함 여부 / 원본 src와 lab의 차이.
- **모드·선택지 비교 ② (필수, 슬라이드 14): 범위 = "제어 터미널 관련 open/ioctl 결과" — `sys_open`의 문자 장치 분기 전부(`open.c:163–175`) + `tty_ioctl`의 TIOCSCTTY.**
  (a) major 4, `leader && tty<0` → 획득: `tty=minor`, `tty_table[minor].pgrp = pgrp` / (b) major 4, leader이고 이미 `tty>=0` → 그냥 열림, 변화 없음 / (c) major 4, leader 아님 → 그냥 열림, 제어 터미널 없음(init, `/etc/rc` 셸이 이 경우) / (d) major 5(`/dev/tty`), `tty>=0` → 열림, 이후 I/O는 `current->tty`로(`char_dev.c:27–32`) / (e) major 5, `tty<0` → −EPERM(`open.c:169–174`) / (f) `ioctl(TIOCSCTTY)` → −EINVAL(`tty_ioctl.c:165–166`). 각 행에 "다른 세션이 이미 그 tty를 갖고 있는지 검사하는가?" 열을 두고 전부 "검사 없음"으로 표시.

## 120분 운영안
| 슬라이드 | 분 | 진행 |
|---|---|---|
| 01–03 | 6 | 핵심 질문, 20회차 지도(17 터미널 I/O 다음, 19 종합 앞), 17회차 끝의 `tty_intr`에서 출발 |
| 04–12 | 22 | 개념(프로세스·그룹·세션·제어 터미널), task_struct 필드와 INIT_TASK, 사용자 예제 1(`sess.c`)과 getpgrp/getppid 경로, fork 상속, init과 로그인 셸, `sys_setsid`, `lib/setsid.c` |
| 13–17 | 18 | `sys_open` tty 특례, 비교 ②(제어 터미널 조건), 상태 변화도 ①②, `tty_intr` 재확인 |
| 18–24 | 22 | `sys_setpgid`와 검사하지 않는 것, 사용자 예제 2(`pgkill.c`), 원본 `sys_kill`의 dangling else, `kill(0)` 기준, 비교 ①(배달 단위), `kill_session`/do_exit |
| 25–29 | 14 | 사용자 예제 3(`fgswap.c`)과 TIOCSPGRP, `/dev/tty` 경로와 panic, 셸이 살아남는 두 방식, 데몬화 패턴, 0.11 미지원 |
| 30–36 | 28 | 강사 시연 A/B/C + 캡처 |
| 37–40 | 10 | 질문의 답, 현대 커널 1장, 이해 확인, 정리·19 예고 |

## 슬라이드 계획
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 18. 세션·프로세스 그룹·제어 터미널 | 핵심 질문 "Ctrl-C 한 번은 어떤 프로세스들에게 배달되며, 그 집합은 누가 정하는가?" 오늘 끝에 GDB의 태스크 표와 `tty_table[0].pgrp` 한 숫자로 답한다고 예고. | 제목 |
| 02 | 20회차 지도 | 20회차 표에서 18 강조. 17(키 → `copy_to_cooked` → `tty_intr`, "어떻게 도착하는가")과 18("누구에게 배달하는가"), 19(`ls / \| cnt` 종합)의 연결선. 12(시그널: 비트와 do_signal), 07(fork 상속)도 점선 연결. | 지도 |
| 03 | 17회차의 마지막 줄에서 출발 | `tty_io.c:117–119` 세 줄만: `if (task[i] && task[i]->pgrp==tty->pgrp) task[i]->signal |= mask;`. 질문 둘: ① `task[i]->pgrp`는 누가 정했나 ② `tty->pgrp`는 누가 정했나. 오늘은 이 두 숫자를 쓰는 코드를 전부 찾는다. | 배경 |
| 04 | 네 개의 이름 | 그림: 세션 ⊃ 프로세스 그룹 ⊃ 프로세스, 세션 하나 ↔ 제어 터미널 하나, 터미널 하나 ↔ 전경 그룹 번호 하나. 0.11 필드 대응: 세션=`session`, 세션 리더=`leader`(=1), 그룹=`pgrp`, 제어 터미널=`tty`(minor, −1=없음), 전경 그룹=`tty_struct.pgrp`. "그룹 리더" 필드는 없다(`pgrp==pid`일 뿐). | 배경 |
| 05 | task_struct에서 오늘 쓰는 필드 | `include/linux/sched.h:89` `long pid,father,pgrp,session,leader;`, `:96` `int tty; /* -1 if no tty, so it must be signed */`. `father`는 포인터가 아니라 pid 숫자. 구조체 그림에서 6개만 색칠. | 코드 |
| 06 | 모든 값의 시작: INIT_TASK | `sched.h:113–134` 중 117 `/* pid etc.. */ 0,-1,0,0,0` → pid 0, father −1, pgrp 0, session 0, leader 0; 121 `/* fs info */ -1,…` → tty −1. task[0]은 세션 리더도 아니고 터미널도 없다. 이후 모든 태스크가 여기서 복사된다(07회차). | 코드 |
| 07 | 사용자 예제 1: `sess.c` (수업용 lab 추가 프로그램, 원본 src 아님) | 짧은 C: `printf("pid=%d ppid=%d pgrp=%d\n", getpid(), getppid(), getpgrp())` → fork → 자식에서 `setsid()` 반환값과 다시 `getpgrp()`, `open("/dev/tty",O_RDWR)` 반환값, `open("/dev/tty0",O_RDWR)` 반환값, `pause()`. 아래 "강사 시연 B"의 코드 전문. 예상 출력은 시연 B에서. | 코드 |
| 08 | getpgrp·getppid는 필드 하나 읽기 | `unistd.h:125` `__NR_getpgrp 65`, `:124` `__NR_getppid 64`, `:80` `__NR_getpid 20` → `sys.h:83–85` 표 위치 → `sys.c:201–204` `return current->pgrp;`, `sched.c:348–356` `current->pid`/`current->father`. 05회차 래퍼(`_syscall0`) → 04회차 `int $0x80` 경로 재사용. | 코드 |
| 09 | fork가 물려주는 것, 물려주지 않는 것 | `fork.c:81` `*p = *current` → pgrp·session·tty 그대로. `:83–84` pid·father 새로. `:86` signal=0. `:88` `p->leader = 0; /* process leadership doesn't inherit */`. 결론: 자식은 부모와 **같은 그룹·같은 세션·같은 제어 터미널**, 단 리더는 아님. | 코드 |
| 10 | init과 첫 로그인 셸의 숫자 | `init/main.c:173–175` init이 `/dev/tty0`을 열지만 leader=0 → 제어 터미널 없음(pgrp 0, session 0, tty −1 유지). `:179–185` `/etc/rc` 셸도 동일. `:194–200` 로그인 셸 자식: 195 close, **196 `setsid()`**, 197 `open("/dev/tty0")`, 200 execve `-/bin/sh`. 표: task0 / init / rc 셸 / 로그인 셸의 (pid, pgrp, session, leader, tty) 기대값(코드 추론, pid 숫자는 시연 A에서 확인). | 코드 |
| 11 | `sys_setsid` 다섯 줄 | `sys.c:206–214`. 208 `current->leader && !suser()` → −EPERM; 210 leader=1; 211 `session = pgrp = pid`; 212 **`tty = -1`**; 213 새 pgrp 반환. 주의: 게스트 셸은 root(`suser()`=`euid==0`, `kernel.h:21`)라 리더가 두 번 불러도 −EPERM이 나지 않는다. POSIX의 "같은 번호의 그룹이 이미 있으면 EPERM" 검사도 없다. | 코드 |
| 12 | 커널 lib에는 setsid 래퍼만 | `lib/setsid.c:7–10` `_syscall0(pid_t,setsid)` — init(`main.c:196`)이 쓰기 때문. setpgid/getpgrp 래퍼는 커널 소스 `lib/`에 없고, 사용자 프로그램은 게스트 libc를 쓴다(05회차). 게스트 libc가 없으면 `_syscall2(int,setpgid,…)`로 직접 만든다는 대안. | 코드 |
| 13 | `sys_open`의 tty 특례 | `fs/open.c:162–175` 코드. 164 major 4(`/dev/ttyx`) → 165 `leader && tty<0`이면 166 `tty = MINOR`, 167 `tty_table[tty].pgrp = current->pgrp`. 169 major 5(`/dev/tty`) → `tty<0`이면 −EPERM. "제어 터미널은 **세션 리더가 터미널 없이 처음 연 tty**"가 0.11의 정의. | 코드 |
| 14 | 비교 ②: 제어 터미널 관련 open/ioctl 결과 | 범위 = `open.c:163–175` 분기 전부 + TIOCSCTTY. 표 (a)~(f)(위 "비교 ②" 참고). 열: 조건 / 결과 / `current->tty` 변화 / `tty_table[].pgrp` 변화 / 다른 세션 소유 검사(전부 "없음") / 0.11에서 이 경우인 실제 프로세스(로그인 셸=a, init·rc 셸=c, 사용자 `/dev/tty`=d·e). | 비교 |
| 15 | 상태 변화도 ①: 한 태스크의 (pgrp, session, leader, tty) | 위 "상태 변화도 ①". 상태 5개, 전환 원인(fork/setpgid/setsid/open/exit)과 파일:줄, 실패 루프(−EPERM/−ESRCH), 부수 효과(`tty_table[].pgrp` 대입, SIGHUP)를 별색 화살표로. 유지 조건: setsid 뒤에도 기존 fd는 그대로 사용 가능. | 상태도 |
| 16 | 상태 변화도 ②: `tty_table[0].pgrp`의 생애 | 위 "상태 변화도 ②". 쓰는 곳 3곳(open.c:167, tty_ioctl.c:172, exit.c:125)+초기값(tty_io.c:59), 읽는 곳 2곳(tty_io.c:115·118, tty_ioctl.c:169)을 grep 결과 캡처로 함께. 값 0 = "Ctrl-C가 아무에게도 가지 않음". | 상태도 |
| 17 | `tty_intr` 다시 보기: "누구에게" | `tty_io.c:111–120`. 115–116 `pgrp <= 0`이면 아무것도 안 함 → init·rc 셸(pgrp 0)은 Ctrl-C를 절대 받지 않는다. 117–119 task[0]도 포함해 전 슬롯을 돌며 `pgrp` 일치만 본다: session·uid·권한 검사 없음, 깨우기 없음(깨우는 것은 `sched.c:117–119`, 12회차). ISIG 분기(200–209)는 17회차 참조. 비트가 켜져도 `sched.c:117–119`는 `TASK_INTERRUPTIBLE`만 깨우므로, 파이프에서 `sleep_on`(`fs/pipe.c:22, 52` → `sched.c:151–161`, UNINTERRUPTIBLE)으로 잠든 태스크는 Ctrl-C로 바로 깨어나지 않는다(배달 ≠ 즉시 종료). | 코드 |
| 18 | `sys_setpgid`: Linus의 고백 | `sys.c:176–180` 주석("I also don't fully understand sessions/pgrp etc.") + 181–199. 185–188 0은 `current->pid`로 대체, 189–190 pid 탐색, 191–192 대상이 세션 리더면 −EPERM, 193–194 다른 세션이면 −EPERM, 195 `pgrp = pgid`, 198 −ESRCH. | 코드 |
| 19 | `setpgid`가 검사하지 않는 것 | 검사함: 대상이 leader 아님, 대상과 호출자가 같은 session. 검사 안 함: 대상이 나 또는 내 자식인지(같은 세션의 아무 프로세스나 바꿀 수 있음), `pgid`가 이미 존재하는 그룹인지·그 그룹이 같은 세션인지, 대상이 이미 exec했는지. 그래서 "자식이 먼저냐 부모가 먼저냐" 경쟁(부모·자식 양쪽에서 setpgid)도 0.11에서는 결과가 같다. | 코드 |
| 20 | 사용자 예제 2: `pgkill.c` (수업용 lab 추가 프로그램, 원본 src 아님) | 자식 A: `setpgid(0,0); pause();`, 자식 B: `setpgid(0,A); pause();`, 부모도 `setpgid(A,A)`(경쟁 회피 관용구), `sleep(1)` 후 `kill(-A, SIGTERM)` 반환값 출력, `waitpid(A/B, &st, WNOHANG)`로 죽었는지 확인, 끝에 `kill(A,SIGKILL); kill(B,SIGKILL)`로 정리. "강사 시연 C" 코드. | 코드 |
| 21 | 원본 `sys_kill`의 dangling else | `exit.c:73–79` 원문 들여쓰기 그대로 보이고, 실제 구문 트리를 옆에: 76행 `else`는 75행 `if (err = send_sig(…))`에 붙는다. 결과(원본 src, 코드 추론 + 호스트에서 같은 구조의 축소 C로 재현): `kill(-g, sig)` (g>1)는 어느 갈래에도 해당하지 않아 **아무에게도 보내지 않고 0 반환**; `kill(-1, sig)`는 위 슬롯부터 보다가 첫 성공 뒤 남은 슬롯 중 `pgrp==1`인 것만. `lab/kernel/exit.c`는 중괄호를 넣어 의도대로 동작 → 시연 결과는 원본과 다름을 각주로. waitpid(`exit.c:158–163`)는 중괄호가 있어 정상. | 코드 |
| 22 | `kill(0, sig)`의 기준은 내 pid | `exit.c:65–68`: `(*p)->pgrp == current->pid` — "내 그룹"이 아니라 "내 pid가 번호인 그룹". 호출자가 그룹 리더(`pgrp==pid`)일 때만 POSIX와 같다. 대조: `sys_waitpid`의 `pid==0`은 `current->pgrp`(`exit.c:158–160`). priv=1이라 권한 검사도 생략. 12회차 표의 "pid==0: 내 pgrp 전체"를 이 장에서 정정. | 코드 |
| 23 | 비교 ①: 시그널 배달 단위 | 범위 = 0.11 원본에서 `signal` 비트를 켜는 모든 경로(grep `signal |=`, `send_sig(`). 행: 자기 자신(pipe.c:49, math_emulate.c:34, sched.c:113–115) / 단일 태스크(sys_kill pid>0, tell_father exit.c:93, task[1] exit.c:113, math_emulate.c:41) / 프로세스 그룹(tty_intr, sys_kill 0, sys_kill <−1) / 세션(kill_session) / 전체(sys_kill −1). 열: 선택 기준 필드, 시그널 고정 여부, 권한 검사, task[0] 포함, 원본 vs lab. "그룹 단위로 **확실히** 동작하는 경로는 원본에서 `tty_intr` 하나뿐"이라는 관찰로 마무리. | 비교 |
| 24 | 세션 리더의 퇴장: `do_exit`와 `kill_session` | `exit.c:124–125` 리더이고 tty가 있으면 `tty_table[tty].pgrp = 0`; `:128–129` 리더면 `kill_session()`; `:46–54` 같은 session 전부(task[0] 제외, 자기 자신 포함)에 SIGHUP 비트. SIGHUP 기본 동작은 `do_exit(1<<0)`(`signal.c:96–100`). 그래서 로그인 셸이 끝나면 같은 세션의 백그라운드 작업도 끝나고, init이 `main.c:205` "child %d died…"를 찍고 새 셸을 띄운다. setsid로 나간 프로세스는 세션이 달라 살아남는다. | 코드 |
| 25 | 사용자 예제 3: `fgswap.c` — Ctrl-C 대상 바꾸기 (수업용 lab 추가 프로그램, 원본 src 아님) | 자식: `setpgid(0,0); for(;;) pause();`. 부모: `ioctl(0,TIOCGPGRP,&old)` 출력 → `ioctl(0,TIOCSPGRP,&child)` → "Ctrl-C를 누르세요" → `wait(&st)` → `ioctl(0,TIOCSPGRP,&old)` 복구. 경로: `unistd.h:114` `__NR_ioctl 54` → `fs/ioctl.c:30–46` major 4 → `ioctl_table[4]=tty_ioctl` → `tty_ioctl.c:171–173`. 기대: Ctrl-C에 자식만 죽고(status 0x0002 = `1<<(SIGINT-1)`), 부모는 복구 메시지 출력. | 코드 |
| 26 | TIOCSPGRP와 `/dev/tty`의 빈틈 | `tty_ioctl.c:171–173`: 호출자 세션·권한·그룹 존재 여부를 보지 않고 아무 숫자나 대입(tty fd만 있으면 누구나). `:118–121`: `/dev/tty`(major 5) fd로 ioctl할 때 `current->tty<0`이면 **panic**. 경로: `/dev/tty`를 연 뒤(tty≥0) `setsid()`(tty=−1)하고 같은 fd로 ioctl → 커널 정지. 시연하지 않는다(코드 추론으로만 설명). 반면 같은 상황의 read/write는 `rw_tty`가 −EPERM(`char_dev.c:29–30`). | 코드 |
| 27 | 셸은 왜 살아남는가: 가능한 두 방식 | (가) 같은 그룹 + 셸이 SIGINT 무시: `do_signal`의 `sa_handler==1 → return`(`signal.c:94–95`); 자식은 exec에서 처분이 모두 SIG_DFL로 초기화(`exec.c:322–323`, SIG_IGN도 초기화)되어 죽는다 → 이 방식이면 `cmd &`도 Ctrl-C에 죽는다. (나) 작업마다 setpgid + TIOCSPGRP: 셸은 전경 그룹 밖에 있어 비트 자체가 켜지지 않는다. 커널은 둘 다 허용. 이미지의 셸이 어느 쪽인지는 시연 A 결과로 이 장에 표시(캡처 전에는 "확인 전"). | 정리 |
| 28 | 사용자 예제 4: 데몬화 패턴 (0.11 범위) | 코드: `if (fork()) _exit(0);` → `setsid();` → `if (fork()) _exit(0);` → `chdir("/");` → `close(0); close(1); close(2);`. 0.11 근거: 1차 fork 뒤 자식은 leader 아님(fork.c:88) → setsid 성공; setsid로 tty=−1 → Ctrl-C·로그인 셸 종료 SIGHUP과 무관(세션 다름); 2차 fork로 leader가 아니게 되어 나중에 tty를 열어도 `open.c:165` 조건 불충족 → 콘솔을 "빼앗지" 않음. 2차 fork를 빼고 `/dev/tty0`을 열면 콘솔의 전경 그룹이 데몬으로 바뀐다(시연 B). umask·/dev/null 리다이렉션 등 현대 관용구는 언급만. | 코드 |
| 29 | 0.11에 없는 것: 작업 제어 정지와 배경 검사 | `TASK_STOPPED`는 정의·검사만, 대입 없음(06회차 사실). `TSTPMASK`(`tty_io.c:21`)·`SUSPEND_CHAR`(`tty.h:43`)는 정의만, `copy_to_cooked`에 ^Z 분기 없음 → ^Z는 그냥 글자. SIGSTOP/SIGTSTP를 kill로 보내면 기본 동작이 `do_exit`(`signal.c:96–100`) — 정지가 아니라 종료. SIGTTIN/SIGTTOU는 번호만(`signal.h:33–34`), `tty_read`/`tty_write`(230–326)는 호출자 pgrp를 보지 않아 배경 그룹도 그대로 읽고 쓴다. TIOCSCTTY −EINVAL, TIOCNOTTY 없음. 셸에 fg/bg 문자열이 있어도 커널이 정지를 지원하지 않는다. | 비교 |
| 30 | 시연 환경과 GDB 매크로 `ps0` | `lab/` QEMU i386 `-s -S` + GDB `target remote :1234`, 원본 미수정 빌드. lab 심볼: `tty_intr`, `sys_setsid`, `sys_setpgid`, `sys_kill`, `kill_session`, `do_exit`, `tty_ioctl`, `sys_open`, `task`, `tty_table`(`lab/System.map`에서 확인, `_` 접두 없음). `ps0` 매크로(아래 시연 공통)로 64슬롯의 pid/father/pgrp/session/leader/tty/state와 `tty_table[0].pgrp`를 한 화면에. lab `sys_kill`이 원본과 다르다는 각주. | 시연 |
| 31 | 시연 A: 부팅 직후 세션 표, 그리고 `cat` 실행 중 | 부팅 후 Ctrl-C(GDB)로 정지 → `ps0`. 이어 셸에서 `cat` 실행 → 다시 정지 → `ps0`. `b sys_setpgid`, `b tty_ioctl if cmd==0x5410`로 셸이 작업 제어 호출을 하는지 확인. 셸에서 `exit` → init의 "child N died" 메시지와 새 셸. | 시연 |
| 32 | 캡처 A | `ps0` 출력 2장(부팅 직후 / `cat` 실행 중) 나란히 + QEMU 콘솔. 관찰 포인트: task0·init·rc 계열의 pgrp 0, 로그인 셸의 `leader=1, session=pgrp=pid, tty=0`, `tty_table[0].pgrp`가 셸 pid인지 cat의 pid인지 → 슬라이드 27의 (가)/(나) 판정. 각주: lab 빌드, 원본 미수정, 캡처 일시. | 캡처 |
| 33 | 시연 B: `sess.c` — setsid 전후와 터미널 빼앗기 | `watch tty_table[0].pgrp`(하드웨어 감시점)를 걸고 `./sess` 실행. 감시점이 멈추는 위치(`sys_open` → open.c:167 해당 줄)와 `bt`, `ps0`. 이어 Ctrl-C: 셸 작업이 아니라 sess 자식이 죽는지 확인. 자식 종료 시 감시점이 `do_exit`(exit.c:125)에서 다시 멈춤 → 값 0. | 시연 |
| 34 | 캡처 B | 게스트 출력(setsid 반환 = 자식 pid, `/dev/tty` = −1, `/dev/tty0` = fd 번호) + GDB 감시점 로그 3회(open → Ctrl-C 후 exit → 0). 이후 셸의 Ctrl-C가 듣는지 여부를 함께 기록(셸이 TIOCSPGRP로 되돌리지 않으면 `fgswap` 류의 프로그램으로 셸 pgrp를 다시 넣어야 함). | 캡처 |
| 35 | 시연 C: `pgkill`과 `fgswap` | (1) `./pgkill` — lab에서 `kill(-A)` 결과와 두 자식 종료 확인, `b sys_kill`에서 `p pid`(음수) 확인. 원본에서는 같은 호출이 0만 반환하고 아무도 죽지 않는다는 점을 슬라이드 21 코드로 대조. (2) `./fgswap` — `b tty_ioctl if cmd==0x5410`, `p tty->pgrp` 전후, Ctrl-C 후 `b tty_intr`에서 `p tty->pgrp`가 자식 pid인지. | 시연 |
| 36 | 캡처 C | pgkill 출력(kill 반환값, waitpid 결과·status 0x4000 = `1<<(SIGTERM-1)`) + fgswap 출력(before/now/child died status 0002/restored) + GDB 로그. 각주: "lab의 sys_kill은 원본과 다르게 수정됨 — 원본 결과는 코드 추론". | 캡처 |
| 37 | 질문의 답 | 한 장 흐름: ^C → `copy_to_cooked`(17) → `tty_intr` → **`task[i]->pgrp == tty_table[0].pgrp`**인 태스크 전부. 왼쪽 숫자는 fork 상속(fork.c:81)·setpgid(sys.c:195)·setsid(sys.c:211)가, 오른쪽 숫자는 open(open.c:167)·TIOCSPGRP(tty_ioctl.c:172)·리더 exit(exit.c:125)가 정한다. 셸이 사는 이유 = 시연 A에서 확인한 방식((가) 또는 (나)). 커널은 정책을 정하지 않고 숫자 비교만 한다. | 정리 |
| 38 | 현대 커널과의 차이 (1장) | 현대 Linux: pgrp·session은 `struct pid`로 관리, setpgid는 "자신 또는 exec 전의 자식, 같은 세션의 기존 그룹"만 허용, 제어 터미널 획득은 세션 리더 + 소유자 없는 tty(또는 TIOCSCTTY), 배경 그룹의 read/write에 SIGTTIN/SIGTTOU, ^Z → SIGTSTP 정지와 SIGCONT 재개, 제어 프로세스 종료 시 전경 그룹에 SIGHUP. 0.11: 숫자 대입과 비교뿐. 상세 비교는 19회차. | 배경 |
| 39 | 이해 확인 질문 | 아래 4문항. 정답은 클릭 후 표시. | 질문 |
| 40 | 정리와 다음 회차 | 정리 4줄: ① Ctrl-C 대상 = `pgrp == tty->pgrp` ② 제어 터미널 = 터미널 없는 세션 리더가 처음 연 tty ③ 리더 퇴장 = tty pgrp 0 + 세션 전체 SIGHUP ④ 원본 `kill(-pgid)`는 동작하지 않는다. 19 예고: "`ls / \| cnt` 한 줄 — 셸은 fork를 몇 번 하고, 두 프로세스는 같은 pgrp인가? 파이프(16)·fd(15)·exec(10)·wait(11)·tty(17)·오늘의 pgrp가 한 줄에 모두 나온다." 주의: 게스트 이미지에 `wc`가 없으므로 19회차 시연 명령은 19회차에서 대체를 정한다(여기서는 예고 문구만). | 정리 |

## 강사 시연
공통: `lab/`에서 QEMU를 `-s -S`로 띄우고 GDB `target remote :1234`, `file lab/tools/system`(lab 빌드 산출물 경로는 PPTX 제작 시 확인). 셸 프롬프트까지 부팅한 뒤 시연. 사용자 프로그램 `sess.c`/`pgkill.c`/`fgswap.c`는 **수업용 lab 추가 프로그램(원본 src 아님)**이며, 기본안은 게스트 gcc 빌드 → 실패 시 호스트 크로스 컴파일 후 `lab/hdc-0.11.img`에 복사 → 그래도 안 되면 사전 캡처("기존 기록")로 대체. 캡처 경로 `materials/18-session/captures/`.

GDB 매크로(구조체 디버그 정보가 lab 빌드에 있어야 함 — 없으면 `x/` 오프셋 덤프로 대체):
```
define ps0
  set $i = 0
  while $i < 64
    if task[$i]
      printf "%2d pid=%d fa=%d pgrp=%d sess=%d lead=%d tty=%d st=%d\n", $i, task[$i]->pid, task[$i]->father, task[$i]->pgrp, task[$i]->session, task[$i]->leader, task[$i]->tty, task[$i]->state
    end
    set $i = $i + 1
  end
  printf "tty_table[0].pgrp=%d\n", tty_table[0].pgrp
end
```

`sess.c` (수업용 lab 추가 프로그램, 원본 src 아님):
```c
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
int main(void)
{
	printf("before: pid=%d ppid=%d pgrp=%d\n", getpid(), getppid(), getpgrp());
	if (fork() == 0) {
		int s = setsid();
		printf("child : setsid=%d pgrp=%d\n", s, getpgrp());
		printf("child : open(/dev/tty)=%d\n", open("/dev/tty", O_RDWR));
		printf("child : open(/dev/tty0)=%d\n", open("/dev/tty0", O_RDWR));
		pause();
		_exit(0);
	}
	sleep(1);
	return 0;
}
```

- **A. 부팅 직후 세션 표와 셸의 작업 제어 여부**
  - 명령: 부팅 완료 후 GDB에서 Ctrl-C → `ps0` → `c`. `b sys_setpgid`, `b tty_ioctl if cmd==0x5410`(TIOCSPGRP) 설정 후 게스트에서 `cat` 실행. 중단점에 걸리면 `p current->pid`, `p pid`, `p pgid`/`p *(long*)arg`(get_fs_long 전이므로 사용자 주소 — `x`는 사용자 세그먼트라 그대로 안 될 수 있어 `finish` 후 `p tty->pgrp`로 확인), `c`. cat이 입력 대기하면 다시 Ctrl-C → `ps0`. 마지막에 게스트에서 cat 종료 후 `exit`.
  - 관찰: task0·init(pid 1)·rc 셸 계열 = pgrp 0, session 0, leader 0, tty −1; 로그인 셸 = leader 1, session = pgrp = 자기 pid, tty 0; `tty_table[0].pgrp`. `cat` 중 표에서 cat의 pgrp와 `tty_table[0].pgrp`.
  - 기대(코드 추론): 부팅 직후 `tty_table[0].pgrp == 로그인 셸 pid`. `cat` 중에는 (가) 셸이 작업 제어를 안 하면 cat.pgrp = 셸 pid, 중단점 미발생; (나) 하면 `sys_setpgid`·TIOCSPGRP 중단점이 걸리고 cat.pgrp = cat pid = `tty_table[0].pgrp`. 어느 쪽인지는 이 시연의 **실제 관찰**로 슬라이드 27·37에 기록. `exit` 후 콘솔에 `child N died with code 0000`(main.c:205) 류 출력과 새 프롬프트, `ps0`에서 새 셸 pid가 `tty_table[0].pgrp`.
  - 대체: 사전 캡처 `materials/18-session/captures/A-ps0-boot.png`, `A-ps0-cat.png`(없으면 시연 전 제작). GDB 매크로가 동작하지 않으면 `p *task[N]`의 해당 필드만.
- **B. `sess.c`: setsid 전후와 제어 터미널 빼앗기**
  - 명령: `watch tty_table[0].pgrp` → `c` → 게스트에서 `./sess`. 감시점 정지마다 `bt`, `p current->pid`, `ps0`, `c`. 출력이 끝나면 게스트에서 Ctrl-C.
  - 관찰: 감시점이 `sys_open`(open.c:167에 해당)에서 정지 — `current`는 sess 자식(leader=1, tty가 −1 → 0으로). Ctrl-C 시 `tty_intr`가 sess 자식만 고름. 자식 `do_exit`에서 감시점 재정지(exit.c:125) → 값 0.
  - 기대 출력(코드 추론): `before: pid=P ppid=<셸 pid> pgrp=<셸 또는 작업 그룹>`, `child : setsid=C pgrp=C`(C = 자식 pid), `child : open(/dev/tty)=-1`(setsid가 tty=−1, open.c:169–174), `child : open(/dev/tty0)=3`(fd 0~2가 상속돼 열려 있으므로 3, 이때 제어 터미널 획득). Ctrl-C 후 sess 자식 종료, 이후 `tty_table[0].pgrp == 0`이면 셸의 다음 Ctrl-C는 아무 효과가 없다(tty_io.c:115–116) — 셸이 TIOCSPGRP로 되돌리는지까지 기록. 효과가 없으면 `fgswap`의 복구 부분(`ioctl(0,TIOCSPGRP,&셸pgrp)`) 또는 GDB `set var tty_table[0].pgrp = <셸 pid>`로 복구(후자는 "GDB로 커널 변수 수정"임을 화면에 명시).
  - 대체: 사전 캡처(게스트 출력 + 감시점 로그 3회).
- **C. `pgkill`과 `fgswap`: 그룹 단위 kill과 전경 그룹 교체**
  - 명령: (1) `b sys_kill` → 게스트 `./pgkill` → 정지 시 `p pid`, `p sig`, `ps0` → `c`. (2) `b tty_ioctl if cmd==0x5410`, `b tty_intr` → 게스트 `./fgswap` → TIOCSPGRP 정지 시 `finish` 후 `p tty_table[0].pgrp` → 게스트 Ctrl-C → `tty_intr`에서 `p tty->pgrp`, `p mask`(=2).
  - 관찰: (1) `pid`가 −A, lab에서는 76–79행에 해당하는 루프가 실행되어 A·B 둘 다 SIGTERM 비트. (2) `tty->pgrp`가 fgswap 자식 pid로 바뀐 상태에서 Ctrl-C가 자식만 고름.
  - 기대 출력(lab 실행 기준): pgkill — `kill(-A)=0`, A·B의 waitpid status `4000`(do_exit(1<<14)), fgswap — `before tty pgrp=G`, `now tty pgrp=C`, Ctrl-C 후 `child died, status=0002`, `restored G`. **원본 src 기준(코드 추론)**: pgkill의 `kill(-A)`는 0을 반환하지만 아무도 시그널을 받지 않아 waitpid(WNOHANG)가 0을 돌려준다 — lab 결과와 다르다는 점을 슬라이드 21과 함께 강조.
  - 대체: 사전 캡처. 게스트에 `setpgid`/`ioctl` 래퍼가 없으면 `#define __LIBRARY__` + `_syscall2(int,setpgid,int,pid,int,pgid)`, `_syscall3(int,ioctl,int,fd,int,cmd,long,arg)`로 직접 정의.

## 이해 확인 질문과 정답
1. **Q.** 로그인 셸에서 아무리 Ctrl-C를 눌러도 init(pid 1)이 SIGINT 비트를 받지 않는 이유를 두 가지 소스 근거로 말하라. **A.** init의 pgrp는 0이다(INIT_TASK `sched.h:117`의 pgrp 0을 fork가 그대로 복사, `fork.c:81`, init은 setsid를 하지 않음). `tty_intr`는 `tty->pgrp`(로그인 셸 pid ≠ 0)와 같은 pgrp만 고르고, `tty->pgrp<=0`이면 아예 아무것도 하지 않는다(`tty_io.c:115–119`). 또 init은 leader가 아니어서 `/dev/tty0`을 열어도(`main.c:173`) 제어 터미널을 얻지 않는다(`open.c:165`).
2. **Q.** 로그인 셸의 자식이 `setsid()` 직후 `open("/dev/tty", O_RDWR)`을 하면 결과는? `/dev/tty0`이면? **A.** `/dev/tty`는 −1(EPERM): setsid가 `current->tty = -1`로 만들고(`sys.c:212`) major 5는 `tty<0`이면 −EPERM(`open.c:169–174`). `/dev/tty0`은 성공하며, leader=1이고 tty<0이므로 `tty=0`, `tty_table[0].pgrp = 자기 pgrp`가 되어 콘솔의 Ctrl-C 대상이 이 프로세스로 바뀐다(`open.c:164–167`). 기존 소유 세션 검사는 없다.
3. **Q.** 원본 src 커널에서 `kill(-5, SIGTERM)`(pgrp 5에 프로세스 둘)의 반환값과 효과는? **A.** 0을 반환하고 아무에게도 보내지 않는다. `exit.c:76`의 `else`가 75행 `if (err = send_sig(...))`에 붙어(dangling else) pid<−1 갈래가 존재하지 않기 때문이다. `retval`은 초기값 0 그대로(`exit.c:63, 80`). lab 수정본은 중괄호로 고쳐 두 프로세스 모두 SIGTERM을 받는다.
4. **Q.** 로그인 셸이 `exit`하면 그 셸이 `&`로 띄워 둔(같은 세션의) 프로세스와 콘솔은 어떻게 되는가? **A.** 셸은 세션 리더이므로 `do_exit`에서 `tty_table[0].pgrp = 0`(`exit.c:124–125`), `kill_session()`으로 같은 session 전부에 SIGHUP 비트(`exit.c:128–129, 46–54`). 그 프로세스가 SIGHUP을 무시·처리하지 않으면 다음 사용자 복귀 때 `do_exit`(`signal.c:96–100`). 부모를 잃은 자식은 father=1(`exit.c:108–110`). init은 wait에서 깨어 "child N died…"를 찍고 새 셸을 fork·setsid·open하여 `tty_table[0].pgrp`가 새 셸 pid가 된다(`main.c:189–205`). setsid로 다른 세션이 된 데몬은 영향 없음.

## 처음 등장하는 용어
- **프로세스 그룹(`pgrp`)**: 같은 번호를 가진 태스크 집합. 0.11에서는 숫자 필드일 뿐 별도 객체가 없다. tty 시그널과 `kill(0/−g)`의 대상 단위.
- **그룹 리더**: `pgrp == pid`인 태스크. 0.11에 이를 나타내는 필드는 없다(`leader`는 세션 리더).
- **세션(`session`)**: 로그인 하나 단위의 그룹 집합. 0.11에서 쓰는 곳은 setpgid 검사(`sys.c:193`)와 `kill_session`뿐.
- **세션 리더(`leader`)**: setsid를 부른 태스크(leader=1). 제어 터미널을 얻을 수 있고, 끝날 때 tty 해제와 세션 SIGHUP을 일으킨다. fork로 상속되지 않는다.
- **제어 터미널(`tty`)**: 세션이 소유하는 터미널의 minor 번호(−1=없음). `/dev/tty`(major 5)가 가리키는 대상.
- **전경 프로세스 그룹(`tty_struct.pgrp`)**: 터미널이 Ctrl-C/Ctrl-\를 보낼 그룹 번호. open·TIOCSPGRP·리더 exit만 바꾼다.
- **TIOCGPGRP / TIOCSPGRP**: 전경 그룹 번호를 읽기/쓰기하는 tty ioctl(0x540F/0x5410).
- **데몬화**: fork → setsid → (fork) 로 세션과 제어 터미널에서 떨어지는 관용구.
- **dangling else**: 중괄호 없는 중첩 if에서 `else`가 가장 가까운 if에 붙는 C 문법 규칙. 원본 `sys_kill`의 결함 원인.
- **SIGHUP**: "터미널(세션)이 끊겼다" 시그널(1번). 0.11에서는 `kill_session`만 자동으로 보낸다.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `leader` 필드를 "프로세스 그룹 리더"로 설명하지 말 것. 0.11의 `leader`는 **세션 리더**다(setsid만 1로 만든다, `sys.c:210`).
- "Ctrl-C는 셸이 처리한다", "커널이 셸을 보호한다"고 말하지 말 것. 커널은 `pgrp` 숫자 비교만 한다. 셸이 살아남는 방식((가) 무시 / (나) 별도 그룹)은 시연 A로 확인하기 전에는 단정하지 않는다.
- "Ctrl-Z로 작업을 멈추고 fg로 재개한다"를 0.11 동작으로 말하지 말 것. 정지(TASK_STOPPED 대입), SIGTSTP 생성, SIGTTIN/SIGTTOU, SIGCONT 재개가 모두 없다. SIGSTOP/SIGTSTP를 보내면 프로세스가 **종료**된다(`signal.c:96–100`). 게스트 셸에 fg/bg 문자열이 있어도 마찬가지다.
- 원본 src에서 `kill(-pgid, sig)`가 동작한다고 말하지 말 것(dangling else). lab 시연 결과는 수정본 결과임을 각주로 반드시 표시. 12회차의 sys_kill 4갈래 표를 인용할 때도 이 사실을 덧붙인다.
- `kill(0, sig)`를 "내 그룹 전체"라고만 말하지 말 것. 원본 기준은 `pgrp == current->pid`(`exit.c:66`).
- "setsid하면 터미널 입출력을 못 한다"고 말하지 말 것. 기존 fd 0/1/2(`/dev/tty0`, major 4)는 `rw_ttyx`로 계속 동작한다. 막히는 것은 `/dev/tty`(major 5)와 Ctrl-C 수신뿐.
- `/dev/tty` fd를 가진 채 setsid 후 ioctl하는 시연을 하지 말 것 — `tty_ioctl.c:120–121`의 panic으로 게스트 커널이 멈춘다. 코드로만 설명.
- "setpgid는 자기 자신이나 자식에게만 쓸 수 있다"(POSIX 규칙)를 0.11 동작으로 말하지 말 것. 같은 세션이면 누구든 바꿀 수 있다.
- 현대 리눅스의 `struct pid`, `signal_struct`, `tty->ctrl` 구조, `disassociate_ctty`, 고아 그룹 SIGHUP/SIGCONT 규칙은 슬라이드 38에서 개념만. 상세 비교는 19회차.
- "Ctrl-C를 누르면 그룹의 모든 프로세스가 즉시 죽는다"고 말하지 말 것. `tty_intr`는 비트만 켠다. 파이프 `sleep_on`(`fs/pipe.c:22, 52`)처럼 `TASK_UNINTERRUPTIBLE`로 잠든 태스크는 `sched.c:117–119`가 깨우지 않으므로, 다른 이유로 깨어나 사용자 모드로 돌아갈 때까지 죽지 않는다(19회차 파이프라인 예고와 연결).
- 키보드 → `copy_to_cooked` → ISIG 분기의 내부(큐, 에코)는 17회차 내용이다. 오늘은 `tty_intr` 호출 지점까지만 가리킨다.

---

# 19. 종합: 파이프라인 한 줄 `ls / | cnt`의 전체 경로와 현대 커널 비교

## 핵심 질문
`ls / | cnt` 한 줄에 지금까지 배운 것이 어떻게 모두 등장하는가?

## 학습 목표 (3~5개)
1. 셸 프롬프트에서 `ls / | cnt`를 치고 두 숫자(줄 수·바이트 수)가 화면에 나오기까지의 전체 경로를 **하나의 지도**로 그리고, 각 구간을 담당한 회차(04~18)와 핵심 함수(파일:줄)를 말한다.
2. 셸·ls·cnt **세 태스크**의 상태(RUNNING/INTERRUPTIBLE/UNINTERRUPTIBLE/ZOMBIE)가 바뀌는 지점과 원인을 짚는다 — 셸의 tty read·waitpid 대기, ls의 디스크·파이프 쓰기 대기, cnt의 파이프 읽기 대기.
3. 파이프 하나가 `file` 두 개 + `m_inode` 하나 + 페이지 하나로 만들어지고, fork·dup2·close·exit가 `f_count`/`i_count`를 바꾸어 결국 cnt의 `read`가 0(EOF)을 돌려받는 과정을 참조 카운트 표로 설명한다.
4. 시스템 콜 진입(`int $0x80`)·하드웨어 인터럽트(IRQ0/IRQ1/IRQ14)·예외(페이지 폴트 14번, 쓰기 보호 COW 포함)·시그널(SIGCHLD, Ctrl-C의 SIGINT)이 같은 한 줄 안에서 각각 언제 일어나는지 구분한다.
5. 0.11의 각 메커니즘에 대해 현대 Linux의 개념 수준 대응물을 이름으로 짝지우고, 30년 넘게 바뀌지 않은 설계(프로세스 모델, fd, fork/exec/wait, 파이프, 시그널, 캐시 계층)를 한 문장씩으로 말한다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
새 범위는 없고 이전 회차의 핵심 지점을 "지도의 좌표"로 재인용한다. 모든 줄 번호는 `src/`에서 grep/sed/awk로 재확인함. (기존 14절 표의 `console.c:445–500, 600–616`은 오기였고 `con_write`=445–605, `set_cursor`=313–321로 바로잡았다. `copy_mem`은 39–61, `wait_on_buffer`는 36–42.)

| 구간 | 회차 | 파일:줄 | 함수/지점 |
|---|---|---|---|
| 키 입력 → 셸 read 반환 | 17 | kernel/chr_drv/keyboard.S:37–77, 88–110 | `_keyboard_interrupt`, `put_queue` |
| | 17 | kernel/chr_drv/tty_io.c:145–228(wake_up 227), 230–288(sleep_if_empty 258), 122–128 | `copy_to_cooked`, `tty_read`, `sleep_if_empty`(`interruptible_sleep_on` 126) |
| | 17/15 | fs/read_write.c:55–80(i_pipe 66–67, S_ISCHR 68–69) | `sys_read` → `rw_char` |
| 시스템 콜 진입/복귀 | 04 | kernel/system_call.s:61, 80–100 | `nr_system_calls = 72`, `_system_call`: `cmpl $nr_system_calls-1`(81), `call _sys_call_table(,%eax,4)`(94), state/counter 검사 → `reschedule`(98, 100) |
| | 04/12 | kernel/system_call.s:101–119 | `ret_from_sys_call`: 사용자 모드 복귀 시 시그널 → `do_signal`(119) |
| | 04 | kernel/sched.c:409, 411 | `set_intr_gate(0x20,&timer_interrupt)`, `set_system_gate(0x80,&system_call)` |
| | 05 | include/unistd.h:61–67, 102, 123 | `__NR_exit`=1 … `__NR_waitpid`=7, `__NR_pipe`=42, `__NR_dup2`=63 (readdir/getdents 번호 없음) |
| pipe() | 16 | fs/pipe.c:71–111 | `sys_pipe`: `file_table` 빈칸 2개(79–81), `filp[]` 빈칸 2개(87–91), `get_pipe_inode`(98), `f_mode` 1/2(106–107), `put_fs_long`(108–109) |
| | 16 | fs/inode.c:228–242, 194–226(memset 223) | `get_pipe_inode`: `i_size=get_free_page()`(234), `i_count = 2`(238), `i_pipe = 1`(240) / `get_empty_inode`(i_mode 0으로 초기화) |
| | 16 | include/linux/fs.h:58–62 | `PIPE_HEAD`=`i_zone[0]`, `PIPE_TAIL`=`i_zone[1]`, `PIPE_SIZE`, `PIPE_EMPTY`, `PIPE_FULL` |
| fork ×2 | 07 | kernel/system_call.s:208–219 | `_sys_fork`: `_find_empty_process` → `_copy_process` |
| | 07 | kernel/fork.c:68–133, 135–147 | `copy_process`: `p->counter = p->priority`(85), `p->leader = 0`(88), `filp[i]->f_count++`(120–122, inode `i_count`는 그대로), `p->state = TASK_RUNNING`(131) / `find_empty_process` |
| | 07/08 | kernel/fork.c:39–61 | `copy_mem`: `nr * 0x4000000`(52), `copy_page_tables` |
| COW | 08/09 | mm/memory.c:150–189(183), 221–238(226–230), 247–259 | `copy_page_tables`(`mem_map[this_page]++` 183), `un_wp_page`(`mem_map==1`이면 쓰기 비트만 켬 226–230), `do_wp_page` |
| dup2 / close | 15 | fs/fcntl.c:18–34, 36–40 | `dupfd`(`close_on_exec` 비트 해제 31, `f_count++` 32), `sys_dup2`(`sys_close(newfd)` 후 `dupfd`) |
| | 15 | fs/open.c:192–208 | `sys_close`: `filp[fd]=NULL`(201), `--f_count`가 0일 때만 `iput`(204–206) |
| | 15/16 | fs/inode.c:150–192(pipe 157–165) | `iput`: 파이프면 `wake_up(&inode->i_wait)`(158), `--i_count`(159), 0이면 `free_page(i_size)`(161) |
| exec | 10 | kernel/system_call.s:200–205 | `_sys_execve`: `lea EIP(%esp)` 전달 |
| | 10 | fs/exec.c:182–353 | `do_execve`: `namei`(199), `current->executable`(319–321), `sa_handler = NULL` 전체(322–323), `close_on_exec`(324–327), `free_page_tables`(328–329), `change_ldt`(333), `create_tables`(334), `eip[0] = ex.a_entry`(344) |
| 페이지 폴트로 적재 | 09 | mm/page.s:14–32; kernel/traps.c:199 | `_page_fault` → `do_no_page`/`do_wp_page`(오류 코드 bit0으로 분기 28–32), `set_trap_gate(14,&page_fault)` |
| | 09 | mm/memory.c:365–397, 344–363 | `do_no_page`: `current->executable`(374), `share_page`(378), `get_free_page`(380), `bmap`(385)+`bread_page`(386), `put_page`(393) |
| ls: open("/") | 14 | fs/open.c:138–185; fs/namei.c:337–410(400), 278–294, 228–270, 91–153 | `sys_open` → `open_namei`(디렉터리는 읽기 전용 열기만 허용 400), `dir_namei`, `get_dir`, `find_entry` |
| | 14 | fs/inode.c:244–292, 140–143 | `iget`, `bmap` |
| ls: read(dirfd) | 14 | fs/read_write.c:72–77; fs/file_dev.c:17–46; include/linux/fs.h:157–160 | `S_ISDIR || S_ISREG` → `file_read`(bmap → bread → `put_fs_byte`), `struct dir_entry`(16바이트) |
| 버퍼 캐시 | 13 | fs/buffer.c:267–281, 206–251, 183–196, 36–42, 31 | `bread`, `getblk`, `get_hash_table`, `wait_on_buffer`(`sleep_on(&bh->b_wait)`), `hash_table[NR_HASH]` |
| 블록 요청 → hd | 13 | kernel/blk_drv/ll_rw_blk.c:145–155, 88–143, 64–86(75) | `ll_rw_block`, `make_request`, `add_request`(`(dev->request_fn)()`) |
| | 13 | kernel/blk_drv/hd.c:294–341, 250–267(262), 180–200(190), 346 | `do_hd_request`, `read_intr`, `hd_out`(`do_hd = intr_addr`), `set_intr_gate(0x2E,&hd_interrupt)` |
| | 13 | kernel/system_call.s:221–250; kernel/blk_drv/blk.h:101–107(106), 109–125 | `_hd_interrupt`, `unlock_buffer`(`wake_up(&bh->b_wait)`), `end_request` |
| ls write(1) → 파이프 | 16 | fs/read_write.c:83–103(i_pipe 93–94) | `sys_write`: `i_pipe`이고 `f_mode&2`면 `write_pipe` |
| | 16/06 | fs/pipe.c:41–69 | `write_pipe`: 꽉 차면 `wake_up`(47) 후 `i_count != 2`면 SIGPIPE 비트(48–50), 아니면 `sleep_on(&inode->i_wait)`(52); 복사 `get_fs_byte`(65); 끝에 `wake_up`(67) |
| cnt read(0) ← 파이프 | 16/06 | fs/pipe.c:13–39 | `read_pipe`: 비면 `wake_up`(19) 후 `i_count != 2`면 지금까지 읽은 수 반환(20–21, EOF), 아니면 `sleep_on`(22); 복사 `put_fs_byte`(35); 끝에 `wake_up`(37) |
| | 06 | kernel/sched.c:151–165(161), 167–186, 188–193 | `sleep_on`(TASK_UNINTERRUPTIBLE 161), `interruptible_sleep_on`, `wake_up` |
| cnt write(1) → 화면 | 17 | kernel/chr_drv/tty_io.c:290–326(ONLCR 309); kernel/chr_drv/console.c:445–605, 313–321 | `tty_write`, `con_write`(끝에서 `set_cursor()` 604), `set_cursor` |
| exit / waitpid | 11 | kernel/exit.c:102–135, 83–100, 142–195, 19–33 | `do_exit`(`free_page_tables` 106–107, 모든 fd `sys_close` 115–117, `iput` 118–123, `TASK_ZOMBIE` 130, `tell_father` 132), `tell_father`, `sys_waitpid`(pid 해석 155–164, ZOMBIE 회수 171–178, `TASK_INTERRUPTIBLE` 187, SIGCHLD 지우기 189), `release` |
| SIGCHLD | 12 | kernel/exit.c:93; kernel/sched.c:117–119; kernel/signal.c:82–119(94–101) | `tell_father`가 `signal |= SIGCHLD` 비트, `schedule`이 신호 있는 INTERRUPTIBLE을 RUNNING으로, `do_signal`: SIG_IGN(1)이면 무시, SIG_DFL(0)이면 SIGCHLD는 무시·그 밖은 `do_exit` |
| Ctrl-C·프로세스 그룹 | 18 | kernel/chr_drv/tty_io.c:19, 111–120, 200–207 | `INTMASK`, `tty_intr`(`task[i]->pgrp==tty->pgrp`면 signal 비트), `copy_to_cooked`의 `L_ISIG` 처리 |
| | 18 | init/main.c:190–200; fs/open.c:162–175 | 로그인 셸: `fork` → `setsid()`(196) → `open("/dev/tty0")`(197) → `execve("/bin/sh")`(200); 세션 리더의 tty open이 `tty_table[].pgrp = current->pgrp`(165–167) |
| | 18 | kernel/sys.c:181–199, 201–204, 206–214; kernel/chr_drv/tty_ioctl.c:165–173 | `sys_setpgid`, `sys_getpgrp`, `sys_setsid`; `TIOCSCTTY`→`-EINVAL`(165–166), `TIOCGPGRP`(167–170), `TIOCSPGRP`(171–173, 권한 검사 없음) |
| 스케줄링 | 06 | kernel/sched.c:104–142(137–139), 305–336 | `schedule`(counter 최대 선택, 재계산), `do_timer`(`--current->counter`, cpl 검사) |
| | 06 | include/linux/sched.h:171–184 | `switch_to`: `ljmp` TSS |
| 상수(비교용) | 06/08/14/15/16 | include/linux/sched.h:4; kernel/fork.c:52; include/linux/fs.h:43–47 | `NR_TASKS 64`, 64MB/태스크, `NR_OPEN 20`, `NR_INODE 32`, `NR_FILE 64`, `NR_HASH 307`, 파이프 용량 = 한 페이지 − 1바이트(`PIPE_FULL`, fs.h:62) |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도(태스크 세 개의 동시 추적)**: 셸(부모)·ls·cnt의 state를 시간축 하나에 세 레인으로.
  - 셸: RUNNING → INTERRUPTIBLE(tty_read → `sleep_if_empty`, tty_io.c:126) → RUNNING(Enter, `copy_to_cooked` 끝 wake_up 227) → pipe → fork ×2 → (추론) 양 끝 close → waitpid로 INTERRUPTIBLE(exit.c:187) → SIGCHLD 비트 + `schedule`의 신호 검사(sched.c:117–119)로 RUNNING → 첫 자식 회수 → 다시 waitpid INTERRUPTIBLE → 둘째 회수 → read로 INTERRUPTIBLE.
  - ls: RUNNING(copy_process 131) → (COW 폴트 가능, 상태 변화 없음) → dup2/close → exec(상태 변화 없음, 주소 공간만 교체) → 페이지 폴트·디렉터리 블록마다 UNINTERRUPTIBLE(bread → `wait_on_buffer` → `sleep_on`) ↔ RUNNING(hd_interrupt → end_request → wake_up) → write_pipe 중 파이프가 꽉 차면 UNINTERRUPTIBLE(pipe.c:52) ↔ RUNNING(cnt의 read_pipe wake_up 19/37) → do_exit로 ZOMBIE(130) → 셸의 waitpid 안 `release`로 소멸.
  - cnt: RUNNING → dup2/close → exec → 폴트 적재 → read_pipe에서 비면 UNINTERRUPTIBLE(pipe.c:22) ↔ RUNNING(ls의 write_pipe wake_up 47/67; 512바이트를 채우지 못하면 다시 22에서 잠듦) → ls 종료 후 `iput`의 wake_up(inode.c:158)으로 깨어나 `i_count != 2` → 0 반환(EOF) → write(1) → tty → do_exit로 ZOMBIE → release.
  - 각 전환의 원인(함수:줄)·변경 데이터(state, counter, signal, b_lock/b_uptodate, PIPE_HEAD/TAIL, f_count/i_count, exit_code)·유지 조건을 표로. **파이프 대기는 `sleep_on`이라 UNINTERRUPTIBLE**이다(tty 대기의 INTERRUPTIBLE과 대비).
- **모드·선택지 비교 ①(진입 방식)**: 범위 = `ls / | cnt` 한 번 동안 커널에 들어가는 **모든 종류의 진입** — 시스템 콜(0x80, system gate DPL3), 타이머 IRQ0(0x20, intr gate), 키보드 IRQ1(0x21, trap gate), 디스크 IRQ14(0x2E, intr gate), 페이지 폴트 예외(14, trap gate; 같은 진입점에서 not-present → `do_no_page`, 쓰기 보호 → `do_wp_page`). 열: 게이트 종류 / 등록 위치(파일:줄) / IF 자동 차단 여부 / 스택 전환 여부 / 이 명령에서 발생 시점.
- **모드·선택지 비교 ②(fd 0/1이 가리키는 대상에 따른 read/write 분기)**: 범위 = `sys_read`/`sys_write`가 inode 종류로 고르는 **모든 분기**(read_write.c:66–79, 93–102) — 파이프(`i_pipe`), 문자 장치(`S_ISCHR` → `rw_char`), 블록 장치(`S_ISBLK`), 디렉터리·정규 파일(`S_ISDIR || S_ISREG`; write는 `S_ISREG`만), 그 밖(`-EINVAL`). 열: 분기 조건(줄) / 오늘 누가 이 분기를 타나(셸 fd0=tty, ls fd1=파이프, cnt fd0=파이프, cnt fd1=tty, ls의 디렉터리 fd) / 대기 방식 / 대기열.
- **모드·선택지 비교 ③(0.11 vs 현대 — 개념 수준)**: 범위 = 이 강좌에서 다룬 0.11 메커니즘 전부(아래 슬라이드 35–38). 열: 0.11 메커니즘(파일:줄) / 현대 Linux 대응 개념 / 바뀐 이유 한 줄 / 이 강좌에서 다룸 여부.

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–03 | 5 | 핵심 질문, 지도, 추적 규칙(세 레인·세 축) |
| 04–07 | 10 | 전제(게스트 바이너리: 관찰과 추론의 경계, wc 부재와 수업용 cnt), 셸의 파이프라인 의사 코드, 큰 지도 1판 |
| 08–24 | 45 | 지도 구간별 재방문(각 2~3분): 17→04/05→16→07→09→15→10→09→14→13→16/06→17→11/12→18→06, 각 구간 코드 5줄과 좌표 |
| 25–28 | 10 | 지도 2판, 세 레인 상태 변화도, 진입 방식 비교, 데이터 흐름 |
| 29–34 | 20 | 강사 시연 A/B/C(GDB 녹화, 파이프 핑퐁·참조 카운트, Ctrl-C와 pgrp)와 관찰 정리 |
| 35–39 | 20 | 현대 커널 비교 4장(개념 수준) + 다루지 않은 것·바뀌지 않은 것 |
| 40–42 | 10 | 핵심 질문의 답, 이해 확인, 정리·20회차 예고 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약(2~3문장, 어떤 코드·그림·캡처가 들어가는지) | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 19. 종합: 파이프라인 한 줄 `ls / \| cnt`의 전체 경로와 현대 커널 비교 | 제목과 핵심 질문. 배경에 QEMU에서 `ls / \| cnt` 결과 캡처(lab, 수정 없음 커널 + 수업용 cnt). 캡처 전이면 `materials/01-overview/captures/02-echo-ls.png`를 "기존 기록"으로. | 제목 |
| 02 | 20회차 지도와 오늘의 위치 | 20회차 표에서 19 강조. 오늘은 새 소스가 아니라 01~18의 좌표를 하나의 경로에 꿰는 회차이고, 다음 20회차에서 처음으로 커널을 고친다는 점을 명시. | 지도 |
| 03 | 오늘의 추적 규칙: 세 레인, 세 축 | 한 줄을 따라가며 세 가지만 기록: (1) 지금 어느 태스크가 RUNNING인가(셸/ls/cnt 세 레인), (2) 커널에 어떻게 들어왔나(시스템 콜/IRQ/예외), (3) 어떤 자료구조가 바뀌었나(state·f_count·i_count·PIPE_HEAD/TAIL·b_lock). 화살표 범례: 실선=함수 호출, 점선=잠듦/깨움, 번개=하드웨어 인터럽트. 호출 순서도와 상태도를 구분한다는 02회차 약속 재확인. | 배경 |
| 04 | 전제: 게스트의 셸·ls·cnt — 관찰과 추론의 경계 | lab 이미지 정적 조회 결과(호스트에서 Minix fs를 읽음, 실행 확인 아님): `/bin/sh`와 `/bin/bash`는 같은 inode(283652바이트, 문자열상 bash 1.12로 보임), `ls`는 `/usr/bin/ls`(문자열 "GNU fileutils version 3.1"), **`wc`는 /bin·/usr/bin·/usr/local/bin 어디에도 없음**(있는 필터: `cat`, `head`, `tail`, `grep`, `sed`, `tr`, `more` 등) → 제목의 명령을 16회차 수업용 `cnt`로 바꾼 이유. 셸·ls 두 바이너리는 심벌이 없는 a.out이라, 셸·ls가 실제로 어떤 시스템 콜을 부르는지는 **바이너리를 실행·관찰하기 전까지 추론**이라고 선언(빨간 "추론" 태그). | 배경 |
| 05 | 수업용 cnt: 무엇을 부르는지 아는 프로그램 | 16회차의 수업용 lab 추가 프로그램(원본 src 아님) `cnt.c`(약 18줄)를 그대로 재사용: `read(0, buf, 512)` 루프로 줄 수·바이트 수를 세고 `printf("%ld %ld\n", …)`, `return 0`. 게스트 gcc로 빌드해 `/usr/root/cnt`에 둔다(05회차 libc 래퍼 경로). `cat`·`head` 같은 이미지의 필터 대신 cnt를 쓰는 이유: 출력이 입력과 달라 "파이프를 거쳤다"가 화면에서 보이고, 소스가 있어 호출 목록을 안다. 단 `printf`가 언제 `write(1)`을 부르는지(stdio 버퍼, exit 때 flush)는 게스트 libc를 보기 전엔 추론. 이 프로그램만은 소스를 보았으므로 read/write/exit 사용이 "확인 가능한 사실"이다. 시연에서는 PATH에 의존하지 않도록 `ls / \| ./cnt`(HOME=/usr/root)로 실행. | 코드 |
| 06 | 셸이 파이프라인을 실행하는 표준 순서 (의사 코드) | POSIX 셸의 일반적 순서를 C 의사 코드로: `pipe(fd)`; `fork()` → 자식1: `dup2(fd[1],1); close(fd[0]); close(fd[1]); execve("/usr/bin/ls",…)`; `fork()` → 자식2: `dup2(fd[0],0); close×2; execve(cnt)`; 부모: `close(fd[0]); close(fd[1]); waitpid×2`. 각 줄 옆에 회차 번호(16·07·15·10·11). 각주: bash 1.12가 이 순서·이 호출을 그대로 쓰는지(예: PATH 탐색의 stat, setpgid·TIOCSPGRP 사용 여부)는 시연 A에서 확인 전까지 추론. | 코드 |
| 07 | 큰 지도 (1판) | 한 장짜리 지도, 박스 14개: ① 키 입력·tty_read(17) ② pipe(16) ③ fork ×2(07) ③' COW(09) ④ dup2/close(15) ⑤ exec(10) ⑥ 페이지 폴트 적재(09) ⑦ ls의 open/read "/"(14) ⑧ 버퍼 캐시·hd(13) ⑨ write_pipe/read_pipe 핑퐁(16, 06) ⑩ EOF(16·15) ⑪ cnt → 콘솔(17) ⑫ exit/waitpid·SIGCHLD(11·12) ⑬ Ctrl-C·pgrp(18). 테두리 전체에 "int $0x80 진입/복귀(04)·libc 래퍼(05)"와 "타이머 틱·schedule(06)"이 어디서나 끼어듦을 표시. | 지도 |
| 08 | ① 키 입력 → 셸의 read가 깨어남 (17) | keyboard.S:37–77·88–110 → tty_io.c:145–228 → `wake_up(&tty->secondary.proc_list)`(227) → `tty_read`(230–288)가 `put_fs_byte`로 복사. 셸 상태: INTERRUPTIBLE(126) → RUNNING. 진입: 글자마다 IRQ1. 각주(추론): bash의 줄 편집기가 ICANON을 끄면 read가 글자 단위로 돌아오므로 "한 번에 `ls / \| cnt\n`"인지는 시연 A의 `tty_read` 로그로 확인. | 코드 |
| 09 | 시스템 콜 테두리 (04·05) | system_call.s:80–100: `cmpl $nr_system_calls-1`(81), 세그먼트 설정, `call _sys_call_table(,%eax,4)`(94), 복귀 전 state/counter 검사 → `reschedule`. 101–119: 시그널 → `do_signal`. 사용자 쪽은 `_syscallN` 래퍼(05회차)가 음수 반환을 `errno`로 바꾼다. 오늘 경로의 시스템 콜 번호 표: read 3, write 4, open 5, close 6, waitpid 7, execve 11, pipe 42, dup2 63, exit 1, fork 2(unistd.h:61–123). | 코드 |
| 10 | ② pipe(): 파일 두 개, inode 하나, 페이지 하나 (16) | `sys_pipe`(pipe.c:71–111): `file_table`에서 빈칸 2개(79–81) → `filp[]` 빈칸 2개(87–91, 셸이면 보통 fd 3·4) → `get_pipe_inode`(inode.c:228–242: `i_size`에 페이지 주소 234, `i_count = 2` 238, `i_pipe = 1` 240) → `f_mode` 1(읽기)/2(쓰기)(106–107). 그림: filp[3]→file(R)→m_inode←file(W)←filp[4], inode의 `i_zone[0]/[1]`=HEAD/TAIL(fs.h:58–59)과 4KB 원형 버퍼. | 코드 |
| 11 | ③ 셸이 두 번 fork한다 (07) | `_sys_fork`(system_call.s:208–219) → `copy_process`(fork.c:68–133). 복사·증가되는 것: task_struct 한 페이지, LDT/TSS, **`filp[i]->f_count++`(120–122)** — 파이프의 file 두 개가 각각 f_count 1→2→3이 되지만 **inode `i_count`는 2 그대로**. `p->leader = 0`(88), pgrp·session은 복사로 상속. 자식 state=RUNNING(131). | 코드 |
| 12 | ③' fork 직후의 쓰기: COW (09) | `copy_page_tables`(memory.c:150–189)가 쓰기 비트를 끄고 `mem_map[]++`(183). 자식이 dup2/execve를 부르기 전에 스택에 쓰면 예외 14 → page.s:28–32에서 `do_wp_page`(247–259) → `un_wp_page`(221–238): 공유 중이면 새 페이지 복사, `mem_map==1`이면 쓰기 비트만 켬(226–230). 부모 셸도 같은 이유로 폴트한다. 몇 번 일어나는지는 시연 B에서 센다. | 코드 |
| 13 | ④ 자식이 fd를 갈아 끼운다: dup2/close (15) | `sys_dup2`(fcntl.c:36–40)는 `sys_close(newfd)` 후 `dupfd`(18–34: 빈 번호 탐색, `close_on_exec` 비트 해제 31, `f_count++` 32). `sys_close`(open.c:192–208): `filp[fd]=NULL`, `--f_count`가 0이 될 때만 `iput`(204–206). ls 자식: fd1=tty → 파이프 W, cnt 자식: fd0=tty → 파이프 R. 각주: 원본 `sys_dup2`는 oldfd 검사보다 close가 먼저라 `dup2(fd,fd)`는 fd를 닫아 버린다(15회차 주의 사항). | 코드 |
| 14 | ④' 참조 카운트 표: 셸이 두 끝을 닫아야 하는 이유 (15·16) | 시점별 표(pipe 직후 / fork 둘 뒤 / 자식 dup2·close 뒤 / 셸 close 뒤 / ls exit 뒤): file(R)·file(W)의 `f_count`와 inode `i_count`. 핵심: `i_count`는 "살아 있는 file 구조체 수"이고(fork는 안 올림), `read_pipe`의 EOF 조건은 `i_count != 2`(pipe.c:20). 셸이 쓰기 끝을 닫지 않으면 file(W)의 f_count가 0이 되지 않아 `iput`이 불리지 않고 cnt는 영원히 잔다. | 그림 |
| 15 | ⑤ 두 자식이 exec한다 (10) | `_sys_execve`(system_call.s:200–205) → `do_execve`(exec.c:182–353): `namei`(199), `current->executable` 교체(319–321), **시그널 처리기 32개를 모두 NULL(SIG_DFL)로**(322–323), `close_on_exec`인 fd만 닫음(324–327) — dup2로 만든 fd0/1은 그대로 남음, `free_page_tables`(328–329), `change_ldt`(333), `create_tables`(334), `eip[0] = ex.a_entry`(344). PID·fd 표·pgrp 불변, 주소 공간만 교체. | 코드 |
| 16 | ⑥ 첫 명령어에서 페이지 폴트 (09) | iret로 `a_entry`에 가자마자 예외 14 → `do_no_page`(memory.c:365–397): `current->executable`(374) → `share_page`(378, ls와 cnt는 실행 파일이 달라 서로 공유 불가) → `get_free_page`(380) → `bmap`(385) 4블록 → `bread_page`(386) → `put_page`(393). 디스크 대기 동안 UNINTERRUPTIBLE. | 코드 |
| 17 | ⑦ ls가 "/"를 읽는다 (14) | `sys_open`(open.c:138–185) → `open_namei`(namei.c:337–410; 디렉터리는 읽기 전용만 허용 400) → `dir_namei`/`get_dir`("/"뿐이므로 `current->root`) → `iget`. 0.11에는 readdir/getdents 시스템 콜이 없으므로(unistd.h) 디렉터리는 `read()` → `S_ISDIR`(read_write.c:72–77) → `file_read`(file_dev.c:17–46)로 `struct dir_entry`(fs.h:157–160, 16바이트) 배열을 그대로 읽는다. 각주(추론): GNU ls는 libc의 opendir/readdir를 부르며, 게스트 libc가 그것을 read()로 구현했다는 것은 커널에 다른 길이 없다는 데서 나온 추론. | 코드 |
| 18 | ⑧ 버퍼 캐시 히트/미스와 hd (13) | `bread`(buffer.c:267–281) → `getblk`(206–251) → 해시 히트면 끝. 미스면 `ll_rw_block`(ll_rw_blk.c:145–155) → `make_request`(88–143) → `add_request`(64–86, `(dev->request_fn)()` 75) → `do_hd_request`(hd.c:294–341, `hd_out`에서 `do_hd=read_intr` 190) → `wait_on_buffer`(buffer.c:36–42, `sleep_on`) … IRQ14 → `_hd_interrupt`(system_call.s:221–250) → `read_intr`(250–267) → `end_request`(blk.h:109–125) → `unlock_buffer`(101–107, wake_up 106). | 코드 |
| 19 | ⑨ 파이프 핑퐁: write_pipe ↔ read_pipe (16·06) | ls의 `write(1,…)` → `sys_write`의 `i_pipe` 분기(read_write.c:93–94) → `write_pipe`(pipe.c:41–69): 빈 공간만큼 `get_fs_byte`로 페이지에 복사(65), 꽉 차면 `wake_up` 후 `sleep_on(&inode->i_wait)`(47, 52). cnt의 `read(0,…)` → `read_pipe`(13–39): 비면 `wake_up` 후 `sleep_on`(19, 22), 데이터가 있으면 `put_fs_byte`(35), 끝에 `wake_up`(37). 주의: 0.11 `read_pipe`는 `count>0`인 동안 반복하므로(17) cnt의 `read(0,buf,512)`는 512바이트를 채우거나 쓰는 쪽이 모두 사라질 때까지 돌아오지 않는다 — `ls /` 출력(512바이트 미만)은 ls 종료 뒤 한 번에 반환되고, 다음 read가 0. 대기열은 inode의 `i_wait` 하나를 읽는 쪽·쓰는 쪽이 같이 쓰고, 둘 다 **UNINTERRUPTIBLE**(sched.c:161). 용량은 한 페이지 − 1바이트(fs.h:60–62). | 코드 |
| 20 | ⑩ EOF는 어떻게 오는가 (16·15) | ls가 끝나면 `do_exit`가 모든 fd를 `sys_close`(exit.c:115–117) → file(W)의 f_count 0 → `iput`(inode.c:157–160): `wake_up(&inode->i_wait)`(158), `--i_count`로 1 → 잠든 cnt가 깨어나 `PIPE_SIZE==0`이고 `i_count != 2`이므로 지금까지 읽은 바이트 수를 반환(pipe.c:18–21) — 처음부터 비어 있었다면 0 = EOF. 반대 방향: 읽는 쪽이 모두 닫힌 뒤 쓰면 SIGPIPE 비트와 -1(48–50; `-EPIPE`가 아님). | 코드 |
| 21 | ⑪ cnt의 write(1, …) → 화면 (17) | cnt의 fd1은 fork로 복사된 셸의 tty fd. `sys_write`의 `S_ISCHR` 분기(read_write.c:95–96) → `rw_char` → `tty_write`(tty_io.c:290–326, ONLCR로 CR 삽입 309) → `con_write`(console.c:445–605, VGA 메모리에 2바이트씩) → `set_cursor`(313–321, 호출 604). 출력 대기 큐가 차면 `sleep_if_full`(130–138, INTERRUPTIBLE). | 코드 |
| 22 | ⑫ exit ×2, waitpid ×2, SIGCHLD (11·12) | `do_exit`(exit.c:102–135): `free_page_tables`(106–107), fd 닫기(115–117), `iput`(118–123), `TASK_ZOMBIE`(130), `tell_father`(132 → 83–100, 부모 `signal`에 SIGCHLD 비트 93). 셸: `sys_waitpid`(142–195)가 INTERRUPTIBLE(187)로 자다가 `schedule`의 신호 검사(sched.c:117–119)로 깨어나 SIGCHLD 비트를 지우고(189) 다시 훑어 ZOMBIE 회수(171–178, `release` 19–33). 자식이 둘이므로 이 왕복이 두 번. SIGCHLD의 SIG_DFL은 무시(signal.c:96–98). 각주: lab 프로그램에서 `WIFEXITED`로 상태를 해석하려면 원본 `include/sys/wait.h:13`의 괄호 불균형(`(!((s)&0xFF)`)부터 고쳐야 컴파일된다. | 코드 |
| 23 | ⑬ Ctrl-C를 누르면: 프로세스 그룹 (18·12) | IRQ1 → `copy_to_cooked`의 `L_ISIG`(tty_io.c:200–203) → `tty_intr`(111–120): `tty->pgrp`와 같은 pgrp의 **모든** 태스크에 SIGINT 비트. `tty->pgrp`는 로그인 셸의 `setsid`(main.c:196) 뒤 `/dev/tty0` open(open.c:165–167)에서 셸 pgrp로 정해짐. 0.11에도 `setpgid`(sys.c:181–199)와 `TIOCSPGRP`(tty_ioctl.c:171–173)는 있으나 **bash 1.12가 이를 써서 파이프라인을 별도 pgrp로 묶는지는 확인 전** → 두 경우 표(셸 pgrp 그대로: 셸도 신호를 받으므로 셸은 무시·처리해야 함 / 작업 pgrp 분리: ls·cnt만 받음). 어느 쪽이든 exec가 처리기를 SIG_DFL로 되돌렸으므로(exec.c:322–323) ls·cnt는 `do_signal` → `do_exit`(signal.c:100). 단 파이프에서 `sleep_on` 중인 태스크는 UNINTERRUPTIBLE이라 Ctrl-C로 깨울 수 없고(pipe.c:22, sched.c:117–119는 INTERRUPTIBLE만 깨움), 상대의 wake_up·`iput`으로 깨어난 뒤 시스템 콜 복귀 때에야 죽는다. 셸이 `kill(-pgrp, SIGINT)`로 작업을 대신 죽이려 해도 원본 `sys_kill`(exit.c:60–81)은 dangling else 때문에 `pid < -1` 갈래가 동작하지 않고(73–79), `pid==0`은 `pgrp == current->pid`로 비교한다(66) — Ctrl-C 경로(`tty_intr`)는 이 버그와 무관. | 코드 |
| 24 | ⑭ 그 사이 schedule은 몇 번? (06) | 경로 중 schedule() 호출 지점 목록: `interruptible_sleep_on`(tty_read·waitpid), `sleep_on`(wait_on_buffer·read_pipe·write_pipe), `do_exit` 끝(133), `release` 안(29), system_call.s `reschedule`(counter==0 또는 state≠0), `do_timer`(sched.c:305–336, cpl≠0일 때만). `schedule`(104–142) 선택 규칙과 `switch_to`(sched.h:171–184 `ljmp`). ls와 cnt가 번갈아 RUNNING이 되는 핑퐁은 대부분 wake_up + 다음 schedule의 결과. | 코드 |
| 25 | 큰 지도 (2판: 좌표 기입) | 07장의 지도에 박스마다 파일:줄 좌표, 진입 종류(syscall/IRQ/예외/시그널), 담당 회차를 채운 완성판. 인쇄용 1장. | 지도 |
| 26 | 상태 변화도: 셸·ls·cnt 세 레인 | 위 "상태 변화도" 범위대로 시간축 하나에 세 태스크. 각 전환에 원인(함수:줄)과 바뀐 필드(state/signal/f_count/i_count/PIPE_HEAD·TAIL/b_lock/exit_code), 유지 조건(줄 미완성, b_lock==1, 파이프 비었고 i_count==2, 자식 ZOMBIE 없음). INTERRUPTIBLE(tty, waitpid)과 UNINTERRUPTIBLE(디스크, 파이프)을 색으로 구분. | 상태도 |
| 27 | 비교 ①: 이 한 줄 동안의 커널 진입 다섯 종류 | 표: 0x80 system gate(sched.c:411, DPL3, IF 유지) / IRQ0 0x20 intr gate(409, IF 차단) / IRQ1 0x21 trap gate(console.c:683, IF 유지) / IRQ14 0x2E intr gate(hd.c:346, IF 차단) / 예외 14 trap gate(traps.c:199; no-page와 COW가 같은 입구). 열: 누가 발생시키나, 스택 전환(CPL3→0일 때만 TSS esp0), 오늘 경로에서 발생 시점. 아래 띠: 시그널은 "진입"이 아니라 복귀 길(`ret_from_sys_call` 101–119)에서 처리됨. | 비교 |
| 28 | 비교 ②: read/write는 fd 뒤의 inode로 갈라진다 + 데이터 흐름 | 위 비교 ② 표(read_write.c:66–79, 93–102: 파이프/문자/블록/디렉터리·정규/그 밖). 아래에 바이트의 여정: 키 → read_q → secondary → 셸 버퍼; "/" 디렉터리 블록 → buffer → ls 버퍼 → (`get_fs_byte`) 파이프 페이지 → (`put_fs_byte`) cnt 버퍼 → write_q → 0xb8000. 사용자/커널 경계 복사(fs=0x17)에 번호. | 비교 |
| 29 | 시연 A: 중단점 열두 개로 한 줄 녹화 | GDB에서 `sys_read`·`sys_pipe`·`sys_fork`·`sys_dup2`·`sys_close`·`do_execve`·`file_read`·`write_pipe`·`read_pipe`·`tty_write`·`do_exit`·`sys_waitpid`에 `commands; silent; printf "<이름> pid=%d\n", current->pid; c; end`. `ls / \| ./cnt` 한 번 입력 후 로그를 지도 순서와 대조. 셸이 실제로 pipe·dup2를 부르는지가 여기서 처음 "관찰"된다. | 시연 |
| 30 | 시연 A 캡처 | GDB 로그 캡처(lab, 원본 커널 + 수업용 cnt). 각주: 지도 순서와 다른 곳(예: 두 번째 fork 전에 첫 자식의 exec가 끼어듦, `sys_close`가 예상보다 많음, `do_execve` 앞의 PATH 탐색 흔적)을 빨간 표시 — 관찰이 추론을 교정한 사례. 캡처 없으면 `materials/19-capstone/captures/` 사전 캡처를 "기존 기록"으로. | 캡처 |
| 31 | 시연 B: 파이프 핑퐁과 참조 카운트 | `b write_pipe`/`b read_pipe`에 `commands; silent; printf "%s pid=%d size=%d icount=%d\n", …, current->pid, (inode->i_zone[0]-inode->i_zone[1])&4095, inode->i_count; c; end`, `b do_wp_page`·`b do_no_page`는 카운트만. 작은 출력(`ls /`)과 큰 출력(`ls -l /usr/bin \| ./cnt`, 한 페이지 초과 기대)을 비교해 sleep_on 왕복이 생기는지 본다. | 시연 |
| 32 | 시연 B 캡처 | 두 실행의 로그 발췌와 카운트 표. 기대: 작은 출력은 write_pipe 1~몇 번에 끝나고 cnt의 read_pipe가 먼저 잠들었다 깨는 순서가 보이며, 마지막 read_pipe 로그에 `icount=1`. 큰 출력은 write_pipe 안의 sleep 왕복. 정확한 횟수는 ls 버퍼 크기·스케줄 타이밍에 따라 다르므로 "경향"만 결론으로. | 캡처 |
| 33 | 시연 C: Ctrl-C와 pgrp | `cat \| ./cnt`(cat이 tty를 읽으며 대기) 상태에서 GDB 정지 → `p tty_table[0].pgrp`, 각 태스크 `p task[i]->pid`, `->pgrp`, `->state` 표로 출력. `b tty_intr` 후 Ctrl-C → 신호를 받은 태스크 목록과 `b do_exit` 로그. bash 1.12가 작업별 pgrp를 쓰는지 여기서 판정. 캡처 각주로 판정 결과를 적는다. | 시연 |
| 34 | 관찰이 가르쳐 준 것 | 추론(지도)과 관찰(로그)의 차이 정리: 순서 역전(fork·exec가 셸과 자식 사이에서 교차), 반복 횟수(폴트는 페이지 단위, 파이프는 버퍼 단위), 셸의 실제 시스템 콜(PATH 탐색, pgrp 처리), 타이머 틱이 아무 데나 끼어듦. | 정리 |
| 35 | 비교 ③-1: 읽는 규칙, 태스크와 문맥 전환 | "개념 수준" 선언: 현대 커널 소스를 읽지 않았고 VM도 없으므로 이름과 역할만 대응, 버전·줄 번호·수치는 말하지 않는다. `task[64]` 고정 배열(sched.h:4, fork.c:135–147 선형 탐색) ↔ pid 해시·idr 기반 동적 관리. TSS `ljmp`(sched.h:171–184) ↔ 소프트웨어 문맥 전환. `counter/priority`(sched.c:137–139) ↔ CFS·EEVDF 가중 공정 스케줄러. 단일 CPU ↔ per-CPU 런큐. | 비교 |
| 36 | 비교 ③-2: 주소 공간·폴트·COW | 태스크당 64MB 고정 세그먼트(fork.c:52, exec.c:161) ↔ `mm_struct`와 VMA. 세그먼트+페이징 ↔ 평탄 세그먼트·다단계 페이징. `mem_map[]` 바이트 카운트(memory.c:183) ↔ `struct page`와 버디/슬랩. `do_no_page`의 실행 파일 직접 `bread_page`(386) ↔ 페이지 캐시 기반 mmap 폴트. COW 원리(221–259)는 동일, 자료구조 상이. | 비교 |
| 37 | 비교 ③-3: 파일 시스템·fd·파이프 | Minix fs 하나 ↔ VFS(`inode`/`dentry`/`file` + 연산 표). `NR_OPEN 20`·`NR_FILE 64`·`NR_INODE 32`(fs.h:43–45) 고정 ↔ 동적 할당. `buffer_head` 해시 블록 캐시(buffer.c:31) ↔ 페이지 캐시. 디렉터리 `read()`(read_write.c:72–77) ↔ getdents 계열. 파이프: 페이지 하나 원형 버퍼, `i_count==2`로 상대 끝 판정, UNINTERRUPTIBLE 대기, count를 채울 때까지 반환하지 않는 read, i_mode 0(inode.c:223) ↔ 전용 pipe 객체·여러 페이지 링 버퍼·읽는/쓰는 쪽 수를 따로 셈·인터럽트 가능한 대기·있는 만큼 반환하는 read·FIFO 타입, `pipe2`/`O_CLOEXEC`/`splice` 같은 확장(0.11에 없음). | 비교 |
| 38 | 비교 ③-4: 블록 I/O·인터럽트·터미널·시그널·작업 제어 | `request[]`와 `do_hd` 콜백(hd.c:190, 262) ↔ 블록 계층(bio·멀티큐). PIC 8259 고정 벡터 ↔ APIC/IRQ 도메인, 상반부/하반부. 콘솔 1 + rs 2(tty_io.c), VGA 직접 쓰기 ↔ tty 코어·line discipline·pty. `sys_call_table` 72개(system_call.s:61)와 `int $0x80` ↔ `syscall`/`sysenter`. 시그널 비트 32개 ↔ 실시간 시그널·큐잉. 세션·pgrp 필드와 `TIOCSPGRP`는 있으나 작업 정지 없음(`TASK_STOPPED`는 sched.h:23 정의와 exit.c:166 검사뿐, 설정하는 곳 없음) ↔ SIGTSTP/SIGTTIN/SIGTTOU와 권한 검사를 갖춘 작업 제어. | 비교 |
| 39 | 다루지 않은 것과 바뀌지 않은 것 | 왼쪽(다루지 않음, "0.11이 작아서" / "강좌 범위라서" 두 열): SMP·락킹·선점, 모듈·sched_ext(20회차 노트), 네트워킹·소켓, 현대 fs, 스왑, 64비트, ACPI·장치 트리, cgroup·namespace, UEFI·initramfs. 오른쪽(바뀌지 않음, 각 항목에 지도 박스 번호): 프로세스 = 주소 공간 + 커널 스택 + 상태; fd 번호로 파일·장치·파이프를 같은 read/write로; fork/exec/wait/exit 분업과 그 사이의 dup2; 파이프 = 커널 버퍼 + 두 끝의 참조 카운트; 시그널 = 비동기 통지 비트; 캐시 미스일 때만 장치로; 사용자/커널 경계는 게이트로만. | 정리 |
| 40 | 핵심 질문의 답 | 지도 2판을 축소해 다시 보이며 한 문장: "`ls / \| cnt`는 17→16→07→09→15→10→09→14→13→16→17→11→12 순으로 지나며(테두리에 04·05·06, Ctrl-C면 18), 세 태스크가 파이프 inode 하나의 `i_wait`로 서로를 재우고 깨운다." 수강생에게 "현대 커널에서 같은 지도를 그리면 어느 박스가 가장 많이 쪼개질까"를 묻고 넘어감(답: ⑧과 ⑭). | 정리 |
| 41 | 이해 확인 | 아래 4문항. 정답은 클릭 후 표시. | 질문 |
| 42 | 정리와 다음 회차 예고 | 오늘 만든 지도 2판·세 레인 상태도·참조 카운트 표 3장을 인쇄용으로. 20회차: 이 지도의 테두리(`sys_call_table`)에 항목 하나를 추가하고 박스 ⑭(schedule)의 선택 규칙을 바꾼 뒤 같은 GDB 방법으로 확인 — "읽기"에서 "바꾸기"로. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
- **준비(공통)**: 수업용 `cnt.c`(원본 src 아님)를 게스트에서 `gcc -o /usr/root/cnt cnt.c`로 빌드(기본안; 이미지에 `/usr/local/bin/gcc`와 `/usr/root/hello.c`가 있으나 실행 확인 전). 실패하면 호스트 크로스 컴파일 후 이미지에 복사, 그래도 안 되면 cnt 대신 이미지에 있는 `/usr/bin/cat`으로 `ls / | cat`을 쓰고 "cat의 시스템 콜은 추론" 태그를 붙인다. 16회차에서 이미 빌드했다면 같은 바이너리를 쓴다. 캡처는 `materials/19-capstone/captures/`.
- **A. 중단점 열두 개로 한 줄 녹화**
  - 명령: `scripts/run.sh`로 QEMU `-S -s`, GDB `target remote :1234`. 아래 중단점마다 `commands` / `silent` / `printf "<name> pid=%d\n", current->pid` / `continue` / `end`: `sys_read`, `sys_pipe`, `sys_fork`(`_sys_fork` 심벌명은 lab 툴체인 기준으로 `info functions sys_fork`로 확인), `sys_dup2`, `sys_close`, `do_execve`, `file_read`, `write_pipe`, `read_pipe`, `tty_write`, `do_exit`, `sys_waitpid`. `set logging file build/gdb-19-pipe.txt`, `set logging on`, `c`. 셸(HOME=/usr/root)에 `ls / | ./cnt` 입력.
  - 관찰: 이름·pid 순서. 셸 pid에서 `sys_pipe` → `sys_fork` 두 번, 두 자식 pid에서 `sys_dup2`·`sys_close` → `do_execve`, ls pid의 `file_read`와 `write_pipe`, cnt pid의 `read_pipe`(마지막 것은 ls의 `do_exit` 뒤), cnt pid의 `tty_write`, 셸 pid의 `sys_waitpid` 두 번.
  - 기대 출력: 지도 순서와 대체로 일치하되 두 자식의 실행이 교차함. bash가 `sys_pipe`/`sys_dup2`를 부르지 않는 것으로 나오면 그것이 관찰 결과이며 06장 의사 코드를 고친다.
  - 대체: 사전 캡처 `build/gdb-19-pipe.txt`(기존 기록으로 표시). 사용자 모드에서 `tty_read`가 키마다 걸리면 `sys_read`를 빼고 다시 녹화.
- **B. 파이프 핑퐁과 참조 카운트**
  - 명령: `b write_pipe`, `b read_pipe`에 `commands; silent; printf "%s pid=%d head=%d tail=%d icount=%d\n", "<이름>", current->pid, inode->i_zone[0], inode->i_zone[1], inode->i_count; c; end`. `set $wp=0`, `set $nf=0`; `b do_wp_page`와 `b do_no_page`는 `commands; silent; set $wp=$wp+1; c; end` 식으로 횟수만. `ls / | ./cnt` 실행 후 `p $wp`, `p $nf`; 이어 `ls -l /usr/bin | ./cnt`.
  - 관찰: HEAD/TAIL 변화, cnt가 먼저 비어 있는 파이프에서 잠드는지, 마지막 `read_pipe`의 icount, 큰 출력에서 write_pipe 재진입.
  - 기대 출력: 마지막 read_pipe에서 `icount=1`과 0 반환(EOF). 큰 출력에서 write_pipe가 같은 호출 안에서 sleep 후 재개. COW 카운트는 0이 아님(fork 후 쓰기). 수치는 환경 의존임을 각주.
  - 대체: 사전 캡처 `build/gdb-19-counts.txt`.
- **C. Ctrl-C와 프로세스 그룹**
  - 명령: 셸에 `cat | ./cnt` 입력(cat이 tty read에서 INTERRUPTIBLE로 대기, cnt는 read_pipe에서 UNINTERRUPTIBLE). GDB에서 Ctrl-C로 정지 → `p tty_table[0].pgrp`, `p *task[i]`의 pid/pgrp/session/state를 i=0..10 출력. `b tty_intr`, `b do_exit` 걸고 `c`, 게스트에서 Ctrl-C.
  - 관찰: tty pgrp와 세 태스크의 pgrp가 같은지(작업 pgrp 분리 여부), `do_exit` 순서 — cat이 먼저(INTERRUPTIBLE이라 즉시 깨어남), cnt는 cat의 종료로 파이프가 닫혀 깨어난 뒤.
  - 기대 출력: cat과 cnt가 `do_exit`(exit_code = 1<<(SIGINT-1)), 셸은 살아남아 waitpid 두 번 후 프롬프트. cnt가 EOF로 정상 출력 후 종료하는지, 시그널로 먼저 죽는지는 타이밍에 따라 다를 수 있음을 각주.
  - 대체: 사전 캡처 `build/gdb-19-pgrp.txt`. 판정이 안 나면 23장의 두 경우 표를 그대로 두고 "확인 전" 표시.

## 이해 확인 질문과 정답
1. **Q.** 셸이 `pipe()` 뒤 두 번 fork한 직후, 파이프 inode의 `i_count`와 쓰기 끝 file의 `f_count`는 각각 얼마인가? 셸이 쓰기 끝을 닫지 않으면 무슨 일이 생기는가? **A.** `i_count`는 2 그대로(get_pipe_inode 238; fork는 `f_count`만 올림, fork.c:120–122), 쓰기 끝 `f_count`는 3(셸+자식 둘). 셸이 닫지 않으면 ls가 끝나도 f_count가 0이 되지 않아 `iput`(open.c:204–206)이 불리지 않고, `read_pipe`의 `i_count != 2`(pipe.c:20)가 거짓으로 남아 cnt가 `sleep_on`에서 영원히 잔다.
2. **Q.** 이 한 줄 동안 커널에 들어가는 방법은 몇 종류이고 각각 무엇인가? **A.** 다섯 종류 — `int $0x80` 시스템 콜(sched.c:411), 타이머 IRQ0(409), 키보드 IRQ1(console.c:683), 디스크 IRQ14(hd.c:346), 페이지 폴트 예외 14(traps.c:199; no-page 적재와 COW 쓰기 보호가 같은 입구, page.s:28–32에서 분기).
3. **Q.** cnt가 빈 파이프에서 기다리는 상태와 셸이 waitpid에서 기다리는 상태는 같은가? Ctrl-C에 어떤 차이가 생기는가? **A.** 다르다. cnt는 `sleep_on`(pipe.c:22 → sched.c:161)으로 UNINTERRUPTIBLE, 셸은 TASK_INTERRUPTIBLE(exit.c:187). `schedule`은 신호가 있는 INTERRUPTIBLE 태스크만 깨우므로(sched.c:117–119), SIGINT 비트를 받은 cnt는 파이프 쪽 wake_up으로 깨어난 뒤 시스템 콜 복귀(`ret_from_sys_call` → `do_signal`, system_call.s:101–119)에서야 `do_exit`된다.
4. **Q.** 셸이 SIGINT를 무시하도록 해 두었더라도 그 자식인 ls·cnt는 Ctrl-C로 죽는 이유는? **A.** `do_execve`가 32개 시그널의 `sa_handler`를 모두 NULL(SIG_DFL)로 되돌리고(exec.c:322–323), SIG_DFL인 SIGINT는 `do_signal`에서 `do_exit`로 간다(signal.c:96–100). 다만 SIGINT가 그들에게 가는지는 `tty->pgrp`와 그들의 pgrp가 같은지에 달렸다(tty_io.c:111–120).

## 처음 등장하는 용어
- 지도의 좌표: 이 강좌에서 "파일:줄"을 가리키는 말. 오늘은 새 코드를 읽지 않고 좌표만 다시 쓴다.
- 파이프라인: `|`로 이은 명령들. 셸이 파이프 하나와 자식 여럿을 만들어 fd를 이어 붙인 결과(커널에 "파이프라인" 객체는 없다).
- 참조 카운트 두 층(`f_count`/`i_count`): fd 표 → file 구조체(f_count) → inode(i_count). fork·dup은 f_count만, 마지막 close만 i_count를 바꾼다.
- 핑퐁: 생산자(ls)와 소비자(cnt)가 같은 대기열(`i_wait`)로 서로를 번갈아 재우고 깨우는 패턴.
- 상반부/하반부, VFS/dentry, 페이지 캐시/struct page, VMA/mm_struct, EEVDF/CFS: 현대 개념 이름(동작 설명 안 함).

## 주의: 흔한 오해 / 말하지 말아야 할 것
- 셸·ls가 부르는 시스템 콜 목록을 사실로 말하지 않는다. 게스트 바이너리(bash 1.12로 보이는 `/bin/sh`, GNU fileutils 3.1 `ls`)는 심벌 없는 a.out이며, 06장의 순서는 POSIX 셸의 일반형을 따른 **추론**이다. 시연 A 로그가 나오기 전까지 "추론" 태그를 떼지 않는다. 수업용 cnt만 소스를 보았으므로 예외.
- "게스트에 wc가 있다"고 말하지 않는다. 정적 조회에서 `/bin`·`/usr/bin`·`/usr/local/bin`에 wc가 없어 제목을 `ls / | cnt`로 정했다. cnt는 수업용 lab 추가 프로그램이며, 준비하지 못하면 `cat`으로 바꾸고 그렇게 말한다.
- "0.11 파이프의 read는 있는 만큼 돌려준다"고 말하지 않는다. `read_pipe`는 요청한 count를 채우거나 쓰는 쪽이 사라질 때까지 잠든다(pipe.c:17–23).
- 셸이 `kill(-pgrp, …)`로 작업 전체에 신호를 보낼 수 있다고 말하지 않는다. 원본 `sys_kill`(exit.c:73–79)의 dangling else로 `pid < -1` 갈래가 동작하지 않는다(18회차).
- "0.11 파이프 대기도 Ctrl-C로 바로 풀린다"고 말하지 않는다. `read_pipe`/`write_pipe`는 `sleep_on`(UNINTERRUPTIBLE)을 쓴다(pipe.c:22, 52).
- "fork하면 파이프 inode의 참조 카운트가 늘어난다"고 말하지 않는다. 느는 것은 file의 `f_count`(fork.c:120–122)이고, 파이프 inode의 `i_count`는 file 구조체가 사라질 때만 줄어든다(open.c:204–206, inode.c:159).
- 쓰기 끝이 다 닫힌 파이프에 쓰면 `-EPIPE`가 돌아온다고 말하지 않는다. 0.11은 SIGPIPE 비트를 세우고 `written?written:-1`을 돌려준다(pipe.c:48–50).
- 0.11에 FIFO(이름 있는 파이프)·작업 정지(SIGTSTP로 멈춤)·O_NONBLOCK 파이프가 있다고 말하지 않는다. 파이프 inode의 i_mode는 0이고(inode.c:223), `TASK_STOPPED`를 설정하는 코드는 없다(sched.h:23, exit.c:166뿐). 이미지에 있는 `mkfifo` 바이너리는 0.11 커널 기능의 근거가 아니다.
- bash가 파이프라인마다 별도 프로세스 그룹을 만든다고 단정하지 않는다. 커널에 `setpgid`·`TIOCSPGRP`가 있다는 것까지만 사실이고, 사용 여부는 시연 C로 판정한다.
- 시연 로그의 중단점 순서를 "지도가 틀렸다"로 말하지 않는다. 지도는 논리 순서, 로그는 시간 순서다.
- "두 번째 실행은 캐시 덕분에 디스크를 전혀 안 읽는다"고 단정하지 않는다. 경향만 보인다.
- 현대 커널 비교는 **개념 이름의 대응**으로 제한한다. 현대 소스의 파일·줄·버전·수치를 말하지 않는다(VM이 선택되지 않아 검증할 수 없음). "복잡하므로 나쁘다/좋다"는 평가도 하지 않는다.
- 20회차 노트와 연결: 원래 계획된 "현대 커널 모듈"·"sched_ext" 회차는 현대 커널 VM이 필요하여 20회차의 0.11 수정 실습으로 대체되었다. 오늘 비교 슬라이드(35–38)가 그 두 주제를 개념 수준에서만 대신한다.

---

# 20. 커널 수정 실습: 새 시스템 콜과 스케줄러 변경

> **lab 번호 주의 (2026-11-18 확인)**: 이 절은 원본 `src/` 기준으로 `__NR_hello 72`, `nr_system_calls = 73`을 쓴다. `lab/`에는 이미 `__NR_iam`=72, `__NR_whoami`=73이 추가되어 `nr_system_calls = 74`이므로, lab 시연에서는 `__NR_hello 74`, `nr_system_calls = 75`로 바꿔 진행한다.

## 핵심 질문
커널을 바꾸면 어디서 어떻게 확인하는가?

> **노트(회차 대체 사유)**: 원래 계획에 있던 "현대 커널 모듈"과 "sched_ext" 두 회차는 선택되지 않은 현대 커널 VM이 필요하여 제외했고, 그 자리를 이 회차(0.11을 직접 고치고 QEMU+GDB로 확인하는 실습)로 대체한다. 현대 커널과의 대응은 19회차 비교 슬라이드가 개념 수준에서만 담당한다.

## 학습 목표 (3~5개)
1. 시스템 콜 하나를 추가하기 위해 손대야 하는 **네 곳**(`include/unistd.h`의 `__NR_*`, `include/linux/sys.h`의 `sys_call_table[]`, `kernel/system_call.s`의 `nr_system_calls`, 새 커널 함수)과 사용자 쪽 `_syscallN` 매크로의 관계를 설명한다.
2. `lab/`(실행·수정본)과 `src/`(원본)의 역할 차이를 지키며 `scripts/build.sh` → `scripts/run.sh` → GDB로 변경을 빌드·부팅·검증하는 순서를 수행한다.
3. `schedule()`의 선택 규칙(`counter` 최대값)과 재계산 규칙(`counter/2 + priority`)을 바꾸고, 두 프로세스 테스트와 `printk`/GDB 카운터로 그 효과를 관찰한다.
4. 변경이 "적용되지 않은 것처럼 보이는" 전형적 실패(nr_system_calls 미갱신, 사용자 포인터 직접 역참조, src/ 편집, 옛 심벌 파일)를 증상으로부터 역추적한다.
5. 변경 위치(사용자 프로그램 / 시스템 콜 표 / 커널 함수 / 스케줄러)마다 적합한 검증 수단(프로그램 출력 / errno / printk / GDB 중단점·변수)을 짝지운다.

## 읽을 소스 범위 (파일:줄 범위, 원본 src 기준 — 반드시 실제 소스 확인 후 기재)
| 파일 | 줄 | 내용 |
|---|---|---|
| include/unistd.h | 58, 60–131 | `#ifdef __LIBRARY__` 아래 `__NR_setup 0` … `__NR_setregid 71`(마지막 번호 71) |
| include/unistd.h | 133–144 | `_syscall0`: `int $0x80`, eax=`__NR_##name`, 음수면 `errno = -__res; return -1` |
| include/unistd.h | 146–157 | `_syscall1`: 인자 a를 `"b"`(ebx)로 전달 |
| include/unistd.h | 185 | `#endif /* __LIBRARY__ */` |
| include/linux/sys.h | 1–72 | `extern int sys_*();` 선언 목록(마지막 `sys_setregid` 72행) |
| include/linux/sys.h | 74–86 | `fn_ptr sys_call_table[] = { sys_setup, … , sys_setreuid, sys_setregid };` — 순서가 곧 번호 |
| kernel/system_call.s | 48–53 | task_struct 오프셋: `state=0`, `counter=4`, `signal=12`, `blocked=(33*16)` |
| kernel/system_call.s | 61 | `nr_system_calls = 72` |
| kernel/system_call.s | 72–74 | `bad_sys_call`: `movl $-1,%eax; iret` |
| kernel/system_call.s | 80–100 | `_system_call`: `cmpl $nr_system_calls-1,%eax; ja bad_sys_call`, ebx/ecx/edx가 인자, `fs=0x17`, `call _sys_call_table(,%eax,4)`, 복귀 전 state/counter 검사 |
| kernel/sched.c | 348–356 | `sys_getpid`, `sys_getppid` — 가장 작은 시스템 콜의 본보기 |
| kernel/sched.c | 378–383 | `sys_nice`: `priority -= increment`(0보다 클 때만) |
| kernel/sys.c | 16–48 | `-ENOSYS`만 돌려주는 stub들(`sys_ftime`, `sys_break`, `sys_ptrace`, `sys_stty`, `sys_gtty`, `sys_prof`) — 새 함수를 둘 위치의 본보기 |
| kernel/sys.c | 156–166 | `sys_times`: `utime/stime`을 `put_fs_long`으로 사용자에게, 반환값 `jiffies` — 테스트 프로그램의 시계 |
| kernel/Makefile | 27–32 | `OBJS`에 `sys.o`, `sched.o` 포함 → 새 함수를 sys.c에 두면 Makefile 수정 불필요 |
| lib/close.c | 7–10 | `#define __LIBRARY__` + `#include <unistd.h>` + `_syscall1(int,close,int,fd)` — 사용자 래퍼의 표준 형태 |
| init/main.c | 23–24 | `static inline _syscall0(int,fork)` — 커널 안에서도 같은 매크로로 래퍼를 만든 예 |
| kernel/printk.c | 21–41 | `printk`: `tty_write(0,…)` 호출 — 스케줄러 안에서 쓰면 안 되는 이유의 근거(`sleep_if_full`, `schedule()` 가능성: tty_io.c:299, 323) |
| kernel/sched.c | 104–142 | `schedule()`: 시그널 깨우기(110–120), 선택 루프(124–135: `state==TASK_RUNNING && counter > c`), 재계산(136–139: `counter = (counter>>1) + priority`), `switch_to(next)`(141) |
| kernel/sched.c | 305–336 | `do_timer`: `--current->counter`(332), 0이면 cpl≠0일 때만 `schedule()`(334–335) |
| kernel/fork.c | 85 | `p->counter = p->priority` — 새 태스크의 초기 counter |
| include/linux/sched.h | 113–114 | `INIT_TASK`의 `{ 0,15,15, …}` = state 0, counter 15, priority 15 |
| include/linux/sched.h | 4 | `NR_TASKS 64` |
| include/asm/segment.h | (전체) | `get_fs_byte/put_fs_byte/get_fs_long/put_fs_long` — 사용자 포인터를 커널에서 다루는 유일한 방법 |

## 상태 변화도 / 모드·선택지 비교 범위
- **상태 변화도(변경 하나의 생애)**: `미적재(src만 읽음)` → `수정됨(lab/ 파일 편집)` → `빌드됨(scripts/build.sh 성공, 새 Image·심벌 파일)` → `부팅됨(scripts/run.sh, 새 커널이 메모리에)` → `검증됨(기대 출력/GDB 값 일치)`. 전환 원인(편집 / make / QEMU 기동 / 관찰 비교), 변경되는 데이터(lab/ 소스 → 오브젝트·Image·`tools/system` 심벌 → 메모리의 `sys_call_table`·`schedule` 코드 → 로그), 유지 조건(src/는 변하지 않음; 빌드 실패 시 "수정됨"에 머무름; 심벌 파일과 Image가 같은 빌드일 때만 "검증됨"으로 갈 수 있음). 되돌림 전환(`git checkout`/원본 복사)도 표시.
- **모드·선택지 비교 ①(변경 위치)**: 범위 = 오늘 손대는 위치 전부 — 사용자 프로그램, `__NR_*` 번호, `sys_call_table[]`, `nr_system_calls`, 새 커널 함수, `schedule()`. 열: 어느 파일 / 빌드 범위(사용자만 재컴파일? 커널 전체?) / 틀렸을 때 증상 / 검증 수단.
- **모드·선택지 비교 ②(검증 수단)**: 범위 = 이 환경에서 쓸 수 있는 확인 방법 전부 — 사용자 프로그램 출력, 반환값·errno, `printk`, GDB 중단점, GDB 변수 관찰(`p sys_call_table[72]`, `p sched_count`), QEMU 화면 캡처. 열: 무엇을 보여 주나 / 어디서는 쓰면 안 되나(printk in schedule) / 재현성.
- **모드·선택지 비교 ③(스케줄러 정책 선택지)**: 범위 = 오늘 구현 가능한 `schedule()` 변형 — 원본(counter 최대 + 반감 재계산), 우선순위 무시(모두 같은 몫), 라운드 로빈(current 다음 RUNNING 선택), 단순 우선순위 부스트(대기에서 깨어난 태스크 counter 가산). 열: 바꾸는 줄 / 기대되는 두 프로세스 결과 / 위험(기아, 0 counter 루프).

## 120분 운영안 (표: 슬라이드 범위 | 분 | 진행)
| 슬라이드 범위 | 분 | 진행 |
|---|---|---|
| 01–03 | 5 | 핵심 질문, 지도, 회차 대체 노트와 오늘의 두 파트 |
| 04–08 | 12 | 배경: lab vs src, build.sh/run.sh, 변경의 생애(상태도), 검증 수단 비교 |
| 09–16 | 25 | Part A 코드: 번호·표·카운트·함수·래퍼 다섯 조각, 사용자 포인터 규칙 |
| 17–21 | 20 | Part A 시연: 편집 → 빌드 → 부팅 → 실행 → GDB 확인, 일부러 nr_system_calls 빼고 재현 |
| 22–27 | 15 | Part B 코드: schedule 선택·재계산 규칙, 변경안 3개 비교, 테스트 프로그램 |
| 28–33 | 25 | Part B 시연: 원본 측정 → 수정 → 재측정, printk/GDB 카운터 |
| 34–38 | 10 | 체크리스트, 흔한 실패와 증상, 변경 위치 비교표 |
| 39–40 | 5 | 핵심 질문의 답, 20회차 전체 되돌아보기 |
| 41–42 | 3 | 이해 확인, 정리·과정 마무리 |

## 슬라이드 계획 (표: 번호 | 제목 | 내용 요약(2~3문장, 어떤 코드·그림·캡처가 들어가는지) | 유형)
| 번호 | 제목 | 내용 요약 | 유형 |
|---|---|---|---|
| 01 | 20. 커널 수정 실습: 새 시스템 콜과 스케줄러 변경 | 제목과 핵심 질문. 배경에 수정 커널이 부팅되어 `hello: pid=…` 출력을 낸 QEMU 캡처(lab 수정본, 사전 캡처). | 제목 |
| 02 | 20회차 지도와 오늘의 위치 | 20회차 표에서 20 강조. 19회차 큰 지도(테두리 = 시스템 콜 표, `schedule`이 등장하는 박스) 축소판을 옆에 두고 오늘 손댈 두 지점을 표시. | 지도 |
| 03 | 왜 이 회차인가 | 대체 사유 노트(위 블록) 한 장. "현대 커널 모듈·sched_ext → 0.11 직접 수정"으로 바뀐 이유(현대 커널 VM 미선택)와, 그래도 같은 질문("바꾸면 어디서 확인하나")에 답한다는 점. | 배경 |
| 04 | lab/ 와 src/ 를 다시 구분한다 | 1회차 20장 재사용: src = Kernel.org 원본(읽기·인용 전용), lab = yuan-xy/Linux-0.11 기반 실행본(현대 gcc/gas로 빌드, QEMU i386). 오늘 **편집은 lab/에서만**, 슬라이드 인용 줄 번호는 src/ 기준. 두 트리의 같은 파일 경로 표. | 배경 |
| 05 | build.sh / run.sh / GDB 연결 | `scripts/build.sh`(lab에서 make → `Image`, 심벌 파일 `tools/system`), `scripts/run.sh`(QEMU `-S -s`), GDB `file lab/tools/system; target remote :1234`. 각 단계의 산출물과 "심벌 파일 = 이번 빌드"여야 한다는 조건. 실제 스크립트 내용은 캡처로(확인 필요: 스크립트 옵션 이름). | 배경 |
| 06 | 상태 변화도: 변경 하나의 생애 | 미적재 → 수정됨 → 빌드됨 → 부팅됨 → 검증됨. 각 전환의 원인·데이터·유지 조건(위 범위 설명대로). 빌드 실패·부팅 실패·검증 불일치의 되돌림 화살표. 오늘 두 실습 모두 이 다섯 상태를 두 바퀴 돈다. | 상태도 |
| 07 | 비교 ②: 무엇으로 확인할 것인가 | 검증 수단 6가지 표(범위 설명대로). 핵심 행: `printk`는 `tty_write`(printk.c:21–41)를 부르므로 `schedule()` 안에서는 재진입 위험(tty_io.c:299 `sleep_if_full`, 323 `schedule()`) — 스케줄러 관찰은 GDB 변수가 1순위. | 비교 |
| 08 | 오늘의 두 실습 미리 보기 | Part A: `hello(n)` 시스템 콜 — 커널이 printk로 인사하고 `pid+n`을 돌려줌. Part B: `schedule()`의 재계산 규칙 변경 — nice 준 자식과 안 준 자식의 완주 시간 비교. 각각 "편집 위치 / 빌드 / 확인" 한 줄씩. | 배경 |
| 09 | A-1. 번호: `__NR_hello 72` | unistd.h:60–131 발췌(`__NR_setregid 71`이 마지막)와 추가 줄. `#ifdef __LIBRARY__`(58) 안에 있어야 매크로가 보인다는 점. 번호 = `sys_call_table[]` 인덱스이므로 표 끝에 붙일 것과 일치해야 함. | 코드 |
| 10 | A-2. 표: `sys_call_table[]` 끝에 `sys_hello` | sys.h:72 `extern int sys_setregid();` 뒤에 `extern int sys_hello();`, 86행 `sys_setreuid,sys_setregid };` → `…,sys_setregid, sys_hello };`. 표의 72번째(0부터) 슬롯이 된다는 그림. 선언 빠뜨리면 암시적 선언 경고/오류(현대 gcc 기준, 확인 필요). | 코드 |
| 11 | A-3. 상한: `nr_system_calls = 73` | system_call.s:61과 81–82 `cmpl $nr_system_calls-1,%eax; ja bad_sys_call`. 안 올리면 eax=72가 `bad_sys_call`(72–74)로 가서 `-1`을 돌려주는데, `_syscall1` 매크로는 음수를 `errno=1`(EPERM)로 바꿔 **"권한 없음"처럼 보인다**는 함정 미리 예고. | 코드 |
| 12 | A-4. 함수: `sys_hello` in kernel/sys.c | sys.c:16–48 stub들 옆에 추가: `int sys_hello(long n) { printk("hello: pid=%d n=%ld\n\r", current->pid, n); return current->pid + n; }`. 인자 n은 ebx로 들어와 첫 인자가 되는 구조(system_call.s:86–88 `pushl %edx; pushl %ecx; pushl %ebx`). Makefile:27–28에 sys.o가 이미 있어 빌드 규칙 수정 불필요. | 코드 |
| 13 | A-4′. 사용자 포인터를 받는다면 | 확장안 `sys_hello2(char *buf)`: 커널에서 `*buf`를 직접 읽으면 ds=0x10(커널)이라 엉뚱한 메모리. 반드시 `get_fs_byte/put_fs_byte`(asm/segment.h; sys_times의 `put_fs_long` 156–166이 본보기)와 `verify_area`. 1·2회차의 LDT/세그먼트(fs=0x17) 그림 재사용. 오늘 기본 실습은 정수 인자만 써서 이 문제를 피함. | 코드 |
| 14 | A-5. 사용자 프로그램 `hello.c` | lib/close.c:7–10 형태 그대로: `#define __LIBRARY__`, `#include <unistd.h>`, `#define __NR_hello 72`(게스트 헤더가 옛것이면 직접 정의), `_syscall1(int,hello,long,n)`, `main`에서 `r = hello(100); printf("r=%d errno=%d\n", r, errno);`. 기대: 화면에 커널 printk 한 줄 + `r=pid+100`. | 코드 |
| 15 | 게스트 안에서 컴파일하기 | lab 루트 FS(hdc 이미지)의 gcc 1.40으로 게스트 안에서 `gcc -o hello hello.c` (확인 필요: lab 이미지에 gcc 포함 여부). 대안: 호스트에서 이미지를 마운트해 소스 파일만 넣기(minix fs 마운트 가능 여부 확인 필요). 호스트 현대 gcc로 0.11 a.out 바이너리를 만드는 길은 오늘 범위 밖. | 배경 |
| 16 | 비교 ①: 변경 위치별 빌드 범위와 증상 | 표: 사용자 프로그램(게스트 gcc만 / 컴파일 오류 또는 errno) · `__NR_`(헤더 → lib/init 재컴파일 / `undeclared`) · `sys_call_table`(sys.h → sched.o 등 재컴파일 / 잘못된 함수 호출) · `nr_system_calls`(system_call.o / EPERM처럼 보임) · 새 함수(sys.o / 링크 오류 `undefined sys_hello`) · `schedule()`(sched.o / 동작 변화만, 오류 없음). | 비교 |
| 17 | 시연 A-1: 편집과 빌드 | lab/에서 네 파일 수정(diff 화면), `scripts/build.sh`. 기대: 경고 없이 `Image` 생성, `nm tools/system \| grep sys_hello`로 심벌 확인(심벌 밑줄 접두 여부는 lab 툴체인 기준). 실패 시 대체: 사전 준비된 `lab-hello` 브랜치/디렉터리. | 시연 |
| 18 | 시연 A-2: 부팅과 실행 | `scripts/run.sh`, 게스트에서 `./hello`. 기대 출력: `hello: pid=N n=100` 다음 줄 `r=N+100 errno=0`. 캡처에 "lab 수정본(sys_hello 추가), 2026-xx 빌드" 각주. | 시연 |
| 19 | 시연 A-3: GDB로 표와 진입 확인 | `b sys_hello`, `p sys_call_table[72]`(함수 주소가 sys_hello인지), 중단 시 `p/x $eax`는 이미 호출 후이므로 `b *system_call+N` 대신 `b sys_hello` 진입에서 `p n`, `p current->pid`, `bt`(system_call 프레임이 보이는지). 기대: `n = 100`. | 시연 |
| 20 | 시연 A-4: 일부러 깨뜨리기 | `nr_system_calls`를 72로 되돌려 재빌드·재부팅 → `./hello` 출력 `r=-1 errno=1`. GDB `b bad_sys_call`이 걸림. 다시 73으로 고쳐 복구. 증상→원인 역추적 연습. 시간 없으면 사전 캡처로 대체. | 시연 |
| 21 | 시연 A 캡처 모음 | 빌드 로그 / 게스트 출력 / GDB `p sys_call_table[72]` / 깨뜨린 경우의 `errno=1` 네 캡처. 모두 lab 수정본임을 각주. | 캡처 |
| 22 | B-1. 원본 schedule()을 다시 읽는다 | sched.c:124–135 선택 루프(RUNNING 중 counter 최대), 136–139 재계산(`(counter>>1)+priority`, RUNNING 아닌 태스크도 포함 → 잠든 태스크가 깨어나면 유리), 141 `switch_to`. do_timer 332–335(counter가 0이 되면 사용자 모드일 때만 schedule). fork.c:85(초기 counter=priority), INIT_TASK 15/15. | 코드 |
| 23 | B-2. nice가 바꾸는 것 | sched.c:378–383 `sys_nice`: `priority -= increment`(결과가 0보다 클 때만). 자식 B가 `nice(10)` → priority 5. 재계산 후 A는 counter≈15+…, B는 ≈5+… → A가 약 3배 자주 뽑힘(코드 추론, 측정으로 확인 예정). | 코드 |
| 24 | 비교 ③: 오늘 가능한 정책 변형 | 표: ① 원본 / ② 우선순위 무시(`counter = 15` 또는 `(counter>>1)+15`로 고정 — 두 자식이 같은 몫) / ③ 라운드 로빈(선택 루프를 "current 인덱스 다음부터 첫 RUNNING"으로, counter 조건 제거 — 단 재계산 루프 `if (c) break`와 충돌 주의) / ④ 깨어난 태스크 부스트(wake_up 시 counter += k). 열: 바꾸는 줄 / 두 프로세스 기대 결과 / 위험. 오늘 구현: ②(가장 작은 diff, 효과가 확실). | 비교 |
| 25 | B-3. 변경 diff | sched.c:136–139의 `(*p)->priority` 부분을 상수 `15`로(또는 `#define SCHED_FLAT`로 토글). 3줄 diff. 선택 루프는 그대로 두므로 "counter 최대" 규칙 자체는 유지 — 바뀌는 것은 counter가 다시 채워지는 양뿐. | 코드 |
| 26 | B-4. 두 프로세스 테스트 `sched2.c` | 부모가 `fork` 두 번; 자식 A는 그대로, 자식 B는 `nice(10)`; 각자 같은 길이의 빈 루프(수천만 회, 게스트 속도에 맞춰 조정)를 돌고 `times(&t)`(sys.c:156–166, 반환값 jiffies)로 시작·끝 jiffies를 찍어 `A: start=… end=…` 출력 후 `_exit`. 부모는 `wait` 두 번. 비교 지표: 두 자식의 끝 jiffies 차이. | 코드 |
| 27 | B-5. 관찰 장치 두 가지 | (a) GDB 카운터: sched.c에 `long sched_pick[NR_TASKS];` 추가, `switch_to(next)` 직전 `sched_pick[next]++` — printk 없이 GDB `p sched_pick`로 읽음(1순위). (b) printk: `if (next != last_next) printk("[%d]", task[next]->pid)`처럼 **전환될 때만, 짧게** — 재진입 위험(7장)을 알고 쓰는 2순위. | 코드 |
| 28 | 시연 B-1: 원본 커널에서 측정 | 수정 전 lab(A의 sys_hello는 유지)로 부팅, `./sched2`. 기대: A의 end jiffies가 B보다 훨씬 작음(A 먼저 완주). GDB `p sched_pick`에서 A 인덱스 값이 B의 약 3배(환경 의존, 경향만). | 시연 |
| 29 | 시연 B-2: 수정 후 재측정 | 25장 diff 적용 → `build.sh` → `run.sh` → `./sched2`. 기대: 두 자식의 end jiffies가 비슷, `sched_pick` 두 값이 비슷. 캡처 각주에 "lab 수정본(sched flat), 같은 루프 길이". | 시연 |
| 30 | 시연 B-3: GDB로 재계산 순간 보기 | `b sched.c:137`(재계산 루프) 조건 `if c==0`(실제 줄은 lab 기준) → `p task[2]->counter`, `p task[3]->counter`, `p task[2]->priority`, `p task[3]->priority` 재계산 전후. 원본은 15/5 차이가 counter에 반영, 수정본은 같은 값. | 시연 |
| 31 | 시연 B 캡처 모음 | 원본/수정본의 `sched2` 출력 두 장 + `p sched_pick` 두 장 + 재계산 GDB 로그. 관찰값과 23장의 "약 3배" 추론을 나란히 놓고 차이를 말함. | 캡처 |
| 32 | printk를 schedule에 넣었더니 | (선택) 27장 (b)를 켜고 돌린 화면: 출력은 나오지만 write_q가 차면 `sleep_if_full`→`schedule()` 재귀 가능. 실제로 깨졌다면 그 캡처, 안 깨졌다면 "운이 좋았다"고 말하고 코드 근거(tty_io.c:299–301, 321–323)를 보임. | 캡처 |
| 33 | 상태 변화도 다시: 두 실습이 지난 길 | 6장 상태도 위에 A와 B의 실제 전이 기록(A-4의 "깨뜨리기"는 검증됨→수정됨 되돌림 화살표). | 상태도 |
| 34 | 재빌드·검증 체크리스트 | 편집 전: `src/`가 아닌 `lab/`인가(경로 확인). 편집 후: 네 곳 번호 일치(`__NR_`=표 인덱스=`nr_system_calls-1`). 빌드: build.sh 종료 코드, 경고 중 `implicit declaration`. 부팅: run.sh의 Image가 방금 것인가(타임스탬프). GDB: `file`이 방금 `tools/system`인가(`info files`, 중단점이 "pending"이면 심벌 불일치). 검증: 기대 출력과 실제 출력을 슬라이드에 나란히. | 정리 |
| 35 | 흔한 실패 ①: 시스템 콜 쪽 | 증상→원인 표: `errno=1`, `r=-1` → nr_system_calls 미갱신(bad_sys_call); 컴파일 `__NR_hello undeclared` → `__LIBRARY__` 누락 또는 게스트 헤더 옛것; 링크 `undefined reference sys_hello` → 함수 파일이 OBJS에 없거나 이름 불일치; 쓰레기 값/페이지 폴트 → 사용자 포인터 직접 역참조(13장); 출력 없음 → src/를 고침. | 정리 |
| 36 | 흔한 실패 ②: 빌드·도구 쪽 | 중단점이 안 걸림 → 옛 `tools/system`을 GDB에 로드; `_sys_call_table` vs `sys_call_table` → src(옛 gas, 밑줄 접두)와 lab(현대 gas) 심벌 차이(확인 필요); 수정했는데 그대로 → run.sh가 다른 Image 경로를 봄; 부팅 멈춤 → `nr_system_calls`를 표 길이보다 크게 해 NULL 호출(표 밖 메모리). | 정리 |
| 37 | 비교 ①(완성): 변경 위치 × 검증 수단 | 16장 표에 검증 수단 열을 채운 완성판: 사용자 프로그램→출력·errno; 번호/표/카운트→GDB `p sys_call_table[72]`·`b bad_sys_call`; 커널 함수→printk·`b sys_hello`; 스케줄러→`sched_pick`·jiffies 비교·재계산 중단점. "어디를 바꿨느냐가 어떻게 확인할지를 정한다". | 비교 |
| 38 | 변경을 되돌리고 남기는 법 | lab/에서 diff를 저장(`git diff > build/15-hello.patch` 등), 원본 상태로 복구, 다음 학기에 재적용 가능하게. src/는 처음부터 끝까지 손대지 않았음을 `diff -r`로 확인하는 캡처. | 정리 |
| 39 | 핵심 질문의 답 | "커널을 바꾸면 (1) 변경이 사는 자리에 따라 빌드 범위가 다르고, (2) 그 자리에 맞는 수단 — 사용자 출력/errno, printk, GDB 표·변수·중단점 — 으로, (3) 같은 빌드의 심벌 파일을 들고, (4) 수정 전과 후를 나란히 놓고 확인한다." 상태도 다섯 상태 재등장. | 정리 |
| 40 | 20회차 되돌아보기 | 1회차 "셸이 나오기 전에 누가 실행되는가"부터 오늘 "바꾸면 어디서 확인하는가"까지 핵심 질문 20개를 한 줄씩. 19회차 지도 위에 오늘 수정한 두 지점 표시. | 지도 |
| 41 | 이해 확인 | 아래 4문항. 정답은 클릭 후 표시. | 질문 |
| 42 | 정리와 과정 마무리 | 오늘 산출물(패치 2개, 캡처), 더 해 볼 것(사용자 포인터 받는 시스템 콜, 라운드 로빈 변형, wake_up 부스트)과 각각의 검증 수단. 자료는 PPTX 1개뿐임을 상기. | 정리 |

## 강사 시연 (A/B…: 명령, GDB 중단점, 관찰 대상, 기대 출력, 대체 자료)
- **A. 새 시스템 콜 `hello(n)`**
  - 명령: lab/에서 (1) `include/unistd.h`에 `#define __NR_hello 72`(71 다음, `#ifdef __LIBRARY__` 안), (2) `include/linux/sys.h`에 `extern int sys_hello();`와 표 끝 `, sys_hello`, (3) `kernel/system_call.s` `nr_system_calls = 73`, (4) `kernel/sys.c`에 `sys_hello` 추가. `scripts/build.sh` → `scripts/run.sh`. 게스트에서 `hello.c` 작성·컴파일(게스트 gcc 사용 — 확인 필요) → `./hello`.
  - GDB 중단점: `b sys_hello`, `b bad_sys_call`(깨뜨리기 단계).
  - 관찰: `p sys_call_table[72]`, 중단 시 `p n`, `p current->pid`, `bt`; 깨뜨린 경우 `bad_sys_call` 중단과 게스트 `errno=1`.
  - 기대 출력: `hello: pid=N n=100` / `r=N+100 errno=0`; 깨뜨린 경우 `r=-1 errno=1`.
  - 대체: 사전 준비 디렉터리 `lab-hello/`와 캡처 `build/15-hello-ok.png`, `build/15-hello-eperm.png`, `build/gdb-15-hello.txt`(기존 기록으로 표시).
- **B. 스케줄러 재계산 규칙 변경**
  - 명령: (측정 1) A가 적용된 커널에서 `./sched2` 실행, GDB `p sched_pick`(사전에 27장 (a) 카운터를 추가한 빌드 사용). (수정) `kernel/sched.c` 재계산 식의 `priority`를 `15`로. `build.sh` → `run.sh`. (측정 2) `./sched2`, `p sched_pick`.
  - GDB 중단점: `b sched.c:<재계산 줄, lab 기준>`(원본 137행 근처) 조건부, `b sys_nice`(B가 priority 5가 되는지 `p current->priority`).
  - 관찰: 두 자식의 `end` jiffies 차이; `sched_pick[A]`, `sched_pick[B]`; 재계산 전후 `counter`.
  - 기대 출력: 원본 — A가 먼저 완주, pick 비율 약 3:1(경향); 수정 — 거의 동시 완주, pick 비율 약 1:1. 정확한 수치는 루프 길이·QEMU TCG 속도에 의존함을 각주.
  - 대체: 사전 캡처 `build/15-sched-orig.png`, `build/15-sched-flat.png`, `build/gdb-15-sched.txt`. 게스트에서 컴파일이 불가하면 사전 빌드된 `sched2` 바이너리를 루트 FS에 넣어 둔 이미지 사용(확인 필요).
- **C. (선택) printk in schedule 재진입**
  - 명령: 27장 (b) 코드를 켠 빌드로 `./sched2`.
  - 관찰: 출력 간격·멈춤 여부. 기대: 보통은 동작하나 write_q가 차면 멈출 수 있음(코드 추론). 대체: 캡처 1장 또는 생략.

## 이해 확인 질문과 정답
1. **Q.** `__NR_hello 72`, 표 끝에 `sys_hello`를 넣고 빌드했는데 `./hello`가 `r=-1 errno=1`이다. 가장 먼저 의심할 곳은? **A.** `kernel/system_call.s:61`의 `nr_system_calls`. 72인 채면 `cmpl $nr_system_calls-1,%eax; ja bad_sys_call`(81–82)로 `-1`이 돌아오고, `_syscall1`(unistd.h:146–157)이 그것을 `errno=1`로 바꾼다.
2. **Q.** 새 시스템 콜이 사용자 버퍼 포인터를 받는다. 커널에서 `buf[0]`을 그냥 읽으면 왜 안 되는가? **A.** 시스템 콜 진입 시 ds/es는 커널 세그먼트 0x10, 사용자 데이터는 fs=0x17(system_call.s:89–93). 사용자 주소는 `get_fs_byte/put_fs_byte`(asm/segment.h)로만 접근해야 하며, `sys_times`(sys.c:156–166)가 본보기다.
3. **Q.** 재계산 식의 `priority`를 상수 15로 바꾸면 선택 규칙(counter 최대)도 바뀌는가? 두 자식의 결과는 왜 같아지는가? **A.** 선택 규칙(sched.c:124–135)은 그대로다. 바뀐 것은 counter가 다시 채워지는 양(136–139)뿐이며, nice로 낮춘 priority가 더 이상 반영되지 않아 두 자식이 같은 몫을 받는다.
4. **Q.** 스케줄러 관찰에 printk 대신 `sched_pick[]` 카운터를 1순위로 두는 이유는? **A.** `printk`는 `tty_write`를 부르고(printk.c:29–39), `tty_write`는 `sleep_if_full`·`schedule()`을 부를 수 있어(tty_io.c:299, 323) `schedule()` 안에서 재진입할 위험이 있다. 전역 배열은 GDB `p`로 읽기만 하면 된다.

## 처음 등장하는 용어
- `_syscallN` 매크로: `int $0x80` 호출과 반환값·errno 변환을 만들어 주는 사용자 쪽 래퍼 생성 매크로(unistd.h:133–).
- `sys_call_table` / `nr_system_calls`: 번호→커널 함수 표와 그 상한. 둘은 따로 적혀 있어 손으로 맞춰야 한다.
- `bad_sys_call`: 범위 밖 번호가 가는 곳(system_call.s:72–74). 오류 코드 없이 `-1`.
- 심벌 파일(`tools/system`): GDB가 함수 이름을 주소로 바꾸는 데 쓰는 빌드 산출물. Image와 같은 빌드여야 한다.
- 재진입(reentrancy): 어떤 함수가 실행 중인데 그 안에서 같은 함수가 다시 불리는 상황. 오늘은 `schedule()`→`printk`→`tty_write`→`schedule()`.
- 패치(diff): 변경 전후 차이의 기록. lab/의 변경을 남기고 되돌리는 단위.

## 주의: 흔한 오해 / 말하지 말아야 할 것
- `src/`를 절대 편집하지 않는다. 슬라이드의 줄 번호는 모두 src 기준이고, lab의 줄 번호는 다를 수 있으므로 GDB `b 파일:줄`은 lab 기준으로 현장에서 확인한다.
- "sys_call_table에 넣으면 끝"이라고 말하지 않는다. `nr_system_calls`가 별도이며 미갱신 증상이 EPERM처럼 보인다는 점을 반드시 먼저 보인다.
- 사용자 포인터를 커널에서 직접 역참조하는 예제를 "일단 되니까"로 보여 주지 않는다. 기본 실습은 정수 인자만 쓰고, 포인터는 `get_fs_*` 규칙과 함께만 다룬다.
- 스케줄러 변경의 측정값(약 3:1 등)을 일반 법칙으로 말하지 않는다. 루프 길이, QEMU TCG, 다른 태스크(셸, init)의 영향이 있으므로 "경향"으로만.
- 오늘 바꾼 정책이 "더 좋은 스케줄러"라고 말하지 않는다. nice가 무력화되는 것은 기능 상실이며, 목적은 변경→확인 절차를 익히는 것이다.
- 현대 커널에서 시스템 콜을 추가하는 절차(syscall 표 파일, 아키텍처별 등)나 sched_ext를 설명하지 않는다. 그 주제는 VM 미선택으로 제외되었음을 3장의 노트로 끝낸다.
- 게스트 안 컴파일러·이미지 마운트·심벌 밑줄 접두 등 lab 환경 의존 사항은 "확인 필요"로 표시된 그대로 사전에 점검하고, 안 되면 사전 캡처로 대체한다고 수강생에게 말한다.

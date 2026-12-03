#!/usr/bin/env python3
"""20회차 과정의 API↔구현 보강 슬라이드. 회차 생성기의 populate에서 호출한다.

실제 사용자 코드는 lab/userprog/, 다회차 공용 QEMU 실측은 materials/shared/captures/.
원본 코드 인용은 src/ 줄 번호이며, 사용자 libc의 구현을 src/lib/로 대체하지 않는다.
"""

import textwrap

import deckkit as K

GUEST = ("기존 lab/ 커널(추가 수정 없음) · QEMU i386 TCG · 게스트 gcc 1.40 · "
         "-snapshot · 2026-11-19 실측 · 사용자 C는 수업용 추가분")


def paragraph(d, p, x, y, w, h, text, size=16, color=K.PAPER):
    lines = []
    for raw in text.splitlines():
        line = ""
        for word in raw.split(" "):
            candidate = (line + " " + word).strip()
            if line and K.text_width(candidate, size) > w * 0.94:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    d.text(p, x, y, w, h, "\n".join(lines), size, color)


def panel(d, p, caption, body, x=1100, y=4300, w=15800, h=9800, size=14):
    d.shape(p, x, y, w, h, 0x071A24)
    d.text(p, x + 350, y + 300, w - 700, 1000, caption, 11, K.TEAL)
    d.text(p, x + 350, y + 1500, w - 700, h - 1800,
           textwrap.dedent(body).strip(), size, K.PAPER, mono=True)


def sample(d, p, name, start, end, **kw):
    lines = (K.ROOT / "lab/userprog" / name).read_text().splitlines()
    excerpt = textwrap.dedent("\n".join(lines[start - 1:end])).splitlines()
    body = "\n".join(f"{n:2} {line}" for n, line in enumerate(excerpt, start))
    panel(d, p, f"lab/userprog/{name}:{start}-{end}\n수업용 lab 추가 프로그램 · 원본 src 아님",
          body, **kw)


def capture(d, p, name, x=17700, y=4300, w=14900, h=9800):
    d.picture(p, str(K.ROOT / "materials/shared/captures" / name), x, y, w, h)


def stdio(d):
    p = d.slide("printf와 write — 버퍼는 어느 쪽에 있는가", K.S_CMP,
                "사용자 stdio는 게스트 libc · src/init/main.c:151-160의 자체 printf와 구분 · 13회차 버퍼 캐시는 커널 데이터")
    d.flow(p, [("printf(\"A\")", "사용자 libc\n형식 변환"),
               ("stdout 버퍼", "사용자 주소 공간\n아직 시스템 콜 아님"),
               ("fflush(stdout)", "미출력 바이트를\nwrite로 전달"),
               ("write(1, ...)", "int 0x80 → sys_write\nfd의 종류로 분기")],
           y=4400, h=3300, title_size=18)
    d.table(p, 1100, 8500, [6900, 12300, 12300], [
        ["비교 축", "사용자 stdio 버퍼", "커널 버퍼 캐시 (13회차)"],
        ["위치·관리자", "프로세스 주소 공간 · 게스트 libc", "커널 메모리 · fs/buffer.c"],
        ["저장하는 것", "아직 write하지 않은 출력 바이트", "디스크 블록과 dirty/lock 상태"],
        ["비우는 동작", "fflush/exit 등 → write", "sync 등 → 블록 장치 요청"],
    ], row_h=1250, size=15)
    d.banner(p, "fflush 성공은 사용자 버퍼의 전달 완료 — 디스크 영구 저장을 뜻하지 않는다", size=18)

    p = d.slide("실측: printf A, write B — 화면에는 BA", K.S_DEMO, GUEST)
    sample(d, p, "05-stdio.c", 9, 21, size=13)
    capture(d, p, "05-stdio-guest.png")
    d.banner(p, "setbuf로 완전 버퍼링을 명시: A를 보관 → B를 즉시 write → fflush가 A를 전달", size=17)


def fork_stdio(d):
    p = d.slide("fork는 미출력 stdio 버퍼도 복제한다", K.S_STATE, GUEST)
    panel(d, p, "07-stdio-fork.c 핵심 발췌 · 원본 src 아님", """
        setbuf(stdout, buffer);
        printf("pending\\n");
        /* mode f: fflush before fork */
        pid = fork();
        if (pid == 0) {
            /* mode u: _exit(0) */
            exit(0);
        }
        /* parent: waitpid, then return */
    """, h=7500, size=13)
    paragraph(d, p, 1100, 12300, 15800, 2100,
              "기본: 부모·자식이 각각 flush → 두 줄.\n"
              "f: fork 전 fflush → 한 줄. u: 자식 _exit → 한 줄.\n"
              "사용자 버퍼의 논리적 복사와 COW는 양립한다.", 14)
    capture(d, p, "07-fork-stdio-guest.png")
    d.banner(p, "stdio 객체는 각자의 복사본 · fd 1이 가리키는 struct file은 공유 — 15회차와 연결", size=17)


def kernel_buckets(d):
    p = d.slide("커널 malloc: 작은 객체를 페이지에서 나누어 쓴다", K.S_CODE,
                "src/lib/malloc.c:52-87,117-172 · 사용자 malloc/brk(10회차)와 다른 할당기 · 코드 추론")
    d.code_panel(p, "src/lib/malloc.c", 77, 87, 1100, 4300, 15800, 9200, size=13)
    paragraph(d, p, 17700, 4300, 14900, 4200,
              "요청 33B → 가장 작은 적합 크기 64B. get_free_page로 얻은 4KiB 페이지를 "
              "같은 크기의 슬롯 64개로 나눈다. 남은 슬롯은 freeptr 연결 목록으로 관리한다. "
              "이 예의 슬롯당 내부 낭비는 31B다.", 17)
    d.code_panel(p, "src/lib/malloc.c", 168, 172, 17700, 9300, 14900, 4000, size=13)
    d.banner(p, "범위: 16·32·64·128·256·512·1024·2048·4096B — 4096B 초과 요청은 panic", size=17)

    p = d.slide("버킷의 생애 — 객체 카운트와 페이지 카운트", K.S_STATE,
                "src/lib/malloc.c:18-24,154-170,204-229 · src/mm/memory.c:89-99 · 코드 추론")
    d.flow(p, [("빈 버킷 확보", "페이지 1장\nrefcnt=0"),
               ("객체 1개 할당", "freeptr 전진\nrefcnt=1"),
               ("객체 1개 해제", "슬롯을 목록에 복귀\nrefcnt=0"),
               ("페이지 반납", "free_page(page)\n버킷 설명자는 재사용")],
           y=4400, h=3600, title_size=17)
    d.table(p, 1100, 8800, [7600, 11400, 12500], [
        ["장부", "세는 단위", "0이 되면"],
        ["mem_map[]", "물리 페이지의 참조", "물리 페이지 재사용 가능"],
        ["bucket_desc.refcnt", "한 버킷 안의 사용 중 객체", "데이터 페이지를 free_page"],
        ["설명자 전용 페이지", "bucket_desc 여러 개 보관", "이 구현은 페이지를 반납하지 않음"],
    ], row_h=1250, size=15)
    d.banner(p, "단일 CPU여도 할당 목록은 인터럽트와 경쟁한다 — malloc/free_s의 cli/sti를 확인", size=17)


def nonpreemptive(d):
    p = d.slide("비선점 ≠ 인터럽트 금지 ≠ 동기화 불필요", K.S_CMP,
                "src/kernel/sched.c:151-165,332-335 · src/fs/buffer.c:36-42,228-240 · Linux 0.11 단일 CPU")
    d.table(p, 1100, 4400, [7800, 11800, 11900], [
        ["실행 경계", "커널에서 가능한 일", "공유 상태를 읽을 때의 질문"],
        ["타이머 틱", "CPL0이면 타이머가 schedule 안 함", "이 구간은 자발적으로 잠드는가?"],
        ["하드웨어 인터럽트", "IF=1이면 핸들러가 끼어듦", "검사·등록 사이 IRQ가 올 수 있나?"],
        ["sleep_on → schedule", "다른 태스크가 커널을 실행", "깨어난 뒤 조건을 재검사했나?"],
        ["짧은 cli/sti 구간", "현재 CPU의 마스크 가능 IRQ 차단", "잠금·수면과 같은 효과인가?"],
    ], row_h=1500, size=15)
    paragraph(d, p, 1100, 12600, 31500, 1700,
              "비선점은 명시적 전환 지점 사이의 태스크 간 경쟁을 단순하게 한다. "
              "인터럽트와의 경쟁, 잠든 동안 바뀌는 상태는 별도로 보호한다. 13회차에서 실제 타임라인으로 확인한다.")
    d.banner(p, "소스를 읽을 때마다 표시: 이 함수는 잠드는가? IRQ가 이 데이터를 바꾸는가?", size=18)


def sleep_races(d):
    p = d.slide("검사와 잠들기 사이 — 깨우기 유실과 재검사", K.S_STATE,
                "src/fs/buffer.c:36-42,228-240 · 보호를 제거한 왼쪽은 설명용 반례(실측 아님)")
    panel(d, p, "가정: cli 없이 기다리면 — 설명용 반례", """
        task: sees b_lock == 1
        IRQ : b_lock = 0; wake_up(...)
              /* no waiter registered yet */
        task: sleep_on(&bh->b_wait)
              /* completion already passed */
    """, h=5600, size=14)
    d.code_panel(p, "src/fs/buffer.c", 37, 42, 17700, 4300, 14900, 5600, size=13)
    paragraph(d, p, 1100, 10500, 15800, 3800,
              "cli는 조건 검사부터 대기자 등록까지 IRQ가 끼어드는 틈을 닫는다. "
              "sleep_on이 다른 태스크로 전환하면 그 태스크의 EFLAGS가 복원되므로 "
              "CPU 전체가 계속 IRQ 금지 상태로 멈추는 것은 아니다.", 16)
    paragraph(d, p, 17700, 10500, 14900, 3800,
              "깨어남은 조건 충족의 영구 보장이 아니다. getblk는 잠든 동안 b_count나 "
              "블록의 소유자가 바뀌었는지 다시 본다(228-240). 검사·대기 등록의 보호와 "
              "깨어난 뒤 재검사는 서로 다른 문제를 해결한다.", 16)
    d.banner(p, "규칙 두 개: 검사와 대기 등록 사이 틈을 막고, 깨어난 뒤에는 공유 상태를 다시 읽는다", size=17)


def exec_credentials(d):
    p = d.slide("exec의 자격 변화 — 실제 UID와 유효 UID", K.S_STATE,
                "src/fs/exec.c:204-220,335-340 · src/fs/namei.c:47-53 · 코드 추론, setuid 시연 아님")
    d.flow(p, [("호출 전", "uid=사용자 신원\neuid=현재 접근 자격"),
               ("실행 파일 검사", "현재 자격으로 실행 허용 검사\n새 e_uid/e_gid 후보 계산"),
               ("exec 성공", "uid·PID 유지\nsetuid이면 euid=파일 소유자")],
           y=4400, h=3700, title_size=18)
    panel(d, p, "src/fs/exec.c:209-211 · 원문 줄바꿈만 조정", """
        209 i = inode->i_mode;
        210 e_uid = (i & S_ISUID) ?
                inode->i_uid : current->euid;
        211 e_gid = (i & S_ISGID) ?
                inode->i_gid : current->egid;
    """, x=1100, y=8800, w=19700, h=5600, size=14)
    paragraph(d, p, 22000, 8800, 10600, 5600,
              "S_ISUID/S_ISGID는 실행 파일의 모드 비트다. 새 자격을 확정하는 줄은 "
              "exec.c:339-340이다. exec가 실패하면 기존 프로그램과 자격이 유지된다. "
              "파일 접근의 permission은 euid/egid를 사용한다(14·15회차).", 16)
    d.banner(p, "setuid는 새 프로세스 생성이 아니다 — 같은 PID에서 성공한 exec가 접근 자격을 바꾼다", size=17)


def exit_stdio(d):
    p = d.slide("exit와 _exit — 누가 미출력 버퍼를 비우는가", K.S_CMP, GUEST)
    capture(d, p, "11-exit-flush-guest.png", x=1100, y=4400, w=15800, h=9800)
    d.table(p, 17700, 4400, [4200, 10700], [
        ["경로", "처리 주체·정리"],
        ["exit", "게스트 libc: stdio 정리 → _exit"],
        ["_exit", "커널: fd·주소 공간 등 자원 정리"],
        ["close", "커널: 열린 파일 참조 감소"],
    ], row_h=1400, size=14)
    paragraph(d, p, 17700, 10400, 14900, 3800,
              "11-exit-flush.c는 setbuf 뒤 pending을 출력한다. fflush 같은 정리를 하는 exit는 한 줄을 남기고, "
              "u 모드의 _exit는 미출력 버퍼를 버린다. 이미 write한 바이트를 지우는 동작은 아니다. "
              "커널의 fd 정리는 사용자 버퍼 flush와 다르다.", 16)
    d.banner(p, "src/lib/_exit.c:10-13은 시스템 콜 래퍼 — 게스트 libc exit의 구현으로 인용하지 않는다", size=17)

    p = d.slide("fork 뒤 exec 실패 — 자식은 _exit로 끝낸다", K.S_CODE,
                "수업용 사용자 코드 발췌(원본 src 아님) · src/init/main.c:179-184도 execve 실패 뒤 _exit 사용")
    panel(d, p, "fork 성공 뒤 자식 분기 — 오류 처리 패턴", """
        if (pid == 0) {
            execve(path, argv, envp);
            /* success never returns */
            perror("execve");
            _exit(127);
        }
        /* parent: waitpid, retry EINTR */
    """, h=7000, size=14)
    d.code_panel(p, "src/init/main.c", 179, 184, 17700, 4300, 14900, 5500, size=12)
    paragraph(d, p, 17700, 10400, 14900, 3800,
              "exec 성공은 돌아오지 않는다. 실패하면 부모에게서 복제된 사용자 버퍼가 "
              "여전히 자식에 있다. _exit는 그 버퍼를 다시 flush하지 않는다. "
              "127은 예제의 선택값이며 부모는 waitpid로 종료 상태와 자원을 회수한다.", 16)
    d.banner(p, "07의 버퍼 복제 → 10의 exec 실패 → 11의 _exit·waitpid를 하나의 오류 경로로 연결", size=17)


def eintr(d):
    p = d.slide("EINTR 뒤의 선택 — 재시도는 사용자 프로그램의 정책", K.S_CODE,
                "src/kernel/exit.c:184-194 · src/kernel/chr_drv/tty_io.c:284-287 · src/kernel/sched.c:144-149")
    panel(d, p, "계속 기다리려는 부모의 waitpid 루프 · 수업용", """
        do {
            r = waitpid(pid, &status, 0);
        } while (r < 0 && errno == EINTR);

        if (r < 0) {
            perror("waitpid");
            /* handle failure */
        }
        /* status is valid only if r > 0 */
    """, h=8800, size=14)
    paragraph(d, p, 17700, 4400, 14900, 8800,
              "EINTR은 자식을 회수했다는 뜻이 아니다. 계속 기다릴 정책이면 재시도한다. "
              "사용자가 취소를 요청했다면 핸들러가 남긴 상태를 확인하고 별도의 종료·회수 경로로 간다.\n\n"
              "I/O에서도 양수 반환은 처리한 바이트 수이고, -1일 때 errno를 본다. "
              "이미 처리한 구간까지 처음부터 다시 쓰지 않는다.\n\n"
              "0.11의 pause는 예외: sys_pause는 항상 0이다. 모든 대기에 같은 반환 규칙을 적용하지 않는다.", 17)
    d.banner(p, "핸들러 실행과 시스템 콜 완료는 별개 — 15회차에서 진행량과 오류를 함께 처리한다", size=17)


def directory_permissions(d):
    p = d.slide("파일의 권한과 그 이름을 담은 디렉터리의 권한", K.S_CMP,
                "src/fs/namei.c:249-258,366-369,681-698,705-718 · 코드 추론 · root와 sticky 비트의 예외 포함")
    d.table(p, 1100, 4400, [5400, 10000, 16100], [
        ["모드 비트", "일반 파일의 의미", "디렉터리의 의미"],
        ["r", "내용 읽기", "엔트리 목록 읽기"],
        ["w", "내용 쓰기", "이름 추가·삭제에 필요한 권한"],
        ["x", "프로그램 실행", "경로 구성 요소 탐색 (MAY_EXEC)"],
    ], row_h=1400, size=16)
    d.flow(p, [("부모 디렉터리", "탐색·쓰기 허용\nsticky 검사 통과"),
               ("파일 mode=0444", "내용은 읽기 전용\n이름 삭제 허용과 별개"),
               ("unlink", "엔트리 제거·i_nlinks--\n링크 0·마지막 iput이면 회수")],
           y=10800, h=3300, title_size=17)
    d.banner(p, "0.11 mkdir/rmdir/mknod는 suser도 요구한다 — 현대 Unix의 권한표만으로 예측하지 않는다", size=17)


def io_results(d):
    p = d.slide("read/write 반환값 — 진행량, EOF, 오류를 구분", K.S_CMP,
                "src/fs/read_write.c:55-81 · src/fs/file_dev.c:24-45,64-89 · src/kernel/chr_drv/tty_io.c:261-287")
    d.table(p, 1100, 4400, [5300, 12300, 13900], [
        ["반환", "read(fd, buf, 요청량)", "write(fd, buf, 남은량)"],
        ["n > 0", "n바이트 처리 · 다음 read 계속", "n바이트 전진 · 남은 구간 쓰기"],
        ["0", "양수 요청에서 EOF 등 반환 조건 확인", "양수 요청이면 진행 없음 · 무한 반복 금지"],
        ["-1 / EINTR", "정책상 계속할 때 재시도", "같은 미처리 구간부터 재시도"],
        ["-1 / 그 외", "errno 보존·오류 처리", "부분 성공을 기록하고 오류 처리"],
    ], row_h=1450, size=15)
    paragraph(d, p, 1100, 12400, 31500, 1800,
              "짧은 읽기 자체를 EOF 판정으로 쓰지 않는다. 예를 들어 터미널의 한 줄은 요청보다 짧다. "
              "0바이트 요청의 read(…,0)가 0을 돌려주는 것은 EOF 증거가 아니다. "
              "0.11의 pipe는 요청량을 채우거나 쓰는 쪽이 사라질 때까지 기다리는 특례(16회차).", 16)
    d.banner(p, "시스템 콜 한 번 = 전체 작업 한 번이 아니다 — 바이트 수를 누적하고 종료 조건을 구분", size=18)


def copy_loop(d):
    p = d.slide("짧은 쓰기 뒤에는 남은 구간만 — 복사 루프", K.S_CODE, GUEST)
    sample(d, p, "15-copy.c", 22, 34, size=12)
    capture(d, p, "15-copy-guest.png", h=6800)
    paragraph(d, p, 17700, 11300, 14900, 3100,
              "실측: echo의 파이프와 /etc/rc 파일을 모두 복사하고 상태 0. "
              "이 화면은 EINTR·부분 쓰기 발생의 실측은 아니다. "
              "진행량 분기는 코드와 별도 주입 검사로 확인한다. 전체 예제는 15-copy.c.", 15)
    d.banner(p, "불변식: buffer[0..done)는 전달됨 · 다음 write는 buffer+done에서 n-done바이트", size=17)


def fd_permissions(d):
    p = d.slide("누구의 자격으로, 무엇을, 언제 검사하는가", K.S_CMP,
                "src/fs/namei.c:40-54,348-349 · src/fs/open.c:47-73,138-150 · src/kernel/sys.c:230-236 · 0.11 코드 추론")
    d.table(p, 1100, 4400, [6300, 9800, 15400], [
        ["동작", "자격·입력", "검사 시점과 결과"],
        ["open 경로 permission", "euid/egid · 대상 i_mode", "경로 탐색과 open 때 허용 검사"],
        ["access", "실제 uid/gid", "open과 목적 다름 · 원본 그룹 검사 버그"],
        ["파일 생성 + umask", "요청 mode & ~umask", "0666 & ~0022 → 0644"],
        ["chmod 뒤 기존 fd", "이미 열린 struct file", "0.11 일반 파일 read/write는 접근 모드 재검사 안 함"],
        ["exec의 setuid", "파일 소유자 → 새 euid", "성공한 exec가 확정 · uid/PID 유지"],
    ], row_h=1450, size=14)
    d.banner(p, "umask는 새 파일의 권한 비트를 제한한다 — 기존 파일의 권한을 바꾸는 호출은 chmod", size=17)


def pipe_stream(d):
    p = d.slide("파이프는 바이트 스트림 — write 경계는 메시지가 아니다", K.S_STATE,
                "src/fs/pipe.c:13-38,41-69 · 아래 바이트 예는 코드 추론(실측 아님) · 15-copy.c 재사용")
    d.flow(p, [("writer", "write(\"abc\",3)\nwrite(\"DEF\",3)"),
               ("링 버퍼", "a b c D E F\n호출 경계는 저장 안 함"),
               ("reader", "read(...,4) → abcD\n다음 요청은 EF부터")],
           y=4400, h=3500, title_size=18)
    d.table(p, 1100, 8800, [8500, 23000], [
        ["질문", "Linux 0.11의 답"],
        ["read가 요청보다 적게 있으면?", "요청량을 채우거나 쓰는 쪽 참조가 없어질 때까지 기다림"],
        ["EOF는 언제?", "남은 데이터를 소진하고 쓰는 쪽 참조가 모두 사라진 뒤"],
        ["부분 write 뒤에는?", "반환한 수만큼만 전진 · SIGPIPE 기본 처분이면 종료될 수 있음"],
        ["같은 복사 루프를 쓸 수 있나?", "가능 · EOF만 종료, 양수는 계속 · 메시지 구분은 프로그램 몫"],
    ], row_h=1100, size=15)
    d.banner(p, "원자적 쓰기 보장과 메시지 경계 보존은 다른 성질 — PIPE_BUF의 현대 규칙도 구분", size=17)

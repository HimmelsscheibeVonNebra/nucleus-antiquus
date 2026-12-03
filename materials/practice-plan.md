# 27회차 현재 편성 — 부별 커널 프로젝트 실습 7회 추가

2026-11-19 개정. **7개 부·27회차·회당 120분·총 54시간**.
기존 이론·종합 20개(965장)에 각 부 직후의 실습 7개(각 18장)를 추가하여 **PPTX 27개·총 1091장**으로 구성한다. 날짜·요일은 별도 확정한다.
과제·제출물·수강생 발표 없이, 수업 시간 안에서 코드 작성·빌드·실행·검증을 마친다.

## 1. 현재 회차와 PPTX

`T01`~`T20`은 기존 상세 계획·생성기의 안정적인 원천 식별자다. 현재 수업 번호는 첫 열이며 output 파일명·푸터·27칸 로드맵은 이 번호를 사용한다.

| 현재 | 부 | 구분·원천 | 주제 | PPTX |
|---|---|---|---|---|
| 01 | A | T01 | CPU·어셈블리 입문과 부팅부터 셸까지 | [01-overview](../output/01-overview.pptx) |
| 02 | A | T02 | x86 보호 모드와 소스 읽기 도구 | [02-protected-mode](../output/02-protected-mode.pptx) |
| 03 | A | T03 | 부팅과 커널 초기화 | [03-boot-init](../output/03-boot-init.pptx) |
| **04** | **A** | **프로젝트 실습** | **부팅 체크포인트가 있는 커널 만들기** | [04-lab-a-boot](../output/04-lab-a-boot.pptx) |
| 05 | B | T04 | 인터럽트·예외·시스템 콜 | [05-interrupts-syscall](../output/05-interrupts-syscall.pptx) |
| 06 | B | T05 | 시스템 프로그래밍 환경: libc 래퍼와 errno | [06-libc-errno](../output/06-libc-errno.pptx) |
| 07 | B | T06 | 태스크와 스케줄링 | [07-scheduling](../output/07-scheduling.pptx) |
| 08 | B | T07 | fork()와 프로세스 생성 | [08-fork](../output/08-fork.pptx) |
| **09** | **B** | **프로젝트 실습** | **사용자 프로그램이 부르는 새 시스템 콜** | [09-lab-b-syscall](../output/09-lab-b-syscall.pptx) |
| 10 | C | T08 | 주소 변환과 페이지 관리 | [10-paging](../output/10-paging.pptx) |
| 11 | C | T09 | 페이지 폴트와 Copy-on-Write | [11-page-fault-cow](../output/11-page-fault-cow.pptx) |
| **12** | **C** | **프로젝트 실습** | **Copy-on-Write 복사와 재사용 계측** | [12-lab-c-cow](../output/12-lab-c-cow.pptx) |
| 13 | D | T10 | exec()와 프로세스 메모리 배치 | [13-exec](../output/13-exec.pptx) |
| 14 | D | T11 | 종료와 대기 | [14-exit-wait](../output/14-exit-wait.pptx) |
| 15 | D | T12 | 시그널 | [15-signal](../output/15-signal.pptx) |
| **16** | **D** | **프로젝트 실습** | **자식 종료와 waitpid 회수 추적** | [16-lab-d-wait](../output/16-lab-d-wait.pptx) |
| 17 | E | T13 | 버퍼 캐시와 블록 장치 | [17-buffer-cache](../output/17-buffer-cache.pptx) |
| 18 | E | T14 | 파일 시스템: inode와 경로 탐색 | [18-filesystem](../output/18-filesystem.pptx) |
| 19 | E | T15 | 파일 디스크립터의 의미론 | [19-fd](../output/19-fd.pptx) |
| **20** | **E** | **프로젝트 실습** | **dup2(fd,fd) 의미론 고치기** | [20-lab-e-dup2](../output/20-lab-e-dup2.pptx) |
| 21 | F | T16 | 파이프와 리다이렉션 | [21-pipe](../output/21-pipe.pptx) |
| 22 | F | T17 | 터미널 I/O | [22-tty](../output/22-tty.pptx) |
| 23 | F | T18 | 세션·프로세스 그룹·제어 터미널 | [23-session](../output/23-session.pptx) |
| **24** | **F** | **프로젝트 실습** | **O_NOCTTY가 실제로 동작하게 만들기** | [24-lab-f-noctty](../output/24-lab-f-noctty.pptx) |
| 25 | G | T19 | 파이프라인 전체 경로와 현대 커널 비교 | [25-capstone](../output/25-capstone.pptx) |
| 26 | G | T20 | 새 시스템 콜·스케줄러 변경의 안내 실습 | [26-kernel-lab](../output/26-kernel-lab.pptx) |
| **27** | **G** | **프로젝트 실습** | **스케줄러 정책 A/B 실험 프로젝트** | [27-lab-g-budget](../output/27-lab-g-budget.pptx) |

| 부 | 현재 회차 | 시간 | 실습 프로젝트 |
|---|---|---|---|
| A 입문·부팅 | 01–04 | 8시간 | `projects/a-boot` |
| B 실행의 길 | 05–09 | 10시간 | `projects/b-syscall` |
| C 메모리 | 10–12 | 6시간 | `projects/c-cow` |
| D 프로그램의 일생 | 13–16 | 8시간 | `projects/d-wait` |
| E 파일·저장 | 17–20 | 8시간 | `projects/e-dup2` |
| F 파이프·터미널 | 21–24 | 8시간 | `projects/f-noctty` |
| G 종합·실습 | 25–27 | 6시간 | `projects/g-budget` |

## 2. 실행 프로젝트의 공통 계약

구현·명령·환경은 [프로젝트 안내](../projects/README.md), 회차별 과제는 각 프로젝트 README를 따른다.

1. `prepare`: 현재 lab 소스에서 **독립적인** work·baseline·reference를 만든다. 다른 부의 수정에 의존하지 않는다. 기존 work는 덮어쓰지 않는다.
2. 학습자는 work를 편집한다. `changes.json`과 생성된 `reference.patch`는 참고 수정이다.
3. `build`: 사본 안에서 Docker i386 커널 빌드. Image와 GDB 심볼을 함께 만든다.
4. `run`: 호스트 QEMU에서 대화형 실행. B~G는 이미지 사본의 `/lab_b.c`~`/lab_g.c`를 게스트 gcc로 빌드한다.
5. `verify`: Docker QEMU에서 동일 사용자 입력을 기준·참고본에 실행. `verify --work`는 학습자 수정본 완료 검사다.
6. 원본 `src/`, `lab/`과 루트 디스크는 보존한다. 실습 커널은 `build/practices/`, 실제 화면과 보고서는 `materials/practices/`에 있다.

G의 기준본에는 원래 정책을 유지한 관측용 시스템 콜·계산 함수가 있다. 학생은 정책 계수만 바꾸어 A/B 비교한다. C/D 계측은 구간 전체의 관찰이며, 특정 연산 하나의 정확한 비용이나 성능 향상으로 일반화하지 않는다.

## 3. 부별 학습 목표·실행 검증

| 실습 | 수정 파일 | 완료 기준 | 심화 실험 |
|---|---|---|---|
| A | init/main.c | 부팅 메시지와 lab_a_ready=1 | 메모리 크기·체크포인트 위치·IF 상태 |
| B | unistd.h, sys.h, system_call.s, sys.c | raw -1 → pid+7 | 번호·표·상한 불일치의 실패 경로 |
| C | mm/memory.c | 부모1/자식2 유지, copies 증가 | 단독 참조 RW 복구 분기와 측정 구간 축소 |
| D | kernel/exit.c | 종료 상태0700 유지, reap 로그·카운터 증가 | ZOMBIE 유지 시간과 release 시점 |
| E | fs/fcntl.c | 자기 복제·잘못된 oldfd·정상 복제 모두 검사 | f_count/i_count 추적, 에러 경로의 자원 보존 |
| F | fs/open.c | tty0 fd 성공, /dev/tty EPERM | O_NOCTTY 유무와 세션 리더 조건 |
| G | kernel/sched.c 등 시작본 | p=15에서 예산15→30, 이월17→32 | CPU/I/O 작업 시간·공정성의 별도 측정 설계 |

현재 배포 캡처는 7개 모두 실제 커널을 다시 빌드하고 기준·참고본에서 성공한 실행이다. `report.json`의 timestamp는 UTC, 파일명·상태·해시·VGA 문자열이 해당 실행의 근거다. 함수 심볼과 전역 데이터의 종류를 구분하며, 컴파일 성공만으로 동작 성공을 선언하지 않는다.

## 4. 실습 챕터 공통 슬라이드 계획 — 각 18장

| 장 | 제목·유형 | 회차별로 채울 내용 |
|---|---|---|
| 01 | 표지 | 부·현재 회차·핵심 질문·Linux 0.11 |
| 02 | 핵심 질문·오늘의 길 | 120분 실습 순서, 완료 조건 |
| 03 | 27회차 로드맵 | 오늘 실습과 앞뒤 이론 회차 |
| 04 | 커널 전체 구조 | 오늘 고칠 파일·계층과 데이터 흐름 |
| 05 | 오늘 만들 것 | 프로젝트별 세 작업과 완료 기준 |
| 06 | 프로젝트 구조 | work/reference/baseline, 소스·Image·보고서 소유 |
| 07 | 기준 소스 읽기 | 프로젝트 catalog의 src 원본 줄 번호, lab와의 차이 |
| 08 | 수정 계약 비교 | 기존 동작·수정 동작·유지 조건 |
| 09 | 참고 수정 핵심 | before/after 코드. lab 파생 예시임을 명시 |
| 10 | 생성·빌드 | prepare·편집·build·diff와 로그 |
| 11 | 사용자 테스트 | B~G example.c 핵심 발췌, A 부팅·GDB 검사 |
| 12 | 실행·검증 | run/verify/verify --work/--debug |
| 13 | 상태 변화도 | 부팅 상태·호출 프레임·COW·좀비·fd·tty·counter 중 해당 상태 |
| 14 | 기준본 실제 캡처 | 같은 입력의 baseline 화면과 해시·타임스탬프 |
| 15 | 수정본 실제 캡처 | reference 화면·계측·passed 결과 |
| 16 | 확장 실험 | 조건 하나만 변경, 예상→수정→재빌드→비교 |
| 17 | 이해 확인 | 수정 경로·통제 입력·관찰/추론·파일 수명 |
| 18 | 정리·다음 회차 | 구현 파일·검증 결과·다음 학습 연결 |

## 5. 120분 운영안 (7회 공통)

| 장 | 분 | 진행 |
|---|---|---|
| 01–04 | 10 | 목표·로드맵·환경·완료 기준 |
| 05–08 | 15 | 프로젝트 생성, 기준 코드 읽기, 계약 확인 |
| 09–11 | 25 | work의 커널 코드 직접 수정, 사용자 테스트 읽기 |
| 12–13 | 20 | 빌드·QEMU 실행·GDB 관찰, 상태 예측 |
| 14–15 | 15 | 실제 기준/수정 결과 비교, 실패 진단 |
| 16 | 25 | 조건 변경·재빌드·재실행하는 확장 실험 |
| 17–18 | 10 | 이해 확인·정리·다음 회차 |

## 6. 재생성·검사

```bash
python3 scripts/practice.py verify all
/usr/bin/python3 scripts/make_course.py
/usr/bin/python3 scripts/check_course.py
# 특정 현재 회차만 생성
/usr/bin/python3 scripts/make_course.py --only 04 09 12 16 20 24 27
```

전체 재생성 성공 후 이전 20회차 번호의 PPTX는 `build/practices/legacy-decks-20/`에 보관한다. 현재 output에는 순서에 맞는 PPTX 27개를 둔다. 원천 계획 파일명·생성기명·캡처 경로는 안정적인 T 식별자로 보존하고, `course_structure.py`가 현재 번호·명시적 회차 참조·로드맵을 렌더링한다. 코드·파일명·src 줄 번호·슬라이드 장 번호는 회차 변환 대상이 아니다.

03장 로드맵의 앞뒤 연결 문구만 바꾸었다면 `/usr/bin/python3 scripts/refresh_course_maps.py`로 빠르게 갱신할 수 있다. 실제 회차와 부 배치가 바뀌면 전체 재생성을 사용한다.

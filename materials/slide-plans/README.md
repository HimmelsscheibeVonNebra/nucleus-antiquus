# 회차별 상세 슬라이드 제작 계획 — 인덱스

- 현재 편성: [`../practice-plan.md`](../practice-plan.md) — 27회차·54시간, 부별 프로젝트 실습 7개 추가. 원천 설계는 [`../course-plan.md`](../course-plan.md).
- 이 디렉터리의 파일은 course-plan을 **슬라이드 단위로 확장한 제작 직전 계획**이다.
  PPTX 제작(`scripts/make_slides.py` 계열 확장)은 이 계획을 입력으로 한다.
- 산출물은 회차당 **PPTX 하나뿐** (`output/NN-<slug>.pptx`, CLAUDE.md). 다른 발표 형식 없음.
- 현재 보강 사양: [00-additions.md](00-additions.md). stdio·I/O 반환값·동기화·권한·커널 버킷 할당기 16장을 11개 회차에 반영했다. 해당 회차의 세부 목록은 보강 전 번호를 보존하고, 보강 사양이 현재 번호와 120분 운영안을 확정한다.

## 공통 규격 (모든 회차에 적용 — 각 계획 파일은 반복 기술하지 않음)

[`00-common.md`](00-common.md):

1. **Linux 0.11 버전 표시** — 표지 배지(1991) + 전 슬라이드 푸터 `Linux 0.11 커널 강좌 · NN/27` + 코드 캡션 `src/파일:줄`.
2. **표준 앞부분 01–04** — 표지 / 핵심 질문+오늘의 길 / **과정 로드맵 다이어그램(현재 회차 강조)** / **커널 전체 구조 다이어그램(오늘 범위 강조)**. 기존 계획의 "회차 지도" 1장을 이 두 다이어그램으로 대체·확장했다.
3. **상단 미니 지도** — 본문 전 슬라이드에 10단계 진행 띠, 현재 단계 ORANGE 강조.
4. **장수 정책** — 이론·종합 44–50장, 프로젝트 실습은 코딩 시간을 확보하는 18장.
5. 색 팔레트(make_slides.py 동일), 캡처·출처 규칙, 회차별 문서 템플릿.

## 원천 이론·종합 계획 파일 (T01~T20, 현재 회차와 구분)

| 원천 T번호 | 파트 | 제목 | 계획 파일 | 장수 | 비고 |
|---|---|---|---|---|---|
| 01 | A 입문·부팅 | CPU·어셈블리 입문과 부팅부터 셸까지 | [01-overview.md](01-overview.md) | 48 | make_slides.py · check_slides.py |
| 02 | A 입문·부팅 | x86 보호 모드와 소스 읽기 도구 | [02-protected-mode.md](02-protected-mode.md) | 46 |  |
| 03 | A 입문·부팅 | 부팅과 커널 초기화 | [03-boot-init.md](03-boot-init.md) | 47 |  |
| 04 | B 실행의 길 | 인터럽트·예외·시스템 콜 | [04-interrupts-syscall.md](04-interrupts-syscall.md) | 48 |  |
| 05 | B 실행의 길 | 시스템 프로그래밍 환경: libc 래퍼와 errno | [05-libc-errno.md](05-libc-errno.md) | 49 | stdio +2 |
| 06 | B 실행의 길 | 태스크와 스케줄링 | [06-scheduling.md](06-scheduling.md) | 49 | 동기화 +1 |
| 07 | B 실행의 길 | fork()와 프로세스 생성 | [07-fork.md](07-fork.md) | 49 | 버퍼 복제 +1 |
| 08 | C 메모리 | 주소 변환과 페이지 관리 | [08-paging.md](08-paging.md) | 49 | 버킷 할당기 +2 |
| 09 | C 메모리 | 페이지 폴트와 Copy-on-Write | [09-page-fault-cow.md](09-page-fault-cow.md) | 46 | 옛 08 |
| 10 | D 프로그램의 일생 | exec()와 프로세스 메모리 배치 | [10-exec.md](10-exec.md) | 49 | UID·eUID +1 |
| 11 | D 프로그램의 일생 | 종료와 대기 | [11-exit-wait.md](11-exit-wait.md) | 50 | exit/_exit +2 |
| 12 | D 프로그램의 일생 | 시그널 | [12-signal.md](12-signal.md) | 47 | EINTR +1 |
| 13 | E 파일·저장 | 버퍼 캐시와 블록 장치 | [13-buffer-cache.md](13-buffer-cache.md) | 47 | 깨우기 유실 +1 |
| 14 | E 파일·저장 | 파일 시스템: inode와 경로 탐색 | [14-filesystem.md](14-filesystem.md) | 49 | 디렉터리 권한 +1 |
| 15 | E 파일·저장 | 파일 디스크립터의 의미론 | [15-fd.md](15-fd.md) | 50 | I/O·권한 +3 |
| 16 | F 파이프·터미널 | 파이프와 리다이렉션 | [16-pipe.md](16-pipe.md) | 49 | 바이트 스트림 +1 |
| 17 | F 파이프·터미널 | 터미널 I/O | [17-tty.md](17-tty.md) | 49 | 옛 13 |
| 18 | F 파이프·터미널 | 세션·프로세스 그룹·제어 터미널 | [18-session.md](18-session.md) | 47 | 신규 |
| 19 | G 종합·실습 | 종합: 파이프라인 한 줄 `ls / \| cnt`의 전체 경로와 현대 커널 비교 | [19-capstone.md](19-capstone.md) | 49 | 옛 14 확장 |
| 20 | G 종합·실습 | 커널 수정 실습: 새 시스템 콜과 스케줄러 변경 | [20-kernel-lab.md](20-kernel-lab.md) | 48 | 옛 15 |

원천 이론·종합 **965장** + 프로젝트 실습 **126장** = 현재 **1091장**. 위 생성기 파일명의 번호는 원천 T번호로 유지하며, `course_structure.py`가 현재 output 번호와 로드맵에 매핑한다. 전체 생성은 `scripts/make_course.py`, 전체 검사는 `scripts/check_course.py`. 사용자 예제는 `scripts/check_userprog.py`, 프로젝트 실행은 `scripts/practice.py verify all`로 검사한다.

## 부별 프로젝트 실습 계획

공통 18장 명세·120분 운영안과 현재 PPTX 링크는 [practice-plan.md](../practice-plan.md) §1·4·5에 있다. 회차별 목표·수정 파일·상태 변화·검증 기준은 [프로젝트 목록](../../projects/README.md)과 각 프로젝트 README, `projects/catalog.json`을 따른다. 생성기는 `scripts/make_practice_chapters.py`이다.

## 제작 순서 제안

1. 회차 순서대로 `materials/slide-plans/NN-*.md` 확정 (원천: course-plan 해당 절).
2. 회차별 캡처 확보 → `materials/<slug>/captures/` (계획 §5 목록).
3. `scripts/make_slides.py`에 공통 프레임(배지·푸터·미니 지도·로드맵·구조도 도형) 구현 후
   회차별 본문 채움. `scripts/check_slides.py`에 버전 표시·미니 지도 검사 추가.
4. 완성: `output/NN-<slug>.pptx`.

## 메모

- 기존 `output/*.odp`, `output/*.html`은 폐기 대상(CLAUDE.md). 이 계획과 무관하다.
- 소스 줄 번호는 Kernel.org 원본 `src/` 기준. `lab/` 빌드 심볼·줄 차이는 각 계획 §11 확인 목록에서
  제작 시점에 검증한다.

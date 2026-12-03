# F 실습 — O_NOCTTY 구현 (24회차)

## 목표와 수정
`work/fs/open.c`에서 세션 리더가 tty를 얻는 조건에 `!(flag & O_NOCTTY)`를 추가한다. fd 생성과 제어 터미널 획득을 분리한다. 읽기 기준은 `src/fs/open.c:163–175`, 실행 사본에는 기존 중괄호 수정이 있다.

## 실행
`python3 scripts/practice.py prepare f-noctty` → work 편집 → `build f-noctty` → `run f-noctty`. 게스트 `/lab_f.c`는 fork한 자식이 setsid 후 tty0를 O_NOCTTY로 열고 /dev/tty를 다시 연다. `verify f-noctty --work`로 tty0 fd는 성공하고 /dev/tty는 EPERM인지 확인한다. 참고본 비교는 `verify f-noctty`, 패치는 `diff f-noctty`.

## 완료·확장
기준본은 플래그를 무시해 /dev/tty도 열며 `LAB_F=BASELINE`. 수정본은 `LAB_F=PASS`. 현재 커널의 나머지 세션·tty 권한 검사까지 고친 것으로 일반화하지 않는다. O_NOCTTY를 뺀 경우와 비교한다. /dev/tty를 연 뒤 setsid하고 그 fd로 ioctl하는 경로는 이 예제에 포함하지 않는다.

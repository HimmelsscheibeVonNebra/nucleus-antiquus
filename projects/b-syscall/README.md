# B 실습 — 새 시스템 콜 (09회차)

## 목표와 수정
lab 수정본의 기존 시스템 콜 74개 뒤에 `sys_lab_probe(int value)`를 추가한다. 반환은 `current->pid + value`. `include/unistd.h`, `include/linux/sys.h`, `kernel/system_call.s`, `kernel/sys.c` 네 곳을 연결한다. 원본 src의 72개와 실습 lab의 74개를 구분한다.

## 실행
프로젝트 루트에서 `python3 scripts/practice.py prepare b-syscall`, work의 네 파일 편집, `build b-syscall`, `run b-syscall` 순서로 진행한다. 게스트에서 `gcc -o /tmp/practice /lab_b.c` 후 실행한다. 직접 수정 완료 검사는 `verify b-syscall --work`, 참고본 비교는 `verify b-syscall`, 패치는 `diff b-syscall`이다.

## 완료·확장
같은 사용자 프로그램이 기준본에서 raw -1과 `LAB_B=BASELINE`, 수정본에서 pid+7과 `LAB_B=PASS`를 출력해야 한다. 상한을 갱신하지 않았을 때 번호 검사에서 어디로 빠지는지 추적한다. `example.c`는 게스트용이다.

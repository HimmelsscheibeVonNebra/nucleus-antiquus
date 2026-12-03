# D 실습 — 자식 종료와 회수 (16회차)

## 목표와 수정
`work/kernel/exit.c`의 `sys_waitpid` TASK_ZOMBIE 분기에서 `lab_d_reaped`를 증가시키고 pid·종료 상태를 출력한다. `release(*p)` **전에** 필요한 값을 읽는다. 기준 인용 `src/kernel/exit.c:165–193`.

## 실행
`python3 scripts/practice.py prepare d-wait` → work 편집 → `build d-wait` → `run d-wait`. 게스트의 `/lab_d.c`는 자식 `_exit(7)`와 부모의 EINTR 처리 waitpid를 실행한다. `verify d-wait --work`로 상태 0700·커널 회수 로그·카운터 증가를 확인한다. 참고본 비교는 `verify d-wait`, 패치는 `diff d-wait`.

## 완료·확장
기준본도 사용자 종료 상태는 0700이다. 수정본에는 회수 로그와 카운터가 추가된다. 셸과 gcc의 자식 회수도 기록되므로 로그를 pid로 구분한다. 부모 wait를 늦춰 좀비 상태와 회수 시점을 따로 관찰한다.

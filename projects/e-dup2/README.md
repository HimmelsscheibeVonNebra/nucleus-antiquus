# E 실습 — dup2 자기 복제 수정 (20회차)

## 목표와 수정
기준 `sys_dup2`는 newfd를 먼저 닫아 `dup2(fd,fd)`가 fd를 닫는다. `work/fs/fcntl.c`에서 oldfd의 유효성을 먼저 검사하고, oldfd==newfd이면 그대로 반환한다. 다른 fd면 기존 close→dupfd 경로를 쓴다. 읽기 기준 `src/fs/fcntl.c:18–45`.

## 실행
`python3 scripts/practice.py prepare e-dup2` → work 편집 → `build e-dup2` → `run e-dup2`. 게스트에서 `/lab_e.c`를 빌드·실행한다. `verify e-dup2 --work`는 자기 복제 후 쓰기, 잘못된 oldfd가 newfd를 보존하는지, 정상적인 서로 다른 fd 복제를 검사한다. 참고본은 `verify e-dup2`, 패치는 `diff e-dup2`.

## 완료·확장
기준본 `LAB_E=BASELINE`, 수정본 `LAB_E=PASS`. 이 실습은 dup2의 지정한 경로를 고치는 것으로, 나머지 0.11 fd 오류 코드·접근 검사까지 현대 POSIX로 바꾸지는 않는다. f_count와 i_count의 증감을 별도로 설명한다.

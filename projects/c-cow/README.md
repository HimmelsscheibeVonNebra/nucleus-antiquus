# C 실습 — COW 복사·재사용 계측 (12회차)

## 목표와 수정
`work/mm/memory.c`의 `un_wp_page`에서 단독 참조 RW 복구와 새 페이지 복사를 각각 `lab_c_reuses`, `lab_c_copies`로 센다. 읽기 기준 `src/mm/memory.c:221–237`.

## 실행
`python3 scripts/practice.py prepare c-cow` → work 편집 → `build c-cow` → `run c-cow`. 게스트에서 `/lab_c.c`를 gcc로 빌드해 실행한다. `verify c-cow --work`는 부모=1·자식=2·종료 상태 0과 복사 카운터 증가를 함께 확인한다. 참고본 비교는 `verify c-cow`, 패치는 `diff c-cow`.

## 완료·확장
기준본과 수정본의 사용자 값은 같다. 계측 심볼은 수정본에만 있다. 카운터 차이는 셸·libc·프로세스 생성이 포함된 실행 구간이며 특정 변수 한 번의 비용이 아니다. GDB 중단점으로 측정 구간을 좁히고 mem_map==1의 분기를 별도로 관찰한다.

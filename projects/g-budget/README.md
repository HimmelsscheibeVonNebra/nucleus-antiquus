# G 실습 — 스케줄러 정책 A/B 실험 (27회차)

## 시작본과 목표
시작본은 기존 재충전 식을 `lab_g_refill(counter,priority)`로 추출하고, 실제 `schedule()`이 그 함수를 사용하게 한다. 74번 `sys_lab_budget`은 -1이면 현재 priority, 0~100이면 같은 함수의 계산 결과를 돌려준다. 정책은 아직 원래와 같다.

work의 `kernel/sched.c`에서 priority 계수를 2로 바꾼다. 읽기 기준 `src/kernel/sched.c:124–141`. 다른 프로젝트의 수정은 누적하지 않으며 이 시작본만으로 독립 실행할 수 있다.

## 실행
`python3 scripts/practice.py prepare g-budget` → work 편집 → `build g-budget` → `run g-budget`. 게스트에서 `/lab_g.c`를 빌드한다. `verify g-budget --work`는 priority와 counter=0/4의 예산, 잘못된 입력 101의 -EINVAL을 검사한다. 기준/참고 비교는 `verify g-budget`, 정책 변경 패치는 `diff g-budget`.

## 완료·확장
실측 priority=15에서 기준 budget=15·carry=17, 수정 budget=30·carry=32. 조회값은 실제 스케줄러가 사용하는 식의 결과이다. 이것만으로 실행 시간·처리량·공정성이 좋아졌다고 결론짓지 않는다. CPU-bound/I/O-bound 비교와 타이머 관찰을 추가하여 별도 측정한다. 함수 심볼의 기계어를 전역 카운터로 읽지 않는다.

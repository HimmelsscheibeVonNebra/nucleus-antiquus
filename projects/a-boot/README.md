# A 실습 — 부팅 체크포인트 (04회차)

## 목표와 수정
`work/init/main.c`에서 `floppy_init()` 뒤, `sti()` 앞에 `lab_a_ready=1`과 `LAB_A: initialized` 메시지를 추가한다. 읽기 기준은 `src/init/main.c:126–137`, 실행 기준은 현대 도구에 맞춘 lab 파생본이다.

## 수업 진행
1. `python3 scripts/practice.py prepare a-boot`로 시작본 생성.
2. `build/practices/a-boot/work/init/main.c`를 편집하고 `build a-boot` 실행.
3. `run a-boot`로 새 Image를 부팅하고, `run a-boot --debug`에서 ready 상태 관찰.
4. `verify a-boot --work`로 부팅 메시지와 ready=1 확인.

참고본 비교는 `python3 scripts/practice.py verify a-boot`, 패치는 `diff a-boot`이다. 기존 소스를 덮어쓰지 않는다.

## 완료·확장
기준본에는 메시지·심볼이 없고 수정본에는 메시지와 값 1이 있다. 체크포인트를 더 이른 위치로 옮겼을 때 printk에 필요한 초기화가 완료됐는지 설명한다. 실제 기준/수정 화면은 `materials/practices/a-boot/`에 있다.

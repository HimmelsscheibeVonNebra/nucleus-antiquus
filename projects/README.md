# 부별 커널 수정·실행 프로젝트 — 7개 실습 챕터

각 부 직후에 별도 120분 실습을 배치한다. 전체는 **27회차·54시간**이다.

| 회차 | 부 | 프로젝트 | 직접 구현할 수정 |
|---|---|---|---|
| 04 | A | [a-boot](a-boot/README.md) | 부팅 체크포인트와 초기화 완료 상태 |
| 09 | B | [b-syscall](b-syscall/README.md) | 새 시스템 콜 74번과 사용자 호출 |
| 12 | C | [c-cow](c-cow/README.md) | COW의 복사·단독 참조 재사용 카운터 |
| 16 | D | [d-wait](d-wait/README.md) | waitpid의 회수 로그와 카운터 |
| 20 | E | [e-dup2](e-dup2/README.md) | dup2 자기 복제와 잘못된 oldfd 처리 |
| 24 | F | [f-noctty](f-noctty/README.md) | O_NOCTTY를 반영한 제어 터미널 획득 |
| 27 | G | [g-budget](g-budget/README.md) | 스케줄러 재충전 식의 기준/수정 A/B 비교 |

## 실행 환경과 시작

호스트 Python 3·Docker가 필요하다. 자동 검증·캡처는 Docker QEMU와 Python Pillow를 사용한다(Debian/Ubuntu: `sudo apt install python3-pil`).
대화형 창과 GDB 실습에는 호스트의 QEMU도 설치한다([운영체제별 안내](../RUNNING.md)).
커널은 Docker Debian bookworm/GCC 12의 i386 설정으로 빌드하고, 사용자 `example.c`는 **게스트 gcc 1.40**으로 빌드한다. 이 프로그램의 raw `int 0x80` 예제를 호스트 프로그램으로 실행하지 않는다.

프로젝트 루트에서 실행한다. E 실습 예:

```bash
python3 scripts/practice.py list
python3 scripts/practice.py prepare e-dup2
# build/practices/e-dup2/work/fs/fcntl.c를 직접 편집
python3 scripts/practice.py build e-dup2
python3 scripts/practice.py run e-dup2
python3 scripts/practice.py verify e-dup2 --work
```

먼저 작동하는 참고본과 기준본을 비교하려면:

```bash
python3 scripts/practice.py verify e-dup2
python3 scripts/practice.py diff e-dup2
# 일괄 검증
python3 scripts/practice.py verify all
```

`verify`는 기준본과 참고 수정본을 모두 빌드·실행하여 비교한다. `verify --work`는 **학습자가 직접 수정한 work**가 완료 조건을 만족하는지 검사하므로, 수정 전에는 실패하는 것이 정상이다. 참고 패치는 `build/practices/<id>/reference.patch`에서 확인한다. `prepare`를 다시 실행해도 기존 work를 덮어쓰지 않는다.

## 대화형 게스트와 GDB

`run`이 연 게스트에서 B~G는 다음과 같이 실행한다(프로젝트에 맞춰 b~g 선택):

```sh
gcc -o /tmp/practice /lab_e.c
/tmp/practice
```

A는 새 Image의 부팅 메시지와 `lab_a_ready`를 확인한다.

```bash
python3 scripts/practice.py run c-cow --debug
# 별도 터미널
gdb build/practices/c-cow/work/tools/system
```

GDB에서 `target remote 127.0.0.1:1234`, `b un_wp_page`, `c`로 진입한다. 커널이 올라온 뒤 `p lab_c_copies`, `p lab_c_reuses`와 `mem_map`·PTE를 함께 본다. 실행 Image와 심볼 파일은 반드시 같은 work 빌드의 것을 사용한다.

## 프로젝트의 구성과 보존 규칙

- `changes.json`: 시작본 공통 수정(`starter`)과 참고 수정(`solution`). 앵커는 정확히 한 곳이어야 적용된다. G의 시작본은 원래 정책을 유지하면서 조회용 시스템 콜과 공통 계산 함수를 제공한다.
- `example.c`: 같은 입력을 기준·수정 커널에서 실행하는 게스트 프로그램(B~G).
- `build/practices/<id>/work/`: 학습자용 커널 사본. 원본 `lab/`과 `src/`는 수정하지 않는다.
- `reference-<hash>/`, `baseline-<hash>/`: 내용 해시별 참고본·대조군. A~F는 같은 lab 기준 커널을 대조군으로 재사용한다.
- `build/practices/root-examples-<hash>.img`: 원본 루트 이미지 사본의 루트에 `/lab_b.c`~`/lab_g.c`를 넣은 Minix v1 이미지. 원본 디스크를 마운트하거나 수정하지 않는다.
- `materials/practices/<id>/report.json`, `captures/`: 실제 커널 해시·VGA 출력·전역 상태·검사 결과와 기준/수정 캡처.

QEMU는 `-snapshot`이다. 게스트에서 만든 실행 파일은 종료 시 사라지고 호스트의 work 소스·Image·빌드 로그·보고서는 남는다.

## 검증 결과 읽기

`RUN_DONE:0`만으로 완료를 선언하지 않는다. 프로젝트별 `LAB_*=PASS` 또는 기준 동작 마커, A의 ready=1, C의 복사 카운터 증가, D의 회수 카운터 증가를 함께 검사한다. VGA는 화면의 실제 origin을 따라 읽으며, 키 입력은 Enter 전에 에코를 확인한다.

C/D 카운터는 셸·라이브러리 호출을 포함한 **실행 구간 전체**의 계측이다. 함수 심볼은 전역 데이터처럼 읽지 않는다. G의 반환 예산은 실제 schedule이 사용하는 함수의 계산 결과이며, 실행 시간·공정성 향상을 증명하는 벤치마크는 아니다.

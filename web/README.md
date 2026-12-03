# Linux 0.11 웹 실행기 — v86

브라우저에서 [v86](https://github.com/copy/v86)(WebAssembly x86 에뮬레이터)으로 Linux 0.11을 직접 부팅하고,
27회차 각 회차의 핵심 질문 · 오늘의 경로 · 직접 해볼 미션을 곁들여 보는 강의 보조 도구다.
QEMU 실습(`scripts/run.sh`)과 **동일한 이미지**를 쓴다 — 플로피 `lab/Image`, 루트 디스크 `lab/hdc-0.11.img`.

## 실행 방법

저장소 최상위에서 전용 서버를 띄운다(문서 루트가 저장소 루트여야 `../lab/hdc-0.11.img`가 서빙된다).

```bash
python3 scripts/serve_web.py        # 기본 포트 8123
# 브라우저에서 http://127.0.0.1:8123/web/ 접속
```

`scripts/serve_web.py`는 일반 `python3 -m http.server`와 다르게 **`Cache-Control: no-store`와 HTTP Range(206)**를
지원한다(v86 디스크 이미지 로딩이 요구하는 동작). 다른 정적 서버를 쓸 때도 이 두 가지를 지원해야 한다.

페이지에서:

1. **전원 — 부팅 시작** 버튼을 누른다. 첫 실행은 약 64MB(플로피 1.4MB + 루트 디스크 62MB)를 내려받는다.
2. SeaBIOS → bootsect → setup → head.s → main → 셸 순서로 부팅해 `[/usr/root]#` 프롬프트가 뜨면
   상태 표시가 "셸 준비 완료"로 바뀐다.
3. 화면을 클릭해 포커스를 준 뒤 직접 타이핑하거나, 오른쪽 패널의 **미션 버튼**으로 명령을 보낸다.
4. **재시작**·**화면 캡처(PNG)**·**전체화면** 버튼을 쓸 수 있다. 쓰기는 메모리에서만 일어나
   (QEMU `-snapshot`과 동일) 디스크 이미지는 바뀌지 않는다.

## 회차 설명 자료

상단 탭(01~27)을 고르면 `web/sessions.json`에서 그 회차의 설명이 패널에 뜬다.

- **핵심 질문 · 학습 목표** — `materials/slide-plans/`의 회차 계획에서 자동 추출
- **오늘의 경로** — 그 회차가 다루는 커널 코드의 흐름 한 줄
- **지금 화면에서 해보기(미션)** — 루트 이미지 셸에서 동작하는 안전한 기본 명령만 사용
- **읽는 소스** — 슬라이드 덱 `output/NN-*.pptx`와 대응

데이터 갱신은 편성표·계획 파일이 바뀔 때 다시 생성한다:

```bash
python3 scripts/gen_web_sessions.py   # web/sessions.json 재생성 (27세션)
python3 scripts/gen_src_index.py       # web/src-index.json 재생성 (파일 100·심볼 651)
```

## 파일 구성

```text
web/
├── index.html      # 실행기 화면 + 회차 탭 + 설명 패널
├── style.css       # 강의 슬라이드와 같은 네이비 팔레트
├── app.js          # v86 구동·부팅 감시·미션 전송·캡처
├── codeview.js     # 분석 메뉴 + 소스 뷰어(Elixir식 교차 참조: 심볼 정의/사용·검색·줄 앵커)
├── sessions.json   # 생성물 — gen_web_sessions.py 출력 (.gitignore)
├── src-index.json  # 생성물 — gen_src_index.py 출력 (.gitignore)
├── vendor/         # libv86.js · v86.wasm · seabios.bin · vgabios.bin (v86 릴리스)
└── images/
    └── floppy.img  # 생성물 — lab/Image를 1,474,560B(1.44M)로 제로 패딩 (.gitignore)
```

`floppy.img` 재생성(lab/Image를 다시 빌드했을 때):

```bash
python3 - <<'EOF'
from pathlib import Path
src = Path("lab/Image").read_bytes()
Path("web/images/floppy.img").write_bytes(src + b"\0" * (1474560 - len(src)))
EOF
```

## 알려진 한계

- 부팅 순서는 플로피 우선(`boot_order: 0x321`) — `lab/hdc-0.11.img`의 MBR에는 부트 코드가 없어
  하드 디스크 직접 부팅은 불가능하다. QEMU 실습의 `-boot a`와 같은 구성이다.
- GDB 시연, 커널 수정·재빌드, 프로젝트 실습(04·09·12·16·20·24·27회차)은 QEMU 실습 환경(`scripts/run.sh`,
  `scripts/debug.sh`, `scripts/practice.py`)에서 한다. 웹 실행기는 읽기 관찰용이다.
- 세션 27개 중 프로젝트 실습 회차는 "예비 관찰" 미션만 제공한다.
- 코드 뷰어('분석' 메뉴)는 Kernel.org 원본 `src/`를 읽는다. 식별자를 클릭하면 정의·사용 위치로 점프한다(Elixir Bootlin 방식 — 0.11은 Elixir에 없어 자체 인덱스 사용). `#sym=do_timer`·`#src=kernel/fork.c:68` 형태로 직접 연결할 수 있다. 로컬에서는 저장소 루트 서빙(serve_web.py)이 `../src/`를 함께 노출하며, Pages 배포는 워크플로가 `src/`를 사이트에 동봉한다.

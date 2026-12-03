#!/usr/bin/env python3
"""부별 프로젝트 실습 7개, 각 18장·120분. practice.py의 실측을 읽어 PPTX를 만든다."""

import json
import re
import textwrap
from types import SimpleNamespace

import deckkit as K
from slide_additions import panel, paragraph

CATALOG = json.loads((K.ROOT / "projects/catalog.json").read_text())
STATES = {
    "A": [("초기화 전", "lab_a_ready=0"), ("장치 초기화 완료", "ready=1 · printk"), ("사용자 전환", "sti: IF=1\niret: CPL3")],
    "B": [("사용자 호출", "EAX=74 · EBX=7"), ("표의 74번 칸", "상한75 · sys_lab_probe"), ("사용자 복귀", "EAX=pid+7")],
    "C": [("fork 뒤 공유", "RW=0 · ref≥2"), ("쓰기 폴트", "새 페이지 · copies++"), ("분리 완료", "부모1 · 자식2")],
    "D": [("자식 실행", "_exit(7)"), ("ZOMBIE", "exit_code=0x0700"), ("부모 회수", "reaped++ → release")],
    "E": [("fd 열림", "file을 참조"), ("자기 복제", "fd·f_count 유지"), ("쓰기 성공", "동일한 열린 파일")],
    "F": [("setsid 뒤", "tty=-1"), ("O_NOCTTY open", "fd 생성 · tty 불변"), ("/dev/tty open", "EPERM 반환")],
    "G": [("재충전 전", "counter=0 · priority=p"), ("정책 함수", "0/2 + 2*p"), ("재충전 후", "counter=2*p")],
}


def module(project):
    p = next(p for p in CATALOG if p["id"] == project)
    no, part = p["no"], p["part"]
    slug = f"{no}-lab-{project}"
    part_name = next(name for letter, name, _ in K.PARTS if letter == part)
    session = dict(no=no, total=18, slug=slug, practice=True, part_no=part, part=part_name,
                   title=f"{no}. {p['title']}", question=p["question"], done=int(no)-1,
                   today_line="부별 프로젝트 — 커널 수정·빌드·실행·기준/수정 비교",
                   next_lines=[f"오늘 {no}: {p['id']} — 시작본에서 직접 구현한다",
                               "20개 이론·종합 회차 + 부별 실습 7회차 = 27회차 · 54시간",
                               "관찰과 추론을 구분하고 같은 사용자 입력으로 비교한다"],
                   road_note="120분: 목표·준비10 / 소스15 / 구현25 / 빌드·실행20 / 비교15 / 확장25 / 정리10.\n"
                             "실습 프로젝트 projects/ · 실행 사본 build/practices/ · 실제 캡처와 report.json을 사용한다.",
                   STRUCT=dict(teal=["main" if part == "A" else "mm" if part == "C" else "fs" if part in "EF" else "proc", "entry"],
                               today=[(f, "실습 수정 대상") for f in p["files"][:5]],
                               flow="사용자 테스트 → 수정 커널 → 관찰·검증",
                               user=(p["id"] + " · example.c" if part != "A" else "QEMU 부팅 · lab_a_ready")))
    source, first, last = p["sources"][0]
    last = min(last, first + 12)
    checks = dict(captions={7: f"src/{source}:{first}-{last}"},
                  required=[project, "work", "reference", "baseline", "120분", "-snapshot", "report.json"],
                  structure_nodes=["system_call.s", p["files"][0]], capture_slides=[14, 15],
                  capture_dir=f"materials/practices/{project}/captures")

    def populate(d):
        report = json.loads((K.ROOT / "materials/practices" / project / "report.json").read_text())
        if not all(r["passed"] for r in report["results"]):
            raise ValueError("practice captures must come from passing guest runs")
        results = {r["variant"]: r for r in report["results"]}
        edits = json.loads((K.ROOT / "projects" / project / "changes.json").read_text())
        chosen = edits["solution"][-1]

        page = d.slide("오늘 만들 것과 완료 기준", K.S_Q, "과제·제출 없이 수업 시간에 구현·실행·검증한다")
        for i, task in enumerate(p["tasks"]):
            y = 4400 + i * 3000
            d.shape(page, 1100, y, 31500, 2500, K.INK)
            d.text(page, 1500, y + 400, 2200, 750, f"0{i+1}", 24, K.TEAL, True)
            paragraph(d, page, 4100, y + 400, 27800, 1700, task, 19)
        d.banner(page, "완료 = 새 Image로 부팅 + 동일 입력의 전후 비교 + 기대 상태 확인", size=18)

        page = d.slide("실행용 프로젝트의 구조", K.S_MAP, f"projects/{project}/ · src/는 읽기 기준, lab/은 사본의 출발점")
        panel(d, page, "프로젝트와 빌드 사본", f"projects/{project}/\n  README.md\n  changes.json\n  example.c (B-G)\n\nbuild/practices/{project}/\n  work/\n  reference-<hash>/\n  reference.patch\n\nmaterials/practices/{project}/\n  report.json\n  captures/", w=17000, size=13)
        paragraph(d, page, 19000, 4400, 13500, 9400,
                  "work: 학습자가 수정하는 시작본. prepare를 다시 실행해도 덮어쓰지 않는다.\n\n"
                  "reference: 참고 수정을 적용한 내용 해시별 사본.\n\n"
                  "baseline: 같은 빌드 도구로 만든 대조군. G는 관측용 콜이 포함된 시작본이다.\n\n"
                  "원본 디스크는 읽기만 하고 사용자 소스는 Minix 이미지 사본에 넣는다.", 17)

        page = d.slide("기준 소스를 읽고 수정 지점을 고른다", K.S_CODE,
                       "인용은 Kernel.org 원본 src/ · 실제 편집은 build/practices/<id>/work (lab/ 파생본)")
        d.code(page, f"src/{source}", first, last,
               "읽을 파일:\n" + "\n".join(p["files"]) + "\n\n핵심 질문:\n" + p["question"],
               size=12, expl_size=17)

        page = d.slide("수정의 계약 — 바꾸는 것과 유지할 것", K.S_CMP,
                       "0.11 전체를 현대 POSIX로 바꾸는 실습이 아니라 지정한 계약을 구현하는 실습")
        d.table(page, 1100, 4500, [7300, 24200], [
            ["항목", "계약"], ["수정 파일", (p["files"][0] + f" 외 {len(p['files'])-1}개 (프로젝트 README)"
                                           if len(p["files"]) > 3 else " · ".join(p["files"]))],
            ["기준 동작", p["before"]], ["수정 동작", p["after"]],
            ["유지 조건", "같은 사용자 입력 · 같은 디스크 시작 상태 · 다른 커널 Image"],
            ["원본과 사본", "src/와 lab/ 원본은 보존 · work 사본에서 직접 수정"],
        ], row_h=1550, size=14)

        page = d.slide("참고 수정의 핵심 — 직접 구현한 뒤 대조", K.S_CODE,
                       f"{chosen['path']} · lab/ 파생 수정 예시(원본 src 코드 인용 아님) · 전체는 practice.py diff")
        def readable(code):
            code = textwrap.dedent(code).expandtabs(4)
            code = re.sub(r'(printk\("[^\n]*?"),\s*', r'\1,\n    ', code)
            return "\n".join(re.sub(r" (&&|\|\|) ", r" \1\n    ", line)
                             if len(line) > 52 else line for line in code.splitlines())
        panel(d, page, "수정 전", readable(chosen["before"]), h=9800, size=12)
        panel(d, page, "수정 후", readable(chosen["after"]), x=17700, w=14900, h=9800, size=12)
        d.banner(page, "작업 순서: 소스 읽기 → work에 직접 수정 → diff와 비교 → 빌드", size=18)

        page = d.slide("프로젝트 생성과 커널 빌드", K.S_DEMO, "Docker linux/amd64 · GCC 12 · ELF 심볼과 Image를 같은 빌드에서 생성")
        panel(d, page, "호스트 — 프로젝트 루트에서", f"python3 scripts/practice.py prepare {project}\n\n# build/practices/{project}/work 편집\n\npython3 scripts/practice.py build {project}\n\npython3 scripts/practice.py diff {project}", w=21000, size=12)
        paragraph(d, page, 23000, 4500, 9400, 8700,
                  "빌드 중간물과 로그는 build/practices/에 남는다.\n\n"
                  "make clean은 이 커널 사본에만 적용한다.\n\n"
                  "Image: 부팅용.\ntools/system: 같은 빌드의 GDB 심볼.\n\n"
                  "변경한 소스 해시가 같으면 재빌드를 생략한다.", 16)

        page = d.slide("사용자 쪽 테스트 — 같은 입력으로 실행", K.S_CODE,
                       (f"projects/{project}/example.c는 수업용 추가 프로그램 · 게스트 gcc용 · 원본 src 아님"
                        if part != "A" else "A 실습의 실행 테스트는 QEMU 부팅 메시지와 lab_a_ready 상태 확인"))
        example = K.ROOT / "projects" / project / "example.c"
        if example.exists():
            lines = example.read_text().splitlines()
            start = max(0, len(lines)-13)
            body = "\n".join(f"{i+1:2} {line}" for i, line in enumerate(lines) if i >= start)
            panel(d, page, f"projects/{project}/example.c:{start+1}-{len(lines)} · 핵심 발췌", body,
                  w=21000, size=11)
        else:
            panel(d, page, "A 실습: 부팅 자체가 실행 테스트", "# 새 Image로 QEMU 부팅\nLAB_A: initialized mem=...\n\n# GDB로 전역 상태 확인\np lab_a_ready\n# 1", w=21000, size=16)
        paragraph(d, page, 23000, 4400, 9400, 9700,
                  "기준:\n" + p["before"] + "\n\n수정:\n" + p["after"] +
                  "\n\n전체 테스트 코드는 프로젝트 파일에서 읽는다.", 16)

        page = d.slide("부팅·실행·검증 명령", K.S_DEMO, "대화형 run은 호스트 QEMU · verify는 Docker QEMU로 자동 실행")
        panel(d, page, "호스트 명령", f"# 직접 수정본을 대화형으로 실행\npython3 scripts/practice.py run {project}\n\n# 참고 수정과 기준본 자동 비교\npython3 scripts/practice.py verify {project}\n\n# 직접 수정한 work의 완료 검사\npython3 scripts/practice.py verify {project} --work\n\n# 중단점 연결용 정지 부팅\npython3 scripts/practice.py run {project} --debug", w=31500, size=13)

        page = d.slide("상태 변화 — 커널 수정으로 무엇이 달라지는가", K.S_STATE,
                       f"근거 src/{source}:{first}-{last} · 상태도는 코드 추론, 다음 두 장은 실제 실행 화면")
        d.flow(page, STATES[part], y=4600, h=3900, title_size=18)
        d.table(page, 1100, 9500, [6500, 25000], [
            ["전환의 원인", "관찰·유지 조건"], ["수정 코드 실행", p["after"]],
            ["검증할 데이터", "화면 반환값 또는 report.json의 before/after 전역 상태"],
            ["유지 조건", "대조군과 사용자 입력 동일 · 원본 디스크는 -snapshot으로 보존"],
        ], row_h=1200, size=15)

        for variant, title in [("baseline", "기준본 실측"), ("reference", "수정본 실측")]:
            result = results[variant]
            page = d.slide(title, K.S_DEMO,
                           f"QEMU i386 TCG · 16MiB · -snapshot · {result['timestamp']} · lab/ 파생본 · kernel {result['kernel_sha256'][:12]}")
            d.picture(page, str(K.ROOT / "materials/practices" / project / "captures" / f"{variant}.png"),
                      1100, 4300, 19000, 10300)
            summary = p["before"] if variant == "baseline" else p["after"]
            if result["after"]:
                summary += "\n\n전역 상태(실측):\n" + "\n".join(
                    f"{name}: {result['before'].get(name, '?')} → {value}" for name, value in result["after"].items())
            summary += "\n\n보고서: report.json\npassed=true\n\n계측은 실행 구간 전체이며, 단일 연산의 비용이나 공정성의 증명으로 일반화하지 않는다."
            paragraph(d, page, 22000, 4400, 10600, 10000, summary, 16)

        page = d.slide("확장 실험 — 한 가지 조건만 바꾸어 비교", K.S_DEMO,
                       "수업 시간 안에서 직접 수정·실행 · 실패하면 빌드 로그, Image·심볼 해시, 실제 입력을 확인")
        paragraph(d, page, 1600, 4500, 30000, 3300, p["extension"], 24, K.TEAL)
        d.flow(page, [("예측", "바뀔 상태 1개"), ("수정", "조건 1개만 변경"),
                      ("재빌드", "새 Image·심볼"), ("비교", "같은 입력·근거 기록")], y=8800, h=3500)
        d.banner(page, "결과가 다르면 어느 상태와 전환 조건이 달라졌는지 설명한다", size=19)

        page = d.slide("이해 확인 — 구현과 관찰을 연결", K.S_QUIZ, "정답은 코드·실측 보고서를 근거로 강사와 함께 확인")
        for i, text in enumerate(["변경한 파일과 그 코드가 실행되는 경로는?",
                                  "기준본과 수정본에서 동일하게 유지한 입력·환경은?",
                                  "화면과 계측이 직접 증명한 것, 아직 추론인 것은?",
                                  "QEMU 종료 후 남는 소스·Image·보고서와 사라지는 게스트 파일은?"]):
            d.shape(page, 1100, 4400+i*2450, 31500, 2150, K.INK)
            paragraph(d, page, 1500, 4800+i*2450, 30700, 1500, f"Q{i+1}  {text}", 19)

        page = d.slide("프로젝트 정리와 다음 회차", K.S_WRAP, "재실행 경로: prepare → work 수정 → build → run/verify → report.json")
        d.cards(page, [("구현", "\n".join(p["files"])),
                       ("관찰", p["after"]),
                       ("다음", f"{int(no)+1:02d}회차로 연결" if no != "27" else "27회차 완주\n부팅·프로세스·메모리·I/O 통합")],
                y=4700, h=8500)
        d.banner(page, "커널 수정은 실행·대조·검증까지 끝내야 하나의 실습이 된다", size=18)

    return SimpleNamespace(SESSION=session, CHECKS=checks, populate=populate)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=[p["id"] for p in CATALOG] + ["all"])
    args = parser.parse_args()
    for p in CATALOG:
        if args.project in ("all", p["id"]):
            K.run(vars(module(p["id"])))

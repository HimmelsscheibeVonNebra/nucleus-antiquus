"""27회차 편성. 기존 20개 생성기·계획의 식별자는 원천 번호로 유지한다."""

import copy
import re

COURSE_TOTAL = 27
PARTS = [("A", "«입문·부팅»", 4), ("B", "«실행의 길»", 5), ("C", "«메모리»", 3),
         ("D", "«프로그램의 일생»", 4), ("E", "«파일·저장»", 4),
         ("F", "«파이프·터미널»", 4), ("G", "«종합·실습»", 3)]
CORE_SLUGS = ["01-overview", "02-protected-mode", "03-boot-init", "04-interrupts-syscall",
              "05-libc-errno", "06-scheduling", "07-fork", "08-paging", "09-page-fault-cow",
              "10-exec", "11-exit-wait", "12-signal", "13-buffer-cache", "14-filesystem",
              "15-fd", "16-pipe", "17-tty", "18-session", "19-capstone", "20-kernel-lab"]
CORE_TO_COURSE = dict(enumerate([1, 2, 3, 5, 6, 7, 8, 10, 11, 13, 14, 15, 17, 18, 19,
                                21, 22, 23, 25, 26], 1))
PRACTICE_POSITIONS = {4: "a-boot", 9: "b-syscall", 12: "c-cow", 16: "d-wait",
                      20: "e-dup2", 24: "f-noctty", 27: "g-budget"}
CORE_TITLES = ["CPU·어셈블리 입문", "보호 모드·GDB", "부팅·초기화", "인터럽트·시스템 콜",
               "libc·errno", "스케줄링", "fork", "주소 변환·페이지 관리", "페이지 폴트·COW",
               "exec·힙", "종료·대기", "시그널", "버퍼 캐시·블록 장치", "파일 시스템",
               "fd 의미론", "파이프: file_table · inode · sleep_on", "터미널 I/O", "세션·프로세스 그룹",
               "종합: 지도의 좌표와 파이프라인·현대 비교", "커널 수정 안내 실습"]
PRACTICE_TITLES = ["A 프로젝트: 부팅 체크포인트", "B 프로젝트: 새 시스템 콜",
                   "C 프로젝트: COW 계측", "D 프로젝트: waitpid 회수 추적",
                   "E 프로젝트: dup2 수정", "F 프로젝트: O_NOCTTY 구현",
                   "G 프로젝트: 스케줄러 A/B 실험"]


def roadmap_texts(no):
    titles = {CORE_TO_COURSE[i]: name for i, name in enumerate(CORE_TITLES, 1)}
    titles.update(zip(PRACTICE_POSITIONS, PRACTICE_TITLES))
    before = (f"{no-1:02d} → {no:02d}  {titles[no-1]}에서 오늘로" if no > 1 else
              "01 · CPU부터 셸까지 전체 경로로 과정을 시작한다")
    after = (f"{no:02d} → {no+1:02d}  다음: {titles[no+1]}" if no < COURSE_TOTAL else
             "27 · 과정 완료 — 부팅·프로세스·메모리·I/O를 통합한다")
    return titles[no], [before, after, "부별 프로젝트 실습: 04 · 09 · 12 · 16 · 20 · 24 · 27"]


def course_slug(source_slug):
    if source_slug not in CORE_SLUGS:
        return source_slug
    return f"{CORE_TO_COURSE[int(source_slug[:2])]:02d}-{source_slug[3:]}"


def references(text):
    """명시적인 회차·연결 화살표만 변환한다. 장 번호·소스 줄·파일명·코드는 보존한다."""
    for suffix in ("지도", "과정", "전체", "로드맵", "구성"):
        text = text.replace("20회차 " + suffix, "27회차 " + suffix)
    def number(value):
        n = int(value)
        return f"{CORE_TO_COURSE.get(n, n):02d}"
    text = re.sub(r"(?<!\d)(\d{2}(?:[·~–-]\d{2})*)회차",
                  lambda m: re.sub(r"\d{2}", lambda n: number(n[0]), m[1]) + "회차", text)
    text = re.sub(r"(?m)^(\d{2})\s*([→↔⋯])\s*(\d{2})",
                  lambda m: number(m[1]) + " " + m[2] + " " + number(m[3]), text)
    topics = r"fork|exec|COW|CoW|libc|fd\b|tty\b|시그널|파이프|스케줄링|부팅|보호 모드|버퍼 캐시|주소 변환|종료|세션|종합|커널 수정"
    return re.sub(r"(?<![\d/:.-])(\d{2})(?=\s+(?:" + topics + r"))",
                  lambda m: number(m[1]), text)


def session_for_course(raw):
    session = copy.deepcopy(raw)
    if session.get("practice") or session.get("source_slug"):
        return session
    slug = session["slug"]
    if slug not in CORE_SLUGS:
        return session
    session["source_slug"] = slug
    session["source_no"] = session["no"]
    no = CORE_TO_COURSE[int(session["no"])]
    session.update(no=f"{no:02d}", slug=course_slug(slug), done=no - 1)
    session["title"] = re.sub(r"^\d{2}\.", f"{no:02d}.", session["title"])
    for key in ("road_note", "today_line", "question"):
        if key in session:
            session[key] = references(session[key])
    session["next_lines"] = [references(text) for text in session["next_lines"]]
    return session

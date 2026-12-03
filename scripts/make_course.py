#!/usr/bin/env python3
"""현재 27회차 PPTX 생성. --only 04 09는 해당 현재 회차만 생성한다.

기존 make_NN_*.py 이름은 원천 번호로 보존한다. output/은 현재 순서로 생성하며,
전체 생성 성공 후 이전 20회차 번호의 생성본은 build/practices/legacy-decks-20/에 보관한다.
"""

import argparse
import importlib.util
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import deckkit as K
from course_structure import CORE_SLUGS, CORE_TO_COURSE, PRACTICE_POSITIONS, course_slug


def core_module(slug):
    path = K.ROOT / "scripts" / ("make_slides.py" if slug == "01-overview"
                                 else "make_" + slug.replace("-", "_") + ".py")
    spec = importlib.util.spec_from_file_location("course_" + slug.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", type=int, choices=range(1, 28))
    parser.add_argument("--jobs", type=int, default=2, choices=range(1, 5))
    parser.add_argument("--finalize", action="store_true", help="이미 생성한 27개 파일을 확인하고 이전 번호를 보관")
    args = parser.parse_args()
    if args.finalize and args.only:
        parser.error("--finalize and --only cannot be combined")
    selected = set() if args.finalize else set(args.only or range(1, 28))
    from make_practice_chapters import CATALOG
    expected = {course_slug(slug) + ".pptx" for slug in CORE_SLUGS}
    expected |= {f"{p['no']}-lab-{p['id']}.pptx" for p in CATALOG}
    jobs = []
    for source_no, slug in enumerate(CORE_SLUGS, 1):
        if CORE_TO_COURSE[source_no] in selected:
            filename = "make_slides.py" if source_no == 1 else "make_" + slug.replace("-", "_") + ".py"
            jobs.append([sys.executable, str(K.ROOT / "scripts" / filename)])
    for no, project in PRACTICE_POSITIONS.items():
        if no in selected:
            jobs.append([sys.executable, str(K.ROOT / "scripts/make_practice_chapters.py"), project])
    def generate(command):
        subprocess.run(command, check=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(generate, jobs))
    if not args.only or args.finalize:
        for filename in expected:
            assert (K.ROOT / "output" / filename).is_file(), filename
        archive = K.ROOT / "build/practices/legacy-decks-20"
        for slug in CORE_SLUGS:
            old = K.ROOT / "output" / f"{slug}.pptx"
            if old.name not in expected and old.exists():
                archive.mkdir(parents=True, exist_ok=True)
                dest = archive / old.name
                if dest.exists():
                    raise RuntimeError(f"archive already exists: {dest}")
                shutil.move(old, dest)
        print("Created 27 current-session PPTX; previous numbering archived under build/practices/.")


if __name__ == "__main__":
    main()

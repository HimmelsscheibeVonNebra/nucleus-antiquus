#!/usr/bin/env python3
"""현재 27회차 전체와 7개 실습의 실제 실행 보고서·캡처를 검사한다."""

import json
import re
import zipfile
from xml.etree import ElementTree as ET

from check_deck import check_module
from course_structure import CORE_SLUGS, course_slug, roadmap_texts
from make_course import core_module
from make_practice_chapters import CATALOG, module
import check_slides
import deckkit as K


def main():
    check_slides.main()
    expected, total = {"01-overview.pptx"}, 48
    for slug in CORE_SLUGS[1:]:
        mod = core_module(slug)
        check_module(mod)
        expected.add(course_slug(slug) + ".pptx")
        total += mod.SESSION["total"]
    for p in CATALOG:
        mod = module(p["id"])
        check_module(mod)
        expected.add(mod.SESSION["slug"] + ".pptx")
        total += mod.SESSION["total"]
        report = json.loads((K.ROOT / "materials/practices" / p["id"] / "report.json").read_text())
        assert [r["variant"] for r in report["results"]] == ["baseline", "reference"]
        assert all(r["passed"] and len(r["kernel_sha256"]) == 64 for r in report["results"])
    actual = {p.name for p in (K.ROOT / "output").glob("*.pptx")}
    assert actual == expected, ("unexpected/missing current decks", actual ^ expected)
    assert len(expected) == 27 and total == 1091, (len(expected), total)
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
          "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
    for filename in expected:
        with zipfile.ZipFile(K.ROOT / "output" / filename) as archive:
            tree = ET.fromstring(archive.read("ppt/slides/slide3.xml"))
            numbers = ["".join(n.text or "" for n in shape.findall(".//a:t", ns))
                       for shape in tree.findall(".//p:sp", ns)]
            assert sorted(t for t in numbers if re.fullmatch(r"\d{2}", t)) == [f"{n:02d}" for n in range(1, 28)], filename
            title, links = roadmap_texts(int(filename[:2]))
            joined = "\n".join(numbers)
            for text in [title, *links]:
                assert text in joined, (filename, "stale roadmap link", text)
    print("PASS: 27 PPTX / 1091 slides / 27-node roadmaps / 7 verified kernel projects")


if __name__ == "__main__":
    main()

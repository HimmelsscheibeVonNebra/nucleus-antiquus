#!/usr/bin/env python3
"""현재 PPTX의 03장 로드맵 문구만 갱신한다. 본문·코드·장 번호는 보존한다.

배치/회차 자체를 바꾸면 make_course.py로 재생성한다. 연결 문구만 바꾼 경우의
빠른 갱신 도구이며, 새 생성본도 같은 course_structure.roadmap_texts를 사용한다.
"""

import argparse
import socket
import subprocess
import tempfile
import time
from pathlib import Path

import uno
from deckkit import ROOT, prop
from course_structure import PRACTICE_POSITIONS, roadmap_texts


def replace_text(shape, value):
    cursor = shape.getText().createTextCursor()
    cursor.gotoStart(False)
    cursor.goRight(1, True)
    names = ("CharFontName", "CharFontNameAsian", "CharHeight", "CharHeightAsian",
             "CharColor", "CharWeight", "CharWeightAsian")
    style = {name: getattr(cursor, name) for name in names}
    shape.setString(value)
    cursor = shape.getText().createTextCursor()
    cursor.gotoStart(False)
    cursor.gotoEnd(True)
    for name, item in style.items():
        setattr(cursor, name, item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theory-only", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="nucleus-map-refresh-") as profile:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen([
            "libreoffice", "--headless", "--nologo", "--norestore",
            f"-env:UserInstallation={Path(profile).as_uri()}",
            f"--accept=socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext",
        ], stdout=subprocess.DEVNULL)
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(120):
            try:
                ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
                break
            except Exception:
                time.sleep(.25)
        else:
            process.terminate()
            raise RuntimeError("LibreOffice connection timed out")
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        try:
            for path in sorted((ROOT / "output").glob("*.pptx")):
                no = int(path.name[:2])
                if args.theory_only and no in PRACTICE_POSITIONS:
                    continue
                title, lines = roadmap_texts(no)
                title_y, links_y = (6750, 11100) if no <= 16 else (10450, 11900)
                doc = desktop.loadComponentFromURL(path.as_uri(), "_blank", 0, (prop("Hidden", True),))
                try:
                    page = doc.getDrawPages().getByIndex(2)
                    found = set()
                    for i in range(page.getCount()):
                        shape = page.getByIndex(i)
                        if not hasattr(shape, "String") or not shape.String:
                            continue
                        y = shape.getPosition().Y
                        if y == title_y:
                            replace_text(shape, title)
                            found.add("title")
                        elif y == links_y:
                            replace_text(shape, "\n".join(lines))
                            found.add("links")
                        elif shape.String == "▶":
                            replace_text(shape, ">")
                    assert found == {"title", "links"}, (path, found)
                    doc.storeToURL(path.as_uri(), (prop("FilterName", "Impress MS PowerPoint 2007 XML"),
                                                  prop("Overwrite", True)))
                finally:
                    doc.close(True)
                print(f"Updated current-session map: {path.name}", flush=True)
        finally:
            desktop.terminate()
            process.wait(timeout=15)


if __name__ == "__main__":
    main()

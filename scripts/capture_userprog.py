#!/usr/bin/env python3
"""수업용 C 예제를 QEMU 스냅샷의 gcc 1.40으로 빌드·실행·VGA 캡처한다.

실행: /usr/bin/python3 scripts/capture_userprog.py
원본 디스크는 -snapshot으로 보존한다. 여러 회차가 사용하는 실측 화면은
materials/shared/captures/에 보관한다. stdio는 setbuf로 완전 버퍼링을 명시한다.
"""

import argparse
import socket
import time

from qemu_shot import Qemu, ROOT, text_to_keys


def type_text(qemu, text):
    """한 모니터 연결을 재사용하되 키 해제와 게스트 입력 처리 시간을 준다."""
    with socket.create_connection(("127.0.0.1", qemu.mon), timeout=5) as conn:
        conn.settimeout(5)
        data = b""
        while b"(qemu)" not in data:
            data += conn.recv(4096)
        for key in text_to_keys(text):
            conn.sendall(f"sendkey {key} 1\n".encode())
            data = b""
            while b"(qemu)" not in data:
                data += conn.recv(4096)
            time.sleep(0.025)
    time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=["05-stdio", "07-stdio-fork", "11-exit-flush", "15-copy"],
                        help="지정한 사용자 예제만 빌드·캡처")
    args = parser.parse_args()
    qemu = Qemu()
    out = ROOT / "materials/shared/captures"
    try:
        time.sleep(12)
        type_text(qemu, "\n")
        slugs = ((args.only,) if args.only else
                 ("05-stdio", "07-stdio-fork", "11-exit-flush", "15-copy"))
        for slug in slugs:
            source = (ROOT / "lab/userprog" / f"{slug}.c").read_text()
            type_text(qemu, f"cat > /tmp/{slug}.c <<'END'\n{source}END\n")
            type_text(qemu, f"gcc -o /tmp/{slug} /tmp/{slug}.c; echo BUILD=$?\n")
            time.sleep(8)
            qemu.screendump(out / f"{slug}-build.png")
        runs = {
            "05-stdio": ("05-stdio-guest.png", "gcc -v\necho stdio-BA\n/tmp/05-stdio; echo\n"),
            "07-stdio-fork": ("07-fork-stdio-guest.png",
                             "echo fork-double\n/tmp/07-stdio-fork\n"
                             "echo fork-flush\n/tmp/07-stdio-fork f\n"
                             "echo fork-child-_exit\n/tmp/07-stdio-fork u\n"),
            "11-exit-flush": ("11-exit-flush-guest.png",
                              "echo libc-exit\n/tmp/11-exit-flush\n"
                              "echo syscall-_exit\n/tmp/11-exit-flush u\n"
                              "echo after-_exit\n"),
            "15-copy": ("15-copy-guest.png", "echo copy-pipe\necho copy-ok | /tmp/15-copy\n"
                        "echo copy-file\n/tmp/15-copy < /etc/rc\necho copy-status=$?\n"),
        }
        for slug in slugs:
            qemu.monitor("sendkey ctrl-l 1")
            time.sleep(0.3)
            filename, commands = runs[slug]
            type_text(qemu, commands)
            qemu.screendump(out / filename)
        print(f"Captured guest runs in {out}")
    finally:
        qemu.stop()


if __name__ == "__main__":
    main()

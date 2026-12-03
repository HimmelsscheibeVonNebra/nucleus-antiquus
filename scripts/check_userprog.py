#!/usr/bin/env python3
"""새 사용자 예제의 호스트 C89 빌드·동작 검사. 게스트 검증과 구분한다.

게스트 gcc 1.40 실측은 capture_userprog.py의 VGA 화면으로 확인한다.
여기서는 바이너리 복사 경계와 EINTR/부분 쓰기/0 반환을 주입해 진행량을 검사한다.
"""

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(source, target):
    subprocess.run(["gcc", "-std=c89", "-Wall", "-Wextra", "-Werror",
                    str(source), "-o", str(target)], check=True)


def main():
    with tempfile.TemporaryDirectory(prefix="nucleus-userprog-") as temp:
        work = Path(temp)
        for slug in ("05-stdio", "07-stdio-fork", "11-exit-flush", "15-copy"):
            build(ROOT / "lab/userprog" / f"{slug}.c", work / slug)

        def run(slug, *args, data=None):
            return subprocess.run([str(work / slug), *args], input=data,
                                  capture_output=True, check=True, timeout=5).stdout

        assert run("05-stdio") == b"BA"
        assert run("07-stdio-fork") == b"pending\npending\n"
        assert run("07-stdio-fork", "f") == b"pending\n"
        assert run("07-stdio-fork", "u") == b"pending\n"
        assert run("11-exit-flush") == b"pending\n"
        assert run("11-exit-flush", "u") == b""
        for size in (0, 1, 511, 512, 513, 4097):
            data = bytes(n % 256 for n in range(size))
            assert run("15-copy", data=data) == data

        harness = work / "copy_faults.c"
        harness.write_text(r'''
#include <string.h>
#define read fake_read
#define write fake_write
#define main copy_main
#include "SOURCE"
#undef main
static const char input[] = "abcdefghijk";
static char output[sizeof(input)];
static int pos, used, reads, writes, zero;
ssize_t fake_read(int fd, void *buf, size_t count)
{
    size_t n;
    (void)fd;
    if (reads++ == 0) { errno = EINTR; return -1; }
    n = sizeof(input) - 1 - pos;
    if (n > 3) n = 3;
    if (n > count) n = count;
    memcpy(buf, input + pos, n);
    pos += n;
    return n;
}
ssize_t fake_write(int fd, const void *buf, size_t count)
{
    size_t n = count > 2 ? 2 : count;
    (void)fd;
    if (writes++ == 0) { errno = EINTR; return -1; }
    if (zero) return 0;
    memcpy(output + used, buf, n);
    used += n;
    return n;
}
int main(void)
{
    if (copy_main() != 0 || used != 11 || memcmp(input, output, 11))
        return 1;
    pos = used = reads = writes = 0;
    zero = 1;
    return copy_main() == 1 ? 0 : 2;
}
'''.replace("SOURCE", str(ROOT / "lab/userprog/15-copy.c")))
        build(harness, work / "copy_faults")
        subprocess.run([str(work / "copy_faults")], check=True, timeout=5,
                       capture_output=True)
        print("PASS: host C89 — stdio/fork/exit; binary copy boundaries; "
              "injected EINTR, short reads/writes, zero write")


if __name__ == "__main__":
    main()

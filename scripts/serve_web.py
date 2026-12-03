#!/usr/bin/env python3
"""웹 실행기 전용 로컬 서버 — 저장소 루트를 문서 루트로 정적 서빙.

  python3 scripts/serve_web.py [포트]      # 기본 8123 → http://127.0.0.1:8123/web/

web/ 페이지가 ../lab/hdc-0.11.img 를 상대 URL로 읽으므로 저장소 루트에서 서빙한다.
일반 python -m http.server 와 다른 점:
  · Cache-Control: no-store  — v86 디스크 이미지가 오래된 캐시로 섞이지 않게 한다
  · HTTP Range(206) 지원     — v86 비동기 이미지 로딩이 요구하는 슬라이스 조회
"""

import os
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)$")


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def translate_path(self, path):
        path = unquote(path.split("?", 1)[0].split("#", 1)[0])
        rel = os.path.normpath(path).lstrip("/\\")
        return os.path.join(ROOT, rel)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def send_head(self):
        rng = self.headers.get("Range")
        if not rng:
            return super().send_head()
        m = RANGE_RE.match(rng.strip())
        if not m or not os.path.isfile(self.translate_path(self.path)):
            self.send_error(416, "Requested Range Not Satisfiable")
            return None
        path = self.translate_path(self.path)
        size = os.path.getsize(path)
        start = int(m.group(1) or 0)
        end = int(m.group(2) or size - 1)
        end = min(end, size - 1)
        if start > end:
            self.send_error(416, "Requested Range Not Satisfiable")
            return None
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        return _Slice(f, end - start + 1)


class _Slice:
    """Range 응답용 최소 파일 래퍼 — copyfileobj 호환."""

    def __init__(self, f, length):
        self.f, self.length = f, length

    def read(self, n=65536):
        return self.f.read(min(n, max(0, self.length)))

    def close(self):
        self.f.close()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
    os.chdir(ROOT)                      # 디렉터리 인덱싱·기본 경로 기준
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"http://127.0.0.1:{port}/web/  (문서 루트: {ROOT})")
    server.serve_forever()


if __name__ == "__main__":
    main()

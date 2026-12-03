#!/usr/bin/env python3
"""부별 실습 프로젝트 prepare/build/diff/run/verify. 예: practice.py verify e-dup2.

work는 학습자 수정본, reference는 내용 해시별 참고 수정본, baseline은 대조군이다.
src/와 기존 lab/은 읽기만 하며 모든 커널 재빌드는 build/practices/ 사본에서 한다.
"""

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from capture_userprog import type_text
from minix_image import stage_image
from qemu_shot import Qemu, ROOT

BUILD = ROOT / "build/practices"
CATALOG = json.loads((ROOT / "projects/catalog.json").read_text())
PROJECTS = {p["id"]: p for p in CATALOG}
CFLAGS = "CFLAGS=-g -m32 -fno-pie -fno-builtin -fno-stack-protector -fomit-frame-pointer -fcommon -I/work/include"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_files(tree):
    for path in sorted(tree.rglob("*")):
        rel = path.relative_to(tree)
        if any(part in ("bochs", "gdb", "userprog", "__pycache__") for part in rel.parts):
            continue
        if path.is_file() and (path.suffix in (".c", ".h", ".s", ".S")
                               or path.name in ("Makefile", "Makefile.header", "build.sh")):
            if rel.as_posix() != "kernel/chr_drv/keyboard.s":
                yield rel, path


def source_hash(tree):
    h = hashlib.sha256()
    for rel, path in source_files(tree):
        h.update(rel.as_posix().encode() + b"\0" + path.read_bytes())
    return h.hexdigest()


def changes(project):
    return json.loads((ROOT / "projects" / project / "changes.json").read_text())


def transformed(edits):
    files = {}
    for edit in edits:
        rel = Path(edit["path"])
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError("patch path must be relative to the kernel copy")
        text = files.get(rel, (ROOT / "lab" / rel).read_text())
        if text.count(edit["before"]) != 1:
            raise ValueError(f"{rel}: patch anchor must occur exactly once: {edit['before']!r}")
        files[rel] = text.replace(edit["before"], edit["after"], 1)
    return files


def copy_kernel(target, edits):
    if target.exists():
        return
    files = transformed(edits)  # validate every anchor before creating the tree
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + ".preparing")
    if temp.exists():
        raise RuntimeError(f"interrupted preparation remains at {temp}")
    shutil.copytree(ROOT / "lab", temp, ignore=shutil.ignore_patterns(
        "*.o", "*.a", "Image", "System.map", "hdc-0.11.img", "system", "bochs", "gdb",
        "userprog", "keyboard.s", ".gdb_history"))
    for rel, text in files.items():
        (temp / rel).write_text(text)
    temp.rename(target)


def prepare(project):
    spec = changes(project)
    base = source_hash(ROOT / "lab")
    tag = digest((base + json.dumps(spec, sort_keys=True)).encode())[:12]
    home = BUILD / project
    paths = {"work": home / "work", "reference": home / f"reference-{tag}"}
    paths["baseline"] = (home / f"baseline-{tag}" if spec["starter"]
                         else BUILD / "_baseline" / f"kernel-{base[:12]}")
    copy_kernel(paths["work"], spec["starter"])
    copy_kernel(paths["baseline"], spec["starter"])
    copy_kernel(paths["reference"], spec["starter"] + spec["solution"])
    patch = []
    for rel, after in transformed(spec["starter"] + spec["solution"]).items():
        before = transformed(spec["starter"]).get(rel, (ROOT / "lab" / rel).read_text())
        patch.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                          f"a/{rel}", f"b/{rel}"))
    (home / "reference.patch").write_text("".join(patch))
    return paths


def build(kernel):
    fingerprint = source_hash(kernel)
    stamp = kernel / ".built-source"
    if (all((kernel / name).is_file() for name in ("Image", "System.map", "tools/system"))
            and stamp.exists() and stamp.read_text() == fingerprint):
        return
    if subprocess.run(["docker", "image", "inspect", "linux-011-builder"],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        subprocess.run(["docker", "build", "--platform", "linux/amd64", "-t",
                        "linux-011-builder", str(ROOT)], check=True)
    log = kernel.parent / f"{kernel.name}-build.log"
    with log.open("w") as output:
        for command in (["make", "clean"], ["make", "-j2", CFLAGS]):
            result = subprocess.run(["docker", "run", "--rm", "--platform", "linux/amd64",
                                     "--user", f"{os.getuid() if hasattr(os, 'getuid') else 1000}:"
                                               f"{os.getgid() if hasattr(os, 'getgid') else 1000}",
                                     "-v", f"{kernel}:/work", "-w", "/work",
                                     "linux-011-builder", *command], stdout=output, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(f"kernel build failed; see {log}")
    stamp.write_text(fingerprint)
    print(f"Built {kernel.relative_to(ROOT)} (log: {log.relative_to(ROOT)})", flush=True)


def root_image():
    sources = {f"lab_{p['part'].lower()}.c": (ROOT / "projects" / p["id"] / "example.c").read_bytes()
               for p in CATALOG if (ROOT / "projects" / p["id"] / "example.c").exists()}
    original = ROOT / "lab/hdc-0.11.img"
    image_hash = digest(original.read_bytes())
    tag = digest(image_hash.encode() + b"".join(k.encode() + v for k, v in sources.items()))[:12]
    target = BUILD / f"root-examples-{tag}.img"
    if not target.exists():
        stage_image(original, target, sources)
    return target, image_hash


def vga(qemu):
    address = 0xb8000
    if hasattr(qemu, "kernel_dir"):
        origin = globals_at(qemu, qemu.kernel_dir, ["origin"]).get("origin", address)
        if 0xb8000 <= origin < 0xc0000:
            address = origin
    output = qemu.monitor(f"xp /4000bx 0x{address:x}")
    data = []
    for line in output.splitlines():
        if re.match(r"^(?:0x)?[0-9a-f]+:", line):
            data.extend(int(n, 16) for n in re.findall(r"0x([0-9a-f]{2})\b", line.split(":", 1)[1]))
    chars = bytes(data[::2]).decode("cp437", "replace").replace("\x00", " ")
    return "\n".join(chars[i:i+80].rstrip() for i in range(0, len(chars), 80))


def wait_text(qemu, needle, timeout=60):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        text = vga(qemu)
        if needle in text:
            return text
        if needle in ("COMPILE_OK:0", "RUN_DONE:0") and re.search(
                re.escape(needle.split(":")[0]) + r":[1-9][0-9]*", text):
            raise RuntimeError(f"guest command failed:\n{text}")
        time.sleep(.3)
    raise RuntimeError(f"guest did not produce {needle!r}; last VGA:\n{text}")


def send_command(qemu, command):
    """Enter 전에 게스트 에코를 확인하여 키 입력 누락·중복을 실행 오류와 구분한다."""
    if len(command) + len("[/usr/root]# ") >= 80:
        raise ValueError("automated command must fit on one VGA row")
    for _ in range(3):
        qemu.monitor("sendkey ctrl-u 1")
        time.sleep(.2)
        type_text(qemu, command)
        text = vga(qemu)
        if text.rstrip().endswith("[/usr/root]# " + command):
            type_text(qemu, "\n")
            return
    raise RuntimeError(f"keyboard input did not echo exactly:\n{text}")


def globals_at(qemu, kernel, names):
    symbols = {parts[2]: (int(parts[0], 16), parts[1]) for line in (kernel / "System.map").read_text().splitlines()
               if len(parts := line.split()) == 3}
    values = {}
    for name in names:
        if name in symbols and symbols[name][1].lower() in ("b", "d", "c", "r"):
            response = qemu.monitor(f"xp /1wx 0x{symbols[name][0]:x}")
            match = re.search(r"(?:0x)?[0-9a-f]+:\s*(0x[0-9a-f]+)", response)
            if not match:
                raise RuntimeError(f"cannot read {name}: {response}")
            values[name] = int(match[1], 16)
    return values


def verify_one(project, variant, kernel, image, image_hash):
    spec = PROJECTS[project]
    build(kernel)
    capdir = ROOT / "materials/practices" / project / "captures"
    capdir.mkdir(parents=True, exist_ok=True)
    qemu = Qemu(kernel=kernel / "Image", root_image=image)
    qemu.kernel_dir = kernel
    try:
        time.sleep(6)
        boot = wait_text(qemu, "[/usr/root]#")
        compiled = ""
        before = globals_at(qemu, kernel, spec["symbols"])
        if project == "a-boot":
            text = boot
            assert ("LAB_A: initialized" in text) == (variant != "baseline"), text
            if variant != "baseline":
                assert before.get("lab_a_ready") == 1, before
        else:
            letter = spec["part"]
            send_command(qemu, f"gcc -o /tmp/practice /lab_{letter.lower()}.c; echo COMPILE_OK:$?")
            compiled = wait_text(qemu, "COMPILE_OK:0")
            qemu.monitor("sendkey ctrl-l 1")
            time.sleep(.3)
            before = globals_at(qemu, kernel, spec["symbols"])
            send_command(qemu, "/tmp/practice; echo RUN_DONE:$?")
            text = wait_text(qemu, "RUN_DONE:0")
            expected = "BASELINE" if variant == "baseline" and letter in "BEFG" else "PASS"
            assert f"LAB_{letter}={expected}" in text, text
        after = globals_at(qemu, kernel, spec["symbols"])
        if variant != "baseline" and project == "c-cow":
            assert after["lab_c_copies"] > before["lab_c_copies"], (before, after)
        if variant != "baseline" and project == "d-wait":
            assert after["lab_d_reaped"] > before["lab_d_reaped"], (before, after)
            assert "LAB_D: reap" in text, text
        qemu.screendump(capdir / f"{variant}.png")
        return dict(variant=variant, kernel=str(kernel.relative_to(ROOT)),
                    kernel_sha256=digest((kernel / "Image").read_bytes()),
                    base_disk_sha256=image_hash, source_sha256=source_hash(kernel),
                    staged_disk_sha256=digest(image.read_bytes()),
                    guest_source_sha256=(digest((ROOT / "projects" / project / "example.c").read_bytes())
                                         if project != "a-boot" else None),
                    timestamp=datetime.now(timezone.utc).isoformat(),
                    environment="QEMU i386 TCG, 16MiB, -snapshot, guest gcc 1.40, modified lab/ copy",
                    boot=boot, compile=compiled, vga=text, before=before, after=after, passed=True)
    finally:
        qemu.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "prepare", "build", "diff", "run", "verify"])
    parser.add_argument("project", nargs="?", choices=[*PROJECTS, "all"])
    parser.add_argument("--variant", choices=["work", "baseline", "reference"], default="work")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--work", action="store_true", help="verify the student's work instead of the reference")
    args = parser.parse_args()
    if args.action == "list":
        for p in CATALOG:
            print(f"{p['no']}  {p['id']:12}  {p['title']}")
        return
    if not args.project or (args.action == "run" and args.project == "all"):
        parser.error("choose one project (or all for non-interactive actions)")
    image = image_hash = None
    if args.action in ("run", "verify"):
        image, image_hash = root_image()
    for project in PROJECTS if args.project == "all" else [args.project]:
        paths = prepare(project)
        if args.action == "prepare":
            print(f"Editable starter: {paths['work']}\nReference patch: {BUILD / project / 'reference.patch'}")
        elif args.action == "diff":
            print((BUILD / project / "reference.patch").read_text())
        elif args.action == "build":
            build(paths[args.variant])
        elif args.action == "run":
            if not shutil.which("qemu-system-i386"):
                raise RuntimeError("interactive run needs host QEMU; use 'verify' for Docker headless runs (see RUNNING.md)")
            kernel = paths[args.variant]
            build(kernel)
            cmd = ["qemu-system-i386", "-accel", "tcg", "-m", "16M", "-boot", "a",
                   "-drive", f"file={kernel / 'Image'},format=raw,if=floppy",
                   "-drive", f"file={image},format=raw,if=ide", "-nic", "none", "-snapshot"]
            if args.debug:
                cmd += ["-S", "-gdb", "tcp:127.0.0.1:1234"]
                print(f"GDB symbols: {kernel / 'tools/system'}", flush=True)
            subprocess.run(cmd, check=True)
        elif args.action == "verify":
            variants = ["work"] if args.work else ["baseline", "reference"]
            results = [verify_one(project, v, paths[v], image, image_hash) for v in variants]
            report = ROOT / "materials/practices" / project / ("work-report.json" if args.work else "report.json")
            report.write_text(json.dumps(dict(project=project, results=results), ensure_ascii=False, indent=2) + "\n")
            print(f"PASS {project}: {', '.join(variants)} (report: {report.relative_to(ROOT)})", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, AssertionError, OSError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)

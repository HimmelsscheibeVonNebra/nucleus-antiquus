"""Minix v1 사본에 작은 실습 소스를 넣는다. 원본 이미지는 읽기만 한다.

지원 범위: 0x137f, 1KiB zone, 14자 이름, 루트 디렉터리와 새 파일의 직접 블록.
범위 밖 형식은 거부한다. mount/root 권한 없이 수업용 이미지 사본을 준비한다.
"""

import struct
import time
from pathlib import Path


class MinixImage:
    INODE = struct.Struct("<HHIIBB9H")

    def __init__(self, data):
        self.data = bytearray(data)
        self.base = 0
        if self.data[510:512] == b"\x55\xaa":
            for i in range(4):
                offset = 446 + 16 * i
                if self.data[offset + 4] == 0x81:
                    self.base = struct.unpack_from("<I", self.data, offset + 8)[0] * 512
                    break
        fields = struct.unpack_from("<6HIH", self.data, self.base + 1024)
        self.ninodes, self.nzones, self.imaps, self.zmaps, self.first, log, _, magic = fields
        if magic != 0x137f or log != 0:
            raise ValueError(f"unsupported Minix format: magic={magic:x}, log_zone={log}")
        self.inodes = self.base + (2 + self.imaps + self.zmaps) * 1024
        if self.INODE.size != 32 or self.first * 1024 + self.base >= len(self.data):
            raise ValueError("invalid inode/zone layout")

    def inode(self, number):
        return list(self.INODE.unpack_from(self.data, self.inodes + (number - 1) * 32))

    def put_inode(self, number, fields):
        self.INODE.pack_into(self.data, self.inodes + (number - 1) * 32, *fields)

    def allocate(self, start_block, bit_limit):
        start = self.base + start_block * 1024
        for bit in range(1, bit_limit + 1):
            where, mask = start + bit // 8, 1 << (bit % 8)
            if not self.data[where] & mask:
                self.data[where] |= mask
                return bit
        raise ValueError("Minix bitmap is full")

    def zone(self):
        bit = self.allocate(2 + self.imaps, self.nzones - self.first)
        zone = bit + self.first - 1
        at = self.base + zone * 1024
        self.data[at:at + 1024] = bytes(1024)
        return zone

    def entries(self):
        root = self.inode(1)
        if root[2] > 7 * 1024:
            raise ValueError("root directory needs indirect blocks")
        for offset in range(0, root[2], 16):
            zone = root[6 + offset // 1024]
            at = self.base + zone * 1024 + offset % 1024
            number = struct.unpack_from("<H", self.data, at)[0]
            name = bytes(self.data[at + 2:at + 16]).split(b"\0")[0].decode("ascii")
            yield offset, at, number, name

    def read_root(self, name):
        for _, _, number, found in self.entries():
            if number and found == name:
                inode = self.inode(number)
                if inode[2] > 7 * 1024:
                    raise ValueError("file needs indirect blocks")
                return b"".join(bytes(self.data[self.base + z * 1024:self.base + (z + 1) * 1024])
                                for z in inode[6:13] if z)[:inode[2]]
        raise KeyError(name)

    def add_root(self, name, content):
        encoded = name.encode("ascii")
        if not 0 < len(encoded) <= 14 or "/" in name or len(content) > 7 * 1024:
            raise ValueError("source needs <=14-char root name and <=7 direct blocks")
        slots = list(self.entries())
        if any(n and found == name for _, _, n, found in slots):
            raise ValueError(f"root name already exists: {name}")
        root = self.inode(1)
        free = next(((offset, at) for offset, at, n, _ in slots if not n), None)
        if free is None:
            offset = root[2]
            index = offset // 1024
            if index >= 7:
                raise ValueError("root directory has no direct slot")
            if not root[6 + index]:
                root[6 + index] = self.zone()
            at = self.base + root[6 + index] * 1024 + offset % 1024
            root[2] += 16
        else:
            _, at = free
        number = self.allocate(2, self.ninodes)
        zones = []
        for offset in range(0, len(content), 1024):
            zone = self.zone()
            zones.append(zone)
            begin = self.base + zone * 1024
            block = content[offset:offset + 1024]
            self.data[begin:begin + len(block)] = block
        now = int(time.time())
        fields = [0o100644, 0, len(content), now, 0, 1] + zones + [0] * (9 - len(zones))
        self.put_inode(number, fields)
        struct.pack_into("<H14s", self.data, at, number, encoded.ljust(14, b"\0"))
        root[3] = now
        self.put_inode(1, root)
        assert self.read_root(name) == content


def stage_image(original, target, sources):
    original, target = Path(original).resolve(), Path(target).resolve()
    if original == target:
        raise ValueError("target must be an image copy")
    image = MinixImage(original.read_bytes())
    for name, content in sources.items():
        image.add_root(name, content)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".tmp")
    temp.write_bytes(image.data)
    check = MinixImage(temp.read_bytes())
    for name, content in sources.items():
        assert check.read_root(name) == content
    temp.replace(target)

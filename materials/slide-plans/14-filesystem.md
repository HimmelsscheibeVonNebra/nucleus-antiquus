# 14회차 상세 슬라이드 제작 계획 — 파일 시스템: inode와 경로 탐색

- 기준: materials/course-plan.md `# 14. 파일 시스템: inode와 경로 탐색` 절 · 공통 규격: materials/slide-plans/00-common.md
- 산출물: output/14-filesystem.pptx (PPTX 하나뿐 — CLAUDE.md) · 생성 `scripts/make_14_filesystem.py` · 검사 `scripts/check_deck.py`
- 장수: 원천 41장 → 상세 설계 48장 → **현재 49장** (파일·디렉터리 권한 +1)
- 현재 보강: [00-additions.md](00-additions.md) §1–3의 14회차. 아래 세부 목록·그림은 보강 전 번호이며 현재 번호와 120분 운영안은 보강 사양을 따른다.
- 로드맵 위치: 파트 E «파일·저장» · 14/20

## 1. 회차 개요

**핵심 질문** (원문 그대로, 슬라이드 01·02·44)

"/etc/rc"라는 문자열이 어떻게 디스크 블록이 되는가?

**학습 목표** (원천 계승)

1. MINIX 1.0 파일 시스템의 디스크 배치(부트 블록, 슈퍼 블록, inode 비트맵, 존 비트맵, inode 표, 데이터 존)와 그 메모리 상대(`super_block`, `m_inode`)를 그리고, inode 번호 n에서 inode 블록 번호를 산식으로 구할 수 있다.
2. `namei("/etc/rc")`가 `get_dir` → `find_entry` → `iget` → `read_inode` → `bread`를 반복하며 루트 inode 1번에서 시작해 `rc`의 inode 번호를 얻는 과정을 한 단계씩 추적하고, 각 단계의 `i_count` 증감 쌍을 말할 수 있다.
3. `bmap()`이 파일 내 블록 번호를 `i_zone[0..6]`(직접), `i_zone[7]`(단일 간접), `i_zone[8]`(이중 간접)으로 디스크 블록 번호로 바꾸는 규칙과 상한(7+512+512²)을 설명하고, `file_read`/`file_write`가 그 결과를 `bread`에 넘기는 지점을 짚을 수 있다.
4. `mkdir`/`link`/`unlink`/`rmdir`가 디렉터리 엔트리(`de->inode`)와 링크 수(`i_nlinks`)를 어떻게 바꾸는지 소스로 비교하고, 링크 수와 참조 수(`i_count`)가 모두 0이 될 때에만 `truncate`+`free_inode`가 일어나는 이유를 설명할 수 있다.

**읽을 소스 범위** (원천 표 계승, `src/`에서 줄 번호 재확인 2026-11-18)

| 파일 | 줄 | 내용 |
|---|---|---|
| `include/linux/fs.h` | 36–46, 55–56 | `NAME_LEN` 14, `ROOT_INO` 1, `SUPER_MAGIC` 0x137F, `NR_INODE` 32, `NR_SUPER` 8 · `INODES_PER_BLOCK`, `DIR_ENTRIES_PER_BLOCK` |
| `include/linux/fs.h` | 83–91, 93–114 | `d_inode`(32B, `i_time`) · `m_inode`(앞 32B 동일, `i_mtime`) |
| `include/linux/fs.h` | 124–164 | `super_block`, `d_super_block`, `dir_entry`(16B), 세 표 선언 |
| `include/unistd.h` | 65, 68–70, 74, 78, 98–100 | open 5, creat 8, link 9, unlink 10, mknod 14, stat 18, rename 38, mkdir 39, rmdir 40 |
| `fs/super.c` | 100–165, 242–281 | `read_super`, `mount_root` (`kernel/blk_drv/hd.c:157`에서 호출) |
| `fs/inode.c` | 72–148, 150–192, 194–226, 244–292, 294–338 | `_bmap`/`bmap`/`create_block`, `iput`, `get_empty_inode`, `iget`, `read_inode`/`write_inode` |
| `fs/namei.c` | 21–54, 63–78, 91–153, 165–220, 228–330 | `ACC_MODE`·`NO_TRUNCATE`·`MAY_*`·`permission`, `match`, `find_entry`, `add_entry`, `get_dir`, `dir_namei`, `namei` |
| `fs/namei.c` | 337–391, 412–461, 463–538, 543–585, 587–661, 663–719, 721–778 | `open_namei` 이름 쪽, `sys_mknod`, `sys_mkdir`, `empty_dir`, `sys_rmdir`, `sys_unlink`, `sys_link` |
| `kernel/sys.c` | 41–44 | `sys_rename` → `-ENOSYS` |
| `fs/truncate.c` | 11–64 | `free_ind`, `free_dind`, `truncate` |
| `fs/file_dev.c` | 17–46, 48–90 | `file_read`, `file_write` |
| `fs/bitmap.c` | 47–73, 75–105, 107–134, 136–168 | `free_block`, `new_block`, `free_inode`, `new_inode` |
| `init/main.c` | 179–183 · `fs/exec.c` 199 · `fs/stat.c` 40 · `fs/open.c` 187–190 | 오늘의 경로 예, `namei` 호출처, `sys_creat` |

**상태 변화도·비교 범위** (원천 계승)

- 상태도 1 (18장): 경로 탐색 커서 (현재 디렉터리 inode, 남은 문자열, 빌린 참조).
- 상태도 2 (22장): `m_inode` 슬롯 — 비어 있음 / 읽는 중 / 상주 / 공유 / 반납 중 (+ 더러움 배지). 열린 파일 공유는 점선 "15회차".
- 상태도 3 (37장): (`i_nlinks`, `i_count`) — (1,0) → (1,1) → (2,1) → (1,1) → (0,1) → 회수. (0,0)에는 머무를 수 없음.
- 비교 1 (26장): `_bmap`의 block 인자 구간 전부(<0, 0..6, 7..518, 519..262662, ≥262663).
- 비교 2 (39장): 엔트리를 추가·삭제하는 시스템 콜 전부 + `sys_rename` 스텁.
- 비교 3 (16장): `find_entry`의 `..` 처리 세 경우 전부(`namei.c:112–126`).
- 혼합 금지: inode 슬롯 상태와 링크 수 상태는 별도 슬라이드. fd·`file_table`·open 플래그는 15회차.

## 2. 보강 전 상세 슬라이드 목록 (현재 번호는 보강 사양 §1)

공통 프레임: 푸터 `Linux 0.11 커널 강좌 · 14/20 · 14-filesystem` + `MM / 48`, 05장부터 10단계 미니 지도, 코드 캡션은 `src/<파일>:<시작>-<끝>`.

| 번호 | 제목 | 유형 | 내용 상세 | 근거 소스 (src/) | 시각자료·캡처 |
|---|---|---|---|---|---|
| 01 | 14. 파일 시스템: inode와 경로 탐색 | 표지 | 대제목·핵심 질문·`Linux 0.11`/`1991` 배지·`14/20 · 파트 E «파일·저장»` | — | 표지 프레임 |
| 02 | 핵심 질문과 오늘의 길 | 질문 | 핵심 질문 + 10단계 전부(오늘 모든 단계 있음) + 경계 문장(디스크 쪽만, fd는 15회차) | — | 10단계 띠 |
| 03 | 과정 로드맵 — 오늘의 위치 | 로드맵 | 01–13 완료, 14 오늘, 연결 문구 2줄(§3) | — | 로드맵 |
| 04 | 커널 전체 구조 — 오늘의 범위 | 구조 | fs/ TEAL, 오늘 파일 5개, 흐름 `"/etc/rc" → namei → iget → bmap → bread` | — | 구조도 |
| 05 | 사용자 쪽 출발점: 이름을 다루는 시스템 콜 | 코드 | 수업용 `names.c`(mkdir·creat·write·link·unlink·stat), 호출 → 번호 → 도착 함수 표, `rename` 38 | `include/unistd.h:98-100`, 68–70, 78 · `fs/open.c:187-190` · `fs/stat.c:40` | 코드 패널 + 표 |
| 06 | 디스크 위의 배치 (MINIX 1.0 형식) | 배경 | 블록 0 부트 · 1 슈퍼 · imap · zmap · inode 표 · 데이터 존, `read_super` block=2, `read_inode` 산식 | `fs/super.c:132-136, 141-151` · `fs/inode.c:303-304` · `fs.h:36-56` | 디스크 배치 그림 |
| 07 | 구조체: 디스크 형식 | 코드 | `d_inode` 32B(`i_time`), `d_super_block`, `dir_entry` 16B, 32B 검사 | `include/linux/fs.h:83-91, 146-155, 157-160` · `super.c:248-249` | 코드 패널 3 |
| 08 | 구조체: 메모리 형식 | 코드 | `m_inode` 앞 32B 동일 + 메모리 필드, `super_block` 메모리부(`s_imap/s_zmap`, `s_isup/s_imount`) | `include/linux/fs.h:93-105, 106-114, 133-138` · `inode.c:307-309` | 코드 패널 3 + 구획 상자 |
| 09 | 오늘의 두 표와 15회차의 표 | 배경 | `filp[fd]`·`file_table[]` 회색 "15회차", `inode_table[32]`·`super_block[8]`·디스크 TEAL, 경계 문장 | `include/linux/fs.h:162-164` · `inode.c:15` · `super.c:27` | 표 연결 그림 |
| 10 | 부팅 때 만들어진 초기 상태 | 코드 | `mount_root`: `read_super`, `iget(ROOT_DEV,1)`, `i_count += 3`, `pwd=root=mi`, free 개수 출력 | `fs/super.c:256-268`, 242–281 · `hd.c:157` | 코드 + `build/boot.png`(기존 기록) |
| 11 | 코드: read_super | 코드 | `bread(dev,1)` → magic 검사 → block=2부터 비트맵 bread·보관, 0번 비트 예약 | `fs/super.c:124-136, 141-152`, 161–162 | 코드 2 + 버퍼 보관 그림 |
| 12 | 호출 순서도: namei("/etc/rc") | 배경 | namei → dir_namei → get_dir → [find_entry→bread, iget→read_inode→bread]×n → find_entry("rc") → iget, 같은 길을 쓰는 호출처 | `fs/namei.c:228-330` · `exec.c:199` · `stat.c:40` | 세로 호출 순서도 |
| 13 | 코드: get_dir 시작점 | 코드 | root/pwd 검사, `/` 판정, `i_count++`(248), `get_fs_byte` | `fs/namei.c:237-248` | 코드 + fs 세그먼트 그림 |
| 14 | 코드: get_dir 반복 | 코드 | 디렉터리·`MAY_EXEC` 검사 → 이름 길이 → 끝이면 반환(257–258) → find_entry → brelse·iput → iget | `fs/namei.c:249-258, 259-269` | 코드 2 + 빌림/돌려줌 쌍 |
| 15 | 코드: find_entry와 match | 코드 | 14자 잘림, entries=i_size/16, 블록 스캔·bmap 다음 블록, match(빈 칸 건너뜀, `fs repe cmpsb`), 버퍼 잡은 채 반환 | `fs/namei.c:133-149, 67-77`, 104–107, 127–130 | 코드 2 |
| 16 | 비교: find_entry의 '..' 처리 (세 경우 전부) | 비교 | 일반 / 프로세스 root(namelen=1) / 마운트된 FS 루트(`s_imount` 교체) | `fs/namei.c:112-126` | 코드 + 비교표 |
| 17 | 코드: dir_namei와 namei | 코드 | basename·namelen 분리, `/usr/` 특례, find_entry → iget, atime·dirt, 호출처 | `fs/namei.c:278-294, 313-329` | 코드 2 |
| 18 | 상태 변화도: 경로 탐색 커서 "/etc/rc" | 상태도 | (root#1,"etc/rc") → (etc#k,"rc") → (etc#k, basename) → (rc#m); 전환 원인·변경 데이터(i_count, brelse)·유지 조건 | `fs/namei.c:248, 257-267, 315-327` | 상태도 1 |
| 19 | 코드: iget | 코드 | get_empty_inode 먼저(250), 선형 탐색, `i_count++`(262), i_mount → ROOT_INO, read_inode | `fs/inode.c:250-262, 263-280` | 코드 2 + 32칸 띠 |
| 20 | 코드: read_inode와 write_inode | 코드 | lock·산식·bread·32B 복사 / 반대 방향 + `b_dirt=1` | `fs/inode.c:300-312, 327-335` | 코드 2 + 산식 상자 |
| 21 | 코드: iput | 코드 | pipe·dev 0·블록 장치 특례, `i_count>1` 감소만, `i_nlinks==0` 회수, `i_dirt` write 후 repeat | `fs/inode.c:176-192`, 150–175 | 코드 + 결정 트리 |
| 22 | 상태 변화도: m_inode 슬롯 | 상태도 | 비어 있음 → 읽는 중 → 상주 ↔ 공유 → 반납 중 → 비어 있음, 더러움 배지, 15회차 점선 | `fs/inode.c:150-338` · `namei.c:248, 326-327, 713` | 상태도 2 + 전환표 |
| 23 | 시연 A 계획: namei("/etc/rc") | 시연 | `b open_namei`, `b find_entry`, `b iget`, `namei.c:145`, `x/s` 함정 | `fs/namei.c:91-410` | GDB 계획 패널 |
| 24 | 시연 A 캡처 | 캡처 | find_entry 2회(k, m), 결과 inode i_zone[0]=z — 캡처 미확보 시 "예상 출력 — 실측 아님" 3패널 | — | 01–03 캡처 자리 |
| 25 | 코드: bmap — 직접·단일 간접·이중 간접 | 코드 | block<7 직접, 단일 간접, 상한, create_block | `fs/inode.c:77-88, 90-107`, 109–148 | 코드 2 |
| 26 | 비교: bmap 블록 번호 구간 (block 인자 전부) | 비교 | 5행: panic / 직접 0회 / 간접 1회 / 이중 2회 / panic, create=1 할당 | `fs/inode.c:72-138` | 비교표 |
| 27 | 그림: 파일 1개의 블록 지도 | 배경 | i_zone[9] → 직접 7·간접 512·이중 512², 262,663블록, s_max_size, u16 한계 | `fs/inode.c:72-138` · `fs.h:83-91, 153` | 블록 지도 그림 |
| 28 | 코드: new_block·new_inode와 그 반대 | 코드 | zmap 첫 0비트 → 블록 번호, getblk+clear_block, new_inode(i_count=1, i_nlinks=1), free_block/free_inode | `fs/bitmap.c:83-93, 100-104, 159-165`, 47–73, 107–134 | 코드 3 + 비트맵 띠 |
| 29 | 코드: file_read와 file_write — 블록을 고르는 줄 | 코드 | `bmap(f_pos/1024)` → bread / 구멍 / `create_block` → `b_dirt=1`(71), f_pos는 15회차 | `fs/file_dev.c:24-33, 64-78`, 39–42 | 코드 2 |
| 30 | 시연 B 계획: file_read → bmap → bread | 시연 | `b file_read` → `b bmap`/`b bread`, finish 반환값 = block | `fs/file_dev.c:17-46` · `inode.c:140-143` | GDB 계획 패널 |
| 31 | 시연 B 캡처: bmap과 bread의 블록 번호 일치 | 캡처 | f_pos=0, bmap=z, bread block=z — 미확보 시 예상 출력 | — | 04 캡처 자리 |
| 32 | 코드: open_namei의 이름 쪽 — 파일 만들기 | 코드 | find_entry 실패 + O_CREAT → MAY_WRITE → new_inode → add_entry → de->inode(385); 엔트리 있음 쪽은 15회차 | `fs/namei.c:360-377, 378-391`, 346–359 | 코드 2 |
| 33 | 코드: add_entry | 코드 | 빈 칸 재사용, create_block(192)로 확장, i_size 확장(201–206), 이름 기록, 161–163 주석 | `fs/namei.c:186-200, 201-214` | 코드 2 |
| 34 | 코드: sys_mkdir | 코드 | suser, new_inode, i_size=32, new_block, '.'·'..', i_nlinks=2, 부모 i_nlinks++; mknod 비교 | `fs/namei.c:511-521, 522-537`, 471–497, 444–445 | 코드 2 |
| 35 | 코드: sys_link | 코드 | namei(old), 디렉터리 거부, -EXDEV, add_entry, de->inode, i_nlinks++ | `fs/namei.c:729-735, 746-750, 763-777` | 코드 3 |
| 36 | 코드: sys_unlink | 코드 | find_entry → iget, sticky, 디렉터리 거부, de->inode=0, i_nlinks--, iput | `fs/namei.c:681-698, 705-718` | 코드 2 |
| 37 | 상태 변화도: 링크 수와 참조 수 | 상태도 | (1,0)→(1,1)→(2,1)→(1,1)→(0,1)→회수, 전환표, (0,0) 불가 | `fs/namei.c:44-46, 710-716, 769-773` · `inode.c:176-183` | 상태도 3 + 전환표 |
| 38 | 코드: sys_rmdir와 empty_dir | 코드 | suser·sticky·i_count>1·'.'·ENOTDIR·ENOTEMPTY → de->inode=0, i_nlinks=0, 부모-- | `fs/namei.c:642-659, 624-635`, 543–585, 595–623 | 코드 2 |
| 39 | 비교: 디렉터리 엔트리를 바꾸는 시스템 콜 (전부 + rename) | 비교 | 7행 × suser·부모 쓰기 검사·엔트리 변화·대상/부모 i_nlinks·오류 | `fs/namei.c:337-778` · `kernel/sys.c:41-44` | 비교표 |
| 40 | 코드: truncate | 코드 | 직접 7·free_ind·free_dind, i_size=0, 호출처 2곳, 시스템 콜 없음 | `fs/truncate.c:47-64`, 11–45 | 코드 + 3단 상자 |
| 41 | 시연 C 계획: ln / rm과 i_nlinks | 시연 | `echo hi > /tmp/a`, `b sys_link`/`sys_unlink`, 773·710·716, `ls -i` | `fs/namei.c:663-778` | GDB 계획 패널 |
| 42 | 시연 C 캡처: 엔트리와 링크 수 | 캡처 | link: {n,"b"}, i_nlinks 2 / unlink: {n,"a"}→0, i_nlinks 1 / 게스트 `ls -i` — 미확보 시 예상 출력 | — | 05·06 캡처 자리 |
| 43 | 관찰 vs 추론 | 시연 | 시연이 보여 주는 것 / 코드에서 추론한 것(지연 회수, 마운트 '..', rename) 2열 | — | 2열 정리 |
| 44 | 질문의 답: "/etc/rc" → 디스크 블록 | 정답 | 8단계 체인(문자열 → root → 디렉터리 블록 → etc inode → … → bread(z)) + 지우면 바뀌는 것은 엔트리뿐 | 오늘 전체 | 체인 그림 |
| 45 | 현대 커널과의 차이 (짧게) | 정리 | inode 캐시·dcache·가변 엔트리·extent·rename(2)·mkdir 권한 — 19회차에서 다시 | — | 비교표 |
| 46 | 흔한 오해 | 정리 | inode 번호=블록 번호 / 디렉터리 특별 / open이 내용 읽음 / unlink가 지움 | `inode.c:303-309` · `read_write.c:72` · `namei.c:710-716` · `inode.c:180-183` | 4칸 |
| 47 | 이해 확인 (정답 포함) | 확인 | §6 4문항 | §6 | 4칸 |
| 48 | 정리와 다음 회차 | 정리 | 함수 체인 · 이름을 바꾸는 여섯 함수와 두 카운트 · 15회차 예고 | — | 카드 3 |

## 3. 앞부분 다이어그램 회차별 명세

### 슬라이드 03 로드맵 — 오늘 위치

- 파트 E «파일·저장»(13·14·15) 중 가운데. 완료 TEAL 01–13, 오늘 ORANGE 14, 이후 MUTED 15–20.
- 오늘 한 줄 문구: `"/etc/rc" → inode → 블록 번호 · 이름을 만들고 지우는 mkdir·link·unlink·rmdir`
- 13→14 연결 문구: "13회차 bread(dev, block)의 block — 그 번호를 namei·iget·bmap이 계산한다"
- 14→15 연결 문구: "오늘 회색으로 둔 filp[fd] → file_table[] — fork 뒤 두 프로세스의 read 위치는 왜 서로 영향을 주는가?"
- 보조 문구: 10 exec의 `namei`, 11 do_exit의 `iput`이 오늘 본문.

### 슬라이드 04 커널 구조도 — 오늘 범위

- 하이라이트: fs/ 상자 TEAL + 오늘 파일 행 `fs/namei.c`, `fs/inode.c`, `fs/super.c`, `fs/bitmap.c`, `fs/file_dev.c`.
- 흐름(ORANGE): `"/etc/rc" → namei·get_dir·find_entry → iget·read_inode → bmap → bread(13회차)`, 위쪽 화살표 `↑ inode·블록 번호`.
- 사용자 공간 문구: `sh · cat /etc/rc · ln · rm · mkdir`. 누적 강조(13회차 buffer.c·blk_drv)는 deckkit 골격이 옅은 TEAL을 지원하지 않아 문구로만 언급.

## 4. 다이어그램·시각 자료 제작 목록

| 슬라이드 | 자료 이름 | 형식 | 내용 명세 | 재사용(이전 회차) |
|---|---|---|---|---|
| 06 | 디스크 배치 | 도형 세로 띠 | 7구획 + 산식 상자 3 | 옛 12회차 05장 |
| 09 | 두 표와 15회차의 표 | 상자 연결 | filp·file_table 회색 + "15회차" 배지, inode_table·디스크 TEAL, super_block | 옛 12회차 08장 축소 |
| 11 | 비트맵 버퍼 보관 | 상자 연결 | super_block → 버퍼 0..3 | 옛 12회차 10장 |
| 12 | namei 호출 순서도 | 세로 순서도 | 6단, 반복 구간 ORANGE, 13회차 bread 상자 | 옛 12회차 11장(sys_open 제거) |
| 14 | 참조 쌍 | 상자 4 | 빌림 → bread → 돌려줌 → 다시 빌림 | 옛 12회차 13장 |
| 16 | '..' 세 경우 | 비교표 | 경우·조건·결과 | 신규 |
| 18 | 경로 탐색 커서 | 상태도 | 노드 4, 전환 3, 변경 데이터·유지 조건 | 옛 12회차 16장 |
| 19 | inode_table 32칸 | 띠 | 적중·i_mount·빈 칸 | 옛 12회차 17장 |
| 22 | m_inode 슬롯 | 상태도 | 상태 5 + 더러움 배지 + 전환표 + 15회차 점선 | 옛 12회차 20장(sys_open·fork 제거) |
| 26 | bmap 구간 | 비교표 | 5행 × 구간·bread 횟수·할당·줄 | 신규(옛 22장 문구) |
| 27 | 블록 지도 | 도형 | i_zone[9] → 직접·간접·이중 간접 | 옛 12회차 22장 |
| 28 | 존 비트맵 띠 | 도형 | 첫 0비트 j | 옛 12회차 23장 |
| 37 | 링크 수 × 참조 수 | 상태도 | 노드 6 + 전환표 5행 | 신규 |
| 39 | 엔트리 변경 시스템 콜 | 비교표 | 7행 × 7열 | 신규 |
| 40 | truncate 3단 | 상자 | 직접·간접·이중 간접 해제 | 신규 |
| 44 | 답 체인 | 2열 8단 | 문자열 → bread(z) | 옛 12회차 39장 |

## 5. 캡처 목록 (강사 시연)

공통: `lab/`에서 `make debug`, GDB `target remote :1234`, `tools/system` 심볼. lab 심볼은 `_` 접두 없음. `b namei.c:145`처럼 줄 번호 중단점은 lab 소스에서 `list`로 확인. 현재 `materials/14-filesystem/captures/`가 비어 있어 24·31·42장은 "예상 출력 — 실측 아님" 패널(값 k=6, m=15, z=165, n=412는 예시)이다. 10장은 `build/boot.png`를 "기존 기록"으로 사용.

| 시연 | 캡처 파일(materials/14-filesystem/captures/) | 명령·중단점 | 관찰 대상 | 대체 자료 |
|---|---|---|---|---|
| A | 01-find-entry-etc.png | `b open_namei`, `b find_entry`, `b namei.c:145`; 게스트 `cat /etc/rc` | `(*dir)->i_num`=1, `namelen`=3, `*de`={k,"etc"} | 예상 출력 패널 |
| A | 02-find-entry-rc.png | 같은 세션 `c` | `(*dir)->i_num`=k, `namelen`=2, `*de`={m,"rc"}, `iget` dev·nr | 예상 출력 패널 |
| A | 03-open-namei-inode.png | `finish` 후 `p *inode` | i_num=m, i_mode, i_size, i_zone[0]=z | 예상 출력 패널 |
| B | 04-bmap-bread-block.png | `b file_read` → `b bmap`, `b bread` | f_pos=0, bmap 반환 z, bread block=z | 예상 출력 패널 · 13회차 로그 공유 가능 |
| C | 05-link-unlink-gdb.png | `b sys_link`, `b sys_unlink`, `namei.c:773/710/716` | i_nlinks 1→2→1, `*de` {n,"b"}, {n,"a"}→inode 0 | 예상 출력 패널 · `names.c` |
| C | 06-ls-i-guest.png | 게스트 `ln`, `rm`, `ls -i /tmp` | 두 이름 같은 번호 → 하나 | 예상 출력 패널 |
| — | build/boot.png (기존 기록, 10장) | 부팅 화면 | "46081/60000 free blocks", "19232/20000 free inodes" | — |

## 6. 이해 확인 질문과 정답 (슬라이드 47)

1. **Q.** inode 번호 n의 디스크 inode가 들어 있는 블록 번호는? **A.** `2 + s_imap_blocks + s_zmap_blocks + (n-1)/32`, 블록 안 위치 `(n-1)%32` (`inode.c:303-309`). (20장)
2. **Q.** `get_dir("/etc/rc")`가 반환하는 inode는? "rc"는 누가 처리하는가? **A.** etc 디렉터리 inode(`namei.c:257-258`). "rc"는 `dir_namei`가 basename으로 잘라(287–292) `namei`/`open_namei`의 `find_entry`가 처리(315, 360). (14·17장)
3. **Q.** P가 `/tmp/a`(링크 1)를 열어 둔 채 다른 셸이 `rm /tmp/a`를 했다. 데이터 블록은 언제 해제되는가? **A.** P가 마지막으로 닫을 때. unlink는 `de->inode=0`, `i_nlinks--`, `iput`(710–716) — 그때 `i_count>1`이라 감소만(176–178). 마지막 iput에서 truncate+free_inode(180–183). (37장)
4. **Q.** `mkdir("/tmp/d", 0755)` 직후 d의 `i_nlinks`·`i_size`, /tmp의 `i_nlinks`는? 일반 사용자라면? **A.** d: 2(517), 32(494). /tmp: +1(532). 일반 사용자는 `-EPERM`(471–472). (34장)

## 7. 처음 등장하는 용어 (용어 | 정의 | 첫 등장 슬라이드)

| 용어 | 정의 | 첫 등장 |
|---|---|---|
| 슈퍼 블록 | 파일 시스템 전체 정보(inode 수, 존 수, 비트맵 크기, 첫 데이터 존, magic). 디스크 블록 1 | 06 |
| inode | 파일 하나의 메타데이터와 블록 지도, 이름은 없음. `d_inode`/`m_inode` | 06 |
| 존(zone) | MINIX 용어로 데이터 블록. `s_log_zone_size=0`이라 존 = 블록 | 06 |
| 비트맵(imap/zmap) | inode·존 사용 여부 비트. `s_imap[]/s_zmap[]` 버퍼에 상주 | 06 |
| 디렉터리 엔트리 | 16B = inode 번호 2B + 이름 14B, `inode==0`이면 빈 칸 | 07 |
| 경로 탐색(`namei`) | 문자열을 구성 요소로 잘라 디렉터리를 차례로 읽어 inode를 얻는 일 | 12 |
| 마운트 지점 | `i_mount`, `s_imount` — 다른 FS의 루트로 바꿔 타는 inode | 16 |
| 직접/간접/이중 간접 블록 | `i_zone[0..6]` / `[7]` / `[8]` | 25 |
| 구멍(hole) | `bmap`이 0인 구간. 읽으면 0, 쓰면 할당 | 26 |
| 하드 링크 | 같은 inode 번호를 가리키는 또 하나의 엔트리 (`link()`) | 35 |
| sticky 비트(`S_ISVTX`) | 설정된 디렉터리에선 소유자(또는 root)만 엔트리 삭제 | 36 |
| 링크 수 / 참조 수 | `i_nlinks` = 디스크의 이름 개수, `i_count` = 메모리에서 붙든 곳의 개수 | 37 |

## 8. 흔한 오해 / 말하지 말아야 할 것 (원천 계승)

- `find_entry`는 버퍼를 잡은 채 반환한다 — "반환 즉시 해제"라고 말하지 않는다.
- `iget`은 32개 선형 탐색 — "해시"라고 말하지 않는다(버퍼 캐시만 해시).
- 이름 14자 초과는 오류가 아니라 잘림(`NO_TRUNCATE` 미정의, `namei.c:27, 104-105, 177-178`). `unistd.h:8`의 `_POSIX_NO_TRUNC` 주석과 모순됨은 사실로만.
- `mkdir`·`rmdir`·`mknod`는 root만(`namei.c:420, 471, 595`). `link`·`unlink`는 `suser` 검사가 없다.
- `rename`은 `-ENOSYS` 스텁(`kernel/sys.c:41-44`). "원자적 이름 바꾸기"를 0.11 기능으로 말하지 않는다.
- `unlink`는 블록을 해제하지 않는다 — 회수는 `iput`의 `i_nlinks==0` 분기(`inode.c:180-183`)뿐.
- `truncate`/`ftruncate` 시스템 콜은 0.11에 없다.
- 캡처의 k, m, n, z는 lab 루트 이미지 값 — 상태도에는 기호로 둔다. 현재 덱의 숫자는 예시(실측 아님).
- "open하면 디스크를 n번 읽는다"는 수치를 단정하지 않는다(13회차 캐시 규칙).
- fd·`file_table`·`f_pos`·open 플래그(`O_EXCL` 등)는 15회차 범위.

## 9. 120분 운영안 (새 슬라이드 번호)

| 범위 | 분 | 진행 |
|---|---|---|
| 01–05 | 7 | 핵심 질문, 로드맵·구조도, 사용자 예제 |
| 06–11 | 14 | 디스크 배치, 구조체, 두 표, mount_root, read_super |
| 12–18 | 18 | 경로 탐색 코드, '..' 비교, 탐색 커서 상태도 |
| 19–22 | 10 | iget·read_inode·iput, m_inode 상태도 |
| 23–24 | 7 | 시연 A |
| 25–31 | 18 | bmap·구간 비교·블록 지도, bitmap, file_read/write, 시연 B |
| 32–40 | 21 | open_namei 이름 쪽, add_entry, mkdir, link, unlink, 링크 수 상태도, rmdir, 비교, truncate |
| 41–43 | 7 | 시연 C, 관찰 vs 추론 |
| 44–46 | 8 | 질문의 답, 현대 비교, 흔한 오해 |
| 47–48 | 5 | 이해 확인, 정리 |
| 예비 | 5 | 질의응답 |

## 10. 기존 계획 대비 변경·증가

- 41장 → 48장(+7). 원천 01(제목)·02(지도)를 표준 앞부분 01–04로 확장(+2).
- 분할·신설: '..' 처리 비교(16, 원천 13에서 분리), read_inode/write_inode와 iput 분리(20·21, 원천 17), 블록 지도 그림(27, 원천 22에서 분리), sys_link와 sys_unlink 분리(35·36, 원천 30), 관찰 vs 추론(43, 00-common §7) — 합계 +5.
- 옛 12회차 덱(make_12_filesystem.py)에서 재사용: 배치·구조체·read_super·get_dir·find_entry·dir_namei·커서 상태도·iget·iput·m_inode 상태도·bmap·블록 지도·bitmap·시연 계획. 제거(15회차로 이관): 세 표 중 fd 쪽 상세, 접근 모드·open 플래그 비교, sys_open, sys_read/write 분기, 세 표 수명 정리.
- 코드 패널은 deckkit `code_lines`가 C의 `!` 연산자에서 줄을 자르는 문제를 피하려고 스크립트 안의 `c_lines`(C 주석만 제거)로 그린다. 캡션 형식은 동일.

## 11. PPTX 제작 전 확인 목록 (lab/ 의존 — 이 회차 분)

- lab 루트 이미지(`lab/hdc-0.11.img`)의 `/etc/rc` inode 번호 k·m과 `i_zone[0]` z, 루트 장치 번호 → 24·31장 예상 출력 교체.
- lab 소스의 `namei.c` 145·710·716·773 줄 위치(src와 같은지) — 중단점 줄 번호.
- 게스트 셸이 root인지(mkdir 필요), `/tmp` 존재(boot.png의 `ls /`로 확인됨), `ln` 유무 → 없으면 `names.c`를 게스트 gcc 또는 호스트 크로스 컴파일(ZMAGIC)로.
- `scripts/run.sh`가 `-snapshot`이므로 게스트에서 만든 파일은 종료 시 사라진다 — 시연 C는 한 세션 안에서 끝낸다.
- 캡처를 `materials/14-filesystem/captures/`에 넣으면 check_deck이 24·31·42장에 실제 이미지를 요구한다 — 그때 `ph_panel`을 `d.picture`로 교체.

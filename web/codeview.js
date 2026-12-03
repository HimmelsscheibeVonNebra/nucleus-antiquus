"use strict";
/* 분석 메뉴 + 소스 코드 뷰어 — src/ 원본(Kernel.org) 열람
 * - 상단 '분석' 드롭다운: src-index.json의 영역별 파일 목록
 * - 모달 뷰어: 줄 번호 · 간단 강조 · 줄 앵커(#src=경로:줄)
 * - 회차 패널의 '읽는 소스' 칩 → openFromText()로 파일 열기
 */

const codeview = (() => {
  let index = null;          // { count, areas: [{key, label, files:[{path, lines}]}] }
  let indexPromise = null;   // 동시 호출이 fetch를 중복하지 않게
  const paths = new Set();   // 파일 경로 집합 — 칩 텍스트에서 경로 찾기용

  function ensureIndex() {
    if (!indexPromise) {
      indexPromise = (async () => {
        index = await (await fetch("src-index.json")).json();
        for (const a of index.areas) for (const f of a.files) paths.add(f.path);
        buildMenu();
        return index;
      })();
    }
    return indexPromise;
  }

  // ── 상단 '분석' 드롭다운 ─────────────────────────────────
  function buildMenu() {
    const menu = document.getElementById("src-menu");
    if (!menu || menu.childElementCount) return;
    for (const a of index.areas) {
      const head = document.createElement("li");
      head.className = "src-group";
      head.textContent = `${a.label} (${a.files.length})`;
      menu.appendChild(head);
      for (const f of a.files) {
        const li = document.createElement("li");
        const b = document.createElement("a");
        b.href = "#src=" + f.path;
        b.innerHTML = `<span class="src-path">${f.path}</span><span class="src-lines">${f.lines}줄</span>`;
        b.onclick = (e) => { e.preventDefault(); open(f.path); };
        li.appendChild(b);
        menu.appendChild(li);
      }
    }
  }

  // ── 칩 텍스트에서 파일 경로·줄 번호 해석 ────────────────
  // 예: "kernel/system_call.s 176-197", "include/linux/fs.h (filp)", "fs/open.c · fcntl.c"
  function parseEntry(text) {
    for (const seg of String(text).split("·")) {
      const m = seg.trim().match(/^([\w./-]+\.[A-Za-z]+)(?:\D+(\d+))?/);
      if (m && paths.has(m[1])) return { path: m[1], line: m[2] ? +m[2] : null };
    }
    return null;
  }

  async function openFromText(text) {
    await ensureIndex();
    const entry = parseEntry(text);
    if (entry) open(entry.path, entry.line);
    return !!entry;
  }

  // ── 뷰어 ────────────────────────────────────────────────
  const C_KEYWORDS = /\b(alignas|asm|auto|break|case|char|const|continue|default|do|double|else|enum|extern|float|for|goto|if|inline|int|long|register|return|short|signed|sizeof|static|struct|switch|typedef|union|unsigned|void|volatile|while|_asm|seg)\b/g;
  const ASM_MNEMONICS = /\b(globl|text|data|bss|align|long|byte|word|call|jmp|j[mpi]|je|jne|jg|jl|jge|jle|ja|jb|jae|jbe|mov|movb|movw|movl|push|pushl|pop|popl|lea|leal|int|iret|iretd|ret|cli|sti|hlt|lodsb|loop|shl|shr|xor|xorl|and|or|add|addl|sub|subl|cmp|cmpl|test|inc|dec|not|neg|mul|div|xchg|rep|stosb|cld|std|out|in|lgdt|lidt|ltr|lldt|lmsw|smsw|invlpg|cs|ds|es|fs|gs|ss)\b/g;

  // 간단 강조: HTML 이스케이프 → 주석/문자열/전처리 → 키워드 → 숫자
  // 이미 강조한 조각은 플레이스홀더(\u0000 + 전용영역 문자 + \u0000)로 치워 두고
  // 마지막에 되돌린다 — 숫자·키워드 규칙이 조각 안을 다시 건드리지 않게.
  function highlight(line, isAsm) {
    let s = line
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const stash = [];
    const keep = (html) => {
      stash.push(html);
      return "\u0000" + String.fromCharCode(0xe000 + stash.length - 1) + "\u0000";
    };
    s = s.replace(/\/\*[\s\S]*?\*\//g, (m) => keep(`<span class="c-com">${m}</span>`));   // 한 줄 안의 블록 주석
    if (/^\s*\*/.test(s)) s = keep(`<span class="c-com">${s}</span>`);                    // 블록 주석의 연속 줄
    if (isAsm && /^\s*!/.test(s)) s = keep(`<span class="c-com">${s}</span>`);            // 0.11 어셈블리 ! 주석
    s = s.replace(/"([^"\\]|\\.)*"/g, (m) => keep(`<span class="c-str">${m}</span>`));
    s = s.replace(/'([^'\\]|\\.)*'/g, (m) => keep(`<span class="c-str">${m}</span>`));
    if (/^\s*#/.test(s)) s = keep(`<span class="c-pre">${s}</span>`);                     // 전처리 지시행 전체
    s = s.replace(C_KEYWORDS, '<span class="c-kw">$&</span>');
    s = s.replace(ASM_MNEMONICS, '<span class="c-asm">$&</span>');
    s = s.replace(/\b(0x[0-9a-fA-F]+|\d+)\b/g, '<span class="c-num">$&</span>');
    return s.replace(/\u0000(.)\u0000/g, (_, ch) => stash[ch.charCodeAt(0) - 0xe000]);
  }

  let currentPath = null;

  async function open(path, line) {
    await ensureIndex();
    if (!paths.has(path)) return;
    const modal = document.getElementById("code-modal");
    const body = document.getElementById("code-body");
    const title = document.getElementById("code-title");
    title.textContent = `src/${path}`;
    body.innerHTML = '<p class="muted">불러오는 중…</p>';
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    const res = await fetch("../src/" + path);
    if (!res.ok) { body.innerHTML = `<p class="muted">src/${path}를 불러올 수 없습니다 (${res.status}). 로컬에서는 저장소 루트에서 서버를 띄웠는지 확인하세요.</p>`; return; }
    const text = await res.text();
    const lines = text.replace(/\t/g, "    ").split("\n");
    const isAsm = /\.(s|S)$/.test(path);
    body.innerHTML = lines
      .map((l, i) => `<div class="cl" data-line="${i + 1}"><span class="cn">${i + 1}</span><span class="cc">${highlight(l, isAsm) || "&nbsp;"}</span></div>`)
      .join("");
    currentPath = path;
    history.replaceState(null, "", "#src=" + path + (line ? ":" + line : ""));
    if (line) {
      const target = body.querySelector(`.cl[data-line="${line}"]`);
      if (target) {
        target.classList.add("target");
        // 지정 줄이 화면 위쪽 1/3 지점에 오도록
        body.parentElement.scrollTop = Math.max(0, target.offsetTop - body.parentElement.clientHeight / 3);
      }
    } else {
      document.getElementById("code-scroll").scrollTop = 0;
    }
  }

  function close() {
    document.getElementById("code-modal").hidden = true;
    document.body.style.overflow = "";
    if (location.hash.startsWith("#src=")) history.replaceState(null, "", location.pathname + location.search);
  }

  function wire() {
    document.getElementById("code-close").onclick = close;
    document.getElementById("code-modal").addEventListener("click", (e) => {
      if (e.target.id === "code-modal") close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !document.getElementById("code-modal").hidden) close();
    });
    // #src=kernel/fork.c:176 깊은 링크 — 최초 로드와 해시 변경 모두에서 열린다
    const fromHash = () => {
      const m = location.hash.match(/^#src=([\w./-]+)(?::(\d+))?$/);
      if (m && m[1] !== currentPath) open(m[1], m[2] ? +m[2] : null);
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
    ensureIndex();
  }

  return { open, openFromText, parseEntry, wire, ensureIndex, get currentPath() { return currentPath; } };
})();

codeview.wire();
window.codeview = codeview;

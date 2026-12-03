"use strict";
/* 분석 메뉴 + 소스 코드 뷰어 — src/ 원본(Kernel.org) 열람
 * Elixir Bootlin 방식의 교차 참조:
 *   - 식별자 클릭 → 정의/사용 위치 목록(클릭하면 그 줄로 점프)
 *   - 심볼·파일 검색 (분석 드롭다운 상단)
 *   - #src=경로:줄 깊은 링크
 * 0.11 은 Elixir Bootlin에 없어(v0.01/0.11/0.95a 404) 자체 인덱스로 구현한다.
 */

const codeview = (() => {
  let index = null;          // { count, areas, symbols }
  let indexPromise = null;
  const paths = new Set();
  const syms = () => (index ? index.symbols : null);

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

  // a.out 밑줄 관례 — 어셈블리의 _심볼 ↔ C의 심볼
  function resolveSym(name) {
    const s = syms();
    if (!s) return null;
    if (s[name]) return name;
    if (name.startsWith("_") && s[name.replace(/^_+/, "")]) return name.replace(/^_+/, "");
    if (s["_" + name]) return "_" + name;
    return null;
  }

  // ── 상단 '분석' 드롭다운 (검색 + 영역별 목록) ────────────
  function buildMenu() {
    const input = document.getElementById("src-search");
    if (input && !input.dataset.wired) {
      input.dataset.wired = "1";
      input.addEventListener("input", () => renderMenu(input.value.trim()));
    }
    renderMenu("");
  }

  function refLink(path, line) {
    return `<a class="src-file" href="#src=${path}:${line}"><span class="src-path">${path}</span><span class="src-lines">${line}줄</span></a>`;
  }

  function renderMenu(query) {
    const menu = document.getElementById("src-menu");
    if (!menu) return;
    menu.innerHTML = "";
    if (query) {
      const q = query.toLowerCase();
      const li0 = document.createElement("li");
      li0.className = "src-group";
      li0.textContent = `검색: ${query}`;
      menu.appendChild(li0);
      const s = syms() || {};
      const symHits = Object.keys(s)
        .filter(n => n.toLowerCase().includes(q)).sort().slice(0, 30);
      for (const n of symHits) {
        const li = document.createElement("li");
        const a = document.createElement("a");
        a.href = "#sym=" + n;
        a.innerHTML = `<span class="src-path sym-name">${n}</span><span class="src-lines">${s[n].defs.length + s[n].refs.length}곳</span>`;
        a.onclick = (e) => { e.preventDefault(); openSymbol(n); };
        li.appendChild(a);
        menu.appendChild(li);
      }
      const fileHits = [...paths].filter(p => p.toLowerCase().includes(q)).slice(0, 20);
      if (fileHits.length) {
        const lh = document.createElement("li");
        lh.className = "src-group";
        lh.textContent = "파일";
        menu.appendChild(lh);
        for (const p of fileHits) {
          const li = document.createElement("li");
          li.innerHTML = `<a class="src-file" href="#src=${p}"><span class="src-path">${p}</span></a>`;
          li.querySelector("a").onclick = (e) => { e.preventDefault(); open(p); };
          menu.appendChild(li);
        }
      }
      if (!symHits.length && !fileHits.length) {
        const li = document.createElement("li");
        li.className = "src-none";
        li.textContent = "일치하는 심볼·파일이 없습니다";
        menu.appendChild(li);
      }
      return;
    }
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
  const C_KW = new Set("alignas asm auto break case char const continue default do double else enum extern float for goto if inline int long register return short signed sizeof static struct switch typedef union unsigned void volatile while".split(" "));
  const ASM = new Set("globl text data bss align long byte word call jmp jmpi je jne jg jl jge jle ja jb jae jbe mov movb movw movl push pushl pop popl lea leal int iret iretd ret cli sti hlt lodsb loop shl shr xor xorl and or add addl sub subl cmp cmpl test inc dec not neg mul div xchg rep stosb cld std out in lgdt lidt ltr lldt lmsw smsw invlpg cs ds es fs gs ss".split(" "));

  // 간단 강조 + 심볼 링크: HTML 이스케이프 → 주석/문자열/전처리 치환 →
  // 토큰(숫자·식별자) 분류. 이미 강조한 조각은 전용영역 문자(0xE000+) 플레이스홀더로
  // 치워 두고 마지막에 되돌린다 — 이후 규칙이 조각 안을 다시 건드리지 않게.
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
    s = s.replace(/\b(0x[0-9a-fA-F]+|\d+|[A-Za-z_]\w*)\b/g, (m) => {
      if (!/[A-Za-z_]/.test(m[0])) return `<span class="c-num">${m}</span>`;             // 숫자
      const canonical = resolveSym(m);
      if (canonical) return keep(`<span class="sym" data-sym="${canonical}">${m}</span>`);
      if (C_KW.has(m)) return `<span class="c-kw">${m}</span>`;
      if (ASM.has(m)) return `<span class="c-asm">${m}</span>`;
      return m;
    });
    return s.replace(/\u0000(.)\u0000/g, (_, ch) => stash[ch.charCodeAt(0) - 0xe000]);
  }

  let currentPath = null;

  async function open(path, line) {
    await ensureIndex();
    if (!paths.has(path)) return;
    const body = document.getElementById("code-body");
    const title = document.getElementById("code-title");
    title.textContent = `src/${path}`;
    body.innerHTML = '<p class="muted">불러오는 중…</p>';
    document.getElementById("code-modal").hidden = false;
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
    if (line) scrollToLine(line);
    else document.getElementById("code-scroll").scrollTop = 0;
  }

  function scrollToLine(line) {
    const body = document.getElementById("code-body");
    const target = body.querySelector(`.cl[data-line="${line}"]`);
    if (!target) return;
    document.querySelectorAll("#code-body .cl.target").forEach(el => el.classList.remove("target"));
    target.classList.add("target");
    const scroller = document.getElementById("code-scroll");
    scroller.scrollTop = Math.max(0, target.offsetTop - scroller.clientHeight / 3);
  }

  // ── 심볼 패널 — 정의/사용 목록 (Elixir 의 identifier 페이지) ──
  function openSymbol(name) {
    const canonical = resolveSym(name);
    if (!canonical) return;
    const s = syms()[canonical];
    const panel = document.getElementById("sym-panel");
    document.getElementById("sym-name").textContent = canonical;
    const item = (d) => `<li><a href="#src=${d.path}:${d.line}">${d.path}:${d.line}</a></li>`;
    document.getElementById("sym-body").innerHTML = `
      <h4>정의 (${s.defs.length})</h4>
      <ul>${s.defs.map(item).join("") || '<li class="muted">없음</li>'}</ul>
      <h4>사용 (${s.refs.length})</h4>
      <ul>${s.refs.map(item).join("") || '<li class="muted">직접 참조 없음</li>'}</ul>`;
    panel.hidden = false;
    // 정의 첫 위치를 바로 연다
    if (s.defs[0]) open(s.defs[0].path, s.defs[0].line);
    for (const a of document.querySelectorAll("#sym-body a"))
      a.onclick = (e) => {
        e.preventDefault();
        const m = a.getAttribute("href").match(/^#src=([\w./-]+):(\d+)$/);
        if (m) open(m[1], +m[2]);
      };
  }

  function closeSymbol() {
    document.getElementById("sym-panel").hidden = true;
  }

  function close() {
    document.getElementById("code-modal").hidden = true;
    closeSymbol();
    document.body.style.overflow = "";
    if (location.hash.startsWith("#src=") || location.hash.startsWith("#sym="))
      history.replaceState(null, "", location.pathname + location.search);
  }

  function wire() {
    document.getElementById("code-close").onclick = close;
    document.getElementById("sym-close").onclick = closeSymbol;
    document.getElementById("code-modal").addEventListener("click", (e) => {
      if (e.target.id === "code-modal") close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !document.getElementById("code-modal").hidden) close();
    });
    // 코드 안 식별자 클릭 → 심볼 패널
    document.getElementById("code-body").addEventListener("click", (e) => {
      const sym = e.target.closest(".sym");
      if (sym) openSymbol(sym.dataset.sym);
    });
    // #src=kernel/fork.c:176 / #sym=do_timer 깊은 링크 — 최초 로드와 해시 변경 모두
    const fromHash = () => {
      let m = location.hash.match(/^#src=([\w./-]+)(?::(\d+))?$/);
      if (m) { open(m[1], m[2] ? +m[2] : null); return; }
      m = location.hash.match(/^#sym=([\w]+)$/);
      if (m) { ensureIndex().then(() => openSymbol(m[1])); }
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
    ensureIndex();
  }

  return { open, openSymbol, openFromText, parseEntry, resolveSym, wire, ensureIndex, get currentPath() { return currentPath; } };
})();

codeview.wire();
window.codeview = codeview;

"use strict";
/* Linux 0.11 웹 실행기 — v86 부팅 + 회차별 안내 패널 (python-lab 디자인 계열) */

// v86 로딩 오류 진단용 — 콘솔 오류를 페이지에 보관
window.__v86errs = [];
const origError = console.error.bind(console);
console.error = (...a) => { window.__v86errs.push(a.map(String).join(" ")); origError(...a); };

const $ = (id) => document.getElementById(id);
const STATUS = $("status");
let emulator = null;
let sessions = [];
let current = null;

// 계획 문서에서 온 텍스트의 간단 마크다운 — `코드`와 **강조**만 지원
function md(text) {
  return String(text)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
}

const isLab = (s) => /-lab-/.test(s.slug);

// ── 회차 목차 · 짧은 링크 · 알약 ───────────────────────────
const tocLinks = [];   // 세션 순서대로 { li, c, p } — 활성 표시 갱신용

async function loadSessions() {
  sessions = await (await fetch("sessions.json")).json();
  if (window.codeview) await codeview.ensureIndex();   // 칩 링크 판정에 소스 인덱스 필요
  const tocMenu = $("toc-menu");
  const chapnav = $("chapnav");
  const pills = $("tabs");
  for (const s of sessions) {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = "#lab";
    a.innerHTML = `<span class="toc-num">${s.no}</span><span>${md(s.title)}</span>` +
      (isLab(s) ? `<span class="toc-lab">실습</span>` : "");
    a.onclick = () => select(s);
    li.appendChild(a);
    tocMenu.appendChild(li);

    const c = document.createElement("a");
    c.href = "#lab";
    c.textContent = s.no;
    c.title = s.title;
    c.onclick = () => select(s);
    chapnav.appendChild(c);

    const p = document.createElement("button");
    p.textContent = s.no;
    p.title = s.title;
    p.onclick = () => select(s);
    pills.appendChild(p);

    tocLinks.push({ a, c, p });
  }
}

function select(s) {
  current = s;
  $("toc").removeAttribute("open");
  sessions.forEach((o, i) => {
    const { a, c, p } = tocLinks[i];
    const on = o === s;
    a.setAttribute("aria-current", on ? "true" : "false");
    c.setAttribute("aria-current", on ? "true" : "false");
    p.setAttribute("aria-pressed", on ? "true" : "false");
  });

  const missions = s.missions
    .map((m) => `
      <div class="mission">
        ${m.cmd
          ? `<button data-cmd="${m.cmd.replace(/"/g, "&quot;")}" title="${m.label.replace(/"/g, "&quot;")}">▶</button>`
          : `<span class="nokey" title="직접 입력">✎</span>`}
        <div class="body">
          ${m.cmd ? `<code>${md(m.cmd)}</code>` : `<strong>${md(m.label)}</strong>`}
          <p>${md(m.note)}</p>
        </div>
      </div>`)
    .join("");
  const goals = (s.goals || []).map((g) => `<li>${md(g)}</li>`).join("");
  // 읽는 소스 칩 — src/ 원본 파일로 연결되는 것은 코드 뷰어로 열린다
  const sources = (s.sources || []).map((g) => {
    const entry = window.codeview && codeview.parseEntry(g);
    const attrs = entry ? ` class="src" data-src="${g.replace(/"/g, "&quot;")}" title="src/${entry.path}${entry.line ? ":" + entry.line : ""} 열기"` : "";
    return `<li${attrs}><code>${g}</code></li>`;
  }).join("");
  const goalBlock = goals ? `<h3>학습 목표</h3><ol>${goals}</ol>` : "";
  const sourceBlock = sources ? `<h3>읽는 소스 (src/ 원본)</h3><ul class="chips">${sources}</ul>` : "";

  $("panel").innerHTML = `
    <h2>${md(s.title)}
      <span class="muted">${s.no}/${s.total} · 파트 ${s.part}${isLab(s) ? " · 프로젝트 실습" : ""} · 슬라이드 덱 <code>output/${s.slug}.pptx</code></span>
    </h2>
    <div class="callout"><strong>핵심 질문</strong> ${md(s.question)}</div>
    <h3>오늘의 경로</h3>
    <p><code>${md(s.path)}</code></p>
    ${goalBlock}
    <h3>지금 화면에서 해보기</h3>
    ${missions}
    ${sourceBlock}
    <p class="tip">${md(s.webnote)}</p>`;
  for (const b of $("panel").querySelectorAll(".mission button"))
    b.onclick = () => sendText(b.dataset.cmd + "\n");
  for (const li of $("panel").querySelectorAll(".chips li.src"))
    li.onclick = () => codeview.openFromText(li.dataset.src);
  // 패널 안의 심볼 이름(write, fork, bread…)도 코드 뷰어의 교차 참조로 연결
  for (const c of $("panel").querySelectorAll("code")) {
    const name = window.codeview && codeview.resolveSym(c.textContent);
    if (name) {
      c.classList.add("symref");
      c.dataset.sym = name;
      c.title = `정의·사용 위치 보기 (${name})`;
    }
  }
}

// ── v86 ──────────────────────────────────────────────────────
function setStatus(text, state) {
  STATUS.textContent = text;
  if (state) STATUS.dataset.state = state;
}

function powerOn() {
  if (emulator) return;
  $("power").disabled = true;
  setStatus("이미지 내려받는 중… (약 64MB, 완료 후 자동으로 부팅합니다)", "load");
  try {
    emulator = new V86({
      wasm_path: "vendor/v86.wasm",
      memory_size: 16 * 1024 * 1024,
      vga_memory_size: 2 * 1024 * 1024,
      screen_container: $("screen_container"),
      bios: { url: "vendor/seabios.bin" },
      vga_bios: { url: "vendor/vgabios.bin" },
      fda: { url: "images/floppy.img", size: 1474560 },   // v86 옵션명은 fda (QEMU의 floppy0 아님)
      hda: { url: "../lab/hdc-0.11.img", size: 62447616 },
      boot_order: 0x321,                 // 플로피 우선 — QEMU 실습(-boot a)과 동일한 순서
      autostart: true,
      disable_speaker: true,
    });
  } catch (e) {
    setStatus("실행기 시작 실패 — " + e.message, "error");
    console.error(e);
    return;
  }
  window.emulator = emulator;          // 진단·테스트용 노출
  $("reset").disabled = false;
  $("shot").disabled = false;
  $("fullscreen").disabled = false;
  watchBoot();
}

let bootTimer = null;
function watchBoot() {
  setStatus("부팅 중 — BIOS → bootsect → setup → head.s → main → 셸", "boot");
  if (bootTimer) clearInterval(bootTimer);
  bootTimer = setInterval(() => {
    if (promptReady(screenText())) {
      clearInterval(bootTimer);
      setStatus("셸 준비 완료 — 화면을 클릭하고 입력하거나 오른쪽 미션 ▶ 버튼을 누르세요", "ready");
    }
  }, 700);
}

// 텍스트 화면은 80×25 고정 그리드 — 프롬프트 아래 빈 행이 따르므로
// '마지막 비어 있지 않은 줄'이 # 로 끝나는지 본다.
function promptReady(text) {
  const lines = text.replace(/\s+$/, "").split("\n");
  return lines.length > 0 && /#\s*$/.test(lines[lines.length - 1]);
}

function screenText() {
  const node = $("vga-text");
  return node ? node.textContent : "";
}

function sendText(text) {
  if (!emulator) { setStatus("먼저 전원을 눌러 부팅하세요", "load"); return; }
  if (emulator.keyboard_send_text) emulator.keyboard_send_text(text);
  else setStatus("이 v86 빌드는 텍스트 전송을 지원하지 않습니다 — 화면 클릭 후 직접 입력", "error");
}

// ── 버튼 ─────────────────────────────────────────────────────
$("power").onclick = powerOn;
$("reset").onclick = () => { if (emulator) { emulator.restart(); watchBoot(); } };
$("fullscreen").onclick = () => {
  const el = $("screen_container");
  if (el.requestFullscreen) el.requestFullscreen();
};
$("shot").onclick = () => {
  // 0.11 콘솔은 텍스트 모드 — v86이 텍스트 DOM으로 렌더링한다. 캔버스로 옮겨 PNG 저장.
  const text = screenText() || "(빈 화면)";
  const lines = text.replace(/\n+$/, "").split("\n");
  const W = 740, lh = 18, pad = 16;
  const H = Math.max(200, pad * 2 + lh * lines.length + 30);
  const c = document.createElement("canvas");
  c.width = W; c.height = H;
  const g = c.getContext("2d");
  g.fillStyle = "#0f141b"; g.fillRect(0, 0, W, H);
  g.fillStyle = "#1a212b"; g.fillRect(0, 0, W, 30);
  g.fillStyle = "#7ee787"; g.font = "12px monospace";
  g.fillText("Linux 0.11 · v86 (browser) · lab/ 이미지 · 실측 캡처", pad, 19);
  g.fillStyle = "#d6dbe4"; g.font = "14px 'DejaVu Sans Mono', monospace";
  lines.forEach((line, i) => g.fillText(line.slice(0, 96), pad, 48 + i * lh));
  const a = document.createElement("a");
  a.download = `linux-011-web-${Math.floor(Date.now() / 1000)}.png`;
  a.href = c.toDataURL("image/png");
  a.click();
};

// 패널 심볼 클릭 위임 — 한 번만 등록
$("panel").addEventListener("click", (e) => {
  const c = e.target.closest("code.symref");
  if (c && window.codeview) codeview.openSymbol(c.dataset.sym);
});

loadSessions();

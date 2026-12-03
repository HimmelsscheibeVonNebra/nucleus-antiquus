"use strict";
/* Linux 0.11 웹 실행기 — v86 부팅 + 회차별 설명 패널 (sessions.json 로드) */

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

// ── 회차 탭 & 설명 패널 ─────────────────────────────────────
async function loadSessions() {
  sessions = await (await fetch("sessions.json")).json();
  const tabs = $("tabs");
  for (const s of sessions) {
    const b = document.createElement("button");
    b.textContent = `${s.no} ${s.short}`;
    b.title = s.title;
    b.onclick = () => select(s, b);
    tabs.appendChild(b);
  }
}

function select(s, btn) {
  current = s;
  for (const b of $("tabs").children) b.classList.remove("active");
  btn.classList.add("active");
  const missions = s.missions
    .map((m) => `<div class="mission"><button data-cmd="${m.cmd.replace(/"/g, "&quot;")}">${m.label}</button><span class="note">${m.note}</span></div>`)
    .join("");
  const goals = (s.goals || []).map((g) => `<li>${md(g)}</li>`).join("");
  const sources = (s.sources || []).map((g) => `<li><code>${g}</code></li>`).join("");
  const goalBlock = goals ? `<h3>학습 목표</h3><ol>${goals}</ol>` : "";
  const sourceBlock = sources ? `<h3>읽는 소스 (src/ 원본)</h3><ul>${sources}</ul>` : "";
  $("panel").innerHTML = `
    <p class="part">파트 ${s.part} · ${s.no}/${s.total} · 슬라이드 덱 output/${s.slug}.pptx</p>
    <h2>${s.title}</h2>
    <p class="q">핵심 질문 — ${md(s.question)}</p>
    <h3>오늘의 경로</h3>
    <p><code>${s.path}</code></p>
    ${goalBlock}
    <h3>지금 화면에서 해보기</h3>
    ${missions}
    <p class="note">버튼을 누르면 명령이 게스트 셸로 전송됩니다(부팅 후 프롬프트 <code>#</code>에서). 직접 타이핑해도 됩니다.</p>
    ${sourceBlock}
    <h3>이 회차와 웹 실행기</h3>
    <p class="note">${md(s.webnote)}</p>`;
  for (const b of $("panel").querySelectorAll(".mission button"))
    b.onclick = () => sendText(b.dataset.cmd + "\n");
}

// ── v86 ──────────────────────────────────────────────────────
function setStatus(text) { STATUS.textContent = text; }

function powerOn() {
  if (emulator) return;
  $("power").disabled = true;
  setStatus("이미지 내려받는 중… (약 64MB, 완료 후 자동으로 부팅합니다)");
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
    setStatus("실행기 시작 실패 — " + e.message);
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
  setStatus("부팅 중 — BIOS → bootsect → setup → head.s → main → 셸");
  if (bootTimer) clearInterval(bootTimer);
  bootTimer = setInterval(() => {
    if (promptReady(screenText())) {
      clearInterval(bootTimer);
      setStatus("셸 준비 완료 — 화면을 클릭하고 입력하거나 오른쪽 미션 버튼을 누르세요");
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
  if (!emulator) { setStatus("먼저 전원을 눌러 부팅하세요"); return; }
  if (emulator.keyboard_send_text) emulator.keyboard_send_text(text);
  else setStatus("이 v86 빌드는 텍스트 전송을 지원하지 않습니다 — 화면 클릭 후 직접 입력");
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
  g.fillStyle = "#08141c"; g.fillRect(0, 0, W, H);
  g.fillStyle = "#0d2531"; g.fillRect(0, 0, W, 30);
  g.fillStyle = "#75d5c5"; g.font = "12px monospace";
  g.fillText("Linux 0.11 · v86 (browser) · lab/ 이미지 · 실측 캡처", pad, 19);
  g.fillStyle = "#e8e6dc"; g.font = "14px 'DejaVu Sans Mono', monospace";
  lines.forEach((line, i) => g.fillText(line.slice(0, 96), pad, 48 + i * lh));
  const a = document.createElement("a");
  a.download = `linux-011-web-${Math.floor(Date.now() / 1000)}.png`;
  a.href = c.toDataURL("image/png");
  a.click();
};

loadSessions();

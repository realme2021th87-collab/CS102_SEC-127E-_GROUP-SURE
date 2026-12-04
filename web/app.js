// app.js - หน้าจอของแอป (ข้อมูลและการคำนวณทั้งหมดทำที่ Python ใน web_app.py)
"use strict";
let S = { user: null };                    // ข้อมูลล่าสุดจาก Python
const N = "ชื่อยา", ING = "ชื่อสารสำคัญ/ชื่อวิทยาศาสตร์", WARN = "ข้อห้าม / ข้อควรระวัง", USE = "วิธีการใช้งาน", PROP = "สรรพคุณ", CAT = "หมวดหมู่";
const DEFAULT_TITLE = "ใบรายการยาที่ต้องการซื้อ (ยื่นร้านขายยา / เภสัชกร)";
const ui = { page: "0", auth: "login", role: "คนไข้", otp: "", email: "", q: "", cat: "", route: "", risk: "", cab: "have", missCat: "", hist: "visits", bell: false, fresh: [], picks: [], report: null, title: null, symptoms: "", health: null, editing: "", patient: null, rx: [], pre: null };

const $ = (sel) => document.querySelector(sel);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const medBy = (number) => S.medicines.find((m) => m.number === Number(number));
const medName = (name) => S.medicines.find((m) => m[N] === name);
const inCab = (name) => S.cabinet.find((i) => i[N] === name);
const inShop = (name) => S.shopping.find((i) => i[N] === name);
const raw = (v) => `<span translate="no">${esc(v)}</span>`;      // ข้อความที่ผู้ใช้พิมพ์ ไม่ต้องแปล
const options = (list, chosen, all) => (all ? `<option value="">${all}</option>` : "") + list.map((v) => `<option value="${esc(v)}" ${v === chosen ? "selected" : ""}>${esc(v)}</option>`).join("");
const medOptions = (chosen) => S.medicines.map((m) => `<option value="${m.number}" ${m.number === Number(chosen) ? "selected" : ""}>${m.number}. ${esc(m[N])}</option>`).join("");
const dateHtml = (d) => `<span translate="no" data-dt="${d.toISOString()}"></span>`;   // i18n.js เติมวันที่ตามภาษา
const stampHtml = (text) => dateHtml(new Date(text.replace(" ", "T")));
const sheetTitle = () => ui.title ?? T(DEFAULT_TITLE);
const langSwitch = () => `<span class="lang" role="group" aria-label="ภาษา">${[["th", "ไทย"], ["en", "EN"]].map(([id, text]) => `<button type="button" translate="no" class="${LANG === id ? "on" : ""}" aria-pressed="${LANG === id}" data-act="lang" data-id="${id}">${text}</button>`).join("")}</span>`;

function toast(text, bad) {
  const el = document.createElement("div");
  el.className = "toast" + (bad ? " bad" : "");
  el.textContent = text;
  el.onclick = () => el.remove();
  $("#toasts").append(el);
  setTimeout(() => el.remove(), bad ? 6000 : 3200);
}
async function api(name, data) {
  let res, out;
  try {
    res = await fetch("/api/" + name, data === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    out = await res.json();
  } catch { throw new Error("ติดต่อโปรแกรมไม่ได้ ตรวจว่า web_app.py ยังรันอยู่"); }
  if (res.status === 401) { S = { user: null }; render(); }
  if (!res.ok) throw new Error(out.error || "เกิดข้อผิดพลาด");
  if (out.message) toast(out.message, out.danger);
  return out;
}
async function refresh() { S = await api("state"); render(); }
async function act(name, data) { const out = await api(name, data); await refresh(); return out; }

// ==================== ไอคอน ====================
const ICONS = {
  home: '<path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>', search: '<circle cx="11" cy="11" r="7"/><path d="M20.5 20.5L16 16"/>', cart: '<path d="M3 4h2.2l2.3 11h10.2l2.3-8H6.2"/><circle cx="9.5" cy="19.5" r="1.5"/><circle cx="16.5" cy="19.5" r="1.5"/>',
  box: '<rect x="5" y="8" width="14" height="13" rx="3"/><path d="M7 3h10v5H7zM12 11.5v6M9 14.5h6"/>', shield: '<path d="M12 2.8l8 3v6c0 5-3.4 8.2-8 9.6-4.6-1.4-8-4.6-8-9.6v-6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>', chart: '<path d="M4 21V11h4v10zM10 21V3h4v18zM16 21v-7h4v7zM2.5 21h19"/>', clip: '<rect x="5" y="4" width="14" height="17" rx="3"/><path d="M9 2.5h6v3.5H9zM9 11h6M9 15.5h4"/>',
  heart: '<path d="M12 20.5S3.5 15.3 3.5 9.3A4.7 4.7 0 0 1 12 6.6a4.7 4.7 0 0 1 8.5 2.7c0 6-8.5 11.2-8.5 11.2z"/>', user: '<circle cx="12" cy="8" r="4.2"/><path d="M4 21c.6-4.5 3.8-6.5 8-6.5s7.4 2 8 6.5z"/>', steth: '<path d="M5 3v5a4 4 0 0 0 8 0V3M9 12v3.5a5 5 0 0 0 10 0V13"/><circle cx="19" cy="11" r="2"/>', bell: '<path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 1.5h-15zM10 21h4"/>', out: '<path d="M14 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h8M10 12h11M17.5 8.5L21 12l-3.5 3.5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', pill: '<path d="M4.8 12.6l7.8-7.8a4.7 4.7 0 0 1 6.6 6.6l-7.8 7.8a4.7 4.7 0 0 1-6.6-6.6zM8.7 8.7l6.6 6.6"/>', print: '<path d="M7 9V3h10v6M7 17H4.5A1.5 1.5 0 0 1 3 15.5v-5A1.5 1.5 0 0 1 4.5 9h15a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5H17M7 14h10v7H7z"/>', down: '<path d="M12 3v12M7.5 11l4.5 4.5 4.5-4.5M4 20.5h16"/>', save: '<path d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM8 3v5h7M7.5 21v-7h9v7"/>',
  check: '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.8 2.8L16.2 9.5"/>', none: '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>', pin: '<path d="M12 21.5s7-6.2 7-11.5a7 7 0 0 0-14 0c0 5.3 7 11.5 7 11.5z"/><circle cx="12" cy="10" r="2.5"/>', trash: '<path d="M4 6.5h16M9 6.5V3.5h6v3M6 6.5l1 14.5h10l1-14.5M10 11v6M14 11v6"/>', stop: '<circle cx="12" cy="12" r="9"/><path d="M6 6l12 12"/>', warn: '<path d="M12 3.5L22 20.5H2zM12 10v5M12 17.8v.2"/>', flag: '<path d="M5 21.5V3.5M5 4.5h13l-3 4.5 3 4.5H5"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5.5l3.5 2"/>', lock: '<rect x="4.5" y="10.5" width="15" height="10.5" rx="2.5"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5"/>', mail: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7.5l8 6 8-6"/>', next: '<path d="M9 5l7 7-7 7"/>', arrow: '<path d="M4 12h15M13 6l6 6-6 6"/>',
};
const I = (name) => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name]}</svg>`;

// ==================== โครงหน้า ====================
const logo = () => `<div class="brand"><i></i><span translate="no"><b>Medicine</b><small>Healthcare Application</small></span></div>`;
function navButton(id, icon, text, count, cls = "") {
  return `<button class="nav ${ui.page === id ? "on" : ""}" ${ui.page === id ? 'aria-current="page"' : ""} data-act="page" data-id="${id}">${I(icon)}<span>${text}</span>${count ? `<span class="badge ${cls}">${count}</span>` : ""}</button>`;
}
/** กรอบหน้า: เมนูซ้าย แถบบน เนื้อหา และเมนูล่างบนมือถือ */
function shell(nav, tools, content, bottom = "", search = "") {
  return `<div class="shell"><aside class="side no-print">${logo()}${nav}<button class="nav out" data-act="logout">${I("out")}<span>ออกจากระบบ</span></button></aside><div class="main"><header class="topbar no-print">${logo()}${search}<div class="tools">${langSwitch()}${tools}</div></header>${content}</div>${bottom}</div>`;
}
// ---------- การแจ้งเตือนแบบปุ่มกระดิ่ง (ข้อมูลจาก notifications.py) ----------
const NOTICE_LOOK = { allergy: ["stop", "pink", "1"], expired: ["warn", "pink", "3"], soon: ["clock", "amber", "3"], empty: ["box", "sky", "3"], order: ["cart", "green", "6"], cancel: ["none", "lilac", "6"] };
const unreadCount = () => S.notices.filter((n) => !n.read).length;
function bellHtml() {
  const count = unreadCount();
  return `<button class="round bell" data-act="bell" aria-label="การแจ้งเตือน" aria-expanded="${ui.bell}">${I("bell")}${count ? `<span class="dot">${count > 99 ? "99+" : count}</span>` : ""}</button>${ui.bell ? noticePanel() : ""}`;
}
function noticePanel() {
  const rows = S.notices.map((n) => {
    const [icon, color, page] = NOTICE_LOOK[n.kind];
    return `<button class="notice ${ui.fresh.includes(n.id) ? "new" : ""}" data-act="notice" data-id="${page}" data-name="${esc(n.kind === "allergy" ? n.name : "")}"><span class="tile ${color}">${I(icon)}</span><span class="notice-text"><b>${esc(n.title)}</b><span>${esc(n.name)}</span><small><span>${esc(n.detail)}</span>${n.time ? ` · ${stampHtml(n.time)}` : ""}</small></span></button>`;
  }).join("");
  return `<section class="notices" role="dialog" aria-label="การแจ้งเตือน"><h2>การแจ้งเตือน</h2><div class="notice-list">${rows || `<div class="empty">ไม่มีการแจ้งเตือน</div>`}</div></section>`;
}
function drawBell() { const box = $("#bell"); if (box) box.innerHTML = bellHtml(); }
/** เปิดแผงแล้วถือว่าอ่านแล้ว จุดสีฟ้ายังแสดงจนกว่าจะปิดแผง */
async function markShown() {
  const ids = S.notices.filter((n) => !n.read).map((n) => n.id);
  if (!ids.length) return;
  ui.fresh = [...ui.fresh, ...ids];
  S.notices.forEach((n) => { n.read = true; });
  drawBell();
  await api("notify_read", { ids });
}
function closeBell() { if (ui.bell) { ui.bell = false; ui.fresh = []; drawBell(); } }
/** ดึงการแจ้งเตือนใหม่เป็นระยะ โดยวาดเฉพาะกระดิ่ง ไม่รบกวนฟอร์มที่กำลังกรอก */
async function pollNotices() {
  if (!$("#bell") || document.hidden) return;
  try {
    const before = JSON.stringify(S.notices), email = S.user.email;
    const res = await fetch("/api/notices");
    const out = await res.json();
    if (!res.ok || !S.user || S.user.email !== email || JSON.stringify(out.notices) === before) return;
    S.notices = out.notices;
    ui.bell ? await markShown() : null;
    drawBell();
  } catch { /* โปรแกรมปิดอยู่ ลองใหม่รอบถัดไป */ }
}
setInterval(pollNotices, 10000);
document.addEventListener("visibilitychange", pollNotices);
window.addEventListener("focus", pollNotices);

function render() {
  const app = $("#app");
  if (!S.user) {
    app.innerHTML = `<main class="auth"><section class="hero"><h1><span>ดูแลสุขภาพของคุณ</span><span>ได้ง่ายขึ้นในทุกวัน ♡</span></h1><p>จัดการยา ตรวจสารซ้ำ และสั่งซื้อยา ได้ครบในที่เดียว</p></section><section class="auth-box">${langSwitch()}${logo()}${authPage()}</section></main>`;
    return;
  }
  const leave = `<button class="round only-mobile" data-act="logout" aria-label="ออกจากระบบ">${I("out")}</button>`;
  if (S.user.role === "แพทย์") {
    app.innerHTML = shell(`<button class="nav on" aria-current="page">${I("steth")}<span>ตรวจรักษา</span></button>`, `<span class="who">${raw(S.user.name)}</span>${leave}`, `<main class="stack">${doctorPage()}</main>`);
    return;
  }
  if (S.needHealth) {
    app.innerHTML = shell(`<button class="nav on" aria-current="page">${I("heart")}<span>ข้อมูลสุขภาพ</span></button>`, `<span class="who">${raw(S.user.name)}</span>${leave}`, `<main class="narrow">${onboardingPage()}</main>`);
    return;
  }
  const nav = navButton("0", "home", "หน้าหลัก") + navButton("1", "search", "ค้นหายา") + navButton("2", "cart", "รายการซื้อ", S.shopping.length) + navButton("3", "box", "กล่องยา", S.cabinet.length) + navButton("4", "shield", "ตรวจสารซ้ำ") + navButton("5", "chart", "ภาพรวม") + navButton("6", "clip", "ประวัติการสั่งซื้อยา") + navButton("7", "heart", "สุขภาพ");
  const search = `<form class="find" data-form="topsearch" role="search"><button aria-label="ค้นหายา">${I("search")}</button><input name="q" placeholder="ค้นหายา อาการ หรือสรรพคุณ..." aria-label="ค้นหายา" autocomplete="off"></form>`;
  const tools = `<span class="bell-box" id="bell">${bellHtml()}</span><span class="who">${raw(S.user.name)}</span><button class="round avatar ${ui.page === "7" ? "on" : ""}" data-act="page" data-id="7" aria-label="ข้อมูลสุขภาพ"></button>`;
  const bottom = `<nav class="bottom no-print">${navButton("0", "home", "หน้าหลัก")}${navButton("3", "box", "กล่องยา")}<button class="plus" data-act="page" data-id="1" aria-label="ค้นหายา">${I("search")}</button>${navButton("2", "cart", "รายการซื้อ")}${navButton("7", "user", "โปรไฟล์")}</nav>`;
  const pages = { 0: homePage, 1: searchPage, 2: shopPage, 3: cabinetPage, 4: checkPage, 5: summaryPage, 6: ordersPage, 7: healthPage };
  app.innerHTML = shell(nav, tools, `<main class="stack">${pages[ui.page]()}</main>`, bottom, search);
  if (ui.page === "1") drawResults();
}

// ==================== 0. หน้าหลัก ====================
function calendarHtml() {
  const now = new Date(), y = now.getFullYear(), m = now.getMonth(), locale = LANG === "en" ? "en-GB" : "th-TH";
  const prefix = `${y}-${String(m + 1).padStart(2, "0")}-`, days = new Date(y, m + 1, 0).getDate(), skip = new Date(y, m, 1).getDay();
  const week = [...Array(7)].map((_, k) => `<b>${new Date(2023, 0, 1 + k).toLocaleDateString(locale, { weekday: "narrow" })}</b>`).join("");
  const cells = [...Array(days)].map((_, k) => {
    const key = prefix + String(k + 1).padStart(2, "0");
    const cls = [k + 1 === now.getDate() ? "today" : "", S.cabinet.some((i) => i["วันหมดอายุ"] === key) ? "ex" : ""].join(" ");
    return `<span class="${cls}">${k + 1}</span>`;
  }).join("");
  return `<section class="card"><div class="sec"><h2 translate="no">${now.toLocaleDateString(locale, { month: "long", year: "numeric" })}</h2></div><div class="cal" translate="no">${week}${"<span></span>".repeat(skip)}${cells}</div><div class="legend"><span><i style="background:#E8890C"></i>ยาหมดอายุ</span></div></section>`;
}
function homePage() {
  const total = S.cabinet.length, a = S.audit;
  const good = S.cabinet.filter((i) => (i.days === null || i.days >= 0) && Number(i["จำนวน"]) > 0).length;
  const pct = total ? Math.round((good / total) * 100) : 0;
  const tick = (ok, text) => `<div class="tick ${ok ? "" : "no"}">${I(ok ? "check" : "none")}<span>${text}</span></div>`;
  const tile = (id, icon, cls, text) => `<button data-act="page" data-id="${id}"><span class="tile ${cls}">${I(icon)}</span><span>${text}</span></button>`;
  return `<div class="home" id="home"><section class="hero"><h1><span>ดูแลสุขภาพของคุณ</span><span>ได้ง่ายขึ้นในทุกวัน ♡</span></h1><p>จัดการยา ตรวจสารซ้ำ และสั่งซื้อยา ได้ครบในที่เดียว</p><button class="btn" data-act="page" data-id="1">เริ่มใช้งาน ${I("arrow")}</button></section>
  <section class="card"><div class="sec"><h2>สรุปกล่องยาวันนี้</h2></div><div class="ring" style="--v:${pct}">${total ? pct + "%" : "–"}</div><div class="ticks">${total ? tick(!a.expired.length, a.expired.length ? "มียาหมดอายุ" : "ไม่มียาหมดอายุ") + tick(!a.soon.length, a.soon.length ? "มียาใกล้หมดอายุ" : "ไม่มียาใกล้หมดอายุ") + tick(!a.empty.length, a.empty.length ? "มียาที่หมดแล้ว" : "จำนวนยายังพอ") : `<p class="sub">ยังไม่มียาในกล่อง</p>`}</div>${total ? `<p class="sub" style="text-align:center;margin-top:10px">พร้อมใช้ ${good} จาก ${total} รายการ</p>` : ""}</section>
  <section class="quick-box"><div class="sec"><h2>เมนูด่วน</h2></div><div class="quick">${tile("1", "pill", "", "ค้นหายา")}${tile("2", "cart", "green", "รายการซื้อ")}${tile("3", "box", "sky", "กล่องยา")}${tile("4", "shield", "pink", "ตรวจสารซ้ำ")}${tile("5", "chart", "lilac", "ภาพรวม")}${tile("6", "clip", "amber", "ประวัติการสั่งซื้อยา")}${tile("7", "heart", "pink", "ข้อมูลสุขภาพ")}</div></section>${calendarHtml()}</div>`;
}

// ==================== เข้าสู่ระบบ ====================
const EYE = `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/><path class="slash" d="M4 4l16 16"/></svg>`;
function field(label, name, type = "text", extra = "") {
  const id = "f-" + name, input = `<input class="in" id="${id}" name="${name}" type="${type}" ${extra}>`;
  if (type !== "password") return `<label class="f">${label}${input}</label>`;
  return `<div class="f"><label for="${id}">${label}</label><span class="pw">${input}<button type="button" class="eye" data-act="eye" aria-label="แสดงรหัสผ่าน" title="แสดงรหัสผ่าน" aria-pressed="false">${EYE}</button></span></div>`;
}
function authPage() {
  const back = `<button type="button" class="link t" data-act="auth" data-id="login">← กลับหน้าเข้าสู่ระบบ</button>`;
  if (ui.auth === "register") return `<form class="card" data-form="register"><h2>สมัครสมาชิก (คนไข้)</h2>${field("ชื่อ-นามสกุล", "name", "text", "required")}${field("อีเมล", "email", "email", "required")}${field("เบอร์โทรศัพท์", "phone", "tel", 'required placeholder="0812345678"')}${field("รหัสผ่าน (8 ตัวขึ้นไป มีตัวอักษรและตัวเลข)", "password", "password", 'required autocomplete="new-password"')}${field("ยืนยันรหัสผ่าน", "confirm", "password", 'required autocomplete="new-password"')}<button class="btn">สมัครสมาชิก</button>${back}</form>`;
  if (ui.auth === "forgot") return `<form class="card" data-form="forgot"><h2>ลืมรหัสผ่าน</h2><p class="sub">กรอกอีเมลเพื่อรับรหัส OTP</p>${field("อีเมล", "email", "email", "required")}<button class="btn">ขอรหัส OTP</button>${back}</form>`;
  if (ui.auth === "reset") return `<form class="card" data-form="reset"><h2>ตั้งรหัสผ่านใหม่</h2><div class="alert amber">${I("mail")} จำลองอีเมล: รหัส OTP คือ <b>${esc(ui.otp)}</b> (ใช้ได้ 5 นาที)</div>${field("รหัส OTP", "otp", "text", 'required inputmode="numeric" autocomplete="off"')}${field("รหัสผ่านใหม่", "password", "password", 'required autocomplete="new-password"')}${field("ยืนยันรหัสผ่านใหม่", "confirm", "password", 'required autocomplete="new-password"')}<button class="btn">บันทึกรหัสผ่านใหม่</button>${back}</form>`;
  return `<form class="card" data-form="login"><h2>เข้าสู่ระบบ</h2><div class="seg">${["คนไข้", "แพทย์"].map((r) => `<button type="button" class="${ui.role === r ? "on" : ""}" aria-pressed="${ui.role === r}" data-act="role" data-id="${r}">${I(r === "แพทย์" ? "steth" : "user")} ${r}</button>`).join("")}</div>${field("อีเมล", "email", "email", `required value="${esc(ui.email)}"`)}${field("รหัสผ่าน", "password", "password", 'required autocomplete="current-password"')}<button class="btn">เข้าสู่ระบบ</button><div class="row" style="justify-content:space-between"><button type="button" class="link t" data-act="auth" data-id="forgot">ลืมรหัสผ่าน?</button><button type="button" class="link t" data-act="auth" data-id="register">สมัครสมาชิกใหม่</button></div><p class="sub">ข้อมูลใช้ประกอบความรู้เท่านั้น ควรปรึกษาแพทย์/เภสัชกรก่อนใช้ยา</p></form>`;
}
function healthRow(kind, nameLabel, detailLabel) {
  return `<div class="grid" data-row>${`<label class="f s6">${nameLabel}<input class="in" data-h="name"></label>`}${detailLabel ? `<label class="f s6">${detailLabel}<input class="in" data-h="detail"></label>` : ""}</div>`;
}
function onboardingPage() {
  const none = { "โรคประจำตัว": "ไม่มีโรคประจำตัว", "แพ้ยา": "ไม่มีประวัติการแพ้ยา" };
  return `<form class="card" data-form="onboarding"><div><h2>ข้อมูลสุขภาพพื้นฐาน</h2><p class="sub">กรอกครั้งแรก 3 ส่วน ใช้แสดงเตือนแพทย์ทุกครั้งที่ตรวจ</p></div>${S.sections.map(([kind, a, b], i) => `<fieldset class="item" style="display:grid;gap:10px;margin:0" data-kind="${esc(kind)}"><h3>${i + 1}. ${esc(kind)}</h3><label class="checkline"><input type="checkbox" data-none> ${none[kind] || "ไม่เคยป่วยร้ายแรง"}</label><div data-rows class="stack" style="gap:10px">${healthRow(kind, a, b)}</div><div><button type="button" class="btn mint sm" data-act="more" data-id="${i}">+ เพิ่มอีกรายการ</button></div></fieldset>`).join("")}<button class="btn">บันทึกข้อมูลสุขภาพและเข้าสู่ระบบ</button></form>`;
}

// ==================== 1. ค้นหา ====================
function searchPage() {
  const routes = [...new Set(S.medicines.map((m) => m.route))];
  return `<section class="card"><div class="card-head"><div><h2>${I("search")} ค้นหาและกรองยา</h2><p>ค้นจากชื่อยา สารสำคัญ อาการ สรรพคุณ หรือวิธีใช้</p></div></div><div class="grid">
  <label class="f s4">คำค้น<input class="in" data-filter="q" value="${esc(ui.q)}" placeholder="เช่น พาราเซตามอล, ท้องอืด"></label><label class="f s3">หมวดหมู่<select class="in" data-filter="cat">${options(S.categoryNames, ui.cat, "ทั้งหมด")}</select></label><label class="f s2">วิธีใช้<select class="in" data-filter="route">${options(routes, ui.route, "ทั้งหมด")}</select></label><label class="f s3">ข้อควรระวัง<select class="in" data-filter="risk">${options(S.riskNames, ui.risk, "ทั้งหมด")}</select></label></div></section><div id="results"></div>`;
}
function drawResults() {
  const words = ui.q.toLowerCase().split(/\s+/).filter(Boolean);
  const cols = [N, ING, "อาการเบื้องต้นที่พบ", PROP, "ใช้เมื่อมีอาการ", USE];
  const list = S.medicines.filter((m) => {
    const text = cols.map((c) => m[c] + " " + tr(m[c])).join(" ").toLowerCase();
    return words.every((w) => text.includes(w)) && (!ui.cat || m[CAT] === ui.cat) && (!ui.route || m.route === ui.route) && (!ui.risk || m.flags.includes(ui.risk));
  });
  $("#results").innerHTML = `<p style="margin-bottom:12px">พบยาทั้งหมด <b>${list.length}</b> รายการ</p>` + (list.map(medCard).join("") || `<div class="card empty">ไม่พบยาที่ตรงเงื่อนไข</div>`);
}
const allergyBox = (list) => (list.length ? `<div class="alert strong">${I("stop")} ตรงกับประวัติแพ้ยาของคุณ: ${esc(list.join(", "))}</div>` : "");
function medCard(m) {
  const cab = inCab(m[N]), shop = inShop(m[N]);
  return `<article class="item med"><div class="row" style="justify-content:space-between"><div class="row"><span class="chip">${esc(m[CAT])}</span><span class="chip cyan">${esc(m.route)}</span></div><div class="row">${cab ? `<span class="chip home">${I("box")} ในบ้าน ${esc(cab["จำนวน"])}</span>` : ""}${shop ? `<span class="chip amber">${I("cart")} จะซื้อ ${esc(shop["จำนวน"])}</span>` : ""}</div></div>
  <h3 style="font-size:17px">${m.number}. ${esc(m[N])}</h3><p class="sub"><b>สารสำคัญ:</b> ${esc(m[ING])}</p><p><b>สรรพคุณ:</b> ${esc(m[PROP])}</p><p><b>วิธีการใช้งาน:</b> ${esc(m[USE])}</p><p><b>ช่วงเวลาที่ควรกิน:</b> ${esc(m["ช่วงเวลาที่ควรกิน"])}</p>
  <div class="alert">${I("warn")} <b>ข้อห้าม / ข้อควรระวัง:</b> ${esc(m[WARN])}</div>${allergyBox(m.allergy)}<div class="row end"><button class="btn sm" data-act="cabAdd" data-id="${m.number}">${I("box")} + กล่องยาที่มีในบ้าน</button><button class="btn amber sm" data-act="shopAdd" data-id="${m.number}">${I("cart")} + ต้องการซื้อ</button></div></article>`;
}

// ==================== 2. รายการซื้อ ====================
function healthNote() { return ui.health ?? S.healthLines.slice(0, 2).map(T).join(" | "); }
function drawSheet() { $("#sheet").innerHTML = sheetHtml(S.shopping.reduce((n, i) => n + Number(i["จำนวน"]), 0)); }
function shopPage() {
  const units = S.shopping.reduce((n, i) => n + Number(i["จำนวน"]), 0);
  const rows = S.shopping.map((i, k) => {
    const m = medName(i[N]) || {}, cab = inCab(i[N]);
    return `<div class="item"><div class="line"><div><div class="row"><span class="tag">#${k + 1}</span><span class="name">${esc(i[N])}</span>${cab ? `<span class="chip home">ในบ้านมีอยู่ ${esc(cab["จำนวน"])}</span>` : ""}</div><p class="sub" style="margin-top:4px"><b>สารสำคัญ:</b> ${esc(m[ING] || "-")} | <b>สรรพคุณ:</b> ${esc(m[PROP] || "-")}</p></div>
    <div class="row"><input class="in" style="width:192px;min-height:32px;padding:3px 12px;font-size:13px" placeholder="หมายเหตุรายตัว..." aria-label="หมายเหตุ ${esc(i[N])}" data-note="${esc(i[N])}" value="${esc(i["หมายเหตุ"])}"><span class="qty"><button data-act="qty" data-id="${esc(i[N])}" data-d="-1" aria-label="ลดจำนวน">-</button><b>${esc(i["จำนวน"])}</b><button data-act="qty" data-id="${esc(i[N])}" data-d="1" aria-label="เพิ่มจำนวน">+</button></span><button class="btn rose sm" data-act="shopDel" data-id="${esc(i[N])}">ลบ</button></div></div>${m.allergy && m.allergy.length ? `<div style="margin-top:8px">${allergyBox(m.allergy)}</div>` : ""}</div>`;
  }).join("");
  return `<section class="card no-print"><div class="card-head"><div><h2>${I("cart")} รายการยาที่ต้องการจะซื้อ (สำหรับยื่นให้ร้านขายยา / เภสัชกรดู)</h2><p>แยกอิสระจากกล่องยาที่มีในบ้าน คุณสามารถกด "+ ต้องการซื้อ" จากหน้าค้นหายา หรือเลือกเพิ่มรายการยาที่ต้องการซื้อได้ที่นี่</p></div>
  <div class="row" style="flex:0 1 556px"><button class="btn" data-act="print">${I("print")} พิมพ์ / บันทึก PDF ใบยื่นร้านขายยา</button><button class="btn mint" data-act="copy">${I("clip")} คัดลอกข้อความส่งแชต</button><button class="btn amber" data-act="order">${I("cart")} สั่งซื้อยา</button></div></div>
  <form class="panel" data-form="shopping"><h3>${I("plus")} เลือกเพิ่มรายการยาเข้า "รายการที่ต้องการจะซื้อ" โดยตรง (${S.medicines.length} รายการ)</h3><div class="add-row"><select class="in" name="number" aria-label="เลือกยา">${medOptions()}</select><input class="in" name="qty" type="number" min="1" max="999" value="1" aria-label="จำนวน"><input class="in" name="note" maxlength="200" placeholder="หมายเหตุรายตัว เช่น แบบแผง / สำหรับเด็ก" aria-label="หมายเหตุ"><button class="btn amber">+ เพิ่มรายการซื้อ</button></div></form>
  <div class="row" style="justify-content:space-between;margin-bottom:8px"><h3 style="font-size:14px">รายการยาที่ต้องการจะซื้อทั้งหมด (${S.shopping.length} รายการ)</h3>${S.shopping.length ? `<button class="link" data-act="shopClear">ล้างรายการซื้อทั้งหมด</button>` : ""}</div>${rows || `<div class="empty">ยังไม่มีรายการยาที่ต้องการซื้อ</div>`}
  <div class="grid" style="border-top:1px solid var(--line-soft);margin-top:20px;padding-top:20px"><label class="f s6">หัวข้อใบรายการ / ชื่อผู้ซื้อหรือครอบครัว<input class="in" data-sheet="title" maxlength="200" value="${esc(sheetTitle())}"></label><label class="f s6">อาการเบื้องต้น / ผู้ใช้งาน (เช่น ผู้ใหญ่ เด็กเล็ก ผู้สูงอายุ)<input class="in" data-sheet="symptoms" maxlength="500" value="${esc(ui.symptoms)}" placeholder="ตัวอย่าง: ซื้อติดบ้านสำหรับผู้ใหญ่และเด็กอายุ 8 ปี / มีอาการคัดจมูกและปวดเมื่อย"></label><label class="f s12">ประวัติแพ้ยา / โรคประจำตัว / ข้อจำกัดเพิ่มเติม (สำคัญสำหรับเภสัชกร)<textarea class="in" data-sheet="health" maxlength="1000">${esc(healthNote())}</textarea></label></div></section>
  <section class="card sheet" id="sheet">${sheetHtml(units)}</section>`;
}
function sheetHtml(units) {
  const rows = S.shopping.map((i, k) => { const m = medName(i[N]) || {}; return `<tr><td>${k + 1}</td><td><b>☐ ${esc(i[N])}</b><br><span class="sub">${esc(m[ING] || "-")}</span></td><td>${esc(i["จำนวน"])}</td><td>${esc(m[PROP] || "-")}</td><td>${esc(m[WARN] || "-")}</td><td>${raw(i["หมายเหตุ"] || "-")}</td></tr>`; }).join("");
  return `<div class="sheet-top"><div><h4>PHARMACY PURCHASE CHECKLIST</h4><h2>${raw(sheetTitle() || T(DEFAULT_TITLE))}</h2><p class="sub">วันที่ออกเอกสาร: ${dateHtml(new Date())}</p></div><div class="alert amber" style="align-self:flex-start"><b>จำนวนที่ต้องการซื้อ: ${S.shopping.length} รายการ (${units} หน่วย)</b><br>โปรดตรวจสอบขนาดยาและข้อควรระวังกับเภสัชกร</div></div>
  <div class="two"><div class="alert cyan"><b>${I("steth")} อาการเบื้องต้น / ผู้ใช้งาน</b><br>${raw(ui.symptoms || "-")}</div><div class="alert"><b>${I("warn")} ประวัติแพ้ยา / โรคประจำตัว / ข้อจำกัด</b><br>${raw(healthNote() || "-")}</div></div>
  ${rows ? `<div class="scroll"><table><thead><tr><th>#</th><th>ชื่อยา / สารสำคัญ</th><th>จำนวน</th><th>สรรพคุณ</th><th>ข้อห้าม / ข้อควรระวัง</th><th>หมายเหตุ</th></tr></thead><tbody>${rows}</tbody></table></div>` : `<div class="empty">(ยังไม่มีรายการยา)</div>`}<p class="sub" style="margin-top:12px">กรุณาให้เภสัชกรตรวจสอบข้อบ่งใช้ ขนาดยา และข้อห้ามก่อนจ่ายยา</p>`;
}

// ==================== 3. กล่องยา ====================
function kpi(cls, label, number, note) { return `<div class="kpi ${cls}"><span>${label}</span><b>${number}</b><small>${note}</small></div>`; }
function cabinetPage() {
  const a = S.audit, total = S.medicines.length;
  const body = ui.cab === "have" ? S.cabinet.map(cabinetCard).join("") || `<div class="card empty">ยังไม่มียาในกล่อง</div>` : missingList();
  return `<div class="kpis">${kpi("k1", "ยาที่มีในบ้าน", S.cabinet.length, "รายการที่บันทึกไว้")}${kpi("k2", "ยาที่ยังไม่มีในบ้าน", a.missing.length, `เทียบกับคลัง ${total} รายการ`)}${kpi("k3", "ใกล้หมดอายุ (≤30 วัน)", a.soon.length, "ควรเตรียมเปลี่ยนใหม่")}${kpi("k4", "หมดอายุแล้ว", a.expired.length, "ห้ามนำมารับประทาน/ใช้")}</div>
  <form class="card" data-form="cabinet"><div class="card-head"><div><h2>${I("plus")} บันทึกหรืออัปเดตยาที่มีในบ้านพร้อมรูปภาพยาหรือกล่องยา</h2><p>เลือกชื่อยาจากคลัง ${total} รายการ ระบุจำนวน วันหมดอายุ และอัปโหลดรูปถ่ายแผงยาหรือกล่องยาจริง</p></div><button type="button" class="btn pale" data-act="page" data-id="2">${I("cart")} ไปหน้ารายการยาที่ต้องการจะซื้อ</button></div>
  <div class="grid"><label class="f s5">เลือกชื่อยาจากฐานข้อมูล<select class="in" name="number">${medOptions()}</select></label><label class="f s2">จำนวนคงเหลือ<input class="in" name="qty" type="number" min="0" max="999" value="1"></label><label class="f s2">วันหมดอายุ<input class="in" name="expiry" type="date"></label><label class="f s3">ตำแหน่งเก็บ / หมายเหตุ<input class="in" name="note" maxlength="200" placeholder="เช่น ชั้นบนตู้ยา, เหลือ 1 แผง"></label><label class="f s8">อัปโหลดรูปภาพยาหรือกล่องยา (รองรับ PNG, JPG, WEBP ไม่เกิน 5 MB)<input class="file" name="image" type="file" accept="image/png,image/jpeg,image/webp"></label><div class="s4 row end" style="align-self:end"><button class="btn">${I("save")} บันทึกลงกล่องยาในบ้าน</button></div></div></form>
  <div class="sub-tabs"><button class="${ui.cab === "have" ? "on" : ""}" data-act="cab" data-id="have">${I("check")} ยาที่มีในบ้านแล้ว (${S.cabinet.length})</button><button class="${ui.cab === "miss" ? "on" : ""}" data-act="cab" data-id="miss">${I("none")} ยาที่ยังไม่มีในบ้าน (${a.missing.length})</button></div><div class="stack" style="gap:16px">${body}</div>`;
}
function cabinetCard(i) {
  const m = medName(i[N]) || { allergy: [] };
  const chip = i.days === null ? ["green", "ยังไม่ระบุวันหมดอายุ"] : [i.days < 0 ? "rose" : i.days <= 30 ? "amber" : "green", i.status];
  return `<article class="card cab"><div class="photo">${i["รูปภาพ"] ? `<img src="/${esc(i["รูปภาพ"])}" alt="รูป ${esc(i[N])}">` : `<span>${I("pill")}</span>ไม่มีรูปภาพยา/กล่องยา`}</div><div class="med" style="align-content:start"><div class="row" style="justify-content:space-between"><span class="chip">${esc(m[CAT] || "ไม่พบในคลัง")}</span><div class="row"><span class="chip cyan">คงเหลือ: ${esc(i["จำนวน"])}</span><span class="chip ${chip[0]}">${esc(chip[1])}</span></div></div><h3 style="font-size:18px">${esc(i[N])}</h3><p><b>สรรพคุณ:</b> ${esc(m[PROP] || "-")}</p><p><b>วิธีการใช้งาน:</b> ${esc(m[USE] || "-")}</p><div class="alert">${I("warn")} <b>ข้อห้าม / ข้อควรระวัง:</b> ${esc(m[WARN] || "-")}</div>${allergyBox(m.allergy)}${i["หมายเหตุ"] ? `<p class="sub">${I("pin")} ${raw(i["หมายเหตุ"])}</p>` : ""}<div class="row end">${m.number ? `<button class="btn pale sm" data-act="shopAdd" data-id="${m.number}">${I("cart")} + ซื้อเพิ่มเข้าใบยื่นร้านขายยา</button>` : ""}<button class="btn rose sm" data-act="cabDel" data-id="${esc(i[N])}">${I("trash")} นำออกจากกล่องยาในบ้าน</button></div></div></article>`;
}
function missingList() {
  const list = S.medicines.filter((m) => S.audit.missing.includes(m.number) && (!ui.missCat || m[CAT] === ui.missCat));
  return `<label class="f" style="max-width:420px">กรองตามหมวดหมู่<select class="in" data-filter="missCat">${options(S.categoryNames, ui.missCat, "ทั้งหมด")}</select></label><div>${list.map((m) => `<div class="item"><div class="line"><div><span class="name">${m.number}. ${esc(m[N])}</span><p class="sub">${esc(m[CAT])} | ${esc(m[PROP])}</p>${allergyBox(m.allergy)}</div><button class="btn amber sm" data-act="shopAdd" data-id="${m.number}">${I("cart")} + ต้องการซื้อ</button></div></div>`).join("")}</div>`;
}

// ==================== 4. ตรวจสารซ้ำ ====================
function reportHtml(r) {
  const allergy = r.details.filter((d) => d.allergy.length).map((d) => `<div class="alert strong">${I("stop")} ${esc(d.name)} ตรงกับประวัติแพ้ยา: ${esc(d.allergy.join(", "))}</div>`).join("");
  const dup = r.duplicates.map(([ing, names]) => `<div class="alert">${I("warn")} <b>สารซ้ำ ${esc(ing)}:</b> ${esc(names.join(", "))}</div>`).join("") || `<div class="alert green">${I("check")} ไม่พบสารสำคัญซ้ำ (ตรวจจากข้อมูลในคลังยาเท่านั้น)</div>`;
  return `<div class="stack" style="gap:10px">${allergy}${dup}<div class="row"><b>${I("flag")} ความเสี่ยงรวม:</b>${r.flags.map((f) => `<span class="chip amber">${esc(f)}</span>`).join("") || "ไม่พบ"}</div>${r.details.length ? `<div class="scroll"><table><thead><tr><th>ชื่อยา</th><th>ข้อห้าม / ข้อควรระวัง</th></tr></thead><tbody>${r.details.map((d) => `<tr><td><b>${esc(d.name)}</b></td><td>${esc(d.warning)}</td></tr>`).join("")}</tbody></table></div>` : ""}</div>`;
}
function checkPage() {
  return `<section class="card"><div class="card-head"><div><h2>${I("shield")} ตรวจสารซ้ำ & คำเตือนรวม</h2><p>เลือกยาอย่างน้อย 2 รายการเพื่อตรวจก่อนใช้ร่วมกัน</p></div><div class="row"><button class="btn mint" data-act="pickCab">${I("box")} เลือกจากกล่องยา</button><button class="btn pale" data-act="pickShop">${I("cart")} เลือกจากรายการซื้อ</button></div></div><div class="picks">${S.medicines.map((m) => `<label class="checkline"><input type="checkbox" data-pick="${m.number}" ${ui.picks.includes(m.number) ? "checked" : ""}> ${m.number}. ${esc(m[N])}</label>`).join("")}</div><div class="row end" style="margin-top:14px"><button class="btn rose" data-act="pickClear">ล้างที่เลือก</button><button class="btn" data-act="check">ตรวจยาที่เลือก</button></div></section>${ui.report ? `<section class="card"><h2 style="font-size:18px;margin-bottom:12px">ผลการตรวจ</h2>${reportHtml(ui.report)}</section>` : ""}`;
}

// ==================== 5. สรุป ====================
function countTable(title, counts) { return `<section class="card s6"><h3 style="margin-bottom:8px">${title}</h3><table><tbody>${Object.entries(counts).map(([k, v]) => `<tr><td>${esc(k)}</td><td style="text-align:right"><b>${v}</b></td></tr>`).join("")}</tbody></table></section>`; }
function summaryPage() {
  const s = S.summary, big = ["หมวดหมู่", N, ING, "อาการเบื้องต้นที่พบ", PROP, "ใช้เมื่อมีอาการ", "ช่วงเวลาที่ควรกิน", WARN, USE], must = [CAT, N, ING, WARN, USE];
  return `<div class="kpis">${kpi("k1", "จำนวนยาทั้งหมด", S.medicines.length, "รายการในคลัง")}${kpi("k2", "จำนวนหมวดหมู่", S.categoryNames.length, "หมวดหมู่")}${kpi("k3", "ยาในกล่องยาบ้าน", S.cabinet.length, "รายการ")}${kpi("k4", "รายการยาที่จะซื้อ", S.shopping.length, "รายการ")}</div><div class="grid">${countTable("จำนวนตามหมวดหมู่", s.categories)}<div class="s6 stack" style="align-content:start">${countTable("จำนวนตามวิธีใช้หลัก", s.routes)}${countTable("จำนวนตามข้อควรระวัง", s.risks)}</div></div>
  <form class="card" data-form="medicine"><div class="card-head"><div><h2>${I("plus")} เพิ่มยาใหม่ลงคลัง</h2><p>ระบบสำรองไฟล์เดิมใน backups/ ก่อนบันทึก</p></div></div><datalist id="cats">${S.categoryNames.map((c) => `<option value="${esc(c)}">`).join("")}</datalist><div class="grid">${big.map((c) => `<label class="f ${[WARN, USE].includes(c) ? "s12" : "s6"}">${c}${must.includes(c) ? " *" : ""}<input class="in" name="${esc(c)}" maxlength="500" ${must.includes(c) ? "required" : ""} ${c === CAT ? 'list="cats"' : ""}></label>`).join("")}</div><div class="row end" style="margin-top:16px"><button class="btn">${I("save")} บันทึกยาใหม่</button></div></form>`;
}

// ==================== 6. ประวัติการสั่งซื้อ (และประวัติรักษาฝั่งแพทย์) ====================
function drugHtml(d) { return `<div class="alert cyan" style="margin-top:8px"><b>${esc(d[N])}</b> · จำนวน ${esc(d["จำนวน"])}<br><b>สรรพคุณ:</b> ${esc(d[PROP])}<br><b>วิธีใช้:</b> ${esc(d["วิธีใช้"])}<br><b style="color:#BE123C">คำเตือน:</b> ${esc(d["คำเตือน"])}</div>`; }
function timeline(visits, mode) {
  return visits.length ? `<div class="timeline">${visits.map((v) => `<article class="item med"><div class="row" style="justify-content:space-between"><span class="chip cyan">${I("clock")} ${stampHtml(v["วันเวลา"])}</span><span class="chip">${esc(v["รหัสการรักษา"])} · ${I("lock")} อ่านอย่างเดียว</span></div>${v.tampered ? `<div class="alert strong">${I("stop")} ข้อมูลในไฟล์ถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ</div>` : ""}<p><b>แพทย์ผู้ตรวจ:</b> ${raw(v["ชื่อแพทย์"])}</p>${mode === "visits" ? `<p><b>อาการที่มาพบแพทย์:</b> ${raw(v["อาการ"])}</p><p><b>คำวินิจฉัย:</b> ${raw(v["คำวินิจฉัย"])}</p><p><b>คำแนะนำ:</b> ${raw(v["คำแนะนำ"])}</p>` : v.drugs.map(drugHtml).join("") || `<p class="sub">(ไม่มีการจ่ายยา)</p>`}</article>`).join("")}</div>` : `<div class="empty">ยังไม่มีประวัติการรักษา</div>`;
}
const histTabs = () => `<div class="sub-tabs" style="margin-bottom:18px"><button class="${ui.hist === "visits" ? "on" : ""}" data-act="hist" data-id="visits">${I("steth")} ประวัติการรักษา</button><button class="${ui.hist === "drugs" ? "on" : ""}" data-act="hist" data-id="drugs">${I("pill")} รายการยาที่ได้รับ</button></div>`;
function ordersTimeline() {
  return S.orders.length ? `<div class="timeline">${S.orders.map((o) => `<article class="item med"><div class="row" style="justify-content:space-between"><span class="chip cyan">${I("clock")} ${stampHtml(o["วันเวลา"])}</span><div class="row"><span class="chip ${o["เวลายกเลิก"] ? "rose" : "green"}">${I(o["เวลายกเลิก"] ? "none" : "check")} ${esc(o["สถานะ"])}</span><span class="chip">${esc(o["รหัสคำสั่งซื้อ"])} · ${I("lock")} อ่านอย่างเดียว</span></div></div>${o.tampered ? `<div class="alert strong">${I("stop")} ข้อมูลในไฟล์ถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ</div>` : ""}<h3 style="font-size:16px">${esc(o["หัวข้อ"])}</h3><p class="sub">${esc(o["ช่องทาง"])} | ${o.items.length} รายการ (${o.units} หน่วย)</p>${o["เวลายกเลิก"] ? `<p class="sub">ยกเลิกเมื่อ: ${stampHtml(o["เวลายกเลิก"])}</p>` : ""}<div class="scroll"><table><thead><tr><th>ชื่อยา</th><th>จำนวน</th><th>หมายเหตุ</th></tr></thead><tbody>${o.items.map((i) => `<tr><td><b>${esc(i[N])}</b></td><td>${esc(i["จำนวน"])}</td><td>${raw(i["หมายเหตุ"] || "-")}</td></tr>`).join("")}</tbody></table></div>${o["เวลายกเลิก"] ? "" : `<div class="row end"><button class="btn rose sm" data-act="orderCancel" data-id="${esc(o["รหัสคำสั่งซื้อ"])}">${I("none")} ยกเลิกคำสั่งซื้อ</button></div>`}</article>`).join("")}</div>` : `<div class="empty">ยังไม่มีประวัติการสั่งซื้อยา</div>`;
}
function ordersPage() { return `<section class="card"><div class="card-head"><div><h2>${I("cart")} ประวัติการสั่งซื้อยา</h2><p>เรียงจากล่าสุดไปเก่าสุด บันทึกเมื่อกดสั่งซื้อยา แก้ไขไม่ได้ แต่ยกเลิกได้</p></div></div>${ordersTimeline()}</section>`; }

// ==================== 7. สุขภาพ ====================
function healthPage() {
  return `<section class="card"><div class="card-head"><div><h2>${I("user")} ข้อมูลสุขภาพ: ${raw(S.user.name)}</h2><p>${esc(S.user.email)}</p></div></div><div class="stack" style="gap:10px">${S.healthLines.map((l) => `<div class="alert ${l.startsWith("แพ้ยา") && !l.endsWith("ไม่มี") ? "" : "cyan"}">${esc(l)}</div>`).join("")}</div></section><form class="card" data-form="health"><h2 style="font-size:18px;margin-bottom:14px">${I("plus")} เพิ่มข้อมูลสุขภาพ</h2><div class="grid"><label class="f s4">ประเภท<select class="in" name="kind" required>${options(S.sections.map((s) => s[0]), "", "-- เลือกประเภท --")}</select></label><label class="f s4">ชื่อโรค / ยาที่แพ้ / อาการ<input class="in" name="name" required maxlength="200"></label><label class="f s4">อาการแพ้ / ระยะเวลารักษา<input class="in" name="detail" maxlength="200" placeholder="จำเป็นสำหรับแพ้ยาและเจ็บป่วยร้ายแรง"></label></div><div class="row end" style="margin-top:14px"><button class="btn">บันทึก</button></div></form><button class="btn rose only-mobile" data-act="logout">${I("out")} ออกจากระบบ</button>`;
}

// ==================== แพทย์ ====================
function doctorPage() {
  const p = ui.patient, g = S.integrity;
  const pick = `<section class="card"><div class="card-head"><div><h2>${I("steth")} ตรวจรักษาและสั่งจ่ายยา</h2><p>เลือกคนไข้ ดูประวัติแพ้ยา บันทึกผลตรวจ และสั่งยา</p></div><span class="chip ${g.bad.length ? "rose" : "green"}">${g.bad.length ? `${I("stop")} ข้อมูลถูกแก้ไข: ${esc(g.bad.join(", "))}` : `${I("lock")} ประวัติ ${g.total} รายการถูกต้อง`}</span></div><label class="f">เลือกคนไข้<select class="in" data-patient><option value="">-- เลือกคนไข้ --</option>${S.patients.map((x) => `<option value="${esc(x.email)}" ${p && p.email === x.email ? "selected" : ""} translate="no">${esc(x.name)} (${esc(x.email)})</option>`).join("")}</select></label></section>`;
  if (!p) return pick;
  const rx = ui.rx.map((r) => { const m = medBy(r.number); return `<div class="item"><div class="line"><div><span class="name">${esc(m[N])}</span><p class="sub">${esc(m[WARN])}</p></div><button type="button" class="btn rose sm" data-act="rxDel" data-id="${r.number}">ลบ</button></div><div class="grid" style="margin-top:8px"><label class="f s2">จำนวน<input class="in" type="number" min="1" max="999" data-rx="qty" data-id="${r.number}" value="${esc(r.qty)}"></label><label class="f s8">วิธีใช้<input class="in" maxlength="500" data-rx="usage" data-id="${r.number}" value="${esc(r.usage)}" placeholder="${esc(m[USE])}"></label></div></div>`; }).join("");
  const risky = ui.pre && (ui.pre.duplicates.length || ui.pre.details.some((d) => d.allergy.length));
  const f = ui.form || {};
  return pick + `<section class="card stack" style="gap:10px"><h2 style="font-size:18px">ข้อมูลคนไข้: ${raw(p.name)}</h2>${p.allergies.length ? `<div class="alert strong">${I("stop")} คนไข้แพ้ยา: ${esc(p.allergies.join(", "))}</div>` : ""}${p.complete ? "" : `<div class="alert amber">คนไข้ยังกรอกข้อมูลสุขภาพไม่ครบ กรุณาซักประวัติแพ้ยาก่อน</div>`}${p.healthLines.map((l) => `<div class="alert cyan">${esc(l)}</div>`).join("")}</section>
  <form class="card stack" style="gap:14px" data-form="treat"><h2 style="font-size:18px">บันทึกผลการตรวจ</h2>${[["symptom", "อาการที่มาพบแพทย์"], ["diagnosis", "คำวินิจฉัย"], ["advice", "คำแนะนำ"]].map(([k, l]) => `<label class="f">${l}<textarea class="in" name="${k}" data-keep="${k}" required maxlength="500">${esc(f[k])}</textarea></label>`).join("")}<div class="panel" style="margin:0"><h3>${I("pill")} สั่งจ่ายยา</h3><div class="row"><select class="in" id="rxPick" style="flex:1 1 300px;width:auto" aria-label="เลือกยา">${medOptions()}</select><button type="button" class="btn amber" data-act="rxAdd">+ เพิ่มยา</button></div></div><div>${rx || `<p class="sub">ยังไม่ได้สั่งยา</p>`}</div>${ui.pre && ui.rx.length ? reportHtml(ui.pre) : ""}${risky ? `<label class="checkline alert"><input type="checkbox" name="confirm" required> ยืนยันสั่งยาทั้งที่มีคำเตือนแพ้ยาหรือสารซ้ำ</label>` : ""}<div class="row end"><span class="sub">บันทึกแล้วแก้ไข/ลบไม่ได้</span><button class="btn">${I("save")} บันทึกเข้าบัญชีคนไข้</button></div></form>
  <section class="card"><h2 style="font-size:18px;margin-bottom:14px">ประวัติของคนไข้</h2>${histTabs()}${timeline(p.visits, ui.hist)}</section>`;
}
async function loadPatient(email) { ui.patient = email ? await api("patient", { email }) : null; ui.rx = []; ui.pre = null; ui.form = {}; render(); }
async function precheck() { ui.pre = ui.rx.length ? await api("precheck", { email: ui.patient.email, numbers: ui.rx.map((r) => r.number) }) : null; render(); }

// ==================== การกดปุ่ม ====================
const sheetText = async () => textT((await api("sheet", { title: sheetTitle() || T(DEFAULT_TITLE), symptoms: ui.symptoms, health: healthNote() })).text);
const setShop = (i, change) => act("shopping_set", { name: i[N], qty: i["จำนวน"], note: i["หมายเหตุ"], ...change });
const actions = {
  bell: async () => { ui.bell = !ui.bell; ui.fresh = []; drawBell(); if (ui.bell) { await pollNotices(); await markShown(); } },
  notice: (id, el) => { Object.assign(ui, { bell: false, fresh: [], page: id }); if (el.dataset.name) Object.assign(ui, { q: el.dataset.name, cat: "", route: "", risk: "" }); render(); scrollTo(0, 0); },
  eye: (id, el) => {                       // สลับแสดง/ซ่อนรหัสผ่าน โดยไม่ล้างสิ่งที่พิมพ์
    const input = el.parentElement.querySelector("input"), show = input.type === "password";
    input.type = show ? "text" : "password";
    el.setAttribute("aria-pressed", show);
    for (const a of ["aria-label", "title"]) el.setAttribute(a, show ? "ซ่อนรหัสผ่าน" : "แสดงรหัสผ่าน");
    walk(el);
    input.focus();
  },
  lang: (id) => {
    setLanguage(id);
    drawBell();
    const title = $("[data-sheet=title]"), health = $("[data-sheet=health]");
    if (title && ui.title === null) { title.value = sheetTitle(); }
    if (health && ui.health === null) { health.value = healthNote(); }
    if ($("#home")) $("main").innerHTML = homePage();
    if ($("#sheet")) drawSheet();
    if ($("#results")) drawResults();
  },
  page: (id) => { ui.page = id; render(); scrollTo(0, 0); },
  auth: (id) => { ui.auth = id; render(); },
  role: (id) => { ui.email = $("[name=email]").value; ui.role = id; render(); },
  logout: async () => { await api("logout", {}); Object.assign(ui, { page: "0", bell: false, fresh: [], auth: "login", q: "", cat: "", route: "", risk: "", picks: [], report: null, symptoms: "", title: null, health: null, patient: null, rx: [], pre: null, form: {}, email: "", hist: "visits" }); await refresh(); },
  more: (id) => { const [kind, a, b] = S.sections[id]; document.querySelectorAll("[data-rows]")[id].insertAdjacentHTML("beforeend", healthRow(kind, a, b)); },
  cabAdd: (id) => act("cabinet_add", { number: id }),
  shopAdd: (id) => act("shopping_add", { number: id, qty: 1 }),
  shopDel: (id) => act("shopping_remove", { name: id }),
  shopClear: () => confirm(T("ล้างรายการซื้อทั้งหมดหรือไม่")) && act("shopping_clear", {}),
  qty: (id, el) => { const i = inShop(id), q = Number(i["จำนวน"]) + Number(el.dataset.d); return q < 1 ? toast("จำนวนต้องอย่างน้อย 1 ถ้าไม่ต้องการให้กดลบ", true) : setShop(i, { qty: q }); },
  cabDel: (id) => confirm(T("นำ '" + id + "' ออกจากกล่องยาหรือไม่")) && act("cabinet_remove", { name: id }),
  cab: (id) => { ui.cab = id; render(); },
  hist: (id) => { ui.hist = id; render(); },
  print: () => print(),
  copy: async () => { await navigator.clipboard.writeText(await sheetText()); toast("คัดลอกข้อความแล้ว"); },
  order: async () => {                     // สั่งซื้อ: รายการซื้อทั้งหมดย้ายไปอยู่ในประวัติการสั่งซื้อ
    if (S.shopping.length && !confirm(T(`ยืนยันสั่งซื้อยาทั้งหมด ${S.shopping.length} รายการหรือไม่`))) return;
    await api("order_save", { title: sheetTitle() || T(DEFAULT_TITLE), symptoms: ui.symptoms, health: healthNote() });
    Object.assign(ui, { title: null, symptoms: "", health: null, page: "6" });
    await refresh();
    scrollTo(0, 0);
  },
  orderCancel: (id) => confirm(T(`ยกเลิกคำสั่งซื้อ ${id} หรือไม่`)) && act("order_cancel", { id }),
  pickCab: () => { ui.picks = S.cabinet.map((i) => medName(i[N])?.number).filter(Boolean); ui.report = null; render(); },
  pickShop: () => { ui.picks = S.shopping.map((i) => medName(i[N])?.number).filter(Boolean); ui.report = null; render(); },
  pickClear: () => { ui.picks = []; ui.report = null; render(); },
  check: async () => { ui.report = await api("check", { numbers: ui.picks }); render(); $("main").lastElementChild.scrollIntoView({ behavior: "smooth" }); },
  rxAdd: () => { const n = Number($("#rxPick").value); if (ui.rx.some((r) => r.number === n)) return toast("สั่งยานี้ไปแล้ว", true); ui.rx.push({ number: n, qty: 10, usage: "" }); return precheck(); },
  rxDel: (id) => { ui.rx = ui.rx.filter((r) => r.number !== Number(id)); return precheck(); },
};
document.addEventListener("click", async (e) => {
  if (!e.target.closest("#bell")) closeBell();
  const el = e.target.closest("[data-act]");
  if (!el) return;
  try { await actions[el.dataset.act](el.dataset.id, el); } catch (err) { toast(err.message, true); }
});

// ==================== การส่งฟอร์ม ====================
const readFile = (file) => new Promise((done, fail) => { const r = new FileReader(); r.onload = () => done(r.result); r.onerror = () => fail(new Error("อ่านรูปไม่ได้")); r.readAsDataURL(file); });
const forms = {
  login: async (d) => { ui.email = d.email; await api("login", { ...d, role: ui.role }); ui.page = "0"; await refresh(); },
  register: async (d) => { await api("register", d); ui.auth = "login"; ui.role = "คนไข้"; ui.email = d.email; render(); },
  forgot: async (d) => { ui.otp = (await api("forgot", d)).otp; ui.email = d.email; ui.auth = "reset"; render(); },
  reset: async (d) => { await api("reset", { ...d, email: ui.email }); ui.otp = ""; ui.auth = "login"; render(); },
  onboarding: async (d, form) => {
    const sections = {};
    form.querySelectorAll("[data-kind]").forEach((box) => {
      const items = [...box.querySelectorAll("[data-row]")].map((r) => ({ name: r.querySelector('[data-h="name"]').value, detail: r.querySelector('[data-h="detail"]')?.value || "" })).filter((x) => x.name.trim() || x.detail.trim());
      sections[box.dataset.kind] = { none: box.querySelector("[data-none]").checked, items };
    });
    await act("onboarding", { sections });
  },
  topsearch: (d) => { Object.assign(ui, { q: d.q.trim(), cat: "", route: "", risk: "", page: "1" }); render(); scrollTo(0, 0); },
  shopping: (d) => act("shopping_add", d),
  cabinet: async (d) => {
    const file = d.image;
    if (file && file.size > 5 * 1024 * 1024) throw new Error("รูปต้องไม่เกิน 5 MB");
    d.image = file && file.size ? await readFile(file) : "";
    ui.cab = "have";
    await act("cabinet_save", d);
  },
  medicine: (d) => act("add_medicine", d),
  health: async (d) => { ui.health = null; await act("health_add", d); },
  treat: async (d) => {
    await api("treat", { email: ui.patient.email, symptom: d.symptom, diagnosis: d.diagnosis, advice: d.advice, drugs: ui.rx, confirm: d.confirm === "on" });
    S = await api("state");
    await loadPatient(ui.patient.email);
  },
};
document.addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target, button = form.querySelector("button:not([type=button])");
  button.disabled = true;
  try { await forms[form.dataset.form](Object.fromEntries(new FormData(form)), form); } catch (err) { toast(err.message, true); }
  button.disabled = false;
});
document.addEventListener("input", (e) => {
  const d = e.target.dataset;
  if (d.filter) { ui[d.filter] = e.target.value; d.filter === "missCat" ? render() : drawResults(); }
  if (d.sheet) { ui[d.sheet] = e.target.value; drawSheet(); }
  if (d.pick) { const n = Number(d.pick); ui.picks = e.target.checked ? [...ui.picks, n] : ui.picks.filter((x) => x !== n); }
  if (d.rx) ui.rx.find((r) => r.number === Number(d.id))[d.rx] = e.target.value;
  if (d.keep) (ui.form ||= {})[d.keep] = e.target.value;
  if ("none" in d) e.target.closest("[data-kind]").querySelectorAll("[data-h]").forEach((x) => { x.disabled = e.target.checked; });
});
document.addEventListener("change", async (e) => {
  const d = e.target.dataset;
  try {
    if (d.note !== undefined) await setShop(inShop(d.note), { note: e.target.value });
    if (d.patient !== undefined) await loadPatient(e.target.value);
  } catch (err) { toast(err.message, true); }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeBell(); });
applyLanguage();
refresh().catch((err) => { render(); toast(err.message, true); });

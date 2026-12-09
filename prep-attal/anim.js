const tl = gsap.timeline({ paused: true });
const E = "expo.out";
const N = DATA.S.length;
// background drift (deterministic)
tl.to("#glow", { x: 160, y: 90, duration: 24, ease: "sine.inOut", repeat: Math.ceil(DATA.TOTAL / 24), yoyo: true }, 0);
tl.to("#dots", { x: 48, y: 48, duration: 12, ease: "none", repeat: Math.ceil(DATA.TOTAL / 12) }, 0);

// Ken Burns on background photos
(DATA.BGI||[]).forEach(([n,a,d],k)=>{ const z = k%2 ? [1.14,1.0] : [1.0,1.14]; const x = k%3===0 ? [-30,30] : (k%3===1 ? [30,-30] : [0,0]);
  tl.fromTo("#bi"+n, {scale:z[0], x:x[0]}, {scale:z[1], x:x[1], duration:d, ease:"none"}, a);
  tl.fromTo("#bi"+n, {opacity:0}, {opacity:1, duration:0.35, ease:"power1.out"}, a); });
// character layouts
const LAY = DATA.VERT ? {
  dlg: { awa: { x: 20, y: 1295, scale: 1.25 }, yao: { x: 560, y: 1295, scale: 1.25 } },
  nar: { awa: { x: 110, y: 1445, scale: 0.95 }, yao: { x: 590, y: 1445, scale: 0.95 } },
} : {
  dlg: { awa: { x: 30, y: 382, scale: 1.4 }, yao: { x: 1330, y: 382, scale: 1.4 } },
  nar: { awa: { x: 1318, y: 732, scale: 0.7 }, yao: { x: 1598, y: 732, scale: 0.7 } },
};
gsap.set("#awa", LAY[DATA.LAY[0]].awa); gsap.set("#yao", LAY[DATA.LAY[0]].yao);
for (let i = 1; i < N; i++) {
  if (DATA.LAY[i] !== DATA.LAY[i - 1]) {
    const L = LAY[DATA.LAY[i]];
    tl.to("#awa", Object.assign({ duration: 0.45, ease: "power3.inOut" }, L.awa), DATA.S[i] - 0.15);
    tl.to("#yao", Object.assign({ duration: 0.45, ease: "power3.inOut" }, L.yao), DATA.S[i] - 0.15);
  }
}

function reveal(sel, t, st) { tl.fromTo(sel, { yPercent: 110 }, { yPercent: 0, duration: 0.6, ease: E, stagger: st || 0.1 }, t); }
function pop(sel, t, st) { tl.fromTo(sel, { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "back.out(1.8)", stagger: st || 0.12 }, t); }
function slide(sel, t, st) { tl.fromTo(sel, { x: -90, opacity: 0 }, { x: 0, opacity: 1, duration: 0.5, ease: E, stagger: st || 0.12 }, t); }
function fnum(v, dec) { return v.toLocaleString("fr-FR", { minimumFractionDigits: dec, maximumFractionDigits: dec }); }

for (let i = 0; i < N; i++) {
  const id = "#s" + (i + 1), t = DATA.S[i] + 0.05, k = DATA.K[i], vd = DATA.VD[i];
  const q = (s) => id + " " + s;
  if (k === "title") {
    slide(q(".kicker"), t);
    reveal(q(".line > span"), t + 0.1, 0.12);
    tl.fromTo(q(".sub"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: E }, t + 0.6);
  } else if (k === "chapter") {
    slide(q(".kicker"), t);
    tl.fromTo(q(".cnum"), { scale: 0.4, opacity: 0, rotation: -12 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.7, ease: "back.out(1.6)" }, t);
    reveal(q(".line > span"), t + 0.25);
    tl.to(q(".cbar"), { width: 900, duration: 1.2, ease: "power3.out" }, t + 0.4);
  } else if (k === "counter") {
    const el = document.querySelector(q(".cnt")); const txt = el.textContent;
    const m = txt.match(/[\d\s]*\d(?:,\d+)?/);
    if (m) {
      const raw = m[0]; const val = parseFloat(raw.replace(/\s/g, "").replace(",", "."));
      const dec = (raw.split(",")[1] || "").length; const pre = txt.slice(0, m.index), post = txt.slice(m.index + raw.length);
      const o = { v: 0 };
      tl.to(o, { v: val, duration: Math.min(1.8, vd * 0.5), ease: "power3.out", onUpdate: () => { el.textContent = pre + fnum(o.v, dec) + post; } }, t + 0.2);
      tl.call(() => { el.textContent = pre + fnum(0, dec) + post; }, null, t);
    }
    pop(q(".cval"), t);
    tl.fromTo(q(".clab"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: E }, t + 0.5);
    tl.fromTo(q(".stamp"), { scale: 1.8, opacity: 0, rotation: -10 }, { scale: 1, opacity: 1, rotation: -3, duration: 0.45, ease: "back.out(2)" }, t + Math.min(2.2, vd * 0.6));
  } else if (k === "list") {
    slide(q(".kicker"), t);
    const items = document.querySelectorAll(q(".item"));
    const step = Math.max(0.5, (vd - 0.8) / Math.max(1, items.length));
    items.forEach((it, n) => { tl.fromTo(it, { x: -120, opacity: 0 }, { x: 0, opacity: 1, duration: 0.5, ease: E }, t + 0.3 + n * step);
      tl.fromTo(it.querySelector(".num"), { scale: 0 }, { scale: 1, duration: 0.4, ease: "back.out(2.5)" }, t + 0.4 + n * step); });
  } else if (k === "compare") {
    slide(q(".kicker"), t);
    tl.fromTo(q(".card.g"), { x: -200, opacity: 0 }, { x: 0, opacity: 1, duration: 0.6, ease: E }, t + 0.2);
    pop(q(".vs"), t + 0.8);
    tl.fromTo(q(".card.n"), { x: 200, opacity: 0 }, { x: 0, opacity: 1, duration: 0.6, ease: E }, t + Math.min(vd * 0.55, 4.5));
    tl.fromTo(q(".qm"), { rotation: -20 }, { rotation: 20, duration: 0.6, yoyo: true, repeat: 5, ease: "sine.inOut" }, t + Math.min(vd * 0.55, 4.5) + 0.4);
  } else if (k === "bars") {
    slide(q(".kicker"), t);
    const rows = document.querySelectorAll(q(".brow"));
    const step = Math.max(0.35, Math.min(1.6, (vd - 1) / rows.length));
    rows.forEach((r, n) => { tl.fromTo(r, { opacity: 0, x: -80 }, { opacity: 1, x: 0, duration: 0.45, ease: E }, t + 0.2 + n * step);
      tl.to(r.querySelector(".bf"), { width: r.querySelector(".bf").dataset.w + "%", duration: 1.0, ease: "power3.out" }, t + 0.35 + n * step); });
  } else if (k === "grid") {
    slide(q(".kicker"), t);
    const rows = document.querySelectorAll(q(".grow"));
    const step = Math.min(1.9, (vd - 1.6) / rows.length);
    rows.forEach((r, n) => { tl.fromTo(r, { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.35, ease: E }, t + 1.0 + n * step);
      tl.to(r.querySelector(".gf"), { width: r.querySelector(".gf").dataset.w + "%", duration: 0.8, ease: "power3.out" }, t + 1.1 + n * step); });
    pop(q(".gtot"), t + vd - 0.2);
  } else if (k === "map") {
    slide(q(".kicker"), t); tl.fromTo(q(".msub"), { opacity: 0 }, { opacity: 1, duration: 0.5 }, t + 0.3);
    tl.fromTo(q(".cty"), { opacity: 0, scale: 0.9, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.6, ease: E, stagger: 0.06 }, t + 0.2);
    tl.fromTo(q(".lk"), { strokeDashoffset: 400, opacity: 0 }, { strokeDashoffset: 0, opacity: 1, duration: 1.4, ease: "power2.out", stagger: 0.2 }, t + 1.2);
    pop(q(".dot"), t + 1.6, 0.15);
    tl.fromTo(q(".civd"), { scale: 1, transformOrigin: "50% 50%" }, { scale: 1.6, duration: 0.6, yoyo: true, repeat: Math.floor(vd / 0.6), ease: "sine.inOut" }, t + 1.0);
    tl.fromTo(q(".ml"), { opacity: 0 }, { opacity: 1, duration: 0.4, stagger: 0.08 }, t + 0.8);
    slide(q(".micons span"), t + 2.5, 0.35);
  } else if (k === "verdict") {
    slide(q(".kicker"), t);
    tl.fromTo(q(".vword"), { scale: 2.6, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -4, duration: 0.5, ease: "back.out(1.7)" }, t + 0.45);
    tl.fromTo(q(".vword"), { x: -8 }, { x: 8, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }, t + 0.95);
    tl.fromTo(q(".vsub"), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: E }, t + 1.2);
  } else if (k === "mapE") {
    slide(q(".kicker"), t); tl.fromTo(q(".msub"), { opacity: 0 }, { opacity: 1, duration: 0.5 }, t + 0.3);
    tl.fromTo(q(".emap"), { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.7, ease: E }, t + 0.2);
    tl.fromTo(q(".ecty.eup, " + id + " .ecty.eum"), { opacity: 0.15 }, { opacity: 1, duration: 0.5, stagger: Math.min(1.4, vd / 9) }, t + 0.9);
    tl.fromTo(q(".elab"), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, stagger: Math.min(1.4, vd / 9) }, t + 1.1);
    tl.fromTo(q(".eleg"), { x: -100, opacity: 0 }, { x: 0, opacity: 1, duration: 0.45, ease: E, stagger: Math.min(1.4, vd / 9) }, t + 1.0);
    tl.fromTo(q(".efr"), { strokeWidth: 3 }, { strokeWidth: 10, duration: 0.5, yoyo: true, repeat: Math.floor(vd / 0.5), ease: "sine.inOut" }, t + 1.2);
  } else if (k === "dialog") {
    tl.fromTo(q(".bubble"), { scale: 0.3, opacity: 0, transformOrigin: DATA.W[i] === "A" ? "10% 100%" : "90% 100%" }, { scale: 1, opacity: 1, duration: 0.5, ease: "back.out(2)" }, t + 0.1);
    tl.to(q(".bubble"), { rotation: DATA.W[i] === "A" ? -1.5 : 1.5, duration: 0.9, yoyo: true, repeat: Math.max(1, Math.floor(vd / 0.9)), ease: "sine.inOut" }, t + 0.6);
  }
}

// characters driven per frame from the voice envelope
const C = {};
["awa", "yao"].forEach((n) => { const r = document.getElementById(n); C[n] = { bob: r.querySelector(".bob"), head: r.querySelector(".head"), eyes: r.querySelector(".eyes"), pup: r.querySelector(".pup"), mouth: r.querySelector(".mouth"), arm: r.querySelector(".arm") }; });
function sceneAt(t) { let lo = 0, hi = N - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (DATA.S[m] <= t) lo = m; else hi = m - 1; } return lo; }
function lvl(i, t) { const e = DATA.ENV[i]; const f = Math.floor((t - DATA.VS[i]) * 30); if (f < 0 || f >= e.length) return -1; return +e[f] / 9; }
function smooth(i, t) { let s = 0, c = 0; for (let d = -4; d <= 4; d++) { const v = lvl(i, t + d / 30); if (v >= 0) { s += v; c++; } } return c ? s / c : 0; }
function drive(t) {
  const i = sceneAt(t);
  ["awa", "yao"].forEach((n, ci) => {
    const me = n === "awa" ? "A" : "Y"; const c = C[n];
    const talking = DATA.W[i] === me && t >= DATA.VS[i] && t <= DATA.VS[i] + DATA.VD[i];
    const lv = talking ? Math.max(0, lvl(i, t)) : 0; const sm = talking ? smooth(i, t) : 0;
    c.mouth.setAttribute("ry", (3 + lv * 17).toFixed(1));
    c.mouth.setAttribute("rx", (24 - lv * 4).toFixed(1));
    const ph = t * (ci ? 1.13 : 1);
    const headRot = talking ? Math.sin(ph * 4.2) * 3.5 + sm * 3 : Math.sin(ph * 0.9) * 1.6 + (Math.sin(ph * 0.37) > 0.92 ? 4 : 0);
    const headY = talking ? -sm * 6 + Math.sin(ph * 8) * 1.5 : Math.sin(ph * 1.3) * 2;
    c.head.setAttribute("transform", `translate(0 ${headY.toFixed(1)}) rotate(${headRot.toFixed(2)} 200 320)`);
    c.bob.setAttribute("transform", `translate(0 ${(talking ? -sm * 5 : Math.sin(ph * 1.6) * 2.5).toFixed(1)})`);
    // blink
    const per = ci ? 4.3 : 3.7, bt = (t + ci * 1.7) % per; const bs = bt < 0.14 ? 0.12 : 1;
    c.eyes.setAttribute("transform", `translate(0 214) scale(1 ${bs}) translate(0 -214)`);
    // look at the speaker
    const other = DATA.W[i] !== me; const look = other ? (n === "awa" ? 5 : -5) : Math.sin(ph * 0.6) * 2;
    c.pup.setAttribute("transform", `translate(${look.toFixed(1)} 0)`);
    // gestures
    let a = 100;
    if (talking) { const g = Math.sin((t - DATA.VS[i]) * 2.0 + ci); const r = Math.min(1, Math.max(0, (g + 0.1) / 0.45)); const rs = r * r * (3 - 2 * r);
      a = 100 - rs * (88 + sm * 20) + rs * Math.sin(t * 6) * 4; }
    c.arm.setAttribute("transform", `rotate(${(n === "awa" ? a : -a).toFixed(1)} ${n === "awa" ? 300 : 100} 520)`);
  });
}
const P = { t: 0 };
tl.to(P, { t: DATA.TOTAL, duration: DATA.TOTAL, ease: "none", onUpdate: () => drive(P.t) }, 0);
drive(0);
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
tl.seek(0);

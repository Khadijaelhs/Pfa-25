/* Civitas — interface de pilotage des services publics */
"use strict";

/* ------------------------------------------------------------------ icônes */
const I = {
  home: '<path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  brain: '<path d="M9 3a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 3h1V3z"/><path d="M15 3a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 3h-1V3z"/>',
  bell: '<path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10 20a2 2 0 0 0 4 0"/>',
  sliders: '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
  map: '<path d="M9 4l-6 2v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
  db: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v4h16v-4"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
  logout: '<path d="M15 4h4v16h-4M10 17l5-5-5-5M15 12H3"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
  pin: '<path d="M12 22s7-6.5 7-12a7 7 0 1 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
  eau: '<path d="M12 3s7 7.5 7 12a7 7 0 0 1-14 0c0-4.5 7-12 7-12z"/>',
  electricite: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  gaz: '<path d="M12 22c4 0 7-3 7-7 0-5-5-7-5-12-3 2-4 5-4 7-1-1-2-2-2-4-2 2-3 5-3 9 0 4 3 7 7 7z"/>',
  dechets: '<path d="M7 7l3-4h4l3 4M4 7h16M6 7l1 14h10l1-14"/><path d="M10 11v6M14 11v6"/>',
  citoyens: '<path d="M21 12a8 8 0 0 1-12 7l-5 1 1-4a8 8 0 1 1 16-4z"/><path d="M8 11h8M8 14h5"/>',
  leaf: '<path d="M5 19c0-9 6-15 16-15 0 10-6 16-15 16"/><path d="M5 19c3-4 6-7 10-9"/>',
  warn: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h0"/>',
  check: '<circle cx="12" cy="12" r="10"/><path d="M7 12l3 3 7-7"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 11v6M12 7h0"/>',
  download: '<path d="M12 4v12M7 11l5 5 5-5"/><path d="M4 20h16"/>',
  refresh: '<path d="M20 11a8 8 0 1 0-2 6M20 4v7h-7"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
};
const ico = (name, cls = "") => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${I[name] || ""}</svg>`;

const CAT = {
  eau: { color: "#2f7cf6", bg: "#e6f0ff", icon: "eau" },
  electricite: { color: "#f59e0b", bg: "#fff3dc", icon: "electricite" },
  gaz: { color: "#8b5cf6", bg: "#efe9ff", icon: "gaz" },
  dechets: { color: "#16a34a", bg: "#e3f6e8", icon: "dechets" },
  citoyens: { color: "#0ea5a4", bg: "#dff6f5", icon: "citoyens" },
};
const LV = { "Bas": "#60a5fa", "Normal": "#22c55e", "Élevé": "#f59e0b", "Critique": "#ef4444" };
const LEVELS = ["Bas", "Normal", "Élevé", "Critique"];
const PERIOD = { W: ["semaine", "semaines"], M: ["mois", "mois"], A: ["an", "ans"] };

const BRAND = `<svg viewBox="0 0 120 70" fill="none">
  <path d="M8 62h104" stroke="#3b82f6" stroke-width="2"/>
  <rect x="16" y="34" width="10" height="28" rx="1" fill="#2f7cf6"/><rect x="28" y="22" width="12" height="40" rx="1" fill="#60a5fa"/>
  <rect x="42" y="8" width="13" height="54" rx="1" fill="#93c5fd"/><path d="M48.5 2v6" stroke="#93c5fd" stroke-width="2"/>
  <rect x="57" y="18" width="12" height="44" rx="1" fill="#3b82f6"/><rect x="71" y="28" width="11" height="34" rx="1" fill="#60a5fa"/>
  <rect x="84" y="38" width="10" height="24" rx="1" fill="#2f7cf6"/>
  <path d="M6 62c0-10 6-15 12-15 0 7-5 13-12 15z" fill="#22c55e"/><path d="M114 62c0-10-6-15-12-15 0 7 5 13 12 15z" fill="#22c55e"/>
  <path d="M96 62c0-7 4-10 8-10 0 5-3 9-8 10z" fill="#4ade80"/>
</svg><div class="name">Civitas</div><div class="sub">Pilotage des services publics</div>`;

const SKYLINE = `<svg class="skyline" viewBox="0 0 700 170" preserveAspectRatio="xMaxYMax slice">
  <defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fa9d6"/><stop offset="1" stop-color="#4a77a8"/></linearGradient>
  <linearGradient id="bld" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2e3cf"/><stop offset="1" stop-color="#d9c3a5"/></linearGradient></defs>
  <rect x="0" y="140" width="700" height="30" fill="url(#sea)" opacity=".85"/>
  <g fill="url(#bld)" opacity=".95">
    <rect x="160" y="96" width="34" height="46"/><rect x="198" y="84" width="26" height="58"/><rect x="228" y="104" width="40" height="38"/>
    <rect x="272" y="70" width="22" height="72"/><rect x="298" y="92" width="44" height="50"/><rect x="346" y="60" width="18" height="82"/>
    <rect x="368" y="100" width="54" height="42"/><rect x="426" y="20" width="22" height="122"/><path d="M426 20l11-14 11 14z"/>
    <rect x="452" y="88" width="80" height="54"/><path d="M452 88q40-30 80 0z"/><rect x="536" y="98" width="38" height="44"/>
    <rect x="578" y="76" width="26" height="66"/><rect x="608" y="94" width="40" height="48"/><rect x="652" y="82" width="30" height="60"/>
  </g>
  <g fill="#b99a75" opacity=".55"><rect x="430" y="40" width="4" height="8"/><rect x="440" y="40" width="4" height="8"/><rect x="430" y="60" width="4" height="8"/><rect x="440" y="60" width="4" height="8"/></g>
  <g fill="#22a06b" opacity=".75"><circle cx="150" cy="138" r="9"/><circle cx="560" cy="138" r="8"/><circle cx="690" cy="136" r="10"/></g>
</svg>`;

const GREEN_DECO = `<svg class="deco" viewBox="0 0 300 200" preserveAspectRatio="xMaxYMax meet">
  <circle cx="120" cy="190" r="70" fill="#bde3c7"/><path d="M80 160c15-10 30-5 40 5s25 10 35 0" stroke="#7cc492" stroke-width="6" fill="none"/>
  <g fill="#9fc6e6"><rect x="190" y="70" width="22" height="120"/><rect x="216" y="40" width="26" height="150"/><rect x="246" y="90" width="20" height="100"/><rect x="270" y="60" width="24" height="130"/></g>
  <g fill="#4caf6e"><circle cx="185" cy="170" r="16"/><circle cx="262" cy="176" r="14"/><circle cx="296" cy="170" r="18"/></g>
  <path d="M150 60c0-22 18-36 40-36 0 22-18 36-40 36z" fill="#58b874"/><path d="M150 60l20-20" stroke="#2f8f4e" stroke-width="3"/>
</svg>`;

/* ------------------------------------------------------------------ format */
const nf = (v, d = 0) => (v === null || v === undefined || isNaN(v)) ? "—" : Number(v).toLocaleString("fr-FR", { maximumFractionDigits: d });
const fv = v => (v === null || v === undefined) ? "—" : nf(v, Math.abs(v) >= 100 ? 0 : 1);
const MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
function fd(iso, freq) {
  const d = new Date(iso + "T00:00:00");
  if (freq === "A") return String(d.getFullYear());
  if (freq === "M") return `${MOIS[d.getMonth()]} ${d.getFullYear()}`;
  return `${d.getDate()} ${MOIS[d.getMonth()]} ${d.getFullYear()}`;
}
const fdShort = (iso, freq) => freq === "W" ? fd(iso, "W").replace(/ \d{4}$/, "") : fd(iso, freq);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const lvTag = l => l ? `<span class="lv lv-${l}">${l}</span>` : "";
function delta(v, suffix = "vs période préc.") {
  if (v === null || v === undefined) return `<span class="neutral">—</span>`;
  const cls = v > 0.05 ? "up" : v < -0.05 ? "down" : "neutral";
  const arrow = v > 0.05 ? "↗" : v < -0.05 ? "↘" : "→";
  return `<span class="${cls}">${arrow} ${v > 0 ? "+" : ""}${nf(v, 1)} %</span> ${suffix}`;
}
const periodWord = (freq, n) => n > 1 ? PERIOD[freq][1] : PERIOD[freq][0];

/* ------------------------------------------------------------------ app */
const App = {
  s: { user: null, cities: [], cityId: null, ov: null, charts: [], maps: [], detail: {} },

  async init() {
    document.querySelectorAll("[data-brand]").forEach(el => (el.innerHTML = BRAND));
    document.getElementById("search-ico").innerHTML = ico("search");
    document.getElementById("pin-ico").innerHTML = ico("pin");
    document.getElementById("bell-ico").innerHTML = ico("bell");
    document.getElementById("logout").innerHTML = ico("logout") + " Se déconnecter";
    document.getElementById("slogan").innerHTML = `${ico("leaf")} Ensemble pour une ville durable et bien gérée`.replace("<svg", '<svg style="width:16px;height:16px;vertical-align:-3px;color:#4ade80"')
      + `<svg viewBox="0 0 200 70"><g fill="#2b5c94"><rect x="20" y="30" width="16" height="40"/><rect x="40" y="18" width="18" height="52"/><rect x="62" y="36" width="14" height="34"/><rect x="80" y="6" width="12" height="64"/><path d="M80 6l6-6 6 6z"/><rect x="96" y="26" width="34" height="44"/><path d="M96 26q17-14 34 0z"/><rect x="134" y="34" width="18" height="36"/><rect x="156" y="22" width="16" height="48"/></g><g fill="#fcd34d" opacity=".7"><rect x="44" y="26" width="3" height="3"/><rect x="51" y="34" width="3" height="3"/><rect x="100" y="40" width="3" height="3"/><rect x="110" y="48" width="3" height="3"/><rect x="160" y="30" width="3" height="3"/></g></svg>`;
    document.getElementById("logout").onclick = () => { API.logout(); location.hash = ""; this.showLogin(); };
    document.getElementById("login-form").onsubmit = e => this.onLogin(e);
    document.getElementById("city-select").onchange = e => this.setCity(e.target.value);
    document.getElementById("bell").onclick = () => (location.hash = "#/classification");
    this.bindSearch();
    window.addEventListener("hashchange", () => this.route());
    window.addEventListener("resize", () => this.s.charts.forEach(c => c.resize()));

    if (API.demo) {
      const b = document.getElementById("demo-banner");
      b.classList.remove("hidden");
      b.innerHTML = `<b>Mode démonstration</b> — instantané des vraies réponses de l'API (données réelles, modèles entraînés le ${esc(window.CIVITAS_DEMO["/api/health"]?.entrainement?.slice(0, 10) || "")}). Les fonctions d'administration nécessitent l'application installée.`;
      return this.start({ login: "demo", nom: "Khadija El Hassani", role: "admin" });
    }
    if (API.token()) {
      try { const me = await API.get("/api/me"); return this.start(me); } catch (e) { /* jeton invalide */ }
    }
    this.showLogin();
  },

  showLogin() {
    document.getElementById("app-view").classList.add("hidden");
    document.getElementById("login-view").classList.remove("hidden");
  },

  async onLogin(e) {
    e.preventDefault();
    const f = new FormData(e.target);
    const err = document.getElementById("login-err");
    err.textContent = "";
    try {
      const d = await API.login(f.get("login"), f.get("password"));
      this.start({ login: d.utilisateur.login, nom: d.utilisateur.nom, role: d.utilisateur.role });
    } catch (ex) { err.textContent = ex.message; }
  },

  async start(user) {
    this.s.user = user;
    document.getElementById("login-view").classList.add("hidden");
    document.getElementById("app-view").classList.remove("hidden");
    document.getElementById("user-name").textContent = user.nom;
    document.getElementById("user-role").textContent = user.role === "admin" ? "Administratrice / administrateur" : "Agent municipal";
    document.getElementById("avatar").textContent = user.nom.split(" ").map(x => x[0]).join("").slice(0, 2).toUpperCase();
    this.renderNav();
    this.s.cities = await API.get("/api/cities");
    const sel = document.getElementById("city-select");
    const groups = {};
    this.s.cities.forEach(c => (groups[c.pays] = groups[c.pays] || []).push(c));
    sel.innerHTML = Object.entries(groups).map(([p, cs]) =>
      `<optgroup label="${esc(p)}">${cs.map(c => `<option value="${c.id}">${esc(c.nom)}</option>`).join("")}</optgroup>`).join("");
    const saved = Store.get("civitas_city");
    await this.setCity(this.s.cities.some(c => c.id === saved) ? saved : "new-york", false);
    this.route();
  },

  renderNav() {
    const items = [["accueil", "home", "Accueil"], ["previsions", "brain", "Prévisions IA"], ["classification", "bell", "Classification & alertes"],
      ["scenarios", "sliders", "Scénarios"], ["carte", "map", "Carte des villes"], ["modeles", "db", "Données & modèles"]];
    if (this.s.user.role === "admin") items.push(["import", "upload", "Importer des données"]);
    items.push(["compte", "user", "Mon compte"]);
    document.getElementById("nav").innerHTML = items.map(([id, ic, label]) =>
      `<a href="#/${id}" data-page="${id}">${ico(ic)}<span>${label}</span></a>`).join("");
  },

  async setCity(id, rerender = true) {
    this.s.cityId = id;
    this.s.detail = {};
    Store.set("civitas_city", id);
    document.getElementById("city-select").value = id;
    this.s.ov = await API.get(`/api/cities/${id}`);
    const imp = this.s.ov.alertes.filter(a => a.gravite === "important").length;
    const b = document.getElementById("bell-count");
    b.textContent = imp; b.classList.toggle("hidden", !imp);
    if (rerender) this.route();
  },

  async detail(sid, horizon) {
    const k = `${sid}|${horizon || ""}`;
    if (!this.s.detail[k]) {
      this.s.detail[k] = await API.get(`/api/cities/${this.s.cityId}/services/${sid}` + (horizon ? `?horizon=${horizon}` : ""));
    }
    return this.s.detail[k];
  },

  params() { return new URLSearchParams((location.hash.split("?")[1]) || ""); },

  cleanup() {
    this.s.charts.forEach(c => c.dispose()); this.s.charts = [];
    this.s.maps.forEach(m => m.remove()); this.s.maps = [];
  },

  chart(el, option) {
    const c = echarts.init(typeof el === "string" ? document.getElementById(el) : el, null, { renderer: "canvas" });
    c.setOption(Object.assign({ textStyle: { fontFamily: "Inter, system-ui, sans-serif" }, animationDuration: 500 }, option));
    this.s.charts.push(c);
    return c;
  },

  async route() {
    if (!this.s.ov) return;
    const page = (location.hash.replace(/^#\//, "").split("?")[0]) || "accueil";
    document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("active", a.dataset.page === page));
    this.cleanup();
    const el = document.getElementById("page");
    el.innerHTML = `<div class="loading">Chargement…</div>`;
    const fn = Pages[page] || Pages.accueil;
    try { await fn.call(Pages, el); } catch (e) { el.innerHTML = `<div class="card"><b>Erreur :</b> ${esc(e.message)}</div>`; console.error(e); }
  },

  toast(msg, ms = 4000) {
    const t = document.createElement("div");
    t.className = "toast"; t.textContent = msg; document.body.appendChild(t);
    setTimeout(() => t.remove(), ms);
  },

  bindSearch() {
    const inp = document.getElementById("search"), box = document.getElementById("search-results");
    inp.oninput = () => {
      const q = inp.value.trim().toLowerCase();
      if (q.length < 2) { box.classList.add("hidden"); return; }
      const res = [];
      this.s.cities.filter(c => c.nom.toLowerCase().includes(q) || c.pays.toLowerCase().includes(q))
        .forEach(c => res.push({ t: c.nom, s: c.pays, go: () => this.setCity(c.id) }));
      (this.s.ov?.services || []).filter(s => s.label.toLowerCase().includes(q))
        .forEach(s => res.push({ t: s.label, s: "service — " + this.s.ov.nom, go: () => (location.hash = `#/previsions?service=${s.id}`) }));
      [["prévision", "previsions"], ["scénario", "scenarios"], ["alerte", "classification"], ["modèle", "modeles"], ["carte", "carte"]]
        .filter(([w]) => w.startsWith(q.slice(0, 4))).forEach(([w, p]) => res.push({ t: "Page " + w, s: "navigation", go: () => (location.hash = "#/" + p) }));
      box.innerHTML = res.slice(0, 8).map((r, i) => `<div data-i="${i}"><span>${esc(r.t)}</span><small>${esc(r.s)}</small></div>`).join("") || `<div><small>Aucun résultat</small></div>`;
      box.classList.remove("hidden");
      box.querySelectorAll("[data-i]").forEach(d => (d.onclick = () => { res[+d.dataset.i].go(); box.classList.add("hidden"); inp.value = ""; }));
    };
    inp.onblur = () => setTimeout(() => box.classList.add("hidden"), 200);
  },

  /* Choisit le service « principal » : d'abord les séries les plus fines */
  services(freqs = ["W", "M", "A"]) {
    const order = { W: 0, M: 1, A: 2 };
    return [...this.s.ov.services].filter(s => freqs.includes(s.freq)).sort((a, b) => order[a.freq] - order[b.freq]);
  },
};

/* ------------------------------------------------------------------ graphiques communs */
function forecastOption(d, opts = {}) {
  const freq = d.service.freq;
  const hist = d.historique.slice(-(opts.histN || d.historique.length));
  const cat = CAT[d.service.category] || CAT.citoyens;
  const xs = [...hist.map(h => h.date), ...d.prevision.map(p => p.date)];
  const nH = hist.length;
  const histData = [...hist.map(h => h.valeur), ...d.prevision.map(() => null)];
  const fcData = [...hist.map((h, i) => (i === nH - 1 ? h.valeur : null)), ...d.prevision.map(p => p.valeur)];
  const lo = [...hist.map(() => null), ...d.prevision.map(p => p.bas)];
  const band = [...hist.map(() => null), ...d.prevision.map(p => p.haut - p.bas)];
  const lvMap = Object.fromEntries(d.niveaux_prevus.map(l => [l.date, l.niveau]));
  return {
    grid: { left: 58, right: 18, top: 40, bottom: 36 },
    tooltip: {
      trigger: "axis",
      formatter: ps => {
        const date = ps[0].axisValue;
        const p = d.prevision.find(x => x.date === date);
        const h = hist.find(x => x.date === date);
        let s = `<b>${fd(date, freq)}</b><br>`;
        if (h) s += `Observé : <b>${fv(h.valeur)}</b> ${esc(d.service.unit)} ${h.niveau ? lvTag(h.niveau) : ""}`;
        if (p) s += `Prévision : <b>${fv(p.valeur)}</b> ${esc(d.service.unit)}<br>Intervalle : ${fv(p.bas)} – ${fv(p.haut)}<br>${lvMap[date] ? "Niveau prévu : " + lvTag(lvMap[date]) : ""}`;
        return s;
      },
    },
    legend: { top: 0, right: 0, data: [{ name: "Réel", itemStyle: { color: "#2563eb" } }, { name: "Prévision", itemStyle: { color: "#93b4f5" } }, { name: "Intervalle 80 %", itemStyle: { color: cat.color, opacity: .35 } }], icon: "roundRect", itemWidth: 14, itemHeight: 6 },
    xAxis: { type: "category", data: xs, boundaryGap: false, axisLabel: { formatter: v => fdShort(v, freq), color: "#64748b" }, axisLine: { lineStyle: { color: "#cbd5e1" } } },
    yAxis: { type: "value", scale: true, axisLabel: { color: "#64748b", formatter: v => nf(v) }, splitLine: { lineStyle: { color: "#eef2f7" } } },
    series: [
      { name: "Intervalle 80 %", type: "line", data: lo, stack: "band", lineStyle: { opacity: 0 }, symbol: "none", silent: true },
      { name: "Intervalle 80 %", type: "line", data: band, stack: "band", lineStyle: { opacity: 0 }, symbol: "none", areaStyle: { color: cat.color, opacity: 0.12 }, silent: true },
      { name: "Réel", type: "line", data: histData, smooth: true, symbol: "circle", symbolSize: 4, showSymbol: nH < 40, lineStyle: { width: 2.5, color: "#2563eb" }, itemStyle: { color: "#2563eb" },
        areaStyle: opts.area === false ? undefined : { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: "rgba(37,99,235,.18)" }, { offset: 1, color: "rgba(37,99,235,0)" }]) } },
      { name: "Prévision", type: "line", data: fcData, smooth: true, symbolSize: 8,
        lineStyle: { width: 2.5, type: "dashed", color: "#2563eb" },
        itemStyle: { color: p => LV[lvMap[xs[p.dataIndex]]] || "#2563eb", borderColor: "#fff", borderWidth: 2 },
        markLine: { silent: true, symbol: "none", lineStyle: { color: "#94a3b8", type: "dotted" }, label: { formatter: "Aujourd'hui", color: "#64748b", position: "insideStartTop" },
          data: [{ xAxis: hist[nH - 1].date }] } },
    ],
  };
}

function sparkline(el, values, color) {
  App.chart(el, {
    grid: { left: 0, right: 0, top: 4, bottom: 0 }, xAxis: { type: "category", show: false, data: values.map((_, i) => i) },
    yAxis: { type: "value", show: false, scale: true },
    series: [{ type: "line", data: values, smooth: true, symbol: "none", lineStyle: { color, width: 2 },
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: color + "55" }, { offset: 1, color: color + "00" }]) } }],
    animation: false,
  });
}

function alertItem(a) {
  const ic = a.gravite === "important" ? ico("warn") : a.type === "prevision" ? ico("info") : ico("check");
  const color = a.gravite === "important" ? "#dc2626" : a.gravite === "attention" ? "#d97706" : "#2563eb";
  const lbl = { important: "Important", attention: "Attention", info: "Info" }[a.gravite];
  return `<div class="alert"><span style="color:${color}">${ic}</span>
    <div><div class="t">${esc(a.message)}</div><div class="m">${esc(a.service)} · ${a.type === "prevision" ? "prévision" : "observé"}</div></div>
    <div class="meta">${fd(a.date, "W")}<br><span class="pill ${a.gravite}">${lbl}</span></div></div>`;
}

function serviceOptions(list, sel) {
  return list.map(s => `<option value="${s.id}" ${s.id === sel ? "selected" : ""}>${esc(s.label)} (${s.frequence})</option>`).join("");
}

/* ------------------------------------------------------------------ pages */
const Pages = {
  /* ============================== ACCUEIL ============================== */
  async accueil(el) {
    const ov = App.s.ov, u = App.s.user;
    const first = u.nom.split(" ")[0];
    const today = new Date().toLocaleDateString("fr-FR", { day: "2-digit", month: "long", year: "numeric" });
    const svcs = App.services();
    const kpiSvcs = svcs.slice(0, 3);
    const main = svcs[0];

    const kpiHtml = kpiSvcs.map(s => {
      const c = CAT[s.category] || CAT.citoyens;
      return `<div class="card kpi" data-go="${s.id}" style="background:linear-gradient(120deg,#fff 40%,${c.bg} 140%)">
        <div class="ico" style="background:${c.bg};color:${c.color}">${ico(c.icon)}</div>
        <div class="lbl">${esc(s.label)}</div>
        <div class="val">${fv(s.kpi.valeur)}<small>${esc(s.unit)}</small></div>
        <div class="delta">${delta(s.kpi.variation_pct, "vs " + (s.freq === "W" ? "semaine" : s.freq === "M" ? "mois" : "année") + " préc.")}<br><span class="muted">${fd(s.kpi.date, s.freq)}</span></div>
        <div class="spark" id="sp-${s.id}"></div></div>`;
    }).join("") + (ov.durable ? `<div class="card kpi green">
        <div class="ico" style="background:#d1f2db;color:#15803d">${ico("leaf")}</div>
        <div class="lbl">${esc(ov.durable.titre)}</div>
        <div class="val" style="color:#15803d">${esc(ov.durable.valeur)}</div>
        <div class="delta">${esc(ov.durable.texte)}</div></div>` : "")
      + (!ov.durable && kpiSvcs.length < 4 ? `<div class="card kpi green" data-go="${main.id}">
        <div class="ico" style="background:#d1f2db;color:#15803d">${ico("brain")}</div>
        <div class="lbl">Prévision IA — ${esc(main.label)}</div>
        <div class="val" style="color:#15803d;font-size:25px">${fv(main.prochaine.valeur)}<small>${esc(main.unit)}</small></div>
        <div class="delta">${fd(main.prochaine.date, main.freq)} · niveau prévu ${lvTag(main.prochaine.niveau)}</div></div>` : "");

    const sameUnit = new Set(svcs.filter(s => s.freq === main.freq).map(s => s.unit)).size === 1;
    el.innerHTML = `
      <div class="hero">${SKYLINE}
        <h1>Bonjour ${esc(first)} ! 👋</h1>
        <p>Voici un aperçu des services publics de <b>${esc(ov.nom)}</b></p>
        <span class="chip">${ico("pin")} ${esc(ov.nom)}, ${esc(ov.pays)} &nbsp;•&nbsp; ${today}</span>
      </div>
      <div class="grid kpis">${kpiHtml}</div>
      <div class="grid row2">
        <div class="card">
          <div class="card-head"><h3>${ico("chart")} Activité des services</h3>
            <div class="tabs" id="range-tabs"></div></div>
          <div class="sub" id="act-sub"></div>
          <div class="chart" id="act-chart"></div>
        </div>
        <div class="card">
          <div class="card-head"><h3>${ico("pin")} Carte de la ville</h3><button class="link" onclick="location.hash='#/carte'">Toutes les villes →</button></div>
          <div class="map" id="mini-map"></div>
        </div>
        <div class="grid" style="gap:18px">
          <div class="card">
            <div class="card-head"><h3>${ico("db")} Mes services</h3></div>
            <div class="services-grid">
              <button class="svc-btn" onclick="location.hash='#/previsions'"><span class="ico" style="background:#e6f0ff;color:#2f7cf6">${ico("brain")}</span>Suivre les prévisions</button>
              <button class="svc-btn" onclick="location.hash='#/scenarios'"><span class="ico" style="background:#fff3dc;color:#f59e0b">${ico("sliders")}</span>Simuler un scénario</button>
              <button class="svc-btn" onclick="location.hash='#/classification'"><span class="ico" style="background:#e3f6e8;color:#16a34a">${ico("bell")}</span>Niveaux & alertes</button>
              <button class="svc-btn" id="dl-report"><span class="ico" style="background:#efe9ff;color:#8b5cf6">${ico("download")}</span>Télécharger le rapport</button>
            </div>
          </div>
          <div class="card alerts-card">
            <div class="card-head"><h3 style="color:#b91c1c">${ico("bell").replace("<svg", '<svg style="color:#dc2626"')} Alertes récentes
              ${ov.alertes.length ? `<span class="pill important" style="margin:0">${ov.alertes.length}</span>` : ""}</h3>
              <button class="link" onclick="location.hash='#/classification'">Voir tout →</button></div>
            ${ov.alertes.slice(0, 2).map(alertItem).join("") || `<div class="empty">${ico("check").replace("<svg", '<svg style="width:22px;color:#16a34a;vertical-align:-6px"')} Aucune alerte en cours</div>`}
          </div>
        </div>
      </div>
      <div class="grid row3">
        <div class="card">
          <div class="card-head"><div><h3>${ico("brain")} Prévisions IA</h3><div class="sub" id="ia-sub"></div></div>
            <select id="ia-svc" class="tabs" style="padding:6px 10px;border-radius:9px;border:1px solid #e4e9f2">${serviceOptions(svcs, main.id)}</select></div>
          <div class="chart" id="ia-chart"></div>
          <div id="ia-levels" style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px"></div>
        </div>
        ${ov.durable ? `<div class="card green-card">${GREEN_DECO}
          <h3 style="color:#14532d">${ico("leaf").replace("<svg", '<svg style="color:#16a34a"')} Une ville plus verte</h3>
          <div class="big">${esc(ov.durable.valeur)}</div>
          <p>${esc(ov.durable.texte)}</p>
          ${ov.profil_energetique ? `<p style="margin-top:6px"><b>Profil énergétique (K-means) :</b> ${esc(ov.profil_energetique.profil)}<br>
            <span class="muted">Électricité : ${Object.entries(ov.profil_energetique.parts).filter(([, v]) => v > 0.005).map(([k, v]) => `${k} ${nf(v * 100)} %`).join(" · ")}</span></p>` : ""}
        </div>` : `<div class="card"><h3>${ico("db")} Modèle utilisé</h3><div id="model-box" style="margin-top:12px"></div></div>`}
      </div>`;

    // KPI
    kpiSvcs.forEach(s => sparkline(`sp-${s.id}`, s.sparkline, (CAT[s.category] || CAT.citoyens).color));
    el.querySelectorAll("[data-go]").forEach(c => (c.onclick = () => (location.hash = `#/previsions?service=${c.dataset.go}`)));
    document.getElementById("dl-report").onclick = () => Pages.download(main.id);

    // Activité : séries de la fréquence la plus fine
    const actSvcs = svcs.filter(s => s.freq === main.freq);
    const details = await Promise.all(actSvcs.map(s => App.detail(s.id)));
    const ranges = main.freq === "W" ? [["3 mois", 13], ["6 mois", 26], ["1 an", 52], ["2 ans", 104]]
      : main.freq === "M" ? [["6 mois", 6], ["1 an", 12], ["3 ans", 36], ["Tout", 999]] : [["5 ans", 5], ["10 ans", 10], ["Tout", 999]];
    let cur = ranges[Math.min(1, ranges.length - 1)][1];
    const act = App.chart("act-chart", {});
    const drawAct = () => {
      const base = details[0].historique.slice(-cur);
      const useIndex = !sameUnit;
      document.getElementById("act-sub").textContent = useIndex
        ? "Indice base 100 = moyenne de la période (survol : valeurs réelles)" : `En ${actSvcs[0].unit}`;
      act.setOption({
        grid: { left: 56, right: 16, top: 22 + Math.ceil(actSvcs.length / 2) * 22, bottom: 30 },
        legend: { top: 0, left: 0, icon: "circle", itemWidth: 9 },
        tooltip: { trigger: "axis", formatter: ps => `<b>${fd(ps[0].axisValue, main.freq)}</b><br>` + ps.map(p => {
          const d = details[p.seriesIndex]; const h = d.historique.find(x => x.date === p.axisValue);
          return `${p.marker} ${esc(actSvcs[p.seriesIndex].label)} : <b>${h ? fv(h.valeur) : "—"}</b> ${esc(actSvcs[p.seriesIndex].unit)}`;
        }).join("<br>") },
        xAxis: { type: "category", data: base.map(h => h.date), boundaryGap: false, axisLabel: { formatter: v => fdShort(v, main.freq), color: "#64748b" } },
        yAxis: { type: "value", scale: true, axisLabel: { color: "#64748b", formatter: v => nf(v) }, splitLine: { lineStyle: { color: "#eef2f7" } } },
        series: details.map((d, i) => {
          const h = d.historique.slice(-cur);
          const mean = h.reduce((a, x) => a + x.valeur, 0) / h.length;
          const col = [(CAT[actSvcs[i].category] || CAT.citoyens).color, "#f59e0b", "#16a34a", "#8b5cf6"][i === 0 ? 0 : i];
          return { name: actSvcs[i].label, type: "line", smooth: true, symbolSize: 5, showSymbol: h.length < 30,
            data: h.map(x => useIndex ? +(x.valeur / mean * 100).toFixed(1) : x.valeur), lineStyle: { width: 2.5, color: col }, itemStyle: { color: col } };
        }),
      }, true);
    };
    const tabs = document.getElementById("range-tabs");
    tabs.innerHTML = ranges.map(([l, n]) => `<button data-n="${n}" class="${n === cur ? "on" : ""}">${l}</button>`).join("");
    tabs.querySelectorAll("button").forEach(b => (b.onclick = () => { cur = +b.dataset.n; tabs.querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); drawAct(); }));
    drawAct();

    // Carte
    Pages.miniMap("mini-map");

    // Prévisions IA
    const ia = App.chart("ia-chart", {});
    const drawIA = async sid => {
      const d = await App.detail(sid);
      const freq = d.service.freq;
      const n = d.prevision.length;
      document.getElementById("ia-sub").textContent =
        `${d.service.label} — ${n} prochain${n > 1 ? "s" : ""} ${periodWord(freq, n)} · ${d.modele.libelle}` + (d.modele.mape_backtest != null ? ` · erreur moyenne en test ${nf(d.modele.mape_backtest, 1)} %` : "");
      ia.setOption(forecastOption(d, { histN: freq === "W" ? 16 : freq === "M" ? 18 : 15 }), true);
      document.getElementById("ia-levels").innerHTML = d.niveaux_prevus.map(l =>
        `<span title="${fd(l.date, freq)}" class="lv lv-${l.niveau}">${fdShort(l.date, freq)} · ${l.niveau}</span>`).join("");
      const mb = document.getElementById("model-box");
      if (mb) mb.innerHTML = `<div class="grid two"><div class="stat"><b>${d.modele.mape_backtest != null ? nf(d.modele.mape_backtest, 1) + " %" : "—"}</b><span>erreur moyenne (MAPE) en test</span></div>
        <div class="stat"><b>${d.nb_points}</b><span>${periodWord(freq, 2)} de données réelles depuis ${fd(d.debut, freq)}</span></div></div>
        <p class="note" style="margin-top:14px">${esc(d.modele.libelle)}. Entraîné sur l'historique réel ; validé sur les dernières ${freq === "W" ? "26 semaines" : "périodes"} jamais vues pendant l'apprentissage.</p>
        <div class="source">Source : ${esc(d.service.source)}</div>`;
    };
    document.getElementById("ia-svc").onchange = e => drawIA(e.target.value);
    drawIA(main.id);
  },

  miniMap(id) {
    const ov = App.s.ov;
    const m = L.map(id, { zoomControl: true, attributionControl: true }).setView([ov.lat, ov.lon], 11);
    App.s.maps.push(m);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18, attribution: "© OpenStreetMap" }).addTo(m);
    const html = `<b>${esc(ov.nom)}</b><br>` + ov.services.slice(0, 4).map(s => `${esc(s.label)} : <b>${fv(s.kpi.valeur)}</b> ${esc(s.unit)}`).join("<br>");
    const icon = L.divIcon({ className: "", html: `<div style="width:34px;height:34px;border-radius:50%;background:#2563eb;border:3px solid #fff;box-shadow:0 4px 12px rgba(37,99,235,.5);display:grid;place-items:center;color:#fff">${ico("pin").replace("<svg", '<svg style="width:18px;height:18px"')}</div>`, iconSize: [34, 34], iconAnchor: [17, 17] });
    L.marker([ov.lat, ov.lon], { icon }).addTo(m).bindPopup(html)
      .bindTooltip(`<b>${esc(ov.nom)}</b>`, { permanent: true, direction: "right", offset: [18, 0] });
    setTimeout(() => m.invalidateSize(), 100);
  },

  download(sid) {
    if (API.demo) {
      API.get(`/api/export/${App.s.cityId}/${sid}.csv`).then(csv => {
        const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
        a.download = `civitas_${App.s.cityId}_${sid}.csv`; a.click();
      });
      return;
    }
    fetch(`/api/export/${App.s.cityId}/${sid}.csv`, { headers: { Authorization: "Bearer " + API.token() } })
      .then(r => r.blob()).then(b => { const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = `civitas_${App.s.cityId}_${sid}.csv`; a.click(); });
  },

  /* ============================== PRÉVISIONS ============================== */
  async previsions(el) {
    const svcs = App.services();
    const sid = App.params().get("service") || svcs[0].id;
    const svc = svcs.find(s => s.id === sid) || svcs[0];
    const hOpts = { W: [4, 8, 12], M: [3, 6, 12], A: [1, 2, 3] }[svc.freq];
    const hz = +(App.params().get("h") || hOpts[1]);
    const d = await App.detail(svc.id, hz);
    const freq = svc.freq;
    const lv = Object.fromEntries(d.niveaux_prevus.map(l => [l.date, l]));
    el.innerHTML = `
      <div class="page-title"><div><h2>Prévisions IA — ${esc(App.s.ov.nom)}</h2><p>Prévision ${d.frequence} sur ${hz} ${periodWord(freq, hz)}, avec intervalle de confiance à 80 % et niveau d'activité prévu.</p></div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <select id="pv-svc" class="btn ghost">${serviceOptions(svcs, svc.id)}</select>
          <select id="pv-h" class="btn ghost">${hOpts.map(h => `<option ${h === hz ? "selected" : ""} value="${h}">${h} ${periodWord(freq, h)}</option>`).join("")}</select>
          <button class="btn" id="pv-dl">${ico("download").replace("<svg", '<svg style="width:16px;height:16px;vertical-align:-3px"')} Exporter CSV</button>
        </div></div>
      <div class="grid side">
        <div class="card"><div class="card-head"><h3>${ico("brain")} ${esc(svc.label)}</h3><span class="muted">${esc(svc.unit)}</span></div>
          <div class="chart tall" id="pv-chart"></div>
          <div class="source">Source : ${esc(d.service.source)} · ${d.nb_points} points réels depuis ${fd(d.debut, freq)}</div></div>
        <div class="grid" style="gap:18px;align-content:start">
          <div class="card"><h3>${ico("db")} Modèle retenu</h3>
            <p style="margin:12px 0 6px;font-weight:600">${esc(d.modele.libelle)}</p>
            <div class="grid two" style="margin-top:10px">
              <div class="stat"><b>${d.modele.mape_backtest != null ? nf(d.modele.mape_backtest, 1) + " %" : "—"}</b><span>erreur moyenne en test (MAPE)</span></div>
              <div class="stat"><b>${fv(d.prevision[0].valeur)}</b><span>prévu ${fd(d.prevision[0].date, freq)}</span></div>
            </div>
            ${d.modele.methode !== "civitas" && freq !== "A" ? `<p class="note warn" style="margin-top:12px">Sur cette série, une méthode de référence a mieux fait que le modèle Civitas lors du test : Civitas la sélectionne automatiquement (série courte ou bruitée).</p>` : ""}
            ${freq === "A" ? `<p class="note" style="margin-top:12px">Série annuelle : projection tendancielle robuste (trop peu de points pour un modèle d'apprentissage). Tendance : <b>${d.tendance_pct_an > 0 ? "+" : ""}${nf(d.tendance_pct_an, 2)} % / an</b>.</p>` : ""}
          </div>
          <div class="card"><h3>${ico("chart")} Indicateurs</h3>
            <div class="grid two" style="margin-top:12px">
              <div class="stat"><b>${fv(d.kpi.valeur)}</b><span>dernière valeur (${fd(d.kpi.date, freq)})</span></div>
              <div class="stat"><b>${d.kpi.variation_an_pct != null ? (d.kpi.variation_an_pct > 0 ? "+" : "") + nf(d.kpi.variation_an_pct, 1) + " %" : "—"}</b><span>sur un an</span></div>
            </div></div>
        </div>
      </div>
      <div class="card" style="margin-top:18px"><h3>${ico("chart")} Détail des prévisions</h3>
        <table class="tbl" style="margin-top:10px"><thead><tr><th>Période</th><th class="num">Prévision</th><th class="num">Borne basse</th><th class="num">Borne haute</th><th>Niveau prévu</th><th>Probabilités (Bas · Normal · Élevé · Critique)</th></tr></thead>
        <tbody>${d.prevision.map(p => { const l = lv[p.date]; return `<tr><td>${fd(p.date, freq)}</td><td class="num"><b>${fv(p.valeur)}</b></td><td class="num">${fv(p.bas)}</td><td class="num">${fv(p.haut)}</td>
          <td>${l ? lvTag(l.niveau) : "—"}</td><td>${l && l.probas ? `<div class="probbar">${LEVELS.map(k => `<span title="${k} ${nf(l.probas[k] * 100)} %" style="width:${l.probas[k] * 100}%;background:${LV[k]}"></span>`).join("")}</div>` : (l ? `<span class="muted">${esc(l.source)}</span>` : "—")}</td></tr>`; }).join("")}</tbody></table>
      </div>`;
    App.chart("pv-chart", forecastOption(d, { histN: freq === "W" ? 52 : freq === "M" ? 36 : 20 }));
    document.getElementById("pv-svc").onchange = e => (location.hash = `#/previsions?service=${e.target.value}`);
    document.getElementById("pv-h").onchange = e => (location.hash = `#/previsions?service=${svc.id}&h=${e.target.value}`);
    document.getElementById("pv-dl").onclick = () => Pages.download(svc.id);
  },

  /* ============================== CLASSIFICATION ============================== */
  async classification(el) {
    const ov = App.s.ov;
    const svcs = App.services(["W", "M"]);
    const report = await API.get("/api/models/report");
    if (!svcs.length) {
      el.innerHTML = `<div class="page-title"><div><h2>Classification & alertes — ${esc(ov.nom)}</h2><p>Les données de cette ville sont annuelles : la classification de niveau s'applique aux séries hebdomadaires et mensuelles.</p></div></div>
        <div class="grid two"><div class="card"><h3>${ico("map")} Profil énergétique</h3>${Pages.profileBox(ov, report)}</div>
        <div class="card"><h3>${ico("bell")} Alertes</h3><div class="empty">Aucune alerte (séries annuelles)</div><p class="note">Choisissez New York, Chicago, San Francisco ou Rouen pour voir la classification hebdomadaire / mensuelle.</p></div></div>`;
      return;
    }
    const sid = App.params().get("service") || svcs[0].id;
    const svc = svcs.find(s => s.id === sid) || svcs[0];
    const d = await App.detail(svc.id);
    const freq = svc.freq;
    const bt = report.modeles?.[freq]?.backtest?.classification;
    el.innerHTML = `
      <div class="page-title"><div><h2>Classification & alertes — ${esc(ov.nom)}</h2>
        <p>Chaque période est classée <b>Bas · Normal · Élevé · Critique</b> selon son écart à la médiane des ${freq === "W" ? "13 semaines" : "12 mois"} précédents ; le classifieur Civitas prédit ces niveaux pour les périodes à venir.</p></div>
        <select id="cl-svc" class="btn ghost">${serviceOptions(svcs, svc.id)}</select></div>
      <div class="grid side">
        <div class="card"><h3>${ico("chart")} Niveaux observés et prévus — ${esc(svc.label)}</h3><div class="chart tall" id="cl-chart"></div></div>
        <div class="card"><h3>${ico("brain")} Classifieur Civitas</h3>
          ${bt ? `<div class="grid two" style="margin-top:12px">
            <div class="stat"><b>${nf(bt.f1_macro_civitas, 2)}</b><span>F1 macro (test)</span></div>
            <div class="stat"><b>${nf(bt.f1_macro_persistance, 2)}</b><span>F1 référence « persistance »</span></div></div>
            <div class="chart" id="cm-chart" style="height:230px"></div>
            <p class="note ${bt.f1_macro_civitas > bt.f1_macro_persistance ? "" : "warn"}">${bt.f1_macro_civitas > bt.f1_macro_persistance
              ? "Le classifieur (forêt aléatoire) bat la référence : ses probabilités sont utilisées pour les alertes."
              : "Sur ces données, le classifieur ne bat pas la référence : Civitas utilise la règle de ratio appliquée à la prévision."}</p>` : `<p class="muted">Pas de rapport.</p>`}
        </div>
      </div>
      <div class="grid two" style="margin-top:18px">
        <div class="card"><h3>${ico("bell")} Alertes — ${esc(ov.nom)}</h3>${ov.alertes.map(alertItem).join("") || `<div class="empty">Aucune alerte</div>`}</div>
        <div class="card"><h3>${ico("warn")} Anomalies détectées (médiane / MAD)</h3>
          <table class="tbl" style="margin-top:8px"><thead><tr><th>Période</th><th>Type</th><th class="num">Observé</th><th class="num">Attendu</th><th class="num">Écart</th></tr></thead>
          <tbody>${d.anomalies.slice().reverse().map(a => `<tr><td>${fd(a.date, freq)}</td><td>${a.type === "pic" ? lvTag("Critique").replace(">Critique<", ">Pic<") : lvTag("Bas").replace(">Bas<", ">Creux<")}</td>
            <td class="num">${fv(a.valeur)}</td><td class="num">${fv(a.attendu)}</td><td class="num">${a.ecart_pct > 0 ? "+" : ""}${nf(a.ecart_pct)} %</td></tr>`).join("") || `<tr><td colspan="5" class="empty">Aucune anomalie</td></tr>`}</tbody></table></div>
      </div>`;
    document.getElementById("cl-svc").onchange = e => (location.hash = `#/classification?service=${e.target.value}`);
    const hist = d.historique.filter(h => h.niveau);
    const fut = d.niveaux_prevus;
    App.chart("cl-chart", {
      grid: { left: 58, right: 16, top: 34, bottom: 34 },
      legend: { top: 0, data: LEVELS, icon: "circle" },
      tooltip: { trigger: "axis", formatter: ps => { const p = ps.find(x => x.value != null) || ps[0]; return `<b>${fd(p.axisValue, freq)}</b><br>${p.seriesName} · ${fv(p.value)} ${esc(svc.unit)}`; } },
      xAxis: { type: "category", data: [...hist.map(h => h.date), ...fut.map(f => f.date)], axisLabel: { formatter: v => fdShort(v, freq), color: "#64748b" } },
      yAxis: { type: "value", scale: true, axisLabel: { formatter: v => nf(v), color: "#64748b" }, splitLine: { lineStyle: { color: "#eef2f7" } } },
      series: LEVELS.map(L_ => ({ name: L_, type: "bar", stack: "x", barMaxWidth: 14, itemStyle: { color: LV[L_], borderRadius: 3 },
        data: [...hist.map(h => (h.niveau === L_ ? h.valeur : null)), ...fut.map((f, i) => (f.niveau === L_ ? d.prevision[i].valeur : null))],
      })).concat([{ type: "bar", name: "_", data: [], markArea: { silent: true, itemStyle: { color: "rgba(37,99,235,.06)" }, label: { show: true, position: "insideTop", formatter: "Prévu", color: "#2563eb" },
        data: [[{ xAxis: fut[0]?.date }, { xAxis: fut[fut.length - 1]?.date }]] } }]),
    });
    if (bt) {
      const cm = bt.matrice_confusion, data = [];
      cm.forEach((row, i) => row.forEach((v, j) => data.push([j, i, v])));
      App.chart("cm-chart", {
        grid: { left: 70, right: 10, top: 26, bottom: 40 }, tooltip: { formatter: p => `Réel ${LEVELS[p.value[1]]} → prédit ${LEVELS[p.value[0]]} : ${p.value[2]}` },
        xAxis: { type: "category", data: LEVELS, name: "prédit", nameLocation: "middle", nameGap: 26 }, yAxis: { type: "category", data: LEVELS, name: "réel", inverse: true },
        visualMap: { show: false, min: 0, max: Math.max(...data.map(x => x[2])), inRange: { color: ["#f1f5ff", "#2563eb"] } },
        series: [{ type: "heatmap", data, label: { show: true } }],
      });
    }
  },

  profileBox(ov, report) {
    if (!ov.profil_energetique) return `<p class="muted">Non disponible pour cette ville.</p>`;
    const p = ov.profil_energetique;
    return `<p style="margin:12px 0 4px"><b>${esc(p.profil)}</b> <span class="muted">(confiance ${nf(p.confiance * 100)} %)</span></p>
      <p class="muted">Segmentation K-means de ${nf(report.profils?.clusters?.reduce((a, c) => a + c.communes, 0))} communes françaises selon la part de chaque secteur dans leur consommation d'électricité ${ov.mix_electrique?.annee || ""}.</p>
      <table class="tbl"><tbody>${Object.entries(p.parts).map(([k, v]) => `<tr><td>${esc(k)}</td><td class="num">${nf(v * 100, 1)} %</td></tr>`).join("")}</tbody></table>`;
  },

  /* ============================== SCÉNARIOS ============================== */
  async scenarios(el) {
    const svcs = App.services();
    const sid = App.params().get("service") || svcs[0].id;
    const svc = svcs.find(s => s.id === sid) || svcs[0];
    const d = await App.detail(svc.id);
    const freq = svc.freq;
    const n = d.prevision.length;
    const capDefault = Math.round(Math.max(...d.prevision.map(p => p.valeur)) * 1.05);
    el.innerHTML = `
      <div class="page-title"><div><h2>Scénarios de planification — ${esc(App.s.ov.nom)}</h2>
        <p>« Et si… ? » : appliquez une hypothèse à la prévision et comparez-la à la capacité de vos équipes.</p></div></div>
      <div class="grid side">
        <div class="card"><h3>${ico("chart")} Prévision de référence vs scénario</h3><div class="chart tall" id="sc-chart"></div>
          <div id="sc-sum" class="grid three" style="margin-top:6px"></div></div>
        <form class="card form" id="sc-form">
          <h3>${ico("sliders")} Hypothèses</h3>
          <label>Service<select name="service">${serviceOptions(svcs, svc.id)}</select></label>
          <label>Variation de la demande : <span id="var-v">0 %</span><input type="range" name="variation_pct" min="-30" max="50" step="1" value="0"></label>
          <label>Événement<select name="evenement">
            <option value="aucun">Aucun</option><option value="tempete">Tempête / neige (×1,40)</option><option value="canicule">Canicule (×1,25)</option>
            <option value="greve">Grève d'un prestataire (×1,30)</option><option value="fetes">Période de fêtes (×0,80)</option>
            <option value="campagne_sensibilisation">Campagne de sensibilisation (×0,90)</option></select></label>
          <label>${{ W: "Semaines", M: "Mois", A: "Années" }[freq]} concerné(e)s par l'événement<div class="checks">${d.prevision.map(p => `<label><input type="checkbox" name="per" value="${p.h}" ${p.h <= 2 ? "checked" : ""}>${fdShort(p.date, freq)}</label>`).join("")}</div></label>
          <label>Capacité de traitement par ${PERIOD[freq][0]} (${esc(svc.unit)})<input type="number" name="capacite" value="${capDefault}" min="0"></label>
          <button class="btn" type="submit">Simuler</button>
          <div id="sc-reco"></div>
        </form>
      </div>`;
    const f = document.getElementById("sc-form");
    f.variation_pct.oninput = () => (document.getElementById("var-v").textContent = `${f.variation_pct.value > 0 ? "+" : ""}${f.variation_pct.value} %`);
    f.service.onchange = () => (location.hash = `#/scenarios?service=${f.service.value}`);
    const chart = App.chart("sc-chart", {});
    const run = async e => {
      if (e) e.preventDefault();
      const body = { ville: App.s.cityId, service: svc.id, variation_pct: +f.variation_pct.value, evenement: f.evenement.value,
        periodes_evenement: [...f.querySelectorAll("[name=per]:checked")].map(x => +x.value), capacite: f.capacite.value ? +f.capacite.value : null };
      const r = await API.post("/api/scenario", body);
      chart.setOption({
        grid: { left: 60, right: 16, top: 34, bottom: 34 }, legend: { top: 0 }, tooltip: { trigger: "axis" },
        xAxis: { type: "category", data: r.periodes.map(p => fd(p.date, freq)) },
        yAxis: { type: "value", scale: true, axisLabel: { formatter: v => nf(v) }, splitLine: { lineStyle: { color: "#eef2f7" } } },
        series: [
          { name: "Référence", type: "bar", data: r.periodes.map(p => p.reference), itemStyle: { color: "#bfd3fb", borderRadius: [5, 5, 0, 0] } },
          { name: "Scénario", type: "bar", data: r.periodes.map(p => ({ value: p.scenario, itemStyle: { color: body.capacite && p.scenario > body.capacite ? "#ef4444" : "#2563eb" } })), itemStyle: { borderRadius: [5, 5, 0, 0] } },
          { name: "Pire cas (borne haute)", type: "line", data: r.periodes.map(p => p.haut), lineStyle: { type: "dashed", color: "#f59e0b" }, itemStyle: { color: "#f59e0b" } },
          ...(body.capacite ? [{ name: "Capacité", type: "line", data: r.periodes.map(() => body.capacite), symbol: "none", lineStyle: { color: "#16a34a", width: 2 }, itemStyle: { color: "#16a34a" } }] : []),
        ],
      }, true);
      document.getElementById("sc-sum").innerHTML = `
        <div class="stat"><b>${fv(r.total_reference)}</b><span>total référence (${n} ${periodWord(freq, n)})</span></div>
        <div class="stat"><b>${fv(r.total_scenario)}</b><span>total scénario</span></div>
        <div class="stat"><b class="${r.ecart_pct > 0 ? "up" : "down"}">${r.ecart_pct > 0 ? "+" : ""}${nf(r.ecart_pct, 1)} %</b><span>écart</span></div>`;
      document.getElementById("sc-reco").innerHTML = r.recommandations.length ? `<div class="note"><b>Suggestions</b><ul class="reco">${r.recommandations.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>` : "";
      document.getElementById("sc-reco").innerHTML += `<p class="note warn">${esc(r.avertissement)}</p>`;
    };
    f.onsubmit = run;
    run();
  },

  /* ============================== CARTE ============================== */
  async carte(el) {
    const cs = App.s.cities;
    const groups = {};
    cs.forEach(c => (groups[c.pays] = groups[c.pays] || []).push(c));
    el.innerHTML = `
      <div class="page-title"><div><h2>Carte des villes</h2><p>${cs.length} villes avec données réelles. Cliquez sur une ville pour ouvrir son tableau de bord.</p></div></div>
      <div class="grid side"><div class="card"><div class="map big" id="world-map"></div></div>
        <div class="card"><h3>${ico("map")} Villes disponibles</h3>
          ${Object.entries(groups).map(([p, l]) => `<h4 style="margin:16px 0 6px;color:#64748b">${esc(p)}</h4>` + l.map(c =>
            `<div class="alert" style="grid-template-columns:1fr auto;cursor:pointer" data-city="${c.id}"><div><div class="t">${esc(c.nom)} ${c.id === App.s.cityId ? lvTag("Normal").replace(">Normal<", ">ouverte<") : ""}</div>
            <div class="m">${c.services} service${c.services > 1 ? "s" : ""} · données ${c.frequences.map(f => ({ W: "hebdomadaires", M: "mensuelles", A: "annuelles" })[f]).join(", ")}${c.importee ? " · importée" : ""}</div></div>
            <span style="color:#2563eb">${ico("arrow").replace("<svg", '<svg style="width:18px"')}</span></div>`).join("")).join("")}
          <p class="note" style="margin-top:14px">Pour ajouter une ville (ex. Casablanca), importez ses données réelles dans « Importer des données ».</p></div></div>`;
    const m = L.map("world-map").setView([42, -35], 3);
    App.s.maps.push(m);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18, attribution: "© OpenStreetMap" }).addTo(m);
    cs.forEach(c => {
      const col = c.frequences.includes("W") ? "#2563eb" : c.frequences.includes("M") ? "#0ea5a4" : "#16a34a";
      L.circleMarker([c.lat, c.lon], { radius: c.id === App.s.cityId ? 11 : 8, color: "#fff", weight: 2, fillColor: col, fillOpacity: 0.95 })
        .addTo(m).bindTooltip(`<b>${esc(c.nom)}</b><br>${c.services} service(s)`).on("click", async () => { await App.setCity(c.id, false); location.hash = "#/accueil"; });
    });
    el.querySelectorAll("[data-city]").forEach(d => (d.onclick = async () => { await App.setCity(d.dataset.city, false); location.hash = "#/accueil"; }));
    setTimeout(() => m.invalidateSize(), 100);
  },

  /* ============================== MODÈLES ============================== */
  async modeles(el) {
    const r = await API.get("/api/models/report");
    const W = r.modeles?.W, M = r.modeles?.M, A = r.modeles?.A;
    const isAdmin = App.s.user.role === "admin";
    const g = W.backtest.global;
    const bestRef = Math.min(g.naif.MAPE, g.naif_saisonnier.MAPE, g.moyenne_mobile.MAPE);
    const sel = Object.assign({}, W.backtest.selection, M?.backtest?.selection || {});
    const per = Object.assign({}, W.backtest.par_serie, M?.backtest?.par_serie || {});
    el.innerHTML = `
      <div class="page-title"><div><h2>Données & modèles</h2><p>Protocole d'évaluation, comparaison avec les références et sources. Dernier entraînement : ${esc((r.date_entrainement || "").replace("T", " à "))}.</p></div>
        ${isAdmin ? `<div style="display:flex;gap:10px"><button class="btn ghost" id="btn-refresh">${ico("refresh").replace("<svg", '<svg style="width:16px;vertical-align:-3px"')} Données en direct (${esc(App.s.ov.nom)})</button><button class="btn" id="btn-train">Réentraîner les modèles</button></div>` : ""}</div>
      <div class="grid kpis">
        <div class="card stat"><b>${nf(g.civitas.MAPE, 1)} %</b><span>erreur moyenne du modèle Civitas (hebdomadaire, test)</span></div>
        <div class="card stat"><b>${nf(bestRef, 1)} %</b><span>meilleure méthode de référence</span></div>
        <div class="card stat"><b>${nf(W.backtest.couverture_intervalle * 100)} %</b><span>couverture réelle de l'intervalle 80 %</span></div>
        <div class="card stat"><b>${nf(W.backtest.classification.f1_macro_civitas, 2)}</b><span>F1 macro du classifieur (vs ${nf(W.backtest.classification.f1_macro_persistance, 2)} persistance)</span></div>
      </div>
      <div class="grid two">
        <div class="card"><h3>${ico("chart")} Erreur (MAPE) par horizon — hebdomadaire</h3><div class="chart" id="hz-chart"></div>
          <div class="source">Période de test : ${esc(W.backtest.periode_test)} · ${nf(W.backtest.n_previsions)} prévisions</div></div>
        <div class="card"><h3>${ico("brain")} Variables les plus utiles (importance par permutation)</h3><div class="chart" id="fi-chart"></div></div>
      </div>
      <div class="card" style="margin-top:18px"><h3>${ico("db")} Résultats par série et méthode retenue</h3>
        <table class="tbl" style="margin-top:10px"><thead><tr><th>Série</th><th class="num">Civitas</th><th class="num">Naïf</th><th class="num">Naïf saisonnier</th><th class="num">Moy. mobile</th><th>Méthode retenue</th></tr></thead>
        <tbody>${Object.entries(per).map(([k, m]) => `<tr><td>${esc(k)}</td>${["civitas", "naif", "naif_saisonnier", "moyenne_mobile"].map(x => `<td class="num" style="${sel[k]?.methode === x ? "font-weight:700;color:#2563eb" : ""}">${m[x] ? nf(m[x].MAPE, 1) + " %" : "—"}</td>`).join("")}<td>${esc(sel[k]?.methode || "")}</td></tr>`).join("")}
        <tr><td>Séries annuelles (${A.backtest.n} prévisions, 3 dernières années masquées)</td><td class="num">${nf(A.backtest.MAPE_tendance, 1)} % <small class="muted">(tendance)</small></td><td class="num">${nf(A.backtest.MAPE_naif, 1)} %</td><td></td><td></td><td>sélection par série : <b>${nf(A.backtest.MAPE_apres_selection, 1)} %</b></td></tr></tbody></table>
        <p class="note" style="margin-top:12px"><b>Protocole.</b> Séparation temporelle stricte : les 26 dernières semaines (12 derniers mois) ne sont jamais vues à l'entraînement. Le modèle Civitas est un gradient boosting <i>global</i> : il apprend sur toutes les villes à la fois des variables relatives au niveau récent (retards, saisonnalité annuelle, jours fériés, tendance, volatilité), ce qui lui permet de s'appliquer à une nouvelle ville importée. Intervalles par prédiction conforme. Pour chaque série, Civitas retient automatiquement la méthode la plus précise en test.</p></div>
      <div class="grid two" style="margin-top:18px">
        <div class="card"><h3>${ico("map")} Profils énergétiques des communes (K-means)</h3>
          <p class="muted">Silhouette : ${nf(r.profils.silhouette, 2)} · ${nf(r.profils.clusters.reduce((a, c) => a + c.communes, 0))} communes</p>
          <table class="tbl"><thead><tr><th>Profil</th><th class="num">Communes</th><th class="num">Résid.</th><th class="num">Tert.</th><th class="num">Indus.</th><th class="num">Agri.</th></tr></thead>
          <tbody>${r.profils.clusters.map(c => `<tr><td>${esc(c.nom)}</td><td class="num">${nf(c.communes)}</td>${["résidentiel", "tertiaire", "industriel", "agricole"].map(s => `<td class="num">${nf(c.centre[s] * 100)} %</td>`).join("")}</tr>`).join("")}</tbody></table></div>
        <div class="card"><h3>${ico("db")} Sources de données — ${esc(App.s.ov.nom)}</h3>
          <table class="tbl"><tbody>${App.s.ov.services.map(s => `<tr><td>${esc(s.label)}</td><td class="muted">${esc(s.frequence)}</td></tr>`).join("")}</tbody></table>
          <div id="src-list" class="source"></div></div>
      </div>`;
    const hz = Object.keys(W.backtest.par_horizon);
    App.chart("hz-chart", {
      grid: { left: 46, right: 16, top: 34, bottom: 30 }, legend: { top: 0 }, tooltip: { trigger: "axis", valueFormatter: v => nf(v, 1) + " %" },
      xAxis: { type: "category", data: hz.map(h => `S+${h}`) }, yAxis: { type: "value", axisLabel: { formatter: "{value} %" } },
      series: [["civitas", "Civitas", "#2563eb"], ["naif_saisonnier", "Naïf saisonnier", "#f59e0b"], ["naif", "Naïf", "#94a3b8"]].map(([k, n, c]) =>
        ({ name: n, type: "line", smooth: true, data: hz.map(h => W.backtest.par_horizon[h][k]), lineStyle: { width: 3, color: c }, itemStyle: { color: c } })),
    });
    const fi = Object.entries(W.importance_variables).slice(0, 10).reverse();
    App.chart("fi-chart", {
      grid: { left: 120, right: 20, top: 10, bottom: 20 }, tooltip: {}, xAxis: { type: "value", axisLabel: { formatter: v => nf(v * 100) + " %" } },
      yAxis: { type: "category", data: fi.map(x => x[0]) }, series: [{ type: "bar", data: fi.map(x => x[1]), itemStyle: { color: "#2563eb", borderRadius: [0, 5, 5, 0] } }],
    });
    const d0 = await App.detail(App.s.ov.services[0].id);
    const srcs = new Set();
    for (const s of App.s.ov.services) { srcs.add((await App.detail(s.id)).service.source); }
    document.getElementById("src-list").innerHTML = [...srcs].map(x => "• " + esc(x)).join("<br>") + (d0 ? "" : "");
    if (isAdmin) {
      document.getElementById("btn-train").onclick = async e => {
        e.target.disabled = true;
        try { const x = await API.post("/api/admin/retrain"); App.toast(x.statut + " (≈ 30 s). Rechargez ensuite la page."); } catch (ex) { App.toast(ex.message); }
        e.target.disabled = false;
      };
      document.getElementById("btn-refresh").onclick = async e => {
        e.target.disabled = true; App.toast("Téléchargement des données quotidiennes depuis le portail open data…");
        try { const x = await API.post(`/api/admin/refresh/${App.s.cityId}`); App.toast("Données mises à jour : " + JSON.stringify(x.resultat) + " — réentraînement lancé.", 8000); }
        catch (ex) { App.toast(ex.message, 6000); }
        e.target.disabled = false;
      };
    }
  },

  /* ============================== IMPORT ============================== */
  async import(el) {
    el.innerHTML = `
      <div class="page-title"><div><h2>Importer des données réelles</h2><p>Ajoutez une ville (par exemple Casablanca) ou un nouveau service à partir d'un fichier CSV.</p></div></div>
      <div class="grid two">
        <form class="card form" id="imp-form">
          <h3>${ico("upload")} Nouveau jeu de données</h3>
          <div class="row"><label>Ville<input name="ville" required placeholder="Casablanca"></label><label>Pays<input name="pays" placeholder="Maroc"></label></div>
          <div class="row"><label>Latitude<input name="lat" type="number" step="any" value="33.5731"></label><label>Longitude<input name="lon" type="number" step="any" value="-7.5898"></label></div>
          <label>Service<input name="service" required placeholder="Consommation d'eau"></label>
          <div class="row"><label>Unité<input name="unite" placeholder="m³"></label>
            <label>Catégorie<select name="categorie"><option value="eau">Eau</option><option value="electricite">Électricité</option><option value="gaz">Gaz</option><option value="dechets">Déchets</option><option value="citoyens">Demandes citoyennes</option></select></label></div>
          <label>Jours fériés<select name="jours_feries"><option value="">Aucun</option><option value="MA">Maroc</option><option value="FR">France</option><option value="US">États-Unis</option></select></label>
          <label>Fichier CSV<input type="file" name="fichier" accept=".csv,text/csv" required></label>
          <button class="btn" type="submit">Importer et prévoir</button>
          <div id="imp-res"></div>
        </form>
        <div class="card"><h3>${ico("info")} Format attendu</h3>
          <p>Deux colonnes : une <b>date</b> et une <b>valeur</b> (séparateur « , » ou « ; »). Fréquence détectée automatiquement :</p>
          <ul class="reco"><li>quotidienne → agrégée par semaine (≥ 60 semaines)</li><li>hebdomadaire (≥ 60 points)</li><li>mensuelle (≥ 18 points)</li><li>annuelle (≥ 4 points, projection tendancielle)</li></ul>
          <pre class="note" style="font-family:ui-monospace,monospace">date;valeur\n2024-01-01;12850\n2024-01-08;13102\n…</pre>
          <p class="note">Le modèle Civitas est global : il s'applique immédiatement à la nouvelle série, sans réentraînement. Relancez l'entraînement (Données & modèles) pour qu'il apprenne aussi de cette ville et pour mesurer son erreur en test.</p></div>
      </div>`;
    document.getElementById("imp-form").onsubmit = async e => {
      e.preventDefault();
      const out = document.getElementById("imp-res");
      out.innerHTML = `<p class="muted">Import en cours…</p>`;
      try {
        const r = await API.upload("/api/admin/import", new FormData(e.target));
        App.s.cities = await API.get("/api/cities");
        const sel = document.getElementById("city-select");
        if (![...sel.options].some(o => o.value === r.ville)) sel.insertAdjacentHTML("beforeend", `<option value="${r.ville}">${esc(e.target.ville.value)}</option>`);
        out.innerHTML = `<p class="note">Import réussi : ${r.points} points (${esc(r.frequence)}) du ${esc(r.du)} au ${esc(r.au)}. <a href="#/previsions?service=${r.service}" id="go-new">Voir les prévisions →</a></p>`;
        document.getElementById("go-new").onclick = async ev => { ev.preventDefault(); await App.setCity(r.ville, false); location.hash = `#/previsions?service=${r.service}`; };
      } catch (ex) { out.innerHTML = `<p class="note warn">${esc(ex.message)}</p>`; }
    };
  },

  /* ============================== COMPTE ============================== */
  async compte(el) {
    const u = App.s.user;
    const h = await API.get("/api/health");
    el.innerHTML = `<div class="page-title"><div><h2>Mon compte</h2></div></div>
      <div class="grid two"><div class="card"><h3>${ico("user")} ${esc(u.nom)}</h3>
        <table class="tbl" style="margin-top:10px"><tbody><tr><td>Identifiant</td><td>${esc(u.login)}</td></tr><tr><td>Rôle</td><td>${u.role === "admin" ? "Administrateur (import, réentraînement)" : "Agent (consultation, scénarios)"}</td></tr></tbody></table>
        <p class="note" style="margin-top:12px">Pour créer un compte ou changer un mot de passe : <code>python manage.py add-user …</code> (voir README).</p></div>
        <div class="card"><h3>${ico("db")} Système</h3><table class="tbl" style="margin-top:10px"><tbody>
          <tr><td>Statut</td><td>${esc(h.statut)}</td></tr><tr><td>Modèles chargés</td><td>${h.modeles_charges ? "oui" : "non"}</td></tr>
          <tr><td>Villes</td><td>${h.villes}</td></tr><tr><td>Dernier entraînement</td><td>${esc(h.entrainement || "—")}</td></tr></tbody></table></div></div>`;
  },
};

document.addEventListener("DOMContentLoaded", () => App.init());

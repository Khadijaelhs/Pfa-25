/* Client de l'API Civitas.
 * En mode démonstration (window.CIVITAS_DEMO défini), les réponses viennent
 * d'un instantané figé des vraies réponses de l'API (aucun serveur requis). */
const Store = {
  get(k) { try { return localStorage.getItem(k); } catch (e) { return Store._m[k] || null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) { Store._m[k] = v; } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { delete Store._m[k]; } },
  _m: {},
};

const API = {
  get demo() { return typeof window.CIVITAS_DEMO !== "undefined"; },
  token() { return Store.get("civitas_token"); },

  async request(method, path, body, isForm) {
    if (this.demo) return Demo.handle(method, path, body);
    const headers = {};
    const t = this.token();
    if (t) headers.Authorization = "Bearer " + t;
    if (body && !isForm) headers["Content-Type"] = "application/json";
    const r = await fetch(path, { method, headers, body: body ? (isForm ? body : JSON.stringify(body)) : undefined });
    if (r.status === 401) { Store.del("civitas_token"); App.showLogin(); throw new Error("Session expirée"); }
    if (!r.ok) {
      let msg = r.statusText;
      try { msg = (await r.json()).detail || msg; } catch (e) { /* */ }
      throw new Error(msg);
    }
    const ct = r.headers.get("content-type") || "";
    return ct.includes("json") ? r.json() : r.text();
  },
  get(p) { return this.request("GET", p); },
  post(p, b) { return this.request("POST", p, b); },
  upload(p, form) { return this.request("POST", p, form, true); },

  async login(login, password) {
    if (this.demo) return { token: "demo", utilisateur: { login: "demo", nom: "Khadija El Hassani", role: "admin" } };
    const r = await fetch("/api/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ login, password }) });
    if (!r.ok) throw new Error((await r.json()).detail || "Connexion refusée");
    const d = await r.json();
    Store.set("civitas_token", d.token);
    return d;
  },
  logout() { Store.del("civitas_token"); },
};

/* ---- Mode démonstration : instantané + scénario calculé côté client ---- */
const Demo = {
  async handle(method, path, body) {
    const D = window.CIVITAS_DEMO;
    if (method === "GET") {
      if (path in D) return JSON.parse(JSON.stringify(D[path]));
      const key = path.split("?")[0];
      if (key === "/api/me") return { login: "demo", nom: "Khadija El Hassani", role: "admin" };
      if (key.startsWith("/api/export/")) {
        const [, , , city, file] = key.split("/");
        const d = D[`/api/cities/${city}/services/${file.replace(".csv", "")}`];
        let csv = "date;type;valeur;borne_basse;borne_haute\n";
        d.historique.forEach(h => { csv += `${h.date};observe;${h.valeur};;\n`; });
        d.prevision.forEach(p => { csv += `${p.date};prevision;${p.valeur};${p.bas};${p.haut}\n`; });
        return csv;
      }
      if (key in D) return JSON.parse(JSON.stringify(D[key]));
      throw new Error("Indisponible en mode démonstration");
    }
    if (path === "/api/scenario") return this.scenario(body);
    throw new Error("Action réservée à l'application installée (mode démonstration)");
  },
  scenario(b) {
    const d = window.CIVITAS_DEMO[`/api/cities/${b.ville}/services/${b.service}`];
    const mult = { aucun: 1, canicule: 1.25, tempete: 1.4, fetes: 0.8, greve: 1.3, campagne_sensibilisation: 0.9 }[b.evenement] || 1;
    const aff = new Set(b.periodes_evenement || [1, 2]);
    const rows = d.prevision.map(p => {
      const f = (1 + (b.variation_pct || 0) / 100) * (aff.has(p.h) ? mult : 1);
      return { date: p.date, h: p.h, reference: p.valeur, scenario: +(p.valeur * f).toFixed(2), haut: +(p.haut * f).toFixed(2) };
    });
    const reco = [];
    const cap = b.capacite;
    if (cap) {
      rows.filter(x => x.scenario > cap).forEach(x => reco.push(`${x.date} : dépassement prévu de ${Math.round(x.scenario - cap).toLocaleString("fr-FR")} ${d.service.unit} (${((x.scenario / cap - 1) * 100).toFixed(0)} %) — envisager un renfort d'équipes.`));
      rows.filter(x => x.haut > cap && x.scenario <= cap).forEach(x => reco.push(`${x.date} : risque de dépassement (borne haute) — prévoir une astreinte.`));
      if (!reco.length) reco.push("Capacité suffisante sur tout l'horizon, y compris dans le pire cas.");
    }
    const tr = rows.reduce((a, x) => a + x.reference, 0), ts = rows.reduce((a, x) => a + x.scenario, 0);
    return { ville: b.ville, service: d.service.label, unite: d.service.unit, modele: d.modele,
      parametres: { variation_pct: b.variation_pct, evenement: b.evenement, multiplicateur: mult, periodes_touchees: [...aff], capacite: cap },
      periodes: rows, total_reference: tr, total_scenario: ts, ecart_pct: +((ts / tr - 1) * 100).toFixed(1), recommandations: reco,
      avertissement: "Aide à la décision : ces suggestions doivent être validées par un agent. Civitas n'automatise aucune décision publique." };
  },
};

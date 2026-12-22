"""UWG V1.11 Zero-Dependency Read-Only HTML Explorer UI (Loopback Consumer Mode)."""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph — Explorateur Lecture Seule</title>
  <style>
    :root {
      --bg: #0b1020;
      --surface: #131a2e;
      --surface-2: #1a2340;
      --border: #273358;
      --text: #e8eefc;
      --muted: #98a6c8;
      --accent: #60a5fa;
      --accent-2: #34d399;
      --warn: #fbbf24;
      --danger: #f87171;
      --purple: #a78bfa;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    header {
      background: linear-gradient(135deg, #101833 0%, #162142 100%);
      border-bottom: 1px solid var(--border);
      padding: 18px 24px;
    }
    .header-top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      max-width: 1320px;
      margin: 0 auto;
    }
    h1 {
      margin: 0;
      font-size: 1.35rem;
      letter-spacing: 0.2px;
    }
    .subtitle {
      color: var(--muted);
      font-size: 0.88rem;
      margin-top: 2px;
    }
    .badges {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .badge {
      font-size: 0.75rem;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
    }
    .badge.ok { border-color: #1f6f54; background: #0e2e24; color: var(--accent-2); }
    .badge.hold { border-color: #7c5c19; background: #2c220c; color: var(--warn); }
    .badge.info { border-color: #2c4f85; background: #10203d; color: var(--accent); }
    .kpi-bar {
      max-width: 1320px;
      margin: 14px auto 0;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
    }
    .kpi {
      background: rgba(19, 26, 46, 0.85);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 14px;
    }
    .kpi .label { font-size: 0.74rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
    .kpi .value { font-size: 1.25rem; font-weight: 700; margin-top: 2px; color: #fff; }
    main {
      max-width: 1320px;
      margin: 0 auto;
      padding: 20px 24px 48px;
    }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
      margin-bottom: 20px;
    }
    .tab-btn {
      background: var(--surface);
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 16px;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { color: var(--text); border-color: var(--accent); }
    .tab-btn.active {
      background: #1d3566;
      color: #fff;
      border-color: var(--accent);
    }
    .panel { display: none; }
    .panel.active { display: block; }
    .controls {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 18px;
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: flex-end;
    }
    .field {
      display: flex;
      flex-direction: column;
      gap: 5px;
      min-width: 150px;
      flex: 1 1 160px;
    }
    .field.wide { flex: 2 1 300px; }
    label { font-size: 0.78rem; color: var(--muted); font-weight: 600; }
    input, select {
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 0.9rem;
    }
    input:focus, select:focus { outline: none; border-color: var(--accent); }
    .btn {
      background: var(--accent);
      color: #081120;
      border: none;
      border-radius: 8px;
      padding: 9px 16px;
      font-size: 0.9rem;
      font-weight: 700;
      cursor: pointer;
    }
    .btn:hover { filter: brightness(1.08); }
    .btn.secondary {
      background: var(--surface-2);
      color: var(--text);
      border: 1px solid var(--border);
      font-weight: 600;
    }
    .btn.small { padding: 5px 10px; font-size: 0.8rem; }
    .presets {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }
    .chip {
      background: var(--surface-2);
      color: var(--accent);
      border: 1px solid #2b4475;
      border-radius: 999px;
      padding: 6px 12px;
      font-size: 0.82rem;
      cursor: pointer;
    }
    .chip:hover { background: #233863; color: #fff; }
    .status-line {
      font-size: 0.86rem;
      color: var(--muted);
      margin-bottom: 12px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
    .cards {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 14px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 15px 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .card-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
    }
    .year-pill {
      background: #1c2e54;
      color: var(--accent);
      border: 1px solid #30508f;
      border-radius: 6px;
      padding: 2px 8px;
      font-size: 0.8rem;
      font-weight: 700;
      white-space: nowrap;
    }
    .card-title { font-weight: 700; font-size: 1rem; color: #fff; }
    .meta-row { display: flex; flex-wrap: wrap; gap: 6px; font-size: 0.76rem; }
    .tag {
      background: var(--surface-2);
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 2px 7px;
    }
    .tag.domain { color: var(--accent-2); border-color: #1f5c49; }
    .tag.temp { color: var(--purple); border-color: #4b3b7c; }
    .card-summary { font-size: 0.88rem; color: #cfd8ee; }
    .card-foot {
      margin-top: auto;
      padding-top: 6px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      border-top: 1px solid rgba(39, 51, 88, 0.55);
    }
    .mono { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.78rem; color: var(--muted); word-break: break-all; }
    .hop-group {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      margin-bottom: 14px;
    }
    .hop-title {
      font-weight: 700;
      color: var(--accent);
      margin-bottom: 10px;
      font-size: 0.95rem;
    }
    .edge-item {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      margin-bottom: 8px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      font-size: 0.88rem;
    }
    .edge-node {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 4px 9px;
      color: #fff;
      cursor: pointer;
    }
    .edge-node:hover { border-color: var(--accent); color: var(--accent); }
    .edge-pred {
      background: #231c42;
      color: var(--purple);
      border: 1px solid #4c3b85;
      border-radius: 6px;
      padding: 3px 8px;
      font-size: 0.78rem;
      font-weight: 600;
    }
    .banner {
      border-radius: 10px;
      padding: 12px 15px;
      margin-bottom: 14px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      font-size: 0.9rem;
    }
    .banner.warn { border-color: #7c5c19; background: #2c220c; color: #fde68a; }
    .banner.err { border-color: #7f2929; background: #2d1212; color: #fecaca; }
    table {
      width: 100%;
      border-collapse: collapse;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      overflow: hidden;
      margin-top: 12px;
    }
    th, td {
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      font-size: 0.88rem;
    }
    th { background: var(--surface-2); color: var(--muted); font-size: 0.78rem; text-transform: uppercase; }
    pre {
      background: #080d1a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      overflow: auto;
      max-height: 420px;
      font-size: 0.82rem;
      color: #cbd5f5;
    }
  </style>
</head>
<body>
  <header>
    <div class="header-top">
      <div>
        <h1>Universal World Graph — Explorateur Lecture Seule</h1>
        <div class="subtitle">Interface locale loopback sur la base canonique unique (zéro écriture, SQLite mode=ro + query_only)</div>
      </div>
      <div class="badges" id="gov-badges">
        <span class="badge info">Chargement du contrat…</span>
      </div>
    </div>
    <div class="kpi-bar" id="kpi-bar">
      <div class="kpi"><div class="label">Nœuds canoniques</div><div class="value" id="kpi-nodes">—</div></div>
      <div class="kpi"><div class="label">Relations</div><div class="value" id="kpi-edges">—</div></div>
      <div class="kpi"><div class="label">Contrats actifs</div><div class="value" id="kpi-contracts">—</div></div>
      <div class="kpi"><div class="label">Périodes frise</div><div class="value" id="kpi-periods">—</div></div>
      <div class="kpi"><div class="label">Événements</div><div class="value" id="kpi-events">—</div></div>
      <div class="kpi"><div class="label">Enjeux géopolitiques</div><div class="value" id="kpi-geo">—</div></div>
    </div>
  </header>

  <main>
    <div class="tabs">
      <button class="tab-btn active" data-tab="frieze">Frise Chronologique</button>
      <button class="tab-btn" data-tab="chains">Chaînes d'Interdépendance</button>
      <button class="tab-btn" data-tab="search">Recherche Universelle (208k FTS5)</button>
      <button class="tab-btn" data-tab="gov">Contrat &amp; Métriques</button>
    </div>

    <!-- TAB 1: FRIEZE -->
    <section id="tab-frieze" class="panel active">
      <div class="controls">
        <div class="field">
          <label for="f-temp">Temporalité</label>
          <select id="f-temp">
            <option value="">Toutes</option>
            <option value="cosmological">cosmological</option>
            <option value="geological">geological</option>
            <option value="biological">biological</option>
            <option value="prehistoric_anthropological">prehistoric_anthropological</option>
            <option value="civilizational_historical">civilizational_historical</option>
            <option value="scientific_technological">scientific_technological</option>
            <option value="contemporary_digital">contemporary_digital</option>
          </select>
        </div>
        <div class="field">
          <label for="f-domain">Domaine</label>
          <select id="f-domain">
            <option value="">Tous</option>
            <option value="physics">physics</option>
            <option value="artificial_intelligence">artificial_intelligence</option>
            <option value="systems_technology">systems_technology</option>
            <option value="technology">technology</option>
            <option value="geopolitics">geopolitics</option>
            <option value="cosmology">cosmology</option>
            <option value="cosmology_geology">cosmology_geology</option>
            <option value="biological_evolution">biological_evolution</option>
            <option value="biotechnology">biotechnology</option>
            <option value="chemistry_technology">chemistry_technology</option>
            <option value="computing_history">computing_history</option>
            <option value="knowledge_history">knowledge_history</option>
            <option value="writing_systems">writing_systems</option>
            <option value="universal_history">universal_history</option>
            <option value="world_history">world_history</option>
          </select>
        </div>
        <div class="field">
          <label for="f-start">Année début</label>
          <input id="f-start" type="number" placeholder="ex. 1800" />
        </div>
        <div class="field">
          <label for="f-end">Année fin</label>
          <input id="f-end" type="number" placeholder="ex. 2025" />
        </div>
        <div class="field wide">
          <label for="f-filter">Filtre texte local</label>
          <input id="f-filter" type="text" placeholder="Filtrer par mot-clé dans les résultats affichés…" />
        </div>
        <div>
          <button class="btn" id="btn-load-frieze">Filtrer la frise</button>
        </div>
      </div>
      <div class="status-line" id="frieze-status">Chargement de la frise…</div>
      <div class="cards" id="frieze-cards"></div>
    </section>

    <!-- TAB 2: INTERDEPENDENCY CHAINS -->
    <section id="tab-chains" class="panel">
      <div class="presets">
        <button class="chip" data-trace="v107-phys-quantum-mechanics" data-depth="4">Quantique → Transistor → VLSI → Semi-conducteurs</button>
        <button class="chip" data-trace="v107-phys-maxwell-electromagnetism" data-depth="4">Maxwell → Laser/Fibre → Cybersouveraineté</button>
        <button class="chip" data-trace="v107-phys-nuclear-fission" data-depth="4">Fission nucléaire → TNP → Dissuasion multipolaire</button>
        <button class="chip" data-trace="v106-sys-von-neumann-os" data-depth="4">Von Neumann → Internet / IA → Alignement</button>
        <button class="chip" data-trace="v107-tech-steam-thermodynamics" data-depth="4">Thermodynamique → Climat &amp; Énergie</button>
      </div>
      <div class="controls">
        <div class="field wide">
          <label for="c-root">Identifiant du nœud racine (`trace_from`)</label>
          <input id="c-root" type="text" value="v107-phys-quantum-mechanics" />
        </div>
        <div class="field">
          <label for="c-depth">Profondeur (`max_depth`)</label>
          <select id="c-depth">
            <option value="1">1 saut</option>
            <option value="2">2 sauts</option>
            <option value="3">3 sauts</option>
            <option value="4" selected>4 sauts</option>
            <option value="5">5 sauts</option>
            <option value="6">6 sauts</option>
          </select>
        </div>
        <div>
          <button class="btn" id="btn-trace-chain">Tracer la chaîne</button>
        </div>
      </div>
      <div class="status-line" id="chain-status">Choisis un préréglage ou clique sur « Tracer la chaîne ».</div>
      <div id="chain-output"></div>
    </section>

    <!-- TAB 3: UNIVERSAL FTS5 SEARCH -->
    <section id="tab-search" class="panel">
      <div class="presets">
        <button class="chip" data-query="quantum mechanics semiconductor">quantum mechanics semiconductor</button>
        <button class="chip" data-query="artificial intelligence alignment">artificial intelligence alignment</button>
        <button class="chip" data-query="electromagnetism optical fiber">electromagnetism optical fiber</button>
        <button class="chip" data-query="feedback regulation stability">feedback regulation stability</button>
        <button class="chip" data-query="water cycle thermodynamics">water cycle thermodynamics</button>
        <button class="chip" data-query="riemann proof">riemann proof (abstention justifiée)</button>
      </div>
      <div class="controls">
        <div class="field wide">
          <label for="q-input">Requête sur les 208 346 nœuds (index FTS5)</label>
          <input id="q-input" type="text" value="quantum mechanics semiconductor" placeholder="Mots-clés scientifiques, historiques, géopolitiques…" />
        </div>
        <div class="field">
          <label for="q-limit">Limite</label>
          <select id="q-limit">
            <option value="6" selected>6 résultats</option>
            <option value="12">12 résultats</option>
            <option value="25">25 résultats</option>
          </select>
        </div>
        <div class="field">
          <label for="q-exec">Exécution opérateurs</label>
          <select id="q-exec">
            <option value="true" selected>Activée (read_only_fast)</option>
            <option value="false">Recherche seule</option>
          </select>
        </div>
        <div>
          <button class="btn" id="btn-run-query">Rechercher</button>
        </div>
      </div>
      <div class="status-line" id="query-status">Prêt pour une recherche FTS5 instantanée.</div>
      <div id="query-output"></div>
    </section>

    <!-- TAB 4: GOVERNANCE & METRICS -->
    <section id="tab-gov" class="panel">
      <div class="controls" style="justify-content: space-between; align-items: center;">
        <div>
          <div style="font-weight:700;">Contrat consommateur lecture seule &amp; métriques complètes</div>
          <div class="subtitle">Le calcul complet par catégorie parcourt les 3,3 Go de la base (~20 s, strictement lecture seule).</div>
        </div>
        <div style="display:flex; gap:10px;">
          <button class="btn secondary" id="btn-refresh-contract">Actualiser le contrat</button>
          <button class="btn" id="btn-load-metrics">Charger les métriques complètes (~20 s)</button>
        </div>
      </div>
      <div id="metrics-output"></div>
      <h3 style="margin-top:20px; margin-bottom:8px;">JSON du contrat consommateur (`/v1/consumer/contract`)</h3>
      <pre id="contract-json">Chargement…</pre>
    </section>
  </main>

  <script>
    const friezeIndex = {};
    let lastFriezeEntries = [];

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }
    function fmtNum(n) {
      return typeof n === "number" ? n.toLocaleString("fr-FR") : "—";
    }
    function fmtYear(y) {
      if (y === null || y === undefined) return "—";
      if (Math.abs(y) >= 1e9) return (y / 1e9).toFixed(2).replace(".", ",") + " Ga";
      if (Math.abs(y) >= 1e6) return (y / 1e6).toFixed(1).replace(".", ",") + " Ma";
      return String(y);
    }
    function labelFor(id) {
      const e = friezeIndex[id];
      if (!e) return id;
      const yr = e.start_year !== null && e.start_year !== undefined ? ` (${fmtYear(e.start_year)})` : "";
      return `${e.label}${yr}`;
    }

    // Tab switching
    function openTab(name) {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
      document.querySelectorAll(".panel").forEach(p => p.classList.toggle("active", p.id === "tab-" + name));
    }
    document.querySelectorAll(".tab-btn").forEach(b => b.addEventListener("click", () => openTab(b.dataset.tab)));

    // 1. Load consumer contract
    async function loadContract() {
      const t0 = performance.now();
      try {
        const res = await fetch("/v1/consumer/contract");
        const data = await res.json();
        const ms = (performance.now() - t0).toFixed(1);
        const snap = data.patrimony_snapshot || {};
        const gov = data.governance || {};

        document.getElementById("kpi-nodes").textContent = fmtNum(snap.canonical_nodes);
        document.getElementById("kpi-edges").textContent = fmtNum(snap.canonical_relations);
        document.getElementById("kpi-contracts").textContent = fmtNum(snap.total_contracts);
        document.getElementById("kpi-periods").textContent = fmtNum(snap.historical_periods);
        document.getElementById("kpi-events").textContent = fmtNum(snap.historical_events);
        document.getElementById("kpi-geo").textContent = fmtNum(snap.geopolitical_problems);

        const badges = [
          `<span class="badge ok">${esc(gov.readonly_consumer_release || "READONLY")}</span>`,
          `<span class="badge hold">FREEZE=${esc(gov.freeze_mutations || "HOLD")}</span>`,
          `<span class="badge info">KX108=${esc(gov.kx108_authority || "UNCHANGED")}</span>`,
          `<span class="badge ${gov.sqlite_query_only_active ? "ok" : "hold"}">SQLite query_only=${gov.sqlite_query_only_active ? "ON" : "OFF"}</span>`,
          `<span class="badge ok">FTS5=${snap.fts5_ready ? "ACTIF" : "INACTIF"} (${ms} ms)</span>`
        ];
        document.getElementById("gov-badges").innerHTML = badges.join("");
        document.getElementById("contract-json").textContent = JSON.stringify(data, null, 2);
      } catch (err) {
        document.getElementById("gov-badges").innerHTML = `<span class="badge hold">Erreur contrat : ${esc(err)}</span>`;
      }
    }

    // 2. Load frieze
    function renderFriezeCards() {
      const q = (document.getElementById("f-filter").value || "").trim().toLowerCase();
      const filtered = q
        ? lastFriezeEntries.filter(e =>
            `${e.id} ${e.label} ${e.domain} ${e.temporality} ${e.summary || ""} ${e.region || ""}`.toLowerCase().includes(q)
          )
        : lastFriezeEntries;

      const box = document.getElementById("frieze-cards");
      if (!filtered.length) {
        box.innerHTML = `<div class="banner warn">Aucune entrée trouvée pour ces filtres.</div>`;
        return;
      }
      box.innerHTML = filtered.map(e => {
        const range = e.end_year !== null && e.end_year !== undefined && e.end_year !== e.start_year
          ? `${fmtYear(e.start_year)} → ${fmtYear(e.end_year)}`
          : fmtYear(e.start_year);
        return `
          <div class="card">
            <div class="card-head">
              <div class="card-title">${esc(e.label)}</div>
              <span class="year-pill">${esc(range)}</span>
            </div>
            <div class="meta-row">
              <span class="tag domain">${esc(e.domain || "general")}</span>
              <span class="tag temp">${esc(e.temporality || "n/a")}</span>
              <span class="tag">${esc(e.kind)}</span>
              ${e.region ? `<span class="tag">${esc(e.region)}</span>` : ""}
            </div>
            <div class="card-summary">${esc(e.summary || "")}</div>
            <div class="card-foot">
              <span class="mono">${esc(e.id)}</span>
              <button class="btn small secondary" onclick="jumpToTrace('${esc(e.id)}')">Tracer la chaîne →</button>
            </div>
          </div>
        `;
      }).join("");
    }

    async function loadFrieze() {
      const params = new URLSearchParams();
      params.set("limit", "200");
      const temp = document.getElementById("f-temp").value;
      const dom = document.getElementById("f-domain").value;
      const sy = document.getElementById("f-start").value;
      const ey = document.getElementById("f-end").value;
      if (temp) params.set("temporality", temp);
      if (dom) params.set("domain", dom);
      if (sy !== "") params.set("start_year", sy);
      if (ey !== "") params.set("end_year", ey);

      const t0 = performance.now();
      document.getElementById("frieze-status").textContent = "Chargement de la frise…";
      try {
        const res = await fetch("/v1/frieze/timeline?" + params.toString());
        const data = await res.json();
        const ms = (performance.now() - t0).toFixed(1);
        lastFriezeEntries = data.entries || [];
        lastFriezeEntries.forEach(e => { friezeIndex[e.id] = e; });
        document.getElementById("frieze-status").innerHTML =
          `<span><strong>${fmtNum(data.count)}</strong> entrées chronologiques chargées en <strong>${ms} ms</strong> (lecture seule).</span>` +
          `<span><code>succession_is_causality=${data.succession_is_causality}</code></span>`;
        renderFriezeCards();
      } catch (err) {
        document.getElementById("frieze-status").textContent = "Erreur : " + err;
      }
    }

    // 3. Interdependency chain tracer
    window.jumpToTrace = function(nodeId) {
      document.getElementById("c-root").value = nodeId;
      openTab("chains");
      traceChain();
    };

    async function traceChain() {
      const root = (document.getElementById("c-root").value || "").trim();
      const maxDepth = parseInt(document.getElementById("c-depth").value, 10) || 4;
      if (!root) return;
      const t0 = performance.now();
      document.getElementById("chain-status").textContent = `Traçage depuis ${root}…`;
      try {
        const res = await fetch("/v1/frieze/timeline", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ trace_from: root, max_depth: maxDepth, limit: 10 })
        });
        const data = await res.json();
        const ms = (performance.now() - t0).toFixed(1);
        const nodes = data.chain_nodes || [];
        const edges = data.chain_edges || [];

        document.getElementById("chain-status").innerHTML =
          `<span>Racine résolue : <strong>${esc(labelFor(data.trace_root_resolved || root))}</strong> — <strong>${nodes.length}</strong> nœuds, <strong>${edges.length}</strong> arêtes en <strong>${ms} ms</strong>.</span>`;

        const out = document.getElementById("chain-output");
        if (!edges.length) {
          out.innerHTML = `<div class="banner warn">Aucune arête sortante/voisine trouvée pour <code>${esc(root)}</code> à profondeur ${maxDepth}.</div>`;
          return;
        }
        const byDepth = {};
        edges.forEach(ed => {
          const d = ed.depth || 1;
          (byDepth[d] = byDepth[d] || []).push(ed);
        });
        const html = Object.keys(byDepth).sort((a, b) => Number(a) - Number(b)).map(d => {
          const items = byDepth[d].map(ed => `
            <div class="edge-item">
              <span class="edge-node" onclick="jumpToTrace('${esc(ed.source)}')" title="${esc(ed.source)}">${esc(labelFor(ed.source))}</span>
              <span class="edge-pred">${esc(ed.predicate)}${ed.relation ? " · " + esc(ed.relation) : ""}</span>
              <span>→</span>
              <span class="edge-node" onclick="jumpToTrace('${esc(ed.target)}')" title="${esc(ed.target)}">${esc(labelFor(ed.target))}</span>
              ${ed.domain ? `<span class="tag domain">${esc(ed.domain)}</span>` : ""}
            </div>
          `).join("");
          return `<div class="hop-group"><div class="hop-title">Saut ${esc(d)} (${byDepth[d].length} relations)</div>${items}</div>`;
        }).join("");
        out.innerHTML = html;
      } catch (err) {
        document.getElementById("chain-status").textContent = "Erreur traçage : " + err;
      }
    }

    // 4. Universal FTS5 Search
    async function runQuery() {
      const q = (document.getElementById("q-input").value || "").trim();
      const limit = parseInt(document.getElementById("q-limit").value, 10) || 6;
      const execute = document.getElementById("q-exec").value === "true";
      if (!q) return;
      const t0 = performance.now();
      document.getElementById("query-status").textContent = "Recherche FTS5 en cours…";
      try {
        const res = await fetch("/v1/patrimony/query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query: q, limit, execute })
        });
        const data = await res.json();
        const ms = (performance.now() - t0).toFixed(1);
        const matched = data.matched_nodes || [];
        const ops = data.operators_dispatched || [];
        document.getElementById("query-status").innerHTML =
          `<span>Statut : <strong>${esc(data.status)}</strong> — <strong>${matched.length}</strong> nœuds trouvés, <strong>${ops.length}</strong> opérateurs mobilisés en <strong>${ms} ms</strong> (FTS5=${data.fts5_used ? "OUI" : "NON"}).</span>`;

        const out = document.getElementById("query-output");
        let html = "";
        if (data.status === "justified_abstention") {
          html += `<div class="banner warn"><strong>Abstention justifiée :</strong> problème ouvert ou preuve non établie dans le patrimoine (<code>open_problem_proof_claimed=${data.open_problem_proof_claimed}</code>).</div>`;
        }
        if (matched.length) {
          html += `<div class="cards">` + matched.map(m => `
            <div class="card">
              <div class="card-title">${esc(m.label || m.id)}</div>
              <div class="meta-row">
                <span class="tag">${esc(m.kind || "node")}</span>
                <span class="tag domain">${esc(m.domain || "general")}</span>
              </div>
              <div class="card-foot">
                <span class="mono">${esc(m.id)}</span>
                <button class="btn small secondary" onclick="jumpToTrace('${esc(m.id)}')">Explorer →</button>
              </div>
            </div>
          `).join("") + `</div>`;
        }
        if (ops.length) {
          html += `<div class="hop-group" style="margin-top:16px;"><div class="hop-title">Opérateurs mobilisés (${ops.length})</div>` +
            `<div class="meta-row">${ops.map(op => `<span class="tag temp">${esc(op)}</span>`).join("")}</div>` +
            `<details style="margin-top:10px;"><summary style="cursor:pointer; color:var(--accent);">Voir les résultats détaillés JSON</summary><pre>${esc(JSON.stringify(data.operator_results || [], null, 2))}</pre></details></div>`;
        }
        out.innerHTML = html || `<div class="banner">Aucun nœud correspondant.</div>`;
      } catch (err) {
        document.getElementById("query-status").textContent = "Erreur recherche : " + err;
      }
    }

    // 5. Full metrics (on demand)
    async function loadMetrics() {
      const box = document.getElementById("metrics-output");
      box.innerHTML = `<div class="banner">Scan complet en lecture seule de la base canonique (3,3 Go)… merci de patienter ~20 secondes.</div>`;
      const t0 = performance.now();
      try {
        const res = await fetch("/v1/patrimony/metrics");
        const data = await res.json();
        const ms = ((performance.now() - t0) / 1000).toFixed(2);
        const cats = data.categories || {};
        const rows = Object.entries(cats)
          .sort((a, b) => (b[1].node_count || 0) - (a[1].node_count || 0))
          .map(([name, info]) => `
            <tr>
              <td><strong>${esc(name)}</strong></td>
              <td>${fmtNum(info.node_count)}</td>
              <td>${((info.serialized_payload_bytes || 0) / (1024 * 1024)).toFixed(2)} Mo</td>
              <td class="mono">${Object.keys(info.kinds || {}).slice(0, 6).join(", ")}</td>
            </tr>
          `).join("");
        box.innerHTML = `
          <div class="banner">Chargé en <strong>${ms} s</strong> — <strong>${fmtNum(data.edge_count)}</strong> relations canoniques.</div>
          <table>
            <thead><tr><th>Catégorie</th><th>Nœuds</th><th>Payload sérialisé</th><th>Types principaux</th></tr></thead>
            <tbody>${rows}</tbody>
          </table>
        `;
      } catch (err) {
        box.innerHTML = `<div class="banner err">Erreur chargement métriques : ${esc(err)}</div>`;
      }
    }

    // Bind events
    document.getElementById("btn-load-frieze").addEventListener("click", loadFrieze);
    document.getElementById("f-filter").addEventListener("input", renderFriezeCards);
    document.getElementById("btn-trace-chain").addEventListener("click", traceChain);
    document.getElementById("btn-run-query").addEventListener("click", runQuery);
    document.getElementById("q-input").addEventListener("keydown", e => { if (e.key === "Enter") runQuery(); });
    document.getElementById("btn-refresh-contract").addEventListener("click", loadContract);
    document.getElementById("btn-load-metrics").addEventListener("click", loadMetrics);

    document.querySelectorAll("[data-trace]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.getElementById("c-root").value = btn.dataset.trace;
        document.getElementById("c-depth").value = btn.dataset.depth || "4";
        traceChain();
      });
    });
    document.querySelectorAll("[data-query]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.getElementById("q-input").value = btn.dataset.query;
        runQuery();
      });
    });

    // Initial boot
    loadContract();
    loadFrieze();
    traceChain();
  </script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the self-contained, strictly read-only loopback explorer HTML."""
    return _EXPLORER_HTML

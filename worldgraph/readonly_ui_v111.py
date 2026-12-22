"""UWG V1.15 Unified 2-Tab Knowledge Maps UI (Vision globale + Stack Obsidia) with Tree34 Root & Real Browser History."""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph — Vision Globale Tree34 &amp; Stack Obsidia</title>
  <script src="/static/cytoscape.min.js"></script>
  <style>
    :root {
      --bg: #070b16;
      --surface: #0f1628;
      --surface-2: #162038;
      --border: #243356;
      --text: #eef3ff;
      --muted: #92a4c9;
      --accent: #38bdf8;
      --green: #34d399;
      --amber: #fbbf24;
      --red: #f87171;
      --purple: #a78bfa;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0; padding: 0; height: 100%; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg); color: var(--text);
    }
    .shell { display: flex; flex-direction: column; height: 100vh; width: 100vw; }

    /* TOP BAR */
    .topbar {
      background: linear-gradient(180deg, #101830 0%, #0b1122 100%);
      border-bottom: 1px solid var(--border);
      padding: 9px 14px;
      display: flex; flex-direction: column; gap: 8px; flex-shrink: 0;
    }
    .top-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .brand { display: flex; align-items: center; gap: 7px; font-weight: 800; font-size: 0.96rem; cursor: pointer; white-space: nowrap; }
    .brand-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--green); box-shadow: 0 0 10px var(--green); }

    /* EXACTLY 2 TABS */
    .tab-switch {
      display: inline-flex; background: #070c18; border: 1px solid var(--border); border-radius: 9px; padding: 2px; gap: 3px;
    }
    .tab-btn {
      background: transparent; color: var(--muted); border: none; border-radius: 7px;
      padding: 6px 13px; font-size: 0.83rem; font-weight: 800; cursor: pointer;
    }
    .tab-btn:hover { color: #fff; }
    .tab-btn.active { background: #1a3561; color: #fff; }

    .hist-btns { display: inline-flex; gap: 4px; }
    .search-wrap { flex: 1; min-width: 220px; display: flex; gap: 6px; }
    .search-input {
      flex: 1; background: #060a14; color: #fff; border: 1.5px solid #2d4270;
      border-radius: 9px; padding: 7px 12px; font-size: 0.88rem;
    }
    .search-input:focus { outline: none; border-color: var(--accent); }
    .btn {
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 8px; padding: 6px 10px; font-size: 0.78rem; font-weight: 700; cursor: pointer; white-space: nowrap;
    }
    .btn:hover { border-color: var(--accent); color: #fff; }
    .btn.primary { background: linear-gradient(135deg, #38bdf8, #6366f1); color: #050b16; border: none; }
    .btn.active { background: #1a3561; border-color: var(--accent); color: #fff; }
    .btn.cross-on { background: #0e384f; border-color: #38bdf8; color: #7dd3fc; }
    .gov-pill {
      font-size: 0.72rem; color: #b7f5de; background: #0c2920; border: 1px solid #1e6b53;
      border-radius: 999px; padding: 4px 10px; font-weight: 600; white-space: nowrap;
    }
    .nav-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
    .breadcrumbs { display: flex; align-items: center; flex-wrap: wrap; gap: 5px; font-size: 0.79rem; }
    .crumb {
      background: var(--surface-2); border: 1px solid var(--border); color: #d6e4ff;
      border-radius: 6px; padding: 3px 8px; cursor: pointer; max-width: 195px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .crumb.current { border-color: var(--accent); background: #193159; color: #fff; font-weight: 700; }
    .crumb-sep { color: var(--muted); }
    .filter-bar { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    select.mini-select {
      background: #070c18; color: #eef3ff; border: 1px solid var(--border);
      border-radius: 7px; padding: 5px 8px; font-size: 0.77rem; font-weight: 600;
    }

    /* MAIN PANELS */
    .tab-panel { display: none; flex: 1; min-height: 0; }
    .tab-panel.active { display: flex; }

    /* TAB 1: VISION GLOBALE (3 COLUMNS) */
    .body-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: 270px minmax(0, 1fr) 340px; }
    @media (max-width: 1100px) { .body-grid { grid-template-columns: 230px minmax(0, 1fr) 295px; } }

    .sidebar { background: var(--surface); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; }
    .sidebar-head { padding: 8px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 6px; }
    .sidebar-filter { width: 100%; background: #070c18; color: #fff; border: 1px solid var(--border); border-radius: 7px; padding: 6px 9px; font-size: 0.79rem; }
    .sidebar-scroll { flex: 1; overflow-y: auto; padding: 7px; }
    details.cat-folder { margin-bottom: 5px; border: 1px solid rgba(36,51,86,0.65); border-radius: 8px; background: rgba(15,22,40,0.6); }
    details.cat-folder > summary {
      list-style: none; cursor: pointer; padding: 6px 8px; font-size: 0.79rem; font-weight: 800; color: #e4edff;
      display: flex; justify-content: space-between; align-items: center; user-select: none;
    }
    details.cat-folder > summary::-webkit-details-marker { display: none; }
    .folder-body { padding: 2px 5px 6px; display: flex; flex-direction: column; gap: 2px; }
    .tree-item {
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      padding: 5px 7px; border-radius: 6px; font-size: 0.76rem; color: #cddaf5; cursor: pointer;
    }
    .tree-item:hover { background: #1a2a4d; color: #fff; }
    .tree-item.active { background: #193463; color: #fff; font-weight: 700; border: 1px solid rgba(56,189,248,0.45); }
    .dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; display: inline-block; }
    .cnt { font-size: 0.69rem; color: var(--muted); white-space: nowrap; }

    /* CENTER: CYTOSCAPE MAP */
    .map-stage { position: relative; background: radial-gradient(circle at 50% 45%, #111c36 0%, #070b16 78%); min-height: 0; overflow: hidden; }
    #cy { width: 100%; height: 100%; display: block; }
    .empty-overlay {
      position: absolute; inset: 0; display: none; align-items: center; justify-content: center;
      pointer-events: none; z-index: 8; padding: 24px;
    }
    .empty-card {
      pointer-events: auto; background: rgba(15,22,40,0.96); border: 1.5px solid var(--amber);
      border-radius: 14px; padding: 20px 24px; max-width: 460px; text-align: center;
    }
    .map-hud-top {
      position: absolute; top: 10px; left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: center; pointer-events: none; gap: 8px; z-index: 5;
    }
    .map-badge {
      pointer-events: auto; background: rgba(9,14,28,0.9); border: 1px solid var(--border);
      border-radius: 9px; padding: 6px 11px; font-size: 0.77rem; color: #dbe7ff;
    }
    .map-controls { pointer-events: auto; display: flex; gap: 5px; }
    .map-hud-bottom {
      position: absolute; bottom: 10px; left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: flex-end; pointer-events: none; gap: 8px; z-index: 5;
    }
    .legend-chips { pointer-events: auto; display: flex; flex-wrap: wrap; gap: 5px; max-width: 72%; }
    .legend-chip {
      display: inline-flex; align-items: center; gap: 5px; background: rgba(9,14,28,0.88);
      border: 1px solid var(--border); border-radius: 999px; padding: 3px 9px; font-size: 0.71rem; color: #dce7ff;
    }
    .map-hint {
      background: rgba(9,14,28,0.82); border: 1px solid var(--border); border-radius: 8px;
      padding: 4px 9px; font-size: 0.71rem; color: var(--muted); white-space: nowrap;
    }
    .edge-hover-tip {
      position: absolute; display: none; pointer-events: none; background: rgba(7,11,22,0.96);
      border: 1px solid var(--accent); border-radius: 8px; padding: 6px 10px; font-size: 0.77rem; color: #fff; max-width: 280px; z-index: 20;
    }

    /* RIGHT INSPECTOR */
    .inspector { background: var(--surface); border-left: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; overflow-y: auto; padding: 13px; gap: 12px; }
    .card-section { border-bottom: 1px solid rgba(36,51,86,0.75); padding-bottom: 10px; }
    .card-section:last-child { border-bottom: none; }
    .pill-row { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; margin-bottom: 6px; }
    .dom-pill { font-size: 0.71rem; font-weight: 800; padding: 2px 9px; border-radius: 999px; color: #050b16; }
    .meta-pill { font-size: 0.7rem; padding: 2px 8px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); }
    .st-est { background: #0e3226; color: var(--green); border: 1px solid #1e6b53; font-weight: 700; }
    .st-cand { background: #102646; color: var(--accent); border: 1px solid #264f87; font-weight: 700; }
    .st-uncl { background: #2c220c; color: var(--amber); border: 1px solid #7c5c19; font-weight: 700; }
    .node-title { margin: 0 0 6px; font-size: 1.03rem; line-height: 1.3; color: #fff; }
    .node-summary { font-size: 0.82rem; color: #cdd9f4; line-height: 1.48; }
    .sec-title { font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.45px; color: var(--muted); margin-bottom: 6px; display: flex; justify-content: space-between; }
    .item-list { display: flex; flex-direction: column; gap: 5px; }
    .link-row { background: var(--surface-2); border: 1px solid var(--border); border-radius: 9px; padding: 7px 9px; cursor: pointer; }
    .link-row:hover { border-color: var(--accent); background: #1c2c50; }
    .link-why { font-size: 0.71rem; color: var(--amber); font-weight: 600; margin-bottom: 2px; }
    .link-why.cross { color: #7dd3fc; }
    .link-main { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 0.81rem; font-weight: 700; color: #fff; }
    .src-row { background: #0b1121; border: 1px solid var(--border); border-radius: 8px; padding: 6px 9px; font-size: 0.76rem; color: #d6e2fb; }
    .src-meta { font-size: 0.69rem; color: var(--muted); margin-top: 2px; }

    /* TAB 2: STACK OBSIDIA */
    .stack-page {
      flex: 1; overflow-y: auto; padding: 16px 20px 36px; display: flex; flex-direction: column; gap: 14px;
      max-width: 1440px; width: 100%; margin: 0 auto;
    }
    .stack-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 14px; }
    .panel-box { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }
    .panel-box h3 { margin: 0 0 9px; font-size: 0.88rem; color: var(--accent); text-transform: uppercase; letter-spacing: 0.4px; }
    .op-pill { display: inline-block; border-radius: 6px; padding: 3px 8px; font-size: 0.75rem; font-weight: 700; margin: 2px 5px 4px 0; }
    .op-exec { background: #0e3226; color: var(--green); border: 1px solid #1e6b53; }
    .op-prop { background: #2c220c; color: var(--amber); border: 1px solid #7c5c19; }
    .op-err { background: #2f1414; color: var(--red); border: 1px solid #7f2929; }
    pre.code {
      background: #060a14; border: 1px solid var(--border); border-radius: 8px;
      padding: 10px; font-size: 0.76rem; color: #c4d6fb; overflow: auto; max-height: 260px; white-space: pre-wrap; margin: 8px 0 0;
    }
    table.audit-table { width: 100%; border-collapse: collapse; font-size: 0.79rem; margin-top: 8px; }
    table.audit-table th, table.audit-table td { padding: 6px 8px; border-bottom: 1px solid var(--border); text-align: left; }
    table.audit-table th { background: var(--surface-2); color: var(--muted); font-size: 0.72rem; text-transform: uppercase; }

    /* AUDIT MODAL */
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(3,6,14,0.82); display: none; align-items: center; justify-content: center; z-index: 50; padding: 20px;
    }
    .modal-backdrop.open { display: flex; }
    .modal-card {
      background: var(--surface); border: 1.5px solid var(--border); border-radius: 14px;
      width: min(1120px, 96vw); max-height: 88vh; display: flex; flex-direction: column; overflow: hidden;
    }
    .modal-head { padding: 12px 16px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; background: var(--surface-2); }
    .modal-body { padding: 16px; overflow-y: auto; }
    .kpi-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; margin-bottom: 14px; }
    .kpi { background: #0a1020; border: 1px solid var(--border); border-radius: 9px; padding: 9px 11px; }
    .kpi .kl { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; }
    .kpi .kv { font-size: 1.12rem; font-weight: 800; color: #fff; margin-top: 2px; }
  </style>
</head>
<body>
  <div class="shell">
    <!-- TOP BAR -->
    <header class="topbar">
      <div class="top-row">
        <div class="brand" id="btn-home" title="Retour à la racine Tree34">
          <span class="brand-dot"></span>
          <span>Universal World Graph</span>
        </div>

        <!-- EXACTLY 2 TABS -->
        <div class="tab-switch" role="tablist">
          <button class="tab-btn active" data-tab="global">Vision globale</button>
          <button class="tab-btn" data-tab="stack">Stack Obsidia</button>
        </div>

        <!-- REAL BROWSER HISTORY BUTTONS -->
        <div class="hist-btns">
          <button class="btn" id="btn-back" title="Précédent (historique navigateur / bouton souris)">◀</button>
          <button class="btn" id="btn-fwd" title="Suivant (historique navigateur / bouton souris)">▶</button>
        </div>

        <div class="search-wrap">
          <input id="search-input" class="search-input" type="text" placeholder="Rechercher dans le patrimoine (ex : oscillateur, quantique, semi-conducteurs, eau, IA…)" />
          <button class="btn primary" id="btn-search">Rechercher</button>
        </div>

        <button class="btn" id="btn-open-audit">Bilan Audit &amp; 34 Arbres</button>
        <span class="gov-pill" id="gov-pill">FREEZE=HOLD · KX108 intact</span>
      </div>

      <div class="nav-row">
        <div class="breadcrumbs" id="breadcrumbs"></div>
        <div class="filter-bar">
          <select id="sel-status" class="mini-select" title="Filtrer par statut de rattachement Tree34">
            <option value="ALL">Rattachement : Tous (Établis + Candidats)</option>
            <option value="ESTABLISHED">Établis uniquement (base canonique)</option>
            <option value="CANDIDATE">Candidats uniquement (sur preuves)</option>
          </select>
          <button class="btn" id="btn-cross-only">Ponts inter-arbres / domaines : OFF</button>
          <button class="btn active" id="btn-depth-2">2 niveaux</button>
          <button class="btn" id="btn-depth-1">1 niveau</button>
        </div>
      </div>
    </header>

    <!-- TAB 1: VISION GLOBALE (TREE34 ROOT + CYTOSCAPE MAP + INSPECTOR) -->
    <section id="panel-global" class="tab-panel active">
      <div class="body-grid">
        <!-- LEFT: TREE34 8 CATEGORIES / 34 TREES -->
        <aside class="sidebar">
          <div class="sidebar-head">
            <input id="sidebar-filter" class="sidebar-filter" type="text" placeholder="Filtrer les 34 arbres…" />
            <div style="display:flex; gap:5px;">
              <button class="btn active" style="flex:1;" id="btn-root-tree34">Racine Tree34</button>
              <button class="btn" style="flex:1;" id="btn-jump-osc">Oscillateur ↔ RLC</button>
            </div>
          </div>
          <div class="sidebar-scroll" id="sidebar-scroll">Chargement de Tree34…</div>
        </aside>

        <!-- CENTER: CYTOSCAPE.JS MAP -->
        <main class="map-stage">
          <div class="map-hud-top">
            <div class="map-badge" id="map-status">Racine Tree34 — chargement…</div>
            <div class="map-controls">
              <button class="btn" id="btn-fit">Ajuster</button>
              <button class="btn" id="btn-zoom-in">+</button>
              <button class="btn" id="btn-zoom-out">−</button>
            </div>
          </div>

          <div id="cy"></div>
          <div class="edge-hover-tip" id="edge-hover-tip"></div>
          <div class="empty-overlay" id="empty-overlay">
            <div class="empty-card">
              <h3 style="margin:0 0 8px; color:var(--amber);">Aucun résultat trouvé</h3>
              <div id="empty-message" style="font-size:0.86rem; color:#dbe7ff; margin-bottom:14px;"></div>
              <button class="btn primary" id="btn-empty-back">Revenir à la racine Tree34</button>
            </div>
          </div>

          <div class="map-hud-bottom">
            <div class="legend-chips" id="legend-chips"></div>
            <div class="map-hint">Molette = zoom · Clic = fiche + sources · Double-clic = ouvrir branche / notion · Souris ◀/▶ = historique</div>
          </div>
        </main>

        <!-- RIGHT: SELECTED NODE + TREE34 ATTACHMENTS + REAL SOURCES + BRIDGES -->
        <aside class="inspector" id="inspector">
          <div class="card-section">
            <h2 class="node-title">Racine structurelle Tree34</h2>
            <div class="node-summary">Chargement du bilan chiffré des 34 arbres…</div>
          </div>
        </aside>
      </div>
    </section>

    <!-- TAB 2: STACK OBSIDIA (EXPLOITABLE INTEGRATION + REAL OPERATORS VS PROPOSED) -->
    <section id="panel-stack" class="tab-panel">
      <div class="stack-page">
        <div class="panel-box">
          <h3>Interface consommateur Obsidia — Test en direct (Lecture seule · FREEZE=HOLD · KX108 intact)</h3>
          <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
            <input id="stack-query-input" class="search-input" type="text" value="oscillator rlc diffusion" placeholder="Requête consommateur Obsidia…" />
            <button class="btn primary" id="btn-run-stack">Exécuter via /v1/patrimony/query (execute=true)</button>
            <button class="btn" data-sq="quantum mechanics semiconductor">Quantique → Semi-conducteurs</button>
            <button class="btn" data-sq="artificial intelligence alignment">IA &amp; Alignement</button>
            <button class="btn" data-sq="riemann proof">Problème ouvert (abstention)</button>
          </div>
          <div id="stack-status-line" style="font-size:0.82rem; color:var(--muted);">Prêt.</div>
        </div>

        <div class="stack-grid">
          <div class="panel-box">
            <h3>1. Opérateurs réellement exécutés vs proposés</h3>
            <div id="stack-ops-box" style="font-size:0.82rem; color:var(--muted);">Lance une requête pour inspecter les opérateurs réellement exécutés et leurs réponses.</div>
          </div>
          <div class="panel-box">
            <h3>2. Relations typées &amp; provenances réelles</h3>
            <div id="stack-rels-box" style="font-size:0.82rem; color:var(--muted);">Affiche les fiches retrouvées, leurs identifiants stables Tree34 et leurs relations typées SQLite.</div>
          </div>
        </div>

        <div class="stack-grid">
          <div class="panel-box">
            <h3>3. Véritables réponses des opérateurs exécutés (JSON)</h3>
            <pre class="code" id="stack-op-results-json">{}</pre>
          </div>
          <div class="panel-box">
            <h3>4. Contrat Python exploitable par les composants Obsidia</h3>
            <div style="font-size:0.79rem; color:var(--muted);">Identifiants stables Tree34 (`T01`..`T34`), relations typées, provenance et opérateurs vérifiés :</div>
            <pre class="code" id="stack-python-snippet"></pre>
          </div>
        </div>
      </div>
    </section>
  </div>

  <!-- MODAL: AUDIT QUALITE & BILAN CHIFFRE TREE34 -->
  <div class="modal-backdrop" id="audit-modal">
    <div class="modal-card">
      <div class="modal-head">
        <strong>Bilan V1.15 — Audit Qualité des 208 346 fiches &amp; Rattachement Tree34 (Index dérivé · FREEZE=HOLD)</strong>
        <button class="btn" id="btn-close-audit">Fermer ✕</button>
      </div>
      <div class="modal-body" id="audit-modal-body">Chargement du rapport d'audit…</div>
    </div>
  </div>

  <script>
    const state = {
      tab: "global",            // 'global' | 'stack'
      view: "tree34_root",      // 'tree34_root' | 'tree_branch' | 'node' | 'no_results'
      treeId: null,
      nodeId: null,
      query: "",
      statusFilter: "ALL",      // 'ALL' | 'ESTABLISHED' | 'CANDIDATE'
      crossOnly: false,
      depth: 2,
      selectedNodeId: null,
      breadcrumbs: [{ view: "tree34_root", label: "Racine Tree34" }],
      rootData: null,
      graphData: null,
      selectedDetail: null,
      cy: null,
      restoringHistory: false,
      viewportTimer: null,
    };

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }
    function fmtNum(n) { return typeof n === "number" ? n.toLocaleString("fr-FR") : "—"; }
    function shortLabel(s, max = 24) { const t = String(s || ""); return t.length > max ? t.slice(0, max - 1) + "…" : t; }

    // --- TRUE BROWSER HISTORY (pushState / replaceState / popstate + zoom/pan restoration) ---
    function serializeNavState(includeViewport = true) {
      const vp = (includeViewport && state.cy)
        ? { zoom: Number(state.cy.zoom().toFixed(3)), pan: { x: Math.round(state.cy.pan().x), y: Math.round(state.cy.pan().y) } }
        : null;
      return {
        tab: state.tab,
        view: state.view,
        treeId: state.treeId,
        nodeId: state.nodeId,
        query: state.query,
        statusFilter: state.statusFilter,
        crossOnly: state.crossOnly,
        depth: state.depth,
        selectedNodeId: state.selectedNodeId,
        breadcrumbs: state.breadcrumbs.slice(-8),
        viewport: vp,
      };
    }

    function buildUrlFromState(st) {
      const p = new URLSearchParams();
      p.set("tab", st.tab);
      p.set("view", st.view);
      if (st.treeId) p.set("tree", String(st.treeId));
      if (st.nodeId) p.set("node", st.nodeId);
      if (st.query) p.set("q", st.query);
      if (st.statusFilter !== "ALL") p.set("status", st.statusFilter);
      if (st.crossOnly) p.set("cross", "1");
      if (st.depth !== 2) p.set("depth", String(st.depth));
      if (st.viewport) {
        p.set("z", String(st.viewport.zoom));
        p.set("px", String(st.viewport.pan.x));
        p.set("py", String(st.viewport.pan.y));
      }
      return "?" + p.toString();
    }

    function commitHistory(mode = "push") {
      if (state.restoringHistory) return;
      const snap = serializeNavState(true);
      const url = buildUrlFromState(snap);
      if (mode === "replace") window.history.replaceState(snap, "", url);
      else window.history.pushState(snap, "", url);
    }

    function scheduleViewportSave() {
      if (state.restoringHistory || !state.cy) return;
      clearTimeout(state.viewportTimer);
      state.viewportTimer = setTimeout(() => commitHistory("replace"), 180);
    }

    function restoreViewportIfPresent(vp) {
      if (!vp || !state.cy) return;
      if (typeof vp.zoom === "number" && vp.pan && typeof vp.pan.x === "number") {
        state.cy.viewport({ zoom: vp.zoom, pan: vp.pan });
      }
    }

    window.addEventListener("popstate", async ev => {
      const st = ev.state;
      if (!st) return;
      state.restoringHistory = true;
      try {
        state.tab = st.tab || "global";
        state.view = st.view || "tree34_root";
        state.treeId = st.treeId || null;
        state.nodeId = st.nodeId || null;
        state.query = st.query || "";
        state.statusFilter = st.statusFilter || "ALL";
        state.crossOnly = !!st.crossOnly;
        state.depth = st.depth || 2;
        state.selectedNodeId = st.selectedNodeId || null;
        state.breadcrumbs = Array.isArray(st.breadcrumbs) && st.breadcrumbs.length ? st.breadcrumbs : [{ view: "tree34_root", label: "Racine Tree34" }];

        syncFilterControlsUI();
        applyTabUI();

        if (state.view === "tree34_root") {
          renderTree34RootInCy(st.viewport);
        } else if (state.view === "tree_branch" && state.treeId) {
          await openTreeBranch(state.treeId, null, { pushHistory: false, restoreVp: st.viewport });
        } else if (state.view === "node" && state.nodeId) {
          await openNodeNeighborhood(state.nodeId, null, { pushHistory: false, restoreVp: st.viewport });
        } else if (state.view === "no_results" && state.query) {
          await executeSearch(state.query, { pushHistory: false });
        }
        renderBreadcrumbs();
      } finally {
        state.restoringHistory = false;
      }
    });

    // --- UI HELPERS ---
    function syncFilterControlsUI() {
      document.getElementById("sel-status").value = state.statusFilter;
      document.getElementById("btn-depth-1").classList.toggle("active", state.depth === 1);
      document.getElementById("btn-depth-2").classList.toggle("active", state.depth === 2);
      const btn = document.getElementById("btn-cross-only");
      btn.classList.toggle("cross-on", state.crossOnly);
      btn.textContent = `Ponts inter-arbres / domaines : ${state.crossOnly ? "ON" : "OFF"}`;
      document.getElementById("search-input").value = state.query || "";
    }

    function applyTabUI() {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === state.tab));
      document.getElementById("panel-global").classList.toggle("active", state.tab === "global");
      document.getElementById("panel-stack").classList.toggle("active", state.tab === "stack");
      if (state.tab === "global" && state.cy) setTimeout(() => state.cy.resize(), 40);
      if (state.tab === "stack") {
        const curQ = state.query || state.selectedDetail?.node?.label || document.getElementById("stack-query-input").value;
        if (curQ) document.getElementById("stack-query-input").value = curQ;
        if (!document.getElementById("stack-python-snippet").textContent.trim()) runStackQuery();
      }
    }

    function pushCrumb(item) {
      const idx = state.breadcrumbs.findIndex(c => c.view === item.view && c.treeId === item.treeId && c.nodeId === item.nodeId);
      if (idx >= 0) state.breadcrumbs = state.breadcrumbs.slice(0, idx + 1);
      else {
        state.breadcrumbs.push(item);
        if (state.breadcrumbs.length > 8) state.breadcrumbs.splice(1, 1);
      }
      renderBreadcrumbs();
    }

    function renderBreadcrumbs() {
      const el = document.getElementById("breadcrumbs");
      el.innerHTML = state.breadcrumbs.map((c, idx) => {
        const cur = idx === state.breadcrumbs.length - 1;
        return `${idx > 0 ? '<span class="crumb-sep">›</span>' : ''}<span class="crumb ${cur ? 'current' : ''}" data-cidx="${idx}" title="${esc(c.label)}">${esc(shortLabel(c.label, 24))}</span>`;
      }).join("");
      el.querySelectorAll("[data-cidx]").forEach(elC => {
        elC.addEventListener("click", () => {
          const item = state.breadcrumbs[Number(elC.dataset.cidx)];
          state.breadcrumbs = state.breadcrumbs.slice(0, Number(elC.dataset.cidx) + 1);
          if (item.view === "tree34_root") openTree34Root(true);
          else if (item.view === "tree_branch") openTreeBranch(item.treeId, item.label, { pushHistory: true });
          else if (item.view === "node") openNodeNeighborhood(item.nodeId, item.label, { pushHistory: true });
        });
      });
    }

    // --- INIT CYTOSCAPE.JS ---
    function initCytoscape() {
      state.cy = cytoscape({
        container: document.getElementById("cy"),
        minZoom: 0.25, maxZoom: 3.0, wheelSensitivity: 0.22,
        style: [
          {
            selector: "node",
            style: {
              "background-color": "data(color)",
              "label": "data(shortLabel)",
              "color": "#f1f5ff", "font-size": "10.5px", "font-weight": 700,
              "text-valign": "bottom", "text-margin-y": 5,
              "text-background-color": "#070b16", "text-background-opacity": 0.86,
              "text-background-padding": "3px", "text-background-shape": "roundrectangle",
              "width": "data(size)", "height": "data(size)",
              "border-width": 2.5, "border-color": "#070b16"
            }
          },
          { selector: "node[attStatus='ESTABLISHED']", style: { "border-color": "#34d399", "border-width": 3 } },
          { selector: "node[?isCenter]", style: { "border-color": "#ffffff", "border-width": 3.5, "font-size": "12px", "z-index": 20 } },
          { selector: "node.selected-node", style: { "border-color": "#38bdf8", "border-width": 4, "overlay-color": "#38bdf8", "overlay-opacity": 0.16, "overlay-padding": 7 } },
          { selector: "node.dimmed", style: { "opacity": 0.25 } },
          {
            selector: "edge",
            style: {
              "curve-style": "bezier", "target-arrow-shape": "triangle",
              "line-color": "#475569", "target-arrow-color": "#475569",
              "width": 1.6, "opacity": 0.72, "label": "data(shortEdgeLabel)",
              "font-size": "9px", "color": "#cbd5f5",
              "text-background-color": "#070b16", "text-background-opacity": 0.82,
              "text-background-padding": "2px", "text-rotation": "autorotate"
            }
          },
          { selector: "edge[?crossDomain]", style: { "line-color": "#38bdf8", "target-arrow-color": "#38bdf8", "line-style": "dashed", "width": 2.3, "opacity": 0.9 } },
          { selector: "edge[attStatus='ESTABLISHED']", style: { "line-color": "#34d399", "target-arrow-color": "#34d399", "line-style": "solid", "width": 2.4 } },
          { selector: "edge.hidden-by-filter", style: { "display": "none" } },
          { selector: "edge.dimmed", style: { "opacity": 0.15 } }
        ]
      });

      state.cy.on("pan zoom", scheduleViewportSave);

      state.cy.on("tap", "node", ev => {
        const d = ev.target.data();
        if (d.treeRootId) {
          openTreeBranch(d.treeRootId, `${d.treeCode} · ${d.label}`, { pushHistory: true });
          return;
        }
        selectNodeOnMap(d.id);
      });

      state.cy.on("dbltap", "node", ev => {
        const d = ev.target.data();
        if (d.treeRootId) openTreeBranch(d.treeRootId, `${d.treeCode} · ${d.label}`, { pushHistory: true });
        else if (d.id) openNodeNeighborhood(d.id, d.label, { pushHistory: true });
      });

      const tip = document.getElementById("edge-hover-tip");
      state.cy.on("mouseover", "edge", ev => {
        const ed = ev.target.data();
        const rp = ev.renderedPosition || { x: 40, y: 40 };
        tip.innerHTML = `<strong>${esc(ed.edgeLabel || "")}</strong>` +
          (ed.rawPredicate ? `<br/><span style="color:var(--muted); font-size:0.7rem;">Type : ${esc(ed.rawPredicate)}</span>` : "");
        tip.style.left = Math.min(window.innerWidth - 320, rp.x + 14) + "px";
        tip.style.top = Math.max(10, rp.y + 14) + "px";
        tip.style.display = "block";
      });
      state.cy.on("mouseout", "edge", () => { tip.style.display = "none"; });
    }

    function applyCrossFilter() {
      if (!state.cy) return;
      state.cy.edges().forEach(ed => {
        const isCross = !!ed.data("crossDomain");
        if (state.crossOnly && state.view !== "tree34_root" && !isCross) ed.addClass("hidden-by-filter");
        else ed.removeClass("hidden-by-filter");
      });
      syncFilterControlsUI();
      if (state.selectedDetail) renderInspectorNode(state.selectedDetail);
    }

    // --- LOAD TREE34 ROOT ---
    async function bootTree34() {
      const res = await fetch("/v1/explore/tree34/root");
      const data = await res.json();
      state.rootData = data;
      const qa = data.quality_audit_totals || {};
      const t34 = data.tree34_organization || {};
      document.getElementById("gov-pill").textContent =
        `FREEZE=HOLD · ${fmtNum(qa.total_nodes)} fiches · ${t34.unclassified_pct ?? "—"}% non classées · KX108 intact`;
      renderSidebarTrees();

      // Check if URL already encodes a state (e.g. page reload / deep link)
      const sp = new URLSearchParams(location.search);
      state.tab = sp.get("tab") === "stack" ? "stack" : "global";
      state.statusFilter = sp.get("status") || "ALL";
      state.crossOnly = sp.get("cross") === "1";
      state.depth = Number(sp.get("depth") || "2");
      const initVp = sp.get("z") ? { zoom: Number(sp.get("z")), pan: { x: Number(sp.get("px") || 0), y: Number(sp.get("py") || 0) } } : null;
      syncFilterControlsUI();
      applyTabUI();

      if (sp.get("view") === "tree_branch" && sp.get("tree")) {
        await openTreeBranch(Number(sp.get("tree")), null, { pushHistory: false, restoreVp: initVp });
      } else if (sp.get("view") === "node" && sp.get("node")) {
        await openNodeNeighborhood(sp.get("node"), null, { pushHistory: false, restoreVp: initVp });
      } else if (sp.get("q")) {
        await executeSearch(sp.get("q"), { pushHistory: false });
      } else {
        openTree34Root(false, initVp);
      }
      commitHistory("replace");
    }

    function renderSidebarTrees() {
      const data = state.rootData;
      if (!data) return;
      const q = (document.getElementById("sidebar-filter").value || "").trim().toLowerCase();
      const box = document.getElementById("sidebar-scroll");
      box.innerHTML = (data.categories || []).map(cat => {
        const trees = (cat.trees || []).filter(t => !q || t.tree_name.toLowerCase().includes(q) || t.tree_code.toLowerCase().includes(q) || cat.category_name.toLowerCase().includes(q));
        if (q && !trees.length) return "";
        return `
          <details class="cat-folder" open>
            <summary>
              <span style="display:flex; align-items:center; gap:6px;"><span class="dot" style="background:${esc(cat.color)};"></span><span>${esc(cat.category_id)}. ${esc(cat.category_name)}</span></span>
              <span class="cnt">${trees.length}</span>
            </summary>
            <div class="folder-body">
              ${trees.map(tr => `
                <div class="tree-item ${state.view === 'tree_branch' && state.treeId === tr.tree_id ? 'active' : ''}" data-tid="${tr.tree_id}" data-tlbl="${esc(tr.tree_code + ' · ' + tr.tree_name)}">
                  <span>${esc(tr.tree_code)} · ${esc(shortLabel(tr.tree_name.replace(/^Arbre (de la |de l’|de l'|du |des )?/i, ""), 22))}</span>
                  <span class="cnt">${fmtNum(tr.total_attached)}</span>
                </div>
              `).join("")}
            </div>
          </details>
        `;
      }).join("");
      box.querySelectorAll("[data-tid]").forEach(el => {
        el.addEventListener("click", () => openTreeBranch(Number(el.dataset.tid), el.dataset.tlbl, { pushHistory: true }));
      });
    }

    function openTree34Root(pushHist = true, restoreVp = null) {
      state.view = "tree34_root";
      state.treeId = null;
      state.nodeId = null;
      state.query = "";
      state.selectedNodeId = null;
      state.selectedDetail = null;
      state.breadcrumbs = [{ view: "tree34_root", label: "Racine Tree34" }];
      document.getElementById("empty-overlay").style.display = "none";
      syncFilterControlsUI();
      renderBreadcrumbs();
      renderSidebarTrees();
      renderTree34RootInCy(restoreVp);
      if (pushHist) commitHistory("push");
    }

    function renderTree34RootInCy(restoreVp = null) {
      const data = state.rootData;
      if (!data) return;
      const trees = data.trees || [];
      const maxAtt = Math.max(...trees.map(t => t.total_attached || 1), 1);
      const elements = [];

      trees.forEach(tr => {
        const ratio = Math.sqrt((tr.total_attached || 1) / maxAtt);
        const size = Math.round(24 + ratio * 30);
        elements.push({
          data: {
            id: "tree_" + tr.tree_id,
            treeRootId: tr.tree_id,
            treeCode: tr.tree_code,
            label: tr.tree_name,
            shortLabel: `${tr.tree_code} ${shortLabel(tr.tree_name.replace(/^Arbre (de la |de l’|de l'|du |des )?/i, ""), 15)}`,
            color: tr.color,
            size,
            attStatus: "ESTABLISHED"
          }
        });
      });

      (data.inter_tree_bridges || []).slice(0, 55).forEach(b => {
        elements.push({
          data: {
            id: `tb_${b.source_tree_id}_${b.target_tree_id}`,
            source: "tree_" + b.source_tree_id,
            target: "tree_" + b.target_tree_id,
            edgeLabel: `${fmtNum(b.shared_nodes_count)} fiches multi-arbres · ${fmtNum(b.direct_edges_count)} liens directs`,
            shortEdgeLabel: "",
            rawPredicate: "INTER_TREE34_BRIDGE",
            crossDomain: true
          }
        });
      });

      state.cy.elements().remove();
      state.cy.add(elements);
      const layout = state.cy.layout({
        name: "cose",
        animate: !restoreVp,
        animationDuration: 360,
        nodeRepulsion: 9000,
        idealEdgeLength: 110,
        fit: !restoreVp
      });
      layout.run();
      if (restoreVp) restoreViewportIfPresent(restoreVp);

      const t34 = data.tree34_organization || {};
      document.getElementById("map-status").textContent =
        `Racine Tree34 · 34 arbres · ${fmtNum(t34.distinct_nodes_established)} établis · ${fmtNum(t34.distinct_nodes_candidate_only)} candidats · ${fmtNum(t34.distinct_nodes_unclassified)} non classés (${t34.unclassified_pct ?? 0}%)`;

      document.getElementById("legend-chips").innerHTML = (data.categories || []).map(c =>
        `<span class="legend-chip"><span class="dot" style="background:${esc(c.color)};"></span>${esc(c.category_id)}. ${esc(c.category_name)}</span>`
      ).join("");

      const qa = data.quality_audit_totals || {};
      document.getElementById("inspector").innerHTML = `
        <div class="card-section">
          <div class="pill-row">
            <span class="dom-pill" style="background:var(--green);">Racine Tree34</span>
            <span class="meta-pill">Index dérivé (FREEZE=HOLD)</span>
          </div>
          <h2 class="node-title">34 Arbres · 8 Catégories</h2>
          <div class="node-summary">
            Clique sur n'importe quel arbre (à gauche ou sur la carte) pour ouvrir ses fiches <strong>établies</strong> et <strong>candidates</strong> ainsi que ses ponts inter-arbres.
          </div>
        </div>
        <div class="card-section">
          <div class="sec-title"><span>Synthèse Audit V1.15 (0 invention)</span></div>
          <div class="item-list">
            <div class="src-row"><strong>${fmtNum(qa.recovered_titles)}</strong> titres récupérés depuis les sources existantes<div class="src-meta">${fmtNum(qa.remaining_unidentified)} restant non identifiables (non inventés)</div></div>
            <div class="src-row"><strong>${fmtNum(qa.duplicate_groups)}</strong> groupes de doublons · <strong>${fmtNum(qa.orphan_edges)}</strong> arêtes orphelines<div class="src-meta">Aucun effacement canonique sous FREEZE=HOLD</div></div>
            <div class="src-row"><strong>${fmtNum(t34.multi_tree_attached_nodes)}</strong> fiches multi-arbres · <strong>${fmtNum(t34.distinct_nodes_unclassified)}</strong> non classées (${t34.unclassified_pct ?? 0}%)<div class="src-meta">Aucun forçage artificiel à 100 %</div></div>
          </div>
        </div>
      `;
    }

    // --- OPEN TREE34 BRANCH ---
    async function openTreeBranch(treeId, label = null, { pushHistory = true, restoreVp = null } = {}) {
      document.getElementById("empty-overlay").style.display = "none";
      const res = await fetch(`/v1/explore/tree34/branch?tree_id=${treeId}&status=${encodeURIComponent(state.statusFilter)}&limit=26`);
      const data = await res.json();
      if (data.status !== "OK") return;

      state.view = "tree_branch";
      state.treeId = Number(treeId);
      state.nodeId = data.center_id;
      state.query = "";
      state.graphData = data;
      const title = label || `${data.tree.tree_code} · ${data.tree.tree_name}`;
      if (pushHistory) pushCrumb({ view: "tree_branch", treeId: Number(treeId), label: title });
      renderSidebarTrees();
      renderSubgraphInCy(data, `${title} (${fmtNum(data.tree.established_count)} établis · ${fmtNum(data.tree.candidate_count)} candidats)`, restoreVp);
      if (pushHistory) commitHistory("push");
    }

    // --- OPEN PRECISE NODE NEIGHBORHOOD ---
    async function openNodeNeighborhood(nodeId, label = null, { pushHistory = true, restoreVp = null } = {}) {
      document.getElementById("empty-overlay").style.display = "none";
      const res = await fetch(`/v1/explore/graph?node_id=${encodeURIComponent(nodeId)}&depth=${state.depth}&max_nodes=24`);
      const data = await res.json();
      if (data.status !== "OK" || !data.nodes?.length) return;

      state.view = "node";
      state.nodeId = nodeId;
      state.graphData = data;
      const cNode = data.nodes.find(n => n.id === data.center_id) || data.nodes[0];
      if (pushHistory) pushCrumb({ view: "node", nodeId: cNode.id, label: label || cNode.label });
      renderSubgraphInCy(data, `Notion : ${cNode.label}`, restoreVp);
      if (pushHistory) commitHistory("push");
    }

    // --- HONEST SEARCH (ZERO-HIT NEVER OPENS DEFAULT NOTION!) ---
    async function executeSearch(queryText, { pushHistory = true } = {}) {
      const q = (queryText || "").trim();
      if (!q) return;
      state.query = q;
      if (state.tab !== "global") { state.tab = "global"; applyTabUI(); }
      const res = await fetch(`/v1/explore/graph?q=${encodeURIComponent(q)}&depth=${state.depth}&max_nodes=24`);
      const data = await res.json();

      if (data.status === "NO_RESULTS" || !data.nodes || !data.nodes.length) {
        state.view = "no_results";
        state.nodeId = null;
        state.graphData = null;
        state.cy.elements().remove();
        document.getElementById("empty-message").textContent =
          data.message || `Aucune fiche ne correspond à « ${q} » dans les 208 346 nœuds canoniques. Aucune notion par défaut n'a été substituée.`;
        document.getElementById("empty-overlay").style.display = "flex";
        document.getElementById("map-status").textContent = `Recherche « ${q} » : 0 résultat`;
        document.getElementById("inspector").innerHTML = `
          <div class="card-section">
            <div class="pill-row"><span class="meta-pill st-uncl">0 résultat</span></div>
            <h2 class="node-title">Aucune correspondance pour « ${esc(q)} »</h2>
            <div class="node-summary">Vérifie l'orthographe ou explore un des 34 arbres à gauche.</div>
          </div>`;
        if (pushHistory) commitHistory("push");
        return;
      }

      document.getElementById("empty-overlay").style.display = "none";
      state.view = "node";
      state.nodeId = data.center_id;
      state.graphData = data;
      const cNode = data.nodes.find(n => n.id === data.center_id) || data.nodes[0];
      if (pushHistory) pushCrumb({ view: "node", nodeId: cNode.id, label: cNode.label });
      renderSubgraphInCy(data, `Recherche « ${q} » → ${cNode.label}`, null);
      if (pushHistory) commitHistory("push");
    }

    function renderSubgraphInCy(data, statusLabel, restoreVp = null) {
      const elements = [];
      (data.nodes || []).forEach(n => {
        const isC = n.id === data.center_id;
        elements.push({
          data: {
            id: n.id,
            label: n.label,
            shortLabel: shortLabel(n.label, isC ? 26 : 20),
            color: n.color || "#38bdf8",
            size: isC ? 46 : (n.hop === 1 ? 30 : 22),
            isCenter: isC,
            hop: n.hop ?? 1,
            attStatus: n.tree34_status || ""
          }
        });
      });
      (data.edges || []).forEach(e => {
        elements.push({
          data: {
            id: e.id || `${e.source}_${e.target}_${e.raw_predicate}`,
            source: e.source,
            target: e.target,
            edgeLabel: e.label_fr,
            shortEdgeLabel: shortLabel(e.label_fr, 20),
            rawPredicate: e.raw_predicate,
            attStatus: e.attachment_status || "",
            crossDomain: !!(e.cross_domain || e.cross_tree)
          }
        });
      });

      state.cy.elements().remove();
      state.cy.add(elements);
      state.cy.layout({
        name: "concentric",
        concentric: n => (n.data("isCenter") ? 10 : (n.data("hop") === 1 ? 5 : 1)),
        levelWidth: () => 2,
        minNodeSpacing: 56,
        animate: !restoreVp,
        animationDuration: 300,
        fit: !restoreVp
      }).run();
      if (restoreVp) restoreViewportIfPresent(restoreVp);

      applyCrossFilter();
      document.getElementById("map-status").textContent =
        `${statusLabel} · ${(data.nodes || []).length} fiches · ${(data.edges || []).length} liens · ${data.total_ms || 0} ms`;
      document.getElementById("legend-chips").innerHTML = (data.domains_connected || []).slice(0, 7).map(d =>
        `<span class="legend-chip"><span class="dot" style="background:${esc(d.color)};"></span>${esc(d.label_fr)} (${d.count})</span>`
      ).join("");

      const focusId = state.selectedNodeId && (data.nodes || []).some(n => n.id === state.selectedNodeId) ? state.selectedNodeId : data.center_id;
      if (focusId) selectNodeOnMap(focusId);
    }

    async function selectNodeOnMap(nodeId) {
      state.selectedNodeId = nodeId;
      state.cy.nodes().removeClass("selected-node dimmed");
      state.cy.edges().removeClass("dimmed");
      const target = state.cy.getElementById(nodeId);
      if (target && target.length) {
        target.addClass("selected-node");
        const hood = target.closedNeighborhood();
        state.cy.elements().not(hood).addClass("dimmed");
      }
      const res = await fetch("/v1/explore/node?node_id=" + encodeURIComponent(nodeId));
      const det = await res.json();
      state.selectedDetail = det;
      renderInspectorNode(det);
    }

    function renderInspectorNode(det) {
      const box = document.getElementById("inspector");
      if (!det || !det.node) return;
      const n = det.node;
      const atts = n.tree34_attachments || [];
      const sources = det.sources || [];
      let links = det.direct_links || [];
      if (state.crossOnly) links = links.filter(l => l.cross_domain);
      const isCenter = state.graphData && state.graphData.center_id === n.id;

      const t34StatusBadge = n.tree34_status === "ESTABLISHED"
        ? `<span class="meta-pill st-est">Tree34 : Établi</span>`
        : (n.tree34_status === "CANDIDATE" ? `<span class="meta-pill st-cand">Tree34 : Candidat</span>` : `<span class="meta-pill st-uncl">Non classé</span>`);

      box.innerHTML = `
        <div class="card-section">
          <div class="pill-row">
            <span class="dom-pill" style="background:${esc(n.color)};">${esc(n.domain_fr)}</span>
            ${t34StatusBadge}
            <span class="meta-pill">${esc(n.kind_fr)}</span>
          </div>
          <h2 class="node-title">${esc(n.label)}</h2>
          <div class="node-summary">${esc(n.summary)}</div>
          <div style="display:flex; gap:6px; margin-top:9px; flex-wrap:wrap;">
            ${!isCenter ? `<button class="btn primary" id="btn-go-node">Voyager ici →</button>` : ""}
            <button class="btn" id="btn-test-obsidia">Tester dans Stack Obsidia →</button>
          </div>
        </div>

        <div class="card-section">
          <div class="sec-title"><span>Rattachements Tree34 (multi-arbres)</span><span>${atts.length}</span></div>
          <div class="item-list">
            ${atts.length ? atts.map(a => `
              <div class="link-row" data-open-tree="${a.tree_id}" data-open-tlbl="${esc(a.tree_code + ' · ' + a.tree_name)}">
                <div class="link-main">
                  <span>${esc(a.tree_code)} · ${esc(a.tree_name)}</span>
                  <span class="meta-pill ${a.status === 'ESTABLISHED' ? 'st-est' : 'st-cand'}">${a.status === 'ESTABLISHED' ? 'Établi' : 'Candidat'}</span>
                </div>
                <div class="src-meta">Base : ${esc(a.evidence_basis)}</div>
              </div>
            `).join("") : `<div style="font-size:0.77rem; color:var(--amber);">Non classé dans Tree34 (aucun rattachement artificiel).</div>`}
          </div>
        </div>

        <div class="card-section">
          <div class="sec-title"><span>Sources &amp; Provenances réelles</span><span>${sources.length}</span></div>
          <div class="item-list">
            ${sources.length ? sources.map(s => `<div class="src-row"><strong>${esc(shortLabel(s.label, 52))}</strong><div class="src-meta">${esc(s.kind_fr)} · ${esc(s.relation)}</div></div>`).join("") : `<div style="font-size:0.76rem; color:var(--muted);">Aucune source documentaire directe liée en base.</div>`}
          </div>
        </div>

        <div class="card-section">
          <div class="sec-title"><span>Connexions ${state.crossOnly ? "(inter-domaines)" : "réelles"}</span><span>${links.length}</span></div>
          <div class="item-list">
            ${links.length ? links.map(l => `
              <div class="link-row" data-go-id="${esc(l.target.id)}" data-go-lbl="${esc(l.target.label)}">
                <div class="link-why ${l.cross_domain ? 'cross' : ''}">${l.cross_domain ? "Pont inter-domaines · " : ""}${esc(l.label_fr)}</div>
                <div class="link-main">
                  <span>${l.direction === "out" ? "→" : "←"} ${esc(shortLabel(l.target.label, 32))}</span>
                  <span class="dom-pill" style="background:${esc(l.target.color)}; font-size:0.66rem;">${esc(shortLabel(l.target.domain_fr, 14))}</span>
                </div>
              </div>
            `).join("") : `<div style="font-size:0.76rem; color:var(--muted);">Aucun lien pour ce filtre.</div>`}
          </div>
        </div>
      `;

      const goBtn = document.getElementById("btn-go-node");
      if (goBtn) goBtn.addEventListener("click", () => openNodeNeighborhood(n.id, n.label, { pushHistory: true }));
      document.getElementById("btn-test-obsidia").addEventListener("click", () => {
        document.getElementById("stack-query-input").value = n.label;
        state.tab = "stack";
        applyTabUI();
        commitHistory("push");
        runStackQuery();
      });
      box.querySelectorAll("[data-open-tree]").forEach(el => {
        el.addEventListener("click", () => openTreeBranch(Number(el.dataset.openTree), el.dataset.openTlbl, { pushHistory: true }));
      });
      box.querySelectorAll("[data-go-id]").forEach(el => {
        el.addEventListener("click", () => openNodeNeighborhood(el.dataset.goId, el.dataset.goLbl, { pushHistory: true }));
      });
    }

    // --- TAB 2: STACK OBSIDIA ---
    async function runStackQuery() {
      const q = (document.getElementById("stack-query-input").value || "").trim();
      if (!q) return;
      document.getElementById("stack-status-line").textContent = `Exécution réelle sur /v1/patrimony/query pour « ${q} »…`;
      const t0 = performance.now();
      const res = await fetch("/v1/patrimony/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, limit: 6, execute: true })
      });
      const data = await res.json();
      const ms = (performance.now() - t0).toFixed(1);

      const execOps = data.operators_executed || [];
      const propOps = data.operators_proposed_not_executed || [];
      const errOps = data.operators_errored || [];

      document.getElementById("stack-status-line").innerHTML =
        `Statut : <strong>${esc(data.status)}</strong> · FTS5=<strong>${data.fts5_used ? "OUI" : "NON"}</strong> · <strong>${ms} ms</strong> · ` +
        `<strong style="color:var(--green);">${execOps.length} opérateur(s) exécuté(s)</strong> · <strong style="color:var(--amber);">${propOps.length} proposé(s) non exécuté(s)</strong> · FREEZE=HOLD · KX108 intact`;

      document.getElementById("stack-ops-box").innerHTML = `
        <div style="margin-bottom:8px;">
          <div style="font-size:0.74rem; color:var(--green); font-weight:700; margin-bottom:4px;">Opérateurs réellement exécutés (${execOps.length}) :</div>
          ${execOps.length ? execOps.map(o => `<span class="op-pill op-exec">✓ ${esc(o)}</span>`).join("") : `<span style="color:var(--muted);">Aucun opérateur exécuté.</span>`}
        </div>
        <div style="margin-bottom:8px;">
          <div style="font-size:0.74rem; color:var(--amber); font-weight:700; margin-bottom:4px;">Opérateurs proposés (non exécutés sous FREEZE=HOLD) (${propOps.length}) :</div>
          ${propOps.length ? propOps.map(o => `<span class="op-pill op-prop">○ ${esc(o)}</span>`).join("") : `<span style="color:var(--muted);">Aucun.</span>`}
        </div>
        ${errOps.length ? `<div><div style="font-size:0.74rem; color:var(--red); font-weight:700;">En erreur (${errOps.length}) :</div>${errOps.map(o => `<span class="op-pill op-err">✗ ${esc(o)}</span>`).join("")}</div>` : ""}
        ${data.status === "justified_abstention" ? `<div style="margin-top:8px; color:var(--amber);">Abstention justifiée : <code>open_problem_proof_claimed=false</code>.</div>` : ""}
      `;

      const matched = data.matched_nodes || [];
      document.getElementById("stack-rels-box").innerHTML =
        `<div style="margin-bottom:6px;"><strong>${matched.length}</strong> fiches retrouvées · <strong>${fmtNum(data.relations_traversed)}</strong> relations SQLite traversées :</div>` +
        matched.map(m => `
          <div class="link-row" style="margin-bottom:5px;" data-sq-node="${esc(m.id)}" data-sq-lbl="${esc(m.label || m.id)}">
            <div class="link-main"><span>${esc(m.label || m.id)}</span><span class="meta-pill">${esc(m.kind)} · ${esc(m.domain)}</span></div>
          </div>
        `).join("");
      document.getElementById("stack-rels-box").querySelectorAll("[data-sq-node]").forEach(el => {
        el.addEventListener("click", () => {
          state.tab = "global";
          applyTabUI();
          openNodeNeighborhood(el.dataset.sqNode, el.dataset.sqLbl, { pushHistory: true });
        });
      });

      document.getElementById("stack-op-results-json").textContent = JSON.stringify(data.operator_results || {}, null, 2);
      document.getElementById("stack-python-snippet").textContent =
`from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient

uwg = ObsidiaReadOnlyConsumerClient("${location.origin}")
# 1. Référentiel stable des 34 arbres (T01..T34) et ponts inter-arbres
root = uwg.tree34_root()
branch_science = uwg.tree34_branch(tree_id=11, status="ESTABLISHED")

# 2. Requête FTS5 + exécution réelle des opérateurs compatibles (lecture seule)
rep = uwg.query("${q.replace(/"/g, '\\"')}", limit=6, execute=True)
assert rep["operators_executed"] is not None  # distinct de operators_proposed_not_executed

# 3. Fiche détaillée avec provenance & rattachements Tree34
detail = uwg.node_detail("${matched[0]?.id || 'v095-derived-oscillator-rlc-isomorphism'}")`;
    }

    // --- AUDIT MODAL ---
    async function openAuditModal() {
      document.getElementById("audit-modal").classList.add("open");
      const res = await fetch("/v1/explore/audit");
      const a = await res.json();
      if (a.status !== "OK") {
        document.getElementById("audit-modal-body").textContent = "Index dérivé d'audit non disponible.";
        return;
      }
      const qa = a.quality_audit || {};
      const t34 = a.tree34_organization || {};
      const rows = (a.per_tree_metrics || []).map(m => `
        <tr style="cursor:pointer;" data-modal-tid="${m.tree_id}" data-modal-tlbl="${esc(m.tree_code + ' · ' + m.tree_name)}">
          <td><strong>${esc(m.tree_code)}</strong></td>
          <td>${esc(m.tree_name)}</td>
          <td>${esc(m.category_name)}</td>
          <td><strong style="color:var(--green);">${fmtNum(m.established_count)}</strong></td>
          <td style="color:var(--accent);">${fmtNum(m.candidate_count)}</td>
          <td><strong>${fmtNum(m.total_attached)}</strong></td>
          <td>${fmtNum(m.correctly_identified_count)}</td>
          <td style="color:var(--amber);">${fmtNum(m.unidentified_title_count)}</td>
          <td>${fmtNum(m.inter_tree_connections_count)}</td>
        </tr>
      `).join("");

      document.getElementById("audit-modal-body").innerHTML = `
        <div class="kpi-strip">
          <div class="kpi"><div class="kl">Total fiches auditées</div><div class="kv">${fmtNum(a.patrimony_totals?.total_nodes)}</div></div>
          <div class="kpi"><div class="kl">Titres récupérés (0 invention)</div><div class="kv" style="color:var(--green);">${fmtNum(qa.total_titles_recovered_without_invention)}</div></div>
          <div class="kpi"><div class="kl">ID numériques repérés</div><div class="kv" style="color:var(--amber);">${fmtNum(qa.original_title_status?.NUMERIC_ID_AS_TITLE)}</div></div>
          <div class="kpi"><div class="kl">Groupes de doublons</div><div class="kv">${fmtNum(qa.duplicate_groups_count)}</div></div>
          <div class="kpi"><div class="kl">Relations orphelines</div><div class="kv" style="color:var(--red);">${fmtNum(qa.orphan_edges_count)}</div></div>
          <div class="kpi"><div class="kl">Non classés (assumé)</div><div class="kv" style="color:var(--amber);">${fmtNum(t34.distinct_nodes_unclassified)} (${t34.unclassified_pct}%)</div></div>
          <div class="kpi"><div class="kl">Multi-arbres</div><div class="kv">${fmtNum(t34.multi_tree_attached_nodes)}</div></div>
          <div class="kpi"><div class="kl">Base canonique</div><div class="kv" style="color:var(--green);">0 octet modifié</div></div>
        </div>
        <div style="font-size:0.8rem; color:var(--muted); margin-bottom:8px;">
          Clique sur n'importe quelle ligne d'arbre ci-dessous pour ouvrir immédiatement sa branche sur la carte. Promotion canonique : <strong>${esc(a.governance?.canonical_promotion_status)}</strong>.
        </div>
        <table class="audit-table">
          <thead><tr><th>Code</th><th>Arbre</th><th>Catégorie</th><th>Établis</th><th>Candidats</th><th>Total</th><th>Identifiés</th><th>Non ident.</th><th>Ponts inter-arbres</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      `;
      document.getElementById("audit-modal-body").querySelectorAll("[data-modal-tid]").forEach(tr => {
        tr.addEventListener("click", () => {
          document.getElementById("audit-modal").classList.remove("open");
          state.tab = "global";
          applyTabUI();
          openTreeBranch(Number(tr.dataset.modalTid), tr.dataset.modalTlbl, { pushHistory: true });
        });
      });
    }

    // --- EVENTS ---
    document.querySelectorAll(".tab-btn").forEach(b => {
      b.addEventListener("click", () => {
        state.tab = b.dataset.tab;
        applyTabUI();
        commitHistory("push");
      });
    });
    document.getElementById("btn-back").addEventListener("click", () => window.history.back());
    document.getElementById("btn-fwd").addEventListener("click", () => window.history.forward());
    document.getElementById("btn-home").addEventListener("click", () => { state.tab = "global"; applyTabUI(); openTree34Root(true); });
    document.getElementById("btn-root-tree34").addEventListener("click", () => openTree34Root(true));
    document.getElementById("btn-empty-back").addEventListener("click", () => openTree34Root(true));
    document.getElementById("btn-jump-osc").addEventListener("click", () => openNodeNeighborhood("v095-derived-oscillator-rlc-isomorphism", "Oscillateur ↔ Circuit RLC", { pushHistory: true }));

    document.getElementById("btn-search").addEventListener("click", () => executeSearch(document.getElementById("search-input").value, { pushHistory: true }));
    document.getElementById("search-input").addEventListener("keydown", e => { if (e.key === "Enter") executeSearch(e.target.value, { pushHistory: true }); });
    document.getElementById("sidebar-filter").addEventListener("input", renderSidebarTrees);

    document.getElementById("sel-status").addEventListener("change", ev => {
      state.statusFilter = ev.target.value;
      if (state.view === "tree_branch" && state.treeId) openTreeBranch(state.treeId, null, { pushHistory: true });
      else commitHistory("push");
    });
    document.getElementById("btn-cross-only").addEventListener("click", () => {
      state.crossOnly = !state.crossOnly;
      applyCrossFilter();
      commitHistory("push");
    });
    document.getElementById("btn-depth-1").addEventListener("click", () => {
      state.depth = 1; syncFilterControlsUI();
      if (state.view === "node" && state.nodeId) openNodeNeighborhood(state.nodeId, null, { pushHistory: true });
      else commitHistory("push");
    });
    document.getElementById("btn-depth-2").addEventListener("click", () => {
      state.depth = 2; syncFilterControlsUI();
      if (state.view === "node" && state.nodeId) openNodeNeighborhood(state.nodeId, null, { pushHistory: true });
      else commitHistory("push");
    });

    document.getElementById("btn-fit").addEventListener("click", () => { if (state.cy) { state.cy.fit(undefined, 34); scheduleViewportSave(); } });
    document.getElementById("btn-zoom-in").addEventListener("click", () => { if (state.cy) { state.cy.zoom({ level: state.cy.zoom() * 1.25, renderedPosition: { x: state.cy.width() / 2, y: state.cy.height() / 2 } }); scheduleViewportSave(); } });
    document.getElementById("btn-zoom-out").addEventListener("click", () => { if (state.cy) { state.cy.zoom({ level: state.cy.zoom() / 1.25, renderedPosition: { x: state.cy.width() / 2, y: state.cy.height() / 2 } }); scheduleViewportSave(); } });

    document.getElementById("btn-run-stack").addEventListener("click", runStackQuery);
    document.getElementById("stack-query-input").addEventListener("keydown", e => { if (e.key === "Enter") runStackQuery(); });
    document.querySelectorAll("[data-sq]").forEach(b => b.addEventListener("click", () => {
      document.getElementById("stack-query-input").value = b.dataset.sq;
      runStackQuery();
    }));

    document.getElementById("btn-open-audit").addEventListener("click", openAuditModal);
    document.getElementById("btn-close-audit").addEventListener("click", () => document.getElementById("audit-modal").classList.remove("open"));
    document.getElementById("audit-modal").addEventListener("click", ev => { if (ev.target.id === "audit-modal") ev.currentTarget.classList.remove("open"); });

    // BOOT
    initCytoscape();
    bootTree34();
  </script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the V1.15 unified 2-tab Knowledge Maps UI (Vision globale + Stack Obsidia)."""
    return _EXPLORER_HTML

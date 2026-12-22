"""UWG V1.14 Unified Google Maps of Knowledge UI powered by local Cytoscape.js (Strict Read-Only)."""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph — Carte de la Connaissance</title>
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
      margin: 0;
      padding: 0;
      height: 100%;
      overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
    }
    .shell {
      display: flex;
      flex-direction: column;
      height: 100vh;
      width: 100vw;
    }

    /* 1. TOP BAR (SEARCH + BREADCRUMBS + SHARED FILTERS) */
    .topbar {
      background: linear-gradient(180deg, #101830 0%, #0b1122 100%);
      border-bottom: 1px solid var(--border);
      padding: 10px 14px 9px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex-shrink: 0;
    }
    .top-row {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 800;
      font-size: 0.98rem;
      white-space: nowrap;
      cursor: pointer;
    }
    .brand-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 10px var(--green);
    }
    .search-wrap {
      flex: 1;
      min-width: 240px;
      display: flex;
      gap: 6px;
    }
    .search-input {
      flex: 1;
      background: #060a14;
      color: #fff;
      border: 1.5px solid #2d4270;
      border-radius: 9px;
      padding: 8px 12px;
      font-size: 0.9rem;
    }
    .search-input:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 2px rgba(56,189,248,0.2); }
    .btn {
      background: var(--surface-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 11px;
      font-size: 0.8rem;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.14s ease;
    }
    .btn:hover { border-color: var(--accent); color: #fff; }
    .btn.primary {
      background: linear-gradient(135deg, #38bdf8, #6366f1);
      color: #050b16;
      border: none;
    }
    .btn.active {
      background: #1a3561;
      border-color: var(--accent);
      color: #fff;
    }
    .btn.cross-on {
      background: #0e384f;
      border-color: #38bdf8;
      color: #7dd3fc;
      box-shadow: 0 0 0 1px rgba(56,189,248,0.35);
    }
    .gov-pill {
      font-size: 0.74rem;
      color: #b7f5de;
      background: #0c2920;
      border: 1px solid #1e6b53;
      border-radius: 999px;
      padding: 4px 10px;
      font-weight: 600;
      white-space: nowrap;
    }
    .nav-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }
    .breadcrumbs {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 5px;
      font-size: 0.8rem;
    }
    .crumb {
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: #d6e4ff;
      border-radius: 6px;
      padding: 3px 8px;
      cursor: pointer;
      max-width: 190px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .crumb:hover { border-color: var(--accent); color: #fff; }
    .crumb.current { border-color: var(--accent); background: #193159; color: #fff; font-weight: 700; }
    .crumb-sep { color: var(--muted); }
    .quick-jumps {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .jump-chip {
      background: rgba(22, 32, 56, 0.85);
      color: #9dd8ff;
      border: 1px solid #284273;
      border-radius: 999px;
      padding: 3px 9px;
      font-size: 0.74rem;
      cursor: pointer;
    }
    .jump-chip:hover { background: #1d3661; color: #fff; border-color: var(--accent); }

    /* 2. MIDDLE 3-COLUMN BODY */
    .body-grid {
      flex: 1;
      min-height: 0;
      display: grid;
      grid-template-columns: 275px minmax(0, 1fr) 340px;
    }
    @media (max-width: 1120px) {
      .body-grid { grid-template-columns: 230px minmax(0, 1fr) 300px; }
    }

    /* LEFT SIDEBAR: COLLAPSIBLE FOLDERS (DOMAINS + 34 TREES + CORE GROUPS + FRIEZE) */
    .sidebar {
      background: var(--surface);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      min-height: 0;
    }
    .sidebar-head {
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
    }
    .sidebar-filter {
      width: 100%;
      background: #070c18;
      color: #fff;
      border: 1px solid var(--border);
      border-radius: 7px;
      padding: 6px 9px;
      font-size: 0.8rem;
    }
    .sidebar-scroll {
      flex: 1;
      overflow-y: auto;
      padding: 8px;
    }
    details.folder {
      margin-bottom: 6px;
      border: 1px solid rgba(36, 51, 86, 0.65);
      border-radius: 8px;
      background: rgba(15, 22, 40, 0.6);
    }
    details.folder > summary {
      list-style: none;
      cursor: pointer;
      padding: 7px 9px;
      font-size: 0.81rem;
      font-weight: 800;
      color: #e4edff;
      display: flex;
      justify-content: space-between;
      align-items: center;
      user-select: none;
    }
    details.folder > summary::-webkit-details-marker { display: none; }
    details.folder > summary:hover { background: rgba(56, 189, 248, 0.08); }
    .folder-body { padding: 3px 6px 7px; display: flex; flex-direction: column; gap: 3px; }
    details.subfolder {
      border-left: 2px solid var(--border);
      margin-left: 6px;
      padding-left: 6px;
    }
    details.subfolder > summary {
      list-style: none;
      cursor: pointer;
      padding: 4px 6px;
      font-size: 0.78rem;
      font-weight: 700;
      color: #c7d6f5;
      border-radius: 6px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
    }
    details.subfolder > summary::-webkit-details-marker { display: none; }
    details.subfolder > summary:hover { background: var(--surface-2); color: #fff; }
    .tree-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      padding: 5px 7px;
      border-radius: 6px;
      font-size: 0.77rem;
      color: #cddaf5;
      cursor: pointer;
      transition: background 0.12s ease;
    }
    .tree-item:hover { background: #1a2a4d; color: #fff; }
    .tree-item.active { background: #193463; color: #fff; font-weight: 700; border: 1px solid rgba(56,189,248,0.45); }
    .dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; display: inline-block; }
    .cnt { font-size: 0.7rem; color: var(--muted); white-space: nowrap; }

    /* CENTER: CYTOSCAPE INTERACTIVE MAP */
    .map-stage {
      position: relative;
      background: radial-gradient(circle at 50% 45%, #111c36 0%, #070b16 78%);
      min-height: 0;
      overflow: hidden;
    }
    #cy {
      width: 100%;
      height: 100%;
      display: block;
    }
    .map-hud-top {
      position: absolute;
      top: 10px;
      left: 12px;
      right: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      pointer-events: none;
      gap: 8px;
      z-index: 5;
    }
    .map-badge {
      pointer-events: auto;
      background: rgba(9, 14, 28, 0.88);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 6px 11px;
      font-size: 0.78rem;
      color: #dbe7ff;
      backdrop-filter: blur(4px);
    }
    .map-controls {
      pointer-events: auto;
      display: flex;
      gap: 5px;
    }
    .map-hud-bottom {
      position: absolute;
      bottom: 10px;
      left: 12px;
      right: 12px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      pointer-events: none;
      gap: 10px;
      z-index: 5;
    }
    .legend-chips {
      pointer-events: auto;
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      max-width: 75%;
    }
    .legend-chip {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: rgba(9, 14, 28, 0.88);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px 9px;
      font-size: 0.72rem;
      color: #dce7ff;
    }
    .map-hint {
      background: rgba(9, 14, 28, 0.82);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 4px 9px;
      font-size: 0.72rem;
      color: var(--muted);
      white-space: nowrap;
    }
    .edge-hover-tip {
      position: absolute;
      display: none;
      pointer-events: none;
      background: rgba(7, 11, 22, 0.96);
      border: 1px solid var(--accent);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 0.78rem;
      color: #fff;
      max-width: 280px;
      z-index: 20;
    }

    /* RIGHT INSPECTOR: SELECTED NODE + REAL SOURCES + CROSS-DOMAIN LINKS */
    .inspector {
      background: var(--surface);
      border-left: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow-y: auto;
      padding: 13px;
      gap: 13px;
    }
    .card-section {
      border-bottom: 1px solid rgba(36, 51, 86, 0.75);
      padding-bottom: 11px;
    }
    .card-section:last-child { border-bottom: none; }
    .pill-row { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; margin-bottom: 7px; }
    .dom-pill { font-size: 0.72rem; font-weight: 800; padding: 2px 9px; border-radius: 999px; color: #050b16; }
    .meta-pill { font-size: 0.71rem; padding: 2px 8px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); }
    .node-title { margin: 0 0 6px; font-size: 1.05rem; line-height: 1.3; color: #fff; }
    .node-summary { font-size: 0.83rem; color: #cdd9f4; line-height: 1.48; }
    .sec-title {
      font-size: 0.73rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.45px;
      color: var(--muted);
      margin-bottom: 7px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .item-list { display: flex; flex-direction: column; gap: 6px; }
    .link-row {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 8px 10px;
      cursor: pointer;
      transition: all 0.12s ease;
    }
    .link-row:hover { border-color: var(--accent); background: #1c2c50; }
    .link-why { font-size: 0.72rem; color: var(--amber); font-weight: 600; margin-bottom: 3px; }
    .link-why.cross { color: #7dd3fc; }
    .link-main { display: flex; justify-content: space-between; align-items: center; gap: 7px; font-size: 0.83rem; font-weight: 700; color: #fff; }
    .src-row {
      background: #0b1121;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 9px;
      font-size: 0.77rem;
      color: #d6e2fb;
    }
    .src-meta { font-size: 0.7rem; color: var(--muted); margin-top: 2px; }

    /* 3. BOTTOM COLLAPSIBLE STACK DRAWER */
    .stack-drawer {
      background: #0b1224;
      border-top: 1.5px solid var(--border);
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
    }
    .stack-bar {
      padding: 8px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      cursor: pointer;
      user-select: none;
      background: #0f1830;
    }
    .stack-bar:hover { background: #14203f; }
    .stack-bar-left { display: flex; align-items: center; gap: 10px; font-size: 0.82rem; font-weight: 700; }
    .stack-content {
      display: none;
      padding: 12px 14px;
      max-height: 270px;
      overflow-y: auto;
      border-top: 1px solid var(--border);
    }
    .stack-drawer.open .stack-content { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }
    @media (max-width: 1024px) {
      .stack-drawer.open .stack-content { grid-template-columns: 1fr; }
    }
    .stack-col {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 0.8rem;
    }
    .stack-col h4 {
      margin: 0 0 8px;
      font-size: 0.76rem;
      text-transform: uppercase;
      letter-spacing: 0.4px;
      color: var(--accent);
    }
    .op-pill {
      display: inline-block;
      border-radius: 6px;
      padding: 3px 8px;
      font-size: 0.73rem;
      font-weight: 700;
      margin: 2px 4px 2px 0;
    }
    .op-exec { background: #0e3226; color: var(--green); border: 1px solid #1e6b53; }
    .op-prop { background: #2c220c; color: var(--amber); border: 1px solid #7c5c19; }
    .op-err { background: #2f1414; color: var(--red); border: 1px solid #7f2929; }
    pre.mini-code {
      background: #060a14;
      border: 1px solid var(--border);
      border-radius: 7px;
      padding: 8px;
      font-size: 0.73rem;
      color: #c2d4f8;
      margin: 6px 0 0;
      white-space: pre-wrap;
      overflow-x: auto;
    }
  </style>
</head>
<body>
  <div class="shell">
    <!-- TOP BAR: PERMANENT SEARCH + CLICKABLE BREADCRUMBS + SHARED FILTERS -->
    <header class="topbar">
      <div class="top-row">
        <div class="brand" id="btn-home" title="Retour à la Vue Monde">
          <span class="brand-dot"></span>
          <span>UWG · Carte de la Connaissance</span>
        </div>

        <div class="search-wrap">
          <input
            id="search-input"
            class="search-input"
            type="text"
            placeholder="Rechercher une notion (ex : oscillateur, RLC, quantique, semi-conducteurs, eau, IA, nucléaire…)"
          />
          <button class="btn primary" id="btn-search">Rechercher</button>
        </div>

        <button class="btn" id="btn-cross-only" title="N'afficher que les liens traversant plusieurs domaines">
          Ponts inter-domaines uniquement : OFF
        </button>
        <button class="btn active" id="btn-depth-2">2 niveaux</button>
        <button class="btn" id="btn-depth-1">1 niveau</button>
        <span class="gov-pill" id="gov-pill">Lecture seule · Chargement…</span>
      </div>

      <div class="nav-row">
        <div class="breadcrumbs" id="breadcrumbs"></div>
        <div class="quick-jumps">
          <span style="font-size:0.73rem; color:var(--muted);">Exemples :</span>
          <button class="jump-chip" data-node="v095-derived-oscillator-rlc-isomorphism">Oscillateur ↔ Circuit RLC</button>
          <button class="jump-chip" data-node="v107-phys-quantum-mechanics">Quantique → Semi-conducteurs</button>
          <button class="jump-chip" data-node="v107-phys-maxwell-electromagnetism">Maxwell → Fibre → Cyber</button>
          <button class="jump-chip" data-node="v106-ai-transformers-multimodal">IA → Alignement</button>
        </div>
      </div>
    </header>

    <!-- MIDDLE 3-COLUMN WORKSPACE -->
    <div class="body-grid">
      <!-- LEFT: COLLAPSIBLE FOLDERS (DOMAINS, 34 TREES, CORE GROUPS, FRIEZE) -->
      <aside class="sidebar">
        <div class="sidebar-head">
          <input id="sidebar-filter" class="sidebar-filter" type="text" placeholder="Filtrer domaines, 34 arbres, groupes…" />
        </div>
        <div class="sidebar-scroll" id="sidebar-scroll">
          <div style="padding:10px; font-size:0.8rem; color:var(--muted);">Chargement de l'atlas UWG…</div>
        </div>
      </aside>

      <!-- CENTER: CYTOSCAPE.JS INTERACTIVE MAP -->
      <main class="map-stage">
        <div class="map-hud-top">
          <div class="map-badge" id="map-status">Vue Monde — chargement…</div>
          <div class="map-controls">
            <button class="btn" id="btn-world-domains">Monde : Domaines</button>
            <button class="btn" id="btn-world-groups">Monde : Groupes UWG</button>
            <button class="btn" id="btn-fit" title="Recentrer la carte">Ajuster</button>
            <button class="btn" id="btn-zoom-in">+</button>
            <button class="btn" id="btn-zoom-out">−</button>
          </div>
        </div>

        <div id="cy"></div>
        <div class="edge-hover-tip" id="edge-hover-tip"></div>

        <div class="map-hud-bottom">
          <div class="legend-chips" id="legend-chips"></div>
          <div class="map-hint">Molette = zoom · Clic = fiche + sources · Double-clic = voyager vers la notion</div>
        </div>
      </main>

      <!-- RIGHT: SELECTED NODE + REAL SOURCES + CROSS-DOMAIN CONNECTIONS -->
      <aside class="inspector" id="inspector">
        <div class="card-section">
          <h2 class="node-title">Bienvenue sur la Carte UWG</h2>
          <div class="node-summary">
            Clique sur un <strong>domaine</strong> ou un des <strong>34 arbres</strong> à gauche, ou clique directement sur une bulle au centre pour zoomer progressivement dans les 208 346 connaissances.
          </div>
        </div>
      </aside>
    </div>

    <!-- BOTTOM: COLLAPSIBLE OBSIDIA STACK MOBILIZATION DRAWER -->
    <section class="stack-drawer" id="stack-drawer">
      <div class="stack-bar" id="stack-bar">
        <div class="stack-bar-left">
          <span style="color:var(--green);">⚡</span>
          <span>Comment ta stack Obsidia mobilise cette vue</span>
          <span id="stack-summary-badge" style="font-size:0.75rem; color:var(--muted); font-weight:500;">
            (clique pour ouvrir : relations réelles · opérateurs exécutés vs proposés · code Python)
          </span>
        </div>
        <div style="display:flex; gap:8px; align-items:center;">
          <button class="btn" id="btn-run-stack-now" style="padding:4px 9px;">Exécuter une requête stack ici</button>
          <span id="stack-chevron" style="font-size:0.82rem; color:var(--accent);">▲ Ouvrir</span>
        </div>
      </div>
      <div class="stack-content" id="stack-content">
        <div class="stack-col">
          <h4>1. Relations réellement présentes en base</h4>
          <div id="stack-real-relations" style="color:var(--muted);">Sélectionne une notion ou lance une recherche pour voir ses arêtes SQLite réelles.</div>
        </div>
        <div class="stack-col">
          <h4>2. Opérateurs exécutés vs proposés</h4>
          <div id="stack-operators" style="color:var(--muted);">Clique sur « Exécuter une requête stack ici » pour distinguer les opérateurs réellement exécutés des opérateurs proposés.</div>
        </div>
        <div class="stack-col">
          <h4>3. Appel exact de ta stack (lecture seule)</h4>
          <div id="stack-code-panel" style="color:var(--muted);">Zéro écriture · FREEZE=HOLD · KX108 inchangé.</div>
        </div>
      </div>
    </section>
  </div>

  <script>
    // --- SHARED APPLICATION STATE ---
    const state = {
      overview: null,
      worldGrouping: "domains", // 'domains' | 'groups'
      viewKind: "world",        // 'world' | 'cluster' | 'node'
      graphData: null,          // current Cytoscape subgraph payload
      selectedNodeId: null,
      selectedDetail: null,     // { node, sources, direct_links }
      depth: 2,
      crossDomainOnly: false,
      history: [{ kind: "world", label: "Monde UWG" }],
      activeQuery: "",
      stackOpen: false,
      lastStackQuery: null,
      cy: null,
    };

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }
    function fmtNum(n) { return typeof n === "number" ? n.toLocaleString("fr-FR") : "—"; }
    function fmtYear(y) {
      if (y === null || y === undefined) return "";
      if (Math.abs(y) >= 1e9) return (y / 1e9).toFixed(1).replace(".", ",") + " Ga";
      if (Math.abs(y) >= 1e6) return (y / 1e6).toFixed(0) + " Ma";
      return String(y);
    }
    function shortLabel(s, max = 24) {
      const t = String(s || "");
      return t.length > max ? t.slice(0, max - 1) + "…" : t;
    }

    // --- INIT CYTOSCAPE.JS (LOCAL BUNDLE) ---
    function initCytoscape() {
      state.cy = cytoscape({
        container: document.getElementById("cy"),
        minZoom: 0.25,
        maxZoom: 3.0,
        wheelSensitivity: 0.22,
        style: [
          {
            selector: "node",
            style: {
              "background-color": "data(color)",
              "label": "data(shortLabel)",
              "color": "#f1f5ff",
              "font-size": "11px",
              "font-weight": 700,
              "text-valign": "bottom",
              "text-margin-y": 6,
              "text-background-color": "#070b16",
              "text-background-opacity": 0.85,
              "text-background-padding": "3px",
              "text-background-shape": "roundrectangle",
              "width": "data(size)",
              "height": "data(size)",
              "border-width": 2.5,
              "border-color": "#070b16",
              "transition-property": "opacity, border-color, border-width",
              "transition-duration": "0.18s"
            }
          },
          {
            selector: "node[?isCenter]",
            style: {
              "border-color": "#ffffff",
              "border-width": 3.5,
              "font-size": "12.5px",
              "z-index": 20
            }
          },
          {
            selector: "node.selected-node",
            style: {
              "border-color": "#38bdf8",
              "border-width": 4,
              "overlay-color": "#38bdf8",
              "overlay-opacity": 0.16,
              "overlay-padding": 7
            }
          },
          {
            selector: "node.dimmed",
            style: { "opacity": 0.25 }
          },
          {
            selector: "edge",
            style: {
              "curve-style": "bezier",
              "target-arrow-shape": "triangle",
              "line-color": "#475569",
              "target-arrow-color": "#475569",
              "width": 1.6,
              "opacity": 0.72,
              "label": "data(shortEdgeLabel)",
              "font-size": "9px",
              "color": "#cbd5f5",
              "text-background-color": "#070b16",
              "text-background-opacity": 0.82,
              "text-background-padding": "2px",
              "text-rotation": "autorotate"
            }
          },
          {
            selector: "edge[?crossDomain]",
            style: {
              "line-color": "#38bdf8",
              "target-arrow-color": "#38bdf8",
              "line-style": "dashed",
              "width": 2.4,
              "opacity": 0.92,
              "color": "#7dd3fc"
            }
          },
          {
            selector: "edge.hidden-by-filter",
            style: { "display": "none" }
          },
          {
            selector: "edge.dimmed",
            style: { "opacity": 0.15 }
          }
        ]
      });

      // Single click on node
      state.cy.on("tap", "node", ev => {
        const d = ev.target.data();
        if (d.macroKind) {
          // Clicking a macro bubble in World view zooms directly into that domain/group!
          navigateToCluster(d.macroKind, d.macroId, d.label);
          return;
        }
        selectNodeOnCanvas(d.id);
      });

      // Double click on node -> travel to that notion (lazy-load its neighborhood!)
      state.cy.on("dbltap", "node", ev => {
        const d = ev.target.data();
        if (d.macroKind) {
          navigateToCluster(d.macroKind, d.macroId, d.label);
        } else if (d.id && d.id !== "__uwg_hub__") {
          navigateToNode(d.id, d.label);
        }
      });

      // Hover tooltip on edge showing real SQLite predicate + French meaning
      const tip = document.getElementById("edge-hover-tip");
      state.cy.on("mouseover", "edge", ev => {
        const ed = ev.target.data();
        const rp = ev.renderedPosition || { x: 40, y: 40 };
        tip.innerHTML = `<strong>${esc(ed.edgeLabel || "")}</strong>` +
          (ed.rawPredicate ? `<br/><span style="color:var(--muted); font-size:0.71rem;">Prédicat SQLite : ${esc(ed.rawPredicate)}</span>` : "") +
          (ed.crossDomain ? `<br/><span style="color:#7dd3fc; font-size:0.71rem;">Pont inter-domaines</span>` : "");
        tip.style.left = Math.min(window.innerWidth - 320, rp.x + 14) + "px";
        tip.style.top = Math.max(10, rp.y + 14) + "px";
        tip.style.display = "block";
      });
      state.cy.on("mouseout", "edge", () => { tip.style.display = "none"; });
    }

    function applyCrossDomainFilter() {
      if (!state.cy) return;
      state.cy.edges().forEach(edge => {
        const isCross = !!edge.data("crossDomain");
        if (state.crossDomainOnly && state.viewKind !== "world" && !isCross) {
          edge.addClass("hidden-by-filter");
        } else {
          edge.removeClass("hidden-by-filter");
        }
      });
      const btn = document.getElementById("btn-cross-only");
      btn.classList.toggle("cross-on", state.crossDomainOnly);
      btn.textContent = `Ponts inter-domaines uniquement : ${state.crossDomainOnly ? "ON" : "OFF"}`;
      if (state.selectedDetail) renderInspectorDetail(state.selectedDetail);
      renderStackRelationsPanel();
    }

    // --- BREADCRUMB HISTORY ---
    function pushHistory(entry) {
      const idx = state.history.findIndex(h => h.kind === entry.kind && h.id === entry.id && h.subKind === entry.subKind);
      if (idx >= 0) {
        state.history = state.history.slice(0, idx + 1);
      } else {
        state.history.push(entry);
        if (state.history.length > 8) state.history.splice(1, 1);
      }
      renderBreadcrumbs();
    }

    function renderBreadcrumbs() {
      const el = document.getElementById("breadcrumbs");
      el.innerHTML = state.history.map((h, idx) => {
        const cur = idx === state.history.length - 1;
        return `${idx > 0 ? '<span class="crumb-sep">›</span>' : ''}<span class="crumb ${cur ? 'current' : ''}" data-hidx="${idx}" title="${esc(h.label)}">${esc(shortLabel(h.label, 24))}</span>`;
      }).join("");
      el.querySelectorAll("[data-hidx]").forEach(c => {
        c.addEventListener("click", () => {
          const item = state.history[Number(c.dataset.hidx)];
          state.history = state.history.slice(0, Number(c.dataset.hidx) + 1);
          if (item.kind === "world") showWorldView(state.worldGrouping, false);
          else if (item.kind === "cluster") navigateToCluster(item.subKind, item.id, item.label, false);
          else if (item.kind === "node") navigateToNode(item.id, item.label, false);
        });
      });
    }

    // --- LOAD ATLAS OVERVIEW & LEFT SIDEBAR FOLDERS ---
    async function loadAtlas() {
      const res = await fetch("/v1/explore/overview");
      const ov = await res.json();
      state.overview = ov;
      const t = ov.totals || {};
      document.getElementById("gov-pill").textContent =
        `Lecture seule · ${fmtNum(t.nodes)} fiches · ${fmtNum(t.relations)} liens · KX108 intact`;
      renderSidebar();
      showWorldView("domains", false);
    }

    function renderSidebar() {
      const ov = state.overview;
      if (!ov) return;
      const q = (document.getElementById("sidebar-filter").value || "").trim().toLowerCase();
      const box = document.getElementById("sidebar-scroll");

      // 1. Scientific Domains folder (collapsible into subdomains/disciplines)
      const domHtml = (ov.domain_groups || []).map(dg => {
        const subs = (dg.top_subdomains || []).filter(s => !q || s.name.toLowerCase().includes(q) || dg.label_fr.toLowerCase().includes(q));
        if (q && !dg.label_fr.toLowerCase().includes(q) && !subs.length) return "";
        return `
          <details class="subfolder" ${q ? "open" : ""}>
            <summary>
              <span style="display:flex; align-items:center; gap:6px;">
                <span class="dot" style="background:${esc(dg.color)};"></span>
                <span>${esc(dg.label_fr)}</span>
              </span>
              <span class="cnt">${fmtNum(dg.edge_count)}</span>
            </summary>
            <div class="folder-body">
              <div class="tree-item" data-cluster-kind="domain_group" data-cluster-id="${esc(dg.id)}" data-cluster-label="${esc(dg.label_fr)}">
                <span>Tout le domaine</span><span class="cnt">Zoomer →</span>
              </div>
              ${subs.map(s => `
                <div class="tree-item" data-cluster-kind="subdomain" data-cluster-id="${esc(s.name)}" data-cluster-label="${esc(s.name)}">
                  <span>${esc(shortLabel(s.name.replace(/_/g, " "), 24))}</span><span class="cnt">${fmtNum(s.count)}</span>
                </div>
              `).join("")}
            </div>
          </details>
        `;
      }).join("");

      // 2. The 34 Trees (Tree34) grouped by their 8 historical categories
      const treeHtml = (ov.tree34_categories || []).map(cat => {
        const trees = (cat.trees || []).filter(tr => !q || tr.name.toLowerCase().includes(q) || cat.category_name.toLowerCase().includes(q));
        if (q && !trees.length) return "";
        return `
          <details class="subfolder" ${q ? "open" : ""}>
            <summary>
              <span>${esc(cat.category_name)}</span>
              <span class="cnt">${trees.length}</span>
            </summary>
            <div class="folder-body">
              ${trees.map(tr => `
                <div class="tree-item" data-jump-node="${esc(tr.id)}" data-jump-label="${esc(tr.name)}">
                  <span>${tr.tree_id < 999 ? tr.tree_id + ". " : ""}${esc(shortLabel(tr.name, 26))}</span>
                </div>
              `).join("")}
            </div>
          </details>
        `;
      }).join("");

      // 3. 10 UWG Core Groups (100% of 208,346 nodes)
      const grpHtml = (ov.groups || []).filter(g => !q || g.label_fr.toLowerCase().includes(q)).map(g => `
        <div class="tree-item" data-cluster-kind="group" data-cluster-id="${esc(g.id)}" data-cluster-label="${esc(g.label_fr)}">
          <span style="display:flex; align-items:center; gap:6px;">
            <span class="dot" style="background:${esc(g.color)};"></span>
            <span>${esc(shortLabel(g.label_fr, 24))}</span>
          </span>
          <span class="cnt">${fmtNum(g.node_count)}</span>
        </div>
      `).join("");

      // 4. Universal Chronological Frieze
      const friezeItems = (ov.frieze || []).filter(f => !q || f.label.toLowerCase().includes(q) || f.domain_fr.toLowerCase().includes(q));
      const friezeHtml = friezeItems.slice(0, 65).map(f => `
        <div class="tree-item" data-jump-node="${esc(f.id)}" data-jump-label="${esc(f.label)}">
          <span>${esc(shortLabel(f.label, 25))}</span>
          <span class="cnt">${esc(fmtYear(f.year))}</span>
        </div>
      `).join("");

      box.innerHTML = `
        <details class="folder" open>
          <summary><span>📁 Domaines scientifiques</span><span class="cnt">${(ov.domain_groups || []).length}</span></summary>
          <div class="folder-body">${domHtml}</div>
        </details>
        <details class="folder" open>
          <summary><span>🌳 Les 34 Arbres (Tree34)</span><span class="cnt">${ov.totals?.tree34_count || 34}</span></summary>
          <div class="folder-body">${treeHtml}</div>
        </details>
        <details class="folder">
          <summary><span>🧱 Groupes du Cœur (100 %)</span><span class="cnt">${fmtNum(ov.totals?.nodes)}</span></summary>
          <div class="folder-body">${grpHtml}</div>
        </details>
        <details class="folder">
          <summary><span>⏳ Frise Universelle</span><span class="cnt">${friezeItems.length}</span></summary>
          <div class="folder-body">${friezeHtml}</div>
        </details>
      `;

      box.querySelectorAll("[data-cluster-kind]").forEach(el => {
        el.addEventListener("click", () => navigateToCluster(el.dataset.clusterKind, el.dataset.clusterId, el.dataset.clusterLabel));
      });
      box.querySelectorAll("[data-jump-node]").forEach(el => {
        el.addEventListener("click", () => navigateToNode(el.dataset.jumpNode, el.dataset.jumpLabel));
      });
    }

    // --- ZOOM LEVEL 1: WORLD VIEW (MACRO DOMAINS OR CORE GROUPS) ---
    function showWorldView(grouping = "domains", recordHistory = true) {
      const ov = state.overview;
      if (!ov) return;
      state.viewKind = "world";
      state.worldGrouping = grouping;
      state.graphData = null;
      state.selectedNodeId = null;
      state.selectedDetail = null;

      if (recordHistory) {
        state.history = [{ kind: "world", label: "Monde UWG" }];
        renderBreadcrumbs();
      } else {
        renderBreadcrumbs();
      }

      document.getElementById("btn-world-domains").classList.toggle("active", grouping === "domains");
      document.getElementById("btn-world-groups").classList.toggle("active", grouping === "groups");

      const isDom = grouping === "domains";
      const items = isDom ? (ov.domain_groups || []) : (ov.groups || []);
      const countKey = isDom ? "edge_count" : "node_count";
      const maxV = Math.max(...items.map(i => i[countKey] || 1), 1);

      const elements = [
        {
          data: {
            id: "__uwg_hub__",
            label: "Cœur UWG",
            shortLabel: `Cœur UWG (${fmtNum(ov.totals?.nodes)})`,
            color: "#1e3a8a",
            size: 72,
            isCenter: true
          }
        }
      ];

      items.forEach(it => {
        const ratio = Math.sqrt((it[countKey] || 1) / maxV);
        const size = Math.round(32 + ratio * 38);
        elements.push({
          data: {
            id: "macro_" + it.id,
            macroKind: isDom ? "domain_group" : "group",
            macroId: it.id,
            label: it.label_fr,
            shortLabel: `${shortLabel(it.label_fr, 20)} (${fmtNum(it[countKey])})`,
            color: it.color,
            size
          }
        });
        elements.push({
          data: {
            id: "me_" + it.id,
            source: "__uwg_hub__",
            target: "macro_" + it.id,
            edgeLabel: `${fmtNum(it[countKey])} ${isDom ? "relations" : "fiches"}`,
            shortEdgeLabel: "",
            crossDomain: true
          }
        });
      });

      state.cy.elements().remove();
      state.cy.add(elements);
      state.cy.layout({
        name: "concentric",
        concentric: n => (n.data("isCenter") ? 10 : 1),
        levelWidth: () => 2,
        minNodeSpacing: 52,
        animate: true,
        animationDuration: 320
      }).run();

      document.getElementById("map-status").textContent = isDom
        ? `Vue Monde · ${items.length} domaines scientifiques (${fmtNum(ov.totals?.relations)} relations) — clique une bulle pour zoomer`
        : `Vue Monde · ${items.length} groupes du cœur (${fmtNum(ov.totals?.nodes)} fiches) — clique une bulle pour zoomer`;

      renderLegend(items.slice(0, 8).map(i => ({ label_fr: i.label_fr, color: i.color, count: i[countKey] })));
      document.getElementById("inspector").innerHTML = `
        <div class="card-section">
          <div class="pill-row">
            <span class="dom-pill" style="background:var(--accent);">Vue Monde</span>
            <span class="meta-pill">${fmtNum(ov.totals?.contracts)} capacités</span>
            <span class="meta-pill">${ov.totals?.dimensions_count || 15} dimensions</span>
          </div>
          <h2 class="node-title">Atlas Universal World Graph</h2>
          <div class="node-summary">
            Tu observes la carte macro des <strong>${fmtNum(ov.totals?.nodes)} fiches</strong> et <strong>${fmtNum(ov.totals?.relations)} relations</strong>.
            Clique sur n'importe quelle bulle au centre, ou déplie un <strong>domaine</strong> / un des <strong>34 arbres</strong> à gauche pour zoomer dedans.
          </div>
        </div>
        <div class="card-section">
          <div class="sec-title"><span>Les 4 Formes du Savoir</span></div>
          <div class="item-list">
            ${(ov.four_forms || []).map(f => `<div class="src-row"><strong>${esc(f.label_fr)}</strong><div class="src-meta">${esc(f.detail)}</div></div>`).join("")}
          </div>
        </div>
      `;
      renderStackRelationsPanel();
    }

    // --- ZOOM LEVEL 2: DOMAIN / DISCIPLINE / GROUP CLUSTER ---
    async function navigateToCluster(subKind, id, label, recordHistory = true) {
      const params = new URLSearchParams();
      params.set(subKind, id);
      params.set("limit", "24");
      const res = await fetch("/v1/explore/cluster?" + params.toString());
      const data = await res.json();
      state.viewKind = "cluster";
      if (recordHistory) pushHistory({ kind: "cluster", subKind, id, label: data.cluster_title || label });
      renderSubgraphInCytoscape(data, `Domaine / Groupe : ${data.cluster_title || label}`);
    }

    // --- ZOOM LEVEL 3: PRECISE NOTION OR SEARCH ---
    async function navigateToNode(nodeId, label = null, recordHistory = true) {
      const params = new URLSearchParams();
      params.set("node_id", nodeId);
      params.set("depth", String(state.depth));
      params.set("max_nodes", "24");
      const res = await fetch("/v1/explore/graph?" + params.toString());
      const data = await res.json();
      if (!data.nodes || !data.nodes.length) return;
      state.viewKind = "node";
      const cNode = data.nodes.find(n => n.id === data.center_id) || data.nodes[0];
      if (recordHistory) pushHistory({ kind: "node", id: cNode.id, label: label || cNode.label });
      renderSubgraphInCytoscape(data, `Notion : ${cNode.label}`);
    }

    async function runSearch(queryText) {
      const q = (queryText || "").trim();
      if (!q) return;
      state.activeQuery = q;
      const params = new URLSearchParams();
      params.set("q", q);
      params.set("depth", String(state.depth));
      params.set("max_nodes", "24");
      const res = await fetch("/v1/explore/graph?" + params.toString());
      const data = await res.json();
      if (!data.nodes || !data.nodes.length) {
        document.getElementById("map-status").textContent = `Aucun résultat pour « ${q} »`;
        return;
      }
      state.viewKind = "node";
      const cNode = data.nodes.find(n => n.id === data.center_id) || data.nodes[0];
      pushHistory({ kind: "node", id: cNode.id, label: cNode.label });
      renderSubgraphInCytoscape(data, `Recherche « ${q} » → ${cNode.label}`);
      if (state.stackOpen) runStackCheck(q);
    }

    function renderSubgraphInCytoscape(data, statusText) {
      state.graphData = data;
      state.selectedNodeId = data.center_id || (data.nodes[0] && data.nodes[0].id);

      document.getElementById("btn-world-domains").classList.remove("active");
      document.getElementById("btn-world-groups").classList.remove("active");

      const elements = [];
      (data.nodes || []).forEach(n => {
        const isC = n.id === data.center_id;
        elements.push({
          data: {
            id: n.id,
            label: n.label,
            shortLabel: shortLabel(n.label, isC ? 28 : 22),
            color: n.color || "#38bdf8",
            size: isC ? 46 : (n.hop === 1 ? 30 : 22),
            isCenter: isC,
            hop: n.hop ?? 1,
            domainFr: n.domain_fr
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
            shortEdgeLabel: shortLabel(e.label_fr, 22),
            rawPredicate: e.raw_predicate,
            crossDomain: !!e.cross_domain
          }
        });
      });

      state.cy.elements().remove();
      state.cy.add(elements);
      state.cy.layout({
        name: "concentric",
        concentric: n => (n.data("isCenter") ? 10 : (n.data("hop") === 1 ? 5 : 1)),
        levelWidth: () => 2,
        minNodeSpacing: 58,
        animate: true,
        animationDuration: 340
      }).run();

      applyCrossDomainFilter();
      renderLegend(data.domains_connected || []);
      document.getElementById("map-status").textContent =
        `${statusText} · ${(data.nodes || []).length} fiches · ${(data.edges || []).length} liens (${data.cross_domain_edges_count || 0} ponts inter-domaines) · ${data.total_ms || 0} ms`;

      if (state.selectedNodeId) selectNodeOnCanvas(state.selectedNodeId);
    }

    async function selectNodeOnCanvas(nodeId) {
      state.selectedNodeId = nodeId;
      state.cy.nodes().removeClass("selected-node dimmed");
      state.cy.edges().removeClass("dimmed");
      const target = state.cy.getElementById(nodeId);
      if (target && target.length) {
        target.addClass("selected-node");
        const hood = target.closedNeighborhood();
        state.cy.elements().not(hood).addClass("dimmed");
      }

      // Fetch real sources & direct SQLite links for this exact node
      const res = await fetch("/v1/explore/node?node_id=" + encodeURIComponent(nodeId));
      const detail = await res.json();
      state.selectedDetail = detail;
      renderInspectorDetail(detail);
      renderStackRelationsPanel();
      if (state.stackOpen && detail.node) {
        runStackCheck(state.activeQuery || detail.node.label);
      }
    }

    function renderInspectorDetail(detail) {
      const box = document.getElementById("inspector");
      if (!detail || !detail.node) return;
      const n = detail.node;
      const sources = detail.sources || [];
      let links = detail.direct_links || [];
      if (state.crossDomainOnly) links = links.filter(l => l.cross_domain);
      const isCenter = state.graphData && state.graphData.center_id === n.id;
      const altHits = ((state.graphData && state.graphData.search_hits) || []).filter(h => h.id !== n.id);

      box.innerHTML = `
        <div class="card-section">
          <div class="pill-row">
            <span class="dom-pill" style="background:${esc(n.color)};">${esc(n.domain_fr)}</span>
            <span class="meta-pill">${esc(n.kind_fr)}</span>
            ${n.year !== null && n.year !== undefined ? `<span class="meta-pill">${esc(fmtYear(n.year))}</span>` : ""}
            ${n.epistemic_status ? `<span class="meta-pill">${esc(n.epistemic_status)}</span>` : ""}
          </div>
          <h2 class="node-title">${esc(n.label)}</h2>
          <div class="node-summary">${esc(n.summary)}</div>
          <div style="display:flex; gap:7px; margin-top:9px; flex-wrap:wrap;">
            ${!isCenter ? `<button class="btn primary" id="btn-travel-node">Voyager vers cette notion →</button>` : ""}
            <button class="btn" id="btn-ask-stack-node">⚡ Voir mobilisation stack</button>
          </div>
        </div>

        <div class="card-section">
          <div class="sec-title">
            <span>Sources &amp; Provenances réelles</span>
            <span>${sources.length}</span>
          </div>
          <div class="item-list">
            ${sources.length ? sources.map(s => `
              <div class="src-row">
                <strong>${esc(shortLabel(s.label, 52))}</strong>
                <div class="src-meta">${esc(s.kind_fr)} · ${esc(s.relation)}</div>
              </div>
            `).join("") : `<div style="font-size:0.78rem; color:var(--muted);">Aucune source documentaire directe liée en base pour cette fiche.</div>`}
          </div>
        </div>

        <div class="card-section">
          <div class="sec-title">
            <span>Connexions ${state.crossDomainOnly ? "(inter-domaines uniquement)" : "réelles"}</span>
            <span>${links.length}</span>
          </div>
          <div class="item-list">
            ${links.length ? links.map(l => `
              <div class="link-row" data-travel-id="${esc(l.target.id)}" data-travel-lbl="${esc(l.target.label)}">
                <div class="link-why ${l.cross_domain ? 'cross' : ''}">
                  ${l.cross_domain ? "Pont inter-domaines · " : ""}${esc(l.label_fr)}
                </div>
                <div class="link-main">
                  <span>${l.direction === "out" ? "→" : "←"} ${esc(shortLabel(l.target.label, 34))}</span>
                  <span class="dom-pill" style="background:${esc(l.target.color)}; font-size:0.68rem;">${esc(shortLabel(l.target.domain_fr, 16))}</span>
                </div>
              </div>
            `).join("") : `<div style="font-size:0.78rem; color:var(--muted);">Aucun lien correspondant à ce filtre.</div>`}
          </div>
        </div>

        ${altHits.length ? `
          <div class="card-section">
            <div class="sec-title"><span>Autres résultats de recherche</span><span>${altHits.length}</span></div>
            <div class="item-list">
              ${altHits.slice(0, 5).map(h => `
                <div class="link-row" data-travel-id="${esc(h.id)}" data-travel-lbl="${esc(h.label)}">
                  <div class="link-main">
                    <span>${esc(shortLabel(h.label, 34))}</span>
                    <span class="dom-pill" style="background:${esc(h.color)}; font-size:0.68rem;">${esc(shortLabel(h.domain_fr, 16))}</span>
                  </div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
      `;

      const travelBtn = document.getElementById("btn-travel-node");
      if (travelBtn) travelBtn.addEventListener("click", () => navigateToNode(n.id, n.label));
      document.getElementById("btn-ask-stack-node").addEventListener("click", () => {
        setStackDrawerOpen(true);
        runStackCheck(n.label);
      });
      box.querySelectorAll("[data-travel-id]").forEach(r => {
        r.addEventListener("click", () => navigateToNode(r.dataset.travelId, r.dataset.travelLbl));
      });
    }

    function renderLegend(domains) {
      document.getElementById("legend-chips").innerHTML = (domains || []).slice(0, 8).map(d =>
        `<span class="legend-chip"><span class="dot" style="background:${esc(d.color)};"></span>${esc(d.label_fr)} (${fmtNum(d.count)})</span>`
      ).join("");
    }

    // --- BOTTOM RETRACTABLE STACK DRAWER ---
    function setStackDrawerOpen(open) {
      state.stackOpen = open;
      document.getElementById("stack-drawer").classList.toggle("open", open);
      document.getElementById("stack-chevron").textContent = open ? "▼ Replier" : "▲ Ouvrir";
      setTimeout(() => { if (state.cy) state.cy.resize(); }, 50);
    }

    function renderStackRelationsPanel() {
      const box = document.getElementById("stack-real-relations");
      const edges = (state.graphData && state.graphData.edges) || [];
      const shown = state.crossDomainOnly ? edges.filter(e => e.cross_domain) : edges;
      if (!shown.length) {
        box.innerHTML = `<span style="color:var(--muted);">Ouvre un domaine ou une notion sur la carte pour voir les relations SQLite réelles mobilisées.</span>`;
        return;
      }
      const crossCnt = shown.filter(e => e.cross_domain).length;
      const byId = Object.fromEntries((state.graphData.nodes || []).map(n => [n.id, n]));
      box.innerHTML =
        `<div style="margin-bottom:6px; color:#dbe7ff;"><strong>${shown.length}</strong> arêtes SQLite réelles (${crossCnt} ponts inter-domaines) :</div>` +
        shown.slice(0, 6).map(e => `
          <div style="font-size:0.74rem; padding:4px 0; border-top:1px solid rgba(36,51,86,0.5);">
            <strong>${esc(shortLabel(byId[e.source]?.label || e.source, 22))}</strong>
            <span style="color:${e.cross_domain ? '#7dd3fc' : 'var(--amber)'};"> —[${esc(shortLabel(e.label_fr, 24))}]→ </span>
            <strong>${esc(shortLabel(byId[e.target]?.label || e.target, 22))}</strong>
            <div style="font-size:0.68rem; color:var(--muted);">prédicat réel : ${esc(e.raw_predicate)}</div>
          </div>
        `).join("");
    }

    async function runStackCheck(queryOverride = null) {
      const q = (queryOverride || state.activeQuery || (state.selectedDetail?.node?.label) || "oscillator rlc").trim();
      const opsBox = document.getElementById("stack-operators");
      const codeBox = document.getElementById("stack-code-panel");
      opsBox.innerHTML = `<span style="color:var(--accent);">Interrogation réelle de /v1/patrimony/query (execute=true)…</span>`;

      const t0 = performance.now();
      const res = await fetch("/v1/patrimony/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, limit: 6, execute: true })
      });
      const data = await res.json();
      const ms = (performance.now() - t0).toFixed(1);

      const proposed = data.operators_dispatched || [];
      const resultsMap = data.operator_results || {};
      const executedOk = [];
      const executedErr = [];
      const proposedNotExec = [];

      proposed.forEach(op => {
        if (Object.prototype.hasOwnProperty.call(resultsMap, op)) {
          const r = resultsMap[op];
          if (r && r.status === "ERROR") executedErr.push(op);
          else executedOk.push(op);
        } else {
          proposedNotExec.push(op);
        }
      });

      document.getElementById("stack-summary-badge").textContent =
        `Requête « ${shortLabel(q, 28)} » · ${ms} ms · ${executedOk.length} exécuté(s) · ${proposedNotExec.length} proposé(s) non exécuté(s)`;

      opsBox.innerHTML = `
        <div style="margin-bottom:7px;">
          <div style="font-size:0.72rem; color:var(--green); font-weight:700; margin-bottom:3px;">Réellement exécutés (${executedOk.length}) :</div>
          ${executedOk.length ? executedOk.map(o => `<span class="op-pill op-exec">✓ ${esc(o)}</span>`).join("") : `<span style="font-size:0.74rem; color:var(--muted);">Aucun opérateur exécuté sur cette requête.</span>`}
        </div>
        <div style="margin-bottom:7px;">
          <div style="font-size:0.72rem; color:var(--amber); font-weight:700; margin-bottom:3px;">Proposés mais non exécutés en lecture seule (${proposedNotExec.length}) :</div>
          ${proposedNotExec.length ? proposedNotExec.map(o => `<span class="op-pill op-prop">○ ${esc(o)}</span>`).join("") : `<span style="font-size:0.74rem; color:var(--muted);">Aucun.</span>`}
        </div>
        ${executedErr.length ? `<div><div style="font-size:0.72rem; color:var(--red); font-weight:700;">En erreur (${executedErr.length}) :</div>${executedErr.map(o => `<span class="op-pill op-err">✗ ${esc(o)}</span>`).join("")}</div>` : ""}
        ${data.status === "justified_abstention" ? `<div style="margin-top:6px; color:var(--amber); font-size:0.75rem;">Abstention justifiée (open_problem_proof_claimed=false).</div>` : ""}
      `;

      const nodeRef = state.selectedNodeId || "v095-derived-oscillator-rlc-isomorphism";
      const py = `from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
uwg = ObsidiaReadOnlyConsumerClient("${location.origin}")
rep = uwg.query("${q.replace(/"/g, '\\"')}", limit=6, execute=True)
chaine = uwg.timeline(trace_from="${nodeRef}", max_depth=4)`;

      codeBox.innerHTML = `
        <div style="font-size:0.74rem; color:#b7f5de;">
          Statut : <strong>${esc(data.status)}</strong> · FTS5=<strong>${data.fts5_used ? "OUI" : "NON"}</strong> · <strong>${ms} ms</strong> · FREEZE=HOLD · KX108 intact
        </div>
        <pre class="mini-code">${esc(py)}</pre>
      `;
    }

    // --- EVENT WIRING ---
    document.getElementById("btn-home").addEventListener("click", () => showWorldView(state.worldGrouping, true));
    document.getElementById("btn-world-domains").addEventListener("click", () => showWorldView("domains", true));
    document.getElementById("btn-world-groups").addEventListener("click", () => showWorldView("groups", true));

    document.getElementById("btn-search").addEventListener("click", () => runSearch(document.getElementById("search-input").value));
    document.getElementById("search-input").addEventListener("keydown", e => { if (e.key === "Enter") runSearch(e.target.value); });
    document.getElementById("sidebar-filter").addEventListener("input", renderSidebar);

    document.getElementById("btn-cross-only").addEventListener("click", () => {
      state.crossDomainOnly = !state.crossDomainOnly;
      applyCrossDomainFilter();
    });
    document.getElementById("btn-depth-1").addEventListener("click", () => {
      state.depth = 1;
      document.getElementById("btn-depth-1").classList.add("active");
      document.getElementById("btn-depth-2").classList.remove("active");
      if (state.viewKind === "node" && state.graphData?.center_id) navigateToNode(state.graphData.center_id, null, false);
    });
    document.getElementById("btn-depth-2").addEventListener("click", () => {
      state.depth = 2;
      document.getElementById("btn-depth-2").classList.add("active");
      document.getElementById("btn-depth-1").classList.remove("active");
      if (state.viewKind === "node" && state.graphData?.center_id) navigateToNode(state.graphData.center_id, null, false);
    });

    document.getElementById("btn-fit").addEventListener("click", () => { if (state.cy) state.cy.fit(undefined, 36); });
    document.getElementById("btn-zoom-in").addEventListener("click", () => { if (state.cy) state.cy.zoom({ level: state.cy.zoom() * 1.25, renderedPosition: { x: state.cy.width() / 2, y: state.cy.height() / 2 } }); });
    document.getElementById("btn-zoom-out").addEventListener("click", () => { if (state.cy) state.cy.zoom({ level: state.cy.zoom() / 1.25, renderedPosition: { x: state.cy.width() / 2, y: state.cy.height() / 2 } }); });

    document.querySelectorAll(".jump-chip").forEach(chip => {
      chip.addEventListener("click", () => navigateToNode(chip.dataset.node, chip.textContent));
    });

    document.getElementById("stack-bar").addEventListener("click", ev => {
      if (ev.target.id === "btn-run-stack-now") return;
      const next = !state.stackOpen;
      setStackDrawerOpen(next);
      if (next) runStackCheck();
    });
    document.getElementById("btn-run-stack-now").addEventListener("click", ev => {
      ev.stopPropagation();
      setStackDrawerOpen(true);
      runStackCheck();
    });

    // BOOT
    initCytoscape();
    loadAtlas();
  </script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the unified Cytoscape.js Google Maps of Knowledge HTML (strict read-only)."""
    return _EXPLORER_HTML

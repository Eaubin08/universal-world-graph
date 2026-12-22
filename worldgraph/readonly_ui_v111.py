"""UWG V1.12 Dynamic Visual Mind-Map Explorer UI (Zero-Dependency, Strict Read-Only)."""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph — Carte Vivante</title>
  <style>
    :root {
      --bg: #070b16;
      --surface: #101729;
      --surface-2: #17213a;
      --border: #253457;
      --text: #eef3ff;
      --muted: #93a4c7;
      --accent: #38bdf8;
      --green: #34d399;
      --amber: #fbbf24;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      height: 100%;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
    }
    .app {
      display: flex;
      flex-direction: column;
      min-height: 100vh;
    }
    /* TOP HEADER + SEARCH */
    .topbar {
      background: linear-gradient(180deg, #0f172d 0%, #0a1020 100%);
      border-bottom: 1px solid var(--border);
      padding: 14px 20px 12px;
    }
    .topbar-inner {
      max-width: 1480px;
      margin: 0 auto;
    }
    .brand-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 12px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .brand-dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 12px var(--green);
    }
    .brand h1 {
      margin: 0;
      font-size: 1.15rem;
      font-weight: 700;
      letter-spacing: 0.2px;
    }
    .status-pill {
      font-size: 0.78rem;
      color: #b7f5de;
      background: #0d2b22;
      border: 1px solid #1e6b53;
      border-radius: 999px;
      padding: 5px 12px;
      font-weight: 600;
    }
    .search-row {
      display: flex;
      gap: 10px;
      align-items: center;
    }
    .search-input {
      flex: 1;
      background: #060a14;
      color: #fff;
      border: 1.5px solid #2e4270;
      border-radius: 12px;
      padding: 12px 16px;
      font-size: 1rem;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .search-input:focus {
      outline: none;
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18);
    }
    .btn-primary {
      background: linear-gradient(135deg, #38bdf8, #6366f1);
      color: #050b16;
      border: none;
      border-radius: 12px;
      padding: 12px 20px;
      font-size: 0.96rem;
      font-weight: 800;
      cursor: pointer;
      white-space: nowrap;
    }
    .btn-primary:hover { filter: brightness(1.08); }
    .starter-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 7px;
      margin-top: 10px;
    }
    .starter-label {
      font-size: 0.78rem;
      color: var(--muted);
      margin-right: 4px;
    }
    .starter-chip {
      background: var(--surface-2);
      color: #d8e5ff;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 5px 12px;
      font-size: 0.8rem;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .starter-chip:hover {
      border-color: var(--accent);
      background: #1d2f54;
      color: #fff;
    }

    /* 3-STEP LIVE STACK PIPELINE */
    .steps-strip {
      max-width: 1480px;
      width: 100%;
      margin: 12px auto 0;
      padding: 0 20px;
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }
    @media (max-width: 900px) {
      .steps-strip { grid-template-columns: 1fr; }
    }
    .step-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 13px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }
    .step-title {
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 0.35px;
    }
    .step-detail {
      font-size: 0.84rem;
      color: #d9e4fb;
    }

    /* MAIN WORKSPACE */
    .workspace {
      flex: 1;
      max-width: 1480px;
      width: 100%;
      margin: 12px auto 18px;
      padding: 0 20px;
      display: grid;
      grid-template-columns: minmax(0, 1.95fr) minmax(320px, 1fr);
      gap: 14px;
      min-height: 600px;
    }
    @media (max-width: 1024px) {
      .workspace { grid-template-columns: 1fr; }
    }

    /* LEFT: VISUAL CONSTELLATION CANVAS */
    .canvas-card {
      background: radial-gradient(circle at 50% 45%, #121c36 0%, #090e1c 75%);
      border: 1px solid var(--border);
      border-radius: 14px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      position: relative;
      min-height: 580px;
    }
    .canvas-toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      padding: 10px 14px;
      background: rgba(16, 23, 41, 0.9);
      border-bottom: 1px solid var(--border);
      z-index: 2;
    }
    .breadcrumbs {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
      font-size: 0.82rem;
    }
    .crumb {
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: #dbe7ff;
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
    .tool-group {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .tool-btn {
      background: var(--surface-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 7px;
      padding: 5px 9px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
    }
    .tool-btn:hover { border-color: var(--accent); }
    .tool-btn.active { background: #1d3560; border-color: var(--accent); color: #fff; }
    .svg-wrap {
      flex: 1;
      position: relative;
      min-height: 470px;
      cursor: grab;
      user-select: none;
    }
    .svg-wrap:active { cursor: grabbing; }
    svg#graph-svg {
      width: 100%;
      height: 100%;
      min-height: 470px;
      display: block;
    }
    .hint-float {
      position: absolute;
      bottom: 10px;
      left: 12px;
      font-size: 0.76rem;
      color: var(--muted);
      background: rgba(7, 11, 22, 0.78);
      border: 1px solid rgba(37, 52, 87, 0.8);
      border-radius: 8px;
      padding: 5px 10px;
      pointer-events: none;
    }
    .edge-tooltip {
      position: absolute;
      display: none;
      pointer-events: none;
      background: rgba(9, 14, 28, 0.96);
      border: 1px solid var(--accent);
      color: #fff;
      border-radius: 8px;
      padding: 7px 10px;
      font-size: 0.8rem;
      max-width: 280px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
      z-index: 10;
    }
    .legend-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 9px 14px;
      background: rgba(16, 23, 41, 0.92);
      border-top: 1px solid var(--border);
      font-size: 0.77rem;
    }
    .legend-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px 10px;
      color: #dce7ff;
    }
    .legend-dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      display: inline-block;
    }

    /* RIGHT: HUMAN-READABLE INSPECTOR */
    .inspector {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      overflow-y: auto;
      max-height: 760px;
    }
    .node-head {
      display: flex;
      flex-direction: column;
      gap: 7px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .pill-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
    }
    .dom-pill {
      font-size: 0.75rem;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
      color: #050b16;
    }
    .meta-pill {
      font-size: 0.74rem;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .node-title {
      margin: 0;
      font-size: 1.15rem;
      line-height: 1.3;
      color: #fff;
    }
    .node-summary {
      font-size: 0.88rem;
      color: #cfdaf3;
      line-height: 1.5;
    }
    .center-action {
      width: 100%;
      padding: 10px 14px;
      border-radius: 10px;
      border: none;
      background: linear-gradient(135deg, #34d399, #38bdf8);
      color: #04101c;
      font-weight: 800;
      font-size: 0.9rem;
      cursor: pointer;
    }
    .center-action:hover { filter: brightness(1.06); }
    .section-title {
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--muted);
      margin-bottom: 7px;
    }
    .link-list {
      display: flex;
      flex-direction: column;
      gap: 7px;
    }
    .link-row {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 11px;
      cursor: pointer;
      transition: all 0.14s ease;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .link-row:hover {
      border-color: var(--accent);
      background: #1d2c4f;
      transform: translateX(2px);
    }
    .link-why {
      font-size: 0.75rem;
      color: var(--amber);
      font-weight: 600;
    }
    .link-target {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 0.88rem;
      font-weight: 700;
      color: #fff;
    }
    .link-dom {
      font-size: 0.72rem;
      padding: 2px 7px;
      border-radius: 999px;
      color: #060b16;
      font-weight: 700;
      white-space: nowrap;
    }
    details.stack-box {
      margin-top: auto;
      background: #0a1020;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 12px;
    }
    details.stack-box summary {
      cursor: pointer;
      font-size: 0.8rem;
      color: var(--accent);
      font-weight: 600;
    }
    details.stack-box pre {
      margin: 8px 0 0;
      font-size: 0.75rem;
      color: #bfd1f5;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }
  </style>
</head>
<body>
  <div class="app">
    <div class="topbar">
      <div class="topbar-inner">
        <div class="brand-row">
          <div class="brand">
            <span class="brand-dot"></span>
            <h1>Universal World Graph — Carte Vivante des Connaissances</h1>
          </div>
          <div class="status-pill" id="status-pill">Connexion en lecture seule…</div>
        </div>

        <div class="search-row">
          <input
            id="search-input"
            class="search-input"
            type="text"
            placeholder="Pose une question ou tape un sujet (ex : semi-conducteurs, quantique, IA, cybersouveraineté, nucléaire, eau, climat…)"
          />
          <button class="btn-primary" id="btn-search">Explorer</button>
        </div>

        <div class="starter-row">
          <span class="starter-label">Idées de départ :</span>
          <button class="starter-chip" data-node="v107-phys-quantum-mechanics">Physique quantique → Puces → Géopolitique</button>
          <button class="starter-chip" data-node="v107-phys-maxwell-electromagnetism">Maxwell → Fibre optique → Cybersouveraineté</button>
          <button class="starter-chip" data-node="v106-ai-transformers-multimodal">IA / Transformers → Alignement</button>
          <button class="starter-chip" data-node="v107-phys-nuclear-fission">Nucléaire → Traités &amp; Dissuasion</button>
          <button class="starter-chip" data-node="v107-tech-steam-thermodynamics">Vapeur &amp; Énergie → Climat &amp; Eau</button>
          <button class="starter-chip" data-node="v107-tech-crispr-cas9">Génétique CRISPR</button>
        </div>
      </div>
    </div>

    <!-- LIVE 3-STEP REASONING STRIP -->
    <div class="steps-strip" id="steps-strip">
      <div class="step-card"><div class="step-title">1. Trouver le point d'entrée</div><div class="step-detail">Chargement…</div></div>
      <div class="step-card"><div class="step-title">2. Relier aux autres domaines</div><div class="step-detail">Chargement…</div></div>
      <div class="step-card"><div class="step-title">3. Livrer à ta stack (lecture seule)</div><div class="step-detail">Chargement…</div></div>
    </div>

    <!-- MAIN DYNAMIC SPLIT -->
    <div class="workspace">
      <div class="canvas-card">
        <div class="canvas-toolbar">
          <div class="breadcrumbs" id="breadcrumbs"></div>
          <div class="tool-group">
            <button class="tool-btn active" id="btn-depth-2" title="Afficher 2 niveaux de connexions">2 niveaux</button>
            <button class="tool-btn" id="btn-depth-1" title="Afficher uniquement les liens directs">1 niveau</button>
            <button class="tool-btn active" id="btn-labels" title="Afficher le texte sur les flèches">Texte des liens</button>
            <button class="tool-btn" id="btn-zoom-in">+</button>
            <button class="tool-btn" id="btn-zoom-out">−</button>
            <button class="tool-btn" id="btn-reset-view">Recentrer</button>
          </div>
        </div>

        <div class="svg-wrap" id="svg-wrap">
          <svg id="graph-svg" viewBox="0 0 960 560" preserveAspectRatio="xMidYMid meet"></svg>
          <div class="edge-tooltip" id="edge-tooltip"></div>
          <div class="hint-float">Clic = voir la fiche · Double-clic = naviguer vers cette bulle · Glisser = déplacer</div>
        </div>

        <div class="legend-bar" id="legend-bar"></div>
      </div>

      <aside class="inspector" id="inspector">
        <div class="node-head">
          <div class="node-title">Chargement de la carte…</div>
        </div>
      </aside>
    </div>
  </div>

  <script>
    const state = {
      graph: null,
      selectedId: null,
      depth: 2,
      showEdgeLabels: true,
      trail: [],
      positions: {},
      pan: { x: 0, y: 0 },
      zoom: 1,
      draggingNode: null,
      panning: false,
      panStart: { x: 0, y: 0 },
    };

    function esc(s) {
      return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    }
    function fmtYear(y) {
      if (y === null || y === undefined) return "";
      if (Math.abs(y) >= 1e9) return (y / 1e9).toFixed(1).replace(".", ",") + " Ga";
      if (Math.abs(y) >= 1e6) return (y / 1e6).toFixed(0) + " Ma";
      return String(y);
    }
    function shortLabel(text, maxLen = 28) {
      const s = String(text || "");
      return s.length > maxLen ? s.slice(0, maxLen - 1) + "…" : s;
    }

    async function loadStatus() {
      try {
        const res = await fetch("/v1/consumer/contract");
        const c = await res.json();
        const s = c.patrimony_snapshot || {};
        const n = (s.canonical_nodes || 0).toLocaleString("fr-FR");
        const e = (s.canonical_relations || 0).toLocaleString("fr-FR");
        document.getElementById("status-pill").textContent =
          `Lecture seule active · ${n} fiches · ${e} liens · KX108 intact`;
      } catch {
        document.getElementById("status-pill").textContent = "Lecture seule active";
      }
    }

    async function loadGraph({ query = null, nodeId = null, pushTrail = true } = {}) {
      const params = new URLSearchParams();
      params.set("depth", String(state.depth));
      params.set("max_nodes", "24");
      if (nodeId) params.set("node_id", nodeId);
      else if (query) params.set("q", query);

      const res = await fetch("/v1/explore/graph?" + params.toString());
      const data = await res.json();
      if (!data || !data.nodes || !data.nodes.length) {
        document.getElementById("inspector").innerHTML = `
          <div class="node-head">
            <h2 class="node-title">Aucun résultat pour « ${esc(query || nodeId)} »</h2>
            <div class="node-summary">Essaie un autre mot-clé (ex : quantique, semi-conducteurs, IA, nucléaire, climat, eau) ou clique sur une idée de départ en haut.</div>
          </div>`;
        return;
      }

      state.graph = data;
      state.selectedId = data.center_id;
      state.pan = { x: 0, y: 0 };
      state.zoom = 1;

      const centerNode = data.nodes.find(n => n.id === data.center_id) || data.nodes[0];
      if (pushTrail) {
        const existingIdx = state.trail.findIndex(t => t.id === centerNode.id);
        if (existingIdx >= 0) {
          state.trail = state.trail.slice(0, existingIdx + 1);
        } else {
          state.trail.push({ id: centerNode.id, label: centerNode.label });
          if (state.trail.length > 7) state.trail.shift();
        }
      }

      computeLayout(data);
      renderSteps(data.steps || []);
      renderBreadcrumbs();
      renderLegend(data.domains_connected || []);
      renderGraph();
      renderInspector(state.selectedId);
    }

    function computeLayout(data) {
      const W = 960, H = 560, cx = W / 2, cy = H / 2;
      const pos = {};
      const hop1 = data.nodes.filter(n => n.hop === 1).sort((a, b) => a.domain.localeCompare(b.domain));
      const hop2 = data.nodes.filter(n => n.hop >= 2).sort((a, b) => a.domain.localeCompare(b.domain));

      pos[data.center_id] = { x: cx, y: cy };

      hop1.forEach((n, i) => {
        const angle = (i / Math.max(hop1.length, 1)) * Math.PI * 2 - Math.PI / 2;
        const rx = 215, ry = 155;
        pos[n.id] = { x: cx + Math.cos(angle) * rx, y: cy + Math.sin(angle) * ry };
      });

      // Place hop 2 nodes radially outward near their parent hop 1 node
      const parentOf = {};
      data.edges.forEach(e => {
        if (pos[e.source] && !pos[e.target]) parentOf[e.target] = e.source;
        if (pos[e.target] && !pos[e.source]) parentOf[e.source] = e.target;
      });

      const byParent = {};
      hop2.forEach(n => {
        const pid = parentOf[n.id] || data.center_id;
        (byParent[pid] = byParent[pid] || []).push(n);
      });

      Object.entries(byParent).forEach(([pid, kids]) => {
        const p = pos[pid] || { x: cx, y: cy };
        const baseAngle = Math.atan2(p.y - cy, p.x - cx);
        kids.forEach((n, idx) => {
          const spread = (idx - (kids.length - 1) / 2) * 0.42;
          const ang = baseAngle + spread;
          const dist = 165;
          pos[n.id] = {
            x: Math.max(70, Math.min(W - 70, p.x + Math.cos(ang) * dist)),
            y: Math.max(55, Math.min(H - 55, p.y + Math.sin(ang) * dist)),
          };
        });
      });

      // Simple repulsion pass so bubbles never overlap
      const ids = Object.keys(pos);
      for (let iter = 0; iter < 35; iter++) {
        for (let i = 0; i < ids.length; i++) {
          for (let j = i + 1; j < ids.length; j++) {
            const a = pos[ids[i]], b = pos[ids[j]];
            const dx = b.x - a.x, dy = b.y - a.y;
            const d = Math.hypot(dx, dy) || 1;
            const minD = 92;
            if (d < minD) {
              const push = (minD - d) * 0.35;
              const ux = dx / d, uy = dy / d;
              if (ids[i] !== data.center_id) { a.x -= ux * push; a.y -= uy * push; }
              if (ids[j] !== data.center_id) { b.x += ux * push; b.y += uy * push; }
            }
          }
        }
      }
      state.positions = pos;
    }

    function renderSteps(steps) {
      const el = document.getElementById("steps-strip");
      el.innerHTML = steps.map(s => `
        <div class="step-card">
          <div class="step-title">${esc(s.title)}</div>
          <div class="step-detail">${esc(s.detail)}</div>
        </div>
      `).join("");
    }

    function renderBreadcrumbs() {
      const el = document.getElementById("breadcrumbs");
      if (!state.trail.length) { el.innerHTML = ""; return; }
      el.innerHTML = `<span style="color:var(--muted); margin-right:4px;">Parcours :</span>` + state.trail.map((t, idx) => {
        const isLast = idx === state.trail.length - 1;
        return `${idx > 0 ? '<span class="crumb-sep">›</span>' : ''}<span class="crumb ${isLast ? 'current' : ''}" data-jump="${esc(t.id)}" title="${esc(t.label)}">${esc(shortLabel(t.label, 24))}</span>`;
      }).join("");
      el.querySelectorAll("[data-jump]").forEach(c => {
        c.addEventListener("click", () => loadGraph({ nodeId: c.dataset.jump }));
      });
    }

    function renderLegend(domains) {
      const el = document.getElementById("legend-bar");
      el.innerHTML = `<span style="color:var(--muted); align-self:center; margin-right:4px;">Domaines reliés :</span>` +
        domains.map(d => `
          <span class="legend-item">
            <span class="legend-dot" style="background:${esc(d.color)};"></span>
            <span>${esc(d.label_fr)} (${d.count})</span>
          </span>
        `).join("");
    }

    function renderGraph() {
      const svg = document.getElementById("graph-svg");
      const data = state.graph;
      if (!data) return;

      const selected = state.selectedId;
      const connectedToSelected = new Set([selected]);
      data.edges.forEach(e => {
        if (e.source === selected) connectedToSelected.add(e.target);
        if (e.target === selected) connectedToSelected.add(e.source);
      });

      const tx = state.pan.x, ty = state.pan.y, z = state.zoom;
      let parts = [];
      parts.push(`
        <defs>
          <marker id="arrow-cross" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8" />
          </marker>
          <marker id="arrow-same" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b" />
          </marker>
          <filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        </defs>
      `);
      parts.push(`<g id="viewport" transform="translate(${tx},${ty}) scale(${z})">`);

      // Edges
      data.edges.forEach((e, idx) => {
        const a = state.positions[e.source], b = state.positions[e.target];
        if (!a || !b) return;
        const isHi = e.source === selected || e.target === selected;
        const dx = b.x - a.x, dy = b.y - a.y;
        const dist = Math.hypot(dx, dy) || 1;
        const rEnd = e.target === data.center_id ? 34 : 24;
        const ex = b.x - (dx / dist) * rEnd;
        const ey = b.y - (dy / dist) * rEnd;
        const mx = (a.x + ex) / 2 - (dy / dist) * 18;
        const my = (a.y + ey) / 2 + (dx / dist) * 18;
        const stroke = isHi ? (e.cross_domain ? "#38bdf8" : "#94a3b8") : (e.cross_domain ? "rgba(56,189,248,0.35)" : "rgba(100,116,139,0.28)");
        const width = isHi ? (e.cross_domain ? 2.6 : 2.0) : 1.3;
        const dash = e.cross_domain ? 'stroke-dasharray="6 4"' : "";

        parts.push(
          `<path class="edge-path" data-edge-idx="${idx}" d="M ${a.x} ${a.y} Q ${mx} ${my} ${ex} ${ey}" fill="none" stroke="${stroke}" stroke-width="${width}" ${dash} marker-end="url(#${e.cross_domain ? 'arrow-cross' : 'arrow-same'})" style="cursor:pointer;" />`
        );

        if (state.showEdgeLabels && isHi) {
          parts.push(`
            <g transform="translate(${mx},${my})" style="pointer-events:none;">
              <rect x="-78" y="-10" width="156" height="19" rx="6" fill="rgba(7,11,22,0.88)" stroke="rgba(56,189,248,0.5)" />
              <text text-anchor="middle" y="3" fill="#e2edff" font-size="10" font-weight="600">${esc(shortLabel(e.label_fr, 26))}</text>
            </g>
          `);
        }
      });

      // Nodes
      data.nodes.forEach(n => {
        const p = state.positions[n.id];
        if (!p) return;
        const isCenter = n.id === data.center_id;
        const isSel = n.id === selected;
        const dimmed = selected && !connectedToSelected.has(n.id);
        const r = isCenter ? 28 : (n.hop === 1 ? 19 : 14);
        const opacity = dimmed ? 0.35 : 1.0;

        parts.push(`<g class="node-group" data-node-id="${esc(n.id)}" transform="translate(${p.x},${p.y})" opacity="${opacity}" style="cursor:pointer;">`);
        if (isCenter || isSel) {
          parts.push(`<circle r="${r + 7}" fill="none" stroke="${esc(n.color)}" stroke-width="2" stroke-opacity="0.65" filter="url(#glow)" />`);
        }
        parts.push(`<circle r="${r}" fill="${esc(n.color)}" stroke="#070b16" stroke-width="2.5" />`);
        if (n.year !== null && n.year !== undefined) {
          parts.push(`<text text-anchor="middle" y="4" fill="#050b16" font-size="${isCenter ? 10 : 8.5}" font-weight="800" style="pointer-events:none;">${esc(fmtYear(n.year))}</text>`);
        }
        const lblY = r + 15;
        const lbl = shortLabel(n.label, isCenter ? 32 : 24);
        const boxW = Math.max(76, lbl.length * 6.4 + 14);
        parts.push(`
          <rect x="${-boxW / 2}" y="${lblY - 11}" width="${boxW}" height="18" rx="6" fill="rgba(7,11,22,0.88)" stroke="${isSel ? '#38bdf8' : 'rgba(37,52,87,0.85)'}" />
          <text text-anchor="middle" y="${lblY + 2}" fill="#ffffff" font-size="${isCenter ? 11.5 : 10.5}" font-weight="${isCenter || isSel ? 700 : 600}" style="pointer-events:none;">${esc(lbl)}</text>
        `);
        parts.push(`</g>`);
      });

      parts.push(`</g>`);
      svg.innerHTML = parts.join("");

      // Bind node clicks, double-clicks, and drag
      svg.querySelectorAll(".node-group").forEach(g => {
        const nid = g.dataset.nodeId;
        g.addEventListener("mousedown", ev => {
          ev.stopPropagation();
          state.draggingNode = { id: nid, moved: false, startX: ev.clientX, startY: ev.clientY };
        });
        g.addEventListener("click", ev => {
          ev.stopPropagation();
          if (state.draggingNode && state.draggingNode.moved) return;
          state.selectedId = nid;
          renderGraph();
          renderInspector(nid);
        });
        g.addEventListener("dblclick", ev => {
          ev.stopPropagation();
          loadGraph({ nodeId: nid });
        });
      });

      // Bind edge hover tooltip
      const tip = document.getElementById("edge-tooltip");
      const wrap = document.getElementById("svg-wrap");
      svg.querySelectorAll(".edge-path").forEach(path => {
        const edge = data.edges[Number(path.dataset.edgeIdx)];
        path.addEventListener("mouseenter", ev => {
          const srcN = data.nodes.find(n => n.id === edge.source);
          const tgtN = data.nodes.find(n => n.id === edge.target);
          tip.innerHTML = `<strong>${esc(srcN?.label)}</strong><br/>↓ <em>${esc(edge.label_fr)}</em><br/><strong>${esc(tgtN?.label)}</strong>`;
          tip.style.display = "block";
        });
        path.addEventListener("mousemove", ev => {
          const r = wrap.getBoundingClientRect();
          tip.style.left = (ev.clientX - r.left + 12) + "px";
          tip.style.top = (ev.clientY - r.top + 12) + "px";
        });
        path.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      });
    }

    function renderInspector(nodeId) {
      const data = state.graph;
      const box = document.getElementById("inspector");
      const node = data.nodes.find(n => n.id === nodeId) || data.nodes[0];
      if (!node) return;

      const nodeById = Object.fromEntries(data.nodes.map(n => [n.id, n]));
      const directLinks = [];
      data.edges.forEach(e => {
        if (e.source === node.id && nodeById[e.target]) {
          directLinks.push({ dir: "→", why: e.label_fr, other: nodeById[e.target], cross: e.cross_domain });
        } else if (e.target === node.id && nodeById[e.source]) {
          directLinks.push({ dir: "←", why: e.label_fr, other: nodeById[e.source], cross: e.cross_domain });
        }
      });
      directLinks.sort((a, b) => Number(b.cross) - Number(a.cross));

      const isCenter = node.id === data.center_id;
      const hits = (data.search_hits || []).filter(h => h.id !== node.id);

      const pySnippet =
`from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
uwg = ObsidiaReadOnlyConsumerClient("${location.origin}")
# Recherche + opérateurs en lecture seule :
rep = uwg.query("${(data.query || node.label).replace(/"/g, '\\"')}", limit=6, execute=True)
# Ou parcours de la chaîne autour de cette fiche :
chaine = uwg.timeline(trace_from="${node.id}", max_depth=4)`;

      box.innerHTML = `
        <div class="node-head">
          <div class="pill-row">
            <span class="dom-pill" style="background:${esc(node.color)};">${esc(node.domain_fr)}</span>
            <span class="meta-pill">${esc(node.kind_fr)}</span>
            ${node.year !== null && node.year !== undefined ? `<span class="meta-pill">${esc(fmtYear(node.year))}</span>` : ""}
          </div>
          <h2 class="node-title">${esc(node.label)}</h2>
          <div class="node-summary">${esc(node.summary)}</div>
          ${!isCenter ? `<button class="center-action" id="btn-fly-here">Explorer autour de cette fiche →</button>` : ""}
        </div>

        <div>
          <div class="section-title">Connecté à (${directLinks.length} liens visibles)</div>
          <div class="link-list">
            ${directLinks.length ? directLinks.map(l => `
              <div class="link-row" data-fly="${esc(l.other.id)}">
                <div class="link-why">${l.cross ? "Pont inter-domaines · " : ""}${esc(l.why)}</div>
                <div class="link-target">
                  <span>${l.dir} ${esc(l.other.label)}</span>
                  <span class="link-dom" style="background:${esc(l.other.color)};">${esc(l.other.domain_fr)}</span>
                </div>
              </div>
            `).join("") : `<div style="font-size:0.84rem; color:var(--muted);">Double-clique sur la bulle pour étendre ses connexions.</div>`}
          </div>
        </div>

        ${hits.length ? `
          <div>
            <div class="section-title">Autres fiches trouvées pour « ${esc(data.query)} »</div>
            <div class="link-list">
              ${hits.slice(0, 5).map(h => `
                <div class="link-row" data-fly="${esc(h.id)}">
                  <div class="link-target">
                    <span>${esc(h.label)}</span>
                    <span class="link-dom" style="background:${esc(h.color)};">${esc(h.domain_fr)}</span>
                  </div>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}

        <details class="stack-box">
          <summary>Comment ta stack Obsidia appelle cette vue (3 lignes Python)</summary>
          <pre>${esc(pySnippet)}</pre>
        </details>
      `;

      const flyBtn = document.getElementById("btn-fly-here");
      if (flyBtn) flyBtn.addEventListener("click", () => loadGraph({ nodeId: node.id }));
      box.querySelectorAll("[data-fly]").forEach(row => {
        row.addEventListener("click", () => loadGraph({ nodeId: row.dataset.fly }));
      });
    }

    // Pan & drag interactions on SVG
    const wrapEl = document.getElementById("svg-wrap");
    wrapEl.addEventListener("mousedown", ev => {
      if (state.draggingNode) return;
      state.panning = true;
      state.panStart = { x: ev.clientX - state.pan.x, y: ev.clientY - state.pan.y };
    });
    window.addEventListener("mousemove", ev => {
      if (state.draggingNode) {
        const dx = (ev.clientX - state.draggingNode.startX) / state.zoom;
        const dy = (ev.clientY - state.draggingNode.startY) / state.zoom;
        if (Math.hypot(dx, dy) > 3) state.draggingNode.moved = true;
        const p = state.positions[state.draggingNode.id];
        if (p) {
          p.x += dx; p.y += dy;
          state.draggingNode.startX = ev.clientX;
          state.draggingNode.startY = ev.clientY;
          renderGraph();
        }
      } else if (state.panning) {
        state.pan.x = ev.clientX - state.panStart.x;
        state.pan.y = ev.clientY - state.panStart.y;
        renderGraph();
      }
    });
    window.addEventListener("mouseup", () => {
      state.panning = false;
      setTimeout(() => { state.draggingNode = null; }, 20);
    });

    // Search & controls
    function triggerSearch() {
      const q = (document.getElementById("search-input").value || "").trim();
      if (!q) return;
      loadGraph({ query: q });
    }
    document.getElementById("btn-search").addEventListener("click", triggerSearch);
    document.getElementById("search-input").addEventListener("keydown", e => { if (e.key === "Enter") triggerSearch(); });

    document.querySelectorAll(".starter-chip").forEach(btn => {
      btn.addEventListener("click", () => {
        document.getElementById("search-input").value = "";
        loadGraph({ nodeId: btn.dataset.node });
      });
    });

    document.getElementById("btn-depth-1").addEventListener("click", () => {
      state.depth = 1;
      document.getElementById("btn-depth-1").classList.add("active");
      document.getElementById("btn-depth-2").classList.remove("active");
      if (state.graph) loadGraph({ nodeId: state.graph.center_id, pushTrail: false });
    });
    document.getElementById("btn-depth-2").addEventListener("click", () => {
      state.depth = 2;
      document.getElementById("btn-depth-2").classList.add("active");
      document.getElementById("btn-depth-1").classList.remove("active");
      if (state.graph) loadGraph({ nodeId: state.graph.center_id, pushTrail: false });
    });
    document.getElementById("btn-labels").addEventListener("click", ev => {
      state.showEdgeLabels = !state.showEdgeLabels;
      ev.currentTarget.classList.toggle("active", state.showEdgeLabels);
      renderGraph();
    });
    document.getElementById("btn-zoom-in").addEventListener("click", () => { state.zoom = Math.min(2.2, state.zoom * 1.18); renderGraph(); });
    document.getElementById("btn-zoom-out").addEventListener("click", () => { state.zoom = Math.max(0.5, state.zoom / 1.18); renderGraph(); });
    document.getElementById("btn-reset-view").addEventListener("click", () => {
      state.pan = { x: 0, y: 0 }; state.zoom = 1;
      if (state.graph) { computeLayout(state.graph); renderGraph(); }
    });

    // Boot
    loadStatus();
    loadGraph({ nodeId: "v107-phys-quantum-mechanics" });
  </script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the self-contained, strictly read-only interactive visual explorer HTML."""
    return _EXPLORER_HTML

"""UWG V1.21 — Unified 2-Tab Interface grounded natively on Tree34 V1.18–V1.20 & Obsidia P1 Bridge.

Strictly read-only (FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED, zero Brody/P1 edits).
No parallel logic: consumes exclusively /v1/obsidia/v120/tree34, /v1/obsidia/v120/object,
/v1/obsidia/v120/search-objects, /v1/semantic/v119/search, /v1/obsidia/v120/context-packet,
and /v1/obsidia/v120/verify-influence.
"""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph V1.21 — Tree34 &amp; Stack Obsidia</title>
  <script src="/static/cytoscape.min.js"></script>
  <style>
    :root {
      --bg: #070b16;
      --surface: #0e1628;
      --surface-2: #15213a;
      --border: #24355a;
      --text: #eef3ff;
      --muted: #93a6cc;
      --accent: #38bdf8;
      --green: #34d399;
      --amber: #fbbf24;
      --red: #f87171;
      --purple: #a78bfa;
      --slate: #64748b;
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
      background: linear-gradient(180deg, #101a34 0%, #0b1224 100%);
      border-bottom: 1px solid var(--border);
      padding: 8px 14px;
      display: flex; flex-direction: column; gap: 7px; flex-shrink: 0;
    }
    .top-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .brand { display: flex; align-items: center; gap: 7px; font-weight: 800; font-size: 0.95rem; cursor: pointer; white-space: nowrap; }
    .brand-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--green); box-shadow: 0 0 10px var(--green); }

    /* EXACTLY 2 TABS */
    .tab-switch {
      display: inline-flex; background: #070c18; border: 1px solid var(--border); border-radius: 9px; padding: 2px; gap: 3px;
    }
    .tab-btn {
      background: transparent; color: var(--muted); border: none; border-radius: 7px;
      padding: 6px 14px; font-size: 0.83rem; font-weight: 800; cursor: pointer;
    }
    .tab-btn:hover { color: #fff; }
    .tab-btn.active { background: #1a3561; color: #fff; }

    .hist-btns { display: inline-flex; gap: 4px; }
    .search-wrap { flex: 1; min-width: 220px; display: flex; gap: 6px; }
    .search-input {
      flex: 1; background: #060a14; color: #fff; border: 1.5px solid #2d4270;
      border-radius: 9px; padding: 7px 12px; font-size: 0.86rem;
    }
    .search-input:focus { outline: none; border-color: var(--accent); }
    .btn {
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 8px; padding: 6px 10px; font-size: 0.78rem; font-weight: 700; cursor: pointer; white-space: nowrap;
    }
    .btn:hover:not(:disabled) { border-color: var(--accent); color: #fff; }
    .btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .btn.primary { background: linear-gradient(135deg, #38bdf8, #6366f1); color: #050b16; border: none; }
    .btn.active { background: #1a3561; border-color: var(--accent); color: #fff; }
    .btn.cross-on { background: #0e384f; border-color: #38bdf8; color: #7dd3fc; }
    .gov-pill {
      font-size: 0.71rem; color: #b7f5de; background: #0c2920; border: 1px solid #1e6b53;
      border-radius: 999px; padding: 4px 10px; font-weight: 700; white-space: nowrap;
    }
    .nav-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
    .breadcrumbs { display: flex; align-items: center; flex-wrap: wrap; gap: 5px; font-size: 0.78rem; }
    .crumb {
      background: var(--surface-2); border: 1px solid var(--border); color: #d6e4ff;
      border-radius: 6px; padding: 3px 8px; cursor: pointer; max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .crumb.current { border-color: var(--accent); background: #193159; color: #fff; font-weight: 700; }
    .crumb-sep { color: var(--muted); }
    .filter-bar { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    select.mini-select {
      background: #070c18; color: #eef3ff; border: 1px solid var(--border);
      border-radius: 7px; padding: 5px 8px; font-size: 0.76rem; font-weight: 600;
    }
    .chk-label { display: inline-flex; align-items: center; gap: 5px; font-size: 0.75rem; color: var(--muted); cursor: pointer; user-select: none; }

    /* TAB PANELS */
    .tab-panel { display: none; flex: 1; min-height: 0; }
    .tab-panel.active { display: flex; }

    /* TAB 1: VISION GLOBALE (3 COLUMNS) */
    .body-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: 290px minmax(0, 1fr) 380px; }
    @media (max-width: 1180px) { .body-grid { grid-template-columns: 240px minmax(0, 1fr) 320px; } }

    .sidebar { background: var(--surface); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; }
    .sidebar-head { padding: 8px; border-bottom: 1px solid var(--border); display: flex; flex-direction: column; gap: 6px; }
    .coverage-mini { display: grid; grid-template-columns: repeat(2, 1fr); gap: 4px; font-size: 0.69rem; }
    .cov-box { background: #081022; border: 1px solid var(--border); border-radius: 6px; padding: 4px 6px; }
    .cov-box b { display: block; font-size: 0.78rem; color: #fff; }
    .sidebar-filter { width: 100%; background: #070c18; color: #fff; border: 1px solid var(--border); border-radius: 7px; padding: 6px 9px; font-size: 0.78rem; }
    .sidebar-scroll { flex: 1; overflow-y: auto; padding: 6px; }

    details.cat-folder { margin-bottom: 5px; border: 1px solid rgba(36,53,90,0.7); border-radius: 8px; background: rgba(14,22,40,0.65); }
    details.cat-folder > summary {
      list-style: none; cursor: pointer; padding: 6px 8px; font-size: 0.77rem; font-weight: 800; color: #e4edff;
      display: flex; justify-content: space-between; align-items: center; user-select: none;
    }
    details.cat-folder > summary::-webkit-details-marker { display: none; }
    .folder-body { padding: 2px 5px 6px; display: flex; flex-direction: column; gap: 2px; }
    .tree-row { display: flex; flex-direction: column; }
    .tree-item {
      display: flex; align-items: center; justify-content: space-between; gap: 5px;
      padding: 4px 6px; border-radius: 6px; font-size: 0.75rem; color: #cddaf5; cursor: pointer;
    }
    .tree-item:hover { background: #1a2a4d; color: #fff; }
    .tree-item.active { background: #193463; color: #fff; font-weight: 700; border: 1px solid rgba(56,189,248,0.5); }
    .sub-list { margin-left: 12px; border-left: 1px dashed #2a3e6b; padding-left: 5px; display: none; flex-direction: column; gap: 1px; margin-top: 2px; }
    .sub-list.open { display: flex; }
    .sub-toggle { font-size: 0.72rem; color: var(--muted); padding: 0 3px; cursor: pointer; }
    .cnt { font-size: 0.68rem; color: var(--muted); white-space: nowrap; }

    /* CENTER STAGE */
    .center-col { display: flex; flex-direction: column; min-height: 0; min-width: 0; }
    .map-stage { position: relative; flex: 1; background: radial-gradient(circle at 50% 45%, #111c36 0%, #070b16 78%); min-height: 0; overflow: hidden; }
    #cy { width: 100%; height: 100%; display: block; }
    .legend-bar {
      position: absolute; top: 8px; left: 8px; z-index: 6; display: flex; gap: 6px; flex-wrap: wrap;
      background: rgba(7,11,22,0.88); border: 1px solid var(--border); border-radius: 8px; padding: 5px 9px; font-size: 0.7rem;
    }
    .leg-item { display: inline-flex; align-items: center; gap: 4px; color: #d6e4ff; }
    .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
    .map-controls { position: absolute; top: 8px; right: 8px; z-index: 6; display: flex; gap: 4px; }
    .empty-overlay {
      position: absolute; inset: 0; display: none; align-items: center; justify-content: center;
      background: rgba(7,11,22,0.84); z-index: 8; padding: 24px; text-align: center;
    }
    .empty-card { max-width: 480px; background: var(--surface); border: 1px solid var(--amber); border-radius: 12px; padding: 18px; }
    .pager-bar {
      background: #0b1224; border-top: 1px solid var(--border); padding: 6px 12px;
      display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 0.76rem; flex-shrink: 0; flex-wrap: wrap;
    }

    /* RIGHT INSPECTOR */
    .inspector { background: var(--surface); border-left: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; }
    .inspector-scroll { flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
    .card { background: #0a1224; border: 1px solid var(--border); border-radius: 10px; padding: 10px; }
    .card h3 { margin: 0 0 6px; font-size: 0.85rem; color: #fff; }
    .card h4 { margin: 0 0 5px; font-size: 0.77rem; color: var(--accent); text-transform: uppercase; letter-spacing: 0.03em; }
    .badge {
      display: inline-block; font-size: 0.68rem; font-weight: 700; padding: 2px 7px; border-radius: 999px;
      margin: 2px 3px 2px 0; border: 1px solid transparent;
    }
    .b-know { background: #0f2d4a; color: #7dd3fc; border-color: #0284c7; }
    .b-law { background: #0c3329; color: #6ee7b7; border-color: #059669; }
    .b-proof { background: #362708; color: #fde68a; border-color: #d97706; }
    .b-mem { background: #261947; color: #d8b4fe; border-color: #7c3aed; }
    .b-trace { background: #1e293b; color: #cbd5e1; border-color: #475569; }
    .b-gap { background: #3b1218; color: #fca5a5; border-color: #dc2626; }
    .b-est { background: #064e3b; color: #6ee7b7; border-color: #10b981; }
    .b-conf { background: #172554; color: #93c5fd; border-color: #3b82f6; }
    .b-cand { background: #3b2606; color: #fcd34d; border-color: #f59e0b; }
    .math-box {
      background: #040812; border: 1px solid #059669; border-radius: 7px; padding: 8px;
      font-family: Consolas, "Courier New", monospace; font-size: 0.77rem; color: #6ee7b7; word-break: break-word;
    }
    .list-item {
      padding: 6px 8px; border-radius: 7px; border: 1px solid rgba(36,53,90,0.7); background: #0e1830;
      margin-bottom: 5px; cursor: pointer; font-size: 0.76rem;
    }
    .list-item:hover { border-color: var(--accent); background: #152547; }
    .muted { color: var(--muted); font-size: 0.75rem; }
    .small { font-size: 0.73rem; }
    .chip-btn {
      display: inline-block; background: #132241; border: 1px solid #2d467a; color: #dbeafe;
      border-radius: 999px; padding: 3px 9px; font-size: 0.72rem; font-weight: 600; cursor: pointer; margin: 2px 3px 2px 0;
    }
    .chip-btn:hover { border-color: var(--accent); color: #fff; }

    /* TAB 2: STACK OBSIDIA */
    .stack-wrap { flex: 1; overflow-y: auto; padding: 14px 18px; display: flex; flex-direction: column; gap: 12px; max-width: 1380px; width: 100%; margin: 0 auto; }
    .stack-hero { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; display: flex; flex-direction: column; gap: 9px; }
    .stack-chain { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 11px; }
    .step-card { background: var(--surface); border: 1px solid var(--border); border-radius: 11px; padding: 12px; display: flex; flex-direction: column; gap: 7px; }
    .step-num { font-size: 0.71rem; font-weight: 800; color: var(--accent); text-transform: uppercase; letter-spacing: 0.05em; }
    .ablation-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
    .ab-box { background: #070d1d; border: 1px solid var(--border); border-radius: 8px; padding: 7px; text-align: center; }
    .ab-box b { display: block; font-size: 1.05rem; color: #fff; }
    .brody-honest-banner {
      background: #1b162d; border: 1.5px solid var(--purple); border-radius: 10px; padding: 10px 12px; font-size: 0.79rem;
    }
    .pre-box {
      background: #050a14; border: 1px solid var(--border); border-radius: 7px; padding: 8px;
      font-size: 0.73rem; color: #d6e4ff; white-space: pre-wrap; max-height: 220px; overflow-y: auto;
    }
  </style>
</head>
<body>
<div class="shell">
  <!-- TOPBAR -->
  <header class="topbar">
    <div class="top-row">
      <div class="brand" id="brandHome" title="Retour à la constellation des 34 Arbres">
        <span class="brand-dot"></span>
        <span>UWG V1.21 · Tree34</span>
      </div>
      <div class="tab-switch" role="tablist">
        <button class="tab-btn active" data-tab="global" id="tabBtnGlobal" role="tab">Vision globale</button>
        <button class="tab-btn" data-tab="stack" id="tabBtnStack" role="tab">Stack Obsidia</button>
      </div>
      <div class="hist-btns">
        <button class="btn" id="btnBack" title="Page précédente (historique navigateur)">◀ Précédent</button>
        <button class="btn" id="btnFwd" title="Page suivante (historique navigateur)">Suivant ▶</button>
      </div>
      <div class="search-wrap" id="globalSearchWrap">
        <input class="search-input" id="globalSearchInput" type="search" placeholder="Recherche exhaustive dans les 208 346 objets qualifiés (ex: oscillator, snell, anti-ouroboros)..." />
        <button class="btn primary" id="globalSearchBtn">Rechercher</button>
      </div>
      <span class="gov-pill" title="Patrimoine canonique protégé en lecture seule">FREEZE=HOLD · LECTURE SEULE · KX108</span>
    </div>

    <div class="nav-row" id="globalNavRow">
      <div class="breadcrumbs" id="breadcrumbs"></div>
      <div class="filter-bar">
        <select class="mini-select" id="natureFilter" title="Filtrer par nature sémantique">
          <option value="ALL">Nature : Connaissances &amp; Support</option>
          <option value="KNOWLEDGE">Connaissances uniquement</option>
          <option value="LAW_OR_EQUATION">Lois &amp; Équations</option>
          <option value="COMPLETE_NOTION">Notions complètes</option>
          <option value="PROPOSITION">Propositions</option>
          <option value="METHOD_OR_OPERATOR">Méthodes &amp; Opérateurs</option>
          <option value="PROOF_OR_EVIDENCE">Preuves / Évidences</option>
          <option value="MEMORY_OR_SOURCE">Mémoires &amp; Sources</option>
          <option value="LINGUISTIC_FRAGMENT">Fragments linguistiques</option>
          <option value="EXECUTION_TRACE">Traces techniques</option>
        </select>
        <select class="mini-select" id="tierFilter" title="Filtrer par statut de rattachement">
          <option value="ALL">Statut : Tous</option>
          <option value="ESTABLISHED_CANONICAL">Établi canonique</option>
          <option value="CONFIRMED_MULTI_EVIDENCE">Corroboré (multi-preuves)</option>
          <option value="CANDIDATE_SINGLE_SIGNAL">Candidat (signal unique)</option>
        </select>
        <label class="chk-label" title="Afficher les traces techniques et fragments (masqués par défaut)">
          <input type="checkbox" id="chkTechnical" /> Objets techniques
        </label>
        <button class="btn" id="btnCrossOnly" title="Afficher uniquement les liens inter-arbres">Ponts inter-arbres</button>
      </div>
    </div>
  </header>

  <!-- TAB 1: VISION GLOBALE -->
  <section class="tab-panel active" id="panelGlobal">
    <div class="body-grid">
      <!-- LEFT SIDEBAR: 34 TREES & 98 SUBDOMAINS -->
      <aside class="sidebar">
        <div class="sidebar-head">
          <div style="font-size:0.8rem;font-weight:800;color:#fff;" id="sidebarTitle">34 Arbres &amp; 98 Sous-domaines</div>
          <div class="coverage-mini" id="coverageSummary"></div>
          <input class="sidebar-filter" id="sidebarFilter" type="search" placeholder="Filtrer un arbre ou une discipline..." />
        </div>
        <div class="sidebar-scroll" id="treeSidebar"></div>
      </aside>

      <!-- CENTER: CYTOSCAPE MAP + PAGINATION -->
      <main class="center-col">
        <div class="map-stage">
          <div class="legend-bar">
            <span class="leg-item"><span class="dot" style="background:#38bdf8"></span>Arbre / Discipline</span>
            <span class="leg-item"><span class="dot" style="background:#60a5fa"></span>Connaissance</span>
            <span class="leg-item"><span class="dot" style="background:#34d399"></span>Loi / Équation</span>
            <span class="leg-item"><span class="dot" style="background:#fbbf24"></span>Preuve</span>
            <span class="leg-item"><span class="dot" style="background:#a78bfa"></span>Mémoire / Source</span>
            <span class="leg-item"><span class="dot" style="background:#64748b"></span>Fragment / Trace</span>
          </div>
          <div class="map-controls">
            <button class="btn" id="btnZoomIn" title="Zoomer">+</button>
            <button class="btn" id="btnZoomOut" title="Dézoomer">−</button>
            <button class="btn" id="btnFit" title="Recadrer la carte">Recadrer</button>
          </div>
          <div id="cy"></div>
          <div class="empty-overlay" id="emptyOverlay">
            <div class="empty-card">
              <h3 style="margin:0 0 8px;color:var(--amber);" id="emptyTitle">Aucun résultat</h3>
              <p class="muted" id="emptyDesc" style="margin:0 0 12px;"></p>
              <button class="btn primary" id="btnEmptyReset">Revenir aux 34 Arbres</button>
            </div>
          </div>
        </div>
        <div class="pager-bar" id="pagerBar">
          <span id="pagerInfo" class="muted">Constellation des 34 arbres canoniques (V1.20)</span>
          <div style="display:flex;gap:6px;align-items:center;">
            <button class="btn" id="btnPagePrev" disabled>◀ Page préc.</button>
            <button class="btn" id="btnPageNext" disabled>Page suiv. ▶</button>
          </div>
        </div>
      </main>

      <!-- RIGHT INSPECTOR -->
      <aside class="inspector">
        <div class="inspector-scroll" id="inspectorBody">
          <div class="card">
            <h3>Chargement de l'ossature Tree34 V1.20...</h3>
            <p class="muted">Lecture seule en cours sur les couches dérivées V1.18–V1.20.</p>
          </div>
        </div>
      </aside>
    </div>
  </section>

  <!-- TAB 2: STACK OBSIDIA -->
  <section class="tab-panel" id="panelStack">
    <div class="stack-wrap">
      <div class="stack-hero">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
          <div>
            <h2 style="margin:0;font-size:1.05rem;">Chaîne dynamique Stack Obsidia (V1.19 + V1.20 réels)</h2>
            <div class="muted">question → intention → Tree34 → connaissances qualifiées → relations &amp; conditions → adaptateurs P1 réels → résultat observé</div>
          </div>
          <span class="badge b-conf">Aucune simulation de Brody · Lecture seule</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <input class="search-input" id="stackQuestionInput" type="search" placeholder="Posez une question ouverte (FR ou EN) à la chaîne UWG × Obsidia..." />
          <button class="btn primary" id="stackRunBtn">Exécuter la chaîne</button>
        </div>
        <div id="stackPresets">
          <span class="muted" style="margin-right:4px;">Parcours de référence :</span>
          <button class="chip-btn" data-q="Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?">Oscillateur / RLC</button>
          <button class="chip-btn" data-q="Comment passer d'une structure grammaticale à une proposition logique vérifiable ?">Grammaire / Sens</button>
          <button class="chip-btn" data-q="Quelle est la distinction entre une hypothèse et une preuve ?">Hypothèse / Preuve</button>
          <button class="chip-btn" data-q="Pourquoi le ciel est-il bleu ?">Ciel bleu (lacune)</button>
          <button class="chip-btn" data-q="Comment l'atmosphère et les gaz à effet de serre influencent-ils le climat terrestre ?">Inédite : Climat / Effet de serre</button>
          <button class="chip-btn" data-q="Sous quelles conditions peut-on appliquer la réciprocité ou une transformation inverse ?">Inédite : Réciprocité</button>
        </div>
      </div>

      <div id="stackOutput">
        <div class="card">
          <h3>Prêt à exécuter la chaîne UWG V1.19 × Obsidia V1.20</h3>
          <p class="muted">Saisissez une question ou cliquez sur un parcours ci-dessus pour inspecter les objets qualifiés, les objets rejetés, les lacunes canoniques et l'ablation causale réelle sur <code>CAP-ORCH-01</code>, <code>CAP-CTX-01</code> (B6) et <code>CAP-COMP-01</code>.</p>
        </div>
      </div>
    </div>
  </section>
</div>

<script>
(function() {
  "use strict";

  const LAYER_COLORS = {
    TAXONOMY: "#38bdf8",
    KNOWLEDGE: "#60a5fa",
    LAW: "#34d399",
    PROOF: "#fbbf24",
    MEMORY_SOURCE: "#a78bfa",
    FRAGMENT: "#64748b",
    TRACE: "#475569"
  };

  const TIER_LABEL = {
    ESTABLISHED_CANONICAL: ["Établi canonique", "b-est"],
    CONFIRMED_MULTI_EVIDENCE: ["Corroboré (multi-preuves)", "b-conf"],
    CANDIDATE_SINGLE_SIGNAL: ["Candidat (signal unique)", "b-cand"],
    UNCLASSIFIED_UNCERTAIN: ["Non classé / Incertain", "b-gap"]
  };

  let rootCache = null;
  let allTaxById = {};
  let childrenByParent = {};
  let expandedSidebarIds = new Set();
  let cy = null;
  let viewportDebounce = null;
  let isRestoringHistory = false;
  let renderSeq = 0;

  // Shared single source of truth state persisted in window.history.state
  let appState = {
    tab: "global",
    tax_id: null,
    node_id: null,
    search_q: "",
    nature: "ALL",
    tier: "ALL",
    include_technical: false,
    cross_only: false,
    page: 1,
    stack_q: "",
    zoom: null,
    pan: null
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  async function apiJson(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error("HTTP " + r.status + " sur " + url);
    return await r.json();
  }

  function snapshotState() {
    const snap = Object.assign({}, appState);
    if (cy && appState.tab === "global") {
      snap.zoom = cy.zoom();
      snap.pan = Object.assign({}, cy.pan());
    }
    return snap;
  }

  function buildUrl(st) {
    const p = new URLSearchParams();
    p.set("tab", st.tab);
    if (st.tax_id) p.set("tax", st.tax_id);
    if (st.node_id) p.set("node", st.node_id);
    if (st.search_q) p.set("q", st.search_q);
    if (st.nature && st.nature !== "ALL") p.set("nature", st.nature);
    if (st.tier && st.tier !== "ALL") p.set("tier", st.tier);
    if (st.include_technical) p.set("tech", "1");
    if (st.cross_only) p.set("cross", "1");
    if (st.page > 1) p.set("page", String(st.page));
    if (st.stack_q) p.set("sq", st.stack_q);
    return "/?" + p.toString();
  }

  function pushNavState(patch, replaceOnly) {
    // Save current viewport into current history entry before moving forward
    if (!replaceOnly) {
      window.history.replaceState(snapshotState(), "", buildUrl(appState));
    }
    appState = Object.assign({}, appState, patch);
    if (!("zoom" in patch)) { appState.zoom = null; appState.pan = null; }
    const url = buildUrl(appState);
    if (replaceOnly) {
      window.history.replaceState(snapshotState(), "", url);
    } else {
      window.history.pushState(snapshotState(), "", url);
    }
  }

  function initCytoscape() {
    cy = cytoscape({
      container: document.getElementById("cy"),
      elements: [],
      wheelSensitivity: 0.25,
      style: [
        {
          selector: "node",
          style: {
            "label": "data(label)",
            "color": "#eef3ff",
            "font-size": "10px",
            "font-weight": "700",
            "text-valign": "bottom",
            "text-halign": "center",
            "text-margin-y": "5px",
            "text-wrap": "wrap",
            "text-max-width": "115px",
            "text-background-color": "#070b16",
            "text-background-opacity": 0.78,
            "text-background-padding": "2px",
            "background-color": "data(color)",
            "border-width": 2,
            "border-color": "#1e293b",
            "width": "data(size)",
            "height": "data(size)",
            "shape": "data(shape)"
          }
        },
        {
          selector: "node[selected_flag = 1]",
          style: { "border-color": "#ffffff", "border-width": 3.5 }
        },
        {
          selector: "edge",
          style: {
            "curve-style": "bezier",
            "line-color": "data(color)",
            "target-arrow-color": "data(color)",
            "target-arrow-shape": "triangle",
            "arrow-scale": 0.8,
            "width": "data(width)",
            "line-style": "data(lineStyle)",
            "opacity": 0.78,
            "label": "data(label)",
            "font-size": "8px",
            "color": "#93c5fd",
            "text-rotation": "autorotate",
            "text-background-color": "#070b16",
            "text-background-opacity": 0.7
          }
        }
      ]
    });

    cy.on("tap", "node", async function(evt) {
      const d = evt.target.data();
      if (d.nodeType === "taxonomy") {
        await navigateTo({ tab: "global", tax_id: d.tax_id, node_id: null, search_q: "", page: 1 });
      } else if (d.nodeType === "object") {
        await navigateTo({ tab: "global", node_id: d.obj_id });
      }
    });

    cy.on("pan zoom", function() {
      if (isRestoringHistory || appState.tab !== "global") return;
      clearTimeout(viewportDebounce);
      viewportDebounce = setTimeout(function() {
        window.history.replaceState(snapshotState(), "", buildUrl(appState));
      }, 220);
    });
  }

  function applyViewportIfSaved(savedZoom, savedPan) {
    if (savedZoom != null && savedPan && typeof savedPan.x === "number") {
      cy.zoom(savedZoom);
      cy.pan(savedPan);
    } else {
      cy.fit(undefined, 36);
    }
  }

  function syncControlsFromState() {
    document.getElementById("tabBtnGlobal").classList.toggle("active", appState.tab === "global");
    document.getElementById("tabBtnStack").classList.toggle("active", appState.tab === "stack");
    document.getElementById("panelGlobal").classList.toggle("active", appState.tab === "global");
    document.getElementById("panelStack").classList.toggle("active", appState.tab === "stack");
    document.getElementById("globalSearchWrap").style.display = appState.tab === "global" ? "flex" : "none";
    document.getElementById("globalNavRow").style.display = appState.tab === "global" ? "flex" : "none";

    document.getElementById("globalSearchInput").value = appState.search_q || "";
    document.getElementById("natureFilter").value = appState.nature || "ALL";
    document.getElementById("tierFilter").value = appState.tier || "ALL";
    document.getElementById("chkTechnical").checked = !!appState.include_technical;
    document.getElementById("btnCrossOnly").classList.toggle("cross-on", !!appState.cross_only);
    if (appState.stack_q) {
      document.getElementById("stackQuestionInput").value = appState.stack_q;
    }
  }

  function showEmptyOverlay(title, desc) {
    document.getElementById("emptyTitle").textContent = title;
    document.getElementById("emptyDesc").textContent = desc;
    document.getElementById("emptyOverlay").style.display = "flex";
  }

  function hideEmptyOverlay() {
    document.getElementById("emptyOverlay").style.display = "none";
  }

  function renderSidebar(filterText) {
    if (!rootCache) return;
    const f = (filterText || "").trim().toLowerCase();
    const cov = rootCache.honest_coverage || {};
    const tiers = cov.by_best_verification_tier || {};
    document.getElementById("sidebarTitle").textContent =
      "34 Arbres & " + (rootCache.total_taxonomy_nodes - 34) + " Sous-domaines (V1.20)";
    document.getElementById("coverageSummary").innerHTML =
      '<div class="cov-box"><span class="muted">Établis / Corroborés</span><b>' +
        ((tiers.ESTABLISHED_CANONICAL || 0) + (tiers.CONFIRMED_MULTI_EVIDENCE || 0)).toLocaleString("fr-FR") + '</b></div>' +
      '<div class="cov-box"><span class="muted">Candidats / Inconnus</span><b>' +
        (tiers.CANDIDATE_SINGLE_SIGNAL || 0).toLocaleString("fr-FR") + ' / ' +
        (cov.unclassified_uncertain_honest || 0).toLocaleString("fr-FR") + '</b></div>';

    // Group 34 roots by category
    const cats = {};
    for (const r of rootCache.roots) {
      const ck = (r.category_id || "Autre") + " — " + (r.category_name || "Arbres Tree34");
      if (!cats[ck]) cats[ck] = [];
      cats[ck].push(r);
    }

    function renderBranch(node, depth) {
      const kids = childrenByParent[node.tax_id] || [];
      const selfMatches = !f || (node.tax_id + " " + node.name_fr).toLowerCase().includes(f);
      const renderedKids = kids.map(k => renderBranch(k, depth + 1)).filter(Boolean);
      if (!selfMatches && renderedKids.length === 0) return "";

      const isActive = appState.tax_id === node.tax_id;
      const isOpen = expandedSidebarIds.has(node.tax_id) || !!f || (appState.tax_id && appState.tax_id.startsWith(node.tax_id + "."));
      let html = '<div class="tree-row">';
      html += '<div class="tree-item ' + (isActive ? 'active' : '') + '" data-tax="' + esc(node.tax_id) + '">';
      html += '<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">';
      if (kids.length > 0) {
        html += '<span class="sub-toggle" data-toggle="' + esc(node.tax_id) + '">' + (isOpen ? "▾" : "▸") + '</span>';
      }
      html += '<b>' + esc(node.tax_id) + '</b> ' + esc(node.name_fr) + '</span>';
      html += '<span class="cnt">' + (node.cumulative_objects || 0).toLocaleString("fr-FR") + '</span></div>';
      if (kids.length > 0) {
        html += '<div class="sub-list ' + (isOpen ? 'open' : '') + '">' + renderedKids.join("") + '</div>';
      }
      html += '</div>';
      return html;
    }

    let out = "";
    for (const [ck, roots] of Object.entries(cats)) {
      const inner = roots.map(r => renderBranch(r, 0)).filter(Boolean).join("");
      if (!inner) continue;
      out += '<details class="cat-folder" open><summary><span>' + esc(ck) + '</span><span class="cnt">' + roots.length + '</span></summary><div class="folder-body">' + inner + '</div></details>';
    }
    const container = document.getElementById("treeSidebar");
    container.innerHTML = out || '<p class="muted" style="padding:8px;">Aucun arbre ne correspond à ce filtre.</p>';

    container.querySelectorAll(".sub-toggle").forEach(el => {
      el.addEventListener("click", function(ev) {
        ev.stopPropagation();
        const tid = el.getAttribute("data-toggle");
        if (expandedSidebarIds.has(tid)) expandedSidebarIds.delete(tid);
        else expandedSidebarIds.add(tid);
        renderSidebar(document.getElementById("sidebarFilter").value);
      });
    });
    container.querySelectorAll(".tree-item").forEach(el => {
      el.addEventListener("click", async function() {
        const tid = el.getAttribute("data-tax");
        expandedSidebarIds.add(tid);
        await navigateTo({ tab: "global", tax_id: tid, node_id: null, search_q: "", page: 1 });
      });
    });
  }

  function renderBreadcrumbs(lineage, currentNode, objectDetail) {
    const bc = document.getElementById("breadcrumbs");
    const items = ['<span class="crumb ' + (!currentNode && !objectDetail && !appState.search_q ? 'current' : '') + '" data-crumb="root">34 Arbres (Racine)</span>'];
    if (appState.search_q) {
      items.push('<span class="crumb-sep">›</span><span class="crumb current">Recherche : ' + esc(appState.search_q) + '</span>');
    } else if (currentNode) {
      for (const anc of (lineage || [])) {
        items.push('<span class="crumb-sep">›</span><span class="crumb" data-crumb-tax="' + esc(anc.tax_id) + '">' + esc(anc.tax_id + " " + anc.name_fr) + '</span>');
      }
      items.push('<span class="crumb-sep">›</span><span class="crumb ' + (!objectDetail ? 'current' : '') + '" data-crumb-tax="' + esc(currentNode.tax_id) + '">' + esc(currentNode.tax_id + " " + currentNode.name_fr) + '</span>');
    }
    if (objectDetail) {
      items.push('<span class="crumb-sep">›</span><span class="crumb current">' + esc(objectDetail.display_title) + '</span>');
    }
    bc.innerHTML = items.join("");
    bc.querySelectorAll("[data-crumb='root']").forEach(el => {
      el.addEventListener("click", () => navigateTo({ tab: "global", tax_id: null, node_id: null, search_q: "", page: 1 }));
    });
    bc.querySelectorAll("[data-crumb-tax]").forEach(el => {
      el.addEventListener("click", () => navigateTo({ tab: "global", tax_id: el.getAttribute("data-crumb-tax"), node_id: null, search_q: "", page: 1 }));
    });
  }

  function updatePager(pag, labelText) {
    document.getElementById("pagerInfo").textContent = labelText;
    const prev = document.getElementById("btnPagePrev");
    const next = document.getElementById("btnPageNext");
    if (!pag) {
      prev.disabled = true; next.disabled = true;
      return;
    }
    prev.disabled = !pag.has_prev;
    next.disabled = !pag.has_next;
  }

  function nodeColorForObj(o) {
    if (o.semantic_nature === "LAW_OR_EQUATION") return LAYER_COLORS.LAW;
    return LAYER_COLORS[o.ui_layer] || LAYER_COLORS.KNOWLEDGE;
  }

  function renderRootGraph(savedZoom, savedPan) {
    hideEmptyOverlay();
    const elements = [];
    const roots = rootCache.roots || [];
    for (const r of roots) {
      const sz = Math.max(26, Math.min(54, 24 + Math.log10((r.cumulative_objects || 1) + 1) * 7));
      elements.push({
        data: {
          id: r.tax_id,
          tax_id: r.tax_id,
          nodeType: "taxonomy",
          label: r.tax_id + " " + r.name_fr.replace(/^Arbre (de l’|de la |du |des |d’)?/i, ""),
          color: LAYER_COLORS.TAXONOMY,
          size: sz,
          shape: "ellipse",
          selected_flag: 0
        }
      });
    }
    const seenEdges = new Set();
    for (const b of (rootCache.transversal_bridges || [])) {
      const s = "T" + String(b.source_tree).padStart(2, "0");
      const t = "T" + String(b.target_tree).padStart(2, "0");
      if (s === t) continue;
      const key = s + "->" + t + ":" + b.bridge_type;
      if (seenEdges.has(key)) continue;
      seenEdges.add(key);
      const isVer = b.verification_status === "VERIFIED_BY_CANONICAL_DATA";
      elements.push({
        data: {
          id: "br-" + b.bridge_id,
          source: s,
          target: t,
          label: b.bridge_type,
          color: isVer ? "#38bdf8" : "#64748b",
          width: isVer ? 2.2 : 1.1,
          lineStyle: isVer ? "solid" : "dashed"
        }
      });
    }
    cy.elements().remove();
    cy.add(elements);
    cy.layout({ name: "circle", padding: 36, animate: false }).run();
    applyViewportIfSaved(savedZoom, savedPan);

    renderBreadcrumbs([], null, null);
    updatePager(null, "34 arbres canoniques · " + (rootCache.total_taxonomy_nodes - 34) + " sous-domaines · " + (rootCache.transversal_bridges || []).filter(b => b.verification_status === "VERIFIED_BY_CANONICAL_DATA").length + " ponts transversaux vérifiés");

    // Inspector: honest root summary
    const cov = rootCache.honest_coverage || {};
    const tiers = cov.by_best_verification_tier || {};
    const sup = rootCache.support_links_summary || {};
    const brHtml = (rootCache.transversal_bridges || []).slice(0, 10).map(b =>
      '<div class="list-item" data-jump-tax="' + esc(b.source_tax_id) + '">' +
      '<b>' + esc(b.source_tax_id) + ' ↔ ' + esc(b.target_tax_id) + '</b> <span class="badge ' + (b.verification_status === "VERIFIED_BY_CANONICAL_DATA" ? "b-est" : "b-cand") + '">' + esc(b.bridge_type) + '</span>' +
      '<div class="muted">' + esc(b.justification) + ' (' + (b.canonical_backing_edges || 0) + ' arêtes canoniques)</div></div>'
    ).join("");

    document.getElementById("inspectorBody").innerHTML =
      '<div class="card"><h3>Ossature native Tree34 (V1.20)</h3>' +
      '<p class="muted">Les 34 arbres fondateurs structurent la navigation progressive vers les 98 sous-domaines, les connaissances qualifiées, leurs représentations mathématiques et leurs ponts inter-arbres.</p>' +
      '<div><span class="badge b-est">Établis : ' + (tiers.ESTABLISHED_CANONICAL || 0).toLocaleString("fr-FR") + '</span>' +
      '<span class="badge b-conf">Corroborés : ' + (tiers.CONFIRMED_MULTI_EVIDENCE || 0).toLocaleString("fr-FR") + '</span>' +
      '<span class="badge b-cand">Candidats : ' + (tiers.CANDIDATE_SINGLE_SIGNAL || 0).toLocaleString("fr-FR") + '</span>' +
      '<span class="badge b-gap">Non classés (incertains) : ' + (cov.unclassified_uncertain_honest || 0).toLocaleString("fr-FR") + '</span></div>' +
      '<p class="small muted" style="margin-top:8px;">Liens Support → Connaissances préservés : <b>' + (sup.total_support_to_knowledge_links || 0).toLocaleString("fr-FR") + '</b> (preuves, sources, mémoires, traces).</p></div>' +
      '<div class="card"><h4>Ponts transversaux inter-arbres vérifiés</h4>' + brHtml + '</div>';

    bindInspectorClicks();
  }

  async function renderDisciplineView(taxId, savedZoom, savedPan) {
    const qs = new URLSearchParams({
      tax_id: taxId,
      page: String(appState.page || 1),
      limit: "24",
      nature: appState.nature || "ALL",
      tier: appState.tier || "ALL",
      include_technical: appState.include_technical ? "1" : "0"
    });
    const data = await apiJson("/v1/obsidia/v120/tree34?" + qs.toString());
    if (data.status !== "OK") {
      showEmptyOverlay("Discipline introuvable", "Identifiant taxonomique absent : " + taxId);
      return;
    }
    hideEmptyOverlay();
    const node = data.node;
    const children = data.children || [];
    const objs = data.sample_qualified_objects || [];
    const bridges = data.transversal_bridges || [];

    const elements = [{
      data: {
        id: node.tax_id, tax_id: node.tax_id, nodeType: "taxonomy",
        label: node.tax_id + " " + node.name_fr, color: LAYER_COLORS.TAXONOMY, size: 48, shape: "round-rectangle", selected_flag: 1
      }
    }];

    if (!appState.cross_only) {
      for (const ch of children) {
        elements.push({
          data: {
            id: ch.tax_id, tax_id: ch.tax_id, nodeType: "taxonomy",
            label: ch.tax_id + " " + ch.name_fr, color: "#0ea5e9", size: 36, shape: "round-rectangle", selected_flag: 0
          }
        });
        elements.push({
          data: { id: "ch-" + ch.tax_id, source: node.tax_id, target: ch.tax_id, label: "sous-domaine", color: "#38bdf8", width: 2, lineStyle: "solid" }
        });
      }
      for (const o of objs) {
        elements.push({
          data: {
            id: "obj-" + o.id, obj_id: o.id, nodeType: "object",
            label: o.title.slice(0, 44), color: nodeColorForObj(o), size: o.formula ? 30 : 24,
            shape: o.ui_layer === "PROOF" ? "diamond" : (o.ui_layer === "MEMORY_SOURCE" ? "hexagon" : "ellipse"),
            selected_flag: appState.node_id === o.id ? 1 : 0
          }
        });
        elements.push({
          data: { id: "e-" + o.id, source: node.tax_id, target: "obj-" + o.id, label: o.nature_fr, color: nodeColorForObj(o), width: 1.4, lineStyle: o.verification_tier === "CANDIDATE_SINGLE_SIGNAL" ? "dashed" : "solid" }
        });
      }
    }

    // Add transversal bridges to other trees
    const addedTax = new Set(elements.map(e => e.data.id));
    for (const b of bridges.slice(0, 10)) {
      const otherTid = b.source_tax_id === node.tax_id || b.source_tree === node.tree_id ? b.target_tax_id : b.source_tax_id;
      const otherName = otherTid === b.target_tax_id ? b.target_name : b.source_name;
      if (!addedTax.has(otherTid)) {
        addedTax.add(otherTid);
        elements.push({
          data: {
            id: otherTid, tax_id: otherTid, nodeType: "taxonomy",
            label: "⇄ " + otherTid + " " + otherName, color: "#22d3ee", size: 34, shape: "round-rectangle", selected_flag: 0
          }
        });
      }
      elements.push({
        data: {
          id: "xbr-" + b.bridge_id, source: node.tax_id, target: otherTid, label: b.bridge_type,
          color: "#22d3ee", width: 2.4, lineStyle: b.verification_status === "VERIFIED_BY_CANONICAL_DATA" ? "solid" : "dashed"
        }
      });
    }

    cy.elements().remove();
    cy.add(elements);
    cy.layout({ name: "cose", padding: 36, animate: false, nodeRepulsion: 9000 }).run();
    applyViewportIfSaved(savedZoom, savedPan);

    renderBreadcrumbs(data.lineage, node, null);
    const pag = data.pagination;
    updatePager(pag, node.tax_id + " · Page " + pag.page + "/" + pag.total_pages + " · " + pag.total_matching.toLocaleString("fr-FR") + " objet(s) filtrés (techniques masqués par défaut)");

    if (!appState.node_id) {
      renderDisciplineInspector(data);
    }
  }

  function renderDisciplineInspector(data) {
    const n = data.node;
    const tb = data.tier_breakdown || {};
    const lc = data.layer_counts || {};
    const objs = data.sample_qualified_objects || [];
    const maths = data.mathematical_representations || [];

    const byLayer = { KNOWLEDGE: [], PROOF: [], MEMORY_SOURCE: [], OTHER: [] };
    for (const o of objs) {
      if (o.ui_layer === "KNOWLEDGE") byLayer.KNOWLEDGE.push(o);
      else if (o.ui_layer === "PROOF") byLayer.PROOF.push(o);
      else if (o.ui_layer === "MEMORY_SOURCE") byLayer.MEMORY_SOURCE.push(o);
      else byLayer.OTHER.push(o);
    }

    function objCard(o) {
      const tl = TIER_LABEL[o.verification_tier] || [o.verification_tier, "b-cand"];
      const natCls = o.semantic_nature === "LAW_OR_EQUATION" ? "b-law" : (o.ui_layer === "PROOF" ? "b-proof" : (o.ui_layer === "MEMORY_SOURCE" ? "b-mem" : "b-know"));
      return '<div class="list-item" data-open-obj="' + esc(o.id) + '">' +
        '<div style="font-weight:700;color:#fff;">' + esc(o.title) + '</div>' +
        '<div><span class="badge ' + natCls + '">' + esc(o.nature_fr) + '</span>' +
        '<span class="badge ' + tl[1] + '">' + esc(tl[0]) + '</span>' +
        (o.support_counts && (o.support_counts.proofs + o.support_counts.memories + o.support_counts.sources) > 0
          ? '<span class="badge b-trace">Support: ' + (o.support_counts.proofs + o.support_counts.sources + o.support_counts.memories) + '</span>' : '') + '</div>' +
        (o.formula ? '<div class="math-box" style="margin-top:4px;padding:4px 6px;">' + esc(o.formula) + '</div>' : '') +
        '</div>';
    }

    let html = '<div class="card">' +
      '<h3>' + esc(n.tax_id + " — " + n.name_fr) + '</h3>' +
      '<div><span class="badge ' + (n.origin_status === "HISTORICAL_CANONICAL" ? "b-est" : "b-conf") + '">' + esc(n.origin_status) + '</span>' +
      '<span class="badge b-trace">Profondeur ' + n.depth + ' · ' + esc(n.layer) + '</span></div>' +
      '<p class="small muted" style="margin:6px 0;">' + esc(n.definition_fr || "Discipline issue de Tree34.") + '</p>' +
      '<div><span class="badge b-est">Établis: ' + (tb.ESTABLISHED_CANONICAL || 0) + '</span>' +
      '<span class="badge b-conf">Corroborés: ' + (tb.CONFIRMED_MULTI_EVIDENCE || 0) + '</span>' +
      '<span class="badge b-cand">Candidats: ' + (tb.CANDIDATE_SINGLE_SIGNAL || 0) + '</span></div>' +
      '<div class="small muted" style="margin-top:5px;">Séparation : Connaissances (' + (lc.KNOWLEDGE || 0) + ') · Preuves (' + (lc.PROOF || 0) + ') · Mémoires/Sources (' + (lc.MEMORY_SOURCE || 0) + ') · Traces/Fragments (' + ((lc.TRACE || 0) + (lc.FRAGMENT || 0)) + ')</div></div>';

    if ((data.children || []).length > 0) {
      html += '<div class="card"><h4>Sous-domaines &amp; Disciplines (' + data.children.length + ')</h4>' +
        data.children.map(c => '<button class="chip-btn" data-jump-tax="' + esc(c.tax_id) + '">' + esc(c.tax_id + " " + c.name_fr) + ' (' + (c.cumulative_objects || 0) + ')</button>').join("") + '</div>';
    }
    if (maths.length > 0) {
      html += '<div class="card"><h4>Représentations mathématiques (' + maths.length + ')</h4>' +
        maths.map(m => '<div class="list-item" data-open-obj="' + esc(m.node_id) + '"><b>' + esc(m.title) + '</b><div class="math-box" style="margin-top:4px;">' + esc(m.formula) + '</div></div>').join("") + '</div>';
    }
    if (byLayer.KNOWLEDGE.length > 0) {
      html += '<div class="card"><h4>Connaissances (page ' + data.pagination.page + ')</h4>' + byLayer.KNOWLEDGE.map(objCard).join("") + '</div>';
    }
    if (byLayer.PROOF.length > 0) {
      html += '<div class="card"><h4>Preuves &amp; Évidences</h4>' + byLayer.PROOF.map(objCard).join("") + '</div>';
    }
    if (byLayer.MEMORY_SOURCE.length > 0) {
      html += '<div class="card"><h4>Mémoires &amp; Sources</h4>' + byLayer.MEMORY_SOURCE.map(objCard).join("") + '</div>';
    }
    if (byLayer.OTHER.length > 0) {
      html += '<div class="card"><h4>Fragments &amp; Traces (affichés sur demande)</h4>' + byLayer.OTHER.map(objCard).join("") + '</div>';
    }
    if (objs.length === 0) {
      html += '<div class="card"><h4>Aucun objet pour ce filtre</h4><p class="muted">Essayez d\'élargir le filtre Nature/Statut ou d\'activer "Objets techniques".</p></div>';
    }
    if ((data.transversal_bridges || []).length > 0) {
      html += '<div class="card"><h4>Ponts vers d\'autres arbres</h4>' +
        data.transversal_bridges.slice(0, 6).map(b =>
          '<div class="list-item" data-jump-tax="' + esc(b.target_tax_id === n.tax_id ? b.source_tax_id : b.target_tax_id) + '">' +
          '<b>' + esc(b.source_tax_id) + ' ↔ ' + esc(b.target_tax_id) + '</b> · <span class="badge b-conf">' + esc(b.bridge_type) + '</span>' +
          '<div class="muted">' + esc(b.justification) + '</div></div>'
        ).join("") + '</div>';
    }
    document.getElementById("inspectorBody").innerHTML = html;
    bindInspectorClicks();
  }

  async function renderObjectInspectorAndGraph(nodeId, savedZoom, savedPan) {
    const det = await apiJson("/v1/obsidia/v120/object?node_id=" + encodeURIComponent(nodeId));
    if (det.status !== "OK") {
      showEmptyOverlay("Objet introuvable", "Identifiant absent de la base canonique : " + nodeId);
      return;
    }
    hideEmptyOverlay();

    // Update map with focused object + typed relations (filtered by cross_only if active)
    const rels = (det.relations || []).filter(r => !appState.cross_only || r.is_cross_tree);
    const elements = [{
      data: {
        id: "obj-" + det.id, obj_id: det.id, nodeType: "object",
        label: det.display_title.slice(0, 50), color: nodeColorForObj(det), size: 42, shape: "ellipse", selected_flag: 1
      }
    }];
    const seen = new Set(["obj-" + det.id]);
    for (const r of rels.slice(0, 18)) {
      const nid = "obj-" + r.neighbor_id;
      if (!seen.has(nid)) {
        seen.add(nid);
        elements.push({
          data: {
            id: nid, obj_id: r.neighbor_id, nodeType: "object",
            label: (r.is_cross_tree ? "⇄ " : "") + r.neighbor_title.slice(0, 40),
            color: r.neighbor_nature === "LAW_OR_EQUATION" ? LAYER_COLORS.LAW : (LAYER_COLORS[r.neighbor_ui_layer] || LAYER_COLORS.KNOWLEDGE),
            size: r.is_cross_tree ? 30 : 24,
            shape: r.neighbor_ui_layer === "PROOF" ? "diamond" : "ellipse",
            selected_flag: 0
          }
        });
      }
      elements.push({
        data: {
          id: "re-" + r.edge_id,
          source: r.direction === "OUTGOING" ? "obj-" + det.id : nid,
          target: r.direction === "OUTGOING" ? nid : "obj-" + det.id,
          label: r.predicate,
          color: r.is_cross_tree ? "#22d3ee" : "#64748b",
          width: r.is_cross_tree ? 2.5 : 1.3,
          lineStyle: "solid"
        }
      });
    }
    cy.elements().remove();
    cy.add(elements);
    cy.layout({ name: "cose", padding: 40, animate: false, nodeRepulsion: 10000 }).run();
    applyViewportIfSaved(savedZoom, savedPan);

    const primaryTax = (det.taxonomy_attachments || [])[0];
    const taxNode = primaryTax ? allTaxById[primaryTax.tax_id] : (appState.tax_id ? allTaxById[appState.tax_id] : null);
    renderBreadcrumbs([], taxNode, det);
    updatePager(null, "Fiche objet · " + det.relations.length + " relation(s) canonique(s)" + (appState.cross_only ? " (filtre inter-arbres actif)" : ""));

    const taxChips = (det.taxonomy_attachments || []).length > 0
      ? det.taxonomy_attachments.map(t => {
          const tl = TIER_LABEL[t.verification_tier] || [t.verification_tier, "b-cand"];
          return '<button class="chip-btn" data-jump-tax="' + esc(t.tax_id) + '">' + esc(t.tax_id + " " + t.name_fr) + ' · ' + esc(tl[0]) + '</button>';
        }).join("")
      : '<span class="badge b-gap">Non classé / Incertain (zéro rattachement forcé)</span>';

    const mathHtml = det.mathematical_representation
      ? '<div class="card"><h4>Représentation mathématique</h4><div class="math-box">' + esc(det.mathematical_representation.formula) + '</div>' +
        (det.mathematical_representation.params ? '<div class="small muted" style="margin-top:5px;">Paramètres : <code>' + esc(JSON.stringify(det.mathematical_representation.params)) + '</code></div>' : '') + '</div>'
      : '';

    const condHtml = det.conditions.declared_in_canonical
      ? '<ul style="margin:4px 0 0 16px;padding:0;font-size:0.75rem;">' + det.conditions.items.map(c => '<li>' + esc(c) + '</li>').join("") + '</ul>'
      : '<span class="muted">Aucune condition explicitement déclarée dans la base canonique.</span>';

    const relHtml = rels.length > 0
      ? rels.map(r =>
          '<div class="list-item" data-open-obj="' + esc(r.neighbor_id) + '">' +
          '<div><b>' + esc(r.neighbor_title) + '</b> ' + (r.is_cross_tree ? '<span class="badge b-est">Inter-arbres ' + esc(r.neighbor_trees.join(", ")) + '</span>' : '') + '</div>' +
          '<div class="muted">' + (r.direction === "OUTGOING" ? "→" : "←") + ' <code>' + esc(r.predicate) + '</code> · ' + esc(r.neighbor_nature_fr) + '</div></div>'
        ).join("")
      : '<span class="muted">Aucune relation ' + (appState.cross_only ? 'inter-arbres ' : '') + 'trouvée.</span>';

    const sup = det.documenting_support || { proofs: [], sources: [], memories: [], traces: [] };
    function supSec(label, arr, bCls) {
      if (!arr || arr.length === 0) return "";
      return '<div style="margin-top:6px;"><span class="badge ' + bCls + '">' + label + ' (' + arr.length + ')</span>' +
        arr.map(s => '<div class="list-item" data-open-obj="' + esc(s.id) + '"><b>' + esc(s.title) + '</b><div class="muted">' + esc(s.kind + " · " + s.link_origin) + '</div></div>').join("") + '</div>';
    }
    const supContent = supSec("Preuves", sup.proofs, "b-proof") + supSec("Sources", sup.sources, "b-mem") + supSec("Mémoires", sup.memories, "b-mem") + supSec("Traces", sup.traces, "b-trace");

    document.getElementById("inspectorBody").innerHTML =
      '<div class="card">' +
      '<h3>' + esc(det.display_title) + '</h3>' +
      (det.is_title_gap ? '<div class="badge b-gap" style="margin-bottom:6px;">Lacune d\'intitulé : aucun titre complet dans la source canonique (aucun sens inventé)</div>' : '') +
      '<div><span class="badge ' + (det.semantic_nature === "LAW_OR_EQUATION" ? "b-law" : "b-know") + '">' + esc(det.nature_fr) + '</span>' +
      '<span class="badge b-trace">' + esc(det.kind) + '</span>' +
      (det.domain ? '<span class="badge b-conf">' + esc(det.domain) + '</span>' : '') + '</div>' +
      '<p class="small" style="margin:8px 0 6px;">' + esc(det.definition_or_excerpt || "Aucune définition textuelle supplémentaire.") + '</p>' +
      '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;">' +
      '<button class="btn primary" id="btnSendToStack">Interroger dans Stack Obsidia</button>' +
      '</div></div>' +
      mathHtml +
      '<div class="card"><h4>Conditions de validité</h4>' + condHtml + '</div>' +
      '<div class="card"><h4>Rattachements Tree34</h4>' + taxChips + '</div>' +
      '<div class="card"><h4>Relations canoniques (' + rels.length + ')</h4>' + relHtml + '</div>' +
      '<div class="card"><h4>Preuves, Sources, Mémoires &amp; Traces documentant cet objet</h4>' + (supContent || '<span class="muted">Aucun lien support direct enregistré pour cet objet.</span>') + '</div>' +
      '<div class="card"><h4>Provenance canonique</h4><div class="pre-box">' + esc(JSON.stringify(det.provenance, null, 2)) + '</div></div>';

    const sendBtn = document.getElementById("btnSendToStack");
    if (sendBtn) {
      sendBtn.addEventListener("click", () => {
        const q = det.is_title_gap ? det.domain || det.kind : det.display_title;
        navigateTo({ tab: "stack", stack_q: q });
      });
    }
    bindInspectorClicks();
  }

  async function renderSearchView(queryText, savedZoom, savedPan) {
    const qs = new URLSearchParams({
      q: queryText,
      page: String(appState.page || 1),
      page_size: "20",
      nature: appState.nature || "ALL",
      include_technical: appState.include_technical ? "1" : "0"
    });
    const data = await apiJson("/v1/obsidia/v120/search-objects?" + qs.toString());
    renderBreadcrumbs([], null, null);
    if (data.status === "NO_RESULTS" || !data.items || data.items.length === 0) {
      cy.elements().remove();
      showEmptyOverlay("Aucun résultat dans le patrimoine qualifié", "La requête « " + queryText + " » ne correspond à aucun objet (aucune notion par défaut n'a été ouverte).");
      updatePager(null, "0 résultat pour « " + queryText + " »");
      document.getElementById("inspectorBody").innerHTML =
        '<div class="card"><h3>Aucun résultat</h3><p class="muted">Aucun objet canonique qualifié ne correspond à « ' + esc(queryText) + ' ». Essayez d\'activer "Objets techniques" ou de reformuler.</p></div>';
      return;
    }
    hideEmptyOverlay();
    const elements = [{
      data: { id: "search-root", nodeType: "none", label: "Recherche: " + queryText, color: "#38bdf8", size: 38, shape: "round-rectangle", selected_flag: 1 }
    }];
    for (const o of data.items) {
      elements.push({
        data: {
          id: "obj-" + o.id, obj_id: o.id, nodeType: "object",
          label: o.title.slice(0, 44), color: nodeColorForObj(o), size: o.formula ? 30 : 24,
          shape: o.ui_layer === "PROOF" ? "diamond" : "ellipse", selected_flag: 0
        }
      });
      elements.push({
        data: { id: "se-" + o.id, source: "search-root", target: "obj-" + o.id, label: o.primary_tax_id || o.nature_fr, color: nodeColorForObj(o), width: 1.5, lineStyle: "solid" }
      });
    }
    cy.elements().remove();
    cy.add(elements);
    cy.layout({ name: "cose", padding: 36, animate: false }).run();
    applyViewportIfSaved(savedZoom, savedPan);

    const pag = data.pagination;
    updatePager(pag, "Recherche « " + queryText + " » · Page " + pag.page + "/" + pag.total_pages + " · " + pag.total_matching + " objet(s)");
    document.getElementById("inspectorBody").innerHTML =
      '<div class="card"><h3>Résultats pour « ' + esc(queryText) + ' » (' + pag.total_matching + ')</h3>' +
      data.items.map(o =>
        '<div class="list-item" data-open-obj="' + esc(o.id) + '">' +
        '<b>' + esc(o.title) + '</b><div><span class="badge b-know">' + esc(o.nature_fr) + '</span>' +
        (o.primary_tax_id ? '<span class="badge b-conf">' + esc(o.primary_tax_id) + '</span>' : '<span class="badge b-gap">Non classé</span>') + '</div>' +
        (o.formula ? '<div class="math-box" style="margin-top:4px;padding:4px;">' + esc(o.formula) + '</div>' : '') + '</div>'
      ).join("") + '</div>';
    bindInspectorClicks();
  }

  function bindInspectorClicks() {
    const body = document.getElementById("inspectorBody");
    body.querySelectorAll("[data-jump-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-jump-tax");
        expandedSidebarIds.add(tid);
        navigateTo({ tab: "global", tax_id: tid, node_id: null, search_q: "", page: 1 });
      });
    });
    body.querySelectorAll("[data-open-obj]").forEach(el => {
      el.addEventListener("click", () => {
        navigateTo({ tab: "global", node_id: el.getAttribute("data-open-obj") });
      });
    });
  }

  /* TAB 2: STACK OBSIDIA LIVE CHAIN */
  async function runStackChain(question) {
    const q = (question || "").trim();
    const out = document.getElementById("stackOutput");
    if (!q) return;
    out.innerHTML = '<div class="card"><h3>Exécution de la chaîne UWG V1.19 × Obsidia V1.20...</h3><p class="muted">Interrogation en lecture seule de <code>/v1/semantic/v119/search</code>, <code>/v1/obsidia/v120/context-packet</code> et <code>/v1/obsidia/v120/verify-influence</code>.</p></div>';

    const enc = encodeURIComponent(q);
    const [v19, ctxPack, infl] = await Promise.all([
      apiJson("/v1/semantic/v119/search?q=" + enc + "&limit_qualified=6&limit_rejected=8"),
      apiJson("/v1/obsidia/v120/context-packet?q=" + enc),
      apiJson("/v1/obsidia/v120/verify-influence?q=" + enc)
    ]);

    const intent = (v19.pipeline && v19.pipeline["1_intention"]) || {};
    const taxScope = (v19.pipeline && v19.pipeline["3_taxonomy_scope"]) || {};
    const discChips = (taxScope.matched_disciplines || []).map(d =>
      '<button class="chip-btn" data-stack-tax="' + esc(d.tax_id) + '">' + esc(d.tax_id + " " + d.name_fr) + '</button>'
    ).join("") || '<span class="muted">Aucune discipline spécifique détectée.</span>';

    const qualCards = (v19.qualified_for_premise || []).map(u =>
      '<div class="list-item" data-stack-obj="' + esc(u.id) + '">' +
      '<div style="font-weight:700;color:#fff;">' + esc(u.reconstructed_title) + '</div>' +
      '<div><span class="badge ' + (u.semantic_nature === "LAW_OR_EQUATION" ? "b-law" : "b-know") + '">' + esc(u.semantic_nature) + '</span>' +
      '<span class="badge b-conf">QUALIFIED_FOR_PREMISE</span>' +
      '<span class="badge b-trace">Score ' + u.relevance_score + '</span></div>' +
      (u.formula ? '<div class="math-box" style="margin-top:4px;padding:4px 6px;">' + esc(u.formula) + '</div>' : '') +
      '<div class="small muted" style="margin-top:4px;">Conditions : ' + (u.conditions && u.conditions.declared_in_canonical ? esc(u.conditions.items.slice(0, 2).join(" ; ")) : 'Aucune déclarée dans la base canonique') + '</div>' +
      '<div class="small" style="color:var(--accent);margin-top:3px;">Cliquer pour ouvrir dans Vision globale →</div></div>'
    ).join("") || '<p class="muted">Aucune prémisse qualifiée (abstention honnête).</p>';

    const rejCards = (v19.rejected_as_irrelevant || []).map(r =>
      '<div class="list-item" data-stack-obj="' + esc(r.id) + '">' +
      '<b>' + esc(r.reconstructed_title) + '</b> <span class="badge b-gap">' + esc(r.rejection_code) + '</span>' +
      '<div class="muted">' + esc(r.rejection_reason_fr) + '</div></div>'
    ).join("") || '<p class="muted">Aucun objet rejeté affiché.</p>';

    const pathsHtml = (v19.pertinent_relations_and_chains || []).map(p => {
      if (p.steps) {
        return '<div class="list-item">' + p.steps.map(s => '<button class="chip-btn" data-stack-obj="' + esc(s.id) + '">' + esc(s.stage + ": " + s.title.slice(0, 38)) + '</button>').join(" → ") + '</div>';
      }
      return '<div class="list-item"><button class="chip-btn" data-stack-obj="' + esc(p.source_id) + '">' + esc(p.source_title) + '</button> —<code>' + esc(p.predicate) + '</code>→ <button class="chip-btn" data-stack-obj="' + esc(p.target_id) + '">' + esc(p.target_title) + '</button></div>';
    }).join("") || '<p class="muted">Aucun parcours direct multi-prémisses pour cette requête.</p>';

    const gapsHtml = (v19.missing_gaps || []).length > 0
      ? v19.missing_gaps.map(g =>
          '<div class="list-item" style="border-color:var(--red);"><b>' + esc(g.concept_id) + '</b> <span class="badge b-gap">' + esc(g.gap_status) + '</span>' +
          '<div class="small" style="margin-top:4px;">' + esc(g.gap_label_fr) + '</div>' +
          (g.probed_terms_fts_counts ? '<div class="muted">Sondes FTS5 canoniques : <code>' + esc(JSON.stringify(g.probed_terms_fts_counts)) + '</code></div>' : '') + '</div>'
        ).join("")
      : '<span class="badge b-est">Aucune lacune canonique bloquante détectée</span>';

    const sep = infl.three_stage_separation || {};
    const ab = infl.consumer_influence_verification || {};
    const diff = ab.causal_ablation_diff || {};
    const locks = (infl.lock_diagnosis && infl.lock_diagnosis.locks) || [];
    const mathReps = (ctxPack.obsidia_contracts && ctxPack.obsidia_contracts.mathematical_representations) || [];

    out.innerHTML =
      '<div class="brody-honest-banner">' +
      '<b>Séparation stricte P1 vs Moteur conversationnel Brody :</b> ' +
      'Transmission &amp; influence causale dans les adaptateurs P1 existants (<code>CAP-ORCH-01</code>, <code>CAP-CTX-01</code>/B6, <code>CAP-COMP-01</code>) : ' +
      '<span class="badge ' + (ab.real_consumer_utilization_proven ? 'b-est' : 'b-cand') + '">' + (ab.real_consumer_utilization_proven ? 'PROUVÉE EN DIRECT (ablation A/B)' : 'P1 NON MONTÉ') + '</span> · ' +
      'Moteur conversationnel Brody (<code>MEGA11</code>) : <span class="badge b-mem">EN ATTENTE DU RACCORDEMENT MEGA11 (USED_IN_REASONING = 0 · aucune simulation par UWG)</span>' +
      '</div>' +

      '<div class="stack-chain">' +
      // Step 1 & 2: Intention & Tree34
      '<div class="step-card"><div class="step-num">1 · Intention &amp; 2 · Arbres Tree34</div>' +
      '<div><span class="badge b-conf">' + esc(intent.intention || "GENERAL_INQUIRY") + '</span>' +
      (ab.cap_orch_01 ? '<span class="badge b-est">CAP-ORCH-01 : ' + esc(ab.cap_orch_01.intent_category) + '</span>' : '') + '</div>' +
      '<div class="muted">' + esc(intent.description_fr || "") + '</div>' +
      '<h4 style="margin:6px 0 2px;font-size:0.75rem;color:var(--accent);">Disciplines Tree34 mobilisées (cliquables → Vision globale)</h4>' +
      '<div>' + discChips + '</div></div>' +

      // Step 3: Qualified premises + toggleable rejected
      '<div class="step-card"><div class="step-num">3 · Sélection sémantique (QUALIFIED_FOR_PREMISE)</div>' +
      '<div class="ablation-grid">' +
      '<div class="ab-box"><span class="muted">Consultés</span><b>' + (sep["1_CONSULTATION_retrieved_count"] || 0) + '</b></div>' +
      '<div class="ab-box"><span class="muted">Qualifiés</span><b style="color:var(--green)">' + (sep["2_SELECTION_qualified_for_premise_count"] || 0) + '</b></div>' +
      '<div class="ab-box"><span class="muted">Rejetés</span><b style="color:var(--amber)">' + (sep["2_SELECTION_rejected_as_irrelevant_count"] || 0) + '</b></div></div>' +
      '<div>' + qualCards + '</div>' +
      '<button class="btn" id="btnToggleRejected">Afficher les objets rejetés (' + (v19.rejected_as_irrelevant || []).length + ')</button>' +
      '<div id="rejectedBox" style="display:none;margin-top:6px;">' + rejCards + '</div></div>' +

      // Step 4: Relations, Chains, Math & Gaps
      '<div class="step-card"><div class="step-num">4 · Relations, Parcours réels, Formules &amp; Lacunes</div>' +
      '<div>' + pathsHtml + '</div>' +
      (mathReps.length > 0 ? '<h4 style="margin:4px 0 2px;font-size:0.75rem;color:var(--green);">Représentations mathématiques transmises</h4>' + mathReps.map(m => '<div class="math-box" style="margin-bottom:4px;">' + esc(m.title + " → " + m.formula) + '</div>').join("") : '') +
      '<h4 style="margin:6px 0 2px;font-size:0.75rem;color:var(--amber);">Lacunes &amp; Diagnostic de verrou (' + esc(infl.lock_diagnosis ? infl.lock_diagnosis.primary_lock_owner : "") + ')</h4>' +
      gapsHtml +
      locks.map(l => '<div class="small muted" style="margin-top:4px;">• <b>' + esc(l.lock_owner) + '</b> (<code>' + esc(l.lock_code) + '</code>) : ' + esc(l.detail_fr) + '</div>').join("") + '</div>' +

      // Step 5 & 6: P1 transmission & observed result
      '<div class="step-card"><div class="step-num">5 · Transmission P1 &amp; 6 · Résultat observé (Ablation A/B)</div>' +
      '<div class="ablation-grid">' +
      '<div class="ab-box"><span class="muted">États B6 Δ</span><b style="color:var(--accent)">+' + (diff.packet_state_delta || 0) + '</b></div>' +
      '<div class="ab-box"><span class="muted">Inconnues B6 Δ</span><b style="color:var(--amber)">+' + (diff.packet_unknowns_delta || 0) + '</b></div>' +
      '<div class="ab-box"><span class="muted">Unités influentes</span><b style="color:var(--green)">' + (diff.influenced_unit_ids_count || 0) + '</b></div></div>' +
      '<div class="small muted">Paquet B6 : <code>' + esc(ab.cap_ctx_01_packet_id || "N/A") + '</code> · Relations persistées Brody prêtes : <b>' + ((ctxPack.obsidia_contracts && ctxPack.obsidia_contracts.brody_persisted_relations_payload) ? ctxPack.obsidia_contracts.brody_persisted_relations_payload.length : 0) + '</b></div>' +
      '<h4 style="margin:4px 0 2px;font-size:0.75rem;color:var(--accent);">Sortie réelle observée dans CAP-COMP-01</h4>' +
      '<div class="pre-box">' + esc(((ab.consumer_rendered_sources_preview || []).concat(ab.consumer_rendered_qualification_preview || [])).join("\n") || "Aucune source rendue (abstention / P1 non monté).") + '</div></div>' +
      '</div>';

    const rejBtn = document.getElementById("btnToggleRejected");
    if (rejBtn) {
      rejBtn.addEventListener("click", () => {
        const box = document.getElementById("rejectedBox");
        const showing = box.style.display !== "none";
        box.style.display = showing ? "none" : "block";
        rejBtn.textContent = (showing ? "Afficher" : "Masquer") + " les objets rejetés (" + (v19.rejected_as_irrelevant || []).length + ")";
      });
    }
    out.querySelectorAll("[data-stack-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-stack-tax");
        expandedSidebarIds.add(tid);
        navigateTo({ tab: "global", tax_id: tid, node_id: null, search_q: "", page: 1 });
      });
    });
    out.querySelectorAll("[data-stack-obj]").forEach(el => {
      el.addEventListener("click", () => {
        navigateTo({ tab: "global", node_id: el.getAttribute("data-stack-obj") });
      });
    });
  }

  async function renderCurrentState(savedZoom, savedPan) {
    syncControlsFromState();
    renderSidebar(document.getElementById("sidebarFilter").value);

    if (appState.tab === "stack") {
      if (appState.stack_q) {
        await runStackChain(appState.stack_q);
      }
      return;
    }

    // Tab 1: Vision globale
    if (appState.node_id) {
      await renderObjectInspectorAndGraph(appState.node_id, savedZoom, savedPan);
    } else if (appState.search_q) {
      await renderSearchView(appState.search_q, savedZoom, savedPan);
    } else if (appState.tax_id) {
      await renderDisciplineView(appState.tax_id, savedZoom, savedPan);
    } else {
      renderRootGraph(savedZoom, savedPan);
    }
  }

  async function navigateTo(patch, replaceOnly) {
    isRestoringHistory = false;
    renderSeq += 1;
    const mySeq = renderSeq;
    pushNavState(patch, !!replaceOnly);
    try {
      await renderCurrentState(null, null, mySeq);
    } catch (err) {
      window.__lastUiError = String(err && err.stack ? err.stack : err);
      console.error("UWG UI error:", err);
      document.getElementById("inspectorBody").innerHTML = '<div class="card"><h3>Erreur UI</h3><pre class="pre-box">' + esc(window.__lastUiError) + '</pre></div>';
    }
  }

  function parseInitialUrl() {
    const p = new URLSearchParams(window.location.search);
    return {
      tab: p.get("tab") === "stack" ? "stack" : "global",
      tax_id: p.get("tax") || null,
      node_id: p.get("node") || null,
      search_q: p.get("q") || "",
      nature: p.get("nature") || "ALL",
      tier: p.get("tier") || "ALL",
      include_technical: p.get("tech") === "1",
      cross_only: p.get("cross") === "1",
      page: Math.max(1, parseInt(p.get("page") || "1", 10) || 1),
      stack_q: p.get("sq") || "",
      zoom: null,
      pan: null
    };
  }

  async function boot() {
    initCytoscape();
    rootCache = await apiJson("/v1/obsidia/v120/tree34");
    allTaxById = {};
    childrenByParent = {};
    for (const n of (rootCache.all_nodes || [])) {
      allTaxById[n.tax_id] = n;
      if (n.parent_id) {
        if (!childrenByParent[n.parent_id]) childrenByParent[n.parent_id] = [];
        childrenByParent[n.parent_id].push(n);
      }
    }

    // Bind UI controls
    document.getElementById("brandHome").addEventListener("click", () => navigateTo({ tab: "global", tax_id: null, node_id: null, search_q: "", page: 1 }));
    document.getElementById("tabBtnGlobal").addEventListener("click", () => navigateTo({ tab: "global" }));
    document.getElementById("tabBtnStack").addEventListener("click", () => navigateTo({ tab: "stack" }));
    document.getElementById("btnBack").addEventListener("click", () => window.history.back());
    document.getElementById("btnFwd").addEventListener("click", () => window.history.forward());

    document.getElementById("globalSearchBtn").addEventListener("click", () => {
      const q = document.getElementById("globalSearchInput").value.trim();
      navigateTo({ tab: "global", search_q: q, tax_id: q ? null : appState.tax_id, node_id: null, page: 1 });
    });
    document.getElementById("globalSearchInput").addEventListener("keydown", e => {
      if (e.key === "Enter") document.getElementById("globalSearchBtn").click();
    });
    document.getElementById("sidebarFilter").addEventListener("input", e => renderSidebar(e.target.value));
    document.getElementById("natureFilter").addEventListener("change", e => navigateTo({ nature: e.target.value, page: 1 }));
    document.getElementById("tierFilter").addEventListener("change", e => navigateTo({ tier: e.target.value, page: 1 }));
    document.getElementById("chkTechnical").addEventListener("change", e => navigateTo({ include_technical: e.target.checked, page: 1 }));
    document.getElementById("btnCrossOnly").addEventListener("click", () => navigateTo({ cross_only: !appState.cross_only }));
    document.getElementById("btnPagePrev").addEventListener("click", () => navigateTo({ page: Math.max(1, (appState.page || 1) - 1) }));
    document.getElementById("btnPageNext").addEventListener("click", () => navigateTo({ page: (appState.page || 1) + 1 }));
    document.getElementById("btnEmptyReset").addEventListener("click", () => navigateTo({ tab: "global", tax_id: null, node_id: null, search_q: "", page: 1 }));
    document.getElementById("btnZoomIn").addEventListener("click", () => { cy.zoom({ level: cy.zoom() * 1.25, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } }); });
    document.getElementById("btnZoomOut").addEventListener("click", () => { cy.zoom({ level: cy.zoom() * 0.8, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } }); });
    document.getElementById("btnFit").addEventListener("click", () => { cy.fit(undefined, 36); });

    document.getElementById("stackRunBtn").addEventListener("click", () => {
      const q = document.getElementById("stackQuestionInput").value.trim();
      if (q) navigateTo({ tab: "stack", stack_q: q });
    });
    document.getElementById("stackQuestionInput").addEventListener("keydown", e => {
      if (e.key === "Enter") document.getElementById("stackRunBtn").click();
    });
    document.querySelectorAll("#stackPresets .chip-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const q = btn.getAttribute("data-q");
        document.getElementById("stackQuestionInput").value = q;
        navigateTo({ tab: "stack", stack_q: q });
      });
    });

    // Real browser history (Back / Forward / Mouse side buttons) restoring state, filters, zoom & pan!
    window.addEventListener("popstate", async function(ev) {
      isRestoringHistory = true;
      try {
        const st = ev.state || parseInitialUrl();
        appState = Object.assign({}, appState, st);
        await renderCurrentState(st.zoom, st.pan);
      } finally {
        isRestoringHistory = false;
      }
    });

    appState = parseInitialUrl();
    window.history.replaceState(snapshotState(), "", buildUrl(appState));
    await renderCurrentState(null, null);
  }

  window.addEventListener("DOMContentLoaded", boot);
})();
</script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the V1.21 Unified 2-Tab Tree34 & Stack Obsidia Read-Only HTML UI."""
    return _EXPLORER_HTML

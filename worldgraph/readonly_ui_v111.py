"""UWG V1.13 Complete UWG Core Explorer UI (Macro Groups/Domains + Live Mind-Map + Frieze + Obsidia Stack Simulator)."""
from __future__ import annotations

_EXPLORER_HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Universal World Graph — Cœur Complet &amp; Carte Vivante</title>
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
      --purple: #a78bfa;
      --orange: #f97316;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      min-height: 100%;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
    }
    .app { display: flex; flex-direction: column; min-height: 100vh; }

    /* TOP HEADER */
    .topbar {
      background: linear-gradient(180deg, #0f172d 0%, #0a1020 100%);
      border-bottom: 1px solid var(--border);
      padding: 14px 20px 12px;
    }
    .topbar-inner { max-width: 1480px; margin: 0 auto; }
    .brand-row {
      display: flex; justify-content: space-between; align-items: center;
      flex-wrap: wrap; gap: 10px; margin-bottom: 11px;
    }
    .brand { display: flex; align-items: center; gap: 10px; }
    .brand-dot { width: 11px; height: 11px; border-radius: 50%; background: var(--green); box-shadow: 0 0 12px var(--green); }
    .brand h1 { margin: 0; font-size: 1.12rem; font-weight: 800; }
    .status-pill {
      font-size: 0.78rem; color: #b7f5de; background: #0d2b22;
      border: 1px solid #1e6b53; border-radius: 999px; padding: 5px 12px; font-weight: 600;
    }
    .search-row { display: flex; gap: 10px; align-items: center; }
    .search-input {
      flex: 1; background: #060a14; color: #fff; border: 1.5px solid #2e4270;
      border-radius: 12px; padding: 11px 15px; font-size: 0.98rem;
    }
    .search-input:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px rgba(56,189,248,0.18); }
    .btn-primary {
      background: linear-gradient(135deg, #38bdf8, #6366f1); color: #050b16;
      border: none; border-radius: 12px; padding: 11px 19px; font-size: 0.94rem; font-weight: 800; cursor: pointer; white-space: nowrap;
    }
    .btn-primary:hover { filter: brightness(1.08); }
    .btn-green {
      background: linear-gradient(135deg, #34d399, #38bdf8); color: #04101c;
      border: none; border-radius: 10px; padding: 10px 16px; font-size: 0.9rem; font-weight: 800; cursor: pointer;
    }
    .btn-green:hover { filter: brightness(1.08); }

    /* MODE SWITCH BAR */
    .mode-bar {
      display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; align-items: center;
    }
    .mode-btn {
      background: var(--surface); color: #c7d6f5; border: 1px solid var(--border);
      border-radius: 10px; padding: 8px 14px; font-size: 0.88rem; font-weight: 700; cursor: pointer;
      transition: all 0.14s ease;
    }
    .mode-btn:hover { border-color: var(--accent); color: #fff; }
    .mode-btn.active { background: #193159; border-color: var(--accent); color: #fff; box-shadow: 0 0 0 1px rgba(56,189,248,0.35); }
    .mode-btn.stack-highlight { border-color: #1f6f54; color: #9cf5d2; }
    .mode-btn.stack-highlight.active { background: #123c2f; border-color: var(--green); color: #fff; }

    .view { display: none; max-width: 1480px; width: 100%; margin: 14px auto 28px; padding: 0 20px; }
    .view.active { display: block; }

    /* OVERVIEW MACRO VIEW */
    .overview-top {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;
      margin-bottom: 12px;
    }
    .seg-group { display: inline-flex; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 3px; gap: 4px; }
    .seg-btn {
      background: transparent; color: var(--muted); border: none; border-radius: 8px;
      padding: 7px 14px; font-size: 0.85rem; font-weight: 700; cursor: pointer;
    }
    .seg-btn.active { background: #1b3461; color: #fff; }
    .macro-grid {
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(320px, 1fr); gap: 14px;
    }
    @media (max-width: 1024px) { .macro-grid { grid-template-columns: 1fr; } }
    .macro-canvas-card {
      background: radial-gradient(circle at 50% 48%, #131e3a 0%, #090e1c 76%);
      border: 1px solid var(--border); border-radius: 14px; overflow: hidden;
      display: flex; flex-direction: column; min-height: 490px;
    }
    .macro-canvas-head {
      padding: 10px 14px; border-bottom: 1px solid var(--border); background: rgba(16,23,41,0.9);
      display: flex; justify-content: space-between; align-items: center; font-size: 0.84rem; color: var(--muted);
    }
    svg#macro-svg { width: 100%; height: 450px; display: block; }
    .group-cards {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
      gap: 10px; align-content: start; max-height: 510px; overflow-y: auto; padding-right: 4px;
    }
    .gcard {
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      padding: 12px 13px; cursor: pointer; transition: all 0.14s ease;
      display: flex; flex-direction: column; gap: 6px;
    }
    .gcard:hover { border-color: var(--accent); background: #16213d; transform: translateY(-1px); }
    .gcard-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .gcard-title { font-weight: 800; font-size: 0.92rem; color: #fff; }
    .gcard-count { font-size: 0.8rem; font-weight: 800; padding: 2px 8px; border-radius: 999px; color: #050b16; white-space: nowrap; }
    .gcard-desc { font-size: 0.79rem; color: var(--muted); line-height: 1.4; }
    .gcard-bar { height: 5px; border-radius: 999px; background: #1b2847; overflow: hidden; margin-top: 2px; }
    .gcard-fill { height: 100%; border-radius: 999px; }
    .core-strip {
      margin-top: 16px; display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 12px;
    }
    .info-panel {
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px;
    }
    .info-panel h3 { margin: 0 0 10px; font-size: 0.92rem; color: var(--accent); text-transform: uppercase; letter-spacing: 0.4px; }
    .pill-wrap { display: flex; flex-wrap: wrap; gap: 6px; }
    .mini-pill {
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px;
      padding: 4px 9px; font-size: 0.78rem; color: #dce7ff;
    }

    /* LIVE MIND-MAP WORKSPACE */
    .steps-strip {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 12px;
    }
    @media (max-width: 900px) { .steps-strip { grid-template-columns: 1fr; } }
    .step-card {
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 9px 13px;
    }
    .step-title { font-size: 0.76rem; font-weight: 700; color: var(--accent); text-transform: uppercase; }
    .step-detail { font-size: 0.83rem; color: #d9e4fb; margin-top: 3px; }
    .workspace {
      display: grid; grid-template-columns: minmax(0, 1.9fr) minmax(320px, 1fr); gap: 14px; min-height: 580px;
    }
    @media (max-width: 1024px) { .workspace { grid-template-columns: 1fr; } }
    .canvas-card {
      background: radial-gradient(circle at 50% 45%, #121c36 0%, #090e1c 75%);
      border: 1px solid var(--border); border-radius: 14px; display: flex; flex-direction: column; overflow: hidden; position: relative; min-height: 560px;
    }
    .canvas-toolbar {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      padding: 9px 14px; background: rgba(16,23,41,0.9); border-bottom: 1px solid var(--border);
    }
    .breadcrumbs { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; font-size: 0.81rem; }
    .crumb {
      background: var(--surface-2); border: 1px solid var(--border); color: #dbe7ff; border-radius: 6px;
      padding: 3px 8px; cursor: pointer; max-width: 185px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .crumb.current { border-color: var(--accent); background: #193159; color: #fff; font-weight: 700; }
    .tool-group { display: flex; align-items: center; gap: 6px; }
    .tool-btn {
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 7px; padding: 5px 9px; font-size: 0.78rem; font-weight: 600; cursor: pointer;
    }
    .tool-btn.active { background: #1d3560; border-color: var(--accent); color: #fff; }
    .svg-wrap { flex: 1; position: relative; min-height: 460px; cursor: grab; user-select: none; }
    svg#graph-svg { width: 100%; height: 100%; min-height: 460px; display: block; }
    .hint-float {
      position: absolute; bottom: 10px; left: 12px; font-size: 0.75rem; color: var(--muted);
      background: rgba(7,11,22,0.8); border: 1px solid rgba(37,52,87,0.8); border-radius: 8px; padding: 5px 10px; pointer-events: none;
    }
    .edge-tooltip {
      position: absolute; display: none; pointer-events: none; background: rgba(9,14,28,0.96);
      border: 1px solid var(--accent); color: #fff; border-radius: 8px; padding: 7px 10px; font-size: 0.8rem; max-width: 280px; z-index: 10;
    }
    .legend-bar {
      display: flex; flex-wrap: wrap; gap: 7px; padding: 9px 14px;
      background: rgba(16,23,41,0.92); border-top: 1px solid var(--border); font-size: 0.76rem;
    }
    .legend-item {
      display: inline-flex; align-items: center; gap: 6px; background: var(--surface-2);
      border: 1px solid var(--border); border-radius: 999px; padding: 3px 10px; color: #dce7ff;
    }
    .legend-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
    .inspector {
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
      padding: 15px; display: flex; flex-direction: column; gap: 13px; overflow-y: auto; max-height: 740px;
    }
    .node-head { display: flex; flex-direction: column; gap: 7px; padding-bottom: 11px; border-bottom: 1px solid var(--border); }
    .pill-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .dom-pill { font-size: 0.74rem; font-weight: 700; padding: 3px 10px; border-radius: 999px; color: #050b16; }
    .meta-pill { font-size: 0.74rem; padding: 3px 9px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); }
    .node-title { margin: 0; font-size: 1.1rem; line-height: 1.3; color: #fff; }
    .node-summary { font-size: 0.86rem; color: #cfdaf3; line-height: 1.5; }
    .section-title { font-size: 0.76rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted); margin-bottom: 7px; }
    .link-list { display: flex; flex-direction: column; gap: 7px; }
    .link-row {
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
      padding: 9px 11px; cursor: pointer; transition: all 0.14s ease; display: flex; flex-direction: column; gap: 4px;
    }
    .link-row:hover { border-color: var(--accent); background: #1d2c4f; }
    .link-why { font-size: 0.75rem; color: var(--amber); font-weight: 600; }
    .link-target { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 0.86rem; font-weight: 700; color: #fff; }
    .link-dom { font-size: 0.7rem; padding: 2px 7px; border-radius: 999px; color: #060b16; font-weight: 700; white-space: nowrap; }

    /* FRIEZE VIEW */
    .frieze-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 11px; margin-top: 12px; }
    .fcard {
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      padding: 13px 14px; display: flex; flex-direction: column; gap: 7px; cursor: pointer; transition: all 0.14s ease;
    }
    .fcard:hover { border-color: var(--accent); background: #162240; }

    /* OBSIDIA STACK LIVE SIMULATOR */
    .sim-box {
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 18px; margin-bottom: 14px;
    }
    .sim-flow {
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 16px 0;
    }
    @media (max-width: 980px) { .sim-flow { grid-template-columns: 1fr; } }
    .sim-stage {
      background: var(--surface-2); border: 1.5px solid var(--border); border-radius: 12px; padding: 13px;
      transition: all 0.25s ease;
    }
    .sim-stage.done { border-color: var(--green); background: #0f2924; }
    .sim-stage.running { border-color: var(--accent); background: #12284a; }
    .sim-num { font-size: 0.76rem; font-weight: 800; color: var(--accent); text-transform: uppercase; letter-spacing: 0.4px; }
    .sim-stage.done .sim-num { color: var(--green); }
    .sim-head { font-size: 0.96rem; font-weight: 800; color: #fff; margin: 4px 0 6px; }
    .sim-body { font-size: 0.82rem; color: #d3dff7; line-height: 1.45; }
    .sim-split { display: grid; grid-template-columns: 1.15fr 1fr; gap: 14px; }
    @media (max-width: 980px) { .sim-split { grid-template-columns: 1fr; } }
    pre.code-block {
      background: #060a14; border: 1px solid var(--border); border-radius: 10px;
      padding: 12px; font-size: 0.79rem; color: #c7d8fa; overflow-x: auto; white-space: pre-wrap; margin: 8px 0 0;
    }
    .chip-row { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }
    .starter-chip {
      background: var(--surface-2); color: #d8e5ff; border: 1px solid var(--border);
      border-radius: 999px; padding: 5px 12px; font-size: 0.8rem; cursor: pointer;
    }
    .starter-chip:hover { border-color: var(--accent); background: #1d2f54; color: #fff; }
  </style>
</head>
<body>
  <div class="app">
    <div class="topbar">
      <div class="topbar-inner">
        <div class="brand-row">
          <div class="brand">
            <span class="brand-dot"></span>
            <h1>Universal World Graph — Cœur Complet &amp; Carte Vivante</h1>
          </div>
          <div class="status-pill" id="status-pill">Chargement du cœur UWG…</div>
        </div>

        <div class="search-row">
          <input
            id="search-input"
            class="search-input"
            type="text"
            placeholder="Cherche n'importe quel sujet dans les 208 346 fiches (ex : quantique, semi-conducteurs, eau, IA, nucléaire, biologie, maths…)"
          />
          <button class="btn-primary" id="btn-search">Explorer</button>
        </div>

        <div class="mode-bar">
          <button class="mode-btn active" data-mode="overview">Vue Complète (Groupes &amp; Domaines)</button>
          <button class="mode-btn" data-mode="map">Carte Vivante (Navigation)</button>
          <button class="mode-btn" data-mode="frieze">Frise Universelle (-13,8 Ga → 2025)</button>
          <button class="mode-btn stack-highlight" data-mode="stack">Comment ma stack utilise UWG (Simulateur Live)</button>
        </div>
      </div>
    </div>

    <!-- MODE 1: VUE COMPLETE (100% DU COEUR UWG PAR GROUPES OU PAR DOMAINES) -->
    <section id="view-overview" class="view active">
      <div class="overview-top">
        <div>
          <strong style="font-size:1.05rem;" id="overview-headline">Tout le cœur UWG — 208 346 fiches · 208 797 liens · 3 074 capacités</strong>
          <div style="font-size:0.84rem; color:var(--muted);">Clique sur n'importe quel groupe ou domaine pour plonger directement dans ses fiches et ses ponts inter-domaines.</div>
        </div>
        <div class="seg-group">
          <button class="seg-btn active" id="seg-groups">Par Groupes du Cœur (100 % des fiches)</button>
          <button class="seg-btn" id="seg-domains">Par Domaines Scientifiques (100 % des liens)</button>
        </div>
      </div>

      <div class="macro-grid">
        <div class="macro-canvas-card">
          <div class="macro-canvas-head">
            <span id="macro-canvas-title">Constellation globale des 10 groupes du cœur UWG</span>
            <span>Clic sur une bulle = ouvrir ce groupe</span>
          </div>
          <svg id="macro-svg" viewBox="0 0 820 450" preserveAspectRatio="xMidYMid meet"></svg>
        </div>
        <div class="group-cards" id="group-cards"></div>
      </div>

      <div class="core-strip">
        <div class="info-panel">
          <h3>Les 4 Formes du Savoir</h3>
          <div id="four-forms-list" style="display:flex; flex-direction:column; gap:7px; font-size:0.84rem;"></div>
        </div>
        <div class="info-panel">
          <h3>Les 15 Dimensions Historiques</h3>
          <div class="pill-wrap" id="dimensions-list"></div>
        </div>
        <div class="info-panel">
          <h3>Les 3 074 Capacités (Familles actives)</h3>
          <div class="pill-wrap" id="capabilities-list"></div>
        </div>
      </div>
    </section>

    <!-- MODE 2: CARTE VIVANTE (NAVIGATION INTERACTIVE) -->
    <section id="view-map" class="view">
      <div class="steps-strip" id="steps-strip"></div>
      <div class="workspace">
        <div class="canvas-card">
          <div class="canvas-toolbar">
            <div class="breadcrumbs" id="breadcrumbs"></div>
            <div class="tool-group">
              <button class="tool-btn active" id="btn-depth-2">2 niveaux</button>
              <button class="tool-btn" id="btn-depth-1">1 niveau</button>
              <button class="tool-btn active" id="btn-labels">Texte des liens</button>
              <button class="tool-btn" id="btn-zoom-in">+</button>
              <button class="tool-btn" id="btn-zoom-out">−</button>
              <button class="tool-btn" id="btn-reset-view">Recentrer</button>
            </div>
          </div>
          <div class="svg-wrap" id="svg-wrap">
            <svg id="graph-svg" viewBox="0 0 960 560" preserveAspectRatio="xMidYMid meet"></svg>
            <div class="edge-tooltip" id="edge-tooltip"></div>
            <div class="hint-float">Clic = fiche détaillée · Double-clic = naviguer vers cette bulle · Glisser = déplacer</div>
          </div>
          <div class="legend-bar" id="legend-bar"></div>
        </div>
        <aside class="inspector" id="inspector"></aside>
      </div>
    </section>

    <!-- MODE 3: FRISE CHRONOLOGIQUE COMPLETE -->
    <section id="view-frieze" class="view">
      <div class="overview-top">
        <div>
          <strong style="font-size:1.05rem;">Frise Chronologique Universelle (-13,8 milliards d'années → 2025)</strong>
          <div style="font-size:0.84rem; color:var(--muted);">Clique sur n'importe quelle époque, découverte ou crise géopolitique pour ouvrir sa carte de liens.</div>
        </div>
        <input id="frieze-filter" class="search-input" style="max-width:340px; padding:8px 12px; font-size:0.88rem;" placeholder="Filtrer la frise (ex : physique, IA, géopolitique)…" />
      </div>
      <div class="frieze-grid" id="frieze-grid"></div>
    </section>

    <!-- MODE 4: SIMULATEUR LIVE OBSIDIA STACK -->
    <section id="view-stack" class="view">
      <div class="sim-box">
        <strong style="font-size:1.08rem;">Comment ta stack Obsidia interroge UWG en direct (démonstration réelle)</strong>
        <div style="font-size:0.86rem; color:var(--muted); margin-top:4px;">
          Ta stack (un agent, Brody, un script Python ou un autre moteur) ne touche jamais au fichier SQLite de 3,3 Go. Elle pose une simple question en HTTP local, UWG répond en lecture seule en quelques millisecondes avec les fiches, les domaines reliés et les opérateurs applicables.
        </div>

        <div class="search-row" style="margin-top:14px;">
          <input id="sim-query" class="search-input" type="text" value="quantum mechanics semiconductor" placeholder="Écris la question que ta stack poserait à UWG…" />
          <button class="btn-green" id="btn-run-sim">Simuler un appel de ma stack en direct</button>
        </div>

        <div class="chip-row">
          <button class="starter-chip" data-sim="quantum mechanics semiconductor">Lien physique quantique → semi-conducteurs</button>
          <button class="starter-chip" data-sim="artificial intelligence alignment">IA &amp; vérification / alignement</button>
          <button class="starter-chip" data-sim="water cycle thermodynamics">Eau, thermodynamique &amp; climat</button>
          <button class="starter-chip" data-sim="electromagnetism optical fiber">Électromagnétisme → fibre → cybersouveraineté</button>
          <button class="starter-chip" data-sim="riemann proof">Problème ouvert (voir l'abstention honnête)</button>
        </div>

        <div class="sim-flow">
          <div class="sim-stage" id="sim-s1">
            <div class="sim-num">Étape 1 · Ta Stack Obsidia</div>
            <div class="sim-head">Envoie une question</div>
            <div class="sim-body" id="sim-s1-body">En attente d'un clic sur « Simuler »…</div>
          </div>
          <div class="sim-stage" id="sim-s2">
            <div class="sim-num">Étape 2 · Garde-fou UWG</div>
            <div class="sim-head">Vérifie la sécurité</div>
            <div class="sim-body" id="sim-s2-body">Lecture seule stricte · FREEZE=HOLD · KX108 inchangé.</div>
          </div>
          <div class="sim-stage" id="sim-s3">
            <div class="sim-num">Étape 3 · Cœur UWG</div>
            <div class="sim-head">Cherche &amp; relie les domaines</div>
            <div class="sim-body" id="sim-s3-body">Index FTS5 (208k fiches) + 3 074 capacités + ponts inter-domaines.</div>
          </div>
          <div class="sim-stage" id="sim-s4">
            <div class="sim-num">Étape 4 · Retour à ta Stack</div>
            <div class="sim-head">Livre les faits &amp; preuves</div>
            <div class="sim-body" id="sim-s4-body">Ta stack reçoit un JSON propre prêt à raisonner.</div>
          </div>
        </div>

        <div class="sim-split" id="sim-results"></div>
      </div>
    </section>
  </div>

  <script>
    const state = {
      mode: "overview",
      overview: null,
      overviewGrouping: "groups",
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
    function fmtNum(n) { return typeof n === "number" ? n.toLocaleString("fr-FR") : "—"; }
    function fmtYear(y) {
      if (y === null || y === undefined) return "";
      if (Math.abs(y) >= 1e9) return (y / 1e9).toFixed(1).replace(".", ",") + " Ga";
      if (Math.abs(y) >= 1e6) return (y / 1e6).toFixed(0) + " Ma";
      return String(y);
    }
    function shortLabel(text, maxLen = 26) {
      const s = String(text || "");
      return s.length > maxLen ? s.slice(0, maxLen - 1) + "…" : s;
    }

    function switchMode(mode) {
      state.mode = mode;
      document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
      document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === "view-" + mode));
      if (mode === "map" && !state.graph) {
        loadGraph({ nodeId: "v107-phys-quantum-mechanics" });
      }
      if (mode === "stack" && !document.getElementById("sim-results").innerHTML.trim()) {
        runStackSimulation();
      }
    }
    document.querySelectorAll(".mode-btn").forEach(b => b.addEventListener("click", () => switchMode(b.dataset.mode)));

    // --- 1. LOAD COMPLETE UWG OVERVIEW ---
    async function loadOverview() {
      const res = await fetch("/v1/explore/overview");
      const data = await res.json();
      state.overview = data;
      const t = data.totals || {};

      document.getElementById("status-pill").textContent =
        `Lecture seule active · ${fmtNum(t.nodes)} fiches · ${fmtNum(t.relations)} liens · ${fmtNum(t.contracts)} capacités · KX108 intact`;
      document.getElementById("overview-headline").textContent =
        `Tout le cœur UWG — ${fmtNum(t.nodes)} fiches (${t.node_kinds_count} types) · ${fmtNum(t.relations)} liens (${t.edge_domains_count} domaines) · ${fmtNum(t.contracts)} capacités`;

      // 4 forms
      document.getElementById("four-forms-list").innerHTML = (data.four_forms || []).map(f =>
        `<div class="mini-pill"><strong>${esc(f.label_fr)}</strong><br/><span style="color:var(--muted);">${esc(f.detail)}</span></div>`
      ).join("");

      // 15 dimensions
      document.getElementById("dimensions-list").innerHTML = (data.dimensions || []).map(d =>
        `<span class="mini-pill" title="${esc(d.question)}"><strong>${d.index}.</strong> ${esc(d.name)}</span>`
      ).join("");

      // 3074 capabilities families
      document.getElementById("capabilities-list").innerHTML = (data.capabilities_families || []).map(c =>
        `<span class="mini-pill">${esc(c.family)} <strong>(${fmtNum(c.count)})</strong></span>`
      ).join("");

      renderMacroOverview();
      renderFriezeList();
    }

    function renderMacroOverview() {
      const data = state.overview;
      if (!data) return;
      const isGroups = state.overviewGrouping === "groups";
      const items = isGroups ? (data.groups || []) : (data.domain_groups || []);
      const countKey = isGroups ? "node_count" : "edge_count";
      const unitLabel = isGroups ? "fiches" : "liens";

      document.getElementById("macro-canvas-title").textContent = isGroups
        ? `Constellation globale : ${items.length} Groupes du Cœur UWG (100 % des ${fmtNum(data.totals.nodes)} fiches)`
        : `Constellation globale : ${items.length} Domaines Scientifiques (100 % des ${fmtNum(data.totals.relations)} liens)`;

      // Cards on the right
      const cardsEl = document.getElementById("group-cards");
      cardsEl.innerHTML = items.map(it => `
        <div class="gcard" data-open-id="${esc(it.id)}">
          <div class="gcard-head">
            <span class="gcard-title">${esc(it.label_fr)}</span>
            <span class="gcard-count" style="background:${esc(it.color)};">${fmtNum(it[countKey])}</span>
          </div>
          <div class="gcard-desc">${esc(it.description_fr || `${it.subdomains_count || 0} sous-domaines reliés (${it.pct}%)`)}</div>
          <div class="gcard-bar"><div class="gcard-fill" style="width:${Math.max(4, Math.min(100, it.pct || 5))}%; background:${esc(it.color)};"></div></div>
        </div>
      `).join("");
      cardsEl.querySelectorAll("[data-open-id]").forEach(c => {
        c.addEventListener("click", () => openCluster(c.dataset.openId, isGroups ? "group" : "domain_group"));
      });

      // Macro SVG constellation on the left
      const svg = document.getElementById("macro-svg");
      const W = 820, H = 450, cx = W / 2, cy = H / 2;
      const maxVal = Math.max(...items.map(i => i[countKey] || 1), 1);

      // Arrange in a balanced ring around a central "Cœur UWG" hub
      const coords = items.map((it, idx) => {
        const angle = (idx / items.length) * Math.PI * 2 - Math.PI / 2;
        const rx = 290, ry = 165;
        const ratio = Math.sqrt((it[countKey] || 1) / maxVal);
        const r = Math.max(22, Math.min(46, 20 + ratio * 28));
        return { it, x: cx + Math.cos(angle) * rx, y: cy + Math.sin(angle) * ry, r };
      });

      let parts = [];
      // Inter-group hub & cross-links
      coords.forEach((c, i) => {
        parts.push(`<line x1="${cx}" y1="${cy}" x2="${c.x}" y2="${c.y}" stroke="${esc(c.it.color)}" stroke-opacity="0.32" stroke-width="2" stroke-dasharray="5 4" />`);
        const next = coords[(i + 1) % coords.length];
        parts.push(`<line x1="${c.x}" y1="${c.y}" x2="${next.x}" y2="${next.y}" stroke="rgba(148,163,184,0.16)" stroke-width="1.2" />`);
      });

      // Center Hub
      parts.push(`
        <g>
          <circle cx="${cx}" cy="${cy}" r="54" fill="#132245" stroke="#38bdf8" stroke-width="2.5" />
          <text x="${cx}" y="${cy - 6}" text-anchor="middle" fill="#fff" font-size="13" font-weight="800">Cœur UWG</text>
          <text x="${cx}" y="${cy + 12}" text-anchor="middle" fill="#38bdf8" font-size="11" font-weight="700">${fmtNum(isGroups ? data.totals.nodes : data.totals.relations)} ${unitLabel}</text>
          <text x="${cx}" y="${cy + 27}" text-anchor="middle" fill="#93a4c7" font-size="9.5">100 % couvert</text>
        </g>
      `);

      // Group/Domain bubbles
      coords.forEach(({ it, x, y, r }) => {
        const lbl = shortLabel(it.label_fr, 24);
        const bw = Math.max(82, lbl.length * 6.3 + 14);
        parts.push(`
          <g class="macro-node" data-open-id="${esc(it.id)}" transform="translate(${x},${y})" style="cursor:pointer;">
            <circle r="${r + 5}" fill="none" stroke="${esc(it.color)}" stroke-opacity="0.4" stroke-width="1.5" />
            <circle r="${r}" fill="${esc(it.color)}" stroke="#070b16" stroke-width="2.5" />
            <text text-anchor="middle" y="4" fill="#050b16" font-size="10.5" font-weight="800">${fmtNum(it[countKey])}</text>
            <rect x="${-bw / 2}" y="${r + 5}" width="${bw}" height="18" rx="6" fill="rgba(7,11,22,0.9)" stroke="${esc(it.color)}" stroke-opacity="0.6" />
            <text text-anchor="middle" y="${r + 17}" fill="#fff" font-size="10.5" font-weight="700">${esc(lbl)}</text>
          </g>
        `);
      });

      svg.innerHTML = parts.join("");
      svg.querySelectorAll(".macro-node").forEach(el => {
        el.addEventListener("click", () => openCluster(el.dataset.openId, isGroups ? "group" : "domain_group"));
      });
    }

    async function openCluster(id, kindParam) {
      switchMode("map");
      const params = new URLSearchParams();
      params.set(kindParam, id);
      params.set("limit", "24");
      const res = await fetch("/v1/explore/cluster?" + params.toString());
      const data = await res.json();
      applyGraphData(data, data.cluster_title || id, true);
    }

    // --- 2. LIVE MIND-MAP NAVIGATION ---
    async function loadGraph({ query = null, nodeId = null, pushTrail = true } = {}) {
      switchMode("map");
      const params = new URLSearchParams();
      params.set("depth", String(state.depth));
      params.set("max_nodes", "24");
      if (nodeId) params.set("node_id", nodeId);
      else if (query) params.set("q", query);
      const res = await fetch("/v1/explore/graph?" + params.toString());
      const data = await res.json();
      applyGraphData(data, query || nodeId, pushTrail);
    }

    function applyGraphData(data, fallbackLabel, pushTrail) {
      if (!data || !data.nodes || !data.nodes.length) {
        document.getElementById("inspector").innerHTML =
          `<div class="node-head"><h2 class="node-title">Aucun résultat pour « ${esc(fallbackLabel)} »</h2></div>`;
        return;
      }
      state.graph = data;
      state.selectedId = data.center_id || data.nodes[0].id;
      state.pan = { x: 0, y: 0 };
      state.zoom = 1;

      const centerNode = data.nodes.find(n => n.id === state.selectedId) || data.nodes[0];
      if (pushTrail) {
        const idx = state.trail.findIndex(t => t.id === centerNode.id);
        if (idx >= 0) state.trail = state.trail.slice(0, idx + 1);
        else {
          state.trail.push({ id: centerNode.id, label: data.cluster_title || centerNode.label });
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
      const cid = data.center_id || data.nodes[0].id;
      const hop1 = data.nodes.filter(n => n.id !== cid && (n.hop || 1) === 1).sort((a, b) => a.domain.localeCompare(b.domain));
      const hop2 = data.nodes.filter(n => n.id !== cid && (n.hop || 1) >= 2).sort((a, b) => a.domain.localeCompare(b.domain));

      pos[cid] = { x: cx, y: cy };
      hop1.forEach((n, i) => {
        const angle = (i / Math.max(hop1.length, 1)) * Math.PI * 2 - Math.PI / 2;
        pos[n.id] = { x: cx + Math.cos(angle) * 225, y: cy + Math.sin(angle) * 165 };
      });
      hop2.forEach((n, i) => {
        const angle = (i / Math.max(hop2.length, 1)) * Math.PI * 2 - Math.PI / 3;
        pos[n.id] = { x: cx + Math.cos(angle) * 370, y: cy + Math.sin(angle) * 235 };
      });

      const ids = Object.keys(pos);
      for (let iter = 0; iter < 35; iter++) {
        for (let i = 0; i < ids.length; i++) {
          for (let j = i + 1; j < ids.length; j++) {
            const a = pos[ids[i]], b = pos[ids[j]];
            const dx = b.x - a.x, dy = b.y - a.y;
            const d = Math.hypot(dx, dy) || 1;
            if (d < 88) {
              const push = (88 - d) * 0.35;
              const ux = dx / d, uy = dy / d;
              if (ids[i] !== cid) { a.x -= ux * push; a.y -= uy * push; }
              if (ids[j] !== cid) { b.x += ux * push; b.y += uy * push; }
            }
          }
        }
      }
      state.positions = pos;
    }

    function renderSteps(steps) {
      document.getElementById("steps-strip").innerHTML = steps.map(s => `
        <div class="step-card">
          <div class="step-title">${esc(s.title)}</div>
          <div class="step-detail">${esc(s.detail)}</div>
        </div>
      `).join("");
    }

    function renderBreadcrumbs() {
      const el = document.getElementById("breadcrumbs");
      el.innerHTML = `<span class="crumb" id="back-macro">← Vue Complète</span>` + state.trail.map((t, idx) => {
        const isLast = idx === state.trail.length - 1;
        return `<span style="color:var(--muted);">›</span><span class="crumb ${isLast ? 'current' : ''}" data-jump="${esc(t.id)}" title="${esc(t.label)}">${esc(shortLabel(t.label, 22))}</span>`;
      }).join("");
      document.getElementById("back-macro").addEventListener("click", () => switchMode("overview"));
      el.querySelectorAll("[data-jump]").forEach(c => c.addEventListener("click", () => loadGraph({ nodeId: c.dataset.jump })));
    }

    function renderLegend(domains) {
      document.getElementById("legend-bar").innerHTML = `<span style="color:var(--muted); align-self:center;">Domaines visibles :</span>` +
        domains.map(d => `<span class="legend-item"><span class="legend-dot" style="background:${esc(d.color)};"></span>${esc(d.label_fr)} (${d.count})</span>`).join("");
    }

    function renderGraph() {
      const svg = document.getElementById("graph-svg");
      const data = state.graph;
      if (!data) return;
      const selected = state.selectedId;
      const connected = new Set([selected]);
      data.edges.forEach(e => {
        if (e.source === selected) connected.add(e.target);
        if (e.target === selected) connected.add(e.source);
      });

      const tx = state.pan.x, ty = state.pan.y, z = state.zoom;
      let parts = [`
        <defs>
          <marker id="arrow-cross" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8" /></marker>
          <marker id="arrow-same" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b" /></marker>
          <filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        </defs>
        <g transform="translate(${tx},${ty}) scale(${z})">
      `];

      data.edges.forEach((e, idx) => {
        const a = state.positions[e.source], b = state.positions[e.target];
        if (!a || !b) return;
        const isHi = e.source === selected || e.target === selected;
        const dx = b.x - a.x, dy = b.y - a.y, dist = Math.hypot(dx, dy) || 1;
        const rEnd = e.target === data.center_id ? 32 : 22;
        const ex = b.x - (dx / dist) * rEnd, ey = b.y - (dy / dist) * rEnd;
        const mx = (a.x + ex) / 2 - (dy / dist) * 16, my = (a.y + ey) / 2 + (dx / dist) * 16;
        const stroke = isHi ? (e.cross_domain ? "#38bdf8" : "#94a3b8") : (e.cross_domain ? "rgba(56,189,248,0.34)" : "rgba(100,116,139,0.25)");
        parts.push(`<path class="edge-path" data-edge-idx="${idx}" d="M ${a.x} ${a.y} Q ${mx} ${my} ${ex} ${ey}" fill="none" stroke="${stroke}" stroke-width="${isHi ? 2.4 : 1.3}" ${e.cross_domain ? 'stroke-dasharray="6 4"' : ''} marker-end="url(#${e.cross_domain ? 'arrow-cross' : 'arrow-same'})" style="cursor:pointer;" />`);
        if (state.showEdgeLabels && isHi) {
          parts.push(`<g transform="translate(${mx},${my})" style="pointer-events:none;"><rect x="-76" y="-10" width="152" height="18" rx="6" fill="rgba(7,11,22,0.9)" stroke="rgba(56,189,248,0.5)" /><text text-anchor="middle" y="3" fill="#e2edff" font-size="9.5" font-weight="600">${esc(shortLabel(e.label_fr, 25))}</text></g>`);
        }
      });

      data.nodes.forEach(n => {
        const p = state.positions[n.id];
        if (!p) return;
        const isCenter = n.id === data.center_id, isSel = n.id === selected;
        const r = isCenter ? 26 : (n.hop === 1 ? 18 : 14);
        const opacity = selected && !connected.has(n.id) && data.edges.length > 0 ? 0.38 : 1.0;
        const lbl = shortLabel(n.label, isCenter ? 30 : 22);
        const bw = Math.max(76, lbl.length * 6.3 + 14);
        parts.push(`<g class="node-group" data-node-id="${esc(n.id)}" transform="translate(${p.x},${p.y})" opacity="${opacity}" style="cursor:pointer;">`);
        if (isCenter || isSel) parts.push(`<circle r="${r + 7}" fill="none" stroke="${esc(n.color)}" stroke-width="2" stroke-opacity="0.65" filter="url(#glow)" />`);
        parts.push(`<circle r="${r}" fill="${esc(n.color)}" stroke="#070b16" stroke-width="2.5" />`);
        if (n.year !== null && n.year !== undefined) parts.push(`<text text-anchor="middle" y="3.5" fill="#050b16" font-size="9" font-weight="800" style="pointer-events:none;">${esc(fmtYear(n.year))}</text>`);
        parts.push(`<rect x="${-bw / 2}" y="${r + 4}" width="${bw}" height="18" rx="6" fill="rgba(7,11,22,0.9)" stroke="${isSel ? '#38bdf8' : 'rgba(37,52,87,0.85)'}" /><text text-anchor="middle" y="${r + 16}" fill="#fff" font-size="10.5" font-weight="${isCenter || isSel ? 700 : 600}" style="pointer-events:none;">${esc(lbl)}</text></g>`);
      });
      parts.push(`</g>`);
      svg.innerHTML = parts.join("");

      svg.querySelectorAll(".node-group").forEach(g => {
        const nid = g.dataset.nodeId;
        g.addEventListener("mousedown", ev => { ev.stopPropagation(); state.draggingNode = { id: nid, moved: false, startX: ev.clientX, startY: ev.clientY }; });
        g.addEventListener("click", ev => { ev.stopPropagation(); if (state.draggingNode && state.draggingNode.moved) return; state.selectedId = nid; renderGraph(); renderInspector(nid); });
        g.addEventListener("dblclick", ev => { ev.stopPropagation(); loadGraph({ nodeId: nid }); });
      });

      const tip = document.getElementById("edge-tooltip"), wrap = document.getElementById("svg-wrap");
      svg.querySelectorAll(".edge-path").forEach(path => {
        const edge = data.edges[Number(path.dataset.edgeIdx)];
        path.addEventListener("mouseenter", () => {
          const sN = data.nodes.find(n => n.id === edge.source), tN = data.nodes.find(n => n.id === edge.target);
          tip.innerHTML = `<strong>${esc(sN?.label)}</strong><br/>↓ <em>${esc(edge.label_fr)}</em><br/><strong>${esc(tN?.label)}</strong>`;
          tip.style.display = "block";
        });
        path.addEventListener("mousemove", ev => { const r = wrap.getBoundingClientRect(); tip.style.left = (ev.clientX - r.left + 12) + "px"; tip.style.top = (ev.clientY - r.top + 12) + "px"; });
        path.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      });
    }

    function renderInspector(nodeId) {
      const data = state.graph, box = document.getElementById("inspector");
      const node = data.nodes.find(n => n.id === nodeId) || data.nodes[0];
      if (!node) return;
      const byId = Object.fromEntries(data.nodes.map(n => [n.id, n]));
      const links = [];
      data.edges.forEach(e => {
        if (e.source === node.id && byId[e.target]) links.push({ dir: "→", why: e.label_fr, other: byId[e.target], cross: e.cross_domain });
        else if (e.target === node.id && byId[e.source]) links.push({ dir: "←", why: e.label_fr, other: byId[e.source], cross: e.cross_domain });
      });
      links.sort((a, b) => Number(b.cross) - Number(a.cross));
      const isCenter = node.id === data.center_id;

      box.innerHTML = `
        <div class="node-head">
          <div class="pill-row">
            <span class="dom-pill" style="background:${esc(node.color)};">${esc(node.domain_fr)}</span>
            <span class="meta-pill">${esc(node.kind_fr)}</span>
            ${node.year !== null && node.year !== undefined ? `<span class="meta-pill">${esc(fmtYear(node.year))}</span>` : ""}
          </div>
          <h2 class="node-title">${esc(node.label)}</h2>
          <div class="node-summary">${esc(node.summary)}</div>
          <div style="display:flex; gap:8px; margin-top:4px;">
            ${!isCenter ? `<button class="btn-green" style="flex:1;" id="btn-fly-here">Explorer autour →</button>` : ""}
            <button class="tool-btn" id="btn-send-sim">Tester avec ma stack ⚡</button>
          </div>
        </div>
        <div>
          <div class="section-title">Liens visibles (${links.length})</div>
          <div class="link-list">
            ${links.length ? links.map(l => `
              <div class="link-row" data-fly="${esc(l.other.id)}">
                <div class="link-why">${l.cross ? "Pont inter-domaines · " : ""}${esc(l.why)}</div>
                <div class="link-target"><span>${l.dir} ${esc(l.other.label)}</span><span class="link-dom" style="background:${esc(l.other.color)};">${esc(l.other.domain_fr)}</span></div>
              </div>`).join("") : `<div style="font-size:0.83rem; color:var(--muted);">Double-clique sur la bulle pour charger ses voisins directs.</div>`}
          </div>
        </div>
      `;
      const flyBtn = document.getElementById("btn-fly-here");
      if (flyBtn) flyBtn.addEventListener("click", () => loadGraph({ nodeId: node.id }));
      document.getElementById("btn-send-sim").addEventListener("click", () => {
        document.getElementById("sim-query").value = node.label;
        switchMode("stack");
        runStackSimulation();
      });
      box.querySelectorAll("[data-fly]").forEach(r => r.addEventListener("click", () => loadGraph({ nodeId: r.dataset.fly })));
    }

    // --- 3. FRIEZE LIST ---
    function renderFriezeList() {
      const items = (state.overview && state.overview.frieze) || [];
      const q = (document.getElementById("frieze-filter").value || "").trim().toLowerCase();
      const filtered = q ? items.filter(e => `${e.label} ${e.domain_fr} ${e.summary}`.toLowerCase().includes(q)) : items;
      const grid = document.getElementById("frieze-grid");
      grid.innerHTML = filtered.map(e => `
        <div class="fcard" data-fnode="${esc(e.id)}">
          <div class="pill-row">
            <span class="dom-pill" style="background:${esc(e.color)};">${esc(e.domain_fr)}</span>
            ${e.year !== null && e.year !== undefined ? `<span class="meta-pill">${esc(fmtYear(e.year))}</span>` : ""}
            <span class="meta-pill">${esc(e.kind_fr)}</span>
          </div>
          <div style="font-weight:800; font-size:0.95rem; color:#fff;">${esc(e.label)}</div>
          <div style="font-size:0.82rem; color:var(--muted);">${esc(e.summary)}</div>
        </div>
      `).join("");
      grid.querySelectorAll("[data-fnode]").forEach(c => c.addEventListener("click", () => loadGraph({ nodeId: c.dataset.fnode })));
    }

    // --- 4. LIVE OBSIDIA STACK SIMULATOR ---
    async function runStackSimulation() {
      const q = (document.getElementById("sim-query").value || "").trim();
      if (!q) return;

      const s1 = document.getElementById("sim-s1"), s2 = document.getElementById("sim-s2"),
            s3 = document.getElementById("sim-s3"), s4 = document.getElementById("sim-s4");
      [s1, s2, s3, s4].forEach(el => el.classList.remove("done", "running"));

      s1.classList.add("running");
      document.getElementById("sim-s1-body").innerHTML = `Ta stack envoie : <code>POST /v1/patrimony/query</code> avec « <strong>${esc(q)}</strong> »`;

      const t0 = performance.now();
      const [contractRes, queryRes, graphRes] = await Promise.all([
        fetch("/v1/consumer/contract").then(r => r.json()),
        fetch("/v1/patrimony/query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ query: q, limit: 6, execute: true })
        }).then(r => r.json()),
        fetch("/v1/explore/graph?q=" + encodeURIComponent(q) + "&depth=2").then(r => r.json()),
      ]);
      const totalMs = (performance.now() - t0).toFixed(1);

      s1.classList.remove("running"); s1.classList.add("done");
      s2.classList.add("done");
      const gov = contractRes.governance || {};
      document.getElementById("sim-s2-body").innerHTML =
        `Autorisé : <strong>${esc(gov.readonly_consumer_release)}</strong><br/>Écritures : <strong>${esc(gov.freeze_mutations)}</strong> · KX108 : <strong>${esc(gov.kx108_authority)}</strong> · SQLite query_only=<strong>${gov.sqlite_query_only_active ? "ON" : "OFF"}</strong>`;

      s3.classList.add("done");
      const matched = queryRes.matched_nodes || [];
      const ops = queryRes.operators_dispatched || [];
      const doms = (graphRes.domains_connected || []).map(d => d.label_fr);
      document.getElementById("sim-s3-body").innerHTML =
        `FTS5=<strong>${queryRes.fts5_used ? "OUI" : "NON"}</strong> · <strong>${matched.length}</strong> fiches trouvées · <strong>${ops.length}</strong> opérateurs exécutés · <strong>${doms.length}</strong> domaines reliés (${esc(doms.slice(0, 4).join(", "))})`;

      s4.classList.add("done");
      document.getElementById("sim-s4-body").innerHTML =
        `Réponse livrée en <strong>${totalMs} ms</strong> · Statut : <strong>${esc(queryRes.status)}</strong>`;

      const pyCode =
`from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient

# 1. Connexion locale en lecture seule (aucune écriture possible)
uwg = ObsidiaReadOnlyConsumerClient("${location.origin}")

# 2. Ta stack pose la question (FTS5 + opérateurs scientifiques)
reponse = uwg.query("${q.replace(/"/g, '\\"')}", limit=6, execute=True)

# 3. Ta stack suit les liens vers les autres domaines
carte = uwg.timeline(trace_from="${graphRes.center_id || 'v107-phys-quantum-mechanics'}", max_depth=4)`;

      const resBox = document.getElementById("sim-results");
      resBox.innerHTML = `
        <div class="info-panel">
          <h3>Ce que ta stack vient de recevoir concrètement</h3>
          ${queryRes.status === "justified_abstention"
            ? `<div class="mini-pill" style="border-color:#7c5c19; background:#2c220c; color:#fde68a; margin-bottom:10px;"><strong>Abstention honnête :</strong> UWG indique à ta stack que ce problème est ouvert / non démontré (<code>open_problem_proof_claimed=false</code>). Ta stack n'invente donc pas de fausse preuve.</div>`
            : ""}
          <div class="section-title">Fiches trouvées dans la base (${matched.length})</div>
          <div class="link-list" style="margin-bottom:12px;">
            ${matched.map(m => `
              <div class="link-row" data-sim-jump="${esc(m.id)}">
                <div class="link-target"><span>${esc(m.label || m.id)}</span><span class="meta-pill">${esc(m.kind || "")} · ${esc(m.domain || "")}</span></div>
              </div>
            `).join("") || `<div style="font-size:0.83rem; color:var(--muted);">Aucune fiche directe.</div>`}
          </div>
          <div class="section-title">Opérateurs scientifiques mobilisés (${ops.length})</div>
          <div class="pill-wrap" style="margin-bottom:12px;">
            ${ops.map(o => `<span class="mini-pill">${esc(o)}</span>`).join("") || `<span class="mini-pill">Recherche directe</span>`}
          </div>
          ${graphRes.center_id ? `<button class="btn-green" id="btn-sim-open-map">Ouvrir ces liens sur la Carte Vivante →</button>` : ""}
        </div>

        <div class="info-panel">
          <h3>Comment brancher ta stack Obsidia sur UWG (3 lignes)</h3>
          <div style="font-size:0.82rem; color:var(--muted);">Copie ces 3 lignes dans n'importe quel moteur ou agent de ta stack :</div>
          <pre class="code-block">${esc(pyCode)}</pre>
          <details style="margin-top:10px;">
            <summary style="cursor:pointer; font-size:0.82rem; color:var(--accent); font-weight:700;">Voir le JSON brut reçu par ta stack</summary>
            <pre class="code-block" style="max-height:240px;">${esc(JSON.stringify(queryRes, null, 2))}</pre>
          </details>
        </div>
      `;
      resBox.querySelectorAll("[data-sim-jump]").forEach(r => r.addEventListener("click", () => loadGraph({ nodeId: r.dataset.simJump })));
      const openMapBtn = document.getElementById("btn-sim-open-map");
      if (openMapBtn) openMapBtn.addEventListener("click", () => loadGraph({ nodeId: graphRes.center_id }));
    }

    // --- EVENTS ---
    document.getElementById("seg-groups").addEventListener("click", () => {
      state.overviewGrouping = "groups";
      document.getElementById("seg-groups").classList.add("active");
      document.getElementById("seg-domains").classList.remove("active");
      renderMacroOverview();
    });
    document.getElementById("seg-domains").addEventListener("click", () => {
      state.overviewGrouping = "domains";
      document.getElementById("seg-domains").classList.add("active");
      document.getElementById("seg-groups").classList.remove("active");
      renderMacroOverview();
    });

    function triggerSearch() {
      const q = (document.getElementById("search-input").value || "").trim();
      if (!q) return;
      loadGraph({ query: q });
    }
    document.getElementById("btn-search").addEventListener("click", triggerSearch);
    document.getElementById("search-input").addEventListener("keydown", e => { if (e.key === "Enter") triggerSearch(); });
    document.getElementById("frieze-filter").addEventListener("input", renderFriezeList);

    document.getElementById("btn-run-sim").addEventListener("click", runStackSimulation);
    document.getElementById("sim-query").addEventListener("keydown", e => { if (e.key === "Enter") runStackSimulation(); });
    document.querySelectorAll("[data-sim]").forEach(b => b.addEventListener("click", () => {
      document.getElementById("sim-query").value = b.dataset.sim;
      runStackSimulation();
    }));

    // Pan & drag on map
    const wrapEl = document.getElementById("svg-wrap");
    wrapEl.addEventListener("mousedown", ev => { if (!state.draggingNode) { state.panning = true; state.panStart = { x: ev.clientX - state.pan.x, y: ev.clientY - state.pan.y }; } });
    window.addEventListener("mousemove", ev => {
      if (state.draggingNode) {
        const dx = (ev.clientX - state.draggingNode.startX) / state.zoom, dy = (ev.clientY - state.draggingNode.startY) / state.zoom;
        if (Math.hypot(dx, dy) > 3) state.draggingNode.moved = true;
        const p = state.positions[state.draggingNode.id];
        if (p) { p.x += dx; p.y += dy; state.draggingNode.startX = ev.clientX; state.draggingNode.startY = ev.clientY; renderGraph(); }
      } else if (state.panning) { state.pan.x = ev.clientX - state.panStart.x; state.pan.y = ev.clientY - state.panStart.y; renderGraph(); }
    });
    window.addEventListener("mouseup", () => { state.panning = false; setTimeout(() => { state.draggingNode = null; }, 20); });

    document.getElementById("btn-depth-1").addEventListener("click", () => { state.depth = 1; document.getElementById("btn-depth-1").classList.add("active"); document.getElementById("btn-depth-2").classList.remove("active"); if (state.graph) loadGraph({ nodeId: state.graph.center_id, pushTrail: false }); });
    document.getElementById("btn-depth-2").addEventListener("click", () => { state.depth = 2; document.getElementById("btn-depth-2").classList.add("active"); document.getElementById("btn-depth-1").classList.remove("active"); if (state.graph) loadGraph({ nodeId: state.graph.center_id, pushTrail: false }); });
    document.getElementById("btn-labels").addEventListener("click", ev => { state.showEdgeLabels = !state.showEdgeLabels; ev.currentTarget.classList.toggle("active", state.showEdgeLabels); renderGraph(); });
    document.getElementById("btn-zoom-in").addEventListener("click", () => { state.zoom = Math.min(2.2, state.zoom * 1.18); renderGraph(); });
    document.getElementById("btn-zoom-out").addEventListener("click", () => { state.zoom = Math.max(0.5, state.zoom / 1.18); renderGraph(); });
    document.getElementById("btn-reset-view").addEventListener("click", () => { state.pan = { x: 0, y: 0 }; state.zoom = 1; if (state.graph) { computeLayout(state.graph); renderGraph(); } });

    // Initial boot: show Complete Core Overview
    loadOverview();
  </script>
</body>
</html>
"""


def render_readonly_explorer_html() -> str:
    """Return the self-contained, strictly read-only complete UWG core & live mind-map explorer HTML."""
    return _EXPLORER_HTML

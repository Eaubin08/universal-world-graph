/* UWG Knowledge Explorer V1.22 — Native Tauri/Rust + HTTP Dual-Transport Client
 * - Zero parallel backend logic: consumes UWG V1.19–V1.21 read-only endpoints directly.
 * - Real browser/app history (Alt+Left, Alt+Right, Alt+Up, mouse side buttons, pushState/popstate)
 *   restoring space, folder, selection, view mode (Liste/Cartes/Graphe), filters, page, zoom & pan.
 * - Non-blocking async loading with request cancellation (seq guard + AbortController) & local cache.
 */
(function () {
  "use strict";

  const HAS_TAURI = Boolean(window.__TAURI__ && window.__TAURI__.core && typeof window.__TAURI__.core.invoke === "function");

  const CAT_COLORS = {
    I: "#38bdf8", II: "#818cf8", III: "#34d399", IV: "#f59e0b",
    V: "#ec4899", VI: "#a78bfa", VII: "#22d3ee", VIII: "#10b981"
  };

  const NATURE_META = {
    COMPLETE_NOTION: { icon: "📘", color: "#60a5fa", tag: "t-know", label: "Notion" },
    LAW_OR_EQUATION: { icon: "📐", color: "#34d399", tag: "t-law", label: "Loi / Équation" },
    PROPOSITION: { icon: "💬", color: "#38bdf8", tag: "t-know", label: "Proposition" },
    METHOD_OR_OPERATOR: { icon: "⚙", color: "#818cf8", tag: "t-know", label: "Méthode" },
    PROOF_OR_EVIDENCE: { icon: "✓", color: "#fbbf24", tag: "t-proof", label: "Preuve" },
    MEMORY_OR_SOURCE: { icon: "📚", color: "#a78bfa", tag: "t-mem", label: "Mémoire / Source" },
    LINGUISTIC_FRAGMENT: { icon: "✂", color: "#64748b", tag: "t-trace", label: "Fragment" },
    EXECUTION_TRACE: { icon: "⋯", color: "#475569", tag: "t-trace", label: "Trace" },
    TAXONOMY_META: { icon: "🗂", color: "#64748b", tag: "t-trace", label: "Méta" }
  };

  const TIER_META = {
    ESTABLISHED_CANONICAL: { label: "Établi", cls: "t-est" },
    CONFIRMED_MULTI_EVIDENCE: { label: "Corroboré", cls: "t-conf" },
    CANDIDATE_SINGLE_SIGNAL: { label: "Candidat", cls: "t-cand" },
    UNCLASSIFIED_UNCERTAIN: { label: "Non classé", cls: "t-gap" }
  };

  // In-memory client cache (in Tauri mode, Rust also holds a bounded TTL LRU cache)
  const memCache = new Map();
  let activeAbort = null;
  let loadSeq = 0;

  let rootData = null;
  let taxById = {};
  let kidsByParent = {};
  let expandedSide = new Set();
  let prefs = { favorites: [], recents: [] };
  let currentFolderData = null;
  let currentPreviewObj = null;
  let cy = null;
  let isPopping = false;
  let vpTimer = null;

  let state = {
    space: "universe",      // "universe" | "stack"
    mode: "list",           // "list" | "cards" | "graph"
    tax_id: null,           // open folder (null = 34 roots)
    selected_id: null,      // selected object or folder in right contextual preview
    selected_kind: null,    // "taxonomy" | "object" | null
    opened_obj_id: null,    // if double-clicked into an object's neighborhood
    search_q: "",
    nature: "ALL",
    tier: "ALL",
    sort: "relevance",
    tech: false,
    cross_only: false,
    page: 1,
    stack_q: "",
    zoom: null,
    pan: null
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function cleanTreeName(name) {
    return String(name || "").replace(/^Arbre (de l’|de la |du |des |d’)?/i, "").trim();
  }

  function setLoading(on) {
    document.getElementById("loadingBar").classList.toggle("active", Boolean(on));
  }

  /* ── Dual Transport Layer (Tauri Rust invoke OR Read-Only Loopback HTTP) ── */
  async function invokeTauri(cmd, args) {
    return await window.__TAURI__.core.invoke(cmd, args || {});
  }

  async function fetchJson(url, bypassCache) {
    if (!bypassCache && memCache.has(url)) {
      return memCache.get(url);
    }
    if (activeAbort) {
      try { activeAbort.abort(); } catch (_) {}
    }
    activeAbort = new AbortController();
    const res = await fetch(url, { signal: activeAbort.signal });
    if (!res.ok) throw new Error("HTTP " + res.status + " sur " + url);
    const data = await res.json();
    if (memCache.size > 160) memCache.delete(memCache.keys().next().value);
    memCache.set(url, data);
    return data;
  }

  async function apiTree34(opts, bypassCache) {
    const o = opts || {};
    if (HAS_TAURI) {
      return await invokeTauri("uwg_tree34", {
        taxId: o.tax_id || null,
        page: o.page || 1,
        limit: o.limit || 24,
        nature: o.nature || "ALL",
        tier: o.tier || "ALL",
        includeTechnical: Boolean(o.tech),
        q: o.q || null,
        bypassCache: Boolean(bypassCache)
      });
    }
    const p = new URLSearchParams();
    if (o.tax_id) p.set("tax_id", o.tax_id);
    if (o.page) p.set("page", String(o.page));
    if (o.limit) p.set("limit", String(o.limit));
    if (o.nature && o.nature !== "ALL") p.set("nature", o.nature);
    if (o.tier && o.tier !== "ALL") p.set("tier", o.tier);
    if (o.tech) p.set("include_technical", "1");
    if (o.q) p.set("q", o.q);
    const qs = p.toString();
    return await fetchJson("/v1/obsidia/v120/tree34" + (qs ? "?" + qs : ""), bypassCache);
  }

  async function apiObject(nodeId, bypassCache) {
    if (HAS_TAURI) {
      return await invokeTauri("uwg_object", { nodeId: nodeId, bypassCache: Boolean(bypassCache) });
    }
    return await fetchJson("/v1/obsidia/v120/object?node_id=" + encodeURIComponent(nodeId), bypassCache);
  }

  async function apiSearchObjects(q, page, nature, tech) {
    if (HAS_TAURI) {
      return await invokeTauri("uwg_search_objects", {
        q: q, page: page || 1, pageSize: 24, nature: nature || "ALL", includeTechnical: Boolean(tech)
      });
    }
    const p = new URLSearchParams({ q: q, page: String(page || 1), page_size: "24", nature: nature || "ALL", include_technical: tech ? "1" : "0" });
    return await fetchJson("/v1/obsidia/v120/search-objects?" + p.toString(), false);
  }

  async function apiStackBundle(question) {
    if (HAS_TAURI) {
      return await invokeTauri("uwg_stack_bundle", { question: question });
    }
    const enc = encodeURIComponent(question);
    const v119 = await fetchJson("/v1/semantic/v119/search?q=" + enc + "&limit_qualified=6&limit_rejected=8", false);
    const context_packet = await fetchJson("/v1/obsidia/v120/context-packet?q=" + enc, false);
    const influence = await fetchJson("/v1/obsidia/v120/verify-influence?q=" + enc, false);
    return { v119, context_packet, influence };
  }

  async function loadPrefs() {
    if (HAS_TAURI) {
      prefs = await invokeTauri("prefs_get");
    } else {
      try {
        prefs = JSON.parse(localStorage.getItem("uwg_v122_prefs") || '{"favorites":[],"recents":[]}');
      } catch (_) {
        prefs = { favorites: [], recents: [] };
      }
    }
    renderFavoritesAndRecents();
  }

  async function toggleFavorite(bm) {
    if (HAS_TAURI) {
      prefs = await invokeTauri("prefs_toggle_favorite", { item: bm });
    } else {
      const idx = prefs.favorites.findIndex(x => x.kind === bm.kind && x.id === bm.id);
      if (idx >= 0) prefs.favorites.splice(idx, 1);
      else { prefs.favorites.unshift(bm); prefs.favorites = prefs.favorites.slice(0, 32); }
      try { localStorage.setItem("uwg_v122_prefs", JSON.stringify(prefs)); } catch (_) {}
    }
    renderFavoritesAndRecents();
  }

  async function recordRecent(bm) {
    if (HAS_TAURI) {
      prefs = await invokeTauri("prefs_record_recent", { item: bm });
    } else {
      prefs.recents = prefs.recents.filter(x => !(x.kind === bm.kind && x.id === bm.id));
      prefs.recents.unshift(bm);
      prefs.recents = prefs.recents.slice(0, 16);
      try { localStorage.setItem("uwg_v122_prefs", JSON.stringify(prefs)); } catch (_) {}
    }
    renderFavoritesAndRecents();
  }

  function isFavorite(kind, id) {
    return (prefs.favorites || []).some(x => x.kind === kind && x.id === id);
  }

  /* ── Real History Management (restores path, selection, mode, filters, zoom & pan) ── */
  function snapshot() {
    const s = Object.assign({}, state);
    if (cy && state.space === "universe" && state.mode === "graph") {
      s.zoom = cy.zoom();
      s.pan = Object.assign({}, cy.pan());
    }
    return s;
  }

  function stateUrl(s) {
    const base = window.location.pathname.startsWith("/v122") ? "/v122" : "/";
    const p = new URLSearchParams();
    p.set("space", s.space);
    p.set("mode", s.mode);
    if (s.tax_id) p.set("tax", s.tax_id);
    if (s.opened_obj_id) p.set("open", s.opened_obj_id);
    if (s.selected_id) p.set("sel", s.selected_id);
    if (s.search_q) p.set("q", s.search_q);
    if (s.nature !== "ALL") p.set("nature", s.nature);
    if (s.tier !== "ALL") p.set("tier", s.tier);
    if (s.tech) p.set("tech", "1");
    if (s.cross_only) p.set("cross", "1");
    if (s.page > 1) p.set("page", String(s.page));
    if (s.stack_q) p.set("sq", s.stack_q);
    return base + "?" + p.toString();
  }

  function commitHistory(patch, replace) {
    if (!replace) {
      try { window.history.replaceState(snapshot(), "", stateUrl(state)); } catch (_) {}
    }
    state = Object.assign({}, state, patch);
    if (!("zoom" in patch)) { state.zoom = null; state.pan = null; }
    try {
      if (replace) window.history.replaceState(snapshot(), "", stateUrl(state));
      else window.history.pushState(snapshot(), "", stateUrl(state));
    } catch (_) {}
  }

  async function go(patch, opts) {
    const o = opts || {};
    isPopping = false;
    commitHistory(patch, Boolean(o.replace));
    await renderApp(null, null, Boolean(o.bypassCache));
  }

  /* ── Sidebar Rendering (Favorites, Recents, 8 Categories, 34 Trees, 98 Subdomains) ── */
  function renderFavoritesAndRecents() {
    const favEl = document.getElementById("favoritesList");
    const recEl = document.getElementById("recentsList");
    document.getElementById("favCount").textContent = String((prefs.favorites || []).length);
    document.getElementById("recCount").textContent = String((prefs.recents || []).length);

    favEl.innerHTML = (prefs.favorites || []).length
      ? prefs.favorites.map(b =>
          '<div class="tree-item" data-bm-kind="' + esc(b.kind) + '" data-bm-id="' + esc(b.id) + '">' +
          '<span class="tree-name-wrap"><span>★</span><span class="tree-name">' + esc(b.label) + '</span></span></div>'
        ).join("")
      : '<div class="empty-mini">Cliquez sur ★ dans l\'aperçu pour épingler.</div>';

    recEl.innerHTML = (prefs.recents || []).length
      ? prefs.recents.map(b =>
          '<div class="tree-item" data-bm-kind="' + esc(b.kind) + '" data-bm-id="' + esc(b.id) + '">' +
          '<span class="tree-name-wrap"><span>' + (b.kind === "taxonomy" ? "📁" : "📄") + '</span><span class="tree-name">' + esc(b.label) + '</span></span></div>'
        ).join("")
      : '<div class="empty-mini">Aucun parcours récent.</div>';

    [favEl, recEl].forEach(box => {
      box.querySelectorAll("[data-bm-id]").forEach(el => {
        el.addEventListener("click", () => {
          const k = el.getAttribute("data-bm-kind");
          const id = el.getAttribute("data-bm-id");
          if (k === "taxonomy") {
            expandedSide.add(id);
            go({ space: "universe", tax_id: id, opened_obj_id: null, selected_id: id, selected_kind: "taxonomy", search_q: "", page: 1 });
          } else {
            go({ space: "universe", opened_obj_id: id, selected_id: id, selected_kind: "object", search_q: "" });
          }
        });
      });
    });
  }

  function renderTreeSidebar(filterTxt) {
    if (!rootData) return;
    const f = (filterTxt || "").trim().toLowerCase();
    const cats = {};
    for (const r of (rootData.roots || [])) {
      const ck = (r.category_id || "I") + " · " + (r.category_name || "Arbres");
      if (!cats[ck]) cats[ck] = [];
      cats[ck].push(r);
    }

    function branchHtml(node) {
      const kids = kidsByParent[node.tax_id] || [];
      const readable = node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr;
      const hitSelf = !f || (readable + " " + node.tax_id).toLowerCase().includes(f);
      const kidsRendered = kids.map(branchHtml).filter(Boolean);
      if (!hitSelf && kidsRendered.length === 0) return "";
      const open = expandedSide.has(node.tax_id) || Boolean(f) || (state.tax_id && state.tax_id.startsWith(node.tax_id + "."));
      const active = state.tax_id === node.tax_id && !state.opened_obj_id;
      let h = '<div><div class="tree-item ' + (active ? "active" : "") + '" data-side-tax="' + esc(node.tax_id) + '">';
      h += '<span class="tree-name-wrap">';
      h += '<span class="tree-chev" data-chev="' + esc(node.tax_id) + '">' + (kids.length ? (open ? "▾" : "▸") : "·") + '</span>';
      h += '<span class="tree-name" title="' + esc(node.tax_id + " — " + node.name_fr) + '">' + esc(readable) + '</span></span>';
      h += '<span class="count-pill">' + (node.cumulative_objects || 0).toLocaleString("fr-FR") + '</span></div>';
      if (kids.length) {
        h += '<div class="tree-children ' + (open ? "open" : "") + '">' + kidsRendered.join("") + '</div>';
      }
      h += '</div>';
      return h;
    }

    let out = "";
    for (const [ck, roots] of Object.entries(cats)) {
      const inner = roots.map(branchHtml).filter(Boolean).join("");
      if (!inner) continue;
      out += '<details class="cat-group" open><summary><span>' + esc(ck) + '</span><span class="count-pill">' + roots.length + '</span></summary><div class="cat-body">' + inner + '</div></details>';
    }
    const nav = document.getElementById("treeNav");
    nav.innerHTML = out || '<div class="empty-mini">Aucun domaine trouvé.</div>';

    nav.querySelectorAll("[data-chev]").forEach(el => {
      el.addEventListener("click", ev => {
        ev.stopPropagation();
        const tid = el.getAttribute("data-chev");
        if (expandedSide.has(tid)) expandedSide.delete(tid); else expandedSide.add(tid);
        renderTreeSidebar(document.getElementById("sidebarFilter").value);
      });
    });
    nav.querySelectorAll("[data-side-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-side-tax");
        expandedSide.add(tid);
        const info = taxById[tid];
        if (info) recordRecent({ kind: "taxonomy", id: tid, label: info.depth === 0 ? cleanTreeName(info.name_fr) : info.name_fr, tax_id: tid });
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });
  }

  /* ── Explorer Path Bar ── */
  function renderPathBar(lineage, currentNode, openedObj) {
    const bar = document.getElementById("pathBar");
    const segs = ['<span class="path-seg ' + (!currentNode && !openedObj && !state.search_q ? "current" : "") + '" data-path-root="1">Univers</span>'];
    if (state.search_q) {
      segs.push('<span class="path-sep">›</span><span class="path-seg current">Recherche : ' + esc(state.search_q) + '</span>');
    } else if (currentNode) {
      for (const a of (lineage || [])) {
        segs.push('<span class="path-sep">›</span><span class="path-seg" data-path-tax="' + esc(a.tax_id) + '">' + esc(a.depth === 0 ? cleanTreeName(a.name_fr) : a.name_fr) + '</span>');
      }
      segs.push('<span class="path-sep">›</span><span class="path-seg ' + (!openedObj ? "current" : "") + '" data-path-tax="' + esc(currentNode.tax_id) + '">' + esc(currentNode.depth === 0 ? cleanTreeName(currentNode.name_fr) : currentNode.name_fr) + '</span>');
    }
    if (openedObj) {
      segs.push('<span class="path-sep">›</span><span class="path-seg current">' + esc(openedObj.display_title.slice(0, 48)) + '</span>');
    }
    bar.innerHTML = segs.join("");
    bar.querySelectorAll("[data-path-root]").forEach(el => {
      el.addEventListener("click", () => go({ space: "universe", tax_id: null, opened_obj_id: null, selected_id: null, selected_kind: null, search_q: "", page: 1 }));
    });
    bar.querySelectorAll("[data-path-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-path-tax");
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });

    // Enable/disable Parent button cleanly
    const parentBtn = document.getElementById("btnParent");
    parentBtn.disabled = !(state.opened_obj_id || state.tax_id || state.search_q);
  }

  /* ── Build Unified Explorer Items for List & Cards ── */
  function sortItems(items) {
    const arr = items.slice();
    const s = state.sort || "relevance";
    if (s === "name") {
      arr.sort((a, b) => (a.isFolder === b.isFolder ? a.title.localeCompare(b.title, "fr") : (a.isFolder ? -1 : 1)));
    } else if (s === "connections") {
      arr.sort((a, b) => (b.connections || 0) - (a.connections || 0));
    } else if (s === "nature") {
      arr.sort((a, b) => (a.natureLabel || "").localeCompare(b.natureLabel || "", "fr"));
    }
    return arr;
  }

  function renderExplorerItems(items) {
    const sorted = sortItems(items);
    const listBody = document.getElementById("listBody");
    const cardsGrid = document.getElementById("cardsGrid");

    if (sorted.length === 0) {
      listBody.innerHTML = "";
      cardsGrid.innerHTML = "";
      document.getElementById("emptyTitle").textContent = state.search_q ? "Aucun résultat trouvé" : "Dossier vide pour ce filtre";
      document.getElementById("emptyMessage").textContent = state.search_q
        ? "La recherche « " + state.search_q + " » ne correspond à aucun objet qualifié. Aucune notion par défaut n'a été ouverte."
        : "Aucun objet ne correspond aux filtres actuels. Essayez d'élargir le filtre Nature ou d'activer « Technique ».";
      document.getElementById("emptyState").classList.add("visible");
      return;
    }
    document.getElementById("emptyState").classList.remove("visible");

    // 1. LIST VIEW (File-Explorer table)
    listBody.innerHTML = sorted.map(it => {
      const sel = state.selected_id === it.id;
      const tier = TIER_META[it.tier] || { label: it.tier || "—", cls: "t-conf" };
      return '<tr class="' + (sel ? "selected" : "") + '" data-item-kind="' + esc(it.kind) + '" data-item-id="' + esc(it.id) + '">' +
        '<td><div class="row-title-cell">' +
          '<span class="row-icon" style="background:' + it.accent + '22;color:' + it.accent + '">' + it.icon + '</span>' +
          '<div><div class="row-main-name">' + esc(it.title) + '</div>' +
          (it.subNote ? '<div class="row-sub-note">' + esc(it.subNote) + '</div>' : '') + '</div>' +
        '</div></td>' +
        '<td><span class="tag ' + it.natureTag + '">' + esc(it.natureLabel) + '</span></td>' +
        '<td class="muted">' + esc(it.domainLabel || "—") + '</td>' +
        '<td><span class="tag ' + tier.cls + '">' + esc(tier.label) + '</span></td>' +
        '<td style="text-align:right;font-weight:700;color:#cfe0ff;">' + (it.connections != null ? it.connections.toLocaleString("fr-FR") : "—") + '</td>' +
      '</tr>';
    }).join("");

    // 2. CARDS VIEW (V1.12 / V1.13 .gcard aesthetic)
    cardsGrid.innerHTML = sorted.map(it => {
      const sel = state.selected_id === it.id;
      const tier = TIER_META[it.tier] || { label: it.tier || "—", cls: "t-conf" };
      return '<div class="gcard ' + (sel ? "selected" : "") + '" style="--card-accent:' + it.accent + '" data-item-kind="' + esc(it.kind) + '" data-item-id="' + esc(it.id) + '">' +
        '<div class="gcard-head">' +
          '<div class="gcard-title">' + it.icon + ' ' + esc(it.title) + '</div>' +
          '<span class="gcard-count">' + (it.countBadge || (it.connections != null ? it.connections + " liens" : "")) + '</span>' +
        '</div>' +
        '<div class="gcard-desc">' + esc(it.description || it.subNote || "Double-cliquez pour explorer.") + '</div>' +
        (it.formula ? '<div class="math-panel" style="font-size:0.73rem;padding:5px 7px;">' + esc(it.formula) + '</div>' : '') +
        '<div class="gcard-foot">' +
          '<span class="tag ' + it.natureTag + '">' + esc(it.natureLabel) + '</span>' +
          '<span class="tag ' + tier.cls + '">' + esc(tier.label) + '</span>' +
        '</div>' +
      '</div>';
    }).join("");

    // Bind single click = contextual preview, double-click = open!
    [listBody, cardsGrid].forEach(container => {
      container.querySelectorAll("[data-item-id]").forEach(el => {
        el.addEventListener("click", async () => {
          const k = el.getAttribute("data-item-kind");
          const id = el.getAttribute("data-item-id");
          state.selected_kind = k;
          state.selected_id = id;
          container.querySelectorAll(".selected").forEach(x => x.classList.remove("selected"));
          el.classList.add("selected");
          commitHistory({ selected_kind: k, selected_id: id }, true);
          if (k === "taxonomy") renderTaxonomyPreview(taxById[id]);
          else await loadAndRenderObjectPreview(id);
        });
        el.addEventListener("dblclick", () => {
          const k = el.getAttribute("data-item-kind");
          const id = el.getAttribute("data-item-id");
          if (k === "taxonomy") {
            expandedSide.add(id);
            const info = taxById[id];
            if (info) recordRecent({ kind: "taxonomy", id: id, label: info.depth === 0 ? cleanTreeName(info.name_fr) : info.name_fr, tax_id: id });
            go({ space: "universe", tax_id: id, opened_obj_id: null, selected_id: id, selected_kind: "taxonomy", search_q: "", page: 1 });
          } else {
            go({ space: "universe", opened_obj_id: id, selected_id: id, selected_kind: "object", search_q: "" });
          }
        });
      });
    });
  }

  /* ── Integrated Dynamic Graph (Cytoscape.js local, non-imposed) ── */
  function ensureCy() {
    if (cy) return cy;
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
            "font-size": "10.5px",
            "font-weight": "700",
            "text-valign": "bottom",
            "text-halign": "center",
            "text-margin-y": "6px",
            "text-wrap": "wrap",
            "text-max-width": "125px",
            "text-background-color": "#070b16",
            "text-background-opacity": 0.8,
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
          selector: "node[selected = 1]",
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
            "opacity": 0.82,
            "label": "data(label)",
            "font-size": "8.5px",
            "color": "#93c5fd",
            "text-rotation": "autorotate",
            "text-background-color": "#070b16",
            "text-background-opacity": 0.72
          }
        }
      ]
    });

    cy.on("tap", "node", async evt => {
      const d = evt.target.data();
      if (d.itemKind === "taxonomy") {
        state.selected_kind = "taxonomy"; state.selected_id = d.itemId;
        renderTaxonomyPreview(taxById[d.itemId]);
      } else if (d.itemKind === "object") {
        state.selected_kind = "object"; state.selected_id = d.itemId;
        await loadAndRenderObjectPreview(d.itemId);
      }
    });

    cy.on("dbltap", "node", evt => {
      const d = evt.target.data();
      if (d.itemKind === "taxonomy") {
        expandedSide.add(d.itemId);
        go({ space: "universe", tax_id: d.itemId, opened_obj_id: null, selected_id: d.itemId, selected_kind: "taxonomy", search_q: "", page: 1 });
      } else if (d.itemKind === "object") {
        go({ space: "universe", opened_obj_id: d.itemId, selected_id: d.itemId, selected_kind: "object", search_q: "" });
      }
    });

    cy.on("pan zoom", () => {
      if (isPopping || state.mode !== "graph") return;
      clearTimeout(vpTimer);
      vpTimer = setTimeout(() => {
        try { window.history.replaceState(snapshot(), "", stateUrl(state)); } catch (_) {}
      }, 220);
    });
    return cy;
  }

  function renderGraphElements(elements, layoutName, savedZoom, savedPan) {
    const g = ensureCy();
    g.resize();
    g.elements().remove();
    g.add(elements);
    const chosen = layoutName || "cose";
    const opts = chosen === "circle"
      ? { name: "circle", padding: 36, animate: false }
      : { name: "cose", padding: 40, animate: false, randomize: true, idealEdgeLength: 95, nodeRepulsion: 8000 };
    const lay = g.layout(opts);
    lay.one("layoutstop", () => {
      g.resize();
      if (savedZoom != null && savedPan && typeof savedPan.x === "number") {
        g.zoom(savedZoom);
        g.pan(savedPan);
      } else {
        g.fit(undefined, 38);
      }
      window.__uwgCyNodes = g.nodes().length;
    });
    lay.run();
    requestAnimationFrame(() => {
      g.resize();
      if (!(savedZoom != null && savedPan && typeof savedPan.x === "number")) {
        g.fit(undefined, 38);
      }
      window.__uwgCyNodes = g.nodes().length;
    });
  }

  /* ── Right Contextual Preview (Taxonomy Folder OR Knowledge Object) ── */
  function renderTaxonomyPreview(node) {
    if (!node) return;
    const favOn = isFavorite("taxonomy", node.tax_id);
    const kids = kidsByParent[node.tax_id] || [];
    const bridges = ((currentFolderData && currentFolderData.transversal_bridges) || (rootData && rootData.transversal_bridges) || [])
      .filter(b => b.source_tax_id === node.tax_id || b.target_tax_id === node.tax_id || b.source_tree === node.tree_id || b.target_tree === node.tree_id)
      .slice(0, 6);
    const maths = (currentFolderData && currentFolderData.node && currentFolderData.node.tax_id === node.tax_id)
      ? (currentFolderData.mathematical_representations || []) : [];

    document.getElementById("previewBody").innerHTML =
      '<div class="preview-card">' +
      '<h3>📁 ' + esc(node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr) + '</h3>' +
      '<div><span class="tag t-know">' + (node.cumulative_objects || 0).toLocaleString("fr-FR") + ' objets</span>' +
      '<span class="tag ' + (node.origin_status === "HISTORICAL_CANONICAL" ? "t-est" : "t-conf") + '">' + (node.origin_status === "HISTORICAL_CANONICAL" ? "Arbre fondateur" : "Sous-domaine Tree34") + '</span></div>' +
      '<p class="muted" style="margin:8px 0 4px;">' + esc(node.definition_fr || "Domaine de l'ossature Tree34.") + '</p>' +
      '<div class="action-row">' +
        '<button class="btn-accent" id="actOpenTax">Ouvrir</button>' +
        '<button class="mini-btn" id="actGraphTax">Graphe</button>' +
        '<button class="mini-btn" id="actFavTax">' + (favOn ? "★ Retirer favori" : "☆ Favori") + '</button>' +
        '<button class="mini-btn" id="actStackTax">→ Stack Obsidia</button>' +
      '</div></div>' +

      (kids.length ? '<div class="preview-card"><h4>Sous-domaines (' + kids.length + ')</h4>' +
        kids.slice(0, 10).map(k => '<div class="link-row" data-prev-tax="' + esc(k.tax_id) + '"><b>📁 ' + esc(k.name_fr) + '</b> <span class="muted">(' + (k.cumulative_objects || 0).toLocaleString("fr-FR") + ')</span></div>').join("") + '</div>' : '') +

      (maths.length ? '<div class="preview-card"><h4>Représentations mathématiques</h4>' +
        maths.slice(0, 4).map(m => '<div class="link-row" data-prev-obj="' + esc(m.node_id) + '"><b>' + esc(m.title) + '</b><div class="math-panel" style="margin-top:4px;">' + esc(m.formula) + '</div></div>').join("") + '</div>' : '') +

      (bridges.length ? '<div class="preview-card"><h4>Ponts vers d\'autres arbres</h4>' +
        bridges.map(b => {
          const targetId = (b.source_tax_id === node.tax_id || b.source_tree === node.tree_id) ? b.target_tax_id : b.source_tax_id;
          const targetName = targetId === b.target_tax_id ? b.target_name : b.source_name;
          return '<div class="link-row" data-prev-tax="' + esc(targetId) + '"><b>⇄ ' + esc(targetName) + '</b> <span class="tag t-conf">' + esc(b.bridge_type) + '</span><div class="muted">' + esc(b.justification) + '</div></div>';
        }).join("") + '</div>' : '') +

      '<details class="fold-box"><summary>Détails techniques (identifiant &amp; statut)</summary><div class="fold-content muted">ID : <code>' + esc(node.tax_id) + '</code> · Profondeur : ' + node.depth + ' · Couche : ' + esc(node.layer || "V1.18") + ' · Origine : ' + esc(node.origin_status) + '</div></details>';

    document.getElementById("actOpenTax").addEventListener("click", () => {
      expandedSide.add(node.tax_id);
      go({ space: "universe", tax_id: node.tax_id, opened_obj_id: null, selected_id: node.tax_id, selected_kind: "taxonomy", search_q: "", page: 1 });
    });
    document.getElementById("actGraphTax").addEventListener("click", () => {
      go({ space: "universe", tax_id: node.tax_id, opened_obj_id: null, mode: "graph", selected_id: node.tax_id, selected_kind: "taxonomy" });
    });
    document.getElementById("actFavTax").addEventListener("click", async () => {
      await toggleFavorite({ kind: "taxonomy", id: node.tax_id, label: node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr, tax_id: node.tax_id });
      renderTaxonomyPreview(node);
    });
    document.getElementById("actStackTax").addEventListener("click", () => {
      go({ space: "stack", stack_q: node.name_fr });
    });
    bindPreviewLinks();
  }

  async function loadAndRenderObjectPreview(nodeId) {
    try {
      const det = await apiObject(nodeId, false);
      if (det.status !== "OK") return;
      currentPreviewObj = det;
      renderObjectPreview(det);
    } catch (err) {
      if (err && err.name === "AbortError") return;
      document.getElementById("previewBody").innerHTML = '<div class="preview-card"><h3>Erreur de chargement</h3><p class="muted">' + esc(err) + '</p></div>';
    }
  }

  function renderObjectPreview(det) {
    const nm = NATURE_META[det.semantic_nature] || NATURE_META.COMPLETE_NOTION;
    const favOn = isFavorite("object", det.id);
    const rels = det.relations || [];
    const crossRels = rels.filter(r => r.is_cross_tree);
    const sup = det.documenting_support || { proofs: [], sources: [], memories: [], traces: [] };

    function foldSupport(label, arr) {
      if (!arr || arr.length === 0) return "";
      return '<details class="fold-box"><summary>' + label + ' (' + arr.length + ')</summary><div class="fold-content">' +
        arr.map(s => '<div class="link-row" data-prev-obj="' + esc(s.id) + '"><b>' + esc(s.title) + '</b><div class="muted">' + esc(s.kind) + '</div></div>').join("") +
        '</div></details>';
    }

    const taxChips = (det.taxonomy_attachments || []).length
      ? det.taxonomy_attachments.map(t => {
          const tm = TIER_META[t.verification_tier] || { label: t.verification_tier, cls: "t-cand" };
          return '<button class="preset-chip" data-prev-tax="' + esc(t.tax_id) + '">' + esc(t.name_fr) + ' · ' + esc(tm.label) + '</button>';
        }).join("")
      : '<span class="tag t-gap">Non classé / Incertain (aucun rattachement forcé)</span>';

    document.getElementById("previewBody").innerHTML =
      '<div class="preview-card">' +
      '<h3>' + nm.icon + ' ' + esc(det.display_title) + '</h3>' +
      (det.is_title_gap ? '<div class="tag t-gap" style="margin-bottom:6px;">Intitulé incomplet dans la source — aucun sens inventé</div>' : '') +
      '<div><span class="tag ' + nm.tag + '">' + esc(det.nature_fr) + '</span>' +
      (det.domain ? '<span class="tag t-conf">' + esc(det.domain) + '</span>' : '') + '</div>' +
      '<p class="muted" style="margin:8px 0 4px;">' + esc(det.definition_or_excerpt || "Aucune description textuelle déclarée.") + '</p>' +
      '<div class="action-row">' +
        '<button class="btn-accent" id="actOpenObj">Ouvrir</button>' +
        '<button class="mini-btn" id="actRelObj">Relations (' + rels.length + ')</button>' +
        '<button class="mini-btn" id="actGraphObj">Graphe</button>' +
        '<button class="mini-btn" id="actFavObj">' + (favOn ? "★ Favori" : "☆ Favori") + '</button>' +
        '<button class="mini-btn" id="actStackObj">→ Stack Obsidia</button>' +
      '</div></div>' +

      (det.mathematical_representation
        ? '<div class="preview-card"><h4>Représentation mathématique</h4><div class="math-panel">' + esc(det.mathematical_representation.formula) + '</div>' +
          (det.mathematical_representation.params ? '<div class="muted" style="margin-top:5px;">Paramètres : <code>' + esc(JSON.stringify(det.mathematical_representation.params)) + '</code></div>' : '') + '</div>'
        : '') +

      '<div class="preview-card"><h4>Conditions de validité</h4>' +
      (det.conditions && det.conditions.declared_in_canonical
        ? '<ul style="margin:4px 0 0 16px;padding:0;font-size:0.79rem;">' + det.conditions.items.map(c => '<li>' + esc(c) + '</li>').join("") + '</ul>'
        : '<span class="muted">Aucune condition explicitement déclarée.</span>') + '</div>' +

      '<div class="preview-card"><h4>Arbres &amp; Sous-domaines</h4><div class="preset-row">' + taxChips + '</div></div>' +

      '<div class="preview-card" id="previewRelationsCard"><h4>Connexions (' + rels.length + (crossRels.length ? ' · ' + crossRels.length + ' inter-arbres' : '') + ')</h4>' +
      (rels.length
        ? rels.slice(0, 10).map(r =>
            '<div class="link-row" data-prev-obj="' + esc(r.neighbor_id) + '">' +
            '<div><b>' + esc(r.neighbor_title) + '</b> ' + (r.is_cross_tree ? '<span class="tag t-est">⇄ ' + esc(r.neighbor_trees.join(", ")) + '</span>' : '') + '</div>' +
            '<div class="muted">' + (r.direction === "OUTGOING" ? "→" : "←") + ' ' + esc(r.predicate) + ' · ' + esc(r.neighbor_nature_fr) + '</div></div>'
          ).join("")
        : '<span class="muted">Aucune relation canonique directe.</span>') + '</div>' +

      '<div class="preview-card"><h4>Documentation associée (séparée)</h4>' +
      (foldSupport("Preuves", sup.proofs) + foldSupport("Sources", sup.sources) + foldSupport("Mémoires", sup.memories) + foldSupport("Traces", sup.traces) || '<span class="muted">Aucun lien support direct.</span>') +
      '<details class="fold-box"><summary>Détails techniques &amp; Provenance</summary><div class="fold-content"><div class="code-pre">' + esc(JSON.stringify({ id: det.id, kind: det.kind, title_status: det.title_status, provenance: det.provenance }, null, 2)) + '</div></div></details></div>';

    document.getElementById("actOpenObj").addEventListener("click", () => {
      recordRecent({ kind: "object", id: det.id, label: det.display_title, tax_id: (det.taxonomy_attachments[0] || {}).tax_id || null });
      go({ space: "universe", opened_obj_id: det.id, selected_id: det.id, selected_kind: "object", search_q: "" });
    });
    document.getElementById("actRelObj").addEventListener("click", () => {
      const card = document.getElementById("previewRelationsCard");
      if (card) card.scrollIntoView({ behavior: "smooth" });
    });
    document.getElementById("actGraphObj").addEventListener("click", () => {
      recordRecent({ kind: "object", id: det.id, label: det.display_title, tax_id: (det.taxonomy_attachments[0] || {}).tax_id || null });
      go({ space: "universe", opened_obj_id: det.id, selected_id: det.id, selected_kind: "object", mode: "graph" });
    });
    document.getElementById("actFavObj").addEventListener("click", async () => {
      await toggleFavorite({ kind: "object", id: det.id, label: det.display_title, tax_id: (det.taxonomy_attachments[0] || {}).tax_id || null });
      renderObjectPreview(det);
    });
    document.getElementById("actStackObj").addEventListener("click", () => {
      const q = det.is_title_gap ? (det.domain || det.kind) : det.display_title;
      go({ space: "stack", stack_q: q });
    });
    bindPreviewLinks();
  }

  function bindPreviewLinks() {
    const body = document.getElementById("previewBody");
    body.querySelectorAll("[data-prev-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-prev-tax");
        expandedSide.add(tid);
        const info = taxById[tid];
        if (info) recordRecent({ kind: "taxonomy", id: tid, label: info.depth === 0 ? cleanTreeName(info.name_fr) : info.name_fr, tax_id: tid });
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });
    body.querySelectorAll("[data-prev-obj]").forEach(el => {
      el.addEventListener("click", () => {
        const oid = el.getAttribute("data-prev-obj");
        go({ space: "universe", opened_obj_id: oid, selected_id: oid, selected_kind: "object", search_q: "" });
      });
    });
  }

  /* ── Main Render Pipeline ── */
  function syncUIControls() {
    document.getElementById("tabUniverse").classList.toggle("active", state.space === "universe");
    document.getElementById("tabStack").classList.toggle("active", state.space === "stack");
    document.getElementById("spaceUniverse").classList.toggle("active", state.space === "universe");
    document.getElementById("spaceStack").classList.toggle("active", state.space === "stack");

    const inUni = state.space === "universe";
    document.getElementById("explorerAddressRow").style.display = inUni ? "flex" : "none";

    document.getElementById("modeList").classList.toggle("active", state.mode === "list");
    document.getElementById("modeCards").classList.toggle("active", state.mode === "cards");
    document.getElementById("modeGraph").classList.toggle("active", state.mode === "graph");

    document.getElementById("viewList").classList.toggle("active", state.mode === "list");
    document.getElementById("viewCards").classList.toggle("active", state.mode === "cards");
    document.getElementById("viewGraph").classList.toggle("active", state.mode === "graph");

    document.getElementById("searchInput").value = state.search_q || "";
    document.getElementById("filterNature").value = state.nature || "ALL";
    document.getElementById("filterTier").value = state.tier || "ALL";
    document.getElementById("sortSelect").value = state.sort || "relevance";
    document.getElementById("chkTech").checked = Boolean(state.tech);
    document.getElementById("btnCrossFilter").classList.toggle("active", Boolean(state.cross_only));
    if (state.stack_q) document.getElementById("stackInput").value = state.stack_q;
    document.getElementById("stackTransportPill").textContent = HAS_TAURI
      ? "Runtime : Rust/Tauri natif (cache LRU) · Lecture seule"
      : "Mode : Lecture seule HTTP · Zéro simulation Brody";
  }

  function setPager(pag, summaryTxt) {
    document.getElementById("statusFooter").textContent = summaryTxt;
    const prev = document.getElementById("btnPagePrev");
    const next = document.getElementById("btnPageNext");
    const lbl = document.getElementById("pageLabel");
    if (!pag) {
      prev.disabled = true; next.disabled = true; lbl.textContent = "Page 1/1";
      return;
    }
    prev.disabled = !pag.has_prev;
    next.disabled = !pag.has_next;
    lbl.textContent = "Page " + pag.page + "/" + Math.max(1, pag.total_pages);
  }

  async function renderUniverse(savedZoom, savedPan, bypassCache, mySeq) {
    // Case A: Opened a specific object -> show its neighborhood as Explorer rows + Graph + Preview
    if (state.opened_obj_id) {
      const det = await apiObject(state.opened_obj_id, bypassCache);
      if (mySeq !== loadSeq) return;
      if (det.status !== "OK") {
        renderExplorerItems([]);
        return;
      }
      currentPreviewObj = det;
      const primaryTax = (det.taxonomy_attachments || [])[0];
      const taxNode = primaryTax ? taxById[primaryTax.tax_id] : (state.tax_id ? taxById[state.tax_id] : null);
      renderPathBar([], taxNode, det);
      document.getElementById("centerTitle").textContent = det.display_title;
      document.getElementById("centerSubtitle").textContent = det.nature_fr + " · " + (det.relations || []).length + " connexions canoniques";

      const rels = (det.relations || []).filter(r => !state.cross_only || r.is_cross_tree);
      const items = rels.map(r => {
        const nm = NATURE_META[r.neighbor_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          isFolder: false,
          kind: "object",
          id: r.neighbor_id,
          title: r.neighbor_title,
          subNote: (r.direction === "OUTGOING" ? "→ " : "← ") + r.predicate,
          natureLabel: r.neighbor_nature_fr,
          natureTag: nm.tag,
          icon: nm.icon,
          accent: r.is_cross_tree ? "#22d3ee" : nm.color,
          domainLabel: r.is_cross_tree ? "⇄ " + r.neighbor_trees.join(", ") : (r.semantic_domain || "—"),
          tier: r.is_cross_tree ? "ESTABLISHED_CANONICAL" : "CONFIRMED_MULTI_EVIDENCE",
          connections: null,
          countBadge: r.is_cross_tree ? "Inter-arbres" : r.predicate
        };
      });
      renderExplorerItems(items);
      renderObjectPreview(det);
      setPager(null, items.length + " voisin(s) directs pour « " + det.display_title.slice(0, 42) + " »");

      if (state.mode === "graph") {
        const nm = NATURE_META[det.semantic_nature] || NATURE_META.COMPLETE_NOTION;
        const els = [{ data: { id: "obj-" + det.id, itemKind: "object", itemId: det.id, label: det.display_title.slice(0, 48), color: nm.color, size: 42, shape: "ellipse", selected: 1 } }];
        const seen = new Set(["obj-" + det.id]);
        for (const r of rels.slice(0, 20)) {
          const nid = "obj-" + r.neighbor_id;
          const rnm = NATURE_META[r.neighbor_nature] || NATURE_META.COMPLETE_NOTION;
          if (!seen.has(nid)) {
            seen.add(nid);
            els.push({ data: { id: nid, itemKind: "object", itemId: r.neighbor_id, label: (r.is_cross_tree ? "⇄ " : "") + r.neighbor_title.slice(0, 40), color: r.is_cross_tree ? "#22d3ee" : rnm.color, size: r.is_cross_tree ? 30 : 24, shape: "ellipse", selected: 0 } });
          }
          els.push({ data: { id: "e-" + r.edge_id, source: r.direction === "OUTGOING" ? "obj-" + det.id : nid, target: r.direction === "OUTGOING" ? nid : "obj-" + det.id, label: r.predicate, color: r.is_cross_tree ? "#22d3ee" : "#64748b", width: r.is_cross_tree ? 2.5 : 1.3, lineStyle: "solid" } });
        }
        renderGraphElements(els, "cose", savedZoom, savedPan);
      }
      return;
    }

    // Case B: Exhaustive Search across all 208,346 qualified objects
    if (state.search_q) {
      const res = await apiSearchObjects(state.search_q, state.page, state.nature, state.tech);
      if (mySeq !== loadSeq) return;
      renderPathBar([], null, null);
      document.getElementById("centerTitle").textContent = "Résultats pour « " + state.search_q + " »";
      const pag = res.pagination || { page: 1, total_pages: 1, total_matching: 0 };
      document.getElementById("centerSubtitle").textContent = pag.total_matching + " objet(s) trouvé(s) dans le patrimoine qualifié";

      const items = (res.items || []).map(o => {
        const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          isFolder: false, kind: "object", id: o.id, title: o.title,
          subNote: o.excerpt || "", description: o.excerpt || "",
          formula: o.formula || "",
          natureLabel: o.nature_fr, natureTag: nm.tag, icon: nm.icon, accent: nm.color,
          domainLabel: o.primary_tax_id ? ((taxById[o.primary_tax_id] || {}).name_fr || o.primary_tax_id) : (o.domain || "—"),
          tier: o.verification_tier, connections: null, countBadge: o.primary_tax_id || o.nature_fr
        };
      });
      renderExplorerItems(items);
      setPager(pag, pag.total_matching + " résultat(s) · Page " + pag.page + "/" + Math.max(1, pag.total_pages));

      if (state.mode === "graph" && items.length > 0) {
        const els = [{ data: { id: "qroot", itemKind: "none", label: "Recherche : " + state.search_q, color: "#38bdf8", size: 38, shape: "round-rectangle", selected: 1 } }];
        for (const it of items) {
          els.push({ data: { id: "obj-" + it.id, itemKind: "object", itemId: it.id, label: it.title.slice(0, 42), color: it.accent, size: 24, shape: "ellipse", selected: state.selected_id === it.id ? 1 : 0 } });
          els.push({ data: { id: "qe-" + it.id, source: "qroot", target: "obj-" + it.id, label: it.natureLabel, color: it.accent, width: 1.4, lineStyle: "solid" } });
        }
        renderGraphElements(els, "cose", savedZoom, savedPan);
      }
      return;
    }

    // Case C: Inside a Tree34 folder or sub-domain
    if (state.tax_id) {
      const data = await apiTree34({ tax_id: state.tax_id, page: state.page, limit: 24, nature: state.nature, tier: state.tier, tech: state.tech }, bypassCache);
      if (mySeq !== loadSeq) return;
      currentFolderData = data;
      const node = data.node;
      renderPathBar(data.lineage, node, null);
      document.getElementById("centerTitle").textContent = node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr;
      document.getElementById("centerSubtitle").textContent = (node.definition_fr || "Sous-domaine Tree34").slice(0, 140);

      const folderItems = (data.children || []).map(ch => ({
        isFolder: true, kind: "taxonomy", id: ch.tax_id, title: ch.name_fr,
        subNote: ch.definition_fr ? ch.definition_fr.slice(0, 90) : "Sous-domaine Tree34",
        description: ch.definition_fr || "",
        natureLabel: "Sous-domaine", natureTag: "t-know", icon: "📁",
        accent: CAT_COLORS[ch.category_id] || "#38bdf8",
        domainLabel: ch.tax_id, tier: "CONFIRMED_MULTI_EVIDENCE",
        connections: ch.cumulative_objects || 0,
        countBadge: (ch.cumulative_objects || 0).toLocaleString("fr-FR") + " objets"
      }));

      const objItems = (data.sample_qualified_objects || []).map(o => {
        const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          isFolder: false, kind: "object", id: o.id, title: o.title,
          subNote: o.formula ? "Formule : " + o.formula : (o.excerpt || "").slice(0, 90),
          description: o.excerpt || "", formula: o.formula || "",
          natureLabel: o.nature_fr, natureTag: nm.tag, icon: nm.icon, accent: nm.color,
          domainLabel: o.domain || node.tax_id, tier: o.verification_tier,
          connections: o.connections_count != null ? o.connections_count : 0,
          countBadge: (o.connections_count || 0) + " liens"
        };
      });

      const combined = state.page === 1 ? folderItems.concat(objItems) : objItems;
      renderExplorerItems(combined);
      setPager(data.pagination, (data.pagination.total_matching || 0).toLocaleString("fr-FR") + " objet(s) qualifiés · " + folderItems.length + " sous-domaine(s)");

      if (state.selected_kind === "object" && state.selected_id) {
        await loadAndRenderObjectPreview(state.selected_id);
      } else {
        renderTaxonomyPreview(node);
      }

      if (state.mode === "graph") {
        const els = [{ data: { id: node.tax_id, itemKind: "taxonomy", itemId: node.tax_id, label: node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr, color: "#38bdf8", size: 44, shape: "round-rectangle", selected: 1 } }];
        const added = new Set([node.tax_id]);
        if (!state.cross_only) {
          for (const ch of (data.children || [])) {
            added.add(ch.tax_id);
            els.push({ data: { id: ch.tax_id, itemKind: "taxonomy", itemId: ch.tax_id, label: ch.name_fr, color: "#0ea5e9", size: 34, shape: "round-rectangle", selected: 0 } });
            els.push({ data: { id: "ch-" + ch.tax_id, source: node.tax_id, target: ch.tax_id, label: "sous-domaine", color: "#38bdf8", width: 2, lineStyle: "solid" } });
          }
          for (const o of (data.sample_qualified_objects || []).slice(0, 18)) {
            const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
            els.push({ data: { id: "obj-" + o.id, itemKind: "object", itemId: o.id, label: o.title.slice(0, 42), color: nm.color, size: o.formula ? 28 : 22, shape: o.ui_layer === "PROOF" ? "diamond" : "ellipse", selected: state.selected_id === o.id ? 1 : 0 } });
            els.push({ data: { id: "oe-" + o.id, source: node.tax_id, target: "obj-" + o.id, label: o.nature_fr, color: nm.color, width: 1.3, lineStyle: "solid" } });
          }
        }
        for (const b of (data.transversal_bridges || []).slice(0, 8)) {
          const otherTid = (b.source_tax_id === node.tax_id || b.source_tree === node.tree_id) ? b.target_tax_id : b.source_tax_id;
          const otherName = otherTid === b.target_tax_id ? b.target_name : b.source_name;
          if (!added.has(otherTid)) {
            added.add(otherTid);
            els.push({ data: { id: otherTid, itemKind: "taxonomy", itemId: otherTid, label: "⇄ " + otherName, color: "#22d3ee", size: 34, shape: "round-rectangle", selected: 0 } });
          }
          els.push({ data: { id: "br-" + b.bridge_id, source: node.tax_id, target: otherTid, label: b.bridge_type, color: "#22d3ee", width: 2.3, lineStyle: b.verification_status === "VERIFIED_BY_CANONICAL_DATA" ? "solid" : "dashed" } });
        }
        renderGraphElements(els, "cose", savedZoom, savedPan);
      }
      return;
    }

    // Case D: Root — 34 Founding Trees
    currentFolderData = null;
    renderPathBar([], null, null);
    document.getElementById("centerTitle").textContent = "Univers de la connaissance — 34 Arbres fondateurs";
    document.getElementById("centerSubtitle").textContent = "Explorez les 34 arbres et leurs 98 sous-domaines comme des dossiers · un clic = aperçu, double-clic = ouvrir";

    const rootItems = (rootData.roots || []).map(r => {
      const accent = CAT_COLORS[r.category_id] || "#38bdf8";
      return {
        isFolder: true, kind: "taxonomy", id: r.tax_id,
        title: cleanTreeName(r.name_fr),
        subNote: (r.definition_fr || "").slice(0, 95),
        description: r.definition_fr || "",
        natureLabel: "Arbre fondateur", natureTag: "t-est", icon: "📁",
        accent: accent, domainLabel: r.category_name || r.category_id,
        tier: "ESTABLISHED_CANONICAL", connections: r.cumulative_objects || 0,
        countBadge: (r.cumulative_objects || 0).toLocaleString("fr-FR") + " objets"
      };
    });
    renderExplorerItems(rootItems);
    setPager(null, "34 arbres fondateurs · " + (rootData.total_taxonomy_nodes - 34) + " sous-domaines · " + (rootData.transversal_bridges || []).filter(b => b.verification_status === "VERIFIED_BY_CANONICAL_DATA").length + " ponts transversaux vérifiés");

    if (state.selected_kind === "taxonomy" && state.selected_id && taxById[state.selected_id]) {
      renderTaxonomyPreview(taxById[state.selected_id]);
    } else {
      const cov = rootData.honest_coverage || {};
      const tiers = cov.by_best_verification_tier || {};
      document.getElementById("previewBody").innerHTML =
        '<div class="preview-card"><h3>Bienvenue dans le World Graph</h3>' +
        '<p class="muted">Chaque dossier correspond à l\'un des 34 arbres fondateurs et se déplie en sous-domaines, disciplines et notions vérifiées.</p>' +
        '<div><span class="tag t-est">Établis &amp; Corroborés : ' + ((tiers.ESTABLISHED_CANONICAL || 0) + (tiers.CONFIRMED_MULTI_EVIDENCE || 0)).toLocaleString("fr-FR") + '</span>' +
        '<span class="tag t-cand">Candidats : ' + (tiers.CANDIDATE_SINGLE_SIGNAL || 0).toLocaleString("fr-FR") + '</span>' +
        '<span class="tag t-gap">Inconnus : ' + (cov.unclassified_uncertain_honest || 0).toLocaleString("fr-FR") + '</span></div></div>' +
        '<div class="preview-card"><h4>Ponts inter-arbres de référence</h4>' +
        (rootData.transversal_bridges || []).slice(0, 6).map(b =>
          '<div class="link-row" data-prev-tax="' + esc(b.source_tax_id) + '"><b>' + esc(b.source_name) + ' ⇄ ' + esc(b.target_name) + '</b><div class="muted">' + esc(b.justification) + '</div></div>'
        ).join("") + '</div>';
      bindPreviewLinks();
    }

    if (state.mode === "graph") {
      const els = (rootData.roots || []).map(r => ({
        data: {
          id: r.tax_id, itemKind: "taxonomy", itemId: r.tax_id,
          label: cleanTreeName(r.name_fr), color: CAT_COLORS[r.category_id] || "#38bdf8",
          size: Math.max(26, Math.min(48, 22 + Math.log10((r.cumulative_objects || 1) + 1) * 7)),
          shape: "ellipse", selected: state.selected_id === r.tax_id ? 1 : 0
        }
      }));
      const seenE = new Set();
      for (const b of (rootData.transversal_bridges || [])) {
        const s = "T" + String(b.source_tree).padStart(2, "0");
        const t = "T" + String(b.target_tree).padStart(2, "0");
        if (s === t || seenE.has(s + ">" + t)) continue;
        seenE.add(s + ">" + t);
        els.push({ data: { id: "rb-" + b.bridge_id, source: s, target: t, label: b.bridge_type, color: "#38bdf8", width: 2, lineStyle: b.verification_status === "VERIFIED_BY_CANONICAL_DATA" ? "solid" : "dashed" } });
      }
      renderGraphElements(els, "circle", savedZoom, savedPan);
    }
  }

  /* ── Space 2: Stack Obsidia ── */
  async function renderStack(question, mySeq) {
    const q = (question || "").trim();
    const out = document.getElementById("stackResults");
    if (!q) return;
    out.innerHTML = '<div class="preview-card"><h3>Analyse en cours sur UWG V1.19 × Obsidia V1.20...</h3><p class="muted">Interrogation en lecture seule (aucune simulation Brody).</p></div>';
    const bundle = await apiStackBundle(q);
    if (mySeq !== loadSeq) return;

    const v19 = bundle.v119 || {};
    const ctx = bundle.context_packet || {};
    const infl = bundle.influence || {};
    const intent = (v19.pipeline && v19.pipeline["1_intention"]) || {};
    const taxScope = (v19.pipeline && v19.pipeline["3_taxonomy_scope"]) || {};
    const sep = infl.three_stage_separation || {};
    const ab = infl.consumer_influence_verification || {};
    const diff = ab.causal_ablation_diff || {};
    const locks = (infl.lock_diagnosis && infl.lock_diagnosis.locks) || [];
    const mathReps = (ctx.obsidia_contracts && ctx.obsidia_contracts.mathematical_representations) || [];

    out.innerHTML =
      '<div class="honest-bar"><b>Distinction P1 vs Brody :</b> ' +
      'Adaptateurs P1 existants (<code>CAP-ORCH-01</code>, <code>CAP-CTX-01</code>/B6, <code>CAP-COMP-01</code>) : ' +
      '<span class="tag ' + (ab.real_consumer_utilization_proven ? "t-est" : "t-cand") + '">' + (ab.real_consumer_utilization_proven ? "Influence causale PROUVÉE en direct" : "P1 non monté") + '</span> · ' +
      'Moteur conversationnel Brody (<code>MEGA11</code>) : <span class="tag t-mem">Non raccordé (USED_IN_REASONING = 0 · aucune simulation)</span></div>' +

      '<div class="chain-grid">' +
      '<div class="chain-step"><div class="chain-kicker">1 · Intention &amp; 2 · Tree34</div>' +
      '<div><span class="tag t-conf">' + esc(intent.intention || "GENERAL_INQUIRY") + '</span>' +
      (ab.cap_orch_01 ? '<span class="tag t-est">CAP-ORCH-01 : ' + esc(ab.cap_orch_01.intent_category) + '</span>' : '') + '</div>' +
      '<p class="muted" style="margin:2px 0;">' + esc(intent.description_fr || "") + '</p>' +
      '<div class="preset-row">' + ((taxScope.matched_disciplines || []).map(d =>
        '<button class="preset-chip" data-st-tax="' + esc(d.tax_id) + '">📁 ' + esc(d.name_fr) + '</button>'
      ).join("") || '<span class="muted">Aucune discipline spécifique.</span>') + '</div></div>' +

      '<div class="chain-step"><div class="chain-kicker">3 · Sélection sémantique</div>' +
      '<div class="metric-trio">' +
        '<div class="metric-cell"><span class="muted">Consultés</span><b>' + (sep["1_CONSULTATION_retrieved_count"] || 0) + '</b></div>' +
        '<div class="metric-cell"><span class="muted">Qualifiés</span><b style="color:var(--green)">' + (sep["2_SELECTION_qualified_for_premise_count"] || 0) + '</b></div>' +
        '<div class="metric-cell"><span class="muted">Rejetés</span><b style="color:var(--amber)">' + (sep["2_SELECTION_rejected_as_irrelevant_count"] || 0) + '</b></div>' +
      '</div>' +
      ((v19.qualified_for_premise || []).map(u =>
        '<div class="link-row" data-st-obj="' + esc(u.id) + '"><b>' + esc(u.reconstructed_title) + '</b>' +
        '<div><span class="tag ' + (u.semantic_nature === "LAW_OR_EQUATION" ? "t-law" : "t-know") + '">' + esc(u.semantic_nature) + '</span><span class="tag t-conf">QUALIFIED_FOR_PREMISE</span></div>' +
        (u.formula ? '<div class="math-panel" style="margin-top:4px;padding:4px 7px;font-size:0.74rem;">' + esc(u.formula) + '</div>' : '') + '</div>'
      ).join("") || '<p class="muted">Aucune prémisse qualifiée (abstention honnête).</p>') +
      '<details class="fold-box"><summary>Afficher les objets rejetés (' + (v19.rejected_as_irrelevant || []).length + ')</summary><div class="fold-content">' +
      ((v19.rejected_as_irrelevant || []).map(r =>
        '<div class="link-row" data-st-obj="' + esc(r.id) + '"><b>' + esc(r.reconstructed_title) + '</b> <span class="tag t-gap">' + esc(r.rejection_code) + '</span><div class="muted">' + esc(r.rejection_reason_fr) + '</div></div>'
      ).join("") || '<span class="muted">Aucun rejet listé.</span>') + '</div></details></div>' +

      '<div class="chain-step"><div class="chain-kicker">4 · Relations, Formules &amp; Lacunes</div>' +
      ((v19.pertinent_relations_and_chains || []).map(p => {
        if (p.steps) {
          return '<div class="link-row">' + p.steps.map(s => '<button class="preset-chip" data-st-obj="' + esc(s.id) + '">' + esc(s.title.slice(0, 36)) + '</button>').join(" → ") + '</div>';
        }
        return '<div class="link-row"><button class="preset-chip" data-st-obj="' + esc(p.source_id) + '">' + esc(p.source_title) + '</button> → <button class="preset-chip" data-st-obj="' + esc(p.target_id) + '">' + esc(p.target_title) + '</button></div>';
      }).join("") || '<span class="muted">Pas de chaîne multi-étapes directe.</span>') +
      (mathReps.length ? mathReps.map(m => '<div class="math-panel">' + esc(m.title + " → " + m.formula) + '</div>').join("") : '') +
      '<details class="fold-box" open><summary>Lacunes &amp; Diagnostic de verrou (' + esc(infl.lock_diagnosis ? infl.lock_diagnosis.primary_lock_owner : "") + ')</summary><div class="fold-content">' +
      ((v19.missing_gaps || []).map(g => '<div class="link-row" style="border-color:var(--red);"><b>' + esc(g.concept_id) + '</b> <span class="tag t-gap">' + esc(g.gap_status) + '</span><div class="muted">' + esc(g.gap_label_fr) + '</div></div>').join("") || '<span class="tag t-est">Aucune lacune canonique bloquante</span>') +
      locks.map(l => '<div class="muted" style="margin-top:4px;">• <b>' + esc(l.lock_owner) + '</b> : ' + esc(l.detail_fr) + '</div>').join("") + '</div></details></div>' +

      '<div class="chain-step"><div class="chain-kicker">5 · Transmission P1 &amp; 6 · Résultat observé</div>' +
      '<div class="metric-trio">' +
        '<div class="metric-cell"><span class="muted">États B6 Δ</span><b style="color:var(--accent)">+' + (diff.packet_state_delta || 0) + '</b></div>' +
        '<div class="metric-cell"><span class="muted">Inconnues B6 Δ</span><b style="color:var(--amber)">+' + (diff.packet_unknowns_delta || 0) + '</b></div>' +
        '<div class="metric-cell"><span class="muted">Unités influentes</span><b style="color:var(--green)">' + (diff.influenced_unit_ids_count || 0) + '</b></div>' +
      '</div>' +
      '<div class="code-pre">' + esc(((ab.consumer_rendered_sources_preview || []).concat(ab.consumer_rendered_qualification_preview || [])).join("\n") || "Abstention ou adaptateurs P1 non montés.") + '</div></div>' +
      '</div>';

    out.querySelectorAll("[data-st-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-st-tax");
        expandedSide.add(tid);
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });
    out.querySelectorAll("[data-st-obj]").forEach(el => {
      el.addEventListener("click", () => {
        const oid = el.getAttribute("data-st-obj");
        go({ space: "universe", opened_obj_id: oid, selected_id: oid, selected_kind: "object", search_q: "" });
      });
    });
  }

  async function renderApp(savedZoom, savedPan, bypassCache) {
    loadSeq += 1;
    const mySeq = loadSeq;
    syncUIControls();
    renderTreeSidebar(document.getElementById("sidebarFilter").value);
    setLoading(true);
    try {
      if (state.space === "stack") {
        await renderStack(state.stack_q, mySeq);
      } else {
        await renderUniverse(savedZoom, savedPan, bypassCache, mySeq);
      }
    } catch (err) {
      if (err && err.name === "AbortError") return;
      window.__uwgV122LastError = String(err && err.stack ? err.stack : err);
      console.error("UWG V1.22 error:", err);
      document.getElementById("statusFooter").textContent = "Erreur : " + String(err);
    } finally {
      if (mySeq === loadSeq) setLoading(false);
    }
  }

  function parseInitialState() {
    const p = new URLSearchParams(window.location.search);
    return {
      space: p.get("space") === "stack" ? "stack" : "universe",
      mode: ["list", "cards", "graph"].includes(p.get("mode")) ? p.get("mode") : "list",
      tax_id: p.get("tax") || null,
      opened_obj_id: p.get("open") || null,
      selected_id: p.get("sel") || p.get("open") || p.get("tax") || null,
      selected_kind: p.get("open") ? "object" : (p.get("tax") ? "taxonomy" : null),
      search_q: p.get("q") || "",
      nature: p.get("nature") || "ALL",
      tier: p.get("tier") || "ALL",
      sort: "relevance",
      tech: p.get("tech") === "1",
      cross_only: p.get("cross") === "1",
      page: Math.max(1, parseInt(p.get("page") || "1", 10) || 1),
      stack_q: p.get("sq") || "",
      zoom: null,
      pan: null
    };
  }

  async function boot() {
    if (HAS_TAURI) {
      document.getElementById("govBadge").textContent = "Rust/Tauri · Lecture seule · KX108";
    }
    rootData = await apiTree34({}, false);
    taxById = {};
    kidsByParent = {};
    for (const n of (rootData.all_nodes || [])) {
      taxById[n.tax_id] = n;
      if (n.parent_id) {
        if (!kidsByParent[n.parent_id]) kidsByParent[n.parent_id] = [];
        kidsByParent[n.parent_id].push(n);
      }
    }
    await loadPrefs();

    // Navigation & view controls
    const goHome = () => go({ space: "universe", tax_id: null, opened_obj_id: null, selected_id: null, selected_kind: null, search_q: "", page: 1 });
    document.getElementById("btnHomeBrand").addEventListener("click", goHome);
    document.getElementById("btnHome").addEventListener("click", goHome);
    document.getElementById("btnEmptyHome").addEventListener("click", goHome);
    document.getElementById("btnBack").addEventListener("click", () => window.history.back());
    document.getElementById("btnFwd").addEventListener("click", () => window.history.forward());
    document.getElementById("btnParent").addEventListener("click", () => {
      if (state.opened_obj_id) {
        const pTax = (currentPreviewObj && currentPreviewObj.taxonomy_attachments && currentPreviewObj.taxonomy_attachments[0])
          ? currentPreviewObj.taxonomy_attachments[0].tax_id : state.tax_id;
        go({ space: "universe", tax_id: pTax || null, opened_obj_id: null, selected_id: pTax || null, selected_kind: pTax ? "taxonomy" : null, page: 1 });
      } else if (state.search_q) {
        goHome();
      } else if (state.tax_id && taxById[state.tax_id] && taxById[state.tax_id].parent_id) {
        const pid = taxById[state.tax_id].parent_id;
        go({ space: "universe", tax_id: pid, opened_obj_id: null, selected_id: pid, selected_kind: "taxonomy", page: 1 });
      } else {
        goHome();
      }
    });
    document.getElementById("btnRefresh").addEventListener("click", async () => {
      memCache.clear();
      if (HAS_TAURI) await invokeTauri("uwg_clear_cache");
      await renderApp(null, null, true);
    });

    document.getElementById("tabUniverse").addEventListener("click", () => go({ space: "universe" }));
    document.getElementById("tabStack").addEventListener("click", () => go({ space: "stack" }));

    document.querySelectorAll(".mode-pill").forEach(btn => {
      btn.addEventListener("click", () => go({ space: "universe", mode: btn.getAttribute("data-mode") }));
    });
    document.getElementById("btnBackToList").addEventListener("click", () => go({ space: "universe", mode: "list" }));

    document.getElementById("btnSearch").addEventListener("click", () => {
      const q = document.getElementById("searchInput").value.trim();
      go({ space: "universe", search_q: q, opened_obj_id: null, tax_id: q ? null : state.tax_id, page: 1 });
    });
    document.getElementById("searchInput").addEventListener("keydown", e => {
      if (e.key === "Enter") document.getElementById("btnSearch").click();
    });
    document.getElementById("sidebarFilter").addEventListener("input", e => renderTreeSidebar(e.target.value));
    document.getElementById("filterNature").addEventListener("change", e => go({ nature: e.target.value, page: 1 }));
    document.getElementById("filterTier").addEventListener("change", e => go({ tier: e.target.value, page: 1 }));
    document.getElementById("sortSelect").addEventListener("change", e => go({ sort: e.target.value }, { replace: true }));
    document.getElementById("chkTech").addEventListener("change", e => go({ tech: e.target.checked, page: 1 }));
    document.getElementById("btnCrossFilter").addEventListener("click", () => go({ cross_only: !state.cross_only }));
    document.getElementById("btnPagePrev").addEventListener("click", () => go({ page: Math.max(1, state.page - 1) }));
    document.getElementById("btnPageNext").addEventListener("click", () => go({ page: state.page + 1 }));

    // Graph toolbar
    document.getElementById("btnGraphZoomIn").addEventListener("click", () => { if (cy) cy.zoom({ level: cy.zoom() * 1.25, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } }); });
    document.getElementById("btnGraphZoomOut").addEventListener("click", () => { if (cy) cy.zoom({ level: cy.zoom() * 0.8, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } }); });
    document.getElementById("btnGraphFit").addEventListener("click", () => { if (cy) cy.fit(undefined, 36); });
    document.getElementById("btnGraphExpand").addEventListener("click", () => {
      if (state.selected_kind === "object" && state.selected_id) {
        go({ space: "universe", opened_obj_id: state.selected_id, mode: "graph" });
      } else if (state.selected_kind === "taxonomy" && state.selected_id) {
        go({ space: "universe", tax_id: state.selected_id, opened_obj_id: null, mode: "graph" });
      }
    });

    // Stack Obsidia controls
    document.getElementById("btnStackRun").addEventListener("click", () => {
      const q = document.getElementById("stackInput").value.trim();
      if (q) go({ space: "stack", stack_q: q });
    });
    document.getElementById("stackInput").addEventListener("keydown", e => {
      if (e.key === "Enter") document.getElementById("btnStackRun").click();
    });
    document.querySelectorAll("#stackPresets .preset-chip").forEach(btn => {
      btn.addEventListener("click", () => {
        const q = btn.getAttribute("data-q");
        document.getElementById("stackInput").value = q;
        go({ space: "stack", stack_q: q });
      });
    });

    // Keyboard shortcuts (File Explorer ergonomics: Alt+Left, Alt+Right, Alt+Up)
    window.addEventListener("keydown", e => {
      if (e.altKey && e.key === "ArrowLeft") { e.preventDefault(); window.history.back(); }
      else if (e.altKey && e.key === "ArrowRight") { e.preventDefault(); window.history.forward(); }
      else if (e.altKey && e.key === "ArrowUp") { e.preventDefault(); document.getElementById("btnParent").click(); }
    });

    window.addEventListener("popstate", async ev => {
      isPopping = true;
      try {
        const st = ev.state || parseInitialState();
        state = Object.assign({}, state, st);
        await renderApp(st.zoom, st.pan, false);
      } finally {
        isPopping = false;
      }
    });

    state = parseInitialState();
    commitHistory({}, true);
    await renderApp(null, null, false);
  }

  window.addEventListener("DOMContentLoaded", boot);
})();

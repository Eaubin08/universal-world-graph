/* UWG Knowledge Explorer V1.22.1 — Authentic V1.12/V1.13 Visual Restoration + Tree34 Explorer
 * Zero onerror hacks, direct relative asset loading, synchronized Tree34 folders <-> Visual Constellation/Mind-Map SVG <-> Inspector.
 */
(function () {
  "use strict";

  const HAS_TAURI = Boolean(window.__TAURI__ && window.__TAURI__.core && typeof window.__TAURI__.core.invoke === "function");
  const PREFS_KEY = "uwg_explorer_v122_prefs";
  const CACHE_TTL_MS = 120000;
  const memCache = new Map();

  const CAT_COLORS = {
    I: "#38bdf8",
    II: "#818cf8",
    III: "#34d399",
    IV: "#fbbf24",
    V: "#f472b6",
    VI: "#a78bfa",
    VII: "#22d3ee",
    VIII: "#fb923c",
    CAT_1: "#38bdf8",
    CAT_2: "#818cf8",
    CAT_3: "#34d399",
    CAT_4: "#fbbf24",
    CAT_5: "#f472b6",
    CAT_6: "#a78bfa",
    CAT_7: "#22d3ee",
    CAT_8: "#fb923c"
  };

  function getRootCategories() {
    if (!rootData) return [];
    const seen = new Map();
    for (const r of (rootData.roots || [])) {
      const cid = String(r.category_id || "I");
      if (!seen.has(cid)) {
        seen.set(cid, {
          id: cid,
          label_fr: cid + " · " + (r.category_name || "Arbres"),
          name_only: r.category_name || "Arbres",
          trees: []
        });
      }
      seen.get(cid).trees.push(r);
    }
    return Array.from(seen.values());
  }

  const NATURE_META = {
    COMPLETE_NOTION: { icon: "📘", tag: "t-know", color: "#38bdf8", label: "Notion" },
    PROPOSITION: { icon: "💬", tag: "t-know", color: "#60a5fa", label: "Proposition" },
    LAW_OR_EQUATION: { icon: "📐", tag: "t-law", color: "#34d399", label: "Loi / Équation" },
    METHOD_OR_OPERATOR: { icon: "⚙", tag: "t-know", color: "#818cf8", label: "Méthode" },
    PROOF_OR_EVIDENCE: { icon: "✓", tag: "t-proof", color: "#fbbf24", label: "Preuve" },
    MEMORY_OR_LANDMARK: { icon: "◷", tag: "t-mem", color: "#a78bfa", label: "Mémoire" },
    LINGUISTIC_FRAGMENT: { icon: "¶", tag: "t-trace", color: "#94a3b8", label: "Fragment" },
    TECHNICAL_TRACE: { icon: "▣", tag: "t-trace", color: "#64748b", label: "Trace technique" }
  };

  const TIER_META = {
    ESTABLISHED_CANONICAL: { label: "Établi", cls: "t-est" },
    CONFIRMED_MULTI_EVIDENCE: { label: "Corroboré", cls: "t-conf" },
    CANDIDATE_SINGLE_SIGNAL: { label: "Candidat", cls: "t-cand" },
    UNCLASSIFIED_HONEST: { label: "Inconnu", cls: "t-gap" }
  };

  let rootData = null;
  let taxById = {};
  let kidsByParent = {};
  let expandedSide = new Set(["T11", "T11.1"]);
  let prefs = { favorites: [], recents: [] };
  let currentFolderData = null;
  let currentPreviewObj = null;
  let loadSeq = 0;
  let isPopping = false;

  // V1.12 / V1.13 Live SVG Mind-Map interactive state
  let mapState = {
    nodes: [],
    edges: [],
    centerId: null,
    positions: {},
    pan: { x: 0, y: 0 },
    zoom: 1,
    showLabels: true,
    draggingNode: null,
    panning: false,
    panStart: { x: 0, y: 0 }
  };

  let state = {
    space: "universe",
    mode: "visual",          // Default = rich V1.12/V1.13 visual view! ("visual" | "cards" | "list")
    macro_group: "families", // "families" (8 categories) | "trees" (34 trees)
    tax_id: null,
    opened_obj_id: null,
    selected_id: null,
    selected_kind: null,
    search_q: "",
    nature: "ALL",
    tier: "ALL",
    sort: "relevance",
    tech: false,
    cross_only: false,
    page: 1,
    stack_q: ""
  };

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtNum(n) {
    return typeof n === "number" ? n.toLocaleString("fr-FR") : "—";
  }

  function shortLabel(text, maxLen) {
    const s = String(text || "");
    const lim = maxLen || 26;
    return s.length > lim ? s.slice(0, lim - 1) + "…" : s;
  }

  function cleanTreeName(name) {
    return String(name || "").replace(/^Arbre (du |de la |de l'|des |d')/i, "").trim() || String(name || "");
  }

  function setLoading(on) {
    const el = document.getElementById("loadingBar");
    if (el) el.classList.toggle("active", Boolean(on));
  }

  /* ── Dual Transport: Tauri Native Rust IPC OR Read-Only Loopback HTTP ── */
  async function invokeTauri(cmd, args) {
    return window.__TAURI__.core.invoke(cmd, args || {});
  }

  async function cachedFetch(key, fetcher, bypassCache) {
    if (!bypassCache && memCache.has(key)) {
      const hit = memCache.get(key);
      if (Date.now() - hit.ts < CACHE_TTL_MS) return hit.data;
    }
    const data = await fetcher();
    memCache.set(key, { ts: Date.now(), data });
    if (memCache.size > 160) memCache.delete(memCache.keys().next().value);
    return data;
  }

  async function apiTree34(opts, bypass) {
    const p = opts || {};
    const key = "tree34:" + JSON.stringify(p);
    return cachedFetch(key, async () => {
      if (HAS_TAURI) {
        return invokeTauri("uwg_tree34", {
          taxId: p.tax_id || null,
          page: p.page || 1,
          limit: p.limit || 24,
          nature: p.nature || "ALL",
          tier: p.tier || "ALL",
          includeTechnical: Boolean(p.tech),
          bypassCache: Boolean(bypass)
        });
      }
      const qs = new URLSearchParams();
      if (p.tax_id) qs.set("tax_id", p.tax_id);
      qs.set("page", String(p.page || 1));
      qs.set("limit", String(p.limit || 24));
      if (p.nature && p.nature !== "ALL") qs.set("nature", p.nature);
      if (p.tier && p.tier !== "ALL") qs.set("tier", p.tier);
      if (p.tech) qs.set("include_technical", "1");
      const r = await fetch("/v1/obsidia/v120/tree34?" + qs.toString());
      return r.json();
    }, bypass);
  }

  async function apiObject(nodeId, bypass) {
    return cachedFetch("obj:" + nodeId, async () => {
      if (HAS_TAURI) {
        return invokeTauri("uwg_object", { nodeId: nodeId, bypassCache: Boolean(bypass) });
      }
      const r = await fetch("/v1/obsidia/v120/object?node_id=" + encodeURIComponent(nodeId));
      return r.json();
    }, bypass);
  }

  async function apiSearchObjects(q, page, nature, tech) {
    const key = "search:" + q + ":" + page + ":" + nature + ":" + tech;
    return cachedFetch(key, async () => {
      if (HAS_TAURI) {
        return invokeTauri("uwg_search_objects", {
          query: q,
          page: page || 1,
          pageSize: 24,
          nature: nature || "ALL",
          includeTechnical: Boolean(tech)
        });
      }
      const qs = new URLSearchParams({
        q: q,
        page: String(page || 1),
        page_size: "24",
        nature: nature || "ALL",
        include_technical: tech ? "1" : "0"
      });
      const r = await fetch("/v1/obsidia/v120/search-objects?" + qs.toString());
      return r.json();
    }, false);
  }

  async function apiStackBundle(question) {
    return cachedFetch("stack:" + question, async () => {
      if (HAS_TAURI) {
        return invokeTauri("uwg_stack_bundle", { question: question });
      }
      const enc = encodeURIComponent(question);
      const [v119, ctx, infl] = await Promise.all([
        fetch("/v1/semantic/v119/search?q=" + enc).then(r => r.json()),
        fetch("/v1/obsidia/v120/context-packet?q=" + enc).then(r => r.json()),
        fetch("/v1/obsidia/v120/verify-influence?q=" + enc).then(r => r.json())
      ]);
      return { v119: v119, context_packet: ctx, influence: infl };
    }, false);
  }

  async function apiStackScope(opts, bypass) {
    const p = opts || {};
    const key = "stackscope:" + JSON.stringify(p);
    return cachedFetch(key, async () => {
      if (HAS_TAURI) {
        return invokeTauri("uwg_stack_scope", {
          organ: p.organ || "ALL",
          integration: p.integration || "ALL",
          taxId: p.tax_id || null,
          question: p.question || null,
          bypassCache: Boolean(bypass)
        });
      }
      const qs = new URLSearchParams({
        organ: p.organ || "ALL",
        integration: p.integration || "ALL"
      });
      if (p.tax_id) qs.set("tax_id", p.tax_id);
      if (p.question) qs.set("q", p.question);
      const r = await fetch("/v1/obsidia/v122/stack-scope?" + qs.toString());
      return r.json();
    }, bypass);
  }

  /* ── V1.37 Independent Apprentissage Autonome Workspace & Live Cross-Space Refresh ── */
  let learningPollTimer = null;
  let learningAutoRefresh = true;
  let lastWorldGraphRevToken = null;
  let worldGraphDirty = false;
  let selectedReportCampaignId = null;
  let founderMinDiskSyncedOnce = false;

  async function apiLearningStatus() {
    if (HAS_TAURI) {
      return invokeTauri("uwg_learning_status", {});
    }
    const r = await fetch("/v1/obsidia/v137/learning/status", { cache: "no-store" });
    return r.json();
  }

  async function apiV139ConsolidationStatus() {
    if (HAS_TAURI) {
      return invokeTauri("uwg_v139_consolidation_status", {});
    }
    const r = await fetch("/v1/obsidia/v139/consolidation-status", { cache: "no-store" });
    return r.json();
  }

  async function apiV139Tree34Deepening() {
    if (HAS_TAURI) {
      return invokeTauri("uwg_v139_tree34_deepening", {});
    }
    const r = await fetch("/v1/obsidia/v139/tree34-deepening", { cache: "no-store" });
    return r.json();
  }

  async function apiLearningReport(campaignId) {
    if (HAS_TAURI) {
      return invokeTauri("uwg_learning_report", { campaignId: campaignId || null });
    }
    const qs = campaignId ? "?campaign_id=" + encodeURIComponent(campaignId) : "";
    const r = await fetch("/v1/obsidia/v137/learning/report" + qs, { cache: "no-store" });
    return r.json();
  }

  async function apiLearningCampaignControl(payload) {
    if (HAS_TAURI) {
      return invokeTauri("uwg_learning_campaign_control", { payload: payload });
    }
    const r = await fetch("/v1/obsidia/v137/learning/campaign", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload || {})
    });
    return r.json();
  }

  function stopLearningPolling() {
    if (learningPollTimer) {
      clearInterval(learningPollTimer);
      learningPollTimer = null;
    }
  }

  function ensureLearningPolling() {
    stopLearningPolling();
    if (!learningAutoRefresh || state.space !== "learning") return;
    learningPollTimer = setInterval(() => {
      if (state.space !== "learning") {
        stopLearningPolling();
        return;
      }
      refreshLearningWorkspace();
    }, 2000);
  }

  function downloadTextFile(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType || "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }

  function formatDurationFr(secs) {
    const s = Math.max(0, Math.round(Number(secs || 0)));
    if (s >= 3600) {
      const h = Math.floor(s / 3600);
      const m = Math.floor((s % 3600) / 60);
      return m > 0 ? (h + "h " + m + "min") : (h + "h");
    }
    if (s >= 60) {
      const m = Math.floor(s / 60);
      const r = s % 60;
      return r > 0 ? (m + "min " + r + "s") : (m + "min");
    }
    return s + " s";
  }

  const COMPREHENSION_CAT_META = {
    VERROU_LEVE: { label: "VERROU LEVÉ", cls: "t-est", border: "#34d399" },
    RETRO_REEVALUATION: { label: "RÉTRO-RÉÉVALUATION", cls: "t-est", border: "#22d3ee" },
    NOUVELLE_CONNAISSANCE: { label: "NOUVELLE CONNAISSANCE", cls: "t-conf", border: "#38bdf8" },
    RELATION_CREEE: { label: "PONT / RELATION", cls: "t-conf", border: "#a78bfa" },
    CORROBORATION: { label: "CORROBORATION", cls: "t-est", border: "#10b981" },
    CONTRADICTION_OU_MANQUE: { label: "MANQUE / REFUS / HOLD", cls: "t-cand", border: "#f59e0b" },
    USAGE_ORGANE: { label: "ORGANE NATIF", cls: "t-mem", border: "#818cf8" },
    CONVERGENCE: { label: "CONVERGENCE HONNÊTE", cls: "t-cand", border: "#38bdf8" },
    RATTACHEMENT_ARBRE: { label: "RATTACHEMENT TREE34", cls: "t-conf", border: "#34d399" },
    NOTION_EXAMINEE: { label: "CAMPAGNE / EXAMEN", cls: "t-conf", border: "#64748b" }
  };

  function renderComprehensionJournalHtml(entries) {
    const list = entries || [];
    return '' +
      '<div class="chain-step" style="border-color:rgba(56,189,248,0.75);margin-bottom:12px;">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px;">' +
          '<div class="chain-kicker" style="margin:0;">📖 Journal de compréhension en direct (' + list.length + ' groupes) — Cliquable vers le World Graph</div>' +
          '<span class="muted" style="font-size:0.72rem;">Intitulés intelligibles · Répétitions regroupées sans perte · Clic = ouvrir la fiche</span>' +
        '</div>' +
        (list.slice(0, 14).map(e => {
          const cm = COMPREHENSION_CAT_META[e.category] || COMPREHENSION_CAT_META.NOTION_EXAMINEE;
          const tlist = (e.tree_ids || []).slice(0, 3);
          const repCnt = Number(e.repeat_count || 1);
          const gDets = e.grouped_details || [];
          return '<div class="link-row" style="cursor:default;border-left:3px solid ' + cm.border + ';padding-left:8px;margin-bottom:5px;">' +
            '<div class="link-target" style="flex-wrap:wrap;gap:6px;">' +
              '<span><code style="color:#93c5fd;font-size:0.71rem;">' + esc(String(e.at || "").slice(11, 19)) + '</code> ' +
                '<span class="tag ' + cm.cls + '" style="font-size:0.67rem;">' + esc(cm.label) + '</span> ' +
                (repCnt > 1 ? '<span class="meta-pill" style="border-color:rgba(56,189,248,0.5);">×' + fmtNum(repCnt) + ' regroupés</span> ' : '') +
                '<b>' + esc(e.headline_fr || "") + '</b></span>' +
              '<span style="display:flex;gap:4px;flex-wrap:wrap;">' +
                (e.unit_id ? '<button class="starter-chip" data-lrn-open-wg="' + esc(e.unit_id) + '">🌐 Ouvrir la fiche</button>' : '') +
                (e.related_unit_id ? '<button class="starter-chip" data-lrn-open-wg="' + esc(e.related_unit_id) + '">🔗 Acquis lié</button>' : '') +
                tlist.map(tid => '<button class="starter-chip" data-lrn-open-tax="' + esc(tid) + '">📁 ' + esc(tid) + '</button>').join("") +
              '</span>' +
            '</div>' +
            '<div class="muted" style="font-size:0.74rem;line-height:1.45;margin-top:2px;">' + esc(e.detail_fr || "") + '</div>' +
            (gDets.length ? ('<details style="margin-top:3px;"><summary class="muted" style="font-size:0.7rem;cursor:pointer;">Voir les traces détaillées (' + repCnt + ' occurrences)</summary>' +
              gDets.slice(0, 4).map(d => '<div class="muted" style="font-size:0.7rem;padding:2px 0;"><code>' + esc(String(d.at || "").slice(11, 19)) + '</code> ' + esc(d.headline_fr || "") + '</div>').join("") +
            '</details>') : '') +
          '</div>';
        }).join("") || '<div class="muted" style="font-size:0.76rem;">Lancez une campagne pour suivre en direct chaque connaissance extraite, chaque verrou levé et chaque pont vérifié.</div>') +
      '</div>';
  }

  function renderLearningFinalReportHtml(rep) {
    if (!rep) {
      return '<div class="chain-step"><div class="chain-kicker">Rapport de campagne (Mes campagnes)</div>' +
        '<p class="muted" style="font-size:0.78rem;">Aucun rapport final généré pour le moment. Lancez une campagne (durée choisie ou volume) pour produire automatiquement son rapport complet.</p></div>';
    }
    const m = rep.metrics || {};
    const d = rep.deltas || {};
    const initS = rep.initial_snapshot || {};
    const finS = rep.final_snapshot || {};
    const newUnits = rep.newly_acquired_units || [];
    const retroImps = rep.retroactive_improvements || [];
    const gov = rep.governance || {};
    const sep6 = rep.six_way_epistemic_separation || {
      parcouru: m.items_examined || 0,
      extrait: m.propositions_extracted || 0,
      corrobore: m.corroborations_verified || 0,
      calcule: 0,
      integre: (m.real_units_acquired || 0) + (m.locks_lifted || 0) + (m.bridges_created || 0),
      utilise_brody: 0
    };
    const byTree = rep.by_tree_delta || {};
    const byDom = rep.by_domain_delta || {};
    const tm = rep.timers || { wall_elapsed_s: rep.elapsed_seconds || 0, active_work_s: rep.elapsed_seconds || 0, idle_sleep_s: 0, paused_s: 0 };
    const stg = rep.storage_growth || null;
    const isRealRep = Boolean((m.items_examined || 0) >= 50 || (rep.target_max_duration_s || 0) >= 60 || (rep.elapsed_seconds || 0) >= 30);
    return '' +
      '<div class="chain-step" style="border-color:rgba(52,211,153,0.7);">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px;">' +
          '<div class="chain-kicker" style="margin:0;">📄 Rapport (' + (isRealRep ? 'CAMPAGNE RÉELLE' : 'ÉCHANTILLON / TEST') + ') · ' + esc(rep.campaign_id) + '</div>' +
          '<div style="display:flex;gap:5px;">' +
            '<button class="starter-chip" data-lrn-export-json="' + esc(rep.campaign_id) + '">⬇ Export JSON</button>' +
            '<button class="starter-chip" data-lrn-export-md="' + esc(rep.campaign_id) + '">⬇ Export Markdown</button>' +
          '</div>' +
        '</div>' +
        '<div class="pill-row" style="margin-bottom:8px;">' +
          '<span class="tag t-est">' + esc(rep.status) + '</span>' +
          '<span class="meta-pill">Écoulé : ' + esc(formatDurationFr(tm.wall_elapsed_s != null ? tm.wall_elapsed_s : rep.elapsed_seconds)) + '</span>' +
          '<span class="meta-pill">Actif : ' + esc(formatDurationFr(tm.active_work_s)) + '</span>' +
          '<span class="meta-pill">Veille : ' + esc(formatDurationFr(tm.idle_sleep_s)) + '</span>' +
          '<span class="meta-pill">Pause : ' + esc(formatDurationFr(tm.paused_s)) + '</span>' +
          (stg && stg.campaign_growth_mb != null ? '<span class="meta-pill">Croissance UWG : +' + esc(stg.campaign_growth_mb) + ' Mo</span>' : '') +
          '<span class="meta-pill">Réseau ext. : ' + fmtNum(gov.external_network_attempts || 0) + '</span>' +
        '</div>' +
        '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-bottom:8px;">' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(148,163,184,0.2);font-size:0.73rem;"><b>Parcouru :</b> ' + fmtNum(sep6.parcouru) + '</div>' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(56,189,248,0.35);font-size:0.73rem;"><b>Extrait :</b> ' + fmtNum(sep6.extrait) + '</div>' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(52,211,153,0.4);font-size:0.73rem;"><b>Corroboré :</b> ' + fmtNum(sep6.corrobore) + '</div>' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(167,139,250,0.35);font-size:0.73rem;"><b>Calculé :</b> ' + fmtNum(sep6.calcule) + '</div>' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(34,211,238,0.4);font-size:0.73rem;"><b>Intégré (dérivé) :</b> ' + fmtNum(sep6.integre) + '</div>' +
          '<div style="padding:5px 8px;border-radius:7px;background:rgba(15,23,42,0.6);border:1px solid rgba(251,191,36,0.35);font-size:0.73rem;"><b>Utilisé Brody :</b> ' + fmtNum(sep6.utilise_brody) + '</div>' +
        '</div>' +
        '<div class="muted" style="font-size:0.75rem;line-height:1.55;margin-bottom:8px;">' +
          '<b>Avant/Après :</b> Backlog ' + fmtNum(initS.backlog_examined || 0) + ' → ' + fmtNum(finS.backlog_examined || 0) + ' · Unités +' + fmtNum(d.units_total || m.real_units_acquired || 0) + ' · Branches ' + fmtNum(initS.derived_branches || 0) + ' → ' + fmtNum(finS.derived_branches || 0) + ' · Relations +' + fmtNum(d.relations_total || 0) + '<br/>' +
          '<b>Rétroactivité V1.38 :</b> Anciennes réévaluées=' + fmtNum(m.retro_reevaluated || 0) + ' · Verrous levés=' + fmtNum(m.locks_lifted || 0) + ' · Ponts inter-arbres=' + fmtNum(m.bridges_created || 0) + ' · Réf. résolues=' + fmtNum(m.pending_references_resolved || 0) + '<br/>' +
          (Object.keys(byTree).length ? ('<b>Delta par arbre :</b> ' + esc(JSON.stringify(byTree)) + '<br/>') : '') +
          (Object.keys(byDom).length ? ('<b>Delta par domaine :</b> ' + esc(JSON.stringify(byDom).slice(0, 140)) + '<br/>') : '') +
          '<b>Gouvernance :</b> Worker unique · Base canonique mutée = <code>' + esc(String(Boolean(gov.canonical_db_mutated))) + '</code> · <code>FREEZE=HOLD</code> · <code>KX108=UNCHANGED</code>' +
        '</div>' +
        (retroImps.length ? (
          '<div class="chain-kicker" style="margin-top:6px;">🔓 Anciennes connaissances améliorées rétroactivement (' + retroImps.length + ')</div>' +
          retroImps.slice(0, 5).map(rv =>
            '<div class="link-row" style="cursor:default;border-left:2px solid #34d399;padding-left:6px;"><div class="link-target">' +
              '<span style="font-size:0.74rem;">' + esc(shortLabel(rv.justification_fr, 95)) + '</span>' +
              '<span style="display:flex;gap:4px;">' +
                '<button class="starter-chip" data-lrn-open-wg="' + esc(rv.target_unit_id) + '">🌐 Fiche levée</button>' +
                '<button class="starter-chip" data-lrn-open-wg="' + esc(rv.trigger_unit_id) + '">🔗 Déclencheur</button>' +
              '</span></div></div>'
          ).join("")
        ) : '') +
        '<div class="chain-kicker" style="margin-top:6px;">Nouvelles connaissances stabilisées dans le World Graph (' + newUnits.length + ')</div>' +
        (newUnits.slice(0, 6).map(u =>
          '<div class="link-row" style="cursor:default;"><div class="link-target">' +
            '<span><b>' + esc(shortLabel(u.title, 46)) + '</b> <span class="muted">(' + esc(u.domain) + ' · ' + esc(u.status || "ACTIVE") + ')</span></span>' +
            '<span style="display:flex;gap:4px;">' +
              '<button class="starter-chip" data-lrn-open-wg="' + esc(u.unit_id) + '">🌐 World Graph</button>' +
              '<button class="starter-chip" data-lrn-open-stack="' + esc(u.title) + '">⚡ Stack</button>' +
            '</span>' +
          '</div></div>'
        ).join("") || '<div class="muted" style="font-size:0.75rem;">Les entrées examinées de cette campagne étaient des références en attente ou déjà acquises.</div>') +
      '</div>';
  }

  async function refreshLearningWorkspace(feedbackMsg) {
    const root = document.getElementById("learningLiveRoot");
    if (!root) return;
    try {
      const data = await apiLearningStatus();
      if (!data || data.status !== "OK") {
        root.innerHTML = '<div class="inspector-card"><p class="muted">Statut indisponible : ' + esc(JSON.stringify(data || {})) + '</p></div>';
        return;
      }

      // Live Cross-Space Refresh WITHOUT restarting the app!
      const revTok = data.world_graph_revision_token || "";
      if (lastWorldGraphRevToken !== null && revTok !== lastWorldGraphRevToken) {
        worldGraphDirty = true;
        memCache.clear();
        if (HAS_TAURI) {
          try { await invokeTauri("uwg_clear_cache"); } catch (_) {}
        }
        const sb = document.getElementById("lrnSyncBadge");
        if (sb) sb.style.display = "inline-flex";
      }
      lastWorldGraphRevToken = revTok;

      const m = data.live_monitor || {};
      const res = m.resources || {};
      const prog = m.patrimony_progress || {};
      const sep = m.data_origin_separation || {};
      const contras = m.contradictions || {};
      const evs = m.recent_events || [];
      const actC = data.active_campaign;
      const focusC = data.focus_campaign || actC || null;
      const hist = data.campaigns_history || [];
      const compLog = data.comprehension_log || [];
      const retroSum = data.retroactive_summary || {};
      const corrAud = data.correlation_audit_summary || {};
      const uwgStor = data.uwg_storage_footprint || {};
      const sixTot = data.six_way_totals || {};

      if (!founderMinDiskSyncedOnce && data.founder_min_free_disk_gb != null) {
        const mdEl = document.getElementById("lrnMinDisk");
        if (mdEl) mdEl.value = String(data.founder_min_free_disk_gb);
        founderMinDiskSyncedOnce = true;
      }

      let cons139 = null;
      let t34Deep = null;
      try {
        [cons139, t34Deep] = await Promise.all([apiV139ConsolidationStatus(), apiV139Tree34Deepening()]);
      } catch (_) {}

      let reportToShow = data.latest_final_report || null;
      if (selectedReportCampaignId && (!reportToShow || reportToShow.campaign_id !== selectedReportCampaignId)) {
        try {
          const rr = await apiLearningReport(selectedReportCampaignId);
          if (rr && rr.status === "OK" && rr.report) reportToShow = rr.report;
        } catch (_) {}
      }

      const stFr = data.display_state_fr || m.display_state_fr || "ARRÊTÉ";
      const stDot = stFr === "EN COURS" ? "● " : (stFr === "EN ATTENTE" ? "◐ " : (stFr === "EN PAUSE" ? "❚❚ " : (stFr === "TERMINÉ" ? "✓ " : (stFr === "BLOQUÉ" ? "⚠ " : "■ "))));
      const badgeEl = document.getElementById("lrnStateBadge");
      if (badgeEl) {
        badgeEl.className = "tag " + (data.display_badge_cls || m.display_badge_cls || "t-gap");
        badgeEl.textContent = stDot + stFr;
      }
      const netEl = document.getElementById("lrnNetBadge");
      if (netEl) netEl.textContent = "Réseau externe : " + fmtNum(prog.external_network_attempts || 0) + " appel";
      const taskEl = document.getElementById("lrnCurrentTask");
      if (taskEl) taskEl.textContent = m.current_task || "Prêt";
      if (feedbackMsg) {
        const fb = document.getElementById("lrnFeedback");
        if (fb) fb.textContent = feedbackMsg;
      }

      // Active campaign progress bar if running/paused (shows BOTH elapsed AND remaining time/budget + current source/tree!)
      let actCampaignHtml = "";
      if (actC) {
        let campPct = 0;
        let campLabel = "";
        const remTxt = [];
        if (actC.remaining_items != null) remTxt.push("Reste : " + fmtNum(actC.remaining_items) + " élém.");
        if (actC.remaining_seconds != null) remTxt.push("Reste : " + formatDurationFr(actC.remaining_seconds));
        if (actC.stop_mode === "MAX_DURATION" && actC.target_max_duration_s > 0) {
          campPct = Math.min(100, Math.round((Number(actC.elapsed_seconds || 0) / actC.target_max_duration_s) * 100));
          campLabel = "Écoulé : " + formatDurationFr(actC.elapsed_seconds) + " / " + formatDurationFr(actC.target_max_duration_s) + " · " + remTxt.join(" · ") + " · Verrous levés : " + fmtNum(actC.locks_lifted || 0);
        } else if (actC.target_max_items > 0) {
          campPct = Math.min(100, Math.round((Number(actC.items_examined || 0) / actC.target_max_items) * 100));
          campLabel = fmtNum(actC.items_examined || 0) + " / " + fmtNum(actC.target_max_items) + " élém. (" + campPct + "%) · " + formatDurationFr(actC.elapsed_seconds) + " · " + remTxt.join(" · ") + " · Verrous levés : " + fmtNum(actC.locks_lifted || 0);
        }
        actCampaignHtml =
          '<div class="inspector-card" style="border:1px solid rgba(52,211,153,0.75);margin-bottom:12px;">' +
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px;">' +
              '<b>Campagne en cours : <code>' + esc(actC.campaign_id) + '</code> · Source/Familles : ' + esc(actC.current_source_or_tree || "patrimoine") + '</b>' +
              '<span class="tag t-est">' + esc(campLabel) + '</span>' +
            '</div>' +
            '<div class="pill-row" style="margin-bottom:6px;">' +
              '<span class="meta-pill">Écoulé réel : ' + esc(formatDurationFr(actC.wall_elapsed_s != null ? actC.wall_elapsed_s : actC.elapsed_seconds)) + '</span>' +
              '<span class="meta-pill">Actif : ' + esc(formatDurationFr(actC.active_work_s || 0)) + '</span>' +
              '<span class="meta-pill">Veille : ' + esc(formatDurationFr(actC.idle_sleep_s || 0)) + '</span>' +
              '<span class="meta-pill">Pause : ' + esc(formatDurationFr(actC.paused_s || 0)) + '</span>' +
              (actC.campaign_disk_budget_mb > 0 ? '<span class="meta-pill">Budget croissance UWG : ' + esc(Math.round(actC.campaign_disk_budget_mb / 102.4) / 10) + ' Go</span>' : '') +
            '</div>' +
            '<div style="height:9px;border-radius:999px;background:rgba(148,163,184,0.22);overflow:hidden;">' +
              '<div style="height:100%;width:' + Math.max(3, campPct) + '%;background:linear-gradient(90deg,#38bdf8,#34d399);transition:width 0.3s;"></div>' +
            '</div>' +
          '</div>';
      }

      const convScope = (cons139 && cons139.convergence_and_scope) || null;
      const pctGlobal = Math.min(100, Math.max(0.4, Number(prog.progress_pct || 0)));
      const diskColor = res.disk_guard_ok ? "#34d399" : "#f87171";
      const topDeepTrees = ((t34Deep && t34Deep.per_tree) || []).filter(t => t.units_total > 0).sort((a, b) => b.units_total - a.units_total).slice(0, 8);

      root.innerHTML =
        actCampaignHtml +
        // Row 1: SEPARATED Global Patrimony Metrics vs Current/Latest Real Campaign + Live Resources & UWG Storage
        '<div class="chain-grid" style="margin-bottom:12px;">' +
          '<div class="chain-step">' +
            '<div class="chain-kicker">MÉTRIQUES GLOBALES DU PATRIMOINE (vs Périmètre exploitable V1.39)</div>' +
            '<div style="display:flex;justify-content:space-between;font-size:0.8rem;margin-bottom:4px;">' +
              '<span><b>' + fmtNum(prog.examined_cumulative || 0) + '</b> / ' + fmtNum(convScope ? convScope.exploitable_scope_total_nodes : (prog.target_documentary_entries || 202341)) + ' exploitables (' + esc(prog.progress_pct || 0) + '%)</span>' +
              '<span>Restantes exploitables : <b>' + fmtNum(convScope ? convScope.remaining_exploitable_nodes : (prog.remaining_estimated || 0)) + '</b></span>' +
            '</div>' +
            '<div style="height:8px;border-radius:999px;background:rgba(148,163,184,0.2);overflow:hidden;margin-bottom:6px;">' +
              '<div style="height:100%;width:' + pctGlobal + '%;background:linear-gradient(90deg,#38bdf8,#34d399);"></div>' +
            '</div>' +
            '<div class="muted" style="font-size:0.75rem;line-height:1.5;">' +
              '<b>Global :</b> Acquisitions réelles <b>' + fmtNum(sep.real_acquisitions_count || 0) + '</b> · Corroborées : <b>' + fmtNum(sep.corroborated_count || 0) + '</b> · Réf. sans contenu : <b>' + fmtNum(prog.pending_references_unresolved || 0) + '</b> · Pistes ouvertes (index V1.39) : <b>' + fmtNum(corrAud.open_persistent_leads || 0) + '</b><br/>' +
              (focusC ? ('<b>' + (actC ? 'Campagne active' : 'Dernière campagne réelle') + ' (' + esc(focusC.campaign_id) + ') :</b> ' + fmtNum(focusC.items_examined) + ' parcourues · +' + fmtNum(focusC.real_units_acquired) + ' acquises · Temps réel ' + esc(formatDurationFr(focusC.wall_elapsed_s || focusC.elapsed_seconds)) + ' (Actif ' + esc(formatDurationFr(focusC.active_work_s || 0)) + ' · Veille ' + esc(formatDurationFr(focusC.idle_sleep_s || 0)) + ')') : '') +
            '</div>' +
          '</div>' +
          '<div class="chain-step">' +
            '<div class="chain-kicker">Ressources Temps Réel · Disque C: &amp; Empreinte UWG (SQLite/WAL)</div>' +
            '<div class="muted" style="font-size:0.76rem;line-height:1.55;">' +
              '<b>CPU :</b> ' + (res.process_cpu_seconds != null ? esc(res.process_cpu_seconds) + " s" : "—") + ' · Plafond : <b>' + esc(res.max_cpu_threads || 2) + '</b> / ' + esc(res.cpu_count || "?") + ' cœurs · <b>RAM :</b> ' + (res.process_rss_mb != null ? esc(res.process_rss_mb) + " Mo" : "—") + ' (système ' + (res.system_ram_used_pct != null ? esc(res.system_ram_used_pct) + "%" : "—") + ')<br/>' +
              '<b>Disque C: libre :</b> <span style="color:' + diskColor + ';font-weight:700;">' + esc(res.disk_free_gb != null ? res.disk_free_gb + " Go" : "—") + '</span> / ' + esc(res.disk_total_gb || "?") + ' Go (seuil fondateur préservé : <b>' + esc(data.founder_min_free_disk_gb || res.min_free_disk_gb || 4) + ' Go</b>)<br/>' +
              '<b>Empreinte UWG dérivée :</b> <b>' + esc(uwgStor.total_mb != null ? uwgStor.total_mb + " Mo" : "—") + '</b> (SQLite ' + esc(uwgStor.db_mb || 0) + ' Mo · WAL/SHM ' + esc(uwgStor.wal_shm_mb || 0) + ' Mo · Rapports ' + esc(uwgStor.reports_mb || 0) + ' Mo)' +
            '</div>' +
          '</div>' +
        '</div>' +

        // Row 1B: V1.39 Strict 6-Way Separation + Audited Verified vs Downgraded Correlations + Convergence Honesty
        '<div class="inspector-card" style="margin-bottom:12px;padding:10px 14px;">' +
          '<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;">' +
            '<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">' +
              '<span class="meta-pill"><b>Parcouru :</b> ' + fmtNum(sixTot.parcouru || prog.examined_cumulative || 0) + '</span>' +
              '<span class="meta-pill" style="border-color:rgba(56,189,248,0.45);"><b>Extrait :</b> ' + fmtNum(sixTot.extrait || 0) + '</span>' +
              '<span class="meta-pill" style="border-color:rgba(52,211,153,0.45);"><b>Corroboré :</b> ' + fmtNum(sixTot.corrobore || sep.corroborated_count || 0) + '</span>' +
              '<span class="meta-pill"><b>Calculé :</b> ' + fmtNum(sixTot.calcule || 0) + '</span>' +
              '<span class="meta-pill" style="border-color:rgba(34,211,238,0.5);"><b>Intégré (vérifié) :</b> ' + fmtNum(sixTot.integre || 0) + '</span>' +
              '<span class="meta-pill" style="border-color:rgba(251,191,36,0.45);"><b>Utilisé Brody :</b> ' + fmtNum(sixTot.utilise_brody || 0) + '</span>' +
            '</div>' +
            '<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">' +
              '<span class="tag t-est">✓ Relations vérifiées V1.39 : ' + fmtNum(corrAud.verified_relations || 0) + '</span>' +
              '<span class="tag t-cand">⚠ Rétrogradées (candidats faibles) : ' + fmtNum(corrAud.downgraded_weak_candidates || 0) + '</span>' +
              '<span class="tag t-conf">🌿 Sous-arbres émergents : ' + fmtNum(corrAud.emergent_subtrees || 0) + '</span>' +
            '</div>' +
          '</div>' +
          (convScope ? ('<div class="muted" style="font-size:0.73rem;margin-top:6px;"><b>Diagnostic convergence V1.39 :</b> ' + esc(convScope.convergence_diagnosis_fr) + '</div>') : '') +
        '</div>' +

        // Row 1C: Per-Tree34 & Emergent Sub-Trees Deepening Strip (Section 5 & 7)
        (topDeepTrees.length ? (
          '<div class="inspector-card" style="margin-bottom:12px;padding:10px 14px;">' +
            '<div class="chain-kicker" style="margin-bottom:6px;">🌳 Évolution par arbre Tree34 &amp; sous-arbres émergents (' + fmtNum(t34Deep.trees_populated_in_derived_layer || 0) + '/34 peuplés · ' + fmtNum(t34Deep.total_emergent_subtrees || 0) + ' sous-arbres dérivés · ' + fmtNum((t34Deep.canonical_extension_proposals || []).length) + ' proposition(s) fondateur)</div>' +
            '<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;">' +
              topDeepTrees.map(t =>
                '<div class="link-row" data-lrn-open-tax="' + esc(t.tree_id) + '" style="padding:6px 8px;border:1px solid rgba(56,189,248,0.28);border-radius:8px;cursor:pointer;">' +
                  '<div class="link-target"><b>📁 ' + esc(t.tree_id) + '</b><span class="tag t-est">' + fmtNum(t.units_total) + ' unités</span></div>' +
                  '<div class="muted" style="font-size:0.71rem;margin-top:3px;">Vérifiées : <b>' + fmtNum(t.verified_relations) + '</b> · Faibles : ' + fmtNum(t.downgraded_weak_candidates) + ' · Sous-arbres : <b>' + fmtNum((t.emergent_subtrees || []).length) + '</b> · Lacunes : ' + fmtNum(t.open_leads) + '</div>' +
                '</div>'
              ).join("") +
            '</div>' +
          '</div>'
        ) : '') +

        // Row 2: Left = Live Clickable Comprehension Journal + Real Acquisitions vs Demo/Contradictions | Right = Mes campagnes & Final Report
        '<div class="chain-grid" style="margin-bottom:12px;">' +
          '<div>' +
            renderComprehensionJournalHtml(compLog) +

            '<div class="chain-step" style="border-color:rgba(52,211,153,0.65);margin-bottom:12px;">' +
              '<div class="chain-kicker">ACQUISITIONS RÉELLES STABILISÉES (' + fmtNum(sep.real_acquisitions_count || 0) + ') — Cliquables vers le World Graph</div>' +
              ((sep.real_recent_items || []).slice(0, 6).map(it =>
                '<div class="link-row" style="cursor:default;"><div class="link-target">' +
                  '<span><b>' + esc(shortLabel(it.title, 44)) + '</b></span>' +
                  '<span style="display:flex;gap:4px;align-items:center;">' +
                    '<span class="tag t-est">ACQUISITION RÉELLE</span>' +
                    '<button class="starter-chip" data-lrn-open-wg="' + esc(it.unit_id) + '">🌐 World Graph</button>' +
                  '</span></div>' +
                '<div class="muted" style="font-size:0.73rem;">Domaine : ' + esc(it.domain) + ' · Strate : ' + esc(it.epistemic_stratum) + ' · Arbres : ' + esc((it.trees || []).join(", ") || "dérivé") + '</div></div>'
              ).join("") || '<div class="muted" style="font-size:0.76rem;">Aucune acquisition réelle stabilisée pour le moment.</div>') +
            '</div>' +

            '<div class="chain-step" style="border-color:rgba(251,191,36,0.55);margin-bottom:12px;">' +
              '<div class="chain-kicker">DONNÉES DE DÉMONSTRATION / PREUVES (' + fmtNum(sep.demo_fixtures_count || 0) + ') &amp; CONTRADICTIONS (' + fmtNum(contras.total || 0) + ')</div>' +
              ((sep.demo_recent_items || []).slice(0, 3).map(it =>
                '<div class="link-row" style="cursor:default;"><div class="link-target"><span>' + esc(shortLabel(it.title, 46)) + '</span><span class="tag t-cand">DÉMO / PREUVE</span></div>' +
                '<div class="muted" style="font-size:0.72rem;">' + esc(it.domain) + ' · ' + esc(it.status) + '</div></div>'
              ).join("")) +
              ((contras.recent || []).slice(0, 3).map(ct =>
                '<div class="link-row" style="cursor:default;border-left:2px solid #f472b6;padding-left:6px;"><div class="link-target"><span>⚖ ' + esc(ct.shared_context) + '</span><span class="tag t-mem">' + esc(ct.resolution_status) + '</span></div>' +
                '<div class="muted" style="font-size:0.72rem;">' + esc(shortLabel(ct.justification, 115)) + '</div></div>'
              ).join("")) +
            '</div>' +
          '</div>' +

          '<div>' +
            renderLearningFinalReportHtml(reportToShow) +
            '<div class="chain-step" style="margin-top:12px;">' +
              '<div class="chain-kicker">📁 Mes campagnes (' + hist.length + ')</div>' +
              (hist.map(c =>
                '<div class="link-row" style="cursor:default;"><div class="link-target">' +
                  '<span><b>' + esc(c.campaign_id) + '</b> · <span class="tag ' + (c.is_real_campaign ? 't-est' : 't-cand') + '" style="font-size:0.66rem;">' + (c.is_real_campaign ? 'RÉELLE' : 'TEST') + '</span></span>' +
                  '<span style="display:flex;gap:5px;align-items:center;">' +
                    '<span class="tag ' + (c.status.startsWith("COMPLETED") ? "t-est" : (c.status === "RUNNING" ? "t-conf" : "t-cand")) + '">' + esc(c.status) + '</span>' +
                    (c.has_final_report ? '<button class="starter-chip" data-lrn-view-report="' + esc(c.campaign_id) + '">📄 Rapport</button>' : '') +
                  '</span></div>' +
                '<div class="muted" style="font-size:0.73rem;">Parcouru : ' + fmtNum(c.items_examined) + ' · Acquises : +' + fmtNum(c.real_units_acquired) + ' · Verrous levés : ' + fmtNum(c.locks_lifted || 0) + ' · Ponts : ' + fmtNum(c.bridges_created || 0) + ' · Durée : ' + esc(formatDurationFr(c.elapsed_seconds)) + '</div></div>'
              ).join("") || '<div class="muted" style="font-size:0.76rem;">Aucune campagne enregistrée pour le moment.</div>') +
            '</div>' +
          '</div>' +
        '</div>';

      // Bind interactive World Graph / Tree34 / Stack / Report buttons inside Learning workspace!
      root.querySelectorAll("[data-lrn-open-wg]").forEach(btn => {
        btn.addEventListener("click", async () => {
          const uid = btn.getAttribute("data-lrn-open-wg");
          worldGraphDirty = true;
          memCache.clear();
          if (HAS_TAURI) { try { await invokeTauri("uwg_clear_cache"); } catch (_) {} }
          go({ space: "universe", opened_obj_id: uid, selected_id: uid, selected_kind: "object", search_q: "" });
        });
      });
      root.querySelectorAll("[data-lrn-open-tax]").forEach(btn => {
        btn.addEventListener("click", async () => {
          const tid = btn.getAttribute("data-lrn-open-tax");
          worldGraphDirty = true;
          memCache.clear();
          if (HAS_TAURI) { try { await invokeTauri("uwg_clear_cache"); } catch (_) {} }
          go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
        });
      });
      root.querySelectorAll("[data-lrn-open-stack]").forEach(btn => {
        btn.addEventListener("click", () => {
          const q = btn.getAttribute("data-lrn-open-stack");
          document.getElementById("stackInput").value = q;
          go({ space: "stack", stack_q: q });
        });
      });
      root.querySelectorAll("[data-lrn-view-report]").forEach(btn => {
        btn.addEventListener("click", () => {
          selectedReportCampaignId = btn.getAttribute("data-lrn-view-report");
          refreshLearningWorkspace("Rapport chargé pour " + selectedReportCampaignId);
        });
      });
      root.querySelectorAll("[data-lrn-export-json]").forEach(btn => {
        btn.addEventListener("click", async () => {
          const cid = btn.getAttribute("data-lrn-export-json");
          const rr = await apiLearningReport(cid);
          if (rr && rr.report) {
            downloadTextFile(cid + ".json", JSON.stringify(rr.report, null, 2), "application/json;charset=utf-8");
            const fb = document.getElementById("lrnFeedback");
            if (fb) fb.textContent = "Rapport JSON exporté : " + cid + ".json";
          }
        });
      });
      root.querySelectorAll("[data-lrn-export-md]").forEach(btn => {
        btn.addEventListener("click", async () => {
          const cid = btn.getAttribute("data-lrn-export-md");
          const rr = await apiLearningReport(cid);
          if (rr && rr.markdown) {
            downloadTextFile(cid + ".md", rr.markdown, "text/markdown;charset=utf-8");
            const fb = document.getElementById("lrnFeedback");
            if (fb) fb.textContent = "Rapport Markdown exporté : " + cid + ".md";
          }
        });
      });
    } catch (err) {
      root.innerHTML = '<div class="inspector-card stack-not-acquired-card"><h3>Erreur de connexion au service local</h3><p class="muted">' + esc(String(err && err.message ? err.message : err)) + '</p></div>';
    }
  }

  /* ── V1.36 Real-Time Autonomous Service Live Monitor & Governed Control (Inside Stack Obsidia Only!) ── */
  let liveMonitorTimer = null;
  let liveAutoRefreshEnabled = true;

  async function apiServiceLiveMonitor() {
    if (HAS_TAURI) {
      return invokeTauri("uwg_service_live_monitor", {});
    }
    const r = await fetch("/v1/obsidia/v136/live-monitor", { cache: "no-store" });
    return r.json();
  }

  async function apiServiceControl(action) {
    if (HAS_TAURI) {
      return invokeTauri("uwg_service_control", { action: action });
    }
    const r = await fetch("/v1/obsidia/v136/service-control", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: action })
    });
    return r.json();
  }

  function stopLiveMonitorPolling() {
    if (liveMonitorTimer) {
      clearInterval(liveMonitorTimer);
      liveMonitorTimer = null;
    }
  }

  function renderLiveMonitorPanelHtml(m) {
    if (!m || m.status !== "OK") {
      return '<div class="inspector-card"><div class="muted">Suivi temps réel indisponible.</div></div>';
    }
    const res = m.resources || {};
    const prog = m.patrimony_progress || {};
    const sep = m.data_origin_separation || {};
    const contras = m.contradictions || {};
    const evs = m.recent_events || [];
    const stFr = m.display_state_fr || "ARRÊTÉ";
    const stDot = stFr === "ACTIF" ? "● " : (stFr === "EN ATTENTE" ? "◐ " : (stFr === "EN PAUSE" ? "❚❚ " : "■ "));
    const pctVis = Math.min(100, Math.max(0.4, Number(prog.progress_pct || 0)));
    const diskBarColor = res.disk_guard_ok ? "#34d399" : "#f87171";

    return '' +
      '<div class="inspector-card" style="border:1px solid rgba(56,189,248,0.55);margin-bottom:14px;">' +
        '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">' +
          '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
            '<h3 style="margin:0;font-size:0.98rem;">Suivi Temps Réel — Service Autonome Obsidia</h3>' +
            '<span class="tag ' + esc(m.display_badge_cls || "t-gap") + '" id="v136LiveStateBadge">' + stDot + esc(stFr) + '</span>' +
            (m.worker_pid ? '<span class="meta-pill">PID ' + esc(m.worker_pid) + '</span>' : '') +
            '<span class="meta-pill">Réseau externe : ' + fmtNum(prog.external_network_attempts || 0) + ' appel</span>' +
          '</div>' +
          '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' +
            '<button class="tool-btn" data-v136-ctl="start" title="Démarrer le service local autonome">▶ Démarrer</button>' +
            '<button class="tool-btn" data-v136-ctl="pause" title="Mettre en pause">❚❚ Pause</button>' +
            '<button class="tool-btn" data-v136-ctl="resume" title="Reprendre">↻ Reprendre</button>' +
            '<button class="tool-btn" data-v136-ctl="stop" title="Arrêter proprement">■ Arrêter</button>' +
            '<button class="btn-green" data-v136-ctl="pilot_cycle" title="Lancer 1 cycle borné (70 entrées, production illimitée OFF)">⚡ +1 Cycle (' + (prog.budget_items_per_cycle || 70) + ')</button>' +
            '<button class="tool-btn" id="btnV136ToggleAuto">' + (liveAutoRefreshEnabled ? "⏱ Auto 3s : ON" : "⏱ Auto 3s : OFF") + '</button>' +
          '</div>' +
        '</div>' +
        '<div class="muted" style="font-size:0.77rem;margin-bottom:8px;">' +
          '<b>Tâche courante :</b> <span id="v136CurrentTask">' + esc(m.current_task || "—") + '</span> · ' +
          '<b>Gouvernance :</b> Couche dérivée uniquement · <code>FREEZE=HOLD</code> · <code>WRITE_RELEASE=HOLD</code> · <code>KX108=UNCHANGED</code> · Service unique (aucune fenêtre séparée)' +
        '</div>' +
        '<div id="v136CtlFeedback" class="muted" style="font-size:0.74rem;margin-bottom:6px;color:#7dd3fc;"></div>' +

        // Row 1: Patrimony progress + CPU/RAM/Disk meters
        '<div class="chain-grid" style="margin-bottom:10px;">' +
          '<div class="chain-step">' +
            '<div class="chain-kicker">Progression du Patrimoine (File 202 341 entrées V1.34)</div>' +
            '<div style="display:flex;justify-content:space-between;font-size:0.78rem;margin-bottom:4px;">' +
              '<span><b>' + fmtNum(prog.examined_cumulative || 0) + '</b> / ' + fmtNum(prog.target_documentary_entries || 202341) + ' examinées (' + esc(prog.progress_pct || 0) + '%)</span>' +
              '<span>Cycles bornés : <b>' + fmtNum(prog.cycles_completed || 0) + '</b></span>' +
            '</div>' +
            '<div style="height:7px;border-radius:999px;background:rgba(148,163,184,0.2);overflow:hidden;margin-bottom:6px;">' +
              '<div style="height:100%;width:' + pctVis + '%;background:linear-gradient(90deg,#38bdf8,#34d399);"></div>' +
            '</div>' +
            '<div class="muted" style="font-size:0.75rem;">Références en attente (non faits) : <b>' + fmtNum(prog.pending_references_unresolved || 0) + '</b> · Résolues par preuve locale : ' + fmtNum(prog.pending_references_resolved || 0) + ' · Quarantaine invalides : ' + fmtNum(prog.quarantined_invalid || 0) + ' · Lexique : ' + fmtNum(prog.lexicon_terms || 0) + ' termes · Branches : ' + fmtNum(prog.derived_branches || 0) + '</div>' +
          '</div>' +
          '<div class="chain-step">' +
            '<div class="chain-kicker">Ressources Temps Réel (CPU / RAM / Disque)</div>' +
            '<div class="muted" style="font-size:0.76rem;line-height:1.55;">' +
              '<b>CPU :</b> ' + (res.process_cpu_seconds != null ? esc(res.process_cpu_seconds) + " s (" + esc(res.telemetry_target || "") + ")" : "—") + ' · Plafond : <b>' + esc(res.max_cpu_threads || 2) + '</b> / ' + esc(res.cpu_count || "?") + ' cœurs<br/>' +
              '<b>RAM :</b> Processus <b>' + (res.process_rss_mb != null ? esc(res.process_rss_mb) + " MB" : "—") + '</b> · Système : <b>' + (res.system_ram_used_pct != null ? esc(res.system_ram_used_pct) + "%" : "—") + '</b> (' + (res.system_ram_available_mb != null ? fmtNum(Math.round(res.system_ram_available_mb)) + " MB libres" : "—") + ')<br/>' +
              '<b>Disque C:</b> <span style="color:' + diskBarColor + ';font-weight:700;">' + esc(res.disk_free_gb != null ? res.disk_free_gb + " GB libres" : "—") + '</span> / ' + esc(res.disk_total_gb || "?") + ' GB (seuil pause : ' + esc(res.min_free_disk_gb || 10) + ' GB · ' + (res.disk_guard_ok ? "OK" : "PAUSE DISQUE BAS") + ')' +
            '</div>' +
          '</div>' +
        '</div>' +

        // Row 2: STRICT Separation Real Acquisitions vs Demo/Proof Fixtures!
        '<div class="chain-grid" style="margin-bottom:10px;">' +
          '<div class="chain-step" style="border-color:rgba(52,211,153,0.6);">' +
            '<div class="chain-kicker">Connaissances Acquises — ACQUISITIONS RÉELLES (' + fmtNum(sep.real_acquisitions_count || 0) + ')</div>' +
            ((sep.real_recent_items || []).slice(0, 5).map(it =>
              '<div class="link-row" style="cursor:default;"><div class="link-target"><span>' + esc(shortLabel(it.title, 48)) + '</span><span class="tag t-est">ACQUISITION RÉELLE</span></div>' +
              '<div class="muted" style="font-size:0.73rem;">Domaine : ' + esc(it.domain) + ' · Strate : ' + esc(it.epistemic_stratum) + ' · Arbres : ' + esc((it.trees || []).join(", ") || "non rattaché") + '</div></div>'
            ).join("") || '<div class="muted" style="font-size:0.76rem;">Aucune acquisition réelle du patrimoine encore ingérée.</div>') +
          '</div>' +
          '<div class="chain-step" style="border-color:rgba(251,191,36,0.55);">' +
            '<div class="chain-kicker">DONNÉES DE DÉMONSTRATION / PREUVES (' + fmtNum(sep.demo_fixtures_count || 0) + ') &amp; Contradictions (' + fmtNum(contras.total || 0) + ')</div>' +
            ((sep.demo_recent_items || []).slice(0, 3).map(it =>
              '<div class="link-row" style="cursor:default;"><div class="link-target"><span>' + esc(shortLabel(it.title, 46)) + '</span><span class="tag t-cand">DÉMO / PREUVE</span></div>' +
              '<div class="muted" style="font-size:0.73rem;">' + esc(it.domain) + ' · ' + esc(it.status) + ' · ' + esc(it.promotion_gate) + '</div></div>'
            ).join("") || '<div class="muted" style="font-size:0.75rem;">Aucune donnée de démonstration.</div>') +
            ((contras.recent || []).slice(0, 3).map(ct =>
              '<div class="link-row" style="cursor:default;border-left:2px solid #f472b6;padding-left:6px;"><div class="link-target"><span>⚖ ' + esc(ct.shared_context) + '</span><span class="tag t-mem">' + esc(ct.resolution_status) + '</span></div>' +
              '<div class="muted" style="font-size:0.72rem;">' + esc(shortLabel(ct.justification, 110)) + '</div></div>'
            ).join("")) +
          '</div>' +
        '</div>' +

        // Row 3: Live Events Stream (v135_journal)
        '<details class="fold-box" open><summary>Derniers événements du service autonome (' + evs.length + ')</summary><div class="fold-content">' +
          (evs.slice(0, 6).map(ev =>
            '<div style="font-size:0.74rem;padding:2px 0;border-bottom:1px solid rgba(148,163,184,0.12);">' +
              '<code style="color:#93c5fd;">' + esc(String(ev.at || "").slice(11, 19)) + '</code> ' +
              '<b>' + esc(ev.event) + '</b> · <span class="muted">' + esc(JSON.stringify(ev.detail || {}).slice(0, 140)) + '</span>' +
            '</div>'
          ).join("") || '<span class="muted">Aucun événement enregistré.</span>') +
        '</div></details>' +
      '</div>';
  }

  async function refreshLiveMonitorHost(feedbackMsg) {
    const host = document.getElementById("v136LiveMonitorHost");
    if (!host || state.space !== "stack") {
      stopLiveMonitorPolling();
      return;
    }
    try {
      const m = await apiServiceLiveMonitor();
      host.innerHTML = renderLiveMonitorPanelHtml(m);
      if (feedbackMsg) {
        const fb = document.getElementById("v136CtlFeedback");
        if (fb) fb.textContent = feedbackMsg;
      }
      host.querySelectorAll("[data-v136-ctl]").forEach(btn => {
        btn.addEventListener("click", async () => {
          const act = btn.getAttribute("data-v136-ctl");
          btn.disabled = true;
          try {
            const r = await apiServiceControl(act);
            await refreshLiveMonitorHost("Commande « " + act + " » exécutée : " + (r.status || "OK") + " (base canonique intacte, KX108 inchangé)");
          } catch (err) {
            await refreshLiveMonitorHost("Erreur commande « " + act + " » : " + String(err && err.message ? err.message : err));
          }
        });
      });
      const autoBtn = document.getElementById("btnV136ToggleAuto");
      if (autoBtn) {
        autoBtn.addEventListener("click", () => {
          liveAutoRefreshEnabled = !liveAutoRefreshEnabled;
          if (!liveAutoRefreshEnabled) stopLiveMonitorPolling();
          else ensureLiveMonitorPolling();
          refreshLiveMonitorHost();
        });
      }
    } catch (err) {
      host.innerHTML = '<div class="inspector-card"><div class="muted">Suivi temps réel en attente : ' + esc(String(err && err.message ? err.message : err)) + '</div></div>';
    }
  }

  function ensureLiveMonitorPolling() {
    stopLiveMonitorPolling();
    if (!liveAutoRefreshEnabled || state.space !== "stack") return;
    liveMonitorTimer = setInterval(() => {
      if (state.space !== "stack" || !document.getElementById("v136LiveMonitorHost")) {
        stopLiveMonitorPolling();
        return;
      }
      refreshLiveMonitorHost();
    }, 3000);
  }

  /* ── Local UI-Only Preferences (Favorites & Recents) ── */
  async function loadPrefs() {
    if (HAS_TAURI) {
      try { prefs = await invokeTauri("prefs_get"); } catch (_) {}
    } else {
      try {
        const raw = localStorage.getItem(PREFS_KEY);
        if (raw) prefs = JSON.parse(raw);
      } catch (_) {}
    }
    if (!prefs || !Array.isArray(prefs.favorites)) prefs = { favorites: [], recents: [] };
    renderFavoritesAndRecents();
  }

  function saveBrowserPrefs() {
    try { localStorage.setItem(PREFS_KEY, JSON.stringify(prefs)); } catch (_) {}
  }

  function isFavorite(kind, id) {
    return (prefs.favorites || []).some(f => f.kind === kind && f.id === id);
  }

  async function toggleFavorite(entry) {
    if (HAS_TAURI) {
      prefs = await invokeTauri("prefs_toggle_favorite", { entry: entry });
    } else {
      const idx = prefs.favorites.findIndex(f => f.kind === entry.kind && f.id === entry.id);
      if (idx >= 0) prefs.favorites.splice(idx, 1);
      else prefs.favorites.unshift(entry);
      saveBrowserPrefs();
    }
    renderFavoritesAndRecents();
  }

  async function recordRecent(entry) {
    if (HAS_TAURI) {
      try { prefs = await invokeTauri("prefs_record_recent", { entry: entry }); } catch (_) {}
    } else {
      prefs.recents = (prefs.recents || []).filter(r => !(r.kind === entry.kind && r.id === entry.id));
      prefs.recents.unshift(entry);
      prefs.recents = prefs.recents.slice(0, 14);
      saveBrowserPrefs();
    }
    renderFavoritesAndRecents();
  }

  function renderFavoritesAndRecents() {
    const favs = prefs.favorites || [];
    const recs = prefs.recents || [];
    document.getElementById("favCount").textContent = String(favs.length);
    document.getElementById("recCount").textContent = String(recs.length);

    const favEl = document.getElementById("favoritesList");
    favEl.innerHTML = favs.length
      ? favs.map(f => '<div class="tree-row" data-jump-kind="' + esc(f.kind) + '" data-jump-id="' + esc(f.id) + '" data-jump-tax="' + esc(f.tax_id || "") + '"><span>★</span><span class="tree-label">' + esc(f.label) + '</span></div>').join("")
      : '<div class="side-empty">Épinglez une fiche depuis l\'aperçu.</div>';

    const recEl = document.getElementById("recentsList");
    recEl.innerHTML = recs.length
      ? recs.map(r => '<div class="tree-row" data-jump-kind="' + esc(r.kind) + '" data-jump-id="' + esc(r.id) + '" data-jump-tax="' + esc(r.tax_id || "") + '"><span>◷</span><span class="tree-label">' + esc(r.label) + '</span></div>').join("")
      : '<div class="side-empty">Aucune navigation récente.</div>';

    document.querySelectorAll("#favoritesList [data-jump-id], #recentsList [data-jump-id]").forEach(el => {
      el.addEventListener("click", () => {
        const k = el.getAttribute("data-jump-kind");
        const id = el.getAttribute("data-jump-id");
        const tid = el.getAttribute("data-jump-tax") || null;
        if (k === "taxonomy") {
          expandAncestors(id);
          go({ space: "universe", tax_id: id, opened_obj_id: null, selected_id: id, selected_kind: "taxonomy", search_q: "", page: 1 });
        } else {
          if (tid) expandAncestors(tid);
          go({ space: "universe", tax_id: tid, opened_obj_id: id, selected_id: id, selected_kind: "object", search_q: "", page: 1 });
        }
      });
    });
  }

  /* ── Real Browser History + State Sync ── */
  function stateUrl(s) {
    const p = new URLSearchParams();
    if (s.space !== "universe") p.set("space", s.space);
    if (s.mode !== "visual") p.set("mode", s.mode);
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
    const str = p.toString();
    return str ? ("?" + str) : window.location.pathname;
  }

  function snapshot() {
    return Object.assign({}, state);
  }

  function commitHistory(patch, replace) {
    state = Object.assign({}, state, patch || {});
    if (!isPopping) {
      try {
        if (replace) window.history.replaceState(snapshot(), "", stateUrl(state));
        else window.history.pushState(snapshot(), "", stateUrl(state));
      } catch (_) {}
    }
  }

  async function go(patch, opts) {
    const o = opts || {};
    commitHistory(patch, Boolean(o.replace));
    await renderApp(Boolean(o.bypassCache));
  }

  /* ── Left Sidebar: Synchronized 34 Trees & 98 Sub-Domains ── */
  function expandAncestors(taxId) {
    let cur = taxById[taxId];
    while (cur) {
      expandedSide.add(cur.tax_id);
      cur = cur.parent_id ? taxById[cur.parent_id] : null;
    }
  }

  function syncSidebarToTax(taxId) {
    if (!taxId || !taxById[taxId]) return;
    expandAncestors(taxId);
    renderTreeSidebar(document.getElementById("sidebarFilter").value || "");
    const row = document.querySelector('#treeNav [data-side-tax="' + taxId + '"]');
    if (row && typeof row.scrollIntoView === "function") {
      try { row.scrollIntoView({ block: "nearest", behavior: "smooth" }); } catch (_) {}
    }
  }

  function renderTreeSidebar(filterText) {
    if (!rootData) return;
    const f = (filterText || "").trim().toLowerCase();
    const container = document.getElementById("treeNav");
    const activeTax = state.selected_kind === "taxonomy" ? state.selected_id : state.tax_id;
    let html = "";

    function matchesSubtree(node) {
      if (!f) return true;
      if ((node.name_fr || "").toLowerCase().includes(f) || (node.tax_id || "").toLowerCase().includes(f)) return true;
      return (kidsByParent[node.tax_id] || []).some(matchesSubtree);
    }

    function renderNode(node, depth) {
      if (!matchesSubtree(node)) return "";
      const kids = (kidsByParent[node.tax_id] || []).filter(matchesSubtree);
      const isExp = f ? true : expandedSide.has(node.tax_id);
      const isAct = activeTax === node.tax_id || state.tax_id === node.tax_id;
      const lbl = depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr;
      const col = CAT_COLORS[node.category_id] || "#38bdf8";
      let out = '<div class="tree-row ' + (isAct ? "active" : "") + '" data-side-tax="' + esc(node.tax_id) + '" title="' + esc(node.definition_fr || lbl) + '">';
      out += '<span class="tree-caret" data-toggle-tax="' + esc(node.tax_id) + '">' + (kids.length ? (isExp ? "▾" : "▸") : "·") + '</span>';
      if (depth === 0) out += '<span class="tree-color-dot" style="background:' + col + '"></span>';
      out += '<span class="tree-label">' + esc(lbl) + '</span>';
      out += '<span class="count-pill">' + (node.cumulative_objects || 0) + '</span>';
      out += '</div>';
      if (kids.length && isExp) {
        out += '<div class="tree-children">' + kids.map(k => renderNode(k, depth + 1)).join("") + '</div>';
      }
      return out;
    }

    const cats = getRootCategories();
    for (const cat of cats) {
      const trees = cat.trees.filter(matchesSubtree);
      if (!trees.length) continue;
      const col = CAT_COLORS[cat.id] || "#38bdf8";
      html += '<div class="cat-group">';
      html += '<div class="cat-head"><span style="color:' + col + '">' + esc(cat.label_fr) + '</span><span class="count-pill">' + trees.length + '</span></div>';
      html += trees.map(t => renderNode(t, 0)).join("");
      html += '</div>';
    }
    container.innerHTML = html || '<div class="side-empty">Aucun arbre ne correspond au filtre.</div>';

    container.querySelectorAll("[data-toggle-tax]").forEach(el => {
      el.addEventListener("click", ev => {
        ev.stopPropagation();
        const tid = el.getAttribute("data-toggle-tax");
        if (expandedSide.has(tid)) expandedSide.delete(tid);
        else expandedSide.add(tid);
        renderTreeSidebar(document.getElementById("sidebarFilter").value);
      });
    });

    container.querySelectorAll("[data-side-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-side-tax");
        expandAncestors(tid);
        const info = taxById[tid];
        if (info) recordRecent({ kind: "taxonomy", id: tid, label: info.depth === 0 ? cleanTreeName(info.name_fr) : info.name_fr, tax_id: tid });
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });
  }

  /* ── Clickable Address Path Bar ── */
  function renderPathBar(lineage, currentNode, openedObj) {
    const bar = document.getElementById("pathBar");
    const segs = [{ label: "Univers (34 arbres)", action: () => go({ space: "universe", tax_id: null, opened_obj_id: null, selected_id: null, selected_kind: null, search_q: "", page: 1 }) }];
    for (const a of (lineage || [])) {
      segs.push({
        label: a.depth === 0 ? cleanTreeName(a.name_fr) : a.name_fr,
        action: () => go({ space: "universe", tax_id: a.tax_id, opened_obj_id: null, selected_id: a.tax_id, selected_kind: "taxonomy", search_q: "", page: 1 })
      });
    }
    if (currentNode) {
      segs.push({
        label: currentNode.depth === 0 ? cleanTreeName(currentNode.name_fr) : currentNode.name_fr,
        action: () => go({ space: "universe", tax_id: currentNode.tax_id, opened_obj_id: null, selected_id: currentNode.tax_id, selected_kind: "taxonomy", search_q: "", page: 1 })
      });
    }
    if (openedObj) {
      segs.push({ label: shortLabel(openedObj.display_title, 36), action: null });
    } else if (state.search_q) {
      segs.push({ label: "Recherche : « " + state.search_q + " »", action: null });
    }

    bar.innerHTML = segs.map((s, idx) => {
      const isLast = idx === segs.length - 1;
      return (idx > 0 ? '<span class="crumb-sep">›</span>' : '') +
        '<span class="crumb ' + (isLast ? "current" : "") + '" data-seg="' + idx + '">' + esc(s.label) + '</span>';
    }).join("");

    bar.querySelectorAll("[data-seg]").forEach(el => {
      const s = segs[Number(el.getAttribute("data-seg"))];
      if (s && s.action) el.addEventListener("click", s.action);
    });
  }

  /* ── Sorting & Shared Explorer Cards/List Renderer ── */
  function sortItems(items) {
    const arr = items.slice();
    if (state.sort === "alpha") arr.sort((a, b) => (a.title || "").localeCompare(b.title || "", "fr"));
    else if (state.sort === "connections") arr.sort((a, b) => (b.connections || 0) - (a.connections || 0));
    return arr;
  }

  function bindCardAndRowEvents(container) {
    container.querySelectorAll("[data-item-id]").forEach(el => {
      el.addEventListener("click", async () => {
        const k = el.getAttribute("data-item-kind");
        const id = el.getAttribute("data-item-id");
        state.selected_kind = k;
        state.selected_id = id;
        container.querySelectorAll(".selected").forEach(x => x.classList.remove("selected"));
        el.classList.add("selected");
        commitHistory({ selected_kind: k, selected_id: id }, true);
        if (k === "taxonomy") {
          syncSidebarToTax(id);
          renderTaxonomyPreview(taxById[id]);
        } else {
          await loadAndRenderObjectPreview(id);
        }
      });
      el.addEventListener("dblclick", () => {
        const k = el.getAttribute("data-item-kind");
        const id = el.getAttribute("data-item-id");
        if (k === "taxonomy") {
          expandAncestors(id);
          const info = taxById[id];
          if (info) recordRecent({ kind: "taxonomy", id: id, label: info.depth === 0 ? cleanTreeName(info.name_fr) : info.name_fr, tax_id: id });
          go({ space: "universe", tax_id: id, opened_obj_id: null, selected_id: id, selected_kind: "taxonomy", search_q: "", page: 1 });
        } else {
          go({ space: "universe", opened_obj_id: id, selected_id: id, selected_kind: "object", search_q: "" });
        }
      });
    });
  }

  function buildCardsHtml(sorted) {
    const maxConn = Math.max(1, ...sorted.map(it => it.connections || 1));
    return sorted.map(it => {
      const sel = state.selected_id === it.id;
      const tier = TIER_META[it.tier] || { label: it.tier || "—", cls: "t-conf" };
      const pct = Math.max(6, Math.min(100, Math.round(Math.sqrt((it.connections || 1) / maxConn) * 100)));
      return '<div class="gcard ' + (sel ? "selected" : "") + '" data-item-kind="' + esc(it.kind) + '" data-item-id="' + esc(it.id) + '">' +
        '<div class="gcard-head">' +
          '<span class="gcard-title">' + it.icon + ' ' + esc(it.title) + '</span>' +
          '<span class="gcard-count" style="background:' + it.accent + ';">' + esc(it.countBadge || (it.connections != null ? fmtNum(it.connections) : it.natureLabel)) + '</span>' +
        '</div>' +
        '<div class="gcard-desc">' + esc(it.description || it.subNote || "Double-cliquez pour ouvrir.") + '</div>' +
        (it.formula ? '<div class="math-panel" style="font-size:0.73rem;padding:5px 7px;">' + esc(it.formula) + '</div>' : '') +
        '<div class="gcard-bar"><div class="gcard-fill" style="width:' + pct + '%;background:' + it.accent + ';"></div></div>' +
        '<div class="gcard-foot">' +
          '<span class="tag ' + it.natureTag + '">' + esc(it.natureLabel) + '</span>' +
          '<span class="tag ' + tier.cls + '">' + esc(tier.label) + '</span>' +
        '</div>' +
      '</div>';
    }).join("");
  }

  function renderExplorerItems(items) {
    const sorted = sortItems(items);
    const listBody = document.getElementById("listBody");
    const cardsGrid = document.getElementById("cardsGrid");
    const subCards = document.getElementById("visualSubCards");

    if (sorted.length === 0) {
      listBody.innerHTML = "";
      cardsGrid.innerHTML = "";
      if (subCards) subCards.innerHTML = "";
      document.getElementById("emptyTitle").textContent = state.search_q ? "Aucun résultat trouvé" : "Dossier vide pour ce filtre";
      document.getElementById("emptyMessage").textContent = state.search_q
        ? "La recherche « " + state.search_q + " » ne correspond à aucun objet qualifié. Aucune notion par défaut n'a été ouverte."
        : "Aucun objet ne correspond aux filtres actuels. Essayez d'élargir le filtre Nature ou d'activer « Technique ».";
      document.getElementById("emptyState").classList.add("visible");
      return;
    }
    document.getElementById("emptyState").classList.remove("visible");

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
        '<td style="text-align:right;font-weight:700;color:#cfe0ff;">' + (it.connections != null ? fmtNum(it.connections) : "—") + '</td>' +
      '</tr>';
    }).join("");

    const cardsMarkup = buildCardsHtml(sorted);
    cardsGrid.innerHTML = cardsMarkup;
    if (subCards) subCards.innerHTML = cardsMarkup;

    bindCardAndRowEvents(listBody);
    bindCardAndRowEvents(cardsGrid);
    if (subCards) bindCardAndRowEvents(subCards);
  }

  /* ── AUTHENTIC V1.13 MACRO CONSTELLATION SVG (Root Welcome Screen) ── */
  function renderMacroConstellation() {
    if (!rootData) return;
    const isFamilies = state.macro_group !== "trees";
    document.getElementById("btnMacroFamilies").classList.toggle("active", isFamilies);
    document.getElementById("btnMacroTrees").classList.toggle("active", !isFamilies);

    const cats = getRootCategories();
    const roots = rootData.roots || [];
    const bridges = rootData.transversal_bridges || [];
    const cov = rootData.honest_coverage || {};
    const tiers = cov.by_best_verification_tier || {};
    const totalObjs = (tiers.ESTABLISHED_CANONICAL || 0) + (tiers.CONFIRMED_MULTI_EVIDENCE || 0) + (tiers.CANDIDATE_SINGLE_SIGNAL || 0) + (cov.unclassified_uncertain_honest || 0) || 208346;

    let items = [];
    if (isFamilies) {
      items = cats.map(cat => {
        const trees = cat.trees;
        const sumObjs = trees.reduce((acc, r) => acc + (r.cumulative_objects || 0), 0);
        const leadTree = trees.slice().sort((a, b) => (b.cumulative_objects || 0) - (a.cumulative_objects || 0))[0];
        return {
          id: leadTree ? leadTree.tax_id : "T01",
          catId: cat.id,
          label: cat.name_only,
          fullLabel: cat.label_fr,
          count: sumObjs,
          color: CAT_COLORS[cat.id] || "#38bdf8",
          desc: trees.map(t => cleanTreeName(t.name_fr)).join(" · "),
          treeCount: trees.length
        };
      });
      document.getElementById("macroCanvasTitle").textContent =
        "Constellation globale Tree34 — 8 Familles fondatrices · 34 arbres · " + (rootData.total_taxonomy_nodes - 34) + " sous-domaines";
    } else {
      items = roots.map(r => ({
        id: r.tax_id,
        catId: r.category_id,
        label: cleanTreeName(r.name_fr),
        fullLabel: r.name_fr,
        count: r.cumulative_objects || 0,
        color: CAT_COLORS[r.category_id] || "#38bdf8",
        desc: r.definition_fr || "Arbre fondateur Tree34",
        treeCount: (kidsByParent[r.tax_id] || []).length
      }));
      document.getElementById("macroCanvasTitle").textContent =
        "Constellation des 34 Arbres fondateurs — Double-clic sur un arbre pour l'ouvrir";
    }

    const maxVal = Math.max(1, ...items.map(i => i.count || 1));

    // V1.13 Right Group Cards with colored badges & proportional fill bars
    const cardsEl = document.getElementById("macroCards");
    cardsEl.innerHTML = items.map(it => {
      const pct = Math.max(5, Math.min(100, Math.round(Math.sqrt((it.count || 1) / maxVal) * 100)));
      const sel = state.selected_id === it.id;
      return '<div class="gcard ' + (sel ? "selected" : "") + '" data-macro-id="' + esc(it.id) + '">' +
        '<div class="gcard-head">' +
          '<span class="gcard-title">' + esc(it.label) + '</span>' +
          '<span class="gcard-count" style="background:' + it.color + ';">' + fmtNum(it.count) + '</span>' +
        '</div>' +
        '<div class="gcard-desc">' + esc(it.desc) + '</div>' +
        '<div class="gcard-bar"><div class="gcard-fill" style="width:' + pct + '%;background:' + it.color + ';"></div></div>' +
      '</div>';
    }).join("");

    cardsEl.querySelectorAll("[data-macro-id]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-macro-id");
        state.selected_kind = "taxonomy"; state.selected_id = tid;
        syncSidebarToTax(tid);
        renderTaxonomyPreview(taxById[tid]);
        cardsEl.querySelectorAll(".selected").forEach(x => x.classList.remove("selected"));
        el.classList.add("selected");
      });
      el.addEventListener("dblclick", () => {
        const tid = el.getAttribute("data-macro-id");
        expandAncestors(tid);
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });

    // V1.13 Radial Luminous SVG Constellation
    const svg = document.getElementById("macro-svg");
    const W = 840, H = 460, cx = W / 2, cy = H / 2;
    const coords = items.map((it, idx) => {
      if (isFamilies) {
        const angle = (idx / items.length) * Math.PI * 2 - Math.PI / 2;
        const rx = 285, ry = 165;
        const r = Math.max(24, Math.min(44, 22 + Math.sqrt((it.count || 1) / maxVal) * 24));
        return { it: it, x: cx + Math.cos(angle) * rx, y: cy + Math.sin(angle) * ry, r: r };
      }
      // Two concentric rings for 34 trees
      const inner = idx < 14;
      const ringN = inner ? 14 : (items.length - 14);
      const ringIdx = inner ? idx : (idx - 14);
      const angle = (ringIdx / ringN) * Math.PI * 2 - Math.PI / 2 + (inner ? 0 : 0.16);
      const rx = inner ? 175 : 340;
      const ry = inner ? 115 : 192;
      const r = Math.max(12, Math.min(24, 11 + Math.sqrt((it.count || 1) / maxVal) * 14));
      return { it: it, x: cx + Math.cos(angle) * rx, y: cy + Math.sin(angle) * ry, r: r };
    });

    const parts = [
      '<defs><filter id="macro-glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
    ];

    coords.forEach((c, i) => {
      parts.push('<line x1="' + cx + '" y1="' + cy + '" x2="' + c.x + '" y2="' + c.y + '" stroke="' + c.it.color + '" stroke-opacity="0.34" stroke-width="1.8" stroke-dasharray="5 4" />');
      const next = coords[(i + 1) % coords.length];
      parts.push('<line x1="' + c.x + '" y1="' + c.y + '" x2="' + next.x + '" y2="' + next.y + '" stroke="rgba(148,163,184,0.18)" stroke-width="1.1" />');
    });

    // Central Glowing Hub
    parts.push(
      '<g>' +
      '<circle cx="' + cx + '" cy="' + cy + '" r="64" fill="none" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="2" filter="url(#macro-glow)" />' +
      '<circle cx="' + cx + '" cy="' + cy + '" r="55" fill="#132245" stroke="#38bdf8" stroke-width="2.6" />' +
      '<text x="' + cx + '" y="' + (cy - 10) + '" text-anchor="middle" fill="#fff" font-size="13.5" font-weight="800">Cœur UWG</text>' +
      '<text x="' + cx + '" y="' + (cy + 8) + '" text-anchor="middle" fill="#38bdf8" font-size="11.5" font-weight="800">' + fmtNum(totalObjs) + ' fiches</text>' +
      '<text x="' + cx + '" y="' + (cy + 24) + '" text-anchor="middle" fill="#34d399" font-size="10" font-weight="700">34 Arbres · Tree34</text>' +
      '</g>'
    );

    coords.forEach(c => {
      const lbl = shortLabel(c.it.label, isFamilies ? 22 : 16);
      const bw = Math.max(66, lbl.length * 6.2 + 14);
      parts.push(
        '<g class="macro-node" data-macro-node="' + esc(c.it.id) + '" transform="translate(' + c.x.toFixed(1) + ',' + c.y.toFixed(1) + ')" style="cursor:pointer;">' +
        '<circle r="' + (c.r + 5) + '" fill="none" stroke="' + c.it.color + '" stroke-opacity="0.45" stroke-width="1.6" />' +
        '<circle r="' + c.r + '" fill="' + c.it.color + '" stroke="#070b16" stroke-width="2.4" />' +
        '<text text-anchor="middle" y="4" fill="#050b16" font-size="' + (isFamilies ? "10.5" : "8.5") + '" font-weight="800">' + fmtNum(c.it.count) + '</text>' +
        '<rect x="' + (-bw / 2).toFixed(1) + '" y="' + (c.r + 5) + '" width="' + bw.toFixed(1) + '" height="18" rx="6" fill="rgba(7,11,22,0.92)" stroke="' + c.it.color + '" stroke-opacity="0.65" />' +
        '<text text-anchor="middle" y="' + (c.r + 17) + '" fill="#fff" font-size="' + (isFamilies ? "10.5" : "9.2") + '" font-weight="700">' + esc(lbl) + '</text>' +
        '</g>'
      );
    });

    svg.innerHTML = parts.join("");
    svg.querySelectorAll(".macro-node").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-macro-node");
        state.selected_kind = "taxonomy"; state.selected_id = tid;
        syncSidebarToTax(tid);
        renderTaxonomyPreview(taxById[tid]);
      });
      el.addEventListener("dblclick", () => {
        const tid = el.getAttribute("data-macro-node");
        expandAncestors(tid);
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });

    // Legend & Core Strip (V1.13 info panels)
    document.getElementById("macroLegend").innerHTML =
      '<span class="muted">Familles Tree34 :</span>' +
      cats.map(cat => '<span class="legend-item"><span class="legend-dot" style="background:' + (CAT_COLORS[cat.id] || "#38bdf8") + '"></span>' + esc(cat.label_fr.replace(/^[IVX]+\s*·\s*/, "")) + '</span>').join("");

    const verifiedBridges = bridges.filter(b => b.verification_status === "VERIFIED_BY_CANONICAL_DATA");
    document.getElementById("coreStrip").innerHTML =
      '<div class="info-panel"><h3>Couverture honnête Anti-Ouroboros</h3>' +
        '<div class="pill-wrap">' +
          '<span class="tag t-est">Établis : ' + fmtNum(tiers.ESTABLISHED_CANONICAL || 0) + '</span>' +
          '<span class="tag t-conf">Corroborés : ' + fmtNum(tiers.CONFIRMED_MULTI_EVIDENCE || 0) + '</span>' +
          '<span class="tag t-cand">Candidats : ' + fmtNum(tiers.CANDIDATE_SINGLE_SIGNAL || 0) + '</span>' +
          '<span class="tag t-gap">Inconnus : ' + fmtNum(cov.unclassified_uncertain_honest || 0) + '</span>' +
        '</div></div>' +
      '<div class="info-panel"><h3>Ponts inter-arbres vérifiés (' + verifiedBridges.length + ')</h3>' +
        '<div class="pill-wrap">' + verifiedBridges.slice(0, 6).map(b =>
          '<span class="mini-pill" data-strip-tax="' + esc(b.source_tax_id) + '">' + esc(shortLabel(b.source_name, 20)) + ' ⇄ ' + esc(shortLabel(b.target_name, 20)) + '</span>'
        ).join("") + '</div></div>' +
      '<div class="info-panel"><h3>Accès rapides recommandés</h3>' +
        '<div class="pill-wrap">' +
          '<span class="mini-pill" data-strip-tax="T11.1.4">Physique · Mécanique &amp; Ondes</span>' +
          '<span class="mini-pill" data-strip-tax="T10.1">Langage · Grammaire &amp; Syntaxe</span>' +
          '<span class="mini-pill" data-strip-tax="T11.2">Science · Mathématiques</span>' +
          '<span class="mini-pill" data-strip-tax="T27.1">Preuves · Critères épistémiques</span>' +
        '</div></div>';

    document.querySelectorAll("#coreStrip [data-strip-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-strip-tax");
        expandAncestors(tid);
        go({ space: "universe", tax_id: tid, opened_obj_id: null, selected_id: tid, selected_kind: "taxonomy", search_q: "", page: 1 });
      });
    });
  }

  /* ── AUTHENTIC V1.12 / V1.13 LIVE MIND-MAP SVG (Folder & Notion Relations) ── */
  function computeRadialLayout(nodes, centerId) {
    const W = 960, H = 490, cx = W / 2, cy = H / 2;
    const pos = {};
    pos[centerId] = { x: cx, y: cy };
    const ring1 = nodes.filter(n => n.id !== centerId && n.ring === 1);
    const ring2 = nodes.filter(n => n.id !== centerId && n.ring !== 1);

    ring1.forEach((n, i) => {
      const a = (i / Math.max(1, ring1.length)) * Math.PI * 2 - Math.PI / 2;
      pos[n.id] = { x: cx + Math.cos(a) * 215, y: cy + Math.sin(a) * 145 };
    });
    ring2.forEach((n, i) => {
      const a = (i / Math.max(1, ring2.length)) * Math.PI * 2 - Math.PI / 3;
      pos[n.id] = { x: cx + Math.cos(a) * 355, y: cy + Math.sin(a) * 205 };
    });

    const ids = Object.keys(pos);
    for (let iter = 0; iter < 30; iter++) {
      for (let i = 0; i < ids.length; i++) {
        for (let j = i + 1; j < ids.length; j++) {
          const a = pos[ids[i]], b = pos[ids[j]];
          const dx = b.x - a.x, dy = b.y - a.y;
          const d = Math.hypot(dx, dy) || 1;
          if (d < 92) {
            const push = (92 - d) * 0.35;
            const ux = dx / d, uy = dy / d;
            if (ids[i] !== centerId) { a.x -= ux * push; a.y -= uy * push; }
            if (ids[j] !== centerId) { b.x += ux * push; b.y += uy * push; }
          }
        }
      }
    }
    return pos;
  }

  function setLiveMindMap(title, nodes, edges, centerId) {
    document.getElementById("mapCanvasTitle").textContent = title;
    mapState.nodes = nodes;
    mapState.edges = edges;
    mapState.centerId = centerId;
    mapState.positions = computeRadialLayout(nodes, centerId);
    mapState.pan = { x: 0, y: 0 };
    mapState.zoom = 1;
    renderLiveMindMap();
  }

  function renderLiveMindMap() {
    const svg = document.getElementById("graph-svg");
    if (!svg || !mapState.nodes.length) return;
    const selected = state.selected_id || mapState.centerId;
    const connected = new Set([selected, mapState.centerId]);
    mapState.edges.forEach(e => {
      if (e.source === selected) connected.add(e.target);
      if (e.target === selected) connected.add(e.source);
    });

    const tx = mapState.pan.x, ty = mapState.pan.y, z = mapState.zoom;
    const parts = [
      '<defs>' +
      '<marker id="arrow-cross" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#22d3ee" /></marker>' +
      '<marker id="arrow-same" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#94a3b8" /></marker>' +
      '<filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>' +
      '</defs>' +
      '<g transform="translate(' + tx + ',' + ty + ') scale(' + z + ')">'
    ];

    mapState.edges.forEach((e, idx) => {
      const a = mapState.positions[e.source], b = mapState.positions[e.target];
      if (!a || !b) return;
      const isHi = e.source === selected || e.target === selected || e.source === mapState.centerId;
      const dx = b.x - a.x, dy = b.y - a.y, dist = Math.hypot(dx, dy) || 1;
      const rEnd = e.target === mapState.centerId ? 30 : 21;
      const ex = b.x - (dx / dist) * rEnd, ey = b.y - (dy / dist) * rEnd;
      const mx = (a.x + ex) / 2 - (dy / dist) * 16, my = (a.y + ey) / 2 + (dx / dist) * 16;
      const stroke = isHi ? (e.cross ? "#22d3ee" : "#94a3b8") : (e.cross ? "rgba(34,211,238,0.35)" : "rgba(100,116,139,0.28)");
      parts.push(
        '<path class="edge-path" data-edge-idx="' + idx + '" d="M ' + a.x.toFixed(1) + ' ' + a.y.toFixed(1) + ' Q ' + mx.toFixed(1) + ' ' + my.toFixed(1) + ' ' + ex.toFixed(1) + ' ' + ey.toFixed(1) + '" fill="none" stroke="' + stroke + '" stroke-width="' + (isHi ? 2.3 : 1.3) + '"' + (e.cross ? ' stroke-dasharray="6 4"' : '') + ' marker-end="url(#' + (e.cross ? 'arrow-cross' : 'arrow-same') + ')" style="cursor:pointer;" />'
      );
      if (mapState.showLabels && isHi && e.label) {
        const elbl = shortLabel(e.label, 24);
        const ew = Math.max(76, elbl.length * 5.6 + 14);
        parts.push(
          '<g transform="translate(' + mx.toFixed(1) + ',' + my.toFixed(1) + ')" style="pointer-events:none;">' +
          '<rect x="' + (-ew / 2).toFixed(1) + '" y="-9" width="' + ew.toFixed(1) + '" height="17" rx="6" fill="rgba(7,11,22,0.92)" stroke="' + (e.cross ? 'rgba(34,211,238,0.6)' : 'rgba(56,189,248,0.45)') + '" />' +
          '<text text-anchor="middle" y="3" fill="#e2edff" font-size="9" font-weight="600">' + esc(elbl) + '</text></g>'
        );
      }
    });

    mapState.nodes.forEach(n => {
      const p = mapState.positions[n.id];
      if (!p) return;
      const isCenter = n.id === mapState.centerId;
      const isSel = n.id === selected;
      const r = isCenter ? 26 : (n.ring === 1 ? 18 : 14);
      const opacity = selected && !connected.has(n.id) && mapState.edges.length > 0 ? 0.42 : 1.0;
      const lbl = shortLabel(n.label, isCenter ? 28 : 22);
      const bw = Math.max(76, lbl.length * 6.2 + 14);
      parts.push('<g class="node-group" data-map-id="' + esc(n.id) + '" data-map-kind="' + esc(n.kind) + '" transform="translate(' + p.x.toFixed(1) + ',' + p.y.toFixed(1) + ')" opacity="' + opacity + '" style="cursor:pointer;">');
      if (isCenter || isSel) {
        parts.push('<circle r="' + (r + 7) + '" fill="none" stroke="' + n.color + '" stroke-width="2.2" stroke-opacity="0.72" filter="url(#glow)" />');
      }
      parts.push('<circle r="' + r + '" fill="' + n.color + '" stroke="#070b16" stroke-width="2.5" />');
      if (n.badge) {
        parts.push('<text text-anchor="middle" y="3.5" fill="#050b16" font-size="9" font-weight="800" style="pointer-events:none;">' + esc(n.badge) + '</text>');
      }
      parts.push('<rect x="' + (-bw / 2).toFixed(1) + '" y="' + (r + 4) + '" width="' + bw.toFixed(1) + '" height="18" rx="6" fill="rgba(7,11,22,0.92)" stroke="' + (isSel ? '#38bdf8' : 'rgba(37,52,87,0.9)') + '" />');
      parts.push('<text text-anchor="middle" y="' + (r + 16) + '" fill="#fff" font-size="10.2" font-weight="' + (isCenter || isSel ? 700 : 600) + '" style="pointer-events:none;">' + esc(lbl) + '</text>');
      parts.push('</g>');
    });

    parts.push('</g>');
    svg.innerHTML = parts.join("");

    // Legend bar
    const legendGroups = new Map();
    mapState.nodes.forEach(n => {
      const k = n.groupLabel || n.kind;
      if (!legendGroups.has(k)) legendGroups.set(k, { color: n.color, count: 0 });
      legendGroups.get(k).count += 1;
    });
    document.getElementById("mapLegend").innerHTML =
      '<span class="muted">Éléments visibles :</span>' +
      Array.from(legendGroups.entries()).map(([k, v]) =>
        '<span class="legend-item"><span class="legend-dot" style="background:' + v.color + '"></span>' + esc(k) + ' (' + v.count + ')</span>'
      ).join("") +
      '<span class="legend-item"><span class="legend-dot" style="background:#22d3ee"></span>Pointillé = Pont inter-arbres</span>';

    svg.querySelectorAll(".node-group").forEach(g => {
      const nid = g.getAttribute("data-map-id");
      const nkind = g.getAttribute("data-map-kind");
      g.addEventListener("mousedown", ev => {
        ev.stopPropagation();
        mapState.draggingNode = { id: nid, moved: false, startX: ev.clientX, startY: ev.clientY };
      });
      g.addEventListener("click", async ev => {
        ev.stopPropagation();
        if (mapState.draggingNode && mapState.draggingNode.moved) return;
        state.selected_id = nid;
        state.selected_kind = nkind;
        commitHistory({ selected_id: nid, selected_kind: nkind }, true);
        renderLiveMindMap();
        if (nkind === "taxonomy") {
          syncSidebarToTax(nid);
          renderTaxonomyPreview(taxById[nid]);
        } else {
          await loadAndRenderObjectPreview(nid);
        }
      });
      g.addEventListener("dblclick", ev => {
        ev.stopPropagation();
        if (nkind === "taxonomy") {
          expandAncestors(nid);
          go({ space: "universe", tax_id: nid, opened_obj_id: null, selected_id: nid, selected_kind: "taxonomy", search_q: "", page: 1 });
        } else {
          go({ space: "universe", opened_obj_id: nid, selected_id: nid, selected_kind: "object", search_q: "" });
        }
      });
    });

    const tip = document.getElementById("edge-tooltip");
    const wrap = document.getElementById("svg-wrap");
    svg.querySelectorAll(".edge-path").forEach(path => {
      const e = mapState.edges[Number(path.getAttribute("data-edge-idx"))];
      path.addEventListener("mouseenter", () => {
        const sN = mapState.nodes.find(n => n.id === e.source);
        const tN = mapState.nodes.find(n => n.id === e.target);
        tip.innerHTML = '<strong>' + esc(sN ? sN.label : e.source) + '</strong><br/>↓ <em>' + esc(e.label || "Relation") + '</em><br/><strong>' + esc(tN ? tN.label : e.target) + '</strong>';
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

  /* ── Right Inspector (V1.12 / V1.13 .inspector + .dom-pill + .link-row) ── */
  function renderTaxonomyPreview(node) {
    if (!node) return;
    const favOn = isFavorite("taxonomy", node.tax_id);
    const col = CAT_COLORS[node.category_id] || "#38bdf8";
    const kids = kidsByParent[node.tax_id] || [];
    const bridges = ((currentFolderData && currentFolderData.transversal_bridges) || (rootData && rootData.transversal_bridges) || [])
      .filter(b => b.source_tax_id === node.tax_id || b.target_tax_id === node.tax_id || b.source_tree === node.tree_id || b.target_tree === node.tree_id)
      .slice(0, 6);
    const maths = (currentFolderData && currentFolderData.node && currentFolderData.node.tax_id === node.tax_id)
      ? (currentFolderData.mathematical_representations || []) : [];

    document.getElementById("previewBody").innerHTML =
      '<div class="inspector-card">' +
      '<div class="pill-row">' +
        '<span class="dom-pill" style="background:' + col + ';">' + esc(node.depth === 0 ? "Arbre fondateur" : "Sous-domaine Tree34") + '</span>' +
        '<span class="meta-pill">' + fmtNum(node.cumulative_objects || 0) + ' objets</span>' +
      '</div>' +
      '<h3>📁 ' + esc(node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr) + '</h3>' +
      '<p class="muted" style="margin:4px 0 8px;">' + esc(node.definition_fr || "Domaine de l'ossature Tree34.") + '</p>' +
      '<div class="action-row">' +
        '<button class="btn-green" id="actOpenTax">Explorer cet arbre →</button>' +
        '<button class="tool-btn" id="actFavTax">' + (favOn ? "★ Favori" : "☆ Favori") + '</button>' +
        '<button class="tool-btn" id="actStackTax">Tester dans Stack ⚡</button>' +
      '</div></div>' +

      (kids.length ? '<div class="inspector-card"><h4>Sous-domaines (' + kids.length + ')</h4><div class="link-list">' +
        kids.slice(0, 10).map(k =>
          '<div class="link-row" data-prev-tax="' + esc(k.tax_id) + '">' +
          '<div class="link-target"><span>📁 ' + esc(k.name_fr) + '</span><span class="link-dom" style="background:' + col + ';">' + fmtNum(k.cumulative_objects || 0) + '</span></div></div>'
        ).join("") + '</div></div>' : '') +

      (maths.length ? '<div class="inspector-card"><h4>Représentations mathématiques</h4>' +
        maths.slice(0, 4).map(m => '<div class="link-row" data-prev-obj="' + esc(m.node_id) + '"><b>' + esc(m.title) + '</b><div class="math-panel" style="margin-top:4px;">' + esc(m.formula) + '</div></div>').join("") + '</div>' : '') +

      (bridges.length ? '<div class="inspector-card"><h4>Ponts vers d\'autres arbres (' + bridges.length + ')</h4><div class="link-list">' +
        bridges.map(b => {
          const targetId = (b.source_tax_id === node.tax_id || b.source_tree === node.tree_id) ? b.target_tax_id : b.source_tax_id;
          const targetName = targetId === b.target_tax_id ? b.target_name : b.source_name;
          return '<div class="link-row" data-prev-tax="' + esc(targetId) + '">' +
            '<div class="link-why">Pont inter-arbres · ' + esc(b.bridge_type) + '</div>' +
            '<div class="link-target"><span>⇄ ' + esc(targetName) + '</span><span class="link-dom" style="background:#22d3ee;">' + esc(targetId) + '</span></div>' +
            '<div class="muted" style="font-size:0.74rem;">' + esc(b.justification) + '</div></div>';
        }).join("") + '</div></div>' : '') +

      '<details class="fold-box"><summary>Détails techniques (identifiant &amp; statut)</summary><div class="fold-content muted">ID : <code>' + esc(node.tax_id) + '</code> · Profondeur : ' + node.depth + ' · Origine : ' + esc(node.origin_status) + '</div></details>';

    document.getElementById("actOpenTax").addEventListener("click", () => {
      expandAncestors(node.tax_id);
      go({ space: "universe", tax_id: node.tax_id, opened_obj_id: null, selected_id: node.tax_id, selected_kind: "taxonomy", search_q: "", page: 1 });
    });
    document.getElementById("actFavTax").addEventListener("click", async () => {
      await toggleFavorite({ kind: "taxonomy", id: node.tax_id, label: node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr, tax_id: node.tax_id });
      renderTaxonomyPreview(node);
    });
    document.getElementById("actStackTax").addEventListener("click", () => {
      const q = node.name_fr;
      document.getElementById("stackInput").value = q;
      go({ space: "stack", stack_q: q });
    });
    bindPreviewLinks();
  }

  async function loadAndRenderObjectPreview(nodeId) {
    const det = await apiObject(nodeId, false);
    if (det && det.status === "OK") {
      currentPreviewObj = det;
      const primaryTax = (det.taxonomy_attachments || [])[0];
      if (primaryTax && primaryTax.tax_id) syncSidebarToTax(primaryTax.tax_id);
      renderObjectPreview(det);
    }
  }

  function renderObjectPreview(det) {
    const nm = NATURE_META[det.semantic_nature] || NATURE_META.COMPLETE_NOTION;
    const favOn = isFavorite("object", det.id);
    const primaryTax = (det.taxonomy_attachments || [])[0];
    const rels = det.relations || [];
    const crossRels = rels.filter(r => r.is_cross_tree);
    const sameRels = rels.filter(r => !r.is_cross_tree);
    const supp = det.supporting_layers || { proofs: [], memories: [], technical_traces: [] };

    const mrep = det.mathematical_representation || det.math_representation || null;
    const conds = (det.conditions && det.conditions.length ? det.conditions : (mrep && mrep.conditions_and_limits) || []);

    document.getElementById("previewBody").innerHTML =
      '<div class="inspector-card">' +
      '<div class="pill-row">' +
        '<span class="dom-pill" style="background:' + nm.color + ';">' + esc(det.nature_fr) + '</span>' +
        (det.semantic_domain ? '<span class="meta-pill">' + esc(det.semantic_domain) + '</span>' : '') +
        (det.title_reconstructed ? '<span class="meta-pill">Titre reconstruit V1.19</span>' : '') +
      '</div>' +
      '<h3>' + nm.icon + ' ' + esc(det.display_title) + '</h3>' +
      '<p class="muted" style="margin:4px 0 8px;">' + esc(det.definition_or_summary || "Définition non disponible dans le corpus canonique.") + '</p>' +
      '<div class="action-row">' +
        '<button class="btn-green" id="actOpenObj">Explorer autour →</button>' +
        '<button class="tool-btn" id="actFavObj">' + (favOn ? "★ Favori" : "☆ Favori") + '</button>' +
        '<button class="tool-btn" id="actStackObj">Tester avec Stack ⚡</button>' +
      '</div></div>' +

      (mrep && mrep.formula ? '<div class="inspector-card"><h4>Représentation mathématique</h4>' +
        '<div class="math-panel">' + esc(mrep.formula) + '</div>' +
        ((mrep.params || mrep.parameters) ? '<div class="muted" style="font-size:0.74rem;margin-top:6px;">Paramètres : ' + esc(JSON.stringify(mrep.params || mrep.parameters)) + '</div>' : '') + '</div>' : '') +

      (conds.length ? '<div class="inspector-card"><h4>Conditions de validité</h4><ul style="margin:0;padding-left:18px;font-size:0.79rem;color:#d6e3ff;">' +
        conds.map(c => '<li>' + esc(c) + '</li>').join("") + '</ul></div>' : '') +

      '<div class="inspector-card"><h4>Rattachements Tree34 (' + (det.taxonomy_attachments || []).length + ')</h4><div class="link-list">' +
      ((det.taxonomy_attachments || []).map(a => {
        const tier = TIER_META[a.verification_tier] || { label: a.verification_tier, cls: "t-conf" };
        return '<div class="link-row" data-prev-tax="' + esc(a.tax_id) + '">' +
          '<div class="link-target"><span>📁 ' + esc(a.name_fr) + '</span><span class="tag ' + tier.cls + '">' + esc(tier.label) + '</span></div></div>';
      }).join("") || '<span class="muted">Non rattaché (statut honnête).</span>') + '</div></div>' +

      (crossRels.length ? '<div class="inspector-card"><h4>Ponts vers d\'autres arbres (' + crossRels.length + ')</h4><div class="link-list">' +
        crossRels.slice(0, 8).map(r =>
          '<div class="link-row" data-prev-obj="' + esc(r.neighbor_id) + '">' +
          '<div class="link-why">Pont inter-arbres · ' + esc(r.predicate) + '</div>' +
          '<div class="link-target"><span>' + (r.direction === "OUTGOING" ? "→ " : "← ") + esc(r.neighbor_title) + '</span><span class="link-dom" style="background:#22d3ee;">' + esc(r.neighbor_trees.join(", ")) + '</span></div></div>'
        ).join("") + '</div></div>' : '') +

      (sameRels.length ? '<div class="inspector-card"><h4>Relations directes (' + sameRels.length + ')</h4><div class="link-list">' +
        sameRels.slice(0, 6).map(r =>
          '<div class="link-row" data-prev-obj="' + esc(r.neighbor_id) + '">' +
          '<div class="link-why">' + esc(r.predicate) + '</div>' +
          '<div class="link-target"><span>' + (r.direction === "OUTGOING" ? "→ " : "← ") + esc(r.neighbor_title) + '</span><span class="meta-pill">' + esc(r.neighbor_nature_fr) + '</span></div></div>'
        ).join("") + '</div></div>' : '') +

      '<details class="fold-box"><summary>Preuves &amp; Sources (' + supp.proofs.length + ')</summary><div class="fold-content">' +
      (supp.proofs.length ? supp.proofs.map(x => '<div class="link-row" data-prev-obj="' + esc(x.neighbor_id) + '"><b>' + esc(x.neighbor_title) + '</b><div class="muted">' + esc(x.predicate) + '</div></div>').join("") : '<span class="muted">Aucune preuve directe reliée.</span>') +
      '<div class="muted" style="margin-top:6px;">Provenance : ' + esc((det.sources || []).join(" · ") || "Base canonique UWG") + '</div></div></details>' +

      '<details class="fold-box"><summary>Mémoires (' + supp.memories.length + ') &amp; Traces techniques (' + supp.technical_traces.length + ')</summary><div class="fold-content">' +
      (supp.memories.concat(supp.technical_traces).map(x => '<div class="link-row" data-prev-obj="' + esc(x.neighbor_id) + '"><b>' + esc(x.neighbor_title) + '</b><div class="muted">' + esc(x.predicate) + '</div></div>').join("") || '<span class="muted">Aucune mémoire ou trace directe.</span>') +
      '<div class="muted" style="margin-top:6px;">ID interne : <code>' + esc(det.id) + '</code></div></div></details>';

    document.getElementById("actOpenObj").addEventListener("click", () => {
      recordRecent({ kind: "object", id: det.id, label: det.display_title, tax_id: primaryTax ? primaryTax.tax_id : null });
      go({ space: "universe", tax_id: primaryTax ? primaryTax.tax_id : state.tax_id, opened_obj_id: det.id, selected_id: det.id, selected_kind: "object", search_q: "" });
    });
    document.getElementById("actFavObj").addEventListener("click", async () => {
      await toggleFavorite({ kind: "object", id: det.id, label: det.display_title, tax_id: primaryTax ? primaryTax.tax_id : null });
      renderObjectPreview(det);
    });
    document.getElementById("actStackObj").addEventListener("click", () => {
      document.getElementById("stackInput").value = det.display_title;
      go({ space: "stack", stack_q: det.display_title });
    });
    bindPreviewLinks();
  }

  function bindPreviewLinks() {
    const body = document.getElementById("previewBody");
    body.querySelectorAll("[data-prev-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-prev-tax");
        expandAncestors(tid);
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
    const tabLrn = document.getElementById("tabLearning");
    if (tabLrn) tabLrn.classList.toggle("active", state.space === "learning");
    document.getElementById("spaceUniverse").classList.toggle("active", state.space === "universe");
    document.getElementById("spaceStack").classList.toggle("active", state.space === "stack");
    const spLrn = document.getElementById("spaceLearning");
    if (spLrn) spLrn.classList.toggle("active", state.space === "learning");

    const inUni = state.space === "universe";
    document.getElementById("explorerAddressRow").style.display = inUni ? "flex" : "none";

    document.getElementById("modeVisual").classList.toggle("active", state.mode === "visual");
    document.getElementById("modeCards").classList.toggle("active", state.mode === "cards");
    document.getElementById("modeList").classList.toggle("active", state.mode === "list");

    document.getElementById("viewVisual").classList.toggle("active", state.mode === "visual");
    document.getElementById("viewCards").classList.toggle("active", state.mode === "cards");
    document.getElementById("viewList").classList.toggle("active", state.mode === "list");

    document.getElementById("searchInput").value = state.search_q || "";
    document.getElementById("filterNature").value = state.nature || "ALL";
    document.getElementById("filterTier").value = state.tier || "ALL";
    document.getElementById("sortSelect").value = state.sort || "relevance";
    document.getElementById("chkTech").checked = Boolean(state.tech);
    document.getElementById("btnCrossFilter").classList.toggle("active", Boolean(state.cross_only));
    if (state.stack_q) document.getElementById("stackInput").value = state.stack_q;
    document.getElementById("stackTransportPill").textContent = HAS_TAURI
      ? "Runtime : Rust/Tauri natif · Lecture seule · Zéro simulation Brody"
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

  async function renderUniverse(bypassCache, mySeq) {
    const rootWrap = document.getElementById("visualRootWrap");
    const mapWrap = document.getElementById("visualMapWrap");

    // Case A: Opened a specific knowledge object -> V1.12/V1.13 Live Mind-Map of its relations + cards/list
    if (state.opened_obj_id) {
      rootWrap.style.display = "none";
      mapWrap.style.display = "flex";
      const det = await apiObject(state.opened_obj_id, bypassCache);
      if (mySeq !== loadSeq) return;
      if (!det || det.status !== "OK") {
        renderExplorerItems([]);
        return;
      }
      currentPreviewObj = det;
      const primaryTax = (det.taxonomy_attachments || [])[0];
      const taxNode = primaryTax ? taxById[primaryTax.tax_id] : (state.tax_id ? taxById[state.tax_id] : null);
      if (taxNode) syncSidebarToTax(taxNode.tax_id);
      renderPathBar([], taxNode, det);
      document.getElementById("centerTitle").textContent = det.display_title;
      document.getElementById("centerSubtitle").textContent = det.nature_fr + " · " + (det.relations || []).length + " connexions canoniques";
      document.getElementById("subCardsTitle").textContent = "Connexions directes & ponts inter-arbres (" + (det.relations || []).length + ")";

      const rels = (det.relations || []).filter(r => !state.cross_only || r.is_cross_tree);
      const items = rels.map(r => {
        const nm = NATURE_META[r.neighbor_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          kind: "object", id: r.neighbor_id, title: r.neighbor_title,
          subNote: (r.direction === "OUTGOING" ? "→ " : "← ") + r.predicate,
          description: (r.is_cross_tree ? "Pont inter-arbres (" + r.neighbor_trees.join(", ") + ") · " : "") + r.predicate,
          natureLabel: r.neighbor_nature_fr, natureTag: nm.tag, icon: nm.icon,
          accent: r.is_cross_tree ? "#22d3ee" : nm.color,
          domainLabel: r.is_cross_tree ? "⇄ " + r.neighbor_trees.join(", ") : (r.semantic_domain || "—"),
          tier: r.is_cross_tree ? "ESTABLISHED_CANONICAL" : "CONFIRMED_MULTI_EVIDENCE",
          connections: r.is_cross_tree ? 10 : 4,
          countBadge: r.is_cross_tree ? "Inter-arbres" : r.predicate
        };
      });
      renderExplorerItems(items);
      renderObjectPreview(det);
      setPager(null, items.length + " voisin(s) directs pour « " + shortLabel(det.display_title, 44) + " »");

      // Build Live Mind-Map SVG nodes & curved edges
      const nm = NATURE_META[det.semantic_nature] || NATURE_META.COMPLETE_NOTION;
      const gNodes = [{ id: det.id, kind: "object", label: det.display_title, color: nm.color, ring: 0, groupLabel: det.nature_fr }];
      const gEdges = [];
      const seen = new Set([det.id]);
      rels.slice(0, 18).forEach((r, idx) => {
        const rnm = NATURE_META[r.neighbor_nature] || NATURE_META.COMPLETE_NOTION;
        if (!seen.has(r.neighbor_id)) {
          seen.add(r.neighbor_id);
          gNodes.push({
            id: r.neighbor_id, kind: "object",
            label: (r.is_cross_tree ? "⇄ " : "") + r.neighbor_title,
            color: r.is_cross_tree ? "#22d3ee" : rnm.color,
            ring: idx < 10 ? 1 : 2,
            groupLabel: r.is_cross_tree ? "Pont inter-arbres" : r.neighbor_nature_fr
          });
        }
        gEdges.push({
          source: r.direction === "OUTGOING" ? det.id : r.neighbor_id,
          target: r.direction === "OUTGOING" ? r.neighbor_id : det.id,
          label: r.predicate,
          cross: Boolean(r.is_cross_tree)
        });
      });
      setLiveMindMap("Carte vivante — " + shortLabel(det.display_title, 48), gNodes, gEdges, det.id);
      return;
    }

    // Case B: Exhaustive Search
    if (state.search_q) {
      rootWrap.style.display = "none";
      mapWrap.style.display = "flex";
      const res = await apiSearchObjects(state.search_q, state.page, state.nature, state.tech);
      if (mySeq !== loadSeq) return;
      renderPathBar([], null, null);
      const pag = res.pagination || { page: 1, total_pages: 1, total_matching: 0 };
      document.getElementById("centerTitle").textContent = "Résultats pour « " + state.search_q + " »";
      document.getElementById("centerSubtitle").textContent = fmtNum(pag.total_matching) + " objet(s) trouvé(s) dans le patrimoine qualifié";
      document.getElementById("subCardsTitle").textContent = "Objets trouvés (" + fmtNum(pag.total_matching) + ")";

      const items = (res.items || []).map(o => {
        const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          kind: "object", id: o.id, title: o.title,
          subNote: o.excerpt || "", description: o.excerpt || "", formula: o.formula || "",
          natureLabel: o.nature_fr, natureTag: nm.tag, icon: nm.icon, accent: nm.color,
          domainLabel: o.primary_tax_id ? ((taxById[o.primary_tax_id] || {}).name_fr || o.primary_tax_id) : (o.domain || "—"),
          tier: o.verification_tier, connections: 5, countBadge: o.primary_tax_id || o.nature_fr
        };
      });
      renderExplorerItems(items);
      setPager(pag, fmtNum(pag.total_matching) + " résultat(s) · Page " + pag.page + "/" + Math.max(1, pag.total_pages));

      if (items.length > 0) {
        const rootId = "q-root";
        const gNodes = [{ id: rootId, kind: "taxonomy", label: "« " + state.search_q + " »", color: "#38bdf8", ring: 0, groupLabel: "Requête" }];
        const gEdges = [];
        items.slice(0, 14).forEach((it, idx) => {
          gNodes.push({ id: it.id, kind: "object", label: it.title, color: it.accent, ring: idx < 8 ? 1 : 2, groupLabel: it.natureLabel });
          gEdges.push({ source: rootId, target: it.id, label: it.natureLabel, cross: false });
        });
        setLiveMindMap("Constellation de recherche — « " + state.search_q + " »", gNodes, gEdges, rootId);
      }
      return;
    }

    // Case C: Inside a Tree34 Folder or Sub-domain -> Live Mind-Map of Children, Notions & Inter-Tree Bridges!
    if (state.tax_id) {
      rootWrap.style.display = "none";
      mapWrap.style.display = "flex";
      const data = await apiTree34({ tax_id: state.tax_id, page: state.page, limit: 24, nature: state.nature, tier: state.tier, tech: state.tech }, bypassCache);
      if (mySeq !== loadSeq) return;
      currentFolderData = data;
      const node = data.node;
      syncSidebarToTax(node.tax_id);
      renderPathBar(data.lineage, node, null);
      const cleanName = node.depth === 0 ? cleanTreeName(node.name_fr) : node.name_fr;
      document.getElementById("centerTitle").textContent = cleanName;
      document.getElementById("centerSubtitle").textContent = (node.definition_fr || "Sous-domaine Tree34").slice(0, 150);

      const folderItems = (data.children || []).map(ch => ({
        kind: "taxonomy", id: ch.tax_id, title: ch.name_fr,
        subNote: ch.definition_fr ? ch.definition_fr.slice(0, 90) : "Sous-domaine Tree34",
        description: ch.definition_fr || "",
        natureLabel: "Sous-domaine", natureTag: "t-know", icon: "📁",
        accent: CAT_COLORS[ch.category_id] || "#38bdf8",
        domainLabel: ch.tax_id, tier: "CONFIRMED_MULTI_EVIDENCE",
        connections: ch.cumulative_objects || 0,
        countBadge: fmtNum(ch.cumulative_objects || 0) + " objets"
      }));

      const objItems = (data.sample_qualified_objects || []).map(o => {
        const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
        return {
          kind: "object", id: o.id, title: o.title,
          subNote: o.formula ? "Formule : " + o.formula : (o.excerpt || "").slice(0, 90),
          description: o.excerpt || "", formula: o.formula || "",
          natureLabel: o.nature_fr, natureTag: nm.tag, icon: nm.icon, accent: nm.color,
          domainLabel: o.domain || node.tax_id, tier: o.verification_tier,
          connections: o.connections_count != null ? o.connections_count : 0,
          countBadge: (o.connections_count || 0) + " liens"
        };
      });

      const combined = state.page === 1 ? folderItems.concat(objItems) : objItems;
      document.getElementById("subCardsTitle").textContent =
        folderItems.length + " sous-domaine(s) · " + fmtNum(data.pagination.total_matching || 0) + " connaissance(s) qualifiée(s)";
      renderExplorerItems(combined);
      setPager(data.pagination, fmtNum(data.pagination.total_matching || 0) + " objet(s) qualifiés · " + folderItems.length + " sous-domaine(s)");

      if (state.selected_kind === "object" && state.selected_id) {
        await loadAndRenderObjectPreview(state.selected_id);
      } else {
        renderTaxonomyPreview(node);
      }

      // Build Live Mind-Map SVG for this Tree / Sub-domain
      const col = CAT_COLORS[node.category_id] || "#38bdf8";
      const gNodes = [{ id: node.tax_id, kind: "taxonomy", label: cleanName, color: col, ring: 0, badge: fmtNum(node.cumulative_objects || 0), groupLabel: "Arbre / Sous-domaine" }];
      const gEdges = [];
      const seen = new Set([node.tax_id]);

      if (!state.cross_only) {
        (data.children || []).slice(0, 9).forEach(ch => {
          if (seen.has(ch.tax_id)) return;
          seen.add(ch.tax_id);
          gNodes.push({ id: ch.tax_id, kind: "taxonomy", label: ch.name_fr, color: col, ring: 1, badge: fmtNum(ch.cumulative_objects || 0), groupLabel: "Sous-domaine" });
          gEdges.push({ source: node.tax_id, target: ch.tax_id, label: "sous-domaine", cross: false });
        });
        (data.sample_qualified_objects || []).slice(0, 9).forEach(o => {
          if (seen.has(o.id)) return;
          seen.add(o.id);
          const nm = NATURE_META[o.semantic_nature] || NATURE_META.COMPLETE_NOTION;
          gNodes.push({ id: o.id, kind: "object", label: o.title, color: nm.color, ring: 2, groupLabel: o.nature_fr });
          gEdges.push({ source: node.tax_id, target: o.id, label: o.nature_fr, cross: false });
        });
      }
      (data.transversal_bridges || []).slice(0, 7).forEach(b => {
        const otherId = (b.source_tax_id === node.tax_id || b.source_tree === node.tree_id) ? b.target_tax_id : b.source_tax_id;
        const otherName = otherId === b.target_tax_id ? b.target_name : b.source_name;
        if (!seen.has(otherId)) {
          seen.add(otherId);
          gNodes.push({ id: otherId, kind: "taxonomy", label: "⇄ " + otherName, color: "#22d3ee", ring: 1, groupLabel: "Pont inter-arbres" });
        }
        gEdges.push({ source: node.tax_id, target: otherId, label: b.bridge_type, cross: true });
      });

      setLiveMindMap("Carte vivante — " + cleanName + " (sous-domaines, notions & ponts)", gNodes, gEdges, node.tax_id);
      return;
    }

    // Case D: Root — Rich V1.13 Macro Constellation + Group Cards Welcome Screen!
    currentFolderData = null;
    rootWrap.style.display = "flex";
    mapWrap.style.display = "none";
    renderPathBar([], null, null);
    document.getElementById("centerTitle").textContent = "Univers de la connaissance — 34 Arbres fondateurs & 98 sous-domaines";
    document.getElementById("centerSubtitle").textContent = "Constellation interactive V1.12/V1.13 · cliquez pour inspecter, double-cliquez pour plonger dans un arbre";

    const rootItems = (rootData.roots || []).map(r => ({
      kind: "taxonomy", id: r.tax_id, title: cleanTreeName(r.name_fr),
      subNote: (r.definition_fr || "").slice(0, 95),
      description: r.definition_fr || "",
      natureLabel: "Arbre fondateur", natureTag: "t-est", icon: "📁",
      accent: CAT_COLORS[r.category_id] || "#38bdf8",
      domainLabel: r.category_name || r.category_id,
      tier: "ESTABLISHED_CANONICAL", connections: r.cumulative_objects || 0,
      countBadge: fmtNum(r.cumulative_objects || 0) + " objets"
    }));
    renderExplorerItems(rootItems);
    renderMacroConstellation();
    setPager(null, "34 arbres fondateurs · " + (rootData.total_taxonomy_nodes - 34) + " sous-domaines · " + (rootData.transversal_bridges || []).filter(b => b.verification_status === "VERIFIED_BY_CANONICAL_DATA").length + " ponts transversaux vérifiés");

    if (state.selected_kind === "taxonomy" && state.selected_id && taxById[state.selected_id]) {
      renderTaxonomyPreview(taxById[state.selected_id]);
    } else if (taxById["T11"]) {
      // Show rich Science preview or World Graph welcome on right inspector
      const cov = rootData.honest_coverage || {};
      const tiers = cov.by_best_verification_tier || {};
      document.getElementById("previewBody").innerHTML =
        '<div class="inspector-card">' +
        '<div class="pill-row"><span class="dom-pill" style="background:#38bdf8;">Ossature Tree34</span><span class="meta-pill">Anti-Ouroboros actif</span></div>' +
        '<h3>Bienvenue dans le World Graph</h3>' +
        '<p class="muted">Chaque bulle de la constellation et chaque dossier à gauche correspond à l\'un des 34 arbres fondateurs, dépliable jusqu\'aux notions qualifiées, équations et ponts inter-domaines.</p>' +
        '<div><span class="tag t-est">Établis &amp; Corroborés : ' + fmtNum((tiers.ESTABLISHED_CANONICAL || 0) + (tiers.CONFIRMED_MULTI_EVIDENCE || 0)) + '</span>' +
        '<span class="tag t-cand">Candidats : ' + fmtNum(tiers.CANDIDATE_SINGLE_SIGNAL || 0) + '</span>' +
        '<span class="tag t-gap">Inconnus : ' + fmtNum(cov.unclassified_uncertain_honest || 0) + '</span></div></div>' +
        '<div class="inspector-card"><h4>Ponts inter-arbres de référence</h4><div class="link-list">' +
        (rootData.transversal_bridges || []).slice(0, 6).map(b =>
          '<div class="link-row" data-prev-tax="' + esc(b.source_tax_id) + '">' +
          '<div class="link-why">' + esc(b.bridge_type) + '</div>' +
          '<div class="link-target"><span>' + esc(b.source_name) + ' ⇄ ' + esc(b.target_name) + '</span></div>' +
          '<div class="muted" style="font-size:0.74rem;">' + esc(b.justification) + '</div></div>'
        ).join("") + '</div></div>';
      bindPreviewLinks();
    }
  }

  /* ── Space 2: Autonomous Stack Obsidia Explorer (V1.24 Native 34-Tree Anchor) ── */
  const stackState = {
    organ: "ALL",
    integration: "ADAPTER_AVAILABLE", // Default on open: Tous les organes + Disponible via adaptateur P1 (29 items)
    tax_id: "",
    tree_filter_q: "",
    expanded_trees: new Set(["T04", "T10", "T11", "T12", "T14"]),
    selected_id: null,
    selected_kind: null, // "item" | "tax" | "organ"
    focused_item_id: null,
    question: "",
    history: [],
    histIdx: -1,
    scopeData: null
  };

  function getNative34Trees(data) {
    return (data && data.native_34_anchor && data.native_34_anchor.trees) || [];
  }

  function getNative34Families(data) {
    return (data && data.native_34_anchor && data.native_34_anchor.families) || [];
  }

  function findNativeTreeOrSub(data, taxId) {
    if (!taxId) return null;
    const trees = getNative34Trees(data);
    for (const t of trees) {
      if (t.tax_id === taxId) return { kind: "root", tree: t, sub: null };
      for (const s of (t.uwg_subdomains || [])) {
        if (s.tax_id === taxId) return { kind: "sub", tree: t, sub: s };
      }
    }
    return null;
  }

  function stackAlignmentTag(status, labelFr) {
    if (status === "EXACT_ROOT_AND_STACK_CONNECTED") {
      return '<span class="tag t-est">' + esc(labelFr || "Ancré · Connecté P1") + '</span>';
    }
    if (status === "PARTIAL_UWG_POPULATED_STACK_UNCONNECTED") {
      return '<span class="tag t-cand">' + esc(labelFr || "Partiel · Stack P1 non reliée") + '</span>';
    }
    return '<span class="tag t-gap">' + esc(labelFr || "Lacune · Patrimoine minimal") + '</span>';
  }

  function pushStackHistory(snap) {
    const copy = {
      organ: snap.organ,
      integration: snap.integration,
      tax_id: snap.tax_id,
      selected_id: snap.selected_id,
      selected_kind: snap.selected_kind,
      focused_item_id: snap.focused_item_id,
      question: snap.question
    };
    const cur = stackState.history[stackState.histIdx];
    if (cur && JSON.stringify(cur) === JSON.stringify(copy)) return;
    stackState.history = stackState.history.slice(0, stackState.histIdx + 1);
    stackState.history.push(copy);
    if (stackState.history.length > 40) stackState.history.shift();
    stackState.histIdx = stackState.history.length - 1;
    updateStackNavButtons();
  }

  function updateStackNavButtons() {
    const bBack = document.getElementById("btnStackBack");
    const bFwd = document.getElementById("btnStackFwd");
    if (bBack) bBack.disabled = stackState.histIdx <= 0;
    if (bFwd) bFwd.disabled = stackState.histIdx < 0 || stackState.histIdx >= stackState.history.length - 1;
  }

  async function navigateStack(patch, opts) {
    const o = opts || {};
    Object.assign(stackState, patch || {});
    if (!o.skipHistory) pushStackHistory(stackState);
    else updateStackNavButtons();
    await renderStackWorkspace(Boolean(o.bypassCache));
  }

  function stackIntegrationTag(level, labelFr) {
    if (level === "USED_IN_REASONING") return '<span class="tag t-mem">' + esc(labelFr || "Mobilisé dans le raisonnement") + '</span>';
    if (level === "ADAPTER_AVAILABLE") return '<span class="tag t-est">' + esc(labelFr || "Disponible via adaptateur P1") + '</span>';
    return '<span class="tag t-gap">' + esc(labelFr || "Non intégré (NON ACQUIS)") + '</span>';
  }

  function renderStackPathBar() {
    const bar = document.getElementById("stackPathBar");
    const segs = [{ label: "Stack Obsidia (34 Arbres)", action: () => navigateStack({ organ: "ALL", integration: "ADAPTER_AVAILABLE", tax_id: "", focused_item_id: null, selected_id: null, selected_kind: null, question: "" }) }];
    if (stackState.organ && stackState.organ !== "ALL") {
      segs.push({ label: "Organe : " + stackState.organ, action: () => navigateStack({ tax_id: "", focused_item_id: null, selected_id: stackState.organ, selected_kind: "organ" }) });
    }
    if (stackState.tax_id) {
      const hit = findNativeTreeOrSub(stackState.scopeData, stackState.tax_id);
      if (hit && hit.kind === "sub") {
        segs.push({
          label: hit.tree.canon_id + " · " + cleanTreeName(hit.tree.name_fr),
          action: () => navigateStack({ tax_id: hit.tree.tax_id, focused_item_id: null, selected_id: hit.tree.tax_id, selected_kind: "tax" })
        });
        segs.push({
          label: hit.sub.name_fr,
          action: () => navigateStack({ tax_id: hit.sub.tax_id, focused_item_id: null, selected_id: hit.sub.tax_id, selected_kind: "tax" })
        });
      } else if (hit && hit.kind === "root") {
        segs.push({
          label: hit.tree.canon_id + " · " + hit.tree.name_fr,
          action: () => navigateStack({ tax_id: hit.tree.tax_id, focused_item_id: null, selected_id: hit.tree.tax_id, selected_kind: "tax" })
        });
      } else {
        const tNode = (stackState.scopeData && stackState.scopeData.stack_tree || []).find(t => t.tax_id === stackState.tax_id);
        segs.push({ label: tNode ? tNode.name_fr : stackState.tax_id, action: () => navigateStack({ focused_item_id: null, selected_id: stackState.tax_id, selected_kind: "tax" }) });
      }
    }
    if (stackState.focused_item_id) {
      const it = (stackState.scopeData && stackState.scopeData.items || []).find(x => x.id === stackState.focused_item_id);
      segs.push({ label: shortLabel(it ? it.title : stackState.focused_item_id, 34), action: null });
    } else if (stackState.question) {
      segs.push({ label: "Question active", action: null });
    }
    bar.innerHTML = segs.map((s, idx) =>
      (idx > 0 ? '<span class="crumb-sep">›</span>' : '') +
      '<span class="crumb ' + (idx === segs.length - 1 ? "current" : "") + '" data-st-seg="' + idx + '">' + esc(s.label) + '</span>'
    ).join("");
    bar.querySelectorAll("[data-st-seg]").forEach(el => {
      const seg = segs[Number(el.getAttribute("data-st-seg"))];
      if (seg && seg.action) el.addEventListener("click", seg.action);
    });
  }

  function renderStackSidebar(data) {
    const orgEl = document.getElementById("stackOrgansList");
    const bidir = (data.native_34_anchor && data.native_34_anchor.bidirectional_index) || {};
    const orgToTrees = bidir.organ_to_trees || {};

    const br27Turns = ((data.counts && data.counts.used_in_reasoning) || (data.bridge_v127 && data.bridge_v127.brody_used_in_reasoning_attested_turns) || 0);
    orgEl.innerHTML = (data.organs || []).map(o => {
      const act = stackState.organ === o.organ_id;
      const isBrodyAtt = o.organ_id === "BRODY_MEGA11" && br27Turns > 0;
      const dotCol = (o.integration_level === "USED_IN_REASONING" || isBrodyAtt)
        ? "#a78bfa"
        : (o.integration_level === "ADAPTER_AVAILABLE" ? "#34d399" : "#f87171");
      const touchedTrees = (orgToTrees[o.organ_id] || []).length;
      const badgeTxt = isBrodyAtt
        ? (br27Turns + " tours")
        : (o.active ? (touchedTrees + " arb.") : "0 · att.");
      return '<div class="tree-row ' + (act ? "active" : "") + '" data-stack-organ="' + esc(o.organ_id) + '" title="' + esc(o.role_fr) + '">' +
        '<span class="tree-color-dot" style="background:' + dotCol + '"></span>' +
        '<span class="tree-label">' + esc(o.organ_id) + '</span>' +
        '<span class="count-pill">' + esc(badgeTxt) + '</span></div>';
    }).join("");

    orgEl.querySelectorAll("[data-stack-organ]").forEach(el => {
      el.addEventListener("click", () => {
        const oid = el.getAttribute("data-stack-organ");
        const nextOrg = stackState.organ === oid ? "ALL" : oid;
        navigateStack({ organ: nextOrg, focused_item_id: null, selected_id: nextOrg === "ALL" ? null : oid, selected_kind: nextOrg === "ALL" ? null : "organ" });
      });
    });

    // PERMANENT 34 NATIVE OBSIDIA TREES (arbres_34.canon.json) GROUPED BY 8 CANONICAL FAMILIES
    const treeEl = document.getElementById("stackTreeNav");
    const families = getNative34Families(data);
    const allTrees = getNative34Trees(data);
    const treeById = {};
    for (const t of allTrees) treeById[t.tax_id] = t;

    const filterQ = (stackState.tree_filter_q || "").trim().toLowerCase();
    const activeOrganTreeIds = new Set(
      stackState.organ && stackState.organ !== "ALL"
        ? (orgToTrees[stackState.organ] || []).map(x => x.tax_id)
        : []
    );

    if (!families.length || !allTrees.length) {
      treeEl.innerHTML = '<div class="side-empty">Ancrage 34 arbres indisponible.</div>';
      return;
    }

    let html = "";
    for (const fam of families) {
      const fTrees = (fam.tree_tax_ids || []).map(tid => treeById[tid]).filter(Boolean);
      const matchingTrees = fTrees.filter(t => {
        if (!filterQ) return true;
        if ((t.canon_id + " " + t.name_fr + " " + t.folder + " " + fam.label_fr).toLowerCase().includes(filterQ)) return true;
        return (t.uwg_subdomains || []).some(s => (s.tax_id + " " + s.name_fr).toLowerCase().includes(filterQ));
      });
      if (!matchingTrees.length) continue;

      html += '<div class="tree-cat-head" style="margin-top:6px;">' +
        '<span class="tree-color-dot" style="background:' + esc(fam.color) + '"></span>' +
        '<span>' + esc(fam.label_fr) + '</span>' +
        '<span class="count-pill" style="margin-left:auto;" title="Arbres reliés P1 / Arbres natifs">' + fam.connected_trees_count + '/' + fam.trees_count + '</span>' +
      '</div>';

      for (const t of matchingTrees) {
        const subs = t.uwg_subdomains || [];
        const isRootActive = stackState.tax_id === t.tax_id;
        const hasActiveChild = stackState.tax_id && stackState.tax_id.startsWith(t.tax_id + ".");
        const isExpanded = Boolean(filterQ) || hasActiveChild || stackState.expanded_trees.has(t.tax_id);
        const isOrgMatch = activeOrganTreeIds.size > 0 && activeOrganTreeIds.has(t.tax_id);
        const dimStyle = activeOrganTreeIds.size > 0 && !isOrgMatch && !isRootActive && !hasActiveChild ? ' style="opacity:0.55;"' : '';
        const p1Cnt = t.available_p1_items_count || 0;
        const badgeStyle = p1Cnt > 0
          ? 'background:rgba(52,211,153,0.18);color:#6ee7b7;border:1px solid rgba(52,211,153,0.45);'
          : 'background:rgba(148,163,184,0.12);color:#94a3b8;';
        const badgeTitle = p1Cnt > 0
          ? (p1Cnt + ' disponible(s) P1 · ' + subs.length + ' sous-domaines UWG')
          : ('0 relié P1 (lacune intégration) · ' + subs.length + ' sous-domaines UWG · ' + fmtNum(t.uwg_cumulative_objects) + ' obj. UWG');

        html += '<div class="tree-row ' + (isRootActive ? "active" : "") + '" data-stack-tax="' + esc(t.tax_id) + '"' + dimStyle + ' title="' + esc(t.folder + " — " + t.alignment_label_fr) + '">' +
          '<span class="tree-caret" data-stack-toggle="' + esc(t.tax_id) + '">' + (subs.length ? (isExpanded ? "▾" : "▸") : "·") + '</span>' +
          '<span class="tree-color-dot" style="background:' + esc(t.family_color) + '"></span>' +
          '<span class="tree-label">' + esc(t.canon_id + " · " + cleanTreeName(t.name_fr)) + '</span>' +
          '<span class="count-pill" style="' + badgeStyle + '" title="' + esc(badgeTitle) + '">' + (p1Cnt > 0 ? ("P1:" + p1Cnt) : ("∅ " + subs.length + "sd")) + '</span></div>';

        if (isExpanded && subs.length) {
          const visSubs = subs.filter(s => !filterQ || (s.tax_id + " " + s.name_fr + " " + t.name_fr).toLowerCase().includes(filterQ));
          if (visSubs.length) {
            html += '<div class="tree-children">' + visSubs.map(s => {
              const sAct = stackState.tax_id === s.tax_id;
              const sp1 = s.adapter_available_count || 0;
              return '<div class="tree-row ' + (sAct ? "active" : "") + '" data-stack-tax="' + esc(s.tax_id) + '" title="' + esc(s.tax_id + " · " + s.origin_status) + '">' +
                '<span class="tree-caret">·</span>' +
                '<span class="tree-label">' + esc(s.name_fr) + '</span>' +
                '<span class="count-pill">' + (sp1 > 0 ? ("P1:" + sp1) : fmtNum(s.uwg_cumulative_objects)) + '</span></div>';
            }).join("") + '</div>';
          }
        }
      }
    }

    treeEl.innerHTML = html || '<div class="side-empty">Aucun arbre ne correspond au filtre.</div>';

    treeEl.querySelectorAll("[data-stack-toggle]").forEach(el => {
      el.addEventListener("click", ev => {
        ev.stopPropagation();
        const tid = el.getAttribute("data-stack-toggle");
        if (stackState.expanded_trees.has(tid)) stackState.expanded_trees.delete(tid);
        else stackState.expanded_trees.add(tid);
        renderStackSidebar(data);
      });
    });

    treeEl.querySelectorAll("[data-stack-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-stack-tax");
        const rootTid = tid.split(".")[0];
        stackState.expanded_trees.add(rootTid);
        navigateStack({ tax_id: tid, focused_item_id: null, selected_id: tid, selected_kind: "tax" });
      });
    });
  }

  function renderStackGraph(data) {
    const svg = document.getElementById("stack-graph-svg");
    const items = data.items || [];
    const rels = data.relations || [];
    const W = 920, H = 380, cx = W / 2, cy = H / 2;

    const focusItem = stackState.focused_item_id ? items.find(x => x.id === stackState.focused_item_id) : null;
    const taxHit = stackState.tax_id ? findNativeTreeOrSub(data, stackState.tax_id) : null;
    const centerLabel = focusItem
      ? shortLabel(focusItem.title, 26)
      : (taxHit
        ? (taxHit.kind === "sub" ? shortLabel(taxHit.sub.name_fr, 24) : (taxHit.tree.canon_id + " · " + cleanTreeName(taxHit.tree.name_fr)))
        : (stackState.organ !== "ALL" ? stackState.organ : "Stack · 34 Arbres"));
    const centerColor = focusItem
      ? (focusItem.integration_level === "ADAPTER_AVAILABLE" ? "#34d399" : "#f87171")
      : (taxHit ? (taxHit.tree.family_color || "#38bdf8") : "#38bdf8");

    // Build graph nodes: real Stack items when present; otherwise for an unconnected native tree show its UWG sub-domains & bridges (explicitly marked non-connected P1!)
    let graphMode = "items";
    let displayNodes = [];
    if (focusItem) {
      displayNodes = items
        .filter(it => it.id !== focusItem.id && (rels.some(r => (r.source === focusItem.id && r.target === it.id) || (r.target === focusItem.id && r.source === it.id)) || it.tax_id === focusItem.tax_id))
        .slice(0, 14)
        .map(it => ({
          id: it.id, kind: "item", title: it.title,
          color: it.integration_level === "USED_IN_REASONING" ? "#a78bfa" : (it.integration_level === "ADAPTER_AVAILABLE" ? "#34d399" : "#f87171"),
          badge: it.integration_level === "ADAPTER_AVAILABLE" ? "P1" : "∅",
          dashed: it.integration_level === "NOT_INTEGRATED"
        }));
    } else if (items.length > 0) {
      displayNodes = items.slice(0, 14).map(it => ({
        id: it.id, kind: "item", title: it.title,
        color: it.integration_level === "USED_IN_REASONING" ? "#a78bfa" : (it.integration_level === "ADAPTER_AVAILABLE" ? "#34d399" : "#f87171"),
        badge: it.integration_level === "ADAPTER_AVAILABLE" ? "P1" : "∅",
        dashed: it.integration_level === "NOT_INTEGRATED"
      }));
    } else if (taxHit && stackState.integration !== "USED_IN_REASONING" && stackState.organ !== "BRODY_MEGA11") {
      // Unconnected native tree -> show its UWG sub-domains & verified inter-tree bridges transparently as non-connected UWG structure
      graphMode = "tree_gap_structure";
      const t = taxHit.tree;
      const subNodes = (t.uwg_subdomains || []).slice(0, 8).map(s => ({
        id: s.tax_id, kind: "tax", title: s.name_fr, color: "#fbbf24", badge: "SD", dashed: true
      }));
      const bridgeTreeIds = [];
      const seenBr = new Set([t.tax_id]);
      for (const b of (t.uwg_verified_bridges || [])) {
        if (b.other_tree_tax_id && !seenBr.has(b.other_tree_tax_id)) {
          seenBr.add(b.other_tree_tax_id);
          const ot = getNative34Trees(data).find(x => x.tax_id === b.other_tree_tax_id);
          if (ot) bridgeTreeIds.push({ id: ot.tax_id, kind: "tax", title: ot.canon_id + " · " + cleanTreeName(ot.name_fr), color: "#22d3ee", badge: "⇄", dashed: true });
        }
        if (bridgeTreeIds.length >= 6) break;
      }
      displayNodes = subNodes.concat(bridgeTreeIds);
    }

    document.getElementById("stackGraphTitle").textContent = focusItem
      ? "Graphe Stack — Relations autour de « " + shortLabel(focusItem.title, 44) + " »"
      : (graphMode === "tree_gap_structure" && taxHit
        ? "Structure UWG de " + taxHit.tree.canon_id + " · " + taxHit.tree.name_fr + " (0 relié P1 · lacune d'intégration)"
        : "Graphe autonome Stack Obsidia — " + items.length + " élément(s) dans le filtre actuel");

    const pos = { "__center__": { x: cx, y: cy } };
    displayNodes.forEach((n, idx) => {
      const a = (idx / Math.max(1, displayNodes.length)) * Math.PI * 2 - Math.PI / 2;
      const rx = idx % 2 === 0 ? 295 : 210;
      const ry = idx % 2 === 0 ? 132 : 95;
      pos[n.id] = { x: cx + Math.cos(a) * rx, y: cy + Math.sin(a) * ry };
    });

    const parts = [
      '<defs>' +
      '<marker id="st-arr-ok" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#34d399" /></marker>' +
      '<marker id="st-arr-no" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#f87171" /></marker>' +
      '<marker id="st-arr-gap" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#fbbf24" /></marker>' +
      '<filter id="st-glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>' +
      '</defs>'
    ];

    // Spokes from center
    displayNodes.forEach(n => {
      const p = pos[n.id];
      const strokeCol = n.kind === "tax" ? "rgba(251,191,36,0.48)" : (!n.dashed ? "rgba(52,211,153,0.45)" : "rgba(248,113,113,0.45)");
      const marker = n.kind === "tax" ? "st-arr-gap" : (!n.dashed ? "st-arr-ok" : "st-arr-no");
      parts.push('<line x1="' + cx + '" y1="' + cy + '" x2="' + p.x.toFixed(1) + '" y2="' + p.y.toFixed(1) + '" stroke="' + strokeCol + '" stroke-width="1.6"' + (n.dashed ? ' stroke-dasharray="5 4"' : '') + ' marker-end="url(#' + marker + ')" />');
    });

    // Inter-item relations inside Stack scope
    if (graphMode === "items") {
      rels.forEach(r => {
        const a = pos[r.source], b = pos[r.target];
        if (!a || !b) return;
        parts.push('<line x1="' + a.x.toFixed(1) + '" y1="' + a.y.toFixed(1) + '" x2="' + b.x.toFixed(1) + '" y2="' + b.y.toFixed(1) + '" stroke="#22d3ee" stroke-opacity="0.7" stroke-width="2" />');
      });
    }

    // Center hub
    parts.push(
      '<g>' +
      '<circle cx="' + cx + '" cy="' + cy + '" r="42" fill="none" stroke="' + centerColor + '" stroke-opacity="0.45" stroke-width="2" filter="url(#st-glow)" />' +
      '<circle cx="' + cx + '" cy="' + cy + '" r="34" fill="#132245" stroke="' + centerColor + '" stroke-width="2.5" />' +
      '<text x="' + cx + '" y="' + (cy + 4) + '" text-anchor="middle" fill="#fff" font-size="10.2" font-weight="800">' + esc(shortLabel(centerLabel, 18)) + '</text>' +
      '</g>'
    );

    if (displayNodes.length === 0) {
      const emptyMsg = stackState.integration === "USED_IN_REASONING" || stackState.organ === "BRODY_MEGA11"
        ? "Aucun élément mobilisé dans le raisonnement Brody à ce stade (USED_IN_REASONING = 0)"
        : "Aucun élément dans ce filtre — cliquez sur un des 34 arbres natifs à gauche";
      parts.push(
        '<g transform="translate(' + cx + ',' + (cy + 78) + ')">' +
        '<rect x="-285" y="-18" width="570" height="36" rx="10" fill="rgba(16,23,41,0.95)" stroke="#a78bfa" stroke-width="1.4" />' +
        '<text text-anchor="middle" y="5" fill="#e9ddff" font-size="11.5" font-weight="700">' + esc(emptyMsg) + '</text>' +
        '</g>'
      );
    }

    // Surrounding nodes
    displayNodes.forEach(n => {
      const p = pos[n.id];
      const isSel = stackState.selected_id === n.id;
      const lbl = shortLabel(n.title, 22);
      const bw = Math.max(76, lbl.length * 6.0 + 14);
      parts.push(
        '<g class="st-node" data-st-graph-id="' + esc(n.id) + '" data-st-graph-kind="' + esc(n.kind) + '" transform="translate(' + p.x.toFixed(1) + ',' + p.y.toFixed(1) + ')" style="cursor:pointer;">' +
        (isSel ? '<circle r="23" fill="none" stroke="#fff" stroke-width="2.2" filter="url(#st-glow)" />' : '') +
        '<circle r="16" fill="' + n.color + '" stroke="#070b16" stroke-width="2.2"' + (n.dashed ? ' stroke-dasharray="4 3"' : '') + ' />' +
        '<text text-anchor="middle" y="3.5" fill="#050b16" font-size="8.5" font-weight="800">' + esc(n.badge) + '</text>' +
        '<rect x="' + (-bw / 2).toFixed(1) + '" y="20" width="' + bw.toFixed(1) + '" height="17" rx="5" fill="rgba(7,11,22,0.92)" stroke="' + n.color + '" stroke-opacity="0.7" />' +
        '<text text-anchor="middle" y="31.5" fill="#fff" font-size="9.5" font-weight="700">' + esc(lbl) + '</text>' +
        '</g>'
      );
    });

    svg.innerHTML = parts.join("");
    svg.querySelectorAll(".st-node").forEach(el => {
      const nid = el.getAttribute("data-st-graph-id");
      const nkind = el.getAttribute("data-st-graph-kind") || "item";
      el.addEventListener("click", () => {
        if (nkind === "tax") {
          const rootTid = nid.split(".")[0];
          stackState.expanded_trees.add(rootTid);
          navigateStack({ tax_id: nid, focused_item_id: null, selected_id: nid, selected_kind: "tax" });
        } else {
          stackState.selected_id = nid;
          stackState.selected_kind = "item";
          pushStackHistory(stackState);
          renderStackGraph(data);
          renderStackInspector(data);
        }
      });
      el.addEventListener("dblclick", () => {
        if (nkind === "tax") {
          const rootTid = nid.split(".")[0];
          stackState.expanded_trees.add(rootTid);
          navigateStack({ tax_id: nid, focused_item_id: null, selected_id: nid, selected_kind: "tax" });
        } else {
          navigateStack({ focused_item_id: nid, selected_id: nid, selected_kind: "item" });
        }
      });
    });
  }

  async function renderStackInspector(data) {
    const box = document.getElementById("stackInspector");
    const items = data.items || [];
    const rels = data.relations || [];
    const bidir = (data.native_34_anchor && data.native_34_anchor.bidirectional_index) || {};
    const orgToTrees = bidir.organ_to_trees || {};

    // 1. Selected an organ -> Bidirectional Organe -> Arbre -> Connaissance inside Stack Obsidia
    if (stackState.selected_kind === "organ" && stackState.selected_id) {
      const org = (data.organs || []).find(o => o.organ_id === stackState.selected_id);
      if (org) {
        const linkedTrees = orgToTrees[org.organ_id] || [];
        box.innerHTML =
          '<div class="inspector-card">' +
          '<div class="pill-row">' + stackIntegrationTag(org.integration_level, org.integration_label_fr) + '</div>' +
          '<h3>⚙ ' + esc(org.label_fr) + '</h3>' +
          '<p class="muted">' + esc(org.role_fr) + '</p>' +
          '<div class="muted" style="font-size:0.78rem;">Éléments visibles dans ce filtre : <b>' + items.length + '</b> · Arbres natifs touchés : <b>' + linkedTrees.length + '/34</b></div>' +
          (org.organ_id === "BRODY_MEGA11"
            ? ((data.bridge_v127 && data.bridge_v127.brody_used_in_reasoning_attested_turns > 0)
                ? '<div class="link-row" style="margin-top:8px;border-color:rgba(167,139,250,0.45);"><b>Statut attesté Brody MEGA11 (V1.27)</b><div class="muted">USED_IN_REASONING = ' + data.bridge_v127.brody_used_in_reasoning_attested_turns + ' tour(s) natif(s) attesté(s) sur <code>' + esc((data.bridge_v127.runtime_discovery && data.bridge_v127.runtime_discovery.brody_mega11 && data.bridge_v127.runtime_discovery.brody_mega11.workspace_name) || "BRODY_X138") + '</code> (lecture seule, KX108_ONLY).</div></div>'
                : '<div class="link-row stack-not-acquired-card" style="margin-top:8px;"><b>Statut honnête Brody</b><div class="muted">USED_IN_REASONING = 0. Contrat V1.24 validé en schéma, attestation MEGA11 en attente.</div></div>')
            : '') +
          '</div>' +
          '<div class="inspector-card">' +
          '<h4>Arbres natifs reliés à cet organe (' + linkedTrees.length + '/34)</h4>' +
          '<p class="muted" style="font-size:0.74rem;margin:0 0 6px;">Navigation bidirectionnelle : Organe → Arbre → Connaissance (dans Stack)</p>' +
          '<div class="link-list">' +
          (linkedTrees.length ? linkedTrees.map(lt =>
            '<div class="link-row" data-st-org-tree="' + esc(lt.tax_id) + '">' +
            '<div class="link-target"><span>📁 ' + esc(lt.canon_id + " · " + lt.name_fr) + '</span>' +
            '<span class="tag ' + (lt.adapter_available_count > 0 ? "t-est" : "t-gap") + '">' + (lt.adapter_available_count > 0 ? ("P1:" + lt.adapter_available_count) : ("Lacunes:" + lt.not_integrated_count)) + '</span></div>' +
            '<div class="muted" style="font-size:0.72rem;">' + esc(lt.family_id) + '</div></div>'
          ).join("") : '<span class="muted">Aucun arbre encore relié à cet organe.</span>') +
          '</div></div>';

        box.querySelectorAll("[data-st-org-tree]").forEach(el => {
          el.addEventListener("click", () => {
            const tid = el.getAttribute("data-st-org-tree");
            stackState.expanded_trees.add(tid);
            navigateStack({ organ: org.organ_id, tax_id: tid, focused_item_id: null, selected_id: tid, selected_kind: "tax" });
          });
        });
        return;
      }
    }

    // 2. Selected one of the 34 Native Obsidia Trees (or one of its 98 UWG sub-domains)
    if (stackState.selected_kind === "tax" && stackState.selected_id) {
      const hit = findNativeTreeOrSub(data, stackState.selected_id);
      if (hit) {
        const t = hit.tree;
        const sub = hit.sub;
        const treeItems = items.filter(x => (x.tax_id === stackState.selected_id || String(x.tax_id || "").startsWith(stackState.selected_id + ".")));
        box.innerHTML =
          '<div class="inspector-card ' + (t.available_p1_items_count === 0 ? "stack-not-acquired-card" : "") + '">' +
          '<div class="pill-row">' +
            '<span class="dom-pill" style="background:' + esc(t.family_color) + ';">' + esc(t.family_label_fr) + '</span>' +
            '<span class="meta-pill">arbres_34 · ' + esc(t.canon_id) + '</span>' +
            stackAlignmentTag(t.alignment_status, t.alignment_label_fr) +
          '</div>' +
          '<h3>📁 ' + esc(sub ? (sub.tax_id + " · " + sub.name_fr) : (t.canon_id + " · " + t.name_fr)) + '</h3>' +
          (sub ? '<div class="muted" style="font-size:0.74rem;margin-bottom:4px;">Arbre natif parent : <button class="starter-chip" data-st-tree-sub="' + esc(t.tax_id) + '">' + esc(t.canon_id + " · " + t.name_fr) + '</button> · Statut sous-domaine : <code>' + esc(sub.origin_status) + '</code></div>' : '') +
          '<p class="muted" style="margin:4px 0 8px;">' + esc((sub && sub.definition_fr) || t.documentary_definition || "Arbre fondateur Obsidia (contexte uniquement, non-décision).") + '</p>' +
          '<div class="muted" style="font-size:0.73rem;margin-bottom:6px;">Dossier canonique : <code>' + esc(t.folder) + '</code> · Domaine runtime : <code>' + esc(t.runtime_domain || "—") + '</code> · <code>KX108_ONLY</code></div>' +
          '<div class="pill-wrap">' +
            '<span class="tag t-est">Disponibles P1 : ' + (t.available_p1_items_count || 0) + '</span>' +
            '<span class="tag t-mem">Raisonnement Brody : ' + (t.used_in_reasoning_count || 0) + '</span>' +
            '<span class="tag t-cand">Sous-domaines UWG : ' + (t.uwg_subdomains_count || 0) + '</span>' +
            '<span class="tag t-know">Objets UWG : ' + fmtNum(t.uwg_cumulative_objects) + '</span>' +
          '</div>' +
          '<button class="btn-global-jump" id="btnStackSeeGlobalTax">🌐 Voir dans l\'univers global</button>' +
          '</div>' +

          // Connected Obsidia Organs (Bidirectional Arbre -> Organe)
          '<div class="inspector-card"><h4>Organes Obsidia raccordés (' + (t.connected_organs || []).length + ' actifs)</h4>' +
          '<div class="pill-wrap">' +
          ((t.connected_organs || []).length
            ? (t.connected_organs || []).map(o => '<span class="mini-pill" data-st-tree-organ="' + esc(o) + '">⚙ ' + esc(o) + '</span>').join("")
            : '<span class="muted">Aucun organe P1 actif raccordé à cet arbre (lacune d\'intégration).</span>') +
          ((t.gap_only_organs || []).map(o => '<span class="mini-pill" style="border-color:rgba(248,113,113,0.45);color:#fca5a5;" data-st-tree-organ="' + esc(o) + '">∅ ' + esc(o) + '</span>').join("")) +
          '</div></div>' +

          // Associated UWG Sub-domains (DERIVED_TAXONOMY_CANDIDATE)
          '<div class="inspector-card"><h4>Sous-domaines UWG associés (' + (t.uwg_subdomains || []).length + ')</h4>' +
          '<div class="preset-row" style="margin-top:0;">' +
          ((t.uwg_subdomains || []).slice(0, 14).map(s =>
            '<button class="starter-chip" data-st-tree-sub="' + esc(s.tax_id) + '">' + esc(s.tax_id + " · " + shortLabel(s.name_fr, 28)) + (s.adapter_available_count > 0 ? (" [P1:" + s.adapter_available_count + "]") : "") + '</button>'
          ).join("") || '<span class="muted">Aucun sous-domaine dérivé.</span>') +
          '</div></div>' +

          // Available Knowledge inside this tree (Arbre -> Connaissance)
          '<div class="inspector-card"><h4>Connaissances dans cet arbre (' + treeItems.length + ' dans ce filtre)</h4>' +
          '<div class="link-list">' +
          (treeItems.length ? treeItems.slice(0, 8).map(it =>
            '<div class="link-row" data-st-tree-item="' + esc(it.id) + '"><div class="link-target"><span>' + esc(shortLabel(it.title, 44)) + '</span>' + stackIntegrationTag(it.integration_level, it.integration_level === "ADAPTER_AVAILABLE" ? "P1" : "Non acquis") + '</div></div>'
          ).join("") : '<span class="muted">Aucune connaissance disponible pour le filtre actuel.</span>') +
          '</div></div>' +

          // Honest Integration & Patrimony Gaps
          '<div class="inspector-card"><h4>Lacunes d\'intégration &amp; Ponts vérifiés (' + (t.uwg_verified_bridges || []).length + ')</h4>' +
          ((t.integration_gaps || []).length ? (t.integration_gaps || []).map(g =>
            '<div class="link-row stack-not-acquired-card" style="cursor:default;margin-bottom:5px;"><b>' + esc(g.gap_code) + '</b><div class="muted">' + esc(g.label_fr) + '</div></div>'
          ).join("") : '<div class="muted" style="font-size:0.76rem;margin-bottom:6px;">Ancrage canonique et adaptateurs P1 vérifiés (Brody MEGA11 en attente).</div>') +
          ((t.uwg_verified_bridges || []).length ? '<div class="preset-row" style="margin-top:6px;">' + (t.uwg_verified_bridges || []).slice(0, 6).map(b =>
            '<button class="starter-chip" data-st-tree-sub="' + esc(b.other_tree_tax_id) + '">⇄ ' + esc(b.other_tree_tax_id + " (" + b.bridge_type + ")") + '</button>'
          ).join("") + '</div>' : '') +
          '</div>';

        document.getElementById("btnStackSeeGlobalTax").addEventListener("click", () => {
          expandAncestors(stackState.selected_id);
          go({ space: "universe", tax_id: stackState.selected_id, opened_obj_id: null, selected_id: stackState.selected_id, selected_kind: "taxonomy", search_q: "", page: 1 });
        });
        box.querySelectorAll("[data-st-tree-organ]").forEach(el => {
          el.addEventListener("click", () => {
            const oid = el.getAttribute("data-st-tree-organ");
            navigateStack({ organ: oid, tax_id: "", focused_item_id: null, selected_id: oid, selected_kind: "organ" });
          });
        });
        box.querySelectorAll("[data-st-tree-sub]").forEach(el => {
          el.addEventListener("click", () => {
            const tid = el.getAttribute("data-st-tree-sub");
            stackState.expanded_trees.add(tid.split(".")[0]);
            navigateStack({ tax_id: tid, focused_item_id: null, selected_id: tid, selected_kind: "tax" });
          });
        });
        box.querySelectorAll("[data-st-tree-item]").forEach(el => {
          el.addEventListener("click", () => {
            const iid = el.getAttribute("data-st-tree-item");
            navigateStack({ focused_item_id: iid, selected_id: iid, selected_kind: "item" });
          });
        });
        return;
      }
    }

    // 3. Selected a Stack knowledge item / gap / excluded object (Bidirectional Connaissance -> Arbre -> Organe)
    // Also allow inspecting any attested V1.27 Brody MEGA11 turn even when dropdown is filtered to ADAPTER_AVAILABLE!
    let selItem = items.find(x => x.id === stackState.selected_id);
    if (!selItem && stackState.selected_id && String(stackState.selected_id).startsWith("brody_mega11_turn::")) {
      const cid = String(stackState.selected_id).slice("brody_mega11_turn::".length);
      const allLiveTurns = ((data.exploitation_v128 && data.exploitation_v128.live_turns) || []).concat((data.bridge_v127 && data.bridge_v127.live_turns) || []);
      const foundTurn = allLiveTurns.find(t => t.case_id === cid);
      if (foundTurn) {
        selItem = { id: stackState.selected_id, title: foundTurn.question, integration_level: "USED_IN_REASONING", v127_turn_evidence: foundTurn };
      }
    }
    if (!selItem) selItem = items[0];
    if (!selItem) {
      const isBrodyZero = stackState.integration === "USED_IN_REASONING" || stackState.organ === "BRODY_MEGA11";
      box.innerHTML =
        '<div class="inspector-card">' +
        '<div class="pill-row"><span class="tag t-mem">Statut honnête · 0 élément</span></div>' +
        '<h3>' + (isBrodyZero ? "Aucun élément mobilisé dans le raisonnement Brody à ce stade" : "Aucun élément dans ce filtre") + '</h3>' +
        '<p class="muted">' + (isBrodyZero
          ? "Le moteur conversationnel Brody MEGA11 n'est pas encore raccordé (USED_IN_REASONING = 0). Aucune promotion artificielle n'est affichée. Les 29 éléments de référence disponibles via les adaptateurs P1 et les 34 arbres natifs à gauche restent navigables."
          : "Aucun élément ne correspond à la combinaison Organe / Arbre / Intégration actuelle. Les 34 arbres natifs à gauche restent entièrement navigables.") + '</p>' +
        '<button class="btn-green" id="btnStackResetToP1" style="width:100%;margin-top:6px;">Afficher les éléments disponibles via adaptateur P1</button>' +
        '</div>';
      document.getElementById("btnStackResetToP1").addEventListener("click", () => {
        navigateStack({ organ: "ALL", integration: "ADAPTER_AVAILABLE", tax_id: "", focused_item_id: null, selected_id: null, selected_kind: null });
      });
      return;
    }

    // 3b. Dedicated rich inspector when an attested V1.27 Brody MEGA11 turn item is selected
    if (selItem.v127_turn_evidence) {
      const tv = selItem.v127_turn_evidence;
      const pt = tv.path_traversed || {};
      const orgs = tv.organ_4stage_receipts || {};
      const offS = tv.without_uwg || {};
      const onS = tv.with_uwg || {};
      const organRows = Object.keys(orgs).map(ok => {
        const r = orgs[ok] || {};
        const b = (v, lbl) => '<span class="tag ' + (v ? "t-est" : "t-cand") + '" style="font-size:0.65rem;">' + (v ? "✓ " : "○ ") + lbl + '</span>';
        return '<div class="link-row" style="cursor:default;margin-bottom:5px;">' +
          '<div class="link-target"><b>⚙ ' + esc(ok) + '</b><span class="meta-pill">' + esc(r.status || "") + '</span></div>' +
          '<div class="pill-wrap" style="margin-top:4px;">' + b(r.stage_1_reception, "Récep.") + b(r.stage_2_selection, "Sélec.") + b(r.stage_3_utilization, "Util.") + b(r.stage_4_observable_consequence, "Effet") + '</div>' +
          (r.detail_fr ? '<div class="muted" style="font-size:0.7rem;margin-top:3px;">' + esc(r.detail_fr) + '</div>' : '') +
        '</div>';
      }).join("");
      box.innerHTML =
        '<div class="inspector-card" style="border-color:rgba(167,139,250,0.45);">' +
          '<div class="pill-row"><span class="tag t-mem">USED_IN_REASONING ATTESTÉ · BRODY MEGA11</span><span class="meta-pill">' + esc(tv.case_id) + '</span></div>' +
          '<h3>' + esc(tv.question || selItem.title) + '</h3>' +
          '<div class="pill-wrap" style="margin:6px 0;">' +
            '<span class="tag t-cand">SANS UWG : ' + esc(offS.status || "?") + '</span>' +
            '<span class="tag t-est">AVEC UWG : ' + esc(onS.status || "?") + '</span>' +
            '<span class="tag t-proof">Réciproques : ' + (onS.reciprocal_candidate_count || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.75rem;margin-top:6px;"><b>Effet observable dans Brody :</b> ' + esc((orgs.BRODY_MEGA11 && orgs.BRODY_MEGA11.observable_effects || []).join(" · ")) + '</div>' +
          '<div class="math-panel" style="margin-top:6px;font-size:0.74rem;">' + esc((onS.answer_text || "").slice(0, 320)) + '</div>' +
        '</div>' +
        (tv.active_transformation ? (
          '<div class="inspector-card" style="border-color:rgba(52,211,153,0.45);"><h4>Transformation paramétrique active V1.28 · ' + esc(tv.active_transformation.family) + '</h4>' +
            '<div class="pill-wrap" style="margin-bottom:6px;"><span class="tag ' + (tv.active_transformation.is_valid ? "t-est" : "t-gap") + '">' + esc(tv.active_transformation.validity_status) + '</span>' +
            '<span class="meta-pill">' + esc(tv.active_transformation.source_domain + " → " + tv.active_transformation.target_domain) + '</span></div>' +
            '<div class="muted" style="font-size:0.72rem;"><b>Entrées substituées :</b> <code>' + esc(JSON.stringify(tv.active_transformation.substituted_source_params || {})) + '</code></div>' +
            '<div class="muted" style="font-size:0.72rem;margin-top:3px;"><b>Cible transformée :</b> <code>' + esc(JSON.stringify(tv.active_transformation.transformed_target_params || {})) + '</code></div>' +
            '<div class="math-panel" style="margin-top:5px;font-size:0.72rem;"><b>Calcul :</b> ' + esc(JSON.stringify(tv.active_transformation.computed_results || {})) + '</div>' +
            ((tv.active_transformation.validity_violations || []).length ? '<div class="muted" style="font-size:0.71rem;color:#fca5a5;margin-top:4px;"><b>Limites / violations :</b> ' + esc(tv.active_transformation.validity_violations.join(" ; ")) + '</div>' : '') +
            (tv.experience_feedback_candidate ? '<div class="muted" style="font-size:0.69rem;color:#38bdf8;margin-top:4px;">Retour d\'expérience dérivé : <code>' + esc(tv.experience_feedback_candidate.candidate_id) + '</code> (' + esc(tv.experience_feedback_candidate.qualification_status) + ', 0 mutation canonique)</div>' : '') +
          '</div>'
        ) : '') +
        '<div class="inspector-card"><h4>Chemin réellement emprunté &amp; qualification</h4>' +
          '<div class="muted" style="font-size:0.74rem;">Intention : <code>' + esc(pt.intention || "—") + '</code> · Arbres Brody : <code>' + esc((pt.brody_dominant_trees || []).join(", ") || "—") + '</code></div>' +
          '<div class="muted" style="font-size:0.74rem;margin-top:4px;">Relations retenues (Preuves + Structurelles) : <b>' + (pt.retained_relations_count || 0) + '</b> · Rejetées/déclassées (Doc. + Prox.) : <b>' + (pt.rejected_or_downgraded_count || 0) + '</b></div>' +
          ((pt.controlled_paths || []).map(cp => '<div class="link-row" style="cursor:default;margin-top:5px;"><b>⇄ ' + esc(cp.path_title_fr) + '</b><div class="muted" style="font-size:0.7rem;">Arbres : ' + esc((cp.trees_crossed || []).join(" → ")) + '</div></div>').join("")) +
          ((pt.rejected_or_downgraded_sample || []).slice(0, 3).map(rj => '<div class="muted" style="font-size:0.69rem;margin-top:3px;color:#fbbf24;">✕ Rejeté/déclassé (' + esc(rj.epistemic_stratum || "") + ') : ' + esc(rj.reason_fr || rj.decision || "") + '</div>').join("")) +
        '</div>' +
        '<div class="inspector-card"><h4>Reçus dynamiques 4 étapes par organe</h4>' + organRows + '</div>';
      return;
    }

    const isNotInteg = selItem.integration_level === "NOT_INTEGRATED";
    const localRels = rels.filter(r => r.source === selItem.id || r.target === selItem.id);
    const rootTreeTid = selItem.root_tree_tax_id || String(selItem.tax_id || "").split(".")[0];
    const rootTreeMeta = getNative34Trees(data).find(t => t.tax_id === rootTreeTid);

    // Enrich with full read-only detail from canonical DB without leaving Stack Obsidia
    let fullDet = null;
    if (selItem.can_view_in_global_universe) {
      try {
        const d = await apiObject(selItem.id, false);
        if (d && d.status === "OK") fullDet = d;
      } catch (_) {}
    }

    const mrep = fullDet && (fullDet.mathematical_representation || fullDet.math_representation);
    const formulaTxt = selItem.formula || (mrep && mrep.formula) || "";
    const conds = (selItem.conditions && selItem.conditions.length ? selItem.conditions : (mrep && mrep.conditions_and_limits) || []);

    box.innerHTML =
      '<div class="inspector-card ' + (isNotInteg ? "stack-not-acquired-card" : "") + '">' +
      '<div class="pill-row">' + stackIntegrationTag(selItem.integration_level, selItem.integration_label_fr) +
        '<span class="meta-pill">' + esc(selItem.nature_fr) + '</span></div>' +
      '<h3>' + esc(selItem.title) + '</h3>' +
      '<p class="muted" style="margin:4px 0 8px;">' + esc((fullDet && fullDet.definition_or_summary) || selItem.summary || "Fiche du périmètre Stack Obsidia.") + '</p>' +
      '<div class="link-row" style="cursor:default;margin-bottom:8px;"><b>Statut réel dans la Stack Obsidia</b><div class="muted">' + esc(selItem.status_note_fr) + '</div></div>' +
      '<div class="action-row">' +
        '<button class="btn-green" id="btnStackFocusItem">Centrer le graphe ici ◎</button>' +
      '</div>' +
      (selItem.can_view_in_global_universe
        ? '<button class="btn-global-jump" id="btnStackSeeGlobalObj">🌐 Voir dans l\'univers global</button>'
        : '<div class="muted" style="font-size:0.74rem;margin-top:8px;">Lacune absente de l\'univers canonique (non acquise).</div>') +
      '</div>' +

      (formulaTxt ? '<div class="inspector-card"><h4>Représentation mathématique</h4><div class="math-panel">' + esc(formulaTxt) + '</div></div>' : '') +

      (conds.length ? '<div class="inspector-card"><h4>Conditions de validité</h4><ul style="margin:0;padding-left:18px;font-size:0.78rem;color:#d6e3ff;">' +
        conds.map(c => '<li>' + esc(c) + '</li>').join("") + '</ul></div>' : '') +

      '<div class="inspector-card"><h4>Ancrage Natif : Connaissance → Arbre → Organe</h4>' +
      (rootTreeMeta
        ? '<div class="muted" style="font-size:0.74rem;margin-bottom:6px;">Arbre natif (<code>arbres_34</code>) : <button class="starter-chip" data-st-insp-tax="' + esc(rootTreeMeta.tax_id) + '">🌳 ' + esc(rootTreeMeta.canon_id + " · " + rootTreeMeta.name_fr) + '</button></div>'
        : '') +
      '<div class="muted" style="font-size:0.74rem;margin-bottom:8px;">Sous-domaine UWG : <button class="starter-chip" data-st-insp-tax="' + esc(selItem.tax_id) + '">📁 ' + esc(selItem.tax_id + " · " + selItem.tax_name_fr) + '</button></div>' +
      '<div class="pill-wrap">' +
        (selItem.organs || []).map(o => '<span class="mini-pill" data-st-insp-organ="' + esc(o) + '">⚙ ' + esc(o) + '</span>').join("") +
      '</div></div>' +

      '<div class="inspector-card"><h4>Relations dans Stack Obsidia (' + localRels.length + ')</h4><div class="link-list">' +
        (localRels.length ? localRels.map(r => {
          const otherId = r.source === selItem.id ? r.target : r.source;
          const other = items.find(x => x.id === otherId);
          return '<div class="link-row" data-st-insp-item="' + esc(otherId) + '"><div class="link-why">' + esc(r.predicate) + '</div><div class="link-target"><span>' + (r.source === selItem.id ? "→ " : "← ") + esc(other ? other.title : otherId) + '</span></div></div>';
        }).join("") : '<span class="muted">Aucune autre relation dans le filtre Stack actuel.</span>') +
      '</div></div>';

    document.getElementById("btnStackFocusItem").addEventListener("click", () => {
      navigateStack({ focused_item_id: selItem.id, selected_id: selItem.id, selected_kind: "item" });
    });
    const globalBtn = document.getElementById("btnStackSeeGlobalObj");
    if (globalBtn) {
      globalBtn.addEventListener("click", () => {
        if (selItem.tax_id) expandAncestors(selItem.tax_id);
        go({ space: "universe", tax_id: selItem.tax_id || null, opened_obj_id: selItem.id, selected_id: selItem.id, selected_kind: "object", search_q: "" });
      });
    }
    box.querySelectorAll("[data-st-insp-organ]").forEach(el => {
      el.addEventListener("click", () => navigateStack({ organ: el.getAttribute("data-st-insp-organ"), tax_id: "", selected_id: el.getAttribute("data-st-insp-organ"), selected_kind: "organ", focused_item_id: null }));
    });
    box.querySelectorAll("[data-st-insp-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-st-insp-tax");
        stackState.expanded_trees.add(tid.split(".")[0]);
        navigateStack({ tax_id: tid, selected_id: tid, selected_kind: "tax", focused_item_id: null });
      });
    });
    box.querySelectorAll("[data-st-insp-item]").forEach(el => {
      el.addEventListener("click", () => navigateStack({ focused_item_id: el.getAttribute("data-st-insp-item"), selected_id: el.getAttribute("data-st-insp-item"), selected_kind: "item" }));
    });
  }

  async function renderStackWorkspace(bypassCache) {
    const out = document.getElementById("stackResults");
    document.getElementById("stackOrganFilter").value = stackState.organ;
    document.getElementById("stackIntegFilter").value = stackState.integration;

    let data;
    try {
      data = await apiStackScope({
        organ: stackState.organ,
        integration: stackState.integration,
        tax_id: stackState.tax_id,
        question: stackState.question
      }, bypassCache);
    } catch (err) {
      const msg = String(err && err.message ? err.message : err);
      out.innerHTML =
        '<div class="inspector-card stack-not-acquired-card">' +
        '<h3>Impossible de joindre /v1/obsidia/v122/stack-scope</h3>' +
        '<p class="muted">Détail : <code>' + esc(msg) + '</code></p>' +
        '<p class="muted">Un ancien serveur UWG est peut-être lancé sur le port 8765. Relancez via <code>.\\scripts\\launch_uwg_explorer_v122.ps1</code> ou cliquez sur Réessayer.</p>' +
        '<button class="btn-green" id="btnStackRetryLoad">Réessayer</button></div>';
      document.getElementById("stackInspector").innerHTML =
        '<div class="inspector-card stack-not-acquired-card"><h3>Diagnostic Stack Obsidia</h3><p class="muted">' + esc(msg) + '</p></div>';
      const rb = document.getElementById("btnStackRetryLoad");
      if (rb) rb.addEventListener("click", () => renderStackWorkspace(true));
      return;
    }
    if (!data || data.status !== "OK") {
      out.innerHTML = '<div class="inspector-card stack-not-acquired-card"><h3>Réponse inattendue de la Stack Obsidia</h3><p class="muted">' + esc(JSON.stringify(data || {})) + '</p></div>';
      return;
    }
    stackState.scopeData = data;

    const c = data.counts || {};
    const sp = (data.spreading_v125 && data.spreading_v125.before_after) || {};
    const sp26 = data.spreading_v126 || {};
    const rp26 = sp26.relations_and_paths_evolution || {};
    const iso26 = sp26.isolated_nodes_evolution || {};
    const totRels = rp26.combined_typed_relations_total || sp.typed_relations_total || 0;
    const totPaths = rp26.combined_exploitable_paths || sp.controlled_multihop_paths || 0;
    const br27 = data.bridge_v127 || {};
    const strata27 = (br27.epistemic_strata_audit && br27.epistemic_strata_audit.strata_counts) || {};
    const brodyUsedCnt = c.used_in_reasoning || 0;
    document.getElementById("stackCountsBar").innerHTML =
      '<span class="tag t-know" title="34 arbres natifs arbres_34.canon.json connectés aux adaptateurs P1">34 Arbres : ' + (c.native_34_trees_connected_p1 || 0) + ' P1 / ' + (c.native_34_trees_with_integration_gap || 0) + ' lacune</span>' +
      '<span class="tag t-est">Adaptateur P1 : ' + (c.adapter_available || 0) + '</span>' +
      (totRels ? '<span class="tag t-law" title="225 412 relations qualifiées à la consommation en 4 strates (Preuves indépendantes: ' + fmtNum(strata27.INDEPENDENT_PROOF || 0) + ', Structurelles: ' + fmtNum(strata27.STRUCTURAL_RELATION || 0) + ', Proximités: ' + fmtNum(strata27.SEMANTIC_PROXIMITY || 0) + ', Documentaires: ' + fmtNum(strata27.DOCUMENTARY_REFERENCE || 0) + ') — pas 225 412 lois acquises">Strates : ' + fmtNum((strata27.INDEPENDENT_PROOF || 0) + (strata27.STRUCTURAL_RELATION || 0)) + ' struct./preuves</span>' : '') +
      (totPaths ? '<span class="tag t-proof" title="Chemins contrôlés ordres 1, 2 et 3 (Anti-Ouroboros)">Chemins : ' + totPaths + '</span>' : '') +
      (iso26.cumulative_reduction_pct ? '<span class="tag t-conf" title="Réduction cumulée des objets isolés (' + fmtNum(iso26.isolated_remaining_after_v126) + ' restants)">Isolés : -' + iso26.cumulative_reduction_pct + '%</span>' : '') +
      '<span class="tag t-mem" title="Promu UNIQUEMENT sur tour natif attesté Brody MEGA11 (zéro promotion P1 seule)">Raisonnement Brody : ' + brodyUsedCnt + '</span>' +
      '<span class="tag t-gap">Non intégrés : ' + (c.not_integrated || 0) + '</span>';

    renderStackPathBar();
    renderStackSidebar(data);
    renderStackGraph(data);
    await renderStackInspector(data);

    // Build center results: live real-time autonomous service monitor + live chain + pilot cards + filtered Stack items!
    let html = '<div id="v136LiveMonitorHost"><div class="inspector-card"><div class="muted">Chargement du suivi temps réel du service autonome Obsidia…</div></div></div>';
    const chain = data.active_chain;
    if (chain) {
      const v19 = chain.v119 || {};
      const ctx = chain.context_packet || {};
      const infl = chain.influence || {};
      const intent = (v19.pipeline && v19.pipeline["1_intention"]) || {};
      const taxScope = (v19.pipeline && v19.pipeline["3_taxonomy_scope"]) || {};
      const sep = infl.three_stage_separation || {};
      const ab = infl.consumer_influence_verification || {};
      const diff = ab.causal_ablation_diff || {};
      const locks = (infl.lock_diagnosis && infl.lock_diagnosis.locks) || [];
      const mathReps = (ctx.obsidia_contracts && ctx.obsidia_contracts.mathematical_representations) || [];

      html +=
        '<div class="honest-bar"><b>Distinction réelle :</b> ' +
        'Adaptateurs P1 (<code>CAP-ORCH-01</code>, <code>CAP-CTX-01</code>/B6, <code>CAP-COMP-01</code>) : ' +
        '<span class="tag ' + (ab.real_consumer_utilization_proven ? "t-est" : "t-cand") + '">' + (ab.real_consumer_utilization_proven ? "Influence causale PROUVÉE en direct" : "P1 non monté") + '</span> · ' +
        'Raisonnement Brody (<code>MEGA11</code>) : <span class="tag t-mem">' +
        (brodyUsedCnt > 0 ? ('Attesté sur ' + brodyUsedCnt + ' tour(s) natif(s) BRODY_X138') : 'Non raccordé (USED_IN_REASONING = 0)') +
        '</span></div>' +

        '<div class="sim-flow">' +
          '<div class="sim-stage done"><div class="sim-num">Étape 1 · Intention</div><div class="sim-head">' + esc(intent.intention || "GENERAL_INQUIRY") + '</div><div class="sim-body">' + esc(intent.description_fr || "") + '</div></div>' +
          '<div class="sim-stage done"><div class="sim-num">Étape 2 · Tree34 Stack</div><div class="sim-head">' + (taxScope.matched_disciplines || []).length + ' discipline(s)</div><div class="sim-body">' + ((taxScope.matched_disciplines || []).slice(0, 3).map(d => d.name_fr).join(" · ") || "Périmètre général") + '</div></div>' +
          '<div class="sim-stage done"><div class="sim-num">Étape 3 · Sélection V1.19</div><div class="sim-head">' + (sep["2_SELECTION_qualified_for_premise_count"] || 0) + ' adaptateur P1 / ' + (sep["1_CONSULTATION_retrieved_count"] || 0) + ' consultées</div><div class="sim-body">' + (sep["2_SELECTION_rejected_as_irrelevant_count"] || 0) + ' exclues (non acquises).</div></div>' +
          '<div class="sim-stage done"><div class="sim-num">Étape 4 · Ablation P1</div><div class="sim-head">Δ B6 : +' + (diff.packet_state_delta != null ? diff.packet_state_delta : 0) + ' états</div><div class="sim-body">Unités influentes P1 : <b>' + (sep["3_REAL_UTILIZATION_obsidia_influenced_units_count"] || 0) + '</b> · Verrou : <code>' + esc(infl.lock_diagnosis ? infl.lock_diagnosis.primary_lock_owner : "NONE") + '</code></div></div>' +
        '</div>' +

        '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step"><div class="chain-kicker">Branches Tree34 mobilisées (cliquer filtre ici)</div>' +
        '<div class="preset-row" style="margin-top:0;">' + ((taxScope.matched_disciplines || []).map(d =>
          '<button class="starter-chip" data-st-local-tax="' + esc(d.tax_id) + '">📁 ' + esc(d.name_fr) + '</button>'
        ).join("") || '<span class="muted">Aucune discipline spécifique.</span>') + '</div>' +
        '<div class="chain-kicker" style="margin-top:6px;">Prémisses disponibles via adaptateur P1</div>' +
        ((v19.qualified_for_premise || []).map(u =>
          '<div class="link-row" data-st-local-item="' + esc(u.id) + '"><div class="link-target"><span>' + esc(u.reconstructed_title) + '</span><span class="tag t-est">Adaptateur P1</span></div>' +
          (u.formula ? '<div class="math-panel" style="margin-top:4px;padding:4px 7px;font-size:0.74rem;">' + esc(u.formula) + '</div>' : '') + '</div>'
        ).join("") || '<p class="muted">Aucune prémisse qualifiée (abstention honnête).</p>') + '</div>' +

        '<div class="chain-step"><div class="chain-kicker">Relations, Lacunes &amp; Éléments non intégrés</div>' +
        ((v19.pertinent_relations_and_chains || []).map(p => {
          if (p.steps) {
            return '<div class="link-row">' + p.steps.map(s => '<button class="starter-chip" data-st-local-item="' + esc(s.id) + '">' + esc(shortLabel(s.title, 30)) + '</button>').join(" → ") + '</div>';
          }
          return '<div class="link-row"><button class="starter-chip" data-st-local-item="' + esc(p.source_id) + '">' + esc(p.source_title) + '</button> → <button class="starter-chip" data-st-local-item="' + esc(p.target_id) + '">' + esc(p.target_title) + '</button></div>';
        }).join("") || '<span class="muted">Pas de chaîne directe.</span>') +
        (mathReps.length ? mathReps.map(m => '<div class="math-panel">' + esc(m.title + " → " + m.formula) + '</div>').join("") : '') +
        ((v19.missing_gaps || []).map(g => '<div class="link-row stack-not-acquired-card" data-st-local-item="gap::' + esc(g.concept_id) + '"><b>' + esc(g.concept_id) + '</b> <span class="tag t-gap">NON INTÉGRÉ · LACUNE</span><div class="muted">' + esc(g.gap_label_fr) + '</div></div>').join("") || '') +
        locks.map(l => '<div class="muted" style="font-size:0.77rem;">• <b>' + esc(l.lock_owner) + '</b> : ' + esc(l.detail_fr) + '</div>').join("") + '</div>' +
        '</div>';
    }

    // V1.36 Bounded Patrimony Backlog Feeding, 7-Slot Proposition Identity, Anti-Majority HOLD & Native SENS/GMS Lock Diagnostics
    const p36 = data.patrimony_pilot_v136 || {};
    if (p36.status === "OK") {
      const psum36 = p36.pilot_proof_summary || {};
      const ivf36 = p36.initial_vs_final_state || {};
      const init36 = ivf36.initial || {};
      const fin36 = ivf36.final || {};
      const pref36 = p36.pending_references_by_status || {};
      const tw36 = p36.three_way_brody_eval || {};
      const cyc36 = p36.pilot_cycles || [];
      const cases36 = p36.blind_cases || [];
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(56,189,248,0.78);">' +
          '<div class="chain-kicker">Pilote Patrimoine Autonome V1.36 · File 202 341 entrées &amp; Qualification Robuste (' + (p36.pilot_cycles_count || 0) + ' cycles bornés)</div>' +
          '<div class="link-row" style="cursor:default;"><b>Avancement Backlog &amp; Budget Pilote</b> <span class="tag t-est">Production illimitée : OFF</span> <span class="tag t-est">Réseau externe : ' + fmtNum(p36.external_network_attempts_total || 0) + ' appel</span>' +
            '<div class="muted">Examinées : <b>' + fmtNum(p36.backlog_examined_cumulative || 0) + '</b> / ' + fmtNum(p36.backlog_target_v134_documentary_entries || 202341) + ' · Réf. en attente : <b>' + fmtNum(pref36.PENDING_REFERENCE_UNRESOLVED || 0) + '</b> (résolues par preuve locale : ' + fmtNum(pref36.RESOLVED_BY_NEW_LOCAL_EVIDENCE || 0) + ') · Quarantaine invalides : ' + fmtNum(p36.quarantined_invalid_count || 0) + '</div></div>' +
          '<div class="link-row" style="cursor:default;"><b>État Initial → État Final &amp; Garde-Fous Épistémiques</b>' +
            '<div class="muted">Unités : <b>' + fmtNum(init36.units_total || 0) + ' → ' + fmtNum(fin36.units_total || 0) + '</b> · Branches dérivées : <b>' + fmtNum(init36.derived_branches || 0) + ' → ' + fmtNum(fin36.derived_branches || 0) + '</b> · Anti-majorité : ' + (psum36.anti_majority_truth_proven ? "PROUVÉ (HOLD)" : "actif") + ' · Copies rejetées : ' + (psum36.copy_and_scope_mismatch_rejected ? "PROUVÉ" : "actif") + ' · Réévaluation transitive A→B→C : ' + (psum36.transitive_reevaluation_proven ? "PROUVÉE" : "active") + '</div></div>' +
          (cyc36.length ? cyc36.map(cy =>
            '<div class="link-row" style="cursor:default;"><b>Cycle ' + cy.cycle_seq + ' (' + esc(cy.cycle_label) + ')</b>' +
              '<div class="muted">Examinées : ' + cy.examined_in_cycle + ' · Propositions segmentées : ' + cy.propositions_extracted + ' · Nouvelles unités : ' + cy.units_ingested_new + ' · Réf. en attente : ' + cy.pending_references_added + ' · SENS FR : ' + cy.native_sens_units_parsed + ' · GMS 21D : ' + cy.native_gms_vectors_computed + ' · Réseau ext. : ' + cy.external_network_attempts + '</div></div>'
          ).join("") : '') +
        '</div>' +
        '<div class="chain-step" style="border-color:rgba(244,114,182,0.68);">' +
          '<div class="chain-kicker">Séparation 3 Voies Brody V1.36 (Restitution · Abstention · Inférence) &amp; Verrous SENS/GMS</div>' +
          '<div class="link-row" style="cursor:default;"><b>Mesure 3 Voies Brody MEGA11</b>' +
            '<div class="muted">Restitution : <b>' + fmtNum(tw36.restitution_count || 0) + '</b> · Abstention honnête : <b>' + fmtNum(tw36.abstention_count || 0) + '</b> · Inférence véritable : <b>' + fmtNum(tw36.genuine_inference_count || 0) + '</b> · Cas réussis : <b>' + fmtNum(tw36.passed_count || 0) + '/' + fmtNum(tw36.total_count || cases36.length) + '</b></div></div>' +
          (cases36.length ? cases36.map(c => {
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            return '<div class="link-row" style="cursor:default;"><b>' + esc(c.case_id) + '</b> ' +
              '<span class="tag ' + (c.passed ? "t-est" : "t-gap") + '">' + esc(c.category || "CHECK") + '</span> ' +
              '<span class="tag t-mem">Brody: ' + esc(offSt) + ' → ' + esc(onSt) + '</span>' +
              '<div class="muted">' + esc(c.question) + '</div></div>';
          }).join("") : '') +
          '<div class="link-row" style="cursor:default;"><b>Contrats Natifs Brody/SENS/GMS (Verrous Qualifiés)</b>' +
            '<div class="muted">' + esc(JSON.stringify(p36.native_sens_gms_frame_stats || {})) + ' · Aucune simulation de compréhension · KX108=UNCHANGED · FREEZE=HOLD.</div></div>' +
        '</div></div>';
    }

    // V1.35 Standalone Local Autonomous Service (AGY-Independent, Safe Epistemic Learning & Disk-Space Guard)
    const svc35 = data.autonomous_service_v135 || {};
    if (svc35.status === "OK") {
      const psum35 = svc35.independence_proof_summary || {};
      const ax35 = svc35.four_axis_metrics || {};
      const strata35 = svc35.units_by_epistemic_stratum || {};
      const contra35 = svc35.contradictions_by_resolution || {};
      const br35 = svc35.derived_branches_by_type || {};
      const cases35 = svc35.blind_cases || [];
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(96,165,250,0.75);">' +
          '<div class="chain-kicker">Service Autonome Local V1.35 · Indépendant d\'AGY &amp; Apprentissage Épistémique Sûr (' + esc(svc35.runtime_state || "STOPPED") + ')</div>' +
          '<div class="link-row" style="cursor:default;"><b>Autonomie &amp; Garde Disque</b> <span class="tag t-est">IA externe = OFF · AGY = OFF</span>' +
            '<div class="muted">Disque libre : <code>' + esc(svc35.free_disk_gb != null ? svc35.free_disk_gb + " GB" : "?") + '</code> (seuil pause : ' + esc(svc35.min_free_disk_gb != null ? svc35.min_free_disk_gb + " GB" : "10 GB") + ') · Verrou mono-instance : ' + (psum35.single_instance_lock_proven ? "PROUVÉ" : "ACTIF") + ' · Reprise crash brutal : ' + (psum35.crash_recovery_zero_loss_zero_dup ? "0 perte / 0 doublon" : "prêt") + ' · Pause disque bas : ' + (psum35.low_disk_pause_proven ? "PROUVÉE" : "active") + '</div></div>' +
          '<div class="link-row" style="cursor:default;"><b>6 Strates Épistémiques &amp; Contradictions Automatiques</b>' +
            '<div class="muted">Causalité attestée (>=2 sources) : <b>' + fmtNum(strata35.ATTESTED_CAUSALITY || 0) + '</b> · Assertions : ' + fmtNum(strata35.ASSERTION || 0) + ' · Hypothèses : ' + fmtNum(strata35.HYPOTHESIS || 0) + ' · Corrélations : ' + fmtNum(strata35.CORRELATION || 0) + ' · HOLD indécidable : <b>' + fmtNum(contra35.HOLD_UNDECIDABLE_BOTH_PRESERVED || 0) + '</b> · Corrigées réversibles : <b>' + fmtNum(contra35.RESOLVED_CORROBORATED_MAJORITY || 0) + '</b> · Branches dérivées : ' + fmtNum((br35.DERIVED_SUBTREE_V135 || 0) + (br35.TRANSVERSAL_STRUCTURE_V135 || 0) + (br35.NEW_TREE_PROPOSAL_FOUNDER_REVIEW || 0)) + '</div></div>' +
          (cases35.length ? cases35.map(c => {
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            return '<div class="link-row" style="cursor:default;"><b>' + esc(c.case_id) + '</b> ' +
              '<span class="tag ' + (c.passed ? "t-est" : "t-gap") + '">' + (c.passed ? "PASS" : "CHECK") + '</span> ' +
              '<span class="tag t-mem">Brody: ' + esc(offSt) + ' → ' + esc(onSt) + '</span>' +
              '<div class="muted">' + esc(c.question) + '</div></div>';
          }).join("") : '') +
        '</div>' +
        '<div class="chain-step" style="border-color:rgba(168,85,247,0.65);">' +
          '<div class="chain-kicker">Mesure Séparée 4 Axes V1.35 (Recherche ≠ Compréhension)</div>' +
          '<div class="link-row" style="cursor:default;"><b>1. Acquisition autonome locale</b><div class="muted">Unités acquises : <b>' + fmtNum((ax35["1_acquisition"] && ax35["1_acquisition"].units_acquired) || 0) + '</b> · Termes lexique dynamique : ' + fmtNum(svc35.lexicon_terms_count || 0) + '</div></div>' +
          '<div class="link-row" style="cursor:default;"><b>2. Qualification épistémique</b><div class="muted">Corroborées >=2 sources : <b>' + fmtNum((ax35["2_qualification"] && ax35["2_qualification"].corroborated_independent_units) || 0) + '</b> · Rollback réversible prouvé : ' + (psum35.reversible_rollback_proven ? "OUI" : "NON") + '</div></div>' +
          '<div class="link-row" style="cursor:default;"><b>3. Consommation native Brody MEGA11</b><div class="muted">Tours attestés : <b>' + fmtNum((ax35["3_brody_consumption"] && ax35["3_brody_consumption"].brody_turns_attested) || 0) + '</b> / ' + fmtNum((ax35["3_brody_consumption"] && ax35["3_brody_consumption"].brody_turns_tested) || 0) + '</div></div>' +
          '<div class="link-row" style="cursor:default;"><b>4. Inférences véritables (distinctes d\'un hit)</b><div class="muted">Inférences vérifiées : <b>' + fmtNum((ax35["4_genuine_inference"] && ax35["4_genuine_inference"].genuine_inferences_verified) || 0) + '</b> · Zéro mutation canonique / Windows / KX108.</div></div>' +
        '</div></div>';
    }

    // V1.34 Autonomous Growth, Zero Hardcoded Clusters, Uncapped 208,346-Node + 434,209-Edge Crawl, Evolutive Taxonomy, Fractal Corridors & Live Structural Learning
    const aut34 = data.autonomous_growth_v134 || {};
    const cases34 = aut34.blind_qualification_cases || [];
    const bsum34 = aut34.blind_qualification_summary || {};
    if (cases34.length || aut34.status === "OK") {
      const f5 = aut34.five_stage_funnel || {};
      const tax34 = aut34.evolutive_taxonomy || {};
      const bt34 = tax34.by_branch_type || {};
      const fr34 = aut34.fractal_corridors || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(52,211,153,0.65);">' +
          '<div class="chain-kicker">Croissance autonome V1.34 · Zéro clusters fixes &amp; apprentissage structurel (' + (bsum34.blind_cases_passed || 0) + '/' + (bsum34.blind_cases_total || cases34.length) + ' PASS)</div>' +
          cases34.map(c => {
            const asum = c.autonomous_search_summary || {};
            const fs = (c.evaluation && c.evaluation.four_stage_measurement) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const topRel = (asum.top_hits && asum.top_hits[0] && asum.top_hits[0].match_epistemic_relation) || "ABSTAIN";
            const fstr = (fs.stage_1_reception ? "1" : "0") + "/" + (fs.stage_2_native_selection ? "1" : "0") + "/" + (fs.stage_3_native_execution ? "1" : "0") + "/" + (fs.stage_4_effective_response_influence ? "1" : "0");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(52,211,153,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span>' +
                '<span class="tag t-proof">' + esc(topRel) + ' · R/S/E/I ' + fstr + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">Hits : <b>' + (asum.hits_count || 0) + '</b> · Arbres : <code>' + esc((asum.trees_mobilized || []).slice(0, 4).join(",") || "—") + '</code>' + (asum.polysemy_detected ? ' · <b>Polysémie préservée (' + (asum.polysemy_interpretations_count || 0) + ')</b>' : '') + '</div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Parcours intégral 208 346 nœuds · Taxonomie évolutive &amp; corridors fractals V1.34</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Examinés : ' + fmtNum(f5["1_examined_canonical_nodes"] || 0) + ' nœuds · ' + fmtNum(f5["1b_examined_total_edges_canonical_plus_derived"] || 0) + ' liens</span>' +
            '<span class="tag t-law">Extraits : ' + fmtNum(f5["2_extracted_substantive_units"] || 0) + ' (' + fmtNum(f5["3_corroborated_units"] || 0) + ' corrob.)</span>' +
            '<span class="tag t-proof">Branches découvertes : ' + (tax34.discovered_branches_total || 0) + ' (dont ' + (bt34.NEW_TREE_CANDIDATE_FOUNDER_REVIEW || 0) + ' prop. arbre)</span>' +
            '<span class="tag t-conf">Corridors fractals : ' + (fr34.corridors_corroborated_total || 0) + ' (sym ' + (fr34.symmetric_reciprocal_corridors || 0) + ' / asym ' + (fr34.asymmetric_directed_corridors || 0) + ')</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Lexique autonome :</b> <b>' + fmtNum(aut34.corpus_owned_lexicon_terms_count || 0) + '</b> termes (zéro clusters fixes) · <b>Multi-arbres :</b> <b>' + fmtNum(aut34.multi_tree_attached_units || 0) + '</b> unités · <b>Non rattachés préservés :</b> <b>' + (f5["4b_unattached_preserved_never_discarded"] || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>Apprentissage structurel &amp; Anti-Ouroboros V1.34</b>' +
            '<div class="muted" style="font-size:0.7rem;">Apprentissage en direct vérifié : <code>' + String(Boolean(bsum34.live_structural_learning_verified)) + '</code> · Rejets Anti-Ouroboros : <b>' + (fr34.anti_ouroboros_single_source_or_self_rejected || 0) + '</b> · Paires multi-chemins : <b>' + (fr34.tree_pairs_with_multiple_simultaneous_paths || 0) + '</b> · 34 arbres canoniques intacts · FREEZE=HOLD.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.33 Cognitive Patrimony Spreading across ALL 34 Trees, 980 Noise Ventilation, Multi-Branch Implicit Isolation, Uncapped Chains, Targeted Invalidation & 7 FR/EN Cases
    const cog33 = data.cognitive_spreading_v133 || {};
    const cases33 = cog33.blind_qualification_cases || [];
    const bsum33 = cog33.blind_qualification_summary || {};
    if (cases33.length || cog33.status === "OK") {
      const ch33 = cog33.chains_v133_counts || {};
      const nv33 = cog33.noise_980_ventilation || {};
      const gs33 = cog33.generic_senses_stats || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(129,140,248,0.6);">' +
          '<div class="chain-kicker">Étendage cognitif V1.33 · FR/EN, paraphrases, négation &amp; mémoire (' + (bsum33.blind_cases_passed || 0) + '/' + (bsum33.blind_cases_total || cases33.length) + ' PASS)</div>' +
          cases33.map(c => {
            const eu = c.uwg_generic_execution || {};
            const ms = c.meaning_retrieval_summary || {};
            const fs = (c.evaluation && c.evaluation.four_stage_measurement) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const valStr = eu.final_value != null
              ? (String(eu.final_value) + " " + (eu.final_unit || "")).trim()
              : (ms.hits_count ? ("Sens (" + ms.hits_count + " hits · " + (ms.trees_mobilized || []).slice(0, 3).join(",") + ")") : "Abstention (0)");
            const fstr = (fs.stage_1_reception ? "1" : "0") + "/" + (fs.stage_2_native_selection ? "1" : "0") + "/" + (fs.stage_3_native_execution ? "1" : "0") + "/" + (fs.stage_4_effective_response_influence ? "1" : "0");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(129,140,248,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span>' +
                '<span class="tag t-proof">' + esc(c.cognitive_mode || "—") + ' · R/S/E/I ' + fstr + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">Lang : <code>' + esc(c.language || "—") + '</code> · Résultat : <code>' + esc(valStr) + '</code>' + (c.memory_continuity_used ? ' · <b>Mémoire multi-tour</b>' : '') + '</div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Couverture 34/34 arbres V1.33 · Bruit 980 ventilé, chaînes non plafonnées &amp; invalidation</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Arbres couverts : ' + (cog33.trees_covered_count || 0) + '/34 (' + fmtNum(cog33.patrimony_active_cognitive_units_v133 || 0) + ' unités)</span>' +
            '<span class="tag t-law">L4 V1.33 : +' + (cog33.l4_new_contracts_v133_count || 0) + ' (total ' + (cog33.total_operational_contracts_v129_to_v133 || 0) + ')</span>' +
            '<span class="tag t-proof">Chaînes E2E : ' + (ch33.chain_executed_end_to_end_total || 0) + '/' + (ch33.chain_composed_verified_total || 0) + ' (0 plafond · ' + (ch33.rejections_total || 0) + ' rejets)</span>' +
            '<span class="tag t-conf">Bornes unité retirées : ' + (gs33.v133_unit_inferred_bounds_stripped || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Bruit/OCR 980 ventilé :</b> Code <b>' + (nv33.GENUINE_CODE_OR_DOCTEST_NOISE || 0) + '</b> · OCR corrompu (non forcé) <b>' + (nv33.CORRUPTED_UNRECOVERABLE_OCR || 0) + '</b> · Concept récupéré <b>' + (nv33.RECOVERABLE_TEXT_OR_CONCEPT_FRAGMENT || 0) + '</b> · Éq. isolée multi-branches <b>' + (nv33.RECOVERABLE_EQUATION_OR_CONSTRAINT_CANDIDATE || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>Boucle continue &amp; Honnêteté patrimoniale</b>' +
            '<div class="muted" style="font-size:0.7rem;">File : <code>' + esc(cog33.queue_status || "—") + '</code> (couverture réelle <b>' + esc(String(cog33.patrimony_assimilation_coverage_pct || 0)) + '%</b> des 208 346 nœuds) · Invalidation ciblée : <code>' + String(Boolean(bsum33.targeted_invalidation_verified)) + '</code> · Non rattachés Tree34 : <b>' + (cog33.unattached_tree34_honest_count || 0) + '</b> · FREEZE=HOLD.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.32 Autonomous Cumulative Acquisition & Deep Semantic Propagation Panel (Resume Proof, Auto Senses, Non-Calculable Mobilizable Knowledge, Strict Anti-Ouroboros 3-State Chains, 6 Numeric+Non-Numeric Cases)
    const acq32 = data.autonomous_acquisition_v132 || {};
    const cases32 = acq32.blind_qualification_cases || [];
    const bsum32 = acq32.blind_qualification_summary || {};
    if (cases32.length || acq32.status === "OK") {
      const ch32 = acq32.chains_3state_counts || {};
      const orig32 = acq32.senses_by_origin_tier || {};
      const mat32 = acq32.clauses_by_maturity_level || {};
      const trees32 = Object.keys(acq32.ventilated_by_effective_tree34 || {});
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(45,212,191,0.55);">' +
          '<div class="chain-kicker">Acquisition autonome V1.32 · Numérique &amp; Non numérique (' + (bsum32.blind_cases_passed || 0) + '/' + (bsum32.blind_cases_total || cases32.length) + ' PASS · 4 étapes R/S/E/I)</div>' +
          cases32.map(c => {
            const eu = c.uwg_generic_execution || {};
            const fs = (c.evaluation && c.evaluation.four_stage_measurement) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const semHits = c.semantic_mobilized_hits || [];
            const valStr = eu.final_value != null
              ? (String(eu.final_value) + " " + (eu.final_unit || "")).trim()
              : (semHits.length ? ("Citation (" + semHits.length + " hit)") : (eu.status || "ABSTAIN"));
            const fstr = (fs.stage_1_reception ? "1" : "0") + "/" + (fs.stage_2_native_selection ? "1" : "0") + "/" + (fs.stage_3_native_execution ? "1" : "0") + "/" + (fs.stage_4_effective_response_influence ? "1" : "0");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(45,212,191,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span>' +
                '<span class="tag t-proof">R/S/E/I ' + fstr + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">Type : <code>' + esc(c.kind || "—") + '</code> · Résultat : <code>' + esc(valStr) + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Boucle cumulative V1.32 · Reprise atomique, Anti-Ouroboros &amp; Tree34 effectifs</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Sens auto : ' + (orig32.AUTO_EXTRACTED_FROM_SOURCE || 0) + ' (réf. hist. ' + (orig32.HISTORICAL_MANUAL_REFERENCE || 0) + ')</span>' +
            '<span class="tag t-law">L4 V1.32 : +' + (acq32.l4_new_contracts_v132_count || 0) + ' (total ' + (acq32.total_operational_contracts_v129_to_v132 || 0) + ')</span>' +
            '<span class="tag t-proof">Non calculables préservées : ' + (acq32.semantic_mobilizable_total || 0) + '</span>' +
            '<span class="tag t-conf">Chaînes E2E : ' + (ch32.chain_executed_end_to_end_total || 0) + ' · Cycles AO rejetés : ' + (ch32.anti_ouroboros_rejections_total || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Reprise atomique :</b> <code>' + esc(acq32.convergence_status || "—") + '</code> (' + (acq32.total_checkpoints_persisted || 0) + ' checkpoints SHA-256, <code>resume_verified=' + String(Boolean(bsum32.resume_without_data_loss_verified)) + '</code>) · <b>L2 retenues (cond. loi manquante) :</b> <b>' + (mat32.L2_DIMENSIONALLY_CONSISTENT_ONLY || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>Arbres Tree34 effectifs (' + trees32.length + ' arbres réels, zéro défaut T11/T12/T26)</b>' +
            '<div class="muted" style="font-size:0.7rem;"><code>' + esc(trees32.join(", ")) + '</code> · Chaînes candidates <b>' + (ch32.chain_candidates_total || 0) + '</b> → composées vérifiées <b>' + (ch32.chain_composed_verified_total || 0) + '</b> → exécutées E2E <b>' + (ch32.chain_executed_end_to_end_total || 0) + '</b> · FREEZE=HOLD.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.31 Semantic & Dimensional Lexicon Acquisition Panel (7-Cause Inventory, Multi-Sense Disambiguation, L1->L4, Signed Vars, Recused Analogies)
    const sem31 = data.semantic_acquisition_v131 || {};
    const pt31 = sem31.progression_totals || {};
    const cases31 = sem31.blind_qualification_cases || [];
    const bsum31 = sem31.blind_qualification_summary || {};
    if (cases31.length || sem31.status === "OK") {
      const lex31 = sem31.lexicon_v131_summary || {};
      const lvls31 = sem31.maturity_4_levels_totals || {};
      const inv31 = (sem31.v130_locked_inventory_7_causes && sem31.v130_locked_inventory_7_causes.by_root_cause) || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(244,114,182,0.5);">' +
          '<div class="chain-kicker">Acquisition sémantique V1.31 · Variables signées, désambiguïsation &amp; récusation (' + (bsum31.blind_cases_passed || 0) + '/' + (bsum31.blind_cases_total || cases31.length) + ' PASS)</div>' +
          cases31.map(c => {
            const eu = c.uwg_generic_execution || {};
            const nb = (c.execution_attribution && c.execution_attribution.native_brody_execution) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const valStr = eu.final_value != null ? (String(eu.final_value) + " " + (eu.final_unit || "")).trim() : (eu.status || "—");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(244,114,182,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">UWG V1.31 : <code>' + esc(valStr) + '</code> · Statut : <code>' + esc(eu.status || "—") + '</code></div>' +
              '<div class="muted" style="font-size:0.69rem;">Brody auto-sél. : <b>' + ((nb.self_executed_methods || []).length) + '/' + ((nb.self_selected_methods || []).length) + '</b> · WP : <code>' + esc((c.organ_receipts && c.organ_receipts.WORLD_PHYSIQUE && c.organ_receipts.WORLD_PHYSIQUE.status) || "—") + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Lexique multi-sens V1.31 · Maturité L1→L4 &amp; Inventaire 7 causes</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Sens extraits : ' + (lex31.total_senses_after_pass_b || 0) + ' (' + (lex31.multi_sense_symbols_preserved_count || 0) + ' multi-sens)</span>' +
            '<span class="tag t-law">L4 opérationnels : +' + (pt31.l4_new_or_upgraded_operational_contracts_v131 || 0) + ' (total ' + (pt31.total_operational_contracts_combined || 0) + ')</span>' +
            '<span class="tag t-proof">L2 dim. seuls (non promus) : ' + (pt31.l2_dimensional_only_not_promoted || 0) + '</span>' +
            '<span class="tag t-conf">Chaînes : ' + (pt31.valid_composable_chains_total || 0) + ' · Récusées : ' + (pt31.recused_abusive_analogies_count || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Inventaire 2 029 verrouillées (7 causes) :</b> Expr <b>' + ((inv31.EXPRESSION && inv31.EXPRESSION.count) || 0) + '</b> · Cible <b>' + ((inv31.VARIABLE_CIBLE && inv31.VARIABLE_CIBLE.count) || 0) + '</b> · Unité <b>' + ((inv31.UNITE && inv31.UNITE.count) || 0) + '</b> · Ambigu <b>' + ((inv31.SYMBOLE_AMBIGU && inv31.SYMBOLE_AMBIGU.count) || 0) + '</b> · Incomp <b>' + ((inv31.INCOMPATIBILITE && inv31.INCOMPATIBILITE.count) || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>Garanties sémantiques V1.31 (zéro fusion globale, zéro &gt;0 artificiel)</b>' +
            '<div class="muted" style="font-size:0.7rem;">Symboles désambiguïsés : <code>' + esc((pt31.disambiguated_multi_sense_symbols || []).join(", ")) + '</code> · Contrats signés (<code>SIGNED_REAL</code>) : <b>' + (pt31.l4_contracts_with_signed_real_variables || 0) + '</b> · L1 restants : <b>' + fmtNum(lvls31.L1_RECONSTRUCTED_ONLY || 0) + '</b>.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.30 Continuous Automatic Law Acquisition & Compilation Panel (Zero Manual Catalog, Pass 1->2 Unlock, 6 Novel Blind Compositions)
    const acq30 = data.auto_acquisition_v130 || {};
    const pt30 = acq30.progression_totals || {};
    const cases30 = acq30.blind_qualification_cases || [];
    const bsum30 = acq30.blind_qualification_summary || {};
    if (cases30.length || acq30.status === "OK") {
      const p1m = acq30.pass_1_metrics || {};
      const p2m = acq30.pass_2_unlock_metrics || {};
      const gpu30 = acq30.gpu_v123_benchmark || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(250,204,21,0.5);">' +
          '<div class="chain-kicker">Acquisition automatique V1.30 · Compositions inédites sur lois auto-acquises (' + (bsum30.blind_cases_passed || 0) + '/' + (bsum30.blind_cases_total || cases30.length) + ' PASS · Zéro catalogue manuel)</div>' +
          cases30.map(c => {
            const eu = c.uwg_generic_execution || {};
            const nb = (c.execution_attribution && c.execution_attribution.native_brody_execution) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const valStr = eu.final_value != null ? (String(eu.final_value) + " " + (eu.final_unit || "")).trim() : (eu.status || "—");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(250,204,21,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span>' +
                '<span class="tag t-proof">' + (eu.hops_count || 1) + ' saut(s)</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">Résultat : <code>' + esc(valStr) + '</code> · Chaîne : <code>' + esc((eu.contracts_chain || []).join(" → ").slice(0, 95)) + '</code></div>' +
              '<div class="muted" style="font-size:0.69rem;">Auto-sél. Brody : <b>' + ((nb.self_executed_methods || []).length) + '/' + ((nb.self_selected_methods || []).length) + '</b> · WP : <code>' + esc((c.organ_receipts && c.organ_receipts.WORLD_PHYSIQUE && c.organ_receipts.WORLD_PHYSIQUE.status) || "—") + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Boucle continue V1.30 (Passe 1 → Passe 2 déblocage) · Déduplication SymPy &amp; Pint</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Auto-compilées V1.30 : +' + (pt30.auto_compiled_operational_new_contracts || 0) + ' (total ' + (pt30.total_operational_contracts_v129_plus_v130 || 0) + ')</span>' +
            '<span class="tag t-law">Chaînes Pint : ' + (pt30.composable_chains_before_v130 || 0) + ' → ' + (pt30.composable_chains_after_v130 || 0) + ' (+' + (pt30.new_composable_chains_unlocked_by_v130 || 0) + ')</span>' +
            '<span class="tag t-proof">Débloquées P2 : ' + (p2m.unlocked_to_operational || 0) + '</span>' +
            '<span class="tag t-conf">Clusters multi-prov. : ' + (pt30.dedup_multi_provenance_clusters || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Patrimoine parcouru :</b> <b>' + fmtNum(pt30.expressions_discovered || 0) + '</b> expressions → <b>' + fmtNum(pt30.clauses_reconstructed_total || 0) + '</b> clauses · Ambiguïtés OCR préservées <b>' + (pt30.clauses_ambiguous_candidates_preserved || 0) + '</b> · Rejets dim./garde-fou <b>' + (pt30.rejected_dimensional_or_gate || 0) + '</b> · Verrouillées <b>' + fmtNum(pt30.still_locked_total || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>GPU V1.23 &amp; Gouvernance V1.30</b>' +
            '<div class="muted" style="font-size:0.7rem;">ComputeBackend AUTO : <code>' + esc(gpu30.auto_selected_backend || "CPU") + '</code> (' + esc(String(gpu30.auto_elapsed_ms != null ? gpu30.auto_elapsed_ms : "—")) + ' ms vs CPU ' + esc(String(gpu30.cpu_elapsed_ms != null ? gpu30.cpu_elapsed_ms : "—")) + ' ms) · Passe 1 : <b>' + (p1m.auto_compiled_operational_pass1 || 0) + '</b> → Passe 2 : <b>+' + (p2m.new_distinct_contracts_unlocked || 0) + '</b> lois · FREEZE=HOLD.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.29 Generic Transformation Engine Panel (20 Compiled Contracts, 193/2928 Audit, 6 Cross-Tree Chains, Strict Execution Attribution)
    const gen29 = data.generic_v129 || {};
    const comp29 = gen29.compiler_summary || {};
    const cases29 = gen29.generalization_cases || [];
    const gsum29 = gen29.generalization_proof_summary || {};
    if (cases29.length || comp29.status === "OK") {
      const a193 = (comp29.audit_193_ready_relations && comp29.audit_193_ready_relations.breakdown) || {};
      const d2928 = comp29.deepened_2928_conditioned_relations || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(56,189,248,0.5);">' +
          '<div class="chain-kicker">Moteur générique V1.29 · Généralisation hors V1.28 (' + (gsum29.blind_cases_passed || 0) + '/' + (gsum29.blind_cases_total || cases29.length) + ' PASS · Séparation stricte Brody natif vs UWG)</div>' +
          cases29.map(c => {
            const eu = c.uwg_generic_execution || {};
            const nb = (c.execution_attribution && c.execution_attribution.native_brody_execution) || {};
            const offSt = (c.without_uwg && c.without_uwg.status) || "?";
            const onSt = (c.with_uwg && c.with_uwg.status) || "?";
            const isOk = c.evaluation && c.evaluation.passed;
            const valStr = eu.final_value != null ? (String(eu.final_value) + " " + (eu.final_unit || "")).trim() : (eu.status || "—");
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(56,189,248,0.35);cursor:default;">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(c.case_id) + '</b></span>' +
                '<span class="tag ' + (isOk ? "t-est" : "t-gap") + '">' + esc(offSt + " → " + onSt) + '</span>' +
                '<span class="tag t-law">' + esc(eu.validity_class || (eu.validity_classes_crossed || []).join("/") || "—") + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">UWG générique : <code>' + esc(valStr) + '</code> (sauts=' + (eu.hops_count || 1) + ', récip.=' + Boolean(eu.full_chain_reciprocity_verified) + ', dyn_stab=' + String(eu.dynamic_stability_established) + ')</div>' +
              '<div class="muted" style="font-size:0.69rem;">Brody natif : auto-sél. <b>' + ((nb.self_executed_methods || []).length) + '/' + ((nb.self_selected_methods || []).length) + '</b> · WP : <code>' + esc((c.organ_receipts && c.organ_receipts.WORLD_PHYSIQUE && c.organ_receipts.WORLD_PHYSIQUE.status) || "—") + '</code> · GMS : <code>' + esc((c.organ_receipts && c.organ_receipts.GMS_21D && c.organ_receipts.GMS_21D.status) || "—") + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Compilateur V1.29 (SymPy + Pint) · Audit 193 prêtes &amp; 2 928 conditionnées</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Contrats compilés : ' + (comp29.compiled_executable_contracts_count || 0) + ' (' + (comp29.compiled_domains_count || 0) + ' dom.)</span>' +
            '<span class="tag t-law">Chaînes Pint inter-arbres : ' + (comp29.composable_cross_tree_chains_count || 0) + '</span>' +
            '<span class="tag t-proof">193 prêtes → compilées : ' + (a193.COMPILED_EXECUTABLE || 0) + '</span>' +
            '<span class="tag t-conf">2 928 garde-fous actifs : ' + (d2928["STATUS::ACTIVE_GUARDRAIL_CONDITION"] || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Verrous honnêtes (193 prêtes) :</b> Unités/cible manquantes <b>' + (a193.LOCKED_NEEDS_UNITS_AND_TARGET_BINDING || 0) + '</b> · OCR/LaTeX non parseables <b>' + (a193.LOCKED_UNPARSEABLE_EXPRESSION || 0) + '</b> · Modèles composites <b>' + (a193.LOCKED_COMPOSITE_OR_QUALITATIVE_MODEL || 0) + '</b>.</div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>Attribution d\'exécution séparée &amp; validité scientifique</b>' +
            '<div class="muted" style="font-size:0.7rem;"><code>NATIVE_BRODY_EXECUTION</code> : <b>' + (gsum29.native_brody_execution_cases || 0) + '/' + (gsum29.blind_cases_total || 0) + '</b> (auto-sél. exéc. <b>' + (gsum29.brody_self_selection_executed_cases || 0) + '</b>) · <code>UWG_GENERIC_ENGINE_EXECUTION</code> : <b>' + (gsum29.uwg_generic_engine_execution_cases || 0) + '/' + (gsum29.blind_cases_total || 0) + '</b> · Zéro défaut silencieux : <b>' + (gsum29.zero_silent_defaults_enforced ? "OUI" : "NON") + '</b>.</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.28 Active Cognitive Exploitation Panel (Parametric Cross-Domain Transformations, Deepening & T28 Separated Audit)
    const exp28 = data.exploitation_v128 || {};
    const expTurns28 = exp28.live_turns || [];
    const deep28 = exp28.semantic_deepening || {};
    if (expTurns28.length || deep28.status === "OK") {
      const sd28 = deep28.structural_relations_deepening || {};
      const sp28 = deep28.semantic_proximities_qualification || {};
      const dr28 = deep28.documentary_references_inspection || {};
      const t28 = deep28.t28_native_audit || {};
      const sum28 = exp28.live_summary || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(52,211,153,0.45);">' +
          '<div class="chain-kicker">Exploitation cognitive active V1.28 · Transformations paramétriques (' + (sum28.passed_cases || 0) + '/' + (sum28.total_cases || expTurns28.length) + ' PASS · 8 organes réels)</div>' +
          expTurns28.map(t => {
            const tx = t.active_transformation || {};
            const org = t.organ_4stage_receipts || {};
            const offSt = (t.without_uwg && t.without_uwg.status) || "?";
            const onSt = (t.with_uwg && t.with_uwg.status) || "?";
            return '<div class="link-row" style="margin-bottom:5px;border-color:rgba(52,211,153,0.35);" data-st-local-item="brody_mega11_turn::' + esc(t.case_id) + '">' +
              '<div class="link-target" style="flex-wrap:wrap;gap:4px;"><span><b>' + esc(tx.family || t.case_id) + '</b></span>' +
                '<span class="tag ' + (tx.is_valid ? "t-est" : "t-mem") + '">' + esc(offSt + " → " + onSt) + '</span></div>' +
              '<div class="muted" style="font-size:0.7rem;">Params : <code>' + esc(JSON.stringify(tx.substituted_source_params || {})) + '</code> → <code>' + esc(JSON.stringify(tx.computed_results || {}).slice(0, 110)) + '</code></div>' +
              '<div class="muted" style="font-size:0.69rem;">World Physique : <code>' + esc((org.WORLD_PHYSIQUE && org.WORLD_PHYSIQUE.status) || "—") + '</code> · Traducteur : <code>' + esc((org.NATIVE_TRANSLATOR && org.NATIVE_TRANSLATOR.status) || "—") + '</code> · GMS : <code>' + esc((org.GMS_21D && org.GMS_21D.status) || "—") + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Approfondissement V1.28 &amp; Audit natif T28 (gouvernance ≠ morale)</div>' +
          '<div class="pill-wrap" style="margin-bottom:6px;">' +
            '<span class="tag t-est">Prêtes transf. : ' + fmtNum(sd28.EXECUTABLE_TRANSFORMATION_READY || 0) + '</span>' +
            '<span class="tag t-law">Extraites réf.doc : ' + fmtNum(dr28.SUBSTANTIVE_KNOWLEDGE_EXTRACTED || 0) + '</span>' +
            '<span class="tag t-proof">Analogies cand. : ' + fmtNum(sp28.CANDIDATE_ANALOGY || 0) + '</span>' +
            '<span class="tag t-conf">Retours exp. : ' + fmtNum(deep28.experience_feedback_candidates_count || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.71rem;margin-bottom:5px;"><b>Séparation 3 voies :</b> Preuves indép. <b>' + fmtNum(dr28.INDEPENDENT_PROOF_SEPARATED || 0) + '</b> · Réf. de preuve seules <b>' + fmtNum(dr28.PROOF_REFERENCE_ONLY || 0) + '</b> · Proximités consult. <b>' + fmtNum(sp28.PROXIMITY_ADVISORY_ONLY || 0) + '</b></div>' +
          '<div class="link-row" style="cursor:default;margin-bottom:4px;"><b>T28 (Arbre de la Valeur) — Séparation stricte</b>' +
            '<div class="muted" style="font-size:0.7rem;">Gouvernance/contraintes/invariants : <b>' + (t28.T28_GOVERNANCE_CONSTRAINTS_INVARIANTS || 0) + '</b> (non morale) · Réf. éthiques : <b>' + (t28.T28_ETHICS_DOCUMENTARY_REFS || 0) + '</b> · Axiologie normative primaire : <b>' + (t28.T28_NORMATIVE_AXIOLOGY_PRIMARY_THEORY || 0) + '</b> (<code>' + esc(t28.axiology_normative_status || "GAP") + '</code>)</div>' +
          '</div>' +
        '</div>' +
      '</div>';
    }

    // V1.27 Real Brody MEGA11 Cognitive Bridge Panel (Path traversed, organs solicited, retained vs rejected, real A/B effect)
    const liveTurns27 = (br27.live_turns || []);
    if (liveTurns27.length || strata27.STRUCTURAL_RELATION) {
      const bmInfo = (br27.runtime_discovery && br27.runtime_discovery.brody_mega11) || {};
      const sum27 = br27.live_campaign_summary || {};
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step" style="border-color:rgba(167,139,250,0.4);">' +
          '<div class="chain-kicker">Pont cognitif natif V1.27 · Brody MEGA11 (' + esc(bmInfo.workspace_name || "BRODY_X138") + ' @ ' + esc(bmInfo.git_head || "—") + ' · ' + (sum27.passed_cases || 0) + '/' + (sum27.total_cases || liveTurns27.length) + ' PASS)</div>' +
          liveTurns27.map(t => {
            const offSt = (t.without_uwg && t.without_uwg.status) || "?";
            const onSt = (t.with_uwg && t.with_uwg.status) || "?";
            const gmsSt = (t.organ_4stage_receipts && t.organ_4stage_receipts.GMS_21D && t.organ_4stage_receipts.GMS_21D.status) || "";
            const pt = t.path_traversed || {};
            const isUsed = t.used_in_reasoning_attested === true;
            const itemAttr = isUsed ? (' data-st-local-item="brody_mega11_turn::' + esc(t.case_id) + '"') : '';
            return '<div class="link-row" style="margin-bottom:5px;' + (isUsed ? 'border-color:rgba(167,139,250,0.4);' : 'cursor:default;') + '"' + itemAttr + '>' +
              '<div class="link-target"><span><b>' + esc(t.case_id) + '</b></span>' +
                '<span class="tag ' + (isUsed ? "t-mem" : "t-cand") + '">' + esc(offSt + " → " + onSt) + (isUsed ? " · USED" : " · HONEST") + '</span></div>' +
              '<div class="muted" style="font-size:0.71rem;">Chemin : ' + esc(pt.intention || "—") + ' · Retenues : <b>' + (pt.retained_relations_count || 0) + '</b> / Rejetées : <b>' + (pt.rejected_or_downgraded_count || 0) + '</b> · Récip. : ' + ((t.with_uwg && t.with_uwg.reciprocal_candidate_count) || 0) + ' · GMS : <code>' + esc(gmsSt) + '</code></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="chain-step">' +
          '<div class="chain-kicker">Qualification V1.27 en 4 strates (' + fmtNum((br27.epistemic_strata_audit && br27.epistemic_strata_audit.total_exploitable_relations_audited) || 0) + ' relations ≠ lois acquises)</div>' +
          '<div class="pill-wrap" style="margin-bottom:8px;">' +
            '<span class="tag t-est">Preuves indép. : ' + fmtNum(strata27.INDEPENDENT_PROOF || 0) + '</span>' +
            '<span class="tag t-law">Structurelles : ' + fmtNum(strata27.STRUCTURAL_RELATION || 0) + '</span>' +
            '<span class="tag t-cand">Proximités (non causales) : ' + fmtNum(strata27.SEMANTIC_PROXIMITY || 0) + '</span>' +
            '<span class="tag t-know">Réf. doc. / traces : ' + fmtNum(strata27.DOCUMENTARY_REFERENCE || 0) + '</span>' +
          '</div>' +
          '<div class="muted" style="font-size:0.72rem;margin-bottom:6px;">' + esc((br27.epistemic_strata_audit && br27.epistemic_strata_audit.doctrine_note_fr) || "") + '</div>' +
          (sum27.organ_4stage_summary ? Object.keys(sum27.organ_4stage_summary).map(ok => {
            const os = sum27.organ_4stage_summary[ok];
            return '<div class="muted" style="font-size:0.71rem;margin-bottom:3px;">⚙ <b>' + esc(ok) + '</b> : Récep ' + os.stage_1_reception_count + '/' + os.turns_executed + ' · Sélec ' + os.stage_2_selection_count + ' · Util ' + os.stage_3_utilization_count + ' · Effet ' + os.stage_4_observable_consequence_count + '</div>';
          }).join("") : '') +
        '</div>' +
      '</div>';
    }

    // Autonomous filtered Stack Cards Grid
    const fItems = data.items || [];
    const spData = data.spreading_v125 || {};
    const sp26Data = data.spreading_v126 || {};
    const spPaths = (spData.controlled_paths || []).slice(0, 2).concat((sp26Data.higher_order_paths || []).slice(0, 3));
    const spRels = (sp26Data.relations_sample || []).slice(0, 3).concat((spData.typed_relations_sample || []).slice(0, 3));
    const totMatchRels = (sp26Data.relations_total_matching || 0) + (spData.typed_relations_total_matching || 0);
    if (spPaths.length || spRels.length) {
      html += '<div class="chain-grid" style="margin-bottom:14px;">' +
        '<div class="chain-step"><div class="chain-kicker">Chemins contrôlés ordres 1–3 V1.25/V1.26 (' + ((sp26Data.relations_and_paths_evolution && sp26Data.relations_and_paths_evolution.combined_exploitable_paths) || spPaths.length) + ' · Anti-Ouroboros)</div>' +
        (spPaths.map(p =>
          '<div class="link-row" style="cursor:default;margin-bottom:6px;">' +
            '<div class="link-target"><span>' + (p.is_flagship ? '★ ' : (p.path_order ? ('O' + p.path_order + ' · ') : '⇄ ')) + esc(shortLabel(p.path_title_fr, 66)) + '</span><span class="tag t-est">' + esc((p.trees_crossed || []).join(" → ")) + '</span></div>' +
            (p.reciprocity_view_fr ? '<div class="muted" style="font-size:0.71rem;color:#38bdf8;">' + esc(shortLabel(p.reciprocity_view_fr, 110)) + '</div>' : '') +
            ((p.conditions || p.passage_conditions || []).length ? '<div class="muted" style="font-size:0.71rem;">Conditions : ' + esc((p.conditions || p.passage_conditions).slice(0, 2).join(" ; ")) + '</div>' : '') +
            (p.limits && p.limits.length ? '<div class="muted" style="font-size:0.71rem;color:#fbbf24;">Limites : ' + esc(p.limits[0]) + '</div>' : '') +
            (p.contradictions && p.contradictions.length ? '<div class="muted" style="font-size:0.71rem;color:#fca5a5;">Tension : ' + esc(p.contradictions[0]) + '</div>' : '') +
          '</div>'
        ).join("") || '<span class="muted">Aucun chemin pour ce filtre.</span>') +
        '</div>' +
        '<div class="chain-step"><div class="chain-kicker">Relations typées &amp; multi-angles V1.26 (' + fmtNum(totMatchRels || spRels.length) + ' · preuves &amp; statuts)</div>' +
        (spRels.map(r =>
          '<div class="link-row" style="cursor:default;margin-bottom:5px;">' +
            '<div class="link-target"><span><b>' + esc(r.relation_type) + '</b>' + (r.angle ? (' · ' + esc(r.angle)) : '') + ' · ' + esc((r.source_tree || "?") + " → " + (r.target_tree || "?")) + '</span>' +
            '<span class="tag ' + (r.qualification_tier === "VALIDATED_INDEPENDENT_SOURCE" ? "t-est" : (r.qualification_tier === "CORROBORATED" ? "t-conf" : "t-cand")) + '">' + esc(r.qualification_tier) + '</span></div>' +
            '<div class="muted" style="font-size:0.71rem;">' + esc(shortLabel(r.justification_fr, 110)) + '</div>' +
            '<div class="muted" style="font-size:0.68rem;">Preuve : <code>' + esc(shortLabel(r.provenance, 68)) + '</code></div>' +
          '</div>'
        ).join("") || '<span class="muted">Aucune relation typée dans ce filtre.</span>') +
        '</div></div>';
    }

    html += '<div class="sub-cards-section"><div class="sub-cards-head"><span>Connaissances dans le périmètre Stack Obsidia (' + fItems.length + ')</span><span class="muted">Clic = ouvrir ici · Double-clic = centrer le graphe Stack</span></div>' +
      '<div class="cards-grid">' +
      (fItems.length ? fItems.map(it => {
        const isNo = it.integration_level === "NOT_INTEGRATED";
        const isBrody = it.integration_level === "USED_IN_REASONING";
        const isSel = stackState.selected_id === it.id;
        return '<div class="gcard ' + (isSel ? "selected " : "") + (isNo ? "stack-not-acquired-card" : "") + '" data-st-local-item="' + esc(it.id) + '">' +
          '<div class="gcard-head"><span class="gcard-title">' + esc(it.title) + '</span>' +
          '<span class="gcard-count" style="background:' + (isBrody ? "#a78bfa" : (isNo ? "#f87171" : "#34d399")) + ';">' + (isBrody ? "Brody" : (isNo ? "Non acquis" : "P1")) + '</span></div>' +
          '<div class="gcard-desc">' + esc(it.summary || it.status_note_fr) + '</div>' +
          '<div class="gcard-foot">' + stackIntegrationTag(it.integration_level, it.integration_label_fr) + '<span class="meta-pill">' + esc(it.tax_id) + '</span></div>' +
          '</div>';
      }).join("") : '<div class="muted" style="padding:14px;">Aucun élément pour ce filtre (ex. USED_IN_REASONING = 0 tant que Brody MEGA11 n\'est pas raccordé).</div>') +
      '</div></div>';

    if (!fItems.length) {
      const emptyBannerMsg = stackState.integration === "USED_IN_REASONING" || stackState.organ === "BRODY_MEGA11"
        ? "Aucun élément mobilisé dans le raisonnement Brody à ce stade (USED_IN_REASONING = 0). Les organes et l'arborescence à gauche restent navigables."
        : "Aucun élément ne correspond à ce filtre. L'arborescence à gauche reste entièrement navigable.";
      html = html.replace(
        '<div class="muted" style="padding:14px;">Aucun élément pour ce filtre (ex. USED_IN_REASONING = 0 tant que Brody MEGA11 n\'est pas raccordé).</div>',
        '<div class="inspector-card" style="grid-column:1/-1;"><h3>' + esc(emptyBannerMsg) + '</h3><p class="muted" style="margin:4px 0 0;">Sélectionnez « Disponible via adaptateur P1 » pour afficher les ' + (c.adapter_available || 29) + ' éléments de référence réellement transmis aux adaptateurs P1.</p></div>'
      );
    }

    out.innerHTML = html;
    refreshLiveMonitorHost();
    ensureLiveMonitorPolling();

    // EVERY click inside Stack Obsidia stays inside Stack Obsidia!
    out.querySelectorAll("[data-st-local-tax]").forEach(el => {
      el.addEventListener("click", () => {
        const tid = el.getAttribute("data-st-local-tax");
        navigateStack({ tax_id: tid, focused_item_id: null, selected_id: tid, selected_kind: "tax" });
      });
    });
    out.querySelectorAll("[data-st-local-item]").forEach(el => {
      const iid = el.getAttribute("data-st-local-item");
      el.addEventListener("click", () => {
        stackState.selected_id = iid;
        stackState.selected_kind = "item";
        pushStackHistory(stackState);
        renderStackGraph(data);
        renderStackInspector(data);
        out.querySelectorAll(".gcard.selected").forEach(x => x.classList.remove("selected"));
        if (el.classList.contains("gcard")) el.classList.add("selected");
      });
      el.addEventListener("dblclick", () => {
        navigateStack({ focused_item_id: iid, selected_id: iid, selected_kind: "item" });
      });
    });
  }

  async function renderStack(question, mySeq) {
    if (question && question.trim()) stackState.question = question.trim();
    if (stackState.histIdx === -1) pushStackHistory(stackState);
    await renderStackWorkspace(false);
  }

  async function ensureRootDataLoaded(forceReload) {
    if (rootData && !forceReload) return rootData;
    rootData = await apiTree34({}, Boolean(forceReload));
    taxById = {};
    kidsByParent = {};
    for (const n of (rootData.all_nodes || [])) {
      taxById[n.tax_id] = n;
      if (n.parent_id) {
        if (!kidsByParent[n.parent_id]) kidsByParent[n.parent_id] = [];
        kidsByParent[n.parent_id].push(n);
      }
    }
    return rootData;
  }

  async function renderApp(bypassCache) {
    const mySeq = ++loadSeq;
    syncUIControls();
    setLoading(true);
    try {
      if (state.space === "learning") {
        stopLiveMonitorPolling();
        await refreshLearningWorkspace();
        ensureLearningPolling();
        return;
      }
      stopLearningPolling();
      const effBypass = Boolean(bypassCache || worldGraphDirty);
      if (worldGraphDirty) {
        worldGraphDirty = false;
        memCache.clear();
        if (HAS_TAURI) { try { await invokeTauri("uwg_clear_cache"); } catch (_) {} }
      }
      await ensureRootDataLoaded(effBypass);
      renderTreeSidebar(document.getElementById("sidebarFilter").value || "");
      if (state.space === "stack") {
        if (state.stack_q && state.stack_q.trim()) stackState.question = state.stack_q.trim();
        if (stackState.histIdx === -1) pushStackHistory(stackState);
        await renderStackWorkspace(effBypass);
      } else {
        stopLiveMonitorPolling();
        await renderUniverse(effBypass, mySeq);
        const als = rootData && rootData.autonomous_learning_live_summary;
        if (als && als.real_acquisitions_count != null) {
          const sf = document.getElementById("statusFooter");
          if (sf && !sf.textContent.includes("Acquisitions autonomes")) {
            sf.textContent += " · Acquisitions autonomes réelles : " + fmtNum(als.real_acquisitions_count) + " (" + fmtNum(als.backlog_examined || 0) + " examinées)";
          }
        }
      }
    } finally {
      if (mySeq === loadSeq) setLoading(false);
    }
  }

  function parseInitialState() {
    const p = new URLSearchParams(window.location.search);
    const sp = p.get("space");
    return {
      space: sp === "learning" ? "learning" : (sp === "stack" ? "stack" : "universe"),
      mode: ["visual", "cards", "list"].includes(p.get("mode")) ? p.get("mode") : "visual",
      macro_group: "families",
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
      stack_q: p.get("sq") || ""
    };
  }

  async function boot() {
    if (HAS_TAURI) {
      document.getElementById("govBadge").textContent = "Rust/Tauri Natif · Lecture seule · Tree34 · KX108 intact";
    }
    // Bind topbar spaces IMMEDIATELY BEFORE heavy graph loading so `Apprentissage autonome` is 100% independent!
    document.getElementById("tabUniverse").addEventListener("click", () => go({ space: "universe" }));
    document.getElementById("tabStack").addEventListener("click", () => go({ space: "stack" }));
    const tabLrn = document.getElementById("tabLearning");
    if (tabLrn) tabLrn.addEventListener("click", () => go({ space: "learning" }));

    // Bind Apprentissage autonome founder campaign controls immediately
    document.querySelectorAll("[data-lrn-preset]").forEach(btn => {
      btn.addEventListener("click", () => {
        const spec = String(btn.getAttribute("data-lrn-preset") || "");
        const [kind, val] = spec.split(":");
        if (kind === "items") {
          document.getElementById("lrnStopMode").value = "MAX_ITEMS";
          document.getElementById("lrnMaxItems").value = val;
        } else if (kind === "dur") {
          const secs = parseInt(val, 10) || 300;
          document.getElementById("lrnStopMode").value = "MAX_DURATION";
          if (secs >= 3600 && secs % 3600 === 0) {
            document.getElementById("lrnMaxDurUnit").value = "3600";
            document.getElementById("lrnMaxDurVal").value = String(secs / 3600);
          } else if (secs >= 60 && secs % 60 === 0) {
            document.getElementById("lrnMaxDurUnit").value = "60";
            document.getElementById("lrnMaxDurVal").value = String(secs / 60);
          } else {
            document.getElementById("lrnMaxDurUnit").value = "1";
            document.getElementById("lrnMaxDurVal").value = String(secs);
          }
        }
      });
    });
    const btnLrnStart = document.getElementById("btnLrnStart");
    if (btnLrnStart) {
      btnLrnStart.addEventListener("click", async () => {
        const mode = document.getElementById("lrnStopMode").value;
        const maxItems = parseInt(document.getElementById("lrnMaxItems").value || "60", 10) || 60;
        const durVal = parseInt(document.getElementById("lrnMaxDurVal").value || "2", 10) || 2;
        const durUnit = parseInt(document.getElementById("lrnMaxDurUnit").value || "60", 10) || 60;
        const batchSize = parseInt(document.getElementById("lrnBatchSize").value || "20", 10) || 20;
        const minDisk = parseFloat(document.getElementById("lrnMinDisk").value || "4") || 4.0;
        const budGbEl = document.getElementById("lrnDiskBudgetGb");
        const budGb = budGbEl ? (parseFloat(budGbEl.value || "0") || 0.0) : 0.0;
        const r = await apiLearningCampaignControl({
          action: "start_campaign",
          stop_mode: mode,
          max_items: maxItems,
          max_duration_seconds: durVal * durUnit,
          batch_size: batchSize,
          min_free_disk_gb: minDisk,
          campaign_disk_budget_gb: budGb
        });
        selectedReportCampaignId = null;
        await refreshLearningWorkspace("Campagne lancée : " + (r.campaign_id || r.status) + " (" + mode + ")");
        ensureLearningPolling();
      });
    }
    const bindSimpleLrnCtl = (id, act, lbl) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("click", async () => {
        const r = await apiLearningCampaignControl({ action: act });
        await refreshLearningWorkspace(lbl + " : " + (r.status || "OK"));
      });
    };
    bindSimpleLrnCtl("btnLrnPause", "pause", "Pause demandée");
    bindSimpleLrnCtl("btnLrnResume", "resume", "Reprise");
    bindSimpleLrnCtl("btnLrnStop", "stop", "Arrêt demandé");
    const btnLrnAuto = document.getElementById("btnLrnAutoToggle");
    if (btnLrnAuto) {
      btnLrnAuto.addEventListener("click", () => {
        learningAutoRefresh = !learningAutoRefresh;
        btnLrnAuto.textContent = learningAutoRefresh ? "⏱ Auto 2s : ON" : "⏱ Auto 2s : OFF";
        if (learningAutoRefresh) ensureLearningPolling();
        else stopLearningPolling();
      });
    }

    await loadPrefs();
    state = parseInitialState();
    if (state.space !== "learning") {
      await ensureRootDataLoaded(false);
    }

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
      await renderApp(true);
    });

    document.querySelectorAll(".mode-pill").forEach(btn => {
      btn.addEventListener("click", () => go({ space: "universe", mode: btn.getAttribute("data-mode") }));
    });
    document.getElementById("btnSwitchList").addEventListener("click", () => go({ space: "universe", mode: "list" }));

    document.getElementById("btnMacroFamilies").addEventListener("click", () => {
      state.macro_group = "families";
      renderMacroConstellation();
    });
    document.getElementById("btnMacroTrees").addEventListener("click", () => {
      state.macro_group = "trees";
      renderMacroConstellation();
    });

    // Live Mind-Map pan/zoom/drag controls (V1.12 / V1.13)
    document.getElementById("btnToggleLabels").addEventListener("click", e => {
      mapState.showLabels = !mapState.showLabels;
      e.target.classList.toggle("active", mapState.showLabels);
      renderLiveMindMap();
    });
    document.getElementById("btnZoomIn").addEventListener("click", () => { mapState.zoom = Math.min(2.2, mapState.zoom * 1.18); renderLiveMindMap(); });
    document.getElementById("btnZoomOut").addEventListener("click", () => { mapState.zoom = Math.max(0.55, mapState.zoom / 1.18); renderLiveMindMap(); });
    document.getElementById("btnResetView").addEventListener("click", () => { mapState.pan = { x: 0, y: 0 }; mapState.zoom = 1; renderLiveMindMap(); });

    const svgWrap = document.getElementById("svg-wrap");
    svgWrap.addEventListener("mousedown", ev => {
      if (ev.target.closest && ev.target.closest(".node-group")) return;
      mapState.panning = true;
      mapState.panStart = { x: ev.clientX - mapState.pan.x, y: ev.clientY - mapState.pan.y };
    });
    window.addEventListener("mousemove", ev => {
      if (mapState.draggingNode) {
        const d = mapState.draggingNode;
        const dx = (ev.clientX - d.startX) / mapState.zoom;
        const dy = (ev.clientY - d.startY) / mapState.zoom;
        if (Math.hypot(dx, dy) > 3) d.moved = true;
        const pos = mapState.positions[d.id];
        if (pos) {
          pos.x += dx; pos.y += dy;
          d.startX = ev.clientX; d.startY = ev.clientY;
          renderLiveMindMap();
        }
      } else if (mapState.panning) {
        mapState.pan = { x: ev.clientX - mapState.panStart.x, y: ev.clientY - mapState.panStart.y };
        renderLiveMindMap();
      }
    });
    window.addEventListener("mouseup", () => {
      mapState.panning = false;
      setTimeout(() => { mapState.draggingNode = null; }, 0);
    });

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

    // Autonomous Stack Obsidia controls & own history
    document.getElementById("btnStackHome").addEventListener("click", () => {
      navigateStack({ organ: "ALL", integration: "ADAPTER_AVAILABLE", tax_id: "", focused_item_id: null, selected_id: null, selected_kind: null, question: "" });
    });
    document.getElementById("btnStackBack").addEventListener("click", () => {
      if (stackState.histIdx > 0) {
        stackState.histIdx -= 1;
        navigateStack(stackState.history[stackState.histIdx], { skipHistory: true });
      }
    });
    document.getElementById("btnStackFwd").addEventListener("click", () => {
      if (stackState.histIdx < stackState.history.length - 1) {
        stackState.histIdx += 1;
        navigateStack(stackState.history[stackState.histIdx], { skipHistory: true });
      }
    });
    document.getElementById("btnStackParent").addEventListener("click", () => {
      if (stackState.focused_item_id) {
        navigateStack({ focused_item_id: null, selected_id: stackState.tax_id || null, selected_kind: stackState.tax_id ? "tax" : null });
      } else if (stackState.tax_id && stackState.tax_id.includes(".")) {
        const rootTid = stackState.tax_id.split(".")[0];
        navigateStack({ tax_id: rootTid, selected_id: rootTid, selected_kind: "tax" });
      } else if (stackState.tax_id) {
        navigateStack({ tax_id: "", selected_id: null, selected_kind: null });
      } else if (stackState.organ !== "ALL") {
        navigateStack({ organ: "ALL", selected_id: null, selected_kind: null });
      }
    });
    const stackTreeFilterEl = document.getElementById("stackTreeFilter");
    if (stackTreeFilterEl) {
      stackTreeFilterEl.addEventListener("input", e => {
        stackState.tree_filter_q = e.target.value || "";
        if (stackState.scopeData) renderStackSidebar(stackState.scopeData);
      });
    }
    document.getElementById("stackOrganFilter").addEventListener("change", e => {
      const v = e.target.value;
      navigateStack({ organ: v, focused_item_id: null, selected_id: v === "ALL" ? null : v, selected_kind: v === "ALL" ? null : "organ" });
    });
    document.getElementById("stackIntegFilter").addEventListener("change", e => {
      navigateStack({ integration: e.target.value, focused_item_id: null });
    });

    document.getElementById("btnStackRun").addEventListener("click", () => {
      const q = document.getElementById("stackInput").value.trim();
      if (q) navigateStack({ question: q, tax_id: "", focused_item_id: null, selected_id: null, selected_kind: null });
    });
    document.getElementById("stackInput").addEventListener("keydown", e => {
      if (e.key === "Enter") document.getElementById("btnStackRun").click();
    });
    document.querySelectorAll("#stackPresets .starter-chip").forEach(btn => {
      btn.addEventListener("click", () => {
        const q = btn.getAttribute("data-q");
        document.getElementById("stackInput").value = q;
        navigateStack({ question: q, tax_id: "", focused_item_id: null, selected_id: null, selected_kind: null });
      });
    });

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
        await renderApp(false);
      } finally {
        isPopping = false;
      }
    });

    commitHistory({}, true);
    await renderApp(false);
  }

  window.addEventListener("DOMContentLoaded", boot);
})();

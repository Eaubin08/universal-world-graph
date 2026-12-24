"""UWG V1.09 Obsidia Read-Only Consumer Contract & Release Review Verification."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .canonical_storage import resolve_canonical_db_path
from .contracts import utc_now

READ_ONLY_HTTP_ENDPOINTS = [
    {"method": "GET", "path": "/", "purpose": "V1.21 Unified 2-tab Knowledge Maps UI (preserved functional reference & rollback)"},
    {"method": "GET", "path": "/v122", "purpose": "V1.22 UWG Knowledge Explorer UI (modern file-explorer List/Cards/Graph + Stack Obsidia)"},
    {"method": "GET", "path": "/static/cytoscape.min.js", "purpose": "Local MIT Cytoscape.js graph rendering library (zero external CDN)"},
    {"method": "GET", "path": "/v1/taxonomy/v118/tree", "purpose": "V1.18 variable-depth Tree34 semantic taxonomy (34 canonical roots, sub-domains, disciplines, Anti-Ouroboros stats)"},
    {"method": "GET", "path": "/v1/taxonomy/v118/node", "purpose": "V1.18 discipline detail with ancestor lineage, children, verified transversal bridges & supporting proofs/memories"},
    {"method": "GET", "path": "/v1/taxonomy/v118/bridges", "purpose": "V1.18 verified transversal bridges across disciplines in different trees"},
    {"method": "GET", "path": "/v1/taxonomy/v118/search-context", "purpose": "V1.18 semantic & contextual retrieval for Brody and Obsidia engines (disciplines, bridges, objects, proofs)"},
    {"method": "GET", "path": "/v1/brody/v118/contract", "purpose": "V1.18 typed read-only contract & 8 capability pillars for Brody integration"},
    {"method": "GET", "path": "/v1/brody/v118/unit", "purpose": "V1.18 typed knowledge unit with conditions, relations, provenance & usage_status"},
    {"method": "GET", "path": "/v1/brody/v118/mobilize", "purpose": "V1.18 Brody mobilization separating USED_IN_REASONING vs RETRIEVED_ONLY & detecting gaps"},
    {"method": "GET", "path": "/v1/brody/v118/cases", "purpose": "V1.18 executable Brody research cases (blue sky, hypothesis vs proof, grammar->logic, oscillator->RLC)"},
    {"method": "GET", "path": "/v1/semantic/v119/bilan", "purpose": "V1.19 native-content semantic qualification bilan per Tree34 tree (T01..T34) and object family"},
    {"method": "GET", "path": "/v1/semantic/v119/search", "purpose": "V1.19 8-stage semantic relevance search with 4-state lifecycle (RETRIEVED/REJECTED_AS_IRRELEVANT/QUALIFIED_FOR_PREMISE/USED_IN_REASONING)"},
    {"method": "GET", "path": "/v1/semantic/v119/battery", "purpose": "V1.19 12-query generalization & adversarial verification battery (zero Brody simulation)"},
    {"method": "GET", "path": "/v1/obsidia/v120/tree34", "purpose": "V1.20 unified Tree34 navigation across all 34 trees, V1.18/V1.19/V1.20 sub-domains & mathematical representations"},
    {"method": "GET", "path": "/v1/obsidia/v120/context-packet", "purpose": "V1.20 native projection of UWG V1.19 results into Obsidia CAP-CTX-01 B6 StateEntries, CAP-COMP-01 items & Brody persisted relations"},
    {"method": "GET", "path": "/v1/obsidia/v120/verify-influence", "purpose": "V1.20 live A/B causal ablation proving real Obsidia P1 consumer influence & lock diagnosis"},
    {"method": "GET", "path": "/v1/obsidia/v120/handoff", "purpose": "V1.20 public-safe read-only integration handoff contract for Brody MEGA10/MEGA11"},
    {"method": "GET", "path": "/v1/obsidia/v120/object", "purpose": "V1.21 full object inspector grounded in V1.18/V1.19 (no raw UUID titles, separated proofs/memories/traces & math)"},
    {"method": "GET", "path": "/v1/obsidia/v120/search-objects", "purpose": "V1.21 paginated search across V1.19-qualified objects with filters (honest NO_RESULTS)"},
    {"method": "GET", "path": "/v1/obsidia/v122/stack-scope", "purpose": "V1.22–V1.24 autonomous Obsidia Stack scope anchored on native 34 trees, organs, integration levels & bidirectional maps"},
    {"method": "GET", "path": "/v1/obsidia/v124/arbres34-anchor", "purpose": "V1.24 canonical arbres_34.canon.json native anchor, 8 families, 98 UWG sub-domain alignment audit & P1/Brody contract verification"},
    {"method": "GET", "path": "/v1/spreading/v125/summary", "purpose": "V1.25 multidimensional spreading before/after metrics, 12 relation types, GPU receipts & 18-tree handoff"},
    {"method": "GET", "path": "/v1/spreading/v125/relations", "purpose": "V1.25 query qualified typed relations (12 types, conditions, limits, unit mappings, Anti-Ouroboros status)"},
    {"method": "GET", "path": "/v1/spreading/v125/paths", "purpose": "V1.25 controlled multi-hop inter-tree propagation paths with validity conditions, limits & contradictions"},
    {"method": "GET", "path": "/v1/spreading/v125/organ-packets", "purpose": "V1.25 read-only organ packets & consumption feedback receipts (P1, Brody MEGA11, GMS, B7, World Physique)"},
    {"method": "GET", "path": "/v1/spreading/v125/ablation", "purpose": "V1.25 unseen interdisciplinary questions A/B ablation (without vs with multidimensional spreading)"},
    {"method": "GET", "path": "/v1/spreading/v126/summary", "purpose": "V1.26 massive isolated-node spreading (-98.08% isolated), 33/34 P1 trees, 225k typed relations & GPU 2.88x benchmarks"},
    {"method": "GET", "path": "/v1/spreading/v126/relations", "purpose": "V1.26 multi-angle typed relations (7 angles, 12 relation types, Anti-Ouroboros verified)"},
    {"method": "GET", "path": "/v1/spreading/v126/paths", "purpose": "V1.26 2nd-order and 3rd-order inter-tree controlled propagation paths with reciprocity & angle-change views"},
    {"method": "GET", "path": "/v1/spreading/v126/organ-circulation", "purpose": "V1.26 3-stage organ circulation receipts (RECEPTION / SELECTION / EFFECTIVE_INFLUENCE)"},
    {"method": "GET", "path": "/v1/spreading/v126/ablation", "purpose": "V1.26 8-question quality, pertinence & contradiction detection ablation (without vs with spreading)"},
    {"method": "GET", "path": "/v1/spreading/v126/blind-eval", "purpose": "V1.26.1 strict two-phase blind 3-arm comparison (no spreading vs V1.25 vs V1.25+V1.26, citation changes excluded from reasoning score)"},
    {"method": "GET", "path": "/v1/obsidia/v127/bridge-status", "purpose": "V1.27 real Brody MEGA11 bridge status, 4-stratum 225,412-relation audit, attested USED_IN_REASONING turns & 4-stage organ receipts"},
    {"method": "GET", "path": "/v1/obsidia/v127/qualify-links", "purpose": "V1.27 on-demand 4-stratum epistemic link qualification (INDEPENDENT_PROOF / STRUCTURAL_RELATION / SEMANTIC_PROXIMITY / DOCUMENTARY_REFERENCE)"},
    {"method": "GET", "path": "/v1/obsidia/v127/live-turn", "purpose": "V1.27 live read-only A/B conversational turn on unmodified local Brody MEGA11 + GMS + CAP-MEM-01 + B7 + P1"},
    {"method": "GET", "path": "/v1/obsidia/v128/exploitation-status", "purpose": "V1.28 active cognitive exploitation status: semantic deepening, T28 separated audit, live parametric turns & 8-organ receipts"},
    {"method": "GET", "path": "/v1/obsidia/v128/transform", "purpose": "V1.28 on-demand parametric cross-domain transformation, calculation & validity check"},
    {"method": "GET", "path": "/v1/obsidia/v128/deepening", "purpose": "V1.28 semantic deepening summary (37,665 structural / 13,425 proximities / 170,477 doc refs / T28 native audit)"},
    {"method": "GET", "path": "/v1/obsidia/v129/engine-status", "purpose": "V1.29 generic transformation engine status: 20 compiled contracts, 193 ready & 2,928 conditioned audit, composable chains & blind generalization proof"},
    {"method": "GET", "path": "/v1/obsidia/v129/contracts", "purpose": "V1.29 declarative catalog of compiled generic executable relation contracts (SymPy+Pint, validity classes, bounds & hypotheses)"},
    {"method": "GET", "path": "/v1/obsidia/v129/compose", "purpose": "V1.29 on-demand generic single/multi-hop symbolic execution, Pint unit conversion, genuine roundtrip reciprocity & zero-silent-default abstention"},
    {"method": "GET", "path": "/v1/obsidia/v130/acquisition-status", "purpose": "V1.30 continuous automatic law acquisition & compilation status (Pass 1->2 unlocking, SymPy dedup, GPU V1.23 benchmark & blind novel compositions)"},
    {"method": "GET", "path": "/v1/obsidia/v130/auto-laws", "purpose": "V1.30 automatically compiled & counter-example verified operational laws (zero manual catalog additions)"},
    {"method": "GET", "path": "/v1/obsidia/v130/locked-candidates", "purpose": "V1.30 transparent inspection of ambiguous OCR candidates & still-locked formulas with exact lock codes"},
    {"method": "GET", "path": "/v1/obsidia/v131/semantic-status", "purpose": "V1.31 semantic & dimensional acquisition status: 7-cause inventory, multi-sense lexicon, L1/L2/L3/L4 maturity, signed laws & recused analogies"},
    {"method": "GET", "path": "/v1/obsidia/v131/lexicon", "purpose": "V1.31 multi-sense symbol lexicon (context-scoped units, sign domains & provenances without global symbol merging)"},
    {"method": "GET", "path": "/v1/obsidia/v131/locked-inventory", "purpose": "V1.31 exact 7-cause inventory of V1.30 locked clauses (EXPRESSION/UNITE/SYMBOLE_AMBIGU/VARIABLE_CIBLE/CONDITIONS/PROVENANCE/INCOMPATIBILITE)"},
    {"method": "GET", "path": "/v1/obsidia/v132/status", "purpose": "V1.32 autonomous cumulative acquisition status: atomic checkpoints, 8-category lock classification, effective Tree34 ventilation, 3-state Anti-Ouroboros chains & 6-case numeric+non-numeric proof"},
    {"method": "GET", "path": "/v1/obsidia/v132/semantic-knowledge", "purpose": "V1.32 non-numeric semantic knowledge retrieval over preserved definitions, constants, regime inequalities & qualitative theorems"},
    {"method": "GET", "path": "/v1/obsidia/v132/chains", "purpose": "V1.32 3-state Anti-Ouroboros multi-tree chains (CHAIN_COMPOSED_VERIFIED / CHAIN_EXECUTED_END_TO_END) with effective Tree34 attachments"},
    {"method": "GET", "path": "/v1/obsidia/v133/status", "purpose": "V1.33 cognitive patrimony spreading across all 34 trees, 980 noise ventilation, implicit/L2 deepening, uncapped cross-tree chains & source-delta invalidation"},
    {"method": "GET", "path": "/v1/obsidia/v133/meaning-search", "purpose": "V1.33 bilingual FR/EN meaning-level retrieval with paraphrases, negation detection, Tree34 hierarchy & provenance propagation"},
    {"method": "GET", "path": "/v1/obsidia/v133/chains", "purpose": "V1.33 uncapped persistent cross-tree chains verified for Pint units, quantity_kind, context/regime, joint hypotheses & Anti-Ouroboros"},
    {"method": "GET", "path": "/v1/obsidia/v134/status", "purpose": "V1.34 uncapped 208,346-node & 434,209-edge autonomous acquisition, 5-stage funnel, evolutive taxonomy, fractal corridors & live structural learning"},
    {"method": "GET", "path": "/v1/obsidia/v134/autonomous-search", "purpose": "V1.34 zero-hardcoding data-driven sense discovery with FTS5, morphological cognates, 5-way epistemic labels & polysemy preservation"},
    {"method": "GET", "path": "/v1/obsidia/v134/taxonomy-evolution", "purpose": "V1.34 automatically discovered derived sub-trees, transversal structures & founder-review new-tree proposals (reversible, zero canonical mutation)"},
    {"method": "GET", "path": "/v1/obsidia/v134/fractal-corridors", "purpose": "V1.34 multi-path fractal corridors (Knowledge <-> Sub-Tree <-> Tree34 <-> Organ) with reciprocity/asymmetry & Anti-Ouroboros independent evidence"},
    {"method": "GET", "path": "/v1/obsidia/v135/status", "purpose": "V1.35 standalone AGY-independent autonomous local service status, disk-space guard, 6 epistemic strata, contradictions & 4-axis independence proof"},
    {"method": "GET", "path": "/v1/obsidia/v135/journal", "purpose": "V1.35 structured audit journal of standalone autonomous local ingestion, pause/resume, disk-guard & contradiction resolution events"},
    {"method": "GET", "path": "/v1/obsidia/v135/search", "purpose": "V1.35 contextualized sense search distinguishing LEXICAL_MATCH_CANDIDATE, MORPHOLOGICAL_CANDIDATE, POLYSEMOUS_CONTEXT_UNRESOLVED & SENSE_IDENTITY_CONTEXTUALIZED"},
    {"method": "GET", "path": "/v1/obsidia/v136/progress", "purpose": "V1.36 bounded patrimony backlog progress over 202,341 entries, 7-slot proposition qualification, anti-majority HOLD, transitive re-evaluation & active network guard telemetry"},
    {"method": "GET", "path": "/v1/obsidia/v136/live-monitor", "purpose": "V1.36 real-time Stack Obsidia autonomous service monitor (ACTIF/EN ATTENTE/EN PAUSE, current task, CPU/RAM/disk, real vs demo separation, contradictions & journal)"},
    {"method": "POST", "path": "/v1/obsidia/v136/service-control", "purpose": "V1.36 governed loopback-only lifecycle control of the derived autonomous service (start/pause/resume/stop/pilot_cycle; zero canonical/KX108 mutation)"},
    {"method": "GET", "path": "/v1/obsidia/v137/learning/status", "purpose": "V1.37 independent Apprentissage autonome workspace status: live campaign progress, CPU/RAM/disk, real vs demo separation, history & latest final report"},
    {"method": "GET", "path": "/v1/obsidia/v137/learning/report", "purpose": "V1.37 structured final report of any completed or stopped bounded learning campaign"},
    {"method": "POST", "path": "/v1/obsidia/v137/learning/campaign", "purpose": "V1.37–V1.38 founder-governed continuous learning campaign controller (no artificial 4h/50k caps; derived layer only, FREEZE=HOLD, KX108=UNCHANGED)"},
    {"method": "GET", "path": "/v1/obsidia/v138/comprehension-log", "purpose": "V1.38–V1.39 grouped, intelligible & clickable plain-French comprehension journal"},
    {"method": "GET", "path": "/v1/obsidia/v139/consolidation-status", "purpose": "V1.39 overnight audit, convergence scope breakdown, strict correlation verification & persistent unresolved-leads index"},
    {"method": "GET", "path": "/v1/obsidia/v139/tree34-deepening", "purpose": "V1.39 per-Tree34 structural deepening, emergent data-driven sub-trees, gaps & founder canonical extension proposals"},
    {"method": "GET", "path": "/v1/obsidia/v139/obsidia-links", "purpose": "V1.39 read-only local Obsidia/SENS/Brody/Memoriam Time integration contracts & 4-stage Brody paths"},
    {"method": "GET", "path": "/v1/backbone/v117/bilan", "purpose": "V1.17 Anti-Ouroboros before/after Tree34 bilan, LOFO ablation, batch qualification & remaining locks"},
    {"method": "GET", "path": "/v1/backbone/v117/paths", "purpose": "V1.17 concrete replayable inter-tree paths with provenance & epistemic status"},
    {"method": "GET", "path": "/v1/backbone/v117/replay", "purpose": "V1.17 live-replay a qualified inter-tree path against canonical DB and verify its reciprocal"},
    {"method": "GET", "path": "/v1/backbone/v117/orphans", "purpose": "V1.17 audit of 1,229 orphan edges & 1,367 broken native pointers (recovered vs absent vs invalid)"},
    {"method": "GET", "path": "/v1/backbone/tree34/bilan", "purpose": "V1.16 Tree34 structural backbone bilan (34 trees, branches, families, verification tiers & isolated gaps)"},
    {"method": "GET", "path": "/v1/backbone/tree34/paths", "purpose": "V1.16 verified inter-tree semantic paths exploitable by Obsidia components"},
    {"method": "GET", "path": "/v1/backbone/tree34/trace", "purpose": "V1.16 trace a node's Tree34 branch(es), multi-evidence verification tier & provenance"},
    {"method": "GET", "path": "/v1/explore/tree34/root", "purpose": "Tree34 structural root map (34 canonical trees, 8 categories, per-tree bilan & inter-tree bridges)"},
    {"method": "GET", "path": "/v1/explore/tree34/branch", "purpose": "Tree34 branch drill-down (ESTABLISHED / CANDIDATE / multi-tree bridges)"},
    {"method": "GET", "path": "/v1/explore/audit", "purpose": "Full V1.15 quality audit (208,346 nodes, recovered titles, duplicates, orphan edges, Tree34 bilan)"},
    {"method": "GET", "path": "/v1/explore/overview", "purpose": "Complete macro overview of 100% of nodes by UWG groups, relations by domains, 34 trees, capabilities, dimensions & frieze"},
    {"method": "GET", "path": "/v1/explore/cluster", "purpose": "Progressive drill-down for any UWG group, scientific domain, or discipline subdomain"},
    {"method": "GET", "path": "/v1/explore/graph", "purpose": "Progressive neighborhood graph, FTS5 search (honest NO_RESULTS) & French cross-domain link resolver"},
    {"method": "GET", "path": "/v1/explore/node", "purpose": "Node detail with real SQLite sources/provenances, Tree34 multi-attachments & typed direct relations"},
    {"method": "GET", "path": "/v1/consumer/contract", "purpose": "Inspect read-only consumer contract & governance flags"},
    {"method": "GET", "path": "/v1/patrimony/metrics", "purpose": "Inspect canonical patrimony counts and categories"},
    {"method": "POST", "path": "/v1/patrimony/query", "purpose": "FTS5 content query + real read_only_fast operator execution (executed vs proposed)"},
    {"method": "GET", "path": "/v1/frieze/timeline", "purpose": "Chronological frieze query by temporality/domain/years/trace"},
    {"method": "POST", "path": "/v1/frieze/timeline", "purpose": "JSON chronological frieze query & interdependency chain traversal"},
]

READ_ONLY_CLI_COMMANDS = [
    "worldgraph patrimony metrics",
    "worldgraph patrimony query '{\"query\": \"...\", \"execute\": true}'",
    "worldgraph patrimony timeline '{\"domain\": \"physics\", \"trace_from\": \"...\"}'",
    "worldgraph patrimony consumer-contract",
]


READ_ONLY_GET_PATHS = frozenset({
    "/",
    "/ui",
    "/v122",
    "/v122/",
    "/v122/styles.css",
    "/v122/app.js",
    "/v122/cytoscape.min.js",
    "/v122-rollback",
    "/v122-rollback/",
    "/v122-rollback/styles.css",
    "/v122-rollback/app.js",
    "/favicon.ico",
    "/static/cytoscape.min.js",
    "/v1/taxonomy/v118/tree",
    "/v1/taxonomy/v118/node",
    "/v1/taxonomy/v118/bridges",
    "/v1/taxonomy/v118/search-context",
    "/v1/brody/v118/contract",
    "/v1/brody/v118/unit",
    "/v1/brody/v118/mobilize",
    "/v1/brody/v118/cases",
    "/v1/semantic/v119/bilan",
    "/v1/semantic/v119/search",
    "/v1/semantic/v119/battery",
    "/v1/obsidia/v120/tree34",
    "/v1/obsidia/v120/context-packet",
    "/v1/obsidia/v120/verify-influence",
    "/v1/obsidia/v120/handoff",
    "/v1/obsidia/v120/object",
    "/v1/obsidia/v120/search-objects",
    "/v1/obsidia/v122/stack-scope",
    "/v1/obsidia/v124/arbres34-anchor",
    "/v1/spreading/v125/summary",
    "/v1/spreading/v125/relations",
    "/v1/spreading/v125/paths",
    "/v1/spreading/v125/organ-packets",
    "/v1/spreading/v125/ablation",
    "/v1/spreading/v126/summary",
    "/v1/spreading/v126/relations",
    "/v1/spreading/v126/paths",
    "/v1/spreading/v126/organ-circulation",
    "/v1/spreading/v126/ablation",
    "/v1/spreading/v126/blind-eval",
    "/v1/obsidia/v127/bridge-status",
    "/v1/obsidia/v127/qualify-links",
    "/v1/obsidia/v127/live-turn",
    "/v1/obsidia/v128/exploitation-status",
    "/v1/obsidia/v128/transform",
    "/v1/obsidia/v128/deepening",
    "/v1/obsidia/v129/engine-status",
    "/v1/obsidia/v129/contracts",
    "/v1/obsidia/v129/compose",
    "/v1/obsidia/v130/acquisition-status",
    "/v1/obsidia/v130/auto-laws",
    "/v1/obsidia/v130/locked-candidates",
    "/v1/obsidia/v131/semantic-status",
    "/v1/obsidia/v131/lexicon",
    "/v1/obsidia/v131/locked-inventory",
    "/v1/obsidia/v132/status",
    "/v1/obsidia/v132/semantic-knowledge",
    "/v1/obsidia/v132/chains",
    "/v1/obsidia/v133/status",
    "/v1/obsidia/v133/meaning-search",
    "/v1/obsidia/v133/chains",
    "/v1/obsidia/v134/status",
    "/v1/obsidia/v134/autonomous-search",
    "/v1/obsidia/v134/taxonomy-evolution",
    "/v1/obsidia/v134/fractal-corridors",
    "/v1/obsidia/v135/status",
    "/v1/obsidia/v135/journal",
    "/v1/obsidia/v135/search",
    "/v1/obsidia/v136/progress",
    "/v1/obsidia/v136/live-monitor",
    "/v1/obsidia/v137/learning/status",
    "/v1/obsidia/v137/learning/report",
    "/v1/obsidia/v138/comprehension-log",
    "/v1/obsidia/v139/consolidation-status",
    "/v1/obsidia/v139/tree34-deepening",
    "/v1/obsidia/v139/obsidia-links",
    "/v1/backbone/v117/bilan",
    "/v1/backbone/v117/paths",
    "/v1/backbone/v117/replay",
    "/v1/backbone/v117/orphans",
    "/v1/backbone/tree34/bilan",
    "/v1/backbone/tree34/paths",
    "/v1/backbone/tree34/trace",
    "/v1/explore/tree34/root",
    "/v1/explore/tree34/branch",
    "/v1/explore/audit",
    "/v1/explore/overview",
    "/v1/explore/cluster",
    "/v1/explore/graph",
    "/v1/explore/node",
    "/v1/consumer/contract",
    "/v1/compute/gpu-status",
    "/v1/patrimony/metrics",
    "/v1/frieze/timeline",
})

READ_ONLY_POST_PATHS = frozenset({
    "/v1/patrimony/query",
    "/v1/frieze/timeline",
    "/v1/obsidia/v136/service-control",
    "/v1/obsidia/v137/learning/campaign",
})

FOUNDER_READONLY_CONSUMER_SIGNOFF = {
    "approved": True,
    "decision": "GO_READONLY_CONSUMER",
    "approved_by": "FOUNDER",
    "approved_at": "2026-12-22T14:56:40+01:00",
    "scope": "READ_ONLY_LOOPBACK_CONSUMER_ONLY",
    "writes_frozen": True,
    "kx108_unchanged": True,
}


def build_consumer_contract_v109(
    db_path: str | Path | None = None,
    *,
    conn: sqlite3.Connection | None = None,
    total_contracts: int | None = None,
    read_only_consumer_enforced: bool | None = None,
) -> dict[str, Any]:
    """Return the verified read-only consumer contract for external Obsidia engines."""
    own_conn = conn is None
    if own_conn:
        target = Path(db_path) if db_path is not None else resolve_canonical_db_path()
        conn = sqlite3.connect(str(target))
    try:
        nodes_count = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges_count = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        has_fts = (
            conn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='nodes_fts'"
            ).fetchone()[0]
            > 0
        )
        fts_triggers = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' AND name LIKE 'nodes_fts_%'"
        ).fetchone()[0]
        frieze_periods = conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'historical_period'").fetchone()[0]
        frieze_events = conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'historical_event'").fetchone()[0]
        geo_problems = conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'geopolitical_problem'").fetchone()[0]
        query_only_pragma = bool(conn.execute("PRAGMA query_only").fetchone()[0])
    finally:
        if own_conn:
            conn.close()

    return {
        "status": "OK",
        "version": "1.09",
        "activation_version": "1.10",
        "timestamp": utc_now(),
        "canonical_runtime": "UNIFIED",
        "canonical_db_path": str(db_path or resolve_canonical_db_path()),
        "access_mode": "READ_ONLY_LOOPBACK_CONSUMER",
        "mutation_endpoints_exposed_to_consumers": False,
        "http_endpoints": READ_ONLY_HTTP_ENDPOINTS,
        "cli_commands": READ_ONLY_CLI_COMMANDS,
        "patrimony_snapshot": {
            "total_contracts": total_contracts,
            "canonical_nodes": nodes_count,
            "canonical_relations": edges_count,
            "fts5_ready": has_fts,
            "fts5_triggers": fts_triggers,
            "historical_periods": frieze_periods,
            "historical_events": frieze_events,
            "geopolitical_problems": geo_problems,
        },
        "governance": {
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "release": "HOLD",
            "write_release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
            "read_only_consumer_binding_status": "ACTIVE_READONLY_CONSUMER",
            "founder_signoff_readonly_consumer": dict(FOUNDER_READONLY_CONSUMER_SIGNOFF),
            "http_readonly_allowlist_enforced": bool(read_only_consumer_enforced) if read_only_consumer_enforced is not None else False,
            "sqlite_query_only_active": query_only_pragma,
            "per_version_sqlite_copies": 0,
            "synthetic_isolation": "MANDATORY",
        },
    }

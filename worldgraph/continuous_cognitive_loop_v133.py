"""UWG V1.33 — Continuous Multi-Tree Cognitive Loop with Source Versioning,
Atomic Checkpoints, True Resume, Targeted Re-Qualification & Derivation Invalidation.

Strict V1.33 Guarantees (Section 6):
  1. Persists ALL multi-tree cognitive knowledge, noise ventilation (980), implicit/L2 deepening,
     new L4 contracts, and uncapped cross-tree chains in `data/derived/v133_cognitive_spreading.sqlite3`.
  2. Maintains `source_registry_v133` with per-source SHA-256 fingerprint/version.
  3. Provides genuine `apply_source_delta_and_invalidate_v133(...)`: when a source version, sense,
     constraint, or relation changes, ONLY affected candidates are re-queued and derived contracts/chains
     whose premises became inconsistent are explicitly invalidated (`INVALIDATED_PREMISE_CHANGED` in
     `invalidation_log_v133`) while unaffected acquisitions remain preserved!
  4. Explicitly distinguishes `QUEUE_DRAINED_CURRENT_BATCH_SCOPE` from `patrimony_assimilation_coverage_pct`
     (an empty queue NEVER claims 100% assimilation of the 208,346-node patrimony!).
  5. Zero mutation of `data/canonical/worldgraph.sqlite3` (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

import sympy as sp

from .autonomous_extractor_v132 import ExtractedSenseV132
from .canonical_storage import CANONICAL_DB_PATH
from .cognitive_meaning_retrieval_v133 import DEFAULT_V133_DB_PATH
from .cognitive_patrimony_spreader_v133 import (
    CognitiveKnowledgeUnitV133,
    extract_generic_senses_v133,
    spread_cognitive_patrimony_all_34_trees_v133,
)
from .contracts import utc_now
from .cumulative_acquisition_loop_v132 import (
    DEFAULT_V132_DB_PATH,
    _alg_sig,
    load_all_operational_contracts_v132,
)
from .deep_equation_and_chains_v133 import (
    NOISE_RECOVERABLE_EQUATION,
    NOISE_RECOVERABLE_TEXT,
    build_uncapped_cross_tree_chains_v133,
    deepen_implicit_l2_l3_and_recovered_v133,
    ventilate_980_noise_fragments_v133,
)
from .generic_transformation_engine_v129 import ExecutableRelationContractV129

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V133_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.33"
DEFAULT_V133_PROOF_PATH = DEFAULT_V133_ARTIFACTS_DIR / "UWG_V1.33_COGNITIVE_SPREADING_PROOF.json"


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(str(raw))
    except Exception:
        return default


def _sha256(txt: str) -> str:
    return hashlib.sha256(txt.encode("utf-8", errors="ignore")).hexdigest()


def _init_v133_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS source_registry_v133 (
            source_id TEXT PRIMARY KEY,
            source_version_sha256 TEXT NOT NULL,
            rows_ingested INTEGER NOT NULL,
            last_scanned_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cognitive_knowledge_v133 (
            unit_id TEXT PRIMARY KEY,
            knowledge_kind TEXT NOT NULL,
            source_id TEXT NOT NULL,
            source_version_sha256 TEXT NOT NULL,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            language TEXT NOT NULL,
            source_text_verbatim TEXT NOT NULL,
            quote_sha256 TEXT NOT NULL,
            interpretation_rule_id TEXT NOT NULL,
            deduction_derived TEXT NOT NULL,
            conditions_json TEXT NOT NULL,
            oppositions_json TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            effective_tax_ids_json TEXT NOT NULL,
            attachment_status TEXT NOT NULL,
            provenance_tier TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'ACTIVE'
        );
        CREATE TABLE IF NOT EXISTS noise_ventilation_v133 (
            candidate_id TEXT PRIMARY KEY,
            source_ref TEXT NOT NULL,
            noise_sub_bucket TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            recovered_equation TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            reason TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS implicit_deepening_v133 (
            candidate_id TEXT PRIMARY KEY,
            source_ref TEXT NOT NULL,
            classification TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            status TEXT NOT NULL,
            detail_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS l4_contracts_v133 (
            contract_id TEXT PRIMARY KEY,
            source_ref TEXT NOT NULL,
            domain TEXT NOT NULL,
            target_variable TEXT NOT NULL,
            symbolic_equation TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            attachment_status TEXT NOT NULL,
            authentic_conditions_json TEXT NOT NULL,
            ce_applicable_executed INTEGER NOT NULL,
            ce_applicable_passed INTEGER NOT NULL,
            ce_not_applicable_skipped INTEGER NOT NULL,
            contract_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'ACTIVE'
        );
        CREATE TABLE IF NOT EXISTS chains_v133 (
            chain_id TEXT PRIMARY KEY,
            chain_state TEXT NOT NULL,
            hop_count INTEGER NOT NULL,
            contracts_json TEXT NOT NULL,
            bridge_variable TEXT NOT NULL,
            input_variables_json TEXT NOT NULL,
            output_variable TEXT NOT NULL,
            effective_trees_json TEXT NOT NULL,
            attachment_status TEXT NOT NULL,
            cross_tree INTEGER NOT NULL,
            regime_check TEXT NOT NULL,
            joint_hypotheses_json TEXT NOT NULL,
            e2e_final_value REAL,
            e2e_final_unit TEXT,
            status TEXT NOT NULL DEFAULT 'ACTIVE'
        );
        CREATE TABLE IF NOT EXISTS chain_rejections_v133 (
            chain_id TEXT PRIMARY KEY,
            contracts_json TEXT NOT NULL,
            reason_code TEXT NOT NULL,
            detail TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS checkpoints_v133 (
            checkpoint_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            stage_name TEXT NOT NULL,
            batch_index INTEGER NOT NULL,
            items_in_batch INTEGER NOT NULL,
            pending_remaining INTEGER NOT NULL,
            checkpoint_sha256 TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS invalidation_log_v133 (
            event_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            old_version_sha256 TEXT NOT NULL,
            new_version_sha256 TEXT NOT NULL,
            reason TEXT NOT NULL,
            invalidated_contracts_json TEXT NOT NULL,
            invalidated_chains_json TEXT NOT NULL,
            requeued_units_count INTEGER NOT NULL,
            preserved_unrelated_count INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v133_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_cog133_kind ON cognitive_knowledge_v133(knowledge_kind);
        CREATE INDEX IF NOT EXISTS idx_cog133_src ON cognitive_knowledge_v133(source_id);
        """
    )


def run_v133_continuous_cognitive_loop(
    *,
    v133_db_path: str | Path = DEFAULT_V133_DB_PATH,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    force_reset: bool = False,
    resume: bool = False,
    max_stages: int | None = None,
) -> dict[str, Any]:
    """Run the resumable, source-versioned V1.33 continuous cognitive acquisition & spreading loop.

    Stages (each atomically checkpointed with SHA-256 so `max_stages=2` pauses cleanly and `resume=True` finishes!):
      Stage 1: Graph-scale 34-tree cognitive spreading + generic sense extraction (unit-inferred bounds stripped!)
      Stage 2: Ventilation of all 980 `CODE_OR_OCR_NOISE` fragments + salvaging text/concept & equation items
      Stage 3: Deepening of 49 implicit + 180 L2 + 26 L3 clauses (multi-branch isolation + authentic conditions + applicable-only CE counting)
      Stage 4: Uncapped persistent cross-tree chains with quantity_kind + context/regime + joint-hypotheses + Anti-Ouroboros checks
    """
    t0 = time.perf_counter()
    out_path = Path(v133_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(out_path))
    _init_v133_schema(conn)

    try:
        if force_reset:
            for tbl in (
                "source_registry_v133", "cognitive_knowledge_v133", "noise_ventilation_v133",
                "implicit_deepening_v133", "l4_contracts_v133", "chains_v133",
                "chain_rejections_v133", "checkpoints_v133", "invalidation_log_v133", "v133_meta",
            ):
                conn.execute(f"DELETE FROM {tbl}")
            conn.commit()
        elif not resume:
            row = conn.execute("SELECT value FROM v133_meta WHERE key='summary_json'").fetchone()
            if row:
                return json.loads(row[0])

        done_stages = {
            r[0] for r in conn.execute("SELECT DISTINCT stage_name FROM checkpoints_v133").fetchall()
        }
        stages_run_this_call = 0

        def _record_checkpoint(stage_name: str, batch_idx: int, items: int, pending: int, payload_sig: str) -> None:
            sha = _sha256(f"{stage_name}|{batch_idx}|{items}|{pending}|{payload_sig}")
            conn.execute(
                "INSERT INTO checkpoints_v133(stage_name, batch_index, items_in_batch, pending_remaining, checkpoint_sha256, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (stage_name, batch_idx, items, pending, sha, utc_now()),
            )
            conn.commit()

        # STAGE 1: 34-Tree Cognitive Spreading + Generic Senses
        if "STAGE_1_MULTITREE_SPREAD" not in done_stages and (max_stages is None or stages_run_this_call < max_stages):
            units, spread_stats = spread_cognitive_patrimony_all_34_trees_v133(canonical_db_path=canonical_db_path)
            senses, _, sense_stats = extract_generic_senses_v133(canonical_db_path=canonical_db_path)

            conn.executemany(
                """
                INSERT OR REPLACE INTO cognitive_knowledge_v133
                (unit_id, knowledge_kind, source_id, source_version_sha256, title, domain, language,
                 source_text_verbatim, quote_sha256, interpretation_rule_id, deduction_derived,
                 conditions_json, oppositions_json, effective_tree_ids_json, effective_tax_ids_json,
                 attachment_status, provenance_tier, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
                """,
                [
                    (
                        u.unit_id, u.knowledge_kind, u.source_id, u.source_version_sha256, u.title, u.domain,
                        u.language, u.source_text_verbatim, u.quote_sha256, u.interpretation_rule_id,
                        u.deduction_derived, json.dumps(list(u.conditions), ensure_ascii=False),
                        json.dumps(list(u.oppositions_or_limits), ensure_ascii=False),
                        json.dumps(list(u.effective_tree_ids), ensure_ascii=False),
                        json.dumps(list(u.effective_tax_ids), ensure_ascii=False),
                        u.attachment_status, u.provenance_tier,
                    )
                    for u in units
                ],
            )
            now_ts = utc_now()
            for sid, meta in spread_stats["sources_scanned"].items():
                conn.execute(
                    "INSERT OR REPLACE INTO source_registry_v133(source_id, source_version_sha256, rows_ingested, last_scanned_at) VALUES (?, ?, ?, ?)",
                    (sid, meta["version_sha256"], int(meta.get("rows_ingested") or meta.get("rows_scanned") or 0), now_ts),
                )
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('spread_stats_json', ?)", (json.dumps(spread_stats, ensure_ascii=False),))
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('sense_stats_json', ?)", (json.dumps(sense_stats, ensure_ascii=False),))
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('senses_v133_json', ?)", (json.dumps([asdict(s) for s in senses], ensure_ascii=False),))
            _record_checkpoint("STAGE_1_MULTITREE_SPREAD", 1, len(units), 3, f"u={len(units)}|s={len(senses)}")
            done_stages.add("STAGE_1_MULTITREE_SPREAD")
            stages_run_this_call += 1

        # STAGE 2: 980 Noise Ventilation + Salvaging Recoverable Concepts/Text into cognitive_knowledge_v133
        if "STAGE_2_NOISE_VENTILATION" not in done_stages and (max_stages is None or stages_run_this_call < max_stages):
            noise_rows, noise_counts = ventilate_980_noise_fragments_v133(v132_db_path=v132_db_path)
            conn.executemany(
                """
                INSERT OR REPLACE INTO noise_ventilation_v133
                (candidate_id, source_ref, noise_sub_bucket, raw_expression, recovered_equation, effective_tree_ids_json, reason)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        r["candidate_id"], r["source_ref"], r["noise_sub_bucket"], r["raw_expression"],
                        r["recovered_equation"], json.dumps(r["effective_tree_ids"], ensure_ascii=False), r["reason"],
                    )
                    for r in noise_rows
                ],
            )
            # Salvage RECOVERABLE_TEXT_OR_CONCEPT_FRAGMENT items directly into cognitive_knowledge_v133!
            salvaged_text_cnt = 0
            for r in noise_rows:
                if r["noise_sub_bucket"] == NOISE_RECOVERABLE_TEXT:
                    qsha = _sha256(f"{r['source_ref']}|{r['raw_expression']}")
                    uid = "cog133_salv_" + qsha[:14]
                    et = r["effective_tree_ids"]
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO cognitive_knowledge_v133
                        (unit_id, knowledge_kind, source_id, source_version_sha256, title, domain, language,
                         source_text_verbatim, quote_sha256, interpretation_rule_id, deduction_derived,
                         conditions_json, oppositions_json, effective_tree_ids_json, effective_tax_ids_json,
                         attachment_status, provenance_tier, status)
                        VALUES (?, 'CONCEPT', ?, ?, ?, ?, 'bilingual_or_symbolic', ?, ?, 'NOISE_VENTILATION_SALVAGED_TEXT', ?, '[]', '[]', ?, ?, ?, 'SOURCE_CORROBORATED', 'ACTIVE')
                        """,
                        (
                            uid, r["source_ref"], _sha256(f"salv|{qsha}"), r["title"] or r["candidate_id"],
                            r["domain_hint"], r["raw_expression"], qsha, r["reason"],
                            json.dumps(et, ensure_ascii=False), json.dumps(r["effective_tax_ids"], ensure_ascii=False),
                            "VERIFIED_TREE34_ATTACHED" if et else "UNATTACHED_TREE34",
                        ),
                    )
                    salvaged_text_cnt += 1
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('noise_counts_json', ?)", (json.dumps({**noise_counts, "salvaged_into_cognitive_knowledge": salvaged_text_cnt}, ensure_ascii=False),))
            _record_checkpoint("STAGE_2_NOISE_VENTILATION", 2, len(noise_rows), 2, json.dumps(noise_counts, sort_keys=True))
            done_stages.add("STAGE_2_NOISE_VENTILATION")
            stages_run_this_call += 1

        # STAGE 3: Implicit Multi-Branch Isolation (49) + L2/L3 Authentic Deepening (180 + 26)
        if "STAGE_3_IMPLICIT_AND_L2_DEEPENING" not in done_stages and (max_stages is None or stages_run_this_call < max_stages):
            row_s = conn.execute("SELECT value FROM v133_meta WHERE key='senses_v133_json'").fetchone()
            senses_dicts = json.loads(row_s[0]) if row_s else []
            lex_by_sym: dict[str, list[ExtractedSenseV132]] = {}
            for sd in senses_dicts:
                s_obj = ExtractedSenseV132(
                    sense_id=sd["sense_id"], symbol=sd["symbol"], canonical_alias=sd["canonical_alias"],
                    domain=sd["domain"], quantity_name=sd["quantity_name"], quantity_kind=sd["quantity_kind"],
                    unit_si=sd["unit_si"], sign_domain=sd["sign_domain"],
                    source_attested_bound=sd["source_attested_bound"], parameter_role=sd["parameter_role"],
                    origin_tier=sd["origin_tier"], source_id=sd["source_id"], exact_quote=sd["exact_quote"],
                    quote_sha256=sd["quote_sha256"],
                    hypotheses_from_source=tuple(sd["hypotheses_from_source"]),
                    domain_of_definition=sd["domain_of_definition"],
                    context_keywords=tuple(sd["context_keywords"]),
                    effective_tree_ids=tuple(sd["effective_tree_ids"]),
                    constant_value=sd.get("constant_value"), constant_scope=sd.get("constant_scope"),
                )
                lex_by_sym.setdefault(s_obj.symbol, []).append(s_obj)

            rec_noise_eqs = [
                {
                    "candidate_id": r[0], "source_ref": r[1], "raw_expression": r[2],
                    "recovered_equation": r[3], "effective_tree_ids": _safe_json(r[4], []),
                }
                for r in conn.execute(
                    "SELECT candidate_id, source_ref, raw_expression, recovered_equation, effective_tree_ids_json FROM noise_ventilation_v133 WHERE noise_sub_bucket=?",
                    (NOISE_RECOVERABLE_EQUATION,),
                ).fetchall()
            ]
            base_ops = load_all_operational_contracts_v132(v132_db_path=v132_db_path)
            existing_sigs = {_alg_sig(c) for c in base_ops}

            deep_res = deepen_implicit_l2_l3_and_recovered_v133(
                lexicon_by_symbol=lex_by_sym,
                recovered_noise_equations=rec_noise_eqs,
                v132_db_path=v132_db_path,
                canonical_db_path=canonical_db_path,
                existing_signatures=existing_sigs,
            )

            conn.executemany(
                "INSERT OR REPLACE INTO implicit_deepening_v133(candidate_id, source_ref, classification, raw_expression, status, detail_json) VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (
                        ir["candidate_id"], ir["source_ref"], ir["classification"], ir["raw_expression"],
                        ir["status"], json.dumps(ir, ensure_ascii=False),
                    )
                    for ir in deep_res["implicit_and_salvaged_records"]
                ],
            )
            for c, meta in zip(deep_res["new_l4_contracts"], deep_res["new_l4_meta"]):
                conn.execute(
                    """
                    INSERT OR REPLACE INTO l4_contracts_v133
                    (contract_id, source_ref, domain, target_variable, symbolic_equation, effective_tree_ids_json,
                     attachment_status, authentic_conditions_json, ce_applicable_executed, ce_applicable_passed,
                     ce_not_applicable_skipped, contract_json, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
                    """,
                    (
                        c.contract_id, meta["source_ref"], c.domain, c.target_variable, c.symbolic_equation,
                        json.dumps(meta["effective_trees"], ensure_ascii=False), meta["attachment_status"],
                        json.dumps(meta["authentic_conditions"], ensure_ascii=False),
                        meta["counterexamples_applicable_executed"], meta["counterexamples_applicable_passed"],
                        meta["counterexamples_not_applicable_skipped"],
                        json.dumps(asdict(c), ensure_ascii=False),
                    ),
                )
            deep_summary = {
                "world_physique_differential_support": deep_res["world_physique_differential_support"],
                "implicit_and_salvaged_count": deep_res["implicit_and_salvaged_count"],
                "l2_l3_audited_count": deep_res["l2_l3_audited_count"],
                "l2_l3_outcomes": deep_res["l2_l3_outcomes"],
                "new_l4_contracts_v133_count": len(deep_res["new_l4_contracts"]),
                "new_l4_meta": deep_res["new_l4_meta"],
            }
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('deepening_summary_json', ?)", (json.dumps(deep_summary, ensure_ascii=False),))
            _record_checkpoint("STAGE_3_IMPLICIT_AND_L2_DEEPENING", 3, deep_res["l2_l3_audited_count"] + deep_res["implicit_and_salvaged_count"], 1, f"l4={len(deep_res['new_l4_contracts'])}")
            done_stages.add("STAGE_3_IMPLICIT_AND_L2_DEEPENING")
            stages_run_this_call += 1

        # STAGE 4: Uncapped Persistent Cross-Tree Chains with Quantity + Context + Regime + Joint Hypotheses + Anti-Ouroboros
        if "STAGE_4_UNCAPPED_CHAINS" not in done_stages and (max_stages is None or stages_run_this_call < max_stages):
            all_ops = load_all_operational_contracts_v133(v133_db_path=out_path, v132_db_path=v132_db_path)
            ch_res = build_uncapped_cross_tree_chains_v133(all_ops, batch_size=40)

            e2e_by_id = {c["chain_id"]: c for c in ch_res["executed_end_to_end"]}
            conn.executemany(
                """
                INSERT OR REPLACE INTO chains_v133
                (chain_id, chain_state, hop_count, contracts_json, bridge_variable, input_variables_json,
                 output_variable, effective_trees_json, attachment_status, cross_tree, regime_check,
                 joint_hypotheses_json, e2e_final_value, e2e_final_unit, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
                """,
                [
                    (
                        c["chain_id"],
                        e2e_by_id[c["chain_id"]]["chain_state"] if c["chain_id"] in e2e_by_id else c["chain_state"],
                        c["hop_count"],
                        json.dumps(c["contracts"]),
                        c["bridge_variable"],
                        json.dumps(c["input_variables"]),
                        c["output_variable"],
                        json.dumps(c["effective_trees"]),
                        c["attachment_status"],
                        1 if c["cross_tree"] else 0,
                        c["regime_check"],
                        json.dumps(c["joint_hypotheses"], ensure_ascii=False),
                        e2e_by_id[c["chain_id"]]["e2e_final_value"] if c["chain_id"] in e2e_by_id else None,
                        e2e_by_id[c["chain_id"]]["e2e_final_unit"] if c["chain_id"] in e2e_by_id else None,
                    )
                    for c in ch_res["composed_verified"]
                ],
            )
            conn.executemany(
                "INSERT OR REPLACE INTO chain_rejections_v133(chain_id, contracts_json, reason_code, detail) VALUES (?, ?, ?, ?)",
                [(r["chain_id"], json.dumps(r["contracts"]), r["reason_code"], r["detail"]) for r in ch_res["rejections"]],
            )
            conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('chains_counts_json', ?)", (json.dumps(ch_res["counts"], ensure_ascii=False),))
            _record_checkpoint("STAGE_4_UNCAPPED_CHAINS", 4, ch_res["counts"]["chain_composed_verified_total"], 0, json.dumps(ch_res["counts"], sort_keys=True))
            done_stages.add("STAGE_4_UNCAPPED_CHAINS")
            stages_run_this_call += 1

        # Build comprehensive ventilated summary
        all_4_done = len(done_stages) >= 4
        pending_stages = max(0, 4 - len(done_stages))
        cog_total = conn.execute("SELECT COUNT(*) FROM cognitive_knowledge_v133 WHERE status='ACTIVE'").fetchone()[0]
        by_kind = {r[0]: r[1] for r in conn.execute("SELECT knowledge_kind, COUNT(*) FROM cognitive_knowledge_v133 WHERE status='ACTIVE' GROUP BY knowledge_kind ORDER BY COUNT(*) DESC").fetchall()}
        by_tree: dict[str, int] = {}
        unattached_cog = 0
        for (tj, att) in conn.execute("SELECT effective_tree_ids_json, attachment_status FROM cognitive_knowledge_v133 WHERE status='ACTIVE'"):
            if att == "UNATTACHED_TREE34":
                unattached_cog += 1
            for t in _safe_json(tj, []):
                by_tree[t] = by_tree.get(t, 0) + 1

        def _meta(k: str, default: Any) -> Any:
            r = conn.execute("SELECT value FROM v133_meta WHERE key=?", (k,)).fetchone()
            return json.loads(r[0]) if r else default

        checkpoints = [
            {"seq": r[0], "stage": r[1], "batch": r[2], "items": r[3], "pending": r[4], "sha256": r[5][:16]}
            for r in conn.execute("SELECT checkpoint_seq, stage_name, batch_index, items_in_batch, pending_remaining, checkpoint_sha256 FROM checkpoints_v133 ORDER BY checkpoint_seq").fetchall()
        ]
        l4_v133_cnt = conn.execute("SELECT COUNT(*) FROM l4_contracts_v133 WHERE status='ACTIVE'").fetchone()[0]
        all_ops_now = load_all_operational_contracts_v133(v133_db_path=out_path, v132_db_path=v132_db_path) if all_4_done else []
        invalidation_cnt = conn.execute("SELECT COUNT(*) FROM invalidation_log_v133").fetchone()[0]

        try:
            rel_db = str(out_path.relative_to(ROOT)).replace("\\", "/")
        except ValueError:
            rel_db = out_path.name

        summary = {
            "status": "OK",
            "version": "1.33",
            "timestamp": utc_now(),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
            "queue_status": "QUEUE_DRAINED_CURRENT_BATCH_SCOPE" if all_4_done else "PAUSED_AT_CHECKPOINT",
            "patrimony_honesty_note": "Une file courante vide ne signifie PAS que les 208 346 nœuds du patrimoine sont intégralement assimilés.",
            "patrimony_total_canonical_nodes": 208346,
            "patrimony_active_cognitive_units_v133": cog_total,
            "patrimony_assimilation_coverage_pct": round(100.0 * cog_total / 208346.0, 3),
            "stages_completed": sorted(done_stages),
            "pending_stages_remaining": pending_stages,
            "total_checkpoints_persisted": len(checkpoints),
            "checkpoints_history": checkpoints,
            "derived_db_path": rel_db,
            "trees_covered_count": len(by_tree),
            "ventilated_by_effective_tree34": dict(sorted(by_tree.items())),
            "unattached_tree34_honest_count": unattached_cog,
            "cognitive_units_by_kind": by_kind,
            "generic_senses_stats": _meta("sense_stats_json", {}),
            "noise_980_ventilation": _meta("noise_counts_json", {}),
            "implicit_and_l2_deepening": _meta("deepening_summary_json", {}),
            "l4_new_contracts_v133_count": l4_v133_cnt,
            "total_operational_contracts_v129_to_v133": len(all_ops_now) if all_ops_now else (53 + l4_v133_cnt),
            "chains_v133_counts": _meta("chains_counts_json", {}),
            "source_registry_count": conn.execute("SELECT COUNT(*) FROM source_registry_v133").fetchone()[0],
            "invalidation_events_count": invalidation_cnt,
            "governance": {
                "canonical_db_mutated": False,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "kx108_authority": "UNCHANGED",
                "unit_inferred_bounds_removed": True,
                "fixed_chain_cap_removed": True,
                "applicable_only_counterexamples_counted": True,
            },
        }
        conn.execute("INSERT OR REPLACE INTO v133_meta(key, value) VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        conn.commit()
        return summary
    finally:
        conn.close()


def apply_source_delta_and_invalidate_v133(
    *,
    source_id: str,
    new_version_sha256: str,
    reason: str,
    v133_db_path: str | Path = DEFAULT_V133_DB_PATH,
) -> dict[str, Any]:
    """V1.33 Section 6: Genuine targeted re-qualification & derivation invalidation on source change!

    When a source's version SHA-256, sense, constraint, or relation changes:
      - Marks ONLY impacted contracts (`source_ref == source_id` or provenance referencing `source_id`)
        as `INVALIDATED_PREMISE_CHANGED`,
      - Cascades invalidation ONLY to chains in `chains_v133` that depend on an invalidated contract,
      - Re-queues impacted cognitive units (`status = 'REQUEUED_SOURCE_CHANGED'`),
      - Preserves ALL unrelated contracts, chains, and cognitive units untouched,
      - Logs a full SHA-256-auditable record in `invalidation_log_v133` (ZERO canonical DB mutation!).
    """
    p = Path(v133_db_path).resolve()
    conn = sqlite3.connect(str(p))
    _init_v133_schema(conn)
    try:
        row_reg = conn.execute("SELECT source_version_sha256 FROM source_registry_v133 WHERE source_id=?", (source_id,)).fetchone()
        old_sha = row_reg[0] if row_reg else "UNREGISTERED_PREVIOUS"

        # 1. Identify affected L4 contracts
        inv_contracts: list[str] = []
        for (cid, sref, cjson) in conn.execute("SELECT contract_id, source_ref, contract_json FROM l4_contracts_v133 WHERE status='ACTIVE'"):
            if sref == source_id or source_id in cjson:
                inv_contracts.append(cid)
                conn.execute("UPDATE l4_contracts_v133 SET status='INVALIDATED_PREMISE_CHANGED' WHERE contract_id=?", (cid,))

        # 2. Cascade invalidation ONLY to dependent chains
        inv_chains: list[str] = []
        if inv_contracts:
            inv_set = set(inv_contracts)
            for (chid, cjs) in conn.execute("SELECT chain_id, contracts_json FROM chains_v133 WHERE status='ACTIVE'"):
                hops = _safe_json(cjs, [])
                if any(h in inv_set for h in hops):
                    inv_chains.append(chid)
                    conn.execute("UPDATE chains_v133 SET status='INVALIDATED_PREMISE_CHANGED' WHERE chain_id=?", (chid,))

        # 3. Re-queue ONLY affected cognitive units
        cur_u = conn.execute("UPDATE cognitive_knowledge_v133 SET status='REQUEUED_SOURCE_CHANGED' WHERE source_id=? AND status='ACTIVE'", (source_id,))
        requeued_u = cur_u.rowcount
        preserved_u = conn.execute("SELECT COUNT(*) FROM cognitive_knowledge_v133 WHERE status='ACTIVE'").fetchone()[0]

        # 4. Update source registry & write audit event
        now_ts = utc_now()
        conn.execute(
            "INSERT OR REPLACE INTO source_registry_v133(source_id, source_version_sha256, rows_ingested, last_scanned_at) VALUES (?, ?, ?, ?)",
            (source_id, new_version_sha256, requeued_u, now_ts),
        )
        ev_id = "inv133_" + _sha256(f"{source_id}|{old_sha}|{new_version_sha256}|{now_ts}")[:14]
        conn.execute(
            """
            INSERT INTO invalidation_log_v133
            (event_id, source_id, old_version_sha256, new_version_sha256, reason,
             invalidated_contracts_json, invalidated_chains_json, requeued_units_count,
             preserved_unrelated_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ev_id, source_id, old_sha, new_version_sha256, reason,
                json.dumps(inv_contracts), json.dumps(inv_chains), requeued_u, preserved_u, now_ts,
            ),
        )
        conn.commit()
        return {
            "status": "TARGETED_INVALIDATION_APPLIED",
            "event_id": ev_id,
            "source_id": source_id,
            "old_version_sha256": old_sha,
            "new_version_sha256": new_version_sha256,
            "invalidated_contracts": inv_contracts,
            "invalidated_chains": inv_chains,
            "requeued_units_count": requeued_u,
            "preserved_unrelated_units_count": preserved_u,
            "canonical_db_mutated": False,
        }
    finally:
        conn.close()


def load_l4_contracts_v133(*, v133_db_path: str | Path = DEFAULT_V133_DB_PATH) -> list[ExecutableRelationContractV129]:
    p = Path(v133_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        out: list[ExecutableRelationContractV129] = []
        for (cj,) in db.execute("SELECT contract_json FROM l4_contracts_v133 WHERE status='ACTIVE' ORDER BY contract_id"):
            d = json.loads(cj)
            out.append(
                ExecutableRelationContractV129(
                    contract_id=d["contract_id"], canonical_node_id=d["canonical_node_id"],
                    source_rel_id=d["source_rel_id"], label=d["label"], domain=d["domain"],
                    tree_ids=tuple(d["tree_ids"]), relation_kind=d["relation_kind"],
                    validity_class=d["validity_class"], target_variable=d["target_variable"],
                    input_variables=tuple(d["input_variables"]), symbolic_equation=d["symbolic_equation"],
                    variable_units=dict(d["variable_units"]), variable_bounds=dict(d["variable_bounds"]),
                    constants=dict(d.get("constants") or {}), constant_units=dict(d.get("constant_units") or {}),
                    hypotheses=tuple(d.get("hypotheses") or ()), limits=tuple(d.get("limits") or ()),
                    inversion_conditions=tuple(d.get("inversion_conditions") or ()),
                    invariants_required=tuple(d.get("invariants_required") or ()),
                    forbidden_regime_keywords=tuple(d.get("forbidden_regime_keywords") or ()),
                    keywords=tuple(d.get("keywords") or ()),
                    brody_native_domain=d.get("brody_native_domain"),
                    provenance=d.get("provenance", ""),
                )
            )
        return out
    finally:
        db.close()


def load_all_operational_contracts_v133(
    *,
    v133_db_path: str | Path = DEFAULT_V133_DB_PATH,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    l4_133 = load_l4_contracts_v133(v133_db_path=v133_db_path)
    sigs_133 = {_alg_sig(c) for c in l4_133}
    base = load_all_operational_contracts_v132(v132_db_path=v132_db_path)
    return l4_133 + [c for c in base if _alg_sig(c) not in sigs_133]


def get_v133_cognitive_summary(
    *,
    v133_db_path: str | Path = DEFAULT_V133_DB_PATH,
    proof_path: str | Path = DEFAULT_V133_PROOF_PATH,
) -> dict[str, Any]:
    p = Path(v133_db_path).resolve()
    if not p.is_file():
        return {"status": "V133_COGNITIVE_SPREADING_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v133_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V133_SUMMARY_MISSING"}
    finally:
        db.close()
    pp = Path(proof_path)
    if pp.is_file():
        try:
            proof = json.loads(pp.read_text(encoding="utf-8"))
            summary["blind_qualification_available"] = True
            summary["blind_qualification_summary"] = proof.get("summary")
            summary["blind_qualification_cases"] = proof.get("cases", [])
        except Exception:
            summary["blind_qualification_available"] = False
    else:
        summary["blind_qualification_available"] = False
    return summary

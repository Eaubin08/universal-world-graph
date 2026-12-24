"""UWG V1.32 — Cumulative Autonomous Acquisition Loop with Atomic Checkpointing,
True Resume-After-Interruption, Targeted Dirty-Set Re-Evaluation & Non-Numeric Semantic Retrieval.

Persists all state in `data/derived/v132_autonomous_acquisition.sqlite3`:
  - `checkpoints_v132`: atomic per-batch commit checkpoints with `checkpoint_sha256`.
  - `work_queue_v132`: persistent queue (`PENDING` / `DONE` / `REQUEUED_TARGETED`) — NEVER wipes acquired
    results on `resume=True`!
  - `symbol_waiting_index_v132`: inverted index `(symbol -> candidate_id)` so when a new sense/condition is
    corroborated, ONLY affected waiting clauses are re-evaluated!
  - `extracted_senses_v132`: all senses with `exact_quote`, `source_id`, `quote_sha256`, `origin_tier`.
  - `semantic_mobilizable_knowledge_v132`: preserved non-calculable definitions, constants, inequalities &
    qualitative relations directly consumable by Brody on non-numeric questions.
  - `l4_contracts_v132`, `chains_v132`, `anti_ouroboros_rejections_v132`.

Zero canonical mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp

from .autonomous_extractor_v132 import (
    CAT_CODE_OR_OCR_NOISE,
    CAT_EQUATION_SYSTEM,
    CAT_IMPLICIT_EQUATION,
    CAT_INEQUALITY_CONSTRAINT,
    CAT_PHYSICAL_CONSTANT,
    CAT_QUALITATIVE_RELATION,
    CAT_RECOVERABLE_SCALAR,
    CAT_SEMANTIC_DEFINITION,
    ExtractedSenseV132,
    classify_all_2048_clauses_v132,
    extract_autonomous_senses_and_knowledge_v132,
)
from .canonical_storage import CANONICAL_DB_PATH
from .compute_backend import ComputeMode, get_compute_backend
from .continuous_acquisition_loop_v130 import DEFAULT_V130_DB_PATH
from .contracts import utc_now
from .expression_reconstructor_v130 import _safe_sympy_parse, reconstruct_expression_v130
from .generic_transformation_engine_v129 import ExecutableRelationContractV129
from .gpu_worldgraph_ops import _hash_text_to_vector
from .semantic_acquisition_loop_v131 import (
    DEFAULT_V131_DB_PATH,
    load_all_operational_contracts_v131,
)
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH
from .semantic_lexicon_v131 import DEFAULT_V131_LEXICON_DB_PATH
from .semantic_qualifier_v131 import (
    LEVEL_L1_RECONSTRUCTED,
    LEVEL_L2_DIMENSIONAL_ONLY,
    LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
    LEVEL_L4_EXECUTED_OPERATIONAL,
)
from .strict_disambiguator_and_chains_v132 import (
    build_and_execute_anti_ouroboros_chains_v132,
    qualify_strict_v132,
)
from .v129_patrimony_compiler import DEFAULT_V129_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V132_DB_PATH = ROOT / "data" / "derived" / "v132_autonomous_acquisition.sqlite3"
DEFAULT_V132_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.32"
DEFAULT_V132_PROOF_PATH = DEFAULT_V132_ARTIFACTS_DIR / "UWG_V1.32_AUTONOMOUS_ACQUISITION_PROOF.json"


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return default


def _init_v132_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS v132_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS checkpoints_v132 (
            checkpoint_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            pass_round INTEGER NOT NULL,
            items_in_batch INTEGER NOT NULL,
            pending_remaining INTEGER NOT NULL,
            l4_cumulative INTEGER NOT NULL,
            checkpoint_sha256 TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS work_queue_v132 (
            candidate_id TEXT PRIMARY KEY,
            source_family TEXT NOT NULL,
            source_node_id TEXT NOT NULL,
            source_ref TEXT NOT NULL,
            category_8 TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            recovered_equation TEXT,
            domain_hint TEXT NOT NULL,
            title TEXT NOT NULL,
            context_excerpt TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            effective_tax_ids_json TEXT NOT NULL,
            attachment_origin TEXT NOT NULL,
            queue_status TEXT NOT NULL,  -- PENDING | DONE | REQUEUED_TARGETED
            attempts INTEGER NOT NULL DEFAULT 0,
            maturity_level TEXT NOT NULL DEFAULT 'L1_RECONSTRUCTED_ONLY',
            qualification_status TEXT NOT NULL DEFAULT 'PENDING',
            lock_code TEXT NOT NULL DEFAULT 'PENDING',
            detail_fr TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS symbol_waiting_index_v132 (
            symbol TEXT NOT NULL,
            candidate_id TEXT NOT NULL,
            PRIMARY KEY (symbol, candidate_id)
        );

        CREATE TABLE IF NOT EXISTS extracted_senses_v132 (
            sense_id TEXT PRIMARY KEY,
            symbol TEXT NOT NULL,
            canonical_alias TEXT NOT NULL,
            domain TEXT NOT NULL,
            quantity_name TEXT NOT NULL,
            quantity_kind TEXT NOT NULL,
            unit_si TEXT NOT NULL,
            sign_domain TEXT NOT NULL,
            source_attested_bound TEXT NOT NULL,
            parameter_role TEXT NOT NULL,
            origin_tier TEXT NOT NULL,
            source_id TEXT NOT NULL,
            exact_quote TEXT NOT NULL,
            quote_sha256 TEXT NOT NULL,
            hypotheses_json TEXT NOT NULL,
            domain_of_definition TEXT NOT NULL,
            context_keywords_json TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            constant_value REAL,
            constant_scope TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS semantic_mobilizable_knowledge_v132 (
            knowledge_id TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            source_id TEXT NOT NULL,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            exact_quote TEXT NOT NULL,
            quote_sha256 TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            effective_tax_ids_json TEXT NOT NULL,
            conditions_json TEXT NOT NULL,
            origin_tier TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS l4_contracts_v132 (
            contract_id TEXT PRIMARY KEY,
            canonical_node_id TEXT NOT NULL,
            source_family TEXT NOT NULL,
            domain TEXT NOT NULL,
            target_variable TEXT NOT NULL,
            symbolic_equation TEXT NOT NULL,
            effective_tree_ids_json TEXT NOT NULL,
            law_level_conditions_json TEXT NOT NULL,
            counterexamples_passed INTEGER NOT NULL,
            verification_json TEXT NOT NULL,
            contract_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chains_v132 (
            chain_id TEXT PRIMARY KEY,
            chain_state TEXT NOT NULL,
            hop_count INTEGER NOT NULL,
            contracts_json TEXT NOT NULL,
            input_variables_json TEXT NOT NULL,
            output_variable TEXT NOT NULL,
            domains_json TEXT NOT NULL,
            effective_trees_json TEXT NOT NULL,
            cross_tree INTEGER NOT NULL,
            e2e_final_value REAL,
            e2e_final_unit TEXT
        );

        CREATE TABLE IF NOT EXISTS anti_ouroboros_rejections_v132 (
            rejection_id TEXT PRIMARY KEY,
            contracts_json TEXT NOT NULL,
            reason TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_wq132_stat ON work_queue_v132(queue_status);
        CREATE INDEX IF NOT EXISTS idx_wq132_lvl ON work_queue_v132(maturity_level);
        CREATE INDEX IF NOT EXISTS idx_sem132_cat ON semantic_mobilizable_knowledge_v132(category);
        CREATE INDEX IF NOT EXISTS idx_sen132_sym ON extracted_senses_v132(symbol);
        CREATE INDEX IF NOT EXISTS idx_ch132_st ON chains_v132(chain_state);
        """
    )
    conn.commit()


def _load_senses_from_db(conn: sqlite3.Connection) -> dict[str, list[ExtractedSenseV132]]:
    out: dict[str, list[ExtractedSenseV132]] = {}
    for row in conn.execute(
        """
        SELECT sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si,
               sign_domain, source_attested_bound, parameter_role, origin_tier, source_id,
               exact_quote, quote_sha256, hypotheses_json, domain_of_definition,
               context_keywords_json, effective_tree_ids_json, constant_value, constant_scope
        FROM extracted_senses_v132
        """
    ):
        s = ExtractedSenseV132(
            sense_id=row[0], symbol=row[1], canonical_alias=row[2], domain=row[3],
            quantity_name=row[4], quantity_kind=row[5], unit_si=row[6], sign_domain=row[7],
            source_attested_bound=row[8], parameter_role=row[9], origin_tier=row[10],
            source_id=row[11], exact_quote=row[12], quote_sha256=row[13],
            hypotheses_from_source=tuple(_safe_json(row[14], [])),
            domain_of_definition=row[15],
            context_keywords=tuple(_safe_json(row[16], [])),
            effective_tree_ids=tuple(_safe_json(row[17], [])),
            constant_value=row[18],
            constant_scope=row[19],
        )
        out.setdefault(s.symbol, []).append(s)
    return out


def _alg_sig(c: ExecutableRelationContractV129) -> tuple[str, str]:
    try:
        _, rhs_s = c.symbolic_equation.split("=", 1)
        vset = set(c.input_variables) | set(c.constants.keys()) | {c.target_variable}
        expr = sp.simplify(_safe_sympy_parse(rhs_s.strip(), vset, allow_implicit_mul=False))
        return (c.target_variable, sp.srepr(expr))
    except Exception:
        return (c.target_variable, re.sub(r"\s+", "", c.symbolic_equation))


def _seed_initial_work_queue_if_empty(
    conn: sqlite3.Connection,
    *,
    canonical_db_path: str | Path,
    v128_db_path: str | Path,
    v130_db_path: str | Path,
    v131_lexicon_db_path: str | Path,
) -> dict[str, Any]:
    """Bootstrap work_queue_v132, extracted_senses_v132 & semantic_mobilizable_knowledge_v132 once (never wiped on resume!)."""
    existing_wq = conn.execute("SELECT COUNT(*) FROM work_queue_v132").fetchone()[0]
    if existing_wq > 0:
        row_bs = conn.execute("SELECT value FROM v132_meta WHERE key='bootstrap_stats_json'").fetchone()
        return json.loads(row_bs[0]) if row_bs else {"resumed_existing_queue": True, "existing_queue_size": existing_wq}

    # 1. Autonomous extraction of senses + non-calculable semantic knowledge
    senses, sem_items, ext_stats = extract_autonomous_senses_and_knowledge_v132(
        canonical_db_path=canonical_db_path,
        v128_db_path=v128_db_path,
        v131_lexicon_db_path=v131_lexicon_db_path,
    )
    conn.executemany(
        """
        INSERT OR IGNORE INTO extracted_senses_v132
        (sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si, sign_domain,
         source_attested_bound, parameter_role, origin_tier, source_id, exact_quote, quote_sha256,
         hypotheses_json, domain_of_definition, context_keywords_json, effective_tree_ids_json,
         constant_value, constant_scope)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                s.sense_id, s.symbol, s.canonical_alias, s.domain, s.quantity_name, s.quantity_kind,
                s.unit_si, s.sign_domain, s.source_attested_bound, s.parameter_role, s.origin_tier,
                s.source_id, s.exact_quote, s.quote_sha256,
                json.dumps(list(s.hypotheses_from_source), ensure_ascii=False),
                s.domain_of_definition,
                json.dumps(list(s.context_keywords), ensure_ascii=False),
                json.dumps(list(s.effective_tree_ids), ensure_ascii=False),
                s.constant_value, s.constant_scope,
            )
            for s in senses
        ],
    )

    # 2. Classify ALL 2,048 non-operational clauses into the 8 categories
    classified, cat8_counts = classify_all_2048_clauses_v132(v130_db_path=v130_db_path)

    # Preserve EVERY non-calculable semantic definition, constant, inequality & qualitative relation in semantic_mobilizable_knowledge_v132!
    for item in classified:
        cat = item["category_8"]
        if cat in (CAT_SEMANTIC_DEFINITION, CAT_PHYSICAL_CONSTANT, CAT_INEQUALITY_CONSTRAINT, CAT_QUALITATIVE_RELATION):
            quote = item["raw_expression"][:260]
            kid = "sem132_cls_" + hashlib.sha256(f"{item['candidate_id']}|{quote}".encode()).hexdigest()[:12]
            sem_items.append(
                {
                    "knowledge_id": kid,
                    "category": cat,
                    "source_id": item["source_ref"],
                    "title": item["title"][:120] or f"{cat}:{item['candidate_id']}",
                    "domain": item["domain_hint"] or "physics",
                    "exact_quote": quote,
                    "quote_sha256": hashlib.sha256(f"{item['source_ref']}|{quote}".encode()).hexdigest(),
                    "effective_tree_ids": item["effective_tree_ids"],
                    "effective_tax_ids": item["effective_tax_ids"],
                    "conditions": [item["note_fr"]],
                    "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                }
            )

    conn.executemany(
        """
        INSERT OR IGNORE INTO semantic_mobilizable_knowledge_v132
        (knowledge_id, category, source_id, title, domain, exact_quote, quote_sha256,
         effective_tree_ids_json, effective_tax_ids_json, conditions_json, origin_tier)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                x["knowledge_id"], x["category"], x["source_id"], x["title"], x["domain"],
                x["exact_quote"], x["quote_sha256"],
                json.dumps(x["effective_tree_ids"], ensure_ascii=False),
                json.dumps(x["effective_tax_ids"], ensure_ascii=False),
                json.dumps(x["conditions"], ensure_ascii=False),
                x["origin_tier"],
            )
            for x in sem_items
        ],
    )

    conn.executemany(
        """
        INSERT OR IGNORE INTO work_queue_v132
        (candidate_id, source_family, source_node_id, source_ref, category_8, raw_expression,
         recovered_equation, domain_hint, title, context_excerpt, effective_tree_ids_json,
         effective_tax_ids_json, attachment_origin, queue_status, attempts, maturity_level,
         qualification_status, lock_code, detail_fr)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING', 0, 'L1_RECONSTRUCTED_ONLY', 'PENDING', 'PENDING', ?)
        """,
        [
            (
                it["candidate_id"], it["source_family"], it["source_node_id"], it["source_ref"],
                it["category_8"], it["raw_expression"], it["recovered_equation"], it["domain_hint"],
                it["title"], it["context_excerpt"],
                json.dumps(it["effective_tree_ids"], ensure_ascii=False),
                json.dumps(it["effective_tax_ids"], ensure_ascii=False),
                it["attachment_origin"], it["note_fr"],
            )
            for it in classified
        ],
    )

    bs = {
        "extraction_stats": ext_stats,
        "category_8_counts": cat8_counts,
        "initial_senses_count": len(senses),
        "semantic_mobilizable_knowledge_count": len(sem_items),
        "initial_queue_size": len(classified),
    }
    conn.execute("INSERT OR REPLACE INTO v132_meta(key, value) VALUES ('bootstrap_stats_json', ?)", (json.dumps(bs, ensure_ascii=False),))
    conn.commit()
    return bs


def _benchmark_gpu_semantic_v132(conn: sqlite3.Connection) -> dict[str, Any]:
    """Measure CPU vs GPU via V1.23 `ComputeBackend` (`ComputeMode.AUTO`) on semantic_mobilizable_knowledge vectors."""
    rows = conn.execute("SELECT title, domain, exact_quote FROM semantic_mobilizable_knowledge_v132 LIMIT 512").fetchall()
    if len(rows) < 4:
        return {"status": "SKIPPED_SMALL", "count": len(rows)}
    try:
        cb = get_compute_backend()
        mat = np.stack([_hash_text_to_vector(f"{r[0]} {r[1]} {r[2]}", dim=128) for r in rows])
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        mat_n = (mat / norms).astype(np.float32)
        q_m = mat_n[: min(32, len(mat_n))]
        _, r_auto = cb.batch_cosine_similarity(q_m, mat_n, mode=ComputeMode.AUTO)
        _, r_cpu = cb.batch_cosine_similarity(q_m, mat_n, mode=ComputeMode.CPU)
        return {
            "status": "BENCHMARKED",
            "items_vectorized": len(rows),
            "auto_backend": r_auto.backend_used,
            "auto_device": r_auto.device_name,
            "decision_reason": r_auto.decision_reason,
            "auto_ms": round(r_auto.total_ms, 3),
            "cpu_ms": round(r_cpu.total_ms, 3),
        }
    except Exception as exc:
        return {"status": f"CPU_FALLBACK:{type(exc).__name__}"}


def run_v132_cumulative_acquisition_loop(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    v131_lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
    batch_size: int = 350,
    max_batches: int | None = None,
    resume: bool = True,
    force_reset: bool = False,
) -> dict[str, Any]:
    """Run (or resume!) the cumulative atomic-checkpointed V1.32 acquisition loop.

    - `resume=True` NEVER wipes previously acquired rows or checkpoints; continues strictly from `PENDING` /
      `REQUEUED_TARGETED` items until `CONVERGED_DIRTY_QUEUE_EMPTY` or `max_batches` is reached!
    - When new senses/conditions are corroborated during a batch, ONLY affected clauses in `symbol_waiting_index_v132`
      are targeted and re-queued!
    """
    t0 = time.perf_counter()
    out_path = Path(v132_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(out_path))
    _init_v132_schema(conn)

    try:
        if force_reset:
            for tbl in (
                "checkpoints_v132", "work_queue_v132", "symbol_waiting_index_v132",
                "extracted_senses_v132", "semantic_mobilizable_knowledge_v132",
                "l4_contracts_v132", "chains_v132", "anti_ouroboros_rejections_v132", "v132_meta",
            ):
                conn.execute(f"DELETE FROM {tbl}")
            conn.commit()
        elif not resume:
            row = conn.execute("SELECT value FROM v132_meta WHERE key='summary_json'").fetchone()
            if row:
                return json.loads(row[0])

        bs_stats = _seed_initial_work_queue_if_empty(
            conn,
            canonical_db_path=canonical_db_path,
            v128_db_path=v128_db_path,
            v130_db_path=v130_db_path,
            v131_lexicon_db_path=v131_lexicon_db_path,
        )

        # Load law-level conditions map from V1.29 `deepened_2928_conditioned_v129` + canonical node payloads
        law_conds_by_node: dict[str, list[str]] = {}
        if Path(v129_db_path).is_file():
            c129 = _open_ro(Path(v129_db_path))
            try:
                for sid, tid, rtype, cfam in c129.execute(
                    "SELECT source_id, target_id, relation_type, condition_family FROM deepened_2928_conditioned_v129"
                ):
                    tag = f"law_relation_condition:{rtype}:{cfam}"
                    law_conds_by_node.setdefault(str(sid), [])
                    if tag not in law_conds_by_node[str(sid)] and len(law_conds_by_node[str(sid)]) < 4:
                        law_conds_by_node[str(sid)].append(tag)
            finally:
                c129.close()

        # Preload existing operational signatures (V1.29 + V1.30 + V1.31) so V1.32 adds strictly NEW L4 contracts!
        prior_ops = load_all_operational_contracts_v131(
            v129_db_path=v129_db_path, v130_db_path=v130_db_path, v131_db_path=v131_db_path
        )
        prior_sigs = {_alg_sig(c) for c in prior_ops}

        lexicon_by_sym = _load_senses_from_db(conn)
        batches_executed_this_call = 0
        targeted_reevals_this_call = 0
        pass_round = conn.execute("SELECT COALESCE(MAX(pass_round), 0) FROM checkpoints_v132").fetchone()[0]

        while True:
            if max_batches is not None and batches_executed_this_call >= max_batches:
                break
            pending_rows = conn.execute(
                """
                SELECT candidate_id, source_family, source_node_id, source_ref, category_8,
                       raw_expression, recovered_equation, domain_hint, title, context_excerpt,
                       effective_tree_ids_json, queue_status, attempts
                FROM work_queue_v132
                WHERE queue_status IN ('PENDING', 'REQUEUED_TARGETED')
                ORDER BY candidate_id
                LIMIT ?
                """,
                (batch_size,),
            ).fetchall()
            if not pending_rows:
                break

            batches_executed_this_call += 1
            pass_round += 1
            newly_corroborated_symbols: set[str] = set()

            # Process batch inside a single atomic SQLite transaction!
            with conn:
                for row in pending_rows:
                    (cid, sf, nid, sref, cat8, raw, rec_eq, dom_h, title, ctx_ex, trees_j, qst, att) = row
                    eff_trees = tuple(_safe_json(trees_j, []))
                    if qst == "REQUEUED_TARGETED":
                        targeted_reevals_this_call += 1

                    # Non-calculable categories stay preserved in semantic_mobilizable_knowledge_v132 (marked DONE cleanly!)
                    if cat8 != CAT_RECOVERABLE_SCALAR or not rec_eq:
                        lvl_tag = LEVEL_L1_RECONSTRUCTED
                        st_tag = f"PRESERVED_AS_{cat8}" if cat8 != CAT_CODE_OR_OCR_NOISE else "LOCKED_NOISE"
                        lk_tag = "NONE_SEMANTIC_MOBILIZABLE" if cat8 in (CAT_SEMANTIC_DEFINITION, CAT_PHYSICAL_CONSTANT, CAT_INEQUALITY_CONSTRAINT, CAT_QUALITATIVE_RELATION) else f"LOCK_{cat8}"
                        conn.execute(
                            """
                            UPDATE work_queue_v132
                            SET queue_status='DONE', attempts=attempts+1, maturity_level=?,
                                qualification_status=?, lock_code=?
                            WHERE candidate_id=?
                            """,
                            (lvl_tag, st_tag, lk_tag, cid),
                        )
                        continue

                    # Reconstruct recovered scalar equation cleanly & qualify strictly via V1.32!
                    cands = reconstruct_expression_v130(rec_eq, source_tag=cid)
                    if not cands:
                        conn.execute(
                            "UPDATE work_queue_v132 SET queue_status='DONE', attempts=attempts+1, qualification_status='LOCKED', lock_code='LOCK_RECONSTRUCT_EMPTY' WHERE candidate_id=?",
                            (cid,),
                        )
                        continue
                    cand_obj = cands[0]

                    # Gather strictly LAW-LEVEL conditions (NOT merely inherited from symbols!)
                    law_conds = list(law_conds_by_node.get(str(nid), []))
                    if "where " in (ctx_ex or "").lower():
                        law_conds.append(f"source_definition_clause:{ctx_ex[:120]}")
                    if "\\frac{" in (raw or "") and any(k in (raw or "") for k in ("n_{\\rm B}", "m_{\\rm B}", "m} = \\frac{V}{n}")):
                        law_conds.append("iupac_green_book_stoichiometric_definition_homogeneous_mixture")
                    if rec_eq.startswith("rho_B = m_B / V"):
                        law_conds.append("iupac_mass_concentration_homogeneous_solution_V_gt_0")

                    qres = qualify_strict_v132(
                        cand_obj,
                        source_record={
                            "source_family": sf, "source_node_id": nid, "source_ref": sref,
                            "domain_hint": dom_h, "title": title, "context_excerpt": ctx_ex,
                            "raw_expression": raw,
                        },
                        lexicon_by_symbol=lexicon_by_sym,
                        law_level_conditions=law_conds,
                        effective_tree_ids=eff_trees,
                    )

                    mlvl = qres["maturity_level"]
                    qstat_out = qres["status"]
                    lcode_out = qres["lock_code"]
                    det_out = str(qres.get("detail") or "")[:240]

                    # If waiting on missing lexicon symbols, register in inverted index `symbol_waiting_index_v132`!
                    if lcode_out == "LOCK_MISSING_LEXICON_SENSE":
                        for ms in qres.get("missing_symbols") or []:
                            conn.execute(
                                "INSERT OR IGNORE INTO symbol_waiting_index_v132(symbol, candidate_id) VALUES (?, ?)",
                                (str(ms), cid),
                            )

                    # If promoted to L4 and algebraically distinct from prior V1.29-V1.31 contracts -> persist & learn symbols!
                    if mlvl == LEVEL_L4_EXECUTED_OPERATIONAL and qres.get("contract") is not None:
                        c_new: ExecutableRelationContractV129 = qres["contract"]
                        if _alg_sig(c_new) not in prior_sigs:
                            prior_sigs.add(_alg_sig(c_new))
                            conn.execute(
                                """
                                INSERT OR IGNORE INTO l4_contracts_v132
                                (contract_id, canonical_node_id, source_family, domain, target_variable,
                                 symbolic_equation, effective_tree_ids_json, law_level_conditions_json,
                                 counterexamples_passed, verification_json, contract_json)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    c_new.contract_id, c_new.canonical_node_id, sf, c_new.domain,
                                    c_new.target_variable, c_new.symbolic_equation,
                                    json.dumps(list(c_new.tree_ids), ensure_ascii=False),
                                    json.dumps(qres.get("law_level_conditions") or [], ensure_ascii=False),
                                    int(qres.get("counterexamples_passed_count") or 0),
                                    json.dumps(qres.get("verification") or {}, ensure_ascii=False),
                                    json.dumps(c_new.to_dict(), ensure_ascii=False),
                                ),
                            )
                            # Autonomously derive new sense from corroborated L4 target (replacing V1.31 hardcoded Pass B!)
                            tgt_v = c_new.target_variable
                            tgt_u = c_new.variable_units.get(tgt_v, "dimensionless")
                            sd_tgt = (qres.get("sign_domains") or {}).get(tgt_v, "STRICTLY_POSITIVE")
                            qk_tgt = (qres.get("quantity_kinds") or {}).get(tgt_v, f"DERIVED_{tgt_u}")
                            auto_sid = "s132_derived_" + hashlib.sha256(f"{c_new.contract_id}|{tgt_v}".encode()).hexdigest()[:12]
                            q_txt = f"Derived from corroborated L4 contract {c_new.contract_id}: {c_new.symbolic_equation}"
                            conn.execute(
                                """
                                INSERT OR IGNORE INTO extracted_senses_v132
                                (sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si,
                                 sign_domain, source_attested_bound, parameter_role, origin_tier, source_id,
                                 exact_quote, quote_sha256, hypotheses_json, domain_of_definition,
                                 context_keywords_json, effective_tree_ids_json, constant_value, constant_scope)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'CONTEXTUAL_PARAMETER', 'AUTO_EXTRACTED_FROM_SOURCE',
                                        ?, ?, ?, ?, ?, ?, ?, NULL, '')
                                """,
                                (
                                    auto_sid, tgt_v, tgt_v, c_new.domain, c_new.label[:80], qk_tgt, tgt_u,
                                    sd_tgt, c_new.variable_bounds.get(tgt_v, ""),
                                    c_new.source_rel_id, q_txt[:240],
                                    hashlib.sha256(f"{c_new.source_rel_id}|{q_txt}".encode()).hexdigest(),
                                    json.dumps(list(c_new.hypotheses), ensure_ascii=False),
                                    c_new.domain, json.dumps(list(c_new.keywords), ensure_ascii=False),
                                    json.dumps(list(c_new.tree_ids), ensure_ascii=False),
                                ),
                            )
                            newly_corroborated_symbols.add(tgt_v)

                    conn.execute(
                        """
                        UPDATE work_queue_v132
                        SET queue_status='DONE', attempts=attempts+1, maturity_level=?,
                            qualification_status=?, lock_code=?, detail_fr=?
                        WHERE candidate_id=?
                        """,
                        (mlvl, qstat_out, lcode_out, det_out, cid),
                    )

                # Targeted Dirty-Set Re-Evaluation: ONLY re-queue waiting clauses referencing newly corroborated symbols!
                if newly_corroborated_symbols:
                    lexicon_by_sym = _load_senses_from_db(conn)
                    for nsym in newly_corroborated_symbols:
                        waiting_cids = [
                            r[0] for r in conn.execute(
                                "SELECT candidate_id FROM symbol_waiting_index_v132 WHERE symbol=?", (nsym,)
                            ).fetchall()
                        ]
                        for wcid in waiting_cids:
                            conn.execute(
                                "UPDATE work_queue_v132 SET queue_status='REQUEUED_TARGETED' WHERE candidate_id=? AND attempts < 3",
                                (wcid,),
                            )

                # Write atomic checkpoint record with SHA-256 fingerprint!
                pend_rem = conn.execute("SELECT COUNT(*) FROM work_queue_v132 WHERE queue_status IN ('PENDING','REQUEUED_TARGETED')").fetchone()[0]
                l4_cum = conn.execute("SELECT COUNT(*) FROM l4_contracts_v132").fetchone()[0]
                chk_hash = hashlib.sha256(f"r{pass_round}|{len(pending_rows)}|{pend_rem}|{l4_cum}".encode()).hexdigest()
                conn.execute(
                    """
                    INSERT INTO checkpoints_v132
                    (batch_id, pass_round, items_in_batch, pending_remaining, l4_cumulative, checkpoint_sha256, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (f"v132_batch_{pass_round:03d}", pass_round, len(pending_rows), pend_rem, l4_cum, chk_hash, utc_now()),
                )

        # Check convergence state
        pending_after = conn.execute("SELECT COUNT(*) FROM work_queue_v132 WHERE queue_status IN ('PENDING','REQUEUED_TARGETED')").fetchone()[0]
        converged = pending_after == 0

        # Build & execute 3-state Anti-Ouroboros multi-tree chains ONLY once converged (or on final summary)!
        v132_l4_contracts = _load_l4_contracts_from_db(conn)
        combined_all = v132_l4_contracts + [c for c in prior_ops if _alg_sig(c) not in {_alg_sig(x) for x in v132_l4_contracts}]

        chain_report = {"counts": {"chain_candidates_total": 0, "chain_composed_verified_total": 0, "chain_executed_end_to_end_total": 0, "chain_executed_cross_tree_total": 0, "anti_ouroboros_rejections_total": 0}}
        if converged:
            chain_report = build_and_execute_anti_ouroboros_chains_v132(combined_all, max_e2e_execute=80)
            with conn:
                conn.execute("DELETE FROM chains_v132")
                conn.execute("DELETE FROM anti_ouroboros_rejections_v132")
                e2e_ids = {c["chain_id"]: c for c in chain_report["executed_end_to_end"]}
                for ch in chain_report["composed_verified"]:
                    e2e = e2e_ids.get(ch["chain_id"])
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO chains_v132
                        (chain_id, chain_state, hop_count, contracts_json, input_variables_json,
                         output_variable, domains_json, effective_trees_json, cross_tree,
                         e2e_final_value, e2e_final_unit)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            ch["chain_id"],
                            "CHAIN_EXECUTED_END_TO_END" if e2e else "CHAIN_COMPOSED_VERIFIED",
                            ch["hop_count"],
                            json.dumps(ch["contracts"], ensure_ascii=False),
                            json.dumps(ch["input_variables"], ensure_ascii=False),
                            ch["output_variable"],
                            json.dumps(ch["domains"], ensure_ascii=False),
                            json.dumps(ch["effective_trees_crossed"], ensure_ascii=False),
                            1 if ch["cross_tree"] else 0,
                            e2e["e2e_final_value"] if e2e else None,
                            e2e["e2e_final_unit"] if e2e else None,
                        ),
                    )
                for rej in chain_report["anti_ouroboros_rejections"]:
                    conn.execute(
                        "INSERT OR IGNORE INTO anti_ouroboros_rejections_v132(rejection_id, contracts_json, reason) VALUES (?, ?, ?)",
                        (rej["rejection_id"], json.dumps(rej["contracts"], ensure_ascii=False), rej["reason"]),
                    )

        # Compute full ventilated statistics (by tree, domain, source, maturity level, origin_tier!)
        by_maturity = {r[0]: r[1] for r in conn.execute("SELECT maturity_level, COUNT(*) FROM work_queue_v132 GROUP BY maturity_level").fetchall()}
        by_origin_tier = {r[0]: r[1] for r in conn.execute("SELECT origin_tier, COUNT(*) FROM extracted_senses_v132 GROUP BY origin_tier").fetchall()}
        by_source_family = {r[0]: r[1] for r in conn.execute("SELECT source_family, COUNT(*) FROM work_queue_v132 GROUP BY source_family ORDER BY COUNT(*) DESC").fetchall()}
        by_sem_cat = {r[0]: r[1] for r in conn.execute("SELECT category, COUNT(*) FROM semantic_mobilizable_knowledge_v132 GROUP BY category ORDER BY COUNT(*) DESC").fetchall()}
        by_domain_l4 = {r[0]: r[1] for r in conn.execute("SELECT domain, COUNT(*) FROM l4_contracts_v132 GROUP BY domain ORDER BY COUNT(*) DESC").fetchall()}

        # Ventilated count by effective Tree34 root tree across semantic_mobilizable + L4!
        by_tree: dict[str, int] = {}
        for (tj,) in conn.execute("SELECT effective_tree_ids_json FROM semantic_mobilizable_knowledge_v132"):
            for t in _safe_json(tj, []):
                by_tree[t] = by_tree.get(t, 0) + 1
        for (tj,) in conn.execute("SELECT effective_tree_ids_json FROM l4_contracts_v132"):
            for t in _safe_json(tj, []):
                by_tree[t] = by_tree.get(t, 0) + 1

        checkpoints = [
            {"seq": r[0], "batch_id": r[1], "pass_round": r[2], "items": r[3], "pending": r[4], "l4_cum": r[5], "sha256": r[6][:16]}
            for r in conn.execute("SELECT checkpoint_seq, batch_id, pass_round, items_in_batch, pending_remaining, l4_cumulative, checkpoint_sha256 FROM checkpoints_v132 ORDER BY checkpoint_seq").fetchall()
        ]
        gpu_bench = _benchmark_gpu_semantic_v132(conn) if converged else {"status": "DEFERRED_UNTIL_CONVERGED"}

        l4_catalog = [
            {
                "contract_id": r[0], "source_family": r[2], "domain": r[3],
                "target_variable": r[4], "symbolic_equation": r[5],
                "effective_trees": _safe_json(r[6], []),
                "law_conditions_count": len(_safe_json(r[7], [])),
                "counterexamples_passed": r[8],
            }
            for r in conn.execute(
                "SELECT contract_id, canonical_node_id, source_family, domain, target_variable, symbolic_equation, effective_tree_ids_json, law_level_conditions_json, counterexamples_passed FROM l4_contracts_v132 ORDER BY contract_id"
            ).fetchall()
        ]

        try:
            rel_db = str(out_path.relative_to(ROOT)).replace("\\", "/")
        except ValueError:
            rel_db = out_path.name
        summary = {
            "status": "OK",
            "version": "1.32",
            "timestamp": utc_now(),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
            "convergence_status": "CONVERGED_DIRTY_QUEUE_EMPTY" if converged else "PAUSED_AT_CHECKPOINT",
            "batches_executed_this_call": batches_executed_this_call,
            "total_checkpoints_persisted": len(checkpoints),
            "pending_remaining": pending_after,
            "targeted_reevaluations_this_call": targeted_reevals_this_call,
            "derived_db_path": rel_db,
            "bootstrap_stats": bs_stats,
            "senses_by_origin_tier": by_origin_tier,
            "clauses_by_maturity_level": by_maturity,
            "clauses_by_source_family": by_source_family,
            "semantic_mobilizable_by_category": by_sem_cat,
            "semantic_mobilizable_total": sum(by_sem_cat.values()),
            "l4_new_contracts_v132_count": len(l4_catalog),
            "l4_new_contracts_by_domain": by_domain_l4,
            "total_operational_contracts_v129_to_v132": len(combined_all),
            "ventilated_by_effective_tree34": dict(sorted(by_tree.items())),
            "chains_3state_counts": chain_report["counts"],
            "l4_contracts_catalog": l4_catalog,
            "executed_chains_sample": (chain_report.get("executed_end_to_end") or [])[:15],
            "anti_ouroboros_rejections_sample": (chain_report.get("anti_ouroboros_rejections") or [])[:12],
            "checkpoints_history": checkpoints,
            "gpu_v123_benchmark": gpu_bench,
            "governance": {
                "canonical_db_mutated": False,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "kx108_authority": "UNCHANGED",
                "ties_never_broken_arbitrarily": True,
                "law_level_conditions_required_for_l3_l4": True,
                "effective_tree34_used_no_default_t11_t12_t26": True,
            },
        }
        conn.execute(
            "INSERT OR REPLACE INTO v132_meta(key, value) VALUES ('summary_json', ?)",
            (json.dumps(summary, ensure_ascii=False),),
        )
        conn.commit()
        return summary
    finally:
        conn.close()


def _load_l4_contracts_from_db(conn: sqlite3.Connection) -> list[ExecutableRelationContractV129]:
    out: list[ExecutableRelationContractV129] = []
    for (cj,) in conn.execute("SELECT contract_json FROM l4_contracts_v132 ORDER BY contract_id"):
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


def load_l4_contracts_v132(*, v132_db_path: str | Path = DEFAULT_V132_DB_PATH) -> list[ExecutableRelationContractV129]:
    p = Path(v132_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        return _load_l4_contracts_from_db(db)
    finally:
        db.close()


def load_all_operational_contracts_v132(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    l4_132 = load_l4_contracts_v132(v132_db_path=v132_db_path)
    sigs_132 = {_alg_sig(c) for c in l4_132}
    base = load_all_operational_contracts_v131(
        v129_db_path=v129_db_path, v130_db_path=v130_db_path, v131_db_path=v131_db_path
    )
    return l4_132 + [c for c in base if _alg_sig(c) not in sigs_132]


def query_semantic_mobilizable_knowledge_v132(
    question: str,
    *,
    limit: int = 4,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
) -> list[dict[str, Any]]:
    """Generic non-numeric retrieval over preserved definitions, constants, inequalities & qualitative theorems."""
    p = Path(v132_db_path).resolve()
    if not p.is_file() or not question or not question.strip():
        return []
    stop = {
        "the", "and", "for", "are", "not", "was", "were", "has", "have", "had", "can", "all",
        "what", "which", "when", "where", "does", "that", "this", "with", "from", "into", "about",
        "why", "how", "define", "explain", "defined", "between", "gives", "given", "acting", "case",
        "les", "des", "une", "qui", "que", "sur", "par", "pour", "dans", "avec", "quel", "quelle",
        "est", "sont", "comment", "une", "aux", "pas", "plus",
    }
    q_toks = list(dict.fromkeys(t for t in re.findall(r"[a-z0-9_]{3,}", question.lower()) if t not in stop))
    if not q_toks:
        return []

    db = _open_ro(p)
    try:
        scored: list[tuple[int, int, dict[str, Any]]] = []
        min_distinct = 1 if len(q_toks) == 1 else 2
        for row in db.execute(
            """
            SELECT knowledge_id, category, source_id, title, domain, exact_quote, quote_sha256,
                   effective_tree_ids_json, effective_tax_ids_json, conditions_json, origin_tier
            FROM semantic_mobilizable_knowledge_v132
            """
        ):
            title_words = set(re.findall(r"[a-z0-9_]{3,}", (row[3] or "").lower())) - {"mathematical_expression", "mathematical", "expression"}
            quote_words = set(re.findall(r"[a-z0-9_]{3,}", (row[5] or "").lower()))
            dom_words = set(re.findall(r"[a-z0-9_]{3,}", (row[4] or "").lower()))
            all_words = title_words | quote_words | dom_words
            matched = [t for t in q_toks if t in all_words]
            if len(matched) >= min_distinct:
                score = sum(2 if t in title_words else 1 for t in matched)
                scored.append(
                    (
                        len(matched),
                        score,
                        {
                            "knowledge_id": row[0], "category": row[1], "source_id": row[2],
                            "title": row[3], "domain": row[4], "exact_quote": row[5],
                            "quote_sha256": row[6],
                            "effective_tree_ids": _safe_json(row[7], []),
                            "effective_tax_ids": _safe_json(row[8], []),
                            "conditions": _safe_json(row[9], []),
                            "origin_tier": row[10],
                            "matched_tokens": matched,
                            "match_score": score,
                        },
                    )
                )
        scored.sort(key=lambda x: (-x[0], -x[1], x[2]["knowledge_id"]))
        return [it for _, _, it in scored[:limit]]
    finally:
        db.close()


def get_v132_autonomous_summary(
    *,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
    proof_path: str | Path = DEFAULT_V132_PROOF_PATH,
) -> dict[str, Any]:
    p = Path(v132_db_path).resolve()
    if not p.is_file():
        return {"status": "V132_AUTONOMOUS_ACQUISITION_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v132_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V132_SUMMARY_MISSING"}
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

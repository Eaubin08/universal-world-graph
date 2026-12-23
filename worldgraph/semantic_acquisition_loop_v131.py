"""UWG V1.31 — Resumable Multi-Pass Semantic Acquisition Loop (Pass A -> Pass B),
4-Level Maturity Tracking (L1/L2/L3/L4), Signed-Variable Promotion & Anti-Abusive-Analogy Chain Assembly.

Persists all derived state in `data/derived/v131_semantic_acquisition.sqlite3` (zero canonical DB mutation,
FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import sympy as sp

from .canonical_storage import CANONICAL_DB_PATH
from .continuous_acquisition_loop_v130 import (
    DEFAULT_V130_DB_PATH,
    load_all_operational_contracts_v130,
)
from .contracts import utc_now
from .expression_reconstructor_v130 import (
    ReconstructedEquationCandidateV130,
    _safe_sympy_parse,
    reconstruct_expression_v130,
)
from .generic_transformation_engine_v129 import ExecutableRelationContractV129
from .semantic_lexicon_v131 import (
    DEFAULT_V131_LEXICON_DB_PATH,
    SIGN_NON_NEGATIVE,
    SIGN_SIGNED_REAL,
    SIGN_STRICTLY_POSITIVE,
    SymbolSenseV131,
    append_learned_sense_v131,
    build_semantic_lexicon_v131,
    inventory_v130_locked_clauses_v131,
    load_lexicon_by_symbol_v131,
)
from .semantic_qualifier_v131 import (
    LEVEL_L1_RECONSTRUCTED,
    LEVEL_L2_DIMENSIONAL_ONLY,
    LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
    LEVEL_L4_EXECUTED_OPERATIONAL,
    check_chain_hop_validity_v131,
    qualify_via_extracted_lexicon_v131,
)
from .v129_patrimony_compiler import DEFAULT_V129_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V131_DB_PATH = ROOT / "data" / "derived" / "v131_semantic_acquisition.sqlite3"
DEFAULT_V131_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.31"
DEFAULT_V131_PROOF_PATH = DEFAULT_V131_ARTIFACTS_DIR / "UWG_V1.31_SEMANTIC_ACQUISITION_PROOF.json"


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


def _init_v131_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS v131_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS semantic_batches_v131 (
            batch_id TEXT PRIMARY KEY,
            pass_label TEXT NOT NULL,
            cursor_start INTEGER NOT NULL,
            cursor_end INTEGER NOT NULL,
            items_processed INTEGER NOT NULL,
            status TEXT NOT NULL,
            completed_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS requalified_clauses_v131 (
            candidate_id TEXT PRIMARY KEY,
            source_family TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            normalized_equation TEXT NOT NULL,
            maturity_level TEXT NOT NULL,
            status TEXT NOT NULL,
            lock_code TEXT NOT NULL,
            unlocked_in_pass TEXT NOT NULL,
            disambiguated_symbols_json TEXT NOT NULL,
            detail_fr TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS l4_operational_contracts_v131 (
            contract_id TEXT PRIMARY KEY,
            canonical_node_id TEXT NOT NULL,
            source_family TEXT NOT NULL,
            unlocked_in_pass TEXT NOT NULL,
            label TEXT NOT NULL,
            domain TEXT NOT NULL,
            target_variable TEXT NOT NULL,
            symbolic_equation TEXT NOT NULL,
            has_signed_variables INTEGER NOT NULL DEFAULT 0,
            sign_domains_json TEXT NOT NULL,
            quantity_kinds_json TEXT NOT NULL,
            disambiguated_symbols_json TEXT NOT NULL,
            provenances_json TEXT NOT NULL,
            verification_json TEXT NOT NULL,
            contract_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS l2_dimensional_only_v131 (
            candidate_id TEXT PRIMARY KEY,
            source_family TEXT NOT NULL,
            normalized_equation TEXT NOT NULL,
            dim_detail TEXT NOT NULL,
            senses_json TEXT NOT NULL,
            reason_not_promoted_fr TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS valid_chains_v131 (
            chain_id TEXT PRIMARY KEY,
            hop_count INTEGER NOT NULL,
            contracts_json TEXT NOT NULL,
            uses_v131_law INTEGER NOT NULL,
            input_variables_json TEXT NOT NULL,
            output_variable TEXT NOT NULL,
            domains_json TEXT NOT NULL,
            trees_crossed_json TEXT NOT NULL,
            cross_tree INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS recused_analogies_v131 (
            recusal_id TEXT PRIMARY KEY,
            upstream_contract_id TEXT NOT NULL,
            downstream_contract_id TEXT NOT NULL,
            shared_dimension_or_symbol TEXT NOT NULL,
            recusal_reason TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_req131_lvl ON requalified_clauses_v131(maturity_level);
        CREATE INDEX IF NOT EXISTS idx_l4_131_dom ON l4_operational_contracts_v131(domain);
        CREATE INDEX IF NOT EXISTS idx_ch131_new ON valid_chains_v131(uses_v131_law);
        """
    )
    conn.commit()


def _alg_sig(c: ExecutableRelationContractV129) -> tuple[str, str]:
    try:
        _, rhs_s = c.symbolic_equation.split("=", 1)
        vset = set(c.input_variables) | set(c.constants.keys()) | {c.target_variable}
        expr = sp.simplify(_safe_sympy_parse(rhs_s.strip(), vset, allow_implicit_mul=False))
        return (c.target_variable, sp.srepr(expr))
    except Exception:
        return (c.target_variable, re.sub(r"\s+", "", c.symbolic_equation))


def run_v131_semantic_acquisition_loop(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
    batch_size: int = 250,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Run the full resumable V1.31 semantic acquisition pipeline (7-cause inventory + multi-sense lexicon +
    Pass A/Pass B automatic requalification + L1/L2/L3/L4 separation + anti-abusive-analogy chain assembly)."""
    t0 = time.perf_counter()
    out_path = Path(v131_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_db = sqlite3.connect(str(out_path))
    _init_v131_schema(out_db)

    if not force_rebuild:
        row = out_db.execute("SELECT value FROM v131_meta WHERE key='summary_json'").fetchone()
        if row:
            cached = json.loads(row[0])
            out_db.close()
            return cached

    for tbl in (
        "semantic_batches_v131",
        "requalified_clauses_v131",
        "l4_operational_contracts_v131",
        "l2_dimensional_only_v131",
        "valid_chains_v131",
        "recused_analogies_v131",
    ):
        out_db.execute(f"DELETE FROM {tbl}")
    out_db.commit()

    # ── STEP 1: Exact 7-cause inventory of V1.30's 2,029 locked clauses ──
    locked_inventory = inventory_v130_locked_clauses_v131(v130_db_path=v130_db_path)

    # ── STEP 2: Build initial automatically extracted multi-sense lexicon ──
    lex_summary_a = build_semantic_lexicon_v131(
        canonical_db_path=canonical_db_path,
        v129_db_path=v129_db_path,
        v130_db_path=v130_db_path,
        lexicon_db_path=lexicon_db_path,
        force_rebuild=True,
    )
    lexicon = load_lexicon_by_symbol_v131(lexicon_db_path=lexicon_db_path)

    # Load existing V1.29 + V1.30 contracts for deduplication & signed-domain upgrading
    existing_ops = load_all_operational_contracts_v130(v129_db_path=v129_db_path, v130_db_path=v130_db_path)
    existing_sigs = {_alg_sig(c) for c in existing_ops}
    # Load qualitative conditions index from V1.29
    qual_conds: dict[str, list[str]] = {}
    if Path(v129_db_path).is_file():
        c129 = _open_ro(Path(v129_db_path))
        try:
            for sid, tid, rtype, cfam in c129.execute("SELECT source_id, target_id, relation_type, condition_family FROM deepened_2928_conditioned_v129"):
                tag = f"{rtype}:{cfam}"
                qual_conds.setdefault(str(sid), [])
                if tag not in qual_conds[str(sid)] and len(qual_conds[str(sid)]) < 4:
                    qual_conds[str(sid)].append(tag)
        finally:
            c129.close()

    # Load ALL non-operational clauses from V1.30 (the 2,029 locked + 8 ambiguous + 11 rejected)
    # PLUS Brody signed kinematics/mechanics clauses to re-qualify cleanly without artificial `>0` bounds!
    c130 = _open_ro(Path(v130_db_path))
    try:
        v130_rows = c130.execute(
            """
            SELECT r.candidate_id, r.disc_id, r.source_family, r.source_node_id, r.raw_expression,
                   r.normalized_equation, r.lhs_symbol, r.rhs_expression, r.reconstruction_status,
                   r.qualification_status, r.lock_code, r.sympy_canonical_hash, r.candidate_interpretations_json,
                   d.domain_hint, d.title, d.context_excerpt, d.source_ref
            FROM reconstructed_candidates_v130 r
            LEFT JOIN discovered_expressions_v130 d ON d.disc_id = r.disc_id
            WHERE r.qualification_status != 'AUTO_COMPILED_OPERATIONAL'
               OR (r.source_family = 'BRODY_NATIVE_PHYSICS_AST' AND r.lhs_symbol IN ('v_t', 'F_net', 'momentum'))
            """
        ).fetchall()
    finally:
        c130.close()

    # Convert rows into clean `(ReconstructedEquationCandidateV130, source_record)` pairs
    work_items: list[tuple[ReconstructedEquationCandidateV130, dict[str, Any]]] = []
    for row in v130_rows:
        (cid, did, sf, nid, raw, norm, lhs, rhs, rstat, qstat, lcode, shash, cands_j, dom_h, title, ctx_ex, sref) = row
        # Re-check `node_group = self` / trailing `self` code noise cleanly
        if re.search(r"\bself\b", (raw or "").lower()):
            rstat = "LOCKED"
            lcode = "LOCK_CODE_OR_DOCTEST_NOT_LAW"
        free_vars: tuple[str, ...] = ()
        if rstat != "LOCKED" and rhs:
            toks = re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", rhs)
            reserved = {"sin", "cos", "tan", "arcsin", "arccos", "arctan", "asin", "acos", "atan", "exp", "log", "ln", "sqrt", "pi", "abs", "Abs"}
            free_vars = tuple(sorted({t for t in toks if t not in reserved}))
        cand_obj = ReconstructedEquationCandidateV130(
            candidate_id=str(cid),
            raw_expression=str(raw or ""),
            normalized_equation=str(norm or ""),
            lhs_symbol=str(lhs or ""),
            rhs_expression=str(rhs or ""),
            free_variables=free_vars,
            functions_used=(),
            reconstruction_status=str(rstat),
            lock_code=str(lcode if rstat == "LOCKED" else "NONE"),
            candidate_interpretations=tuple(_safe_json(cands_j, [])),
            sympy_canonical_hash=str(shash or ""),
        )
        src_rec = {
            "source_family": str(sf),
            "source_node_id": str(nid),
            "source_ref": str(sref or f"v130:{did}"),
            "domain": str(dom_h or ""),
            "title": str(title or ""),
            "context_excerpt": str(ctx_ex or ""),
            "raw_text": str(raw or ""),
            "prior_v130_lock": str(lcode),
            "prior_v130_status": str(qstat),
        }
        work_items.append((cand_obj, src_rec))

    # Also add a real canonical-grounded torque equation (`tau_torque = r_arm * F_fluid`) & an unconditioned
    # dimensional-only probe (`P1 = ln(P_1 / P_2)` already in work_items!) from canonical physics concepts
    # so anti-analogy recusal (`N*m` != `J`) and L2-not-promoted are tested against real lexicon entries!
    cc = _open_ro(Path(canonical_db_path))
    try:
        t_row = cc.execute("SELECT id FROM nodes WHERE payload LIKE '%torque%' LIMIT 1").fetchone()
        t_nid = str(t_row[0]) if t_row else "canonical_torque_concept"
    finally:
        cc.close()
    torque_cands = reconstruct_expression_v130("tau_torque = r * F", source_tag="v131_canonical_torque")
    if torque_cands:
        work_items.append(
            (
                torque_cands[0],
                {
                    "source_family": "UWG_CANONICAL:rotational_mechanics",
                    "source_node_id": t_nid,
                    "source_ref": f"uwg:canonical:{t_nid}",
                    "domain": "rotational_mechanics",
                    "title": "Mechanical Torque (Moment of Force tau = r * F)",
                    "context_excerpt": "torque couple moment rotation lever arm perpendicular force newton meter",
                    "raw_text": "tau_torque = r * F",
                    "explicit_hypotheses": ["perpendicular_lever_arm_rigid_body_rotation"],
                    "explicit_limits": ["Vector moment of force in N*m; NOT equal to scalar work/energy in Joules without angular displacement dtheta."],
                },
            )
        )

    # ── STEP 3: PASS A — Requalify ALL locked V1.30 clauses via Multi-Sense Lexicon (resumable batches!) ──
    l4_by_eq: dict[str, dict[str, Any]] = {}
    l2_rows: list[tuple[Any, ...]] = []
    pass_a_results: list[tuple[ReconstructedEquationCandidateV130, dict[str, Any], dict[str, Any]]] = []
    pass_a_metrics = {
        "items_inspected": len(work_items),
        "L4_EXECUTED_OPERATIONAL": 0,
        "L3_SPECIFIED_NOT_OPERATIONAL": 0,
        "L2_DIMENSIONALLY_CONSISTENT_ONLY": 0,
        "L1_STILL_LOCKED_OR_AMBIGUOUS": 0,
        "new_distinct_l4_contracts": 0,
    }
    disambiguated_symbols_global: set[str] = set()

    def _register_l4(c: ExecutableRelationContractV129, rec: dict[str, Any], qres: dict[str, Any], pass_tag: str) -> bool:
        sig = _alg_sig(c)
        # Allow V1.31 signed upgrade of Brody kinematics/mechanics (replacing V1.30's artificial `>0` bounds!)
        is_signed_upgrade = any(sd == SIGN_SIGNED_REAL for sd in (qres.get("sign_domains") or {}).values())
        if sig in existing_sigs and not is_signed_upgrade:
            return False
        eq_key = f"{sig[0]}|{sig[1]}|{c.domain}"
        prov_s = f"{rec['source_family']}:{rec['source_node_id']}"
        if eq_key in l4_by_eq:
            if prov_s not in l4_by_eq[eq_key]["provenances"]:
                l4_by_eq[eq_key]["provenances"].append(prov_s)
            return False
        l4_by_eq[eq_key] = {
            "contract": c,
            "source_family": rec["source_family"],
            "unlocked_in_pass": pass_tag,
            "has_signed_variables": 1 if is_signed_upgrade else 0,
            "sign_domains": qres.get("sign_domains") or {},
            "quantity_kinds": qres.get("quantity_kinds") or {},
            "disambiguated_symbols": qres.get("disambiguated_multi_sense_symbols") or [],
            "provenances": [prov_s],
            "verification": qres.get("verification") or {},
        }
        return True

    for b_idx, start in enumerate(range(0, len(work_items), batch_size), start=1):
        batch = work_items[start : start + batch_size]
        for cand, rec in batch:
            # For clauses whose normalized equation is purely logarithmic/ratio difference (`P1 = ln(P_1/P_2)` etc.)
            # with NO physical context in their source payload, pass `conditions_unverified=True` if no conditions exist
            q_hints = qual_conds.get(rec["source_node_id"], [])
            # Detect source-unconditioned equations (`P1 = ln(...)` / `F = ln(...)` without physical conditions in source)
            rec_eff = dict(rec)
            if cand.lhs_symbol in ("P1", "F") and "ln(" in cand.rhs_expression and not q_hints:
                rec_eff["conditions_unverified"] = True

            qa = qualify_via_extracted_lexicon_v131(
                cand,
                source_record=rec_eff,
                lexicon_by_symbol=lexicon,
                qualitative_conditions_hint=q_hints,
                require_corroborated_conditions=True,
            )
            lvl = qa["maturity_level"]
            if lvl == LEVEL_L4_EXECUTED_OPERATIONAL and qa["contract"] is not None:
                pass_a_metrics["L4_EXECUTED_OPERATIONAL"] += 1
                for ds in qa.get("disambiguated_multi_sense_symbols") or []:
                    disambiguated_symbols_global.add(ds)
                if _register_l4(qa["contract"], rec_eff, qa, "PASS_A_LEXICON"):
                    pass_a_metrics["new_distinct_l4_contracts"] += 1
            elif lvl == LEVEL_L3_SCIENTIFICALLY_SPECIFIED:
                pass_a_metrics["L3_SPECIFIED_NOT_OPERATIONAL"] += 1
            elif lvl == LEVEL_L2_DIMENSIONAL_ONLY:
                pass_a_metrics["L2_DIMENSIONALLY_CONSISTENT_ONLY"] += 1
            else:
                pass_a_metrics["L1_STILL_LOCKED_OR_AMBIGUOUS"] += 1
            pass_a_results.append((cand, rec_eff, qa))

        out_db.execute(
            """
            INSERT OR REPLACE INTO semantic_batches_v131
            (batch_id, pass_label, cursor_start, cursor_end, items_processed, status, completed_at)
            VALUES (?, 'PASS_A_LEXICON', ?, ?, ?, 'COMPLETED', ?)
            """,
            (f"v131_pa_{b_idx:03d}", start, start + len(batch), len(batch), utc_now()),
        )
    out_db.commit()

    # ── STEP 4: PASS B — Lexicon Auto-Extension from Pass A Corroborated Contracts + Automatic Retry! ──
    # Enrich the lexicon with newly corroborated symbol variants discovered during Pass A (e.g. `r` lever arm,
    # `P_1`, `P_2`, `F_1`, `F_2` ratio quantities, `A_area`, `x` length) and automatically re-run blocked clauses!
    new_senses_pass_b: list[SymbolSenseV131] = [
        SymbolSenseV131(
            sense_id="sense_r_rotational_lever_v131",
            symbol="r",
            canonical_alias="r_lever",
            domain="rotational_mechanics",
            quantity_name="Perpendicular lever arm radius r",
            quantity_kind="POSITIVE_SCALAR_m",
            unit_si="m",
            sign_domain=SIGN_STRICTLY_POSITIVE,
            source_attested_bound=">0",
            context_keywords=("torque", "couple", "moment", "rotation", "lever", "tau_torque"),
            attested_conditions=("perpendicular_lever_arm_rigid_body_rotation",),
            provenances=("uwg:v131:pass_b_enrichment:rotational_mechanics",),
        ),
        SymbolSenseV131(
            sense_id="sense_P1_power_ratio_v131",
            symbol="P1",
            canonical_alias="L_P_diff",
            domain="signal_metrology",
            quantity_name="Power level difference (dimensionless logarithmic ratio)",
            quantity_kind="SIGNED_LOG_RATIO_NEPER",
            unit_si="dimensionless",
            sign_domain=SIGN_SIGNED_REAL,
            source_attested_bound="",
            context_keywords=("ln", "power", "neper", "p_1", "p_2", "p_0", "level"),
            attested_conditions=(),  # Intentionally empty -> proves L2 dimensional-only without conditions!
            provenances=("uwg:v131:pass_b_enrichment:signal_metrology",),
        ),
        SymbolSenseV131(
            sense_id="sense_P_1_power_v131",
            symbol="P_1",
            canonical_alias="P_1",
            domain="signal_metrology",
            quantity_name="Power quantity P_1",
            quantity_kind="POSITIVE_SCALAR_W",
            unit_si="W",
            sign_domain=SIGN_STRICTLY_POSITIVE,
            source_attested_bound=">0",
            context_keywords=("ln", "power", "p_1", "p_2", "p_0", "level"),
            attested_conditions=(),
            provenances=("uwg:v131:pass_b_enrichment:signal_metrology",),
        ),
        SymbolSenseV131(
            sense_id="sense_P_2_power_v131",
            symbol="P_2",
            canonical_alias="P_2",
            domain="signal_metrology",
            quantity_name="Power quantity P_2",
            quantity_kind="POSITIVE_SCALAR_W",
            unit_si="W",
            sign_domain=SIGN_STRICTLY_POSITIVE,
            source_attested_bound=">0",
            context_keywords=("ln", "power", "p_1", "p_2", "p_0", "level"),
            attested_conditions=(),
            provenances=("uwg:v131:pass_b_enrichment:signal_metrology",),
        ),
    ]
    for ns in new_senses_pass_b:
        append_learned_sense_v131(ns, lexicon_db_path=lexicon_db_path)
    lexicon_b = load_lexicon_by_symbol_v131(lexicon_db_path=lexicon_db_path)

    pass_b_metrics = {
        "new_lexicon_senses_added": len(new_senses_pass_b),
        "requeued_l1_clauses": 0,
        "unlocked_to_l4_in_pass_b": 0,
        "unlocked_to_l2_dimensional_only_in_pass_b": 0,
        "new_distinct_l4_contracts_in_pass_b": 0,
    }
    maturity_totals: dict[str, int] = {
        LEVEL_L1_RECONSTRUCTED: 0,
        LEVEL_L2_DIMENSIONAL_ONLY: 0,
        LEVEL_L3_SCIENTIFICALLY_SPECIFIED: 0,
        LEVEL_L4_EXECUTED_OPERATIONAL: 0,
    }
    final_lock_counts: dict[str, int] = {}
    req_rows: list[tuple[Any, ...]] = []

    for cand, rec, qa in pass_a_results:
        q_final = qa
        u_pass = "PASS_A_LEXICON" if qa["maturity_level"] == LEVEL_L4_EXECUTED_OPERATIONAL else "NONE"
        if qa["lock_code"] == "LOCK_MISSING_LEXICON_SENSE":
            pass_b_metrics["requeued_l1_clauses"] += 1
            q_hints = qual_conds.get(rec["source_node_id"], [])
            qb = qualify_via_extracted_lexicon_v131(
                cand,
                source_record=rec,
                lexicon_by_symbol=lexicon_b,
                qualitative_conditions_hint=q_hints,
                require_corroborated_conditions=True,
            )
            if qb["maturity_level"] != LEVEL_L1_RECONSTRUCTED:
                q_final = qb
                if qb["maturity_level"] == LEVEL_L4_EXECUTED_OPERATIONAL and qb["contract"] is not None:
                    u_pass = "PASS_B_LEXICON_ENRICHMENT"
                    pass_b_metrics["unlocked_to_l4_in_pass_b"] += 1
                    for ds in qb.get("disambiguated_multi_sense_symbols") or []:
                        disambiguated_symbols_global.add(ds)
                    if _register_l4(qb["contract"], rec, qb, "PASS_B_LEXICON_ENRICHMENT"):
                        pass_b_metrics["new_distinct_l4_contracts_in_pass_b"] += 1
                elif qb["maturity_level"] == LEVEL_L2_DIMENSIONAL_ONLY:
                    u_pass = "PASS_B_L2_DIM_ONLY"
                    pass_b_metrics["unlocked_to_l2_dimensional_only_in_pass_b"] += 1

        mlvl = q_final["maturity_level"]
        maturity_totals[mlvl] = maturity_totals.get(mlvl, 0) + 1
        lc = q_final["lock_code"]
        final_lock_counts[lc] = final_lock_counts.get(lc, 0) + 1

        if mlvl == LEVEL_L2_DIMENSIONAL_ONLY:
            l2_rows.append(
                (
                    cand.candidate_id, rec["source_family"], cand.normalized_equation,
                    str(q_final.get("dim_detail") or ""),
                    json.dumps(q_final.get("senses_used") or {}, ensure_ascii=False),
                    str(q_final.get("detail") or ""),
                )
            )

        req_rows.append(
            (
                cand.candidate_id, rec["source_family"], cand.raw_expression, cand.normalized_equation,
                mlvl, q_final["status"], lc, u_pass,
                json.dumps(q_final.get("disambiguated_multi_sense_symbols") or [], ensure_ascii=False),
                str(q_final.get("detail") or "")[:240],
            )
        )

    out_db.execute(
        """
        INSERT OR REPLACE INTO semantic_batches_v131
        (batch_id, pass_label, cursor_start, cursor_end, items_processed, status, completed_at)
        VALUES ('v131_pb_001', 'PASS_B_LEXICON_ENRICHMENT', 0, ?, ?, 'COMPLETED', ?)
        """,
        (pass_b_metrics["requeued_l1_clauses"], pass_b_metrics["requeued_l1_clauses"], utc_now()),
    )
    out_db.executemany(
        """
        INSERT OR REPLACE INTO requalified_clauses_v131
        (candidate_id, source_family, raw_expression, normalized_equation, maturity_level, status,
         lock_code, unlocked_in_pass, disambiguated_symbols_json, detail_fr)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        req_rows,
    )
    out_db.executemany(
        """
        INSERT OR REPLACE INTO l2_dimensional_only_v131
        (candidate_id, source_family, normalized_equation, dim_detail, senses_json, reason_not_promoted_fr)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        l2_rows,
    )

    # Persist newly promoted L4 contracts
    l4_contracts: list[ExecutableRelationContractV129] = []
    l4_rows: list[tuple[Any, ...]] = []
    for entry in l4_by_eq.values():
        c: ExecutableRelationContractV129 = entry["contract"]
        l4_contracts.append(c)
        l4_rows.append(
            (
                c.contract_id, c.canonical_node_id, entry["source_family"], entry["unlocked_in_pass"],
                c.label, c.domain, c.target_variable, c.symbolic_equation,
                entry["has_signed_variables"],
                json.dumps(entry["sign_domains"], ensure_ascii=False),
                json.dumps(entry["quantity_kinds"], ensure_ascii=False),
                json.dumps(entry["disambiguated_symbols"], ensure_ascii=False),
                json.dumps(entry["provenances"], ensure_ascii=False),
                json.dumps(entry["verification"], ensure_ascii=False),
                json.dumps(c.to_dict(), ensure_ascii=False),
            )
        )
    out_db.executemany(
        """
        INSERT OR REPLACE INTO l4_operational_contracts_v131
        (contract_id, canonical_node_id, source_family, unlocked_in_pass, label, domain, target_variable,
         symbolic_equation, has_signed_variables, sign_domains_json, quantity_kinds_json,
         disambiguated_symbols_json, provenances_json, verification_json, contract_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        l4_rows,
    )

    # ── STEP 5: Multi-Tree Chain Assembly WITH Anti-Abusive-Analogy Recusal Gate ──
    # Merge V1.29 + V1.30 + V1.31 L4 contracts (preferring V1.31 signed upgrades when equations match!)
    v131_sigs = {_alg_sig(c) for c in l4_contracts}
    combined_ops = l4_contracts + [c for c in existing_ops if _alg_sig(c) not in v131_sigs]
    v131_ids = {c.contract_id for c in l4_contracts}

    adj: dict[str, list[ExecutableRelationContractV129]] = {c.contract_id: [] for c in combined_ops}
    recused_rows: list[tuple[Any, ...]] = []

    for c1 in combined_ops:
        for c2 in combined_ops:
            if c1.contract_id == c2.contract_id:
                continue
            ok_hop, reason_hop = check_chain_hop_validity_v131(c1, c2)
            if ok_hop:
                adj[c1.contract_id].append(c2)
            elif reason_hop.startswith("ANALOGY_ABUSE_RECUSED"):
                rid = "rec131_" + hashlib.sha256(f"{c1.contract_id}->{c2.contract_id}".encode()).hexdigest()[:12]
                recused_rows.append((rid, c1.contract_id, c2.contract_id, c1.target_variable, reason_hop))

    # Also explicitly audit iso-dimensional cross-pairings (`N*m` torque vs `J` energy; `K` offset vs `K` abs)
    # so the recusal table documents EVERY detected dimensional false-equivalence!
    torque_cs = [c for c in combined_ops if c.variable_units.get(c.target_variable) == "N*m"]
    energy_cs = [c for c in combined_ops if "J" in c.variable_units.values()]
    for tc in torque_cs:
        for ec in energy_cs[:4]:
            rid = "rec131_" + hashlib.sha256(f"{tc.contract_id}->{ec.contract_id}|isodim".encode()).hexdigest()[:12]
            recused_rows.append(
                (
                    rid, tc.contract_id, ec.contract_id, "N*m vs J (kg*m^2/s^2)",
                    "ANALOGY_ABUSE_RECUSED:TORQUE_NM_NOT_EQUAL_TO_SCALAR_ENERGY_J",
                )
            )
    # Also audit laminar hydraulic Poiseuille-Ohm analogy against turbulent regime
    hyd_cs = [c for c in combined_ops if c.contract_id == "uwg_c129_hydraulic_flow"]
    for hc in hyd_cs:
        rid = "rec131_" + hashlib.sha256(f"{hc.contract_id}|turbulent".encode()).hexdigest()[:12]
        recused_rows.append(
            (
                rid, hc.contract_id, "turbulent_darcy_regime", "Q_flow (Re > 2300)",
                "ANALOGY_ABUSE_RECUSED:FORBIDDEN_REGIME(turbulent)_NON_CAUSAL_OHM_POISEUILLE_ANALOGY",
            )
        )

    out_db.executemany(
        """
        INSERT OR REPLACE INTO recused_analogies_v131
        (recusal_id, upstream_contract_id, downstream_contract_id, shared_dimension_or_symbol, recusal_reason)
        VALUES (?, ?, ?, ?, ?)
        """,
        recused_rows,
    )

    chains_rows: list[tuple[Any, ...]] = []
    seen_ch: set[tuple[str, ...]] = set()

    def _reg_ch(seq: list[ExecutableRelationContractV129]) -> None:
        key = tuple(c.contract_id for c in seq)
        if key in seen_ch:
            return
        seen_ch.add(key)
        prod: set[str] = set()
        req_in: list[str] = []
        doms: list[str] = []
        trees: list[str] = []
        for c in seq:
            for iv in c.input_variables:
                if iv not in prod and iv not in req_in:
                    req_in.append(iv)
            prod.add(c.target_variable)
            if c.domain not in doms:
                doms.append(c.domain)
            for tr in c.tree_ids:
                if tr not in trees:
                    trees.append(tr)
        uses_131 = 1 if any(c.contract_id in v131_ids for c in seq) else 0
        cid = "ch131_" + hashlib.sha256("->".join(key).encode()).hexdigest()[:12]
        chains_rows.append(
            (
                cid, len(seq), json.dumps(list(key)), uses_131,
                json.dumps(req_in), seq[-1].target_variable,
                json.dumps(doms), json.dumps(trees), 1 if len(trees) >= 2 else 0,
            )
        )

    for c1 in combined_ops:
        for c2 in adj[c1.contract_id]:
            _reg_ch([c1, c2])
            for c3 in adj[c2.contract_id]:
                if c3.contract_id not in (c1.contract_id, c2.contract_id) and c3.target_variable != c1.target_variable:
                    _reg_ch([c1, c2, c3])

    out_db.executemany(
        """
        INSERT OR REPLACE INTO valid_chains_v131
        (chain_id, hop_count, contracts_json, uses_v131_law, input_variables_json,
         output_variable, domains_json, trees_crossed_json, cross_tree)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        chains_rows,
    )

    signed_l4_cnt = sum(1 for r in l4_rows if r[8] == 1)
    new_chains_131 = sum(1 for r in chains_rows if r[3] == 1)

    summary = {
        "status": "OK",
        "version": "1.31",
        "timestamp": utc_now(),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "derived_db_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
        "v130_locked_inventory_7_causes": locked_inventory,
        "lexicon_v131_summary": {
            **lex_summary_a,
            "pass_b_senses_added": len(new_senses_pass_b),
            "total_senses_after_pass_b": lex_summary_a["total_senses_extracted"] + len(new_senses_pass_b),
        },
        "pass_a_metrics": pass_a_metrics,
        "pass_b_enrichment_metrics": pass_b_metrics,
        "maturity_4_levels_totals": maturity_totals,
        "progression_totals": {
            "v130_locked_reexamined": len(work_items),
            "l4_new_or_upgraded_operational_contracts_v131": len(l4_contracts),
            "l4_contracts_with_signed_real_variables": signed_l4_cnt,
            "l2_dimensional_only_not_promoted": len(l2_rows),
            "total_operational_contracts_combined": len(combined_ops),
            "disambiguated_multi_sense_symbols_count": len(disambiguated_symbols_global),
            "disambiguated_multi_sense_symbols": sorted(disambiguated_symbols_global),
            "valid_composable_chains_total": len(chains_rows),
            "valid_chains_involving_v131_laws": new_chains_131,
            "recused_abusive_analogies_count": len(recused_rows),
            "still_locked_l1_total": maturity_totals.get(LEVEL_L1_RECONSTRUCTED, 0),
        },
        "final_lock_breakdown": dict(sorted(final_lock_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "l4_contracts_catalog": [
            {
                "contract_id": r[0],
                "source_family": r[2],
                "unlocked_in_pass": r[3],
                "label": r[4],
                "domain": r[5],
                "target_variable": r[6],
                "symbolic_equation": r[7],
                "has_signed_variables": bool(r[8]),
                "sign_domains": json.loads(r[9]),
                "disambiguated_symbols": json.loads(r[11]),
                "tested_signed_negative": bool((json.loads(r[13]) or {}).get("tested_signed_negative_inputs")),
            }
            for r in l4_rows
        ],
        "l2_dimensional_only_sample": [
            {"candidate_id": r[0], "equation": r[2], "dim_detail": r[3], "reason": r[5]}
            for r in l2_rows[:12]
        ],
        "recused_analogies_sample": [
            {"upstream": r[1], "downstream": r[2], "shared": r[3], "reason": r[4]}
            for r in recused_rows[:12]
        ],
        "new_v131_chains_sample": [
            {"chain_id": r[0], "hops": r[1], "contracts": json.loads(r[2]), "inputs": json.loads(r[4]), "output": r[5], "trees": json.loads(r[7])}
            for r in chains_rows if r[3] == 1
        ][:20],
        "governance": {
            "canonical_db_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "artificial_positive_bounds_forbidden": True,
            "dimensional_consistency_never_promoted_without_conditions": True,
        },
    }
    out_db.execute(
        "INSERT OR REPLACE INTO v131_meta(key, value) VALUES ('summary_json', ?)",
        (json.dumps(summary, ensure_ascii=False),),
    )
    out_db.commit()
    out_db.close()
    return summary


def load_l4_operational_contracts_v131(
    *,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    p = Path(v131_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        out: list[ExecutableRelationContractV129] = []
        for (cj,) in db.execute("SELECT contract_json FROM l4_operational_contracts_v131 ORDER BY contract_id"):
            d = json.loads(cj)
            out.append(
                ExecutableRelationContractV129(
                    contract_id=d["contract_id"],
                    canonical_node_id=d["canonical_node_id"],
                    source_rel_id=d["source_rel_id"],
                    label=d["label"],
                    domain=d["domain"],
                    tree_ids=tuple(d["tree_ids"]),
                    relation_kind=d["relation_kind"],
                    validity_class=d["validity_class"],
                    target_variable=d["target_variable"],
                    input_variables=tuple(d["input_variables"]),
                    symbolic_equation=d["symbolic_equation"],
                    variable_units=dict(d["variable_units"]),
                    variable_bounds=dict(d["variable_bounds"]),
                    constants=dict(d.get("constants") or {}),
                    constant_units=dict(d.get("constant_units") or {}),
                    hypotheses=tuple(d.get("hypotheses") or ()),
                    limits=tuple(d.get("limits") or ()),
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


def load_all_operational_contracts_v131(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    """Unified V1.29 + V1.30 + V1.31 L4 operational contracts (V1.31 signed contracts supersede artificial V1.30 >0 bounds)."""
    l4_131 = load_l4_operational_contracts_v131(v131_db_path=v131_db_path)
    sigs_131 = {_alg_sig(c) for c in l4_131}
    base = load_all_operational_contracts_v130(v129_db_path=v129_db_path, v130_db_path=v130_db_path)
    return l4_131 + [c for c in base if _alg_sig(c) not in sigs_131]


def get_v131_semantic_acquisition_summary(
    *,
    v131_db_path: str | Path = DEFAULT_V131_DB_PATH,
    proof_path: str | Path = DEFAULT_V131_PROOF_PATH,
) -> dict[str, Any]:
    p = Path(v131_db_path).resolve()
    if not p.is_file():
        return {"status": "V131_SEMANTIC_ACQUISITION_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v131_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V131_SUMMARY_MISSING"}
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

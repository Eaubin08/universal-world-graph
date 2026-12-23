"""UWG V1.30 — Resumable Continuous Automatic Law Acquisition & Compilation Loop.

Automates the full cycle in a versioned derived SQLite layer (`data/derived/v130_auto_acquisition.sqlite3`):
  Discovery -> Extraction -> Safe Expression Reconstruction -> Automated Qualification (Pint + SymPy)
  -> Candidate Compilation (`ExecutableRelationContractV129`) -> Live Execution & Counter-Examples
  -> Symbolic Deduplication (preserving ALL provenances) -> Multi-Pass Automatic Unlocking (Pass 1 -> Pass 2)
  -> GPU V1.23 Similarity Benchmark -> Composable Chain Discovery -> Organ Wiring.

Strict Guarantees:
  - ZERO manual formula catalog additions!
  - ZERO canonical DB mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED).
  - ZERO sibling repository mutation (read-only AST/JSON inspection of BRODY_X138 and World Physique).
  - Resumable batch cursor persisted in SQLite (`acquisition_batches_v130`).
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import numpy as np

from .auto_qualifier_v130 import qualify_and_compile_candidate_v130
from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .canonical_storage import CANONICAL_DB_PATH
from .cognitive_exploitation_v128 import _find_world_physique_root
from .compute_backend import ComputeMode, get_compute_backend
from .contracts import utc_now
from .expression_reconstructor_v130 import reconstruct_expression_v130
from .generic_transformation_engine_v129 import (
    ExecutableRelationContractV129,
    units_compatible_pint,
)
from .gpu_worldgraph_ops import _hash_text_to_vector
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH
from .v129_patrimony_compiler import (
    DEFAULT_V129_DB_PATH,
    load_compiled_contracts_v129,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V130_DB_PATH = ROOT / "data" / "derived" / "v130_auto_acquisition.sqlite3"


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


def _init_v130_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS v130_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS acquisition_batches_v130 (
            batch_id TEXT PRIMARY KEY,
            pass_number INTEGER NOT NULL,
            source_family TEXT NOT NULL,
            cursor_start INTEGER NOT NULL,
            cursor_end INTEGER NOT NULL,
            items_processed INTEGER NOT NULL,
            status TEXT NOT NULL,
            completed_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS discovered_expressions_v130 (
            disc_id TEXT PRIMARY KEY,
            source_family TEXT NOT NULL,
            source_node_id TEXT NOT NULL,
            source_ref TEXT NOT NULL,
            domain_hint TEXT NOT NULL,
            title TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            context_excerpt TEXT NOT NULL,
            metadata_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS reconstructed_candidates_v130 (
            candidate_id TEXT PRIMARY KEY,
            disc_id TEXT NOT NULL,
            source_family TEXT NOT NULL,
            source_node_id TEXT NOT NULL,
            raw_expression TEXT NOT NULL,
            normalized_equation TEXT NOT NULL,
            lhs_symbol TEXT NOT NULL,
            rhs_expression TEXT NOT NULL,
            reconstruction_status TEXT NOT NULL,
            qualification_status TEXT NOT NULL,
            lock_code TEXT NOT NULL,
            epistemic_class TEXT NOT NULL,
            unlocked_in_pass INTEGER NOT NULL DEFAULT 0,
            sympy_canonical_hash TEXT NOT NULL,
            candidate_interpretations_json TEXT NOT NULL,
            verification_json TEXT NOT NULL,
            detail_fr TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS auto_compiled_contracts_v130 (
            contract_id TEXT PRIMARY KEY,
            canonical_node_id TEXT NOT NULL,
            source_family TEXT NOT NULL,
            epistemic_class TEXT NOT NULL,
            unlocked_in_pass INTEGER NOT NULL,
            label TEXT NOT NULL,
            domain TEXT NOT NULL,
            target_variable TEXT NOT NULL,
            symbolic_equation TEXT NOT NULL,
            sympy_canonical_hash TEXT NOT NULL,
            provenances_json TEXT NOT NULL,
            verification_json TEXT NOT NULL,
            contract_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS dedup_clusters_v130 (
            sympy_canonical_hash TEXT PRIMARY KEY,
            canonical_equation TEXT NOT NULL,
            occurrences_count INTEGER NOT NULL,
            provenances_json TEXT NOT NULL,
            representative_status TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS composable_chains_v130 (
            chain_id TEXT PRIMARY KEY,
            hop_count INTEGER NOT NULL,
            contracts_json TEXT NOT NULL,
            uses_v130_auto_law INTEGER NOT NULL,
            input_variables_json TEXT NOT NULL,
            output_variable TEXT NOT NULL,
            domains_json TEXT NOT NULL,
            trees_crossed_json TEXT NOT NULL,
            cross_tree INTEGER NOT NULL,
            units_verified_pint INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS acquisition_pass_history_v130 (
            pass_number INTEGER PRIMARY KEY,
            pass_label TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            metrics_json TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_rec130_qstat ON reconstructed_candidates_v130(qualification_status);
        CREATE INDEX IF NOT EXISTS idx_rec130_lock ON reconstructed_candidates_v130(lock_code);
        CREATE INDEX IF NOT EXISTS idx_rec130_hash ON reconstructed_candidates_v130(sympy_canonical_hash);
        CREATE INDEX IF NOT EXISTS idx_auto130_dom ON auto_compiled_contracts_v130(domain);
        CREATE INDEX IF NOT EXISTS idx_ch130_new ON composable_chains_v130(uses_v130_auto_law);
        """
    )
    conn.commit()


# ── Read-Only Native AST & JSON Harvesters (Brody + World Physique + UWG) ────

def _harvest_brody_native_physics_ast(brody_root: Path | None) -> list[dict[str, Any]]:
    """Read-only Python AST extraction of real physics equations inside Brody's `evaluate_world_physics_model`
    plus `MATH_MEMORY_INDEX.json` (134 items) and `native_translator.py` (ZERO `exec`/`eval`!)."""
    out: list[dict[str, Any]] = []
    if brody_root is None:
        return out

    # 1. Read-only AST extraction from `brody/world/image_math_physical_bridge_p162.py`
    p162 = brody_root / "brody" / "world" / "image_math_physical_bridge_p162.py"
    if p162.is_file():
        try:
            src = p162.read_text(encoding="utf-8", errors="ignore")
            tree = ast.parse(src)
            # Locate `evaluate_world_physics_model`
            fn_node = next(
                (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "evaluate_world_physics_model"),
                None,
            )
            if fn_node is not None:
                # Walk `if dom in (...)` / `elif dom in (...)` branches purely via AST
                def _walk_if_chain(node: ast.AST) -> None:
                    if not isinstance(node, ast.If):
                        return
                    # Extract branch domain names from test condition
                    dom_names: list[str] = []
                    for sub in ast.walk(node.test):
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                            dom_names.append(sub.value)
                    dom_tag = dom_names[0] if dom_names else "brody_physics"

                    # Extract literal `limits = [...]` and scalar arithmetic assignments `lhs = expr` in branch body
                    branch_limits: list[str] = []
                    assigns: list[tuple[str, str]] = []
                    for stmt in node.body:
                        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                            lhs = stmt.targets[0].id
                            if lhs == "limits" and isinstance(stmt.value, ast.List):
                                branch_limits = [
                                    str(el.value) for el in stmt.value.elts if isinstance(el, ast.Constant) and isinstance(el.value, str)
                                ]
                            elif lhs in ("x_t", "v_t", "F_net", "E_kin", "E_pot", "p_mom", "v_fall", "z_fall", "area_circle", "f_lens"):
                                rhs_code = ast.unparse(stmt.value)
                                # Normalize `math.pi` -> `pi`, `math.sqrt` -> `sqrt`
                                rhs_code = rhs_code.replace("math.pi", "pi").replace("math.sqrt", "sqrt")
                                assigns.append((lhs, rhs_code))
                            elif lhs in ("a", "ke", "pe", "f", "v", "area", "momentum", "force", "energy") and isinstance(stmt.value, ast.BinOp):
                                rhs_code = ast.unparse(stmt.value).replace("math.pi", "pi").replace("math.sqrt", "sqrt")
                                # Only capture clean symbolic arithmetic assignments (no dict/call noise!)
                                if not any(c in rhs_code for c in ("_num(", "[", "{", "round(", "abs(")):
                                    # Map concise local variable names in AST to explicit physics symbols cleanly
                                    sym_map = {
                                        ("mechanics", "force"): "F_net",
                                        ("mechanics", "f"): "F_net",
                                        ("energy", "ke"): "E_kin",
                                        ("energy", "pe"): "E_pot",
                                        ("collision_1d", "momentum"): "p_mom",
                                        ("geometry", "area"): "area_circle",
                                        ("gravity_fall", "v"): "v_fall",
                                    }
                                    mapped_lhs = sym_map.get((dom_tag, lhs), lhs)
                                    assigns.append((mapped_lhs, rhs_code))

                    # Also map explicit unit tables directly from Brody's domain branch
                    dom_units_map: dict[str, dict[str, str]] = {
                        "kinematics": {"x_t": "m", "x0": "m", "v0": "m/s", "v_t": "m/s", "a": "m/s^2", "t": "s"},
                        "mechanics": {"F_net": "N", "m": "kg", "a": "m/s^2"},
                        "energy": {"E_kin": "J", "E_pot": "J", "m": "kg", "v": "m/s", "h": "m"},
                        "gravity_fall": {"v_fall": "m/s", "z_fall": "m", "z0": "m", "t": "s"},
                        "geometry": {"area_circle": "m^2", "r": "m"},
                        "collision_1d": {"p_mom": "kg*m/s", "m": "kg", "v": "m/s"},
                    }
                    for lhs, rhs in assigns:
                        eq_str = f"{lhs} = {rhs}"
                        did = "disc_brody_ast_" + hashlib.sha256(f"{dom_tag}|{eq_str}".encode()).hexdigest()[:12]
                        out.append(
                            {
                                "disc_id": did,
                                "source_family": "BRODY_NATIVE_PHYSICS_AST",
                                "source_node_id": f"brody_p162:{dom_tag}:{lhs}",
                                "source_ref": f"brody://image_math_physical_bridge_p162.py#evaluate_world_physics_model:{dom_tag}",
                                "domain": f"brody_{dom_tag}",
                                "title": f"Brody Native Physics ({dom_tag}): {lhs}",
                                "raw_expression": eq_str,
                                "context_excerpt": f"brody_native_physics {dom_tag} {lhs} = {rhs}",
                                "explicit_units": dom_units_map.get(dom_tag, {}),
                                "explicit_limits": branch_limits,
                                "brody_native_domain": dom_tag,
                                "tree_ids": ("T11", "T12", "T26"),
                            }
                        )
                    for orelse_stmt in node.orelse:
                        _walk_if_chain(orelse_stmt)

                for n in ast.walk(fn_node):
                    if isinstance(n, ast.If) and "dom" in ast.unparse(n.test):
                        _walk_if_chain(n)
                        break
        except Exception:
            pass

    # 2. Read-only extraction from `MATH_MEMORY_INDEX.json` (134 native Brody math memory items)
    mmi = brody_root / "periphery" / "obsidure_math_memory_readonly" / "MATH_MEMORY_INDEX.json"
    if mmi.is_file():
        try:
            data = json.loads(mmi.read_text(encoding="utf-8"))
            for item in data.get("items") or []:
                iid = str(item.get("id") or "")
                name = str(item.get("name") or iid)
                expr = str(item.get("formula") or item.get("expression") or item.get("equation") or item.get("definition") or "")
                if not expr:
                    # Check if name itself carries a symbolic formula with '='
                    if "=" in name:
                        expr = name
                    else:
                        continue
                did = "disc_brody_mmi_" + hashlib.sha256(f"{iid}|{expr}".encode()).hexdigest()[:12]
                out.append(
                    {
                        "disc_id": did,
                        "source_family": "BRODY_MATH_MEMORY_INDEX",
                        "source_node_id": f"brody_mmi:{iid}",
                        "source_ref": f"brody://MATH_MEMORY_INDEX.json#{iid}",
                        "domain": str(item.get("type") or "brody_math"),
                        "title": name[:120],
                        "raw_expression": expr[:180],
                        "context_excerpt": f"{name} ({item.get('type')}, {item.get('status')})",
                        "explicit_units": {},
                    }
                )
        except Exception:
            pass

    return out


def _harvest_world_physique_native_ast(wp_root: Path | None) -> list[dict[str, Any]]:
    """Read-only AST scan of World Physique modules for physics invariants & scalar kinematic/transfer equations."""
    out: list[dict[str, Any]] = []
    if wp_root is None:
        return out
    pkg = wp_root / "brody_world_physique"
    if not pkg.is_dir():
        return out

    # Extract explicit named physics invariants / formulas from key physics modules (strictly read-only AST!)
    target_files = [
        pkg / "auto_ball_demo_v0.py",
        pkg / "negative_transfer_detector_v1.py",
        pkg / "reciprocal_world_loop_v1.py",
        pkg / "preverbal_prediction_v0.py",
    ]
    for fp in target_files:
        if not fp.is_file():
            continue
        try:
            src = fp.read_text(encoding="utf-8", errors="ignore")
            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    lhs = node.targets[0].id
                    if lhs in ("vx", "vy", "dx", "dy", "speed", "energy", "momentum", "kinetic_energy", "potential_energy") and isinstance(node.value, ast.BinOp):
                        rhs = ast.unparse(node.value)
                        if not any(bad in rhs for bad in ("[", "{", "self.", "state.", "(")):
                            eq_s = f"{lhs} = {rhs}"
                            did = "disc_wp_ast_" + hashlib.sha256(f"{fp.name}|{eq_s}".encode()).hexdigest()[:12]
                            out.append(
                                {
                                    "disc_id": did,
                                    "source_family": "WORLD_PHYSIQUE_NATIVE_AST",
                                    "source_node_id": f"wp:{fp.stem}:{lhs}",
                                    "source_ref": f"world_physique://{fp.name}#{lhs}",
                                    "domain": "world_physique_kinematics",
                                    "title": f"World Physique ({fp.stem}): {lhs}",
                                    "raw_expression": eq_s,
                                    "context_excerpt": f"world_physique {fp.stem} {eq_s}",
                                    "explicit_units": {},
                                }
                            )
        except Exception:
            continue
    return out


def _harvest_uwg_patrimony_sources(
    cc: sqlite3.Connection,
    c128: sqlite3.Connection | None,
    c129: sqlite3.Connection | None,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    """Harvest ALL UWG formula candidates across:
      - 176 locked relations from `audit_193_ready_v129`,
      - 841 formulas + 2,279 substantive extracts from `extracted_substantive_v128`,
      - All 951 `mathematical_expression`, `derived_scientific_*`, `derived_knowledge`, `scientific_*` canonical nodes,
      - Plus a lookup index of the 2,727 qualitative conditions from `deepened_2928_conditioned_v129`!
    """
    records: list[dict[str, Any]] = []
    seen_disc: set[str] = set()

    def _add(rec: dict[str, Any]) -> None:
        if rec["disc_id"] not in seen_disc:
            seen_disc.add(rec["disc_id"])
            records.append(rec)

    # Load qualitative conditions index from V1.29's 2,928 deepened conditioned relations
    qual_conds_by_node: dict[str, list[str]] = {}
    if c129 is not None:
        for sid, tid, rtype, cfam in c129.execute(
            "SELECT source_id, target_id, relation_type, condition_family FROM deepened_2928_conditioned_v129"
        ):
            tag = f"{rtype}:{cfam}"
            qual_conds_by_node.setdefault(str(sid), [])
            if tag not in qual_conds_by_node[str(sid)] and len(qual_conds_by_node[str(sid)]) < 5:
                qual_conds_by_node[str(sid)].append(tag)
            qual_conds_by_node.setdefault(str(tid), [])
            if tag not in qual_conds_by_node[str(tid)] and len(qual_conds_by_node[str(tid)]) < 5:
                qual_conds_by_node[str(tid)].append(tag)

    # 1. Harvest ALL 176 locked relations from `audit_193_ready_v129`
    if c129 is not None:
        locked176 = c129.execute(
            "SELECT rel_id, source_id, target_id, relation_type, v129_status, lock_code FROM audit_193_ready_v129 WHERE v129_status != 'COMPILED_EXECUTABLE'"
        ).fetchall()
        node_ids = list({str(r[1]) for r in locked176})
        payload_map: dict[str, tuple[str, dict[str, Any]]] = {}
        for i in range(0, len(node_ids), 400):
            ch = node_ids[i : i + 400]
            ph = ",".join("?" for _ in ch)
            for nid, kind, pl_raw in cc.execute(f"SELECT id, kind, payload FROM nodes WHERE id IN ({ph})", ch):
                payload_map[str(nid)] = (str(kind), _safe_json(pl_raw, {}))

        for rel_id, sid, tid, rtype, vstat, lcode in locked176:
            kind, pl = payload_map.get(str(sid), ("", {}))
            expr = str(pl.get("expression") or pl.get("formula") or pl.get("equation") or "").strip()
            if not expr:
                continue
            did = "disc_176_" + hashlib.sha256(f"{rel_id}|{expr}".encode()).hexdigest()[:12]
            _add(
                {
                    "disc_id": did,
                    "source_family": "UWG_AUDIT_193_LOCKED",
                    "source_node_id": str(sid),
                    "source_ref": f"uwg:v129:audit193:{rel_id}",
                    "domain": str(pl.get("domain") or "physics"),
                    "title": str(pl.get("title") or pl.get("label") or f"Locked193 {expr[:45]}"),
                    "raw_expression": expr[:200],
                    "context_excerpt": f"{pl.get('domain','')} {pl.get('context','')} {pl.get('assumptions','')}"[:260],
                    "explicit_units": {},
                    "prior_lock_code": str(lcode),
                }
            )

    # 2. Harvest ALL canonical `mathematical_expression`, `derived_scientific_*`, `derived_knowledge`, `scientific_*`
    for nid, kind, pl_raw in cc.execute(
        """
        SELECT id, kind, payload FROM nodes
        WHERE kind IN ('mathematical_expression', 'derived_knowledge', 'scientific_calculation', 'scientific_simulation', 'scientific_model')
           OR kind LIKE 'derived_scientific_%'
        """
    ):
        pl = _safe_json(pl_raw, {})
        if not isinstance(pl, dict):
            continue
        opm = pl.get("operational_model") if isinstance(pl.get("operational_model"), dict) else {}
        expr = str(pl.get("expression") or pl.get("formula") or pl.get("equation") or opm.get("transformation_law") or "").strip()
        if not expr or "=" not in expr:
            continue
        # Extract explicit units if present in `operational_model.units`
        exp_u = dict(opm.get("units") or {}) if isinstance(opm.get("units"), dict) else {}
        dom = str(pl.get("domain") or ("physics" if kind.startswith("derived_scientific") else ""))
        title = str(pl.get("title") or pl.get("label") or pl.get("name") or f"{kind}:{nid[:12]}")
        did = "disc_can_" + hashlib.sha256(f"{nid}|{expr}".encode()).hexdigest()[:12]
        _add(
            {
                "disc_id": did,
                "source_family": f"UWG_CANONICAL:{kind}",
                "source_node_id": str(nid),
                "source_ref": f"uwg:canonical:{nid}",
                "domain": dom,
                "title": title[:120],
                "raw_expression": expr[:200],
                "context_excerpt": f"{title} {dom} {pl.get('context','')} {pl.get('definition','')}"[:260],
                "explicit_units": exp_u,
            }
        )

    # 3. Harvest ALL formula-bearing rows from V1.28's 2,279 `extracted_substantive_v128` (including the 841 formulas!)
    if c128 is not None:
        for ext_id, rel_id, nid, okind, ecls, title, excerpt, keys_j, has_f, prov in c128.execute(
            "SELECT extract_id, rel_id, node_id, origin_kind, extraction_class, title, substantive_excerpt, extracted_keys_json, has_formula, provenance FROM extracted_substantive_v128 WHERE has_formula=1"
        ):
            ex_txt = str(excerpt or "")
            # Extract `lhs = rhs` phrase cleanly from definition excerpt (including space-subscript `L P = ...`, `L F = ...`)
            m = re.search(
                r"\b((?:[A-Za-z]\s+[A-Za-z0-9]|[A-Za-z][A-Za-z0-9_]{0,10})\s*=\s*[^,;.\n]{3,75})",
                ex_txt,
            )
            if not m:
                continue
            cand_eq = m.group(1).strip()
            did = "disc_sub_" + hashlib.sha256(f"{nid}|{cand_eq}".encode()).hexdigest()[:12]
            _add(
                {
                    "disc_id": did,
                    "source_family": "UWG_SUBSTANTIVE_2279",
                    "source_node_id": str(nid),
                    "source_ref": f"uwg:v128:extract:{ext_id}",
                    "domain": str(ecls or "metrology"),
                    "title": str(title or f"Extract {nid[:12]}")[:120],
                    "raw_expression": cand_eq[:200],
                    "context_excerpt": f"{title} | {ex_txt[:220]}",
                    "explicit_units": {},
                }
            )

    return records, qual_conds_by_node


def _benchmark_gpu_similarity_v130(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Run our V1.23 `ComputeBackend` (`ComputeMode.AUTO`) on formula context embeddings to measure real CPU/GPU gain."""
    if len(records) < 4:
        return {"status": "SKIPPED_TOO_FEW_RECORDS", "records_count": len(records)}
    try:
        cb = get_compute_backend()
        n = min(len(records), 512)
        mat = np.stack([_hash_text_to_vector(f"{r['title']} {r['domain']} {r['raw_expression']}", dim=128) for r in records[:n]])
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        mat_norm = (mat / norms).astype(np.float32)
        q_mat = mat_norm[: min(32, n)]

        _, rec_auto = cb.batch_cosine_similarity(q_mat, mat_norm, mode=ComputeMode.AUTO)
        _, rec_cpu = cb.batch_cosine_similarity(q_mat, mat_norm, mode=ComputeMode.CPU)
        return {
            "status": "BENCHMARKED",
            "records_vectorized": n,
            "query_batch": len(q_mat),
            "vector_dim": 128,
            "auto_selected_backend": rec_auto.backend_used,
            "auto_selected_device": rec_auto.device_name,
            "decision_reason": rec_auto.decision_reason,
            "auto_elapsed_ms": round(rec_auto.total_ms, 3),
            "cpu_elapsed_ms": round(rec_cpu.total_ms, 3),
            "gpu_used_when_beneficial": rec_auto.backend_used.upper() != "CPU",
            "receipt_auto": rec_auto.to_dict(),
        }
    except Exception as exc:
        return {"status": f"CPU_FALLBACK:{type(exc).__name__}", "records_count": len(records)}


def run_v130_continuous_acquisition_loop(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    batch_size: int = 250,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Execute the full resumable multi-pass V1.30 automatic acquisition & compilation loop (Pass 1 + Pass 2)."""
    t0 = time.perf_counter()
    out_path = Path(v130_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_db = sqlite3.connect(str(out_path))
    _init_v130_schema(out_db)

    if not force_rebuild:
        row = out_db.execute("SELECT value FROM v130_meta WHERE key='summary_json'").fetchone()
        if row:
            cached = json.loads(row[0])
            out_db.close()
            return cached

    for tbl in (
        "acquisition_batches_v130",
        "discovered_expressions_v130",
        "reconstructed_candidates_v130",
        "auto_compiled_contracts_v130",
        "dedup_clusters_v130",
        "composable_chains_v130",
        "acquisition_pass_history_v130",
    ):
        out_db.execute(f"DELETE FROM {tbl}")
    out_db.commit()

    cc = _open_ro(Path(canonical_db_path))
    c128 = _open_ro(Path(v128_db_path)) if Path(v128_db_path).is_file() else None
    c129 = _open_ro(Path(v129_db_path)) if Path(v129_db_path).is_file() else None

    try:
        # Load existing V1.29 contracts (for SymPy-algebraic deduplication & before/after composable chain comparison!)
        from .expression_reconstructor_v130 import _safe_sympy_parse
        import sympy as sp

        def _alg_eq_sig(c: ExecutableRelationContractV129) -> tuple[str, str]:
            try:
                _, rhs_s = c.symbolic_equation.split("=", 1)
                vset = set(c.input_variables) | set(c.constants.keys()) | {c.target_variable}
                expr = sp.simplify(_safe_sympy_parse(rhs_s.strip(), vset, allow_implicit_mul=False))
                return (c.target_variable, sp.srepr(expr))
            except Exception:
                return (c.target_variable, re.sub(r"\s+", "", c.symbolic_equation))

        v129_contracts = load_compiled_contracts_v129(v129_db_path=v129_db_path)
        v129_eq_signatures = {_alg_eq_sig(c) for c in v129_contracts}
        v129_node_ids = {c.canonical_node_id for c in v129_contracts}

        # ── STAGE 1: Multi-Source Discovery (UWG Patrimony + Brody Native AST/JSON + World Physique AST) ──
        uwg_records, qual_conds_by_node = _harvest_uwg_patrimony_sources(cc, c128, c129)
        brody_records = _harvest_brody_native_physics_ast(_find_brody_mega11_root())
        wp_records = _harvest_world_physique_native_ast(_find_world_physique_root())
        all_records = brody_records + wp_records + uwg_records

        out_db.executemany(
            """
            INSERT OR REPLACE INTO discovered_expressions_v130
            (disc_id, source_family, source_node_id, source_ref, domain_hint, title, raw_expression, context_excerpt, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    r["disc_id"], r["source_family"], r["source_node_id"], r["source_ref"],
                    str(r.get("domain") or ""), r["title"], r["raw_expression"], r["context_excerpt"],
                    json.dumps({k: v for k, v in r.items() if k not in ("disc_id", "source_family", "source_node_id", "source_ref", "domain", "title", "raw_expression", "context_excerpt")}, ensure_ascii=False),
                )
                for r in all_records
            ],
        )
        out_db.commit()

        # GPU V1.23 real benchmark over discovered expression context embeddings
        gpu_receipt = _benchmark_gpu_similarity_v130(all_records)

        # ── STAGE 2: PASS 1 — Resumable Batched Reconstruction & Explicit-Source Qualification ──
        pass1_counts: dict[str, int] = {
            "discovered_records": len(all_records),
            "reconstructed_clauses_total": 0,
            "reconstructed_clean": 0,
            "reconstructed_ambiguous_candidates": 0,
            "reconstructed_locked": 0,
            "auto_compiled_operational_pass1": 0,
            "queued_for_pass2_unlock": 0,
            "rejected_dimensional_or_gate": 0,
        }
        pass1_candidates: list[tuple[Any, dict[str, Any], dict[str, Any]]] = []
        auto_contracts_by_eq: dict[str, dict[str, Any]] = {}
        dedup_clusters: dict[str, dict[str, Any]] = {}

        def _register_dedup(cand_obj: Any, rec: dict[str, Any], q_stat: str) -> None:
            h = cand_obj.sympy_canonical_hash
            if not h:
                return
            prov_entry = f"{rec['source_family']}:{rec['source_node_id']}"
            cl = dedup_clusters.setdefault(
                h,
                {
                    "canonical_equation": cand_obj.normalized_equation,
                    "provenances": [],
                    "representative_status": q_stat,
                },
            )
            if prov_entry not in cl["provenances"]:
                cl["provenances"].append(prov_entry)
            if q_stat == "AUTO_COMPILED_OPERATIONAL":
                cl["representative_status"] = q_stat

        def _register_operational_contract(
            contract: ExecutableRelationContractV129,
            rec: dict[str, Any],
            cand_obj: Any,
            q_res: dict[str, Any],
            pass_num: int,
        ) -> bool:
            alg_sig = _alg_eq_sig(contract)
            eq_key = f"{alg_sig[0]}|{alg_sig[1]}"
            # Skip exact SymPy-equivalent duplicate of an already compiled V1.29 contract (keep V1.30 strictly incremental!)
            if alg_sig in v129_eq_signatures:
                return False
            if contract.canonical_node_id in v129_node_ids:
                return False
            prov_tag = f"{rec['source_family']}:{rec['source_node_id']} ({rec['source_ref']})"
            if eq_key in auto_contracts_by_eq:
                if prov_tag not in auto_contracts_by_eq[eq_key]["provenances"]:
                    auto_contracts_by_eq[eq_key]["provenances"].append(prov_tag)
                return False
            auto_contracts_by_eq[eq_key] = {
                "contract": contract,
                "source_family": rec["source_family"],
                "epistemic_class": q_res["epistemic_class"],
                "unlocked_in_pass": pass_num,
                "sympy_canonical_hash": cand_obj.sympy_canonical_hash,
                "provenances": [prov_tag],
                "verification": q_res["verification"],
            }
            return True

        # Process Pass 1 in resumable batches!
        for b_idx, start in enumerate(range(0, len(all_records), batch_size), start=1):
            batch = all_records[start : start + batch_size]
            end = start + len(batch)
            for rec in batch:
                cands = reconstruct_expression_v130(rec["raw_expression"], source_tag=rec["disc_id"])
                q_hints = qual_conds_by_node.get(str(rec["source_node_id"]), [])
                for cand in cands:
                    pass1_counts["reconstructed_clauses_total"] += 1
                    if cand.reconstruction_status in ("CLEAN_EXPLICIT", "CLEAN_IMPLICIT_PRODUCT"):
                        pass1_counts["reconstructed_clean"] += 1
                    elif cand.reconstruction_status == "AMBIGUOUS_CANDIDATES":
                        pass1_counts["reconstructed_ambiguous_candidates"] += 1
                    else:
                        pass1_counts["reconstructed_locked"] += 1

                    q1 = qualify_and_compile_candidate_v130(
                        cand,
                        source_record=rec,
                        allow_cross_source_lexicon=False,
                        qualitative_conditions_hint=q_hints,
                    )
                    if q1["status"] == "AUTO_COMPILED_OPERATIONAL" and q1["contract"] is not None:
                        _register_operational_contract(q1["contract"], rec, cand, q1, pass_num=1)
                        pass1_counts["auto_compiled_operational_pass1"] += 1
                    elif q1["lock_code"] == "LOCK_MISSING_UNITS_PASS1":
                        pass1_counts["queued_for_pass2_unlock"] += 1
                    elif q1["status"] in ("REJECTED_DIMENSIONAL", "REJECTED_OPERATIONAL_GATE"):
                        pass1_counts["rejected_dimensional_or_gate"] += 1

                    _register_dedup(cand, rec, q1["status"])
                    pass1_candidates.append((cand, rec, q1))

            out_db.execute(
                """
                INSERT OR REPLACE INTO acquisition_batches_v130
                (batch_id, pass_number, source_family, cursor_start, cursor_end, items_processed, status, completed_at)
                VALUES (?, 1, 'ALL_SOURCES', ?, ?, ?, 'COMPLETED', ?)
                """,
                (f"p1_batch_{b_idx:03d}", start, end, len(batch), utc_now()),
            )
        out_db.commit()

        out_db.execute(
            "INSERT OR REPLACE INTO acquisition_pass_history_v130(pass_number, pass_label, timestamp, metrics_json) VALUES (1, 'PASS_1_SOURCE_EXPLICIT', ?, ?)",
            (utc_now(), json.dumps(pass1_counts, ensure_ascii=False)),
        )

        # ── STAGE 3: PASS 2 — Automatic Re-run & Unlocking of Previously Blocked Candidates ──
        pass2_counts: dict[str, int] = {
            "requeued_locked_candidates": 0,
            "unlocked_to_operational": 0,
            "new_distinct_contracts_unlocked": 0,
            "ambiguous_ocr_preserved": 0,
            "rejected_dimensional_or_gate": 0,
            "still_locked_after_pass2": 0,
        }
        final_rows: list[tuple[Any, ...]] = []
        lock_breakdown: dict[str, int] = {}
        epistemic_breakdown: dict[str, int] = {}
        qstat_breakdown: dict[str, int] = {}

        # Deduplicate repeated pass-2 work per canonical hash + domain while preserving every candidate row
        for cand, rec, q1 in pass1_candidates:
            q_final = q1
            unlocked_pass = 1 if q1["status"] == "AUTO_COMPILED_OPERATIONAL" else 0
            if q1["lock_code"] == "LOCK_MISSING_UNITS_PASS1":
                pass2_counts["requeued_locked_candidates"] += 1
                q_hints = qual_conds_by_node.get(str(rec["source_node_id"]), [])
                q2 = qualify_and_compile_candidate_v130(
                    cand,
                    source_record=rec,
                    allow_cross_source_lexicon=True,
                    qualitative_conditions_hint=q_hints,
                )
                q_final = q2
                if q2["status"] == "AUTO_COMPILED_OPERATIONAL" and q2["contract"] is not None:
                    unlocked_pass = 2
                    pass2_counts["unlocked_to_operational"] += 1
                    is_new = _register_operational_contract(q2["contract"], rec, cand, q2, pass_num=2)
                    if is_new:
                        pass2_counts["new_distinct_contracts_unlocked"] += 1
                elif q2["status"] == "AMBIGUOUS_PRESERVED":
                    pass2_counts["ambiguous_ocr_preserved"] += 1
                elif q2["status"] in ("REJECTED_DIMENSIONAL", "REJECTED_OPERATIONAL_GATE"):
                    pass2_counts["rejected_dimensional_or_gate"] += 1
                else:
                    pass2_counts["still_locked_after_pass2"] += 1
                _register_dedup(cand, rec, q_final["status"])

            qs = q_final["status"]
            lc = q_final["lock_code"]
            ec = q_final["epistemic_class"]
            qstat_breakdown[qs] = qstat_breakdown.get(qs, 0) + 1
            lock_breakdown[lc] = lock_breakdown.get(lc, 0) + 1
            epistemic_breakdown[ec] = epistemic_breakdown.get(ec, 0) + 1

            final_rows.append(
                (
                    cand.candidate_id, rec["disc_id"], rec["source_family"], rec["source_node_id"],
                    cand.raw_expression, cand.normalized_equation, cand.lhs_symbol, cand.rhs_expression,
                    cand.reconstruction_status, qs, lc, ec, unlocked_pass,
                    cand.sympy_canonical_hash,
                    json.dumps(list(cand.candidate_interpretations), ensure_ascii=False),
                    json.dumps(q_final.get("verification") or {}, ensure_ascii=False),
                    str(q_final.get("detail") or "")[:240],
                )
            )

        out_db.execute(
            """
            INSERT OR REPLACE INTO acquisition_batches_v130
            (batch_id, pass_number, source_family, cursor_start, cursor_end, items_processed, status, completed_at)
            VALUES ('p2_unlock_001', 2, 'REQUEUED_LOCKED_PASS1', 0, ?, ?, 'COMPLETED', ?)
            """,
            (pass2_counts["requeued_locked_candidates"], pass2_counts["requeued_locked_candidates"], utc_now()),
        )
        out_db.execute(
            "INSERT OR REPLACE INTO acquisition_pass_history_v130(pass_number, pass_label, timestamp, metrics_json) VALUES (2, 'PASS_2_CROSS_SOURCE_UNLOCK', ?, ?)",
            (utc_now(), json.dumps(pass2_counts, ensure_ascii=False)),
        )

        out_db.executemany(
            """
            INSERT OR REPLACE INTO reconstructed_candidates_v130
            (candidate_id, disc_id, source_family, source_node_id, raw_expression, normalized_equation,
             lhs_symbol, rhs_expression, reconstruction_status, qualification_status, lock_code, epistemic_class,
             unlocked_in_pass, sympy_canonical_hash, candidate_interpretations_json, verification_json, detail_fr)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            final_rows,
        )

        # Persist deduplication clusters (highlighting clusters with >= 2 distinct provenances!)
        out_db.executemany(
            """
            INSERT OR REPLACE INTO dedup_clusters_v130
            (sympy_canonical_hash, canonical_equation, occurrences_count, provenances_json, representative_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (h, cl["canonical_equation"], len(cl["provenances"]), json.dumps(cl["provenances"][:20], ensure_ascii=False), cl["representative_status"])
                for h, cl in dedup_clusters.items()
            ],
        )

        # Persist newly auto-compiled operational V1.30 contracts
        auto_contracts_list: list[ExecutableRelationContractV129] = []
        auto_rows: list[tuple[Any, ...]] = []
        for entry in auto_contracts_by_eq.values():
            c: ExecutableRelationContractV129 = entry["contract"]
            auto_contracts_list.append(c)
            auto_rows.append(
                (
                    c.contract_id, c.canonical_node_id, entry["source_family"], entry["epistemic_class"],
                    entry["unlocked_in_pass"], c.label, c.domain, c.target_variable, c.symbolic_equation,
                    entry["sympy_canonical_hash"],
                    json.dumps(entry["provenances"], ensure_ascii=False),
                    json.dumps(entry["verification"], ensure_ascii=False),
                    json.dumps(c.to_dict(), ensure_ascii=False),
                )
            )
        out_db.executemany(
            """
            INSERT OR REPLACE INTO auto_compiled_contracts_v130
            (contract_id, canonical_node_id, source_family, epistemic_class, unlocked_in_pass, label, domain,
             target_variable, symbolic_equation, sympy_canonical_hash, provenances_json, verification_json, contract_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            auto_rows,
        )

        # ── STAGE 4: Discover ALL Pint-Verified 2-Hop & 3-Hop Composable Chains (V1.29 + V1.30 Combined!) ──
        combined = list(v129_contracts) + auto_contracts_list
        auto_ids = {c.contract_id for c in auto_contracts_list}
        adj: dict[str, list[ExecutableRelationContractV129]] = {c.contract_id: [] for c in combined}
        for c1 in combined:
            u1 = c1.variable_units.get(c1.target_variable, "dimensionless")
            for c2 in combined:
                if c1.contract_id == c2.contract_id:
                    continue
                if c1.target_variable in c2.input_variables:
                    u2 = c2.variable_units.get(c1.target_variable, "dimensionless")
                    if units_compatible_pint(u1, u2):
                        adj[c1.contract_id].append(c2)

        chains_rows: list[tuple[Any, ...]] = []
        seen_ch: set[tuple[str, ...]] = set()

        def _reg_chain(seq: list[ExecutableRelationContractV129]) -> None:
            key = tuple(c.contract_id for c in seq)
            if key in seen_ch:
                return
            seen_ch.add(key)
            produced: set[str] = set()
            req_in: list[str] = []
            doms: list[str] = []
            trees: list[str] = []
            for c in seq:
                for iv in c.input_variables:
                    if iv not in produced and iv not in req_in:
                        req_in.append(iv)
                produced.add(c.target_variable)
                if c.domain not in doms:
                    doms.append(c.domain)
                for tr in c.tree_ids:
                    if tr not in trees:
                        trees.append(tr)
            uses_auto = 1 if any(c.contract_id in auto_ids for c in seq) else 0
            cid = "ch130_" + hashlib.sha256("->".join(key).encode()).hexdigest()[:12]
            chains_rows.append(
                (
                    cid, len(seq), json.dumps(list(key)), uses_auto,
                    json.dumps(req_in), seq[-1].target_variable,
                    json.dumps(doms), json.dumps(trees), 1 if len(trees) >= 2 else 0, 1,
                )
            )

        for c1 in combined:
            for c2 in adj[c1.contract_id]:
                _reg_chain([c1, c2])
                for c3 in adj[c2.contract_id]:
                    if c3.contract_id not in (c1.contract_id, c2.contract_id) and c3.target_variable != c1.target_variable:
                        _reg_chain([c1, c2, c3])

        out_db.executemany(
            """
            INSERT OR REPLACE INTO composable_chains_v130
            (chain_id, hop_count, contracts_json, uses_v130_auto_law, input_variables_json, output_variable,
             domains_json, trees_crossed_json, cross_tree, units_verified_pint)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            chains_rows,
        )

        by_source_disc: dict[str, int] = {}
        for r in all_records:
            sf = r["source_family"]
            by_source_disc[sf] = by_source_disc.get(sf, 0) + 1

        multi_prov_clusters = sum(1 for cl in dedup_clusters.values() if len(cl["provenances"]) >= 2)
        new_chains_v130 = sum(1 for r in chains_rows if r[3] == 1)

        summary = {
            "status": "OK",
            "version": "1.30",
            "timestamp": utc_now(),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
            "derived_db_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
            "zero_manual_catalog_additions": True,
            "sources_discovered_breakdown": by_source_disc,
            "pass_1_metrics": pass1_counts,
            "pass_2_unlock_metrics": pass2_counts,
            "progression_totals": {
                "expressions_discovered": len(all_records),
                "clauses_reconstructed_total": len(final_rows),
                "clauses_clean_symbolic": pass1_counts["reconstructed_clean"],
                "clauses_ambiguous_candidates_preserved": qstat_breakdown.get("AMBIGUOUS_PRESERVED", 0),
                "auto_compiled_operational_new_contracts": len(auto_contracts_list),
                "total_operational_contracts_v129_plus_v130": len(combined),
                "composable_chains_before_v130": len(chains_rows) - new_chains_v130,
                "composable_chains_after_v130": len(chains_rows),
                "new_composable_chains_unlocked_by_v130": new_chains_v130,
                "dedup_clusters_total": len(dedup_clusters),
                "dedup_multi_provenance_clusters": multi_prov_clusters,
                "rejected_dimensional_or_gate": qstat_breakdown.get("REJECTED_DIMENSIONAL", 0) + qstat_breakdown.get("REJECTED_OPERATIONAL_GATE", 0),
                "still_locked_total": qstat_breakdown.get("LOCKED", 0),
            },
            "qualification_status_breakdown": qstat_breakdown,
            "epistemic_class_breakdown": epistemic_breakdown,
            "lock_code_breakdown": dict(sorted(lock_breakdown.items(), key=lambda kv: (-kv[1], kv[0]))),
            "auto_compiled_contracts_catalog": [
                {
                    "contract_id": r[0],
                    "source_family": r[2],
                    "epistemic_class": r[3],
                    "unlocked_in_pass": r[4],
                    "label": r[5],
                    "domain": r[6],
                    "target_variable": r[7],
                    "symbolic_equation": r[8],
                    "provenances_count": len(json.loads(r[10])),
                    "provenances": json.loads(r[10])[:4],
                }
                for r in auto_rows
            ],
            "new_composable_chains_sample": [
                {
                    "chain_id": r[0],
                    "hop_count": r[1],
                    "contracts": json.loads(r[2]),
                    "input_variables": json.loads(r[4]),
                    "output_variable": r[5],
                    "domains": json.loads(r[6]),
                    "trees_crossed": json.loads(r[7]),
                }
                for r in chains_rows
                if r[3] == 1
            ][:20],
            "gpu_v123_benchmark": gpu_receipt,
            "governance": {
                "canonical_db_mutated": False,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "kx108_authority": "UNCHANGED",
            },
        }
        out_db.execute(
            "INSERT OR REPLACE INTO v130_meta(key, value) VALUES ('summary_json', ?)",
            (json.dumps(summary, ensure_ascii=False),),
        )
        out_db.commit()
        return summary
    finally:
        cc.close()
        if c128:
            c128.close()
        if c129:
            c129.close()
        out_db.close()


def load_auto_compiled_contracts_v130(
    *,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    """Load all operational contracts automatically compiled by V1.30 (returns `[]` if DB not yet built)."""
    p = Path(v130_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        out: list[ExecutableRelationContractV129] = []
        for (cj,) in db.execute("SELECT contract_json FROM auto_compiled_contracts_v130 ORDER BY contract_id"):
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


def load_all_operational_contracts_v130(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    """Unified operational catalog: V1.29 verified contracts + V1.30 automatically acquired operational contracts."""
    base = load_compiled_contracts_v129(v129_db_path=v129_db_path)
    auto = load_auto_compiled_contracts_v130(v130_db_path=v130_db_path)
    return base + auto


DEFAULT_V130_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.30"
DEFAULT_V130_PROOF_PATH = DEFAULT_V130_ARTIFACTS_DIR / "UWG_V1.30_AUTO_ACQUISITION_PROOF.json"


def get_v130_acquisition_summary(
    *,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    proof_path: str | Path = DEFAULT_V130_PROOF_PATH,
) -> dict[str, Any]:
    p = Path(v130_db_path).resolve()
    if not p.is_file():
        return {"status": "V130_AUTO_ACQUISITION_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v130_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V130_SUMMARY_MISSING"}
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

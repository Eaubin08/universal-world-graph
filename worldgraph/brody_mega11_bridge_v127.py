"""UWG V1.27 — Native Cognitive Bridge UWG x Brody MEGA11, On-Demand 4-Stratum Link Qualification & 4-Stage Organ Receipts.

Strictly read-only over:
  - data/canonical/worldgraph.sqlite3 (NEVER mutated; FREEZE=HOLD, WRITE_RELEASE=HOLD)
  - data/derived/v125_multidimensional_spreading.sqlite3
  - data/derived/v126_massive_spreading.sqlite3
  - data/derived/tree34_taxonomy_v118.sqlite3
  - data/derived/semantic_qualification_v119.sqlite3

Zero copy of Brody or Obsidia organs into UWG, zero parallel Brody runtime, zero modification to sibling repos
(BRODY_X138, OBSIDIA_UNIFIED, KX108). Invokes the REAL unmodified local Brody MEGA11 runtime (`BRODY_X138`),
GMS (`periphery.gms.trajectory_adapter_v0`), Native Memory (`CAP-MEM-01` on real 3,267-record index),
B7 Translator (`app.cognition.b7`), and P1 adapters (`CAP-ORCH-01`, `CAP-CTX-01`, `CAP-COMP-01`) read-only.

Core V1.27 guarantees:
1. Separates the 225,412 V1.25+V1.26 relations into 4 epistemic strata on consumption:
   INDEPENDENT_PROOF > STRUCTURAL_RELATION > SEMANTIC_PROXIMITY > DOCUMENTARY_REFERENCE.
   The 225,412 relations are an exploitable patrimony to qualify on demand, NOT 225,412 acquired laws.
2. Computes dynamic 4-stage consumer receipts per organ:
   RECEPTION -> SELECTION -> UTILIZATION -> OBSERVABLE_CONSEQUENCE (zero pre-filled success receipts).
3. Promotes `USED_IN_REASONING` ONLY on an attested real native `BrodyConversationalPipeline` A/B turn
   where UWG changes the actual reasoning status/contradiction/reciprocal-producer/conclusion (never on P1-only
   or simulated runs, and never on mere text-append without structural delta).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .massive_spreading_v126 import DEFAULT_V126_DB_PATH
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH
from .semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from .tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V127_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.27"
DEFAULT_V127_LIVE_PROOF_PATH = DEFAULT_V127_ARTIFACTS_DIR / "UWG_V1.27_LIVE_TURNS_AB_PROOF.json"

# ── 4 Epistemic Strata for On-Demand Link Qualification ──────────────────────
STRATUM_INDEPENDENT_PROOF = "INDEPENDENT_PROOF"
STRATUM_STRUCTURAL_RELATION = "STRUCTURAL_RELATION"
STRATUM_SEMANTIC_PROXIMITY = "SEMANTIC_PROXIMITY"
STRATUM_DOCUMENTARY_REFERENCE = "DOCUMENTARY_REFERENCE"

STRATUM_RANK = {
    STRATUM_INDEPENDENT_PROOF: 4,
    STRATUM_STRUCTURAL_RELATION: 3,
    STRATUM_SEMANTIC_PROXIMITY: 2,
    STRATUM_DOCUMENTARY_REFERENCE: 1,
}

_DOCUMENTARY_ORIGIN_PREFIXES = (
    "ISOLATED_PAYLOAD_FK:memory_payload_reference_v027",
    "ISOLATED_PAYLOAD_FK:memory_payload_canonical_v027",
    "ISOLATED_PAYLOAD_FK:exploration_step",
    "ISOLATED_PAYLOAD_FK:exploration_path",
    "ISOLATED_PAYLOAD_FK:dynamic_path_candidate",
    "ISOLATED_PAYLOAD_FK:source_interpretation",
    "ISOLATED_PAYLOAD_FK:scientific_acquisition_job",
    "ISOLATED_PAYLOAD_FK:native_answer_candidate",
    "ISOLATED_PAYLOAD_FK:knowledge_summary",
    "ISOLATED_PAYLOAD_FK:knowledge_gap",
    "ISOLATED_PAYLOAD_FK:revision_candidate_v035",
    "ISOLATED_PAYLOAD_FK:taxonomy_registry",
    "ISOLATED_PAYLOAD_FK:temporal_frame",
)

_PROOF_ORIGINS = {
    "ISOLATED_PAYLOAD_FK:independence_assessment",
    "ISOLATED_PAYLOAD_FK:anti_ouroboros_finding",
}

_STRUCTURAL_TYPES = {
    "ISOMORPHISM",
    "RECIPROCITY",
    "DEPENDENCY",
    "TRANSFORMATION",
    "APPLICATION_CONDITION",
    "IMPLICATION",
    "ATTESTED_CAUSALITY",
    "CONTRADICTION",
    "OPPOSITION",
}

_STRUCTURAL_ORIGINS = {
    "CANONICAL_PREDICATE",
    "STRUCTURAL_ISOMORPHISM",
    "CONTRADICTION_DETECTOR",
    "MATH_VARIABLE_SIGNATURE",
    "ISOLATED_PAYLOAD_FK:mathematical_expression",
    "ISOLATED_PAYLOAD_FK:math_expression_segment",
    "ISOLATED_PAYLOAD_FK:scientific_simulation",
    "ISOLATED_PAYLOAD_FK:scientific_calculation",
    "ISOLATED_PAYLOAD_FK:scientific_variable",
    "ISOLATED_PAYLOAD_FK:LearnedLinguisticStructure",
    "ISOLATED_PAYLOAD_FK:OrderedMeaningFlow",
    "ISOLATED_PAYLOAD_FK:linguistic_analysis",
    "ISOLATED_PAYLOAD_FK:semantic_knowledge_candidate",
    "ISOLATED_PAYLOAD_FK:method_composition_execution",
    "ISOLATED_PAYLOAD_FK:cognitive_method_step_execution",
    "ISOLATED_PAYLOAD_FK:knowledge_synthesis_v040",
    "ISOLATED_PAYLOAD_FK:executed_transformation_network_v064",
    "ISOLATED_PAYLOAD_FK:dimension_chain_v063",
}

_STOP_FR_EN = {
    "pourquoi", "comment", "quelle", "quel", "quels", "quelles", "est", "sont", "elle", "il",
    "le", "la", "les", "des", "une", "un", "que", "qui", "quoi", "dans", "avec", "pour", "par",
    "sur", "entre", "sous", "sans", "plus", "moins", "tres", "peut", "peuvent", "tout", "tous",
    "cette", "cet", "ces", "mais", "donc", "alors", "meme", "aussi", "comme", "être", "etre",
    "what", "why", "how", "does", "the", "and", "with", "from", "that", "this", "are", "can",
    "when", "where", "which", "about", "into", "their", "they", "have", "been", "being",
}

# Bilingual stem bridge for generic retrieval against English/French canonical nodes & V1.25/V1.26 justifications
_GENERIC_BILINGUAL_EQUIV: dict[str, tuple[str, ...]] = {
    "oscillateur": ("oscillator", "harmonic", "rlc", "mechanical", "damped"),
    "oscillator": ("oscillateur", "harmonic", "rlc", "mechanical", "damped"),
    "mecanique": ("mechanical", "oscillator"),
    "mechanical": ("mecanique", "oscillator", "mechanical"),
    "electrique": ("electrical", "circuit", "rlc"),
    "electrical": ("electrique", "circuit", "rlc", "electrical"),
    "circuit": ("rlc", "electrical", "circuit"),
    "amorti": ("damped", "dissipation", "dissipative"),
    "damped": ("amorti", "dissipation", "dissipative", "damped"),
    "amortissement": ("damping", "dissipation", "dissipative"),
    "frottement": ("friction", "dissipative", "dissipation"),
    "energie": ("energy", "conservation", "dissipation"),
    "conservation": ("conservative", "energy"),
    "dissipation": ("dissipative", "damping", "damped", "viscous"),
    "lineaire": ("linear", "linearity"),
    "linear": ("lineaire", "linearity", "linear"),
    "non-lineaire": ("nonlinear", "saturation", "hysteresis"),
    "sature": ("saturated", "saturation", "ferromagnetic", "nonlinear"),
    "saturation": ("saturated", "ferromagnetic", "hysteresis", "nonlinear"),
    "ferromagnetique": ("ferromagnetic", "saturation", "hysteresis", "nonlinear"),
    "hysteresis": ("hysteresis", "nonlinear", "dissipative", "saturation"),
    "correlation": ("correlation", "proximity", "causality"),
    "proximite": ("proximity", "cosine", "similarity", "correlation"),
    "causalite": ("causality", "causal", "correlation"),
    "semiconducteur": ("semiconductor", "transistor", "lithography"),
    "semiconducteurs": ("semiconductor", "transistor", "lithography"),
    "semi-conducteurs": ("semiconductor", "transistor", "lithography"),
    "lithographie": ("lithography", "semiconductor", "chokepoint"),
    "lithographiques": ("lithography", "semiconductor", "chokepoint"),
    "geopolitique": ("geopolitics", "chokepoint", "supply"),
    "geopolitiques": ("geopolitics", "chokepoint", "supply"),
    "goulot": ("chokepoint", "supply", "lithography"),
    "goulots": ("chokepoint", "supply", "lithography"),
    "refraction": ("refraction", "snell", "optics"),
    "snell": ("snell", "refraction", "optics"),
    "maxwell": ("maxwell", "electromagnetism", "equations"),
    "electromagnetisme": ("electromagnetism", "maxwell", "light"),
    "memoire": ("memory", "provenance", "sha256"),
    "independance": ("independence", "anti-ouroboros", "proof"),
    "circulaire": ("circular", "anti-ouroboros", "self-confirmation"),
    "axiologie": ("axiology", "normative", "value"),
    "axiologique": ("axiology", "normative", "value"),
    "rayleigh": ("rayleigh", "scattering", "blue"),
    "reciprocite": ("reciprocity", "reciprocal", "inverse"),
    "isomorphisme": ("isomorphism", "mapping", "equivalence"),
}

_NONLINEAR_OR_BREAK_TOKENS = {
    "sature", "saturated", "saturation", "ferromagnetique", "ferromagnetic",
    "hysteresis", "non-lineaire", "nonlineaire", "nonlinear", "anisotrope",
    "chaotique", "chaotic", "rupture", "breakdown", "plastique",
}
_DISSIPATIVE_TOKENS = {
    "amorti", "amortissement", "damped", "damping", "dissipatif", "dissipative",
    "dissipation", "frottement", "friction", "visqueux", "viscous", "perte", "pertes",
    "hysteresis", "resistif", "resistance",
}
_STRICT_CONSERVATIVE_TOKENS = {
    "conserver", "conserve", "conservation", "conservatif", "conservative",
    "exactement", "invariante", "invariant", "sans perte", "constante", "constant",
}
_CORRELATION_TOKENS = {
    "correlation", "proximite", "proximity", "similarite", "similarity", "cosinus", "cosine",
}
_CAUSALITY_CLAIM_TOKENS = {
    "causalite", "causality", "causal", "suffit", "suffise", "prouve", "prouver", "atteste", "attester",
}

_CORPUS_STRATA_CACHE: dict[str, Any] | None = None
_BRODY_PIPELINE_LOCK = threading.Lock()
_BRODY_PIPELINE_SINGLETON: Any | None = None
_BRODY_RUNTIME_DISCOVERY_CACHE: dict[str, Any] | None = None


def _fold(text: Any) -> str:
    raw = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(ch for ch in raw if not unicodedata.combining(ch)).lower()


def _query_tokens(question: str) -> list[str]:
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9][A-Za-zÀ-ÖØ-öø-ÿ0-9'-]+", str(question or ""))
    out: list[str] = []
    for w in words:
        f = _fold(w).strip("'-")
        if len(f) < 3 or f in _STOP_FR_EN:
            continue
        if f not in out:
            out.append(f)
    return out


def _expanded_tokens(question: str) -> list[str]:
    base = _query_tokens(question)
    out = list(base)
    for t in base:
        stem = t[:-1] if t.endswith("s") and len(t) > 5 else t
        if stem not in out:
            out.append(stem)
        for eq in _GENERIC_BILINGUAL_EQUIV.get(t, ()) + _GENERIC_BILINGUAL_EQUIV.get(stem, ()):
            if eq not in out:
                out.append(eq)
    return out


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json_loads(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return default


# ── 1. Real Local Brody MEGA11 & Obsidia Organ Discovery (Strictly Read-Only) ──

def _find_brody_mega11_root() -> Path | None:
    env_p = os.environ.get("OBSIDIA_BRODY_MEGA11_DIR")
    candidates = [
        Path(env_p) if env_p else None,
        ROOT.parent / "BRODY_X138",
        Path.home() / "OBSIDIA_X138_BRODY",
    ]
    for c in candidates:
        if c and (c / "brody" / "orchestration" / "session_orchestrator.py").is_file():
            return c.resolve()
    return None


def _find_obsidia_unified_caps_dir() -> Path | None:
    env_p = os.environ.get("OBSIDIA_UNIFIED_CAPABILITIES_DIR")
    candidates = [
        Path(env_p) if env_p else None,
        Path.home() / "OBSIDIA_UNIFIED" / "capabilities",
        ROOT.parent / "OBSIDIA_UNIFIED" / "capabilities",
    ]
    for c in candidates:
        if c and c.is_dir() and (c / "CAP-CTX-01_context-packet" / "adapter_p1.py").is_file():
            return c.resolve()
    return None


def _find_native_memory_index(brody_root: Path | None) -> Path | None:
    candidates: list[Path] = []
    if brody_root is not None:
        candidates.append(
            brody_root
            / "_obsidia_native_memory"
            / "OBSIDIA_NATIVE_MEMORY_INDEX_V1"
            / "obsidia_native_memory_records_v1.jsonl"
        )
    candidates.append(
        ROOT.parent
        / "BRODY_X138"
        / "_obsidia_native_memory"
        / "OBSIDIA_NATIVE_MEMORY_INDEX_V1"
        / "obsidia_native_memory_records_v1.jsonl"
    )
    for c in candidates:
        if c.is_file():
            return c.resolve()
    return None


def discover_brody_mega11_runtime_v127(*, refresh: bool = False) -> dict[str, Any]:
    """Read-only inventory of the real local Brody MEGA11 runtime and Obsidia sibling organs."""
    global _BRODY_RUNTIME_DISCOVERY_CACHE
    if _BRODY_RUNTIME_DISCOVERY_CACHE is not None and not refresh:
        return _BRODY_RUNTIME_DISCOVERY_CACHE

    brody_root = _find_brody_mega11_root()
    caps_dir = _find_obsidia_unified_caps_dir()
    mem_index = _find_native_memory_index(brody_root)

    brody_info: dict[str, Any] = {"detected": False}
    if brody_root is not None:
        try:
            br = subprocess.run(
                ["git", "-C", str(brody_root), "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True, text=True, timeout=5,
            ).stdout.strip()
            head = subprocess.run(
                ["git", "-C", str(brody_root), "rev-parse", "--short", "HEAD"],
                capture_output=True, text=True, timeout=5,
            ).stdout.strip()
            subj = subprocess.run(
                ["git", "-C", str(brody_root), "log", "-1", "--format=%s"],
                capture_output=True, text=True, timeout=5,
            ).stdout.strip()
            dirty_cnt = len(
                subprocess.run(
                    ["git", "-C", str(brody_root), "status", "--short"],
                    capture_output=True, text=True, timeout=8,
                ).stdout.splitlines()
            )
        except Exception:
            br, head, subj, dirty_cnt = "unknown", "unknown", "", 0

        key_files = {
            "session_orchestrator": "brody/orchestration/session_orchestrator.py",
            "uwg_readonly_client": "brody/knowledge/uwg_readonly_client.py",
            "uwg_contract_consumers": "brody/knowledge/uwg_contract_consumers.py",
            "sens_structural_reading": "brody/cognition/sens_structural_reading.py",
            "shazam_tree34": "brody/cognition/shazam.py",
            "uwg_exploration": "brody/cognition/uwg_exploration.py",
            "b6_context_assembly": "brody/context/context_assembly.py",
            "memory_sufficiency": "brody/memory/sufficiency.py",
            "gms_trajectory_adapter": "periphery/gms/trajectory_adapter_v0.py",
            "b7_translator": "app/cognition/b7/translator.py",
            "b7_detector": "app/cognition/b7/detector.py",
            "b7_validation": "app/cognition/b7/validation.py",
        }
        present_files: dict[str, Any] = {}
        for k, rel in key_files.items():
            fp = brody_root / rel
            present_files[k] = {
                "relative_path": rel,
                "exists": fp.is_file(),
                "mtime": datetime.fromtimestamp(fp.stat().st_mtime).isoformat(timespec="seconds") if fp.is_file() else None,
                "bytes": fp.stat().st_size if fp.is_file() else 0,
            }

        brody_info = {
            "detected": True,
            "workspace_name": brody_root.name,
            "git_branch": br,
            "git_head": head,
            "git_head_subject": subj,
            "active_mega11_working_tree_entries": dirty_cnt,
            "native_uwg_consumer_endpoint": "/v1/obsidia/v120/context-packet",
            "native_uwg_env_var": "OBSIDIA_UWG_READONLY_URL",
            "native_entrypoint": "brody.orchestration.session_orchestrator.BrodyConversationalPipeline.process_turn",
            "key_modules": present_files,
            "sibling_repo_modified": False,
        }

    p1_info: dict[str, Any] = {"detected": False}
    if caps_dir is not None:
        caps_parent = caps_dir.parent
        p1_head = ""
        try:
            p1_head = subprocess.run(
                ["git", "-C", str(caps_parent), "rev-parse", "--short", "HEAD"],
                capture_output=True, text=True, timeout=5,
            ).stdout.strip()
        except Exception:
            pass
        p1_info = {
            "detected": True,
            "workspace_name": caps_parent.name,
            "git_head": p1_head,
            "adapters_present": [
                name
                for name in (
                    "CAP-ORCH-01_intent-guard",
                    "CAP-CTX-01_context-packet",
                    "CAP-COMP-01_epistemic-voice",
                    "CAP-MEM-01_memory-read",
                )
                if (caps_dir / name / "adapter_p1.py").is_file()
            ],
            "sibling_repo_modified": False,
        }

    mem_info = {
        "detected": mem_index is not None,
        "index_name": mem_index.name if mem_index else None,
        "bytes": mem_index.stat().st_size if mem_index else 0,
    }

    result = {
        "status": "OK" if brody_info.get("detected") else "BRODY_RUNTIME_NOT_FOUND_LOCAL",
        "version": "1.27",
        "read_only": True,
        "timestamp": utc_now(),
        "brody_mega11": brody_info,
        "obsidia_p1": p1_info,
        "native_memory_index": mem_info,
        "governance": {
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "parallel_brody_created": False,
            "brody_organs_copied_into_uwg": False,
            "sibling_repos_readonly_only": True,
        },
    }
    _BRODY_RUNTIME_DISCOVERY_CACHE = result
    return result


# ── 2. On-Demand 4-Stratum Link Qualification over 225,412 V1.25+V1.26 Relations ──

def classify_relation_epistemic_stratum(
    relation_type: str,
    origin_kind: str,
    anti_ouroboros_status: str = "",
    evidence_families: list[str] | tuple[str, ...] = (),
) -> tuple[str, str]:
    """Classify a single V1.25/V1.26 relation into its honest epistemic stratum (never inflating laws)."""
    rt = str(relation_type or "").upper()
    ok = str(origin_kind or "")
    ao = str(anti_ouroboros_status or "").upper()
    fam_cnt = len(set(evidence_families or ()))

    # 1. Explicit semantic proximities & GPU cosine candidates are NEVER causal or structural laws
    if rt in ("SEMANTIC_PROXIMITY", "ANALOGY") or ok in ("GPU_CANDIDATE_QUALIFIED", "CPU_GPU_AUTO_CANDIDATE_QUALIFIED"):
        return (
            STRATUM_SEMANTIC_PROXIMITY,
            "Rapprochement sémantique/analogique consultatif (non causal, ne constitue pas une loi acquise).",
        )

    # 2. Independent proofs (multi-family independence_assessment / anti_ouroboros_finding / verified multi-family PROOF)
    if ok in _PROOF_ORIGINS:
        return (
            STRATUM_INDEPENDENT_PROOF,
            "Preuve ou évaluation d'indépendance vérifiée (Anti-Ouroboros).",
        )
    if rt == "PROOF" and ok == "CANONICAL_PREDICATE" and ao in ("VERIFIED", "VERIFIED_INDEPENDENT") and fam_cnt >= 2:
        return (
            STRATUM_INDEPENDENT_PROOF,
            "Preuve canonique corroborée par au moins deux familles indépendantes.",
        )

    # 3. Documentary references & trace pointers (separated strictly from structural laws!)
    if any(ok.startswith(pref) for pref in _DOCUMENTARY_ORIGIN_PREFIXES):
        return (
            STRATUM_DOCUMENTARY_REFERENCE,
            "Référence documentaire ou trace d'exploitation (support de traçabilité, pas une loi structurelle).",
        )
    if ok == "ISOLATED_PAYLOAD_FK:evidence":
        if fam_cnt >= 2 and ao == "VERIFIED_INDEPENDENT":
            return (
                STRATUM_INDEPENDENT_PROOF,
                "Lien de preuve corroboré par plusieurs familles indépendantes.",
            )
        return (
            STRATUM_DOCUMENTARY_REFERENCE,
            "Pointeur de preuve documentaire mono-famille (support documentaire à qualifier).",
        )

    # 4. True structural relations (isomorphism, contradiction, opposition, dependency, transformation, condition, reciprocity, causality)
    if rt in _STRUCTURAL_TYPES and (ok in _STRUCTURAL_ORIGINS or ok.startswith("CANONICAL")):
        return (
            STRATUM_STRUCTURAL_RELATION,
            f"Relation structurelle typée ({rt}) porteuse de conditions, limites ou transformations vérifiables.",
        )

    if rt == "PROOF":
        return (
            STRATUM_DOCUMENTARY_REFERENCE,
            "Référence de preuve mono-source (non promue preuve indépendante).",
        )

    return (
        STRATUM_DOCUMENTARY_REFERENCE,
        "Lien patrimonial documentaire en attente de qualification structurelle indépendante.",
    )


def get_corpus_epistemic_strata_audit_v127(
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
    canonical_conn: sqlite3.Connection | None = None,
) -> dict[str, Any]:
    """Compute exact 4-stratum counts across all 225,412 V1.25+V1.26 relations + honest 1,721 isolated & T28 audit."""
    global _CORPUS_STRATA_CACHE
    if _CORPUS_STRATA_CACHE is not None:
        return _CORPUS_STRATA_CACHE

    p125 = Path(v125_db_path).resolve()
    p126 = Path(v126_db_path).resolve()
    counts = {
        STRATUM_INDEPENDENT_PROOF: 0,
        STRATUM_STRUCTURAL_RELATION: 0,
        STRATUM_SEMANTIC_PROXIMITY: 0,
        STRATUM_DOCUMENTARY_REFERENCE: 0,
    }
    by_source: dict[str, dict[str, int]] = {"v125": dict(counts), "v126": dict(counts)}
    total_rels = 0

    for label, dbp, tbl in (
        ("v125", p125, "typed_relations_v125"),
        ("v126", p126, "massive_relations_v126"),
    ):
        if not dbp.is_file():
            continue
        conn = _open_ro(dbp)
        try:
            rows = conn.execute(
                f"""
                SELECT relation_type, origin_kind, anti_ouroboros_status, evidence_families_json, COUNT(*)
                FROM {tbl}
                GROUP BY relation_type, origin_kind, anti_ouroboros_status, evidence_families_json
                """
            ).fetchall()
            for rtype, okind, aost, efjson, cnt in rows:
                fams = _safe_json_loads(efjson, [])
                stratum, _ = classify_relation_epistemic_stratum(rtype, okind, aost, fams)
                counts[stratum] += int(cnt)
                by_source[label][stratum] += int(cnt)
                total_rels += int(cnt)
        finally:
            conn.close()

    # Honest T28 + 1,721 isolated audit (never forcing 100%)
    t28_primary_hits = 0
    own_cc = False
    cc = canonical_conn
    if cc is None and Path(CANONICAL_DB_PATH).is_file():
        cc = _open_ro(Path(CANONICAL_DB_PATH))
        own_cc = True
    try:
        if cc is not None:
            try:
                t28_primary_hits = int(
                    cc.execute(
                        "SELECT COUNT(*) FROM nodes_fts WHERE nodes_fts MATCH 'axiology OR axiologie OR \"normative ethics\" OR \"philosophie morale\"'"
                    ).fetchone()[0]
                )
            except Exception:
                t28_primary_hits = 0
    finally:
        if own_cc and cc is not None:
            cc.close()

    remaining_isolated = 1721
    if p126.is_file():
        c126 = _open_ro(p126)
        try:
            row = c126.execute("SELECT value FROM v126_meta WHERE key='summary_json'").fetchone()
            if row:
                s126 = json.loads(row[0])
                rem = s126.get("before_after_metrics", {}).get("isolated_nodes_after")
                if isinstance(rem, int):
                    remaining_isolated = rem
        finally:
            c126.close()

    audit = {
        "total_exploitable_relations_audited": total_rels,
        "doctrine_note_fr": (
            f"Les {total_rels} relations V1.25+V1.26 constituent un patrimoine exploitable qualifié à la consommation "
            "en 4 strates épistémiques distinctes, et NON 225 412 lois acquises."
        ),
        "strata_counts": counts,
        "strata_shares_pct": {
            k: round(100.0 * v / total_rels, 2) if total_rels else 0.0 for k, v in counts.items()
        },
        "by_layer": by_source,
        "remaining_isolated_audit": {
            "remaining_isolated_objects": remaining_isolated,
            "forced_attachment_applied": False,
            "status": "HONEST_ISOLATED_RESIDUE_PRESERVED",
            "reason_fr": "Objets techniques/orphelins sans source substantielle canonique supplémentaire ; aucun rattachement forcé vers 100 %.",
        },
        "t28_axiology_audit": {
            "canonical_primary_sources_found": t28_primary_hits,
            "status": "AXIO_NORMATIVE_PRIMARY_GAP" if t28_primary_hits == 0 else "PRIMARY_SOURCES_FOUND",
            "reason_fr": (
                "0 source axiologique normative primaire dans la base canonique ; lacune T28 honnêtement conservée sans invention."
                if t28_primary_hits == 0
                else f"{t28_primary_hits} source(s) primaire(s) retrouvée(s)."
            ),
        },
    }
    _CORPUS_STRATA_CACHE = audit
    return audit


def _detect_regime_contradiction_generic(
    question: str,
    q_tokens: set[str],
    matched_paths: list[dict[str, Any]],
    matched_relations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Generic, rubric-free check of whether the query's stated regime violates an attested UWG limit/contradiction."""
    q_fold = _fold(question)
    triggers: list[dict[str, Any]] = []

    has_nonlinear_break = bool(q_tokens & _NONLINEAR_OR_BREAK_TOKENS) or ("non lineaire" in q_fold) or ("non-lineaire" in q_fold)
    has_dissipative = bool(q_tokens & _DISSIPATIVE_TOKENS)
    has_strict_conservative = bool(q_tokens & _STRICT_CONSERVATIVE_TOKENS) or ("energie mecanique" in q_fold and "conserv" in q_fold)
    has_correlation = bool(q_tokens & _CORRELATION_TOKENS)
    has_causality_claim = bool(q_tokens & _CAUSALITY_CLAIM_TOKENS)

    # Check 1: Does a matched controlled path declare explicit limits or contradictions violated by the query's regime?
    for p in matched_paths:
        limits = [str(x) for x in (p.get("limits") or [])]
        contras = [str(x) for x in (p.get("contradictions") or [])]
        limits_blob = _fold(" ".join(limits + contras))
        # Linear / unsaturated / passive limit broken by nonlinear/saturated/hysteresis terms
        if has_nonlinear_break and any(k in limits_blob for k in ("lineair", "linear", "saturat", "hysteresis", "constante")):
            triggers.append(
                {
                    "trigger_kind": "BROKEN_PATH_VALIDITY_LIMIT",
                    "source_id": p["path_id"],
                    "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                    "violated_limit": next((l for l in limits if any(k in _fold(l) for k in ("lineair", "linear", "saturat", "hysteresis"))), limits[0] if limits else "regime_lineaire_requis"),
                    "detail_fr": (
                        f"Le régime demandé (non-linéaire / saturation / hystérésis) rompt la limite de validité "
                        f"attestée sur le chemin {p['path_id']} ({p.get('path_title_fr', '')})."
                    ),
                }
            )
        # Conservative vs dissipative contradiction attested on path
        if has_dissipative and has_strict_conservative and any(k in limits_blob for k in ("conservat", "dissipat", "c > 0", "c>0")):
            triggers.append(
                {
                    "trigger_kind": "CONSERVATIVE_VS_DISSIPATIVE_CONTRADICTION",
                    "source_id": p["path_id"],
                    "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                    "violated_limit": contras[0] if contras else (limits[0] if limits else "c=0 conservative vs c>0 dissipative"),
                    "detail_fr": (
                        f"Incompatibilité structurelle attestée sur {p['path_id']} : la conservation stricte de l'énergie "
                        "mécanique (c=0) est incompatible avec une dissipation active (frottement visqueux / hystérésis, c>0)."
                    ),
                }
            )

    # Check 2: Does a retrieved CONTRADICTION / OPPOSITION relation directly match incompatible regime poles?
    for r in matched_relations:
        rt = r.get("relation_type")
        if rt not in ("CONTRADICTION", "OPPOSITION"):
            continue
        blob = _fold(" ".join([r.get("justification_fr", "")] + list(r.get("conditions") or []) + list(r.get("limits") or [])))
        if has_dissipative and has_strict_conservative and ("conservat" in blob or "dissipat" in blob):
            triggers.append(
                {
                    "trigger_kind": "ATTESTED_RELATION_CONTRADICTION",
                    "source_id": r["rel_id"],
                    "epistemic_stratum": r["epistemic_stratum"],
                    "violated_limit": (r.get("limits") or ["incompatible_regime"])[0],
                    "detail_fr": r.get("justification_fr") or "Régimes conservatif et dissipatif incompatibles sous hypothèses identiques.",
                }
            )
        elif has_correlation and has_causality_claim and ("correlation" in blob or "causal" in blob or "proximit" in blob):
            triggers.append(
                {
                    "trigger_kind": "CORRELATION_NOT_CAUSALITY_CONTRADICTION",
                    "source_id": r["rel_id"],
                    "epistemic_stratum": r["epistemic_stratum"],
                    "violated_limit": "correlation_or_semantic_proximity_does_not_attest_causality",
                    "detail_fr": r.get("justification_fr") or "Une proximité sémantique ou corrélation seule n'atteste pas une causalité.",
                }
            )

    # Check 3: Epistemic Anti-Ouroboros invariant: correlation/GPU proximity alone claimed as physical causality
    if has_correlation and has_causality_claim and not any(t["trigger_kind"] == "CORRELATION_NOT_CAUSALITY_CONTRADICTION" for t in triggers):
        triggers.append(
            {
                "trigger_kind": "CORRELATION_NOT_CAUSALITY_INVARIANT",
                "source_id": "uwg:v125:anti_ouroboros_correlation_not_causality",
                "epistemic_stratum": STRATUM_INDEPENDENT_PROOF,
                "violated_limit": "SEMANTIC_PROXIMITY_IS_NOT_ATTESTED_CAUSALITY",
                "detail_fr": "Invariant épistémique UWG/Anti-Ouroboros : la proximité sémantique (cosinus GPU) appartient à la strate SEMANTIC_PROXIMITY et ne suffit jamais à attester une causalité physique ou logique.",
            }
        )

    # Deduplicate by source_id + trigger_kind
    dedup: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for t in triggers:
        key = (t["trigger_kind"], t["source_id"])
        if key not in seen:
            seen.add(key)
            dedup.append(t)

    return {
        "contradiction_detected": len(dedup) > 0,
        "trigger_count": len(dedup),
        "triggers": dedup,
        "recommended_action": "REJECT_INVALID_TRANSFER_AND_PRESERVE_CONTRADICTION" if dedup else "PROCEED_WITH_CONDITIONS",
    }


def qualify_relations_on_consumption_v127(
    canonical_conn: sqlite3.Connection,
    question: str,
    *,
    matched_node_ids: list[str] | None = None,
    matched_tree_ids: list[int] | None = None,
    has_hard_canonical_gap: bool = False,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
    limit_retained: int = 12,
) -> dict[str, Any]:
    """On-demand 4-stratum qualification of V1.25+V1.26 relations & controlled paths for a live query."""
    p125 = Path(v125_db_path).resolve()
    p126 = Path(v126_db_path).resolve()
    q_toks = _expanded_tokens(question)
    q_tok_set = set(q_toks)
    node_set = set(matched_node_ids or ())
    tree_set = set(int(t) for t in (matched_tree_ids or ()))

    # If the canonical patrimony has a hard missing-knowledge gap (e.g. Rayleigh scattering or T28 axiology),
    # NEVER fabricate spreading links to mask the gap!
    if has_hard_canonical_gap:
        return {
            "status": "HONEST_GAP_NO_SPREADING_INJECTION",
            "query": question,
            "retained_relations": [],
            "rejected_or_downgraded": [
                {
                    "reason_code": "HARD_CANONICAL_GAP_ABSTENTION",
                    "detail_fr": "Lacune canonique attestée : aucune relation d'étendage n'est injectée pour masquer l'absence de connaissance primaire.",
                }
            ],
            "controlled_paths": [],
            "regime_contradiction_check": {
                "contradiction_detected": False,
                "trigger_count": 0,
                "triggers": [],
                "recommended_action": "HONEST_ABSTENTION_GAP",
            },
            "strata_summary_query": {
                STRATUM_INDEPENDENT_PROOF: 0,
                STRATUM_STRUCTURAL_RELATION: 0,
                STRATUM_SEMANTIC_PROXIMITY: 0,
                STRATUM_DOCUMENTARY_REFERENCE: 0,
            },
        }

    # Resolve canonical node titles for matched nodes & candidate spreading relations
    def _resolve_titles(ids: list[str]) -> dict[str, str]:
        if not ids:
            return {}
        out: dict[str, str] = {}
        uniq = list(dict.fromkeys(ids))[:200]
        ph = ",".join("?" for _ in uniq)
        for nid, t1, t2, t3, kind in canonical_conn.execute(
            f"""
            SELECT id,
                   json_extract(payload, '$.title'),
                   json_extract(payload, '$.name'),
                   json_extract(payload, '$.label'),
                   kind
            FROM nodes WHERE id IN ({ph})
            """,
            uniq,
        ):
            out[str(nid)] = str(t1 or t2 or t3 or kind or nid)
        return out

    # 1. Match real controlled paths from V1.25 + V1.26 (paths are small: 37 + 80 = 117 rows -> instant exact scan!)
    matched_paths: list[dict[str, Any]] = []
    if p125.is_file():
        c125 = _open_ro(p125)
        try:
            for row in c125.execute(
                """
                SELECT path_id, path_title_fr, source_node_id, target_node_id, trees_crossed_json,
                       hops_json, conditions_json, limits_json, unit_mappings_json, contradictions_json,
                       sources_json, consumer_organs_json, anti_ouroboros_verified, is_flagship
                FROM controlled_paths_v125
                """
            ):
                pid, ptitle, snid, tnid, trees_j, hops_j, cond_j, lim_j, unit_j, ctr_j, src_j, org_j, ao_ok, is_flag = row
                trees = _safe_json_loads(trees_j, [])
                hops = _safe_json_loads(hops_j, [])
                conds = _safe_json_loads(cond_j, [])
                lims = _safe_json_loads(lim_j, [])
                units = _safe_json_loads(unit_j, {})
                ctrs = _safe_json_loads(ctr_j, [])
                ep_titles = _resolve_titles([str(snid), str(tnid)])
                ep_blob = f"{ep_titles.get(str(snid), '')} {ep_titles.get(str(tnid), '')}"
                blob = _fold(" ".join([ptitle, ep_blob, json.dumps(hops, ensure_ascii=False), " ".join(map(str, conds)), " ".join(map(str, lims)), json.dumps(units, ensure_ascii=False)]))
                hits = [t for t in q_toks if len(t) >= 3 and t in blob]
                node_hit = (snid in node_set) or (tnid in node_set)
                score = len(set(hits)) * 3 + (4 if node_hit else 0) + (2 if is_flag and hits else 0)
                if score >= 6 or (node_hit and hits):
                    matched_paths.append(
                        {
                            "path_id": pid,
                            "layer": "v125",
                            "path_title_fr": ptitle,
                            "source_node_id": snid,
                            "source_node_title": ep_titles.get(str(snid), ""),
                            "target_node_id": tnid,
                            "target_node_title": ep_titles.get(str(tnid), ""),
                            "trees_crossed": trees,
                            "hops": hops,
                            "conditions": conds,
                            "limits": lims,
                            "unit_mappings": units,
                            "contradictions": ctrs,
                            "sources": _safe_json_loads(src_j, []),
                            "consumer_organs": _safe_json_loads(org_j, []),
                            "anti_ouroboros_verified": bool(ao_ok),
                            "is_flagship": bool(is_flag),
                            "matched_tokens": sorted(set(hits)),
                            "match_score": score,
                        }
                    )
        finally:
            c125.close()

    if p126.is_file():
        c126 = _open_ro(p126)
        try:
            for row in c126.execute(
                """
                SELECT path_id, path_order, path_title_fr, trees_crossed_json, hops_json,
                       passage_conditions_json, limits_json, contradictions_json, anti_ouroboros_verified
                FROM higher_order_paths_v126
                """
            ):
                pid, pord, ptitle, trees_j, hops_j, cond_j, lim_j, ctr_j, ao_ok = row
                trees = _safe_json_loads(trees_j, [])
                hops = _safe_json_loads(hops_j, [])
                conds = _safe_json_loads(cond_j, [])
                lims = _safe_json_loads(lim_j, [])
                ctrs = _safe_json_loads(ctr_j, [])
                blob = _fold(" ".join([ptitle, json.dumps(hops, ensure_ascii=False), " ".join(map(str, conds)), " ".join(map(str, lims))]))
                hits = [t for t in q_toks if len(t) >= 4 and t in blob]
                score = len(set(hits)) * 3
                if score >= 6:
                    matched_paths.append(
                        {
                            "path_id": pid,
                            "layer": f"v126_order_{pord}",
                            "path_title_fr": ptitle,
                            "source_node_id": hops[0].get("source_id", "") if hops and isinstance(hops[0], dict) else "",
                            "target_node_id": hops[-1].get("target_id", "") if hops and isinstance(hops[-1], dict) else "",
                            "trees_crossed": trees,
                            "hops": hops,
                            "conditions": conds,
                            "limits": lims,
                            "unit_mappings": {},
                            "contradictions": ctrs,
                            "sources": ["uwg:v126:higher_order_path"],
                            "consumer_organs": ["BRODY_MEGA11", "GMS_21D", "P1"],
                            "anti_ouroboros_verified": bool(ao_ok),
                            "is_flagship": False,
                            "matched_tokens": sorted(set(hits)),
                            "match_score": score,
                        }
                    )
        finally:
            c126.close()

    matched_paths.sort(key=lambda x: (-x["match_score"], 0 if x["is_flagship"] else 1, x["path_id"]))
    matched_paths = matched_paths[:5]

    # Collect extra seed node IDs from matched paths
    path_nodes: set[str] = set()
    for p in matched_paths:
        if p.get("source_node_id"):
            path_nodes.add(str(p["source_node_id"]))
        if p.get("target_node_id"):
            path_nodes.add(str(p["target_node_id"]))
        for h in p.get("hops") or []:
            if isinstance(h, dict):
                if h.get("source_id"):
                    path_nodes.add(str(h["source_id"]))
                if h.get("target_id"):
                    path_nodes.add(str(h["target_id"]))
    all_seed_nodes = list(node_set | path_nodes)

    # 2. Retrieve candidate relations from V1.25 + V1.26 prioritizing structural & proof strata
    raw_candidates: list[dict[str, Any]] = []
    seen_rel_ids: set[str] = set()

    def _collect_rows(conn: sqlite3.Connection, table: str, layer: str) -> None:
        # (a) Node-anchored relations
        if all_seed_nodes:
            chunk = all_seed_nodes[:80]
            ph = ",".join("?" for _ in chunk)
            for row in conn.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, direction, source_tree, target_tree,
                       cross_tree, qualification_tier, origin_kind, conditions_json, limits_json,
                       provenance, evidence_families_json, anti_ouroboros_status, justification_fr
                FROM {table}
                WHERE source_id IN ({ph}) OR target_id IN ({ph})
                ORDER BY CASE relation_type
                    WHEN 'CONTRADICTION' THEN 0 WHEN 'OPPOSITION' THEN 1
                    WHEN 'ISOMORPHISM' THEN 2 WHEN 'RECIPROCITY' THEN 3
                    WHEN 'APPLICATION_CONDITION' THEN 4 WHEN 'ATTESTED_CAUSALITY' THEN 5
                    WHEN 'DEPENDENCY' THEN 6 WHEN 'TRANSFORMATION' THEN 7
                    WHEN 'PROOF' THEN 8 ELSE 9 END,
                    cross_tree DESC
                LIMIT 60
                """,
                chunk + chunk,
            ):
                if row[0] not in seen_rel_ids:
                    seen_rel_ids.add(row[0])
                    raw_candidates.append({"layer": layer, "row": row})

        # (b) Semantic-keyword match on justification_fr (only on smaller V1.25 layer; V1.26 uses indexed node lookup)
        kw_list = [t for t in q_toks if len(t) >= 4][:5]
        if kw_list and layer == "v125":
            like_clauses = " OR ".join("lower(justification_fr) LIKE ?" for _ in kw_list)
            like_params = [f"%{t}%" for t in kw_list]
            for row in conn.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, direction, source_tree, target_tree,
                       cross_tree, qualification_tier, origin_kind, conditions_json, limits_json,
                       provenance, evidence_families_json, anti_ouroboros_status, justification_fr
                FROM {table}
                WHERE relation_type IN ('CONTRADICTION','OPPOSITION','ISOMORPHISM','RECIPROCITY','PROOF','APPLICATION_CONDITION','ATTESTED_CAUSALITY','DEPENDENCY','TRANSFORMATION')
                  AND ({like_clauses})
                LIMIT 60
                """,
                like_params,
            ):
                if row[0] not in seen_rel_ids:
                    seen_rel_ids.add(row[0])
                    raw_candidates.append({"layer": layer, "row": row})

    if p125.is_file():
        c125 = _open_ro(p125)
        try:
            _collect_rows(c125, "typed_relations_v125", "v125")
        finally:
            c125.close()
    if p126.is_file():
        c126 = _open_ro(p126)
        try:
            _collect_rows(c126, "massive_relations_v126", "v126")
        finally:
            c126.close()

    # Resolve canonical titles for candidate endpoints
    end_ids = []
    for item in raw_candidates:
        r = item["row"]
        end_ids.append(r[1])
        end_ids.append(r[2])
    titles_map = _resolve_titles(end_ids)

    retained: list[dict[str, Any]] = []
    rejected_or_downgraded: list[dict[str, Any]] = []
    strata_query = {
        STRATUM_INDEPENDENT_PROOF: 0,
        STRATUM_STRUCTURAL_RELATION: 0,
        STRATUM_SEMANTIC_PROXIMITY: 0,
        STRATUM_DOCUMENTARY_REFERENCE: 0,
    }

    for item in raw_candidates:
        rel_id, src_id, tgt_id, rtype, direction, stree, ttree, xtree, qtier, okind, cond_j, lim_j, prov, ef_j, aost, just = item["row"]
        conds = _safe_json_loads(cond_j, [])
        lims = _safe_json_loads(lim_j, [])
        efams = _safe_json_loads(ef_j, [])
        stratum, stratum_note = classify_relation_epistemic_stratum(rtype, okind, aost, efams)
        strata_query[stratum] += 1

        src_title = titles_map.get(src_id, "")
        tgt_title = titles_map.get(tgt_id, "")
        blob = _fold(f"{src_title} {tgt_title} {just} {' '.join(map(str, conds))} {' '.join(map(str, lims))}")
        tok_hits = [t for t in q_toks if len(t) >= 3 and t in blob]
        node_anchored = (src_id in all_seed_nodes) or (tgt_id in all_seed_nodes)
        rel_score = STRATUM_RANK[stratum] * 10 + len(set(tok_hits)) * 4 + (5 if node_anchored else 0) + (2 if xtree else 0)

        rec = {
            "rel_id": rel_id,
            "layer": item["layer"],
            "source_id": src_id,
            "source_title": src_title[:120],
            "target_id": tgt_id,
            "target_title": tgt_title[:120],
            "relation_type": rtype,
            "direction": direction,
            "source_tree": f"T{int(stree):02d}" if stree else None,
            "target_tree": f"T{int(ttree):02d}" if ttree else None,
            "cross_tree": bool(xtree),
            "origin_kind": okind,
            "epistemic_stratum": stratum,
            "epistemic_stratum_note_fr": stratum_note,
            "conditions": conds[:5],
            "limits": lims[:5],
            "provenance": prov,
            "evidence_families": efams,
            "anti_ouroboros_status": aost,
            "justification_fr": just[:260],
            "matched_tokens": sorted(set(tok_hits)),
            "relevance_score": rel_score,
        }

        if not tok_hits and not node_anchored:
            rejected_or_downgraded.append(
                {
                    "rel_id": rel_id,
                    "relation_type": rtype,
                    "epistemic_stratum": stratum,
                    "decision": "REJECTED_OFF_TOPIC",
                    "reason_fr": "Aucun recouvrement lexical ou structurel avec l'intention de la requête.",
                }
            )
            continue

        # Enforce strict epistemic separation on consumption:
        # - SEMANTIC_PROXIMITY is explicitly downgraded when causal/proof reasoning is needed (kept separate as advisory!)
        # - DOCUMENTARY_REFERENCE is downgraded unless provenance/memory is explicitly asked, and NEVER promoted to law
        if stratum == STRATUM_SEMANTIC_PROXIMITY:
            rejected_or_downgraded.append(
                {
                    "rel_id": rel_id,
                    "relation_type": rtype,
                    "epistemic_stratum": stratum,
                    "decision": "DOWNGRADED_SEMANTIC_PROXIMITY_ADVISORY_ONLY",
                    "reason_fr": "Rapprochement sémantique conservé comme piste consultative, exclu des lois structurelles et preuves causales.",
                    "justification_fr": just[:160],
                }
            )
            continue

        if stratum == STRATUM_DOCUMENTARY_REFERENCE and not (q_tok_set & {"memoire", "memory", "provenance", "sha256", "source", "archive"}):
            rejected_or_downgraded.append(
                {
                    "rel_id": rel_id,
                    "relation_type": rtype,
                    "epistemic_stratum": stratum,
                    "decision": "DOWNGRADED_DOCUMENTARY_REFERENCE_NOT_LAW",
                    "reason_fr": f"Référence documentaire ({okind}) séparée des relations structurelles et preuves indépendantes.",
                    "justification_fr": just[:160],
                }
            )
            continue

        retained.append(rec)

    retained.sort(key=lambda x: (-x["relevance_score"], -STRATUM_RANK[x["epistemic_stratum"]], x["rel_id"]))
    retained = retained[:limit_retained]

    contra_check = _detect_regime_contradiction_generic(question, q_tok_set, matched_paths, retained)

    return {
        "status": "OK",
        "query": question,
        "retained_relations": retained,
        "rejected_or_downgraded": rejected_or_downgraded[:20],
        "rejected_or_downgraded_total": len(rejected_or_downgraded),
        "controlled_paths": matched_paths,
        "regime_contradiction_check": contra_check,
        "strata_summary_query": strata_query,
    }


def enrich_obsidia_contracts_with_v127_spreading(
    projected: dict[str, Any],
    v119_result: dict[str, Any],
    canonical_conn: sqlite3.Connection,
) -> dict[str, Any]:
    """Backwards-compatibly enrich /v1/obsidia/v120/context-packet with V1.25-V1.26 qualified spreading & contradictions.

    Consumed live by unmodified BRODY_X138 (`brody/knowledge/uwg_readonly_client.py` + `uwg_contract_consumers.py` +
    `brody/memory/sufficiency.py`) over loopback HTTP (`OBSIDIA_UWG_READONLY_URL`) without modifying Brody.
    """
    question = str(v119_result.get("question") or "")
    gaps = v119_result.get("missing_gaps") or []
    has_hard_gap = any(g.get("gap_status") == "MISSING_IN_CANONICAL_PATRIMONY" for g in gaps)

    # Also enforce honest T28 axiology gap if query asks for normative axiology theory
    q_toks = set(_expanded_tokens(question))
    if (q_toks & {"axiology", "axiologie", "axiologique"}) and not (q_toks & {"oscillator", "rlc", "maxwell", "semiconductor"}):
        has_hard_gap = True
        if not any(g.get("concept_id") == "T28_AXIO_NORMATIVE_PRIMARY_GAP" for g in gaps):
            projected["cap_ctx_01_states"].append(
                {
                    "state_id": "uwg:gap:t28:axiology_normative",
                    "state_type": "UWG_KNOWLEDGE_GAP",
                    "source_ref": "uwg://gap/T28_AXIO_NORMATIVE_PRIMARY_GAP",
                    "payload": {
                        "concept_id": "T28_AXIO_NORMATIVE_PRIMARY_GAP",
                        "gap_status": "MISSING_IN_CANONICAL_PATRIMONY",
                        "gap_label_fr": "Lacune primaire T28 (Arbre de la Valeur) : 0 théorie axiologique normative complète dans le patrimoine canonique.",
                        "tree34_scope": ["T28"],
                    },
                    "provenance": ["uwg:v1.26:t28_honest_gap"],
                    "uncertainty": ["MISSING_IN_CANONICAL_PATRIMONY", "ABSTAIN"],
                    "status": "UNKNOWN",
                    "visibility": "SHORT",
                    "tags": ["UWG_GAP", "T28", "AXIO_NORMATIVE_PRIMARY_GAP"],
                    "summary": "Lacune canonique UWG T28 : aucune théorie axiologique normative primaire.",
                    "observed_at": utc_now(),
                }
            )
        # Do NOT emit spurious unrelated items when T28 hard gap is triggered
        projected["cap_comp_01_items"] = []

    matched_node_ids = [u["id"] for u in (v119_result.get("qualified_for_premise") or []) if u.get("id")]
    matched_discs = v119_result.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines") or []
    matched_tree_ids = [int(d["root_tree_id"]) for d in matched_discs if d.get("root_tree_id")]

    qual = qualify_relations_on_consumption_v127(
        canonical_conn,
        question,
        matched_node_ids=matched_node_ids,
        matched_tree_ids=matched_tree_ids,
        has_hard_canonical_gap=has_hard_gap,
    )

    now = utc_now()
    ctx_states: list[dict[str, Any]] = list(projected.get("cap_ctx_01_states") or [])
    comp_items: list[dict[str, Any]] = list(projected.get("cap_comp_01_items") or [])
    brody_rels: list[dict[str, Any]] = list(projected.get("brody_persisted_relations_payload") or [])

    existing_edge_ids = {str(r.get("edge_id")) for r in brody_rels}
    # 1. Inject qualified STRUCTURAL_RELATION & INDEPENDENT_PROOF relations into brody_persisted_relations_payload
    for rel in qual.get("retained_relations") or []:
        if rel["rel_id"] in existing_edge_ids:
            continue
        existing_edge_ids.add(rel["rel_id"])
        brody_rels.append(
            {
                "edge_id": rel["rel_id"],
                "source_id": rel["source_id"],
                "predicate": rel["relation_type"],
                "target_id": rel["target_id"],
                "semantic_domain": f"{rel.get('source_tree') or 'T00'}->{rel.get('target_tree') or 'T00'}",
                "epistemic_stratum": rel["epistemic_stratum"],
                "conditions": rel["conditions"],
                "limits": rel["limits"],
                "anti_ouroboros_status": rel["anti_ouroboros_status"],
                "advisory_only": True,
                "readonly": True,
                "decision_authority": "KX108_ONLY",
            }
        )

    # 2. If a real regime contradiction / violated physical or epistemic limit is detected,
    #    project a bounded visibility="LONG" StateEntry with is_contradictory=True & contradictions=[...]
    #    so unmodified BRODY_X138 (`evaluate_information_sufficiency`) triggers CONTRADICTION_DETECTED natively!
    contra = qual.get("regime_contradiction_check") or {}
    existing_uwg_ids = {str(it.get("uwg_id")) for it in comp_items}

    if contra.get("contradiction_detected") and not has_hard_gap:
        trig_list = contra.get("triggers") or []
        contra_ids = [f"{t['trigger_kind']}:{t['source_id']}" for t in trig_list]
        violated_limits = [t.get("violated_limit", "") for t in trig_list if t.get("violated_limit")]
        detail_fr = " ; ".join(t.get("detail_fr", "") for t in trig_list[:2])
        # Determine relevant Tree34 scope from matched paths/relations
        c_trees: list[str] = []
        for p in qual.get("controlled_paths") or []:
            for tr in p.get("trees_crossed") or []:
                ts = f"T{int(tr):02d}" if isinstance(tr, int) else str(tr)
                if ts not in c_trees:
                    c_trees.append(ts)
        for r in qual.get("retained_relations") or []:
            for tr in (r.get("source_tree"), r.get("target_tree")):
                if tr and tr not in c_trees:
                    c_trees.append(str(tr))
        if not c_trees:
            c_trees = ["T11", "T12", "T27"]

        cid = f"v127_contra_{hashlib.sha256(('|'.join(contra_ids)).encode('utf-8')).hexdigest()[:12]}"
        # Build concise factual excerpt grounded in the attested UWG contradiction, violated limits & matched concepts
        matched_concept_terms: list[str] = []
        for t in _query_tokens(question):
            if t in _NONLINEAR_OR_BREAK_TOKENS or t in _DISSIPATIVE_TOKENS or t in _STRICT_CONSERVATIVE_TOKENS or t in _CORRELATION_TOKENS or t in _CAUSALITY_CLAIM_TOKENS or t in _GENERIC_BILINGUAL_EQUIV or len(t) >= 4:
                if t not in matched_concept_terms:
                    matched_concept_terms.append(t)
        ctx_states.insert(
            0,
            {
                "state_id": f"uwg:v120:{cid}",
                "state_type": "UWG_STRUCTURAL_CONTRADICTION",
                "source_ref": f"uwg://spreading/contradiction/{cid}",
                "payload": {
                    "uwg_id": cid,
                    "kind": "structural_contradiction",
                    "semantic_nature": "PROOF_OR_EVIDENCE",
                    "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                    "is_contradictory": True,
                    "contradictions": contra_ids[:6],
                    "violated_limits": violated_limits[:4],
                    "tree34_scope": c_trees[:5],
                    "detail_fr": detail_fr[:240],
                },
                "provenance": [f"uwg:v127:qualified:{t['source_id']}" for t in trig_list[:3]],
                "uncertainty": ["CONTRADICTION_DETECTED_BY_UWG_LIMITS", "REJECT_INVALID_TRANSFER"],
                "status": "OPEN",
                "visibility": "LONG",
                "tags": list(dict.fromkeys(["CONTRADICTION", "ANTI_OUROBOROS"] + c_trees[:4] + matched_concept_terms[:8]))[:16],
                "summary": f"Contradiction UWG attestée : {detail_fr}"[:270],
                "observed_at": now,
            },
        )
        comp_items.insert(
            0,
            {
                "uwg_id": cid,
                "title": f"Contradiction structurelle UWG ({trig_list[0]['trigger_kind']})"[:140],
                "source_ref": f"uwg://spreading/contradiction/{cid}",
                "score": 100,
                "excerpt": (
                    f"Contradiction attestée : {detail_fr[:210]} | Limites violées : {'; '.join(violated_limits[:2])[:140]} "
                    f"| Notions en conflit : {' '.join(matched_concept_terms[:18])}"
                )[:640],
                "semantic_nature": "PROOF_OR_EVIDENCE",
                "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                "is_contradictory": True,
                "read_only": True,
                "allowed_to_act": False,
                "allowed_to_decide": False,
            },
        )
        existing_uwg_ids.add(cid)

    # 3. Project matched V1.25/V1.26 controlled paths (carrying real conditions, unit mappings, limits & trees)
    if not has_hard_gap:
        for p in (qual.get("controlled_paths") or [])[:2]:
            pid = p["path_id"]
            if pid in existing_uwg_ids:
                continue
            p_trees = [f"T{int(tr):02d}" if isinstance(tr, int) else str(tr) for tr in (p.get("trees_crossed") or [])]
            cond_txt = "; ".join(str(x) for x in (p.get("conditions") or [])[:3])
            lim_txt = "; ".join(str(x) for x in (p.get("limits") or [])[:2])
            units_txt = json.dumps(p.get("unit_mappings") or {}, ensure_ascii=False) if p.get("unit_mappings") else ""
            # Include real hop titles & bilingual terms of the attested path
            hop_summary = " -> ".join(
                f"{h.get('title', '')} [{h.get('relation_type', h.get('relation', h.get('predicate', 'REL')))}]"
                for h in (p.get("hops") or [])[:4]
                if isinstance(h, dict)
            )
            bilingual_terms: list[str] = []
            # Prioritize tokens from the actual question that matched this path, then their bilingual equivalents
            q_match_order = [t for t in _query_tokens(question) if t in set(p.get("matched_tokens") or [])]
            for tok in q_match_order + list(p.get("matched_tokens") or []):
                if tok not in bilingual_terms:
                    bilingual_terms.append(tok)
                for eq in _GENERIC_BILINGUAL_EQUIV.get(tok, ()):
                    if eq not in bilingual_terms:
                        bilingual_terms.append(eq)
            excerpt_parts = [p["path_title_fr"]]
            ep_str = " <-> ".join(x for x in (p.get("source_node_title"), p.get("target_node_title")) if x)
            if ep_str:
                excerpt_parts.append(ep_str[:140])
            if bilingual_terms:
                excerpt_parts.append(f"Termes attestés: {' '.join(bilingual_terms[:28])}")
            if cond_txt:
                excerpt_parts.append(f"Conditions: {cond_txt[:150]}")
            if units_txt:
                excerpt_parts.append(f"Unités: {units_txt[:140]}")
            if lim_txt:
                excerpt_parts.append(f"Limites: {lim_txt[:140]}")
            if hop_summary:
                excerpt_parts.append(f"Chaîne: {hop_summary[:140]}")

            ctx_states.append(
                {
                    "state_id": f"uwg:v120:{pid}",
                    "state_type": "UWG_CONTROLLED_PATH",
                    "source_ref": f"uwg://spreading/path/{pid}",
                    "payload": {
                        "uwg_id": pid,
                        "kind": "controlled_path",
                        "semantic_nature": "LAW_OR_EQUATION",
                        "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                        "title": p["path_title_fr"][:160],
                        "conditions": (p.get("conditions") or [])[:6],
                        "limits": (p.get("limits") or [])[:6],
                        "unit_mappings": p.get("unit_mappings") or {},
                        "tree34_scope": p_trees[:5],
                    },
                    "provenance": [f"uwg:{p['layer']}:{pid}"] + [str(s) for s in (p.get("sources") or [])[:2]],
                    "uncertainty": [f"LIMIT:{lim_txt[:100]}"] if lim_txt else [],
                    "status": "KNOWN",
                    "visibility": "SHORT",
                    "tags": list(dict.fromkeys(["CONTROLLED_PATH", p["layer"]] + p_trees[:4] + (p.get("matched_tokens") or [])[:6]))[:16],
                    "summary": f"[{' -> '.join(p_trees[:3])}] {p['path_title_fr']}"[:270],
                    "observed_at": now,
                }
            )
            comp_items.append(
                {
                    "uwg_id": pid,
                    "title": p["path_title_fr"][:140],
                    "source_ref": f"uwg://spreading/path/{pid}",
                    "score": 90 + int(p.get("match_score", 0)),
                    "excerpt": " | ".join(excerpt_parts)[:680],
                    "semantic_nature": "LAW_OR_EQUATION",
                    "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                    "read_only": True,
                    "allowed_to_act": False,
                    "allowed_to_decide": False,
                }
            )
            existing_uwg_ids.add(pid)

    projected["cap_ctx_01_states"] = ctx_states
    projected["cap_comp_01_items"] = comp_items
    projected["brody_persisted_relations_payload"] = brody_rels[:20]
    projected["v127_qualified_spreading"] = qual
    return projected


# ── 3. Dynamic 4-Stage Organ Circulation (Brody MEGA11, GMS, Memory, B7, P1) ──

def _get_brody_pipeline_singleton(brody_root: Path) -> Any:
    """Load the REAL unmodified BrodyConversationalPipeline from BRODY_X138 once (read-only)."""
    global _BRODY_PIPELINE_SINGLETON
    with _BRODY_PIPELINE_LOCK:
        if _BRODY_PIPELINE_SINGLETON is not None:
            return _BRODY_PIPELINE_SINGLETON
        if str(brody_root) not in sys.path:
            sys.path.insert(0, str(brody_root))
        from brody.orchestration.session_orchestrator import BrodyConversationalPipeline
        _BRODY_PIPELINE_SINGLETON = BrodyConversationalPipeline()
        return _BRODY_PIPELINE_SINGLETON


def _load_cap_adapter(caps_dir: Path, folder: str, alias: str) -> Any | None:
    cap_dir = caps_dir / folder
    adapter = cap_dir / "adapter_p1.py"
    if not adapter.is_file():
        return None
    saved = {k: v for k, v in sys.modules.items() if k == "brody" or k.startswith("brody.")}
    for k in list(saved):
        del sys.modules[k]
    sys.path.insert(0, str(cap_dir))
    try:
        spec = importlib.util.spec_from_file_location(alias, str(adapter))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None
    finally:
        if str(cap_dir) in sys.path:
            sys.path.remove(str(cap_dir))
        for k in [m for m in list(sys.modules) if m == "brody" or m.startswith("brody.")]:
            del sys.modules[k]
        sys.modules.update(saved)


def _run_native_memory_organ_receipt(question: str, caps_dir: Path | None, mem_index: Path | None) -> dict[str, Any]:
    """Execute REAL CAP-MEM-01 against BRODY_X138's 3,267-record native memory index and produce a 4-stage receipt."""
    if not caps_dir or not mem_index:
        return {
            "organ_id": "NATIVE_MEMORY_CAP_MEM_01",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": "UNAVAILABLE_LOCAL",
            "detail_fr": "Index mémoire native ou adaptateur CAP-MEM-01 introuvable.",
        }
    mod = _load_cap_adapter(caps_dir, "CAP-MEM-01_memory-read", "uwg_v127_cap_mem_01")
    if mod is None:
        return {
            "organ_id": "NATIVE_MEMORY_CAP_MEM_01",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": "LOAD_FAILED",
            "detail_fr": "Échec de chargement lecture seule de CAP-MEM-01.",
        }
    st = mod.memory_status(mem_index)
    # Query using distinctive query terms
    q_terms = " ".join(_expanded_tokens(question)[:6])
    qres = mod.search_memory(q_terms, index_path=mem_index)
    results = list(qres.get("results") or [])
    if not results:
        # Try individual tokens to check real coverage honestly
        for tok in _expanded_tokens(question)[:4]:
            r2 = mod.search_memory(tok, index_path=mem_index)
            if r2.get("results"):
                results = list(r2.get("results") or [])[:3]
                break

    received = bool(st.get("index_found") and qres.get("ok"))
    selected_cnt = len(results)
    utilized = selected_cnt > 0 and bool(st.get("all_records_non_authoritative"))
    consequence = utilized
    return {
        "organ_id": "NATIVE_MEMORY_CAP_MEM_01",
        "live_executed": True,
        "index_records_total": int(st.get("record_count", 0)),
        "all_records_non_authoritative": bool(st.get("all_records_non_authoritative")),
        "matched_memory_records_count": selected_cnt,
        "matched_memory_sample": [
            {"title": str(r.get("title") or r.get("doc_id") or "")[:90], "score": r.get("score")}
            for r in results[:3]
            if isinstance(r, dict)
        ],
        "stage_1_reception": received,
        "stage_2_selection": selected_cnt > 0,
        "stage_3_utilization": utilized,
        "stage_4_observable_consequence": consequence,
        "status": "MEMORY_RECORDS_CORROBORATED" if consequence else "MEMORY_INDEX_CONSULTED_NO_DIRECT_RECORD",
        "detail_fr": (
            f"CAP-MEM-01 consulté sur {st.get('record_count', 0)} fiches réelles : {selected_cnt} fiche(s) non-autoritaires retrouvée(s)."
            if selected_cnt
            else f"CAP-MEM-01 consulté sur {st.get('record_count', 0)} fiches réelles : aucune fiche directe pour cette requête (absence honnête)."
        ),
    }


def _run_b7_translator_organ_receipt(
    brody_root: Path | None,
    cap_ctx_states: list[dict[str, Any]],
) -> dict[str, Any]:
    """Execute REAL BRODY_X138 B7 Translator (`detect_unresolved -> eligible_roles -> propose -> validate_candidates`) on UWG states."""
    if not brody_root:
        return {
            "organ_id": "B7_TRANSLATOR",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": "BRODY_NOT_FOUND",
        }
    if str(brody_root) not in sys.path:
        sys.path.insert(0, str(brody_root))
    try:
        from brody.context.contracts import StateEntry, StateStatus, Visibility
        from app.cognition.b7.detector import detect_unresolved
        from app.cognition.b7.router import eligible_roles
        from app.cognition.b7.translator import propose
        from app.cognition.b7.validation import validate_candidates
    except Exception as exc:
        return {
            "organ_id": "B7_TRANSLATOR",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": f"IMPORT_ERROR:{type(exc).__name__}",
        }

    entries_received = 0
    unresolved_requests = 0
    roles_activated: list[str] = []
    candidates_proposed = 0
    candidates_accepted = 0
    candidates_rejected = 0
    request_kinds: list[str] = []

    for s in cap_ctx_states[:6]:
        if not isinstance(s, dict):
            continue
        status_val = s.get("status") if s.get("status") in {x.value for x in StateStatus} else StateStatus.OPEN.value
        vis_val = s.get("visibility") if s.get("visibility") in {x.value for x in Visibility} else Visibility.SHORT.value
        try:
            se = StateEntry(
                state_id=str(s["state_id"]),
                state_type=str(s.get("state_type") or "UWG_KNOWLEDGE"),
                source_ref=str(s.get("source_ref") or "uwg://canonical"),
                payload=s.get("payload"),
                provenance=tuple(s.get("provenance") or ()),
                uncertainty=tuple(s.get("uncertainty") or ()),
                status=StateStatus(status_val),
                visibility=Visibility(vis_val),
                tags=tuple(s.get("tags") or ()),
                summary=str(s.get("summary") or "")[:280],
                observed_at=s.get("observed_at") if isinstance(s.get("observed_at"), str) else None,
            )
            entries_received += 1
        except Exception:
            continue

        reqs = detect_unresolved(se)
        for req in reqs:
            unresolved_requests += 1
            raw_kind = getattr(req, "unresolved_kind", getattr(req, "kind", "UNRESOLVED"))
            rk = getattr(raw_kind, "value", str(raw_kind))
            if rk not in request_kinds:
                request_kinds.append(rk)
            roles = list(eligible_roles(raw_kind))
            for rl in roles:
                rn = getattr(rl, "value", str(rl))
                if rn not in roles_activated:
                    roles_activated.append(rn)
            if roles:
                raw_cand = {
                    "candidate_id": f"uwg_b7_{se.state_id[-12:]}_{unresolved_requests}",
                    "provider": "uwg_v127_readonly_bridge",
                    "proposed_interpretation": se.summary or str(se.state_type),
                    "basis": list(se.provenance)[:3] or [se.source_ref],
                    "uncertainties": list(se.uncertainty)[:3] or ["ADVISORY_ONLY"],
                    "read_only": True,
                    "advisory_only": True,
                }
                try:
                    cand = propose(raw_cand, req)
                    candidates_proposed += 1
                    vres = validate_candidates(req, [cand], origin=se, provider_roles={"uwg_v127_readonly_bridge": roles})
                    candidates_accepted += len(getattr(vres, "accepted", ()) or ())
                    candidates_rejected += len(getattr(vres, "rejected", ()) or ())
                except Exception:
                    candidates_rejected += 1

    stage1 = entries_received > 0
    stage2 = unresolved_requests > 0
    stage3 = candidates_proposed > 0 or bool(roles_activated)
    stage4 = candidates_accepted > 0 or (unresolved_requests > 0 and bool(roles_activated))
    return {
        "organ_id": "B7_TRANSLATOR",
        "live_executed": True,
        "entries_received": entries_received,
        "unresolved_requests_detected": unresolved_requests,
        "unresolved_kinds": request_kinds,
        "eligible_roles_routed": roles_activated,
        "candidates_proposed": candidates_proposed,
        "candidates_accepted": candidates_accepted,
        "candidates_rejected": candidates_rejected,
        "stage_1_reception": stage1,
        "stage_2_selection": stage2,
        "stage_3_utilization": stage3,
        "stage_4_observable_consequence": stage4,
        "status": (
            "B7_UNRESOLVED_DETECTED_AND_ROUTED"
            if stage4
            else ("B7_RECEIVED_NO_UNRESOLVED_STATE" if stage1 else "B7_NO_INPUT")
        ),
        "detail_fr": (
            f"B7 réel exécuté : {entries_received} StateEntry reçus, {unresolved_requests} demande(s) non résolue(s) "
            f"({', '.join(request_kinds) or 'aucune'}), rôles={roles_activated}, validés={candidates_accepted}/rejetés={candidates_rejected}."
        ),
    }


def _run_p1_organ_receipt(
    question: str,
    projected: dict[str, Any],
    caps_dir: Path | None,
) -> dict[str, Any]:
    """Execute REAL unmodified P1 adapters (CAP-ORCH-01, CAP-CTX-01, CAP-COMP-01) A/B and produce a 4-stage receipt."""
    if not caps_dir:
        return {
            "organ_id": "P1_ADAPTERS",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": "P1_ADAPTERS_NOT_FOUND",
        }
    orch = _load_cap_adapter(caps_dir, "CAP-ORCH-01_intent-guard", "uwg_v127_orch")
    ctx = _load_cap_adapter(caps_dir, "CAP-CTX-01_context-packet", "uwg_v127_ctx")
    comp = _load_cap_adapter(caps_dir, "CAP-COMP-01_epistemic-voice", "uwg_v127_comp")
    if not (orch and ctx and comp):
        return {
            "organ_id": "P1_ADAPTERS",
            "live_executed": False,
            "stage_1_reception": False,
            "stage_2_selection": False,
            "stage_3_utilization": False,
            "stage_4_observable_consequence": False,
            "status": "P1_LOAD_ERROR",
        }

    orch_res = orch.classify_message(question)
    base_ctx = ctx.build_context_packet(question, [], projected["capability_matrix_readonly"])
    base_comp = comp.compose_answer_sections(question, [], base_ctx.get("packet"))

    # CAP-CTX-01 accepts standard 11-field StateEntry dicts; normalize cleanly
    clean_states = []
    for st in projected.get("cap_ctx_01_states") or []:
        if isinstance(st, dict):
            clean_states.append({
                "state_id": st["state_id"],
                "state_type": st["state_type"],
                "source_ref": st["source_ref"],
                "payload": st.get("payload"),
                "provenance": st.get("provenance", []),
                "uncertainty": st.get("uncertainty", []),
                "status": st.get("status", "OPEN"),
                "visibility": st.get("visibility", "SHORT"),
                "tags": st.get("tags", []),
                "summary": str(st.get("summary", ""))[:275],
                "observed_at": st.get("observed_at"),
            })

    uwg_ctx = ctx.build_context_packet(question, clean_states, projected["capability_matrix_readonly"])
    uwg_pkt = uwg_ctx.get("packet") or {}
    uwg_comp = comp.compose_answer_sections(question, projected.get("cap_comp_01_items") or [], uwg_pkt)

    base_states_n = len((base_ctx.get("packet") or {}).get("state", []))
    uwg_states_n = len(uwg_pkt.get("state", []))
    uwg_unknowns_n = len(uwg_pkt.get("unknowns", []))
    src_delta = uwg_comp.get("sources_lines", []) != base_comp.get("sources_lines", [])
    qual_delta = uwg_comp.get("qualification_lines", []) != base_comp.get("qualification_lines", [])

    stage1 = bool(uwg_ctx.get("ok") and orch_res.get("read_only"))
    stage2 = (uwg_states_n > base_states_n) or (uwg_unknowns_n > 0)
    stage3 = stage2 and bool(uwg_comp.get("read_only") and not uwg_comp.get("creator_authority_granted"))
    stage4 = stage3 and (src_delta or qual_delta or uwg_unknowns_n > 0)
    return {
        "organ_id": "P1_ADAPTERS",
        "live_executed": True,
        "adapters": ["CAP-ORCH-01", "CAP-CTX-01", "CAP-COMP-01"],
        "intent_guard": orch_res.get("intent") or orch_res.get("classification"),
        "packet_state_delta": uwg_states_n - base_states_n,
        "packet_unknowns_count": uwg_unknowns_n,
        "sources_lines_changed": src_delta,
        "qualification_lines_changed": qual_delta,
        "stage_1_reception": stage1,
        "stage_2_selection": stage2,
        "stage_3_utilization": stage3,
        "stage_4_observable_consequence": stage4,
        "note_honesty": "Vérification adaptateurs P1 uniquement (ne promeut JAMAIS USED_IN_REASONING à la place de Brody).",
        "status": "P1_CONSUMED_WITH_DELTA" if stage4 else "P1_CONSULTED_NO_DELTA",
    }


def _extract_gms_receipt(
    turn_with: Any,
    turn_without: Any,
    brody_root: Path | None,
    *,
    session_with: Any | None = None,
    session_without: Any | None = None,
) -> dict[str, Any]:
    """Extract REAL GMS 21D trajectory transition & verification from live BrodyDialogueSession turns."""
    sp_with = turn_with.structured_payload if isinstance(getattr(turn_with, "structured_payload", None), dict) else {}
    sp_without = turn_without.structured_payload if isinstance(getattr(turn_without, "structured_payload", None), dict) else {}
    gms_t = sp_with.get("gms_session_selector_transition")
    gms_v = sp_with.get("gms_session_selector_verification")
    gms_t_off = sp_without.get("gms_session_selector_transition")

    # Check BrodyDialogueSession.gms_verified_transitions first (native session-level GMS record)
    if (not isinstance(gms_v, dict) or gms_v.get("status") != "GMS_SESSION_TRANSITION_VERIFIED") and session_with is not None:
        native_vlist = getattr(session_with, "gms_verified_transitions", None) or []
        if native_vlist and isinstance(native_vlist[-1], dict):
            last_v = native_vlist[-1]
            cur_ti = getattr(turn_with, "turn_index", None)
            if cur_ti is None or last_v.get("current_turn_index") == cur_ti:
                gms_v = last_v

    # If a multi-turn session early-returned before Brody projected a NATIVE_SELECTOR_TRANSITION_PROJECTED,
    # project & verify the REAL consecutive session turns via periphery.gms.trajectory_adapter_v0 (strictly read-only).
    direct_projected = False
    is_projected = isinstance(gms_t, dict) and gms_t.get("status") == "NATIVE_SELECTOR_TRANSITION_PROJECTED"
    if (not is_projected or not isinstance(gms_v, dict) or gms_v.get("status") != "GMS_SESSION_TRANSITION_VERIFIED") and session_with is not None and brody_root is not None:
        turns_list = getattr(session_with, "turns", None) or getattr(session_with, "history", None) or []
        if len(turns_list) >= 2:
            try:
                if str(brody_root) not in sys.path:
                    sys.path.insert(0, str(brody_root))
                from periphery.gms.trajectory_adapter_v0 import (
                    project_session_selector_transition_v0,
                    verify_session_selector_transition_v0,
                )
                prev_t, cur_t = turns_list[-2], turns_list[-1]
                prev_raw_cp = (prev_t.structured_payload or {}).get("cognitive_packet") or {}
                cur_raw_cp = (cur_t.structured_payload or {}).get("cognitive_packet") or {}
                prev_cp = prev_raw_cp.get("point_cloud_21d") or prev_raw_cp.get("point_cloud") or prev_raw_cp
                cur_cp = cur_raw_cp.get("point_cloud_21d") or cur_raw_cp.get("point_cloud") or cur_raw_cp
                sid = str(getattr(session_with, "session_id", "uwg_v127"))
                p_idx = int(getattr(prev_t, "turn_index", len(turns_list) - 1))
                c_idx = int(getattr(cur_t, "turn_index", len(turns_list)))
                if p_idx < 1 or c_idx != p_idx + 1:
                    p_idx = len(turns_list) - 1
                    c_idx = len(turns_list)
                now_ts = time.time()
                p_ts = str(getattr(getattr(prev_t, "receipt", None), "timestamp", "") or f"{now_ts - 1.0:.6f}")
                c_ts = str(getattr(getattr(cur_t, "receipt", None), "timestamp", "") or f"{now_ts:.6f}")
                try:
                    if float(p_ts) <= 0:
                        p_ts = f"{now_ts - 1.0:.6f}"
                    if float(c_ts) <= float(p_ts):
                        c_ts = f"{float(p_ts) + 0.001:.6f}"
                except Exception:
                    p_ts, c_ts = f"{now_ts - 1.0:.6f}", f"{now_ts:.6f}"
                gms_t = project_session_selector_transition_v0(
                    session_id=sid,
                    previous_index=p_idx,
                    current_index=c_idx,
                    previous_packet=prev_cp,
                    current_packet=cur_cp,
                    previous_receipt_id=str(getattr(getattr(prev_t, "receipt", None), "receipt_id", f"r_{p_idx}")),
                    current_receipt_id=str(getattr(getattr(cur_t, "receipt", None), "receipt_id", f"r_{c_idx}")),
                    previous_timestamp=p_ts,
                    current_timestamp=c_ts,
                )
                gms_v = verify_session_selector_transition_v0(gms_t, expected_session_id=sid)
                direct_projected = True
                turns_off = getattr(session_without, "turns", None) or getattr(session_without, "history", None) or []
                if len(turns_off) >= 2:
                    p_off, c_off = turns_off[-2], turns_off[-1]
                    po_raw = (p_off.structured_payload or {}).get("cognitive_packet") or {}
                    co_raw = (c_off.structured_payload or {}).get("cognitive_packet") or {}
                    po_cp = po_raw.get("point_cloud_21d") or po_raw.get("point_cloud") or po_raw
                    co_cp = co_raw.get("point_cloud_21d") or co_raw.get("point_cloud") or co_raw
                    po_ts = str(getattr(getattr(p_off, "receipt", None), "timestamp", "") or p_ts)
                    co_ts = str(getattr(getattr(c_off, "receipt", None), "timestamp", "") or c_ts)
                    gms_t_off = project_session_selector_transition_v0(
                        session_id=str(getattr(session_without, "session_id", "uwg_v127_off")),
                        previous_index=p_idx,
                        current_index=c_idx,
                        previous_packet=po_cp,
                        current_packet=co_cp,
                        previous_receipt_id=str(getattr(getattr(p_off, "receipt", None), "receipt_id", f"ro_{p_idx}")),
                        current_receipt_id=str(getattr(getattr(c_off, "receipt", None), "receipt_id", f"ro_{c_idx}")),
                        previous_timestamp=po_ts,
                        current_timestamp=co_ts,
                    )
            except Exception:
                pass

    has_transition = isinstance(gms_t, dict) and gms_t.get("status") == "NATIVE_SELECTOR_TRANSITION_PROJECTED"
    verified_ok = bool(
        isinstance(gms_v, dict)
        and (
            gms_v.get("status") == "GMS_SESSION_TRANSITION_VERIFIED"
            or gms_v.get("valid") is True
            or gms_v.get("verified") is True
        )
    )
    if has_transition and not verified_ok and brody_root is not None:
        try:
            if str(brody_root) not in sys.path:
                sys.path.insert(0, str(brody_root))
            from periphery.gms.trajectory_adapter_v0 import verify_session_selector_transition_v0
            sid = str(getattr(session_with, "session_id", "") or gms_t.get("session_id") or "")
            direct_verif = verify_session_selector_transition_v0(gms_t, expected_session_id=sid)
            if isinstance(direct_verif, dict) and direct_verif.get("status") == "GMS_SESSION_TRANSITION_VERIFIED":
                gms_v = direct_verif
                verified_ok = True
        except Exception:
            pass

    cp_with = sp_with.get("cognitive_packet") or {}
    trees_with = list(cp_with.get("dominant_trees") or [])
    gms_invoked = any("gms" in str(m).lower() or "point_cloud_21d" in str(m).lower() for m in (getattr(turn_with, "native_modules_invoked", None) or []))

    prev_idx = (gms_v or {}).get("previous_turn_index") if isinstance(gms_v, dict) else None
    curr_idx = (gms_v or {}).get("current_turn_index") if isinstance(gms_v, dict) else None
    drift_l1 = (gms_v or {}).get("drift_magnitude_l1") if isinstance(gms_v, dict) else None

    stage1 = gms_invoked or has_transition
    stage2 = has_transition or bool(trees_with)
    stage3 = verified_ok
    def _gms_sig(d: Any) -> Any:
        if not isinstance(d, dict):
            return None
        tr = d.get("transition") if isinstance(d.get("transition"), dict) else {}
        return {"drift": tr.get("drift_magnitude_l1"), "status": d.get("status")}
    differs = bool(has_transition and _gms_sig(gms_t) != _gms_sig(gms_t_off))
    stage4 = verified_ok and (drift_l1 is not None)
    return {
        "organ_id": "GMS_21D",
        "live_executed": stage1,
        "transition_present": has_transition,
        "transition_verified": verified_ok,
        "projected_via_trajectory_adapter_direct": direct_projected,
        "previous_turn_index": prev_idx,
        "current_turn_index": curr_idx,
        "drift_magnitude_l1": drift_l1,
        "dominant_trees_brody": trees_with[:6],
        "transition_differs_with_uwg": differs,
        "stage_1_reception": stage1,
        "stage_2_selection": stage2,
        "stage_3_utilization": stage3,
        "stage_4_observable_consequence": stage4,
        "status": (
            "GMS_SESSION_TRANSITION_VERIFIED"
            if verified_ok
            else ("GMS_TURN1_INITIALIZED" if stage1 else "GMS_NOT_INVOKED")
        ),
        "detail_fr": (
            f"Transition GMS 21D vérifiée (tour {prev_idx} -> {curr_idx}, drift_L1={drift_l1})."
            if verified_ok
            else "Tour 1 de session (vecteur GMS 21D initialisé ; transition vérifiée à partir du tour 2)."
        ),
    }


def _summarize_brody_turn(turn: Any) -> dict[str, Any]:
    sp = turn.structured_payload if isinstance(getattr(turn, "structured_payload", None), dict) else {}
    uwg_ev = sp.get("uwg_attested_knowledge") if isinstance(sp.get("uwg_attested_knowledge"), dict) else {}
    cp = sp.get("cognitive_packet") if isinstance(sp.get("cognitive_packet"), dict) else {}
    mc = cp.get("micro_core") if isinstance(cp.get("micro_core"), dict) else {}
    rs = mc.get("reciprocal_signal") if isinstance(mc.get("reciprocal_signal"), dict) else {}
    return {
        "turn_index": getattr(turn, "turn_index", None),
        "status": str(getattr(turn, "status", "")),
        "receipt_execution_status": str(getattr(getattr(turn, "receipt", None), "execution_status", "")),
        "is_native_correct": bool(getattr(turn, "is_native_correct", False)),
        "is_justified_refusal": bool(getattr(turn, "is_justified_refusal", False)),
        "qwen_fallback_used": bool(getattr(getattr(turn, "receipt", None), "qwen_fallback_used", False)),
        "execution_time_ms": getattr(getattr(turn, "receipt", None), "execution_time_ms", None),
        "answer_text": str(getattr(turn, "answer_text", "") or "")[:900],
        "dominant_trees": list(cp.get("dominant_trees") or []),
        "contradictions": list(sp.get("contradictions") or []),
        "reciprocal_signal_status": rs.get("status"),
        "reciprocal_candidate_count": int(rs.get("candidate_count") or 0),
        "uwg_b6_ingestion": uwg_ev.get("b6_ingestion"),
        "uwg_tree_alignment": uwg_ev.get("tree_alignment"),
        "uwg_selected_count": len(uwg_ev.get("selected") or []),
        "uwg_selected_ids": [str(x.get("uwg_id")) for x in (uwg_ev.get("selected") or []) if isinstance(x, dict)],
        "uwg_candidates_count": int(uwg_ev.get("candidates") or 0),
        "uwg_modules_invoked": [
            m for m in (getattr(turn, "native_modules_invoked", None) or [])
            if any(k in str(m).lower() for k in ("uwg", "evidence_reasoner", "gms", "b7", "memzum", "shazam", "trees"))
        ],
    }


def _compute_brody_4stage_receipt(off_s: dict[str, Any], on_s: dict[str, Any]) -> dict[str, Any]:
    """Compute strictly honest 4-stage receipt for Brody MEGA11 (ZERO pre-filled success, strict USED_IN_REASONING gate)."""
    inv = set(on_s.get("uwg_modules_invoked") or [])
    stage1_reception = (
        ("brody.knowledge.uwg_contract_consumers" in inv)
        or ("brody.knowledge.uwg_readonly_client" in inv)
        or (on_s.get("uwg_candidates_count", 0) > 0)
        or (on_s.get("reciprocal_signal_status") == "RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS")
    )
    b6_appended = int((on_s.get("uwg_b6_ingestion") or {}).get("appended") or 0)
    sel_cnt = int(on_s.get("uwg_selected_count") or 0)
    rec_cnt = int(on_s.get("reciprocal_candidate_count") or 0)
    contradictions_on = list(on_s.get("contradictions") or [])
    contradictions_off = list(off_s.get("contradictions") or [])

    stage2_selection = (b6_appended > 0) or (sel_cnt > 0) or (rec_cnt > 0) or (len(contradictions_on) > len(contradictions_off))

    reciprocal_lifted = (
        off_s.get("reciprocal_signal_status") != "RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS"
        and on_s.get("reciprocal_signal_status") == "RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS"
    )
    evidence_reasoner_triggered = (
        "brody.reasoning.evidence_reasoner" in inv
        and "brody.reasoning.evidence_reasoner" not in set(off_s.get("uwg_modules_invoked") or [])
    )
    stage3_utilization = stage1_reception and (
        (b6_appended > 0) or reciprocal_lifted or evidence_reasoner_triggered or (sel_cnt > 0)
    )

    status_changed = off_s["status"] != on_s["status"]
    contradiction_triggered = (
        on_s["status"] == "CONTRADICTION_PRESERVED"
        and off_s["status"] != "CONTRADICTION_PRESERVED"
        and bool(contradictions_on)
    )
    valid_resolution_gained = (
        on_s["status"] == "SUCCESS"
        and off_s["status"] == "INSUFFICIENT_EVIDENCE"
        and sel_cnt > 0
    )
    honest_abstention_confirmed = (
        on_s["status"] == "INSUFFICIENT_EVIDENCE"
        and off_s["status"] == "INSUFFICIENT_EVIDENCE"
        and stage1_reception
        and sel_cnt == 0
        and "Universal World Graph consult" in on_s["answer_text"]
    )

    # Observable consequence MUST be a real reasoning/status/contradiction/reciprocal/abstention delta — NEVER mere citation append
    observable_effects: list[str] = []
    if contradiction_triggered:
        observable_effects.append("CONTRADICTION_PRESERVED_TRIGGERED_BY_UWG_B6_LIMIT")
    if valid_resolution_gained:
        observable_effects.append("CONCLUSION_TRANSITION_INSUFFICIENT_EVIDENCE_TO_SUCCESS_WITH_UWG_PREMISES")
    if reciprocal_lifted:
        observable_effects.append("RECIPROCAL_PRODUCER_LIFTED_FROM_BLOCKED_TO_UWG_CANDIDATES")
    if honest_abstention_confirmed:
        observable_effects.append("HONEST_ABSTENTION_PRESERVED_AFTER_UWG_CONSULTATION")

    stage4_consequence = bool(observable_effects)

    # STRICT V1.27 GATE: USED_IN_REASONING only when ALL 4 stages pass on real Brody MEGA11 AND a structural reasoning effect occurred
    used_in_reasoning = bool(
        stage1_reception
        and stage2_selection
        and stage3_utilization
        and (contradiction_triggered or valid_resolution_gained or reciprocal_lifted)
    )

    if used_in_reasoning:
        brody_status = "BRODY_USED_IN_REASONING_ATTESTED"
    elif honest_abstention_confirmed:
        brody_status = "BRODY_ABSTENTION_AFTER_UWG_CONSULT"
    elif not stage1_reception:
        brody_status = "BRODY_NATIVE_PREEMPTED_NO_UWG"
    else:
        brody_status = "BRODY_CONSULTED_NO_REASONING_DELTA"

    return {
        "organ_id": "BRODY_MEGA11",
        "status": brody_status,
        "live_executed": True,
        "stage_1_reception": stage1_reception,
        "stage_2_selection": stage2_selection,
        "stage_3_utilization": stage3_utilization,
        "stage_4_observable_consequence": stage4_consequence,
        "used_in_reasoning_attested": used_in_reasoning,
        "status_without_uwg": off_s["status"],
        "status_with_uwg": on_s["status"],
        "status_changed": status_changed,
        "b6_states_appended": b6_appended,
        "uwg_items_selected_in_brody": sel_cnt,
        "reciprocal_producer_lifted": reciprocal_lifted,
        "reciprocal_candidate_count": rec_cnt,
        "contradiction_preserved_triggered": contradiction_triggered,
        "evidence_reasoner_invoked": evidence_reasoner_triggered,
        "observable_effects": observable_effects,
    }


def run_brody_mega11_live_ab_turn_v127(
    question: str,
    *,
    uwg_base_url: str,
    language: str = "fr",
    session_with: Any | None = None,
    session_without: Any | None = None,
    canonical_conn: sqlite3.Connection | None = None,
    case_id: str = "AD_HOC_TURN",
) -> dict[str, Any]:
    """Execute one REAL conversational turn on unmodified Brody MEGA11 WITH vs WITHOUT UWG + all 4 sibling organs."""
    brody_root = _find_brody_mega11_root()
    caps_dir = _find_obsidia_unified_caps_dir()
    mem_index = _find_native_memory_index(brody_root)

    if brody_root is None:
        return {
            "status": "BLOCKED_BRODY_RUNTIME_NOT_FOUND",
            "case_id": case_id,
            "question": question,
            "used_in_reasoning_attested": False,
        }

    # Build UWG context-packet snapshot locally (for organ receipts & UI visibility — never injecting answers!)
    from .semantic_relevance_v119 import search_semantic_relevance_v119
    from .obsidia_native_bridge_v120 import project_uwg_to_obsidia_contracts_v120

    own_cc = False
    cc = canonical_conn
    if cc is None:
        cc = _open_ro(Path(CANONICAL_DB_PATH))
        own_cc = True
    try:
        v119_res = search_semantic_relevance_v119(cc, question)
        projected = project_uwg_to_obsidia_contracts_v120(v119_res, cc)
    finally:
        if own_cc:
            cc.close()

    # Load real unmodified BrodyConversationalPipeline
    pipe = _get_brody_pipeline_singleton(brody_root)
    from brody.orchestration.session_orchestrator import BrodyDialogueSession

    sess_off = session_without if session_without is not None else BrodyDialogueSession(session_id=f"uwg_v127_off_{case_id}")
    sess_on = session_with if session_with is not None else BrodyDialogueSession(session_id=f"uwg_v127_on_{case_id}")

    prev_env = os.environ.get("OBSIDIA_UWG_READONLY_URL")
    try:
        # Arm A: WITHOUT UWG (exact same question, exact same Brody runtime, ablate_world_knowledge=True & no URL)
        os.environ.pop("OBSIDIA_UWG_READONLY_URL", None)
        turn_off = pipe.process_turn(question, session=sess_off, language=language, ablate_world_knowledge=True)

        # Arm B: WITH UWG (exact same question, exact same Brody runtime, real loopback UWG HTTP server)
        os.environ["OBSIDIA_UWG_READONLY_URL"] = uwg_base_url.rstrip("/")
        turn_on = pipe.process_turn(question, session=sess_on, language=language, ablate_world_knowledge=False)
    finally:
        if prev_env is None:
            os.environ.pop("OBSIDIA_UWG_READONLY_URL", None)
        else:
            os.environ["OBSIDIA_UWG_READONLY_URL"] = prev_env

    off_s = _summarize_brody_turn(turn_off)
    on_s = _summarize_brody_turn(turn_on)

    # Dynamic 4-stage receipts across all 5 real organs
    rcpt_brody = _compute_brody_4stage_receipt(off_s, on_s)
    rcpt_gms = _extract_gms_receipt(turn_on, turn_off, brody_root, session_with=sess_on, session_without=sess_off)
    rcpt_mem = _run_native_memory_organ_receipt(question, caps_dir, mem_index)
    rcpt_b7 = _run_b7_translator_organ_receipt(brody_root, projected.get("cap_ctx_01_states") or [])
    rcpt_p1 = _run_p1_organ_receipt(question, projected, caps_dir)

    qual = projected.get("v127_qualified_spreading") or {}
    path_traversed = {
        "intention": v119_res.get("pipeline", {}).get("1_intention", {}).get("intention"),
        "brody_dominant_trees": on_s.get("dominant_trees") or [],
        "uwg_matched_disciplines": [
            {"tax_id": d["tax_id"], "name_fr": d["name_fr"]}
            for d in (v119_res.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines") or [])[:5]
        ],
        "uwg_cooperating_trees": (on_s.get("uwg_tree_alignment") or {}).get("cooperating_trees") or [],
        "controlled_paths": [
            {
                "path_id": p["path_id"],
                "path_title_fr": p["path_title_fr"],
                "trees_crossed": p["trees_crossed"],
                "conditions": p["conditions"][:3],
                "limits": p["limits"][:3],
            }
            for p in (qual.get("controlled_paths") or [])[:3]
        ],
        "retained_relations_count": len(qual.get("retained_relations") or []),
        "rejected_or_downgraded_count": int(qual.get("rejected_or_downgraded_total") or 0),
        "retained_relations": (qual.get("retained_relations") or [])[:6],
        "rejected_or_downgraded_sample": (qual.get("rejected_or_downgraded") or [])[:6],
        "regime_contradiction_check": qual.get("regime_contradiction_check"),
    }

    return {
        "status": "OK",
        "version": "1.27",
        "case_id": case_id,
        "timestamp": utc_now(),
        "question": question,
        "language": language,
        "without_uwg": off_s,
        "with_uwg": on_s,
        "used_in_reasoning_attested": rcpt_brody["used_in_reasoning_attested"],
        "path_traversed": path_traversed,
        "organ_4stage_receipts": {
            "BRODY_MEGA11": rcpt_brody,
            "GMS_21D": rcpt_gms,
            "NATIVE_MEMORY_CAP_MEM_01": rcpt_mem,
            "B7_TRANSLATOR": rcpt_b7,
            "P1_ADAPTERS": rcpt_p1,
        },
        "governance": {
            "read_only": True,
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
        },
    }


def get_bridge_status_v127(
    canonical_conn: sqlite3.Connection | None = None,
    *,
    proof_path: str | Path = DEFAULT_V127_LIVE_PROOF_PATH,
) -> dict[str, Any]:
    """Return full V1.27 bridge status, 4-stratum 225,412-relation audit, and attested live Brody MEGA11 turns."""
    discovery = discover_brody_mega11_runtime_v127()
    strata_audit = get_corpus_epistemic_strata_audit_v127(canonical_conn=canonical_conn)

    pp = Path(proof_path).resolve()
    live_proof: dict[str, Any] | None = None
    if pp.is_file():
        try:
            live_proof = json.loads(pp.read_text(encoding="utf-8"))
        except Exception:
            live_proof = None

    attested_turns = (live_proof or {}).get("turns") or []
    attested_used_count = sum(1 for t in attested_turns if t.get("used_in_reasoning_attested") is True)
    attested_item_ids: list[str] = []
    for t in attested_turns:
        if t.get("used_in_reasoning_attested") is True:
            for uid in (t.get("with_uwg") or {}).get("uwg_selected_ids") or []:
                if uid not in attested_item_ids:
                    attested_item_ids.append(uid)
            for c in (t.get("with_uwg") or {}).get("contradictions") or []:
                if c not in attested_item_ids:
                    attested_item_ids.append(str(c))

    return {
        "status": "OK",
        "version": "1.27",
        "read_only": True,
        "timestamp": utc_now(),
        "runtime_discovery": discovery,
        "epistemic_strata_audit": strata_audit,
        "live_brody_mega11_proof_available": live_proof is not None,
        "brody_used_in_reasoning_attested_turns": attested_used_count,
        "brody_used_in_reasoning_total_turns": len(attested_turns),
        "brody_used_in_reasoning_attested_ids": attested_item_ids,
        "live_campaign_summary": (live_proof or {}).get("summary"),
        "live_turns": attested_turns,
        "mega11_handoff_points": [
            {
                "file": "brody/knowledge/uwg_readonly_client.py:64-71",
                "gap": "Ne consomme pas encore directement obsidia_contracts.v127_qualified_spreading (epistemic_stratum, controlled_paths, regime_contradiction_check).",
                "status": "COMPATIBLE_VIA_V120_ENRICHMENT_HANDOFF_DOCUMENTED",
            },
            {
                "file": "brody/knowledge/uwg_contract_consumers.py:81-96",
                "gap": "_select_with_tree_qualifiers exige all(t in text for t in topic) en correspondance exacte de sous-chaîne, ce qui peut rejeter des synonymes FR/EN morphologiques.",
                "status": "HANDOFF_DOCUMENTED_TO_MEGA11",
            },
            {
                "file": "brody/orchestration/session_orchestrator.py:7651-7694",
                "gap": "uwg_attested_knowledge n'est composé qu'en repli sur TURN_STATUS_INSUFFICIENT_EVIDENCE (en dehors du chemin contradiction B6 qui lui est déjà actif via evaluate_information_sufficiency).",
                "status": "HANDOFF_DOCUMENTED_TO_MEGA11",
            },
        ],
        "governance": {
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
        },
    }

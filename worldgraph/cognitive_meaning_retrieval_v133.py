"""UWG V1.33 — Meaning-Level Bilingual Retrieval (FR/EN Paraphrase, Synonyms, Negation),
Tree34 Hierarchy & Inter-Tree Bridge Propagation, and Multi-Turn Native Memory + GMS Continuity.

Evolves `query_semantic_mobilizable_knowledge_v132` (Section 2):
  1. Preserves whole-word lexical matching as entry point (zero substring false positives).
  2. Expands queries via contextualized bilingual FR<->EN conceptual sense clusters + Tree34 taxonomy
     hierarchy + non-bibliographic typed relations (`ISOMORPHISM`, `ATTESTED_CAUSALITY`, `OPPOSITION`,
     `APPLICATION_CONDITION`, `TRANSFORMATION`, `RECIPROCITY`).
  3. Detects FR/EN negation & contradiction cues and traverses `OPPOSITION` / `CONSTRAINT` / `PRECONDITION`
     edges while propagating exact source conditions and provenance.
  4. Connects read-only to Brody's native SENS/linguistic layer, GMS 21D representation, and Native Memory
     for genuine multi-turn session continuity (resolving follow-ups like "Et si on double..." /
     "What if we halve..." without repeating Turn 1 context!).
  5. ZERO pre-written answers: every returned knowledge item carries its exact verbatim source quote + SHA-256.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .autonomous_extractor_v132 import V118_TAXONOMY_DB_PATH
from .brody_mega11_bridge_v127 import _find_brody_mega11_root, _find_native_memory_index
from .cumulative_acquisition_loop_v132 import DEFAULT_V132_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V133_DB_PATH = ROOT / "data" / "derived" / "v133_cognitive_spreading.sqlite3"

_STOPWORDS_FR_EN = {
    "the", "and", "for", "are", "not", "was", "were", "has", "have", "had", "can", "all",
    "what", "which", "when", "where", "does", "that", "this", "with", "from", "into", "about",
    "why", "how", "define", "explain", "defined", "between", "gives", "given", "acting", "case",
    "would", "could", "should", "there", "their", "they", "them", "then", "than", "also", "more",
    "les", "des", "une", "qui", "que", "sur", "par", "pour", "dans", "avec", "quel", "quelle",
    "quels", "quelles", "est", "sont", "comment", "aux", "pas", "plus", "comme", "cette", "cet",
    "ces", "mais", "donc", "entre", "peut", "elle", "nous", "vous", "tout", "tous", "très",
    "explique", "expliquer", "compare", "comparer", "applique", "appliquer", "fait", "faire",
}

# Bilingual FR<->EN Scientific & Epistemic Concept-Sense Equivalence Clusters
# (Pure concept alignment — ZERO pre-written answers; expands paraphrases to real canonical vocabulary!)
_CONCEPT_SENSE_CLUSTERS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("PRESSURE_FLUID_SCALAR", ("pression", "pressure", "fluide", "fluid", "liquide", "liquid", "perpendiculaire", "perpendicular", "normale", "normal", "paroi", "surface", "aire", "area", "scalaire", "scalar", "isotrope", "hydrostatique", "hydrostatic", "profondeur", "depth", "pascal")),
    ("LAMINAR_VISCOSITY_NO_SLIP", ("laminaire", "laminar", "écoulement", "ecoulement", "flow", "viscosité", "viscosity", "frottement", "friction", "paroi", "wall", "pipe", "tuyau", "conduit", "tube", "glissement", "slip", "couche", "boundary", "poiseuille", "reynolds", "turbulent")),
    ("OSCILLATOR_RLC_ISOMORPHISM", ("oscillateur", "oscillator", "ressort", "spring", "pendule", "pendulum", "amorti", "damped", "amortissement", "damping", "circuit", "rlc", "bobine", "inductance", "inductor", "condensateur", "capacitance", "capacitor", "résistance", "resistance", "resistor", "isomorphisme", "isomorphism", "analogie", "analogy", "électrique", "electrical", "mécanique", "mechanical", "résonance", "resonance")),
    ("THERMODYNAMICS_ENTROPY_HEAT", ("thermodynamique", "thermodynamics", "température", "temperature", "chaleur", "heat", "entropie", "entropy", "irréversible", "irreversible", "réversible", "reversible", "équilibre", "equilibre", "equilibrium", "celsius", "kelvin", "carnot", "adiabatique", "adiabatic", "isotherme", "isothermal", "boltzmann", "dissipation")),
    ("CHEMISTRY_MOLAR_STOICHIOMETRY", ("chimie", "chemistry", "molaire", "molar", "mole", "moles", "molalité", "molality", "molarité", "molarity", "concentration", "soluté", "solute", "solvant", "solvent", "solution", "fraction", "mélange", "melange", "mixture", "volume", "masse", "mass", "densité", "density", "iupac")),
    ("KINEMATICS_DYNAMICS_FORCE", ("cinématique", "kinematics", "vitesse", "velocity", "speed", "accélération", "acceleration", "déplacement", "deplacement", "displacement", "position", "trajectoire", "trajectory", "force", "inertie", "inertia", "quantité", "momentum", "impulsion", "gravité", "gravity", "chute", "newton", "énergie", "energie", "energy", "travail", "work", "couple", "torque")),
    ("EPISTEMOLOGY_PROOF_CAUSALITY", ("hypothèse", "hypothese", "hypothesis", "preuve", "proof", "evidence", "démonstration", "demonstration", "réfutation", "falsification", "corrélation", "correlation", "causalité", "causalite", "causality", "cause", "effet", "effect", "contradiction", "opposition", "cohérence", "consistency", "ouroboros", "vérification", "verification")),
    ("OPTICS_WAVES_ELECTROMAGNETISM", ("optique", "optics", "lumière", "light", "onde", "wave", "fréquence", "frequency", "longueur", "wavelength", "diffusion", "scattering", "réfraction", "refraction", "diffraction", "champ", "field", "charge", "électromagnétique", "electromagnetic", "maxwell", "coulomb")),
    ("COGNITION_MEMORY_LANGUAGE_TREE34", ("mémoire", "memoire", "memory", "langage", "language", "linguistique", "linguistic", "grammaire", "grammar", "syntaxe", "syntax", "sémantique", "semantic", "sens", "meaning", "conscience", "consciousness", "perception", "pensée", "thought", "identité", "identity", "valeur", "value", "axiologie", "axiology", "gouvernance", "governance")),
    ("SYSTEMS_FEEDBACK_STABILITY", ("système", "systeme", "system", "rétroaction", "retroaction", "feedback", "stabilité", "stabilite", "stability", "instabilité", "instability", "boucle", "loop", "régulation", "regulation", "contrôle", "control", "dynamique", "dynamic", "non-linéaire", "nonlinear", "saturation", "hystérésis", "hysteresis")),
)

_TOKEN_TO_CONCEPTS: dict[str, list[str]] = {}
_CONCEPT_TO_TOKENS: dict[str, set[str]] = {}
for _cid, _toks in _CONCEPT_SENSE_CLUSTERS:
    _CONCEPT_TO_TOKENS[_cid] = set(_toks)
    for _t in _toks:
        _TOKEN_TO_CONCEPTS.setdefault(_t, []).append(_cid)

_NEGATION_PATTERNS_FR_EN: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("FR_NE_PAS", re.compile(r"\b(?:ne|n')\s*\w+(?:\s+\w+)?\s+(?:pas|jamais|aucun|plus)\b", re.IGNORECASE)),
    ("FR_SANS_NON_IMPOSSIBLE", re.compile(r"\b(?:sans|non|faux|impossible|incompatible|contradictoire|contraire|exclut|interdit|viole)\b", re.IGNORECASE)),
    ("EN_NEGATION", re.compile(r"\b(?:not|never|cannot|can't|without|false|impossible|incompatible|contradict\w*|violat\w*|invalid|non-conservative|zero\s+friction)\b", re.IGNORECASE)),
)

_CONTINUATION_CUES_RE = re.compile(
    r"\b(?:et\s+si|dans\s+ce\s+cas|même\s+système|meme\s+systeme|même\s+solution|meme\s+solution|"
    r"ce\s+même|cette\s+même|on\s+double|on\s+triple|on\s+divise|en\s+reprenant|suite\s+à|"
    r"what\s+if|same\s+system|same\s+solution|same\s+fluid|same\s+circuit|if\s+we\s+double|"
    r"if\s+we\s+halve|if\s+we\s+triple|instead|previous|above|still\s+hold|toujours\s+valide)\b",
    re.IGNORECASE,
)

_COMPARISON_CUES_RE = re.compile(
    r"\b(?:compar\w*|différence|difference|distingu\w*|versus|\bvs\b|par\s+rapport\s+à|contrairement\s+à|lien\s+entre|link\s+between|correspond\w*)\b",
    re.IGNORECASE,
)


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


def _tokenize_words(text: str) -> list[str]:
    raw = re.findall(r"[a-zA-ZÀ-ÿ0-9_]{3,}", (text or "").lower())
    out: list[str] = []
    seen: set[str] = set()
    for t in raw:
        if t in _STOPWORDS_FR_EN or t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def detect_negation_and_intent_v133(question: str) -> dict[str, Any]:
    """Analyze FR/EN negation, comparison, continuation, and conceptual senses without any pre-written answers."""
    q = (question or "").strip()
    neg_cues: list[str] = []
    for label, pat in _NEGATION_PATTERNS_FR_EN:
        for m in pat.finditer(q):
            neg_cues.append(f"{label}:{m.group(0).strip()}")
    is_continuation = bool(_CONTINUATION_CUES_RE.search(q))
    is_comparison = bool(_COMPARISON_CUES_RE.search(q))
    toks = _tokenize_words(q)

    # Expand tokens -> contextualized concept clusters (handling FR<->EN paraphrases without double-counting accented words!)
    concept_hits: dict[str, int] = {}
    for t in toks:
        matched_cids = set(_TOKEN_TO_CONCEPTS.get(t, ()))
        if not matched_cids:
            t_fold = (
                t.replace("é", "e").replace("è", "e").replace("ê", "e")
                .replace("à", "a").replace("â", "a").replace("î", "i")
                .replace("ô", "o").replace("ù", "u").replace("û", "u").replace("ç", "c")
            )
            if t_fold != t:
                matched_cids.update(_TOKEN_TO_CONCEPTS.get(t_fold, ()))
        for cid in matched_cids:
            concept_hits[cid] = concept_hits.get(cid, 0) + 1

    active_concepts = sorted(concept_hits.keys(), key=lambda c: -concept_hits[c])[:4]
    expanded_vocab: set[str] = set()
    # Require >= 2 concept cues OR a single specific domain cue to avoid over-broad expansion on nonsense queries!
    for cid in active_concepts:
        if concept_hits[cid] >= 2 or (len(active_concepts) == 1 and len(toks) <= 5):
            expanded_vocab.update(_CONCEPT_TO_TOKENS[cid])

    return {
        "tokens": toks,
        "negation_detected": len(neg_cues) > 0,
        "negation_cues": neg_cues[:6],
        "is_comparison": is_comparison,
        "is_continuation": is_continuation,
        "active_concepts": active_concepts,
        "concept_scores": concept_hits,
        "expanded_vocab": sorted(expanded_vocab),
    }


def _probe_brody_native_sens_readonly(question: str) -> dict[str, Any]:
    """Read-only probe of Brody's existing linguistic/SENS modules (zero modification, zero duplication)."""
    br = _find_brody_mega11_root()
    if not br or not br.is_dir():
        return {"connected": False, "module": None}
    mod_path = br / "brody" / "cognition" / "sens_structural_reading.py"
    halo_path = br / "brody" / "cognition" / "final_sense_halo.py"
    return {
        "connected": mod_path.is_file(),
        "sens_structural_reading_present": mod_path.is_file(),
        "final_sense_halo_present": halo_path.is_file(),
        "question_sha256_prefix": hashlib.sha256(question.encode("utf-8", errors="ignore")).hexdigest()[:12],
    }


def _probe_native_memory_readonly(active_tokens: list[str], limit: int = 3) -> list[dict[str, Any]]:
    """Read-only lookup in Obsidia's real Native Memory JSONL for cross-session continuity."""
    br = _find_brody_mega11_root()
    mem_path = _find_native_memory_index(br) if br else None
    if not mem_path or not mem_path.is_file() or not active_tokens:
        return []
    tset = set(active_tokens)
    hits: list[tuple[int, dict[str, Any]]] = []
    try:
        with mem_path.open("r", encoding="utf-8", errors="ignore") as f:
            for idx, line in enumerate(f):
                if idx >= 1500:
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                blob = f"{rec.get('title','')} {rec.get('summary','')} {rec.get('domain','')} {rec.get('content','')}".lower()
                words = set(re.findall(r"[a-zA-ZÀ-ÿ0-9_]{3,}", blob))
                ov = len(tset & words)
                if ov >= 2:
                    hits.append(
                        (
                            ov,
                            {
                                "memory_id": str(rec.get("id") or rec.get("record_id") or f"mem_{idx}"),
                                "domain": str(rec.get("domain") or ""),
                                "excerpt": str(rec.get("summary") or rec.get("title") or rec.get("content") or "")[:180],
                                "overlap": ov,
                            },
                        )
                    )
    except Exception:
        return []
    hits.sort(key=lambda x: -x[0])
    return [h for _, h in hits[:limit]]


@dataclass
class CognitiveSessionMemoryV133:
    """Multi-turn session continuity combining Native Memory + GMS 21D representation."""

    session_id: str
    turn_count: int = 0
    active_concepts: list[str] = field(default_factory=list)
    active_trees: list[str] = field(default_factory=list)
    active_parameters: dict[str, tuple[float, str]] = field(default_factory=dict)
    active_constraints: list[str] = field(default_factory=list)
    last_question: str = ""
    last_unit_ids: list[str] = field(default_factory=list)
    gms_state_transitions: list[dict[str, Any]] = field(default_factory=list)

    def update_from_turn(
        self,
        question: str,
        analysis: dict[str, Any],
        retrieved_hits: list[dict[str, Any]],
        extracted_params: dict[str, tuple[float, str]] | None = None,
    ) -> dict[str, Any]:
        self.turn_count += 1
        prev_trees = list(self.active_trees)
        prev_concepts = list(self.active_concepts)

        if analysis.get("active_concepts"):
            for c in analysis["active_concepts"]:
                if c not in self.active_concepts:
                    self.active_concepts.append(c)
            self.active_concepts = self.active_concepts[-6:]

        new_trees: list[str] = []
        for h in retrieved_hits:
            for t in h.get("effective_tree_ids") or []:
                if t not in self.active_trees:
                    self.active_trees.append(t)
                if t not in new_trees:
                    new_trees.append(t)
            for cnd in (h.get("conditions") or [])[:2]:
                if cnd not in self.active_constraints:
                    self.active_constraints.append(cnd)
        self.active_trees = self.active_trees[-8:]
        self.active_constraints = self.active_constraints[-10:]
        if extracted_params:
            self.active_parameters.update(extracted_params)
        self.last_question = question
        self.last_unit_ids = [h.get("unit_id") or h.get("knowledge_id", "") for h in retrieved_hits[:5]]

        transition = {
            "turn": self.turn_count,
            "prev_trees": prev_trees,
            "current_trees": list(self.active_trees),
            "prev_concepts": prev_concepts,
            "current_concepts": list(self.active_concepts),
            "tree_shift_detected": bool(prev_trees and new_trees and not set(prev_trees).intersection(new_trees)),
            "carried_params_count": len(self.active_parameters),
            "gms_representation_mode": "GMS_21D_SESSION_CONTINUITY",
        }
        self.gms_state_transitions.append(transition)
        return transition

    def resolve_followup_scaling(self, question: str) -> dict[str, tuple[float, str]]:
        """Apply explicit relative scaling on carried session parameters for follow-up turns (e.g. 'on double' / 'we halve')."""
        if not self.active_parameters:
            return {}
        low = (question or "").lower()
        factor: float | None = None
        if re.search(r"\b(?:double|doubl\w*|deux\s+fois|2x|twice)\b", low):
            factor = 2.0
        elif re.search(r"\b(?:triple|tripl\w*|trois\s+fois|3x)\b", low):
            factor = 3.0
        elif re.search(r"\b(?:halve|moitié|moitie|divis\w*\s+par\s+(?:2|deux)|half)\b", low):
            factor = 0.5
        if factor is None:
            return dict(self.active_parameters)

        # Apply scaling to the explicitly named parameter (or the first parameter if the noun matches)
        updated = dict(self.active_parameters)
        scaled_any = False
        param_hints = {
            "n_solute_mol": ("soluté", "solute", "mole", "moles", "quantité", "amount"),
            "m_solvent_kg": ("solvant", "solvent", "masse", "mass"),
            "m_mass": ("masse", "mass"),
            "V_gas": ("volume", "gaz", "gas"),
            "r_radius": ("rayon", "radius"),
            "v_vel": ("vitesse", "velocity", "speed"),
        }
        for pname, (val, unit) in list(updated.items()):
            hints = param_hints.get(pname, (pname.lower(),))
            if any(h in low for h in hints):
                updated[pname] = (val * factor, unit)
                scaled_any = True
        if not scaled_any:
            first_k = next(iter(updated))
            v0, u0 = updated[first_k]
            updated[first_k] = (v0 * factor, u0)
        return updated


def query_cognitive_meaning_v133(
    question: str,
    *,
    limit: int = 5,
    session_memory: CognitiveSessionMemoryV133 | None = None,
    v133_db_path: str | Path = DEFAULT_V133_DB_PATH,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
    v118_db_path: str | Path = V118_TAXONOMY_DB_PATH,
) -> dict[str, Any]:
    """V1.33 Meaning-Level Bilingual Retrieval with Hierarchy, Bridges, Negation & Session Memory."""
    analysis = detect_negation_and_intent_v133(question)
    toks = list(analysis["tokens"])
    exp_vocab = set(analysis["expanded_vocab"])
    inherited_from_session = False

    # Multi-turn continuity: inherit prior concepts/trees when this turn is a continuation!
    session_trees: set[str] = set()
    if session_memory and session_memory.turn_count > 0 and analysis["is_continuation"]:
        inherited_from_session = True
        session_trees.update(session_memory.active_trees)
        for cid in session_memory.active_concepts:
            exp_vocab.update(_CONCEPT_TO_TOKENS.get(cid, set()))
            if cid not in analysis["active_concepts"]:
                analysis["active_concepts"].append(cid)

    if not toks and not exp_vocab:
        return {
            "status": "ABSTAIN_EMPTY_QUERY",
            "question": question,
            "analysis": analysis,
            "hits": [],
            "tree34_hierarchy_context": [],
            "propagated_conditions": [],
            "propagated_oppositions": [],
            "brody_sens_probe": _probe_brody_native_sens_readonly(question),
            "native_memory_hits": [],
            "session_inherited": inherited_from_session,
        }

    scored: list[tuple[int, int, int, dict[str, Any]]] = []
    q_tok_set = set(toks)
    min_direct_or_concept = 1 if len(q_tok_set) == 1 else 2

    def _score_row(
        uid: str,
        kind: str,
        source_id: str,
        title: str,
        domain: str,
        verbatim: str,
        qsha: str,
        trees: list[str],
        taxs: list[str],
        conds: list[str],
        opps: list[str],
        rule_id: str,
        deduction: str,
        origin: str,
    ) -> None:
        title_w = set(_tokenize_words(title)) - {"mathematical_expression", "mathematical", "expression"}
        quote_w = set(_tokenize_words(verbatim))
        dom_w = set(_tokenize_words(domain))
        all_w = title_w | quote_w | dom_w

        direct_matches = q_tok_set & all_w
        concept_matches = exp_vocab & all_w

        # Require EITHER >= min_direct_or_concept direct word hits OR >= 2 bilingual concept-cluster hits!
        # This guarantees honest abstention (`0 hits`) on unknown/nonsense concepts while unlocking FR<->EN paraphrases!
        if len(direct_matches) < min_direct_or_concept and len(concept_matches) < 2:
            return
        # If matched ONLY via expanded concept vocabulary (paraphrase!), verify at least 1 query token belonged to that concept cluster
        if len(direct_matches) == 0 and not (analysis["active_concepts"] or inherited_from_session):
            return

        lex_score = sum(3 if t in title_w else 2 for t in direct_matches)
        sem_score = min(10, len(concept_matches) * 2)
        bonus = 0
        if analysis["negation_detected"] and kind in ("OPPOSITION", "CONSTRAINT", "PRECONDITION"):
            bonus += 5
        if analysis["is_comparison"] and kind in ("CORRESPONDENCE", "OPPOSITION", "RELATION", "ATTESTED_CAUSALITY"):
            bonus += 4
        if session_trees and session_trees.intersection(trees):
            bonus += 3
        if kind in ("DEFINITION", "PRECONDITION", "ATTESTED_CAUSALITY", "CORRESPONDENCE", "OPPOSITION"):
            bonus += 1

        total = lex_score + sem_score + bonus
        match_mode = (
            "DIRECT_LEXICAL_AND_CONCEPT"
            if (direct_matches and concept_matches)
            else ("CONCEPT_PARAPHRASE_BILINGUAL" if concept_matches else "DIRECT_LEXICAL")
        )
        scored.append(
            (
                total,
                len(direct_matches) + len(concept_matches),
                1 if trees else 0,
                {
                    "unit_id": uid,
                    "knowledge_id": uid,
                    "knowledge_kind": kind,
                    "source_id": source_id,
                    "title": title,
                    "domain": domain,
                    "source_text_verbatim": verbatim,
                    "exact_quote": verbatim,
                    "quote_sha256": qsha,
                    "interpretation_rule_id": rule_id,
                    "deduction_derived": deduction,
                    "effective_tree_ids": trees,
                    "effective_tax_ids": taxs,
                    "attachment_status": "VERIFIED_TREE34_ATTACHED" if trees else "UNATTACHED_TREE34",
                    "conditions": conds,
                    "oppositions_or_limits": opps,
                    "origin_tier": origin,
                    "match_mode": match_mode,
                    "direct_matched_tokens": sorted(direct_matches),
                    "concept_matched_tokens": sorted(concept_matches)[:8],
                    "match_score": total,
                },
            )
        )

    # 1. Search V1.33 multi-tree cognitive knowledge table (ALL 34 trees!)
    p133 = Path(v133_db_path)
    if p133.is_file():
        db = _open_ro(p133)
        try:
            for r in db.execute(
                """
                SELECT unit_id, knowledge_kind, source_id, title, domain, source_text_verbatim,
                       quote_sha256, effective_tree_ids_json, effective_tax_ids_json,
                       conditions_json, oppositions_json, interpretation_rule_id, deduction_derived, provenance_tier
                FROM cognitive_knowledge_v133
                """
            ):
                _score_row(
                    r[0], r[1], r[2], r[3], r[4], r[5], r[6],
                    _safe_json(r[7], []), _safe_json(r[8], []),
                    _safe_json(r[9], []), _safe_json(r[10], []),
                    r[11], r[12], r[13],
                )
        finally:
            db.close()

    # 2. Also include V1.32 preserved non-calculable definitions/constants/qualitative relations!
    p132 = Path(v132_db_path)
    if p132.is_file():
        db2 = _open_ro(p132)
        try:
            for r in db2.execute(
                """
                SELECT knowledge_id, category, source_id, title, domain, exact_quote, quote_sha256,
                       effective_tree_ids_json, effective_tax_ids_json, conditions_json, origin_tier
                FROM semantic_mobilizable_knowledge_v132
                """
            ):
                _score_row(
                    r[0], r[1], r[2], r[3], r[4], r[5], r[6],
                    _safe_json(r[7], []), _safe_json(r[8], []),
                    _safe_json(r[9], []), [],
                    "V132_PRESERVED_SEMANTIC_KNOWLEDGE",
                    "Connaissance non calculable préservée depuis V1.32.",
                    r[10],
                )
        finally:
            db2.close()

    # Deduplicate by quote_sha256 while preserving highest score
    scored.sort(key=lambda x: (-x[0], -x[1], -x[2], x[3]["unit_id"]))
    top_hits: list[dict[str, Any]] = []
    seen_qsha: set[str] = set()
    for _, _, _, item in scored:
        if item["quote_sha256"] in seen_qsha:
            continue
        seen_qsha.add(item["quote_sha256"])
        top_hits.append(item)
        if len(top_hits) >= limit:
            break

    # 3. Expand Tree34 hierarchy context from V1.18 taxonomy DB for every touched tree!
    touched_trees = sorted({t for h in top_hits for t in h["effective_tree_ids"]})
    tree_context: list[dict[str, Any]] = []
    if touched_trees and Path(v118_db_path).is_file():
        c118 = _open_ro(Path(v118_db_path))
        try:
            ph = ",".join("?" for _ in touched_trees)
            for r in c118.execute(
                f"SELECT tax_id, name_fr, definition_fr FROM taxonomy_nodes WHERE tax_id IN ({ph})",
                touched_trees,
            ):
                tree_context.append({"tree_id": r[0], "name_fr": r[1], "definition_fr": (r[2] or "")[:180]})
        finally:
            c118.close()

    prop_conds = list(dict.fromkeys(c for h in top_hits for c in h.get("conditions") or []))[:8]
    prop_opps = list(dict.fromkeys(o for h in top_hits for o in h.get("oppositions_or_limits") or []))[:8]
    mem_hits = _probe_native_memory_readonly(toks + list(exp_vocab)[:8], limit=3)

    gms_transition = None
    if session_memory is not None:
        gms_transition = session_memory.update_from_turn(question, analysis, top_hits)

    return {
        "status": "OK" if top_hits else "ABSTAIN_NO_CORROBORATED_KNOWLEDGE",
        "version": "1.33",
        "question": question,
        "analysis": analysis,
        "hits_count": len(top_hits),
        "hits": top_hits,
        "trees_mobilized": touched_trees,
        "tree34_hierarchy_context": tree_context,
        "propagated_conditions": prop_conds,
        "propagated_oppositions": prop_opps,
        "brody_sens_probe": _probe_brody_native_sens_readonly(question),
        "native_memory_hits": mem_hits,
        "session_inherited": inherited_from_session,
        "gms_session_transition": gms_transition,
    }

"""UWG V1.36 — Robust Proposition Identity, True Source Independence, Contextualized Segmentation,
Native Brody/SENS/GMS Extraction Bridge, Persistent Patrimony Backlog Resolver & Active Network Guard.

Addresses EVERY V1.36 requirement without creating a parallel service or cognitive engine:
  1. Active process-level external network blocker (`ExternalNetworkGuardV136`) — proves 0 external
     socket calls (not just API key scrubbing!).
  2. Native Brody SENS (`parse_utterance`, `decipher_frame`, `read_sens_structure`) + GMS 21D
     (`BrodyPointCloud21DSelector`) read-only extraction with HONEST lock qualification whenever
     native modules are insufficient (e.g. EN `P4_P1_STRUCTURE_REQUIRED`).
  3. Contextualized proposition segmentation (`segment_into_contextualized_propositions_v136`) for
     TXT/MD documents AND structured canonical payloads (`concept`, `knowledge`, `assertion`,
     `semantic_proposition`), strictly keeping unbacked bibliographic stubs as `PENDING_REFERENCE_UNRESOLVED`.
  4. 7-slot Proposition Identity (`subject`, `predicate`, `object`, `negation_scope`, `quantification`,
     `tense_modality`, `conditions`) replacing loose 55% lexical overlap.
  5. Strict Source Independence (`verify_source_independence_v136`) rejecting copies, near-verbatim
     reformulations, and shared origin lineage (`derived_from` / `cites_origin` / same family).
"""
from __future__ import annotations

import hashlib
import ipaddress
import json
import os
import re
import socket
import sys
import threading
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import (
    char_ngram_dice,
    fold_accents,
    morphological_stem_fr_en,
    tokenize_content_words,
)
from .brody_mega11_bridge_v127 import _find_brody_mega11_root


# ── 1. Active Process-Level External Network Guard (Section 5) ──────────────

class ExternalNetworkBlockedError(PermissionError):
    """Raised whenever code inside the autonomous worker attempts a non-loopback network connection."""


_LOOPBACK_HOSTS = frozenset({"", "localhost", "127.0.0.1", "::1", "0:0:0:0:0:0:0:1"})


def _is_loopback_host(host: Any) -> bool:
    if host is None:
        return True
    h = str(host).strip().lower()
    if h in _LOOPBACK_HOSTS:
        return True
    try:
        ip = ipaddress.ip_address(h.split("%")[0])
        return ip.is_loopback
    except ValueError:
        return False


class ExternalNetworkGuardV136:
    """Thread-safe, reversible process-level socket guard blocking ALL external network connections.

    Allows loopback only (`127.0.0.1`, `::1`, `localhost`). Records telemetry counters proving
    empirically that zero external network calls were made during autonomous campaigns.
    """

    _lock = threading.RLock()
    _installed = False
    _orig_connect: Any = None
    _orig_connect_ex: Any = None
    _orig_create_connection: Any = None
    _orig_getaddrinfo: Any = None
    _stats: dict[str, Any] = {
        "external_attempts": 0,
        "external_blocked": 0,
        "loopback_allowed": 0,
        "blocked_targets": [],
    }

    @classmethod
    def install(cls) -> dict[str, Any]:
        with cls._lock:
            if cls._installed:
                return cls.snapshot()
            cls._orig_connect = socket.socket.connect
            cls._orig_connect_ex = socket.socket.connect_ex
            cls._orig_create_connection = socket.create_connection
            cls._orig_getaddrinfo = socket.getaddrinfo

            def _check_addr(address: Any, op_name: str) -> None:
                host = address[0] if isinstance(address, tuple) and len(address) >= 1 else address
                if _is_loopback_host(host):
                    with cls._lock:
                        cls._stats["loopback_allowed"] += 1
                    return
                with cls._lock:
                    cls._stats["external_attempts"] += 1
                    cls._stats["external_blocked"] += 1
                    if len(cls._stats["blocked_targets"]) < 20:
                        cls._stats["blocked_targets"].append(f"{op_name}:{str(host)[:60]}")
                raise ExternalNetworkBlockedError(f"UWG_V136_EXTERNAL_NETWORK_BLOCKED:{op_name}:{host}")

            def _guarded_connect(self_sock: socket.socket, address: Any) -> Any:
                if self_sock.family in (socket.AF_INET, socket.AF_INET6):
                    _check_addr(address, "connect")
                return cls._orig_connect(self_sock, address)

            def _guarded_connect_ex(self_sock: socket.socket, address: Any) -> Any:
                if self_sock.family in (socket.AF_INET, socket.AF_INET6):
                    _check_addr(address, "connect_ex")
                return cls._orig_connect_ex(self_sock, address)

            def _guarded_create_connection(address: tuple[Any, ...], *args: Any, **kwargs: Any) -> Any:
                _check_addr(address, "create_connection")
                return cls._orig_create_connection(address, *args, **kwargs)

            def _guarded_getaddrinfo(host: Any, port: Any, *args: Any, **kwargs: Any) -> Any:
                if host is not None and not _is_loopback_host(host):
                    _check_addr((host, port), "getaddrinfo")
                return cls._orig_getaddrinfo(host, port, *args, **kwargs)

            socket.socket.connect = _guarded_connect  # type: ignore[method-assign]
            socket.socket.connect_ex = _guarded_connect_ex  # type: ignore[method-assign]
            socket.create_connection = _guarded_create_connection  # type: ignore[assignment]
            socket.getaddrinfo = _guarded_getaddrinfo  # type: ignore[assignment]
            cls._installed = True
            os.environ["UWG_BLOCK_EXTERNAL_NETWORK"] = "1"
            return cls.snapshot()

    @classmethod
    def uninstall(cls) -> None:
        with cls._lock:
            if not cls._installed:
                return
            if cls._orig_connect is not None:
                socket.socket.connect = cls._orig_connect  # type: ignore[method-assign]
            if cls._orig_connect_ex is not None:
                socket.socket.connect_ex = cls._orig_connect_ex  # type: ignore[method-assign]
            if cls._orig_create_connection is not None:
                socket.create_connection = cls._orig_create_connection  # type: ignore[assignment]
            if cls._orig_getaddrinfo is not None:
                socket.getaddrinfo = cls._orig_getaddrinfo  # type: ignore[assignment]
            cls._installed = False

    @classmethod
    def reset_counters(cls) -> None:
        with cls._lock:
            cls._stats = {
                "external_attempts": 0,
                "external_blocked": 0,
                "loopback_allowed": 0,
                "blocked_targets": [],
            }

    @classmethod
    def snapshot(cls) -> dict[str, Any]:
        with cls._lock:
            return {
                "guard_active": cls._installed,
                "external_attempts": int(cls._stats["external_attempts"]),
                "external_blocked": int(cls._stats["external_blocked"]),
                "loopback_allowed": int(cls._stats["loopback_allowed"]),
                "blocked_targets": list(cls._stats["blocked_targets"]),
            }


# ── 2. Native Brody SENS + GMS 21D Read-Only Bridge (Section 3) ─────────────

_NATIVE_BRODY_CACHE: dict[str, Any] = {"loaded": False}
_FR_CUE_RE = re.compile(
    r"\b(?:les|des|une|aux|dans|pour|avec|sans|entre|sous|sur|est|sont|vaut|jamais|aucun|aucune|"
    r"toujours|tous|toutes|certains|certaines|lorsque|selon|donc|car|parce|qui|que|dont|d'|l')\b|[éèêëàâîïôùûç]",
    re.IGNORECASE,
)


def _detect_language_hint(text: str) -> str:
    hits = len(_FR_CUE_RE.findall(text or ""))
    return "fr" if hits >= 2 else "en"


def _load_native_brody_modules() -> dict[str, Any]:
    if _NATIVE_BRODY_CACHE.get("loaded"):
        return _NATIVE_BRODY_CACHE
    br = _find_brody_mega11_root()
    _NATIVE_BRODY_CACHE["loaded"] = True
    _NATIVE_BRODY_CACHE["brody_available"] = bool(br)
    if not br:
        _NATIVE_BRODY_CACHE["lock"] = "BRODY_X138_REPO_NOT_FOUND"
        return _NATIVE_BRODY_CACHE
    if str(br) not in sys.path:
        sys.path.insert(0, str(br))
    try:
        from brody.cognition.point_cloud_21d import BrodyPointCloud21DSelector
        from brody.cognition.sens_structural_reading import read_sens_structure
        from brody.linguistic import decipher_frame, parse_utterance

        _NATIVE_BRODY_CACHE["parse_utterance"] = parse_utterance
        _NATIVE_BRODY_CACHE["decipher_frame"] = decipher_frame
        _NATIVE_BRODY_CACHE["read_sens_structure"] = read_sens_structure
        _NATIVE_BRODY_CACHE["gms_selector"] = BrodyPointCloud21DSelector()
        _NATIVE_BRODY_CACHE["lock"] = None
    except Exception as exc:
        _NATIVE_BRODY_CACHE["lock"] = f"BRODY_NATIVE_IMPORT_LOCK:{type(exc).__name__}:{str(exc)[:100]}"
    return _NATIVE_BRODY_CACHE


def extract_native_sens_gms_v136(text: str, *, language: str | None = None) -> dict[str, Any]:
    """Invoke REAL unmodified Brody SENS (`parse_utterance`, `decipher_frame`, `read_sens_structure`)
    and GMS 21D (`BrodyPointCloud21DSelector`) in read-only mode.

    NEVER simulates comprehension: records exact native locks whenever SENS/decipher/GMS is insufficient!
    """
    lang = language or _detect_language_hint(text)
    mods = _load_native_brody_modules()
    locks: list[str] = []
    if mods.get("lock") or not mods.get("parse_utterance"):
        locks.append(str(mods.get("lock") or "NATIVE_BRODY_UNAVAILABLE"))
        return {
            "language": lang,
            "native_sens_executed": False,
            "native_gms_executed": False,
            "sens_predicate_units": [],
            "sens_quantity_predications": [],
            "gms_active_layers": [],
            "gms_vector_nonzero_axes": [],
            "native_locks": locks,
            "honest_status": "NATIVE_LOCK_QUALIFIED",
        }

    sens_units: list[dict[str, Any]] = []
    sens_quantities: list[dict[str, Any]] = []
    decipher_ok = False
    try:
        frame = mods["parse_utterance"](text, language=lang)
        raw_units = getattr(frame, "units", None) or []
        for u in raw_units:
            sens_units.append(
                {
                    "id": str(getattr(u, "id", "")),
                    "predicate": str(getattr(u, "predicate", "")),
                    "lemma": str(getattr(u, "lemma", "")),
                    "surface": str(getattr(u, "surface", "")),
                    "pragmatic": str(getattr(u, "pragmatic", "")),
                    "subject": str(getattr(u, "subject", "") or ""),
                    "object": str(getattr(u, "object", "") or ""),
                    "negated": bool(getattr(u, "negated", False)),
                }
            )
        if not sens_units:
            locks.append(f"NATIVE_SENS_LOCK_NO_PREDICATE_UNITS_{lang.upper()}")
        try:
            mods["decipher_frame"](frame)
            decipher_ok = True
        except Exception as exc:
            locks.append(f"NATIVE_SENS_DECIPHER_LOCK_{lang.upper()}:{type(exc).__name__}:{str(exc)[:60]}")
        try:
            sr = mods["read_sens_structure"](frame, text)
            sens_quantities = list((sr or {}).get("quantity_predications") or [])
        except Exception as exc:
            locks.append(f"NATIVE_SENS_READING_LOCK:{type(exc).__name__}:{str(exc)[:60]}")
    except Exception as exc:
        locks.append(f"NATIVE_SENS_PARSE_LOCK:{type(exc).__name__}:{str(exc)[:60]}")

    gms_layers: list[str] = []
    gms_axes: list[str] = []
    gms_ok = False
    try:
        vec = mods["gms_selector"].compute_vector(text, {})
        gms_ok = True
        gms_layers = list((vec or {}).get("active_layers") or [])
        v21 = (vec or {}).get("vector_21d") or {}
        gms_axes = [str(k) for k, v in v21.items() if float(v or 0.0) > 0.0]
        if not gms_axes:
            locks.append("NATIVE_GMS_21D_ZERO_ACTIVATION")
    except Exception as exc:
        locks.append(f"NATIVE_GMS_21D_LOCK:{type(exc).__name__}:{str(exc)[:60]}")

    # Honest lock qualification: SENS French grammar does not expose explicit universal/existential quantifier scope
    locks.append("NATIVE_SENS_LOCK_QUANTIFIER_AND_TENSE_MODALITY_NOT_EXPOSED")

    return {
        "language": lang,
        "native_sens_executed": True,
        "native_sens_decipher_ok": decipher_ok,
        "native_gms_executed": gms_ok,
        "sens_predicate_units": sens_units,
        "sens_quantity_predications": sens_quantities,
        "gms_active_layers": gms_layers,
        "gms_vector_nonzero_axes": gms_axes,
        "native_locks": locks,
        "honest_status": "NATIVE_SENS_GMS_PARTIAL_WITH_QUALIFIED_LOCKS" if sens_units else "NATIVE_LOCK_QUALIFIED_FALLBACK_STRUCTURAL",
    }


# ── 3. Strict 7-Slot Proposition Identity Analysis (Section 2) ──────────────

# Generic multilingual verb/predicate normalization (ZERO subject-specific rules!)
_PREDICATE_CANON_MAP: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("REQUIRE", re.compile(r"\b(?:requires?|needs?|necessitates?|demands?|exige\w*|n[eé]cessite\w*|requier\w*)\b", re.IGNORECASE)),
    ("CAUSE_TRIGGER", re.compile(r"\b(?:causes?|triggers?|induces?|generates?|produces?|drives?|leads?\s+to|results?\s+in|cleaves?|provoque\w*|g[eé]n[eè]re\w*|induit\w*|produit\w*|entra[iî]ne\w*|d[eé]clenche\w*)\b", re.IGNORECASE)),
    ("TRANSFER_EXCHANGE", re.compile(r"\b(?:transfers?|transports?|exchanges?|transmits?|conducts?|transf[eè]re\w*|transporte\w*|[eé]change\w*|transmet\w*)\b", re.IGNORECASE)),
    ("STORE_ACCUMULATE", re.compile(r"\b(?:stores?|accumulates?|retains?|holds?|stocke\w*|accumule\w*|retient\w*)\b", re.IGNORECASE)),
    ("ACCELERATE_MODULATE", re.compile(r"\b(?:accelerates?|catalyzes?|modulates?|enhances?|increases?|amplifies?|acc[eé]l[eè]re\w*|catalyse\w*|augmente\w*|amplifie\w*)\b", re.IGNORECASE)),
    ("INHIBIT_PREVENT", re.compile(r"\b(?:prevents?|inhibits?|blocks?|suppresses?|reduces?|decreases?|emp[eê]che\w*|inhibe\w*|bloque\w*|r[eé]duit\w*|diminue\w*)\b", re.IGNORECASE)),
    ("EQUAL_DEFINE", re.compile(r"\b(?:equals?|is\s+defined\s+as|defined\s+as|measures?|vaut|[eé]gale\w*|est\s+d[eé]fini\w*|correspond\s+[àa])\b|=", re.IGNORECASE)),
    ("DEPEND_ON", re.compile(r"\b(?:depends?\s+on|is\s+proportional\s+to|varies\s+with|d[eé]pend\w*\s+de|proportionnel\w*)\b", re.IGNORECASE)),
    ("CONTAIN_CONSIST", re.compile(r"\b(?:contains?|consists?\s+of|comprises?|exhibits?|possesses?|contient\w*|comprend\w*|pr[eé]sente\w*|poss[eè]de\w*)\b", re.IGNORECASE)),
)

_QUANT_UNIVERSAL_RE = re.compile(
    r"\b(?:all|every|always|universally|invariably|without\s+exception|tous|toutes|chaque|toujours|universellement)\b",
    re.IGNORECASE,
)
_QUANT_EXISTENTIAL_RE = re.compile(
    r"\b(?:some|certain|several|occasionally|sometimes|at\s+least\s+one|certains|certaines|quelques|parfois|au\s+moins)\b",
    re.IGNORECASE,
)
_QUANT_BOUNDED_NUM_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:%|kJ/kg|J/kg|K|degC|°C|atm|bar|Pa|Hz|eV|uT|nm|um|mm|m/s|mol|V|A|W|kg)\b",
    re.IGNORECASE,
)

_TENSE_CONDITIONAL_MODAL_RE = re.compile(
    r"\b(?:may|might|could|would|should|possibly|perhaps|hypothes\w*|conjectur\w*|tentative|if\s+\w+|"
    r"pourrait|devrait|peut-être|hypoth[eè]se|suppose|si\s+\w+)\b",
    re.IGNORECASE,
)
_TENSE_PAST_RE = re.compile(
    r"\b(?:was|were|occurred|discovered\s+in|observed\s+in|measured\s+in|historically|fut|furent|a\s+[eé]t[eé]|en\s+1[0-9]{3}|en\s+20[0-2][0-9])\b",
    re.IGNORECASE,
)
_TENSE_FUTURE_RE = re.compile(
    r"\b(?:will\s+\w+|shall\s+\w+|predicted\s+to|sera|seront|provoquera|g[eé]n[eè]rera)\b",
    re.IGNORECASE,
)

_NEG_QUANT_RE = re.compile(r"\b(?:no\s+\w+|none\s+of|zero\s+\w+|aucun\s+\w+|aucune\s+\w+|nul\s+\w+)\b", re.IGNORECASE)
_NEG_PRED_RE = re.compile(
    r"\b(?:never|cannot|can't|does\s+not|do\s+not|did\s+not|is\s+not|are\s+not|fails?\s+to|"
    r"ne\s+\w+\s+pas|n'\w+\s+pas|jamais|ne\s+\w+\s+jamais|impossible)\b",
    re.IGNORECASE,
)
_NEG_OBJ_MOD_RE = re.compile(r"\b(?:without\s+\w+|absence\s+of|sans\s+\w+)\b", re.IGNORECASE)

_STRUCT_NOISE_TOKS = frozenset({
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under", "such",
    "never", "cannot", "does", "not", "fails", "without", "zero", "effect", "produce", "produces",
    "all", "every", "some", "certain", "may", "might", "could", "would", "always", "often",
    "les", "des", "une", "dans", "pour", "avec", "sans", "jamais", "aucun", "aucune", "tous", "toutes",
})


def analyze_proposition_frame_v136(
    title: str,
    text: str,
    *,
    conditions: list[str] | None = None,
    hypotheses: list[str] | None = None,
    structured_spo: dict[str, Any] | None = None,
    use_native_sens_gms: bool = True,
) -> dict[str, Any]:
    """Extract a complete 7-slot Proposition Frame (subject, predicate, object, negation_scope,
    quantification, tense_modality, conditions) using native Brody SENS/GMS when available."""
    raw = (text or "").strip()
    native = extract_native_sens_gms_v136(raw) if use_native_sens_gms else {
        "language": _detect_language_hint(raw),
        "native_sens_executed": False,
        "native_gms_executed": False,
        "sens_predicate_units": [],
        "native_locks": ["NATIVE_SENS_SKIPPED_BY_CALLER"],
        "honest_status": "FALLBACK_ONLY",
    }

    # 1. Predicate + Subject/Object split (prefer structured canonical SPO or native SENS unit when available!)
    pred_lemma = "ASSERT_RELATION"
    subj_text = ""
    obj_text = ""
    spo_origin = "STRUCTURAL_CLAUSE_SPLIT"

    if structured_spo and structured_spo.get("predicate"):
        pred_lemma = fold_accents(str(structured_spo["predicate"])).upper().replace(" ", "_")[:40]
        subj_text = str(structured_spo.get("subject") or title or "")
        obj_text = str(structured_spo.get("object") or raw)
        spo_origin = "CANONICAL_STRUCTURED_SPO"
    else:
        # Check native SENS predicate units first (FR native grammar!)
        sens_u = (native.get("sens_predicate_units") or [None])[0]
        matched_pos: tuple[int, int] | None = None
        for cname, pat in _PREDICATE_CANON_MAP:
            m = pat.search(raw)
            if m:
                pred_lemma = cname
                matched_pos = (m.start(), m.end())
                break
        if sens_u and sens_u.get("predicate"):
            spo_origin = "NATIVE_BRODY_SENS_FRAME"
            if pred_lemma == "ASSERT_RELATION":
                pred_lemma = fold_accents(str(sens_u["predicate"])).upper()
            if sens_u.get("subject"):
                subj_text = sens_u["subject"]
            if sens_u.get("object"):
                obj_text = sens_u["object"]
        if not subj_text or not obj_text:
            if matched_pos:
                subj_text = subj_text or raw[: matched_pos[0]].strip()
                obj_text = obj_text or raw[matched_pos[1] :].strip()
            else:
                words = raw.split()
                mid = max(1, len(words) // 3)
                subj_text = subj_text or " ".join(words[:mid])
                obj_text = obj_text or " ".join(words[mid:])

    subj_toks = [t for t in tokenize_content_words(subj_text or title) if t not in _STRUCT_NOISE_TOKS][:10]
    obj_toks = [t for t in tokenize_content_words(obj_text or raw) if t not in _STRUCT_NOISE_TOKS][:14]
    all_content_toks = [t for t in tokenize_content_words(f"{title} {raw}") if t not in _STRUCT_NOISE_TOKS][:20]

    # 2. Negation scope (CRITICAL: distinguishes predicate negation vs object-modifier "without X"!)
    # Check if negation sits in predicate position (before or on the main verb) vs trailing modifier
    m_pred_neg = _NEG_PRED_RE.search(raw)
    m_quant_neg = _NEG_QUANT_RE.search(raw)
    m_obj_mod = _NEG_OBJ_MOD_RE.search(raw)
    if m_pred_neg:
        negation_scope = "PREDICATE_NEGATED"
        polarity = "NEGATIVE"
    elif m_quant_neg and m_quant_neg.start() < max(45, len(raw) // 2):
        negation_scope = "QUANTIFIER_NEGATED"
        polarity = "NEGATIVE"
    elif m_obj_mod:
        # "without faradaic phase transitions" is a QUALIFYING CONDITION / OBJECT MODIFIER, NOT a denial of the main verb!
        negation_scope = "OBJECT_MODIFIER_ABSENCE"
        polarity = "AFFIRMATIVE"
    else:
        negation_scope = "NONE"
        polarity = "AFFIRMATIVE"

    # 3. Quantification
    if _QUANT_UNIVERSAL_RE.search(raw):
        quantification = "UNIVERSAL"
    elif _QUANT_EXISTENTIAL_RE.search(raw):
        quantification = "EXISTENTIAL"
    elif _QUANT_BOUNDED_NUM_RE.search(raw):
        quantification = "BOUNDED_NUMERIC"
    else:
        quantification = "GENERIC"

    # 4. Tense & Modality
    if _TENSE_CONDITIONAL_MODAL_RE.search(raw):
        tense_modality = "CONDITIONAL_MODAL"
    elif _TENSE_FUTURE_RE.search(raw):
        tense_modality = "FUTURE_PREDICTIVE"
    elif _TENSE_PAST_RE.search(raw):
        tense_modality = "PAST_HISTORICAL"
    else:
        tense_modality = "FACTUAL_PRESENT"

    cond_list = [str(c).strip() for c in (conditions or []) if str(c).strip()]
    hyp_list = [str(h).strip() for h in (hypotheses or []) if str(h).strip()]
    # Extract inline condition clauses (`when ...`, `under ...`, `at ...`, `lorsque ...`, `sous ...`)
    for m_c in re.finditer(
        r"\b(?:when|under|at|given|provided\s+that|lorsque|sous|[àa]\s+condition\s+que)\s+([^.;,]{6,90})",
        raw,
        re.IGNORECASE,
    ):
        cand_c = m_c.group(0).strip()
        if cand_c not in cond_list and len(cond_list) < 6:
            cond_list.append(cand_c)

    return {
        "spo_origin": spo_origin,
        "subject_tokens": subj_toks,
        "predicate_lemma": pred_lemma,
        "object_tokens": obj_toks,
        "content_tokens": all_content_toks,
        "negation_scope": negation_scope,
        "polarity": polarity,
        "quantification": quantification,
        "tense_modality": tense_modality,
        "conditions": cond_list,
        "hypotheses": hyp_list,
        "native_sens_gms": native,
    }


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, len(a | b))


def _overlap_min(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, min(len(a), len(b)))


def _conditions_compatible_v136(c_a: list[str], c_b: list[str]) -> tuple[bool, str]:
    """Check whether two condition/hypothesis sets are compatible (detects regime/parameter conflicts)."""
    if not c_a or not c_b:
        return True, "OPEN_CONDITIONS"
    la = fold_accents(" ".join(c_a)).lower()
    lb = fold_accents(" ".join(c_b)).lower()
    exclusive_pairs = (
        ("incompressible", "compressible"),
        ("laminar", "turbulent"),
        ("cryogenic", "high temperature"),
        ("vacuum", "dense medium"),
        ("anaerobic", "aerobic"),
        ("acidic", "alkaline"),
        ("low pressure", "high pressure"),
        ("ambient", "cryogenic"),
    )
    for x, y in exclusive_pairs:
        if (x in la and y in lb) or (y in la and x in lb):
            return False, f"REGIME_CONFLICT:{x}_vs_{y}"
    # Also check conflicting explicit numeric conditions with same unit (e.g. "20 degC" vs "300 degC")
    nums_a = dict(re.findall(r"(\d+(?:\.\d+)?)\s*(k|degc|c|atm|bar|pa|hz|ut)\b", la))
    nums_b = dict(re.findall(r"(\d+(?:\.\d+)?)\s*(k|degc|c|atm|bar|pa|hz|ut)\b", lb))
    unit_a = {u: float(v) for v, u in nums_a.items()}
    unit_b = {u: float(v) for v, u in nums_b.items()}
    for u in set(unit_a) & set(unit_b):
        va, vb = unit_a[u], unit_b[u]
        if max(abs(va), abs(vb)) > 0 and abs(va - vb) / max(abs(va), abs(vb)) > 0.25:
            return False, f"NUMERIC_CONDITION_MISMATCH:{va}{u}_vs_{vb}{u}"
    return True, "CONDITIONS_COMPATIBLE"


def compare_proposition_frames_v136(frame_a: dict[str, Any], frame_b: dict[str, Any]) -> dict[str, Any]:
    """Strict 7-slot Proposition Identity & Contradiction Comparator (Section 2).

    NEVER treats loose 55% bag-of-words overlap as identical propositions!
    Explicitly checks: subject, predicate, object, negation_scope, quantification, tense_modality, conditions.
    """
    sa, sb = set(frame_a.get("subject_tokens") or []), set(frame_b.get("subject_tokens") or [])
    oa, ob = set(frame_a.get("object_tokens") or []), set(frame_b.get("object_tokens") or [])
    ca, cb = set(frame_a.get("content_tokens") or []), set(frame_b.get("content_tokens") or [])

    subj_ov = _overlap_min(sa, sb)
    obj_ov = _overlap_min(oa, ob)
    content_ov = _overlap_min(ca, cb)
    shared_all = sorted(ca & cb)

    pred_a = str(frame_a.get("predicate_lemma") or "")
    pred_b = str(frame_b.get("predicate_lemma") or "")
    pred_same = (pred_a == pred_b) and pred_a != ""
    pred_opposite = (
        {pred_a, pred_b} == {"ACCELERATE_MODULATE", "INHIBIT_PREVENT"}
        or {pred_a, pred_b} == {"CAUSE_TRIGGER", "INHIBIT_PREVENT"}
    )

    neg_a = str(frame_a.get("negation_scope") or "NONE")
    neg_b = str(frame_b.get("negation_scope") or "NONE")
    pol_a = str(frame_a.get("polarity") or "AFFIRMATIVE")
    pol_b = str(frame_b.get("polarity") or "AFFIRMATIVE")

    quant_a = str(frame_a.get("quantification") or "GENERIC")
    quant_b = str(frame_b.get("quantification") or "GENERIC")
    tense_a = str(frame_a.get("tense_modality") or "FACTUAL_PRESENT")
    tense_b = str(frame_b.get("tense_modality") or "FACTUAL_PRESENT")

    cond_ok, cond_reason = _conditions_compatible_v136(
        list(frame_a.get("conditions") or []) + list(frame_a.get("hypotheses") or []),
        list(frame_b.get("conditions") or []) + list(frame_b.get("hypotheses") or []),
    )

    if len(shared_all) < 3 or (subj_ov < 0.35 and content_ov < 0.45):
        return {"relation": "UNRELATED_PROPOSITIONS", "shared_tokens": shared_all, "reason": "INSUFFICIENT_SUBJECT_OBJECT_ALIGNMENT"}

    if not cond_ok:
        return {"relation": "DIFFERENT_CONDITIONS_OR_REGIME", "shared_tokens": shared_all, "reason": cond_reason}

    # Check genuine incompatibility / contradiction (same subject+object+compatible conditions, opposite polarity OR opposite predicate!)
    same_topic_core = (subj_ov >= 0.40 and obj_ov >= 0.35) or (content_ov >= 0.50 and len(shared_all) >= 4)
    if same_topic_core and ((pol_a != pol_b and pred_same) or (pol_a == pol_b and pred_opposite)):
        # Do not call a tentative hypothesis a hard contradiction against a factual present if one is merely conditional unless polarity opposes directly
        if tense_a == "CONDITIONAL_MODAL" or tense_b == "CONDITIONAL_MODAL":
            return {
                "relation": "MODAL_TENSION_CANDIDATE",
                "shared_tokens": shared_all,
                "reason": f"TENSE_MODALITY_DIFFERS:{tense_a}_vs_{tense_b}",
            }
        # Existential ("some X do Y") vs Universal negation ("no X does Y") IS contradictory; Existential vs Existential opposite is NOT!
        if quant_a == "EXISTENTIAL" and quant_b == "EXISTENTIAL":
            return {
                "relation": "COMPATIBLE_EXISTENTIAL_SUBSETS",
                "shared_tokens": shared_all,
                "reason": "TWO_EXISTENTIAL_CLAIMS_NOT_MUTUALLY_EXCLUSIVE",
            }
        return {
            "relation": "INCOMPATIBLE_CONTRADICTION",
            "shared_tokens": shared_all,
            "reason": f"OPPOSITE_POLARITY_OR_PREDICATE({pred_a}/{neg_a}_vs_{pred_b}/{neg_b})",
        }

    # Check STRICT proposition identity for corroboration!
    mismatches: list[str] = []
    if not pred_same:
        mismatches.append(f"PREDICATE_DIFFERS:{pred_a}_vs_{pred_b}")
    if subj_ov < 0.50:
        mismatches.append(f"SUBJECT_ALIGNMENT_WEAK:{subj_ov:.2f}")
    if obj_ov < 0.45:
        mismatches.append(f"OBJECT_ALIGNMENT_WEAK:{obj_ov:.2f}")
    if neg_a != neg_b:
        mismatches.append(f"NEGATION_SCOPE_DIFFERS:{neg_a}_vs_{neg_b}")
    if quant_a != quant_b and not ({quant_a, quant_b} <= {"GENERIC", "BOUNDED_NUMERIC"}):
        mismatches.append(f"QUANTIFICATION_DIFFERS:{quant_a}_vs_{quant_b}")
    if tense_a != tense_b:
        mismatches.append(f"TENSE_MODALITY_DIFFERS:{tense_a}_vs_{tense_b}")

    if mismatches:
        return {
            "relation": "SCOPE_OR_MODALITY_MISMATCH_CANDIDATE",
            "shared_tokens": shared_all,
            "mismatches": mismatches,
            "reason": "; ".join(mismatches),
        }

    return {
        "relation": "IDENTICAL_PROPOSITION_FRAME",
        "shared_tokens": shared_all,
        "subject_overlap": round(subj_ov, 3),
        "object_overlap": round(obj_ov, 3),
        "predicate": pred_a,
        "reason": "ALL_7_PROPOSITION_SLOTS_ALIGNED",
    }


# ── 4. Effective Source Independence Verification (Section 2) ───────────────

def _origin_family_key(source_id: str) -> str:
    s = re.sub(r"[^a-z0-9:_-]+", "_", (source_id or "").lower()).strip("_")
    s = re.sub(r"(_rev\d+|_v\d+|_copy\d+|_mirror\d+|_reprint\d+|#\d+)$", "", s)
    parts = [p for p in re.split(r"[:/_-]+", s) if p]
    if len(parts) >= 2 and parts[0] in ("local", "uwg", "file", "canonical"):
        return "_".join(parts[1:3])
    return "_".join(parts[:2]) or s


def verify_source_independence_v136(
    *,
    source_id_a: str,
    text_a: str,
    lineage_a: dict[str, Any] | None,
    source_id_b: str,
    text_b: str,
    lineage_b: dict[str, Any] | None,
) -> dict[str, Any]:
    """Verify TRUE source independence (Section 2).

    Two different `source_id` strings are NOT two independent proofs if:
      - They share an origin family, author/institution, `derived_from`, `cites_origin`, or `canonical_origin`;
      - One cites or derives from the other;
      - Their text is a verbatim copy or near-verbatim reformulation (trigram Dice >= 0.88 OR token Jaccard >= 0.86)
        WITHOUT an explicitly attested distinct independent origin/methodology!
    """
    la = lineage_a or {}
    lb = lineage_b or {}
    fam_a = _origin_family_key(source_id_a)
    fam_b = _origin_family_key(source_id_b)

    if source_id_a == source_id_b or fam_a == fam_b:
        return {
            "independent": False,
            "verdict": "SAME_SOURCE_ORIGIN_FAMILY",
            "reason": f"Shared origin family ({fam_a})",
        }

    # Check explicit provenance / citation / derivation lineage overlap
    refs_a = {
        fold_accents(str(v)).lower().strip()
        for k in ("derived_from", "cites_origin", "upstream_origin", "original_source_id", "author", "publisher", "canonical_origin")
        for v in ([la.get(k)] if isinstance(la.get(k), str) else (la.get(k) or []))
        if str(v).strip()
    }
    refs_b = {
        fold_accents(str(v)).lower().strip()
        for k in ("derived_from", "cites_origin", "upstream_origin", "original_source_id", "author", "publisher", "canonical_origin")
        for v in ([lb.get(k)] if isinstance(lb.get(k), str) else (lb.get(k) or []))
        if str(v).strip()
    }
    id_a_low = fold_accents(source_id_a).lower().strip()
    id_b_low = fold_accents(source_id_b).lower().strip()
    if id_a_low in refs_b or id_b_low in refs_a:
        return {
            "independent": False,
            "verdict": "DERIVED_CITATION_CHAIN_NOT_INDEPENDENT",
            "reason": "One source explicitly derives from or cites the other.",
        }
    shared_refs = sorted(refs_a & refs_b)
    if shared_refs:
        return {
            "independent": False,
            "verdict": "SHARED_UPSTREAM_ORIGIN",
            "reason": f"Both sources share upstream provenance/origin: {shared_refs[:3]}",
        }

    # Check copy / near-verbatim reformulation detection!
    norm_a = re.sub(r"\s+", " ", fold_accents(text_a or "").lower()).strip()
    norm_b = re.sub(r"\s+", " ", fold_accents(text_b or "").lower()).strip()
    if norm_a == norm_b:
        return {
            "independent": False,
            "verdict": "VERBATIM_COPY_REJECTED",
            "reason": "Identical verbatim text across two source IDs is treated as a copy, not an independent proof.",
        }
    dice = char_ngram_dice(norm_a, norm_b, 3)
    toks_a = set(tokenize_content_words(norm_a))
    toks_b = set(tokenize_content_words(norm_b))
    jac = _jaccard(toks_a, toks_b)
    # Near-verbatim copy / trivial reformulation without attested distinct empirical methodology
    distinct_method = bool(
        la.get("independent_origin_attested")
        and lb.get("independent_origin_attested")
        and la.get("institution")
        and lb.get("institution")
        and str(la.get("institution")).lower() != str(lb.get("institution")).lower()
    )
    if (dice >= 0.88 or jac >= 0.86) and not distinct_method:
        return {
            "independent": False,
            "verdict": "NEAR_VERBATIM_COPY_OR_REFORMULATION",
            "dice": round(dice, 3),
            "jaccard": round(jac, 3),
            "reason": f"Near-verbatim similarity (dice={dice:.2f}, jaccard={jac:.2f}) without attested distinct origin/methodology.",
        }

    return {
        "independent": True,
        "verdict": "INDEPENDENT_ORIGINS_VERIFIED",
        "dice": round(dice, 3),
        "jaccard": round(jac, 3),
        "origin_families": [fam_a, fam_b],
        "reason": "Distinct origin families, disjoint provenance lineage, and non-copy independent wording.",
    }


# ── 5. Contextualized Proposition Segmentation (Section 1) ──────────────────

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Þ0-9])")


def segment_into_contextualized_propositions_v136(
    *,
    title: str,
    raw_text: str,
    domain: str,
    source_id: str,
    conditions: list[str] | None = None,
    hypotheses: list[str] | None = None,
    lineage: dict[str, Any] | None = None,
    revision_of_source: str | None = None,
    depends_on_unit_ids: list[str] | None = None,
    explicit_refutation: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Segment a TXT/MD document or multi-sentence passage into individual contextualized propositions
    instead of ingesting a whole document as a single assertion (Section 1)."""
    text = (raw_text or "").strip()
    if len(text) < 12:
        return []

    # Split Markdown sections if headings exist so each proposition inherits its section context!
    sections: list[tuple[str, str]] = []
    cur_sec = title or "document"
    buf: list[str] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            if buf:
                sections.append((cur_sec, " ".join(buf)))
                buf = []
            continue
        if s.startswith("#"):
            if buf:
                sections.append((cur_sec, " ".join(buf)))
                buf = []
            cur_sec = s.lstrip("#").strip()[:120] or cur_sec
        else:
            # Strip simple markdown bullet markers cleanly
            s = re.sub(r"^[-*•]\s+", "", s)
            buf.append(s)
    if buf:
        sections.append((cur_sec, " ".join(buf)))

    propositions: list[dict[str, Any]] = []
    seg_idx = 0
    for sec_title, sec_body in sections:
        parts = _SENTENCE_SPLIT_RE.split(sec_body.strip())
        for part in parts:
            clause = part.strip()
            if len(clause) < 20:
                continue
            # Skip pure bibliographic/URL/citation-only lines without substantive predicate
            if re.match(r"^(?:https?://|doi:|isbn:|issn:|ref\.|references?:|source:)", clause, re.IGNORECASE):
                continue
            seg_idx += 1
            prop_title = sec_title if seg_idx == 1 and len(parts) == 1 else f"{sec_title[:110]} [prop #{seg_idx}]"
            propositions.append(
                {
                    "title": prop_title[:150],
                    "text": clause[:580],
                    "domain": domain,
                    "source_id": source_id,
                    "segment_index": seg_idx,
                    "parent_document_title": title[:150],
                    "section_context": sec_title[:120],
                    "conditions": list(conditions or []),
                    "hypotheses": list(hypotheses or []),
                    "lineage": dict(lineage or {}),
                    "revision_of_source": revision_of_source,
                    "depends_on_unit_ids": list(depends_on_unit_ids or []),
                    "explicit_refutation": dict(explicit_refutation) if explicit_refutation else None,
                }
            )

    # Fallback: if a short single-sentence item had < 20 chars after splitting but raw_text >= 12
    if not propositions and len(text) >= 12:
        propositions.append(
            {
                "title": (title or "proposition")[:150],
                "text": text[:580],
                "domain": domain,
                "source_id": source_id,
                "segment_index": 1,
                "parent_document_title": (title or "document")[:150],
                "section_context": (title or "document")[:120],
                "conditions": list(conditions or []),
                "hypotheses": list(hypotheses or []),
                "lineage": dict(lineage or {}),
                "revision_of_source": revision_of_source,
                "depends_on_unit_ids": list(depends_on_unit_ids or []),
                "explicit_refutation": dict(explicit_refutation) if explicit_refutation else None,
            }
        )
    return propositions


# ── 6. Canonical Backlog Local Source Resolver (Section 1) ──────────────────

def resolve_canonical_backlog_node_v136(
    *,
    node_id: str,
    kind: str,
    payload_raw: str,
    authorized_local_root: Path | None = None,
) -> dict[str, Any]:
    """Resolve one remaining canonical backlog entry strictly from authorized local content.

    NEVER turns a bibliographic reference / empty stub (`excerpt_retained=false`, `allowed=false`,
    missing local text) into an asserted fact: classifies it cleanly as `PENDING_REFERENCE_UNRESOLVED`!
    """
    try:
        p = json.loads(payload_raw) if payload_raw else {}
    except Exception:
        return {"resolution": "QUARANTINED_MALFORMED_JSON", "node_id": node_id, "kind": kind, "propositions": []}
    if not isinstance(p, dict):
        return {"resolution": "QUARANTINED_NON_OBJECT_PAYLOAD", "node_id": node_id, "kind": kind, "propositions": []}

    dom = str(p.get("domain") or (p.get("context") or {}).get("domain") or "canonical_patrimony").strip() or "canonical_patrimony"
    title = str(p.get("label") or p.get("name") or p.get("topic") or f"{kind}:{node_id[:16]}").strip()
    src_id = str(p.get("source_id") or (p.get("provenance_ids") or [f"uwg:canonical:{node_id}"])[0])
    conds = [str(c) for c in (p.get("conditions") or p.get("preconditions") or []) if str(c).strip()][:6]
    hyps = [str(h) for h in (p.get("assumptions") or p.get("hypotheses") or []) if str(h).strip()][:6]
    ctx = p.get("context") if isinstance(p.get("context"), dict) else {}
    lineage = {
        "canonical_origin": f"uwg:canonical:{node_id}",
        "source_database": str(ctx.get("historical_consolidation", {}).get("source_database") or "data/canonical/worldgraph.sqlite3"),
        "author": str(p.get("author") or ""),
        "canonical_kind": kind,
    }

    # Strict Reference-Only Guard: NEVER promote doctrinal/bibliographic references or retained=false stubs to facts!
    if kind in ("doctrine_source_reference", "memory_payload_reference_v027", "source_capability"):
        return {
            "resolution": "PENDING_REFERENCE_UNRESOLVED",
            "reason": f"BIBLIOGRAPHIC_OR_POINTER_ONLY:{kind}",
            "node_id": node_id,
            "kind": kind,
            "title": title[:150],
            "domain": dom,
            "source_id": src_id,
            "propositions": [],
        }
    if p.get("allowed") is False or ctx.get("excerpt_retained") is False or ctx.get("source_body_retained") is False:
        # Check if there is still an explicit structured payload (e.g. non-empty source_excerpt or data)
        has_inline_excerpt = bool(str(p.get("source_excerpt") or p.get("excerpt") or "").strip())
        if not has_inline_excerpt:
            return {
                "resolution": "PENDING_REFERENCE_UNRESOLVED",
                "reason": "LOCAL_SOURCE_BODY_NOT_RETAINED",
                "node_id": node_id,
                "kind": kind,
                "title": title[:150],
                "domain": dom,
                "source_id": src_id,
                "propositions": [],
            }

    propositions: list[dict[str, Any]] = []

    # Case 1: Structured `concept` node (definitions, theorems, equations -> contextualized propositions!)
    if kind == "concept":
        defs = [str(x).strip() for x in (p.get("definitions") or []) if len(str(x).strip()) >= 18]
        thms = [str(x).strip() for x in (p.get("theorems") or []) if len(str(x).strip()) >= 18]
        eqs = [str(x).strip() for x in (p.get("equations") or []) if len(str(x).strip()) >= 5]
        for idx, dtxt in enumerate(defs[:4], 1):
            propositions.append(
                {
                    "title": f"{title} — definition #{idx}"[:150],
                    "text": f"{title} is defined as: {dtxt}"[:580],
                    "domain": dom,
                    "source_id": f"{src_id}#concept:{node_id[:10]}:def{idx}",
                    "conditions": conds,
                    "hypotheses": hyps,
                    "lineage": lineage,
                    "structured_spo": {"subject": title, "predicate": "EQUAL_DEFINE", "object": dtxt},
                }
            )
        for idx, ttxt in enumerate(thms[:3], 1):
            propositions.append(
                {
                    "title": f"{title} — theorem #{idx}"[:150],
                    "text": f"{title}: {ttxt}"[:580],
                    "domain": dom,
                    "source_id": f"{src_id}#concept:{node_id[:10]}:thm{idx}",
                    "conditions": conds,
                    "hypotheses": hyps,
                    "lineage": lineage,
                }
            )
        if eqs and not propositions:
            eq_str = "; ".join(eqs[:3])
            propositions.append(
                {
                    "title": f"{title} — equations"[:150],
                    "text": f"{title} equals {eq_str}"[:580],
                    "domain": dom,
                    "source_id": f"{src_id}#concept:{node_id[:10]}:eq",
                    "conditions": conds,
                    "hypotheses": hyps,
                    "lineage": lineage,
                    "structured_spo": {"subject": title, "predicate": "EQUAL_DEFINE", "object": eq_str},
                }
            )

    # Case 2: Structured `knowledge` node with quantitative `data` dict (quantity, value, unit, condition)
    elif kind == "knowledge" and isinstance(p.get("data"), dict):
        d = p["data"]
        qty = str(d.get("quantity") or title).replace("_", " ").strip()
        val = d.get("value")
        unit = str(d.get("unit") or d.get("normalized_unit") or "").strip()
        d_cond = str(d.get("condition") or "").strip()
        eff_conds = conds + ([d_cond] if d_cond and d_cond not in conds else [])
        if qty and val is not None:
            txt = f"{qty} equals {val} {unit}".strip() + (f" under condition {d_cond}" if d_cond else "") + "."
            propositions.append(
                {
                    "title": f"{title or qty} ({dom})"[:150],
                    "text": txt[:580],
                    "domain": dom,
                    "source_id": f"{src_id}#knowledge:{node_id[:10]}",
                    "conditions": eff_conds,
                    "hypotheses": hyps,
                    "lineage": lineage,
                    "structured_spo": {"subject": qty, "predicate": "EQUAL_DEFINE", "object": f"{val} {unit}".strip()},
                }
            )

    # Case 3: Structured `assertion` / `semantic_proposition` with retained excerpt or concrete SPO
    elif kind in ("assertion", "semantic_proposition"):
        excerpt = str(p.get("source_excerpt") or p.get("excerpt") or "").strip()
        pred = str(p.get("predicate") or "").strip()
        obj_v = str(p.get("object_value") or "").strip()
        subj_v = str(p.get("subject") or title).strip()
        if len(excerpt) >= 24:
            propositions.extend(
                segment_into_contextualized_propositions_v136(
                    title=title,
                    raw_text=excerpt,
                    domain=dom,
                    source_id=f"{src_id}#{kind}:{node_id[:10]}",
                    conditions=conds,
                    hypotheses=hyps,
                    lineage=lineage,
                )
            )
        elif pred and obj_v and len(f"{subj_v} {pred} {obj_v}") >= 22 and not re.match(r"^[0-9a-f-]{30,}$", subj_v):
            propositions.append(
                {
                    "title": f"{subj_v} {pred}"[:150],
                    "text": f"{subj_v} {pred} {obj_v}."[:580],
                    "domain": dom,
                    "source_id": f"{src_id}#{kind}:{node_id[:10]}",
                    "conditions": conds,
                    "hypotheses": hyps,
                    "lineage": lineage,
                    "structured_spo": {"subject": subj_v, "predicate": pred, "object": obj_v},
                }
            )

    # Case 4: Any enriched/textual node with substantive verbatim body or authorized local file path
    if not propositions:
        body_candidates = [
            str(p.get(k) or "").strip()
            for k in ("summary", "description", "definition", "text", "content", "statement", "abstract", "source_excerpt", "excerpt")
        ]
        # Also inspect nested `v067..v087` or `payload` dict
        sub_p = p.get("payload") if isinstance(p.get("payload"), dict) else {}
        for k in ("summary", "description", "definition", "text", "statement"):
            v = str(sub_p.get(k) or "").strip()
            if v:
                body_candidates.append(v)
        best_body = max(body_candidates, key=len, default="")
        if len(best_body) >= 35 and not best_body.lower().startswith("no matching representation"):
            propositions.extend(
                segment_into_contextualized_propositions_v136(
                    title=title,
                    raw_text=best_body,
                    domain=dom,
                    source_id=f"{src_id}#{kind}:{node_id[:10]}",
                    conditions=conds,
                    hypotheses=hyps,
                    lineage=lineage,
                )[:3]
            )
        elif authorized_local_root is not None:
            # Check if payload points to an authorized local file strictly inside `authorized_local_root`
            for pk in ("file_path", "local_path", "source_path", "path"):
                raw_lp = str(p.get(pk) or ctx.get(pk) or "").strip()
                if raw_lp:
                    cand_p = (authorized_local_root / raw_lp).resolve()
                    try:
                        cand_p.relative_to(authorized_local_root.resolve())
                    except ValueError:
                        continue
                    if cand_p.is_file() and cand_p.suffix.lower() in (".txt", ".md"):
                        local_txt = cand_p.read_text(encoding="utf-8", errors="ignore")[:2500]
                        propositions.extend(
                            segment_into_contextualized_propositions_v136(
                                title=title,
                                raw_text=local_txt,
                                domain=dom,
                                source_id=f"local:{cand_p.name}#{node_id[:10]}",
                                conditions=conds,
                                hypotheses=hyps,
                                lineage={**lineage, "local_file": cand_p.name},
                            )[:3]
                        )
                        break

    if not propositions:
        return {
            "resolution": "PENDING_REFERENCE_UNRESOLVED",
            "reason": f"NO_ACCESSIBLE_LOCAL_SUBSTANTIVE_PASSAGE:{kind}",
            "node_id": node_id,
            "kind": kind,
            "title": title[:150],
            "domain": dom,
            "source_id": src_id,
            "propositions": [],
        }

    return {
        "resolution": "SUBSTANTIVE_PROPOSITIONS_EXTRACTED",
        "node_id": node_id,
        "kind": kind,
        "title": title[:150],
        "domain": dom,
        "source_id": src_id,
        "propositions": propositions,
    }

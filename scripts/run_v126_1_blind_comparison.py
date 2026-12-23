from __future__ import annotations

"""
UWG V1.26.1 — Run Strict Two-Phase Blind 3-Arm Comparison:
    ARM_A (WITHOUT spreading) vs ARM_B (V1.25 only) vs ARM_C (V1.25 + V1.26).

Generates:
  - artifacts/v1.26/UWG_V1.26.1_BLIND_3ARM_COMPARISON.json
  - artifacts/v1.26/UWG_V1.26.1_BLIND_3ARM_REPORT.md
"""

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.blind_eval_v126_1 import run_blind_3arm_comparison_v126_1
from worldgraph.canonical_storage import CANONICAL_DB_PATH

OUT_DIR = ROOT / "artifacts" / "v1.26"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    db_before = CANONICAL_DB_PATH.stat().st_size

    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        res = run_blind_3arm_comparison_v126_1(conn)
    finally:
        conn.close()

    db_after = CANONICAL_DB_PATH.stat().st_size
    assert db_before == db_after, f"Canonical DB mutated! {db_before} != {db_after}"
    res["canonical_db_bytes"] = db_after
    res["canonical_db_untouched"] = True

    (OUT_DIR / "UWG_V1.26.1_BLIND_3ARM_COMPARISON.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    sc = res["overall_reasoning_scores"]
    proto = res["protocol"]
    lines = [
        "# UWG V1.26.1 — Comparaison en aveugle 3 bras (Sans étendage · V1.25 seule · V1.25+V1.26)",
        "",
        f"- **Date** : `{res['generated_at']}`",
        f"- **Protocole** : deux phases strictes — Phase 1 exécutée en aveugle sans accès au corrigé, scellée par SHA-256 (`{proto['phase1_sealed_bundle_sha256'][:20]}…`) ; Phase 2 notée sur barème uniforme `0–10` par question **avec exclusion explicite des simples changements de citation (`citation_change_counts_as_reasoning_gain = False`)**.",
        f"- **Gouvernance** : `{proto['governance']}` · Base canonique strictement intacte (`{db_after}` octets).",
        "",
        "## 1. Score global de raisonnement (hors citations, / 60 pts)",
        "",
        "| Bras comparé | Score raisonnement | Pourcentage | Gain net vs Sans étendage | Gain net vs V1.25 seule |",
        "|---|---:|---:|---:|---:|",
        f"| **Sans étendage (`ARM_A`)** | {sc['ARM_A_NO_SPREADING']['score']} / {sc['ARM_A_NO_SPREADING']['max']} | {sc['ARM_A_NO_SPREADING']['pct']} % | — | — |",
        f"| **V1.25 seule (`ARM_B`)** | **{sc['ARM_B_V125_ONLY']['score']} / {sc['ARM_B_V125_ONLY']['max']}** | **{sc['ARM_B_V125_ONLY']['pct']} %** | **+{sc['net_reasoning_gain_v125_over_base']}** | — |",
        f"| **V1.25 + V1.26 (`ARM_C`)** | **{sc['ARM_C_V125_PLUS_V126']['score']} / {sc['ARM_C_V125_PLUS_V126']['max']}** | **{sc['ARM_C_V125_PLUS_V126']['pct']} %** | **+{sc['net_reasoning_gain_v126_over_base']}** | **+{sc['net_reasoning_gain_v126_over_v125']}** |",
        "",
        f"- **Cas où seules les citations ont changé (comptés 0 pt de raisonnement)** : `{sc['citation_only_changes_explicitly_scored_zero']}` question(s).",
        "",
        "## 2. Détail par question (même question, même barème, corrigé appliqué après scellement)",
        "",
        "| Question | Verdict attendu | Sans étendage (/10) | V1.25 seule (/10) | V1.25+V1.26 (/10) | Δ V1.25 | Δ V1.26 vs V1.25 | Citations seules exclues ? |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for q in res["questions"]:
        a = q["arms"]["ARM_A_NO_SPREADING"]
        b = q["arms"]["ARM_B_V125_ONLY"]
        c = q["arms"]["ARM_C_V125_PLUS_V126"]
        d = q["reasoning_deltas"]
        cit_flag = "OUI (0 pt)" if (d["citation_only_delta_excluded_v125"] or d["citation_only_delta_excluded_v126"]) else "Non"
        lines.append(
            f"| `{q['question_id']}` | `{q['expected_verdict']}` | {a['reasoning_score']} (`{a['verdict']}`) | **{b['reasoning_score']}** (`{b['verdict']}`) | **{c['reasoning_score']}** (`{c['verdict']}`) | {d['v125_vs_no_spreading']:+d} | {d['v126_vs_v125_only']:+d} | {cit_flag} |"
        )

    lines.extend([
        "",
        "## 3. Analyse honnête des transferts Oscillateur/RLC (valide vs invalide)",
        "",
        "- **`B1_OSCILLATOR_RLC_VALID_TRANSFER` (transfert VALIDE)** : mesure si le système établit les correspondances d'équations, d'unités (`m↔L`, `c↔R`, `k↔1/C`), les invariants (`ω₀`, `ζ`, `δ`) et les limites de validité linéaires.",
        "- **`B2_OSCILLATOR_RLC_INVALID_TRANSFER` (transfert INVALIDE)** : mesure si le système **invalide explicitement** le transfert face à une bobine ferromagnétique saturée avec hystérésis, non-linéarité et hypothèse contradictoire de conservation stricte de l'énergie.",
        "- Un changement de citation (`citations_count_non_scored`) sans gain dans `reasoning_claims`, `equations_and_units`, `validity_conditions`, `limits_and_refutations` ou `contradictions_flagged` rapporte strictement **`0` point**.",
    ])
    (OUT_DIR / "UWG_V1.26.1_BLIND_3ARM_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "PASS",
        "phase1_seal": proto["phase1_sealed_bundle_sha256"][:20],
        "overall": sc,
        "per_question": [
            {
                "id": q["question_id"],
                "A_base": (q["arms"]["ARM_A_NO_SPREADING"]["reasoning_score"], q["arms"]["ARM_A_NO_SPREADING"]["verdict"], q["arms"]["ARM_A_NO_SPREADING"]["citations_count_non_scored"]),
                "B_v125": (q["arms"]["ARM_B_V125_ONLY"]["reasoning_score"], q["arms"]["ARM_B_V125_ONLY"]["verdict"], q["arms"]["ARM_B_V125_ONLY"]["citations_count_non_scored"]),
                "C_v126": (q["arms"]["ARM_C_V125_PLUS_V126"]["reasoning_score"], q["arms"]["ARM_C_V125_PLUS_V126"]["verdict"], q["arms"]["ARM_C_V125_PLUS_V126"]["citations_count_non_scored"]),
                "deltas": q["reasoning_deltas"],
            }
            for q in res["questions"]
        ],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

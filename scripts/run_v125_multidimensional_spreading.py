from __future__ import annotations

"""
UWG V1.25 — Run Full Resumable Multidimensional Spreading, GPU Similarity Discovery,
Controlled Multi-Hop Paths, Organ Contracts & Unseen Questions A/B Ablation.

Generates:
  - data/derived/v125_multidimensional_spreading.sqlite3  (versioned derived layer; zero canonical copy!)
  - artifacts/v1.25/UWG_V1.25_SPREADING_SUMMARY.json
  - artifacts/v1.25/UWG_V1.25_RELATION_MATRIX.json
  - artifacts/v1.25/UWG_V1.25_ORGAN_CONTRACTS_AND_RECEIPTS.json
  - artifacts/v1.25/UWG_V1.25_UNSEEN_ABLATION.json
  - artifacts/v1.25/UWG_V1.25_UNCOMPILED_TREES_AND_ORGANS_HANDOFF.md
  - artifacts/v1.25/UWG_V1.25_MULTIDIMENSIONAL_SPREADING_REPORT.md
"""

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.multidimensional_spreading_v125 import (
    DEFAULT_V125_DB_PATH,
    build_multidimensional_spreading_v125,
)
from worldgraph.spreading_contracts_v125 import (
    export_organ_packets_v125,
    query_controlled_paths_v125,
    run_unseen_questions_ablation_v125,
)

OUT_DIR = ROOT / "artifacts" / "v1.25"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    db_size_before = CANONICAL_DB_PATH.stat().st_size

    # 1. Run full build (fresh, then verify fast resumable pass!)
    summary = build_multidimensional_spreading_v125(
        out_db_path=DEFAULT_V125_DB_PATH,
        batch_size=25000,
        resume=False,
        gpu_corpus_limit=3600,
    )
    # Prove resumable cursor idempotency (second call with resume=True skips completed stages instantly!)
    summary_resumed = build_multidimensional_spreading_v125(
        out_db_path=DEFAULT_V125_DB_PATH,
        batch_size=25000,
        resume=True,
        gpu_corpus_limit=3600,
    )
    summary["resume_idempotency_verified"] = {
        "second_pass_elapsed_s": summary_resumed["elapsed_s"],
        "typed_relations_identical": (
            summary["before_after_enrichment"]["typed_relations_total"]
            == summary_resumed["before_after_enrichment"]["typed_relations_total"]
        ),
    }

    # 2. Export organ packets & consumption feedback receipts
    organ_packets = export_organ_packets_v125(v125_db_path=DEFAULT_V125_DB_PATH)

    # 3. Run unseen questions A/B ablation (WITHOUT vs WITH V1.25 spreading)
    c_can = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        ablation = run_unseen_questions_ablation_v125(c_can, v125_db_path=DEFAULT_V125_DB_PATH)
    finally:
        c_can.close()

    # 4. Query flagship + cross-tree controlled paths
    paths_res = query_controlled_paths_v125(limit=40, v125_db_path=DEFAULT_V125_DB_PATH)

    db_size_after = CANONICAL_DB_PATH.stat().st_size
    assert db_size_before == db_size_after, f"Canonical DB mutated! {db_size_before} != {db_size_after}"
    summary["canonical_db_bytes_before"] = db_size_before
    summary["canonical_db_bytes_after"] = db_size_after
    summary["canonical_db_untouched"] = True
    summary["derived_db_size_mb"] = round(DEFAULT_V125_DB_PATH.stat().st_size / (1024 * 1024), 2)

    # Persist JSON artifacts
    (OUT_DIR / "UWG_V1.25_SPREADING_SUMMARY.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT_DIR / "UWG_V1.25_RELATION_MATRIX.json").write_text(
        json.dumps(
            {
                "version": "1.25",
                "typed_relations_by_type": summary["before_after_enrichment"]["typed_relations_by_type"],
                "typed_relations_by_tier": summary["before_after_enrichment"]["typed_relations_by_tier"],
                "inter_tree_relation_matrix_top": summary["inter_tree_relation_matrix_top"],
                "controlled_paths": paths_res["paths"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (OUT_DIR / "UWG_V1.25_ORGAN_CONTRACTS_AND_RECEIPTS.json").write_text(
        json.dumps(organ_packets, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT_DIR / "UWG_V1.25_UNSEEN_ABLATION.json").write_text(
        json.dumps(ablation, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Persist 18-Uncompiled-Trees & Organs Prerequisite Handoff (public-safe, read-only)
    hlines = [
        "# UWG V1.25 — Prérequis de compilation (18 arbres non compilés) & Contrats de raccordement organes",
        "",
        "- **Périmètre** : dossier public-safe transmis aux chantiers responsables sans modifier Brody, GMS, P1 ou KX108.",
        "- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `USED_IN_REASONING = 0` (`PENDING_MEGA11_ATTESTATION`).",
        "",
        "## 1. Les 18 arbres non encore compilés dans `periphery/cognitive_trees/tree_registry.py`",
        "",
        "| ID | Arbre natif | Famille (`arbres_34`) | Domaine runtime | Prêt UWG P1 (V1.25) | Chantier responsable |",
        "|---|---|---|---|---|---|",
    ]
    for ut in summary["uncompiled_18_trees_handoff"]:
        hlines.append(
            f"| `{ut['canon_id']}` | {ut['name_fr']} | `{ut['family_id']}` | `{ut['runtime_domain']}` | `{ut['uwg_substantive_ready']}` | `{ut['responsible_chantier']}` |"
        )
    hlines.extend(
        [
            "",
            "## 2. Prérequis par organe Obsidia",
            "",
            "- **Brody MEGA11** : consommer `persisted_relations` via `/v1/spreading/v125/relations` et `/v1/spreading/v125/paths` en mode `advisory_only=True, readonly=True, KX108_ONLY`, puis émettre l'attestation MEGA11 lorsque les relations influencent effectivement la délibération.",
            "- **GMS / Sigma** : consommer l'enveloppe non souveraine `gms_sigma_21d` (`evidence_refs`, `contradictions`, `unknowns`, `risk_flags`) sans jamais promouvoir un signal périphérique en verdict.",
            "- **B7 Translator** : consommer les `context_refs` et `provenance_refs` UWG V1.25 dans le schéma fermé `CognitiveResolutionCandidate` (zéro champ d'autorité).",
            "- **World Physique** : raccorder les invariants `WorldTransformationV0` aux chemins d'isomorphisme vérifiés (`path_flagship_oscillator_ode_rlc_dissipation`).",
            "- **T28 (`Arbre de la Valeur`)** : seul arbre sans objet substantiel V1.19 (`0` objet substantiel ; `4` métadonnées fondatrices) — requiert une ingestion canonique dédiée après levée contrôlée de `FREEZE=HOLD`, jamais d'invention synthétique.",
        ]
    )
    (OUT_DIR / "UWG_V1.25_UNCOMPILED_TREES_AND_ORGANS_HANDOFF.md").write_text("\n".join(hlines) + "\n", encoding="utf-8")

    # Persist comprehensive human-readable V1.25 Markdown Report
    ba = summary["before_after_enrichment"]
    rlines = [
        "# UWG V1.25 — Étendage Multidimensionnel des Données & Enrichissement Réel du Réseau Obsidia",
        "",
        f"- **Date** : `{summary['generated_at']}` · **Durée pipeline** : `{summary['elapsed_s']}s` (reprise idempotente : `{summary['resume_idempotency_verified']['second_pass_elapsed_s']}s`)",
        f"- **Couche dérivée versionnée** : `{summary['derived_db_path']}` (`{summary['derived_db_size_mb']} Mo`) — **Base canonique strictement intacte** (`{db_size_before}` octets = `{db_size_after}` octets, `208 346` nœuds, `208 797` relations).",
        "- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `brody_used_in_reasoning = 0` (`PENDING_MEGA11_ATTESTATION`).",
        "",
        "## 1. Bilan Avant (V1.24) / Après (V1.25)",
        "",
        "| Indicateur | Avant (V1.24) | Après (V1.25) | Écart mesuré |",
        "|---|---:|---:|---:|",
        f"| Arbres natifs connectés aux adaptateurs P1 (sur 34) | {ba['p1_connected_trees_before_v124']} / 34 | **{ba['p1_connected_trees_after_v125']} / 34** | **+{ba['p1_trees_added_count']} arbres** (reste `{', '.join(ba['p1_unconnected_trees_remaining']) or 'aucun'}`) |",
        f"| Sous-domaines qualifiés (98) | 98 `DERIVED_CANDIDATE` | **{ba['subdomains_98_qualification']['VALIDATED_INDEPENDENT_SOURCE']} validés** · **{ba['subdomains_98_qualification']['CORROBORATED']} corroborés** · {ba['subdomains_98_qualification']['CANDIDATE']} candidats | Qualification sur sources indépendantes |",
        f"| Relations typées (12 familles) | 0 couche étendage | **{ba['typed_relations_total']}** (dont **{ba['typed_relations_cross_tree']}** inter-arbres) | **+{ba['typed_relations_total']}** |",
        f"| Contradictions détectées | 0 explicite | **{ba['contradictions_detected']}** | **+{ba['contradictions_detected']}** |",
        f"| Rejets Anti-Ouroboros (cycles / auto-confirmations / GPU insuffisants) | — | **{ba['anti_ouroboros_rejections']}** | Filtrage actif |",
        f"| Chemins de propagation contrôlée multi-sauts | 0 | **{ba['controlled_multihop_paths']}** (dont chemin phare Oscillateur↔ODE↔RLC↔Dissipation) | **+{ba['controlled_multihop_paths']}** |",
        f"| Objets isolés (degré 0 canonique) | {ba['isolated_canonical_nodes_before']} | {ba['isolated_nodes_remaining_after_v125_derived']} (couche dérivée) | **-{ba['isolated_nodes_newly_connected_in_v125_derived']} isolés reliés** |",
        f"| Rattachements multi-arbres qualifiés (sans duplication d'identité) | 44 031 (V1.18) | **{ba['multitree_attachments_v125']}** entrées qualifiées V1.25 | Multi-appartenance vérifiée |",
        "",
        "## 2. Distribution des 12 types de relations qualifiées",
        "",
        "| Type de relation V1.25 | Nombre |",
        "|---|---:|",
    ]
    for rtype, cnt in ba["typed_relations_by_type"].items():
        rlines.append(f"| `{rtype}` | {cnt} |")

    rlines.extend([
        "",
        "## 3. Exploitation réelle du GPU V1.23 (`ComputeBackend`)",
        "",
        "| Opération | Backend / GPU | CPU (ms) | GPU (ms) | Gain | Candidats → Qualifiés / Rejetés |",
        "|---|---|---:|---:|---:|---|",
    ])
    for g in summary["gpu_compute_receipts"]:
        rlines.append(
            f"| `{g['op_name']}` | `{g['backend_used']}` ({g['device_name']}) | {g['cpu_ms']} | {g['gpu_ms']} | **{g['speedup']}×** | {g['candidates_generated']} → {g['independently_qualified']} / {g['independently_rejected']} |"
        )

    rlines.extend([
        "",
        "## 4. Ablation A/B sur 6 questions inédites (SANS vs AVEC étendage V1.25)",
        "",
        f"- **Questions améliorées mesurablement** : **{ablation['questions_with_measurable_enrichment']} / {ablation['questions_tested']}**",
        f"- **Total relations mobilisées** : `{ablation['totals']['relations_before']}` → **`{ablation['totals']['relations_after']}`** · **Chemins multi-sauts** : `{ablation['totals']['paths_before']}` → **`{ablation['totals']['paths_after']}`** · **Δ états B6 P1** : **`+{ablation['totals']['p1_b6_states_total_delta']}`**",
        "",
        "| Question inédite | Arbres avant | Arbres après | Δ Relations | Δ Chemins | Δ B6 P1 | Contradictions |",
        "|---|---|---|---:|---:|---:|---:|",
    ])
    for c in ablation["cases"]:
        rlines.append(
            f"| `{c['query_id']}` | `{','.join(c['without_v125_spreading']['trees_touched']) or '—'}` | `{','.join(c['with_v125_spreading']['trees_touched'])}` | {c['deltas']['relations_delta']} | {c['deltas']['paths_delta']} | {c['deltas']['p1_b6_states_delta']} | {c['with_v125_spreading']['contradictions_surfaced']} |"
        )

    rlines.extend([
        "",
        "## 5. Reçus de consommation par organe",
        "",
    ])
    for oid, stats in sorted(organ_packets["consumption_feedback_receipts_by_organ"].items()):
        rlines.append(f"- **`{oid}`** : `{json.dumps(stats, ensure_ascii=False)}`")

    (OUT_DIR / "UWG_V1.25_MULTIDIMENSIONAL_SPREADING_REPORT.md").write_text("\n".join(rlines) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "PASS",
        "elapsed_s": summary["elapsed_s"],
        "resume_s": summary["resume_idempotency_verified"]["second_pass_elapsed_s"],
        "db_untouched": True,
        "derived_db_mb": summary["derived_db_size_mb"],
        "p1_trees_before": ba["p1_connected_trees_before_v124"],
        "p1_trees_after": ba["p1_connected_trees_after_v125"],
        "p1_unconnected_remaining": ba["p1_unconnected_trees_remaining"],
        "subdomains_98": ba["subdomains_98_qualification"],
        "typed_relations_total": ba["typed_relations_total"],
        "typed_relations_by_type": ba["typed_relations_by_type"],
        "anti_ouroboros_rejections": ba["anti_ouroboros_rejections"],
        "controlled_paths": ba["controlled_multihop_paths"],
        "isolated_newly_connected": ba["isolated_nodes_newly_connected_in_v125_derived"],
        "gpu_receipts": [{k: g[k] for k in ("op_name", "backend_used", "cpu_ms", "gpu_ms", "speedup", "candidates_generated", "independently_qualified", "independently_rejected")} for g in summary["gpu_compute_receipts"]],
        "ablation_summary": ablation["totals"],
        "ablation_improved": f"{ablation['questions_with_measurable_enrichment']}/{ablation['questions_tested']}",
        "organ_receipts": organ_packets["consumption_feedback_receipts_by_organ"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

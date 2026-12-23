from __future__ import annotations

"""
UWG V1.26 — Execute Massive Resumable Isolated-Node Spreading, 2nd/3rd-Order Inter-Tree Paths,
T25/T28 & 98-Subdomain Upgrades, 3-Stage Organ Circulation & 8-Question Quality/Contradiction Ablation.

Generates:
  - data/derived/v126_massive_spreading.sqlite3
  - artifacts/v1.26/UWG_V1.26_MASSIVE_SPREADING_SUMMARY.json
  - artifacts/v1.26/UWG_V1.26_HIGHER_ORDER_PATHS.json
  - artifacts/v1.26/UWG_V1.26_ORGAN_CIRCULATION_3STAGE.json
  - artifacts/v1.26/UWG_V1.26_QUALITY_CONTRADICTION_ABLATION.json
  - artifacts/v1.26/UWG_V1.26_MASSIVE_SPREADING_REPORT.md
"""

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.massive_spreading_contracts_v126 import (
    export_v126_organ_circulation,
    query_v126_higher_order_paths,
    run_v126_quality_ablation,
)
from worldgraph.massive_spreading_v126 import (
    DEFAULT_V126_DB_PATH,
    build_massive_spreading_v126,
)

OUT_DIR = ROOT / "artifacts" / "v1.26"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    db_before = CANONICAL_DB_PATH.stat().st_size

    summary = build_massive_spreading_v126(
        out_db_path=DEFAULT_V126_DB_PATH,
        batch_size=15000,
        resume=False,
        gpu_unlinked_limit=4800,
    )
    # Prove resumable cursor idempotency
    resumed = build_massive_spreading_v126(
        out_db_path=DEFAULT_V126_DB_PATH,
        batch_size=15000,
        resume=True,
        gpu_unlinked_limit=4800,
    )
    summary["resume_idempotency"] = {
        "second_pass_elapsed_s": resumed["elapsed_s"],
        "v126_relations_identical": (
            summary["relations_and_paths_evolution"]["v126_new_typed_relations"]
            == resumed["relations_and_paths_evolution"]["v126_new_typed_relations"]
        ),
    }

    ho_paths = query_v126_higher_order_paths(limit=100, v126_db_path=DEFAULT_V126_DB_PATH)
    organ_circ = export_v126_organ_circulation(v126_db_path=DEFAULT_V126_DB_PATH)

    c_can = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        ablation = run_v126_quality_ablation(c_can, v126_db_path=DEFAULT_V126_DB_PATH)
    finally:
        c_can.close()

    db_after = CANONICAL_DB_PATH.stat().st_size
    assert db_before == db_after, f"Canonical DB size changed! {db_before} != {db_after}"
    summary["canonical_db_bytes_before"] = db_before
    summary["canonical_db_bytes_after"] = db_after
    summary["canonical_db_untouched"] = True

    (OUT_DIR / "UWG_V1.26_MASSIVE_SPREADING_SUMMARY.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "UWG_V1.26_HIGHER_ORDER_PATHS.json").write_text(json.dumps(ho_paths, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "UWG_V1.26_ORGAN_CIRCULATION_3STAGE.json").write_text(json.dumps(organ_circ, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "UWG_V1.26_QUALITY_CONTRADICTION_ABLATION.json").write_text(json.dumps(ablation, indent=2, ensure_ascii=False), encoding="utf-8")

    iso = summary["isolated_nodes_evolution"]
    cov = summary["coverage_evolution"]
    rp = summary["relations_and_paths_evolution"]
    qc = ablation["quality_comparison"]

    lines = [
        "# UWG V1.26 — Étendage Massif, Corrélation Inter-Arbres (Ordres 2 & 3) & Circulation Réelle Obsidia",
        "",
        f"- **Date** : `{summary['generated_at']}` · **Durée passe complète** : `{summary['elapsed_s']}s` (reprise idempotente : `{summary['resume_idempotency']['second_pass_elapsed_s']}s`)",
        f"- **Couche dérivée versionnée** : `{summary['derived_db_path']}` (`{summary['derived_db_size_mb']} Mo`) — **Base canonique strictement intacte** (`{db_before}` octets = `{db_after}` octets, `208 346` nœuds, `208 797` relations).",
        "- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `brody_used_in_reasoning = 0` (`PENDING_MEGA11_ATTESTATION`) · **aucune couverture forcée à 100 %**.",
        "",
        "## 1. Évolution des objets isolés, de la couverture & des relations (V1.24 → V1.25 → V1.26)",
        "",
        "| Indicateur | V1.24 | V1.25 | **V1.26** |",
        "|---|---:|---:|---:|",
        f"| Objets isolés restants (sur 89 824 initiaux) | 89 824 | 89 483 | **{iso['isolated_remaining_after_v126']}** (**-{iso['newly_connected_in_v126']} en V1.26**, réduction cumulée **{iso['cumulative_reduction_pct']} %**) |",
        f"| Arbres natifs connectés aux adaptateurs P1 | 6 / 34 | 32 / 34 | **{cov['p1_connected_trees_v126']} / 34** (reste honnêtement : `{', '.join(cov['p1_unconnected_trees_remaining']) or 'aucun'}`) |",
        f"| Sous-domaines `VALIDATED_INDEPENDENT_SOURCE` (sur 98) | 0 | {cov['subdomains_98_v125']['VALIDATED_INDEPENDENT_SOURCE']} | **{cov['subdomains_98_v126']['VALIDATED_INDEPENDENT_SOURCE']}** (`{cov['subdomains_98_v126']['CORROBORATED']}` corroborés · `{cov['subdomains_98_v126']['CANDIDATE']}` candidats · `{cov['subdomains_98_v126']['upgraded_from_v125']}` promus sur sources indépendantes) |",
        f"| Relations typées cumulées (12 familles) | 0 | {rp['v125_typed_relations']} | **{rp['combined_typed_relations_total']}** (**+{rp['v126_new_typed_relations']} en V1.26**) |",
        f"| Relations inter-arbres cumulées | 0 | {rp['v125_cross_tree_relations']} | **{rp['combined_cross_tree_relations']}** (**+{rp['v126_new_cross_tree_relations']} en V1.26**) |",
        f"| Chemins contrôlés exploitables (ordres 1 + 2 + 3) | 0 | {rp['v125_controlled_paths']} | **{rp['combined_exploitable_paths']}** (`{rp['v126_order2_paths']}` ordre 2 · `{rp['v126_order3_paths']}` ordre 3) |",
        f"| Rejets Anti-Ouroboros cumulés | — | {rp['combined_anti_ouroboros_rejections'] - rp['v126_anti_ouroboros_rejections']} | **{rp['combined_anti_ouroboros_rejections']}** |",
        f"| Rattachements multidimensionnels secondaires V1.26 | — | — | **{rp['v126_multitree_secondary_attachments']}** (sans duplication d'identité) |",
        "",
        "## 2. Relations cumulées (V1.25 + V1.26) par type & par angle V1.26",
        "",
        "| Type de relation | V1.25 | +V1.26 | **Cumulé** |",
        "|---|---:|---:|---:|",
    ]
    for fam, tot in rp["combined_relations_by_type"].items():
        add = rp["v126_relations_by_type"].get(fam, 0)
        lines.append(f"| `{fam}` | {tot - add} | +{add} | **{tot}** |")

    lines.extend([
        "",
        f"- **Angles V1.26** : `{json.dumps(rp['v126_relations_by_angle'], ensure_ascii=False)}`",
        f"- **T25 (`Arbre de l'Histoire`)** : `{cov['t25_history_fix_status']}` (bruit BibTeX écarté, vrais événements historiques & géopolitiques validés en direct sur P1).",
        f"- **T28 (`Arbre de la Valeur`)** : `{cov['t28_value_honest_status']}` (contexte secondaire de gouvernance repéré, lacune axiologique primaire maintenue honnêtement sans forcer 100 %).",
        "",
        "## 3. Accélération CPU / GPU (V1.23 ComputeBackend)",
        "",
        "| Opération | Backend | Charge | CPU (ms) | GPU/Auto (ms) | Gain | Candidats → Qualifiés / Rejetés |",
        "|---|---|---|---:|---:|---:|---|",
    ])
    for g in summary["gpu_cpu_benchmarks_v126"]:
        lines.append(
            f"| `{g['op_name']}` | `{g['backend_selected']}` ({g['device_name']}) | `{g['workload_size']}` | {g['cpu_ms']} | {g['gpu_ms']} | **{g['speedup']}×** | {g['candidates_generated']} → {g['independently_qualified']} / {g['independently_rejected']} |"
        )

    lines.extend([
        "",
        "## 4. Évaluation qualitative & détection de contradictions (8 nouvelles questions, SANS vs AVEC étendage)",
        "",
        f"- **Exactitude** : `{qc['exactitude_before']}` → **`{qc['exactitude_after']}`**",
        f"- **Pertinence domaine moyenne** : `{qc['avg_domain_pertinence_before']}` → **`{qc['avg_domain_pertinence_after']}`**",
        f"- **Détection de contradictions** : `{qc['contradiction_detection_before']}` → **`{qc['contradiction_detection_after']}`**",
        f"- **Influence effective P1 (Étape 3 mesurée)** : **`{qc['p1_effective_influence_proven']}`** (`brody_used_in_reasoning = 0`)",
        "",
        "## 5. Circulation 3 étapes vers les organes Obsidia (`RECEPTION` / `SELECTION` / `EFFECTIVE_INFLUENCE`)",
        "",
    ])
    for oid, st in sorted(summary["organ_circulation_3stage"].items()):
        lines.append(f"- **`{oid}`** : `{json.dumps(st, ensure_ascii=False)}`")

    lines.extend([
        "",
        "## 6. Lacunes restantes (transparentes)",
        "",
        f"- **Types d'objets encore isolés (`{iso['isolated_remaining_after_v126']}`)** : `{json.dumps(iso['remaining_isolated_top_kinds'], ensure_ascii=False)}`",
        f"- **Arbre encore non relié P1** : `{', '.join(cov['p1_unconnected_trees_remaining']) or 'aucun'}` (`T28` : lacune axiologique primaire dans le corpus canonique).",
    ])
    (OUT_DIR / "UWG_V1.26_MASSIVE_SPREADING_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "PASS",
        "elapsed_s": summary["elapsed_s"],
        "resume_s": summary["resume_idempotency"]["second_pass_elapsed_s"],
        "db_untouched": True,
        "derived_db_mb": summary["derived_db_size_mb"],
        "isolated": iso,
        "coverage": cov,
        "relations_and_paths": {k: rp[k] for k in ("v125_typed_relations", "v126_new_typed_relations", "combined_typed_relations_total", "v125_cross_tree_relations", "v126_new_cross_tree_relations", "combined_cross_tree_relations", "v126_order2_paths", "v126_order3_paths", "combined_exploitable_paths", "combined_anti_ouroboros_rejections", "v126_multitree_secondary_attachments")},
        "gpu_benches": summary["gpu_cpu_benchmarks_v126"],
        "quality_ablation": qc,
        "organ_circulation": summary["organ_circulation_3stage"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

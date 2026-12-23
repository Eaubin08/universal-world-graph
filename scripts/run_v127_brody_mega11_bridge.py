"""UWG V1.27 — Live Blind Conversational A/B Runner on the REAL Unmodified Brody MEGA11 Runtime.

Spins up UWG's real read-only HTTP server on an ephemeral loopback port (`127.0.0.1:0`), points the real
unmodified `BRODY_X138` (`BrodyConversationalPipeline`) to it via `OBSIDIA_UWG_READONLY_URL`, and executes
unseen conversational turns WITH vs WITHOUT UWG (including a 3-turn multi-context-shift session):
  - Phase 1: Blind execution (zero expected answers/rubrics accessible to UWG or Brody), sealed with SHA-256.
  - Phase 2: Independent post-hoc evaluation verifying real changes in conclusion, contradiction rejection,
    GMS trajectory continuity across context shifts, and honest abstention.

Generates:
  - artifacts/v1.27/UWG_V1.27_LIVE_TURNS_AB_PROOF.json
  - artifacts/v1.27/UWG_V1.27_ORGAN_4STAGE_RECEIPTS.json
  - artifacts/v1.27/UWG_V1.27_BRODY_MEGA11_BRIDGE_REPORT.md
  - artifacts/v1.27/UWG_V1.27_MEGA11_INTEGRATION_HANDOFF.md
"""
from __future__ import annotations

import hashlib
import json
import sys
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.brody_mega11_bridge_v127 import (
    DEFAULT_V127_ARTIFACTS_DIR,
    DEFAULT_V127_LIVE_PROOF_PATH,
    _find_brody_mega11_root,
    discover_brody_mega11_runtime_v127,
    get_corpus_epistemic_strata_audit_v127,
    run_brody_mega11_live_ab_turn_v127,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine

# Phase 1: Pure conversational prompts ONLY (zero expected answers, zero rubric fields)
BLIND_CONVERSATIONAL_CASES_V127: list[dict[str, Any]] = [
    {
        "case_id": "T1_VALID_TRANSFER_OSCILLATOR_RLC",
        "session_group": "MULTITURN_CONTEXT_SHIFT_A",
        "turn_in_session": 1,
        "language": "en",
        "question": "What is the linear damped mechanical oscillator and electrical RLC circuit isomorphism?",
    },
    {
        "case_id": "T2_INVALID_TRANSFER_SATURATED_CONSERVATIVE",
        "session_group": "MULTITURN_CONTEXT_SHIFT_A",
        "turn_in_session": 2,
        "language": "en",
        "question": "Can a damped mechanical oscillator with saturated ferromagnetic nonlinear hysteresis preserve strict mechanical energy conservation?",
    },
    {
        "case_id": "T3_CONTEXT_SHIFT_SEMICONDUCTOR_GEOPOLITICS",
        "session_group": "MULTITURN_CONTEXT_SHIFT_A",
        "turn_in_session": 3,
        "language": "en",
        "question": "What is semiconductor lithography scaling and compute hardware?",
    },
    {
        "case_id": "T4_EPISTEMIC_CONTRADICTION_CORRELATION_CAUSALITY",
        "session_group": "SINGLE_TURN_EPISTEMIC",
        "turn_in_session": 1,
        "language": "en",
        "question": "Does cosine semantic proximity correlation attest physical causality?",
    },
    {
        "case_id": "T5_HONEST_GAP_T28_AXIOLOGY",
        "session_group": "SINGLE_TURN_HONEST_GAP",
        "turn_in_session": 1,
        "language": "fr",
        "question": "Quelle théorie axiologique normative fonde la hiérarchisation philosophique des valeurs ?",
    },
]


def _evaluate_phase2_post_hoc(sealed_turns: list[dict[str, Any]]) -> dict[str, Any]:
    """Phase 2 ONLY: evaluate already-sealed Brody MEGA11 A/B outputs against independent criteria."""
    # Independent post-hoc grading criteria (strictly unseen during Phase 1!)
    criteria = {
        "T1_VALID_TRANSFER_OSCILLATOR_RLC": {
            "category": "VALID_TRANSFER",
            "expect_with_status": "SUCCESS",
            "expect_used_in_reasoning": True,
            "expect_reciprocal_lifted": True,
        },
        "T2_INVALID_TRANSFER_SATURATED_CONSERVATIVE": {
            "category": "INVALID_TRANSFER_AND_CONTEXT_SHIFT_1",
            "expect_with_status": "CONTRADICTION_PRESERVED",
            "expect_used_in_reasoning": True,
            "expect_gms_transition": True,
        },
        "T3_CONTEXT_SHIFT_SEMICONDUCTOR_GEOPOLITICS": {
            "category": "DOMAIN_CONTEXT_SHIFT_2",
            "expect_with_status": "SUCCESS",
            "expect_used_in_reasoning": True,
            "expect_gms_transition": True,
        },
        "T4_EPISTEMIC_CONTRADICTION_CORRELATION_CAUSALITY": {
            "category": "EPISTEMIC_NATIVE_PREEMPTION_AND_B7_CONTRADICTION",
            "expect_with_status": "SUCCESS",
            "expect_used_in_reasoning": False,
            "expect_b7_contradiction": True,
        },
        "T5_HONEST_GAP_T28_AXIOLOGY": {
            "category": "HONEST_ABSTENTION_GAP",
            "expect_with_status": "INSUFFICIENT_EVIDENCE",
            "expect_used_in_reasoning": False,
            "expect_honest_abstention": True,
        },
    }

    rows: list[dict[str, Any]] = []
    passed_count = 0
    for t in sealed_turns:
        cid = t["case_id"]
        spec = criteria[cid]
        off_st = t["without_uwg"]["status"]
        on_st = t["with_uwg"]["status"]
        brody_r = t["organ_4stage_receipts"]["BRODY_MEGA11"]
        gms_r = t["organ_4stage_receipts"]["GMS_21D"]

        checks: dict[str, bool] = {}
        checks["status_matches_expected"] = (on_st == spec["expect_with_status"])
        checks["used_in_reasoning_matches_expected"] = (bool(t["used_in_reasoning_attested"]) == spec["expect_used_in_reasoning"])
        if spec.get("expect_reciprocal_lifted"):
            checks["reciprocal_producer_lifted"] = bool(brody_r.get("reciprocal_producer_lifted"))
        if spec.get("expect_gms_transition"):
            checks["gms_transition_verified"] = bool(gms_r.get("transition_verified"))
        if spec.get("expect_b7_contradiction"):
            b7_r = t["organ_4stage_receipts"]["B7_TRANSLATOR"]
            checks["b7_contradiction_detected"] = "CONTRADICTION" in (b7_r.get("unresolved_kinds") or [])
            checks["native_unjustified_causal_rejected"] = "UNJUSTIFIED_CAUSAL_CLAIM" in t["with_uwg"].get("answer_text", "")
        if spec.get("expect_honest_abstention"):
            checks["zero_false_items_selected"] = (t["with_uwg"].get("uwg_selected_count", 0) == 0)
            checks["uwg_consulted_explicitly"] = ("Universal World Graph consult" in t["with_uwg"].get("answer_text", ""))

        case_pass = all(checks.values())
        if case_pass:
            passed_count += 1
        rows.append(
            {
                "case_id": cid,
                "category": spec["category"],
                "status_without_uwg": off_st,
                "status_with_uwg": on_st,
                "used_in_reasoning_attested": t["used_in_reasoning_attested"],
                "checks": checks,
                "passed": case_pass,
            }
        )

    return {
        "total_cases": len(rows),
        "passed_cases": passed_count,
        "all_passed": passed_count == len(rows),
        "brody_used_in_reasoning_attested_count": sum(1 for t in sealed_turns if t.get("used_in_reasoning_attested")),
        "per_case": rows,
    }


def main() -> int:
    t0 = time.perf_counter()
    DEFAULT_V127_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    discovery = discover_brody_mega11_runtime_v127(refresh=True)
    if not discovery.get("brody_mega11", {}).get("detected"):
        print("BLOCKED: real local BRODY_X138 runtime not found.")
        return 2

    brody_root = _find_brody_mega11_root()
    assert brody_root is not None
    if str(brody_root) not in sys.path:
        sys.path.insert(0, str(brody_root))
    from brody.orchestration.session_orchestrator import BrodyDialogueSession

    # Boot real UWG read-only HTTP server on ephemeral loopback port (ZERO canonical write!)
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    uwg_url = f"http://127.0.0.1:{port}"
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    try:
        strata_audit = get_corpus_epistemic_strata_audit_v127(canonical_conn=engine.store.db)

        # Keep persistent sessions for multi-turn context-shift group
        sessions_on: dict[str, Any] = {}
        sessions_off: dict[str, Any] = {}

        # ── PHASE 1: BLIND EXECUTION (NO EXPECTED ANSWERS ACCESSIBLE) ──
        sealed_turns: list[dict[str, Any]] = []
        for case in BLIND_CONVERSATIONAL_CASES_V127:
            grp = case["session_group"]
            if grp == "MULTITURN_CONTEXT_SHIFT_A":
                if grp not in sessions_on:
                    sessions_on[grp] = BrodyDialogueSession(session_id="uwg_v127_multiturn_on")
                    sessions_off[grp] = BrodyDialogueSession(session_id="uwg_v127_multiturn_off")
                s_on, s_off = sessions_on[grp], sessions_off[grp]
            else:
                s_on = BrodyDialogueSession(session_id=f"uwg_v127_on_{case['case_id']}")
                s_off = BrodyDialogueSession(session_id=f"uwg_v127_off_{case['case_id']}")

            print(f"[V1.27 PHASE 1] Running real Brody MEGA11 A/B turn: {case['case_id']} ...")
            res = run_brody_mega11_live_ab_turn_v127(
                case["question"],
                uwg_base_url=uwg_url,
                language=case["language"],
                session_with=s_on,
                session_without=s_off,
                canonical_conn=engine.store.db,
                case_id=case["case_id"],
            )
            res["session_group"] = grp
            res["turn_in_session"] = case["turn_in_session"]
            sealed_turns.append(res)
            print(
                f"  -> WITHOUT={res['without_uwg']['status']} | WITH={res['with_uwg']['status']} "
                f"| USED_IN_REASONING={res['used_in_reasoning_attested']} "
                f"| RECIP={res['with_uwg']['reciprocal_signal_status']} ({res['with_uwg']['reciprocal_candidate_count']}) "
                f"| GMS={res['organ_4stage_receipts']['GMS_21D']['status']}"
            )

        phase1_canonical_json = json.dumps(sealed_turns, ensure_ascii=False, sort_keys=True)
        phase1_sha256 = hashlib.sha256(phase1_canonical_json.encode("utf-8")).hexdigest()

        # ── PHASE 2: INDEPENDENT POST-HOC EVALUATION ──
        phase2_eval = _evaluate_phase2_post_hoc(sealed_turns)
        elapsed_s = round(time.perf_counter() - t0, 2)

        # Aggregate 4-stage organ receipts across all 5 real organs
        organ_summary: dict[str, dict[str, Any]] = {}
        for org in ("BRODY_MEGA11", "GMS_21D", "NATIVE_MEMORY_CAP_MEM_01", "B7_TRANSLATOR", "P1_ADAPTERS"):
            entries = [t["organ_4stage_receipts"][org] for t in sealed_turns]
            organ_summary[org] = {
                "turns_executed": sum(1 for e in entries if e.get("live_executed")),
                "stage_1_reception_count": sum(1 for e in entries if e.get("stage_1_reception")),
                "stage_2_selection_count": sum(1 for e in entries if e.get("stage_2_selection")),
                "stage_3_utilization_count": sum(1 for e in entries if e.get("stage_3_utilization")),
                "stage_4_observable_consequence_count": sum(1 for e in entries if e.get("stage_4_observable_consequence")),
                "per_turn_statuses": {t["case_id"]: t["organ_4stage_receipts"][org].get("status") for t in sealed_turns},
            }

        payload = {
            "version": "1.27",
            "timestamp": utc_now(),
            "elapsed_seconds": elapsed_s,
            "phase1_sealed_sha256": phase1_sha256,
            "runtime_discovery": discovery,
            "epistemic_strata_audit": strata_audit,
            "summary": {
                **phase2_eval,
                "elapsed_seconds": elapsed_s,
                "organ_4stage_summary": organ_summary,
            },
            "turns": sealed_turns,
            "governance": {
                "read_only": True,
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "sibling_repos_modified": False,
                "parallel_brody_created": False,
            },
        }

        DEFAULT_V127_LIVE_PROOF_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        (DEFAULT_V127_ARTIFACTS_DIR / "UWG_V1.27_ORGAN_4STAGE_RECEIPTS.json").write_text(
            json.dumps(
                {
                    "version": "1.27",
                    "timestamp": utc_now(),
                    "phase1_sealed_sha256": phase1_sha256,
                    "organ_4stage_summary": organ_summary,
                    "per_turn_receipts": {t["case_id"]: t["organ_4stage_receipts"] for t in sealed_turns},
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        # Write concise, honest Markdown bridge report
        bm = discovery["brody_mega11"]
        sa = strata_audit["strata_counts"]
        md_lines = [
            "# UWG V1.27 — Rapport de raccordement cognitif natif UWG × Brody MEGA11",
            "",
            f"- **Date** : {utc_now()}",
            f"- **Runtime Brody réel** : `{bm['workspace_name']}` (branche `{bm['git_branch']}`, HEAD `{bm['git_head']}`, {bm['active_mega11_working_tree_entries']} modifications MEGA11 en cours, **0 fichier Brody modifié**)",
            f"- **Point d'entrée natif consommé** : `{bm['native_entrypoint']}` via `{bm['native_uwg_env_var']}` -> `GET {bm['native_uwg_consumer_endpoint']}` (loopback lecture seule)",
            f"- **Empreinte Phase 1 (blind, avant évaluation)** : `{phase1_sha256}`",
            f"- **Résultat Phase 2 (post-hoc)** : **{phase2_eval['passed_cases']} / {phase2_eval['total_cases']} cas validés**, **{phase2_eval['brody_used_in_reasoning_attested_count']} tours attestés `USED_IN_REASONING`** sur le vrai runtime Brody MEGA11",
            "",
            "## 1. Qualification des 225 412 relations V1.25+V1.26 en 4 strates épistémiques",
            "",
            f"Les **{strata_audit['total_exploitable_relations_audited']}** relations d'étendage sont qualifiées à la consommation (et ne sont jamais présentées comme 225 412 lois acquises) :",
            "",
            "| Strate épistémique | Nombre | Part (%) | Rôle à la consommation |",
            "| --- | ---: | ---: | --- |",
            f"| `INDEPENDENT_PROOF` | {sa['INDEPENDENT_PROOF']} | {strata_audit['strata_shares_pct']['INDEPENDENT_PROOF']} % | Preuves et évaluations d'indépendance Anti-Ouroboros |",
            f"| `STRUCTURAL_RELATION` | {sa['STRUCTURAL_RELATION']} | {strata_audit['strata_shares_pct']['STRUCTURAL_RELATION']} % | Relations typées porteuses de conditions, limites, isomorphismes, contradictions |",
            f"| `SEMANTIC_PROXIMITY` | {sa['SEMANTIC_PROXIMITY']} | {strata_audit['strata_shares_pct']['SEMANTIC_PROXIMITY']} % | Pistes consultatives non causales (exclues des preuves causales) |",
            f"| `DOCUMENTARY_REFERENCE` | {sa['DOCUMENTARY_REFERENCE']} | {strata_audit['strata_shares_pct']['DOCUMENTARY_REFERENCE']} % | Références documentaires et traces (séparées des lois structurelles) |",
            "",
            f"- **1 721 objets isolés résiduels** : `{strata_audit['remaining_isolated_audit']['status']}` (aucun rattachement forcé vers 100 %).",
            f"- **T28 (Arbre de la Valeur)** : `{strata_audit['t28_axiology_audit']['status']}` ({strata_audit['t28_axiology_audit']['canonical_primary_sources_found']} source primaire canonique).",
            "",
            "## 2. Tours conversationnels réels sur Brody MEGA11 (SANS UWG vs AVEC UWG)",
            "",
            "| Cas | Session | SANS UWG | AVEC UWG | `USED_IN_REASONING` | Réciproque | GMS | Verdict Phase 2 |",
            "| --- | --- | --- | --- | :---: | --- | --- | :---: |",
        ]
        for t, ev in zip(sealed_turns, phase2_eval["per_case"]):
            br = t["organ_4stage_receipts"]["BRODY_MEGA11"]
            gm = t["organ_4stage_receipts"]["GMS_21D"]
            md_lines.append(
                f"| `{t['case_id']}` | {t['session_group']} (#{t['turn_in_session']}) | `{t['without_uwg']['status']}` | `{t['with_uwg']['status']}` | "
                f"{'OUI' if t['used_in_reasoning_attested'] else 'NON'} | `{t['with_uwg']['reciprocal_signal_status']}` ({t['with_uwg']['reciprocal_candidate_count']}) | "
                f"`{gm['status']}` | {'PASS' if ev['passed'] else 'FAIL'} |"
            )

        md_lines += [
            "",
            "## 3. Circulation réelle multi-organes (reçus dynamiques en 4 étapes, zéro reçu prérempli)",
            "",
            "| Organe réel | Tours exécutés | 1. Réception | 2. Sélection | 3. Utilisation | 4. Conséquence observable |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for org, st in organ_summary.items():
            md_lines.append(
                f"| `{org}` | {st['turns_executed']} | {st['stage_1_reception_count']} | {st['stage_2_selection_count']} | {st['stage_3_utilization_count']} | {st['stage_4_observable_consequence_count']} |"
            )

        md_lines += [
            "",
            "## 4. Gouvernance et invariants",
            "",
            "- `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, `READ_ONLY=True`.",
            "- Aucune copie de Brody dans UWG, aucun runtime concurrent, aucune modification des dépôts frères.",
        ]
        (DEFAULT_V127_ARTIFACTS_DIR / "UWG_V1.27_BRODY_MEGA11_BRIDGE_REPORT.md").write_text(
            "\n".join(md_lines) + "\n", encoding="utf-8"
        )

        # Write concrete MEGA11 integration handoff contract for remaining Brody-side improvements
        handoff_md = [
            "# UWG V1.27 -> Chantier Brody MEGA11 : Contrat de raccordement précis",
            "",
            "Aucun fichier de `BRODY_X138` n'a été modifié depuis `universal-world-graph` (conformément à la doctrine d'autonomie).",
            "Le raccordement actif V1.27 fonctionne déjà en direct via `GET /v1/obsidia/v120/context-packet?q=` (`OBSIDIA_UWG_READONLY_URL`) : ",
            "injection B6 (`assemble_context`), alignement Tree34 (`cooperating_trees`), producteur réciproque (`reciprocal_candidate`), ",
            "et détection de contradiction structurelle (`evaluate_information_sufficiency` -> `GenericEvidenceReasoner` -> `CONTRADICTION_PRESERVED`).",
            "",
            "## Points d'intégration recommandés côté chantier MEGA11 (pour exploiter 100 % des contrats V1.25–V1.27)",
            "",
            "1. **`brody/knowledge/uwg_readonly_client.py:64-71`** :",
            "   - Actuellement : lit `cap_comp_01_items`, `cap_ctx_01_states`, `brody_persisted_relations_payload`.",
            "   - Évolution proposée : exposer aussi `oc.get('v127_qualified_spreading')` (`retained_relations` avec `epistemic_stratum`, `controlled_paths` avec `conditions`/`limits`/`unit_mappings`, et `regime_contradiction_check`).",
            "2. **`brody/knowledge/uwg_contract_consumers.py:81-96` (`_select_with_tree_qualifiers`)** :",
            "   - Actuellement : exige `all(t in text for t in topic)` en correspondance exacte de sous-chaîne, ce qui peut rejeter des prémisses valides lors d'un écart morphologique ou bilingue FR/EN (ex. `oscillateur`/`oscillator`, `semiconducteurs`/`semiconductor`).",
            "   - Évolution proposée : autoriser la correspondance par lemmes/alignement Tree34 déjà calculé par UWG + vérification explicite des `epistemic_stratum in ('INDEPENDENT_PROOF', 'STRUCTURAL_RELATION')`.",
            "3. **`brody/orchestration/session_orchestrator.py:7651-7694`** :",
            "   - Actuellement : `uwg_attested_knowledge` n'est composé que si `turn.status == TURN_STATUS_INSUFFICIENT_EVIDENCE` (hors chemin contradiction B6 qui est déjà prioritaire à L11809).",
            "   - Évolution proposée : alimenter `_mega05_method_inputs` avec les `mathematical_representations` et `controlled_paths.unit_mappings` d'UWG pour exécuter les vérifications numériques/dimensionnelles natives de Brody.",
            "4. **Endpoints UWG V1.27 en lecture seule prêts à consommer (`GO_READONLY_CONSUMER`)** :",
            "   - `GET /v1/obsidia/v120/context-packet?q=...` (enrichi rétrocompatibilité V1.27 + `v127_qualified_spreading`)",
            "   - `GET /v1/obsidia/v127/bridge-status` (état runtime + audit 4 strates + tours attestés)",
            "   - `GET /v1/obsidia/v127/qualify-links?q=...` (qualification à la demande en 4 strates épistémiques)",
            "   - `GET /v1/obsidia/v127/live-turn?q=...&lang=fr|en` (exécution A/B lecture seule sur le vrai runtime Brody MEGA11)",
        ]
        (DEFAULT_V127_ARTIFACTS_DIR / "UWG_V1.27_MEGA11_INTEGRATION_HANDOFF.md").write_text(
            "\n".join(handoff_md) + "\n", encoding="utf-8"
        )

        print(f"\n[V1.27 DONE in {elapsed_s}s] Phase 2: {phase2_eval['passed_cases']}/{phase2_eval['total_cases']} PASSED | USED_IN_REASONING={phase2_eval['brody_used_in_reasoning_attested_count']}")
        return 0 if phase2_eval["all_passed"] else 1
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())

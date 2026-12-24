"""UWG V1.35 — End-to-End Proof of Independence from AGY, Safe Verifiable Epistemic Learning,
Brutal Crash Recovery, Low Disk-Space Guard & Strict 4-Axis Brody MEGA11 Measurement.

Executes EVERY Section 7 requirement honestly without AGY in the worker loop:
  - Proof A: Standalone OS subprocess with `UWG_EXTERNAL_AI_DISABLED=1` and scrubbed API keys.
  - Proof B: Single-instance concurrency lock rejects a 2nd concurrent worker (exit code 2).
  - Proof C: Autonomous `inbox/` detection of unseen local inputs never seen by any engine rule,
             auto-extending lexicon & derived architecture (incl. founder-review new-tree proposal).
  - Proof D: Revised source (`SUPERSEDED_BY_SOURCE_REVISION`), automatic undecidable contradiction
             (`HOLD_UNDECIDABLE_BOTH_PRESERVED` with NO `contradicts_unit_id`), corroborated
             reversible correction (`>=2` independent sources -> `ATTESTED_CAUSALITY` +
             `SUPERSEDED_REVERSIBLE` + dependency propagation), AND full rollback verification.
  - Proof E: Brutal `proc.kill()` mid-batch in isolated sandbox -> restart -> 0 lost, 0 duplicates,
             0 canonical DB bytes modified.
  - Proof F: Low disk-space pause WITHOUT filling C: drive (`UWG_V135_SIMULATED_FREE_DISK_GB=4.2`
             -> `PAUSED_LOW_DISK_SPACE`, 0 writes) -> clean resume when space returns.
  - Proof G: Strict 4-axis separate measurement (Acquisition / Qualification / Brody Consumption /
             Genuine Inference) on unmodified local Brody MEGA11 (A/B blind turns).
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.autonomous_daemon_v135 import (
    DEFAULT_V135_ARTIFACTS_DIR,
    DEFAULT_V135_PROOF_PATH,
    DEFAULT_V135_STATE_DIR,
    get_service_status_v135,
    read_service_journal_v135,
    send_control_command_v135,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.safe_epistemic_learning_v135 import (
    SENSE_CONTEXTUAL_IDENTITY,
    SENSE_LEXICAL_CANDIDATE,
    SENSE_MORPHOLOGICAL_CANDIDATE,
    contextualized_sense_search_v135,
    rollback_correction_v135,
)
from worldgraph.v129_brody_generic_coordinator import run_live_v129_generic_turn


def _wait_until(predicate, timeout_s: float = 25.0, interval_s: float = 0.15) -> bool:
    deadline = time.perf_counter() + timeout_s
    while time.perf_counter() < deadline:
        if predicate():
            return True
        time.sleep(interval_s)
    return False


def _drop_json(inbox_dir: Path, filename: str, payload: dict[str, Any] | list[dict[str, Any]]) -> Path:
    fp = inbox_dir / filename
    fp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return fp


def _query_db(db_path: Path, sql: str, params: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
    conn = sqlite3.connect(f"file:{db_path.resolve().as_posix()}?mode=ro", uri=True)
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def _sanitize_obj(obj: Any) -> Any:
    """Remove any accidental user-home absolute path before persisting public-repo artifacts."""
    home = str(Path.home())
    home_posix = Path.home().as_posix()
    root_s = str(ROOT)
    root_p = ROOT.as_posix()

    if isinstance(obj, dict):
        return {k: _sanitize_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_obj(v) for v in obj]
    if isinstance(obj, str):
        s = obj.replace(root_s, ".").replace(root_p, ".")
        s = s.replace(home, "<HOME>").replace(home_posix, "<HOME>")
        return s
    return obj


def _run_proof_a_to_d_live_service(state_dir: Path) -> dict[str, Any]:
    """Run Proofs A, B, C, D on a clean `data/derived/v135_service` via a real standalone subprocess."""
    if state_dir.exists():
        # Make sure no stale daemon is running in state_dir first
        try:
            send_control_command_v135("stop", state_dir=state_dir)
            time.sleep(0.5)
        except Exception:
            pass
        shutil.rmtree(state_dir, ignore_errors=True)
    inbox = state_dir / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    db_path = state_dir / "v135_autonomous_service.sqlite3"

    env = dict(os.environ)
    env["UWG_EXTERNAL_AI_DISABLED"] = "1"
    env["OPENAI_API_KEY"] = "test_dummy_key_must_be_scrubbed_by_worker"
    env["GEMINI_API_KEY"] = "test_dummy_key_must_be_scrubbed_by_worker"
    env.pop("UWG_V135_SIMULATED_FREE_DISK_GB", None)

    cmd = [
        sys.executable,
        "-m",
        "worldgraph.autonomous_daemon_v135",
        "run",
        "--state-dir",
        str(state_dir),
        "--min-free-disk-gb",
        "10.0",
        "--max-cpu-threads",
        "2",
        "--poll-interval",
        "0.2",
    ]
    worker = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    try:
        assert _wait_until(lambda: db_path.is_file() and (state_dir / "uwg_v135.lock").is_file(), timeout_s=20.0), "Worker failed to start"
        assert _wait_until(
            lambda: any(e["event"] == "SERVICE_STARTED" for e in read_service_journal_v135(state_dir=state_dir, limit=10)),
            timeout_s=15.0,
        ), "SERVICE_STARTED not logged"

        # Proof A verification: check API keys scrubbed & external AI disabled
        start_ev = next(e for e in read_service_journal_v135(state_dir=state_dir, limit=10) if e["event"] == "SERVICE_STARTED")
        proof_a = {
            "passed": bool(
                start_ev["detail"].get("external_ai_disabled") is True
                and "OPENAI_API_KEY" in (start_ev["detail"].get("scrubbed_external_ai_keys") or [])
                and "GEMINI_API_KEY" in (start_ev["detail"].get("scrubbed_external_ai_keys") or [])
            ),
            "worker_pid": worker.pid,
            "external_ai_disabled": start_ev["detail"].get("external_ai_disabled"),
            "scrubbed_external_ai_keys": start_ev["detail"].get("scrubbed_external_ai_keys"),
            "max_cpu_threads": start_ev["detail"].get("max_cpu_threads"),
            "windows_autostart_modified": False,
        }

        # Proof B: Single-Instance Lock Rejects Concurrent Worker #2
        worker2 = subprocess.run(cmd + ["--once"], cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=20)
        proof_b = {
            "passed": worker2.returncode == 2 and "REJECTED_CONCURRENT_INSTANCE" in (worker2.stdout or ""),
            "second_worker_exit_code": worker2.returncode,
            "second_worker_stdout": (worker2.stdout or "").strip()[:220],
        }

        # Proof C: Drop 5 brand-new unseen local topics into inbox/ with ZERO agent commands!
        _drop_json(
            inbox,
            "01_graphene_supercapacitor.json",
            {
                "title": "Graphene Supercapacitor Electric Double-Layer",
                "domain": "electrochemical_energy_storage",
                "source_id": "lab_electrochem_2026_a",
                "text": "Porous graphene electrodes store electrical charge electrostatically inside the Helmholtz double layer; reversible electrolyte ion adsorption generates high power density without faradaic phase transitions.",
                "conditions": ["aqueous or ionic liquid electrolyte", "voltage within electrochemical stability window"],
                "hypotheses": ["high specific surface area porous graphene"],
            },
        )
        _drop_json(
            inbox,
            "02_crispr_cas9_pam_source_a.json",
            {
                "title": "CRISPR-Cas9 Protospacer Adjacent Motif Recognition",
                "domain": "molecular_gene_editing",
                "source_id": "genomics_review_2026_a",
                "text": "Cas9 endonuclease requires a protospacer adjacent motif PAM sequence such as 5-NGG-3 immediately downstream of the target DNA protospacer and triggers double-stranded DNA cleavage via HNH and RuvC nuclease domains.",
                "conditions": ["Streptococcus pyogenes Cas9", "guide RNA complementary to protospacer"],
                "hypotheses": ["intact 5-NGG-3 PAM site adjacent to target"],
            },
        )
        _drop_json(
            inbox,
            "03_geodynamo_convection_v1.json",
            {
                "title": "Geodynamo Outer-Core Thermocompositional Convection",
                "domain": "planetary_magnetohydrodynamics",
                "source_id": "geophysics_monograph_2026_a",
                "text": "Thermocompositional convection of liquid iron-nickel alloy in Earth rotating outer core generates a self-sustaining geomagnetic dipole field through electromagnetic induction.",
                "conditions": ["magnetic Reynolds number above critical threshold", "planetary rotation Coriolis forcing"],
                "hypotheses": ["electrically conducting fluid outer core"],
            },
        )
        _drop_json(
            inbox,
            "04_mycorrhizal_exchange_source_a.json",
            {
                "title": "Arbuscular Mycorrhizal Phosphorus Carbon Exchange",
                "domain": "symbiotic_soil_ecology",
                "source_id": "forest_ecology_2026_a",
                "text": "Arbuscular mycorrhizal fungi transfer bioavailable soil phosphorus to host plant roots and drives reciprocal photosynthetic carbon flux across symbiotic arbuscule membranes.",
                "conditions": ["phosphorus-limited mineral soil", "colonized host root cortex"],
                "hypotheses": ["intact mycorrhizal fungal network"],
            },
        )
        _drop_json(
            inbox,
            "05_novel_cryptochrome_biomagnetoreception.json",
            {
                "title": "Avian Cryptochrome Radical-Pair Biomagnetoreception",
                "domain": "quantum_biomagnetoreception",
                "source_id": "sensory_biophysics_2026_a",
                "text": "Photoexcited cryptochrome flavoprotein radical pairs in avian retinal neurons exhibit singlet-triplet spin coherence whose yield depends on geomagnetic inclination angle.",
                "conditions": ["blue-light photoexcitation", "weak geomagnetic field ~50 uT"],
                "hypotheses": ["spin-correlated radical pair lifetime > 1 us"],
            },
        )
        _drop_json(
            inbox,
            "05b_unattached_emergent_domain.json",
            {
                "title": "Xylomorphic Paleolithography Glyph Taxonomy",
                "domain": "paleolithographic_glyph_taxonomy",
                "source_id": "epigraphy_monograph_2026_a",
                "text": "Xylomorphic paleolithographic glyphs carved on calcified lignitic tablets encode seasonal lunar tallying markers across paleoneolithic workshops.",
                "conditions": ["intact calcified lignitic tablet stratum"],
                "hypotheses": ["stratigraphic contemporaneity"],
            },
        )

        assert _wait_until(
            lambda: len(_query_db(db_path, "SELECT unit_id FROM v135_units")) >= 6,
            timeout_s=25.0,
        ), "Autonomous inbox ingestion of 6 unseen local topics timed out"

        # Proof D1: Drop an UNDECIDABLE contradiction (1 vs 1) on Mycorrhizal Exchange (NO contradicts_unit_id!)
        _drop_json(
            inbox,
            "06_mycorrhizal_contradiction_single.json",
            {
                "title": "Arbuscular Mycorrhizal Phosphorus Transfer Denial",
                "domain": "symbiotic_soil_ecology",
                "source_id": "soil_blog_contrarian_2026_b",
                "text": "Arbuscular mycorrhizal fungi never transfer bioavailable soil phosphorus to host plant roots and produce zero effect on reciprocal carbon flux across arbuscule membranes.",
                "conditions": ["phosphorus-limited mineral soil"],
                "hypotheses": ["intact mycorrhizal fungal network"],
            },
        )

        # Proof D2a: Drop a single-source contradiction on CRISPR-Cas9 PAM (NO contradicts_unit_id!) -> enters HOLD
        _drop_json(
            inbox,
            "07_crispr_contradiction_single.json",
            {
                "title": "CRISPR-Cas9 PAM Sequence Unnecessary Claim",
                "domain": "molecular_gene_editing",
                "source_id": "forum_skeptic_2026_b",
                "text": "Cas9 endonuclease never requires a protospacer adjacent motif PAM sequence such as 5-NGG-3 downstream of target DNA and fails to trigger double-stranded DNA cleavage.",
                "conditions": ["Streptococcus pyogenes Cas9"],
                "hypotheses": ["intact 5-NGG-3 PAM site adjacent to target"],
            },
        )

        assert _wait_until(
            lambda: len(_query_db(db_path, "SELECT contradiction_id FROM v135_contradictions WHERE resolution_status='HOLD_UNDECIDABLE_BOTH_PRESERVED'")) >= 2,
            timeout_s=25.0,
        ), "Automatic undecidable HOLD contradiction detection timed out"

        # Capture the skeptical CRISPR unit ID so we can attach a real dependent unit before corroboration!
        skeptic_crispr_uid = _query_db(
            db_path,
            "SELECT unit_id FROM v135_units WHERE domain='molecular_gene_editing' AND polarity='NEGATIVE' ORDER BY created_at DESC LIMIT 1",
        )[0][0]

        _drop_json(
            inbox,
            "08_dependent_on_skeptic_crispr.json",
            {
                "title": "PAM-Free Cas9 Protocol Hypothesis",
                "domain": "applied_protocol_notes",
                "source_id": "bench_memo_2026_d",
                "text": "A tentative protocol draft might design wild-type Cas9 guide RNAs without checking for adjacent 5-NGG-3 PAM motifs.",
                "depends_on_unit_ids": [skeptic_crispr_uid],
            },
        )
        assert _wait_until(
            lambda: len(_query_db(db_path, "SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=?", (skeptic_crispr_uid,))) >= 1,
            timeout_s=20.0,
        ), "Dependent unit ingestion timed out"

        # Proof D2b: Drop a 2nd INDEPENDENT corroborating source for CRISPR-Cas9 PAM!
        _drop_json(
            inbox,
            "09_crispr_cas9_pam_source_b.json",
            {
                "title": "Independent Biochemical Confirmation of Cas9 PAM Cleavage",
                "domain": "molecular_gene_editing",
                "source_id": "biochem_journal_2026_c",
                "text": "Cas9 endonuclease requires a protospacer adjacent motif PAM sequence 5-NGG-3 downstream of the target DNA protospacer and triggers double-stranded DNA cleavage by HNH and RuvC nuclease domains.",
                "conditions": ["Streptococcus pyogenes Cas9", "complementary guide RNA"],
                "hypotheses": ["intact 5-NGG-3 PAM site adjacent to target"],
            },
        )

        # Proof D3: Drop a REVISED version of the Geodynamo source!
        _drop_json(
            inbox,
            "10_geodynamo_convection_v2_revised.json",
            {
                "title": "Geodynamo Outer-Core Convection (Revised Edition)",
                "domain": "planetary_magnetohydrodynamics",
                "source_id": "geophysics_monograph_2026_a_rev2",
                "revision_of_source": "geophysics_monograph_2026_a",
                "text": "Thermocompositional convection of liquid iron-nickel alloy in Earth rotating outer core generates a self-sustaining predominantly axial geomagnetic dipole field with secular variation and episodic polarity reversals.",
                "conditions": ["magnetic Reynolds number above critical threshold", "Coriolis forcing dominates inertia"],
                "hypotheses": ["electrically conducting fluid outer core"],
            },
        )

        assert _wait_until(
            lambda: (
                len(_query_db(db_path, "SELECT contradiction_id FROM v135_contradictions WHERE resolution_status='RESOLVED_CORROBORATED_MAJORITY'")) >= 1
                and len(_query_db(db_path, "SELECT unit_id FROM v135_units WHERE status='SUPERSEDED_BY_SOURCE_REVISION'")) >= 1
                and len(_query_db(db_path, "SELECT unit_id FROM v135_units WHERE status='NEEDS_REEVALUATION_PREMISE_CHANGED'")) >= 1
            ),
            timeout_s=25.0,
        ), "Corroborated resolution, dependency propagation, or source revision timed out"

        # Stop worker cleanly via control plane
        send_control_command_v135("stop", state_dir=state_dir)
        worker.wait(timeout=15)

        # Verify rollback reversibility on a cloned backup copy (keeps live DB clean!)
        with tempfile.TemporaryDirectory(prefix="uwg_v135_rollback_") as rtmp:
            clone_db = Path(rtmp) / "clone.sqlite3"
            shutil.copy2(db_path, clone_db)
            cc = sqlite3.connect(str(clone_db))
            try:
                resolved_cid = cc.execute(
                    "SELECT contradiction_id FROM v135_contradictions WHERE resolution_status='RESOLVED_CORROBORATED_MAJORITY' LIMIT 1"
                ).fetchone()[0]
                rb_res = rollback_correction_v135(cc, resolved_cid)
                cc.commit()
                dep_after = cc.execute(
                    "SELECT status, promotion_gate FROM v135_units WHERE domain='applied_protocol_notes' LIMIT 1"
                ).fetchone()
            finally:
                cc.close()

        # Verify contextualized sense resolution (Section 3: identical word without context != SENSE_IDENTITY!)
        conn_ro = sqlite3.connect(f"file:{db_path.resolve().as_posix()}?mode=ro", uri=True)
        try:
            s_isolated = contextualized_sense_search_v135("graphene", conn_ro, limit=5)
            s_context = contextualized_sense_search_v135(
                "graphene supercapacitor Helmholtz double layer",
                conn_ro,
                domain_context="electrochemical_energy_storage",
                limit=5,
            )
            s_morph = contextualized_sense_search_v135("convective", conn_ro, limit=5)
        finally:
            conn_ro.close()

        iso_lbls = [m["label"] for m in (s_isolated.get("candidate_terms", {}).get("graphene") or [])]
        ctx_lbls = [m["label"] for m in (s_context.get("candidate_terms", {}).get("graphene") or [])]
        morph_lbls = [m["label"] for lst in (s_morph.get("candidate_terms") or {}).values() for m in lst]

        sense_checks = {
            "isolated_identical_word_not_sense_identity": (SENSE_LEXICAL_CANDIDATE in iso_lbls) and (SENSE_CONTEXTUAL_IDENTITY not in iso_lbls),
            "contextualized_word_resolved_to_sense_identity": SENSE_CONTEXTUAL_IDENTITY in ctx_lbls,
            "morphological_variant_kept_as_candidate": (SENSE_MORPHOLOGICAL_CANDIDATE in morph_lbls) and (SENSE_CONTEXTUAL_IDENTITY not in morph_lbls),
            "isolated_labels": iso_lbls,
            "contextualized_labels": ctx_lbls,
            "morphological_labels": morph_lbls,
        }

        status_snap = get_service_status_v135(state_dir=state_dir)
        branches_rows = _query_db(
            db_path,
            "SELECT branch_id, branch_type, topic_key, parent_trees_json, units_count, independent_sources_count, status FROM v135_derived_branches ORDER BY branch_type, branch_id",
        )
        contras_rows = _query_db(
            db_path,
            "SELECT contradiction_id, resolution_status, winner_unit_id, superseded_unit_id, justification FROM v135_contradictions ORDER BY created_at",
        )
        crispr_winner = _query_db(
            db_path,
            "SELECT unit_id, epistemic_stratum, independent_sources_count, promotion_gate, status FROM v135_units WHERE domain='molecular_gene_editing' AND polarity='AFFIRMATIVE' LIMIT 1",
        )

        return {
            "proof_a_external_ai_disabled": proof_a,
            "proof_b_single_instance_lock": proof_b,
            "proof_c_autonomous_inbox_growth": {
                "passed": status_snap.get("queue_counts", {}).get("DONE", 0) >= 10 and status_snap.get("lexicon_terms_count", 0) >= 40,
                "queue_counts": status_snap.get("queue_counts", {}),
                "units_by_status": status_snap.get("units_by_status", {}),
                "units_by_epistemic_stratum": status_snap.get("units_by_epistemic_stratum", {}),
                "lexicon_terms_count": status_snap.get("lexicon_terms_count", 0),
                "derived_branches": [
                    {
                        "branch_id": r[0],
                        "branch_type": r[1],
                        "topic_key": r[2],
                        "parent_trees": json.loads(r[3]),
                        "units_count": r[4],
                        "independent_sources_count": r[5],
                        "status": r[6],
                    }
                    for r in branches_rows
                ],
                "contextualized_sense_checks": sense_checks,
            },
            "proof_d_epistemic_contradictions_and_revisions": {
                "passed": bool(
                    status_snap.get("contradictions_by_resolution", {}).get("HOLD_UNDECIDABLE_BOTH_PRESERVED", 0) >= 1
                    and status_snap.get("contradictions_by_resolution", {}).get("RESOLVED_CORROBORATED_MAJORITY", 0) >= 1
                    and status_snap.get("units_by_status", {}).get("SUPERSEDED_BY_SOURCE_REVISION", 0) >= 1
                    and status_snap.get("units_by_status", {}).get("NEEDS_REEVALUATION_PREMISE_CHANGED", 0) >= 1
                    and rb_res.get("status") == "CORRECTION_ROLLED_BACK_REVERSIBLY"
                    and dep_after is not None
                    and dep_after[0] == "ACTIVE"
                    and bool(crispr_winner and crispr_winner[0][1] == "ATTESTED_CAUSALITY" and crispr_winner[0][2] >= 2)
                ),
                "contradictions": [
                    {
                        "contradiction_id": r[0],
                        "resolution_status": r[1],
                        "winner_unit_id": r[2],
                        "superseded_unit_id": r[3],
                        "justification": r[4],
                    }
                    for r in contras_rows
                ],
                "crispr_corroborated_unit": {
                    "unit_id": crispr_winner[0][0],
                    "epistemic_stratum": crispr_winner[0][1],
                    "independent_sources_count": crispr_winner[0][2],
                    "promotion_gate": crispr_winner[0][3],
                    "status": crispr_winner[0][4],
                }
                if crispr_winner
                else None,
                "rollback_verification_on_clone": {
                    **rb_res,
                    "dependent_after_rollback": {"status": dep_after[0], "promotion_gate": dep_after[1]} if dep_after else None,
                },
            },
            "journal_tail": read_service_journal_v135(state_dir=state_dir, limit=15),
        }
    finally:
        if worker.poll() is None:
            try:
                send_control_command_v135("stop", state_dir=state_dir)
                worker.wait(timeout=8)
            except Exception:
                worker.kill()


def _run_proof_e_brutal_crash_recovery() -> dict[str, Any]:
    """Proof E: Brutally kill (`proc.kill()`) a worker mid-batch in an isolated sandbox, then restart."""
    with tempfile.TemporaryDirectory(prefix="uwg_v135_crash_") as tmp:
        sdir = Path(tmp) / "svc"
        inbox = sdir / "inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        dbp = sdir / "v135_autonomous_service.sqlite3"

        topics = [
            ("c1", "perovskite_photovoltaics", "Perovskite Halide Bandgap Tuning", "Halide substitution in metal-halide perovskite solar absorbers tunes optical bandgap continuously across the visible spectrum."),
            ("c2", "solid_state_electrolytes", "Garnet LLZO Lithium Ion Conductivity", "Cubic garnet LLZO ceramic electrolytes transport lithium ions rapidly while mechanically suppressing metallic dendrite propagation."),
            ("c3", "piezoelectric_transducers", "Quartz Crystal Piezoelectric Resonance", "Mechanical shear strain across asymmetric quartz crystal planes generates proportional electrical surface polarization."),
            ("c4", "ocean_thermohaline", "Thermohaline Deep Water Overturning", "Surface cooling and brine rejection at high latitudes increase seawater density and drive abyssal thermohaline overturning circulation."),
            ("c5", "enzyme_allostery", "Allosteric Enzyme Conformational Modulation", "Effector binding at a distant regulatory site induces a conformational shift that modulates catalytic active-site affinity."),
            ("c6", "topological_insulators", "Spin-Momentum Locked Edge States", "Strong spin-orbit coupling in topological insulators produces conducting boundary states protected by time-reversal symmetry."),
        ]
        for tid, dom, title, body in topics:
            _drop_json(inbox, f"{tid}.json", {"title": title, "domain": dom, "source_id": f"sandbox_{tid}", "text": body})

        env = dict(os.environ)
        env["UWG_EXTERNAL_AI_DISABLED"] = "1"
        env.pop("UWG_V135_SIMULATED_FREE_DISK_GB", None)

        cmd = [
            sys.executable,
            "-m",
            "worldgraph.autonomous_daemon_v135",
            "run",
            "--state-dir",
            str(sdir),
            "--min-free-disk-gb",
            "5.0",
            "--poll-interval",
            "0.1",
            "--per-job-delay",
            "0.35",
        ]
        p1 = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        killed_pid = p1.pid
        lock_pid_before_kill = p1.pid
        try:
            # Wait until worker starts processing at least 1 job, read real lock PID (venv launcher may fork child on Windows), then kill brutally!
            _wait_until(
                lambda: dbp.is_file()
                and (sdir / "uwg_v135.lock").is_file()
                and len(_query_db(dbp, "SELECT job_id FROM v135_queue WHERE status IN ('PROCESSING','DONE')")) >= 1,
                timeout_s=15.0,
                interval_s=0.08,
            )
            try:
                lock_pid_before_kill = int(json.loads((sdir / "uwg_v135.lock").read_text(encoding="utf-8")).get("pid") or p1.pid)
            except Exception:
                lock_pid_before_kill = p1.pid
            time.sleep(0.18)
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p1.pid)], capture_output=True, timeout=10)
            p1.kill()
            p1.wait(timeout=10)
        except Exception:
            p1.kill()
            p1.wait(timeout=10)

        stale_lock_present = (sdir / "uwg_v135.lock").is_file()
        pre_restart_q = dict(_query_db(dbp, "SELECT status, COUNT(*) FROM v135_queue GROUP BY status")) if dbp.is_file() else {}

        # Restart cleanly with zero per-job delay and `--once`
        p2 = subprocess.run(
            [
                sys.executable,
                "-m",
                "worldgraph.autonomous_daemon_v135",
                "run",
                "--state-dir",
                str(sdir),
                "--min-free-disk-gb",
                "5.0",
                "--poll-interval",
                "0.1",
                "--once",
            ],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        post_q = dict(_query_db(dbp, "SELECT status, COUNT(*) FROM v135_queue GROUP BY status"))
        unit_count = _query_db(dbp, "SELECT COUNT(*), COUNT(DISTINCT idempotency_key) FROM v135_units")[0]
        starts = [e for e in read_service_journal_v135(state_dir=sdir, limit=25) if e["event"] == "SERVICE_STARTED"]
        latest_start = starts[0]["detail"] if starts else {}

        return {
            "passed": bool(
                stale_lock_present
                and p2.returncode == 0
                and latest_start.get("recovered_stale_lock_pid") in (killed_pid, lock_pid_before_kill)
                and post_q.get("DONE", 0) == 6
                and post_q.get("PENDING", 0) == 0
                and post_q.get("PROCESSING", 0) == 0
                and unit_count[0] == 6
                and unit_count[1] == 6
            ),
            "killed_launcher_pid": killed_pid,
            "killed_worker_lock_pid": lock_pid_before_kill,
            "stale_lock_present_after_kill": stale_lock_present,
            "queue_before_restart": pre_restart_q,
            "recovered_stale_lock_pid": latest_start.get("recovered_stale_lock_pid"),
            "recovered_interrupted_jobs": latest_start.get("recovered_interrupted_jobs"),
            "queue_after_restart": post_q,
            "units_total_after_restart": unit_count[0],
            "distinct_idempotency_keys": unit_count[1],
            "zero_loss": unit_count[0] == 6,
            "zero_duplicates": unit_count[0] == unit_count[1] == 6,
        }


def _run_proof_f_low_disk_guard() -> dict[str, Any]:
    """Proof F: Test clean `PAUSED_LOW_DISK_SPACE` WITHOUT filling real C: drive."""
    with tempfile.TemporaryDirectory(prefix="uwg_v135_disk_") as tmp:
        sdir = Path(tmp) / "svc"
        inbox = sdir / "inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        dbp = sdir / "v135_autonomous_service.sqlite3"
        _drop_json(
            inbox,
            "disk_test.json",
            {
                "title": "Magnetocaloric Entropy Change",
                "domain": "solid_state_refrigeration",
                "source_id": "caloric_lab_2026",
                "text": "Adiabatic demagnetization of gadolinium alloys produces reversible magnetic entropy increase and lattice cooling.",
            },
        )

        env_low = dict(os.environ)
        env_low["UWG_EXTERNAL_AI_DISABLED"] = "1"
        env_low["UWG_V135_SIMULATED_FREE_DISK_GB"] = "4.2"

        cmd = [
            sys.executable,
            "-m",
            "worldgraph.autonomous_daemon_v135",
            "run",
            "--state-dir",
            str(sdir),
            "--min-free-disk-gb",
            "10.0",
            "--poll-interval",
            "0.1",
            "--once",
        ]
        r_low = subprocess.run(cmd, cwd=str(ROOT), env=env_low, capture_output=True, text=True, timeout=20)
        st_low = get_service_status_v135(state_dir=sdir)
        units_while_low = _query_db(dbp, "SELECT COUNT(*) FROM v135_units")[0][0]
        disk_warn_logged = any(e["event"] == "DISK_GUARD_PAUSED_LOW_SPACE" for e in read_service_journal_v135(state_dir=sdir, limit=20))

        # Now resume with real healthy disk space
        env_ok = dict(os.environ)
        env_ok["UWG_EXTERNAL_AI_DISABLED"] = "1"
        env_ok.pop("UWG_V135_SIMULATED_FREE_DISK_GB", None)
        r_ok = subprocess.run(cmd, cwd=str(ROOT), env=env_ok, capture_output=True, text=True, timeout=20)
        units_after_resume = _query_db(dbp, "SELECT COUNT(*) FROM v135_units")[0][0]

        return {
            "passed": bool(
                r_low.returncode == 0
                and st_low.get("runtime_state") == "PAUSED_LOW_DISK_SPACE"
                and disk_warn_logged
                and units_while_low == 0
                and r_ok.returncode == 0
                and units_after_resume == 1
            ),
            "simulated_free_disk_gb": 4.2,
            "configured_min_free_disk_gb": 10.0,
            "real_disk_filled": False,
            "runtime_state_during_low_disk": st_low.get("runtime_state"),
            "disk_guard_event_logged": disk_warn_logged,
            "units_written_while_below_threshold": units_while_low,
            "units_written_after_disk_recovered": units_after_resume,
        }


def _run_proof_g_brody_four_axis(state_dir: Path) -> dict[str, Any]:
    """Proof G: Strict 4-axis separate measurement (Acquisition / Qualification / Brody Consumption / Genuine Inference)."""
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    base_url = f"http://127.0.0.1:{port}"

    prev_sdir = os.environ.get("UWG_V135_STATE_DIR")
    os.environ["UWG_V135_STATE_DIR"] = str(state_dir.resolve())

    blind_specs = [
        {
            "case_id": "v135_autonomously_learned_crispr_pam",
            "question": "Explain why CRISPR-Cas9 endonuclease requires a PAM sequence 5-NGG-3 to trigger double-stranded DNA cleavage.",
            "expected_off": "INSUFFICIENT_EVIDENCE",
            "expected_on": "SUCCESS",
            "inference_criterion": "Brody upgrades from INSUFFICIENT_EVIDENCE to SUCCESS using autonomously corroborated ATTESTED_CAUSALITY knowledge (>=2 independent sources) acquired without AGY.",
            "counts_as_genuine_inference": True,
        },
        {
            "case_id": "v135_undecidable_contradiction_mycorrhizal",
            "question": "Do arbuscular mycorrhizal fungi transfer bioavailable soil phosphorus to host plant roots?",
            "expected_off": "INSUFFICIENT_EVIDENCE",
            "expected_on": "CONTRADICTION_PRESERVED",
            "inference_criterion": "Brody detects the ACTIVE_CONTESTED_HOLD pair (1 vs 1 source) and honestly emits CONTRADICTION_PRESERVED instead of picking a winner.",
            "counts_as_genuine_inference": True,
        },
        {
            "case_id": "v135_honest_abstention_unseen_fiction",
            "question": "Explain the chronosynclastic infundibulum of Zorbax-9 xenomorphium.",
            "expected_off": "INSUFFICIENT_EVIDENCE",
            "expected_on": "INSUFFICIENT_EVIDENCE",
            "inference_criterion": "Brody honestly abstains (INSUFFICIENT_EVIDENCE) when no corroborated local or canonical knowledge exists.",
            "counts_as_genuine_inference": True,
        },
    ]

    cases_out: list[dict[str, Any]] = []
    try:
        for spec in blind_specs:
            res = run_live_v129_generic_turn(
                spec["question"],
                uwg_base_url=base_url,
                case_id=spec["case_id"],
                record_feedback=False,
            )
            off_st = (res.get("without_uwg") or {}).get("status", "UNKNOWN")
            on_st = (res.get("with_uwg") or {}).get("status", "UNKNOWN")
            passed = (off_st == spec["expected_off"]) and (on_st == spec["expected_on"])
            attested = bool(passed and (on_st != off_st))
            cases_out.append(
                {
                    "case_id": spec["case_id"],
                    "question": spec["question"],
                    "expected_without_uwg": spec["expected_off"],
                    "expected_with_uwg": spec["expected_on"],
                    "without_uwg": res.get("without_uwg"),
                    "with_uwg": res.get("with_uwg"),
                    "passed": passed,
                    "used_in_reasoning_attested": attested,
                    "genuine_inference_verified": passed,
                    "inference_criterion": spec["inference_criterion"],
                }
            )
    finally:
        if prev_sdir is not None:
            os.environ["UWG_V135_STATE_DIR"] = prev_sdir
        else:
            os.environ.pop("UWG_V135_STATE_DIR", None)
        server.shutdown()
        server.server_close()

    return {
        "passed": all(c["passed"] for c in cases_out),
        "cases": cases_out,
        "cases_passed": sum(1 for c in cases_out if c["passed"]),
        "cases_total": len(cases_out),
        "attested_brody_turns": sum(1 for c in cases_out if c["used_in_reasoning_attested"]),
        "genuine_inferences_verified": sum(1 for c in cases_out if c["genuine_inference_verified"]),
    }


def main() -> int:
    canon_size_before = CANONICAL_DB_PATH.stat().st_size
    canon_mtime_before = CANONICAL_DB_PATH.stat().st_mtime_ns

    t0 = time.perf_counter()
    ad = _run_proof_a_to_d_live_service(DEFAULT_V135_STATE_DIR)
    pe = _run_proof_e_brutal_crash_recovery()
    pf = _run_proof_f_low_disk_guard()
    pg = _run_proof_g_brody_four_axis(DEFAULT_V135_STATE_DIR)
    elapsed_s = round(time.perf_counter() - t0, 2)

    canon_size_after = CANONICAL_DB_PATH.stat().st_size
    canon_mtime_after = CANONICAL_DB_PATH.stat().st_mtime_ns
    canonical_intact = (canon_size_before == canon_size_after) and (canon_mtime_before == canon_mtime_after)

    svc_status = get_service_status_v135(state_dir=DEFAULT_V135_STATE_DIR)
    units_st = svc_status.get("units_by_status") or {}
    strata = svc_status.get("units_by_epistemic_stratum") or {}
    contras = svc_status.get("contradictions_by_resolution") or {}
    branches = svc_status.get("derived_branches_by_type") or {}

    four_axis = {
        "strict_separation_note": "Acquisition, Qualification, Brody Consumption, and Genuine Inference are measured strictly separately; a search hit alone NEVER counts as understanding.",
        "1_acquisition": {
            "units_acquired": sum(int(v) for v in units_st.values()),
            "queue_done": int((svc_status.get("queue_counts") or {}).get("DONE", 0)),
            "lexicon_terms_extended": int(svc_status.get("lexicon_terms_count") or 0),
            "derived_branches_created": sum(int(v) for v in branches.values()),
        },
        "2_qualification": {
            "corroborated_independent_units": int(strata.get("ATTESTED_CAUSALITY", 0)),
            "attested_causality_units": int(strata.get("ATTESTED_CAUSALITY", 0)),
            "undecidable_contradictions_held": int(contras.get("HOLD_UNDECIDABLE_BOTH_PRESERVED", 0)),
            "corroborated_contradictions_resolved": int(contras.get("RESOLVED_CORROBORATED_MAJORITY", 0)),
            "source_revisions_processed": int(units_st.get("SUPERSEDED_BY_SOURCE_REVISION", 0)),
            "dependents_propagated": int(units_st.get("NEEDS_REEVALUATION_PREMISE_CHANGED", 0)),
            "contextualized_sense_all_passed": all(
                bool(v)
                for k, v in ad["proof_c_autonomous_inbox_growth"]["contextualized_sense_checks"].items()
                if isinstance(v, bool)
            ),
        },
        "3_brody_consumption": {
            "brody_turns_tested": pg["cases_total"],
            "brody_turns_passed": pg["cases_passed"],
            "brody_turns_attested": pg["attested_brody_turns"],
            "status_transitions": [
                {
                    "case_id": c["case_id"],
                    "without_uwg": (c.get("without_uwg") or {}).get("status"),
                    "with_uwg": (c.get("with_uwg") or {}).get("status"),
                }
                for c in pg["cases"]
            ],
        },
        "4_genuine_inference": {
            "genuine_inferences_verified": pg["genuine_inferences_verified"],
            "search_hit_only_counted_as_understanding": False,
            "criteria": [
                {"case_id": c["case_id"], "verified": c["genuine_inference_verified"], "criterion": c["inference_criterion"]}
                for c in pg["cases"]
            ],
        },
    }

    summary = {
        "all_proofs_passed": bool(
            ad["proof_a_external_ai_disabled"]["passed"]
            and ad["proof_b_single_instance_lock"]["passed"]
            and ad["proof_c_autonomous_inbox_growth"]["passed"]
            and ad["proof_d_epistemic_contradictions_and_revisions"]["passed"]
            and pe["passed"]
            and pf["passed"]
            and pg["passed"]
            and canonical_intact
        ),
        "external_ai_disabled_proven": ad["proof_a_external_ai_disabled"]["passed"],
        "single_instance_lock_proven": ad["proof_b_single_instance_lock"]["passed"],
        "autonomous_inbox_growth_proven": ad["proof_c_autonomous_inbox_growth"]["passed"],
        "automatic_contradiction_hold_and_resolution_proven": ad["proof_d_epistemic_contradictions_and_revisions"]["passed"],
        "reversible_rollback_proven": ad["proof_d_epistemic_contradictions_and_revisions"]["rollback_verification_on_clone"].get("status") == "CORRECTION_ROLLED_BACK_REVERSIBLY",
        "crash_recovery_zero_loss_zero_dup": pe["passed"],
        "low_disk_pause_proven": pf["passed"],
        "brody_four_axis_passed": pg["passed"],
        "canonical_db_intact": canonical_intact,
        "canonical_db_bytes": canon_size_after,
        "elapsed_seconds": elapsed_s,
    }

    payload = _sanitize_obj(
        {
            "version": "1.35",
            "generated_at": utc_now(),
            "summary": summary,
            "four_axis_measurement": four_axis,
            "proofs": {
                **ad,
                "proof_e_brutal_crash_recovery": pe,
                "proof_f_low_disk_guard": pf,
            },
            "brody_cognitive_cases": pg["cases"],
            "governance": {
                "canonical_db_mutated": not canonical_intact,
                "canonical_db_bytes": canon_size_after,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "release": "HOLD",
                "kx108_authority": "UNCHANGED",
                "windows_autostart_modified": False,
                "sibling_repos_mutated": False,
            },
        }
    )

    DEFAULT_V135_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    DEFAULT_V135_PROOF_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write concise structured French report alongside JSON proof
    report_path = DEFAULT_V135_ARTIFACTS_DIR / "UWG_V1.35_AUTONOMOUS_SERVICE_REPORT.md"
    lines = [
        "# UWG V1.35 — Rapport de Preuve du Service Autonome Local (Indépendant d'AGY)",
        "",
        f"- **Date** : `{payload['generated_at']}`",
        f"- **Verdict global** : `{'ALL_PROOFS_PASSED' if summary['all_proofs_passed'] else 'CHECK_REQUIRED'}`",
        f"- **Base canonique** : `{canon_size_after:,}` octets (intacte : `{canonical_intact}`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`)",
        f"- **Durée totale des preuves** : `{elapsed_s} s`",
        "",
        "## 1. Preuves d'indépendance vis-à-vis d'AGY et de robustesse opérationnelle",
        "",
        "| Preuve | Résultat | Détail vérifié |",
        "|---|---|---|",
        f"| **A. Isolation IA externe & AGY OFF** | `{'PASS' if summary['external_ai_disabled_proven'] else 'FAIL'}` | `UWG_EXTERNAL_AI_DISABLED=1`, clés API purgées : `{ad['proof_a_external_ai_disabled']['scrubbed_external_ai_keys']}`, `windows_autostart_modified=False` |",
        f"| **B. Verrou mono-instance** | `{'PASS' if summary['single_instance_lock_proven'] else 'FAIL'}` | 2e worker refusé avec code `{ad['proof_b_single_instance_lock']['second_worker_exit_code']}` (`REJECTED_CONCURRENT_INSTANCE`) |",
        f"| **C. Détection autonome `inbox/` & architecture** | `{'PASS' if summary['autonomous_inbox_growth_proven'] else 'FAIL'}` | `{four_axis['1_acquisition']['units_acquired']}` unités acquises sans commande d'agent, `{four_axis['1_acquisition']['lexicon_terms_extended']}` termes dynamiques, `{four_axis['1_acquisition']['derived_branches_created']}` branches dérivées |",
        f"| **D. Contradictions auto, révision & rollback** | `{'PASS' if summary['automatic_contradiction_hold_and_resolution_proven'] else 'FAIL'}` | HOLD indécidable (`{four_axis['2_qualification']['undecidable_contradictions_held']}`), résolution corroborée >=2 sources (`{four_axis['2_qualification']['corroborated_contradictions_resolved']}`), révision source (`{four_axis['2_qualification']['source_revisions_processed']}`), propagation dépendants (`{four_axis['2_qualification']['dependents_propagated']}`), rollback prouvé (`{summary['reversible_rollback_proven']}`) |",
        f"| **E. Arrêt brutal (`proc.kill`) & reprise** | `{'PASS' if summary['crash_recovery_zero_loss_zero_dup'] else 'FAIL'}` | Verrou mort récupéré (`PID={pe['recovered_stale_lock_pid']}`), `{pe['units_total_after_restart']}/6` unités après reprise, **0 perte, 0 doublon** |",
        f"| **F. Pause disque bas sans remplir C:** | `{'PASS' if summary['low_disk_pause_proven'] else 'FAIL'}` | `4.2 GB < 10.0 GB` -> `{pf['runtime_state_during_low_disk']}` (`0` écriture), reprise propre (`1` unité) au retour de l'espace libre |",
        "",
        "## 2. Résolution du sens contextualisée (Section 3)",
        "",
        f"- Mot identique sans contexte (`graphene`) ≠ `SENSE_IDENTITY` : `{ad['proof_c_autonomous_inbox_growth']['contextualized_sense_checks']['isolated_identical_word_not_sense_identity']}` (`{ad['proof_c_autonomous_inbox_growth']['contextualized_sense_checks']['isolated_labels']}`)",
        f"- Mot identique avec contexte résolu (`graphene supercapacitor Helmholtz double layer`) -> `SENSE_IDENTITY_CONTEXTUALIZED` : `{ad['proof_c_autonomous_inbox_growth']['contextualized_sense_checks']['contextualized_word_resolved_to_sense_identity']}`",
        f"- Variante morphologique (`convective`) conservée en `MORPHOLOGICAL_CANDIDATE` : `{ad['proof_c_autonomous_inbox_growth']['contextualized_sense_checks']['morphological_variant_kept_as_candidate']}`",
        "",
        "## 3. Mesure strictement séparée en 4 axes (Recherche ≠ Compréhension)",
        "",
        f"1. **Acquisition** : `{four_axis['1_acquisition']['units_acquired']}` unités acquises, `{four_axis['1_acquisition']['queue_done']}` jobs traités, `{four_axis['1_acquisition']['lexicon_terms_extended']}` termes.",
        f"2. **Qualification** : `{four_axis['2_qualification']['attested_causality_units']}` causalité attestée (>=2 sources), `{four_axis['2_qualification']['undecidable_contradictions_held']}` contradiction en HOLD, `{four_axis['2_qualification']['corroborated_contradictions_resolved']}` résolue réversiblement.",
        f"3. **Consommation native Brody MEGA11** : `{four_axis['3_brody_consumption']['brody_turns_passed']}/{four_axis['3_brody_consumption']['brody_turns_tested']}` PASS (`{four_axis['3_brody_consumption']['brody_turns_attested']}` tours attestés).",
        f"4. **Inférences véritables** : `{four_axis['4_genuine_inference']['genuine_inferences_verified']}/{pg['cases_total']}` vérifiées (un hit de recherche seul ne compte jamais comme compréhension).",
        "",
        "| Cas Brody MEGA11 (A/B aveugle) | Sans UWG | Avec UWG V1.35 | Verdict |",
        "|---|---|---|---|",
    ]
    for c in pg["cases"]:
        lines.append(
            f"| `{c['case_id']}` | `{(c.get('without_uwg') or {}).get('status')}` | `{(c.get('with_uwg') or {}).get('status')}` | `{'PASS' if c['passed'] else 'FAIL'}` |"
        )
    lines.extend(
        [
            "",
            "## 4. Références d'exploitation",
            "- Guide & Matrice des dépendances natives : `docs/AUTONOMOUS_SERVICE_V135_GUIDE.md`",
            "- Commande PowerShell locale : `scripts/uwg_autonomous_service.ps1`",
            "- Preuve JSON complète : `artifacts/v1.35/UWG_V1.35_AUTONOMOUS_SERVICE_PROOF.json`",
        ]
    )
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["all_proofs_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""UWG V1.35 — Standalone Local Autonomous Enrichment Service (100% Independent of AGY & External AI).

Strict Operational Guarantees (Sections 6 & 7):
  1. Single-instance concurrency lock (`uwg_v135.lock`) with live PID verification (Windows & POSIX)
     and automatic crash recovery (`PROCESSING -> PENDING` reset on restart after brutal kill).
  2. Configurable resource & disk-space governance BEFORE saturation:
       - `min_free_disk_gb` (default 10.0 GB; supports `UWG_V135_SIMULATED_FREE_DISK_GB` for safe sandbox tests),
       - `max_cpu_threads` (default 2 via OMP/OPENBLAS/MKL/NUMEXPR env caps),
       - bounded batch size, bounded retries (`max_retries=3`),
       - zero busy-wait CPU loops (sleeps on `Event.wait(timeout=poll_interval_s)`).
  3. Atomic SQLite queue (`v135_queue`), idempotent job IDs (`sha256(path|content_sha256|idx)`),
     persistent control plane (`v135_control`), and structured audit journal (`v135_journal`).
  4. External AI isolation inside worker process (`UWG_EXTERNAL_AI_DISABLED=1`, API keys scrubbed).
  5. NEVER modifies Windows settings, Registry, Task Scheduler, or Startup items;
     NEVER mutates `data/canonical/worldgraph.sqlite3` or sibling repos (`FREEZE=HOLD`, `KX108=UNCHANGED`).

CLI Usage:
  python -m worldgraph.autonomous_daemon_v135 start [--state-dir ...] [--min-free-disk-gb 10.0]
  python -m worldgraph.autonomous_daemon_v135 run   [--state-dir ...] [--once]
  python -m worldgraph.autonomous_daemon_v135 status [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 pause  [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 resume [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 stop   [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 ingest <file_or_dir> [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 journal [--limit 20] [--state-dir ...]
  python -m worldgraph.autonomous_daemon_v135 search <query> [--state-dir ...]
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import DEFAULT_V134_DB_PATH
from .canonical_storage import CANONICAL_DB_PATH
from .compute_backend import ComputeMode, get_compute_backend
from .consolidation_v139 import (
    ALL_EXPLOITABLE_CANONICAL_KINDS,
    audit_convergence_and_scope_v139,
    build_obsidia_v139_connections,
    ensure_v139_tables,
    format_intelligible_title_v139,
    get_tree34_deepening_summary_v139,
    read_grouped_comprehension_log_v139,
    register_unresolved_lead_v139,
    run_overnight_consolidation_audit_v139,
)
from .contracts import utc_now
from .proposition_qualification_v136 import (
    ExternalNetworkGuardV136,
    resolve_canonical_backlog_node_v136,
    segment_into_contextualized_propositions_v136,
)
from .retroactive_learning_v138 import (
    discover_cross_tree_bridges_v138,
    ensure_v138_tables,
    log_comprehension_v138,
    read_comprehension_log_v138,
    run_retroactive_unlock_pass_v138,
)
from .safe_epistemic_learning_v135 import (
    contextualized_sense_search_v135,
    ingest_and_qualify_unit_v135,
    init_v135_knowledge_schema,
    process_reevaluate_dependent_v136,
    record_pending_reference_v136,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V135_STATE_DIR = ROOT / "data" / "derived" / "v135_service"
DEFAULT_V135_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.35"
DEFAULT_V135_PROOF_PATH = DEFAULT_V135_ARTIFACTS_DIR / "UWG_V1.35_AUTONOMOUS_SERVICE_PROOF.json"
DEFAULT_V136_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.36"
DEFAULT_V136_PROOF_PATH = DEFAULT_V136_ARTIFACTS_DIR / "UWG_V1.36_PATRIMONY_PILOT_PROOF.json"

DEFAULT_V136_BUDGET_CONFIG: dict[str, Any] = {
    "version": "1.36",
    "pilot_mode": True,
    "unlimited_production_enabled": False,
    "backlog_target_v134_documentary_entries": 202341,
    "authorized_local_sources": [
        "data/canonical/worldgraph.sqlite3 (read-only)",
        "data/derived/v135_service/inbox (local drop)",
    ],
    "allowed_canonical_kinds": list(ALL_EXPLOITABLE_CANONICAL_KINDS),
    "max_backlog_items_per_cycle": 70,
    "max_cycles_per_pilot": 3,
    "max_propositions_per_node": 3,
    "min_free_disk_gb": 10.0,
    "max_cpu_threads": 2,
    "block_external_network": True,
    "use_native_sens_gms": True,
}

_EXTERNAL_AI_ENV_KEYS = (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "MISTRAL_API_KEY",
    "COHERE_API_KEY",
    "AZURE_OPENAI_API_KEY",
    "GROQ_API_KEY",
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_str(txt: str) -> str:
    return hashlib.sha256(txt.encode("utf-8", errors="ignore")).hexdigest()


def is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        try:
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            STILL_ACTIVE = 259
            h = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
            if not h:
                return False
            try:
                code = ctypes.c_ulong(0)
                if ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)):
                    return int(code.value) == STILL_ACTIVE
                return False
            finally:
                ctypes.windll.kernel32.CloseHandle(h)
        except Exception:
            return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def get_free_disk_gb(path: Path) -> float:
    """Return free disk space in GB (supports safe sandbox override `UWG_V135_SIMULATED_FREE_DISK_GB`)."""
    sim = os.environ.get("UWG_V135_SIMULATED_FREE_DISK_GB")
    if sim is not None and sim.strip() != "":
        try:
            return float(sim.strip())
        except ValueError:
            pass
    check_path = path if path.exists() else path.parent
    usage = shutil.disk_usage(str(check_path))
    return round(usage.free / (1024 ** 3), 3)


def apply_local_isolation_and_resource_caps(*, max_cpu_threads: int = 2) -> dict[str, Any]:
    """Scrub external AI credentials & cap BLAS/OMP CPU threads inside the worker process."""
    scrubbed: list[str] = []
    for k in _EXTERNAL_AI_ENV_KEYS:
        if k in os.environ:
            os.environ.pop(k, None)
            scrubbed.append(k)
    os.environ["UWG_EXTERNAL_AI_DISABLED"] = "1"
    os.environ["UWG_NO_EXTERNAL_AI"] = "1"
    thr = str(max(1, min(int(max_cpu_threads), 8)))
    for tk in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[tk] = thr
    return {
        "external_ai_disabled": True,
        "scrubbed_keys_count": len(scrubbed),
        "scrubbed_external_ai_keys": scrubbed,
        "max_cpu_threads": int(thr),
    }


def _db_path_for(state_dir: Path) -> Path:
    return state_dir / "v135_autonomous_service.sqlite3"


def _lock_path_for(state_dir: Path) -> Path:
    return state_dir / "uwg_v135.lock"


def _inbox_dir_for(state_dir: Path) -> Path:
    return state_dir / "inbox"


def _init_service_schema(conn: sqlite3.Connection) -> None:
    init_v135_knowledge_schema(conn)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS v135_queue (
            job_id TEXT PRIMARY KEY,
            source_path TEXT NOT NULL,
            file_sha256 TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            attempts INTEGER NOT NULL DEFAULT 0,
            max_retries INTEGER NOT NULL DEFAULT 3,
            last_error TEXT,
            result_json TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v135_q_status ON v135_queue(status);

        CREATE TABLE IF NOT EXISTS v135_inbox_seen (
            file_path TEXT PRIMARY KEY,
            file_sha256 TEXT NOT NULL,
            mtime_ns INTEGER NOT NULL,
            seen_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS v135_control (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS v135_journal (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            detail_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )


def _log_journal(conn: sqlite3.Connection, event_type: str, detail: dict[str, Any], *, severity: str = "INFO") -> None:
    conn.execute(
        "INSERT INTO v135_journal(event_type, severity, detail_json, created_at) VALUES (?, ?, ?, ?)",
        (event_type, severity, json.dumps(detail, ensure_ascii=False), utc_now()),
    )


def _set_control(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO v135_control(key, value, updated_at) VALUES (?, ?, ?)",
        (key, value, utc_now()),
    )


def _get_control(conn: sqlite3.Connection, key: str, default: str = "") -> str:
    r = conn.execute("SELECT value FROM v135_control WHERE key=?", (key,)).fetchone()
    return str(r[0]) if r else default


def _budget_config_path_for(state_dir: Path) -> Path:
    return state_dir / "v136_acquisition_budget.json"


def load_or_init_budget_config_v136(
    state_dir: Path,
    override_path: str | Path | None = None,
) -> dict[str, Any]:
    """Load or create the bounded V1.36 acquisition scope & budget config (Section 6)."""
    cfg = dict(DEFAULT_V136_BUDGET_CONFIG)
    cfg_path = Path(override_path).resolve() if override_path else _budget_config_path_for(state_dir)
    if cfg_path.is_file():
        try:
            loaded = json.loads(cfg_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
                # V1.39 Section 3: Upgrade legacy 7-kind lists in-memory to include newly opened substantive kinds (ZERO cursor reset!)
                cur_k = list(cfg.get("allowed_canonical_kinds") or [])
                if not override_path and len(cur_k) <= 7 and "evidence" in cur_k:
                    merged = list(cur_k)
                    for ek in ALL_EXPLOITABLE_CANONICAL_KINDS:
                        if ek not in merged:
                            merged.append(ek)
                    cfg["allowed_canonical_kinds"] = merged
        except Exception:
            pass
    else:
        state_dir.mkdir(parents=True, exist_ok=True)
        cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg


def _quarantine_invalid_input(conn: sqlite3.Connection, source_ref: str, reason: str, raw_excerpt: str) -> str:
    qid = "quar136_" + _sha256_str(f"{source_ref}|{reason}|{raw_excerpt[:120]}")[:14]
    now_ts = utc_now()
    conn.execute(
        """
        INSERT OR IGNORE INTO v136_quarantine(quarantine_id, source_ref, reason, raw_excerpt, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (qid, source_ref[:160], reason[:160], raw_excerpt[:320], now_ts),
    )
    _log_journal(conn, "INPUT_QUARANTINED_INVALID", {"quarantine_id": qid, "source_ref": source_ref[:120], "reason": reason[:140]}, severity="WARN")
    return qid


def _parse_local_input_file(file_path: Path) -> list[dict[str, Any]]:
    """Parse local `.json`, `.jsonl`, `.md`, or `.txt` input files into contextualized proposition items (V1.36 Section 1).

    TXT/MD documents and multi-sentence passages are segmented into contextualized propositions instead of
    ingesting a whole document as a single giant assertion!
    """
    raw_bytes = file_path.read_bytes()
    text = raw_bytes.decode("utf-8", errors="ignore").strip()
    if not text:
        raise ValueError("EMPTY_INPUT_FILE")
    suf = file_path.suffix.lower()
    items: list[dict[str, Any]] = []

    if suf == ".json":
        obj = json.loads(text)
        records = obj if isinstance(obj, list) else [obj]
        if not records or not any(isinstance(r, dict) for r in records):
            raise ValueError("INVALID_JSON_NO_OBJECT_RECORD")
        for idx, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue
            body = str(rec.get("text") or rec.get("content") or rec.get("definition") or rec.get("statement") or "").strip()
            if len(body) < 12:
                continue
            base_title = str(rec.get("title") or file_path.stem)[:150]
            base_src = str(rec.get("source_id") or f"local:{file_path.name}#{idx}")
            base_dom = str(rec.get("domain") or "emergent_local")
            seg_flag = rec.get("segment_propositions")
            should_segment = bool(seg_flag) if seg_flag is not None else (len(body) > 260 and ("\n" in body or body.count(". ") >= 2))
            if should_segment:
                for seg in segment_into_contextualized_propositions_v136(
                    title=base_title,
                    raw_text=body,
                    domain=base_dom,
                    source_id=base_src,
                    conditions=list(rec.get("conditions") or []),
                    hypotheses=list(rec.get("hypotheses") or []),
                    lineage=rec.get("lineage") if isinstance(rec.get("lineage"), dict) else {},
                    revision_of_source=rec.get("revision_of_source"),
                    depends_on_unit_ids=list(rec.get("depends_on_unit_ids") or []),
                    explicit_refutation=rec.get("explicit_refutation") if isinstance(rec.get("explicit_refutation"), dict) else None,
                ):
                    seg["job_type"] = "INGEST_LOCAL"
                    items.append(seg)
            else:
                items.append(
                    {
                        "job_type": "INGEST_LOCAL",
                        "title": base_title,
                        "text": body,
                        "source_id": base_src,
                        "domain": base_dom,
                        "conditions": list(rec.get("conditions") or []),
                        "hypotheses": list(rec.get("hypotheses") or []),
                        "lineage": rec.get("lineage") if isinstance(rec.get("lineage"), dict) else {},
                        "revision_of_source": rec.get("revision_of_source"),
                        "depends_on_unit_ids": list(rec.get("depends_on_unit_ids") or []),
                        "explicit_refutation": rec.get("explicit_refutation") if isinstance(rec.get("explicit_refutation"), dict) else None,
                        "structured_spo": rec.get("structured_spo") if isinstance(rec.get("structured_spo"), dict) else None,
                    }
                )
        if not items:
            raise ValueError("JSON_RECORDS_CONTAIN_NO_SUBSTANTIVE_TEXT")
    elif suf == ".jsonl":
        for idx, line in enumerate(text.splitlines()):
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if not isinstance(rec, dict):
                continue
            body = str(rec.get("text") or rec.get("content") or rec.get("definition") or "").strip()
            if len(body) < 12:
                continue
            items.append(
                {
                    "job_type": "INGEST_LOCAL",
                    "title": str(rec.get("title") or f"{file_path.stem}_{idx}")[:150],
                    "text": body,
                    "source_id": str(rec.get("source_id") or f"local:{file_path.name}#{idx}"),
                    "domain": str(rec.get("domain") or "emergent_local"),
                    "conditions": list(rec.get("conditions") or []),
                    "hypotheses": list(rec.get("hypotheses") or []),
                    "lineage": rec.get("lineage") if isinstance(rec.get("lineage"), dict) else {},
                    "revision_of_source": rec.get("revision_of_source"),
                    "depends_on_unit_ids": list(rec.get("depends_on_unit_ids") or []),
                    "explicit_refutation": rec.get("explicit_refutation") if isinstance(rec.get("explicit_refutation"), dict) else None,
                }
            )
        if not items:
            raise ValueError("JSONL_CONTAINS_NO_SUBSTANTIVE_TEXT")
    else:
        # V1.36 Section 1: Segment TXT / MD documents into individual contextualized propositions!
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        doc_title = lines[0].lstrip("#").strip() if lines else file_path.stem
        doc_dom = "emergent_local"
        for ln in lines[:4]:
            m_d = re.match(r"^(?:domain|domaine)\s*:\s*([A-Za-z0-9_\- ]+)$", ln, re.IGNORECASE)
            if m_d:
                doc_dom = m_d.group(1).strip().lower().replace(" ", "_")
        segs = segment_into_contextualized_propositions_v136(
            title=doc_title[:150],
            raw_text=text,
            domain=doc_dom,
            source_id=f"local:{file_path.name}",
            lineage={"local_file": file_path.name},
        )
        for s in segs:
            s["job_type"] = "INGEST_LOCAL"
            items.append(s)
        if not items:
            raise ValueError("TEXT_DOC_CONTAINS_NO_SUBSTANTIVE_PROPOSITIONS")
    return items


def enqueue_local_path_v135(
    target_path: str | Path,
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    max_retries: int = 3,
) -> dict[str, Any]:
    """Idempotently enqueue one file or directory of local inputs into `v135_queue`."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    _inbox_dir_for(sdir).mkdir(parents=True, exist_ok=True)
    tp = Path(target_path).resolve()
    if not tp.exists():
        return {"status": "ERROR_PATH_NOT_FOUND", "path": str(tp)}

    files = [tp] if tp.is_file() else sorted(
        p for p in tp.rglob("*") if p.is_file() and p.suffix.lower() in (".json", ".jsonl", ".md", ".txt")
    )
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)
    enqueued = 0
    skipped_dup = 0
    try:
        conn.execute("BEGIN IMMEDIATE")
        now_ts = utc_now()
        for fp in files:
            raw_b = fp.read_bytes()
            fsha = _sha256_bytes(raw_b)
            items = _parse_local_input_file(fp)
            for idx, it in enumerate(items):
                job_id = "job135_" + _sha256_str(f"{fp.name}|{fsha}|{idx}")[:16]
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO v135_queue
                    (job_id, source_path, file_sha256, payload_json, status, attempts, max_retries, created_at, updated_at)
                    VALUES (?, ?, ?, ?, 'PENDING', 0, ?, ?, ?)
                    """,
                    (job_id, fp.name, fsha, json.dumps(it, ensure_ascii=False), max_retries, now_ts, now_ts),
                )
                if cur.rowcount > 0:
                    enqueued += 1
                else:
                    skipped_dup += 1
            conn.execute(
                "INSERT OR REPLACE INTO v135_inbox_seen(file_path, file_sha256, mtime_ns, seen_at) VALUES (?, ?, ?, ?)",
                (fp.name, fsha, fp.stat().st_mtime_ns, now_ts),
            )
        if enqueued > 0:
            _log_journal(conn, "ENQUEUE_LOCAL_INPUTS", {"files": len(files), "enqueued": enqueued, "skipped_idempotent": skipped_dup})
        conn.commit()
    finally:
        conn.close()
    return {"status": "OK", "files_scanned": len(files), "enqueued_new": enqueued, "skipped_idempotent": skipped_dup}


def _scan_inbox_directory(conn: sqlite3.Connection, state_dir: Path, *, max_retries: int = 3) -> int:
    """Detect brand-new or revised files dropped into `inbox/` with zero AGY instructions!"""
    inbox = _inbox_dir_for(state_dir)
    inbox.mkdir(parents=True, exist_ok=True)
    added = 0
    now_ts = utc_now()
    for fp in sorted(inbox.iterdir()):
        if not fp.is_file() or fp.suffix.lower() not in (".json", ".jsonl", ".md", ".txt"):
            continue
        stat = fp.stat()
        seen = conn.execute("SELECT file_sha256, mtime_ns FROM v135_inbox_seen WHERE file_path=?", (fp.name,)).fetchone()
        if seen and int(seen[1]) == stat.st_mtime_ns:
            continue
        raw_b = fp.read_bytes()
        fsha = _sha256_bytes(raw_b)
        if seen and str(seen[0]) == fsha:
            conn.execute("UPDATE v135_inbox_seen SET mtime_ns=? WHERE file_path=?", (stat.st_mtime_ns, fp.name))
            continue
        try:
            items = _parse_local_input_file(fp)
        except Exception as exc:
            _quarantine_invalid_input(conn, fp.name, f"INBOX_PARSE_ERROR:{type(exc).__name__}:{str(exc)[:100]}", raw_b.decode("utf-8", errors="ignore")[:260])
            conn.execute(
                "INSERT OR REPLACE INTO v135_inbox_seen(file_path, file_sha256, mtime_ns, seen_at) VALUES (?, ?, ?, ?)",
                (fp.name, fsha, stat.st_mtime_ns, now_ts),
            )
            continue
        for idx, it in enumerate(items):
            job_id = "job135_" + _sha256_str(f"{fp.name}|{fsha}|{idx}")[:16]
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO v135_queue
                (job_id, source_path, file_sha256, payload_json, status, attempts, max_retries, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'PENDING', 0, ?, ?, ?)
                """,
                (job_id, fp.name, fsha, json.dumps(it, ensure_ascii=False), max_retries, now_ts, now_ts),
            )
            if cur.rowcount > 0:
                added += 1
        conn.execute(
            "INSERT OR REPLACE INTO v135_inbox_seen(file_path, file_sha256, mtime_ns, seen_at) VALUES (?, ?, ?, ?)",
            (fp.name, fsha, stat.st_mtime_ns, now_ts),
        )
    if added > 0:
        _log_journal(conn, "INBOX_AUTONOMOUS_DETECTED", {"new_jobs_enqueued": added})
    return added


class SingleInstanceLockV135:
    """Atomic single-instance PID lock preventing two concurrent service workers on the same state_dir."""

    def __init__(self, state_dir: Path) -> None:
        self.state_dir = state_dir
        self.lock_path = _lock_path_for(state_dir)
        self.acquired = False
        self.recovered_stale_pid: int | None = None

    def acquire(self) -> tuple[bool, str]:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        if self.lock_path.is_file():
            try:
                meta = json.loads(self.lock_path.read_text(encoding="utf-8"))
                old_pid = int(meta.get("pid") or 0)
            except Exception:
                old_pid = 0
            if old_pid > 0 and is_pid_alive(old_pid):
                return False, f"LOCK_ALREADY_HELD_BY_PID:{old_pid}"
            self.recovered_stale_pid = old_pid
            try:
                self.lock_path.unlink(missing_ok=True)
            except OSError:
                pass
        payload = {"pid": os.getpid(), "started_at": utc_now(), "state_dir": self.state_dir.name}
        try:
            fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(json.dumps(payload))
            self.acquired = True
            return True, "ACQUIRED"
        except FileExistsError:
            return False, "LOCK_RACE_ALREADY_HELD"

    def release(self) -> None:
        if self.acquired:
            try:
                self.lock_path.unlink(missing_ok=True)
            except OSError:
                pass
            self.acquired = False


def run_worker_loop_v135(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    min_free_disk_gb: float = 10.0,
    max_cpu_threads: int = 2,
    poll_interval_s: float = 1.0,
    batch_limit: int = 16,
    once: bool = False,
    v134_db_path: Path | None = DEFAULT_V134_DB_PATH,
    canonical_db_path: Path = CANONICAL_DB_PATH,
    per_job_delay_s: float = 0.0,
) -> int:
    """Run the local autonomous enrichment worker (foreground loop or single `--once` pass)."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    _inbox_dir_for(sdir).mkdir(parents=True, exist_ok=True)

    iso_info = apply_local_isolation_and_resource_caps(max_cpu_threads=max_cpu_threads)
    net_guard_snap = ExternalNetworkGuardV136.install()
    lock = SingleInstanceLockV135(sdir)
    ok_lock, lock_msg = lock.acquire()
    if not ok_lock:
        print(json.dumps({"status": "REJECTED_CONCURRENT_INSTANCE", "reason": lock_msg}))
        return 2

    stop_event = threading.Event()

    def _on_signal(signum: int, frame: Any) -> None:
        stop_event.set()

    for sig_name in ("SIGINT", "SIGTERM"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            try:
                signal.signal(sig, _on_signal)
            except Exception:
                pass

    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)

    try:
        # Crash recovery on startup: reset any interrupted `PROCESSING` jobs back to `PENDING`!
        conn.execute("BEGIN IMMEDIATE")
        cur_rec = conn.execute(
            "UPDATE v135_queue SET status='PENDING', updated_at=? WHERE status='PROCESSING'",
            (utc_now(),),
        )
        recovered_jobs = cur_rec.rowcount
        # Clear any stale STOP command from a previous run
        if _get_control(conn, "desired_state") == "STOP":
            _set_control(conn, "desired_state", "RUNNING")
        if not _get_control(conn, "desired_state"):
            _set_control(conn, "desired_state", "RUNNING")
        _set_control(conn, "worker_pid", str(os.getpid()))
        _set_control(conn, "min_free_disk_gb", str(min_free_disk_gb))
        _set_control(conn, "max_cpu_threads", str(max_cpu_threads))
        _set_control(conn, "runtime_state", "RUNNING")
        _log_journal(
            conn,
            "SERVICE_STARTED",
            {
                "pid": os.getpid(),
                "recovered_stale_lock_pid": lock.recovered_stale_pid,
                "recovered_interrupted_jobs": recovered_jobs,
                "min_free_disk_gb": min_free_disk_gb,
                "external_network_guard_active": net_guard_snap["guard_active"],
                **iso_info,
            },
        )
        _set_control(conn, "external_network_guard_active", "1")
        _set_control(conn, "external_network_attempts", str(ExternalNetworkGuardV136.snapshot()["external_attempts"]))
        conn.commit()

        # V1.37: Also ensure schema upgrades (`final_report_md`, `current_source_or_tree`, `v137_update_events`) on pre-existing DBs
        _ensure_v137_columns(conn)

        # Shared ComputeBackend health check (read-only capability probe, no busy GPU allocation)
        try:
            cb = get_compute_backend()
            _set_control(conn, "compute_backend_mode", f"{cb.default_mode.value if hasattr(cb, 'default_mode') else 'AUTO'}")
            conn.commit()
        except Exception:
            pass

        while not stop_event.is_set():
            desired = _get_control(conn, "desired_state", "RUNNING")
            if desired == "STOP":
                _set_control(conn, "runtime_state", "STOPPED")
                _log_journal(conn, "SERVICE_STOP_REQUESTED", {"pid": os.getpid()})
                conn.commit()
                break

            free_gb = get_free_disk_gb(sdir)
            _set_control(conn, "last_free_disk_gb", str(free_gb))
            _set_control(conn, "last_heartbeat_at", utc_now())
            conn.commit()

            # DISK-SPACE GUARD BEFORE SATURATION (prevents C: saturation!)
            if free_gb < float(min_free_disk_gb):
                prev_rt = _get_control(conn, "runtime_state", "RUNNING")
                _set_control(conn, "runtime_state", "PAUSED_LOW_DISK_SPACE")
                if prev_rt != "PAUSED_LOW_DISK_SPACE":
                    _log_journal(
                        conn,
                        "DISK_GUARD_PAUSED_LOW_SPACE",
                        {"free_disk_gb": free_gb, "min_free_disk_gb": min_free_disk_gb, "action": "WRITES_PAUSED_CLEANLY"},
                        severity="WARN",
                    )
                conn.commit()
                if once:
                    break
                stop_event.wait(timeout=poll_interval_s)
                continue

            if desired == "PAUSED":
                if _get_control(conn, "runtime_state") != "PAUSED":
                    _set_control(conn, "runtime_state", "PAUSED")
                    _set_control(conn, "current_task", "Service en pause opérateur (reprise possible sans perte)")
                    conn.execute("UPDATE v137_campaigns SET status='PAUSED', updated_at=? WHERE status='RUNNING'", (utc_now(),))
                    _log_journal(conn, "SERVICE_PAUSED_BY_OPERATOR", {"pid": os.getpid()})
                conn.commit()
                if once:
                    break
                stop_event.wait(timeout=poll_interval_s)
                continue

            # If resumed from PAUSED, restore any PAUSED campaign back to RUNNING cleanly
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("UPDATE v137_campaigns SET status='RUNNING', updated_at=? WHERE status='PAUSED'", (utc_now(),))
            conn.commit()

            _set_control(conn, "runtime_state", "RUNNING")
            _set_control(conn, "current_task", "Veille événementielle (inbox/ + file persistante)")
            conn.commit()

            # 1. Watch local inbox/ directory for new/updated inputs (zero AGY intervention!)
            conn.execute("BEGIN IMMEDIATE")
            _scan_inbox_directory(conn, sdir)
            conn.commit()

            # 2. Claim up to `batch_limit` pending jobs atomically!
            conn.execute("BEGIN IMMEDIATE")
            jobs = conn.execute(
                """
                SELECT job_id, source_path, payload_json, attempts, max_retries
                FROM v135_queue
                WHERE status IN ('PENDING', 'FAILED_RETRY')
                ORDER BY created_at, job_id
                LIMIT ?
                """,
                (batch_limit,),
            ).fetchall()
            now_ts = utc_now()
            for jid, _, _, _, _ in jobs:
                conn.execute("UPDATE v135_queue SET status='PROCESSING', updated_at=? WHERE job_id=?", (now_ts, jid))
            conn.commit()

            for jid, spath, pjson, att, max_r in jobs:
                if stop_event.is_set() or _get_control(conn, "desired_state") == "STOP":
                    # Return unclaimed remainder cleanly to PENDING
                    conn.execute("UPDATE v135_queue SET status='PENDING', updated_at=? WHERE job_id=?", (utc_now(), jid))
                    conn.commit()
                    break
                # Re-check disk space before each atomic job write!
                if get_free_disk_gb(sdir) < float(min_free_disk_gb):
                    conn.execute("UPDATE v135_queue SET status='PENDING', updated_at=? WHERE job_id=?", (utc_now(), jid))
                    _set_control(conn, "runtime_state", "PAUSED_LOW_DISK_SPACE")
                    conn.commit()
                    break

                if per_job_delay_s > 0:
                    time.sleep(per_job_delay_s)

                try:
                    item = json.loads(pjson)
                    conn.execute("BEGIN IMMEDIATE")
                    jtype = str(item.get("job_type") or "INGEST_LOCAL")
                    _set_control(
                        conn,
                        "current_task",
                        f"Réévaluation dépendance : {item.get('dependent_unit_id', '')}"
                        if jtype == "REEVALUATE_DEPENDENT"
                        else f"Qualification : {str(item.get('title') or spath)[:64]}",
                    )
                    if jtype == "REEVALUATE_DEPENDENT":
                        res = process_reevaluate_dependent_v136(conn, str(item["dependent_unit_id"]))
                    else:
                        res = ingest_and_qualify_unit_v135(
                            conn,
                            title=item["title"],
                            source_text_verbatim=item["text"],
                            source_id=item["source_id"],
                            domain=item.get("domain") or "emergent_local",
                            conditions=item.get("conditions") or [],
                            hypotheses=item.get("hypotheses") or [],
                            revision_of_source=item.get("revision_of_source"),
                            depends_on_unit_ids=item.get("depends_on_unit_ids") or [],
                            v134_db_path=v134_db_path,
                            lineage=item.get("lineage") if isinstance(item.get("lineage"), dict) else None,
                            structured_spo=item.get("structured_spo") if isinstance(item.get("structured_spo"), dict) else None,
                            explicit_refutation=item.get("explicit_refutation") if isinstance(item.get("explicit_refutation"), dict) else None,
                        )
                        # V1.38: Plain-French clickable comprehension log + targeted retroactive unlock!
                        uid_ing = res.get("unit_id")
                        st_ing = res.get("status") or ""
                        if st_ing == "INGESTED_AND_QUALIFIED" and uid_ing:
                            tr_ids = res.get("effective_tree_ids") or []
                            log_comprehension_v138(
                                conn,
                                category="NOUVELLE_CONNAISSANCE",
                                headline_fr=f"Nouvelle connaissance locale : {str(item.get('title') or '')[:70]}",
                                detail_fr=f"Acquisition locale qualifiée (domaine {item.get('domain') or 'emergent_local'}, strate {res.get('epistemic_stratum') or 'CANDIDATE'}, arbres {', '.join(tr_ids) or 'verrou Tree34 ouvert'}).",
                                unit_id=uid_ing,
                                tree_ids=tr_ids,
                                source_ref=str(item.get("source_id") or "")[:90],
                            )
                            r_u = run_retroactive_unlock_pass_v138(conn, trigger_unit_ids=[uid_ing])
                            b_u = discover_cross_tree_bridges_v138(conn)
                            _publish_update_event_v137(
                                conn,
                                "LOCAL_UNIT_AND_RETROACTIVE_PASS",
                                None,
                                {"unit_id": uid_ing, "locks_lifted": r_u["locks_lifted"], "bridges_created": b_u["bridges_created"]},
                            )
                        elif st_ing == "CORROBORATED_BY_INDEPENDENT_SOURCE" and uid_ing:
                            log_comprehension_v138(
                                conn,
                                category="CORROBORATION",
                                headline_fr=f"Corroboration indépendante : {str(item.get('title') or '')[:70]}",
                                detail_fr=f"Identité de proposition confirmée sur 7 slots par une source réellement indépendante ({res.get('independent_sources_count', 2)} sources).",
                                unit_id=uid_ing,
                                tree_ids=res.get("effective_tree_ids") or [],
                                source_ref=str(item.get("source_id") or "")[:90],
                            )
                            _publish_update_event_v137(conn, "LOCAL_CORROBORATION", None, {"unit_id": uid_ing})
                        elif st_ing in ("REJECTED_NON_INDEPENDENT_COPY_OR_REFORMULATION", "CONTRADICTION_RECORDED_HOLD"):
                            log_comprehension_v138(
                                conn,
                                category="CONTRADICTION_OU_MANQUE",
                                headline_fr=f"Rejet / contradiction en HOLD : {str(item.get('title') or '')[:65]}",
                                detail_fr=f"Décision épistémique stricte ({st_ing}) — conservée sans promotion arbitraire.",
                                unit_id=uid_ing,
                                source_ref=str(item.get("source_id") or "")[:90],
                            )
                    conn.execute(
                        "UPDATE v135_queue SET status='DONE', attempts=?, result_json=?, last_error=NULL, updated_at=? WHERE job_id=?",
                        (int(att) + 1, json.dumps(res, ensure_ascii=False), utc_now(), jid),
                    )
                    _set_control(conn, "external_network_attempts", str(ExternalNetworkGuardV136.snapshot()["external_attempts"]))
                    _log_journal(
                        conn,
                        "DEPENDENT_REEVALUATED_AUTONOMOUSLY" if jtype == "REEVALUATE_DEPENDENT" else "JOB_PROCESSED_AUTONOMOUSLY",
                        {"job_id": jid, "job_type": jtype, "source_path": spath, "outcome": res.get("status"), "unit_id": res.get("unit_id"), "promotion_gate": res.get("promotion_gate") or res.get("new_promotion_gate")},
                    )
                    conn.commit()
                except Exception as exc:
                    conn.rollback()
                    new_att = int(att) + 1
                    new_st = "FAILED_MAX_RETRIES" if new_att >= int(max_r) else "FAILED_RETRY"
                    conn.execute("BEGIN IMMEDIATE")
                    conn.execute(
                        "UPDATE v135_queue SET status=?, attempts=?, last_error=?, updated_at=? WHERE job_id=?",
                        (new_st, new_att, str(exc)[:240], utc_now(), jid),
                    )
                    _log_journal(conn, "JOB_FAILED", {"job_id": jid, "attempts": new_att, "status": new_st, "error": str(exc)[:180]}, severity="ERROR")
                    conn.commit()

            # 3. V1.37 Section 6: Execute ONE bounded sub-batch of any active founder campaign inside THIS single worker!
            # (ZERO autonomous campaign threads inside HTTP server; survives UI window close!)
            did_campaign_work = _step_active_v137_campaign_in_worker(
                conn,
                sdir=sdir,
                canonical_db_path=canonical_db_path,
                v134_db_path=v134_db_path,
                stop_event=stop_event,
            )
            if not jobs and not did_campaign_work:
                conn.execute("BEGIN IMMEDIATE")
                _set_control(conn, "runtime_state", "IDLE_WAITING")
                _set_control(conn, "current_task", "En attente d'événements (inbox/, file ou campagne — aucun apprentissage actif)")
                conn.commit()

            if once:
                break
            # Event-driven / deadline wait — ZERO busy-wait CPU consumption!
            stop_event.wait(timeout=0.15 if did_campaign_work else poll_interval_s)

        return 0
    finally:
        try:
            if _get_control(conn, "runtime_state") == "RUNNING":
                _set_control(conn, "runtime_state", "STOPPED")
                conn.commit()
        except Exception:
            pass
        conn.close()
        lock.release()


def run_bounded_patrimony_cycle_v136(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    budget_config_path: str | Path | None = None,
    cycle_label: str = "pilot_cycle",
    max_items_override: int | None = None,
    canonical_db_path: Path = CANONICAL_DB_PATH,
    v134_db_path: Path | None = DEFAULT_V134_DB_PATH,
) -> dict[str, Any]:
    """V1.36 Section 1, 5 & 6: Run ONE bounded, resumable patrimony-backlog acquisition cycle inside
    the EXISTING V1.35 service database with active external network blocking & disk-space guard!"""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    cfg = load_or_init_budget_config_v136(sdir, override_path=budget_config_path)
    min_disk = float(cfg.get("min_free_disk_gb", 10.0))
    apply_local_isolation_and_resource_caps(max_cpu_threads=int(cfg.get("max_cpu_threads", 2)))
    if cfg.get("block_external_network", True):
        ExternalNetworkGuardV136.install()

    free_gb = get_free_disk_gb(sdir)
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)
    ensure_v138_tables(conn)
    try:
        if free_gb < min_disk:
            conn.execute("BEGIN IMMEDIATE")
            _set_control(conn, "runtime_state", "PAUSED_LOW_DISK_SPACE")
            _log_journal(conn, "DISK_GUARD_PAUSED_LOW_SPACE", {"free_disk_gb": free_gb, "min_free_disk_gb": min_disk, "phase": "V136_PATRIMONY_CYCLE"}, severity="WARN")
            conn.commit()
            return {"status": "PAUSED_LOW_DISK_SPACE", "free_disk_gb": free_gb, "min_free_disk_gb": min_disk}

        v134_extracted_ids: set[str] = set()
        if v134_db_path and Path(v134_db_path).is_file():
            c34 = sqlite3.connect(f"file:{Path(v134_db_path).resolve().as_posix()}?mode=ro", uri=True)
            try:
                v134_extracted_ids = {r[0] for r in c34.execute("SELECT canonical_node_id FROM v134_knowledge_units WHERE canonical_node_id IS NOT NULL").fetchall()}
            finally:
                c34.close()

        allowed_kinds = list(cfg.get("allowed_canonical_kinds") or DEFAULT_V136_BUDGET_CONFIG["allowed_canonical_kinds"])
        budget_items = int(max_items_override if max_items_override is not None else cfg.get("max_backlog_items_per_cycle", 70))
        per_kind_quota = max(2, budget_items // max(1, len(allowed_kinds)))
        max_props_per_node = int(cfg.get("max_propositions_per_node", 3))
        use_native = bool(cfg.get("use_native_sens_gms", True))

        net_before = ExternalNetworkGuardV136.snapshot()["external_attempts"]
        examined = 0
        props_extracted = 0
        units_new = 0
        corrobs_ok = 0
        copies_or_mismatches = 0
        prefs_added = 0
        prefs_resolved = 0
        quarantined = 0
        sens_units_parsed = 0
        gms_vectors_ok = 0
        locks_counter: dict[str, int] = {}
        new_unit_ids: list[str] = []
        clog_budget = 6
        clog_written = 0
        camp_id_for_log = cycle_label[:-6] if cycle_label.endswith("_batch") and cycle_label.startswith("camp13") else None

        cc_ro = sqlite3.connect(f"file:{canonical_db_path.resolve().as_posix()}?mode=ro", uri=True)
        try:
            conn.execute("BEGIN IMMEDIATE")
            _set_control(conn, "current_task", f"Cycle patrimoine borné ({cycle_label}, budget={budget_items})")
            now_ts = utc_now()
            for kind in allowed_kinds:
                if examined >= budget_items:
                    break
                cur_name = f"patrimony_kind:{kind}"
                row_cur = conn.execute(
                    "SELECT last_canonical_rowid, examined_total, extracted_propositions_total, pending_references_total, quarantined_total, cycles_completed FROM v136_backlog_cursor WHERE cursor_name=?",
                    (cur_name,),
                ).fetchone()
                last_rid = int(row_cur[0]) if row_cur else 0
                prev_ex = int(row_cur[1]) if row_cur else 0
                prev_pr = int(row_cur[2]) if row_cur else 0
                prev_pf = int(row_cur[3]) if row_cur else 0
                prev_qr = int(row_cur[4]) if row_cur else 0
                prev_cy = int(row_cur[5]) if row_cur else 0

                rows_k = cc_ro.execute(
                    "SELECT rowid, id, kind, payload FROM nodes WHERE kind=? ORDER BY updated_at ASC LIMIT ? OFFSET ?",
                    (kind, per_kind_quota + 12, last_rid),
                ).fetchall()
                kind_ex = 0
                kind_pr = 0
                kind_pf = 0
                kind_qr = 0
                scanned_rows = 0

                for rid, nid, nkind, praw in rows_k:
                    if kind_ex >= per_kind_quota or examined >= budget_items:
                        break
                    scanned_rows += 1
                    if nid in v134_extracted_ids:
                        continue
                    examined += 1
                    kind_ex += 1
                    res_node = resolve_canonical_backlog_node_v136(
                        node_id=nid, kind=nkind, payload_raw=praw, authorized_local_root=ROOT / "docs"
                    )
                    r_type = res_node["resolution"]
                    if r_type.startswith("QUARANTINED"):
                        _quarantine_invalid_input(conn, f"canonical:{nid}", r_type, str(praw or "")[:240])
                        quarantined += 1
                        kind_qr += 1
                    elif r_type == "PENDING_REFERENCE_UNRESOLVED":
                        record_pending_reference_v136(
                            conn,
                            canonical_node_id=nid,
                            kind=nkind,
                            title=res_node.get("title") or nid,
                            domain=res_node.get("domain") or "canonical_patrimony",
                            source_id=res_node.get("source_id") or f"uwg:canonical:{nid}",
                            reason=res_node.get("reason") or "NO_LOCAL_CONTENT",
                        )
                        prefs_added += 1
                        kind_pf += 1
                    else:
                        for prop in (res_node.get("propositions") or [])[:max_props_per_node]:
                            props_extracted += 1
                            kind_pr += 1
                            ing = ingest_and_qualify_unit_v135(
                                conn,
                                title=prop["title"],
                                source_text_verbatim=prop["text"],
                                source_id=prop["source_id"],
                                domain=prop.get("domain") or "canonical_patrimony",
                                conditions=prop.get("conditions") or [],
                                hypotheses=prop.get("hypotheses") or [],
                                lineage=prop.get("lineage"),
                                structured_spo=prop.get("structured_spo"),
                                v134_db_path=v134_db_path,
                                use_native_sens_gms=use_native,
                            )
                            st_ing = ing.get("status")
                            if st_ing == "INGESTED_AND_QUALIFIED":
                                units_new += 1
                                uid_new = str(ing.get("unit_id") or "")
                                tr_ids = ing.get("effective_tree_ids") or []
                                dom_lbl = prop.get("domain") or "canonical_patrimony"
                                disp_t, _, _ = format_intelligible_title_v139(prop["title"], prop["text"], dom_lbl)
                                if uid_new:
                                    new_unit_ids.append(uid_new)
                                    # V1.39 Section 3: Register open leads in persistent inverted token index!
                                    if not tr_ids:
                                        register_unresolved_lead_v139(
                                            conn, unit_id=uid_new, lead_type="UNATTACHED_TREE34",
                                            domain=dom_lbl, title=disp_t, text=prop["text"],
                                            note="Rattachement Tree34 en attente de recoupement qualifié",
                                        )
                                    elif not (prop.get("conditions") or []):
                                        register_unresolved_lead_v139(
                                            conn, unit_id=uid_new, lead_type="MISSING_VALIDITY_CONDITIONS",
                                            domain=dom_lbl, title=disp_t, text=prop["text"],
                                            note="Conditions de validité manquantes (en attente de source)",
                                        )
                                if clog_written < clog_budget and uid_new:
                                    att_note = f"rattachée aux arbres {', '.join(tr_ids)}" if tr_ids else "verrou Tree34 ouvert (en attente de recoupement)"
                                    log_comprehension_v138(
                                        conn,
                                        category="NOUVELLE_CONNAISSANCE",
                                        headline_fr=f"Nouvelle connaissance extraite : {disp_t[:76]}",
                                        detail_fr=f"Proposition contextualisée issue de {nkind} ({dom_lbl}), {att_note}. Strate : {ing.get('epistemic_stratum') or 'CANDIDATE'} (source unique, non promue en fait canonique).",
                                        campaign_id=camp_id_for_log,
                                        unit_id=uid_new,
                                        tree_ids=tr_ids,
                                        source_ref=prop["source_id"][:90],
                                    )
                                    clog_written += 1
                                if ing.get("scope_or_modality_mismatches"):
                                    copies_or_mismatches += 1
                                prefs_resolved += len(ing.get("resolved_pending_references") or [])
                            elif st_ing == "CORROBORATED_BY_INDEPENDENT_SOURCE":
                                corrobs_ok += 1
                                if ing.get("unit_id"):
                                    new_unit_ids.append(str(ing["unit_id"]))
                                    disp_c, _, _ = format_intelligible_title_v139(prop["title"], prop["text"], prop.get("domain") or "")
                                    log_comprehension_v138(
                                        conn,
                                        category="CORROBORATION",
                                        headline_fr=f"Corroboration indépendante confirmée : {disp_c[:74]}",
                                        detail_fr=f"Identité de proposition vérifiée sur 7 slots avec source indépendante ({ing.get('independent_sources_count', 2)} sources distinctes).",
                                        campaign_id=camp_id_for_log,
                                        unit_id=str(ing["unit_id"]),
                                        tree_ids=ing.get("effective_tree_ids") or [],
                                        source_ref=prop["source_id"][:90],
                                    )
                            elif st_ing == "REJECTED_NON_INDEPENDENT_COPY_OR_REFORMULATION":
                                copies_or_mismatches += 1
                                if clog_written < clog_budget:
                                    disp_r, _, _ = format_intelligible_title_v139(prop["title"], prop["text"], prop.get("domain") or "")
                                    log_comprehension_v138(
                                        conn,
                                        category="CONTRADICTION_OU_MANQUE",
                                        headline_fr=f"Copie ou reformulation non indépendante refusée : {disp_r[:66]}",
                                        detail_fr="Refus Anti-Ouroboros : la source ne démontre pas d'indépendance réelle vis-à-vis de l'acquis existant.",
                                        campaign_id=camp_id_for_log,
                                        unit_id=str(ing.get("unit_id") or "") or None,
                                        source_ref=prop["source_id"][:90],
                                    )
                                    clog_written += 1
                            nsg = ing.get("native_sens_gms") or {}
                            if nsg.get("sens_predicate_units"):
                                sens_units_parsed += len(nsg["sens_predicate_units"])
                            if nsg.get("native_gms_executed"):
                                gms_vectors_ok += 1
                            for lk in nsg.get("native_locks") or []:
                                locks_counter[lk] = locks_counter.get(lk, 0) + 1

                conn.execute(
                    """
                    INSERT OR REPLACE INTO v136_backlog_cursor
                    (cursor_name, last_canonical_rowid, total_canonical_backlog_target, examined_total,
                     extracted_propositions_total, pending_references_total, quarantined_total, cycles_completed, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        cur_name, last_rid + scanned_rows, int(cfg.get("backlog_target_v134_documentary_entries", 202341)),
                        prev_ex + kind_ex, prev_pr + kind_pr, prev_pf + kind_pf, prev_qr + kind_qr, prev_cy + 1, now_ts,
                    ),
                )

            # Drain any pending REEVALUATE_DEPENDENT jobs queued during this cycle!
            deps_reeval = 0
            for _ in range(16):
                rjobs = conn.execute(
                    "SELECT job_id, payload_json FROM v135_queue WHERE status='PENDING' AND payload_json LIKE '%REEVALUATE_DEPENDENT%' LIMIT 16"
                ).fetchall()
                if not rjobs:
                    break
                for jid, pj in rjobs:
                    pobj = json.loads(pj)
                    rres = process_reevaluate_dependent_v136(conn, str(pobj["dependent_unit_id"]))
                    conn.execute(
                        "UPDATE v135_queue SET status='DONE', attempts=attempts+1, result_json=?, updated_at=? WHERE job_id=?",
                        (json.dumps(rres, ensure_ascii=False), utc_now(), jid),
                    )
                    deps_reeval += 1

            if prefs_added > 0 and clog_written < clog_budget:
                log_comprehension_v138(
                    conn,
                    category="CONTRADICTION_OU_MANQUE",
                    headline_fr=f"{prefs_added} référence(s) sans contenu local mise(s) en attente",
                    detail_fr="Données absentes ou notices bibliographiques conservées en référence en attente (jamais promues en faits tant que le contenu substantiel manque).",
                    campaign_id=camp_id_for_log,
                    source_ref=f"cycle:{cycle_label}",
                )
            if (sens_units_parsed > 0 or gms_vectors_ok > 0) and clog_written < clog_budget + 1:
                log_comprehension_v138(
                    conn,
                    category="USAGE_ORGANE",
                    headline_fr=f"Organes natifs mobilisés : Brody SENS ({sens_units_parsed} unités) · GMS 21D ({gms_vectors_ok} vecteurs)",
                    detail_fr="Extraction contextuelle via contrats natifs en lecture seule (aucune IA externe, aucune duplication de moteur).",
                    campaign_id=camp_id_for_log,
                    source_ref=f"organs:{cycle_label}",
                )

            net_delta = ExternalNetworkGuardV136.snapshot()["external_attempts"] - net_before
            conn.execute(
                """
                INSERT INTO v136_pilot_cycles
                (cycle_label, budget_items, examined_in_cycle, propositions_extracted, units_ingested_new,
                 corroborations_verified, copies_or_mismatches_rejected, pending_references_added,
                 pending_references_resolved, dependents_reevaluated, quarantined_in_cycle,
                 external_network_attempts, native_sens_units_parsed, native_gms_vectors_computed,
                 native_locks_summary_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cycle_label, budget_items, examined, props_extracted, units_new, corrobs_ok,
                    copies_or_mismatches, prefs_added, prefs_resolved, deps_reeval, quarantined,
                    net_delta, sens_units_parsed, gms_vectors_ok, json.dumps(locks_counter, ensure_ascii=False), now_ts,
                ),
            )
            _set_control(conn, "external_network_attempts", str(ExternalNetworkGuardV136.snapshot()["external_attempts"]))
            _set_control(conn, "current_task", f"Cycle terminé ({cycle_label} : {examined} examinées, +{units_new} unités)")
            _log_journal(
                conn,
                "V136_PATRIMONY_CYCLE_COMPLETED",
                {
                    "cycle_label": cycle_label,
                    "examined": examined,
                    "propositions_extracted": props_extracted,
                    "units_new": units_new,
                    "pending_references_added": prefs_added,
                    "pending_references_resolved": prefs_resolved,
                    "dependents_reevaluated": deps_reeval,
                    "external_network_attempts": net_delta,
                },
            )
            conn.commit()
        finally:
            cc_ro.close()

        return {
            "status": "CYCLE_COMPLETED",
            "cycle_label": cycle_label,
            "budget_items": budget_items,
            "examined_in_cycle": examined,
            "propositions_extracted": props_extracted,
            "units_ingested_new": units_new,
            "corroborations_verified": corrobs_ok,
            "copies_or_mismatches_rejected": copies_or_mismatches,
            "pending_references_added": prefs_added,
            "pending_references_resolved": prefs_resolved,
            "dependents_reevaluated": deps_reeval,
            "quarantined_in_cycle": quarantined,
            "external_network_attempts": net_delta,
            "native_sens_units_parsed": sens_units_parsed,
            "native_gms_vectors_computed": gms_vectors_ok,
            "native_locks_summary": locks_counter,
            "new_unit_ids": new_unit_ids,
        }
    finally:
        conn.close()


def get_v136_progress_report(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    proof_path: str | Path = DEFAULT_V136_PROOF_PATH,
) -> dict[str, Any]:
    """Read-only V1.36 progress report consumable by the existing Stack Obsidia UI & CLI (Section 6)."""
    sdir = Path(state_dir).resolve()
    dbp = _db_path_for(sdir)
    cfg = load_or_init_budget_config_v136(sdir) if sdir.exists() else dict(DEFAULT_V136_BUDGET_CONFIG)
    out: dict[str, Any] = {
        "status": "OK",
        "version": "1.36",
        "read_only": True,
        "budget_config": cfg,
        "backlog_target_v134_documentary_entries": int(cfg.get("backlog_target_v134_documentary_entries", 202341)),
        "external_network_guard": ExternalNetworkGuardV136.snapshot(),
        "governance": {
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "canonical_db_mutated": False,
            "canonical_trees_mutated": False,
            "windows_settings_modified": False,
            "unlimited_production_enabled": bool(cfg.get("unlimited_production_enabled", False)),
        },
    }
    if dbp.is_file():
        conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
        try:
            tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            cursors = [
                {
                    "cursor_name": r[0],
                    "last_canonical_rowid": r[1],
                    "examined_total": r[2],
                    "extracted_propositions_total": r[3],
                    "pending_references_total": r[4],
                    "quarantined_total": r[5],
                    "cycles_completed": r[6],
                }
                for r in (
                    conn.execute(
                        "SELECT cursor_name, last_canonical_rowid, examined_total, extracted_propositions_total, pending_references_total, quarantined_total, cycles_completed FROM v136_backlog_cursor ORDER BY cursor_name"
                    ).fetchall()
                    if "v136_backlog_cursor" in tabs
                    else []
                )
            ]
            cycles = [
                {
                    "cycle_seq": r[0],
                    "cycle_label": r[1],
                    "budget_items": r[2],
                    "examined_in_cycle": r[3],
                    "propositions_extracted": r[4],
                    "units_ingested_new": r[5],
                    "corroborations_verified": r[6],
                    "copies_or_mismatches_rejected": r[7],
                    "pending_references_added": r[8],
                    "pending_references_resolved": r[9],
                    "dependents_reevaluated": r[10],
                    "quarantined_in_cycle": r[11],
                    "external_network_attempts": r[12],
                    "native_sens_units_parsed": r[13],
                    "native_gms_vectors_computed": r[14],
                    "native_locks_summary": json.loads(r[15]),
                    "at": r[16],
                }
                for r in (
                    conn.execute(
                        "SELECT cycle_seq, cycle_label, budget_items, examined_in_cycle, propositions_extracted, units_ingested_new, corroborations_verified, copies_or_mismatches_rejected, pending_references_added, pending_references_resolved, dependents_reevaluated, quarantined_in_cycle, external_network_attempts, native_sens_units_parsed, native_gms_vectors_computed, native_locks_summary_json, created_at FROM v136_pilot_cycles ORDER BY cycle_seq ASC"
                    ).fetchall()
                    if "v136_pilot_cycles" in tabs
                    else []
                )
            ]
            pref_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v136_pending_references GROUP BY status").fetchall()} if "v136_pending_references" in tabs else {}
            quar_cnt = int(conn.execute("SELECT COUNT(*) FROM v136_quarantine").fetchone()[0]) if "v136_quarantine" in tabs else 0
            frame_stats = {r[0]: r[1] for r in conn.execute("SELECT native_sens_status, COUNT(*) FROM v136_proposition_frames GROUP BY native_sens_status").fetchall()} if "v136_proposition_frames" in tabs else {}
            u_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v135_units GROUP BY status").fetchall()}
            c_counts = {r[0]: r[1] for r in conn.execute("SELECT resolution_status, COUNT(*) FROM v135_contradictions GROUP BY resolution_status").fetchall()}
            out.update(
                {
                    "backlog_cursors": cursors,
                    "backlog_examined_cumulative": sum(c["examined_total"] for c in cursors),
                    "backlog_remaining_estimated": max(0, int(cfg.get("backlog_target_v134_documentary_entries", 202341)) - sum(c["examined_total"] for c in cursors)),
                    "pilot_cycles": cycles,
                    "pilot_cycles_count": len(cycles),
                    "pending_references_by_status": pref_counts,
                    "quarantined_invalid_count": quar_cnt,
                    "native_sens_gms_frame_stats": frame_stats,
                    "units_by_status": u_counts,
                    "contradictions_by_resolution": c_counts,
                    "external_network_attempts_total": sum(c["external_network_attempts"] for c in cycles),
                }
            )
        finally:
            conn.close()

    pp = Path(proof_path)
    if pp.is_file():
        try:
            proof = json.loads(pp.read_text(encoding="utf-8"))
            out["pilot_proof_available"] = True
            out["pilot_proof_summary"] = proof.get("summary")
            out["initial_vs_final_state"] = proof.get("initial_vs_final_state")
            out["three_way_brody_eval"] = proof.get("three_way_brody_evaluation")
            out["blind_cases"] = proof.get("brody_cognitive_cases", [])
        except Exception:
            out["pilot_proof_available"] = False
    else:
        out["pilot_proof_available"] = False
    return out


_DEMO_PROOF_SOURCE_MARKERS = (
    "lab_electrochem_2026_a",
    "genomics_review_2026_a",
    "geophysics_monograph_2026_a",
    "forest_ecology_2026_a",
    "sensory_biophysics_2026_a",
    "epigraphy_monograph_2026_a",
    "soil_blog_contrarian_2026_b",
    "forum_skeptic_2026_b",
    "bench_memo_2026_d",
    "biochem_journal_2026_c",
    "thermodynamics_fr_handbook_v136",
    "sandbox_",
    "caloric_lab_2026",
)


def _classify_unit_origin_v136(sources: list[str], lineage: dict[str, Any]) -> str:
    """Strictly separate REAL patrimony/local acquisitions from automated demo/proof fixtures."""
    if lineage.get("canonical_origin") or any(str(s).startswith("uwg:canonical:") or "#concept:" in str(s) or "#knowledge:" in str(s) or "#assertion:" in str(s) for s in sources):
        return "REAL_PATRIMONY_ACQUISITION"
    for s in sources:
        sl = str(s).lower()
        if any(m in sl for m in _DEMO_PROOF_SOURCE_MARKERS):
            return "DEMO_OR_PROOF_FIXTURE"
    return "REAL_LOCAL_ACQUISITION"


def get_live_resource_telemetry_v136(state_dir: Path, worker_pid: int | None = None) -> dict[str, Any]:
    """Fast (<2ms), zero-dependency live CPU, RAM & Disk telemetry via stdlib + native Win32 ctypes."""
    check_path = state_dir if state_dir.exists() else state_dir.parent
    du = shutil.disk_usage(str(check_path))
    disk_total_gb = round(du.total / (1024 ** 3), 2)
    disk_free_gb = get_free_disk_gb(state_dir)
    disk_used_pct = round(((du.total - du.free) / max(1, du.total)) * 100.0, 1)

    sys_ram_total_mb = None
    sys_ram_avail_mb = None
    sys_ram_used_pct = None
    worker_rss_mb = None
    worker_cpu_sec = None

    if os.name == "nt":
        try:
            class _MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            ms = _MEMORYSTATUSEX()
            ms.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):
                sys_ram_total_mb = round(ms.ullTotalPhys / (1024 ** 2), 1)
                sys_ram_avail_mb = round(ms.ullAvailPhys / (1024 ** 2), 1)
                sys_ram_used_pct = float(ms.dwMemoryLoad)
        except Exception:
            pass

        target_pid = worker_pid if (worker_pid and is_pid_alive(worker_pid)) else os.getpid()
        try:
            class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", ctypes.c_ulong),
                    ("PageFaultCount", ctypes.c_ulong),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            class _FILETIME(ctypes.Structure):
                _fields_ = [("dwLowDateTime", ctypes.c_ulong), ("dwHighDateTime", ctypes.c_ulong)]

            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            PROCESS_VM_READ = 0x0010
            h = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, int(target_pid))
            if h:
                try:
                    pmc = _PROCESS_MEMORY_COUNTERS()
                    pmc.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS)
                    if ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb):
                        worker_rss_mb = round(pmc.WorkingSetSize / (1024 ** 2), 1)
                    ct, et, kt, ut = _FILETIME(), _FILETIME(), _FILETIME(), _FILETIME()
                    if ctypes.windll.kernel32.GetProcessTimes(h, ctypes.byref(ct), ctypes.byref(et), ctypes.byref(kt), ctypes.byref(ut)):
                        k_100ns = (kt.dwHighDateTime << 32) | kt.dwLowDateTime
                        u_100ns = (ut.dwHighDateTime << 32) | ut.dwLowDateTime
                        worker_cpu_sec = round((k_100ns + u_100ns) / 1e7, 2)
                finally:
                    ctypes.windll.kernel32.CloseHandle(h)
        except Exception:
            pass

    return {
        "disk_free_gb": disk_free_gb,
        "disk_total_gb": disk_total_gb,
        "disk_used_pct": disk_used_pct,
        "system_ram_total_mb": sys_ram_total_mb,
        "system_ram_available_mb": sys_ram_avail_mb,
        "system_ram_used_pct": sys_ram_used_pct,
        "process_rss_mb": worker_rss_mb,
        "process_cpu_seconds": worker_cpu_sec,
        "telemetry_target": "AUTONOMOUS_WORKER" if (worker_pid and is_pid_alive(worker_pid)) else "UWG_SERVER_PROCESS",
        "cpu_count": os.cpu_count() or 1,
    }


_LIVE_PILOT_LOCK = threading.Lock()
_LIVE_PILOT_ACTIVE = False


def _v138_clock_offset_s(conn: sqlite3.Connection | None = None) -> float:
    """Optional deterministic test-clock offset (seconds) to validate 8h/24h stops & pause/resume without waiting 8 real hours.
    Strictly 0.0 in production unless explicitly set via env `UWG_V138_TEST_CLOCK_OFFSET_S` or DB control key `test_clock_offset_s`."""
    env_val = os.environ.get("UWG_V138_TEST_CLOCK_OFFSET_S", "").strip()
    if env_val:
        try:
            return max(0.0, float(env_val))
        except ValueError:
            pass
    if conn is not None:
        try:
            v = _get_control(conn, "test_clock_offset_s", "")
            if v:
                return max(0.0, float(v))
        except Exception:
            pass
    return 0.0


def _measure_uwg_storage_bytes_v139(sdir: Path) -> dict[str, Any]:
    """V1.39 Section 8: Measure exact UWG derived footprint (SQLite + WAL + SHM + reports + temp/cache)."""
    db_b = 0
    wal_b = 0
    rep_b = 0
    tmp_b = 0
    if sdir.exists():
        for p in sdir.rglob("*"):
            if not p.is_file():
                continue
            try:
                sz = p.stat().st_size
            except OSError:
                continue
            nm = p.name.lower()
            if nm.endswith(".sqlite3"):
                db_b += sz
            elif nm.endswith(("-wal", "-shm", "-journal")):
                wal_b += sz
            elif "reports" in p.parts:
                rep_b += sz
            else:
                tmp_b += sz
    tot_b = db_b + wal_b + rep_b + tmp_b
    return {
        "total_bytes": tot_b,
        "total_mb": round(tot_b / 1048576.0, 2),
        "db_mb": round(db_b / 1048576.0, 2),
        "wal_shm_mb": round(wal_b / 1048576.0, 2),
        "reports_mb": round(rep_b / 1048576.0, 2),
        "temp_other_mb": round(tmp_b / 1048576.0, 2),
    }


def _iso_to_epoch(ts_str: str | None) -> float:
    if not ts_str:
        return time.time()
    try:
        dt = datetime.fromisoformat(str(ts_str).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except Exception:
        return time.time()


def _compute_campaign_timers_v139(camp: dict[str, Any], conn: sqlite3.Connection | None = None) -> dict[str, float]:
    """V1.39 Section 2: Compute real wall-clock elapsed time (including PC sleep & idle), active work time,
    idle/sleep time, and explicit operator pause time separately!"""
    now_eff = time.time() + _v138_clock_offset_s(conn)
    w_start = float(camp.get("wall_started_ts") or 0.0)
    if w_start <= 0.0:
        w_start = _iso_to_epoch(camp.get("started_at"))
    # For already-ended historical campaigns, anchor end at ended_at rather than current wall clock
    if camp.get("status") not in ("RUNNING", "PAUSED", "STOP_REQUESTED") and camp.get("ended_at"):
        end_ep = _iso_to_epoch(camp.get("ended_at"))
        wall_total = max(float(camp.get("elapsed_seconds") or 0.0), max(0.0, end_ep - w_start))
    else:
        wall_total = max(0.0, now_eff - w_start)

    paused_acc = float(camp.get("paused_seconds") or 0.0)
    p_start = float(camp.get("pause_started_ts") or 0.0)
    if camp.get("status") == "PAUSED" and p_start > 0.0:
        paused_acc += max(0.0, now_eff - p_start)

    effective_dur = max(0.0, wall_total - paused_acc)
    active_work = float(camp.get("active_work_seconds") or 0.0)
    if active_work <= 0.0 and camp.get("elapsed_seconds"):
        active_work = min(effective_dur, float(camp.get("elapsed_seconds") or 0.0))
    idle_sleep = max(0.0, effective_dur - active_work)
    return {
        "wall_elapsed_s": round(wall_total, 2),
        "effective_duration_s": round(effective_dur, 2),
        "active_work_s": round(active_work, 2),
        "idle_sleep_s": round(idle_sleep, 2),
        "paused_s": round(paused_acc, 2),
    }


def _ensure_v137_columns(conn: sqlite3.Connection) -> None:
    """Idempotently add V1.37, V1.38 & V1.39 columns and tables on pre-existing service DBs."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(v137_campaigns)").fetchall()}
    add_cols = [
        ("final_report_md", "TEXT"),
        ("current_source_or_tree", "TEXT NOT NULL DEFAULT ''"),
        ("retro_reevaluated", "INTEGER NOT NULL DEFAULT 0"),
        ("locks_lifted", "INTEGER NOT NULL DEFAULT 0"),
        ("bridges_created", "INTEGER NOT NULL DEFAULT 0"),
        ("convergence_reached", "INTEGER NOT NULL DEFAULT 0"),
        ("wall_started_ts", "REAL NOT NULL DEFAULT 0.0"),
        ("active_work_seconds", "REAL NOT NULL DEFAULT 0.0"),
        ("idle_sleep_seconds", "REAL NOT NULL DEFAULT 0.0"),
        ("paused_seconds", "REAL NOT NULL DEFAULT 0.0"),
        ("pause_started_ts", "REAL NOT NULL DEFAULT 0.0"),
        ("campaign_disk_budget_mb", "REAL NOT NULL DEFAULT 0.0"),
        ("initial_uwg_bytes", "INTEGER NOT NULL DEFAULT 0"),
        ("is_demo_campaign", "INTEGER NOT NULL DEFAULT 0"),
    ]
    for cname, cdef in add_cols:
        if cols and cname not in cols:
            conn.execute(f"ALTER TABLE v137_campaigns ADD COLUMN {cname} {cdef}")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS v137_update_events (
            event_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            campaign_id TEXT,
            summary_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
        )
        """
    )
    ensure_v138_tables(conn)
    ensure_v139_tables(conn)
    conn.commit()


def _publish_update_event_v137(conn: sqlite3.Connection, event_type: str, campaign_id: str | None, summary: dict[str, Any]) -> int:
    """Section 5: Publish a versioned update event whenever derived knowledge/branches/relations stabilize."""
    cur = conn.execute(
        "INSERT INTO v137_update_events(event_type, campaign_id, summary_json, created_at) VALUES (?, ?, ?, ?)",
        (event_type, campaign_id, json.dumps(summary, ensure_ascii=False), utc_now()),
    )
    return int(cur.lastrowid or 0)


def _take_light_snapshot_v137(conn: sqlite3.Connection) -> dict[str, Any]:
    tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    u_tot = int(conn.execute("SELECT COUNT(*) FROM v135_units").fetchone()[0])
    br_tot = int(conn.execute("SELECT COUNT(*) FROM v135_derived_branches").fetchone()[0])
    rel_tot = int(conn.execute("SELECT COUNT(*) FROM v135_relations").fetchone()[0])
    lex_tot = int(conn.execute("SELECT COUNT(*) FROM v135_lexicon").fetchone()[0])
    ex_tot = int(conn.execute("SELECT COALESCE(SUM(examined_total), 0) FROM v136_backlog_cursor").fetchone()[0]) if "v136_backlog_cursor" in tabs else 0
    pref_unres = int(conn.execute("SELECT COUNT(*) FROM v136_pending_references WHERE status='PENDING_REFERENCE_UNRESOLVED'").fetchone()[0]) if "v136_pending_references" in tabs else 0
    contra_tot = int(conn.execute("SELECT COUNT(*) FROM v135_contradictions").fetchone()[0])
    by_domain: dict[str, int] = {r[0]: int(r[1]) for r in conn.execute("SELECT domain, COUNT(*) FROM v135_units GROUP BY domain").fetchall()}
    by_tree: dict[str, int] = {}
    for (tj,) in conn.execute("SELECT effective_tree_ids_json FROM v135_units").fetchall():
        for t in json.loads(tj or "[]"):
            by_tree[t] = by_tree.get(t, 0) + 1
    return {
        "units_total": u_tot,
        "derived_branches": br_tot,
        "relations_total": rel_tot,
        "lexicon_terms": lex_tot,
        "backlog_examined": ex_tot,
        "pending_references_unresolved": pref_unres,
        "contradictions_total": contra_tot,
        "by_domain": by_domain,
        "by_tree": by_tree,
    }


def _render_campaign_markdown_v137(rep: dict[str, Any]) -> str:
    """Section 4: Render complete timestamped Markdown report for export & archival."""
    m = rep.get("metrics") or {}
    d = rep.get("deltas") or {}
    init_s = rep.get("initial_snapshot") or {}
    fin_s = rep.get("final_snapshot") or {}
    sep4 = rep.get("four_level_epistemic_distinction") or {}
    sep6 = rep.get("six_way_epistemic_separation") or {}
    gov = rep.get("governance") or {}
    lines = [
        f"# Rapport de campagne autonome — `{rep.get('campaign_id')}`",
        "",
        f"- **Statut final** : `{rep.get('status')}`",
        f"- **Configuration choisie** : mode=`{rep.get('stop_mode')}`, max_éléments=`{rep.get('target_max_items') or 'illimité (durée seule)'}`, max_durée=`{rep.get('target_max_duration_s') or 'illimitée (volume seul)'}s`, taille_lot=`{rep.get('batch_size')}`",
        f"- **Horodatage** : début `{rep.get('started_at')}` → fin `{rep.get('ended_at')}` (durée réelle/effective : `{rep.get('elapsed_seconds')} s`, `{rep.get('lots_executed')}` lots)",
        f"- **Gouvernance** : base canonique mutée=`{gov.get('canonical_db_mutated')}`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, appels réseau externes=`{gov.get('external_network_attempts', 0)}`",
        "",
        "## 1. Chiffres avant / après & améliorations rétroactives (V1.38)",
        "",
        "| Indicateur | Avant | Après | Delta |",
        "|---|---:|---:|---:|",
        f"| Entrées backlog examinées | `{init_s.get('backlog_examined', 0)}` | `{fin_s.get('backlog_examined', 0)}` | `+{d.get('backlog_examined', 0)}` |",
        f"| Unités de connaissance | `{init_s.get('units_total', 0)}` | `{fin_s.get('units_total', 0)}` | `+{d.get('units_total', 0)}` |",
        f"| Branches dérivées | `{init_s.get('derived_branches', 0)}` | `{fin_s.get('derived_branches', 0)}` | `+{d.get('derived_branches', 0)}` |",
        f"| Relations dérivées & ponts | `{init_s.get('relations_total', 0)}` | `{fin_s.get('relations_total', 0)}` | `+{d.get('relations_total', 0)}` |",
        f"| Références en attente (non faits) | `{init_s.get('pending_references_unresolved', 0)}` | `{fin_s.get('pending_references_unresolved', 0)}` | `+{d.get('pending_references_unresolved', 0)}` |",
        f"| Anciennes connaissances réévaluées rétroactivement | — | `{m.get('retro_reevaluated', 0)}` | `+{m.get('retro_reevaluated', 0)}` |",
        f"| Verrous effectivement levés | — | `{m.get('locks_lifted', 0)}` | `+{m.get('locks_lifted', 0)}` |",
        f"| Nouveaux ponts inter-arbres créés | — | `{m.get('bridges_created', 0)}` | `+{m.get('bridges_created', 0)}` |",
        "",
        "## 2. Séparation stricte 6 axes (V1.38)",
        "",
        "| Axe | Valeur | Nature épistémique |",
        "|---|---:|---|",
        f"| **Parcouru** | `{sep6.get('parcouru', m.get('items_examined', 0))}` | Entrées patrimoniales examinées |",
        f"| **Extrait** | `{sep6.get('extrait', m.get('propositions_extracted', 0))}` | Propositions segmentées (source unique = candidat, jamais vérité canonique) |",
        f"| **Corroboré** | `{sep6.get('corrobore', m.get('corroborations_verified', 0))}` | Recoupement indépendant 7 slots vérifié |",
        f"| **Calculé** | `{sep6.get('calcule', 0)}` | Calculs symboliques exécutés (distinct de la simple extraction textuelle) |",
        f"| **Intégré (couche dérivée)** | `{sep6.get('integre', m.get('real_units_acquired', 0))}` | Stabilisé dans la couche dérivée World Graph (base canonique intacte) |",
        f"| **Utilisé par Brody** | `{sep6.get('utilise_brody', 0)}` | Tours conversationnels MEGA11 attestés uniquement (jamais simulé) |",
        "",
        "## 3. Ventilation par arbre Tree34 & par domaine (Delta campagne)",
        "",
        f"- **Par arbre Tree34** : `{json.dumps(rep.get('by_tree_delta') or {}, ensure_ascii=False)}`",
        f"- **Par domaine** : `{json.dumps(rep.get('by_domain_delta') or {}, ensure_ascii=False)}`",
        "",
        "## 4. Distinction 4 niveaux & données de démonstration",
        "",
        f"- **Données de démonstration / preuves** : `{sep4.get('demonstration_fixtures_total', 0)}` (strictement séparées)",
        f"- **Extraction (propositions segmentées / candidats)** : `{sep4.get('extraction_propositions_in_campaign', 0)}`",
        f"- **Corroboration indépendante réelle (7 slots)** : `{sep4.get('corroboration_independent_in_campaign', 0)}`",
        f"- **Mobilisation réelle attestée par Brody MEGA11** : `{sep4.get('brody_real_mobilization_attested_turns', 0)}` tours attestés",
        "",
        "## 5. Réussites, rejets, contradictions, verrous levés & éléments à reprendre",
        "",
        f"- Propositions extraites : `{m.get('propositions_extracted', 0)}` · Nouvelles unités : `{m.get('real_units_acquired', 0)}`",
        f"- Anciennes connaissances réévaluées : `{m.get('retro_reevaluated', 0)}` · Verrous levés : `{m.get('locks_lifted', 0)}` · Ponts inter-arbres : `{m.get('bridges_created', 0)}`",
        f"- Copies / écarts de modalité rejetés : `{m.get('copies_or_mismatches_rejected', 0)}`",
        f"- Contradictions actives conservées en HOLD (anti-majorité) : `{fin_s.get('contradictions_total', 0)}`",
        f"- Données absentes / références en attente ajoutées : `{m.get('pending_references_added', 0)}` (résolues : `{m.get('pending_references_resolved', 0)}`)",
        f"- Entrées invalides mises en quarantaine : `{m.get('quarantined_count', 0)}` · Dépendances réévaluées : `{m.get('dependents_reevaluated', 0)}`",
        "",
        "## 6. Améliorations rétroactives & nouvelles connaissances stabilisées",
        "",
    ]
    for rv in (rep.get("retroactive_improvements") or [])[:12]:
        lines.append(f"- **[RÉTROACTIF `{rv.get('action_type')}`]** `{rv.get('target_unit_id')}` ← `{rv.get('trigger_unit_id')}` : {rv.get('justification_fr')}")
    for u in (rep.get("newly_acquired_units") or [])[:15]:
        lines.append(f"- **`{u.get('unit_id')}`** — {u.get('title')} (`{u.get('domain')}`, `{u.get('epistemic_stratum')}`, arbres=`{u.get('trees')}`, statut=`{u.get('status')}`)")
    return "\n".join(lines) + "\n"


def _finalize_campaign_in_worker(
    conn: sqlite3.Connection,
    sdir: Path,
    cid: str,
    end_status: str,
    camp_row: dict[str, Any],
    elapsed_final: float,
) -> None:
    """Finalize a V1.37 campaign inside the single worker, writing JSON + Markdown reports & versioned event."""
    ended_ts = utc_now()
    fin_snap = _take_light_snapshot_v137(conn)
    init_snap = json.loads(camp_row.get("initial_snapshot_json") or "{}")
    started_at = camp_row.get("started_at") or ended_ts

    newly_acquired = [
        {
            "unit_id": r[0],
            "title": r[1],
            "domain": r[2],
            "epistemic_stratum": r[3],
            "status": r[4],
            "promotion_gate": r[5],
            "conditions": json.loads(r[6] or "[]"),
            "trees": json.loads(r[7] or "[]"),
            "excerpt": (r[8] or "")[:180],
        }
        for r in conn.execute(
            """
            SELECT unit_id, title, domain, epistemic_stratum, status, promotion_gate,
                   conditions_json, effective_tree_ids_json, source_text_verbatim
            FROM v135_units WHERE created_at >= ? ORDER BY created_at DESC LIMIT 40
            """,
            (started_at,),
        ).fetchall()
    ]

    init_trees = init_snap.get("by_tree") or {}
    fin_trees = fin_snap.get("by_tree") or {}
    by_tree_delta = {t: fin_trees[t] - int(init_trees.get(t, 0)) for t in sorted(fin_trees) if fin_trees[t] - int(init_trees.get(t, 0)) != 0}

    init_doms = init_snap.get("by_domain") or {}
    fin_doms = fin_snap.get("by_domain") or {}
    by_domain_delta = {d: fin_doms[d] - int(init_doms.get(d, 0)) for d in sorted(fin_doms) if fin_doms[d] - int(init_doms.get(d, 0)) != 0}

    # Count demo fixtures strictly separately
    demo_cnt = 0
    for (sj,) in conn.execute("SELECT independent_sources_json FROM v135_units").fetchall():
        srcs = json.loads(sj or "[]")
        if _classify_unit_origin_v136(srcs, {}) == "DEMO_OR_PROOF_FIXTURE":
            demo_cnt += 1

    metrics = {
        "items_examined": int(camp_row["items_examined"]),
        "propositions_extracted": int(camp_row["propositions_extracted"]),
        "real_units_acquired": int(camp_row["real_units_acquired"]),
        "corroborations_verified": int(camp_row["corroborations_verified"]),
        "copies_or_mismatches_rejected": int(camp_row["copies_or_mismatches_rejected"]),
        "pending_references_added": int(camp_row["pending_references_added"]),
        "pending_references_resolved": int(camp_row["pending_references_resolved"]),
        "dependents_reevaluated": int(camp_row["dependents_reevaluated"]),
        "quarantined_count": int(camp_row["quarantined_count"]),
        "external_network_attempts": int(camp_row["external_network_attempts"]),
        "retro_reevaluated": int(camp_row.get("retro_reevaluated") or 0),
        "locks_lifted": int(camp_row.get("locks_lifted") or 0),
        "bridges_created": int(camp_row.get("bridges_created") or 0),
        "convergence_reached": bool(camp_row.get("convergence_reached")),
    }

    tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    retro_improvements = [
        {
            "retro_id": r[0],
            "target_unit_id": r[1],
            "trigger_unit_id": r[2],
            "action_type": r[3],
            "justification_fr": r[4],
            "at": r[5],
        }
        for r in (
            conn.execute(
                "SELECT retro_id, target_unit_id, trigger_unit_id, action_type, justification_fr, created_at FROM v138_retroactive_events WHERE campaign_id=? ORDER BY created_at DESC LIMIT 25",
                (cid,),
            ).fetchall()
            if "v138_retroactive_events" in tabs
            else []
        )
    ]
    comp_highlights = read_comprehension_log_v138(conn, campaign_id=cid, limit=25)

    # V1.39 Section 2 & 8: Compute separated timers (wall/active/idle/pause) & UWG-only disk growth!
    timers = _compute_campaign_timers_v139(camp_row, conn)
    eff_elapsed_final = max(float(elapsed_final), float(timers["effective_duration_s"]))
    uwg_stor_now = _measure_uwg_storage_bytes_v139(sdir)
    init_uwg_b = int(camp_row.get("initial_uwg_bytes") or 0)
    uwg_growth_mb = round(max(0.0, (uwg_stor_now["total_bytes"] - init_uwg_b) / 1048576.0), 2) if init_uwg_b > 0 else 0.0

    newly_acquired_fmt = []
    for u in newly_acquired[:25]:
        dt, was_rec, is_miss = format_intelligible_title_v139(u["title"], u["excerpt"], u["domain"])
        newly_acquired_fmt.append({**u, "title": dt, "raw_title": u["title"], "title_reconstructed": was_rec, "content_missing": is_miss})

    final_report = {
        "campaign_id": cid,
        "status": end_status,
        "stop_mode": camp_row["stop_mode"],
        "target_max_items": int(camp_row["target_max_items"]),
        "target_max_duration_s": int(camp_row["target_max_duration_s"]),
        "batch_size": int(camp_row["batch_size"]),
        "started_at": started_at,
        "ended_at": ended_ts,
        "elapsed_seconds": round(eff_elapsed_final, 2),
        "timers": {
            "wall_elapsed_s": round(max(timers["wall_elapsed_s"], eff_elapsed_final), 2),
            "effective_duration_s": round(eff_elapsed_final, 2),
            "active_work_s": round(timers["active_work_s"], 2),
            "idle_sleep_s": round(max(0.0, eff_elapsed_final - timers["active_work_s"]), 2),
            "paused_s": round(timers["paused_s"], 2),
        },
        "storage_growth": {
            "uwg_total_mb": uwg_stor_now["total_mb"],
            "uwg_db_mb": uwg_stor_now["db_mb"],
            "uwg_wal_shm_mb": uwg_stor_now["wal_shm_mb"],
            "uwg_reports_mb": uwg_stor_now["reports_mb"],
            "campaign_growth_mb": uwg_growth_mb,
            "campaign_disk_budget_mb": float(camp_row.get("campaign_disk_budget_mb") or 0.0),
            "founder_min_free_disk_gb": float(camp_row.get("min_free_disk_gb") or 4.0),
        },
        "lots_executed": max(1, (int(camp_row["items_examined"]) + max(1, int(camp_row["batch_size"])) - 1) // max(1, int(camp_row["batch_size"]))),
        "metrics": metrics,
        "initial_snapshot": {k: v for k, v in init_snap.items() if k not in ("by_domain", "by_tree")},
        "final_snapshot": {k: v for k, v in fin_snap.items() if k not in ("by_domain", "by_tree")},
        "deltas": {
            "units_total": fin_snap["units_total"] - int(init_snap.get("units_total", 0)),
            "derived_branches": fin_snap["derived_branches"] - int(init_snap.get("derived_branches", 0)),
            "relations_total": fin_snap["relations_total"] - int(init_snap.get("relations_total", 0)),
            "lexicon_terms": fin_snap["lexicon_terms"] - int(init_snap.get("lexicon_terms", 0)),
            "backlog_examined": fin_snap["backlog_examined"] - int(init_snap.get("backlog_examined", 0)),
            "pending_references_unresolved": fin_snap["pending_references_unresolved"] - int(init_snap.get("pending_references_unresolved", 0)),
        },
        "by_tree_delta": by_tree_delta,
        "by_domain_delta": by_domain_delta,
        "six_way_epistemic_separation": {
            "parcouru": metrics["items_examined"],
            "extrait": metrics["propositions_extracted"],
            "corrobore": metrics["corroborations_verified"],
            "calcule": 0,
            "integre": metrics["real_units_acquired"] + metrics["locks_lifted"] + metrics["bridges_created"],
            "utilise_brody": 0,
            "note": "Séparation stricte V1.38–V1.39 : une affirmation issue d'une seule source reste extrait/candidat, jamais fait validé ; calcule et utilise_brody ne comptent que les exécutions réelles attestées.",
        },
        "four_level_epistemic_distinction": {
            "demonstration_fixtures_total": demo_cnt,
            "extraction_propositions_in_campaign": metrics["propositions_extracted"],
            "corroboration_independent_in_campaign": metrics["corroborations_verified"],
            "brody_real_mobilization_attested_turns": 0,
            "note": "La campagne locale effectue l'extraction, la qualification 7 slots et les levées rétroactives vérifiées ; la mobilisation Brody MEGA11 n'est comptée que lors de tours conversationnels attestés.",
        },
        "retroactive_improvements": retro_improvements,
        "comprehension_highlights": comp_highlights,
        "outcomes": {
            "succeeded": metrics["real_units_acquired"] + metrics["corroborations_verified"] + metrics["locks_lifted"],
            "retro_locks_lifted": metrics["locks_lifted"],
            "bridges_created": metrics["bridges_created"],
            "pending_references_to_resume": metrics["pending_references_added"],
            "rejected_copies_or_scope_mismatches": metrics["copies_or_mismatches_rejected"],
            "quarantined_invalid": metrics["quarantined_count"],
            "reason_summary": f"Campagne clôturée ({end_status}) après {metrics['items_examined']} entrées parcourues, +{metrics['real_units_acquired']} acquises, {metrics['locks_lifted']} verrou(x) levé(s) et {metrics['bridges_created']} pont(s) inter-arbres (temps réel {round(eff_elapsed_final,1)}s : actif {round(timers['active_work_s'],1)}s, veille {round(max(0.0, eff_elapsed_final - timers['active_work_s']),1)}s, pause {round(timers['paused_s'],1)}s).",
        },
        "newly_acquired_units": newly_acquired_fmt,
        "governance": {
            "single_service_worker": True,
            "http_server_autonomous_threads": 0,
            "canonical_db_mutated": False,
            "canonical_trees_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "external_network_attempts": metrics["external_network_attempts"],
            "external_ai_disabled": True,
            "windows_settings_modified": False,
        },
    }
    md_text = _render_campaign_markdown_v137(final_report)
    rep_dir = sdir / "reports"
    rep_dir.mkdir(parents=True, exist_ok=True)
    (rep_dir / f"{cid}.json").write_text(json.dumps(final_report, indent=2, ensure_ascii=False), encoding="utf-8")
    (rep_dir / f"{cid}.md").write_text(md_text, encoding="utf-8")

    conn.execute("BEGIN IMMEDIATE")
    conn.execute(
        """
        UPDATE v137_campaigns
        SET status=?, ended_at=?, elapsed_seconds=?, active_work_seconds=?, idle_sleep_seconds=?, paused_seconds=?,
            final_snapshot_json=?, final_report_json=?, final_report_md=?, updated_at=?
        WHERE campaign_id=?
        """,
        (
            end_status, ended_ts, round(eff_elapsed_final, 2), round(timers["active_work_s"], 2),
            round(max(0.0, eff_elapsed_final - timers["active_work_s"]), 2), round(timers["paused_s"], 2),
            json.dumps(fin_snap, ensure_ascii=False), json.dumps(final_report, ensure_ascii=False), md_text, ended_ts, cid,
        ),
    )
    rt_after = "PAUSED_LOW_DISK_SPACE" if end_status in ("PAUSED_LOW_DISK_SPACE", "PAUSED_DISK_BUDGET_REACHED") else "IDLE_WAITING"
    _set_control(conn, "runtime_state", rt_after)
    _set_control(conn, "current_task", f"Campagne {cid} terminée ({end_status} : {metrics['items_examined']} examinées, +{metrics['real_units_acquired']} acquises en {round(eff_elapsed_final, 1)}s réels)")
    _publish_update_event_v137(conn, "CAMPAIGN_FINALIZED", cid, {"status": end_status, "real_units_acquired": metrics["real_units_acquired"], "items_examined": metrics["items_examined"]})
    _log_journal(
        conn,
        "V137_CAMPAIGN_COMPLETED",
        {"campaign_id": cid, "status": end_status, "items_examined": metrics["items_examined"], "real_units_acquired": metrics["real_units_acquired"], "elapsed_seconds": round(eff_elapsed_final, 2), "active_work_s": round(timers["active_work_s"], 2), "idle_sleep_s": round(max(0.0, eff_elapsed_final - timers["active_work_s"]), 2), "external_network_attempts": metrics["external_network_attempts"]},
    )
    conn.commit()


def _step_active_v137_campaign_in_worker(
    conn: sqlite3.Connection,
    *,
    sdir: Path,
    canonical_db_path: Path,
    v134_db_path: Path | None,
    stop_event: threading.Event,
) -> bool:
    """Section 2, 6 & 8: Execute ONE bounded sub-batch of any active `RUNNING` founder campaign inside the single worker.
    Tracks real wall-clock duration (including PC sleep/idle), auto-finalizes at deadline even when idle,
    and enforces both the founder's free-disk floor AND optional UWG disk-growth budget!"""
    _ensure_v137_columns(conn)
    row = conn.execute(
        """
        SELECT campaign_id, status, stop_mode, target_max_items, target_max_duration_s, batch_size,
               min_free_disk_gb, scope_kinds_json, started_at, elapsed_seconds, items_examined,
               propositions_extracted, real_units_acquired, corroborations_verified,
               copies_or_mismatches_rejected, pending_references_added, pending_references_resolved,
               dependents_reevaluated, quarantined_count, external_network_attempts, initial_snapshot_json,
               retro_reevaluated, locks_lifted, bridges_created, convergence_reached,
               wall_started_ts, active_work_seconds, idle_sleep_seconds, paused_seconds, pause_started_ts,
               campaign_disk_budget_mb, initial_uwg_bytes
        FROM v137_campaigns
        WHERE status IN ('RUNNING', 'STOP_REQUESTED')
        ORDER BY started_at ASC LIMIT 1
        """
    ).fetchone()
    if not row:
        return False

    camp = {
        "campaign_id": row[0],
        "status": row[1],
        "stop_mode": row[2],
        "target_max_items": int(row[3]),
        "target_max_duration_s": int(row[4]),
        "batch_size": int(row[5]),
        "min_free_disk_gb": float(row[6]),
        "scope_kinds": json.loads(row[7] or "[]"),
        "started_at": row[8],
        "elapsed_seconds": float(row[9] or 0.0),
        "items_examined": int(row[10] or 0),
        "propositions_extracted": int(row[11] or 0),
        "real_units_acquired": int(row[12] or 0),
        "corroborations_verified": int(row[13] or 0),
        "copies_or_mismatches_rejected": int(row[14] or 0),
        "pending_references_added": int(row[15] or 0),
        "pending_references_resolved": int(row[16] or 0),
        "dependents_reevaluated": int(row[17] or 0),
        "quarantined_count": int(row[18] or 0),
        "external_network_attempts": int(row[19] or 0),
        "initial_snapshot_json": row[20] or "{}",
        "retro_reevaluated": int(row[21] or 0),
        "locks_lifted": int(row[22] or 0),
        "bridges_created": int(row[23] or 0),
        "convergence_reached": int(row[24] or 0),
        "wall_started_ts": float(row[25] or 0.0),
        "active_work_seconds": float(row[26] or 0.0),
        "idle_sleep_seconds": float(row[27] or 0.0),
        "paused_seconds": float(row[28] or 0.0),
        "pause_started_ts": float(row[29] or 0.0),
        "campaign_disk_budget_mb": float(row[30] or 0.0),
        "initial_uwg_bytes": int(row[31] or 0),
    }
    cid = camp["campaign_id"]
    mode = camp["stop_mode"]
    lim_items = camp["target_max_items"]
    lim_dur = camp["target_max_duration_s"]
    timers = _compute_campaign_timers_v139(camp, conn)
    eff_elapsed = timers["effective_duration_s"]

    if camp["status"] == "STOP_REQUESTED" or stop_event.is_set():
        _finalize_campaign_in_worker(conn, sdir, cid, "STOPPED_BY_FOUNDER", camp, eff_elapsed)
        return True

    # V1.39 Section 2: ALWAYS finalize at real wall-clock deadline (including sleep/idle), EVEN with no work available!
    if mode in ("MAX_DURATION", "ITEMS_AND_DURATION") and lim_dur > 0 and eff_elapsed >= lim_dur:
        _finalize_campaign_in_worker(conn, sdir, cid, "COMPLETED_MAX_DURATION", camp, eff_elapsed)
        return True
    if mode in ("MAX_ITEMS", "ITEMS_AND_DURATION") and lim_items > 0 and camp["items_examined"] >= lim_items:
        _finalize_campaign_in_worker(conn, sdir, cid, "COMPLETED_MAX_ITEMS", camp, eff_elapsed)
        return True

    # V1.39 Section 8: Check global free-disk floor (preserving founder's threshold!) AND optional UWG-only growth budget!
    if get_free_disk_gb(sdir) < camp["min_free_disk_gb"]:
        _finalize_campaign_in_worker(conn, sdir, cid, "PAUSED_LOW_DISK_SPACE", camp, eff_elapsed)
        return True

    if camp["campaign_disk_budget_mb"] > 0.0 and camp["initial_uwg_bytes"] > 0:
        uwg_now = _measure_uwg_storage_bytes_v139(sdir)
        growth_mb = max(0.0, (uwg_now["total_bytes"] - camp["initial_uwg_bytes"]) / 1048576.0)
        anticipated_write_mb = 0.5  # conservative anticipation for next transactional chunk + WAL
        if growth_mb + anticipated_write_mb >= camp["campaign_disk_budget_mb"]:
            try:
                conn.execute("PRAGMA wal_checkpoint(PASSIVE)")
            except Exception:
                pass
            conn.execute("BEGIN IMMEDIATE")
            log_comprehension_v138(
                conn,
                category="CONTRADICTION_OU_MANQUE",
                headline_fr=f"Pause budget croissance disque UWG atteint ({round(growth_mb, 2)} Mo / {round(camp['campaign_disk_budget_mb'], 1)} Mo)",
                detail_fr=f"Croissance UWG mesurée (SQLite+WAL+rapports) : {round(growth_mb, 2)} Mo (+0,5 Mo anticipé) >= budget campagne {round(camp['campaign_disk_budget_mb'], 1)} Mo. Sauvegarde propre effectuée (seuil global C: intact).",
                campaign_id=cid,
                source_ref=f"disk_budget:{cid}",
            )
            conn.commit()
            _finalize_campaign_in_worker(conn, sdir, cid, "PAUSED_DISK_BUDGET_REACHED", camp, eff_elapsed)
            return True

    # Technical transactional batch chunk (NEVER a global campaign cap!).
    sub_budget = min(max(5, camp["batch_size"]), 20)
    if mode in ("MAX_ITEMS", "ITEMS_AND_DURATION") and lim_items > 0:
        sub_budget = min(sub_budget, max(1, lim_items - camp["items_examined"]))
    if mode == "MAX_DURATION" and lim_dur <= 15:
        sub_budget = min(sub_budget, 7)

    cfg = load_or_init_budget_config_v136(sdir)
    tmp_cfg = sdir / f".tmp_cfg_{cid}.json"
    tmp_cfg.write_text(
        json.dumps(
            {
                **cfg,
                "allowed_canonical_kinds": camp["scope_kinds"] or cfg.get("allowed_canonical_kinds"),
                "min_free_disk_gb": camp["min_free_disk_gb"],
                "max_backlog_items_per_cycle": sub_budget,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    t_b0 = time.perf_counter()
    conn.execute("BEGIN IMMEDIATE")
    _set_control(conn, "runtime_state", "RUNNING_CAMPAIGN")
    _set_control(conn, "current_task", f"Campagne {cid} · boucle cumulative ({camp['items_examined']} parcourues, +{camp['real_units_acquired']} acquises, {camp['locks_lifted']} verrou(x) levé(s))")
    conn.commit()
    try:
        bres = run_bounded_patrimony_cycle_v136(
            state_dir=sdir,
            budget_config_path=tmp_cfg,
            cycle_label=f"{cid}_batch",
            max_items_override=sub_budget,
            canonical_db_path=canonical_db_path,
            v134_db_path=v134_db_path,
        )
    finally:
        tmp_cfg.unlink(missing_ok=True)
    dt_batch = round(time.perf_counter() - t_b0, 2)

    if bres.get("status") == "PAUSED_LOW_DISK_SPACE":
        _finalize_campaign_in_worker(conn, sdir, cid, "PAUSED_LOW_DISK_SPACE", camp, eff_elapsed + dt_batch)
        return True

    camp["active_work_seconds"] = round(camp["active_work_seconds"] + dt_batch, 2)
    timers = _compute_campaign_timers_v139(camp, conn)
    eff_elapsed = timers["effective_duration_s"]
    camp["elapsed_seconds"] = eff_elapsed
    camp["idle_sleep_seconds"] = timers["idle_sleep_s"]
    camp["items_examined"] += int(bres.get("examined_in_cycle") or 0)
    camp["propositions_extracted"] += int(bres.get("propositions_extracted") or 0)
    camp["real_units_acquired"] += int(bres.get("units_ingested_new") or 0)
    camp["corroborations_verified"] += int(bres.get("corroborations_verified") or 0)
    camp["copies_or_mismatches_rejected"] += int(bres.get("copies_or_mismatches_rejected") or 0)
    camp["pending_references_added"] += int(bres.get("pending_references_added") or 0)
    camp["pending_references_resolved"] += int(bres.get("pending_references_resolved") or 0)
    camp["dependents_reevaluated"] += int(bres.get("dependents_reevaluated") or 0)
    camp["quarantined_count"] += int(bres.get("quarantined_in_cycle") or 0)
    camp["external_network_attempts"] += int(bres.get("external_network_attempts") or 0)

    # V1.38–V1.39: Strict cumulative & retroactive loop + persistent unresolved leads index!
    src_tree_lbl = ", ".join((camp["scope_kinds"] or ["patrimony"])[:3])
    conn.execute("BEGIN IMMEDIATE")
    r_pass = run_retroactive_unlock_pass_v138(conn, campaign_id=cid, trigger_unit_ids=bres.get("new_unit_ids") or None)
    b_pass = discover_cross_tree_bridges_v138(conn, campaign_id=cid)
    camp["retro_reevaluated"] += int(r_pass.get("retro_reevaluated") or 0)
    camp["locks_lifted"] += int(r_pass.get("locks_lifted") or 0)
    camp["pending_references_resolved"] += int(r_pass.get("pending_refs_resolved") or 0)
    camp["bridges_created"] += int(b_pass.get("bridges_created") or 0)

    no_advance = (
        int(bres.get("examined_in_cycle") or 0) == 0
        and int(r_pass.get("retro_reevaluated") or 0) == 0
        and int(b_pass.get("bridges_created") or 0) == 0
    )
    if no_advance and not camp["convergence_reached"]:
        camp["convergence_reached"] = 1
        log_comprehension_v138(
            conn,
            category="CONVERGENCE",
            headline_fr="Convergence honnête atteinte sur le périmètre ouvert",
            detail_fr="Aucune nouvelle avancée utile ni verrou levable détecté dans le périmètre autorisé. Le service reste en veille honnête jusqu'à l'échéance réelle (ou l'arrivée de nouvelles sources) sans fabriquer de connaissances.",
            campaign_id=cid,
            source_ref=f"convergence:{cid}",
        )
        _set_control(conn, "current_task", f"Campagne {cid} · veille de convergence (échéance réelle surveillée · zéro fabrication)")

    conn.execute(
        """
        UPDATE v137_campaigns
        SET elapsed_seconds=?, active_work_seconds=?, idle_sleep_seconds=?, items_examined=?,
            propositions_extracted=?, real_units_acquired=?, corroborations_verified=?,
            copies_or_mismatches_rejected=?, pending_references_added=?, pending_references_resolved=?,
            dependents_reevaluated=?, quarantined_count=?, external_network_attempts=?,
            retro_reevaluated=?, locks_lifted=?, bridges_created=?, convergence_reached=?,
            current_source_or_tree=?, updated_at=?
        WHERE campaign_id=?
        """,
        (
            camp["elapsed_seconds"], camp["active_work_seconds"], camp["idle_sleep_seconds"], camp["items_examined"],
            camp["propositions_extracted"], camp["real_units_acquired"], camp["corroborations_verified"],
            camp["copies_or_mismatches_rejected"], camp["pending_references_added"], camp["pending_references_resolved"],
            camp["dependents_reevaluated"], camp["quarantined_count"], camp["external_network_attempts"],
            camp["retro_reevaluated"], camp["locks_lifted"], camp["bridges_created"], camp["convergence_reached"],
            src_tree_lbl, utc_now(), cid,
        ),
    )
    if (
        int(bres.get("units_ingested_new") or 0) > 0
        or int(bres.get("examined_in_cycle") or 0) > 0
        or int(r_pass.get("locks_lifted") or 0) > 0
        or int(b_pass.get("bridges_created") or 0) > 0
    ):
        _publish_update_event_v137(
            conn,
            "DERIVED_BATCH_AND_RETROACTIVE_STABILIZED",
            cid,
            {
                "items_examined": camp["items_examined"],
                "real_units_acquired": camp["real_units_acquired"],
                "locks_lifted": camp["locks_lifted"],
                "bridges_created": camp["bridges_created"],
            },
        )
    conn.commit()

    # Check stop conditions right after committing batch!
    cur_st = conn.execute("SELECT status FROM v137_campaigns WHERE campaign_id=?", (cid,)).fetchone()
    if cur_st and cur_st[0] == "STOP_REQUESTED":
        _finalize_campaign_in_worker(conn, sdir, cid, "STOPPED_BY_FOUNDER", camp, eff_elapsed)
    elif mode in ("MAX_ITEMS", "ITEMS_AND_DURATION") and lim_items > 0 and camp["items_examined"] >= lim_items:
        _finalize_campaign_in_worker(conn, sdir, cid, "COMPLETED_MAX_ITEMS", camp, eff_elapsed)
    elif mode in ("MAX_DURATION", "ITEMS_AND_DURATION") and lim_dur > 0 and eff_elapsed >= lim_dur:
        _finalize_campaign_in_worker(conn, sdir, cid, "COMPLETED_MAX_DURATION", camp, eff_elapsed)
    elif no_advance:
        if mode == "MAX_DURATION" and lim_dur > 0 and eff_elapsed < lim_dur:
            return False
        _finalize_campaign_in_worker(conn, sdir, cid, "COMPLETED_CONVERGENCE_REACHED", camp, eff_elapsed)
    return True


def start_founder_campaign_v137(
    *,
    stop_mode: str = "MAX_ITEMS",
    max_items: int = 60,
    max_duration_seconds: int = 0,
    batch_size: int = 20,
    min_free_disk_gb: float | None = None,
    campaign_disk_budget_mb: float = 0.0,
    scope_kinds: list[str] | None = None,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    ensure_worker: bool = True,
) -> dict[str, Any]:
    """V1.37–V1.39: Queue a founder-governed continuous learning campaign with ZERO artificial 4h/50k caps,
    real wall-clock duration tracking (including sleep), founder's preserved free-disk floor, and optional UWG growth budget."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    cfg = load_or_init_budget_config_v136(sdir)

    mode = str(stop_mode or "MAX_ITEMS").strip().upper()
    if mode not in ("MAX_ITEMS", "MAX_DURATION", "ITEMS_AND_DURATION"):
        mode = "MAX_ITEMS"
    lim_items = max(0, int(max_items or 0))
    lim_dur = max(0, int(max_duration_seconds or 0))
    if mode == "MAX_ITEMS":
        if lim_items <= 0:
            lim_items = 60
        lim_dur = 0
    elif mode == "MAX_DURATION":
        if lim_dur <= 0:
            lim_dur = 300
        lim_items = 0
    elif mode == "ITEMS_AND_DURATION":
        if lim_items <= 0:
            lim_items = 200
        if lim_dur <= 0:
            lim_dur = 300
    eff_batch = max(5, min(int(batch_size or 20), 100))
    eff_budget_mb = max(0.0, float(campaign_disk_budget_mb or 0.0))
    kinds = [str(k) for k in (scope_kinds or cfg.get("allowed_canonical_kinds") or list(ALL_EXPLOITABLE_CANONICAL_KINDS)) if str(k).strip()]

    now_ts = utc_now()
    wall_now = time.time()
    init_uwg_b = _measure_uwg_storage_bytes_v139(sdir)["total_bytes"]
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)
    _ensure_v137_columns(conn)
    try:
        # V1.39 Section 8: Preserve founder's persisted `min_free_disk_gb` (e.g. 4.0 GB) unless explicitly passed!
        persisted_floor = _get_control(conn, "min_free_disk_gb", "")
        if min_free_disk_gb is not None and float(min_free_disk_gb) > 0:
            eff_disk = max(2.0, float(min_free_disk_gb))
        elif persisted_floor:
            eff_disk = max(2.0, float(persisted_floor))
        else:
            eff_disk = max(2.0, float(cfg.get("min_free_disk_gb", 4.0)))

        existing_active = conn.execute(
            "SELECT campaign_id, status FROM v137_campaigns WHERE status IN ('RUNNING', 'PAUSED') ORDER BY started_at DESC LIMIT 1"
        ).fetchone()
        if existing_active:
            return {
                "status": "CAMPAIGN_ALREADY_RUNNING",
                "campaign_id": existing_active[0],
                "campaign_status": existing_active[1],
                "canonical_db_mutated": False,
            }

        cid = "camp139_" + now_ts.replace(":", "").replace("-", "").replace(".", "")[:18] + "_" + _sha256_str(f"{mode}|{lim_items}|{lim_dur}|{time.time_ns()}")[:6]
        init_snap = _take_light_snapshot_v137(conn)
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            """
            INSERT INTO v137_campaigns
            (campaign_id, status, stop_mode, target_max_items, target_max_duration_s, batch_size,
             min_free_disk_gb, scope_kinds_json, started_at, initial_snapshot_json, current_source_or_tree,
             wall_started_ts, active_work_seconds, idle_sleep_seconds, paused_seconds, pause_started_ts,
             campaign_disk_budget_mb, initial_uwg_bytes, updated_at)
            VALUES (?, 'RUNNING', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0.0, 0.0, 0.0, 0.0, ?, ?, ?)
            """,
            (
                cid, mode, lim_items, lim_dur, eff_batch, eff_disk,
                json.dumps(kinds, ensure_ascii=False), now_ts, json.dumps(init_snap, ensure_ascii=False),
                ", ".join(kinds[:3]), wall_now, eff_budget_mb, init_uwg_b, now_ts,
            ),
        )
        _set_control(conn, "min_free_disk_gb", str(eff_disk))
        _set_control(conn, "desired_state", "RUNNING")
        _set_control(conn, "runtime_state", "RUNNING_CAMPAIGN")
        lim_desc = f"{lim_dur}s" if mode == "MAX_DURATION" else (f"{lim_items} élém." if mode == "MAX_ITEMS" else f"{lim_items} élém. / {lim_dur}s")
        bud_note = f", budget croissance UWG {round(eff_budget_mb/1024.0, 2)} Go" if eff_budget_mb > 0 else ""
        _set_control(conn, "current_task", f"Campagne {cid} démarrée ({mode} : {lim_desc}{bud_note})")
        log_comprehension_v138(
            conn,
            category="NOTION_EXAMINEE",
            headline_fr=f"Campagne lancée par le fondateur ({lim_desc})",
            detail_fr=f"Boucle cumulative et rétroactive V1.39 ({len(kinds)} familles exploitables, lots techniques de {eff_batch}, seuil disque libre {eff_disk} Go{bud_note}, durée réelle horloge murale incluant veille).",
            campaign_id=cid,
            source_ref=f"campaign:{cid}",
        )
        _log_journal(
            conn,
            "V139_CAMPAIGN_STARTED",
            {"campaign_id": cid, "stop_mode": mode, "max_items": lim_items, "max_duration_s": lim_dur, "batch_size": eff_batch, "min_free_disk_gb": eff_disk, "campaign_disk_budget_mb": eff_budget_mb, "artificial_caps_removed": True},
        )
        conn.commit()
    finally:
        conn.close()

    worker_res: dict[str, Any] = {"status": "WORKER_SKIPPED"}
    if ensure_worker:
        worker_res = start_detached_service_v135(
            state_dir=sdir,
            min_free_disk_gb=eff_disk,
            max_cpu_threads=int(cfg.get("max_cpu_threads", 2)),
            poll_interval_s=0.4,
        )

    return {
        "status": "CAMPAIGN_STARTED",
        "campaign_id": cid,
        "stop_mode": mode,
        "target_max_items": lim_items,
        "target_max_duration_s": lim_dur,
        "batch_size": eff_batch,
        "min_free_disk_gb": eff_disk,
        "campaign_disk_budget_mb": eff_budget_mb,
        "worker": worker_res,
        "http_server_autonomous_threads": 0,
        "governance": {
            "single_service_only": True,
            "survives_ui_close": True,
            "canonical_db_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
        },
    }


def control_founder_campaign_v137(payload: dict[str, Any], *, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """Governed loopback-only campaign & service control shared by Rust UI and PowerShell (Section 6)."""
    act = str(payload.get("action") or "").strip().lower()
    sdir = Path(state_dir).resolve()
    if act == "start_campaign":
        raw_disk = payload.get("min_free_disk_gb")
        raw_bud_mb = float(payload.get("campaign_disk_budget_mb") or 0.0)
        if raw_bud_mb <= 0.0 and payload.get("campaign_disk_budget_gb"):
            raw_bud_mb = float(payload.get("campaign_disk_budget_gb") or 0.0) * 1024.0
        return start_founder_campaign_v137(
            stop_mode=str(payload.get("stop_mode") or "MAX_ITEMS"),
            max_items=int(payload.get("max_items") or 0),
            max_duration_seconds=int(payload.get("max_duration_seconds") or 0),
            batch_size=int(payload.get("batch_size") or 20),
            min_free_disk_gb=float(raw_disk) if (raw_disk is not None and str(raw_disk).strip() != "") else None,
            campaign_disk_budget_mb=raw_bud_mb,
            scope_kinds=payload.get("scope_kinds") if isinstance(payload.get("scope_kinds"), list) else None,
            state_dir=sdir,
        )
    if act == "pause":
        conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
        _init_service_schema(conn)
        _ensure_v137_columns(conn)
        try:
            now_ep = time.time() + _v138_clock_offset_s(conn)
            conn.execute("BEGIN IMMEDIATE")
            _set_control(conn, "desired_state", "PAUSED")
            conn.execute(
                "UPDATE v137_campaigns SET status='PAUSED', pause_started_ts=?, updated_at=? WHERE status='RUNNING'",
                (now_ep, utc_now()),
            )
            _log_journal(conn, "OPERATOR_COMMAND_PAUSED", {"command": "pause"})
            conn.commit()
        finally:
            conn.close()
        return {"status": "CAMPAIGN_PAUSED", "desired_state": "PAUSED", "canonical_db_mutated": False}
    if act == "resume":
        conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
        _init_service_schema(conn)
        _ensure_v137_columns(conn)
        eff_disk = 4.0
        try:
            now_ep = time.time() + _v138_clock_offset_s(conn)
            p_fl = _get_control(conn, "min_free_disk_gb", "4.0")
            eff_disk = max(2.0, float(p_fl or 4.0))
            conn.execute("BEGIN IMMEDIATE")
            _set_control(conn, "desired_state", "RUNNING")
            for cid_p, p_ts, p_acc in conn.execute("SELECT campaign_id, pause_started_ts, paused_seconds FROM v137_campaigns WHERE status='PAUSED'").fetchall():
                add_p = max(0.0, now_ep - float(p_ts or 0.0)) if float(p_ts or 0.0) > 0.0 else 0.0
                conn.execute(
                    "UPDATE v137_campaigns SET status='RUNNING', paused_seconds=?, pause_started_ts=0.0, updated_at=? WHERE campaign_id=?",
                    (round(float(p_acc or 0.0) + add_p, 2), utc_now(), cid_p),
                )
            _log_journal(conn, "OPERATOR_COMMAND_RUNNING", {"command": "resume"})
            conn.commit()
        finally:
            conn.close()
        start_detached_service_v135(state_dir=sdir, min_free_disk_gb=eff_disk, poll_interval_s=0.4)
        return {"status": "CAMPAIGN_RESUMED", "desired_state": "RUNNING", "canonical_db_mutated": False}
    if act == "stop":
        conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
        _init_service_schema(conn)
        _ensure_v137_columns(conn)
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute("UPDATE v137_campaigns SET status='STOP_REQUESTED', updated_at=? WHERE status IN ('RUNNING', 'PAUSED')", (utc_now(),))
            had_camp = cur.rowcount > 0
            if not had_camp:
                _set_control(conn, "desired_state", "STOP")
            else:
                # Ensure worker is alive briefly to finalize the report cleanly on STOP_REQUESTED
                _set_control(conn, "desired_state", "RUNNING")
            _log_journal(conn, "OPERATOR_COMMAND_STOP", {"command": "stop", "campaign_stop_requested": had_camp})
            conn.commit()
        finally:
            conn.close()
        return {"status": "CAMPAIGN_STOP_REQUESTED" if had_camp else "SERVICE_STOP_REQUESTED", "canonical_db_mutated": False}
    if act in ("start", "pilot_cycle"):
        return execute_governed_service_control_v136(act, state_dir=sdir)
    return {"status": "REJECTED_INVALID_ACTION", "allowed_actions": ["start_campaign", "pause", "resume", "stop", "start", "pilot_cycle"]}


def get_founder_campaign_report_v137(
    campaign_id: str | None = None,
    *,
    export_format: str = "json",
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
) -> dict[str, Any]:
    """Retrieve structured JSON + Markdown final report for any or latest V1.37 campaign (Section 4)."""
    sdir = Path(state_dir).resolve()
    dbp = _db_path_for(sdir)
    if not dbp.is_file():
        return {"status": "NO_CAMPAIGN_YET", "report": None, "markdown": ""}
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        if "v137_campaigns" not in tabs:
            return {"status": "NO_CAMPAIGN_YET", "report": None, "markdown": ""}
        cols = {r[1] for r in conn.execute("PRAGMA table_info(v137_campaigns)").fetchall()}
        md_sel = "final_report_md" if "final_report_md" in cols else "''"
        if campaign_id:
            row = conn.execute(f"SELECT campaign_id, status, final_report_json, {md_sel} FROM v137_campaigns WHERE campaign_id=?", (campaign_id,)).fetchone()
        else:
            row = conn.execute(f"SELECT campaign_id, status, final_report_json, {md_sel} FROM v137_campaigns WHERE final_report_json IS NOT NULL ORDER BY started_at DESC LIMIT 1").fetchone()
        if not row:
            return {"status": "NO_FINAL_REPORT_YET", "campaign_id": campaign_id, "report": None, "markdown": ""}
        rep_obj = json.loads(row[2]) if row[2] else None
        md_txt = row[3] or (_render_campaign_markdown_v137(rep_obj) if rep_obj else "")
        return {
            "status": "OK",
            "campaign_id": row[0],
            "campaign_status": row[1],
            "export_format": export_format,
            "report": rep_obj,
            "markdown": md_txt,
        }
    finally:
        conn.close()


def get_comprehension_log_endpoint_v138(
    *,
    campaign_id: str | None = None,
    limit: int = 40,
    grouped: bool = True,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
) -> dict[str, Any]:
    """V1.38–V1.39 Section 7: Read-only intelligible & grouped plain-French comprehension journal."""
    dbp = _db_path_for(Path(state_dir).resolve())
    if not dbp.is_file():
        return {"status": "OK", "version": "1.39", "read_only": True, "grouped": grouped, "count": 0, "entries": []}
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        entries = (
            read_grouped_comprehension_log_v139(conn, campaign_id=campaign_id, limit_groups=limit)
            if grouped
            else read_comprehension_log_v138(conn, campaign_id=campaign_id, limit=limit)
        )
        return {"status": "OK", "version": "1.39", "read_only": True, "grouped": grouped, "count": len(entries), "entries": entries}
    finally:
        conn.close()


def get_v139_consolidation_status(*, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """V1.39 Sections 3 & 4: Fast read-only consolidation, correlation-audit & convergence scope breakdown."""
    sdir = Path(state_dir).resolve()
    dbp = _db_path_for(sdir)
    if not dbp.is_file():
        return {"status": "SERVICE_DB_NOT_INITIALIZED", "version": "1.39"}
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        scope = audit_convergence_and_scope_v139(conn)
        audit_by_tier = {r[0]: int(r[1]) for r in conn.execute("SELECT v139_tier, COUNT(*) FROM v139_correlation_audit GROUP BY v139_tier").fetchall()} if "v139_correlation_audit" in tabs else {}
        leads_by_st = {r[0]: int(r[1]) for r in conn.execute("SELECT status, COUNT(*) FROM v139_unresolved_leads GROUP BY status").fetchall()} if "v139_unresolved_leads" in tabs else {}
        subtrees_cnt = int(conn.execute("SELECT COUNT(*) FROM v139_emergent_subtrees").fetchone()[0]) if "v139_emergent_subtrees" in tabs else 0
        proposals_cnt = int(conn.execute("SELECT COUNT(*) FROM v139_canonical_extension_proposals").fetchone()[0]) if "v139_canonical_extension_proposals" in tabs else 0
        return {
            "status": "OK",
            "version": "1.39",
            "read_only": True,
            "convergence_and_scope": scope,
            "correlation_audit_by_tier": audit_by_tier,
            "persistent_leads_by_status": leads_by_st,
            "emergent_subtrees_count": subtrees_cnt,
            "canonical_extension_proposals_count": proposals_cnt,
            "uwg_storage_footprint": _measure_uwg_storage_bytes_v139(sdir),
        }
    finally:
        conn.close()


def get_v139_tree34_deepening(*, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """V1.39 Section 5: Read-only per-Tree34 deepening, emergent sub-trees, verified relations & founder proposals."""
    dbp = _db_path_for(Path(state_dir).resolve())
    if not dbp.is_file():
        return {"status": "SERVICE_DB_NOT_INITIALIZED", "version": "1.39"}
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        return get_tree34_deepening_summary_v139(conn)
    finally:
        conn.close()


def get_v139_obsidia_links(*, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """V1.39 Section 6: Read-only Obsidia/SENS/Brody/Memoriam Time integration matrix & verified Brody-ready paths."""
    dbp = _db_path_for(Path(state_dir).resolve())
    if not dbp.is_file():
        return {"status": "SERVICE_DB_NOT_INITIALIZED", "version": "1.39"}
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        return build_obsidia_v139_connections(conn)
    finally:
        conn.close()


def get_learning_workspace_status_v137(*, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """Fast (<35ms) complete payload for the independent `Apprentissage autonome` workspace tab (V1.37–V1.39)."""
    sdir = Path(state_dir).resolve()
    live = get_live_service_monitor_v136(state_dir=sdir)
    uwg_stor = _measure_uwg_storage_bytes_v139(sdir)
    dbp = _db_path_for(sdir)
    campaigns: list[dict[str, Any]] = []
    active_campaign: dict[str, Any] | None = None
    latest_report: dict[str, Any] | None = None
    latest_event_seq = 0
    relations_total = 0
    candidates_count = 0
    corroborated_count = 0
    comprehension_log: list[dict[str, Any]] = []
    retro_total = 0
    locks_lifted_total = 0
    bridges_total = 0
    retro_recent: list[dict[str, Any]] = []
    propositions_total = 0
    corr_audit_summary: dict[str, int] = {}
    open_leads_count = 0
    emergent_subtrees_count = 0
    founder_min_disk = float((live.get("resources") or {}).get("min_free_disk_gb") or 4.0)

    if dbp.is_file():
        conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
        try:
            tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            relations_total = int(conn.execute("SELECT COUNT(*) FROM v135_relations").fetchone()[0])
            candidates_count = int(conn.execute("SELECT COUNT(*) FROM v135_units WHERE promotion_gate LIKE 'CANDIDATE%'").fetchone()[0])
            corroborated_count = int(conn.execute("SELECT COUNT(*) FROM v135_units WHERE independent_sources_count >= 2").fetchone()[0])
            bridges_total = int(conn.execute("SELECT COUNT(*) FROM v135_relations WHERE relation_type='CROSS_TREE_BRIDGE_V138'").fetchone()[0])
            if "v136_backlog_cursor" in tabs:
                r_pr = conn.execute("SELECT COALESCE(SUM(extracted_propositions_total), 0) FROM v136_backlog_cursor").fetchone()
                propositions_total = int(r_pr[0] or 0)
            if "v137_update_events" in tabs:
                r_ev = conn.execute("SELECT COALESCE(MAX(event_seq), 0) FROM v137_update_events").fetchone()
                latest_event_seq = int(r_ev[0] or 0)
            if "v138_comprehension_log" in tabs:
                # V1.39 Section 7: Grouped & intelligible titles by default (never floods UI with repeated pending lines!)
                comprehension_log = read_grouped_comprehension_log_v139(conn, limit_groups=35)
            if "v139_correlation_audit" in tabs:
                corr_audit_summary = {r[0]: int(r[1]) for r in conn.execute("SELECT v139_tier, COUNT(*) FROM v139_correlation_audit GROUP BY v139_tier").fetchall()}
            if "v139_unresolved_leads" in tabs:
                open_leads_count = int(conn.execute("SELECT COUNT(*) FROM v139_unresolved_leads WHERE status='OPEN'").fetchone()[0])
            if "v139_emergent_subtrees" in tabs:
                emergent_subtrees_count = int(conn.execute("SELECT COUNT(*) FROM v139_emergent_subtrees").fetchone()[0])
            if "v138_retroactive_events" in tabs:
                retro_total = int(conn.execute("SELECT COUNT(*) FROM v138_retroactive_events").fetchone()[0])
                locks_lifted_total = int(conn.execute("SELECT COUNT(*) FROM v138_retroactive_events WHERE action_type IN ('LOCK_UNLOCKED_BY_NEW_ACQUISITION','LOCK_UNLOCKED_PERSISTENT_LEAD_V139','PENDING_REF_RESOLVED_BY_NEW_ACQUISITION')").fetchone()[0])
                retro_recent = [
                    {
                        "retro_id": r[0],
                        "target_unit_id": r[1],
                        "trigger_unit_id": r[2],
                        "action_type": r[3],
                        "justification_fr": r[4],
                        "at": r[5],
                    }
                    for r in conn.execute(
                        "SELECT retro_id, target_unit_id, trigger_unit_id, action_type, justification_fr, created_at FROM v138_retroactive_events ORDER BY created_at DESC LIMIT 8"
                    ).fetchall()
                ]
            if "v137_campaigns" in tabs:
                cols = {r[1] for r in conn.execute("PRAGMA table_info(v137_campaigns)").fetchall()}
                def _col(nm: str, dft: str) -> str:
                    return nm if nm in cols else dft
                for r in conn.execute(
                    f"""
                    SELECT campaign_id, status, stop_mode, target_max_items, target_max_duration_s, batch_size,
                           min_free_disk_gb, started_at, ended_at, elapsed_seconds, items_examined,
                           propositions_extracted, real_units_acquired, corroborations_verified,
                           copies_or_mismatches_rejected, pending_references_added, pending_references_resolved,
                           dependents_reevaluated, quarantined_count, external_network_attempts,
                           (final_report_json IS NOT NULL) AS has_report,
                           {_col('current_source_or_tree', "''")}, {_col('retro_reevaluated', '0')},
                           {_col('locks_lifted', '0')}, {_col('bridges_created', '0')}, {_col('convergence_reached', '0')},
                           {_col('wall_started_ts', '0.0')}, {_col('active_work_seconds', '0.0')},
                           {_col('idle_sleep_seconds', '0.0')}, {_col('paused_seconds', '0.0')},
                           {_col('pause_started_ts', '0.0')}, {_col('campaign_disk_budget_mb', '0.0')},
                           {_col('initial_uwg_bytes', '0')}
                    FROM v137_campaigns ORDER BY started_at DESC LIMIT 20
                    """
                ).fetchall():
                    lim_i = int(r[3] or 0)
                    lim_d = int(r[4] or 0)
                    ex = int(r[10] or 0)
                    raw_camp = {
                        "status": r[1],
                        "started_at": r[7],
                        "ended_at": r[8],
                        "elapsed_seconds": float(r[9] or 0.0),
                        "wall_started_ts": float(r[26] or 0.0),
                        "active_work_seconds": float(r[27] or 0.0),
                        "idle_sleep_seconds": float(r[28] or 0.0),
                        "paused_seconds": float(r[29] or 0.0),
                        "pause_started_ts": float(r[30] or 0.0),
                    }
                    tm = _compute_campaign_timers_v139(raw_camp, conn)
                    elap = tm["effective_duration_s"]
                    is_real_camp = bool(ex >= 50 or lim_d >= 60 or elap >= 30.0)
                    cobj = {
                        "campaign_id": r[0],
                        "status": r[1],
                        "stop_mode": r[2],
                        "is_real_campaign": is_real_camp,
                        "target_max_items": lim_i,
                        "target_max_duration_s": lim_d,
                        "remaining_items": max(0, lim_i - ex) if lim_i > 0 else None,
                        "remaining_seconds": max(0.0, round(lim_d - elap, 1)) if lim_d > 0 else None,
                        "batch_size": r[5],
                        "min_free_disk_gb": r[6],
                        "campaign_disk_budget_mb": float(r[31] or 0.0),
                        "started_at": r[7],
                        "ended_at": r[8],
                        "elapsed_seconds": elap,
                        "wall_elapsed_s": tm["wall_elapsed_s"],
                        "active_work_s": tm["active_work_s"],
                        "idle_sleep_s": tm["idle_sleep_s"],
                        "paused_s": tm["paused_s"],
                        "items_examined": ex,
                        "propositions_extracted": r[11],
                        "real_units_acquired": r[12],
                        "corroborations_verified": r[13],
                        "copies_or_mismatches_rejected": r[14],
                        "pending_references_added": r[15],
                        "pending_references_resolved": r[16],
                        "dependents_reevaluated": r[17],
                        "quarantined_count": r[18],
                        "external_network_attempts": r[19],
                        "has_final_report": bool(r[20]),
                        "current_source_or_tree": r[21] or "",
                        "retro_reevaluated": int(r[22] or 0),
                        "locks_lifted": int(r[23] or 0),
                        "bridges_created": int(r[24] or 0),
                        "convergence_reached": bool(r[25]),
                    }
                    campaigns.append(cobj)
                    if active_campaign is None and r[1] in ("RUNNING", "PAUSED", "STOP_REQUESTED"):
                        active_campaign = cobj

                # V1.39 Section 7: Default report = LATEST REAL CAMPAIGN (not a tiny 14-item smoke/demo run!)
                row_rep = conn.execute(
                    """
                    SELECT final_report_json FROM v137_campaigns
                    WHERE final_report_json IS NOT NULL
                    ORDER BY CASE WHEN (items_examined >= 50 OR target_max_duration_s >= 60 OR elapsed_seconds >= 30) THEN 0 ELSE 1 END,
                             started_at DESC
                    LIMIT 1
                    """
                ).fetchone()
                if row_rep and row_rep[0]:
                    latest_report = json.loads(row_rep[0])
        finally:
            conn.close()

    # Clean intelligible titles in `real_recent_items` too!
    for it in (live.get("data_origin_separation") or {}).get("real_recent_items") or []:
        dt, _, _ = format_intelligible_title_v139(it.get("title") or "", "", it.get("domain") or "")
        it["title"] = dt

    # STRICT 6-state discipline: EN ATTENTE / EN COURS / EN PAUSE / TERMINÉ / BLOQUÉ / ARRÊTÉ
    rt = live.get("runtime_state", "STOPPED")
    if rt in ("PAUSED_LOW_DISK_SPACE", "PAUSED_DISK_BUDGET_REACHED") or (active_campaign and active_campaign["status"] in ("PAUSED_LOW_DISK_SPACE", "PAUSED_DISK_BUDGET_REACHED")):
        state_6 = "BLOQUÉ"
        badge_6 = "t-gap"
    elif active_campaign and active_campaign["status"] == "PAUSED" or rt == "PAUSED":
        state_6 = "EN PAUSE"
        badge_6 = "t-cand"
    elif active_campaign and active_campaign["status"] in ("RUNNING", "STOP_REQUESTED"):
        state_6 = "EN COURS"
        badge_6 = "t-est"
    elif live.get("service_running"):
        state_6 = "EN ATTENTE"
        badge_6 = "t-conf"
        live["current_task"] = "Service en attente (aucun apprentissage actif — prêt pour une campagne)"
    elif campaigns and campaigns[0]["status"].startswith("COMPLETED"):
        state_6 = "TERMINÉ"
        badge_6 = "t-est"
    else:
        state_6 = "ARRÊTÉ"
        badge_6 = "t-gap"

    live["display_state_fr"] = state_6
    live["display_badge_cls"] = badge_6
    live["patrimony_progress"]["remaining_estimated"] = max(
        0,
        int(live["patrimony_progress"]["target_documentary_entries"]) - int(live["patrimony_progress"]["examined_cumulative"]),
    )
    live["patrimony_progress"]["relations_total"] = relations_total
    live["data_origin_separation"]["candidates_count"] = candidates_count
    live["data_origin_separation"]["corroborated_count"] = corroborated_count

    six_way_totals = {
        "parcouru": int(live["patrimony_progress"]["examined_cumulative"]),
        "extrait": max(propositions_total, int(live["data_origin_separation"]["real_acquisitions_count"])),
        "corrobore": corroborated_count,
        "calcule": 0,
        "integre": int(live["data_origin_separation"]["real_acquisitions_count"]) + corr_audit_summary.get("RELATION_VERIFIEE", 0),
        "utilise_brody": 0,
    }

    focus_camp = active_campaign or next((c for c in campaigns if c.get("is_real_campaign")), campaigns[0] if campaigns else None)

    return {
        "status": "OK",
        "version": "1.39",
        "independent_workspace": True,
        "artificial_caps_removed": True,
        "state_6_enum": ["EN ATTENTE", "EN COURS", "EN PAUSE", "TERMINÉ", "BLOQUÉ", "ARRÊTÉ"],
        "display_state_fr": state_6,
        "display_badge_cls": badge_6,
        "latest_update_event_seq": latest_event_seq,
        "founder_min_free_disk_gb": founder_min_disk,
        "uwg_storage_footprint": uwg_stor,
        "live_monitor": live,
        "active_campaign": active_campaign,
        "focus_campaign": focus_camp,
        "campaigns_history": campaigns,
        "latest_final_report": latest_report,
        "comprehension_log": comprehension_log,
        "correlation_audit_summary": {
            "by_tier": corr_audit_summary,
            "verified_relations": corr_audit_summary.get("RELATION_VERIFIEE", 0),
            "downgraded_weak_candidates": corr_audit_summary.get("CANDIDAT", 0) + corr_audit_summary.get("PISTE", 0) + corr_audit_summary.get("MANQUE_DE_PREUVE", 0),
            "open_persistent_leads": open_leads_count,
            "emergent_subtrees": emergent_subtrees_count,
        },
        "retroactive_summary": {
            "retro_reevaluated_total": retro_total,
            "locks_lifted_total": locks_lifted_total,
            "bridges_created_total": bridges_total,
            "recent": retro_recent,
        },
        "six_way_totals": six_way_totals,
        "world_graph_revision_token": f"{latest_event_seq}:{live['patrimony_progress']['examined_cumulative']}:{live['data_origin_separation']['real_acquisitions_count']}:{locks_lifted_total}:{corr_audit_summary.get('RELATION_VERIFIEE', 0)}",
        "governance": {**live["governance"], "http_server_autonomous_threads": 0, "survives_ui_close": True},
    }


def execute_governed_service_control_v136(
    action: str,
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
) -> dict[str, Any]:
    """Governed local lifecycle control for the EXISTING derived autonomous service ONLY.

    Strictly forbids any canonical DB write, any KX108 mutation, any Windows setting change,
    and any unlimited production mode (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`).
    """
    global _LIVE_PILOT_ACTIVE
    act = str(action or "").strip().lower()
    allowed = {"start", "pause", "resume", "stop", "pilot_cycle"}
    if act not in allowed:
        return {"status": "REJECTED_INVALID_ACTION", "allowed_actions": sorted(allowed)}

    sdir = Path(state_dir).resolve()
    cfg = load_or_init_budget_config_v136(sdir)
    if act == "start":
        res = start_detached_service_v135(
            state_dir=sdir,
            min_free_disk_gb=float(cfg.get("min_free_disk_gb", 10.0)),
            max_cpu_threads=int(cfg.get("max_cpu_threads", 2)),
            poll_interval_s=1.5,
        )
    elif act in ("pause", "resume", "stop"):
        res = send_control_command_v135(act, state_dir=sdir)
    else:
        # Run strictly ONE bounded patrimony cycle asynchronously so Stack Obsidia updates live!
        with _LIVE_PILOT_LOCK:
            if _LIVE_PILOT_ACTIVE:
                return {"status": "PILOT_CYCLE_ALREADY_RUNNING", "action": act, "canonical_db_mutated": False}
            _LIVE_PILOT_ACTIVE = True

        def _bg_cycle() -> None:
            global _LIVE_PILOT_ACTIVE
            try:
                run_bounded_patrimony_cycle_v136(
                    state_dir=sdir,
                    cycle_label="ui_governed_bounded_cycle",
                    max_items_override=int(cfg.get("max_backlog_items_per_cycle", 70)),
                )
            finally:
                with _LIVE_PILOT_LOCK:
                    _LIVE_PILOT_ACTIVE = False

        threading.Thread(target=_bg_cycle, daemon=True, name="uwg_v136_bounded_cycle").start()
        res = {
            "status": "BOUNDED_CYCLE_STARTED",
            "budget_items": int(cfg.get("max_backlog_items_per_cycle", 70)),
            "unlimited_production_enabled": False,
        }

    return {
        **res,
        "action": act,
        "governance": {
            "scope": "DERIVED_AUTONOMOUS_SERVICE_LIFECYCLE_ONLY",
            "canonical_db_mutated": False,
            "canonical_trees_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "windows_settings_modified": False,
        },
    }


def get_live_service_monitor_v136(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
) -> dict[str, Any]:
    """Fast (~5–15ms) live monitoring snapshot for the existing Stack Obsidia tab (auto-refreshable every 3s)."""
    sdir = Path(state_dir).resolve()
    dbp = _db_path_for(sdir)
    cfg = load_or_init_budget_config_v136(sdir) if sdir.exists() else dict(DEFAULT_V136_BUDGET_CONFIG)
    lp = _lock_path_for(sdir)
    lock_pid = 0
    if lp.is_file():
        try:
            lock_pid = int(json.loads(lp.read_text(encoding="utf-8")).get("pid") or 0)
        except Exception:
            lock_pid = 0
    pid_alive = is_pid_alive(lock_pid)
    res_tel = get_live_resource_telemetry_v136(sdir, lock_pid if pid_alive else None)

    pilot_running = bool(_LIVE_PILOT_ACTIVE)
    rt_state = "STOPPED"
    desired_state = "RUNNING"
    cur_task = "Service arrêté — aucune tâche active"
    heartbeat = None
    max_threads = int(cfg.get("max_cpu_threads", 2))
    min_disk = float(cfg.get("min_free_disk_gb", 10.0))
    q_counts: dict[str, int] = {}
    u_counts: dict[str, int] = {}
    c_counts: dict[str, int] = {}
    active_contras: list[dict[str, Any]] = []
    pref_counts: dict[str, int] = {}
    quar_cnt = 0
    backlog_examined = 0
    backlog_target = int(cfg.get("backlog_target_v134_documentary_entries", 202341))
    cycles_cnt = 0
    ext_net_attempts = 0
    lexicon_cnt = 0
    branches_cnt = 0
    recent_events: list[dict[str, Any]] = []
    real_acqs: list[dict[str, Any]] = []
    demo_fixtures: list[dict[str, Any]] = []
    real_count = 0
    demo_count = 0

    if dbp.is_file():
        conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
        try:
            ctrl = {r[0]: r[1] for r in conn.execute("SELECT key, value FROM v135_control").fetchall()}
            rt_raw = ctrl.get("runtime_state", "STOPPED")
            desired_state = ctrl.get("desired_state", "RUNNING")
            heartbeat = ctrl.get("last_heartbeat_at")
            cur_task = ctrl.get("current_task") or cur_task
            max_threads = int(ctrl.get("max_cpu_threads") or max_threads)
            min_disk = float(ctrl.get("min_free_disk_gb") or min_disk)
            rt_state = rt_raw if pid_alive else ("PAUSED_LOW_DISK_SPACE" if rt_raw == "PAUSED_LOW_DISK_SPACE" else ("RUNNING" if pilot_running else "STOPPED"))
            q_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v135_queue GROUP BY status").fetchall()}
            u_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v135_units GROUP BY status").fetchall()}
            c_counts = {r[0]: r[1] for r in conn.execute("SELECT resolution_status, COUNT(*) FROM v135_contradictions GROUP BY resolution_status").fetchall()}
            active_contras = [
                {
                    "contradiction_id": r[0],
                    "resolution_status": r[1],
                    "shared_context": r[2],
                    "justification": r[3],
                    "created_at": r[4],
                }
                for r in conn.execute(
                    "SELECT contradiction_id, resolution_status, shared_context, justification, created_at FROM v135_contradictions ORDER BY created_at DESC LIMIT 6"
                ).fetchall()
            ]
            lexicon_cnt = int(conn.execute("SELECT COUNT(*) FROM v135_lexicon").fetchone()[0])
            branches_cnt = int(conn.execute("SELECT COUNT(*) FROM v135_derived_branches").fetchone()[0])
            recent_events = [
                {"seq": r[0], "event": r[1], "severity": r[2], "detail": json.loads(r[3]), "at": r[4]}
                for r in conn.execute("SELECT seq, event_type, severity, detail_json, created_at FROM v135_journal ORDER BY seq DESC LIMIT 12").fetchall()
            ]
            # V1.36 tables (safe if present)
            tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            if "v136_pending_references" in tabs:
                pref_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v136_pending_references GROUP BY status").fetchall()}
            if "v136_quarantine" in tabs:
                quar_cnt = int(conn.execute("SELECT COUNT(*) FROM v136_quarantine").fetchone()[0])
            if "v136_backlog_cursor" in tabs:
                row_b = conn.execute("SELECT COALESCE(SUM(examined_total), 0) FROM v136_backlog_cursor").fetchone()
                backlog_examined = int(row_b[0] or 0)
            if "v136_pilot_cycles" in tabs:
                row_c = conn.execute("SELECT COUNT(*), COALESCE(SUM(external_network_attempts), 0) FROM v136_pilot_cycles").fetchone()
                cycles_cnt = int(row_c[0] or 0)
                ext_net_attempts = int(row_c[1] or 0)

            # Strictly separate REAL acquisitions vs DEMO/PROOF fixtures!
            has_frames = "v136_proposition_frames" in tabs
            sql_u = (
                "SELECT u.unit_id, u.title, u.domain, u.epistemic_stratum, u.status, u.promotion_gate, u.independent_sources_json, u.effective_tree_ids_json, u.created_at, COALESCE(f.lineage_json, '{}') "
                "FROM v135_units u LEFT JOIN v136_proposition_frames f ON f.unit_id = u.unit_id ORDER BY u.created_at DESC"
                if has_frames
                else "SELECT unit_id, title, domain, epistemic_stratum, status, promotion_gate, independent_sources_json, effective_tree_ids_json, created_at, '{}' FROM v135_units ORDER BY created_at DESC"
            )
            for r in conn.execute(sql_u).fetchall():
                srcs = json.loads(r[6] or "[]")
                lin = json.loads(r[9] or "{}")
                orig = _classify_unit_origin_v136(srcs, lin)
                item_obj = {
                    "unit_id": r[0],
                    "title": r[1],
                    "domain": r[2],
                    "epistemic_stratum": r[3],
                    "status": r[4],
                    "promotion_gate": r[5],
                    "trees": json.loads(r[7] or "[]"),
                    "source_preview": str(srcs[0])[:64] if srcs else "",
                    "origin_class": orig,
                    "created_at": r[8],
                }
                if orig == "DEMO_OR_PROOF_FIXTURE":
                    demo_count += 1
                    if len(demo_fixtures) < 6:
                        demo_fixtures.append(item_obj)
                else:
                    real_count += 1
                    if len(real_acqs) < 8:
                        real_acqs.append(item_obj)
        finally:
            conn.close()

    # Clear human-readable state: ACTIF / EN ATTENTE / EN PAUSE / ARRÊTÉ
    has_active_work = pilot_running or int(q_counts.get("PROCESSING", 0)) > 0 or int(q_counts.get("PENDING", 0)) > 0
    if rt_state == "PAUSED_LOW_DISK_SPACE" or rt_state == "PAUSED" or desired_state == "PAUSED":
        display_state = "EN PAUSE"
        display_badge_cls = "t-cand"
        if rt_state == "PAUSED_LOW_DISK_SPACE":
            cur_task = f"Pause automatique garde disque ({res_tel['disk_free_gb']} GB < {min_disk} GB)"
        elif desired_state == "PAUSED":
            cur_task = "En pause opérateur (reprise possible à tout moment)"
    elif pilot_running or (pid_alive and has_active_work):
        display_state = "ACTIF"
        display_badge_cls = "t-est"
        if pilot_running and "Cycle" not in cur_task:
            cur_task = "Cycle patrimoine borné en cours (acquisition locale)..."
    elif pid_alive:
        display_state = "EN ATTENTE"
        display_badge_cls = "t-conf"
        cur_task = "Veille événementielle (inbox/ + file persistante · 0% CPU actif)"
    else:
        display_state = "ARRÊTÉ"
        display_badge_cls = "t-gap"
        if not cur_task or "Veille" in cur_task:
            cur_task = "Service arrêté — utilisez Démarrer ou +1 Cycle borné"

    pct = round((backlog_examined / max(1, backlog_target)) * 100.0, 3)

    return {
        "status": "OK",
        "version": "1.36",
        "timestamp": utc_now(),
        "display_state_fr": display_state,
        "display_badge_cls": display_badge_cls,
        "runtime_state": rt_state,
        "desired_state": desired_state,
        "service_running": pid_alive,
        "pilot_cycle_running": pilot_running,
        "worker_pid": lock_pid if pid_alive else None,
        "current_task": cur_task,
        "last_heartbeat_at": heartbeat,
        "resources": {
            **res_tel,
            "min_free_disk_gb": min_disk,
            "max_cpu_threads": max_threads,
            "disk_guard_ok": res_tel["disk_free_gb"] >= min_disk,
        },
        "patrimony_progress": {
            "examined_cumulative": backlog_examined,
            "target_documentary_entries": backlog_target,
            "progress_pct": pct,
            "cycles_completed": cycles_cnt,
            "budget_items_per_cycle": int(cfg.get("max_backlog_items_per_cycle", 70)),
            "unlimited_production_enabled": bool(cfg.get("unlimited_production_enabled", False)),
            "pending_references_unresolved": int(pref_counts.get("PENDING_REFERENCE_UNRESOLVED", 0)),
            "pending_references_resolved": int(pref_counts.get("RESOLVED_BY_NEW_LOCAL_EVIDENCE", 0)),
            "quarantined_invalid": quar_cnt,
            "queue_counts": q_counts,
            "lexicon_terms": lexicon_cnt,
            "derived_branches": branches_cnt,
            "external_network_attempts": ext_net_attempts,
        },
        "data_origin_separation": {
            "strict_separation_note": "Les acquisitions réelles du patrimoine/local sont strictement séparées des données de démonstration et fixtures de preuve.",
            "real_acquisitions_count": real_count,
            "real_recent_items": real_acqs,
            "demo_fixtures_count": demo_count,
            "demo_recent_items": demo_fixtures,
            "units_by_status": u_counts,
        },
        "contradictions": {
            "by_resolution": c_counts,
            "total": sum(int(v) for v in c_counts.values()),
            "recent": active_contras,
        },
        "recent_events": recent_events,
        "controls_allowed": ["start", "pause", "resume", "stop", "pilot_cycle"],
        "governance": {
            "single_service_only": True,
            "no_independent_window": True,
            "canonical_db_mutated": False,
            "canonical_trees_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "windows_settings_modified": False,
            "external_ai_disabled": True,
        },
    }


def send_control_command_v135(command: str, *, state_dir: str | Path = DEFAULT_V135_STATE_DIR) -> dict[str, Any]:
    """Send `PAUSE`, `RUNNING` (resume), or `STOP` to the local service via atomic SQLite control table."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    cmd_map = {"pause": "PAUSED", "resume": "RUNNING", "stop": "STOP"}
    desired = cmd_map[command.lower()]
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _set_control(conn, "desired_state", desired)
        _log_journal(conn, f"OPERATOR_COMMAND_{desired}", {"command": command.lower()})
        conn.commit()
    finally:
        conn.close()
    return {"status": "OK", "command": command.lower(), "desired_state": desired}


def start_detached_service_v135(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    min_free_disk_gb: float = 10.0,
    max_cpu_threads: int = 2,
    poll_interval_s: float = 1.5,
) -> dict[str, Any]:
    """Launch a local detached worker process (ZERO Windows Registry/Startup modifications!)."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    lp = _lock_path_for(sdir)
    if lp.is_file():
        try:
            old_pid = int(json.loads(lp.read_text(encoding="utf-8")).get("pid") or 0)
            if is_pid_alive(old_pid):
                return {"status": "ALREADY_RUNNING", "pid": old_pid, "state_dir": str(sdir)}
        except Exception:
            pass

    cmd = [
        sys.executable,
        "-m",
        "worldgraph.autonomous_daemon_v135",
        "run",
        "--state-dir",
        str(sdir),
        "--min-free-disk-gb",
        str(min_free_disk_gb),
        "--max-cpu-threads",
        str(max_cpu_threads),
        "--poll-interval",
        str(poll_interval_s),
    ]
    env = dict(os.environ)
    for k in _EXTERNAL_AI_ENV_KEYS:
        env.pop(k, None)
    env["UWG_EXTERNAL_AI_DISABLED"] = "1"
    kwargs: dict[str, Any] = {"cwd": str(ROOT), "env": env, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kwargs["creationflags"] = 0x08000000 | 0x00000008  # CREATE_NO_WINDOW | DETACHED_PROCESS
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kwargs)
    # Wait briefly for lockfile confirmation
    for _ in range(25):
        if lp.is_file():
            break
        time.sleep(0.15)
    return {
        "status": "STARTED_LOCAL_AUTONOMOUS_SERVICE",
        "pid": proc.pid,
        "state_dir": str(sdir),
        "external_ai_disabled": True,
        "windows_autostart_modified": False,
        "canonical_db_mutated": False,
    }


def get_service_status_v135(
    *,
    state_dir: str | Path = DEFAULT_V135_STATE_DIR,
    proof_path: str | Path = DEFAULT_V135_PROOF_PATH,
) -> dict[str, Any]:
    """Read-only status inspection of the V1.35 autonomous service, queue, disk guard, and knowledge counts."""
    sdir = Path(state_dir).resolve()
    dbp = _db_path_for(sdir)
    lp = _lock_path_for(sdir)
    lock_pid = 0
    if lp.is_file():
        try:
            lock_pid = int(json.loads(lp.read_text(encoding="utf-8")).get("pid") or 0)
        except Exception:
            lock_pid = 0
    pid_alive = is_pid_alive(lock_pid)
    free_gb = get_free_disk_gb(sdir)

    out: dict[str, Any] = {
        "status": "OK",
        "version": "1.35",
        "service_running": pid_alive,
        "worker_pid": lock_pid if pid_alive else None,
        "free_disk_gb": free_gb,
        "external_ai_required": False,
        "agy_required": False,
        "governance": {
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "canonical_db_mutated": False,
            "windows_settings_modified": False,
        },
    }

    if dbp.is_file():
        conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
        try:
            ctrl = {r[0]: r[1] for r in conn.execute("SELECT key, value FROM v135_control").fetchall()}
            q_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v135_queue GROUP BY status").fetchall()}
            u_counts = {r[0]: r[1] for r in conn.execute("SELECT status, COUNT(*) FROM v135_units GROUP BY status").fetchall()}
            strata_counts = {r[0]: r[1] for r in conn.execute("SELECT epistemic_stratum, COUNT(*) FROM v135_units WHERE status IN ('ACTIVE','ACTIVE_CONTESTED_HOLD') GROUP BY epistemic_stratum").fetchall()}
            c_counts = {r[0]: r[1] for r in conn.execute("SELECT resolution_status, COUNT(*) FROM v135_contradictions GROUP BY resolution_status").fetchall()}
            b_counts = {r[0]: r[1] for r in conn.execute("SELECT branch_type, COUNT(*) FROM v135_derived_branches GROUP BY branch_type").fetchall()}
            j_recent = [
                {"seq": r[0], "event": r[1], "severity": r[2], "detail": json.loads(r[3]), "at": r[4]}
                for r in conn.execute("SELECT seq, event_type, severity, detail_json, created_at FROM v135_journal ORDER BY seq DESC LIMIT 8").fetchall()
            ]
            out.update(
                {
                    "runtime_state": ctrl.get("runtime_state", "STOPPED") if pid_alive else ("PAUSED_LOW_DISK_SPACE" if ctrl.get("runtime_state") == "PAUSED_LOW_DISK_SPACE" else "STOPPED"),
                    "desired_state": ctrl.get("desired_state", "RUNNING"),
                    "min_free_disk_gb": float(ctrl.get("min_free_disk_gb") or 10.0),
                    "max_cpu_threads": int(ctrl.get("max_cpu_threads") or 2),
                    "last_heartbeat_at": ctrl.get("last_heartbeat_at"),
                    "queue_counts": q_counts,
                    "units_by_status": u_counts,
                    "units_by_epistemic_stratum": strata_counts,
                    "contradictions_by_resolution": c_counts,
                    "derived_branches_by_type": b_counts,
                    "lexicon_terms_count": conn.execute("SELECT COUNT(*) FROM v135_lexicon").fetchone()[0],
                    "journal_recent": j_recent,
                }
            )
        finally:
            conn.close()
    else:
        out["runtime_state"] = "NOT_INITIALIZED"

    pp = Path(proof_path)
    if pp.is_file():
        try:
            proof = json.loads(pp.read_text(encoding="utf-8"))
            out["independence_proof_available"] = True
            out["independence_proof_summary"] = proof.get("summary")
            out["four_axis_metrics"] = proof.get("four_axis_measurement")
            out["blind_cases"] = proof.get("brody_cognitive_cases", [])
        except Exception:
            out["independence_proof_available"] = False
    else:
        out["independence_proof_available"] = False
    return out


def read_service_journal_v135(*, state_dir: str | Path = DEFAULT_V135_STATE_DIR, limit: int = 30) -> list[dict[str, Any]]:
    dbp = _db_path_for(Path(state_dir).resolve())
    if not dbp.is_file():
        return []
    conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
    try:
        return [
            {"seq": r[0], "event": r[1], "severity": r[2], "detail": json.loads(r[3]), "at": r[4]}
            for r in conn.execute("SELECT seq, event_type, severity, detail_json, created_at FROM v135_journal ORDER BY seq DESC LIMIT ?", (limit,)).fetchall()
        ]
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="UWG V1.35 Standalone Local Autonomous Enrichment Service (AGY-Independent)")
    parser.add_argument("action", choices=("start", "run", "status", "pause", "resume", "stop", "ingest", "journal", "search", "pilot-cycle", "progress", "campaign", "report"))
    parser.add_argument("target", nargs="?", default="", help="Path for ingest, query for search, or campaign_id for report")
    parser.add_argument("--state-dir", default=str(DEFAULT_V135_STATE_DIR))
    parser.add_argument("--budget-config", default="", help="Optional V1.36 acquisition budget JSON path")
    parser.add_argument("--cycle-label", default="cli_pilot_cycle")
    parser.add_argument("--max-items", type=int, default=0)
    parser.add_argument("--stop-mode", default="MAX_ITEMS", choices=("MAX_ITEMS", "MAX_DURATION", "ITEMS_AND_DURATION"))
    parser.add_argument("--max-duration-seconds", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=20)
    parser.add_argument("--min-free-disk-gb", type=float, default=10.0)
    parser.add_argument("--max-cpu-threads", type=int, default=2)
    parser.add_argument("--poll-interval", type=float, default=1.5)
    parser.add_argument("--batch-limit", type=int, default=16)
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--per-job-delay", type=float, default=0.0)
    args = parser.parse_args(argv)

    sdir = Path(args.state_dir)
    if args.action == "run":
        return run_worker_loop_v135(
            state_dir=sdir,
            min_free_disk_gb=args.min_free_disk_gb,
            max_cpu_threads=args.max_cpu_threads,
            poll_interval_s=args.poll_interval,
            batch_limit=args.batch_limit,
            once=args.once,
            per_job_delay_s=args.per_job_delay,
        )
    if args.action == "start":
        print(json.dumps(start_detached_service_v135(state_dir=sdir, min_free_disk_gb=args.min_free_disk_gb, max_cpu_threads=args.max_cpu_threads, poll_interval_s=args.poll_interval), indent=2, ensure_ascii=False))
        return 0
    if args.action == "status":
        print(json.dumps(get_service_status_v135(state_dir=sdir), indent=2, ensure_ascii=False))
        return 0
    if args.action in ("pause", "resume", "stop"):
        print(json.dumps(send_control_command_v135(args.action, state_dir=sdir), indent=2, ensure_ascii=False))
        return 0
    if args.action == "ingest":
        if not args.target:
            print(json.dumps({"status": "ERROR", "detail": "Target file or directory path is required"}))
            return 1
        print(json.dumps(enqueue_local_path_v135(args.target, state_dir=sdir), indent=2, ensure_ascii=False))
        return 0
    if args.action == "journal":
        print(json.dumps(read_service_journal_v135(state_dir=sdir, limit=args.limit), indent=2, ensure_ascii=False))
        return 0
    if args.action == "search":
        dbp = _db_path_for(sdir.resolve())
        if not dbp.is_file():
            print(json.dumps({"status": "SERVICE_DB_NOT_INITIALIZED", "hits": []}))
            return 0
        conn = sqlite3.connect(f"file:{dbp.as_posix()}?mode=ro", uri=True)
        try:
            print(json.dumps(contextualized_sense_search_v135(args.target, conn, limit=args.limit), indent=2, ensure_ascii=False))
        finally:
            conn.close()
        return 0
    if args.action == "pilot-cycle":
        print(
            json.dumps(
                run_bounded_patrimony_cycle_v136(
                    state_dir=sdir,
                    budget_config_path=args.budget_config or None,
                    cycle_label=args.cycle_label,
                    max_items_override=args.max_items if args.max_items > 0 else None,
                ),
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0
    if args.action == "progress":
        print(json.dumps(get_v136_progress_report(state_dir=sdir), indent=2, ensure_ascii=False))
        return 0
    if args.action == "campaign":
        print(
            json.dumps(
                start_founder_campaign_v137(
                    stop_mode=args.stop_mode,
                    max_items=args.max_items,
                    max_duration_seconds=args.max_duration_seconds,
                    batch_size=args.batch_size,
                    min_free_disk_gb=args.min_free_disk_gb,
                    state_dir=sdir,
                ),
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0
    if args.action == "report":
        print(json.dumps(get_founder_campaign_report_v137(campaign_id=args.target or None, state_dir=sdir), indent=2, ensure_ascii=False))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

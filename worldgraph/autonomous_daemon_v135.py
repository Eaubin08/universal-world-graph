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
import shutil
import signal
import sqlite3
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import DEFAULT_V134_DB_PATH
from .compute_backend import ComputeMode, get_compute_backend
from .contracts import utc_now
from .safe_epistemic_learning_v135 import (
    contextualized_sense_search_v135,
    ingest_and_qualify_unit_v135,
    init_v135_knowledge_schema,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V135_STATE_DIR = ROOT / "data" / "derived" / "v135_service"
DEFAULT_V135_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.35"
DEFAULT_V135_PROOF_PATH = DEFAULT_V135_ARTIFACTS_DIR / "UWG_V1.35_AUTONOMOUS_SERVICE_PROOF.json"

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


def _parse_local_input_file(file_path: Path) -> list[dict[str, Any]]:
    """Parse local `.json`, `.jsonl`, `.md`, or `.txt` input files into normalized ingestion items."""
    raw_bytes = file_path.read_bytes()
    text = raw_bytes.decode("utf-8", errors="ignore").strip()
    if not text:
        return []
    suf = file_path.suffix.lower()
    items: list[dict[str, Any]] = []

    if suf == ".json":
        obj = json.loads(text)
        records = obj if isinstance(obj, list) else [obj]
        for idx, rec in enumerate(records):
            if not isinstance(rec, dict):
                continue
            body = str(rec.get("text") or rec.get("content") or rec.get("definition") or rec.get("statement") or "").strip()
            if len(body) < 12:
                continue
            items.append(
                {
                    "title": str(rec.get("title") or file_path.stem)[:150],
                    "text": body,
                    "source_id": str(rec.get("source_id") or f"local:{file_path.name}#{idx}"),
                    "domain": str(rec.get("domain") or "emergent_local"),
                    "conditions": list(rec.get("conditions") or []),
                    "hypotheses": list(rec.get("hypotheses") or []),
                    "revision_of_source": rec.get("revision_of_source"),
                    "depends_on_unit_ids": list(rec.get("depends_on_unit_ids") or []),
                }
            )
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
                    "title": str(rec.get("title") or f"{file_path.stem}_{idx}")[:150],
                    "text": body,
                    "source_id": str(rec.get("source_id") or f"local:{file_path.name}#{idx}"),
                    "domain": str(rec.get("domain") or "emergent_local"),
                    "conditions": list(rec.get("conditions") or []),
                    "hypotheses": list(rec.get("hypotheses") or []),
                    "revision_of_source": rec.get("revision_of_source"),
                    "depends_on_unit_ids": list(rec.get("depends_on_unit_ids") or []),
                }
            )
    else:
        # Markdown / Plain text: first `# Heading` or first line as title, rest as verbatim body
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        title = lines[0].lstrip("#").strip() if lines else file_path.stem
        body = " ".join(lines[1:]) if len(lines) > 1 else title
        if len(body) >= 12:
            items.append(
                {
                    "title": title[:150],
                    "text": body,
                    "source_id": f"local:{file_path.name}",
                    "domain": "emergent_local",
                    "conditions": [],
                    "hypotheses": [],
                    "revision_of_source": None,
                    "depends_on_unit_ids": [],
                }
            )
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
            _log_journal(conn, "INBOX_PARSE_ERROR", {"file": fp.name, "error": str(exc)[:140]}, severity="WARN")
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
    per_job_delay_s: float = 0.0,
) -> int:
    """Run the local autonomous enrichment worker (foreground loop or single `--once` pass)."""
    sdir = Path(state_dir).resolve()
    sdir.mkdir(parents=True, exist_ok=True)
    _inbox_dir_for(sdir).mkdir(parents=True, exist_ok=True)

    iso_info = apply_local_isolation_and_resource_caps(max_cpu_threads=max_cpu_threads)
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
                **iso_info,
            },
        )
        conn.commit()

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
                    _log_journal(conn, "SERVICE_PAUSED_BY_OPERATOR", {"pid": os.getpid()})
                conn.commit()
                if once:
                    break
                stop_event.wait(timeout=poll_interval_s)
                continue

            _set_control(conn, "runtime_state", "RUNNING")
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
                    )
                    conn.execute(
                        "UPDATE v135_queue SET status='DONE', attempts=?, result_json=?, last_error=NULL, updated_at=? WHERE job_id=?",
                        (int(att) + 1, json.dumps(res, ensure_ascii=False), utc_now(), jid),
                    )
                    _log_journal(
                        conn,
                        "JOB_PROCESSED_AUTONOMOUSLY",
                        {"job_id": jid, "source_path": spath, "outcome": res.get("status"), "unit_id": res.get("unit_id"), "promotion_gate": res.get("promotion_gate")},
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

            if once:
                break
            # Event-driven / deadline wait — ZERO busy-wait CPU consumption!
            stop_event.wait(timeout=poll_interval_s)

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
    parser.add_argument("action", choices=("start", "run", "status", "pause", "resume", "stop", "ingest", "journal", "search"))
    parser.add_argument("target", nargs="?", default="", help="Path for ingest or query for search")
    parser.add_argument("--state-dir", default=str(DEFAULT_V135_STATE_DIR))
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

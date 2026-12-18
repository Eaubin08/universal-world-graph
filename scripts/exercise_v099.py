"""Execute UWG V0.99 Complete Unblocking of Remaining Blocked Intellectual Nodes on canonical DB."""
from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    CANONICAL_MANIFEST_PATH,
    CANONICAL_REVISIONS_DIR,
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from worldgraph.contracts import utc_now
from worldgraph.generic_exploitation_v097 import unblock_incomplete_patrimony_v097
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.99")


def _db_counts(db_path: Path) -> tuple[int, int]:
    conn = sqlite3.connect(str(db_path))
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        return nodes, edges
    finally:
        conn.close()


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    guard_no_legacy_or_duplicate_production_db(db_path)
    before_nodes, before_edges = _db_counts(db_path)
    before_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    before_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    unblock_res = unblock_incomplete_patrimony_v097(db_path, batch_limit=None, persist=True)

    after_nodes, after_edges = _db_counts(db_path)
    after_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    after_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    conn = sqlite3.connect(str(db_path))
    try:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        total_contracts = len(eng.registry.descriptors())
    finally:
        eng.close()

    ts = utc_now()
    CANONICAL_REVISIONS_DIR.mkdir(parents=True, exist_ok=True)
    (CANONICAL_REVISIONS_DIR / "rev_v099.json").write_text(
        json.dumps(
            {
                "version": "0.99",
                "timestamp": ts,
                "canonical_db_path": str(db_path),
                "canonical_db_size_mb": after_db_size_mb,
                "canonical_nodes": after_nodes,
                "canonical_relations": after_edges,
                "sqlite_integrity_check": integrity,
                "doctrine": "PERMANENT_CANONICAL_PERSISTENCE_V057+_AND_UNIFIED_RUNTIME_V086+",
                "per_version_sqlite_copies": 0,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    manifest = json.loads(CANONICAL_MANIFEST_PATH.read_text(encoding="utf-8")) if CANONICAL_MANIFEST_PATH.exists() else {}
    manifest["current_version"] = "0.99"
    manifest["updated_at"] = ts
    manifest["canonical_nodes"] = after_nodes
    manifest["canonical_relations"] = after_edges
    revs = manifest.get("revisions") or []
    if "rev_v099.json" not in revs:
        revs.append("rev_v099.json")
    manifest["revisions"] = revs
    CANONICAL_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    _write_json(
        "UWG_V0.99_COMPLETE_UNBLOCKING_REPORT.json",
        {
            "version": "0.99",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges, "db_size_mb": before_db_size_mb, "disk_free_gb": before_disk_free_gb},
            "after": {"nodes": after_nodes, "relations": after_edges, "db_size_mb": after_db_size_mb, "disk_free_gb": after_disk_free_gb},
            **unblock_res,
        },
    )
    _write_json(
        "UWG_V0.99_FINAL_METRICS.json",
        {
            "version": "0.99",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v099": after_nodes - before_nodes,
            "delta_relations_v099": after_edges - before_edges,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            "nodes_unblocked_v099": unblock_res["nodes_unblocked"],
            "unblock_edges_created_v099": unblock_res["unblock_edges_created"],
            "remaining_blocked_after": unblock_res["remaining_blocked_after"],
            "sqlite_integrity_check": integrity,
            "kx108_authority_preserved": True,
            "freeze": "HOLD",
            "release": "HOLD",
        },
    )
    print(
        f"V0.99 complete unblocking: unblocked={unblock_res['nodes_unblocked']}, "
        f"remaining_blocked_after={unblock_res['remaining_blocked_after']}, "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges})"
    )


if __name__ == "__main__":
    main()

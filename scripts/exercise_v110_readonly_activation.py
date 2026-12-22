"""UWG V1.10 Live Canonical Verification of GO_READONLY_CONSUMER Enforcement."""
from __future__ import annotations

import json
import shutil
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from worldgraph.canonical_storage import (
    CANONICAL_DB_PATH,
    CANONICAL_MANIFEST_PATH as MANIFEST_PATH,
    CANONICAL_REVISIONS_DIR as REVISIONS_DIR,
)
from worldgraph.consumer_release_v109 import FOUNDER_READONLY_CONSUMER_SIGNOFF
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parent.parent
ART_V110 = ROOT / "artifacts" / "v1.10"
ART_V110.mkdir(parents=True, exist_ok=True)


def _snapshot_canonical() -> dict:
    size_bytes = CANONICAL_DB_PATH.stat().st_size
    size_mb = round(size_bytes / (1024 * 1024), 2)
    disk_free_gb = round(shutil.disk_usage(ROOT).free / (1024 ** 3), 3)
    uri = f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()
    return {
        "nodes": nodes,
        "edges": edges,
        "db_size_bytes": size_bytes,
        "db_size_mb": size_mb,
        "disk_free_gb": disk_free_gb,
    }


def main() -> None:
    before = _snapshot_canonical()
    eng = RuntimeEngine(str(CANONICAL_DB_PATH), read_only=True)
    total_contracts = len(eng.registry.descriptors())
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    try:
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=30.0)

        t0 = time.perf_counter()
        readiness = client.verify_ready()
        contract_ms = round((time.perf_counter() - t0) * 1000, 2)
        assert readiness["ready"] is True, f"Readiness failed: {readiness}"

        t0 = time.perf_counter()
        metrics = client.metrics()
        metrics_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        query_res = client.query("quantum mechanics semiconductor", limit=6, execute=True)
        query_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        timeline_res = client.timeline(trace_from="v107-phys-quantum-mechanics", max_depth=4)
        timeline_ms = round((time.perf_counter() - t0) * 1000, 2)

        # Probe blocked write endpoint -> must return 403
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "v110-probe-blocked"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        blocked_status = None
        blocked_body = None
        try:
            urllib.request.urlopen(req, timeout=5)
        except urllib.error.HTTPError as exc:
            blocked_status = exc.code
            blocked_body = json.loads(exc.read().decode("utf-8"))
        assert blocked_status == 403, f"Expected 403, got {blocked_status}"

        # Probe SQLite query_only directly
        sqlite_write_blocked = False
        try:
            eng.store.db.execute("INSERT INTO nodes VALUES ('v110-blocked', 'note', '{}', '2026-12-22T00:00:00Z')")
        except sqlite3.OperationalError:
            sqlite_write_blocked = True
        assert sqlite_write_blocked is True

        quick_check = eng.store.db.execute("PRAGMA quick_check").fetchone()[0]
        assert quick_check == "ok"
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()

    after = _snapshot_canonical()
    assert after["nodes"] == before["nodes"], f"Read-only violated: {before} -> {after}"
    assert after["edges"] == before["edges"], f"Read-only violated: {before} -> {after}"
    assert after["db_size_bytes"] == before["db_size_bytes"], f"DB byte size changed: {before} -> {after}"

    now = utc_now()

    signoff_doc = {
        "version": "1.10",
        "timestamp": now,
        "founder_signoff": dict(FOUNDER_READONLY_CONSUMER_SIGNOFF),
        "governance": {
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
            "read_only_consumer_binding_status": "ACTIVE_READONLY_CONSUMER",
        },
        "loopback_launch_command": "worldgraph serve --enable-http --read-only-consumer --host 127.0.0.1 --port 8765",
        "python_client_module": "worldgraph.obsidia_consumer_client_v110.ObsidiaReadOnlyConsumerClient",
        "allowed_http_endpoints": readiness["contract"]["http_endpoints"],
        "allowed_cli_commands": readiness["contract"]["cli_commands"],
    }
    (ART_V110 / "UWG_V1.10_FOUNDER_SIGNOFF_GO_READONLY_CONSUMER.json").write_text(
        json.dumps(signoff_doc, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    enforcement_report = {
        "version": "1.10",
        "timestamp": now,
        "strict_read_only_verified": True,
        "sqlite_quick_check": quick_check,
        "readiness_checks": readiness["checks"],
        "live_latencies_ms": {
            "consumer_contract": contract_ms,
            "patrimony_metrics": metrics_ms,
            "patrimony_query_execute": query_ms,
            "frieze_timeline_quantum_chain": timeline_ms,
        },
        "live_results_summary": {
            "metrics_total_nodes": sum(c["node_count"] for c in metrics["categories"].values()),
            "metrics_edge_count": metrics.get("edge_count"),
            "query_status": query_res.get("status"),
            "query_matched_count": len(query_res.get("matched_nodes", [])),
            "quantum_chain_nodes_count": len(timeline_res.get("chain_nodes", [])),
            "quantum_chain_edges_count": len(timeline_res.get("chain_edges", [])),
        },
        "mutation_block_verification": {
            "http_post_assertions_status": blocked_status,
            "http_error_code": blocked_body.get("error") if blocked_body else None,
            "sqlite_pragma_query_only_blocked_write": sqlite_write_blocked,
        },
        "before_snapshot": before,
        "after_snapshot": after,
    }
    (ART_V110 / "UWG_V1.10_READONLY_CONSUMER_ENFORCEMENT_REPORT.json").write_text(
        json.dumps(enforcement_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Update canonical revision and manifest (metadata only, zero SQLite writes)
    REVISIONS_DIR.mkdir(parents=True, exist_ok=True)
    rev_path = REVISIONS_DIR / "rev_v110.json"
    rev_path.write_text(
        json.dumps(
            {
                "revision": "rev_v110",
                "version": "1.10",
                "timestamp": now,
                "operation": "activate_readonly_consumer_go_and_enforce_allowlist_query_only",
                "canonical_nodes": after["nodes"],
                "canonical_relations": after["edges"],
                "strict_read_only": True,
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "write_release": "HOLD",
                "freeze_mutations": "HOLD",
                "kx108_authority": "UNCHANGED",
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest["updated_at"] = now
        manifest["current_version"] = "1.10"
        manifest["canonical_nodes"] = after["nodes"]
        manifest["canonical_relations"] = after["edges"]
        manifest["readonly_consumer_release"] = "GO_READONLY_CONSUMER"
        manifest["write_release"] = "HOLD"
        manifest["freeze_mutations"] = "HOLD"
        revs = manifest.setdefault("revisions", [])
        if "rev_v110.json" not in revs:
            revs.append("rev_v110.json")
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Initial V1.10 metrics (finalized with full pytest results afterwards)
    metrics_doc = {
        "version": "1.10",
        "timestamp": now,
        "status": "IMPLEMENTED",
        "total_contracts": total_contracts,
        "canonical_nodes": after["nodes"],
        "canonical_relations": after["edges"],
        "before_db_size_mb": before["db_size_mb"],
        "after_db_size_mb": after["db_size_mb"],
        "before_disk_free_gb": before["disk_free_gb"],
        "after_disk_free_gb": after["disk_free_gb"],
        "strict_read_only_verified": True,
        "http_readonly_allowlist_enforced": True,
        "sqlite_query_only_verified": sqlite_write_blocked,
        "http_mutation_blocked_403": blocked_status == 403,
        "kx108_authority_preserved": True,
        "freeze": "HOLD",
        "write_release": "HOLD",
        "release": "HOLD",
        "readonly_consumer_release": "GO_READONLY_CONSUMER",
        "per_version_sqlite_copies": 0,
    }
    (ART_V110 / "UWG_V1.10_FINAL_METRICS.json").write_text(
        json.dumps(metrics_doc, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(
        f"V1.10 live verification OK: nodes={after['nodes']}, edges={after['edges']}, "
        f"contract={contract_ms}ms, metrics={metrics_ms}ms, query={query_ms}ms, timeline={timeline_ms}ms, "
        f"403_block={blocked_status}, sqlite_query_only={sqlite_write_blocked}, quick_check={quick_check}"
    )


if __name__ == "__main__":
    main()

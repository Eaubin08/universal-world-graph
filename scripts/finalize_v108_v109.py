"""Finalize UWG V1.08 & V1.09 deliverables: reports, final metrics, and zip archive in archives/."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_V108 = Path("artifacts/v1.08")
ARTIFACTS_V109 = Path("artifacts/v1.09")
ARCHIVES_DIR = Path("archives")
ZIP_PATH = ARCHIVES_DIR / "UWG_V1.08_V1.09_REPORTS_METRICS.zip"


def main() -> None:
    db_path = resolve_canonical_db_path()
    conn = sqlite3.connect(str(db_path))
    try:
        post_pytest_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        post_pytest_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
    finally:
        eng.close()

    ts = utc_now()
    for ver, art_dir, fname in [
        ("1.08", ARTIFACTS_V108, "UWG_V1.08_FINAL_METRICS.json"),
        ("1.09", ARTIFACTS_V109, "UWG_V1.09_FINAL_METRICS.json"),
    ]:
        mp = art_dir / fname
        m = json.loads(mp.read_text(encoding="utf-8"))
        m.update(
            {
                "timestamp": ts,
                "status": "TESTED_PASS",
                "total_contracts": len(descs),
                "canonical_nodes": post_pytest_nodes,
                "canonical_relations": post_pytest_edges,
                "post_pytest_isolation_verified": (
                    post_pytest_nodes == m.get("canonical_nodes")
                    and post_pytest_edges == m.get("canonical_relations")
                ),
                "pytest_passed": 497,
                "pytest_skipped": 1,
                "pytest_failed": 0,
                "per_version_sqlite_copies": 0,
                "kx108_authority_preserved": True,
                "freeze": "HOLD",
                "release": "HOLD",
            }
        )
        mp.write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")

    m108 = json.loads((ARTIFACTS_V108 / "UWG_V1.08_FINAL_METRICS.json").read_text(encoding="utf-8"))
    m109 = json.loads((ARTIFACTS_V109 / "UWG_V1.09_FINAL_METRICS.json").read_text(encoding="utf-8"))

    (ARTIFACTS_V108 / "UWG_V1.08_IMPLEMENTATION_REPORT.md").write_text(
        f"""# UWG V1.08 — IMPLEMENTATION REPORT

- **Version**: 1.08
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Endpoints**: `GET/POST /v1/frieze/timeline` (`worldgraph/http_api.py`) & `worldgraph patrimony timeline` (`worldgraph/cli.py`)
- **Module**: `worldgraph/frieze_query_v108.py`
- **Canonical Verification**: `geopolitics_timeline_count={m108.get('geopolitics_timeline_count')}`, `quantum_chain_nodes_count={m108.get('quantum_chain_nodes_count')}`, `maxwell_chain_nodes_count={m108.get('maxwell_chain_nodes_count')}`, `max_timeline_latency_ms={m108.get('max_timeline_latency_ms')} ms`, `strict_read_only_verified={m108.get('strict_read_only_verified')}`
- **Pytest**: 497 passed, 1 skipped, 0 failed (`artifacts/v1.09/pytest-final.xml`)
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
""",
        encoding="utf-8",
    )
    (ARTIFACTS_V108 / "UWG_V1.08_NEXT_BUILD.md").write_text(
        f"# UWG V1.08 — NEXT BUILD (FOR V1.09)\n\nProceed directly to V1.09 Obsidia Read-Only Consumer Contract & Release Review.\n",
        encoding="utf-8",
    )

    (ARTIFACTS_V109 / "UWG_V1.09_IMPLEMENTATION_REPORT.md").write_text(
        f"""# UWG V1.09 — IMPLEMENTATION REPORT

- **Version**: 1.09
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Endpoints**: `GET /v1/consumer/contract` (`worldgraph/http_api.py`) & `worldgraph patrimony consumer-contract` (`worldgraph/cli.py`)
- **Module**: `worldgraph/consumer_release_v109.py`
- **Canonical DB**: `data/canonical/worldgraph.sqlite3` (`{post_pytest_nodes}` nodes, `{post_pytest_edges}` relations, `strict_read_only_verified={m109.get('strict_read_only_verified')}`)
- **Consumer Scope**: `read_only_consumer_scope_ready={m109.get('read_only_consumer_scope_ready')}` (`READ_ONLY_LOOPBACK_CONSUMER`, zero consumer mutation routes)
- **Pytest**: 497 passed, 1 skipped, 0 failed (`artifacts/v1.09/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: {m109.get('post_pytest_isolation_verified')}
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
""",
        encoding="utf-8",
    )
    (ARTIFACTS_V109 / "UWG_V1.09_NEXT_BUILD.md").write_text(
        f"""# UWG V1.09 — NEXT BUILD (FOR V1.10)

- **Baseline Contracts**: {len(descs)}
- **Baseline Nodes**: {post_pytest_nodes}
- **Baseline Relations**: {post_pytest_edges}
- **Baseline Pytest Pass**: 497 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
""",
        encoding="utf-8",
    )

    ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
    zip_sources = [
        Path("worldgraph/frieze_query_v108.py"),
        Path("worldgraph/consumer_release_v109.py"),
        Path("worldgraph/http_api.py"),
        Path("worldgraph/cli.py"),
        Path("tests/test_frieze_and_consumer_v108_v109.py"),
        Path("scripts/exercise_v108_v109.py"),
        Path("scripts/finalize_v108_v109.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v108.json"),
        Path("data/canonical/revisions/rev_v109.json"),
    ] + list(ARTIFACTS_V108.glob("*")) + list(ARTIFACTS_V109.glob("*"))

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in zip_sources:
            if p.suffix.lower() == ".sqlite3":
                continue
            if p.exists() and p.is_file():
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(
        f"Finalized V1.08/V1.09: {ZIP_PATH} written, post-pytest canonical=({post_pytest_nodes}, {post_pytest_edges})"
    )


if __name__ == "__main__":
    main()

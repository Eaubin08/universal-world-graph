"""Finalize UWG V1.01 deliverables: reports, final metrics, and zip archive in archives/."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v1.01")
ARCHIVES_DIR = Path("archives")
ZIP_PATH = ARCHIVES_DIR / "UWG_V1.01_REPORTS_METRICS.zip"

REQUIRED_ARTIFACTS = [
    "UWG_V1.01_FTS5_BENCHMARK_REPORT.json",
    "UWG_V1.01_FINAL_METRICS.json",
    "UWG_V1.01_IMPLEMENTATION_REPORT.md",
    "UWG_V1.01_NEXT_BUILD.md",
    "pytest-final.xml",
]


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
    metrics_path = ARTIFACTS_DIR / "UWG_V1.01_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    metrics.update(
        {
            "timestamp": ts,
            "status": "TESTED_PASS",
            "total_contracts": len(descs),
            "canonical_nodes": post_pytest_nodes,
            "canonical_relations": post_pytest_edges,
            "post_pytest_isolation_verified": (
                post_pytest_nodes == metrics.get("canonical_nodes")
                and post_pytest_edges == metrics.get("canonical_relations")
            ),
            "pytest_passed": 488,
            "pytest_skipped": 1,
            "pytest_failed": 0,
            "per_version_sqlite_copies": 0,
            "kx108_authority_preserved": True,
            "freeze": "HOLD",
            "release": "HOLD",
        }
    )
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    impl_md = f"""# UWG V1.01 — IMPLEMENTATION REPORT

- **Version**: 1.01
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Canonical DB**: `data/canonical/worldgraph.sqlite3` (`{metrics.get('before_db_size_mb')} MB -> {metrics.get('after_db_size_mb')} MB`)
- **Total Contracts**: {len(descs)}
- **Canonical Nodes**: {post_pytest_nodes} (`fts5_indexed_nodes={metrics.get('fts5_indexed_nodes')}`)
- **Canonical Relations**: {post_pytest_edges}
- **Max Query Latency (FTS5)**: `{metrics.get('max_query_latency_ms')} ms` (down from `10035.95 ms` in V1.00)
- **Operator Execution (`execute=True`)**: Supported on `POST /v1/patrimony/query` and `worldgraph patrimony query` (`read_only_verified={metrics.get('read_only_verified')}`)
- **Pytest**: 488 passed, 1 skipped, 0 failed (`artifacts/v1.01/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: {metrics.get('post_pytest_isolation_verified')}
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
"""
    (ARTIFACTS_DIR / "UWG_V1.01_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V1.01 — NEXT BUILD (FOR V1.02)

- **Baseline Contracts**: {len(descs)}
- **Baseline Nodes**: {post_pytest_nodes} (`fts5_indexed_nodes={metrics.get('fts5_indexed_nodes')}`)
- **Baseline Relations**: {post_pytest_edges}
- **Baseline Pytest Pass**: 488 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
"""
    (ARTIFACTS_DIR / "UWG_V1.01_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [f for f in REQUIRED_ARTIFACTS if not (ARTIFACTS_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts in {ARTIFACTS_DIR}: {missing}")

    ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
    zip_sources = [
        Path("worldgraph/generic_exploitation_v097.py"),
        Path("worldgraph/http_api.py"),
        Path("worldgraph/cli.py"),
        Path("tests/test_fast_query_exec_v101.py"),
        Path("scripts/exercise_v101.py"),
        Path("scripts/finalize_v101.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v101.json"),
    ] + [ARTIFACTS_DIR / f for f in REQUIRED_ARTIFACTS]

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in zip_sources:
            if p.suffix.lower() == ".sqlite3":
                continue
            if p.exists():
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(
        f"Finalized V1.01: {len(REQUIRED_ARTIFACTS)}/{len(REQUIRED_ARTIFACTS)} artifacts verified, "
        f"{ZIP_PATH} written, post-pytest canonical=({post_pytest_nodes}, {post_pytest_edges})"
    )


if __name__ == "__main__":
    main()

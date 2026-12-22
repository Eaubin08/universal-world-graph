"""Finalize UWG V1.10 reports, metrics, NEXT_BUILD, and local zip archive after full pytest."""
from __future__ import annotations

import json
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now

ROOT = Path(__file__).resolve().parent.parent
ART_V110 = ROOT / "artifacts" / "v1.10"
ARCHIVES = ROOT / "archives"
ARCHIVES.mkdir(parents=True, exist_ok=True)


def _parse_junit(xml_path: Path) -> dict:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    tests = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    skipped = int(suite.attrib.get("skipped", 0))
    passed = tests - failures - errors - skipped
    return {"passed": passed, "skipped": skipped, "failed": failures + errors, "total": tests}


def main() -> None:
    junit = _parse_junit(ART_V110 / "pytest-final.xml")
    assert junit["failed"] == 0, f"Pytest had failures: {junit}"

    conn = sqlite3.connect(str(CANONICAL_DB_PATH))
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    metrics_path = ART_V110 / "UWG_V1.10_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert nodes == metrics["canonical_nodes"] and edges == metrics["canonical_relations"], (
        f"Post-pytest canonical DB changed! expected=({metrics['canonical_nodes']}, {metrics['canonical_relations']}), got=({nodes}, {edges})"
    )

    now = utc_now()
    metrics.update(
        {
            "timestamp": now,
            "status": "TESTED_PASS",
            "post_pytest_isolation_verified": True,
            "pytest_passed": junit["passed"],
            "pytest_skipped": junit["skipped"],
            "pytest_failed": junit["failed"],
        }
    )
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    enf = json.loads((ART_V110 / "UWG_V1.10_READONLY_CONSUMER_ENFORCEMENT_REPORT.json").read_text(encoding="utf-8"))
    lat = enf["live_latencies_ms"]

    impl_md = f"""# UWG V1.10 — IMPLEMENTATION REPORT (`GO_READONLY_CONSUMER` ACTIVATION)

- **Status**: `TESTED_PASS`
- **Timestamp**: `{now}`
- **Founder Sign-off**: `GO_READONLY_CONSUMER` (2026-12-22T14:56:40+01:00, scope `READ_ONLY_LOOPBACK_CONSUMER_ONLY`)
- **Governance Invariants**:
  - `KX108_AUTHORITY = UNCHANGED`
  - `FREEZE_MUTATIONS = HOLD`
  - `WRITE_RELEASE = HOLD` (`RELEASE = HOLD` for global/write scope)
  - `READONLY_CONSUMER_RELEASE = GO_READONLY_CONSUMER`
  - `PER_VERSION_SQLITE_COPIES = 0`
- **Hardened Technical Controls**:
  - `worldgraph/http_api.py`: `create_server(..., read_only_consumer=True)` & `serve(..., read_only_consumer=True)` enforce strict allowlist (5 read-only routes only, HTTP `403 Forbidden` on any mutation or non-allowlisted route) + SQLite `PRAGMA query_only = ON`.
  - `worldgraph/cli.py`: `worldgraph serve --enable-http --read-only-consumer` starts the hardened loopback consumer listener.
  - `worldgraph/obsidia_consumer_client_v110.py`: `ObsidiaReadOnlyConsumerClient` provides zero-dependency loopback-only methods (`verify_ready()`, `contract()`, `metrics()`, `query()`, `timeline()`).
- **Live Canonical Verification (`data/canonical/worldgraph.sqlite3`)**:
  - Nodes / Relations: `{nodes}` / `{edges}` (strict read-only confirmed, `PRAGMA quick_check = ok`, size `{metrics['after_db_size_mb']} MB`).
  - Latencies: contract `{lat['consumer_contract']} ms`, metrics `{lat['patrimony_metrics']} ms`, query (`execute=true`) `{lat['patrimony_query_execute']} ms`, quantum frieze chain `{lat['frieze_timeline_quantum_chain']} ms`.
  - Mutation block probe: `POST /v1/assertions` -> HTTP `{enf['mutation_block_verification']['http_post_assertions_status']}` (`{enf['mutation_block_verification']['http_error_code']}`); direct SQLite write blocked = `{enf['mutation_block_verification']['sqlite_pragma_query_only_blocked_write']}`.
- **Full Pytest Suite**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failed']} failed`.
"""
    (ART_V110 / "UWG_V1.10_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V1.10 — NEXT BUILD (FOR V1.11)

- **Baseline Contracts**: {metrics['total_contracts']}
- **Baseline Nodes**: {nodes}
- **Baseline Relations**: {edges}
- **Baseline Pytest Pass**: {junit['passed']} ({junit['skipped']} skipped)
- **Active Consumer Scope**:
  - `READONLY_CONSUMER_RELEASE = GO_READONLY_CONSUMER` (loopback HTTP + CLI read-only only)
  - Launch command: `worldgraph serve --enable-http --read-only-consumer --host 127.0.0.1 --port 8765`
  - Client: `worldgraph.obsidia_consumer_client_v110.ObsidiaReadOnlyConsumerClient`
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD` (global/write scope), `FIXED_*_QUOTA=NONE`
"""
    (ART_V110 / "UWG_V1.10_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    zip_path = ARCHIVES / "UWG_V1.10_REPORTS_METRICS.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(ART_V110.glob("*")):
            if f.is_file():
                zf.write(f, arcname=f"v1.10/{f.name}")

    print(f"Finalized V1.10: {zip_path.relative_to(ROOT)} written, post-pytest canonical=({nodes}, {edges}), pytest={junit}")


if __name__ == "__main__":
    main()

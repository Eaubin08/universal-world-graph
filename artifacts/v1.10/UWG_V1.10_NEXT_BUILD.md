# UWG V1.10 — NEXT BUILD (FOR V1.11)

- **Baseline Contracts**: 3074
- **Baseline Nodes**: 208346
- **Baseline Relations**: 208797
- **Baseline Pytest Pass**: 499 (1 skipped)
- **Active Consumer Scope**:
  - `READONLY_CONSUMER_RELEASE = GO_READONLY_CONSUMER` (loopback HTTP + CLI read-only only)
  - Launch command: `worldgraph serve --enable-http --read-only-consumer --host 127.0.0.1 --port 8765`
  - Client: `worldgraph.obsidia_consumer_client_v110.ObsidiaReadOnlyConsumerClient`
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD` (global/write scope), `FIXED_*_QUOTA=NONE`

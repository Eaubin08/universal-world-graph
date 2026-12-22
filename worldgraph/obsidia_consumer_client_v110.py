"""UWG V1.10 Loopback Read-Only Consumer Client for external Obsidia engines."""
from __future__ import annotations

import json
import urllib.request
from typing import Any
from urllib.parse import urlparse

LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


class ObsidiaReadOnlyConsumerClient:
    """Zero-dependency loopback HTTP client restricted to UWG's GO_READONLY_CONSUMER surface.

    Preserves KX108 authority unchanged and never invokes mutation endpoints.
    """

    def __init__(self, base_url: str = "http://127.0.0.1:8765", *, timeout: float = 15.0) -> None:
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http"}:
            raise ValueError(f"Unsupported scheme for loopback consumer client: {parsed.scheme!r}")
        if (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
            raise ValueError(f"Consumer client may only target loopback hosts, got: {parsed.hostname!r}")
        self.base_url = base_url.rstrip("/")
        self.timeout = float(timeout)

    def _get_json(self, path: str) -> dict[str, Any]:
        with urllib.request.urlopen(f"{self.base_url}{path}", timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def contract(self) -> dict[str, Any]:
        """Inspect UWG's read-only consumer contract and governance flags."""
        return self._get_json("/v1/consumer/contract")

    def metrics(self) -> dict[str, Any]:
        """Retrieve canonical patrimony metrics (strict read-only)."""
        return self._get_json("/v1/patrimony/metrics")

    def query(self, query_text: str, *, limit: int = 8, execute: bool = True) -> dict[str, Any]:
        """Run an FTS5 patrimony query with optional fast read-only execution."""
        return self._post_json(
            "/v1/patrimony/query",
            {"query": query_text, "limit": int(limit), "execute": bool(execute)},
        )

    def timeline(
        self,
        *,
        temporality: str | None = None,
        domain: str | None = None,
        start_year: int | None = None,
        end_year: int | None = None,
        trace_from: str | None = None,
        max_depth: int = 4,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Query the Universal Chronological Frieze and trace interdependency chains."""
        payload: dict[str, Any] = {"max_depth": int(max_depth), "limit": int(limit)}
        if temporality is not None:
            payload["temporality"] = temporality
        if domain is not None:
            payload["domain"] = domain
        if start_year is not None:
            payload["start_year"] = int(start_year)
        if end_year is not None:
            payload["end_year"] = int(end_year)
        if trace_from is not None:
            payload["trace_from"] = trace_from
        return self._post_json("/v1/frieze/timeline", payload)

    def tree34_root(self, *, min_weight: int = 50) -> dict[str, Any]:
        """Inspect the canonical Tree34 root (stable IDs T01..T34, metrics, inter-tree bridges)."""
        return self._get_json(f"/v1/explore/tree34/root?min_weight={int(min_weight)}")

    def tree34_branch(self, tree_id: int, *, status: str = "ALL", limit: int = 24) -> dict[str, Any]:
        """Traverse a canonical Tree34 branch (ESTABLISHED / CANDIDATE / inter-tree bridges)."""
        return self._get_json(
            f"/v1/explore/tree34/branch?tree_id={int(tree_id)}&status={status}&limit={int(limit)}"
        )

    def node_detail(self, node_id: str) -> dict[str, Any]:
        """Inspect a node's verified title, real SQLite sources/provenance, Tree34 attachments & typed relations."""
        from urllib.parse import quote
        return self._get_json(f"/v1/explore/node?node_id={quote(str(node_id), safe='')}")

    def audit_report(self) -> dict[str, Any]:
        """Retrieve the V1.15 patrimony quality audit & per-tree quantitative bilan."""
        return self._get_json("/v1/explore/audit")

    def backbone_bilan(self) -> dict[str, Any]:
        """Retrieve the V1.16 Tree34 structural backbone bilan (34 trees, branches, families, verification tiers)."""
        return self._get_json("/v1/backbone/tree34/bilan")

    def backbone_inter_tree_paths(
        self,
        source_tree: int | None = None,
        target_tree: int | None = None,
        *,
        limit: int = 30,
    ) -> dict[str, Any]:
        """Retrieve verified inter-tree semantic paths exploitable by Obsidia components."""
        params = [f"limit={int(limit)}"]
        if source_tree is not None:
            params.append(f"source_tree={int(source_tree)}")
        if target_tree is not None:
            params.append(f"target_tree={int(target_tree)}")
        return self._get_json("/v1/backbone/tree34/paths?" + "&".join(params))

    def backbone_trace_node(self, node_id: str) -> dict[str, Any]:
        """Trace a node's Tree34 branch(es), multi-evidence verification tier & provenance."""
        from urllib.parse import quote
        return self._get_json(f"/v1/backbone/tree34/trace?node_id={quote(str(node_id), safe='')}")

    def v117_bilan(self) -> dict[str, Any]:
        """Retrieve the V1.17 Anti-Ouroboros Tree34 before/after bilan & LOFO ablation."""
        return self._get_json("/v1/backbone/v117/bilan")

    def v117_paths(self, *, pair: str | None = None, limit: int = 40) -> dict[str, Any]:
        """Retrieve concrete replayable inter-tree paths with provenance & epistemic status."""
        from urllib.parse import quote
        q = f"limit={int(limit)}"
        if pair:
            q += f"&pair={quote(pair, safe='')}"
        return self._get_json(f"/v1/backbone/v117/paths?{q}")

    def v117_replay_path(self, path_id: str) -> dict[str, Any]:
        """Live-replay a V1.17 qualified inter-tree path against canonical DB and check its reciprocal."""
        from urllib.parse import quote
        return self._get_json(f"/v1/backbone/v117/replay?path_id={quote(path_id, safe='')}")

    def v117_orphans(self) -> dict[str, Any]:
        """Retrieve the V1.17 audit of orphan edges and broken native pointers."""
        return self._get_json("/v1/backbone/v117/orphans")

    def v118_taxonomy_tree(self) -> dict[str, Any]:
        """Retrieve the V1.18 variable-depth Tree34 semantic taxonomy & Anti-Ouroboros stats."""
        return self._get_json("/v1/taxonomy/v118/tree")

    def v118_discipline(self, tax_id: str, *, limit: int = 20) -> dict[str, Any]:
        """Retrieve a V1.18 discipline with lineage, children, transversal bridges & supporting proofs."""
        from urllib.parse import quote
        return self._get_json(f"/v1/taxonomy/v118/node?tax_id={quote(tax_id, safe='')}&limit={int(limit)}")

    def v118_bridges(self, *, tax_id: str | None = None) -> dict[str, Any]:
        """Retrieve verified V1.18 transversal bridges across disciplines in different trees."""
        from urllib.parse import quote
        if tax_id:
            return self._get_json(f"/v1/taxonomy/v118/bridges?tax_id={quote(tax_id, safe='')}")
        return self._get_json("/v1/taxonomy/v118/bridges")

    def v118_search_context(self, query: str, *, limit: int = 8) -> dict[str, Any]:
        """Search V1.18 by semantic context (meaning, disciplines, transversal bridges, primary objects & proofs)."""
        from urllib.parse import quote
        return self._get_json(f"/v1/taxonomy/v118/search-context?q={quote(query, safe='')}&limit={int(limit)}")

    def v118_brody_contract(self) -> dict[str, Any]:
        """Inspect the V1.18 typed read-only contract and 8 capability pillars for Brody."""
        return self._get_json("/v1/brody/v118/contract")

    def v118_brody_unit(self, node_id: str) -> dict[str, Any]:
        """Fetch a typed knowledge unit with conditions, relations, provenance & usage_status."""
        from urllib.parse import quote
        return self._get_json(f"/v1/brody/v118/unit?node_id={quote(str(node_id), safe='')}")

    def v118_brody_mobilize(self, question: str, *, limit_used: int = 8, limit_retrieved_only: int = 8) -> dict[str, Any]:
        """Mobilize typed knowledge for Brody, separating USED_IN_REASONING vs RETRIEVED_ONLY."""
        from urllib.parse import quote
        return self._get_json(
            f"/v1/brody/v118/mobilize?q={quote(question, safe='')}&limit_used={int(limit_used)}&limit_retrieved_only={int(limit_retrieved_only)}"
        )

    def v118_brody_cases(self) -> dict[str, Any]:
        """Run the 4 Brody benchmark research cases live against canonical UWG."""
        return self._get_json("/v1/brody/v118/cases")

    def v119_qualification_bilan(self) -> dict[str, Any]:
        """Retrieve the V1.19 native-content semantic qualification bilan per Tree34 tree and family."""
        return self._get_json("/v1/semantic/v119/bilan")

    def v119_semantic_search(self, question: str, *, limit_qualified: int = 8, limit_rejected: int = 10) -> dict[str, Any]:
        """Execute V1.19 8-stage semantic relevance search with 4-state epistemic lifecycle (zero Brody simulation)."""
        from urllib.parse import quote
        return self._get_json(
            f"/v1/semantic/v119/search?q={quote(question, safe='')}&limit_qualified={int(limit_qualified)}&limit_rejected={int(limit_rejected)}"
        )

    def v119_verification_battery(self) -> dict[str, Any]:
        """Run the V1.19 12-query generalization & adversarial verification battery."""
        return self._get_json("/v1/semantic/v119/battery")

    def v120_tree34(self, *, tax_id: str | None = None, limit: int = 12) -> dict[str, Any]:
        """Navigate Tree34 (V1.18+V1.19+V1.20) with qualified objects & mathematical representations."""
        from urllib.parse import quote
        if tax_id:
            return self._get_json(f"/v1/obsidia/v120/tree34?tax_id={quote(tax_id, safe='')}&limit={int(limit)}")
        return self._get_json(f"/v1/obsidia/v120/tree34?limit={int(limit)}")

    def v120_context_packet(self, question: str) -> dict[str, Any]:
        """Project UWG V1.19 qualified premises into native Obsidia CAP-CTX-01/CAP-COMP-01/Brody schemas."""
        from urllib.parse import quote
        return self._get_json(f"/v1/obsidia/v120/context-packet?q={quote(question, safe='')}")

    def v120_verify_influence(self, question: str) -> dict[str, Any]:
        """Verify live A/B causal influence of UWG objects on Obsidia P1 capabilities & diagnose locks."""
        from urllib.parse import quote
        return self._get_json(f"/v1/obsidia/v120/verify-influence?q={quote(question, safe='')}")

    def v120_handoff_contract(self) -> dict[str, Any]:
        """Retrieve the public-safe V1.20 read-only integration handoff contract for Brody MEGA10/MEGA11."""
        return self._get_json("/v1/obsidia/v120/handoff")

    def verify_ready(self) -> dict[str, Any]:
        """Verify that UWG is serving in active GO_READONLY_CONSUMER mode with writes frozen."""
        c = self.contract()
        gov = c.get("governance", {})
        snap = c.get("patrimony_snapshot", {})
        checks = {
            "readonly_consumer_release_go": gov.get("readonly_consumer_release") == "GO_READONLY_CONSUMER",
            "binding_active": gov.get("read_only_consumer_binding_status") == "ACTIVE_READONLY_CONSUMER",
            "freeze_mutations_hold": gov.get("freeze_mutations") == "HOLD",
            "write_release_hold": gov.get("write_release") == "HOLD",
            "kx108_unchanged": gov.get("kx108_authority") == "UNCHANGED",
            "http_allowlist_enforced": bool(gov.get("http_readonly_allowlist_enforced")),
            "sqlite_query_only_active": bool(gov.get("sqlite_query_only_active")),
            "mutation_endpoints_hidden": c.get("mutation_endpoints_exposed_to_consumers") is False,
            "fts5_ready": bool(snap.get("fts5_ready")),
        }
        return {
            "ready": all(checks.values()),
            "checks": checks,
            "contract": c,
        }

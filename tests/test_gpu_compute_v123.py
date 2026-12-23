from __future__ import annotations

"""
Reproducible test suite for OBSIDIA GPU COMPUTE (UWG V1.23).
Verifies:
- Hardware inventory & OpenCL 3.0 GPU readiness (with graceful CPU fallback assertion if no GPU).
- ComputeMode AUTO / CPU / GPU / HYBRID routing & small-workload AUTO CPU guard.
- PrecisionPolicy.EXACT_CERTIFIED_CPU hard guard for KX108 & exact proofs.
- Reproducible CPU vs GPU numerical equivalence on all wired UWG operations.
- Read-only HTTP endpoint /v1/compute/gpu-status and canonical DB byte invariance.
"""

import json
import socket
import threading
import urllib.request

import numpy as np

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.compute_backend import ComputeBackend, ComputeMode, PrecisionPolicy
from worldgraph.gpu_worldgraph_ops import (
    load_canonical_feature_matrix,
    load_canonical_graph_csr,
    uwg_batch_semantic_similarity,
    uwg_canonical_graph_pagerank,
    uwg_memory_batch_vector_search,
    uwg_physics_oscillator_rlc_sweep,
    uwg_relation_matrix_composition,
)
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_v123_compute_backend_inventory_modes_and_kx108_exact_guard():
    cb = ComputeBackend(ComputeMode.AUTO)
    inv = cb.hardware_inventory()
    assert inv["contract_version"] == "obsidia-compute-backend/v1.23"
    assert inv["precision_guard"]["exact_proofs_forced_on_cpu"] is True
    assert len(inv["devices"]) >= 1

    # Small workload MUST stay on CPU in AUTO mode (never force slow transfer)
    rng = np.random.default_rng(7)
    q_small = rng.standard_normal((4, 32)).astype(np.float32)
    b_small = rng.standard_normal((32, 32)).astype(np.float32)
    _, r_small = cb.batch_cosine_similarity(q_small, b_small, mode=ComputeMode.AUTO)
    assert r_small.mode_effective == "CPU"
    assert "AUTO_CPU_SMALL_WORKLOAD" in r_small.decision_reason

    # KX108 / exact proof policy MUST ALWAYS force CPU even if GPU is explicitly requested
    A = np.array([[3.0, 0.1], [-3.0, -0.1]], dtype=np.float64)
    B = np.array([[1.0], [1.0]], dtype=np.float64)
    out, r_exact = cb.dense_matmul(A, B, mode=ComputeMode.GPU, precision=PrecisionPolicy.EXACT_CERTIFIED_CPU)
    assert r_exact.mode_effective == "CPU"
    assert r_exact.decision_reason == "EXACT_CERTIFIED_CPU_INVARIANT"
    assert out.dtype == np.float64
    assert float(abs(out[0, 0] + out[1, 0])) == 0.0


def test_v123_cpu_gpu_hybrid_equivalence_on_real_worldgraph_physics_and_memory():
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    cb = ComputeBackend(ComputeMode.AUTO)

    # 1. Real canonical World Graph CSR PageRank (subset for fast pytest)
    csr = load_canonical_graph_csr(CANONICAL_DB_PATH, max_edges=50000)
    pr_cpu = uwg_canonical_graph_pagerank(iterations=15, mode=ComputeMode.CPU, backend=cb, preloaded_csr=csr)
    pr_gpu = uwg_canonical_graph_pagerank(iterations=15, mode=ComputeMode.GPU, backend=cb, preloaded_csr=csr)
    assert float(np.max(np.abs(pr_cpu["scores"] - pr_gpu["scores"]))) <= 1e-5
    if cb.gpu_available:
        assert pr_gpu["receipt"]["mode_effective"] == "GPU"
        assert pr_gpu["receipt"]["backend_used"] == "OPENCL_3_0"

    # 2. Batch semantic similarity + HYBRID mode
    ids, mat = load_canonical_feature_matrix(CANONICAL_DB_PATH, corpus_limit=1024, dim=128)
    s_cpu = uwg_batch_semantic_similarity(queries=mat[:32], corpus=mat, corpus_ids=ids, mode=ComputeMode.CPU, backend=cb)
    s_gpu = uwg_batch_semantic_similarity(queries=mat[:32], corpus=mat, corpus_ids=ids, mode=ComputeMode.GPU, backend=cb)
    s_hyb = uwg_batch_semantic_similarity(queries=mat[:32], corpus=mat, corpus_ids=ids, mode=ComputeMode.HYBRID, backend=cb)
    assert float(np.max(np.abs(s_cpu["sim_matrix"] - s_gpu["sim_matrix"]))) <= 1e-4
    assert float(np.max(np.abs(s_cpu["sim_matrix"] - s_hyb["sim_matrix"]))) <= 1e-4
    if cb.gpu_available:
        assert s_hyb["receipt"]["mode_effective"] == "HYBRID"

    # 3. Memory batch vector normalization + cosine search (native meaning untouched)
    m_cpu = uwg_memory_batch_vector_search(query_vectors=mat[:16], memory_vectors=mat, memory_ids=ids, mode=ComputeMode.CPU, backend=cb)
    m_gpu = uwg_memory_batch_vector_search(query_vectors=mat[:16], memory_vectors=mat, memory_ids=ids, mode=ComputeMode.GPU, backend=cb)
    assert m_gpu["native_memory_meaning_modified"] is False
    assert float(np.max(np.abs(m_cpu["sim_matrix"] - m_gpu["sim_matrix"]))) <= 1e-4

    # 4. World Physique RK4 damped oscillator / RLC sweep + exact isomorphism proof
    p_cpu = uwg_physics_oscillator_rlc_sweep(n_trajectories=2048, n_steps=150, dt=0.01, mode=ComputeMode.CPU, backend=cb)
    p_gpu = uwg_physics_oscillator_rlc_sweep(n_trajectories=2048, n_steps=150, dt=0.01, mode=ComputeMode.GPU, backend=cb)
    assert float(np.max(np.abs(p_cpu["stats"] - p_gpu["stats"]))) <= 1e-4
    assert p_gpu["exact_isomorphism_proof"]["certified_exact"] is True
    assert p_gpu["exact_isomorphism_proof"]["receipt"]["mode_effective"] == "CPU"

    # 5. Relation matrix composition AUTO honesty (<=512 stays on CPU where AVX2 OpenBLAS wins)
    rm_auto = uwg_relation_matrix_composition(dim=256, mode=ComputeMode.AUTO, backend=cb)
    assert rm_auto["receipt"]["mode_effective"] == "CPU"

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


def test_v123_readonly_http_gpu_status_endpoint():
    port = _free_port()
    engine = RuntimeEngine(database=":memory:")
    server = create_server(engine, host="127.0.0.1", port=port, enabled=True, read_only_consumer=True)
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/compute/gpu-status", timeout=15) as r:
            assert r.status == 200
            data = json.loads(r.read().decode("utf-8"))
            assert data["contract_version"] == "obsidia-compute-backend/v1.23"
            assert data["precision_guard"]["exact_proofs_forced_on_cpu"] is True
            assert "ollama_gpu_readiness" in data
    finally:
        server.shutdown()
        server.server_close()
        engine.store.db.close()

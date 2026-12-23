# OBSIDIA GPU COMPUTE — Contrat Transversal d'Intégration (`obsidia-compute-backend/v1.23`)

## 1. Principes & Frontières d'Autorité

- **Contrat partagé** : `worldgraph.compute_backend.ComputeBackend` (implémenté en Python + `opencl.dll` natif sans dépendance externe, zéro modification système, zéro nouveau runtime cognitif).
- **Modes pris en charge** : `AUTO`, `CPU`, `GPU`, `HYBRID`.
- **Politique de précision non négociable (KX108 & preuves exactes)** :
  - `PrecisionPolicy.EXACT_CERTIFIED_CPU` : **obligatoire** pour KX108, preuves formelles, hachages, invariants exacts et identités FP64 (`fp64=False` confirmé sur Intel UHD Graphics). Même si l'appelant demande `mode=GPU`, le routeur force `CPU` et émet le reçu `EXACT_CERTIFIED_CPU_INVARIANT`.
  - `PrecisionPolicy.FP32_GPU_VERIFIED` : autorisé pour les calculs flottants massivement parallèles vérifiés par tests CPU/GPU reproductibles (`max_abs_error <= tol`).
- **Gouvernance respectée** : aucun dépôt voisin (Brody, World Physique, Obsidia P1) n'a été modifié depuis `universal-world-graph`. Chaque chantier réutilise ce contrat sur son propre périmètre.

## 2. Raccordement par Chantier Obsidia

| Chantier | Opérations adaptées au GPU | Opérations conservées sur CPU exact | Point d'entrée / Contrat |
|---|---|---|---|
| **World Graph (implémenté V1.23)** | PageRank/diffusion CSR (`spmv_csr_iterations`), similarité sémantique par lots (`batch_cosine_similarity`), compositions matricielles denses `≥ 1024×1024` (`dense_matmul`) | Preuves canoniques, Anti-Ouroboros, SQLite canonique (`FREEZE=HOLD`), matmul `≤ 512×512` (OpenBLAS AVX2 plus rapide) | `worldgraph/compute_backend.py`, `worldgraph/gpu_worldgraph_ops.py`, `GET /v1/compute/gpu-status` |
| **World Physique** | Balayages paramétriques ODE/RK4 (`batch_oscillator_rk4` : `~30×` sur Intel UHD), simulations répétitives et grilles de stabilité | Vérifications analytiques exactes d'isomorphisme et bilans de conservation certifiés | Contrat `ComputeBackend.batch_oscillator_rk4` + politique `EXACT_CERTIFIED_CPU` |
| **Mémoire** | Normalisation L2 (`batch_l2_normalize`) et recherche vectorielle par lots (`batch_cosine_similarity`) sur matrices de représentations | Sémantique native de la mémoire, provenance, identités canoniques et écritures | `uwg_memory_batch_vector_search` (`native_memory_meaning_modified=False`) |
| **Brody** | Projections matricielles lourdes (`≥ 1024×1024`) et lots d'embeddings/similarités linguistiques compatibles | Compréhension grammaticale, sélecteur cognitif, arbitrage KX108 et preuves | Import lecture seule du contrat `ComputeBackend` (`AUTO` par défaut) |
| **IA locales (Ollama / Qwen / Mistral)** | Inférence **Vulkan iGPU** (`100% GPU` pour modèles 3B, `GPU`/`HYBRID` pour modèles 7B comme `qwen2.5:7b-instruct` ou `mistral:7b`) | Modèles CPU fonctionnels inchangés tant que l'utilisateur ne bascule pas | Lancer via `.\scripts\launch_ollama_vulkan_gpu_v123.ps1` (`OLLAMA_VULKAN=1` + `OLLAMA_IGPU_ENABLE=1`) |
| **Interface Obsidia / Explorer V1.22** | Rendu WebView2/ANGLE DX12 natif pour graphes Cytoscape + télémétrie matérielle lecture seule | Aucune autorité d'écriture | `GET /v1/compute/gpu-status` |

## 3. Reçu d'Exécution Obligatoire (`ComputeExecutionReceipt`)

Aucune fonction ne peut déclarer « GPU actif » sans retourner ce reçu réel :
- `op_name`, `mode_requested`, `mode_effective`, `backend_used`, `device_name`, `precision_policy`
- `decision_reason`, `total_ms`, `transfer_ms`, `kernel_ms` (mesuré par `clGetEventProfilingInfo` matériel), `vram_bytes_allocated`, `fallback_triggered`.

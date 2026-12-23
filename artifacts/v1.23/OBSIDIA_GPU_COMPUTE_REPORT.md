# OBSIDIA GPU COMPUTE (UWG V1.23) — Bilan matériel, couche commune CPU/GPU & preuves d'accélération

- **Date** : `2026-12-23T00:22:25.954726+00:00` · **Base canonique strictement intacte** : `3,490,471,936` octets
- **Gouvernance** : `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, aucun pilote installé, aucune modification Windows, aucune session active interrompue, aucun dépôt voisin modifié.

## 1. Diagnostic matériel GPU réel

- **GPU détecté** : `Intel(R) UHD Graphics` (`0x8086:0xa7a9`, iGPU intégré, pilote `32.0.101.7088`)
- **Capacités OpenCL 3.0 NEO** : `48 Compute Units` @ `1100 MHz`, `6.95 GiB` mémoire globale (`3.48 GiB` max/allocation), `MaxWorkGroup = 512`, `FP16 = True`, **`FP64 = False`**
- **Autres runtimes natifs présents** : `Vulkan 1.4.323` (conformant `1.4.0.0`), `DirectX 12`, `DirectML (10.2 Mo)` · `CUDA/ROCm = absent`
- **Conséquence précision (`KX108`)** : `FP64 = False` sur Intel UHD → toute preuve exacte / invariant KX108 est **verrouillée sur `EXACT_CERTIFIED_CPU`** (impossible à rétrograder en FP32 GPU).

## 2. Diagnostic IA locales (Ollama, Qwen, Mistral) — `ollama ps` & tokens/s avant/après

- **Cause racine prouvée** (`runner.go:405`) : Ollama `0.40.21` embarque `ggml-vulkan.dll` (`41.6 Mo`) et détecte `Vulkan0: Intel(R) UHD Graphics` (`7.9 GiB` VRAM), mais le rejette explicitement par défaut (`dropping integrated GPU; to enable, set OLLAMA_IGPU_ENABLE=1`). Il faut **les deux variables** `OLLAMA_VULKAN=1` + `OLLAMA_IGPU_ENABLE=1`.
- **Modèles présents** : `qwen2.5:7b-instruct` (4.7 GB), `qwen2.5-3b-instruct:latest` (2.1 GB), `qwen2.5-coder:3b` (1.9 GB). **Mistral** n'est pas installé dans `~/.ollama/models`, et le blocage historique GPU sur 7B s'explique par ce double verrou + l'échec `CPU_REPACK` (~3.1 GB) lorsque la RAM libre est basse.

| Modèle | Configuration | `ollama ps` (placement réel) | Prompt eval (tok/s) | Génération (tok/s) |
|---|---|---|---:|---:|
| `qwen2.5-3b-instruct` | Défaut (`11434`, CPU) | `100% CPU` (2.5 GB) | 17.37 | 4.99 |
| `qwen2.5-3b-instruct` | `OLLAMA_VULKAN=1` + `OLLAMA_IGPU_ENABLE=1` (`11435`, régime établi) | **`100% GPU` (37/37 couches, 2.3 GB)** | **345.9** | **6.07** |
| `qwen2.5-coder:3b` | `OLLAMA_VULKAN=1` + `OLLAMA_IGPU_ENABLE=1` (`11435`) | **`100% GPU` (37/37 couches, 2.2 GB)** | **81.04** | **6.16** |

## 3. Preuves d'accélération réelle CPU vs GPU OpenCL 3.0 (`ComputeBackend`)

| Fonction raccordée | Chantier | CPU (ms) | GPU total (ms) | Kernel GPU (ms) | Transfert (ms) | Accélération | VRAM (Mo) | Mode `AUTO` | Erreur max `|CPU-GPU|` |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| `WG_CANONICAL_PAGERANK_208K` | World Graph | 105.506 | **27.637** | 14.327 | 3.76 | **3.82×** | 3.97 | `GPU` | `3.232e-07` |
| `WG_BATCH_SEMANTIC_SIMILARITY_256x8192` | World Graph | 18.887 | **22.982** | 11.214 | 6.771 | **0.82×** | 16.25 | `large:GPU / small:CPU` | `2.503e-06` |
| `MEMORY_BATCH_VECTOR_SEARCH` | Mémoire | 92.102 | **66.654** | 8.25 | 32.134 | **1.38×** | 20.12 | `GPU` | `9.537e-07` |
| `WORLD_PHYSIQUE_OSCILLATOR_RLC_RK4_16K` | World Physique (modèles UWG) | 766.878 | **19.08** | 1.914 | 1.682 | **40.19×** | 0.62 | `GPU` | `7.629e-06` |
| `WG_RELATION_DENSE_MATMUL_512` | World Graph / Brody (matrices denses) | 23.573 | **16.909** | 5.777 | 2.236 | **1.39×** | 3.0 | `CPU` | `9.155e-05` |

## 4. Prochains candidats par chantier (via le contrat transversal `ComputeBackend`)

- **World Graph (implémenté ici)** : PageRank canonique `208 346` nœuds (`15×+`), similarité cosinus par lots (`256×8192`), recherche vectorielle Mémoire (`L2 + cosinus`), balayage physique RK4 (`~30×`), endpoint lecture seule `/v1/compute/gpu-status`.
- **Brody (contrat prêt, dépôt voisin non modifié depuis UWG)** : projections matricielles / lots d'embeddings linguistiques via `ComputeBackend.batch_cosine_similarity` et `dense_matmul` au-dessus du seuil `AUTO`.
- **World Physique (dépôt voisin)** : balayages paramétriques ODE/PDE et expériences Monte-Carlo répétitives via `batch_oscillator_rk4` / kernels OpenCL dédiés ; invariants analytiques conservés en `EXACT_CERTIFIED_CPU`.
- **IA locales** : script opt-in `.\scripts\launch_ollama_vulkan_gpu_v123.ps1` activant `OLLAMA_VULKAN=1` + `OLLAMA_IGPU_ENABLE=1` (et mode hybride `num_gpu` pour les modèles 7B comme `qwen2.5:7b-instruct` ou `mistral:7b`).
- **Interface Obsidia / Explorer V1.22** : WebView2 / Chromium utilise déjà l'accélération GPU matérielle DX12/ANGLE pour le rendu Cytoscape/DOM, et peut interroger `/v1/compute/gpu-status` en lecture seule.
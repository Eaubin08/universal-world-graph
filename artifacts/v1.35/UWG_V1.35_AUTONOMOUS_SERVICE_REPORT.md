# UWG V1.35 — Rapport de Preuve du Service Autonome Local (Indépendant d'AGY)

- **Date** : `2026-12-24T02:35:06.891672+00:00`
- **Verdict global** : `ALL_PROOFS_PASSED`
- **Base canonique** : `3,494,367,232` octets (intacte : `True`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Durée totale des preuves** : `34.31 s`

## 1. Preuves d'indépendance vis-à-vis d'AGY et de robustesse opérationnelle

| Preuve | Résultat | Détail vérifié |
|---|---|---|
| **A. Isolation IA externe & AGY OFF** | `PASS` | `UWG_EXTERNAL_AI_DISABLED=1`, clés API purgées : `['OPENAI_API_KEY', 'GEMINI_API_KEY', 'GROQ_API_KEY']`, `windows_autostart_modified=False` |
| **B. Verrou mono-instance** | `PASS` | 2e worker refusé avec code `2` (`REJECTED_CONCURRENT_INSTANCE`) |
| **C. Détection autonome `inbox/` & architecture** | `PASS` | `10` unités acquises sans commande d'agent, `162` termes dynamiques, `7` branches dérivées |
| **D. Contradictions auto, révision & rollback** | `PASS` | HOLD indécidable (`1`), résolution corroborée >=2 sources (`1`), révision source (`1`), propagation dépendants (`1`), rollback prouvé (`True`) |
| **E. Arrêt brutal (`proc.kill`) & reprise** | `PASS` | Verrou mort récupéré (`PID=10660`), `6/6` unités après reprise, **0 perte, 0 doublon** |
| **F. Pause disque bas sans remplir C:** | `PASS` | `4.2 GB < 10.0 GB` -> `PAUSED_LOW_DISK_SPACE` (`0` écriture), reprise propre (`1` unité) au retour de l'espace libre |

## 2. Résolution du sens contextualisée (Section 3)

- Mot identique sans contexte (`graphene`) ≠ `SENSE_IDENTITY` : `True` (`['LEXICAL_MATCH_CANDIDATE']`)
- Mot identique avec contexte résolu (`graphene supercapacitor Helmholtz double layer`) -> `SENSE_IDENTITY_CONTEXTUALIZED` : `True`
- Variante morphologique (`convective`) conservée en `MORPHOLOGICAL_CANDIDATE` : `True`

## 3. Mesure strictement séparée en 4 axes (Recherche ≠ Compréhension)

1. **Acquisition** : `10` unités acquises, `11` jobs traités, `162` termes.
2. **Qualification** : `1` causalité attestée (>=2 sources), `1` contradiction en HOLD, `1` résolue réversiblement.
3. **Consommation native Brody MEGA11** : `3/3` PASS (`2` tours attestés).
4. **Inférences véritables** : `3/3` vérifiées (un hit de recherche seul ne compte jamais comme compréhension).

| Cas Brody MEGA11 (A/B aveugle) | Sans UWG | Avec UWG V1.35 | Verdict |
|---|---|---|---|
| `v135_autonomously_learned_crispr_pam` | `INSUFFICIENT_EVIDENCE` | `SUCCESS` | `PASS` |
| `v135_undecidable_contradiction_mycorrhizal` | `INSUFFICIENT_EVIDENCE` | `CONTRADICTION_PRESERVED` | `PASS` |
| `v135_honest_abstention_unseen_fiction` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | `PASS` |

## 4. Références d'exploitation
- Guide & Matrice des dépendances natives : `docs/AUTONOMOUS_SERVICE_V135_GUIDE.md`
- Commande PowerShell locale : `scripts/uwg_autonomous_service.ps1`
- Preuve JSON complète : `artifacts/v1.35/UWG_V1.35_AUTONOMOUS_SERVICE_PROOF.json`

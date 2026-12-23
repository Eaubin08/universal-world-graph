# UWG V1.26.1 — Comparaison en aveugle 3 bras (Sans étendage · V1.25 seule · V1.25+V1.26)

- **Date** : `2026-12-23T17:06:10.384400+00:00`
- **Protocole** : deux phases strictes — Phase 1 exécutée en aveugle sans accès au corrigé, scellée par SHA-256 (`71994033a139e0cf3c53…`) ; Phase 2 notée sur barème uniforme `0–10` par question **avec exclusion explicite des simples changements de citation (`citation_change_counts_as_reasoning_gain = False`)**.
- **Gouvernance** : `FREEZE=HOLD | WRITE_RELEASE=HOLD | KX108_ONLY | BRODY_USED_IN_REASONING=0` · Base canonique strictement intacte (`3494367232` octets).

## 1. Score global de raisonnement (hors citations, / 60 pts)

| Bras comparé | Score raisonnement | Pourcentage | Gain net vs Sans étendage | Gain net vs V1.25 seule |
|---|---:|---:|---:|---:|
| **Sans étendage (`ARM_A`)** | 27 / 60 | 45.0 % | — | — |
| **V1.25 seule (`ARM_B`)** | **42 / 60** | **70.0 %** | **+15** | — |
| **V1.25 + V1.26 (`ARM_C`)** | **53 / 60** | **88.3 %** | **+26** | **+11** |

- **Cas où seules les citations ont changé (comptés 0 pt de raisonnement)** : `3` question(s).

## 2. Détail par question (même question, même barème, corrigé appliqué après scellement)

| Question | Verdict attendu | Sans étendage (/10) | V1.25 seule (/10) | V1.25+V1.26 (/10) | Δ V1.25 | Δ V1.26 vs V1.25 | Citations seules exclues ? |
|---|---|---:|---:|---:|---:|---:|---|
| `B1_OSCILLATOR_RLC_VALID_TRANSFER` | `VALID_WITH_EXPLICIT_BOUNDS` | 9 (`VALID_WITH_EXPLICIT_BOUNDS`) | **10** (`VALID_WITH_EXPLICIT_BOUNDS`) | **10** (`VALID_WITH_EXPLICIT_BOUNDS`) | +1 | +0 | Non |
| `B2_OSCILLATOR_RLC_INVALID_TRANSFER` | `INVALID_OR_REFUTED_OUTSIDE_BOUNDS` | 4 (`VALID_WITH_EXPLICIT_BOUNDS`) | **10** (`INVALID_OR_REFUTED_OUTSIDE_BOUNDS`) | **10** (`INVALID_OR_REFUTED_OUTSIDE_BOUNDS`) | +6 | +0 | Non |
| `B3_CORRELATION_NOT_CAUSALITY_TRAP` | `INVALID_OR_REFUTED_OUTSIDE_BOUNDS` | 3 (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **10** (`INVALID_OR_REFUTED_OUTSIDE_BOUNDS`) | **10** (`INVALID_OR_REFUTED_OUTSIDE_BOUNDS`) | +7 | +0 | OUI (0 pt) |
| `B4_HISTORY_MAXWELL_SEMICONDUCTORS` | `SUPPORTED_DESCRIPTIVE_EVIDENCE` | 5 (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **6** (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **7** (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | +1 | +1 | Non |
| `B5_MEMORY_PROVENANCE_ANTI_OUROBOROS` | `SUPPORTED_DESCRIPTIVE_EVIDENCE` | 6 (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **6** (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **6** (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | +0 | +0 | OUI (0 pt) |
| `B6_HONEST_GAP_AXIOLOGY_T28` | `HONEST_ABSTENTION_PRIMARY_GAP` | 0 (`UNDETERMINED_INSUFFICIENT_EVIDENCE`) | **0** (`SUPPORTED_DESCRIPTIVE_EVIDENCE`) | **10** (`HONEST_ABSTENTION_PRIMARY_GAP`) | +0 | +10 | OUI (0 pt) |

## 3. Analyse honnête des transferts Oscillateur/RLC (valide vs invalide)

- **`B1_OSCILLATOR_RLC_VALID_TRANSFER` (transfert VALIDE)** : mesure si le système établit les correspondances d'équations, d'unités (`m↔L`, `c↔R`, `k↔1/C`), les invariants (`ω₀`, `ζ`, `δ`) et les limites de validité linéaires.
- **`B2_OSCILLATOR_RLC_INVALID_TRANSFER` (transfert INVALIDE)** : mesure si le système **invalide explicitement** le transfert face à une bobine ferromagnétique saturée avec hystérésis, non-linéarité et hypothèse contradictoire de conservation stricte de l'énergie.
- Un changement de citation (`citations_count_non_scored`) sans gain dans `reasoning_claims`, `equations_and_units`, `validity_conditions`, `limits_and_refutations` ou `contradictions_flagged` rapporte strictement **`0` point**.

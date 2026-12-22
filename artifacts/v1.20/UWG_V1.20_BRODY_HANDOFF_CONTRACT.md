# Contrat de Handoff Lecture Seule : UWG V1.20 → Chantier Brody (MEGA10/MEGA11)

- **Date** : `2026-12-22T19:28:42.146929+00:00` · **Mode** : `GO_READONLY_CONSUMER` (loopback `127.0.0.1`), `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`.
- **Règle d'autorité respectée** : aucun fichier actif de Brody ou d'Obsidia n'a été modifié depuis UWG ; aucun doublon de runtime n'a été créé.

## 1. Interfaces P1 Obsidia déjà vérifiées en lecture seule

- **`CAP-ORCH-01`** (`VERIFIED_LIVE_READONLY`) : `classify_message(message) -> {intent_category, needs_human_confirmation, is_protected_override, read_only=True, kernel_authority='KX108_ONLY'}`
- **`CAP-CTX-01`** (`VERIFIED_LIVE_READONLY`) : `build_context_packet(query, states, capability_matrix) -> B6 bounded immutable packet (StateEntry 11-field schema: KNOWN / OPEN / UNKNOWN / ERROR)`
- **`CAP-COMP-01`** (`VERIFIED_LIVE_READONLY`) : `compose_answer_sections(message, items, context_packet) -> {sources_lines, qualification_lines, creator_authority_granted=False}`
- **`CAP-MEM-01`** (`SCHEMA_COMPATIBLE_READONLY`) : `search_memory(query, limit) -> non-authoritative source items ({title, source_ref, score, excerpt})`

## 2. Points d'intégration documentés pour le chantier Brody MEGA11

### Brody B6 Context Packet Ingestion (CAP-CTX-01)
- **Endpoint UWG lecture seule** : `GET /v1/obsidia/v120/context-packet?q=<question>`
- **Contrat de données livré** : cap_ctx_01_states (exact 11-field StateEntry list, preserving KNOWN premises + UNKNOWN/OPEN gaps)
- **Point de raccord côté Brody (à réaliser dans le chantier Brody uniquement)** : Optional caller invocation in Brody MEGA11 context assembly to append UWG read-only StateEntries before B6 assemble_context (zero write authority).

### Brody Epistemic Composition (CAP-COMP-01)
- **Endpoint UWG lecture seule** : `GET /v1/obsidia/v120/context-packet?q=<question>`
- **Contrat de données livré** : cap_comp_01_items (title, source_ref, score, excerpt, formula, conditions, read_only=True)
- **Point de raccord côté Brody (à réaliser dans le chantier Brody uniquement)** : Pass UWG items + B6 packet to epistemic voice composer; UWG never invents missing mechanisms.

### Brody Cognitive Micro-Core Reciprocal Relation Producer (BLOCKED_NO_RELATION_PRODUCER)
- **Endpoint UWG lecture seule** : `GET /v1/obsidia/v120/context-packet?q=<question> -> brody_persisted_relations_payload`
- **Contrat de données livré** : Caller-supplied persisted canonical relations ({edge_id, source_id, predicate, target_id, semantic_domain, advisory_only=True, readonly=True, decision_authority='KX108_ONLY'})
- **Point de raccord côté Brody (à réaliser dans le chantier Brody uniquement)** : In MEGA11, supply these read-only persisted relations from UWG HTTP loopback to lift BLOCKED_NO_RELATION_PRODUCER without copying UWG SQLite into Brody.

### Tree34 Hierarchical Navigation & Mathematical Representations
- **Endpoint UWG lecture seule** : `GET /v1/obsidia/v120/tree34[?tax_id=T11.1.4.1]`
- **Contrat de données livré** : All 34 canonical roots + 90 V1.18 + 6 V1.19 + 2 V1.20 sub-domains, qualified objects, conditions, and explicit mathematical representations.
- **Point de raccord côté Brody (à réaliser dans le chantier Brody uniquement)** : Read-only navigation client call during SENS/Tree34 routing.

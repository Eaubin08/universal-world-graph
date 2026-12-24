"""Optional loopback-only JSON HTTP facade; never enabled implicitly."""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from .contracts import WorldGraphRequest

def create_server(engine, host="127.0.0.1", port=8765, *, enabled=False, read_only_consumer=False):
    if not enabled: raise RuntimeError("HTTP API is disabled; pass enabled=True explicitly")
    if host not in {"127.0.0.1","::1","localhost"}: raise ValueError("HTTP API may bind only to loopback")
    from .consumer_release_v109 import READ_ONLY_GET_PATHS, READ_ONLY_POST_PATHS, READ_ONLY_HTTP_ENDPOINTS
    if read_only_consumer:
        engine.store.db.execute("PRAGMA query_only = ON")
    class Handler(BaseHTTPRequestHandler):
        def _json(self, status, value):
            body=json.dumps(value,ensure_ascii=False).encode()
            self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def _html(self, status, html_text):
            body=html_text.encode("utf-8")
            self.send_response(status); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def _static_bytes(self, status, data, content_type):
            self.send_response(status); self.send_header("Content-Type",content_type); self.send_header("Cache-Control","public, max-age=86400"); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)
        def _forbidden_readonly(self, method, path):
            self._json(403,{
                "status":"FORBIDDEN",
                "error":"READ_ONLY_CONSUMER_MODE",
                "method":method,
                "path":path,
                "freeze_mutations":"HOLD",
                "write_release":"HOLD",
                "readonly_consumer_release":"GO_READONLY_CONSUMER",
                "kx108_authority":"UNCHANGED",
                "allowed_endpoints":READ_ONLY_HTTP_ENDPOINTS,
            })
        def _body(self):
            length=int(self.headers.get("Content-Length","0"))
            if length<=0 or length>1_000_000: raise ValueError("Invalid request body size")
            return json.loads(self.rfile.read(length))
        def do_GET(self):
            from urllib.parse import urlparse,parse_qs
            parsed=urlparse(self.path)
            if read_only_consumer and parsed.path not in READ_ONLY_GET_PATHS:
                self._forbidden_readonly("GET", parsed.path); return
            query=parse_qs(parsed.query)
            try:
                if parsed.path in {"/","/ui"}:
                    from .readonly_ui_v111 import render_readonly_explorer_html
                    self._html(200,render_readonly_explorer_html()); return
                if parsed.path=="/v122":
                    self.send_response(302)
                    self.send_header("Location","/v122/"+("?"+parsed.query if parsed.query else ""))
                    self.end_headers(); return
                if parsed.path in {"/v122/","/v122/styles.css","/v122/app.js","/v122/cytoscape.min.js"}:
                    from pathlib import Path as _P
                    ui_dir=_P(__file__).resolve().parents[1]/"apps"/"uwg-explorer-rust"/"ui"
                    if parsed.path=="/v122/":
                        self._html(200,(ui_dir/"index.html").read_text(encoding="utf-8")); return
                    elif parsed.path=="/v122/styles.css":
                        self._static_bytes(200,(ui_dir/"styles.css").read_bytes(),"text/css; charset=utf-8"); return
                    elif parsed.path=="/v122/app.js":
                        self._static_bytes(200,(ui_dir/"app.js").read_bytes(),"application/javascript; charset=utf-8"); return
                    elif parsed.path=="/v122/cytoscape.min.js":
                        self._static_bytes(200,(ui_dir/"cytoscape.min.js").read_bytes(),"application/javascript; charset=utf-8"); return
                if parsed.path in {"/v122-rollback","/v122-rollback/","/v122-rollback/styles.css","/v122-rollback/app.js"}:
                    from pathlib import Path as _P
                    rb_dir=_P(__file__).resolve().parents[1]/"apps"/"uwg-explorer-rust"/"ui_v122_rollback"
                    if parsed.path in {"/v122-rollback","/v122-rollback/"}:
                        self._html(200,(rb_dir/"index.html").read_text(encoding="utf-8")); return
                    elif parsed.path=="/v122-rollback/styles.css":
                        self._static_bytes(200,(rb_dir/"styles.css").read_bytes(),"text/css; charset=utf-8"); return
                    elif parsed.path=="/v122-rollback/app.js":
                        self._static_bytes(200,(rb_dir/"app.js").read_bytes(),"application/javascript; charset=utf-8"); return
                if parsed.path=="/static/cytoscape.min.js":
                    from pathlib import Path as _P
                    js_file=_P(__file__).resolve().parent/"static"/"cytoscape.min.js"
                    self._static_bytes(200,js_file.read_bytes(),"application/javascript; charset=utf-8"); return
                if parsed.path=="/favicon.ico":
                    self.send_response(204); self.end_headers(); return
                if parsed.path=="/v1/records":
                    result=engine.public_api.records(query.get("kind",["knowledge"])[0],int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/explorations":
                    result=engine.public_api.exploration_action("list",query=query.get("query",[""])[0],status=query.get("status",[None])[0],domain=query.get("domain",[None])[0],limit=int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/doctrine/dimensions":
                    result=engine.public_api.doctrinal_dimensions()
                elif parsed.path=="/v1/doctrine/methods":
                    result=engine.public_api.doctrinal_methods(query=query.get("query",[""])[0],domain=query.get("domain",[""])[0],limit=int(query.get("limit",[20])[0]))
                elif parsed.path=="/v1/assertions/revisions":
                    record_id=query.get("record_id",[None])[0]
                    if not record_id: raise ValueError("record_id is required")
                    result=engine.public_api.revision_history(record_id,int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/native-memory/records":
                    result=engine.public_api.native_memory("list",kind=query.get("kind",["MemoryRepresentation"])[0],limit=int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/scientific-campaign/status":
                    result=engine.public_api.scientific_campaign("status",campaign_id=query.get("campaign_id",[""])[0])
                elif parsed.path=="/v1/patrimony/metrics":
                    result=engine.public_api.patrimony("metrics")
                elif parsed.path=="/v1/frieze/timeline":
                    from .frieze_query_v108 import query_frieze_timeline_v108
                    sy=query.get("start_year",[None])[0]
                    ey=query.get("end_year",[None])[0]
                    result=query_frieze_timeline_v108(
                        None,
                        temporality=query.get("temporality",[None])[0],
                        domain=query.get("domain",[None])[0],
                        start_year=int(sy) if sy is not None else None,
                        end_year=int(ey) if ey is not None else None,
                        trace_from=query.get("trace_from",[None])[0],
                        max_depth=int(query.get("max_depth",[4])[0]),
                        limit=int(query.get("limit",[50])[0]),
                        conn=engine.store.db,
                    )
                elif parsed.path=="/v1/taxonomy/v118/tree":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    result=ObsidiaSemanticTaxonomyReader().get_taxonomy_tree()
                elif parsed.path=="/v1/taxonomy/v118/node":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    tid=query.get("tax_id",[""])[0]
                    if not tid: raise ValueError("tax_id is required")
                    result=ObsidiaSemanticTaxonomyReader().get_discipline_detail(
                        engine.store.db,
                        tid,
                        limit=int(query.get("limit",[20])[0]),
                    )
                elif parsed.path=="/v1/taxonomy/v118/bridges":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    result={
                        "status":"OK",
                        "read_only":True,
                        "bridges":ObsidiaSemanticTaxonomyReader().get_bridges(
                            tax_id=query.get("tax_id",[None])[0],
                        ),
                    }
                elif parsed.path=="/v1/taxonomy/v118/search-context":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    result=ObsidiaSemanticTaxonomyReader().search_by_semantic_context(
                        engine.store.db,
                        query.get("q",[""])[0],
                        limit=int(query.get("limit",[8])[0]),
                    )
                elif parsed.path=="/v1/brody/v118/contract":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    from .brody_knowledge_interface_v118 import get_brody_read_contract_v118
                    result=get_brody_read_contract_v118(ObsidiaSemanticTaxonomyReader())
                elif parsed.path=="/v1/brody/v118/unit":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    from .brody_knowledge_interface_v118 import get_typed_knowledge_unit_v118
                    nid=query.get("node_id",[""])[0]
                    if not nid: raise ValueError("node_id is required")
                    result=get_typed_knowledge_unit_v118(engine.store.db,ObsidiaSemanticTaxonomyReader(),nid)
                elif parsed.path=="/v1/brody/v118/mobilize":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    from .brody_knowledge_interface_v118 import mobilize_knowledge_for_brody_v118
                    result=mobilize_knowledge_for_brody_v118(
                        engine.store.db,
                        ObsidiaSemanticTaxonomyReader(),
                        query.get("q",[""])[0],
                        limit_used=int(query.get("limit_used",[8])[0]),
                        limit_retrieved_only=int(query.get("limit_retrieved_only",[8])[0]),
                    )
                elif parsed.path=="/v1/brody/v118/cases":
                    from .tree34_taxonomy_v118 import ObsidiaSemanticTaxonomyReader
                    from .brody_knowledge_interface_v118 import run_brody_research_cases_v118
                    result=run_brody_research_cases_v118(engine.store.db,ObsidiaSemanticTaxonomyReader())
                elif parsed.path=="/v1/semantic/v119/bilan":
                    from .semantic_qualification_v119 import DEFAULT_V119_DB_PATH
                    import sqlite3 as _sq
                    _c=_sq.connect(f"file:{DEFAULT_V119_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                    try:
                        _r=_c.execute("SELECT value FROM v119_meta WHERE key='summary_json'").fetchone()
                        result=json.loads(_r[0]) if _r else {"status":"NOT_BUILT"}
                    finally:
                        _c.close()
                elif parsed.path=="/v1/semantic/v119/search":
                    from .semantic_relevance_v119 import search_semantic_relevance_v119
                    with engine.store._lock:
                        result=search_semantic_relevance_v119(
                            engine.store.db,
                            query.get("q",[""])[0],
                            limit_qualified=int(query.get("limit_qualified",[8])[0]),
                            limit_rejected=int(query.get("limit_rejected",[10])[0]),
                        )
                elif parsed.path=="/v1/semantic/v119/battery":
                    from .semantic_relevance_v119 import run_v119_generalization_battery
                    with engine.store._lock:
                        result=run_v119_generalization_battery(engine.store.db)
                elif parsed.path=="/v1/obsidia/v120/tree34":
                    from .obsidia_native_bridge_v120 import navigate_tree34_v120
                    with engine.store._lock:
                        result=navigate_tree34_v120(
                            engine.store.db,
                            tax_id=query.get("tax_id",[None])[0],
                            limit=int(query.get("limit",[24])[0]),
                            page=int(query.get("page",[1])[0]),
                            include_technical=query.get("include_technical",["0"])[0].lower() in {"1","true","yes"},
                            nature_filter=query.get("nature",["ALL"])[0],
                            tier_filter=query.get("tier",["ALL"])[0],
                            search_q=query.get("q",[""])[0],
                        )
                elif parsed.path=="/v1/obsidia/v120/object":
                    from .obsidia_native_bridge_v120 import inspect_object_v121
                    nid=query.get("node_id",[""])[0]
                    if not nid: raise ValueError("node_id is required")
                    with engine.store._lock:
                        result=inspect_object_v121(engine.store.db,nid)
                elif parsed.path=="/v1/obsidia/v120/search-objects":
                    from .obsidia_native_bridge_v120 import search_patrimony_paginated_v121
                    with engine.store._lock:
                        result=search_patrimony_paginated_v121(
                            engine.store.db,
                            query.get("q",[""])[0],
                            include_technical=query.get("include_technical",["0"])[0].lower() in {"1","true","yes"},
                            nature_filter=query.get("nature",["ALL"])[0],
                            page=int(query.get("page",[1])[0]),
                            page_size=int(query.get("page_size",[20])[0]),
                        )
                elif parsed.path=="/v1/obsidia/v122/stack-scope":
                    from .obsidia_native_bridge_v120 import build_obsidia_stack_scope_v122_2
                    with engine.store._lock:
                        result=build_obsidia_stack_scope_v122_2(
                            engine.store.db,
                            organ_filter=query.get("organ",["ALL"])[0],
                            integration_filter=query.get("integration",["ALL"])[0],
                            tax_filter=query.get("tax_id",[""])[0],
                            question=query.get("q",[""])[0],
                        )
                elif parsed.path=="/v1/obsidia/v124/arbres34-anchor":
                    from .arbres34_native_anchor_v124 import build_arbres34_native_anchor_v124
                    with engine.store._lock:
                        result=build_arbres34_native_anchor_v124(
                            engine.store.db,
                            force_refresh=query.get("refresh",["0"])[0].lower() in {"1","true","yes"},
                        )
                elif parsed.path=="/v1/spreading/v125/summary":
                    from .spreading_contracts_v125 import get_spreading_summary_v125
                    result=get_spreading_summary_v125()
                elif parsed.path=="/v1/spreading/v125/relations":
                    from .spreading_contracts_v125 import query_typed_relations_v125
                    tid_raw=query.get("tree_id",[None])[0]
                    result=query_typed_relations_v125(
                        relation_type=query.get("type",["ALL"])[0],
                        tree_id=int(tid_raw) if (tid_raw and str(tid_raw).isdigit()) else None,
                        node_id=query.get("node_id",[""])[0],
                        tier=query.get("tier",["ALL"])[0],
                        cross_tree_only=query.get("cross_tree",["0"])[0].lower() in {"1","true","yes"},
                        limit=int(query.get("limit",[40])[0]),
                    )
                elif parsed.path=="/v1/spreading/v125/paths":
                    from .spreading_contracts_v125 import query_controlled_paths_v125
                    tid_raw=query.get("tree_id",[None])[0]
                    result=query_controlled_paths_v125(
                        tree_id=int(tid_raw) if (tid_raw and str(tid_raw).isdigit()) else None,
                        query=query.get("q",[""])[0],
                        flagship_only=query.get("flagship",["0"])[0].lower() in {"1","true","yes"},
                        limit=int(query.get("limit",[20])[0]),
                    )
                elif parsed.path=="/v1/spreading/v125/organ-packets":
                    from .spreading_contracts_v125 import export_organ_packets_v125
                    result=export_organ_packets_v125()
                elif parsed.path=="/v1/spreading/v125/ablation":
                    from .spreading_contracts_v125 import run_unseen_questions_ablation_v125
                    with engine.store._lock:
                        result=run_unseen_questions_ablation_v125(engine.store.db)
                elif parsed.path=="/v1/spreading/v126/summary":
                    from .massive_spreading_contracts_v126 import get_spreading_v126_summary
                    result=get_spreading_v126_summary()
                elif parsed.path=="/v1/spreading/v126/relations":
                    from .massive_spreading_contracts_v126 import query_v126_relations
                    tid_raw=query.get("tree_id",[None])[0]
                    result=query_v126_relations(
                        relation_type=query.get("type",["ALL"])[0],
                        angle=query.get("angle",["ALL"])[0],
                        tree_id=int(tid_raw) if (tid_raw and str(tid_raw).isdigit()) else None,
                        node_id=query.get("node_id",[""])[0],
                        cross_tree_only=query.get("cross_tree",["0"])[0].lower() in {"1","true","yes"},
                        limit=int(query.get("limit",[40])[0]),
                    )
                elif parsed.path=="/v1/spreading/v126/paths":
                    from .massive_spreading_contracts_v126 import query_v126_higher_order_paths
                    tid_raw=query.get("tree_id",[None])[0]
                    ord_raw=query.get("order",[None])[0]
                    result=query_v126_higher_order_paths(
                        path_order=int(ord_raw) if (ord_raw and str(ord_raw).isdigit()) else None,
                        tree_id=int(tid_raw) if (tid_raw and str(tid_raw).isdigit()) else None,
                        limit=int(query.get("limit",[25])[0]),
                    )
                elif parsed.path=="/v1/spreading/v126/organ-circulation":
                    from .massive_spreading_contracts_v126 import export_v126_organ_circulation
                    result=export_v126_organ_circulation()
                elif parsed.path=="/v1/spreading/v126/ablation":
                    from .massive_spreading_contracts_v126 import run_v126_quality_ablation
                    with engine.store._lock:
                        result=run_v126_quality_ablation(engine.store.db)
                elif parsed.path=="/v1/spreading/v126/blind-eval":
                    from .blind_eval_v126_1 import run_blind_3arm_comparison_v126_1
                    with engine.store._lock:
                        result=run_blind_3arm_comparison_v126_1(engine.store.db)
                elif parsed.path=="/v1/obsidia/v127/bridge-status":
                    from .brody_mega11_bridge_v127 import get_bridge_status_v127
                    with engine.store._lock:
                        result=get_bridge_status_v127(engine.store.db)
                elif parsed.path=="/v1/obsidia/v127/qualify-links":
                    from .brody_mega11_bridge_v127 import qualify_relations_on_consumption_v127
                    with engine.store._lock:
                        result=qualify_relations_on_consumption_v127(engine.store.db,query.get("q",[""])[0])
                elif parsed.path=="/v1/obsidia/v127/live-turn":
                    from .brody_mega11_bridge_v127 import run_brody_mega11_live_ab_turn_v127
                    srv_port=self.server.server_address[1]
                    q_txt=query.get("q",[""])[0]
                    if not q_txt.strip():
                        raise ValueError("q is required")
                    lang_txt=query.get("lang",["en"])[0]
                    result=run_brody_mega11_live_ab_turn_v127(
                        q_txt,
                        uwg_base_url=f"http://127.0.0.1:{srv_port}",
                        language=lang_txt if lang_txt in {"fr","en"} else "en",
                        case_id="HTTP_LIVE_TURN",
                    )
                elif parsed.path=="/v1/obsidia/v128/exploitation-status":
                    from .cognitive_exploitation_v128 import get_v128_exploitation_status
                    result=get_v128_exploitation_status()
                elif parsed.path=="/v1/obsidia/v128/deepening":
                    from .semantic_deepening_v128 import get_v128_deepening_summary
                    result=get_v128_deepening_summary()
                elif parsed.path=="/v1/obsidia/v128/transform":
                    from .cognitive_exploitation_v128 import detect_and_compute_parametric_transformation_v128
                    q_txt=query.get("q",[""])[0]
                    with engine.store._lock:
                        tx=detect_and_compute_parametric_transformation_v128(engine.store.db,q_txt)
                    result={"status":"OK" if tx else "NO_PARAMETRIC_MODEL_MATCHED","version":"1.28","read_only":True,"question":q_txt,"transformation":tx}
                elif parsed.path=="/v1/obsidia/v129/engine-status":
                    from .v129_brody_generic_coordinator import get_v129_engine_status
                    result=get_v129_engine_status()
                elif parsed.path=="/v1/obsidia/v129/contracts":
                    from .v129_patrimony_compiler import load_compiled_contracts_v129
                    dom_f=query.get("domain",[""])[0].strip().lower()
                    vc_f=query.get("validity_class",[""])[0].strip().upper()
                    all_c=load_compiled_contracts_v129()
                    filtered_c=[
                        c.to_dict() for c in all_c
                        if (not dom_f or dom_f in c.domain.lower())
                        and (not vc_f or c.validity_class.upper()==vc_f)
                    ]
                    result={"status":"OK","version":"1.29","read_only":True,"count":len(filtered_c),"contracts":filtered_c}
                elif parsed.path=="/v1/obsidia/v129/compose":
                    from .v129_brody_generic_coordinator import resolve_and_execute_generic_v129
                    q_txt=query.get("q",[""])[0]
                    tgt_v=query.get("target",[""])[0].strip() or None
                    broken_raw=query.get("broken_invariants",[""])[0]
                    broken_l=[x.strip() for x in broken_raw.split(",") if x.strip()] if broken_raw else []
                    res_c=resolve_and_execute_generic_v129(q_txt,target_variable=tgt_v,broken_invariants=broken_l)
                    result={"status":"OK" if res_c else "NO_GENERIC_CONTRACT_MATCHED","version":"1.29","read_only":True,"question":q_txt,"execution":res_c}
                elif parsed.path=="/v1/obsidia/v130/acquisition-status":
                    from .continuous_acquisition_loop_v130 import get_v130_acquisition_summary
                    result=get_v130_acquisition_summary()
                elif parsed.path=="/v1/obsidia/v130/auto-laws":
                    from .continuous_acquisition_loop_v130 import load_auto_compiled_contracts_v130
                    dom_f=query.get("domain",[""])[0].strip().lower()
                    laws=[c.to_dict() for c in load_auto_compiled_contracts_v130() if not dom_f or dom_f in c.domain.lower()]
                    result={"status":"OK","version":"1.30","read_only":True,"zero_manual_catalog_additions":True,"count":len(laws),"auto_laws":laws}
                elif parsed.path=="/v1/obsidia/v130/locked-candidates":
                    import sqlite3 as _sq
                    from .continuous_acquisition_loop_v130 import DEFAULT_V130_DB_PATH
                    lock_f=query.get("lock_code",[""])[0].strip()
                    lim=max(1,min(int(query.get("limit",["30"])[0]),100))
                    rows_out=[]
                    if DEFAULT_V130_DB_PATH.is_file():
                        _db=_sq.connect(f"file:{DEFAULT_V130_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            if lock_f:
                                cur=_db.execute("SELECT candidate_id,source_family,raw_expression,normalized_equation,qualification_status,lock_code,candidate_interpretations_json,detail_fr FROM reconstructed_candidates_v130 WHERE lock_code=? LIMIT ?",(lock_f,lim))
                            else:
                                cur=_db.execute("SELECT candidate_id,source_family,raw_expression,normalized_equation,qualification_status,lock_code,candidate_interpretations_json,detail_fr FROM reconstructed_candidates_v130 WHERE qualification_status!='AUTO_COMPILED_OPERATIONAL' LIMIT ?",(lim,))
                            for r in cur.fetchall():
                                rows_out.append({"candidate_id":r[0],"source_family":r[1],"raw_expression":r[2],"normalized_equation":r[3],"qualification_status":r[4],"lock_code":r[5],"candidate_interpretations":json.loads(r[6] or "[]"),"detail_fr":r[7]})
                        finally:
                            _db.close()
                    result={"status":"OK","version":"1.30","read_only":True,"count":len(rows_out),"candidates":rows_out}
                elif parsed.path=="/v1/obsidia/v131/semantic-status":
                    from .semantic_acquisition_loop_v131 import get_v131_semantic_acquisition_summary
                    result=get_v131_semantic_acquisition_summary()
                elif parsed.path=="/v1/obsidia/v131/lexicon":
                    from .semantic_lexicon_v131 import load_lexicon_by_symbol_v131
                    sym_f=query.get("symbol",[""])[0].strip()
                    lex_all=load_lexicon_by_symbol_v131()
                    if sym_f:
                        s_out=[s.to_dict() for s in lex_all.get(sym_f,[])]
                    else:
                        s_out=[s.to_dict() for lst in lex_all.values() for s in lst][:80]
                    result={"status":"OK","version":"1.31","read_only":True,"global_symbol_merging_forbidden":True,"count":len(s_out),"senses":s_out}
                elif parsed.path=="/v1/obsidia/v131/locked-inventory":
                    from .semantic_lexicon_v131 import inventory_v130_locked_clauses_v131
                    result=inventory_v130_locked_clauses_v131()
                elif parsed.path=="/v1/obsidia/v132/status":
                    from .cumulative_acquisition_loop_v132 import get_v132_autonomous_summary
                    result=get_v132_autonomous_summary()
                elif parsed.path=="/v1/obsidia/v132/semantic-knowledge":
                    from .cumulative_acquisition_loop_v132 import query_semantic_mobilizable_knowledge_v132
                    q_txt=query.get("q",[""])[0]
                    lim=max(1,min(int(query.get("limit",["10"])[0]),50))
                    hits=query_semantic_mobilizable_knowledge_v132(q_txt,limit=lim) if q_txt.strip() else []
                    result={"status":"OK","version":"1.32","read_only":True,"question":q_txt,"count":len(hits),"items":hits}
                elif parsed.path=="/v1/obsidia/v132/chains":
                    import sqlite3 as _sq
                    from .cumulative_acquisition_loop_v132 import DEFAULT_V132_DB_PATH
                    st_f=query.get("state",[""])[0].strip()
                    lim=max(1,min(int(query.get("limit",["30"])[0]),100))
                    ch_out=[]
                    if DEFAULT_V132_DB_PATH.is_file():
                        _db=_sq.connect(f"file:{DEFAULT_V132_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            if st_f:
                                cur=_db.execute("SELECT chain_id,chain_state,hop_count,contracts_json,input_variables_json,output_variable,effective_trees_json,e2e_final_value,e2e_final_unit FROM chains_v132 WHERE chain_state=? LIMIT ?",(st_f,lim))
                            else:
                                cur=_db.execute("SELECT chain_id,chain_state,hop_count,contracts_json,input_variables_json,output_variable,effective_trees_json,e2e_final_value,e2e_final_unit FROM chains_v132 ORDER BY chain_state DESC,hop_count DESC LIMIT ?",(lim,))
                            for r in cur.fetchall():
                                ch_out.append({"chain_id":r[0],"chain_state":r[1],"hop_count":r[2],"contracts":json.loads(r[3]),"inputs":json.loads(r[4]),"output":r[5],"effective_trees":json.loads(r[6]),"e2e_value":r[7],"e2e_unit":r[8]})
                        finally:
                            _db.close()
                    result={"status":"OK","version":"1.32","read_only":True,"count":len(ch_out),"chains":ch_out}
                elif parsed.path=="/v1/obsidia/v133/status":
                    from .continuous_cognitive_loop_v133 import get_v133_cognitive_summary
                    result=get_v133_cognitive_summary()
                elif parsed.path=="/v1/obsidia/v133/meaning-search":
                    from .cognitive_meaning_retrieval_v133 import query_cognitive_meaning_v133
                    q_txt=query.get("q",[""])[0]
                    lim=max(1,min(int(query.get("limit",["6"])[0]),30))
                    result=query_cognitive_meaning_v133(q_txt,limit=lim) if q_txt.strip() else {"status":"ABSTAIN_EMPTY_QUERY","version":"1.33","hits":[]}
                elif parsed.path=="/v1/obsidia/v133/chains":
                    import sqlite3 as _sq
                    from .cognitive_meaning_retrieval_v133 import DEFAULT_V133_DB_PATH
                    st_f=query.get("state",[""])[0].strip()
                    lim=max(1,min(int(query.get("limit",["40"])[0]),200))
                    ch_out=[]
                    if DEFAULT_V133_DB_PATH.is_file():
                        _db=_sq.connect(f"file:{DEFAULT_V133_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            if st_f:
                                cur=_db.execute("SELECT chain_id,chain_state,hop_count,contracts_json,bridge_variable,input_variables_json,output_variable,effective_trees_json,attachment_status,regime_check,e2e_final_value,e2e_final_unit FROM chains_v133 WHERE status='ACTIVE' AND chain_state=? LIMIT ?",(st_f,lim))
                            else:
                                cur=_db.execute("SELECT chain_id,chain_state,hop_count,contracts_json,bridge_variable,input_variables_json,output_variable,effective_trees_json,attachment_status,regime_check,e2e_final_value,e2e_final_unit FROM chains_v133 WHERE status='ACTIVE' ORDER BY chain_state DESC,hop_count DESC LIMIT ?",(lim,))
                            for r in cur.fetchall():
                                ch_out.append({"chain_id":r[0],"chain_state":r[1],"hop_count":r[2],"contracts":json.loads(r[3]),"bridge_variable":r[4],"inputs":json.loads(r[5]),"output":r[6],"effective_trees":json.loads(r[7]),"attachment_status":r[8],"regime_check":r[9],"e2e_value":r[10],"e2e_unit":r[11]})
                        finally:
                            _db.close()
                    result={"status":"OK","version":"1.33","read_only":True,"count":len(ch_out),"chains":ch_out}
                elif parsed.path=="/v1/obsidia/v134/status":
                    from .massive_autonomous_crawler_v134 import get_v134_autonomous_growth_summary
                    result=get_v134_autonomous_growth_summary()
                elif parsed.path=="/v1/obsidia/v134/autonomous-search":
                    from .autonomous_sense_graph_v134 import autonomous_sense_search_v134
                    q_txt=query.get("q",[""])[0]
                    lim=max(1,min(int(query.get("limit",["8"])[0]),30))
                    result=autonomous_sense_search_v134(q_txt,limit=lim) if q_txt.strip() else {"status":"ABSTAIN_EMPTY_QUERY","version":"1.34","hits":[]}
                elif parsed.path=="/v1/obsidia/v134/taxonomy-evolution":
                    import sqlite3 as _sq
                    from .autonomous_sense_graph_v134 import DEFAULT_V134_DB_PATH
                    btype_f=query.get("type",[""])[0].strip()
                    lim=max(1,min(int(query.get("limit",["50"])[0]),200))
                    br_out=[]
                    if DEFAULT_V134_DB_PATH.is_file():
                        _db=_sq.connect(f"file:{DEFAULT_V134_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            if btype_f:
                                cur=_db.execute("SELECT branch_id,branch_type,topic_key,parent_trees_json,units_count,distinct_sources_count,sample_titles_json,justification_fr,status FROM v134_discovered_branches WHERE branch_type=? ORDER BY units_count DESC LIMIT ?",(btype_f,lim))
                            else:
                                cur=_db.execute("SELECT branch_id,branch_type,topic_key,parent_trees_json,units_count,distinct_sources_count,sample_titles_json,justification_fr,status FROM v134_discovered_branches ORDER BY units_count DESC LIMIT ?",(lim,))
                            for r in cur.fetchall():
                                br_out.append({"branch_id":r[0],"branch_type":r[1],"topic_key":r[2],"parent_trees":json.loads(r[3]),"units_count":r[4],"distinct_sources_count":r[5],"sample_titles":json.loads(r[6]),"justification_fr":r[7],"status":r[8]})
                        finally:
                            _db.close()
                    result={"status":"OK","version":"1.34","read_only":True,"canonical_trees_mutated":False,"count":len(br_out),"branches":br_out}
                elif parsed.path=="/v1/obsidia/v134/fractal-corridors":
                    import sqlite3 as _sq
                    from .autonomous_sense_graph_v134 import DEFAULT_V134_DB_PATH
                    lim=max(1,min(int(query.get("limit",["40"])[0]),200))
                    fc_out=[]
                    if DEFAULT_V134_DB_PATH.is_file():
                        _db=_sq.connect(f"file:{DEFAULT_V134_DB_PATH.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            cur=_db.execute("SELECT corridor_id,source_tree,target_tree,predicate,directionality,derived_branches_json,obsidia_organs_json,supporting_units_count,independent_sources_count,limits_and_asymmetries_json,anti_ouroboros_status FROM v134_fractal_corridors ORDER BY independent_sources_count DESC LIMIT ?",(lim,))
                            for r in cur.fetchall():
                                fc_out.append({"corridor_id":r[0],"source_tree":r[1],"target_tree":r[2],"predicate":r[3],"directionality":r[4],"derived_branches":json.loads(r[5]),"obsidia_organs":json.loads(r[6]),"supporting_units_count":r[7],"independent_sources_count":r[8],"limits_and_asymmetries":json.loads(r[9]),"anti_ouroboros_status":r[10]})
                        finally:
                            _db.close()
                    result={"status":"OK","version":"1.34","read_only":True,"count":len(fc_out),"corridors":fc_out}
                elif parsed.path=="/v1/obsidia/v135/status":
                    from .autonomous_daemon_v135 import get_service_status_v135
                    result=get_service_status_v135()
                elif parsed.path=="/v1/obsidia/v136/progress":
                    from .autonomous_daemon_v135 import get_v136_progress_report
                    result=get_v136_progress_report()
                elif parsed.path=="/v1/obsidia/v136/live-monitor":
                    from .autonomous_daemon_v135 import get_live_service_monitor_v136
                    result=get_live_service_monitor_v136()
                elif parsed.path=="/v1/obsidia/v137/learning/status":
                    from .autonomous_daemon_v135 import get_learning_workspace_status_v137
                    result=get_learning_workspace_status_v137()
                elif parsed.path=="/v1/obsidia/v137/learning/report":
                    from .autonomous_daemon_v135 import get_founder_campaign_report_v137
                    cid=query.get("campaign_id",[None])[0]
                    fmt=query.get("format",["json"])[0]
                    result=get_founder_campaign_report_v137(campaign_id=cid or None,export_format=fmt)
                elif parsed.path=="/v1/obsidia/v138/comprehension-log":
                    from .autonomous_daemon_v135 import get_comprehension_log_endpoint_v138
                    cid=query.get("campaign_id",[None])[0]
                    lim=max(1,min(int(query.get("limit",["40"])[0]),200))
                    grouped=query.get("grouped",["1"])[0].lower() not in {"0","false","no"}
                    result=get_comprehension_log_endpoint_v138(campaign_id=cid or None,limit=lim,grouped=grouped)
                elif parsed.path=="/v1/obsidia/v139/consolidation-status":
                    from .autonomous_daemon_v135 import get_v139_consolidation_status
                    result=get_v139_consolidation_status()
                elif parsed.path=="/v1/obsidia/v139/tree34-deepening":
                    from .autonomous_daemon_v135 import get_v139_tree34_deepening
                    result=get_v139_tree34_deepening()
                elif parsed.path=="/v1/obsidia/v139/obsidia-links":
                    from .autonomous_daemon_v135 import get_v139_obsidia_links
                    result=get_v139_obsidia_links()
                elif parsed.path=="/v1/obsidia/v135/journal":
                    from .autonomous_daemon_v135 import read_service_journal_v135
                    lim=max(1,min(int(query.get("limit",["30"])[0]),200))
                    entries=read_service_journal_v135(limit=lim)
                    result={"status":"OK","version":"1.35","read_only":True,"count":len(entries),"journal":entries}
                elif parsed.path=="/v1/obsidia/v135/search":
                    import sqlite3 as _sq
                    from .autonomous_daemon_v135 import DEFAULT_V135_STATE_DIR
                    from .safe_epistemic_learning_v135 import contextualized_sense_search_v135
                    q_txt=query.get("q",[""])[0]
                    lim=max(1,min(int(query.get("limit",["8"])[0]),30))
                    db35=DEFAULT_V135_STATE_DIR/"v135_autonomous_service.sqlite3"
                    if not q_txt.strip():
                        result={"status":"ABSTAIN_EMPTY_QUERY","version":"1.35","hits":[]}
                    elif not db35.is_file():
                        result={"status":"SERVICE_DB_NOT_INITIALIZED","version":"1.35","hits":[]}
                    else:
                        _c35=_sq.connect(f"file:{db35.resolve().as_posix()}?mode=ro",uri=True)
                        try:
                            result=contextualized_sense_search_v135(q_txt,_c35,limit=lim)
                        finally:
                            _c35.close()
                elif parsed.path=="/v1/obsidia/v120/context-packet":
                    from .semantic_relevance_v119 import search_semantic_relevance_v119
                    from .obsidia_native_bridge_v120 import project_uwg_to_obsidia_contracts_v120
                    with engine.store._lock:
                        _v19=search_semantic_relevance_v119(engine.store.db,query.get("q",[""])[0])
                        result={"status":"OK","version":"1.20","read_only":True,"question":query.get("q",[""])[0],"uwg_v119":_v19,"obsidia_contracts":project_uwg_to_obsidia_contracts_v120(_v19,engine.store.db)}
                elif parsed.path=="/v1/obsidia/v120/verify-influence":
                    from .obsidia_native_bridge_v120 import verify_obsidia_consumer_influence_v120
                    with engine.store._lock:
                        result=verify_obsidia_consumer_influence_v120(engine.store.db,query.get("q",[""])[0])
                elif parsed.path=="/v1/obsidia/v120/handoff":
                    from .obsidia_native_bridge_v120 import get_brody_handoff_contract_v120
                    result=get_brody_handoff_contract_v120()
                elif parsed.path=="/v1/backbone/v117/bilan":
                    from .tree34_anti_ouroboros_v117 import ObsidiaTree34V117Reader
                    result=ObsidiaTree34V117Reader().get_bilan()
                elif parsed.path=="/v1/backbone/v117/paths":
                    from .tree34_anti_ouroboros_v117 import ObsidiaTree34V117Reader
                    result={
                        "status":"OK",
                        "read_only":True,
                        "paths":ObsidiaTree34V117Reader().get_paths(
                            pair=query.get("pair",[None])[0],
                            limit=int(query.get("limit",[40])[0]),
                        ),
                    }
                elif parsed.path=="/v1/backbone/v117/replay":
                    from .tree34_anti_ouroboros_v117 import ObsidiaTree34V117Reader
                    pid=query.get("path_id",[""])[0]
                    if not pid: raise ValueError("path_id is required")
                    result=ObsidiaTree34V117Reader().replay_path_live(engine.store.db,pid)
                elif parsed.path=="/v1/backbone/v117/orphans":
                    from .tree34_anti_ouroboros_v117 import ObsidiaTree34V117Reader
                    result=ObsidiaTree34V117Reader().get_orphan_report()
                elif parsed.path=="/v1/backbone/tree34/bilan":
                    from .tree34_backbone_v116 import ObsidiaTree34BackboneReader
                    result=ObsidiaTree34BackboneReader().get_summary()
                elif parsed.path=="/v1/backbone/tree34/paths":
                    from .tree34_backbone_v116 import ObsidiaTree34BackboneReader
                    st=query.get("source_tree",[None])[0]
                    tt=query.get("target_tree",[None])[0]
                    result={
                        "status":"OK",
                        "read_only":True,
                        "paths":ObsidiaTree34BackboneReader().get_inter_tree_paths(
                            int(st) if st is not None else None,
                            int(tt) if tt is not None else None,
                            limit=int(query.get("limit",[30])[0]),
                        ),
                    }
                elif parsed.path=="/v1/backbone/tree34/trace":
                    from .tree34_backbone_v116 import ObsidiaTree34BackboneReader
                    nid=query.get("node_id",[""])[0]
                    if not nid: raise ValueError("node_id is required")
                    result=ObsidiaTree34BackboneReader().trace_node_backbone(nid)
                elif parsed.path=="/v1/explore/tree34/root":
                    from .tree34_overlay_reader_v115 import get_tree34_root_view_v115
                    result=get_tree34_root_view_v115(engine.store.db,min_bridge_weight=int(query.get("min_weight",[50])[0]))
                elif parsed.path=="/v1/explore/tree34/branch":
                    from .tree34_overlay_reader_v115 import get_tree34_branch_view_v115
                    tid_raw=query.get("tree_id",[None])[0]
                    if not tid_raw: raise ValueError("tree_id is required")
                    result=get_tree34_branch_view_v115(
                        engine.store.db,
                        tree_id=int(tid_raw),
                        status_filter=query.get("status",["ALL"])[0],
                        limit=int(query.get("limit",[26])[0]),
                    )
                elif parsed.path=="/v1/explore/audit":
                    from .tree34_overlay_reader_v115 import get_audit_summary_v115
                    result=get_audit_summary_v115()
                elif parsed.path=="/v1/explore/overview":
                    from .universe_overview_v113 import build_universe_overview_v113
                    result=build_universe_overview_v113(engine.store.db,registry=engine.registry)
                elif parsed.path=="/v1/explore/cluster":
                    from .universe_overview_v113 import explore_cluster_v113
                    result=explore_cluster_v113(
                        engine.store.db,
                        group_id=query.get("group",[None])[0],
                        domain_group=query.get("domain_group",[None])[0],
                        subdomain=query.get("subdomain",[None])[0],
                        limit=int(query.get("limit",[24])[0]),
                    )
                elif parsed.path=="/v1/explore/node":
                    from .interactive_explorer_v112 import get_node_detail_v114
                    nid=query.get("node_id",[""])[0]
                    if not nid: raise ValueError("node_id is required")
                    result=get_node_detail_v114(engine.store.db,nid)
                elif parsed.path=="/v1/explore/graph":
                    from .interactive_explorer_v112 import explore_graph_v112
                    result=explore_graph_v112(
                        engine.store.db,
                        query=query.get("q",[None])[0],
                        node_id=query.get("node_id",[None])[0],
                        depth=int(query.get("depth",[2])[0]),
                        max_nodes=int(query.get("max_nodes",[24])[0]),
                    )
                elif parsed.path=="/v1/consumer/contract":
                    from .consumer_release_v109 import build_consumer_contract_v109
                    result=build_consumer_contract_v109(conn=engine.store.db,total_contracts=len(engine.registry.descriptors()),read_only_consumer_enforced=read_only_consumer)
                elif parsed.path=="/v1/compute/gpu-status":
                    from .compute_backend import get_compute_backend
                    result=get_compute_backend().hardware_inventory()
                else:
                    self.send_error(404); return
                self._json(200,result)
            except Exception as exc: self.send_error(400,str(exc))
        def do_POST(self):
            from urllib.parse import urlparse
            req_path=urlparse(self.path).path
            if read_only_consumer and req_path not in READ_ONLY_POST_PATHS:
                self._forbidden_readonly("POST", req_path); return
            try:
                payload=self._body()
                if self.path=="/v1/semantics/analyze":
                    result=engine.public_api.analyze_language(payload.get("text",""),payload.get("domain","unknown"),payload.get("source_id",""))
                    self._json(200,result); return
                if self.path=="/v1/semantics/compose":
                    result=engine.public_api.compose_semantics(payload["source_id"],payload["text"],**{k:v for k,v in payload.items() if k not in {"source_id","text"}})
                    self._json(200,result); return
                if self.path=="/v1/semantics/realize":
                    result=engine.public_api.realize_proposition(payload["proposition_id"])
                    self._json(200,result); return
                if self.path=="/v1/semantic-learning":
                    result=engine.public_api.semantic_learning(payload.pop("operation","interpret"),**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/scientific-campaign/"):
                    action=self.path.rsplit("/",1)[-1]
                    result=engine.public_api.scientific_campaign(action,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/structural/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.structural(action,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/cognition/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.vertical_cognition(action,**payload)
                    self._json(200,result); return
                if self.path=="/v1/patrimony/classify":
                    result=engine.public_api.patrimony("classify",node_id=payload.get("node_id",""))
                    self._json(200,result); return
                if self.path=="/v1/patrimony/query":
                    from .generic_exploitation_v097 import query_patrimony_by_content_v097
                    result=query_patrimony_by_content_v097(None,str(payload.get("query","")),limit=int(payload.get("limit",8)),persist_receipt=False,conn=engine.store.db,execute=bool(payload.get("execute",False)),engine=engine)
                    self._json(200,result); return
                if self.path=="/v1/frieze/timeline":
                    from .frieze_query_v108 import query_frieze_timeline_v108
                    result=query_frieze_timeline_v108(
                        None,
                        temporality=payload.get("temporality"),
                        domain=payload.get("domain"),
                        start_year=int(payload["start_year"]) if payload.get("start_year") is not None else None,
                        end_year=int(payload["end_year"]) if payload.get("end_year") is not None else None,
                        trace_from=payload.get("trace_from"),
                        max_depth=int(payload.get("max_depth",4)),
                        limit=int(payload.get("limit",50)),
                        conn=engine.store.db,
                    )
                    self._json(200,result); return
                if self.path=="/v1/obsidia/v136/service-control":
                    from .autonomous_daemon_v135 import execute_governed_service_control_v136
                    result=execute_governed_service_control_v136(str(payload.get("action","")))
                    self._json(200,result); return
                if self.path=="/v1/obsidia/v137/learning/campaign":
                    from .autonomous_daemon_v135 import control_founder_campaign_v137
                    result=control_founder_campaign_v137(payload)
                    self._json(200,result); return
                if self.path=="/v1/summaries/compose":
                    result=engine.registry.invoke("summary.compose",engine.public_api._context("http-summary-compose"),payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/exploration/dynamic/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    objective=str(payload.pop("objective",payload.get("question","")))
                    result=engine.public_api.dynamic_exploration(action,objective,**payload)
                    self._json(200,result.model_dump()); return
                if self.path.startswith("/v1/explorations/"):
                    raw=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.exploration_action(raw,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/memory/") and self.path!="/v1/memory/activate":
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.memory_activation_action(action,**payload)
                    self._json(200,result); return
                if self.path=="/v1/summaries/retrieve":
                    result=engine.public_api.retrieve_summaries(payload.get("query",""),payload.get("limit",20))
                    self._json(200,result); return
                if self.path=="/v1/summaries/enrich":
                    result=engine.public_api.enrich_summaries(payload["summary_ids"],**{k:v for k,v in payload.items() if k!="summary_ids"})
                    self._json(200,result); return
                if self.path=="/v1/query": result=engine.public_api.submit(WorldGraphRequest(**payload)).model_dump()
                elif self.path=="/v1/memory/activate": result=engine.public_api.activate_memory(WorldGraphRequest(query=payload["question"],mode="activate_memory",context=payload)).model_dump()
                elif self.path=="/v1/search": result=engine.public_api.search(payload["query"],payload.get("limit",20))
                elif self.path=="/v1/traverse": result=engine.public_api.traverse(payload["node_id"],payload.get("depth",1))
                elif self.path=="/v1/relations/search": result=engine.public_api.search_relations(**payload)
                elif self.path=="/v1/assertions/compare": result=engine.public_api.compare_assertions(payload.get("left"),payload.get("right"),payload.get("left_id",""),payload.get("right_id",""))
                elif self.path=="/v1/assertions/confront-sources": result=engine.public_api.confront_sources(payload["assertion_ids"])
                elif self.path=="/v1/epistemic/independence": result=engine.public_api.assess_independence(**payload)
                elif self.path=="/v1/epistemic/corroborate": result=engine.public_api.corroborate(payload["assertion_ids"])
                elif self.path=="/v1/epistemic/semantic-repetition": result=engine.public_api.epistemic_action("semantic-repetition",**payload)
                elif self.path=="/v1/answers/grounded": result=engine.public_api.grounded_answer(payload["question"],**{k:v for k,v in payload.items() if k!="question"}).model_dump()
                elif self.path=="/v1/assertions/align": result=engine.public_api.align_assertions(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/concepts/align": result=engine.public_api.align_concepts(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/assertions/propose-revision": result=engine.public_api.propose_revision(payload["record_id"],payload["changes"],payload["reason"],payload["evidence_ids"],payload.get("actor","human"))
                elif self.path=="/v1/methods/evaluate-transfer": result=engine.public_api.evaluate_method_transfer(payload["query"],payload["target_context"],payload.get("limit",5))
                elif self.path=="/v1/assertions": result=engine.public_api.add_assertion(payload)
                elif self.path=="/v1/exploration/propose": result=engine.public_api.propose_search(**payload)
                elif self.path=="/v1/exploration/record": result=engine.public_api.record_exploration(**payload)
                elif self.path=="/v1/exploration/transversal": result=engine.public_api.transversal()
                elif self.path=="/v1/doctrine/materialize": result=engine.public_api.load_doctrine_catalog()
                elif self.path=="/v1/exploration/open-paths": result=engine.public_api.open_exploration_paths(payload["exploration_id"],**{k:v for k,v in payload.items() if k!="exploration_id"})
                elif self.path=="/v1/doctrine/methods": result=engine.public_api.doctrinal_methods(**payload)
                elif self.path=="/v1/concepts/compare": result=engine.public_api.compare_concepts(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/sources/select": result=engine.public_api.select_sources(payload["query"],payload.get("domain"))
                elif self.path=="/v1/synthesize": result=engine.public_api.synthesize(payload["records"],payload.get("level","S1"))
                elif self.path=="/v1/native-memory": result=engine.public_api.native_memory(payload.pop("operation","record"),**payload)
                elif self.path=="/v1/review":
                    from .contracts import HumanReviewRequest
                    result=engine.public_api.request_review(HumanReviewRequest(**payload))
                elif self.path=="/v1/review/respond": result=engine.public_api.respond_review(payload["id"],payload["decision"],payload.get("note",""))
                else: self.send_error(404); return
                self._json(200,result)
            except Exception as exc: self.send_error(400,str(exc))
        def log_message(self, fmt, *args): return
    return ThreadingHTTPServer((host,port),Handler)

def serve(engine, host="127.0.0.1", port=8765, *, enabled=False, read_only_consumer=False):
    server=create_server(engine,host,port,enabled=enabled,read_only_consumer=read_only_consumer)
    server.serve_forever()

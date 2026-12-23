//! UWG Knowledge Explorer V1.22 — Native Rust / Tauri v2 Consumer Application Layer.
//!
//! Strictly read-only consumer over existing UWG HTTP APIs (V1.19–V1.21).
//! Zero duplicate World Graph runtime, zero SQLite copies, zero modification of KX108/Brody/P1/canonical DB.

pub mod api_client;
pub mod prefs;

use api_client::{CacheMetrics, UwgApiClient};
use prefs::{ExplorerBookmark, LocalUiPrefs, PrefsStore};
use serde::Serialize;
use serde_json::Value;
use std::net::TcpStream;
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::{Duration, Instant};
use tauri::{Manager, State};

pub struct AppState {
    pub api: UwgApiClient,
    pub prefs: PrefsStore,
    pub started_at: Instant,
    pub managed_uwg_child: Mutex<Option<Child>>,
}

#[derive(Debug, Serialize)]
pub struct RuntimeTelemetry {
    pub app_version: &'static str,
    pub uptime_ms: u128,
    pub cache: CacheMetrics,
    pub governance: &'static str,
}

fn find_repo_root() -> Option<PathBuf> {
    if let Ok(env_root) = std::env::var("UWG_REPO_ROOT") {
        let p = PathBuf::from(env_root);
        if p.join("worldgraph").is_dir() {
            return Some(p);
        }
    }
    if let Ok(exe) = std::env::current_exe() {
        for anc in exe.ancestors() {
            if anc.join("worldgraph").is_dir() && anc.join("data").is_dir() {
                return Some(anc.to_path_buf());
            }
        }
    }
    if let Ok(cwd) = std::env::current_dir() {
        for anc in cwd.ancestors() {
            if anc.join("worldgraph").is_dir() {
                return Some(anc.to_path_buf());
            }
        }
    }
    None
}

fn ensure_uwg_readonly_server(port: u16) -> Option<Child> {
    let addr = format!("127.0.0.1:{port}");
    if TcpStream::connect_timeout(&addr.parse().ok()?, Duration::from_millis(250)).is_ok() {
        return None; // Already running! Reuse existing single UWG read-only server.
    }
    let repo = find_repo_root()?;
    let py_venv = repo.join(".venv").join("Scripts").join("python.exe");
    let py_bin = if py_venv.is_file() {
        py_venv
    } else {
        PathBuf::from("python")
    };
    let mut cmd = Command::new(py_bin);
    cmd.current_dir(&repo)
        .args([
            "-m",
            "worldgraph.cli",
            "serve",
            "--enable-http",
            "--read-only-consumer",
            "--host",
            "127.0.0.1",
            "--port",
            &port.to_string(),
        ])
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x08000000); // CREATE_NO_WINDOW
    }
    let child = cmd.spawn().ok()?;
    for _ in 0..40 {
        if TcpStream::connect_timeout(&addr.parse().ok()?, Duration::from_millis(200)).is_ok() {
            break;
        }
        std::thread::sleep(Duration::from_millis(150));
    }
    Some(child)
}

#[tauri::command]
async fn uwg_tree34(
    state: State<'_, AppState>,
    tax_id: Option<String>,
    page: Option<u32>,
    limit: Option<u32>,
    nature: Option<String>,
    tier: Option<String>,
    include_technical: Option<bool>,
    q: Option<String>,
    bypass_cache: Option<bool>,
) -> Result<Value, String> {
    let mut params: Vec<String> = Vec::new();
    if let Some(tid) = tax_id.filter(|s| !s.is_empty()) {
        params.push(format!("tax_id={}", urlencoding::encode(&tid)));
    }
    if let Some(p) = page {
        params.push(format!("page={p}"));
    }
    if let Some(l) = limit {
        params.push(format!("limit={l}"));
    }
    if let Some(n) = nature.filter(|s| !s.is_empty()) {
        params.push(format!("nature={}", urlencoding::encode(&n)));
    }
    if let Some(t) = tier.filter(|s| !s.is_empty()) {
        params.push(format!("tier={}", urlencoding::encode(&t)));
    }
    if include_technical.unwrap_or(false) {
        params.push("include_technical=1".into());
    }
    if let Some(qv) = q.filter(|s| !s.is_empty()) {
        params.push(format!("q={}", urlencoding::encode(&qv)));
    }
    let path = if params.is_empty() {
        "/v1/obsidia/v120/tree34".to_string()
    } else {
        format!("/v1/obsidia/v120/tree34?{}", params.join("&"))
    };
    state.api.get_json(&path, bypass_cache.unwrap_or(false)).await
}

#[tauri::command]
async fn uwg_object(
    state: State<'_, AppState>,
    node_id: String,
    bypass_cache: Option<bool>,
) -> Result<Value, String> {
    let path = format!("/v1/obsidia/v120/object?node_id={}", urlencoding::encode(&node_id));
    state.api.get_json(&path, bypass_cache.unwrap_or(false)).await
}

#[tauri::command]
async fn uwg_search_objects(
    state: State<'_, AppState>,
    q: String,
    page: Option<u32>,
    page_size: Option<u32>,
    nature: Option<String>,
    include_technical: Option<bool>,
) -> Result<Value, String> {
    let mut params = vec![format!("q={}", urlencoding::encode(&q))];
    params.push(format!("page={}", page.unwrap_or(1)));
    params.push(format!("page_size={}", page_size.unwrap_or(24)));
    if let Some(n) = nature.filter(|s| !s.is_empty()) {
        params.push(format!("nature={}", urlencoding::encode(&n)));
    }
    if include_technical.unwrap_or(false) {
        params.push("include_technical=1".into());
    }
    let path = format!("/v1/obsidia/v120/search-objects?{}", params.join("&"));
    state.api.get_json(&path, false).await
}

#[tauri::command]
async fn uwg_stack_bundle(state: State<'_, AppState>, question: String) -> Result<Value, String> {
    let enc = urlencoding::encode(&question);
    // Sequential through UWG's single read-only server (zero lock contention, cached in Rust!)
    let v119 = state
        .api
        .get_json(&format!("/v1/semantic/v119/search?q={enc}&limit_qualified=6&limit_rejected=8"), false)
        .await?;
    let ctx_pack = state
        .api
        .get_json(&format!("/v1/obsidia/v120/context-packet?q={enc}"), false)
        .await?;
    let infl = state
        .api
        .get_json(&format!("/v1/obsidia/v120/verify-influence?q={enc}"), false)
        .await?;
    Ok(serde_json::json!({
        "v119": v119,
        "context_packet": ctx_pack,
        "influence": infl
    }))
}

#[tauri::command]
async fn uwg_stack_scope(
    state: State<'_, AppState>,
    organ: Option<String>,
    integration: Option<String>,
    tax_id: Option<String>,
    question: Option<String>,
    bypass_cache: Option<bool>,
) -> Result<Value, String> {
    let mut parts = vec![
        format!("organ={}", urlencoding::encode(organ.as_deref().unwrap_or("ALL"))),
        format!("integration={}", urlencoding::encode(integration.as_deref().unwrap_or("ALL"))),
    ];
    if let Some(tid) = tax_id {
        if !tid.trim().is_empty() {
            parts.push(format!("tax_id={}", urlencoding::encode(tid.trim())));
        }
    }
    if let Some(q) = question {
        if !q.trim().is_empty() {
            parts.push(format!("q={}", urlencoding::encode(q.trim())));
        }
    }
    let path = format!("/v1/obsidia/v122/stack-scope?{}", parts.join("&"));
    state.api.get_json(&path, bypass_cache.unwrap_or(false)).await
}

#[tauri::command]
async fn uwg_clear_cache(state: State<'_, AppState>) -> Result<bool, String> {
    state.api.clear_cache().await;
    Ok(true)
}

#[tauri::command]
fn prefs_get(state: State<'_, AppState>) -> LocalUiPrefs {
    state.prefs.snapshot()
}

#[tauri::command]
fn prefs_toggle_favorite(state: State<'_, AppState>, item: ExplorerBookmark) -> LocalUiPrefs {
    state.prefs.toggle_favorite(item)
}

#[tauri::command]
fn prefs_record_recent(state: State<'_, AppState>, item: ExplorerBookmark) -> LocalUiPrefs {
    state.prefs.record_recent(item)
}

#[tauri::command]
async fn app_telemetry(state: State<'_, AppState>) -> Result<RuntimeTelemetry, String> {
    Ok(RuntimeTelemetry {
        app_version: "1.22.2",
        uptime_ms: state.started_at.elapsed().as_millis(),
        cache: state.api.metrics().await,
        governance: "FREEZE=HOLD | WRITE_RELEASE=HOLD | READ_ONLY_CONSUMER | KX108_UNCHANGED",
    })
}

pub fn run() {
    let started_at = Instant::now();
    let port: u16 = std::env::var("UWG_API_PORT")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(8765);
    let base_url = std::env::var("UWG_API_URL").unwrap_or_else(|_| format!("http://127.0.0.1:{port}"));

    let child = if base_url.starts_with(&format!("http://127.0.0.1:{port}")) {
        ensure_uwg_readonly_server(port)
    } else {
        None
    };

    let api = UwgApiClient::new(base_url).expect("Invalid UWG loopback URL");
    let app_state = AppState {
        api,
        prefs: PrefsStore::open_default(),
        started_at,
        managed_uwg_child: Mutex::new(child),
    };

    tauri::Builder::default()
        .manage(app_state)
        .invoke_handler(tauri::generate_handler![
            uwg_tree34,
            uwg_object,
            uwg_search_objects,
            uwg_stack_bundle,
            uwg_stack_scope,
            uwg_clear_cache,
            prefs_get,
            prefs_toggle_favorite,
            prefs_record_recent,
            app_telemetry,
        ])
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                let state = window.state::<AppState>();
                let child = state
                    .managed_uwg_child
                    .lock()
                    .ok()
                    .and_then(|mut guard| guard.take());
                if let Some(mut c) = child {
                    let _ = c.kill();
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running UWG Knowledge Explorer V1.22");
}

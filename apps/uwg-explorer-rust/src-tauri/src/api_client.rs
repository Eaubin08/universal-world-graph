//! Loopback-only read-only async HTTP client with bounded TTL cache & telemetry for UWG V1.20/V1.21 APIs.

use serde::Serialize;
use serde_json::Value;
use std::collections::{HashMap, VecDeque};
use std::time::{Duration, Instant};
use tokio::sync::Mutex;

const MAX_CACHE_ENTRIES: usize = 256;
const CACHE_TTL_SECS: u64 = 120;

struct CacheEntry {
    value: Value,
    inserted_at: Instant,
}

#[derive(Debug, Clone, Serialize)]
pub struct CacheMetrics {
    pub base_url: String,
    pub cache_entries: usize,
    pub cache_hits: u64,
    pub cache_misses: u64,
    pub last_latency_ms: f64,
    pub read_only_enforced: bool,
}

struct CacheState {
    map: HashMap<String, CacheEntry>,
    order: VecDeque<String>,
    hits: u64,
    misses: u64,
    last_latency_ms: f64,
}

pub struct UwgApiClient {
    base_url: String,
    http: reqwest::Client,
    cache: Mutex<CacheState>,
}

impl UwgApiClient {
    pub fn new(base_url: String) -> Result<Self, String> {
        let trimmed = base_url.trim_end_matches('/').to_string();
        if !trimmed.starts_with("http://127.0.0.1:")
            && !trimmed.starts_with("http://localhost:")
            && trimmed != "http://127.0.0.1"
            && trimmed != "http://localhost"
        {
            return Err(format!(
                "UWG Knowledge Explorer only allows loopback read-only API URLs, got: {trimmed}"
            ));
        }
        let http = reqwest::Client::builder()
            .timeout(Duration::from_secs(45))
            .pool_max_idle_per_host(6)
            .build()
            .map_err(|e| format!("Failed to build HTTP client: {e}"))?;
        Ok(Self {
            base_url: trimmed,
            http,
            cache: Mutex::new(CacheState {
                map: HashMap::new(),
                order: VecDeque::new(),
                hits: 0,
                misses: 0,
                last_latency_ms: 0.0,
            }),
        })
    }

    pub fn base_url(&self) -> &str {
        &self.base_url
    }

    pub async fn get_json(&self, path_and_query: &str, bypass_cache: bool) -> Result<Value, String> {
        // Strict read-only GET path allowlist (consumer has zero write authority)
        if !path_and_query.starts_with("/v1/") {
            return Err(format!("Disallowed read path: {path_and_query}"));
        }

        let t0 = Instant::now();
        if !bypass_cache {
            let mut st = self.cache.lock().await;
            if let Some(entry) = st.map.get(path_and_query) {
                if entry.inserted_at.elapsed() < Duration::from_secs(CACHE_TTL_SECS) {
                    let cloned = entry.value.clone();
                    st.hits += 1;
                    st.last_latency_ms = t0.elapsed().as_secs_f64() * 1000.0;
                    return Ok(cloned);
                }
            }
        }

        let url = format!("{}{}", self.base_url, path_and_query);
        let resp = self
            .http
            .get(&url)
            .send()
            .await
            .map_err(|e| format!("UWG API unreachable at {url}: {e}"))?;

        if !resp.status().is_success() {
            return Err(format!("UWG API HTTP {} on {path_and_query}", resp.status()));
        }

        let val: Value = resp
            .json()
            .await
            .map_err(|e| format!("Invalid JSON from {path_and_query}: {e}"))?;

        let elapsed_ms = t0.elapsed().as_secs_f64() * 1000.0;
        let mut st = self.cache.lock().await;
        st.misses += 1;
        st.last_latency_ms = elapsed_ms;
        if !st.map.contains_key(path_and_query) {
            if st.order.len() >= MAX_CACHE_ENTRIES {
                if let Some(oldest) = st.order.pop_front() {
                    st.map.remove(&oldest);
                }
            }
            st.order.push_back(path_and_query.to_string());
        }
        st.map.insert(
            path_and_query.to_string(),
            CacheEntry {
                value: val.clone(),
                inserted_at: Instant::now(),
            },
        );
        Ok(val)
    }

    pub async fn post_service_control(&self, action: &str) -> Result<Value, String> {
        let allowed = ["start", "pause", "resume", "stop", "pilot_cycle"];
        if !allowed.contains(&action) {
            return Err(format!("Disallowed governed service action: {action}"));
        }
        let url = format!("{}/v1/obsidia/v136/service-control", self.base_url);
        let resp = self
            .http
            .post(&url)
            .json(&serde_json::json!({ "action": action }))
            .send()
            .await
            .map_err(|e| format!("UWG service-control unreachable at {url}: {e}"))?;
        if !resp.status().is_success() {
            return Err(format!("UWG service-control HTTP {}", resp.status()));
        }
        resp.json::<Value>()
            .await
            .map_err(|e| format!("Invalid JSON from service-control: {e}"))
    }

    pub async fn post_learning_campaign(&self, payload: Value) -> Result<Value, String> {
        let url = format!("{}/v1/obsidia/v137/learning/campaign", self.base_url);
        let resp = self
            .http
            .post(&url)
            .json(&payload)
            .send()
            .await
            .map_err(|e| format!("UWG learning campaign API unreachable at {url}: {e}"))?;
        if !resp.status().is_success() {
            return Err(format!("UWG learning campaign HTTP {}", resp.status()));
        }
        resp.json::<Value>()
            .await
            .map_err(|e| format!("Invalid JSON from learning campaign: {e}"))
    }

    pub async fn clear_cache(&self) {
        let mut st = self.cache.lock().await;
        st.map.clear();
        st.order.clear();
    }

    pub async fn metrics(&self) -> CacheMetrics {
        let st = self.cache.lock().await;
        CacheMetrics {
            base_url: self.base_url.clone(),
            cache_entries: st.map.len(),
            cache_hits: st.hits,
            cache_misses: st.misses,
            last_latency_ms: (st.last_latency_ms * 100.0).round() / 100.0,
            read_only_enforced: true,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_non_loopback_urls() {
        assert!(UwgApiClient::new("https://example.com".into()).is_err());
        assert!(UwgApiClient::new("http://192.168.1.50:8765".into()).is_err());
        assert!(UwgApiClient::new("http://127.0.0.1:8765".into()).is_ok());
        assert!(UwgApiClient::new("http://localhost:8765".into()).is_ok());
    }
}

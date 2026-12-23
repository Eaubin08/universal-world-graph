//! Local UI-only preferences (favorites & recent paths).
//! Stored exclusively in user local app-data; NEVER touches canonical UWG storage.

use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;
use std::sync::Mutex;

const MAX_RECENTS: usize = 16;
const MAX_FAVORITES: usize = 32;

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct ExplorerBookmark {
    pub kind: String, // "taxonomy" | "object"
    pub id: String,
    pub label: String,
    pub tax_id: Option<String>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct LocalUiPrefs {
    pub favorites: Vec<ExplorerBookmark>,
    pub recents: Vec<ExplorerBookmark>,
}

pub struct PrefsStore {
    path: PathBuf,
    inner: Mutex<LocalUiPrefs>,
}

impl PrefsStore {
    pub fn open_default() -> Self {
        let base = std::env::var_os("LOCALAPPDATA")
            .map(PathBuf::from)
            .or_else(|| std::env::var_os("HOME").map(|h| PathBuf::from(h).join(".local").join("share")))
            .unwrap_or_else(std::env::temp_dir);
        let path = base.join("uwg-knowledge-explorer").join("ui_prefs_v122.json");
        Self::open_at(path)
    }

    pub fn open_at(path: PathBuf) -> Self {
        let loaded = fs::read_to_string(&path)
            .ok()
            .and_then(|s| serde_json::from_str::<LocalUiPrefs>(&s).ok())
            .unwrap_or_default();
        Self {
            path,
            inner: Mutex::new(loaded),
        }
    }

    fn persist_locked(&self, prefs: &LocalUiPrefs) {
        if let Some(parent) = self.path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        if let Ok(json) = serde_json::to_string_pretty(prefs) {
            let _ = fs::write(&self.path, json);
        }
    }

    pub fn snapshot(&self) -> LocalUiPrefs {
        self.inner.lock().map(|g| g.clone()).unwrap_or_default()
    }

    pub fn toggle_favorite(&self, item: ExplorerBookmark) -> LocalUiPrefs {
        let mut g = self.inner.lock().unwrap();
        if let Some(pos) = g.favorites.iter().position(|x| x.kind == item.kind && x.id == item.id) {
            g.favorites.remove(pos);
        } else {
            g.favorites.insert(0, item);
            g.favorites.truncate(MAX_FAVORITES);
        }
        self.persist_locked(&g);
        g.clone()
    }

    pub fn record_recent(&self, item: ExplorerBookmark) -> LocalUiPrefs {
        let mut g = self.inner.lock().unwrap();
        g.recents.retain(|x| !(x.kind == item.kind && x.id == item.id));
        g.recents.insert(0, item);
        g.recents.truncate(MAX_RECENTS);
        self.persist_locked(&g);
        g.clone()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn favorites_and_recents_roundtrip_locally() {
        let tmp = std::env::temp_dir().join("uwg_v122_prefs_unit_test.json");
        let _ = fs::remove_file(&tmp);
        let store = PrefsStore::open_at(tmp.clone());
        let bm = ExplorerBookmark {
            kind: "taxonomy".into(),
            id: "T11.1.4".into(),
            label: "Mécanique, Ondes & Systèmes oscillants".into(),
            tax_id: Some("T11.1.4".into()),
        };
        let after_add = store.toggle_favorite(bm.clone());
        assert_eq!(after_add.favorites.len(), 1);
        let after_rec = store.record_recent(bm.clone());
        assert_eq!(after_rec.recents.len(), 1);

        // Reload from disk
        let reloaded = PrefsStore::open_at(tmp.clone());
        assert_eq!(reloaded.snapshot().favorites.len(), 1);
        let after_rem = reloaded.toggle_favorite(bm);
        assert_eq!(after_rem.favorites.len(), 0);
        let _ = fs::remove_file(&tmp);
    }
}

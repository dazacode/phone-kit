//! Apps live in `scripts/phone_kit/apps/<id>/` with an `app.json`:
//! `{"label": "Wallet", "entry": "index.html", "icon": "icon.png"}` (entry and icon optional).
//! The folder name is the app's id: lowercase letters, digits and `-`.

use std::collections::HashMap;
use std::path::{Component, Path, PathBuf};

use serde::Deserialize;
use serde_json::{json, Value};

#[derive(Deserialize)]
struct Manifest {
    label: String,
    #[serde(default)]
    entry: Option<String>,
    #[serde(default)]
    icon: Option<String>,
    #[serde(default)]
    files: HashMap<String, FileRule>,
}

/// A file outside phone-kit that an app may use, named in its app.json:
/// `"files": {"state": {"paths": ["{mods}/some.mod/state.json", "{game}/x/state.json"], "access": "read"}}`.
/// `{mods}` is the folder VISE is in, `{game}` the folder above it, neither above the drive root. The first path
/// that exists is used, else the first whose folder exists.
#[derive(Deserialize, Clone)]
pub struct FileRule {
    pub paths: Vec<String>,
    pub access: Access,
}

#[derive(Deserialize, Clone, Copy, PartialEq, Eq, Debug)]
#[serde(rename_all = "lowercase")]
pub enum Access {
    Read,
    Append,
    Write,
}

/// `{mods}` and `{game}` for an app root `<mods>\<vise>\scripts\phone_kit`. Neither goes above the drive:
/// with VISE at `E:\VODKA` both are `E:\`, with VISE at `S:\` too. None for a relative root, which would
/// bound nothing.
fn folders(root: &Path) -> Option<(&Path, &Path)> {
    let mods = root.ancestors().nth(3).or_else(|| root.ancestors().last())?;
    let game = mods.parent().unwrap_or(mods);
    game.is_absolute().then_some((mods, game))
}

/// An app's files, resolved: name -> (candidate paths inside the game folder, access).
pub fn files(root: &Path, id: &str) -> HashMap<String, (Vec<PathBuf>, Access)> {
    let Some(m) = read(root, id) else { return HashMap::new() };
    let Some((mods, game)) = folders(root) else { return HashMap::new() };
    let mut out = HashMap::new();
    for (name, rule) in m.files {
        let paths = resolve(&rule.paths, mods, game, |p| {
            crate::log(format!("apps/{id}: file {name}: {} is outside the game folder, ignored", p.display()))
        });
        if !paths.is_empty() {
            out.insert(name, (paths, rule.access));
        }
    }
    out
}

/// A file rule's paths with `{mods}` and `{game}` filled in. Plain paths only: no "..", no other drive,
/// nothing outside the game folder; `rejected` hears about each one dropped.
fn resolve(paths: &[String], mods: &Path, game: &Path, mut rejected: impl FnMut(&Path)) -> Vec<PathBuf> {
    let mut out = Vec::new();
    for p in paths {
        let p = PathBuf::from(p.replace("{mods}", &mods.to_string_lossy()).replace("{game}", &game.to_string_lossy()));
        if p.components().any(|c| matches!(c, Component::ParentDir)) || !p.starts_with(game) {
            rejected(&p);
            continue;
        }
        out.push(p);
    }
    out
}

fn valid_id(id: &str) -> bool {
    !id.is_empty() && id.len() <= 40 && id.bytes().all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
}

fn safe_file(name: &str) -> bool {
    !name.is_empty() && !name.contains("..") && !name.starts_with(['/', '\\']) && !name.contains(':')
}

fn read(root: &Path, id: &str) -> Option<Manifest> {
    if !valid_id(id) {
        return None;
    }
    let text = std::fs::read_to_string(root.join("apps").join(id).join("app.json")).ok()?;
    match serde_json::from_str::<Manifest>(text.trim_start_matches('\u{feff}')) {
        Ok(m) => Some(m),
        Err(e) => {
            crate::log(format!("apps/{id}/app.json: {e}"));
            None
        }
    }
}

/// Every app, sorted by id, as the runtime wants it: id, label and the icon's path inside scripts\.
pub fn scan(root: &Path) -> Vec<Value> {
    let mut ids: Vec<String> = std::fs::read_dir(root.join("apps"))
        .into_iter()
        .flatten()
        .flatten()
        .filter(|e| e.path().is_dir())
        .filter_map(|e| e.file_name().into_string().ok())
        .collect();
    ids.sort();
    let mut list = Vec::new();
    for id in ids {
        let Some(m) = read(root, &id) else { continue };
        let entry = m.entry.clone().unwrap_or_else(|| "index.html".into());
        if !safe_file(&entry) || !root.join("apps").join(&id).join(&entry).is_file() {
            crate::log(format!("apps/{id}: entry {entry} is missing"));
            continue;
        }
        let icon = m
            .icon
            .filter(|i| safe_file(i) && root.join("apps").join(&id).join(i).is_file())
            .map(|i| format!("phone_kit/apps/{id}/{i}"));
        list.push(json!({"id": id, "label": m.label, "icon": icon}));
    }
    list
}

/// The page an app opens with, if the app exists.
pub fn entry(root: &Path, id: &str) -> Option<String> {
    let m = read(root, id)?;
    let entry = m.entry.unwrap_or_else(|| "index.html".into());
    (safe_file(&entry) && root.join("apps").join(id).join(&entry).is_file()).then_some(entry.replace('\\', "/"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn resolved(root: &str, paths: &[&str]) -> Vec<PathBuf> {
        let (mods, game) = folders(Path::new(root)).expect("absolute root");
        let paths: Vec<String> = paths.iter().map(|p| p.to_string()).collect();
        resolve(&paths, mods, game, |_| {})
    }

    #[test]
    fn vise_in_a_game_folder_keeps_its_folders() {
        let (mods, game) = folders(Path::new(r"C:\Games\vodka-win64\scripts\phone_kit")).unwrap();
        assert_eq!(mods, Path::new(r"C:\Games"));
        assert_eq!(game, Path::new(r"C:\"));
    }

    #[test]
    fn vise_one_folder_below_a_drive_root_keeps_app_files() {
        // #3: VISE at E:\VODKA used to drop every file an app named.
        assert_eq!(folders(Path::new(r"E:\VODKA\scripts\phone_kit")), Some((Path::new(r"E:\"), Path::new(r"E:\"))));
        assert_eq!(
            resolved(r"E:\VODKA\scripts\phone_kit", &["{mods}/VODKA/scripts/garages.json", "{game}/x/state.json"]),
            vec![PathBuf::from(r"E:\/VODKA/scripts/garages.json"), PathBuf::from(r"E:\/x/state.json")]
        );
    }

    #[test]
    fn vise_at_a_drive_root_keeps_app_files() {
        assert_eq!(folders(Path::new(r"S:\scripts\phone_kit")), Some((Path::new(r"S:\"), Path::new(r"S:\"))));
        assert_eq!(resolved(r"S:\scripts\phone_kit", &["{mods}/scripts/garages.json"]).len(), 1);
    }

    #[test]
    fn paths_outside_the_drive_stay_rejected() {
        let root = r"E:\VODKA\scripts\phone_kit";
        assert!(resolved(root, &["{mods}/../x.json", r"C:\Windows\win.ini", "{game}/VODKA/../../x.json"]).is_empty());
    }

    #[test]
    fn a_relative_root_bounds_nothing() {
        assert_eq!(folders(Path::new(r"scripts\phone_kit")), None);
        assert_eq!(folders(Path::new(r"S:scripts\phone_kit")), None);
    }
}

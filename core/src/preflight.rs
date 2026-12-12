//! Campaign metadata preflight. Numbers from campaign-rules whop +
//! konten-com (read 12 Dec 2026). A campaign with no duration/hashtag
//! data in the skill = WARN check the brief, never invented.

use crate::util::Report;
use serde::Deserialize;
use serde_json::json;

#[derive(Debug, Deserialize)]
pub struct Meta {
    pub campaign: String,
    #[serde(default)]
    pub title: String,
    #[serde(default)]
    pub description: String,
    #[serde(default)]
    pub tags: Vec<String>,
    #[serde(default)]
    pub duration_sec: Option<f64>,
    #[serde(default)]
    pub views: Option<u64>,
}

#[derive(Debug)]
pub struct Campaign {
    pub min_duration: Option<f64>,
    pub hashtags: &'static [&'static str],
    pub threshold: u64,
    pub early: u64,
}

pub fn campaign(id_raw: &str) -> Option<Campaign> {
    let id = id_raw.to_lowercase().replace([' ', '_'], "-");
    Some(match id.as_str() {
        // Whop: min 8s, submit 1,500 views (Ella early 1,200 per task brief)
        "ella" => Campaign { min_duration: Some(8.0),
            hashtags: &["#kameronmarlowe", "#country", "#ellalangley"],
            threshold: 1500, early: 1200 },
        "mumford" => Campaign { min_duration: Some(8.0),
            hashtags: &["#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"],
            threshold: 1500, early: 1200 },
        // konten.com
        "milkow" => Campaign { min_duration: Some(15.0),
            hashtags: &["#milkow"], threshold: 1000, early: 800 },
        "miranda" => Campaign { min_duration: Some(20.0),
            hashtags: &["#mirandacolorcorner", "#literallymi", "#mirandahaircolor", "#m1226c1kc"],
            threshold: 500, early: 400 },
        "teh-pucuk" => Campaign { min_duration: None,
            hashtags: &[], threshold: 1000, early: 800 },
        "king-cello" => Campaign { min_duration: Some(30.0),
            hashtags: &[], threshold: 1000, early: 800 },
        "karomah" => Campaign { min_duration: None,
            hashtags: &[], threshold: 1000, early: 800 },
        "secret-clean" => Campaign { min_duration: None,
            hashtags: &[], threshold: 1000, early: 800 },
        "nada" | "nada-doaku" => Campaign { min_duration: Some(30.0),
            hashtags: &[], threshold: 1000, early: 800 },
        _ => return None,
    })
}

pub const MILKOW_FIRST_LINE: &str =
    "Highlight pemenang emas atau motor dari materi tersebut.";

#[derive(PartialEq)]
enum Level { Ok, Warn, Fail }

pub fn check(m: &Meta) -> Report {
    let id = m.campaign.to_lowercase().replace([' ', '_'], "-");
    let mut items: Vec<(Level, String)> = Vec::new();
    let c = match campaign(&id) {
        Some(c) => c,
        None => {
            return Report {
                ok: false,
                lines: vec![
                    format!("FAIL preflight: unknown campaign '{}'", m.campaign),
                    "choose: ella mumford milkow miranda teh-pucuk king-cello karomah secret-clean nada".into(),
                ],
                json: json!({"ok": false, "campaign": m.campaign, "error": "unknown campaign"}),
            }
        }
    };

    let title = m.title.trim();
    if title.is_empty() {
        items.push((Level::Fail, "empty title".into()));
    } else if title.chars().count() > 100 {
        items.push((Level::Fail, format!("title {} chars (max 100)", title.chars().count())));
    } else {
        items.push((Level::Ok, format!("title {} chars", title.chars().count())));
    }
    if id == "ella" && !title.to_lowercase().contains("strangers") {
        items.push((Level::Fail, "Ella title must contain the word Strangers".into()));
    }
    if m.description.trim().is_empty() {
        items.push((Level::Fail, "empty description".into()));
    } else {
        items.push((Level::Ok, "description present".into()));
    }
    if id == "milkow" {
        let first = m.description.lines().next().unwrap_or("").trim();
        if first == MILKOW_FIRST_LINE {
            items.push((Level::Ok, "Milkow first line verbatim".into()));
        } else {
            items.push((Level::Fail, format!(
                "Milkow first line must be exactly: {MILKOW_FIRST_LINE}")));
        }
    }
    // hashtag searched in description + tags (case-insensitive)
    let hay = format!("{} {}", m.description, m.tags.join(" ")).to_lowercase();
    // boundary check: #milkow must not match #milkowxyz
    let has_tag = |h: &str| {
        hay.match_indices(h).any(|(i, _)| {
            hay[i + h.len()..].chars().next().map_or(true, |c| !c.is_alphanumeric() && c != '_')
        })
    };
    for h in c.hashtags {
        if has_tag(h) {
            items.push((Level::Ok, format!("hashtag {h} present")));
        } else {
            items.push((Level::Fail, format!("required hashtag {h} MISSING")));
        }
    }
    match (m.duration_sec, c.min_duration) {
        (Some(d), Some(min)) => items.push((
            if d + 0.05 >= min { Level::Ok } else { Level::Fail },
            format!("duration {d:.0} s (campaign minimum {min:.0} s)"),
        )),
        (Some(d), None) => items.push((Level::Warn,
            format!("duration {d:.0}s; campaign minimum not in skill, check brief"))),
        (None, _) => items.push((Level::Warn, "duration_sec missing, duration not checked".into())),
    }
    if m.tags.is_empty() {
        items.push((Level::Warn, "empty tags".into()));
    }
    let mut threshold_status = None;
    if let Some(v) = m.views {
        let s = if v >= c.threshold {
            format!("threshold SUBMIT ({v}/{} views)", c.threshold)
        } else if v >= c.early {
            format!("threshold EARLY-SUBMIT 80% ({v}/{} views, early {})", c.threshold, c.early)
        } else {
            format!("threshold NOT YET ({v}/{} views, early {})", c.threshold, c.early)
        };
        threshold_status = Some(s.clone());
        items.push((Level::Ok, s));
    }

    let ok = !items.iter().any(|(l, _)| *l == Level::Fail);
    let mut lines = vec![format!("{} preflight campaign {id}", if ok { "PASS" } else { "FAIL" })];
    for (l, t) in &items {
        let mark = match l { Level::Ok => "OK", Level::Warn => "WARN", Level::Fail => "X" };
        lines.push(format!("[{mark}] {t}"));
    }
    Report {
        ok,
        lines,
        json: json!({"ok": ok, "campaign": id, "threshold": c.threshold,
                     "early_submit": c.early, "threshold_status": threshold_status,
                     "items": items.iter().map(|(l, t)| json!({
                         "level": match l { Level::Ok => "ok", Level::Warn => "warn", Level::Fail => "fail" },
                         "text": t})).collect::<Vec<_>>()}),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn meta(campaign: &str, title: &str, desc: &str, dur: f64, views: Option<u64>) -> Meta {
        Meta { campaign: campaign.into(), title: title.into(), description: desc.into(),
               tags: vec!["x".into()], duration_sec: Some(dur), views }
    }

    #[test]
    fn ella_tanpa_hashtag_gagal() {
        let r = check(&meta("ella", "Strangers live", "deskripsi", 20.0, None));
        assert!(!r.ok);
        let ok = check(&meta("ella", "Strangers live",
            "#kameronmarlowe #country #ellalangley", 20.0, Some(1500)));
        assert!(ok.ok, "{:?}", ok.lines);
    }

    #[test]
    fn milkow_baris_pertama_salah_gagal() {
        let r = check(&meta("milkow", "Menang emas", "Beli susu #milkow", 20.0, None));
        assert!(!r.ok);
        let ok = check(&meta("milkow", "Menang emas",
            &format!("{MILKOW_FIRST_LINE}\n#milkow"), 20.0, None));
        assert!(ok.ok, "{:?}", ok.lines);
    }

    #[test]
    fn threshold_80_persen() {
        let r = check(&meta("karomah", "Susu kambing", "desc", 25.0, Some(800)));
        assert!(r.lines.iter().any(|l| l.contains("EARLY-SUBMIT")), "{:?}", r.lines);
        let r2 = check(&meta("miranda", "Event", "#MirandaColorCorner #LiterallyMi #MirandaHairColor #M1226C1KC", 25.0, Some(399)));
        assert!(r2.lines.iter().any(|l| l.contains("NOT YET")));
    }
}

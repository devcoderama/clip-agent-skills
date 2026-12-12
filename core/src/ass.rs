//! ASS karaoke generator, one event per word.
//! Owner rule: NO \t tag (broken/sticky in libass), exactly one
//! active-colored word per event. Numeric presets from
//! references/caption-preset.md + the subtitle-styles.md catalog.

use serde::Deserialize;

#[derive(Debug, Clone, Deserialize)]
pub struct Word {
    pub word: String,
    pub start: f64,
    pub end: f64,
}

#[derive(Debug, Clone)]
pub struct StyleDef {
    pub name: &'static str,
    pub font: &'static str,
    pub size: u32,
    pub outline_color: &'static str,
    pub italic: i32,
    pub alignment: u32,
    pub default_margin_v: u32,
    pub default_chunk: usize,
}

/// The 5 subtitle-styles.md catalog styles.
pub fn style_def(id: &str) -> Option<StyleDef> {
    Some(match id {
        "1" | "klasik" | "kuning-klasik" => StyleDef {
            name: "Classic Yellow", font: "Montserrat ExtraBold", size: 88,
            outline_color: "&H00000000", italic: 0, alignment: 2,
            default_margin_v: 360, default_chunk: 5,
        },
        "2" | "anton" => StyleDef {
            name: "Anton Bold", font: "Anton", size: 92,
            outline_color: "&H00000000", italic: 0, alignment: 2,
            default_margin_v: 360, default_chunk: 5,
        },
        "3" | "hook" => StyleDef {
            name: "Hook ALL CAPS", font: "Montserrat ExtraBold", size: 100,
            outline_color: "&H00000000", italic: -1, alignment: 8,
            default_margin_v: 300, default_chunk: 7,
        },
        "4" | "musik" | "chunk-musik" => StyleDef {
            name: "Music Chunk", font: "Poppins ExtraBold", size: 88,
            outline_color: "&H00000000", italic: 0, alignment: 2,
            default_margin_v: 360, default_chunk: 3,
        },
        "5" | "beauty" => StyleDef {
            name: "Beauty Color Outline", font: "Archivo Black", size: 86,
            outline_color: "&H00964FE1", italic: 0, alignment: 2,
            default_margin_v: 360, default_chunk: 5,
        },
        _ => return None,
    })
}

pub fn parse_timing(text: &str) -> Result<Vec<Word>, String> {
    let t = text.trim();
    if t.starts_with('[') || t.starts_with('{') {
        #[derive(Deserialize)]
        struct Wrap {
            words: Vec<Word>,
        }
        let words: Vec<Word> = if t.starts_with('[') {
            serde_json::from_str(t).map_err(|e| format!("ERROR: bad timing JSON: {e}"))?
        } else {
            serde_json::from_str::<Wrap>(t)
                .map_err(|e| format!("ERROR: bad timing JSON: {e}"))?
                .words
        };
        return validate(words);
    }
    // TSV: word<TAB>start<TAB>end
    let mut words = Vec::new();
    for (i, line) in t.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let p: Vec<&str> = line.split('\t').collect();
        if p.len() != 3 {
            return Err(format!(
                "ERROR: TSV line {} must be word<TAB>start<TAB>end",
                i + 1
            ));
        }
        let start: f64 = p[1].trim().parse().map_err(|_| format!("ERROR: start on line {} is not a number", i + 1))?;
        let end: f64 = p[2].trim().parse().map_err(|_| format!("ERROR: end on line {} is not a number", i + 1))?;
        words.push(Word { word: p[0].trim().to_string(), start, end });
    }
    validate(words)
}

fn validate(mut words: Vec<Word>) -> Result<Vec<Word>, String> {
    words.retain(|w| !w.word.trim().is_empty());
    if words.is_empty() {
        return Err("ERROR: empty timing, no words.".into());
    }
    for w in &words {
        if w.end < w.start || w.start < 0.0 {
            return Err(format!("ERROR: word '{}' has invalid timing ({}..{}).", w.word, w.start, w.end));
        }
        if w.word.contains('\u{1f600}') || w.word.chars().any(|c| (c as u32) >= 0x1F300) {
            return Err(format!("ERROR: word '{}' contains emoji (banned in ASS, tofu risk).", w.word));
        }
    }
    words.sort_by(|a, b| a.start.partial_cmp(&b.start).unwrap());
    Ok(words)
}

fn ts(sec: f64) -> String {
    let cs = (sec * 100.0).round() as i64;
    let (h, m, s, c) = (cs / 360000, (cs / 6000) % 60, (cs / 100) % 60, cs % 100);
    format!("{h}:{m:02}:{s:02}.{c:02}")
}

fn esc(w: &str) -> String {
    w.replace('\\', "").replace('{', "(").replace('}', ")").to_uppercase()
}

pub struct AssOpts {
    pub style: StyleDef,
    pub margin_v: u32,
    pub active_color: String,
    pub chunk: usize,
    pub pop: bool,
}

pub fn valid_color(c: &str) -> bool {
    c.len() == 10
        && c.starts_with("&H")
        && c[2..].chars().all(|x| x.is_ascii_hexdigit())
}

/// Group words into lines: max `chunk` words, break on a gap >0.6s.
fn group(words: &[Word], chunk: usize) -> Vec<Vec<usize>> {
    let mut groups = Vec::new();
    let mut cur: Vec<usize> = Vec::new();
    for (i, w) in words.iter().enumerate() {
        if !cur.is_empty() {
            let prev = &words[*cur.last().unwrap()];
            if cur.len() >= chunk || w.start - prev.end > 0.6 {
                groups.push(std::mem::take(&mut cur));
            }
        }
        cur.push(i);
    }
    if !cur.is_empty() {
        groups.push(cur);
    }
    groups
}

pub fn generate(words: &[Word], o: &AssOpts) -> String {
    let s = &o.style;
    let mut out = String::new();
    out.push_str("[Script Info]\nTitle: clipcore karaoke\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n");
    out.push_str("[V4+ Styles]\n");
    out.push_str("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n");
    out.push_str(&format!(
        "Style: Default,{},{},&H00FFFFFF,&H0000FFFF,{},&H00000000,-1,{},0,0,100,100,0,0,1,12,0,{},40,40,{},1\n\n",
        s.font, s.size, s.outline_color, s.italic, s.alignment, o.margin_v
    ));
    out.push_str("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n");
    for g in group(words, o.chunk.max(1)) {
        for (pos, &wi) in g.iter().enumerate() {
            let w = &words[wi];
            // clamp to next word start: overlapping timing must never
            // render two active words at once
            let end = if pos + 1 < g.len() {
                words[g[pos + 1]].start
            } else {
                w.end
            };
            let end = if end <= w.start { w.start + 0.1 } else { end };
            let mut line = String::new();
            for (j, &gj) in g.iter().enumerate() {
                if j > 0 {
                    line.push(' ');
                }
                if j == pos {
                    if o.pop {
                        line.push_str(&format!(
                            "{{\\1c{}&\\fscx112\\fscy112}}{}{{\\1c&H00FFFFFF&\\fscx100\\fscy100}}",
                            o.active_color,
                            esc(&words[gj].word)
                        ));
                    } else {
                        line.push_str(&format!(
                            "{{\\1c{}&}}{}{{\\1c&H00FFFFFF&}}",
                            o.active_color,
                            esc(&words[gj].word)
                        ));
                    }
                } else {
                    line.push_str(&esc(&words[gj].word));
                }
            }
            out.push_str(&format!(
                "Dialogue: 0,{},{},Default,,0,0,0,,{}\n",
                ts(w.start),
                ts(end),
                line
            ));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn words() -> Vec<Word> {
        parse_timing(r#"[{"word":"susu","start":0.0,"end":0.4},{"word":"kambing","start":0.4,"end":0.9},{"word":"viral","start":0.9,"end":1.4}]"#).unwrap()
    }

    fn opts() -> AssOpts {
        AssOpts { style: style_def("1").unwrap(), margin_v: 360, active_color: "&H0000FFFF".into(), chunk: 5, pop: false }
    }

    #[test]
    fn tanpa_tag_t_dan_satu_kata_berwarna() {
        let a = generate(&words(), &opts());
        assert!(!a.contains("\\t"), "tag \\t dilarang");
        for line in a.lines().filter(|l| l.starts_with("Dialogue:")) {
            assert_eq!(line.matches("&H0000FFFF&").count(), 1, "tepat satu kata aktif: {line}");
        }
        assert_eq!(a.matches("Dialogue:").count(), 3);
        assert!(a.contains("PlayResX: 1080"));
        assert!(a.contains(",360,1"));
    }

    #[test]
    fn tsv_dan_pop() {
        let w = parse_timing("halo\t0\t0.5\ndunia\t0.5\t1.0").unwrap();
        let mut o = opts();
        o.pop = true;
        let a = generate(&w, &o);
        assert!(a.contains("\\fscx112"));
        assert!(!a.contains("\\t"));
    }

    #[test]
    fn lima_gaya_ada() {
        for id in ["1", "2", "3", "4", "5"] {
            assert!(style_def(id).is_some());
        }
        assert_eq!(style_def("4").unwrap().default_chunk, 3);
        assert!(valid_color("&H0000FFFF"));
        assert!(!valid_color("kuning"));
    }
}

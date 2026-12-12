//! loudness + qa + enhance: ffmpeg/ffprobe wrappers, compact verdicts.

use crate::util::{fmt_bytes, need_file, need_tool, Report};
use serde_json::json;
use std::process::Command;

pub const TARGET_LUFS: f64 = -14.0;
pub const TOL_LUFS: f64 = 0.3;
pub const MAX_TP: f64 = -1.0;

#[derive(Debug, PartialEq)]
pub struct Loud {
    pub integrated: f64,
    pub true_peak: f64,
}

impl Loud {
    pub fn pass(&self) -> bool {
        (self.integrated - TARGET_LUFS).abs() <= TOL_LUFS && self.true_peak <= MAX_TP
    }
}

/// Parse the last JSON block from ffmpeg loudnorm print_format=json stderr.
pub fn parse_loudnorm(stderr: &str) -> Result<Loud, String> {
    let start = stderr
        .rfind('{')
        .ok_or("ERROR: loudnorm output has no JSON.")?;
    // walk back to the start of the block containing input_i
    let mut s = start;
    loop {
        let cand = &stderr[s..];
        if cand.contains("input_i") {
            if let Ok(v) = serde_json::from_str::<serde_json::Value>(
                cand.trim_end_matches(|c: char| c != '}'),
            ) {
                let get = |k: &str| -> Option<f64> {
                    v.get(k)?.as_str()?.parse().ok()
                };
                if let (Some(i), Some(tp)) = (get("input_i"), get("input_tp")) {
                    return Ok(Loud { integrated: i, true_peak: tp });
                }
            }
        }
        match stderr[..s].rfind('{') {
            Some(p) => s = p,
            None => return Err("ERROR: could not parse loudnorm JSON.".into()),
        }
    }
}

pub fn loudness(file: &str) -> Result<Report, String> {
    need_tool("ffmpeg")?;
    need_file(file)?;
    let out = Command::new("ffmpeg")
        .args(["-hide_banner", "-i", file, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
        .output()
        .map_err(|e| format!("ERROR: ffmpeg failed to run: {e}"))?;
    let loud = parse_loudnorm(&String::from_utf8_lossy(&out.stderr))?;
    let ok = loud.pass();
    let mut lines = vec![
        format!("{} loudness {}", if ok { "PASS" } else { "FAIL" }, file),
        format!("integrated: {:.2} LUFS (target -14 ±0.3)", loud.integrated),
        format!("true peak : {:.2} dBTP (max -1.0)", loud.true_peak),
    ];
    if !ok {
        lines.push("fix: two-pass loudnorm, end with alimiter=limit=-1.5dB:level=false,aresample=48000".into());
    }
    Ok(Report {
        ok,
        lines,
        json: json!({"ok": ok, "file": file, "integrated_lufs": loud.integrated,
                     "true_peak_dbtp": loud.true_peak, "target_lufs": TARGET_LUFS}),
    })
}

#[derive(Debug, Default)]
pub struct Probe {
    pub width: u64,
    pub height: u64,
    pub duration: f64,
    pub fps: f64,
    pub vcodec: String,
    pub acodec: Option<String>,
    pub size: u64,
}

pub fn parse_probe(v: &serde_json::Value) -> Probe {
    let mut p = Probe::default();
    if let Some(streams) = v.get("streams").and_then(|s| s.as_array()) {
        for st in streams {
            match st.get("codec_type").and_then(|x| x.as_str()) {
                Some("video") if p.vcodec.is_empty() => {
                    p.width = st.get("width").and_then(|x| x.as_u64()).unwrap_or(0);
                    p.height = st.get("height").and_then(|x| x.as_u64()).unwrap_or(0);
                    p.vcodec = st.get("codec_name").and_then(|x| x.as_str()).unwrap_or("").into();
                    if let Some(r) = st.get("r_frame_rate").and_then(|x| x.as_str()) {
                        let mut it = r.split('/');
                        let (n, d) = (it.next().unwrap_or("0"), it.next().unwrap_or("1"));
                        let (n, d): (f64, f64) = (n.parse().unwrap_or(0.0), d.parse().unwrap_or(1.0));
                        if d > 0.0 {
                            p.fps = n / d;
                        }
                    }
                }
                Some("audio") if p.acodec.is_none() => {
                    p.acodec = st.get("codec_name").and_then(|x| x.as_str()).map(|s| s.to_string());
                }
                _ => {}
            }
        }
    }
    if let Some(f) = v.get("format") {
        p.duration = f.get("duration").and_then(|x| x.as_str()).and_then(|s| s.parse().ok()).unwrap_or(0.0);
        p.size = f.get("size").and_then(|x| x.as_str()).and_then(|s| s.parse().ok()).unwrap_or(0);
    }
    p
}

pub fn qa(file: &str, min_duration: Option<f64>) -> Result<Report, String> {
    need_tool("ffprobe")?;
    need_file(file)?;
    let out = Command::new("ffprobe")
        .args(["-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", file])
        .output()
        .map_err(|e| format!("ERROR: ffprobe failed to run: {e}"))?;
    let v: serde_json::Value = serde_json::from_slice(&out.stdout)
        .map_err(|_| "ERROR: ffprobe returned no JSON (corrupt file?).".to_string())?;
    let p = parse_probe(&v);
    let mut items: Vec<(bool, String)> = Vec::new();
    items.push((p.width == 1080 && p.height == 1920,
        format!("resolution {}x{} (target 1080x1920)", p.width, p.height)));
    match min_duration {
        Some(m) => items.push((p.duration >= m,
            format!("duration {:.1} s (campaign minimum {} s)", p.duration, m))),
        None => items.push((p.duration > 0.0, format!("duration {:.1} s", p.duration))),
    }
    items.push((p.fps >= 24.0, format!("fps {:.0} (min 24)", p.fps)));
    items.push((p.vcodec == "h264", format!("video codec {} (target h264)", p.vcodec)));
    match &p.acodec {
        Some(a) => items.push((a == "aac", format!("audio {a} (target aac)"))),
        None => items.push((false, "NO audio stream".into())),
    }
    items.push((p.size > 0, format!("size {}", fmt_bytes(p.size))));
    let ok = items.iter().all(|(pass, _)| *pass);
    let mut lines = vec![format!("{} qa {}", if ok { "PASS" } else { "FAIL" }, file)];
    for (pass, text) in &items {
        lines.push(format!("[{}] {}", if *pass { "OK" } else { "X" }, text));
    }
    Ok(Report {
        ok,
        lines,
        json: json!({"ok": ok, "file": file, "width": p.width, "height": p.height,
                     "duration_sec": p.duration, "fps": p.fps, "vcodec": p.vcodec,
                     "acodec": p.acodec, "size_bytes": p.size,
                     "items": items.iter().map(|(pass, t)| json!({"pass": pass, "text": t})).collect::<Vec<_>>()}),
    })
}

/// video-enhancement.md enhancement presets: (filter chain, crf).
pub fn enhance_preset(p: &str) -> Option<(&'static str, u32)> {
    Some(match p {
        "a" => ("scale=1080:1920:flags=lanczos,cas=0.3,setsar=1,format=yuv420p", 19),
        "b" => ("hqdn3d=1.5:1.5:6:6,scale=1080:1920:flags=lanczos,cas=0.5,setsar=1,format=yuv420p", 19),
        "c" => ("deblock=filter=weak:block=4,hqdn3d=2:2:6:6,deband=range=16:1thr=0.02:2thr=0.02:3thr=0.02,scale=1080:1920:flags=lanczos,cas=0.4,setsar=1,format=yuv420p", 18),
        _ => return None,
    })
}

pub fn enhance(input: &str, output: &str, preset: &str) -> Result<Report, String> {
    need_tool("ffmpeg")?;
    need_file(input)?;
    if input == output {
        return Err("ERROR: output file must differ from input.".into());
    }
    let (chain, crf) = enhance_preset(preset)
        .ok_or_else(|| format!("ERROR: unknown preset '{preset}', choose a|b|c."))?;
    let before = std::fs::metadata(input).map(|m| m.len()).unwrap_or(0);
    let out = Command::new("ffmpeg")
        .args(["-y", "-hide_banner", "-v", "error", "-i", input, "-vf", chain,
               "-c:v", "libx264", "-crf", &crf.to_string(), "-preset", "medium",
               "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", output])
        .output()
        .map_err(|e| format!("ERROR: ffmpeg failed to run: {e}"))?;
    if !out.status.success() {
        let _ = std::fs::remove_file(output); // no partial output left behind
        let err = String::from_utf8_lossy(&out.stderr);
        let last = err.lines().last().unwrap_or("ffmpeg failed");
        return Err(format!("ERROR: enhance failed: {last}"));
    }
    let after = std::fs::metadata(output).map(|m| m.len()).unwrap_or(0);
    let pct = if before > 0 {
        (after as f64 - before as f64) / before as f64 * 100.0
    } else {
        0.0
    };
    Ok(Report {
        ok: true,
        lines: vec![
            format!("OK enhance preset {preset}: {input} -> {output}"),
            format!("size {} -> {} ({:+.1}%)", fmt_bytes(before), fmt_bytes(after), pct),
            "note: burn ASS captions AFTER this chain; check frames (halo/plastic face)".into(),
        ],
        json: json!({"ok": true, "preset": preset, "input": input, "output": output,
                     "size_before": before, "size_after": after, "change_pct": pct}),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parse_loudnorm_contoh() {
        let s = "[Parsed_loudnorm_0 @ 0x1] \n{\n\t\"input_i\" : \"-13.95\",\n\t\"input_tp\" : \"-1.40\",\n\t\"input_lra\" : \"5.0\"\n}\n";
        let l = parse_loudnorm(s).unwrap();
        assert_eq!(l, Loud { integrated: -13.95, true_peak: -1.40 });
        assert!(l.pass());
        assert!(!Loud { integrated: -16.0, true_peak: -1.4 }.pass());
        assert!(!Loud { integrated: -14.0, true_peak: -0.5 }.pass());
    }

    #[test]
    fn preset_enhance() {
        assert!(enhance_preset("a").unwrap().0.contains("cas=0.3"));
        assert!(enhance_preset("c").unwrap().0.starts_with("deblock"));
        assert!(enhance_preset("z").is_none());
    }
}

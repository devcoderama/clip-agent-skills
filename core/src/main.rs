//! clipcore — deterministic core for the clipping skills.
//! Short output for small models. Exit: 0 pass, 1 QA/preflight fail,
//! 2 usage error / missing file. No network, no secrets, no telemetry.

mod ass;
mod media;
mod preflight;
mod util;

use std::process::exit;
use util::{has_flag, take_flag, Report};

const HELP: &str = "\
clipcore 0.1.0 — deterministic clipping core (short output, exit 0/1/2)

USAGE:
  clipcore ass <timing.json|timing.tsv> <out.ass> [--style 1-5] [--margin-v 360|672]
               [--active-color &H0000FFFF] [--chunk N] [--pop]
  clipcore loudness <file>                 PASS if -14 LUFS ±0.3 and TP <= -1.0
  clipcore qa <file> [--min-duration SEC]  1080x1920, fps, codecs, audio, size
  clipcore preflight <meta.json>           campaign title/hashtags/duration/threshold
  clipcore enhance <in> <out> [--preset a|b|c]
  clipcore --help

Styles: 1 classic yellow, 2 Anton, 3 hook, 4 music chunk, 5 beauty.
Add --json to any command for machine output.
Exit codes: 0 = pass/ok, 1 = QA/preflight fail, 2 = usage error/missing file.
Needs ffmpeg + ffprobe in PATH (except ass/preflight).";

fn usage_err(msg: &str) -> ! {
    eprintln!("ERROR: {msg}\nRun: clipcore --help");
    exit(2);
}

fn run_report(r: Result<Report, String>, json: bool) -> ! {
    match r {
        Ok(rep) => {
            let code = if rep.ok { 0 } else { 1 };
            rep.print(json);
            exit(code);
        }
        Err(e) => {
            eprintln!("{e}");
            exit(2);
        }
    }
}

fn cmd_ass(mut args: Vec<String>, json: bool) -> ! {
    let style_id = take_flag(&mut args, "--style").unwrap_or_else(|| "1".into());
    let margin = take_flag(&mut args, "--margin-v");
    let color = take_flag(&mut args, "--active-color")
        .unwrap_or_else(|| "&H0000FFFF".into());
    let chunk = take_flag(&mut args, "--chunk");
    let pop = has_flag(&mut args, "--pop");
    if args.len() != 2 {
        usage_err("ass needs <timing file> <out.ass>");
    }
    let style = match ass::style_def(&style_id) {
        Some(s) => s,
        None => usage_err(&format!("unknown style '{style_id}', choose 1-5")),
    };
    if !ass::valid_color(&color) {
        usage_err("active color must look like &H0000FFFF (ASS &HAABBGGRR)");
    }
    let margin_v: u32 = match margin {
        Some(m) => m.parse().unwrap_or_else(|_| usage_err("--margin-v must be a number")),
        None => style.default_margin_v,
    };
    let chunk_n: usize = match chunk {
        Some(c) => c.parse().unwrap_or_else(|_| usage_err("--chunk must be a number")),
        None => style.default_chunk,
    };
    let text = match std::fs::read_to_string(&args[0]) {
        Ok(t) => t,
        Err(_) => usage_err(&format!("file not found: {}", args[0])),
    };
    let words = match ass::parse_timing(&text) {
        Ok(w) => w,
        Err(e) => {
            eprintln!("{e}");
            exit(2);
        }
    };
    let opts = ass::AssOpts {
        style: style.clone(),
        margin_v,
        active_color: color,
        chunk: chunk_n,
        pop,
    };
    let out = ass::generate(&words, &opts);
    if let Err(e) = std::fs::write(&args[1], &out) {
        eprintln!("ERROR: cannot write {}: {e}", args[1]);
        exit(2);
    }
    let events = out.matches("Dialogue:").count();
    Report {
        ok: true,
        lines: vec![
            format!("OK ass {} (style {} {})", args[1], style_id, style.name),
            format!("{} words, {} events, MarginV {}", words.len(), events, margin_v),
            "guarantee: no \\t tag, exactly one active-colored word per event".into(),
        ],
        json: serde_json::json!({"ok": true, "output": args[1], "style": style_id,
                                 "words": words.len(), "events": events, "margin_v": margin_v}),
    }
    .print(json);
    exit(0);
}

fn main() {
    let mut args: Vec<String> = std::env::args().skip(1).collect();
    let json = has_flag(&mut args, "--json");
    if args.is_empty() || args[0] == "--help" || args[0] == "-h" || args[0] == "help" {
        println!("{HELP}");
        exit(0);
    }
    let cmd = args.remove(0);
    match cmd.as_str() {
        "ass" => cmd_ass(args, json),
        "loudness" => {
            if args.len() != 1 {
                usage_err("loudness needs <file>");
            }
            run_report(media::loudness(&args[0]), json);
        }
        "qa" => {
            let min = take_flag(&mut args, "--min-duration")
                .map(|v| v.parse::<f64>().unwrap_or_else(|_| usage_err("--min-duration must be a number")));
            if args.len() != 1 {
                usage_err("qa needs <file>");
            }
            run_report(media::qa(&args[0], min), json);
        }
        "preflight" => {
            if args.len() != 1 {
                usage_err("preflight needs <meta.json>");
            }
            let text = match std::fs::read_to_string(&args[0]) {
                Ok(t) => t,
                Err(_) => usage_err(&format!("file not found: {}", args[0])),
            };
            let meta: preflight::Meta = match serde_json::from_str(&text) {
                Ok(m) => m,
                Err(e) => usage_err(&format!("bad meta JSON: {e}")),
            };
            run_report(Ok(preflight::check(&meta)), json);
        }
        "enhance" => {
            let preset = take_flag(&mut args, "--preset").unwrap_or_else(|| "a".into());
            if args.len() != 2 {
                usage_err("enhance needs <in> <out>");
            }
            run_report(media::enhance(&args[0], &args[1], &preset), json);
        }
        other => usage_err(&format!("unknown command '{other}'")),
    }
}

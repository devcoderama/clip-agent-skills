use std::path::Path;
use std::process::Command;

pub struct Report {
    pub ok: bool,
    pub lines: Vec<String>,
    pub json: serde_json::Value,
}

impl Report {
    pub fn print(&self, as_json: bool) {
        if as_json {
            println!("{}", serde_json::to_string_pretty(&self.json).unwrap());
        } else {
            for l in self.lines.iter().take(15) {
                println!("{l}");
            }
        }
    }
}

pub fn need_tool(name: &str) -> Result<(), String> {
    let ok = Command::new(name)
        .arg("-version")
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .status()
        .map(|s| s.success())
        .unwrap_or(false);
    if ok {
        Ok(())
    } else {
        Err(format!(
            "ERROR: {name} not found in PATH. Install ffmpeg, then retry."
        ))
    }
}

pub fn need_file(p: &str) -> Result<(), String> {
    if Path::new(p).is_file() {
        Ok(())
    } else {
        Err(format!("ERROR: file not found: {p}"))
    }
}

pub fn fmt_bytes(n: u64) -> String {
    if n >= 1_000_000 {
        format!("{:.2} MB", n as f64 / 1_000_000.0)
    } else if n >= 1_000 {
        format!("{:.1} KB", n as f64 / 1_000.0)
    } else {
        format!("{n} B")
    }
}

/// Take a `--name value` flag value from args; remove from the vec if present.
pub fn take_flag(args: &mut Vec<String>, name: &str) -> Option<String> {
    let pos = args.iter().position(|a| a == name)?;
    if pos + 1 < args.len() {
        let v = args.remove(pos + 1);
        args.remove(pos);
        Some(v)
    } else {
        args.remove(pos);
        None
    }
}

pub fn has_flag(args: &mut Vec<String>, name: &str) -> bool {
    if let Some(pos) = args.iter().position(|a| a == name) {
        args.remove(pos);
        true
    } else {
        false
    }
}

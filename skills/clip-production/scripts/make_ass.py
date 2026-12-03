#!/usr/bin/env python3
"""make_ass.py — generator subtitle ASS karaoke (word-highlight).

Membaca:
  - moments.json (skema disepakati; dipakai juga oleh youtube-clipping):
    {"video_id", "video_title", "generated_at",
     "moments": [{"start", "end", "score", "alasan", "hook", "layout",
                  "risiko_hak_cipta"}]}
  - words.json dari transcribe_words.py (word timestamps).
    ASUMSI PENTING: audio yang ditranskripsi berasal dari KLIP YANG SUDAH
    DI-PRE-TRIM, sehingga timestamp kata relatif terhadap awal klip (t=0).
    Jangan transkripsi audio penuh lalu pakai timestamp absolutnya.

Menghasilkan file ASS dengan:
  - PlayResX=1080 + PlayResY=1920 eksplisit (FontSize = piksel nyata).
  - Preset dari references/caption-preset.md (satu sumber kebenaran):
    FontSize=88, Outline=12, Shadow=0, MarginL/R=40,
    MarginV=360 (shorts-only) / 672 (cross-post).
  - Chunk 3-5 kata per event, maks 2 baris (chunk panjang dipecah).
  - Karaoke word-highlight: tag {\\k<durasi>} per kata (durasi dalam
    centisecond); kata aktif berubah ke SecondaryColour (kuning).
  - Opsi --hook-text: event teks hook 0,00-3,00 dtk (style Hook,
    posisi atas — [perlu-verifikasi] posisi di klip nyata).

Status: [teruji] 4 Des 2026 — ASS dari kata sintetis + moments contoh
  dirender di video 1080x1920: tepi bawah glyph Shorts-only y~1535
  (target 1500-1560), cross-post y~1223 (target <=1248).
"""
import argparse
import json
import sys

PRESETS = {
    "shorts-only": {"marginv": 360},
    "cross-post": {"marginv": 672},
}
FONT_SIZE = 88
OUTLINE = 12
HIGHLIGHT = "&H00FFFF"  # kuning (format ASS: &HBBGGRR)


def fmt_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunk_words(words, size=4, max_chars=42):
    """Kelompokkan kata jadi chunk 3-5 kata; pecah bila teks > max_chars."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        text = "".join(x["word"] for x in cur).strip()
        if len(cur) >= size or len(text) >= max_chars:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def karaoke_text(chunk):
    """Satu event: {\\k<cs>}kata per kata (cs = centisecond)."""
    parts = []
    for w in chunk:
        cs = max(1, int(round((w["end"] - w["start"]) * 100)))
        parts.append("{\\k%d}%s" % (cs, w["word"].strip()))
    return " ".join(parts)


def build_ass(moment, words, preset, hook_text=None, words_basis="clip"):
    mv = PRESETS[preset]["marginv"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Montserrat ExtraBold,{FONT_SIZE},&H00FFFFFF,{HIGHLIGHT},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{OUTLINE},0,2,40,40,{mv},1
Style: Hook,Montserrat ExtraBold,100,&H00FFFFFF,{HIGHLIGHT},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{OUTLINE},0,8,40,40,200,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    if hook_text:
        events.append(
            f"Dialogue: 0,0:00:00.00,0:00:03.00,Hook,,0,0,0,,{hook_text}")
    start, end = float(moment["start"]), float(moment["end"])
    if words_basis == "clip":
        # Kata sudah relatif terhadap awal klip (t=0) — pakai langsung.
        in_window = [w for w in words if 0 <= w["start"] < (end - start)]
        shifted = in_window
    else:
        # Kata absolut terhadap sumber — kurangi awal klip.
        in_window = [w for w in words if start <= w["start"] < end]
        shifted = [dict(w, start=w["start"] - start, end=w["end"] - start)
                   for w in in_window]
    if not shifted:
        print("PERINGATAN: tidak ada kata di dalam window momen "
              f"[{start}-{end}] (basis={words_basis}) — cek pre-trim/transkripsi.",
              file=sys.stderr)
    for chunk in chunk_words(shifted):
        # Timestamp event = waktu relatif klip (ASS berbasis waktu 0).
        events.append(
            f"Dialogue: 0,{fmt_time(chunk[0]['start'])},"
            f"{fmt_time(chunk[-1]['end'])},Default,,0,0,0,,"
            f"{karaoke_text(chunk)}")
    return head + "\n".join(events) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--words", required=True,
                    help="words.json dari transcribe_words.py")
    ap.add_argument("--moments", required=True, help="moments.json")
    ap.add_argument("--moment-index", type=int, default=0,
                    help="Indeks momen yang dipakai (default 0)")
    ap.add_argument("--preset", default="shorts-only",
                    choices=list(PRESETS),
                    help="Preset caption (lihat references/caption-preset.md)")
    ap.add_argument("--hook-text", default=None,
                    help="Teks hook (event 0-3 dtk, style Hook)")
    ap.add_argument("--words-basis", default="clip", choices=["clip", "source"],
                    help="clip: timestamp kata relatif terhadap awal klip "
                    "(default, pipeline pre-trim); source: absolut terhadap "
                    "sumber (dikurangi moment start)")
    ap.add_argument("--out", required=True, help="File ASS output")
    args = ap.parse_args()

    with open(args.moments, encoding="utf-8") as f:
        moments = json.load(f)["moments"]
    moment = moments[args.moment_index]
    with open(args.words, encoding="utf-8") as f:
        wdata = json.load(f)
    words = [w for s in wdata["segments"] for w in s["words"]]
    hook = args.hook_text if args.hook_text is not None else moment.get("hook")
    ass = build_ass(moment, words, args.preset, hook_text=hook,
                    words_basis=args.words_basis)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(ass)
    n_events = ass.count("Dialogue:")
    print(f"OK: {args.out} — preset={args.preset}, momen "
          f"[{moment['start']}-{moment['end']}], {n_events} event, "
          f"hook={'ya' if hook else 'tidak'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

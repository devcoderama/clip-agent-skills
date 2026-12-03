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
    Default preset = cross-post (disamakan dengan qa_check.py);
    --platform {shorts,tiktok,reels,auto} memilih preset otomatis,
    --preset eksplisit menang atas --platform.
  - Chunk maks 4 kata per event, lebar render maks 760 px (chunk lebar
    dipecah sebelum melewati rail TikTok x940 — chunking berbasis
    lebar piksel, DEFECT-1, Des 2026; lihat chunk_words()).
  - Karaoke word-highlight: tag {\\k<durasi>} per kata (durasi dalam
    centisecond); kata aktif berubah ke SecondaryColour (kuning).
  - Opsi --hook-text: event teks hook 0,00-3,00 dtk (style Hook,
    posisi atas — [teruji] di klip nyata B1 4 Des 2026: MarginV=300
    menaruh teks di y~313-383, di dalam safe zone cross-post
    y288-1248; MarginV=200 lama menaruh teks di y213-283, DI ATAS
    safe zone — jangan kembalikan).

Status: [teruji] 4 Des 2026 — ASS dari kata sintetis + moments contoh
  dirender di video 1080x1920: tepi bawah glyph Shorts-only y~1535
  (target 1500-1560), cross-post y~1223 (target <=1248).
"""
import argparse
import json
import os
import sys

PRESETS = {
    "shorts-only": {"marginv": 360},
    "cross-post": {"marginv": 672},
}
# Pemilihan preset otomatis dari target platform (D6; UPGRADE-PLAN §1.1.2):
# default preset disamakan dengan qa_check.py (--caption-preset default
# cross-post) supaya klip render-default tidak FAIL palsu di QA-default.
# shorts -> shorts-only (aman di Shorts saja); tiktok/reels -> cross-post
# (aman lintas platform); auto -> cross-post (paling aman).
PLATFORM_PRESETS = {
    "shorts": "shorts-only",
    "tiktok": "cross-post",
    "reels": "cross-post",
    "auto": "cross-post",
}
DEFAULT_PRESET = "cross-post"
FONT_SIZE = 88
OUTLINE = 12
HIGHLIGHT = "&H00FFFF"  # kuning (format ASS: &HBBGGRR)

# --- Batas lebar chunk caption (perbaikan DEFECT-1, Des 2026) ---
# Chunk lama (maks 4 kata / 42 karakter) TIDAK membatasi lebar piksel:
# 4 kata panjang ("whiskers because Harry", PIL 1123 px) ter-render
# selebar ~722 px (xmax ~x901 — 39 px dari rail kanan TikTok x940);
# chunk yang sedikit lebih panjang FAIL ui_overlay di qa_check.
# Chunking baru berbasis lebar piksel TER-RENDER:
#   * lebar render = panjang advance PIL (Montserrat ExtraBold,
#     FontSize 88) x RENDER_WIDTH_FACTOR. Faktor terukur 0,641-0,645
#     di VM ini (ffmpeg 8.1.2 + libass: 6 teks x 2 ukuran + 14 event
#     A3 nyata + 3 event klip A3 60-70 — prediksi vs x_range qa_check
#     <= 5 px). 0,66 = pembulatan ke atas + margin (kerning HarfBuzz
#     libass vs PIL, anti-alias tepi). JANGAN turunkan tanpa ukur
#     ulang render (drawtext ffmpeg + PIL memberi 1036 px untuk teks
#     yang sama — libass-lah yang merender ~0,64x, BUKAN PIL yang salah).
#   * MAX_CHUNK_RENDER_PX = 760: teks terpusat (Alignment 2, x=540)
#     -> xmax = 540 + 760/2 = 920 < rail TikTok x940 (zona paling
#     ketat qa_check.UI_ZONES; Shorts x945, Reels x960 lebih longgar),
#     xmin = 160 > MarginL 40, dan < 1000 (lebar area MarginL/R)
#     sehingga libass tidak pernah wrap chunk jadi 2 baris.
#   * Satu kata yang sendirian sudah melewati batas TIDAK bisa dipecah
#     (karaoke per kata) — dibiarkan apa adanya; kata sepanjang itu
#     tidak ada di transkrip nyata (kata terpanjang A3 ~10 karakter).
MAX_CHUNK_RENDER_PX = 760
RENDER_WIDTH_FACTOR = 0.66
FALLBACK_MAX_CHARS = 20  # tanpa metrik font (PIL/font tidak ada —
# tidak terjadi di VM ini): batas karakter darurat. Diukur dari render
# A3 nyata: chunk <= 22 karakter semuanya <= x901 (qa_check); 20
# memberi margin. Ini BATAS EMPIRIS, bukan jaminan — teks all-caps /
# penuh 'W' masih bisa melewati rail; jaminan hanya berlaku dengan
# metrik font (jalur utama di atas).


def resolve_preset(preset, platform="auto"):
    """Pilih preset akhir: --preset eksplisit menang atas --platform.

    preset=None (tidak diberi) -> preset dari platform (default auto ->
    cross-post). preset eksplisit yang valid -> dipakai apa adanya.
    """
    if preset is not None:
        if preset not in PRESETS:
            raise ValueError(f"preset tidak dikenal: {preset}")
        return preset
    if platform not in PLATFORM_PRESETS:
        raise ValueError(f"platform tidak dikenal: {platform}")
    return PLATFORM_PRESETS[platform]


def fmt_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _find_font_file():
    """Cari file Montserrat ExtraBold — font yang dipakai render libass.

    Urutan: (1) fc-match (fontconfig — sumber yang sama dipakai libass
    untuk memilih font dari Fontname ASS); (2) jalur umum di VM ini.
    Kembalikan path atau None.
    """
    import shutil
    import subprocess
    fc = shutil.which("fc-match")
    if fc:
        try:
            out = subprocess.run(
                [fc, "-f", "%{file}", "Montserrat ExtraBold"],
                capture_output=True, text=True, timeout=10)
            path = out.stdout.strip()
            if path and os.path.exists(path):
                return path
        except (OSError, subprocess.SubprocessError):
            pass
    home = os.path.expanduser("~")
    for cand in (os.path.join(home, ".fonts", "Montserrat-ExtraBold.ttf"),
                 "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
                 "/usr/local/share/fonts/Montserrat-ExtraBold.ttf"):
        if os.path.exists(cand):
            return cand
    return None


def _build_measurer():
    """Callable(text) -> lebar render estimasi (px) atau None.

    (1) PIL + Montserrat ExtraBold (faktor RENDER_WIDTH_FACTOR) —
        jalur utama. (2) PIL + DejaVu Sans Bold (faktor 0,90) — proxy
        konservatif bila Montserrat tidak ada: DejaVu LEBIH LEBAR dari
        Montserrat untuk teks yang sama (rasio PIL 1,02-1,13 di 10 teks
        uji; terendah 0,94 untuk 'WWWW WWWW') dan faktor rendernya
        0,856 terukur — estimasi 0,90 x PIL-DejaVu selalu >= render
        Montserrat (0,94 x 0,90 = 0,85 > 0,645). (3) None -> chunk_words
        memakai batas karakter darurat FALLBACK_MAX_CHARS.
    PIL diimpor malas supaya skrip ini tetap jalan tanpa PIL (stdlib
    saja) — hanya pengukuran lebar yang hilang, bukan fungsinya.
    """
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    path = _find_font_file()
    if path:
        try:
            font = ImageFont.truetype(path, FONT_SIZE)
            return lambda text: font.getlength(text) * RENDER_WIDTH_FACTOR
        except (OSError, ValueError):
            pass
    for cand in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(cand):
            try:
                font = ImageFont.truetype(cand, FONT_SIZE)
                return lambda text: font.getlength(text) * 0.90
            except (OSError, ValueError):
                pass
    return None


_MEASURER_CACHE = {"done": False, "fn": None}


def _text_render_width(text):
    """Lebar render estimasi satu baris teks (px, ruang 1080) atau None
    bila metrik font tidak tersedia (lihat _build_measurer)."""
    if not _MEASURER_CACHE["done"]:
        _MEASURER_CACHE["fn"] = _build_measurer()
        _MEASURER_CACHE["done"] = True
    fn = _MEASURER_CACHE["fn"]
    return fn(text) if fn is not None else None


def chunk_words(words, size=4, max_chars=42, max_width_px=MAX_CHUNK_RENDER_PX):
    """Kelompokkan kata jadi chunk: maks `size` kata, maks `max_chars`
    karakter, DAN maks `max_width_px` lebar render (px).

    Lebar diukur _text_render_width (PIL + Montserrat ExtraBold, faktor
    render libass); bila metrik font tidak ada, batas lebar diganti
    batas karakter darurat FALLBACK_MAX_CHARS. Kata yang sendirian
    melewati batas lebar tetap satu chunk (tidak bisa dipecah tengah
    kata — karaoke per kata).
    """
    chunks, cur, cur_text = [], [], ""
    for w in words:
        word = w["word"].strip()
        trial = f"{cur_text} {word}".strip() if cur_text else word
        width = _text_render_width(trial)
        if width is not None:
            too_wide = width > max_width_px
        else:
            too_wide = len(trial) >= FALLBACK_MAX_CHARS
        if cur and (len(cur) >= size or len(trial) >= max_chars or too_wide):
            chunks.append(cur)
            cur, cur_text = [], ""
            trial = word
        cur.append(w)
        cur_text = trial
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
Style: Hook,Montserrat ExtraBold,100,&H00FFFFFF,{HIGHLIGHT},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{OUTLINE},0,8,40,40,300,1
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
    ap.add_argument("--preset", default=None,
                    choices=list(PRESETS),
                    help="Preset caption (lihat references/caption-preset.md). "
                    "Eksplisit menang atas --platform; bila tidak diberi, "
                    "preset dipilih dari --platform (default: cross-post)")
    ap.add_argument("--platform", default="auto",
                    choices=list(PLATFORM_PRESETS),
                    help="Target platform untuk pemilihan preset otomatis: "
                    "shorts -> shorts-only, tiktok/reels -> cross-post, "
                    "auto -> cross-post (default)")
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
    preset = resolve_preset(args.preset, args.platform)
    ass = build_ass(moment, words, preset, hook_text=hook,
                    words_basis=args.words_basis)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(ass)
    n_events = ass.count("Dialogue:")
    print(f"OK: {args.out} — preset={preset} (platform={args.platform}), momen "
          f"[{moment['start']}-{moment['end']}], {n_events} event, "
          f"hook={'ya' if hook else 'tidak'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

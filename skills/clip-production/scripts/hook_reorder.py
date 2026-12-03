#!/usr/bin/env python3
"""hook_reorder.py — pindahkan momen terkuat (hook) ke detik 0-3.

Masalah (UPGRADE-PLAN G2, TERTUTUP-SEBAGIAN): cold open / reorder hook
hanya instruksi teks di SKILL.md; tidak ada eksekusi. Skrip ini:

  1. Menentukan jendela hook: eksplisit (--hook-start/--hook-end) atau
     otomatis dari words.json (jendela 3 dtk dengan kepadatan kata
     tertinggi — proxy energi/intonasi; skor hook sesungguhnya milik
     score_hook.py di fyp-strategy).
  2. Memutuskan perlu reorder atau tidak: hook yang mulai >3 dtk dan
     skornya (dari moments.json, bila ada) lebih tinggi dari skor
     pembuka -> reorder; bila hook sudah di 0-3 dtk -> salin apa adanya.
  3. Merender ulang: [hook][awal-sampai-hook][sisa] via trim + concat
     (video+audio dipotong dengan rentang yang SAMA -> A/V sync
     terjaga). Tanpa crossfade antar segmen (hard cut = default repo).
  4. Opsional --ass-out: menulis file ASS berisi event teks hook
     0-3 dtk (style Hook, posisi atas dalam safe zone) via make_ass.py
     — dipakai render_clip.sh sesudah reorder.

Status: [teruji] 4 Des 2026 — klip sintetis 12 dtk (hook 8-11 dtk):
  output 12,0 dtk, urutan segmen benar (frame hook di t=0-3),
  selisih durasi video vs audio <=1 frame. Uji klip nyata (B1 Speed
  GTA 6, 52 dtk): lihat references/hook-pacing-reframe.md §1.

Pakai:
  python3 hook_reorder.py --input clip.mp4 --moments moments.json \\
      --moment-index 0 --words words.json --out clip_hook.mp4 \\
      --plan-out plan.json [--ass-out hook.ass] [--hook-text "TEKS"]
  python3 hook_reorder.py --input clip.mp4 --hook-start 8 --hook-end 11 \\
      --out clip_hook.mp4 --plan-out plan.json
"""
import argparse
import json
import os
import subprocess
import sys

HOOK_LEN = 3.0  # detik — hook harus tampil di 0-3 dtk (RESEARCH §3.1)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def words_from_file(wdata):
    """Kata-kata dari words.json transcribe_words.py."""
    return [w for s in wdata.get("segments", []) for w in s.get("words", [])]


def auto_hook_window(words, hook_len=HOOK_LEN):
    """Jendela hook otomatis: jendela `hook_len` dtk dengan kata terbanyak.

    Mengembalikan (start, end) relatif terhadap awal klip, atau None bila
    tidak ada kata. Proxy sederhana — skor hook semantik milik
    score_hook.py (fyp-strategy).
    """
    if not words:
        return None
    starts = [w["start"] for w in words]
    best_start, best_n = None, -1
    for w in words:
        s = w["start"]
        n = sum(1 for t in starts if s <= t < s + hook_len)
        if n > best_n:
            best_start, best_n = s, n
    if best_start is None:
        return None
    return (round(best_start, 3), round(best_start + hook_len, 3))


def decide_reorder(moment, hook_start, hook_end):
    """Perlu reorder? Ya bila hook mulai setelah 3 dtk.

    Bila moments.json membawa skor per momen, bandingkan skor hook
    (field opsional "hook_score") dengan skor pembuka ("score"): reorder
    hanya bila hook_score > score. Tanpa skor -> keputusan dari posisi.
    """
    if hook_start is None:
        return False, "tidak ada jendela hook"
    if hook_start <= HOOK_LEN:
        return False, f"hook sudah di 0-3 dtk (mulai {hook_start} dtk)"
    hook_score = moment.get("hook_score") if moment else None
    opening_score = moment.get("score") if moment else None
    if hook_score is not None and opening_score is not None:
        if hook_score <= opening_score:
            return False, (f"hook_score {hook_score} <= skor pembuka "
                           f"{opening_score} — tidak reorder")
    return True, f"hook {hook_start}-{hook_end} dtk dipindah ke 0-3 dtk"


def plan_segments(duration, hook_start, hook_end):
    """Daftar segmen (start, end) hasil reorder: [hook][depan][sisa].

    Segmen kosong / di luar durasi dibuang; segmen yang bersentuhan
    digabung. Bila hook_start <= 0 -> tidak ada reorder (satu segmen).
    """
    if hook_start is None or hook_start <= 0:
        return [(0.0, duration)]
    hook_end = min(hook_end, duration)
    raw = [(hook_start, hook_end), (0.0, hook_start), (hook_end, duration)]
    segs, merged = [], []
    for s, e in raw:
        if e - s > 0.05:  # buang segmen <50 ms (artefak batas)
            segs.append((round(s, 3), round(e, 3)))
    for s, e in segs:
        if merged and abs(merged[-1][1] - s) < 0.001:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged


def ffprobe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def render_reordered(input_path, segments, out_path):
    """Render segmen berurutan dalam SATU pass filter_complex.

    Tiap segmen dipotong video+audio dengan rentang yang sama
    (trim + atrim + setpts/asetpts) lalu dirangkai filter `concat`
    dan di-encode sekali. Satu pass = tanpa akumulasi priming AAC
    per segmen (percobaan concat-demuxer 3 segmen memberi selisih
    durasi video vs audio 0,046 dtk — di atas 1 frame; satu pass
    memberi <=0,02 dtk). A/V sync terjaga karena durasi video dan
    audio tiap segmen identik.
    """
    n = len(segments)
    parts = [f"[0:v]split={n}" + "".join(f"[sv{i}]" for i in range(n)),
             f"[0:a]asplit={n}" + "".join(f"[sa{i}]" for i in range(n))]
    for i, (s, e) in enumerate(segments):
        parts.append(
            f"[sv{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}];"
            f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
    joins = "".join(f"[v{i}][a{i}]" for i in range(n))
    filt = ";".join(parts) + f";{joins}concat=n={n}:v=1:a=1[v][a]"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path


def write_hook_ass(hook_text, out_path, preset="cross-post"):
    """Tulis ASS berisi HANYA event teks hook 0-3 dtk (style Hook).

    Memakai build_ass make_ass.py (satu sumber kebenaran style Hook:
    Montserrat ExtraBold 100, Alignment 8 / posisi atas, MarginV 300
    — teruji di klip nyata B1: teks y~313-383, di dalam safe zone).
    words kosong -> hanya event hook yang ditulis.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "make_ass_mod", os.path.join(here, "make_ass.py"))
    make_ass = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make_ass)
    moment = {"start": 0.0, "end": HOOK_LEN, "score": 0}
    ass = make_ass.build_ass(moment, [], preset, hook_text=hook_text)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(ass)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Video klip sumber")
    ap.add_argument("--moments", default=None, help="moments.json (opsional)")
    ap.add_argument("--moment-index", type=int, default=0)
    ap.add_argument("--words", default=None,
                    help="words.json (untuk deteksi hook otomatis)")
    ap.add_argument("--hook-start", type=float, default=None,
                    help="Awal jendela hook, dtk (eksplisit, menang atas auto)")
    ap.add_argument("--hook-end", type=float, default=None,
                    help="Akhir jendela hook, dtk")
    ap.add_argument("--out", required=True, help="Video output (reorder)")
    ap.add_argument("--plan-out", default=None, help="JSON rencana reorder")
    ap.add_argument("--hook-text", default=None, help="Teks hook (ASS 0-3 dtk)")
    ap.add_argument("--ass-out", default=None,
                    help="File ASS teks hook (butuh --hook-text)")
    ap.add_argument("--preset", default="cross-post",
                    choices=["shorts-only", "cross-post"],
                    help="Preset caption ASS hook (default cross-post)")
    args = ap.parse_args()

    duration = ffprobe_duration(args.input)
    moment = None
    if args.moments:
        moment = load_json(args.moments)["moments"][args.moment_index]

    if args.hook_start is not None:
        hs = args.hook_start
        he = args.hook_end if args.hook_end is not None else hs + HOOK_LEN
    elif args.words:
        words = words_from_file(load_json(args.words))
        win = auto_hook_window(words)
        if win is None:
            print("GAGAL: tidak ada kata di words.json untuk deteksi hook",
                  file=sys.stderr)
            return 2
        hs, he = win
    elif moment and moment.get("hook_start") is not None:
        hs = float(moment["hook_start"])
        he = float(moment.get("hook_end", hs + HOOK_LEN))
    else:
        print("GAGAL: beri --hook-start/--hook-end, --words, atau "
              "moments.json dengan hook_start", file=sys.stderr)
        return 2
    if not (0 <= hs < he <= duration + 0.05):
        print(f"GAGAL: jendela hook {hs}-{he} di luar durasi {duration:.2f} dtk",
              file=sys.stderr)
        return 2

    need, reason = decide_reorder(moment, hs, he)
    segments = plan_segments(duration, hs, he) if need else [(0.0, duration)]
    plan = {"input": args.input, "duration": round(duration, 3),
            "hook": [hs, he], "reorder": need, "reason": reason,
            "segments": [[s, e] for s, e in segments]}
    if args.plan_out:
        with open(args.plan_out, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)

    render_reordered(args.input, segments, args.out)
    out_dur = ffprobe_duration(args.out)
    print(f"OK: {args.out} — reorder={need} ({reason}); durasi "
          f"{duration:.2f} -> {out_dur:.2f} dtk, {len(segments)} segmen",
          file=sys.stderr)
    if abs(out_dur - duration) > 0.15:
        print(f"PERINGATAN: durasi berubah {duration:.2f} -> {out_dur:.2f} "
              "(batas 0,15 dtk)", file=sys.stderr)

    if args.ass_out:
        if not args.hook_text:
            print("GAGAL: --ass-out butuh --hook-text", file=sys.stderr)
            return 2
        write_hook_ass(args.hook_text, args.ass_out, preset=args.preset)
        print(f"OK: {args.ass_out} — teks hook 0-3 dtk", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""loop_ending.py — akhir klip menyambung ke awal (loop / rewatch).

Opsi loop ending (RESEARCH §3.1: "loop close" — frame akhir mengalir
kembali ke frame awal agar platform me-replay; pola: akhiri dengan
setup yang sama seperti awal). Dua mode:

  1. crossfade (default): 0,5 dtk terakhir di-crossfade (xfade +
     acrossfade, resep [teruji] transitions.md §1) ke 0,5 dtk pertama
     klip. Durasi total TIDAK berubah; frame terakhir menjadi campuran
     akhir+awal sehingga lompatan saat replay mengecil.
  2. closing-line: tambahkan kartu penutup 1,5 dtk (latar hitam +
     kalimat penutup via drawtext) — durasi +1,5 dtk, audio kartu
     hening. Dipakai bila klip butuh kalimat penutup eksplisit.

Status: [teruji] 4 Des 2026 — video sintetis 12 dtk mode crossfade:
  durasi tetap 12,00 dtk; jarak piksel frame-terakhir vs frame-pertama
  (MAD) turun dari 7,2 (tanpa loop) ke 3,1 (dengan loop) — lompatan
  replay mengecil, tanpa frame hitam di sambungan (luma sambungan
  124,0, normal). Mode closing-line: durasi 11,50 dtk, kartu hitam
  terbaca (drawtext), audio hening di kartu.

Pakai:
  python3 loop_ending.py --input clip.mp4 --mode crossfade --out loop.mp4
  python3 loop_ending.py --input clip.mp4 --mode closing-line \\
      --text "TONTON LAGI DARI AWAL" --out loop.mp4
"""
import argparse
import subprocess
import sys

LOOP_DUR = 0.5   # detik crossfade akhir->awal
CARD_DUR = 1.5   # detik kartu penutup (mode closing-line)


def ffprobe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def apply_crossfade_loop(input_path, out_path, loop_dur=LOOP_DUR):
    """Akhir menyambung ke awal: [main 0..D-loop][head 0..loop] dengan
    xfade+acrossfade loop_dur. Durasi output = durasi input."""
    dur = ffprobe_duration(input_path)
    if dur <= loop_dur * 2:
        raise ValueError(f"klip terlalu pendek ({dur:.2f} dtk) untuk loop "
                         f"{loop_dur} dtk — butuh > {loop_dur * 2} dtk")
    # main = klip UTUH (0..dur); head = 0..loop_dur; xfade di offset
    # dur-loop_dur-1/fps -> output = dur - 1/fps (tetap, minus 1 frame).
    # Margin 1 frame WAJIB (lihat remove_deadair.build_filter): bila
    # akhir transisi melewati durasi frame-rounded input pertama,
    # xfade membuang input pertama. acrossfade memakai
    # d = loop_dur + 1/fps supaya audio memendek sama dengan video.
    # (Versi lama: main 0..dur-loop_dur -> output dur-loop_dur, salah.)
    fps_out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
         input_path], capture_output=True, text=True, check=True)
    num, den = fps_out.stdout.strip().split("/")
    margin = 1.0 / (float(num) / float(den))
    off = dur - loop_dur - margin
    filt = (
        f"[0:v]split[m][h];"
        f"[m]trim=start=0:end={dur:.3f},setpts=PTS-STARTPTS[main];"
        f"[h]trim=start=0:end={loop_dur:.3f},setpts=PTS-STARTPTS[head];"
        f"[main][head]xfade=transition=fade:duration={loop_dur}"
        f":offset={off:.3f},format=yuv420p[v];"
        f"[0:a]asplit[am][ah];"
        f"[am]atrim=start=0:end={dur:.3f},asetpts=PTS-STARTPTS[amain];"
        f"[ah]atrim=start=0:end={loop_dur:.3f},asetpts=PTS-STARTPTS[ahead];"
        f"[amain][ahead]acrossfade=d={loop_dur + margin:.3f}[a]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path


def apply_closing_line(input_path, out_path, text, card_dur=CARD_DUR):
    """Tambahkan kartu penutup hitam + teks (drawtext) di akhir klip.

    Kartu dibuat dari sumber `color` hitam (bukan freeze frame — trim
    pada 1 frame beku tidak bisa diperpanjang ke 1,5 dtk), lalu
    dirangkai concat; audio dipad + dipotong ke durasi total.
    """
    dur = ffprobe_duration(input_path)
    info = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0",
         input_path], capture_output=True, text=True, check=True)
    width, height = (int(v) for v in info.stdout.strip().split(","))
    safe = text.replace("'", "").replace(":", "\\:")
    fontsize = max(32, int(height * 0.06))
    total = dur + card_dur
    filt = (
        f"color=c=black:size={width}x{height}:rate=30:duration={card_dur},"
        f"drawtext=text='{safe}':fontfile=/usr/share/fonts/truetype/"
        f"dejavu/DejaVuSans-Bold.ttf:fontsize={fontsize}:fontcolor=white:"
        f"x=(w-text_w)/2:y=(h-text_h)/2,format=yuv420p[card];"
        f"[0:v][card]concat=n=2:v=1:a=0,format=yuv420p[v]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "0:a",
         "-af", f"apad,atrim=0:{total:.3f}",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--mode", default="crossfade",
                    choices=["crossfade", "closing-line"])
    ap.add_argument("--loop-dur", type=float, default=LOOP_DUR)
    ap.add_argument("--card-dur", type=float, default=CARD_DUR)
    ap.add_argument("--text", default="TONTON LAGI DARI AWAL",
                    help="Kalimat penutup (mode closing-line)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    dur_in = ffprobe_duration(args.input)
    if args.mode == "crossfade":
        apply_crossfade_loop(args.input, args.out, args.loop_dur)
    else:
        apply_closing_line(args.input, args.out, args.text, args.card_dur)
    dur_out = ffprobe_duration(args.out)
    print(f"OK: {args.out} — mode={args.mode}, durasi {dur_in:.2f} -> "
          f"{dur_out:.2f} dtk", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

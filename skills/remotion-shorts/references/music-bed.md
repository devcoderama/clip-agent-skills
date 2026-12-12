# Music Bed + Ducking — Safely Licensed Sources (Remotion Shorts)

> Research source: `../../docs/RESEARCH-2026-12.md` §5.2 + §1.6
> (`last_verified: 2026-12-04`).

## Usable music sources

| Source | License | Commercial? | Attribution? | Notes |
|---|---|---|---|---|
| **YouTube Audio Library** (in YouTube Studio) | YouTube Audio Library / CC license (per track) | Yes, for YouTube videos (incl. YPP monetization) | CC tracks only (Copy button writes the credit) | **Safest for YouTube** — pre-cleared against Content ID. Check license before use outside YouTube |
| **Pixabay Music** (pixabay.com/music/) | Pixabay Content License | Yes (incl. ads & monetized videos) | No (appreciated) | Must not resell as-is / use as trademark. Keep the License Certificate in case of a Content ID claim (some tracks are registered in Content ID) |
| **Mixkit** (mixkit.co/free-stock-music/) | Mixkit Free License | Yes | No | No signup; WAV+MP3 |
| **Freesound** (freesound.org) — CC0 files ONLY | **Per file: CC0 / CC BY / CC BY-NC / Sampling+** | Depends on file — **CC BY-NC & Sampling+ FORBIDDEN for commercial/ads** | CC BY: required (name + link + license); CC0: no | MUST check EACH file's license; free account needed to download |

**NEVER:** paste a commercial song from an external editor (unlicensed
→ claim/block possible); use Freesound CC BY-NC /
Sampling+ for monetized content; replace Whop campaign live audio
with music (repo rule).

**One song carries TWO rights** (composition + recording); a license
covering only one does not clear the song.

## Usage rules

- Music bed = background, not the lead: music **-18 to -24 dB below
  narration** while narration speaks (ducking, see below).
- Don't put music over the first 3-sec hook if it hurts hook
  readability — the hook must work without sound.
- Final loudness target: -14 LUFS, true peak ≤ -1 dBTP as a
  **working target** (not an official TikTok/IG spec — RESEARCH §1.7 #10).
- Log each music file in `sources.md`: title, file-page URL,
  license, attribution if required (see `sources-template.md`).

## Attribution template (if the license requires it)

```text
Musik latar: "<Judul Trek>" oleh <Nama Kreator> (<URL halaman file>),
lisensi <CC BY 4.0 / ...>. Atribusi: <teks atribusi sesuai lisensi>.
```

Keep this text in `sources.md` AND in the video description if the license
requires public attribution (CC BY).

## Ducking — volume envelope, NOT `sidechaincompress`

The old command in `template/README.md` used `sidechaincompress`
— **DO NOT USE IT AGAIN** for background music: its RMS detection reacts
slowly (a delayed 1-sec sidechain only lowers dialogue ~1,5 dB)
so ducking is barely audible [tested — transitions.md].
Use `scripts/duck_music.py` (deterministic volume envelope):

```bash
# [tested] — music -12 dB base, -12 dB more while narration speaks (total ~-24 dB)
python3 scripts/duck_music.py --narration narasi.wav --music music.wav --output mix.wav
```

The script detects speech segments (silencedetect), lowers the music
by a fixed factor during those segments (pad ±0,05 sec), then re-measures
music RMS in speech vs pause windows and reports the ratio.
Measured result on synthetic audio (4 Dec 2026): 2-sec speech segment →
ratio **-11,5 dB (target -12 dB)**; 1-sec segment → -10,2 dB
(off by ~2 dB due to the `volume` audio frame ~21 ms at segment edges —
the shorter the segment, the bigger the miss; real narration has long
segments so this effect is small).

Verify ducking **NOT** with `volumedetect` + `-ss`/`-to`
(gives misleading numbers) — measure RMS from decoded PCM per
window (what this script does).

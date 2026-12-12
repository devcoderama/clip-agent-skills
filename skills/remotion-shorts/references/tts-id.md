# Indonesian TTS — Comparison + Test Evidence (Remotion Shorts)

> Comparison ONLY — no purchase/subscription was made.
> Prices checked Nov 2026, may change — re-check before buying.
> Research source: `../../docs/RESEARCH-2026-12.md` §5.1
> (`last_verified: 2026-12-04`).

## Comparison table

| Option | Quality (Indonesian) | License | Cost (Nov 2026) | Verdict |
|---|---|---|---|---|
| **ElevenLabs** (Senandika voice used in production) | Best in class; Multilingual v2 supports ID (29 languages); v3 70+ languages; native ID voices: Andi, Putri Maharani, Bian, Dakocan, Ahmad | Commercial license on ALL paid plans; Free = non-commercial + attribution | Free 10 rb credits/mo; Starter $6/mo (30 rb credits); Creator $22/mo (121 rb); Pro $99/mo (600 rb); 1 credit/character. API v3/Multilingual v2 $80/1 jt characters; Turbo/Flash $40/1 jt | **USE (primary)** — the only premium ID TTS tested in repo production |
| **Piper `id_ID-news_tts-medium`** | Good for drafts; Piper's only official ID voice | **NON-COMMERCIAL** — Lessac descendant (research-only); engine GPL-3.0-or-later; each voice has its own license | Free (local, CPU) | **DO NOT USE for monetized/Clip Ship content.** OK for internal drafts / timing tests |
| **Google Cloud TTS (id-ID)** | Good (Neural2/WaveNet); no voice cloning | Google Cloud terms (commercial, pay per use) | Standard/WaveNet $4/1 jt characters (4 jt free/mo); Neural2 $16/1 jt (1 jt free); Chirp 3 HD $30/1 jt (1 jt free); Studio $160/1 jt | **ALTERNATIVE** — cheapest for ID narration if ElevenLabs credits run out; exact id-ID voice list `[needs-verification]` on Google's voices page |
| Kokoro-82M | NO Indonesian (8 languages: EN, JA, ZH, ES, FR, HI, IT, PT-BR) | Apache-2.0 (commercial OK) | Free (local, CPU) | **DO NOT USE for ID**; OK for English narration |
| Qwen3-TTS (0.6B/1.7B) | NO Indonesian (10 languages, no ID) | Apache-2.0 (commercial OK) | Free (local; cloning from a 3-second clip) | **DO NOT USE for ID** |
| Coqui XTTS v2 | 17 languages (incl. ID) | **Coqui Public Model License — NON-COMMERCIAL ONLY** | Free (non-commercial) | **DO NOT USE** |
| F5-TTS | Varies by checkpoint | Weights **CC-BY-NC-4.0 (non-commercial)** | Free (non-commercial) | **DO NOT USE** |

**Key finding [tested — Phase 1 research]:** NO permissively licensed
open-weight TTS model supports Indonesian (Kokoro & Qwen3-TTS do not cover
ID). For commercial ID narration, the only options are paid services
(ElevenLabs / Google Cloud TTS).

**Voice license rule:** the engine may be free (MIT/Apache) but **the voice
can carry a separate license** — always check the voice license, not just
the engine license. Do not imitate a real person's voice without permission.

## `sync_words.py` test evidence — real TTS audio, `small` model [tested]

Tested 4 Dec 2026 (see `tests/test_remotion.py`):

| Audio | Duration | Script words | Result | Notes |
|---|---|---|---|---|
| Piper `id_ID-news_tts` (draft, immortal-animals script) | 35,9 seconds (22,05 kHz → resample 16 kHz) | 97 | 97 words, 20 karaoke chunks, 0 warnings, monotonic timing, last word ends at 35,66 seconds | DRAFT ONLY — non-commercial voice |
| ElevenLabs Senandika voice (production, Gen Z script) | 42,19 seconds (44,1 kHz → resample 16 kHz) | 98 | 98 words, 20 karaoke chunks, 0 warnings, monotonic timing, last word ends at 41,86 seconds | Production |

**ElevenLabs alignment quality [tested]:** of 98 words, the 67 words whose
positions exactly match the old production `words.json` agree on start time
within **0,3 seconds (67/67 = 100%)**. The rest differ NOT because timing is
wrong — but because the old `words.json` was built from Whisper transcript
text (misspellings: "nelfon", "telefon", "lipak", "bumer", "GenZ"), while
`sync_words.py` takes display text from the **original script** (correct
spelling) — exactly the designed behavior (§5.5). The `[needs-verification]`
item in UPGRADE-PLAN §1 (G11) for `sync_words.py` `small` model on real TTS
is now **CLOSED**.

**Trap that still applies:** faster-whisper assumes 16 kHz — 22,05/44,1 kHz
TTS audio MUST be resampled first (`--resample` or manual ffmpeg), otherwise
timing stretches ~1,378x. faster-whisper's file-path API is BROKEN in this
env (PyAV) — the script uses a numpy decode path via ffmpeg.

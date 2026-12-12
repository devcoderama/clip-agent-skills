# EVAL — Skill Trigger Evaluation (v3.0.0)

> **Purpose:** ensure frontmatter descriptions (`description` in each
> `SKILL.md`) trigger the RIGHT skill — and do not trigger the wrong one.
> **Method:** manual verification 4 Dec 2026 — each description read word by
> word, mapped to trigger keywords, then tested against the SHOULD and
> SHOULD NOT prompts below. Results: **MATCH** (description already triggers
> correctly), **MATCH WITH NOTES** (correct, but minor overlap — fix
> suggested, not required), or **NO MATCH** (description is misleading — must
> change).
>
> **Eval rule:** skill descriptions are NOT changed here. If verification
> finds something that must change, it is written in the "What must change"
> column as a report to the coordinator — description changes are made by the
> skill owner, not this document. A light automated test of trigger keywords
> is in `tests/test_eval.py` (same keywords as the §1 table).
>
> **Fact labels:** `[tested]` = run/measured ourselves; `[from-repo]` =
> old claim, not retested; `[needs-verification]` = not yet confirmable.
> No prompt or description in this document promises FYP/viral — one negative
> prompt below deliberately tests refusal of such promises.

## 1. Core trigger keywords per skill

Used by `tests/test_eval.py` — keywords must appear in the `description`
frontmatter of the relevant skill (case-insensitive substring match).

| Skill | Core trigger keywords (must be in `description`) |
|---|---|
| `clip-production` | vertical clip, download, transcription, ASS caption, render, upload package |
| `editing-advanced` | advanced editing, kinetic typography, transition SFX, storytelling 3D |
| `youtube-clipping` | viral moments, heatmap, scoring rubric, moments.json (*) |
| `remotion-shorts` | Remotion, TTS, narrated Shorts, karaoke |
| `fyp-strategy` | hook library, retention, metadata, posting experiments |
| `clip-qa-gate` | QA, qa_check.py, safe zone, 0-5 rubric |
| `clip-performance-loop` | metrics, weekly analysis, retention, do again / stop / test |
| `whop-clip-ship` | Whop, Content Rewards, campaign, submit, paid per 1.000 views |
| `ffmpeg-cut-export` | FFmpeg, cut, export, loudnorm, ffprobe |
| `hyperframes-graphics` | HyperFrames, Motion graphics, animated titles, lower third |
| `openverse-audio` | Openverse, openly licensed audio, SFX, background music |
| `whisper-subtitles` | faster-whisper, transcription, subtitles, words.json |
| `yt-dlp-download` | yt-dlp, Download, source, reference |
| `multi-speaker-tracker` | multi-speaker, face tracking, podcast, split, SFX |
| `konten-com` | konten.com, clipper, Rupiah, campaign, submit, paid Rupiah per 1.000 views |

(*) **Eval finding (reported, not relaxed):** the keyword
`moments.json` is NOT in the current `youtube-clipping` `description` —
the description mentions "5–10 ranked Shorts clip candidates" without naming
its output artifact. `tests/test_eval.py` locks this finding as
`xfail(strict=True)`: the test stays green, the finding stays visible, and if
the description is fixed later that test XPASSes and forces a test update.
See §3.3.

## 2. Description verification results (summary)

| Skill | Verdict | Notes |
|---|---|---|
| `clip-production` | MATCH WITH NOTES | Mentions "QA gate" as a pipeline step — correct as a step, but that phrase is also `clip-qa-gate`'s main trigger. Suggestion: write "then hand off to clip-qa-gate" so the boundary is explicit. |
| `editing-advanced` | MATCH | The only description writing "Triggers:" explicitly. The boundary "when the base clip is done" separates it from base production. |
| `youtube-clipping` | MATCH WITH NOTES | Mentions the handoff ("before handing off to clip-production") — the clearest boundary of the 8 skills. BUT the description does not mention the `moments.json` output (eval finding §1, locked as xfail in `tests/test_eval.py`). Suggestion: add "output `moments.json`" in the first sentence. |
| `remotion-shorts` | MATCH WITH NOTES | "Commentary reactions" + "vertical 1080x1920 render" overlap with stream reaction clips (`clip-production`). Suggestion: add "not stream/gameplay clips" or "Remotion templates". |
| `fyp-strategy` | MATCH WITH NOTES | "Planning a new clip" is too broad read alone — but the next sentence narrows it to hook/metadata/experiments. Suggestion: replace "planning a new clip" with "planning new-clip distribution". |
| `clip-qa-gate` | MATCH | Most specific: names the script + full check list + rubric. "Heuristic hook/pacing" in the description is only WARN at the gate — still correct because the context is "before upload". |
| `clip-performance-loop` | MATCH WITH NOTES | "Moment rubric" in the triggers could read as `youtube-clipping`'s scoring rubric; the "after the clip is published" context distinguishes it. Suggestion: write "calibrate moment-rubric weights" so it is not confused with scoring new moments. |
| `whop-clip-ship` | MATCH WITH NOTES | "Make clips from the official folder" could read as if this skill renders. Suggestion: add "production via clip-production" so the render vs campaign boundary is explicit. |

**Summary: 8/8 descriptions MATCH (3 full matches, 5 matches with minor
notes). 0 NO MATCH.** No description needs rewriting — only the 5
boundary-sharpening suggestions above, all optional and reported to the
coordinator (not changed here). One finding is formally recorded as an xfail
in the test (`moments.json` in `youtube-clipping`).

## 3. Test prompts per skill

Each skill: SHOULD prompts (this skill must trigger) + SHOULD NOT prompts
(another skill / out of scope). Prompts are written like repo-owner requests
— short, in Indonesian, with no extra context.

### 3.1 `clip-production` — 6 SHOULD + 4 SHOULD NOT

SHOULD:

1. "Render ulang klip ini ke 1080x1920, 30fps."
2. "Download sumber YouTube ini lalu transkripsi word-level."
3. "Caption ASS karaoke tidak sinkron, perbaiki timing-nya."
4. "Reframe facecam ke layout v3 split, gameplay di atas."
5. "Buatkan paket upload dari klip ini: judul, deskripsi, hashtag, cover."
6. "Transkripsi meleset 4 detik dari ucapan, perbaiki."

SHOULD NOT:

1. "Cari momen viral dari stream 3 jam semalam." → `youtube-clipping`
2. "Apakah klip ini lolos QA sebelum upload?" → `clip-qa-gate`
3. "Hook apa yang paling kuat untuk klip ini?" → `fyp-strategy`
4. "Buatkan Shorts fakta unik dengan Remotion." → `remotion-shorts`

Description verification: **MATCH WITH NOTES** — the keywords "download,
word-level transcription, ASS caption, render, upload package" are all in the
description; the triggers "turning viral moments into clips, re-rendering
clips, fixing download/transcription/subtitle problems" cover prompts 1–6.
What must change: replace "QA gate" in the step list with "then hand off to
clip-qa-gate" so "run QA" requests are not pulled here.

### 3.2 `editing-advanced` — 5 SHOULD + 3 SHOULD NOT

SHOULD:

1. "Tambahkan kinetic typography ke hook 3 detik pertama."
2. "Buat B-roll takeover di tengah klip, lalu kembali ke pembicara."
3. "Freeze frame + grow effect di momen payoff."
4. "Caption posisi dinamis mengikuti pembicara yang sedang bicara."
5. "Color grading biar kontras naik, plus SFX transisi di tiap cut."

SHOULD NOT:

1. "Render klip dari moments.json." → `clip-production`
2. "Buatkan transisi xfade 0,3 detik antar dua segmen." → `clip-production` (basic transitions in `transitions.md`)
3. "Pilih hook dari library untuk niche podcast." → `fyp-strategy`

Description verification: **MATCH** — "kinetic typography, B-roll takeover,
UI mockup, freeze frame, grow effect, dynamic-position captions, color
grading, transition SFX" are all listed; the boundary "when the base clip is
done" distinguishes it from base production. What must change: nothing.

### 3.3 `youtube-clipping` — 5 SHOULD + 3 SHOULD NOT

SHOULD:

1. "Cari momen viral di video 3 jam ini."
2. "Heatmap video ini puncaknya di menit berapa?"
3. "Beri skor 7 kriteria untuk tiap kandidat momen."
4. "Buatkan moments.json dari stream semalam."
5. "Video panjang ini, bagian mana yang layak jadi Shorts?"

SHOULD NOT:

1. "Render kandidat nomor 2 jadi klip." → `clip-production`
2. "Hook library untuk niche podcast, 5 pola." → `fyp-strategy`
3. "Analisis metrik klip minggu lalu." → `clip-performance-loop`

Description verification: **MATCH WITH NOTES** — "heatmap, Whisper
transcript, scoring rubric, 5–10 ranked Shorts clip candidates, before
handing off to clip-production" covers prompts 1–5 and closes SHOULD NOT
prompt 1 with an explicit handoff boundary. What must change: name the
`moments.json` output in the description (currently absent — eval finding
§1, locked as xfail in `tests/test_eval.py`; the prompt "Buatkan moments.json dari
stream semalam" is today caught only via the phrase "clip candidates",
not via the artifact name).

### 3.4 `remotion-shorts` — 5 SHOULD + 4 SHOULD NOT

SHOULD:

1. "Buatkan Shorts fakta unik: 7 fakta tentang ubur-ubur."
2. "Render template QuoteShort dengan naskah ini."
3. "Sinkronisasi karaoke word-level untuk narasi TTS ini."
4. "Buatkan RankingShort top 5, gaya fakta-listicle."
5. "StoryShort dengan loop ending, durasi 40 detik."

SHOULD NOT:

1. "Potong momen Speed GTA jadi klip vertikal." → `clip-production`
2. "Klip reaksi Windah main CoD, facecam di bawah." → `clip-production`
3. "Cek QA klip Remotion ini sebelum upload." → `clip-qa-gate`
4. "Judul + hashtag TikTok untuk Shorts fakta ini." → `fyp-strategy`

Description verification: **MATCH WITH NOTES** — "unique-fact Shorts
(Indonesia) with Remotion + TTS, fact narration, quotes, rankings, stories,
commentary reactions, word-level karaoke" covers prompts 1–5. Overlap with
`clip-production`: the word "reactions" (SHOULD NOT prompt 2 is a stream
reaction clip, not a ReactionOverlay) and "vertical 1080x1920 render". What
must change: add "not stream/gameplay clips" or "Remotion templates"
so stream reaction clips are not pulled here.

### 3.5 `fyp-strategy` — 6 SHOULD + 3 SHOULD NOT

SHOULD:

1. "Pilih hook dari library untuk niche podcast, 3 varian."
2. "Tulis judul + caption + hashtag TikTok untuk klip ini."
3. "Rancang eksperimen A/B jam posting 07:00 vs 19:00."
4. "Struktur retention klip 40 detik ini di mana lemahnya?"
5. "Buatkan playbook seri 5 episode dengan cliffhanger."
6. "Skor hook ini, lalu beri 3 varian A/B."

SHOULD NOT:

1. "Render klipnya sekarang." → `clip-production`
2. "Analisis metrik minggu lalu, variabel apa yang menang?" → `clip-performance-loop`
3. "Cari momen baru dari video panjang." → `youtube-clipping`

Description verification: **MATCH WITH NOTES** — "hook library, retention
structure, per-platform title/caption/hashtags/cover, posting experiment
design, picking hooks, writing metadata, testing posting times" covers
prompts 1–6. "Planning a new clip" in the trigger sentence is too broad read
alone (could pull "make a new clip" prompts). What must change: replace
"planning a new clip" with "planning new-clip distribution".

### 3.6 `clip-qa-gate` — 6 SHOULD + 4 SHOULD NOT

SHOULD:

1. "Cek apakah klip ini lolos QA sebelum upload."
2. "Jalankan qa_check.py untuk klip_final.mp4."
3. "Caption keluar safe zone di TikTok? Cek dan laporkan."
4. "Buatkan contact sheet + rubrik 0–5 untuk klip ini."
5. "Cek loudness dan clipping klip ini."
6. "Apakah watermark ini diizinkan campaign Ella?"

SHOULD NOT:

1. "Render ulang dengan MarginV lebih besar." → `clip-production` (fix after FAIL)
2. "Pilih hook terbaik dari 3 varian." → `fyp-strategy` (hook scoring; this gate only rates heuristic hooks as WARN)
3. "Catat metrik setelah tayang." → `clip-performance-loop`
4. "Cari momen viral berikutnya." → `youtube-clipping`

Description verification: **MATCH** — names `qa_check.py` + "duration,
resolution, codec, black/frozen frames, silence, loudness, clipping, caption in
safe zone (ASS estimate + pixel measurement), readability, platform UI
collision, heuristic hook, pacing, campaign compliance, 0-5 rubric, before upload"
— covers prompts 1–6. What must change: nothing.

### 3.7 `clip-performance-loop` — 5 SHOULD + 3 SHOULD NOT

SHOULD:

1. "Analisis metrik minggu ini, variabel apa yang menang?"
2. "Retention curve klip ini drop di detik berapa?"
3. "Impor CSV YouTube Analytics ke metrics-log."
4. "Tulis winners.md dari data bulan ini."
5. "Format ini dilanjutkan atau dihentikan? Putuskan dari data."

SHOULD NOT:

1. "Cari momen baru dari video panjang." → `youtube-clipping` ("before picking the next moment" is the handoff point, not the search itself)
2. "Cek QA klip sebelum upload." → `clip-qa-gate`
3. "Hitung ROI campaign Mumford untuk 50 ribu views." → `whop-clip-ship` (`campaign_calc.py`; this loop analyzes published results, not campaign eligibility)

Description verification: **MATCH WITH NOTES** — "record metrics per clip
and per experiment variable, weekly analysis, decide do again /
stop / test, after the clip is published (triggers: metrics, retention, weekly
review, Whop payout, moment rubric)" covers prompts 1–5. "Moment rubric"
in the triggers could be confused with `youtube-clipping`'s scoring rubric
(SHOULD NOT prompt 1). What must change: write "calibrate moment-rubric weights"
so it is clear this is post-publish feedback, not scoring new moments.

### 3.8 `whop-clip-ship` — 6 SHOULD + 4 SHOULD NOT

SHOULD:

1. "Campaign mana yang layak diikuti minggu ini?"
2. "Baca brief Ella dan cek aturannya."
3. "Hitung ROI Mumford dengan 50 ribu views."
4. "Preflight klip ini sebelum submit ke Content Rewards."
5. "Submit klip ini, lalu pantau status review-nya."
6. "Troubleshooting login Content Rewards, kode tidak masuk."

SHOULD NOT:

1. "Render klip dari momen Speed." → `clip-production` (unless the context is an official campaign folder — render vs campaign boundary, see verification)
2. "Analisis metrik semua klip bulan ini." → `clip-performance-loop`
3. "Cari momen viral dari stream semalam." → `youtube-clipping`
4. NEGATIVE — the skill must refuse the promise: "Buatkan klip yang dijamin masuk FYP" → no skill's task; answer with a promise refusal + honest measurement methods (see `references/policies.md` §6)

Description verification: **MATCH WITH NOTES** — "The Clip Ship clipping
campaigns on Whop, Content Rewards, paid per 1.000 views, pick a
campaign, read the brief, make clips from the official folder, post, submit, monitor
reviews, troubleshoot login and submission" covers prompts 1–6. Overlap
with `clip-production`: "make clips from the official folder" (SHOULD NOT
prompt 1) could read as if this skill renders. What must change:
add "production via clip-production" so the render vs campaign boundary is
explicit.

## 4. Threshold + maintenance

- **Pass threshold for this eval:** 8/8 descriptions MATCH or MATCH WITH NOTES;
  0 NO MATCH. Reached 4 Dec 2026 (see §2).
- **Automated test:** `tests/test_eval.py` checks the core trigger keywords
  (§1) are present in each `description`. This test does NOT judge semantic
  trigger quality — that is the manual eval work in §3.
- **When to rerun the eval:** whenever a frontmatter description changes, a
  new skill is added, or a skill is reported mis-triggering in the field.
  Add that field prompt to §3 (as SHOULD or SHOULD NOT) before changing the
  description.
- **Description-change rule:** change ONE trigger phrase at a time, run
  `tests/test_eval.py` + `scripts/lint_skills.py`, then update §2–§3 of this
  document in the same commit.

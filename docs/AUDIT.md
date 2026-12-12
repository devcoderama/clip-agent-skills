# AUDIT — clip-agent-skills (Phase 1: Audit Only)

> **Status:** AUDIT — not a refactor. This document was written locally only (`docs/AUDIT.md`)
> and NOT yet pushed. Refactor/foundation/new skills run ONLY after the repo owner
> gives go-ahead on the decision list in §12.
>
> **Audit date:** 3 December 2026 (23:xx WIB / ~17:00 UTC)
> **Audited main commit:** `c1d53420` (GitHub main, verified via API)
> **Test tools:** ffmpeg 8.1.2, yt-dlp v2026.11.23, Python 3.12 + numpy/PIL (luma/frame measurement)
> **Scope:** 9 files, 2.590 lines, ±122 KB (README.md + 5 skills, see §2)
>
> **Fact labels (used consistently in this document):**
> - `[tested]` — auditor ran it firsthand and measured the result
> - `[from-repo]` — old repo claim, not retested in this audit
> - `[needs-verification]` — not yet confirmable; needs further source/test

---

## 1. Executive summary — 8 biggest findings

1. **White flash / dip-to-black in `transitions.md` §4 TOTALLY WRONG [tested].**
   The `fade in + fade out` recipe makes video WHITE (luma 255) in every frame before
   t=5 and after t=5,15; content visible only 4 frames (~0,13 sec). Dip-to-black
   same pattern (luma 0 everywhere except 8 frames). The `drawbox`
   + `enable='between(...)'` fix HAS BEEN TESTED and works (§3, F1/F1b).
2. **Speed ramp in `transitions.md` §3 has an audio bug NOT mentioned in the prompt
   [tested].** Video trimmed, audio NOT: slow-mo 0.5x segment yields video
   1,97 sec + audio 19,99 sec (file becomes ~20 sec). The `atrim` + `asetpts` fix
   HAS BEEN TESTED and works (§3, F5).
3. **Shake in `transitions.md` §5 shrinks resolution [tested]** (270x480 →
   250x460) and applies to the whole clip. `scale` back HAS BEEN TESTED. But
   `enable='between(...)'` on the `crop` filter **FAILS** in ffmpeg 8.1.2
   ("not supported") — time limiting must use segmentation, not `enable` (§3, F2/F2b/F2c).
4. **Zoompan `d=1` jitter NOT reproduced on synthetic input [tested].**
   Frame count/duration exact (60 frames / 2,0 sec), zoom rises smoothly and monotonically.
   Status becomes `[needs-verification]` on real footage; safe alternatives (Remotion /
   static scale+crop) are already in the skill — just promote them.
5. **xfade + acrossfade PASS [tested].** Total duration 19,700 sec video /
   19,715 sec audio (expected 19,7). The only transition recipe correct
   without fixes.
6. **Heatmap "needs checking" method CLOSED [tested].** The `heatmap` field EXISTS in
   `yt-dlp --dump-json` (100 segments, `start_time`/`end_time`/`value`); peak
   11759–11935 value=1.000 EXACTLY matches the skill claim.
7. **Mumford campaign deadline 31 May 2026 PASSED 6 months ago** but is still
   written as an active rule in `campaign-rules.md` (2 places). Repo budget
   ($12.000) vs observation at join ($12.431) differ by $431 `[needs-verification]`.
   This campaign is an ARCHIVE candidate, not an active rule (§8, §12c).
8. **Repo caption rule (bottom edge y1500–1560) is consistent with ORGANIC Shorts
   measurement, but VIOLATES the Google AD template safe zone** (safe only
   to y1248). TikTok/Reels cross-post needs a second preset or a decision
   to move to y≤1248 (§10, §12e). This is the second-biggest conflict after the ffmpeg bugs.

**What is NOT broken:** "guaranteed FYP/viral" claims DO NOT EXIST in the repo (empty grep —
good, keep it). Field knowledge (yt-dlp pitfalls, libass quirk,
Whisper 16 kHz timing, Whop/Content Rewards flow) is mostly correct and
must be kept (§11). All 9 shared files in the local copy are IDENTICAL to
main — but the local copy still stores 2 folders already deleted from main (§13).

---

## 2. Repo inventory (main, commit c1d53420)

| File | Lines | Bytes | Notes |
|---|---|---|---|
| README.md | 73 | 4.765 | Index + golden rules |
| skills/whop-clip-ship/SKILL.md | 410 | 20.803 | > 300-line target (§4.1 prompt) |
| skills/whop-clip-ship/campaign-rules.md | 264 | 12.523 | |
| skills/clip-production/SKILL.md | 217 | 9.228 | |
| skills/clip-production/layouts.md | 104 | 3.757 | |
| skills/clip-production/transitions.md | 192 | 11.524 | Contains 4 recipes tested in §3 |
| skills/editing-advanced/SKILL.md | 1.022 | 56.233 | Prompt says 916 — ALREADY 1.022 after technique (p); >3x target |
| skills/youtube-clipping/SKILL.md | 133 | 4.561 | |
| skills/remotion-shorts/SKILL.md | 175 | 6.589 | |
| **Total** | **2.590** | **±122 KB** | |

**Absent from repo:** YAML frontmatter (0 of 5 SKILL.md — every line 1 is
`# Judul`); `scripts/` folder (0 runnable scripts); `config.example.yaml`;
`CHANGELOG.md`; `docs/` (before this AUDIT.md); `references/`; `last_verified`/
`expires` files in any skill.

---

## 3. ffmpeg bug table — prompt claim → test result → status

All tests used synthetic input: `testsrc=duration=10:size=270x480:rate=30` +
`sine 440 Hz`, ffmpeg 8.1.2. Luma measured per frame via rawvideo decode +
numpy (frame mean luma). Testsrc source luma ≈ 127.

### 3.1 White flash & dip-to-black — BUG CONFIRMED

| Test | Command (from `transitions.md` §4) | Measured result | Status |
|---|---|---|---|
| T1 flash | `fade=t=in:st=5:d=0.075:color=white,fade=t=out:st=5.075:d=0.075:color=white` | Luma **255,00 (pure white) in ALL frames t<5 and t>5,15** (frames 0, 30, 60, 120, 149, 155–299). Content visible only frames 151–154 (t=5,03–5,13; luma 141–226, transition period). White video 9,87 sec of 10 sec. | **BUG [tested]** — prompt claim correct, even worse than prompt numbers (prompt: luma 235 at t=2/t=8; measured 255 — absolute number depends on source, bug shape is the same) |
| T1b dip | `fade=t=in:st=8:d=0.15:color=black,fade=t=out:st=8.15:d=0.15:color=black` | Luma **0,00 (pure black) in ALL frames except frames 241–248** (t=8,03–8,27; luma 28–113, transition period). Black video 9,7 sec of 10 sec. | **BUG [tested]** — same pattern as flash |
| F1 flash fix | `drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='between(t,5,5.15)'` | Normal luma ~127–128 outside the window; **255 only frames 150–152** (t=5,00–5,07). Exactly 0,15 sec white on the beat. | **FIX TESTED [tested]** — use this in the refactor |
| F1b dip fix | `drawbox=...:color=black:t=fill:enable='between(t,8,8.3)'` | Luma **0 only frames 240–249** (t=8,00–8,30); normal ~127 outside the window. | **FIX TESTED [tested]** |

**Cause (to write in the skill):** `fade=t=in` means "start from the fade color,
then appear into video" — BEFORE `st`, the frame IS the fade color. `fade=t=out`
means "from video toward the fade color" — AFTER `st+d`, the frame IS the fade
color. Two sequential fades = video lives only in the 0,07–0,15 sec gap between them.

### 3.2 Shake — BUG CONFIRMED, 1 fix works + 1 fix FAILS

| Test | Command | Measured result | Status |
|---|---|---|---|
| T2 shake | `crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25)` | Output **250x460** from 270x480 input; duration stays 10,0 sec (effect applies to the WHOLE clip, no time limit). | **BUG [tested]** — prompt claim correct |
| F2 shake fix | `...crop...,scale=270:480` | Output back to **270x480**, duration 10,0 sec. | **FIX TESTED [tested]** (resolution) |
| F2b shake + `enable` | `crop=...:enable='between(t,3,3.2)',scale=270:480` | **FAILS**: ffmpeg 8.1.2 — `Timeline ('enable' option) not supported with filter 'crop'`, exit 176. | **IMPOSSIBLE [tested]** — do not write `enable` on `crop` |
| F2c shake offset × `between()` | `crop=...:(10+10*sin(...))*between(t\,3\,3.2):...` | Runs (exit 0) but **BAD**: MAD vs source ~31 in ALL frames (also outside the window) — crop (0,0) + scale = static 8% zoom for the whole clip + jump at window edges. | **REJECTED [tested]** — not a clean fix |
| Recommendation | Segmentation (already in `transitions.md` §5: "cut the segment first, apply shake, then reassemble") + `crop`+`scale` inside the segment | — | **PLAN** — write this procedure in the refactor, not a one-liner |

### 3.3 Zoompan `d=1` — NOT REPRODUCED (jitter)

| Test | Command (from `transitions.md` §2) | Measured result | Status |
|---|---|---|---|
| T3 zoompan | `trim=start=2:end=4,setpts=PTS-STARTPTS,zoompan=z='min(1+0.1*on/60,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30` | **60 frames / 2,000 sec / 30 fps — exact.** Zoom rises SMOOTHLY and MONOTONICALLY (center-std of middle 400x400 region: 81,69 → 82,43 → 82,97 → 83,57 → 84,22 → 84,86 → 85,51). Frame-diff MAD stable per 10-frame block (1,98 / 1,99 / 1,99 / 1,94 / 1,94 / 1,92), no spikes. 9/59 diffs <0,5 = small inter-frame pixel changes (zoom 0,1%/frame), not coarse duplication. | **NOT CONFIRMED [tested]** on synthetic input — the "known jitter" claim is NOT proven here |
| T3 control | Same trim + scale, without zoompan | Frame-diff MAD mean 0,36 (testsrc nearly static) — comparison baseline. | — |

**Decision:** keep the recipe with a `[needs-verification]` label on real
footage (fast motion / 60fps / long source) + keep the EXISTING warning
("Test first on a short segment"). Promote safe alternatives (Remotion spring /
static scale+crop) to the main recommendation. Note: the recipe uses
`trim=start=10:end=12` — assumes a >12 sec clip; write that explicitly.

### 3.4 xfade + acrossfade — PASS

| Test | Command (from `transitions.md` §1) | Measured result | Status |
|---|---|---|---|
| T4 xfade | Two 10 sec segments; `xfade=transition=fade:duration=0.3:offset=9.7` + `acrossfade=d=0.3` | Total duration **video 19,700 sec / audio 19,715 sec** (expected 10+10−0,3 = 19,7). 15 ms difference = 1 audio frame — normal. | **TESTED ✓** — the only transition recipe correct without fixes |

Refactor notes: `offset` must be < first segment duration; both inputs
must share fps/resolution; `acrossfade d` must = `xfade` duration.

### 3.5 Speed ramp — NEW BUG (audio not trimmed)

| Test | Command (from `transitions.md` §3) | Measured result | Status |
|---|---|---|---|
| T5 slow-mo 0.5x | `trim=start=2:end=3,setpts=PTS-STARTPTS,setpts=2*PTS` + `atempo=0.5` | **Video 1,967 sec vs audio 19,989 sec.** Audio = WHOLE 10 sec source × 2. Total file ~20 sec, not 2 sec. | **BUG [tested]** — NOT mentioned in the prompt; worse than what was asked to check |
| T5b fast 2x | `trim=start=2:end=4,setpts=0.5*PTS` + `atempo=2.0` | **Video 1,066 sec vs audio 5,012 sec.** Audio = 10 sec ÷ 2. | **BUG [tested]** — same pattern |
| F5 fix 0.5x | Add `atrim=start=2:end=3,asetpts=PTS-STARTPTS` to the audio chain | **Video 1,967 sec + audio 1,972 sec.** Total 1,972 sec. | **FIX TESTED [tested]** |
| F5b fix 2x | Add `atrim=start=2:end=4,asetpts=PTS-STARTPTS` | **Video 1,066 sec + audio 1,000 sec.** Total 1,066 sec. | **FIX TESTED [tested]** |

**Cause:** `trim` in `-vf` cuts VIDEO only; audio via `-af` without
`atrim` stays full. When this segment is assembled into a clip, everything after it
shifts (total desync). **Real impact:** using this recipe as-is will
break A/V sync for the whole clip.
**Minor note:** video 1,9667 vs expected 2,0 (59 vs 60 frames) and 1,066 vs 1,0
(32 vs 30 frames) = trim-boundary rounding ±1–2 frames, not a bug.

### 3.6 yt-dlp heatmap — "NEEDS CHECKING" CLOSED

| Test | Command | Measured result | Status |
|---|---|---|---|
| H1 heatmap | `yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=91c96JtcIFg"` | **`heatmap` field EXISTS**: list of 100 segments (`start_time`/`end_time`/`value` 0–1). Highest peak **11759–11935 value=1.000** — EXACTLY matches the `youtube-clipping/SKILL.md` §2/§4.1 claim. Next peaks: 702–878 (0,595), 878–1053 (0,557), 17200–17375 (0,482). Video duration 17.550 sec matches the skill claim. | **TESTED ✓** — prompt §5.3 procedure ("check the `heatmap` field") is proven feasible; write the procedure (sort `value` desc, take 5–10 peaks) |

---

## 4. Per-file findings

### 4.1 README.md (73 lines)
- **KEEP:** clear index structure; good golden rules; pointer to the separate
  affiliate repo is correct.
- **DISCARD/CHANGE:** opening claim *"the numbers, rules, commands, and URLs in it
  are field-verified"* — **PROVEN WRONG** for 3 recipes
  (flash/dip/shake/speed-ramp audio, §3). Replace with an honest claim + test status
  per recipe.
- Line 21 repeats "choose a 40–47 second window" — change it along with §4.3
  (make it a default, not a rigid rule).
- Missing: end-to-end flow, new skill list (§6 prompt), configuration method,
  CHANGELOG.

### 4.2 skills/clip-production/SKILL.md (217 lines)
- **KEEP [from-repo]:** download pitfalls §2.2 (a)–(e) — (a) section
  +10 sec, (b) `--downloader native` + `-c copy`, (c) full-audio fallback
  format 249, (d) keyframe pre-roll ~5 sec, (e) two-step pre-trim without
  output seeking; SABR itag 616 + AV1 + `--concurrent-fragments` ban;
  Whisper `small` vs `base` (`base` timing off by ~4,5 sec); detached render
  `nohup`; ban on own-pattern `pkill -f`; frame verification before upload;
  Studio MUST switch account first; upload via `files` field; IG turn off
  "Share to Facebook".
- **CHANGE:**
  - `:10` Output "duration 40–47 seconds" → flexible default (see §7).
  - `:11` `<your-email>` → config (see §9).
  - `:33` `PYTHONPATH=~/.local/lib/python3.12/site-packages` → config
    (see §9).
  - `:100` Montserrat statistic "61% of 2 million videos; 34,8% of Submagic exports
    Oct–Nov 2026" — **no source cited** `[needs-verification]`.
  - `:191` Schedule "2x/day (07:00 + 19:00 WIB)" — duplicate (§5); move to
    fyp-strategy as an experiment, not fixed times without data.
  - §3.2 libass FontSize/MarginV ~6,67x quirk — **KEEP [from-repo]** +
    explicit PlayRes explanation in phase 2 (`PlayResX=1080`, `PlayResY=1920`
    so FontSize = real pixels). PlayRes test not done in this audit
    `[needs-verification]`.

### 4.3 skills/clip-production/layouts.md (104 lines)
- **KEEP [from-repo]:** v3 split (gameplay 1080x1240 + facecam
  1080x680, crop ~1,59); vertical crop + per-clip `x` after frame check;
  "facecam position DIFFERS per video — always check the frame first".
- **CHANGE:**
  - §3 **"Split bagi dua" NOT SETTLED** — "confirm with an example before the
    first clip (needs checking)". This is NOT a rule; do not define it as a
    rule in the refactor. Goes to decision list §12a.
  - Manual per-video `crop` values (4 facecam examples + 4 `x` values) → replace with
    automatic facecam detection + reframe tracking (per §5.1 prompt), keeping manual
    examples as fallback.
  - Missing: 16:9 layout + blurred background; full gameplay + small facecam;
    decision tree for which layout when.

### 4.4 skills/clip-production/transitions.md (192 lines)
- **CHANGE (bugs, §3):** §4 flash/dip (T1/T1b → use drawbox F1/F1b);
  §5 shake (T2 → crop+scale F2 + segmentation); §3 speed ramp (T5 → add
  `atrim`+`asetpts` F5); §2 zoompan (T3 → `[needs-verification]` label,
  promote alternatives).
- **KEEP:** catalog of 12 transitions + feel/duration/when-to-use matrix;
  principle "1 transition per ~5 seconds, 2–3 styles per video"; "transitions follow
  the beat"; SFX table per transition; Whop rules (live audio intact, mandatory text
  readable, no watermark); pre-render checklist.
- **NOTE:** the Remotion snippet in §"Resep Remotion" uses `frame`/`fps`
  without component context — illustrative only, not a renderable example
  `[from-repo]`. In the refactor, move to a renderable example file.
- **FALSE CONTRADICTION:** "Cut every 1–2 seconds" (editing-advanced principle 1)
  vs "1 transition per ~5 seconds" here — not a contradiction (cut ≠
  transition), but easily misread; explain the difference in the refactor.
- The "caption at least 350px above the frame bottom" figure (final paragraph) vs
  editing-advanced "360–420px" — roughly consistent, but two different numbers;
  unify to one source of truth (§5).

### 4.5 skills/editing-advanced/SKILL.md (1.022 lines / 56.233 bytes)
- **KEEP:** 16 techniques (a)–(p) + §7 3D storytelling + §8 problem→solution recipes;
  green-circle method + caption zone y1500–1560 (with
  §10 limits); karaoke color-change only (no blink/pop-in); transition SFX
  (o) + matched SFX (p) with repo-tested ffmpeg synthesis;
  §5 Remotion limits/honesty (rotoscope, 3D camera, etc.); §6 references to
  5 public videos (full URLs, verified to exist).
- **CHANGE:**
  - **Split** (target ≤300-line SKILL.md + `references/` per technique).
  - §9 title **"(bukti)" → "anecdote"**: scores 70→75→77→78 from ONE reviewer,
    4 videos, no control — NOT evidence. Label anecdote + add a quantitative
    0–5 review rubric (hook, visual density, caption readability,
    audio, payoff).
  - (l) caption zone: align with the latest platform safe zone (§10) +
    two presets (Shorts-only vs cross-post) — see §12e.
  - Every technique must have: when NOT to use it, cost/effort, visual risk,
    working ffmpeg AND Remotion versions.
  - Decision matrix (content type × retention goal → 2–3 techniques).
  - "pemilik" appears a dozen-plus times (owner screenshots, owner review) →
    replace with "reviewer" + config.

### 4.6 skills/youtube-clipping/SKILL.md (133 lines)
- **KEEP [from-repo]:** 6-step research flow; Whisper `base` to find
  moments + `small` for final timing; window must contain a complete arc
  (hook–body–closing); handoff to production (§7, `moments.json` format
  planned in phase 2).
- **CHANGE:**
  - §2 heatmap "method needs checking" → **CLOSED [tested]** (§3.6): procedure
    `yt-dlp --dump-json` + sort `value` desc.
  - "40–47 second window" (3 occurrences + intro) → flexible default (§7).
  - §4 specific examples (video IDs + views "verified 3 Dec 2026") →
    generic examples + dated example appendix. Views change daily.
  - §5 "All 10 Shorts uploaded 3 Dec passed copyright check" → move
    to dated appendix; add latest copyright section (transformative,
    attribution, reused/unoriginal content risk) `[needs-verification]` official
    sources.
  - Add moment-candidate score rubric (7 criteria, §5.3 prompt) + adaptive
    window (sentence/beat boundaries, pre-roll/trim).

### 4.7 skills/remotion-shorts/SKILL.md (175 lines)
- **KEEP:** scene rule "change scene = change to a truly
  different image"; karaoke ≤5 words/chunk; mandatory frame verification
  before upload; upload PRIVATE first + review; Piper `news_tts` non-commercial
  license warning; Whisper 16 kHz word-timing pitfall (stretches
  1,378x at 22,05 kHz) + resample + display text from the original script
  `[from-repo]`.
- **CHANGE:**
  - **PARTIALLY EXPIRED:** field narration workflow HAS MOVED to
    ElevenLabs (Senandika voice) for Gen Z v3 videos (3 Dec 2026) — this skill
    still writes Piper as the only narration and never mentions
    ElevenLabs. Add a TTS table (Piper vs ElevenLabs vs
    alternatives) + voice license warnings.
  - Tool versions without `last_verified`: Remotion 4.0.548, Node v24.22.1,
    npm 10.9.4, ffmpeg 8.1.2, Playwright `chromium_headless_shell-1255`.
  - Paths/environment: `~/tts/`, `~/.cache/ms-playwright/`, "DIBLOKIR proxy VM"
    (2x), "Bekerja di VM" → config/troubleshooting, not skill text.
  - "pemilik" (review/approve) → "reviewer".
  - Add: cloneable Remotion project template that actually
    renders; script formula (hook ≤3 sec, open loop, payoff, ending loop);
    `sources.md` per video (license of each image); licensed music bed +
    ducking; anti-repetitive-template-content checklist (unoriginal risk).

### 4.8 skills/whop-clip-ship/SKILL.md (410 lines)
- **KEEP [from-repo]:** 6-step flow; Whop vs Content
  Rewards account lists SEPARATE (pitfall #1, already correct); sign in directly at
  contentrewards.com/login (iframe IMPOSSIBLE); 5-minute code + different senders
  (no-reply@whop.com vs noreply@contentrewards.com); IG verification
  via bio code + delete after verification; hard rule "no false claims
  on the form" (§3.3); YouTube clip picker paste-URL fallback; troubleshooting
  §6.1–§6.8; README Golden Rules.
- **CHANGE:**
  - Split (>300 lines): flow + account references + troubleshooting.
  - §3.2 "Prioritas yang terbukti" — the word "terbukti" without data (1-person
    anecdote); relabel.
  - Add: campaign eligibility calculator; machine-readable compliance
    preflight; submission tracker (CSV/JSON); explicit OTP security
    (agent does not store/guess/resend codes; login by the account owner).
  - "pemilik akun" (TikTok QR login, checkpoint) → keep the meaning,
    tidy into config (login always by the account owner, not the agent).

### 4.9 skills/whop-clip-ship/campaign-rules.md (264 lines)
- **KEEP:** comparison table + view-threshold calculations (recheckable
  — 1.500/2.000/300.000/133.333/66.667 views all calculate correctly);
  Mumford DO/DON'T rules (live audio!) + Ella (1 clip =
  1 platform) + Slash (apply-only, 200rb+ views/month requirement); note on
  Ella 2.000 vs 1.500 views (both numbers in the brief, obey 2.000 —
  well-documented decision); warning "the brief after joining
  is the newest source".
- **CHANGE:**
  - **Mumford deadline 31 May 2026 PASSED** (table §1 + §3) — move to
    `archive/` or re-verify live; do not show as an active rule.
  - Mumford budget $12.000 vs $12.431 at join — $431 difference
    `[needs-verification]` against the live campaign page.
  - Ella: deadline + creators still "perlu dicek di campaign" (since 3 Dec).
  - Slash: everything "perlu dicek", never joined — stays candidate or archive
    (§12c).
  - Add `last_verified` + `expires` per campaign + new campaign-rule
    template.
  - Potential clash: Mumford "Overlays format MANDATORY" vs "posting on own
    page: remove the Clip Ship layer" — repo already writes "check the brief";
    assert brief priority in the refactor.

---

## 5. Duplication — single-source-of-truth map

| Repeated rule | Files | Plan |
|---|---|---|
| Copyright / transformative / Content ID | clip-production §7; youtube-clipping §5; whop SKILL §6.6 + §7; campaign-rules §2.2 + §3.3 | One source: `references/policies.md`; rest link |
| Posting schedule 07:00 + 19:00 WIB, 2x/day + Reels same time | clip-production §6.3; youtube-clipping §6 | Move to `fyp-strategy/` as a measured experiment |
| Channel split (English / Indonesian / Clip Ship) | clip-production intro; youtube-clipping §6 | Move to `config.example.yaml` |
| Subtitle standard (Montserrat ExtraBold, FontSize=13, MarginV 50/85) | clip-production §3; layouts.md intro; editing-advanced (l); transitions.md (reference) | One caption preset in `clip-production/` (explicit-PlayRes ASS) |
| General Whop rules (must/prohibited) | whop SKILL §7; campaign-rules §2 — near-verbatim | One source in `campaign-rules.md`; SKILL.md links |
| Overlays folder (13 formats + Drive link) | whop SKILL §5; campaign-rules §6 — near-verbatim | One source in `campaign-rules.md` |
| Submit method (clip picker → paste URL → record ID) | whop SKILL Step 5; campaign-rules §7 | One source in SKILL.md; campaign-rules links |
| Transition SFX | transitions.md §SFX; editing-advanced (n)/(o)/(p) | Overlap, not full duplicate — tidy the boundary: transitions = catalog + mixing; editing-advanced = when to use + emotion |
| Caption safe zone (350px vs 360–420px) | transitions.md (final paragraph); editing-advanced (l) + §4 | Unify to one number + source (§10) |

---

## 6. Expired content (as of 3 Dec 2026)

| Item | Location | Status |
|---|---|---|
| Mumford deadline 31 May 2026 | campaign-rules.md §1, §3 | **PASSED 6 months ago** — archive / re-verify (§12c) |
| Mumford budget $12.000 vs $12.431 at join | campaign-rules.md §1, §3 | $431 difference `[needs-verification]` |
| Video/ID/views examples "verified 3 Dec 2026" | youtube-clipping §4 | Views change daily — make a dated appendix |
| "All 10 Shorts on 3 Dec passed copyright check" | youtube-clipping §5 | Dated claim — appendix |
| yt-dlp v2026.11.23 | clip-production §1 | No `last_verified` |
| Remotion 4.0.548, Node v24.22.1, npm 10.9.4, ffmpeg 8.1.2, Playwright chromium_headless_shell-1255 | remotion-shorts | No `last_verified` |
| §9 review scores (70→75→77→78) | editing-advanced §9 | Not expired — but the "(bukti)" label is wrong; make it "anecdote" |
| Piper-only narration (ElevenLabs already used in the field) | remotion-shorts | Partially expired (§4.7) |
| "Review 24–48 hours", "views counted after approval" | whop SKILL §1, §6; campaign-rules §1 | `[from-repo]` — recheck in the next brief |

---

## 7. Contradictions & ambiguities

1. **"40–47 seconds" (5 occurrences: clip-production intro, youtube-clipping
   intro/§1/§3, README).** NOTE: that is the length of REAL clip windows
   (Speed/MrBeast/Windah), NOT a standard platform rule. Do not write it as a
   rigid rule. Plan: initial default for stream/challenge clips; obey
   campaign minimums (Whop min 8 sec) and platform maximums (Shorts 3 min).
2. **"Split bagi dua" not settled** (layouts.md §3). Not a rule — see §12a.
3. **Heatmap "perlu dicek" — CLOSED [tested]** (§3.6).
4. **FontSize=13 + libass default PlayRes 384x288** — `[from-repo]` quirk
   kept; explicit-PlayRes ASS test in phase 2 `[needs-verification]`.
5. **"1 transition per ~5 seconds" vs "cut every 1–2 seconds"** — not a contradiction
   (cut ≠ transition); explain in the refactor.
6. **Ella 2.000 vs 1.500 views** — both numbers are in the brief; repo already
   decided to obey 2.000. Keep the decision + record its source.
7. **Mumford Overlays MANDATORY vs "remove the Clip Ship layer"** — potential clash;
   brief wins (already written, assert it).
8. **"Prioritas yang terbukti" (whop §3.2)** — anecdote, not evidence; relabel.

---

## 8. Decisions: keep / discard / change

### KEEP (field knowledge — do not discard)
yt-dlp pitfalls §2.2 (a)–(e); SABR 616/AV1/`--concurrent-fragments`;
Whisper 16 kHz (stretches 1,378x) + `small` vs `base` ~4,5 sec; libass quirk
~6,67x; detached render + kill by PID; frame verification; Whop/Content
Rewards flow (separate account lists, direct login, 5-minute code, clip picker
URL fallback); Golden Rules; "change scene = change image"; green-circle
method + caption zone (organic Shorts); karaoke color-change only; SFX (o)/(p)
+ ffmpeg synthesis; heatmap peak 11759–11935 (now `[tested]`); Piper
`news_tts` license warning; §5 editing-advanced (Remotion limits).

### DISCARD
- README claim "sudah terverifikasi di lapangan" (proven wrong for 3 recipes).
- Flash/dip `fade in + fade out` recipe (replaced by drawbox).
- Speed ramp recipe without `atrim` (replaced by F5 version).
- Shake one-liner without `scale` and without segmentation.
- "(bukti)" label in editing-advanced §9.
- The word "terbukti" without data (whop §3.2).
- Stale local folders `shopee-affiliate/` + `social-engagement/` (§13) —
  already deleted from main; do not carry into the refactor.

### CHANGE (summary — details in §5 prompt)
- All SKILL.md: `name`/`description`/`version`/`last_verified` frontmatter;
  uniform structure (Purpose → When to use → Input → Steps → Output &
  pass criteria → Pitfalls → References); ≤300 lines; details to `references/`.
- `editing-advanced`: split 1.022 → SKILL.md + `references/<teknik>.md` +
  `recipes/`; add decision matrix + quantitative rubric.
- `clip-production`: sequential pipeline + `scripts/` (fetch, transcribe,
  make_ass, render, loudnorm); explicit-PlayRes ASS caption preset.
- `transitions.md`: fixed recipes + `status: teruji` column; transition→emotion
  matrix; SFX kit + ducking + `volumedetect`.
- `youtube-clipping`: tested heatmap procedure + moment score rubric + `moments.json`
  output + adaptive window.
- `remotion-shorts`: cloneable + renderable project template; TTS table;
  `sources.md` per video.
- `whop-clip-ship`: split 410 lines; campaign calculator; compliance
  preflight; submission tracker; `campaign-rules.md` + `archive/` +
  new campaign template.
- New: `fyp-strategy/` (hook library, retention, metadata as experiments,
  compliance) → `clip-qa-gate/` (qa_check.py + contact sheet + rubric) →
  `clip-performance-loop/` (metrics + weekly analysis).
- Foundation first (§9 prompt step 2): `references/platform-specs.md`,
  `references/policies.md`, `config.example.yaml`, `scripts/lint_skills.py`.

---

## 9. Personal / environment data in skills (must clean)

| Finding | Location | Plan |
|---|---|---|
| `<your-email>` | clip-production:11 | → `config.example.yaml` |
| `PYTHONPATH=~/.local/lib/python3.12/site-packages` | clip-production:33 | → config (environment variable) |
| `~/tts/`, `~/.cache/ms-playwright/`, `chromium_headless_shell-1255` | remotion-shorts | → config + generic prerequisites |
| "DIBLOKIR proxy VM" (2x), "Bekerja di VM" | remotion-shorts | → generic troubleshooting (no specific VM/proxy mention) |
| "pemilik" (24 occurrences in repo) | editing-advanced, remotion-shorts, whop-clip-ship, clip-production, README | → generic "reviewer" / "pemilik akun"; channel identity to config |
| Placeholder channel names ("channel klip Inggris kamu", etc.) | clip-production, youtube-clipping, remotion-shorts | → `config.example.yaml` |

**De-identification verification:** no real personal email/account name/channel name
in main (grep 0 for email patterns; only the generic placeholders above
exist). Public creator names as EXAMPLES (IShowSpeed, MrBeast, Windah
Basudara, marksoy, Gaku Lange, WarStoriesID, Nike) may stay as
examples, per repo rules.

---

## 10. Platform specs — web research results (3 Dec 2026)

> These numbers are for `references/platform-specs.md` (phase 2). All URLs +
> verification dates recorded here; do NOT write `platform-specs.md` yet
> before go-ahead.

### 10.1 Maximum duration (verified 3 Dec 2026)
| Platform | Maximum | Source |
|---|---|---|
| YouTube Shorts | **3 minutes** (uploads ≥15 Oct 2024; square/vertical) | https://support.google.com/youtube/answer/15424877 (official; read 3 Dec 2026) |
| TikTok — record in app | 10 minutes | TikTok Help Center, Camera tools (via https://www.hubstudio.ai/resources/insights/tiktok-video-specs, read 8 Oct 2026) |
| TikTok — upload file in app | 60 minutes (account-dependent) | same source |
| TikTok — Studio web | **30 min (Help Center) vs 60 min (Creator Academy)** — two official pages DIFFER | https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp (8 Nov 2026) |
| TikTok — Content Posting API | 3 min (all creators); 5/10 min (some accounts) | TikTok for Developers (via dev.to above) |
| TikTok — in-feed ads | 10 min, ≤500 MB, ≥516 kbps, min 540×960 | TikTok Ads Help (June 2026; via https://huggingface.co/blog/Jacob123222/tiktok-video-size, 13 Nov 2026) |
| Instagram Reels — in app | **20 minutes** (gradual rollout; some accounts still 3 min) | Instagram Help Center (via https://www.feedhive.com/blog/instagram-reels-length, 17 Nov 2026; https://buffer.com/resources/instagram-reels-length/, Nov 2026) |
| Instagram Reels — recommended to non-followers | **≤3 minutes** (since 21 Jan 2025; >3 min followers only) | same source |
| Instagram Reels — via API | 3 sec–15 min, ≤300 MB | Meta developer docs (via feedhive, 17 Nov 2026) |

**Implication:** the repo's "40–47 seconds" is NOT a platform limit — Shorts allows
up to 3 min, Reels up to 20 min. Duration follows content (prompt §4.3).

### 10.2 Safe zone (3 Dec 2026) — CONFLICT EXISTS, read carefully
**All official numbers are AD templates, not organic.** TikTok/IG/YouTube
do not publish organic safe zones in pixels.

| Platform | Ad template (1080×1920) | Measured organic | Source |
|---|---|---|---|
| TikTok | top 240, bottom 660, left/right 120, button column 180px (x780–960) from y840 | ~top 200, bottom 334, left 86, right 140 | TikTok 720×1280 template (Apr 2025) via https://primores.org/wiki/marketing/short-form-video-safe-zones/ (4 Nov 2026); organic via https://adchecklab.com/articles/tiktok-safe-zone-dimensions-2026 |
| YouTube Shorts | top 288 (15%), bottom 672 (35%), left 48, right 192 → safe x48–888, y288–1248 | top ~120–180, bottom ~300–350, right ~96–120 (SOURCES DIFFER) | Google Ads Help vertical 9:16 via https://www.revid.ai/youtube-shorts-safe-zone (13 Oct 2026) + https://primores.org (4 Nov 2026); organic via https://postplanify.com/tools/youtube-shorts-safe-zone-checker |
| Instagram Reels | top 14% (~269), bottom 35% (~672), sides 6% (~65) | `[needs-verification]` | Meta Reels ads guide via https://primores.org (4 Nov 2026) |
| Shared cross-post safe | **x120–888, y288–1248** (narrows to x120–780 below y840) | — | https://primores.org (4 Nov 2026) |

**CONFLICT with repo rule [tested vs from-repo]:** the repo caption zone
(bottom edge y1500–1560, PASS to 1600, Shorts title ~y1620) is **consistent
with organic Shorts measurement**, but **VIOLATES the ad-template
safe zone** (safe only to y1248). For cross-post, captions at y1500–1560
fall inside TikTok's organic caption area (~334px → safe to y1586, still
barely passes) but INSIDE TikTok's ad-template bottom area (660px → safe
to y1260, FAILS). Decision in §12e.

### 10.3 Loudness (3 Dec 2026)
- Common working target: **-14 LUFS integrated, true peak ≤ -1 dBTP**
  (YouTube/TikTok/Reels) — `[needs-verification]` as "official":
  YouTube does NOT publish an official target (only turns down louder
  video); TikTok/IG have no public spec at all ("common
  practice"). Sources: https://audiopod.ai/blog/creator-audio-loudness-best-practices-every-platform;
  https://www.nexivo.org.in/posts/ffmpeg-loudnorm-two-pass-14-lufs/
  (two-pass loudnorm, ffmpeg 6.1 — command tested at source, not retested
  in this audit); https://flf.studio/tools/audio-lufs-loudness-normalization-calculator/
  (2026–2027 table: YouTube/Shorts/Reels/TikTok −14 LUFS / −1,0 dBTP / LRA 5–9 LU).

### 10.4 New compliance notes from research
- Shorts **>1 minute + active Content ID claim**: BEFORE 24 Sep 2026 blocked
  globally; SINCE 24 Sep 2026 no longer auto-blocked (support.google.com
  answer 15424877). Clip Ship clips are generally <1 minute → unaffected,
  but record in `policies.md`.
- TikTok/Reels/Shorts do NOT publish organic bitrate/size-limit
  numbers — `[needs-verification]` (§11).

---

## 11. `[needs-verification]` list (open for phase 2)

| # | Item | Needed to close |
|---|---|---|
| 1 | Zoompan `d=1` on real footage (fast motion / 60fps / long source) | Render 1 real segment, measure frame-diff + watch |
| 2 | libass quirk: explicit ASS `PlayResX=1080`/`PlayResY=1920` → FontSize = real pixels? | Render test ASS, measure text height in frame |
| 3 | ORGANIC safe zone per platform (numbers differ between sources) | Phone screenshots in Shorts/TikTok/Reels apps, measure overlay |
| 4 | Bitrate + file-size limits per platform (organic) | Official source / upload test |
| 5 | Mumford: live deadline/budget/remaining budget — still active? | Open live campaign page |
| 6 | Ella: live deadline + creators | Open live campaign page |
| 7 | Slash: still apply-only + 200rb+ views/month requirement applies? | Open campaign page / apply |
| 8 | Latest reused/unoriginal content monetization rules (YouTube) | Official YouTube source |
| 9 | TikTok Studio web: 30 vs 60 minutes (two official pages differ) | Check both official pages |
| 10 | −14 LUFS as an OFFICIAL TikTok/IG target | Official source (likely none — record as practice) |
| 11 | Montserrat "61% of 2 million videos / 34,8% Submagic Oct–Nov 2026" | Original statistic source |
| 12 | Latest tool versions at refactor time (Remotion, Node, yt-dlp) | Check latest releases |
| 13 | Effective minimum Shorts duration for distribution (<15 sec?) | Data / test |
| 14 | Whop "Review 24–48 hours" + "views counted after approval" | Next campaign brief |
| 15 | Do xfade `fadewhite`/`fadeblack` have a similar problem? | Test xfade fadewhite/fadeblack (not fade in/out) |

---

## 12. Decisions needing the repo owner (RAMS) — do NOT continue the refactor before these are answered

### (a) The exact "split bagi dua" layout — NEVER SETTLED
Do NOT define it as a rule in the refactor before an example exists. Audit
draft/proposal (choose one):
1. **Option 1 (audit recommendation):** two 1080x960 top+bottom panels, each
   full-width, speaker fully visible; thin divider line; caption in the bottom
   panel (Shorts-organic caption zone) — simplest, best matching
   "horizontal top+bottom split, each person fully visible".
2. Option 2: top panel 1080x1240 + bottom 1080x680 (like v3, but without gameplay —
   two speakers).
3. Option 3: top/bottom panels + large hook text in the middle as divider.
**Needed from Rams:** reference video/clip example (or choose option 1 to test
on 1 podcast clip first, then settle it).

### (b) PR workflow vs direct push to main
- **PR option (audit recommendation + prompt §9.6 order):** branch
  `upgrade/skills-v2`, 1 commit per skill, PR with summary + test evidence +
  `[needs-verification]` list. Reason: large change (8 skills + 3 new);
  Rams can review before merge.
- Direct push option: as usual so far (fast, but no review point).
**Needed from Rams:** choose PR or direct push.

### (c) Which expired campaigns to archive
- **Mumford:** deadline 31 May 2026 PASSED + $431 budget difference — audit
  recommendation: move to `archive/` + re-verify live BEFORE reuse.
- **Ella:** deadline/creators unknown — check live first, then decide
  archive/active.
- **Slash:** never joined; 200rb+ views/month requirement unmet —
  stay an active candidate OR archive until a qualifying page exists?
**Needed from Rams:** decide per campaign (archive / check-live-first / stay active).

### (d) Clip duration — stay flexible per content?
Audit recommendation: **YES, flexible.** "40–47 seconds" becomes the initial default for
stream/challenge clips (NOT a rigid rule); obey campaign minimums (Whop min
8 sec) and platform maximums (Shorts 3 min); cut as short as possible without
breaking the story arc. **Needed from Rams:** agree / or set another range.

### (e) Caption safe zone — Shorts-only vs cross-post
- **Option A (audit recommendation):** two presets — "Shorts-only" (bottom edge
  y1500–1560, as now) + "cross-post" (bottom edge ≤1248, safe on
  TikTok/Reels/Shorts). Default = cross-post when a clip publishes on >1 platform.
- Option B: keep y1500–1560 for all (risk of UI covering on TikTok/Reels).
- Option C: move all to y≤1248 (safe everywhere, but captions higher
  than the "hand" zone already tested on Shorts).
**Needed from Rams:** choose A/B/C (or give TikTok/Reels screenshot examples
as reference like the green-circle method).

### (f) Remotion narration — Piper stays primary or add ElevenLabs?
Field fact: Gen Z v3 videos (3 Dec 2026) already use ElevenLabs (Senandika
voice). Audit recommendation: add a TTS table (Piper vs ElevenLabs vs
alternatives) + voice license warnings in `remotion-shorts/`.
**Needed from Rams:** agree to add ElevenLabs as an official option in the skill?

### (g) §9 review scores — keep as "anecdote" or delete?
Audit recommendation: keep with an honest "anecdote (1 reviewer,
4 videos)" label + add a quantitative 0–5 rubric as evidence replacement.
**Needed from Rams:** agree / delete scores from the skill.

### (h) Posting schedule 07:00 + 19:00 — operational default or experiment?
Audit recommendation: keep as a temporary default + move to
`fyp-strategy/` as an experiment variable (test other times with a minimum
sample). **Needed from Rams:** agree / set other times.

---

## 13. Local copy vs main differences (warning)

- 9 shared files **IDENTICAL** (empty diff) between `~/workspace/clip-agent-skills/`
  and main commit c1d53420.
- The local copy still stores **`skills/shopee-affiliate/` + `skills/social-engagement/`**
  (SKILL.md + linktree.md) **ALREADY DELETED from main** (commit 5c229dcc,
  3 Dec 2026 — repo split to affiliate-social-skills). Do NOT edit from the local
  copy without syncing — delete the stale local folders or `git pull`.
- This `docs/AUDIT.md` exists locally only until decided (not pushed).

---

## 14. Limits of this audit (honesty)

- ffmpeg tests used **synthetic input** (testsrc/sine), not real footage —
  absolute luma numbers (127/255) depend on the source; what was tested is the SHAPE
  of the bug, not real-footage luma numbers.
- Zoompan test on only 1 synthetic 2 sec segment — jitter on real footage
  cannot yet be confirmed (§11.1).
- Web research used 3 Dec 2026 search results — platform numbers can change;
  all URLs + dates recorded in §10 for rechecking.
- This audit changed NO skill file, created NO branch/PR,
  did NOT push — per §9 prompt step 1 (audit → write AUDIT.md → STOP).

---

## 15. Correction 4 Dec 2026 — live campaign check (addendum)

**Audit recommendation §12(c) RETRACTED as wrong.** The audit recommended
archiving Mumford (brief deadline 31 May 2026 passed 6 months ago; budget difference
repo $12.000 vs $12.431 at join). A live check of the public Content Rewards page
(4 Dec 2026, 00:10 WIB, no login) proved all three STILL ACTIVE:

- **Mumford**: ACTIVE ("Menerima klip", launched 1 week ago). $2/1K,
  min $3, max $600/clip. Budget used $2.782/$12.431, REMAINING $9.649.
  58 creators (up from 56 at join). **Deadline NOT listed on the campaign
  page** — the old brief says 31 May 2026 (or until the budget runs out),
  BUT the campaign is live and accepting clips + budget keeps being spent ($2.693 →
  $2.782 in a day). So the 31 May 2026 date in that brief CANNOT BE
  USED as grounds for archiving. Status in `campaign-rules.md`: ACTIVE,
  `last_verified: 2026-12-04`, deadline `[needs-verification]` (treat
  as "until the budget runs out" until other evidence). The Google Doc brief
  was reread and its content is UNCHANGED (live audio, min 8 sec, analytics
  after 1.500 views, max 30% of budget per clipper, 4 mandatory hashtags).
  The $12.000 vs $12.431 budget difference is closed — the live $12.431 figure is correct.
- **Ella**: ACTIVE (launched 2 months ago). $3/1K, min $4,50, max $400/clip.
  Used $1.666/$4.144, REMAINING $2.478. 30 creators (up from 29). Deadline:
  no date on the campaign page or brief. ACTIVE,
  `last_verified: 2026-12-04`.
- **Slash**: ACTIVE (launched 3 days ago). $3/1K, min $6, max $200/clip.
  Used $1.060/$1.825, REMAINING $765. 5 creators (same as 3 Dec). The
  200rb+ views/month requirement CANNOT be verified from the public page (brief
  locked until accepted; screening questions appear only in the application
  dialog when logged in). Stays a CANDIDATE, `[needs-verification]`, claim
  NOTHING. Deadline not shown.

**No campaign was archived in this round** — `archive/` in
`skills/whop-clip-ship/` was created empty with a ready-to-use structure. Own-account
join/submission status + the Slash application form CANNOT be checked without
login (not part of this check).

**Post-audit findings (4 Dec 2026, coordinator end-to-end test)** — not part of the
audit, documented in `docs/TESTING.md` §1.2: loudnorm.sh TP verification
not enforced; AAC codec raises TP ~0,3 dB; qa_check.py `check_ass`
ignores Alignment; contact sheet `tile` without labels → 4/5 tiles black;
final frame fails to extract (format vs video stream duration). All fixed
+ retested to PASS 14/14.

---

## Phase 2 Addendum (v3.0.0 — 4 Dec 2026)

> **Status:** repo-level addendum (§5.9) — ONLY ADDS, does not change
> the phase 1 audit content above. Compiled from phase 2 result repo files +
> `docs/UPGRADE-PLAN.md` (§0 baseline, §1 gaps, §7 decisions) +
> `docs/RESEARCH-2026-12.md` (§1.7, §6) + `docs/TESTING.md`.
> Fact labels same as the phase 1 audit: `[tested]` = run/measured;
> `[from-repo]` = old claim, not retested; `[needs-verification]` =
> not yet confirmable. No FYP/viral guarantee claims in this addendum.
>
> **Process note:** Phase 2 was done by parallel per-skill agents + Wave C
> (clipkit) on branch `upgrade/skills-v3`. While this addendum was being written,
> the Wave C agent landed `clipkit.py` + `references/clipkit.md` and
> raised `clip-production` 2.1.0 → 2.2.0 — versions below already
> reflect repo state when the addendum was written, not when the §5.9 task
> opened.

### A1. Per-skill changes (old → new version)

Baseline v2.0.0 from UPGRADE-PLAN §0.1 (all `last_verified: 2026-12-04`).

| Skill | v2 → v3 | What changed (summary) |
|---|---|---|
| `clip-production` | 2.0.0 → **2.2.0** | SKILL.md 300 → 137 lines (details moved to `references/`); `clipkit.py` orchestrator + `references/clipkit.md` (G1 — fetch → window → transcribe → deadair → hook → punch → reframe → caption → render → loop → loudnorm → qa → package; batch from `moments.json`; resume; per-step log); new scripts `hook_reorder.py`, `remove_deadair.py`, `auto_punch.py`, `reframe.py`, `loop_ending.py`, `upload_package.py`; caption keyword emphasis + niche variants + automatic preset choice from target platform (G5, D6); `references/encoding.md` (export target H.264 High 8 Mbps @30fps / 12 Mbps @60fps, AAC-LC 48 kHz 384 kbps, faststart) |
| `editing-advanced` | 2.0.0 → **2.1.0** | `styles/*.yaml` 5 presets (`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`, `storytelling` — matrix mapping, `[needs-verification]` on real clips); tidy SFX kit (`sfx/assets.yaml` + `synth_sfx.sh`, Pixabay + Mixkit + Freesound-CC0 sources, each file with license metadata); `scripts/pacing_report.py`; recipes 3 → 7 (`recipes/`); 12 propped Remotion components in the template (`KineticType`, `DynamicCaption`, `FactCard`, etc.) |
| `youtube-clipping` | 2.0.0 → **2.1.0** | Multi-signal `scripts/find_moments.py` (G7): heatmap + audio energy + laughter/shouting + word density/intonation + scene change (scenedetect) + timestamped comments; weights in `config.yaml` + `references/calibration.md` (calibration procedure from performance-loop — weights NOT invented, calibration awaits data); `references/moments-schema.md`; moment rubric adds an originality dimension (clip without creative edit = FYF-ineligible / YPP-reused risk, RESEARCH §1.3) |
| `remotion-shorts` | 2.0.0 → **3.0.0** | Compositions 1 → 5 (`FactsShort` + `QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay`); `scripts/duck_music.py` (fixes proven-slow `sidechaincompress` ducking); `references/tts-id.md` (ElevenLabs primary; Piper `news_tts` PROHIBITED for monetized content — non-commercial, RESEARCH §5.1) + `references/music-bed.md` + `references/formats.md`; `sync_words.py` `small` model tested on real TTS audio (Piper 97 words + ElevenLabs 98 words, 0 warnings — G11 **closed**, TESTING.md) |
| `fyp-strategy` | 1.0.0 → **2.0.0** | Hook library 11 → **33 patterns** + 4 niches (reviewer: owner, D12); `scripts/score_hook.py` (checklist + 3 A/B variants, score ≥60); `references/series-playbook.md` (30–45 sec episodes, 2–3 sec recap, specific cliffhanger, Ep1→2 conversion as vital sign); `references/trend-research.md` + `metadata-playbook.md` + `experiment-playbook.md`; official ranking signals entered as FACT (RESEARCH §2.1–§2.2); universal percent thresholds DELETED/prohibited (no official numbers — RESEARCH §2.4) |
| `clip-qa-gate` | 0.1.0 → **0.2.0** | Caption check MEASURES PIXELS (render frame → detect text area, no longer ASS estimate only — G9); TikTok/Reels/Shorts UI mock overlay on contact sheet; heuristic hook + pacing checks (WARN only, never FAIL); readability check; "reused" WARN check (others' watermark / no creative edit); OFFICIAL counting definition (see A2) |
| `clip-performance-loop` | 0.1.0 → **0.2.0** | `scripts/import_metrics.py` (import YouTube Analytics / TikTok Studio / IG CSV → normalize to `metrics-log.csv`; starts from manual CSV export, D5); `scripts/retention_curve.py` (retention curve → mark drop-offs → per-second edit suggestions); `analyze_metrics.py` extended (median + IQR, 1,5x IQR-fence outlier detection, variant tests, Markdown weekly report); `winners.md` written AUTOMATICALLY once real data exists (initial status 4 Dec 2026: 0 real clips, no winners yet); comparison target = own channel median |
| `whop-clip-ship` | 2.0.0 → **2.1.0** | Fixed preflight watermark bug (see A2); `campaign_calc.py` ROI = 3-scenario range (pessimistic/realistic/optimistic) vs work hours; multi-account tracker `references/submission-tracker.csv` (columns `account`, `submitted_at`, `review_status`, `payout_actual_usd`, `rejection_reason`) + real rows (Mumford "Here" + 3 Ella, 3 Dec 2026); preflight adds connected-account + duplication checks (reads tracker) + real file probe (ffprobe duration/audio) |

Repo-level (G13): `tests/` pytest (18 test files; 257 test functions) + CI
`.github/workflows/ci.yml` (lint + pytest + link check, runs on PR) +
skill trigger eval (`docs/EVAL.md` + `tests/test_eval.py` — 8/8 descriptions
MATCH, 1 xfail finding: `youtube-clipping` does not mention `moments.json`)
+ cross-skill consistency tests (`tests/test_cross_skill_consistency.py`)
+ extended lint (checks 6–8: new recipe labels, `last_verified` >120 days,
guarantee-claim ban — `scripts/lint_skills.py`).

### A2. Bugs found / fixed in Phase 2

| # | Bug / finding | Status |
|---|---|---|
| 1 | **Over-strict preflight watermark** (UPGRADE-PLAN §1.1.1): `preflight.py` FAILs for any watermark except `"none"` — including `"clip-ship"`, even though Ella allows The Clip Ship watermark (`campaign-rules.md` §4.2, §6). | **FIXED [tested]** — per-campaign `ALLOWED_WATERMARKS` (Ella: none+clip-ship; Mumford/Slash: none) + regression test (`tests/test_preflight.py`); `qa_check.py` `CAMPAIGN_WATERMARK_OK` already has the same value. NOTE: the comment at `qa_check.py:169-172` still writes "preflight.py MASIH menolak 'clip-ship'" — that comment is STALE (bug already fixed) and needs tidying by the `clip-qa-gate` owner; its map content is already consistent (tested by `tests/test_cross_skill_consistency.py`). |
| 2 | **Inconsistent caption preset defaults** (UPGRADE-PLAN §1.1.2): `make_ass.py --preset` defaults to `shorts-only` (bottom edge ~y1546) vs `qa_check.py --caption-preset` defaults to `cross-post` (y1248 limit) → render-default clips falsely FAIL QA-default (and conversely falsely pass on TikTok/Reels). | **FIXED [tested]** — D6 preset contract: both defaults now `cross-post`; `PLATFORM_PRESETS` identical in both files + `resolve_preset` behaves the same; locked by `tests/test_cross_skill_consistency.py`. |
| 3 | **QA check count "14 checks" vs 16 names** (UPGRADE-PLAN §1.1.3): the prompt says 14 checks; the 16 count came from double-counting sub-checks (`check_container` = 5 sub-checks, `check_true_peak_and_clipping` = 2). | **SETTLED [from-repo]** — official v0.2.0 definition (SKILL.md §3): one check = one `check` name in JSON output — full v2 run = **14 names**, v3 = **20 names** (14 old + 6 new: caption pixels, readability, UI overlay, heuristic hook, pacing, compliance). Not a bug — different counting, now settled. |
| 4 | **AAC concat priming** (Phase 2 finding, `hook-pacing-reframe.md:43`): assembling segments with per-segment encode accumulates AAC priming — 3 segments give 0,046 sec A/V difference. | **FIXED [tested]** — `hook_reorder.py` (+ `auto_punch.py`) assembles the timeline first, then encodes ONCE (one pass = no priming accumulation); tested by `tests/test_hook_reorder.py`. |
| 5 | **xfade 1-frame margin** (Phase 2 finding, `transitions.md` §1): `offset` + `duration` exceeds the first segment's *frame-rounded* duration → `xfade` DROPS the first segment. Tested on real clip B1 60fps (chain of 2 xfades without margin: video 7,03 sec vs audio 10,09 sec). | **FIXED [tested]** — rule `offset` ≤ actual_duration − `duration` − 1/fps; `remove_deadair.py` applies it automatically (offset = total − duration − 1/fps, acrossfade d = duration + 1/fps). |
| 6 | **ffmpeg 8.1.2 color flags ignored** (Phase 2 finding, `render_clip.sh` + `encoding.md`): CLI flags `-color_primaries` / `-color_trc` are IGNORED by ffmpeg 8.1.2 (stream stays `unknown`) — bt709 colorspace not recorded. | **FIXED [tested]** — for libx264 use `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709` (tested: all three bt709); `-colorspace` still used (works) + CLI flags kept for HW encoders. |
| 7 | **YuNet confidence at the wrong index** (RESEARCH §4.4, new pitfall): in cv2 5.1.0, YuNet result rows are `[x, y, w, h, landmark×10, confidence]` — confidence is the LAST element (index 14), not `f[4]` (that is a landmark coordinate, 271,6 in the Lena test). | **DOCUMENTED [tested]** — `reframe.py` MUST read the last element as the score (Lena test: 1 face, score 0,909, 0,09 sec). |
| 8 | **faster-whisper file-path API BROKEN** (RESEARCH §4.1, reconfirmed): `transcribe('/tmp/x.wav')` fails (`TypeError: av.open() ... 'metadata_errors'` — PyAV incompatible with faster-whisper 1.2.1). | **WORKAROUND [tested]** — decode via ffmpeg to 16 kHz mono PCM numpy, then `transcribe(ndarray)`; Phase 2 scripts MUST use the numpy path, not a file path (already documented in TESTING.md §3.1). |
| 9 | **v3 prompt claims corrected in Phase 0** (UPGRADE-PLAN §1.2): (a) "Hook library has many English/placeholder examples" — NOT PROVEN (of 11 patterns: 9 fully natural Indonesian, 0 fully English); the real weakness = count + missing niches. (b) Skill count 8, not 9. | **DOCUMENTED** — nothing to fix in code; recorded so it does not recur. |

### A3. AUDIT §11 status (15 `[needs-verification]` items) — after Phase 1

RESEARCH §6 summary (Phase 1 research, 4 Dec 2026): **6 fully closed,
6 partially closed, 3 still open.** Phase 2 does NOT change this research
status — only Phase 3 real-clip tests can close the
rest (see A4).

| # | Item | Final Phase 1 status |
|---|---|---|
| 1 | Zoompan `d=1` on real footage | Still open — closes only via Phase 3 real-clip test |
| 2 | libass explicit-PlayRes ASS quirk | **CLOSED** (TESTING.md §3.1: FontSize=88 → cap 43 px; MarginV=672 → glyph bottom edge y1223 ≤1248) |
| 3 | ORGANIC safe zone per platform | **PARTIALLY CLOSED** — organic Shorts has Nov 2026 measurement (Fernya, iOS v21.44.4: top ~221, bottom ~317, right ~135 — "preliminary estimate"); organic TikTok/Reels still open |
| 4 | Bitrate + file-size limits (organic) | **PARTIALLY CLOSED** — YouTube recommended bitrate + TikTok Studio web & YouTube file limits verified; organic TikTok/IG still open |
| 5 | Mumford: live deadline/budget/remaining | **CLOSED** (live check 4 Dec 2026 00:10: ACTIVE, remaining $9.649, 58 creators; "31 May 2026" CANNOT be used as a deadline — §15) |
| 6 | Ella: live deadline + creators | **CLOSED** (live check 4 Dec: ACTIVE, remaining $2.478, 30 creators; no deadline) |
| 7 | Slash: apply-only + 200rb+ views/month requirement | **PARTIALLY CLOSED** (live check 4 Dec: ACTIVE, remaining $765, 5 creators; 200rb+ requirement still unverifiable from the public page — brief locked) |
| 8 | Latest reused/unoriginal monetization rules | **CLOSED** (official YouTube page read directly, RESEARCH §1.3: "inauthentic content" 15 Jul 2025; TikTok CG 24 Sep 2026; IG 30 Apr 2026) |
| 9 | TikTok Studio web 30 vs 60 min | **PARTIALLY CLOSED** (conflict verified still present; practical rule: plan web uploads ≤30 min and <10 GB) |
| 10 | −14 LUFS as an OFFICIAL TikTok/IG target | **PARTIALLY CLOSED** (YouTube −14 LUFS verified as preferred level; TikTok/IG still common practice — do not write "official" in skills) |
| 11 | Montserrat "61% / 34,8%" | **CLOSED** (RESEARCH §3.4 — both numbers sourced from Submagic; do not merge into one claim) |
| 12 | Latest tool versions at refactor | **PARTIALLY CLOSED** (opencv 5.1.0, pytest 9.2.0, scenedetect 0.7.3, mediapipe 1.2.3, whisperx 3.8.6, faster-whisper 1.2.1, piper-tts 1.8.0 verified; Remotion/Node/yt-dlp not rechecked in research) |
| 13 | Effective minimum Shorts duration (<15 sec?) | **PARTIALLY CLOSED** (YouTube sets NO official minimum; "effective for distribution" stays a data question → test via performance-loop) |
| 14 | Whop "Review 24–48 hours" + "views counted after approval" | Still open — needs the next campaign brief |
| 15 | `fadewhite`/`fadeblack` xfade | Still open — needs Phase 2/3 ffmpeg test |

Audit §12 decisions ALREADY answered in v3: (d) flexible duration —
"40–47 seconds" becomes the initial default, not a rigid rule; (e) two-preset
safe zone settled (D6) + automatic choice from target platform; (f) ElevenLabs
added as an official option (used in the Gen Z v3 field); (g) §9 review scores
kept as "anecdote" + quantitative 0–5 rubric; (h) 07:00+19:00 schedule
stays default + experiment variable. Still awaiting the
repo owner: (a) split-bagi-dua layout (see A4); (b) PR vs direct-push
workflow (Phase 2 work on branch `upgrade/skills-v3`, PR at the end);
(c) campaign archiving — NONE archived (all three ACTIVE, §15).

### A4. Still `[needs-verification]` (open after Phase 2)

1. **ID hook library awaiting Rams's review (D12).** 33 patterns written in
   Indonesian and labeled `[menunggu-review-penutur-asli]` —
   without native-speaker review, the "natural" claim cannot be written
   `[tested]`. The repo owner (or 1 appointed reviewer) decides.
2. **Split-bagi-dua still `[draft]`.** Option 1 (two 1080×960 top+bottom
   panels, D8) can be settled only after testing on 1 real Phase 3 podcast
   clip until the reviewer agrees.
3. **Moment rubric weight calibration = n=0.** Calibration procedure written
   (`references/calibration.md`); weights NOT invented. Calibration only
   from performance-loop once the sample qualifies — no real data yet
   (0 published clips counted in `winners.md`).
4. **First real performance-loop export.** CSV import + retention curve
   + automatic `winners.md` tested on synthetic/example data; no real
   Analytics/TikTok/IG export imported end-to-end yet.
5. **Slash numbers.** Campaign ACTIVE (remaining $765, 5 creators, live check 4 Dec)
   but the 200rb+ views/month requirement stays unverifiable from the
   public page (brief locked until accepted); stays a CANDIDATE —
   claim nothing about that requirement.
6. **Remaining open AUDIT §11 items:** #1 zoompan on real footage;
   #14 Whop "review 24–48 hours"; #15 `fadewhite`/`fadeblack` xfade;
   organic TikTok/Reels safe zone (needs own phone screenshots); organic
   TikTok/IG bitrate + file-size limits.
7. ~~**`sync_words.py` `small` model on real TTS audio.**~~ **CLOSED in Wave B (remotion-shorts v3.0.0):** `sync_words.py` `small` model tested on real TTS audio — Piper 97 words + ElevenLabs Senandika 98 words, 0 warnings, monotonic timing, 67/67 words match the old production `words.json` within 0,3 sec (100%). Item G11 closed.
8. **DEFERRED tooling decisions (RESEARCH §4.8):** MediaPipe 1.2.3
   (backup — YuNet is enough; needs apt `libegl1`+`libgles2`, not
   persistent on a new VM, + Tasks API, `solutions` API gone);
   WhisperX 3.8.6 (install failed 2x: /tmp tmpfs full at 225/888 MB
   torch, retry >13 min 0 packages installed — do not use on this VM);
   pyannote diarization (GATED model — needs HF token + owner
   terms approval; token NEVER enters the repo).
9. **Coordinator note (§5.9 finding, outside skills):**
   `references/clipkit.md` references `tests/test_clipkit.py` as clipkit test
   evidence — that test file DOES NOT EXIST in the repo copy when this addendum
   was written. Verify its existence before merge (or fix the reference).
   The stale comment at `qa_check.py:169-172` (see A2 #1) also needs
   tidying by the `clip-qa-gate` owner.

### A5. Phase 2 honesty (limits of this addendum)

- Almost all v3 `[tested]` = synthetic OR 1–2 real clips (B1 Speed,
  A3 Robyn Grant) — not distribution evidence. The only real evidence
  before Phase 3: heatmap + 1 download + 1 photo + clipkit test clip.
  Do not promote `[needs-verification]` to `[tested]` without Phase 3
  real-clip tests (3 clips, PRIVATE upload to ClipRush Clips — D10 revision).
- Campaign numbers in skills (Mumford $9.649 / Ella $2.478 / Slash $765,
  4 Dec 2026 00:10) are a baseline — budgets move daily (Mumford
  rose $2.693→$2.782 in a day during the audit). Refresh live numbers before
  merge (R7); `last_verified` + refresh procedure already written.
- This addendum changes no skill file and does not write
  `CHANGELOG.md` (coordinator writes v3.0.0).

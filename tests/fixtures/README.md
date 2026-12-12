# Fixtures — tests/fixtures/

Real test set for clip-agent-skills v3 (UPGRADE-PLAN.md §3). Full plan +
candidates are in `docs/UPGRADE-PLAN.md` §3; the files in this folder are
its implementation: videos downloaded + verified on 2026-12-04.

## Folder contents

| File | Description |
|---|---|
| `manifest.yaml` | ONE source of truth: id, category, title, source_url, download_url, license (+ pinned version), license_proof_url, attribution, sha256, size_bytes, duration_sec, resolution, fps, expected, local_only (+ local_path if local). All sha256/size/duration values are MEASURED from the actually downloaded files. |
| `fetch-fixtures.sh` | Download (idempotent, resume) + verify sha256 + ffprobe each file. |
| `verify-fixtures.sh` | Check sha256 + ffprobe without re-downloading. |
| `ATTRIBUTION.md` | CC BY attribution text per fixture. |
| `downloads/` | Download results (gitignored) + A1 subtitles. |
| `.gitignore` | Ensures `downloads/` + any video here is not committed. |

## Fixtures (verified 2026-12-04)

| ID | Category | Title | Duration | Resolution | License |
|---|---|---|---|---|---|
| A1 ⭐ | podcast | Interview: Ton Roosendaal introducing Project Gooseberry (Blender Foundation) | 11:41 (701,24 sec) | 1280×720 @25 | CC BY 3.0 |
| A3 | podcast | Dr Robyn Grant — Five things you never knew about whiskers (The Royal Society) | 5:43 (342,95 sec) | 1920×1080 @25 | CC BY 3.0 |
| C1 | music | Daryl Braithwaite "Love Songs" live at MEMO Music Hall | 3:17 (197,06 sec) | 1280×720 @25 | CC BY 3.0 |
| C2 ⭐ | music | Burn — The Grand Concerto for 24 Bassoons | 5:33 (333,47 sec) | 1920×1080 @29,97 | CC BY 3.0 |
| B1 ⭐ | stream | IShowSpeed GTA 6 + facecam (local only) | 52 sec | 1920×1080 @60 | — (local, not CC) |
| B2 ⭐ | stream | Windah CoD + facecam (local only) | 48 sec | 1920×1080 @60 | — (local, not CC) |

- **A1** is the main fixture (a): 2-person interview, talking-head, long Q&A,
  with pauses/filler; English subtitles (TimedText Commons, 110 cues,
  `downloads/a1-ton-roosendaal-gooseberry.en.srt`) = transcript ground truth.
- **A3** = smoke test (a) — "5 things" format, structured moments, lightest.
- **C2** is the main fixture (c): 24-player ensemble, live polyphonic audio
  — tests NON-vocal moment detection, the weakness of speech-based pipelines.
- **C1** = smoke test (c) — real live audio, vocalist + band, lightest.
- **B1/B2** = local-only files (`local_only: true`): NOT downloaded, NOT
  committed, NOT distributed. Their local paths are in the manifest
  (`local_path`, relative to `$HOME`). B2: a transcript EXISTS as a
  local sidecar (`windah-cod-subs.srt` + `windah-cod-clip-transcript.txt`,
  faster-whisper small, Indonesian) — see the manifest.
- Local alternative not yet in the manifest: B3 Windah Among Us
  (`~/workspace/youtube/media-reactor/windah/windah-amongus-source2.mp4`,
  45 sec, 1080p60) — add a manifest entry if used.

## Usage

```bash
cd tests/fixtures

# Download all CC fixtures + verify (idempotent; safe to repeat)
./fetch-fixtures.sh

# Only one fixture, or force re-download
./fetch-fixtures.sh --only a1
./fetch-fixtures.sh --only c2 --force

# Check only, without re-downloading (final proof before testing)
./verify-fixtures.sh
```

Scripts exit 0 if all requested fixtures are OK, 1 if any FAIL.
Do not use FAIL files for testing. Per-file details (codec, sha256,
`expected`) are in `manifest.yaml`.

Environment note: VM RAM is tight — run downloads ONE AT A TIME, not
in parallel with rendering / Whisper / QA. Disk is roomy (total CC fixtures
±322 MB).

## License & attribution

- All CC fixtures above are licensed **CC BY 3.0** (pinned per file in the
  manifest; released before 1 Aug 2025 — YouTube only switched to CC BY 4.0
  on that date, not retroactively). License proof per file:
  `license_proof_url` in the manifest (Wikimedia Commons page).
- Attribution text per fixture: `ATTRIBUTION.md`. Include attribution when
  using these fixtures in test clips / reports / derivative videos.
- **B1/B2 are not CC**: commercial stream material, local test input only.
  Do not commit, do not distribute, do not use in test clips uploaded
  anywhere without the repo owner's explicit permission.
- Video is NEVER committed to the repo (large size + each file's license
  must be clear). What is committed: manifest + scripts + README + ATTRIBUTION.md.

## Re-downloading (another machine / lost files)

```bash
cd tests/fixtures
rm -rf downloads/          # or delete only the damaged file
./fetch-fixtures.sh        # re-download all + verify
./verify-fixtures.sh       # final proof
```

If Commons replaces a source file (size/sha changes), fetch will FAIL
verification — that is intentional. Update the entry in `manifest.yaml`
explicitly (new size + sha256 + duration from the downloaded file); do not
loosen the checks in the scripts. `local_only` fixtures must be provided
manually at their `local_path`; scripts only verify them, never download them.

## Honest limitations

- **No 2-people-in-1-frame podcast.** All (a) fixtures are
  talking-head interviews (interviewer often off-camera), not the modern
  2-people-in-1-frame podcast format. Testing `split-bagi-dua` on A1
  is still valid as a layout test, but not a real visual speaker-switch
  test. Self-recording remains an option if needed
  (decision D1 in UPGRADE-PLAN.md §7).
- **No freely licensed modern pop/rock.** All (c) fixtures are
  classical / live acoustic (C2 classical, C1 live acoustic). No modern
  pop/rock candidate with clear CC was found. Commercial pop clips may
  only be local test input, never committed (decision D2).
- **C2 has no vocals/lyrics** — intentionally, as a non-vocal moment
  resilience test; do not make it the only (c) fixture.
- **A1's interviewer is often off-camera** — visual speaker-switch testing
  is weaker than with a 2-camera podcast.
- CC claims on Commons rely on YouTube's CC license option +
  bot/human review; the Commons template warns human review is
  still needed for derivative videos. License per file is pinned in the
  manifest + proven by its page link; if in doubt, re-check
  `license_proof_url` before using a fixture in a publication.

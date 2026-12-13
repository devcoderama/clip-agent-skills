# PERF — per-clip production speed (measure first, change second)

Machine: 4 vCPU AMD EPYC, 7.8 GB RAM shared with other agent teams
(often <1 GB free), 1 GB swap, no GPU, `/tmp` is a 512 MB tmpfs.
All numbers below: 2026-12-12, this VM, under load from other teams —
every benchmark logs `uptime`, `free -m`, `/proc/pressure/cpu` and
`/proc/pressure/memory` so contention is visible, not hidden.
GNU `/usr/bin/time -v` is not installed on this VM; peak RSS is
`ru_maxrss` (RUSAGE_CHILDREN for subprocesses, RUSAGE_SELF in-process),
the same kernel counter `time -v` reports.

## Step 0 — resource safety [tested] 2026-12-12

Implemented before any benchmark:

1. **Disk TMPDIR.** `pipeline.tmpdir` (default `~/tmp-clip`) in
   config; clipkit sets `TMPDIR` + `tempfile.tempdir` and passes it to
   every subprocess. `transcribe_words.py` does the same standalone.
   No step writes large files to tmpfs `/tmp` anymore.
2. **Memory guard.** Before Whisper and render, clipkit reads
   `MemAvailable` from `/proc/meminfo`. Below
   `pipeline.mem_guard_mb` (default 1200 MB) it waits and retries for
   up to `pipeline.mem_guard_wait_min` (default 10 min), then fails
   with a clear message instead of OOM. Concurrency stays 1 — never
   two heavy steps at once.
3. **nice/ionice.** Heavy steps (window, transcribe, deadair, reframe,
   render, loudnorm) run under `nice -n 10 ionice -c3` so other teams'
   jobs do not starve. `transcribe_words.py` also `os.nice(10)` itself.
4. **Benchmark method.** Model-load time reported separately from
   transcribe time; each case 3 runs, median reported; environment
   logged per result; peak RSS per step.
5. **Parallel pipelining: OFF.** Revisit only if peak-RSS data proves
   headroom (see Parallelism below).

Guard test [tested] 2026-12-12: threshold 1 MB → proceed immediately;
threshold 999999 MB with 0.03 min wait → waited, then refused with
`memory guard: MemAvailable 1628 MB < 999999 MB after waiting
0.03 min — not starting heavy step 'render'`. Config validation
rejects negative `mem_guard_mb`.

## Baseline [tested] 2026-12-12

3 fixtures, full clipkit run each (layout blur-bg, language en, model
small, Step 0 active: disk TMPDIR, memory guard, nice/ionice, model
reuse). Fixtures are finished vertical Ella clips used as sources:
f1 = ella-folder3-billboard-truck (20 s window), f2 =
ella-folder2-mrssat-strangers (14 s), f3 = ella-folder2-tydwm (20 s).
Environment: load average 10.6/9.1/8.0 at start (4 vCPU),
`/proc/pressure/cpu` some avg10=73%, MemAvailable ~1989 MB at start,
~2968 MB at end. Wall times are contention-dominated; treat them as
"this shared VM on a busy evening", not clean-machine numbers.

| step | f1 s | f2 s | f3 s |
|---|---:|---:|---:|
| window | 115.4 | 137.0 | 105.6 |
| transcribe | 49.1 | 41.7 | 37.5 |
| deadair | 136.2 | 103.7 | 118.9 |
| hook | 111.8 | 93.3 | 96.8 |
| transcribe-final | 27.5 | — | 37.5 |
| punch | 94.0 | 91.8 | 102.7 |
| caption | 0.9 | 0.9 | 0.5 |
| render | 117.6 | 111.6 | 122.4 |
| loudnorm | 36.7 | 10.4 | 12.4 |
| qa | 84.0 | FAIL | 47.9 |
| **total wall** | **828.6** | **742.3** | **781.1** |
| peak child RSS | 1368 MB | 726 MB | 1311 MB |
| status | ok | failed qa | ok |

f2 failure is a real QA verdict: qa_check FAIL, av-sync diff 0.069 s >
tolerance 0.053 s (1 frame + 0.02). Root-caused and fixed in Stage A
below (AV-sync section).

Reading: no single step dominates — window/deadair/hook/punch/render
each cost ~90–140 s under contention, mostly ffmpeg re-encodes at
nice 10. Transcribe (with model reuse already on) is 37–49 s.

## Whisper flags [tested] 2026-12-12

Speech fixture (29.72 s podcast window, 1920x1080), model `small`,
language en, condition-on-previous-text on, 3 runs/case rotated order,
model load measured separately. An earlier music fixture was invalid
as a drift reference (beam 5/VAD off returned 0 words) and is not used
for the decision. Word-timing tolerance from `tests/test_remotion.py`:
aligned word starts within 0.3 s (300 ms).

Model load: median 9.835 s (runs 12.460/9.835/5.944), peak RSS 631 MB.

| case | transcribe median s | words | start drift mean/max ms | end drift mean/max ms |
|---|---:|---:|---:|---:|
| beam5 VAD off (reference) | 11.498 | 79 | — | — |
| beam1 VAD off | 6.314 | 79 | 9.1 / 420 | 4.1 / 60 |
| beam5 VAD on | 12.682 | 79 | 0 / 0 | 0 / 0 |
| beam1 VAD on | 7.033 | 79 | 9.1 / 420 | 4.1 / 60 |

Decision: **defaults unchanged (beam 5, VAD off)**. Beam 1 is 45% less
transcribe time (1.82x) with 0 words lost/extra, but max start drift
420 ms exceeds the 300 ms tolerance, so it fails the adoption rule.
VAD on is ~10% slower at beam 5 with identical output. Flags
`--beam-size/--vad-filter/--no-condition-prev` stay available in
`transcribe_words.py` with legacy defaults.

## Model reuse [tested] 2026-12-12

`clipkit --all` 3 clips (f1/f2/f3 windows), 3 batches/mode, non-
transcribe steps resume-skipped/skip-steps so the transcribe step is
isolated; same words per clip in both modes (0/20/43).

| mode | batch wall median s | transcribe total median s | peak RSS MB |
|---|---:|---:|---:|
| reuse (in-process) | 28.708 | 25.06 | 633 |
| subprocess per clip | 36.147 | 33.09 | 623 |

Reuse saves 8.03 s/batch transcribe time (-24%) and 20.6% batch wall;
consistent with avoiding ~2 extra model loads (~9.8 s each, partly
hidden by contention). Subprocess path remains the fallback.

## Encode [tested] 2026-12-12

Final render fixture f1 (20 s, blur-bg 1080x1920, `render_clip.sh`,
libx264 forced), 3 runs/case, SSIM vs fast CRF18 run 1. `libvmaf` is
not available in this ffmpeg build — VMAF not measured, not invented.

| case | wall median s | CPU median s | size bytes | SSIM |
|---|---:|---:|---:|---:|
| fast CRF18 | 101.305 | 82.222 | 10,489,457 | 1.0 |
| veryfast CRF18 | 70.104 | 44.164 | 8,200,939 | 0.995808 |
| fast CRF20 | 106.577 | 77.814 | 8,165,007 | 0.996174 |
| veryfast CRF20 | 64.002 | 42.364 | 6,192,144 | 0.995108 |
| veryfast CRF18 nice5 | 51.561 | 43.594 | 8,200,939 | 0.995808 |

Decision: **adopt veryfast CRF18** (`pipeline.render_preset` default,
`render_clip.sh` default): -46% CPU, -31% wall, -22% size vs fast
CRF18 at SSIM 0.9958. CRF20 saves only ~4% more CPU for lower SSIM;
kept as a config option, not the default. Bitrate mode unchanged.
nice 5 cuts wall 26% at identical CPU time under contention, but it
takes CPU share from other teams; nice 10 default stays (Step 0).

Intermediate codec fixture f2 (14 s vertical), encode + decode:

| intermediate | encode CPU s | decode CPU s | size bytes | peak RSS MB |
|---|---:|---:|---:|---:|
| current fast + AAC .mp4 | 82.413 | 5.794 | 12,804,440 | 525 |
| x264 ultrafast CRF12 + PCM .mkv | 18.577 | 5.114 | 76,437,149 | 215 |
| ffv1 + PCM .mkv | 35.944 | 24.424 | 183,338,122 | 202 |
| utvideo + PCM .mkv | 15.968 | 3.330 | 346,242,951 | 189 |

Decision: **utvideo + PCM** (`pipeline.intermediate_codec` default):
lowest encode+decode CPU (19.3 s vs 88.2 s current, -78%), lossless,
at 346 MB per 14 s intermediate. Intermediates are deleted after a
successful clip (`keep_intermediates` default now false), so disk cost
is transient; ultrafast CRF12 remains the smaller-disk option.

## Stage A [tested] 2026-12-12

Implemented: window/deadair/hook/punch/loop intermediates are
utvideo+PCM `.mkv`; render is veryfast CRF18 to PCM `.mkv`; loudnorm
writes the only AAC encode (`final.mp4`). Per-step metrics (wall, CPU
user+sys via wait4 rusage, peak RSS, swap in/out, loadavg/PSI/
cpu.stat snapshot) are recorded in each clip `summary.json`.
`nr_throttled` is not exposed in this cgroup `cpu.stat` (only
usage/user/system/nice/core_sched fields) — recorded as absent.

Full f2 pipeline, 3 runs before/after (medians; wall is contention-
dominated, CPU time is the defensible comparator):

| step | before wall/CPU s | after wall/CPU s |
|---|---:|---:|
| window | 60.91 / 81.93 | 11.00 / 15.52 |
| transcribe | 13.75 / 12.33 | 13.49 / 12.41 |
| deadair | 61.57 / 81.89 | 9.86 / 13.00 |
| hook | 54.04 / 74.43 | 7.43 / 9.69 |
| punch | 74.85 / 76.31 | 8.79 / 10.72 |
| render | 129.60 / 85.03 | 30.00 / 42.97 |
| loudnorm | 9.91 / 2.89 | 2.52 / 2.66 |
| qa | FAIL (av-sync) | 31.90 / 40.02 |
| **total** | **568.35 wall / 473.60 CPU** | **142.74 wall / 165.80 CPU** |

Total CPU -65% even though the after runs include the QA step the
before runs never reached. Final size 12,841,818 -> 11,526,830 bytes
(-10.2%); SSIM after-vs-before final 0.974140 (the before final had
five lossy generations; microbench preset-only SSIM is 0.9958).
Peak child RSS 757 MB before, 727 MB after. Swap in/out delta 0 MB
in the sampled steps. Intermediates deleted after success (verified
in the after-run file listing).

## Stage B gate [tested] 2026-12-12

Before Stage A, the five encode steps were 399.5 of 473.6 CPU s
(84%). After Stage A they are 91.9 of 165.8 CPU s (55% including QA;
the single remaining libx264 encode, render, is 43.0 CPU s = 26%).
The >40% gate is therefore still met on encode-step CPU, but the
remaining cost is one delivery encode plus lossless intermediate
I/O, not five lossy re-encodes. Stage B (EDL + one filter_complex
pass) was **not** implemented in this run; it is the next candidate
if render+intermediate CPU must fall further, with the parity gate
(same cuts, duration within 1 frame, 3 fixtures) unchanged.

## AV-sync [tested] 2026-12-12

Per-step ffprobe (start_time/duration) + decoded-audio duration on f2:

| step | before decoded audio s | after decoded audio s |
|---|---:|---:|
| source | 14.016 | 14.016 |
| window | 13.931 | 14.000 |
| deadair | 13.931 | 14.000 |
| hook | 13.931 | 14.000 |
| punch | 13.931 | 14.000 |
| render | 13.931 | 14.000 |
| loudnorm/final | 13.931 (diff 0.069 FAIL) | 14.016 (diff 0.016 OK) |

Root cause: the window step. Source audio packets run -0.021 s
(AAC priming) to 14.100 s (padding) around 14.000 s of video;
`-t 14` + AAC re-encode decoded 0.069 s short, and every later step
preserved the offset exactly. A second bug: deadair used format
duration (14.100 s incl. AAC padding) as the timeline, producing a
0.100 s stream A/V diff on no-cut inputs. Fixes, tolerance unchanged:
PCM intermediates with sample-exact audio trim/pad
(`aresample=48000,apad,atrim=end_sample=N,asetpts=N/SR/TB`) in
window/deadair/hook/punch/loop, video-stream duration as timeline
truth, AAC encoded once at loudnorm. Result: av diff 0.016 s
(tolerance 0.053 s) in 3/3 after runs, QA reached and passed.

## Parallelism

OFF by decision (Step 0.5). Peak RSS per step (<=757 MB) plus
MemAvailable often <1200 MB under other teams' load does not prove
headroom for two heavy steps; revisit only with that evidence.

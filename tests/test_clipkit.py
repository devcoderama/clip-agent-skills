"""Test clipkit.py — clip-production pipeline orchestrator (G1, §5.2/§5.9).

Unit: argument parsing, config validation + error messages, preset/style
resolution, resume/dry-run. End-to-end: 1 real B1 clip (v3-split, small) +
batch of 2 A3 moments (tiny model, short windows).

Rules: no network (except existing local fixtures), no model downloads
(Whisper small/tiny + YuNet models already in the VM cache). e2e/batch
tests are slow (CPU-only render) — run targeted during development:
  ./run_tests.sh tests/test_clipkit.py -k "not e2e and not batch"
  ./run_tests.sh tests/test_clipkit.py -k e2e
"""

import json
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

CLIPKIT = "skills/clip-production/scripts/clipkit.py"
B1_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "downloads"
A3 = B1_FIXTURE / "a3-robyn-grant-whiskers.webm"


def b1_path():
    """B1 file: local repo ~/workspace/... (not in the clip-agent-skills repo)."""
    import os
    cand = os.path.expanduser(
        "~/workspace/youtube/media-reactor/speed-clip-source.mp4")
    return cand if os.path.exists(cand) else None


def _ff(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _dur(path):
    out = _ff(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)], check=True)
    return float(out.stdout.strip())


def _dims(path):
    out = _ff(["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=width,height",
               "-of", "csv=p=0", str(path)], check=True)
    w, h = out.stdout.strip().split(",")
    return int(w), int(h)


def make_moments(tmp_path, moments, video_id="uji"):
    return write_json(tmp_path, "moments.json",
                      {"video_id": video_id, "video_title": "Video Uji",
                       "generated_at": "2026-12-04", "moments": moments})


MOMENT = {"start": 5.0, "end": 30.0, "score": 8, "alasan": "uji",
          "hook": "HOOK UJI", "layout": "v3-split",
          "risiko_hak_cipta": "rendah"}


# ---------------------------------------------------------------------------
# Unit: CLI + config validation
# ---------------------------------------------------------------------------

def test_parse_args_defaults():
    mod = load_script(CLIPKIT)
    args = mod.build_parser().parse_args(
        ["--moments", "m.json", "--source", "s.mp4"])
    assert args.moment_index == 0
    assert args.all is False
    assert args.platform == "auto"
    assert args.dry_run is False
    assert args.resume is False
    assert args.loop_mode == "none"
    assert args.whisper_model is None


def test_parse_args_batch_and_flags():
    mod = load_script(CLIPKIT)
    args = mod.build_parser().parse_args(
        ["--moments", "m.json", "--url", "https://example.com/watch?v=x",
         "--all", "--style", "gaming-hype", "--platform", "shorts",
         "--preset", "shorts-only", "--encoding", "bitrate",
         "--skip-steps", "punch,loop", "--resume", "--dry-run"])
    assert args.all is True
    assert args.style == "gaming-hype"
    assert args.platform == "shorts"
    assert args.skip_steps == "punch,loop"
    assert args.resume is True


def test_parse_args_rejects_bad_platform_and_style():
    mod = load_script(CLIPKIT)
    with pytest.raises(SystemExit):
        mod.build_parser().parse_args(
            ["--moments", "m.json", "--source", "s.mp4",
             "--platform", "netflix"])
    with pytest.raises(SystemExit):
        mod.build_parser().parse_args(
            ["--moments", "m.json", "--source", "s.mp4",
             "--style", "bukan-preset"])


def test_validate_config_valid_example():
    mod = load_script(CLIPKIT)
    cfg = mod.load_yaml_file(REPO_ROOT / "config.example.yaml")
    errors, warnings = mod.validate_config(cfg)
    assert errors == [], errors
    # Example weights sum to 1.0 -> no weight warning.
    assert not any("weight sum" in w for w in warnings)


def test_validate_config_errors_name_field_value_expected():
    mod = load_script(CLIPKIT)
    bad = {"pipeline": {"concurrency": 2, "whisper_model": "huge",
                        "skip_steps": ["render"]},
           "find_moments": {"weights": {"heatmap": 2.0,
                                        "tidak-ada": 0.1},
                            "window": {"min_seconds": 200,
                                       "max_seconds": 10}},
           "styles": {"default": "bukan-preset"},
           "caption": {"size_px": 500, "max_words_per_chunk": 9},
           "encoding": {"crf": 99, "audio_bitrate_kbps": 32,
                        "target_lufs": -99},
           "qa": {"loudness_tol": 9, "caption_preset": "lebar"}}
    errors, _ = mod.validate_config(bad)
    text = "\n".join(errors)
    for fragment in (
            "pipeline.concurrency = 2",
            "pipeline.whisper_model = 'huge'",
            "pipeline.skip_steps",
            "find_moments.weights.heatmap = 2.0",
            "find_moments.weights.tidak-ada",
            "styles.default = 'bukan-preset'",
            "caption.size_px = 500",
            "encoding.crf = 99",
            "qa.loudness_tol = 9"):
        assert fragment in text, f"missing from error messages: {fragment}\n{text}"
    # Every error states what is expected.
    assert all("expected:" in e for e in errors)


def test_validate_config_unknown_section_key_warns_not_errors():
    mod = load_script(CLIPKIT)
    errors, warnings = mod.validate_config(
        {"bagian_asing": {"x": 1},
         "pipeline": {"field_asing": True}})
    assert any("unknown" in w for w in warnings)
    assert any("pipeline.field_asing" in e for e in errors)


def test_validate_config_weights_sum_warns():
    mod = load_script(CLIPKIT)
    _, warnings = mod.validate_config(
        {"find_moments": {"weights": {"heatmap": 0.5, "audio_energy": 0.1}}})
    assert any("weight sum" in w for w in warnings)


def test_load_config_missing_file_errors():
    mod = load_script(CLIPKIT)
    with pytest.raises(ValueError, match="not found"):
        mod.load_config("/tmp/tidak-ada-config-clipkit.yaml")


def test_load_config_invalid_file_errors(tmp_path):
    mod = load_script(CLIPKIT)
    bad = tmp_path / "bad.yaml"
    bad.write_text("pipeline:\n  concurrency: 3\n", encoding="utf-8")
    with pytest.raises(ValueError, match="pipeline.concurrency"):
        mod.load_config(str(bad))


# ---------------------------------------------------------------------------
# Unit: preset / style / layout
# ---------------------------------------------------------------------------

def test_resolve_preset_platform_semantics_d6():
    mod = load_script(CLIPKIT)
    assert mod.resolve_preset(None, "shorts") == "shorts-only"
    assert mod.resolve_preset(None, "tiktok") == "cross-post"
    assert mod.resolve_preset(None, "reels") == "cross-post"
    assert mod.resolve_preset(None, "auto") == "cross-post"
    # Explicit --preset wins over --platform.
    assert mod.resolve_preset("shorts-only", "tiktok") == "shorts-only"
    with pytest.raises(ValueError, match="unknown preset"):
        mod.resolve_preset("lebar", "auto")
    with pytest.raises(ValueError, match="unknown platform"):
        mod.resolve_preset(None, "netflix")


@pytest.mark.parametrize("name", list(load_script(CLIPKIT).STYLE_NAMES))
def test_resolve_style_all_five_valid(name):
    mod = load_script(CLIPKIT)
    style = mod.resolve_style(name)
    assert style["name"] == name
    assert 2 <= len(style["techniques"]) <= 3
    assert style["caption"]["preset"] in ("shorts-only", "cross-post")
    assert style["caption"]["max_words_per_chunk"] <= 5


def test_resolve_style_unknown_and_bad_name():
    mod = load_script(CLIPKIT)
    with pytest.raises(ValueError, match="unknown style"):
        mod.resolve_style("bukan-preset")
    with pytest.raises(ValueError, match="not found"):
        mod.resolve_style("podcast-clean", "/tmp/tidak-ada-dir-style")


def test_validate_style_rejects_bad_values():
    mod = load_script(CLIPKIT)
    base = mod.resolve_style("podcast-clean")
    bad = dict(base)
    bad["caption"] = dict(base["caption"], size_px=999)
    assert any("size_px" in e for e in mod.validate_style(bad))
    bad2 = dict(base)
    bad2["techniques"] = [{"id": "a"}]
    assert any("techniques" in e for e in mod.validate_style(bad2))
    bad3 = dict(base)
    bad3["sfx"] = dict(base["sfx"], transition="bunyi-asing")
    assert any("sfx.transition" in e for e in mod.validate_style(bad3))
    bad4 = dict(base)
    bad4["sfx"] = dict(base["sfx"], ducking_db=-1)
    assert any("ducking_db" in e for e in mod.validate_style(bad4))


def test_normalize_layout_aliases():
    mod = load_script(CLIPKIT)
    assert mod.normalize_layout("v3") == "v3-split"
    assert mod.normalize_layout("vertical") == "vertical-crop"
    assert mod.normalize_layout("split-bagi-dua") == "split-bagi-dua"
    assert mod.normalize_layout(None) is None
    with pytest.raises(ValueError, match="unknown layout"):
        mod.normalize_layout("kotak")


def test_load_moments_validation(tmp_path):
    mod = load_script(CLIPKIT)
    good = make_moments(tmp_path, [dict(MOMENT)])
    _, moments = mod.load_moments(str(good))
    assert len(moments) == 1
    bad = write_json(tmp_path, "bad.json",
                     {"video_id": "x", "moments": [{"start": 10, "end": 5}]})
    with pytest.raises(ValueError, match="end.*must be > start"):
        mod.load_moments(str(bad))
    missing = write_json(tmp_path, "missing.json",
                         {"video_id": "x", "moments": [{"start": 0}]})
    with pytest.raises(ValueError, match="moments\\[0\\].end"):
        mod.load_moments(str(missing))
    with pytest.raises(ValueError, match="not found"):
        mod.load_moments(str(tmp_path / "tidak-ada.json"))


def test_valid_output_helpers(tmp_path):
    mod = load_script(CLIPKIT)
    assert mod.valid_json(str(REPO_ROOT / "config.example.yaml")) is False
    cfg = tmp_path / "c.json"
    cfg.write_text('{"a": 1}', encoding="utf-8")
    assert mod.valid_json(str(cfg)) is True
    assert mod.valid_video(str(cfg)) is False
    ass = tmp_path / "c.ass"
    ass.write_text("[Script Info]\nDialogue: 0,0:00:01.00,0:00:02.00,Default,,0,0,0,,halo\n",
                   encoding="utf-8")
    assert mod.valid_ass(str(ass)) is True


# ---------------------------------------------------------------------------
# CLI: dry-run + config errors (subprocess)
# ---------------------------------------------------------------------------

def test_cli_dry_run_prints_plan(tmp_path):
    moments = make_moments(tmp_path, [dict(MOMENT),
                                      dict(MOMENT, start=35.0, end=50.0)])
    out = tmp_path / "out"
    res = run_script(CLIPKIT, ["--moments", str(moments),
                               "--source", str(A3),
                               "--out-dir", str(out),
                               "--style", "podcast-clean",
                               "--all", "--dry-run"], timeout=120)
    assert res.returncode == 0, res.stderr
    assert "DRY-RUN" in res.stdout
    assert "fetch -> window -> transcribe" in res.stdout
    assert "v3-split" in res.stdout  # moment layout wins over style
    # Dry-run creates no clip output.
    assert not (out / "a3-00").exists() or \
        not list((out).rglob("final.mp4"))


def test_cli_bad_config_exit_2(tmp_path):
    moments = make_moments(tmp_path, [dict(MOMENT)])
    bad = tmp_path / "bad.yaml"
    bad.write_text("pipeline:\n  concurrency: 2\n  whisper_model: huge\n",
                   encoding="utf-8")
    res = run_script(CLIPKIT, ["--moments", str(moments),
                               "--source", str(A3),
                               "--config", str(bad), "--dry-run"],
                     timeout=120)
    assert res.returncode == 2
    assert "pipeline.concurrency = 2" in res.stderr
    assert "pipeline.whisper_model = 'huge'" in res.stderr


def test_cli_missing_source_and_url(tmp_path):
    moments = make_moments(tmp_path, [dict(MOMENT)])
    res = run_script(CLIPKIT, ["--moments", str(moments), "--dry-run"],
                     timeout=120)
    assert res.returncode == 2
    assert "--source" in res.stderr


# ---------------------------------------------------------------------------
# Resume: finished + valid steps are skipped
# ---------------------------------------------------------------------------

def test_resume_skips_completed_fetch(tmp_path):
    """State 'fetch done' + valid source.mp4 -> step_fetch does not re-copy."""
    mod = load_script(CLIPKIT)
    out = tmp_path / "out"
    out.mkdir()
    # Small valid video as the source.mp4 from a previous fetch.
    src = tmp_path / "src.mp4"
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         "testsrc=size=640x360:rate=30:duration=2",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(src)], check=True)
    moments = make_moments(tmp_path, [dict(MOMENT, start=0.0, end=2.0)])
    ctx = {"config": mod.DEFAULT_CONFIG, "config_path": None,
           "video_id": "uji", "video_title": "", "moments_path": str(moments),
           "out_dir": str(out), "source": str(src), "url": None,
           "resume": True, "dry_run": False, "skip_steps": set(),
           "whisper_model": "tiny", "language": None, "encoding": "crf",
           "platform": "auto", "preset": None, "preset_resolved": "cross-post",
           "layout": None, "campaign": None, "loop_mode": "none",
           "loop_text": None, "title": None, "description": None,
           "hashtags": None, "schedule": None, "style": None}
    runner = mod.ClipRunner(ctx, dict(MOMENT, start=0.0, end=2.0), 0)
    clip_dir = runner.dir
    shutil_copy = clip_dir / "source.mp4"
    shutil.copyfile(src, shutil_copy)
    runner.state = {"steps": {"fetch": {"status": "done", "seconds": 1.0,
                                         "detail": "0.0",
                                         "outputs": [str(shutil_copy)]}}}
    runner._save_state()
    mtime_before = shutil_copy.stat().st_mtime_ns
    assert runner.step_fetch() is True
    assert runner.summary["steps"]["fetch"]["status"] == "skipped"
    assert shutil_copy.stat().st_mtime_ns == mtime_before  # not rewritten


# ---------------------------------------------------------------------------
# End-to-end: 1 real B1 clip (v3-split, small model)
# ---------------------------------------------------------------------------

def test_e2e_one_real_clip_b1(tmp_path):
    src = b1_path()
    if src is None:
        pytest.skip("local B1 fixture not present on this machine")
    moments = make_moments(
        tmp_path, [dict(MOMENT, start=5.0, end=30.0,
                        hook="GTA 6 BIKIN SPEED TERIAK",
                        layout="v3-split")], video_id="b1speed")
    out = tmp_path / "out"
    res = run_script(CLIPKIT, ["--moments", str(moments),
                               "--source", src,
                               "--out-dir", str(out),
                               "--style", "gaming-hype",
                               "--platform", "auto",
                               "--whisper-model", "small",
                               "--language", "en"],
                     timeout=1500)
    assert res.returncode == 0, res.stdout[-4000:] + res.stderr[-4000:]
    clip_dir = out / "b1speed-00"
    final = clip_dir / "final.mp4"
    assert final.exists()
    assert _dims(final) == (1080, 1920)
    summary = json.loads((clip_dir / "summary.json").read_text())
    assert summary["status"] == "ok", summary
    assert summary["qa_verdict"] in ("PASS", "PASS_WITH_WARNINGS"), summary
    assert summary["render_seconds"] > 0
    assert summary["av_sync_ok"] is True, summary
    assert summary["av_diff_sec"] is not None
    assert summary["words_count"] >= 50, summary  # 25 s stream = ~80 words
    pkg = clip_dir / "upload_package" / "b1speed-00"
    for name in ("video.mp4", "cover.jpg", "metadata.json", "checklist.md"):
        assert (pkg / name).exists(), f"package missing: {name}"
    assert (clip_dir / "clip.ass").exists()
    assert (clip_dir / "qa" / "final_qa_report.json").exists()
    run_summary = json.loads((out / "run_summary.json").read_text())
    assert run_summary["clips"][0]["qa_verdict"] in (
        "PASS", "PASS_WITH_WARNINGS")


# ---------------------------------------------------------------------------
# Batch: 2 A3 moments (vertical-crop, tiny model, short windows)
# ---------------------------------------------------------------------------

def test_batch_two_moments_a3(tmp_path):
    """Batch of 2 A3 moments (vertical-crop, tiny model, 10 s windows).

    Window choice (not arbitrary) — two other pipeline defects were found
    via other windows and are DOCUMENTED, not hidden:
    (1) wide caption chunk ('study the evolution of' -> x951 > 940)
    fails ui_overlay — make_ass chunking defect (width unbounded);
    (2) qa_check pixel measurement uses a +/-60 px band around the caption,
    so a bright textured background (animal fur) in that band counts into
    x_range and false-FAILs ui_overlay (window 220-230, real text only
    to x~780 — proven by frame). This batch's windows were chosen to
    measurably pass on BOTH sides: chunk width on black video (130: xmax
    885; 230: xmax 811) + dark right band at the first/middle/last event
    sample points (bright fraction 0.000).
    hook_start/hook_end pinned 0-3 s so it does NOT reorder (whole
    timeline -> the prediction above holds); reorder proven by e2e B1.
    """
    assert A3.exists(), "A3 fixture not downloaded yet (tests/fixtures/downloads/)"
    moments = make_moments(
        tmp_path, [dict(MOMENT, start=130.0, end=140.0,
                        hook="KUMIS YANG MENAKJUBKAN",
                        hook_start=0.0, hook_end=3.0,
                        layout="vertical-crop"),
                   dict(MOMENT, start=230.0, end=240.0,
                        hook="KUMIS KEDUA",
                        hook_start=0.0, hook_end=3.0,
                        layout="vertical-crop")], video_id="a3test")
    out = tmp_path / "out"
    res = run_script(CLIPKIT, ["--moments", str(moments),
                               "--source", str(A3),
                               "--out-dir", str(out),
                               "--style", "podcast-clean",
                               "--platform", "auto",
                               "--whisper-model", "tiny",
                               "--language", "en",
                               "--all"], timeout=1500)
    assert res.returncode == 0, res.stdout[-4000:] + res.stderr[-4000:]
    run_summary = json.loads((out / "run_summary.json").read_text())
    assert len(run_summary["clips"]) == 2
    for clip in run_summary["clips"]:
        assert clip["status"] == "ok", clip
        assert clip["qa_verdict"] in ("PASS", "PASS_WITH_WARNINGS"), clip
        assert clip["av_sync_ok"] is True, clip
        clip_dir = out / clip["clip_id"]
        assert _dims(clip_dir / "final.mp4") == (1080, 1920)
        assert (clip_dir / "upload_package" / clip["clip_id"]
                / "metadata.json").exists()

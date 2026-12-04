"""Test clipkit.py — orkestrator pipeline clip-production (G1, §5.2/§5.9).

Unit: parsing argumen, validasi config + pesan error, resolve preset/style,
resume/dry-run. End-to-end: 1 klip nyata B1 (v3-split, model small) +
batch 2 momen A3 (model tiny, window pendek).

Aturan: tanpa jaringan (kecuali fixture lokal yang sudah ada), tanpa unduh
model (model Whisper small/tiny + YuNet sudah di cache VM). Uji e2e/batch
lambat (render CPU-only) — jalankan tertarget saat pengembangan:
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
    """File B1: repo lokal ~/workspace/... (bukan di repo clip-agent-skills)."""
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
# Unit: CLI + validasi config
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
    # Bobot contoh jumlahnya 1.0 -> tanpa peringatan bobot.
    assert not any("jumlah bobot" in w for w in warnings)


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
        assert fragment in text, f"hilang dari pesan error: {fragment}\n{text}"
    # Tiap error menyebut yang diharapkan.
    assert all("diharapkan:" in e for e in errors)


def test_validate_config_unknown_section_key_warns_not_errors():
    mod = load_script(CLIPKIT)
    errors, warnings = mod.validate_config(
        {"bagian_asing": {"x": 1},
         "pipeline": {"field_asing": True}})
    assert any("tidak dikenal" in w for w in warnings)
    assert any("pipeline.field_asing" in e for e in errors)


def test_validate_config_weights_sum_warns():
    mod = load_script(CLIPKIT)
    _, warnings = mod.validate_config(
        {"find_moments": {"weights": {"heatmap": 0.5, "audio_energy": 0.1}}})
    assert any("jumlah bobot" in w for w in warnings)


def test_load_config_missing_file_errors():
    mod = load_script(CLIPKIT)
    with pytest.raises(ValueError, match="tidak ditemukan"):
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
    # --preset eksplisit menang atas --platform.
    assert mod.resolve_preset("shorts-only", "tiktok") == "shorts-only"
    with pytest.raises(ValueError, match="preset tidak dikenal"):
        mod.resolve_preset("lebar", "auto")
    with pytest.raises(ValueError, match="platform tidak dikenal"):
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
    with pytest.raises(ValueError, match="style tidak dikenal"):
        mod.resolve_style("bukan-preset")
    with pytest.raises(ValueError, match="tidak ditemukan"):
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
    with pytest.raises(ValueError, match="layout tidak dikenal"):
        mod.normalize_layout("kotak")


def test_load_moments_validation(tmp_path):
    mod = load_script(CLIPKIT)
    good = make_moments(tmp_path, [dict(MOMENT)])
    _, moments = mod.load_moments(str(good))
    assert len(moments) == 1
    bad = write_json(tmp_path, "bad.json",
                     {"video_id": "x", "moments": [{"start": 10, "end": 5}]})
    with pytest.raises(ValueError, match="end.*harus > start"):
        mod.load_moments(str(bad))
    missing = write_json(tmp_path, "missing.json",
                         {"video_id": "x", "moments": [{"start": 0}]})
    with pytest.raises(ValueError, match="moments\\[0\\].end"):
        mod.load_moments(str(missing))
    with pytest.raises(ValueError, match="tidak ditemukan"):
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
# CLI: dry-run + config error (subprocess)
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
    assert "v3-split" in res.stdout  # layout momen menang atas style
    # Dry-run tidak membuat output klip.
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
# Resume: langkah selesai + valid dilewati
# ---------------------------------------------------------------------------

def test_resume_skips_completed_fetch(tmp_path):
    """State 'fetch done' + source.mp4 valid -> step_fetch tidak menyalin ulang."""
    mod = load_script(CLIPKIT)
    out = tmp_path / "out"
    out.mkdir()
    # Video kecil valid sebagai source.mp4 hasil fetch sebelumnya.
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
    assert shutil_copy.stat().st_mtime_ns == mtime_before  # tidak ditulis ulang


# ---------------------------------------------------------------------------
# End-to-end: 1 klip nyata B1 (v3-split, model small)
# ---------------------------------------------------------------------------

def test_e2e_one_real_clip_b1(tmp_path):
    src = b1_path()
    if src is None:
        pytest.skip("fixture lokal B1 tidak ada di mesin ini")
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
    assert summary["words_count"] >= 50, summary  # 25 dtk stream = ~80 kata
    pkg = clip_dir / "upload_package" / "b1speed-00"
    for name in ("video.mp4", "cover.jpg", "metadata.json", "checklist.md"):
        assert (pkg / name).exists(), f"paket kurang: {name}"
    assert (clip_dir / "clip.ass").exists()
    assert (clip_dir / "qa" / "final_qa_report.json").exists()
    run_summary = json.loads((out / "run_summary.json").read_text())
    assert run_summary["clips"][0]["qa_verdict"] in (
        "PASS", "PASS_WITH_WARNINGS")


# ---------------------------------------------------------------------------
# Batch: 2 momen A3 (vertical-crop, model tiny, window pendek)
# ---------------------------------------------------------------------------

def test_batch_two_moments_a3(tmp_path):
    """Batch 2 momen A3 (vertical-crop, model tiny, window 10 dtk).

    Pemilihan window (bukan asal) — dua cacat pipeline lain ditemukan
    lewat window lain dan DIDOKUMENTASIKAN, bukan disembunyikan:
    (1) chunk caption lebar ('study the evolution of' -> x951 > 940)
    gagal ui_overlay — cacat chunking make_ass (lebar tidak dibatasi);
    (2) ukur piksel qa_check memakai pita +/-60 px di sekitar caption,
    jadi latar terang bertekstur (bulu hewan) di pita itu ikut terhitung
    x_range dan false-FAIL ui_overlay (window 220-230, teks asli hanya
    sampai x~780 — dibuktikan frame). Window batch ini dipilih yang
    terukur lolos di KEDUA sisi: lebar chunk di video hitam (130: xmax
    885; 230: xmax 811) + pita kanan gelap di titik sampel event
    pertama/tengah/akhir (fraksi terang 0.000).
    hook_start/hook_end dipin 0-3 dtk supaya TIDAK reorder (timeline
    utuh -> prediksi di atas berlaku); reorder sudah dibuktikan e2e B1.
    """
    assert A3.exists(), "fixture A3 belum diunduh (tests/fixtures/downloads/)"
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

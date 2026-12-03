# Test clip-agent-skills

Kerangka pytest (D9, UPGRADE-PLAN G13). Test cepat + hemat RAM: tanpa
jaringan, tanpa unduh model, tanpa render video. Render/Whisper/fixture
video nyata adalah kerja Fase 3, bukan di sini.

## Menjalankan test

Di VM lokal, pytest + opencv + faster-whisper hidup di user-site dan
python3 sistem TIDAK memasukkannya ke sys.path — **wajib** set PYTHONPATH
dulu (atau pakai skrip pembungkus):

```bash
./run_tests.sh              # semua test kecuali marker network
./run_tests.sh -v           # verbose
./run_tests.sh -m network   # hanya test jaringan (cek tautan live)
./run_tests.sh -k frontmatter
```

Setara manual (contoh pemakaian lokal — sesuaikan `$HOME` bila perlu):

```bash
export PYTHONPATH="$HOME/.local/lib/python3.12/site-packages:$PYTHONPATH"
python3 -m pytest
```

Di GitHub Actions langkah ini tidak diperlukan: CI melakukan
`pip install pytest pyyaml opencv-python-headless` ke site-packages biasa.

## Konvensi marker

| Marker | Arti | Jalan di default? |
|---|---|---|
| (tanpa marker) | Cepat, tanpa jaringan | Ya |
| `network` | Butuh internet (cek tautan live; nanti: unduh model/fixture) | Tidak — jalankan `pytest -m network` |

`pytest.ini` men-set `addopts = -m "not network"` sehingga `pytest`
polos selalu mengecualikan test jaringan; flag `-m` di baris perintah
menimpa setelan ini.

## Isi tests/

| File | Yang diuji |
|---|---|
| `conftest.py` | `REPO_ROOT`, `load_script()` (impor skrip repo sebagai modul), `run_script()` (subprocess + env PYTHONPATH yang benar), `write_json()` |
| `test_lint.py` | `scripts/lint_skills.py` 0 gagal; peringatan baru di luar baseline (2 peringatan: clip-production 300 baris, clip-performance-loop 294 baris) menggagalkan test |
| `test_frontmatter.py` | 8 SKILL.md: YAML strict + field wajib (`name`, `description`, `version`, `last_verified`) + deskripsi mengandung `: ` harus dikutip (regression test bug 4 Des 2026) |
| `test_scripts_smoke.py` | Smoke ringan tiap skrip Python: `--help`, impor, fungsi murni + data sintetis. Skrip yang butuh model/fixture berat di-SKIP dengan alasan jelas |
| `test_links.py` | Unit test `scripts/check_links.py` (tanpa jaringan) + cek tautan live (`network`) |

## Cara menambah test

1. Taruh di `tests/test_*.py`; fungsi `test_*`, tanpa jaringan kecuali
   diberi `@pytest.mark.network`.
2. Butuh skrip repo? Pakai `load_script("skills/.../scripts/nama.py")`
   untuk fungsi murni, atau `run_script(...)` untuk CLI (subprocess).
3. Butuh file sementara? Pakai fixture bawaan `tmp_path` — jangan tulis
   ke dalam repo.
4. Butuh data sintetis (CSV/JSON/ASS/WAV)? Buat di `tmp_path` dalam test
   (lihat contoh di `test_scripts_smoke.py`); jangan commit fixture besar.
5. Butuh video nyata? Lihat `tests/fixtures/README.md` — video TIDAK
   di-commit; pakai manifest + checksum (Fase 2/3).

## Aturan keras

- Kebijakan campaign & platform menang atas taktik growth
  (`references/policies.md`).
- Jangan tulis data pribadi (email, nama akun, path pribadi) di file repo.
- Test gagal = laporkan langkah + state-nya; jangan retry buta.

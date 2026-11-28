# VocalPeel

[![Platform](https://img.shields.io/badge/platform-macOS-blue)](https://www.apple.com/macos/)
[![Engine](https://img.shields.io/badge/engine-Demucs%20ONNX-green)](https://github.com/facebookresearch/demucs)
[![License](https://img.shields.io/badge/license-MIT-orange)](LICENSE)

**VocalPeel v2** is a lightweight native macOS app for local audio stem separation. Drag in audio or video, choose 4 or 6 stems, and export clean tracks — fully offline, no Conda, no downloads, no cloud. The whole app is ~350 MB (down from ~920 MB in v1). **All three releases stay available** — see [Which version should I download?](#which-version-should-i-download).

[中文说明 (Chinese)](README_CN.md)

![VocalPeel screenshot](preview.png)

## Which version should I download?

Three releases are kept on the [Releases page](https://github.com/zrmpop/VocalSeparator/releases), one per git tag: **2.0.0 (recommended)**, **1.0.1 (legacy Spleeter with a built-in engine)** and **1.0.0 (the original release, archived)**.

| | **v2.0.0 — recommended** | **v1.0.1 — legacy** |
| --- | --- | --- |
| Separation engine | Demucs `htdemucs_6s` on ONNX Runtime | Deezer Spleeter on TensorFlow 1.15 (conda-pack) |
| Installer size | 189–224 MB | 913–929 MB |
| First launch | instant, nothing to unpack | unpacks a ~1.8 GB engine (~1 min) |
| Apple Silicon | fully native, no Rosetta | native GUI, engine runs under Rosetta 2 |
| Stems | 4 (vocals/drums/bass/other) or 6 (+guitar/piano) | 2 (vocals/accompaniment), 4, 5 (+piano) |
| Separation quality | stronger (Demucs v4) | Spleeter baseline |
| Speed (3–4 min song) | ~25–40 s on CPU | slower, plus a one-time extraction |
| Offline | yes — engine and model bundled | yes — engine and models bundled |
| Release page | [v2.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v2.0.0) | [v1.0.1](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.1) |
| Source tag | `v2.0.0` | `v1.0.1` |

**Choose 1.0.1 only if** you need a ready-made vocals + accompaniment pair (2 stems), the 5-stem piano preset, or results that must match Spleeter. Otherwise choose v2.

### 1.0.0 — original release (archived)

[**v1.0.0**](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.0) is the very first build. It bundles the 2/4/5-stem models (~417 MB) but **no separation engine**: you must install Conda + Spleeter yourself and point `SPLEETER_BIN` at it. Installers are ~410 MB. It is kept for archival and reproducibility only — **not recommended for actual use**; use 1.0.1 or 2.0.0 instead. Source: tag `v1.0.0` (`341b530`).

### Download matrix

Installer sizes: v2 189–224 MB · 1.0.1 913–929 MB · 1.0.0 409–417 MB. Pick your chip (`uname -m`: `arm64` → Apple Silicon, `x86_64` → Intel), then a format — DMG is recommended.

| Version | Mac | DMG (recommended) | ZIP |
| --- | --- | --- | --- |
| **v2.0.0** | Apple Silicon (arm64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-arm64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-arm64.zip) |
| **v2.0.0** | Intel (x86_64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-x86_64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-x86_64.zip) |
| **v1.0.1** | Apple Silicon (arm64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-arm64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-arm64.zip) |
| **v1.0.1** | Intel (x86_64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-x86_64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-x86_64.zip) |
| **v1.0.0** (archived) | Apple Silicon (arm64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-arm64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-arm64.zip) |
| **v1.0.0** (archived) | Intel (x86_64) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-x86_64.dmg) | [Download](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-x86_64.zip) |

> 1.0.0 builds contain **no separation engine** (see the note above). All builds are ad-hoc signed; if macOS blocks the first launch, right-click → **Open**.

### Source code by version

No separate repository is needed — each release has a matching git tag whose source can be downloaded as a zip:

| Tag | Release | Contents |
| --- | --- | --- |
| [`v2.0.0`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v2.0.0.zip) | [2.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v2.0.0) | current ONNX/Demucs source (this README) |
| [`v1.0.1`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v1.0.1.zip) | [1.0.1](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.1) | final Spleeter source with the bundled engine |
| [`v1.0.0`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v1.0.0.zip) | [1.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.0) | original first-release source (no bundled engine) |

## Features

- **Truly zero setup** — ONNX Runtime engine and fp16 model are bundled. No Conda, no Rosetta on Apple Silicon, no first-run extraction, no network access.
- **Local only** — all processing happens on your Mac; audio files are never uploaded.
- **Drag & drop** — add multiple audio/video files at once (MP3, WAV, M4A, FLAC, AAC, OGG, WMA, AIFF, MP4, MOV, MKV, AVI, WebM, …).
- **Two models** — 4 stems (vocals / drums / bass / other) and 6 stems (+ guitar / piano), powered by Meta's Demucs htdemucs_6s model exported to ONNX.
- **Flexible output** — WAV, MP3, FLAC, OGG or M4A.
- **Batch queue** — overall progress bar, per-file log and cancel support.
- **Quick preview** — double-click a result to open it with the default player.
- **Bilingual interface** — switch the entire UI between English and Chinese instantly, or rename the app bundle via a script.

## Quick start

1. Grab the installer from the [download matrix above](#which-version-should-i-download), then pick the right architecture:

   | App | CPU | How to run |
   | --- | --- | --- |
   | `VocalPeel-v2.app` | Apple Silicon (M1/M2/M3/M4) | Native arm64 |
   | `VocalPeel-v2-x86.app` | Intel | Native x86_64 |

   If unsure, run `uname -m` in Terminal: `arm64` → first file, `x86_64` → second file. Separate builds are required because PyQt5 and ONNX Runtime ship per-architecture wheels.

2. Double-click to launch. If macOS blocks it, right-click → **Open** (the app is ad-hoc signed, not notarized).
3. Drag files onto the drop area, choose 4/6 stems and output format, then click **Start separation**. No setup step — it just works.
4. A 3–4 minute song takes roughly 25–40 s on Apple Silicon CPU (Intel similar; Rosetta is not needed).

Outputs go to `~/Music/VocalPeel` by default and can be changed in the app.

## How it stays small

v1 bundled a full conda environment with TensorFlow (~1.8 GB unpacked, ~920 MB per app). v2 replaces that with:

- **ONNX Runtime** — inference-only engine (~50 MB), native arm64/x86_64, no training stack.
- **fp16 weights** — the htdemucs_6s model at 130 MB instead of ~316 MB fp32, with negligible quality difference.
- **Bundled, not downloaded** — the model lives inside the app bundle. The helper reads the path directly, fully offline (verified with `HF_HUB_OFFLINE=1`); nothing is written to your user folder.
- **Tiny ffmpeg** — 290 KB ffmpeg + 190 KB ffprobe for video/M4A input and output.

The inference flow uses [demucs-onnx](https://pypi.org/project/demucs-onnx/): `load_audio` → `SessionPool.get(model_path)` → `_chunked_separate_single` → `write_audio`, bypassing all Hub download logic.

## Separation quality

`htdemucs_6s` is Meta Demucs v4 (Hybrid Transformer), generally regarded as stronger than Spleeter. The ONNX export is parity-verified against the original PyTorch model (< 1e-3 max abs diff). CPU inference measured on an M-series Mac: ~25 s for a ~4-minute track.

## Switching the language / app name

Two ways to switch between English and Chinese:

- In the app: click the **ZH / EN** button in the top-right corner. The entire interface switches instantly, and the preference is saved.
- From the command line:

```bash
python3 switch_app_name.py --lang zh     # Chinese name: 人声分离器
python3 switch_app_name.py --lang en     # English name: VocalPeel
python3 switch_app_name.py --name MyTool # custom name
```

The script updates `branding.json`, the bundle's display name and its Info.plist, then re-signs the app. `branding.json` also holds version, author and project URLs.

## Project layout

```
.
├── VocalPeel-v2.app       # Apple Silicon build (~347 MB)
├── VocalPeel-v2-x86.app   # Intel build (~351 MB)
├── app.py                 # GUI + ONNX helper launcher
├── onnx_helper.py         # Offline inference helper (JSON events on stdout)
├── style.qss              # stylesheet
├── branding.json          # editable name / author / version / URLs
├── switch_app_name.py     # rename helper
├── make_icon.py           # regenerate the app icon (PIL + iconutil)
├── AppIcon.icns           # app icon
├── onnx_helper/           # packaged helper binary + dylibs (built)
├── onnx_models/           # htdemucs_6s_fp16weights.onnx (130 MB, built)
├── bin/                   # ffmpeg / ffprobe (built)
├── preview.png            # English screenshot
├── preview_zh.png         # Chinese screenshot
└── README_CN.md           # Chinese documentation
```

## Build from source

```bash
python3 -m venv .venv && .venv/bin/activate
pip install PyQt5 onnxruntime numpy soundfile demucs-onnx pyinstaller

# 1) Build the ONNX helper (arm64)
pyinstaller --noconfirm --onedir --name vp_onnx_helper \
  --collect-all onnxruntime --collect-all demucs_onnx \
  --collect-all soundfile --collect-all numpy onnx_helper.py

# 2) Fetch the fp16 model into onnx_models/
python3 - <<'PY'
from demucs_onnx.inference import download_single_model
print(download_single_model("htdemucs_6s", cache_dir="./hf_cache", precision="fp16weights"))
PY
cp hf_cache/models--*/snapshots/*/htdemucs_6s_fp16weights.onnx onnx_models/

# 3) Build the GUI app (absolute paths for --add-data on macOS)
P="$PWD"
pyinstaller --noconfirm --windowed --onedir --name VocalPeel-v2 \
  --icon "$P/AppIcon.icns" --add-data "$P/style.qss:." \
  --add-data "$P/branding.json:." --add-data "$P/onnx_helper:onnx_helper" \
  --add-data "$P/onnx_models:onnx_models" --add-data "$P/bin:bin" app.py

codesign --force --deep --sign - dist/VocalPeel-v2.app
```

For Intel, repeat in an x86_64 Python environment (Rosetta-installed Python works) with `--name VocalPeel-v2-x86` and x86_64 helper binaries.

For development without packaging: `.venv/bin/python app.py`

> Building an older version from source? Check out tag `v1.0.1` (bundled engine) or `v1.0.0` (original, no engine). Their build steps differ — conda-pack engine or an external Spleeter install, plus 2/4/5-stem models.

## Known limitations

- CPU inference only: CoreML fails to compile one operator in the exported graph, so the GPU path is disabled. CPU is still fast (~25 s / 3-min song on M-series).
- The fp16 model produces 4 or 6 stems; the 2/5-stem Spleeter presets from v1 are gone here. If you need them, [download 1.0.1](#which-version-should-i-download).
- Apps are ad-hoc signed and not notarized — first launch requires right-click → Open.
- Bundled ffmpeg/ffprobe are minimal x86_64 binaries; video decoding works via Rosetta on Apple Silicon.

## Credits

- [Meta Demucs](https://github.com/facebookresearch/demucs) — htdemucs_6s model
- [demucs-onnx](https://pypi.org/project/demucs-onnx/) — ONNX export + inference utilities
- [ONNX Runtime](https://onnxruntime.ai/) — cross-platform inference engine
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) — GUI toolkit
- [Deezer Spleeter](https://github.com/deezer/spleeter) — engine used by the 1.0.x builds

Author: [zrmpop](https://github.com/zrmpop) · Project: https://github.com/zrmpop/VocalSeparator

## License

MIT — see [LICENSE](LICENSE). Model weights follow the original Demucs license (CC-BY-NC 4.0).

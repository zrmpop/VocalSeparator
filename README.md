# VocalPeel

[![Platform](https://img.shields.io/badge/platform-macOS-blue)](https://www.apple.com/macos/)
[![Engine](https://img.shields.io/badge/engine-Spleeter-green)](https://github.com/deezer/spleeter)
[![License](https://img.shields.io/badge/license-MIT-orange)](LICENSE)

**VocalPeel** is a native macOS desktop app for separating vocals from music. Drag in audio or video files, choose a 2/4/5-stem model, and export clean stems locally — no upload, no account, no cloud.

[中文说明 (Chinese)](README_CN.md)

![VocalPeel screenshot](preview.png)

## Features

- **Local only** — all processing happens on your Mac; audio files are never uploaded.
- **Drag & drop** — add multiple audio/video files at once (MP3, WAV, M4A, FLAC, AAC, OGG, WMA, AIFF, MP4, MOV, MKV, AVI, WebM, …).
- **Three models** — 2 stems (vocals / accompaniment), 4 stems (+ drums / bass / other), 5 stems (+ piano). All model files are bundled (~416 MB total).
- **Flexible output** — WAV, MP3, FLAC, OGG or M4A.
- **Batch queue** — process a queue with a live overall progress bar, per-file detail and cancel support.
- **Quick preview** — double-click a result to open it with the default player.
- **Bilingual interface** — switch the entire UI between English and Chinese instantly, or rename the app bundle via a script.

## Quick start

1. Pick the right build for your Mac:

   | App | CPU | How to run |
   | --- | --- | --- |
   | `VocalPeel.app` | Apple Silicon (M1/M2/M3/M4) | Native arm64 |
   | `VocalPeel-x86.app` | Intel | Native x86_64 |

   Both are self-contained GUI bundles. If you are unsure, run `uname -m` in Terminal: `arm64` → use `VocalPeel.app`, `x86_64` → use `VocalPeel-x86.app`. A single universal2 build is not possible because PyQt5 ships separate arm64/x86_64 wheels.

2. Double-click to launch. If macOS blocks it, right-click → **Open** (the app is ad-hoc signed, not notarized).
3. On first separation, the app unpacks the built-in engine into your user folder (about 1.8 GB on disk, ~1 minute). No Conda or manual setup needed.
4. Drag files onto the drop area, choose model and format, then click **Start separation**.

Outputs go to `~/Music/VocalPeel` by default and can be changed in the app.

## Model files & automatic download

Models live in a writable user folder so the app works even when installed in `/Applications`:

```
~/Library/Application Support/VocalPeel/models/
```

On first use of a model, VocalPeel will automatically:

1. Copy the bundled model into that folder (fast, offline, no download needed), **or**
2. If the bundled copy is missing, download `2stems.tar.gz` / `4stems.tar.gz` / `5stems.tar.gz` (70–190 MB) from the official [Spleeter v1.4.0 release](https://github.com/deezer/spleeter/releases/tag/v1.4.0) using system `curl` with resumable downloads and SHA-256 verification.

The download progress is shown in the app's progress bar. Spleeter's own Python downloader is intentionally bypassed — it fails behind some TLS/proxy setups.

## Separation engine (built in — no Conda required)

Each app bundles a complete, portable [Spleeter](https://github.com/deezer/spleeter) + TensorFlow environment as a compressed archive (about 460 MB). On the first separation the app extracts it to a writable user folder:

```
~/Library/Application Support/VocalPeel/engine/
```

This is a one-time step (~1.8 GB on disk) with live progress in the app; everything then runs fully offline. You do **not** need to install Conda, Python or Spleeter yourself.

The app resolves the engine in this order:

1. The built-in engine in `~/Library/Application Support/VocalPeel/engine/` (extracted on first use)
2. `SPLEETER_BIN` environment variable (optional override)
3. `spleeter` on `PATH`
4. Common Conda locations (`~/anaconda3/envs/spleeter`, etc.) — kept as a fallback for existing installations

If you already have Spleeter installed elsewhere and want to use it, set the variable before launching:

```bash
launchctl setenv SPLEETER_BIN "$HOME/miniconda3/envs/spleeter/bin/spleeter"
```

> The built-in engine is x86_64 (TensorFlow 1.15). It runs natively on Intel and under Rosetta 2 on Apple Silicon — macOS will offer to install Rosetta if needed. The GUI itself is native for each architecture. The engine was packaged with `conda-pack` rather than PyInstaller to keep TensorFlow's dynamic libraries intact.

## Switching the language / app name

Two ways to switch between English and Chinese:

- In the app: click the **EN / ZH** button in the top-right corner. The entire interface (labels, progress, status messages and dialogs) switches instantly, and the preference is saved.
- From the command line:

```bash
python3 switch_app_name.py --lang zh     # Chinese name: 人声分离器
python3 switch_app_name.py --lang en     # English name: VocalPeel
python3 switch_app_name.py --name MyTool # custom name
```

The script updates `branding.json`, the bundle's display name and its Info.plist, then re-signs the app. `branding.json` also holds version, author and project URLs:

```json
{
  "names": { "zh": "人声分离器", "en": "VocalPeel" },
  "active": "en",
  "version": "1.0.0",
  "author": "zrmpop",
  "url": "https://github.com/zrmpop",
  "repo_url": "https://github.com/zrmpop/VocalSeparator"
}
```

## Project layout

```
.
├── VocalPeel.app          # Apple Silicon build (GUI + models + ffmpeg)
├── VocalPeel-x86.app      # Intel build (GUI + models + ffmpeg)
├── app.py                 # GUI, model preparation and separation queue
├── style.qss              # stylesheet
├── branding.json          # editable name / author / version / URLs
├── switch_app_name.py     # rename helper
├── make_icon.py           # regenerate the app icon (PIL + iconutil)
├── AppIcon.icns           # app icon (usable as --icon for rebuilds)
├── models/                # 2stems, 4stems, 5stems
├── preview.png            # English screenshot
├── preview_zh.png         # Chinese screenshot
├── 启动.command            # source launch script (development)
└── README_CN.md           # Chinese documentation
```

## Build from source

```bash
python3 -m venv .venv
.venv/bin/pip install PyQt5 pyinstaller
.venv/bin/pyinstaller --clean --noconfirm --windowed --onedir \
  --name VocalPeel \
  --osx-bundle-identifier local.tools.VocalSeparator \
  --icon "AppIcon.icns" \
  --add-data "style.qss:." \
  --add-data "branding.json:." \
  --add-data "models:models" \
  --add-data "/path/to/spleeter/resources:spleeter_resources" \
  --add-data "/path/to/ffmpeg:bin" \
  --add-data "/path/to/ffprobe:bin" \
  app.py
```

Build the Intel variant with an x86_64 Python/PyQt5 venv and a different `--name` / bundle identifier. Both builds include the same `models/` and resources.

For development without packaging:

```bash
.venv/bin/python app.py
```

## Models

| Model | Stems | Bundled size |
| --- | --- | --- |
| 2stems | vocals, accompaniment | 76 MB |
| 4stems | vocals, drums, bass, other | 151 MB |
| 5stems | vocals, drums, bass, piano, other | 189 MB |

Models are copied from the app bundle to `~/Library/Application Support/VocalPeel/models/` on first use; if you strip models out of the release, they are downloaded automatically and verified against the official SHA-256 checksums.

## Known limitations

- First run extracts the built-in engine (~1.8 GB on disk) and needs a few moments; Rosetta 2 is required on Apple Silicon.
- The interface is fully bilingual — all labels, progress messages, status texts and dialogs switch between English and Chinese with the **EN / ZH** button.
- Separation quality depends on the source material; Spleeter is not a perfect source separator.

## Credits

- [Deezer Spleeter](https://github.com/deezer/spleeter) — separation models
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) — GUI toolkit
- Inspired by [SpleeterGui](https://github.com/boy1dr/SpleeterGui), [spleeter-web](https://github.com/JeffreyCA/spleeter-web) and [vocal-separate](https://github.com/jianchang512/vocal-separate)

Author: [zrmpop](https://github.com/zrmpop) · Project: https://github.com/zrmpop/VocalSeparator

## License

[MIT](LICENSE)

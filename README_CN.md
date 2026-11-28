# VocalPeel（人声分离器）v2

[![平台](https://img.shields.io/badge/platform-macOS-blue)](https://www.apple.com/macos/)
[![引擎](https://img.shields.io/badge/engine-Demucs%20ONNX-green)](https://github.com/facebookresearch/demucs)
[![许可](https://img.shields.io/badge/license-MIT-orange)](LICENSE)

**VocalPeel v2** 是一个轻量 macOS 本地音轨分离工具：拖入音频或视频，选择 4/6 轨，即可在本机导出干净音轨。完全离线、无需 Conda、无需下载模型、不上传云端。整个 App 约 350 MB（v1 约 920 MB）。**三个版本均保留下载**，请先看下方「选择下载哪个版本」。

[English README](README.md)

![界面截图](preview_zh.png)

## 选择下载哪个版本？

[Releases 页面](https://github.com/zrmpop/VocalSeparator/releases) 上保留三个版本，与三个 git tag 一一对应：**2.0.0（推荐）**、**1.0.1（旧版 Spleeter，内置引擎）**、**1.0.0（最初发布版，历史归档）**。

| | **v2.0.0（推荐）** | **v1.0.1（旧版）** |
| --- | --- | --- |
| 分离引擎 | Demucs `htdemucs_6s`（ONNX Runtime） | Deezer Spleeter（TensorFlow 1.15，conda-pack） |
| 安装包体积 | 189–224 MB | 913–929 MB |
| 首次启动 | 直接使用，无需解压 | 解压约 1.8 GB 引擎（约 1 分钟） |
| Apple Silicon | 全原生，无需 Rosetta | 界面原生，引擎需 Rosetta 2 |
| 分离轨数 | 4 轨（人声/鼓/贝斯/其他）或 6 轨（+吉他/钢琴） | 2 轨（人声/伴奏）、4 轨、5 轨（+钢琴） |
| 分离质量 | 更强（Demucs v4） | Spleeter 基线 |
| 速度（3–4 分钟歌曲） | CPU 约 25–40 秒 | 较慢，且首次需解压 |
| 离线 | 是，引擎与模型均内置 | 是，引擎与模型均内置 |
| Release 页面 | [v2.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v2.0.0) | [v1.0.1](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.1) |
| 源码 tag | `v2.0.0` | `v1.0.1` |

**只有以下情况才选 1.0.1**：需要现成的「人声 + 伴奏」两轨（做伴奏/K 歌最直接）、需要 5 轨钢琴预设，或结果必须与 Spleeter 保持一致。其他情况一律选 v2。

### 1.0.0 —— 最初发布版（历史归档）

[**v1.0.0**](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.0) 是最早的一版：内置 2/4/5 轨模型（约 417 MB），但**不含分离引擎**，必须自行安装 Conda + Spleeter 并用 `SPLEETER_BIN` 指定路径。安装包约 410 MB。仅用于归档与复现，**不建议日常使用**，请用 1.0.1 或 2.0.0。源码：tag `v1.0.0`（`341b530`）。

### 下载清单

安装包体积：v2 189–224 MB · 1.0.1 913–929 MB · 1.0.0 409–417 MB。先确认芯片（终端 `uname -m`：`arm64` → Apple Silicon，`x86_64` → Intel），再选格式，推荐 DMG。

| 版本 | 适用 Mac | DMG（推荐） | ZIP |
| --- | --- | --- | --- |
| **v2.0.0** | Apple Silicon（arm64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-arm64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-arm64.zip) |
| **v2.0.0** | Intel（x86_64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-x86_64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v2.0.0/VocalPeel-v2-macOS-x86_64.zip) |
| **v1.0.1** | Apple Silicon（arm64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-arm64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-arm64.zip) |
| **v1.0.1** | Intel（x86_64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-x86_64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.1/VocalPeel-macOS-x86_64.zip) |
| **v1.0.0**（归档） | Apple Silicon（arm64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-arm64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-arm64.zip) |
| **v1.0.0**（归档） | Intel（x86_64） | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-x86_64.dmg) | [下载](https://github.com/zrmpop/VocalSeparator/releases/download/v1.0.0/VocalPeel-1.0.0-macOS-x86_64.zip) |

> 1.0.0 的包**不含分离引擎**（见上文说明）。所有包均为 ad-hoc 签名；首次启动如被系统拦截，右键 → 打开。

### 各版本源码

**无需另建仓库** —— 每个 Release 都有对应的 git tag，可直接下载源码压缩包：

| Tag | Release | 内容 |
| --- | --- | --- |
| [`v2.0.0`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v2.0.0.zip) | [2.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v2.0.0) | 当前 ONNX/Demucs 源码（即本文档） |
| [`v1.0.1`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v1.0.1.zip) | [1.0.1](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.1) | 内置引擎的最终 Spleeter 源码 |
| [`v1.0.0`](https://github.com/zrmpop/VocalSeparator/archive/refs/tags/v1.0.0.zip) | [1.0.0](https://github.com/zrmpop/VocalSeparator/releases/tag/v1.0.0) | 最初发布版源码（未内置引擎） |

## 功能特点

- **真正零配置**：ONNX Runtime 引擎与 fp16 模型全部内置；无需 Conda、Apple Silicon 无需 Rosetta、首次启动无需解压、全程不联网。
- **纯本地处理**：音频文件不会离开本机。
- **拖拽批量添加**：支持 MP3、WAV、M4A、FLAC、AAC、OGG、WMA、AIFF、MP4、MOV、MKV、AVI、WebM 等格式，可一次选多个文件。
- **两种模型**：4 轨（人声/鼓/贝斯/其他）、6 轨（另含吉他/钢琴），基于 Meta Demucs htdemucs_6s 的 ONNX 导出版。
- **多种输出格式**：WAV、MP3、FLAC、OGG、M4A。
- **批量队列**：总进度条、单文件日志、支持取消。
- **快速试听**：双击结果列表中的条目即可用系统默认播放器打开。
- **中英双语**：一键切换整个界面语言，也可用脚本修改 App 包名。

## 快速开始

1. 从上文「下载清单」取得安装包，再按芯片选择：

   | App | 适用 CPU | 运行方式 |
   | --- | --- | --- |
   | `VocalPeel-v2.app` | Apple Silicon（M1/M2/M3/M4） | 原生 arm64 |
   | `VocalPeel-v2-x86.app` | Intel | 原生 x86_64 |

   不确定的话在终端执行 `uname -m`：`arm64` 选第一个，`x86_64` 选第二个。因为 PyQt5 与 ONNX Runtime 按架构分发，必须打两个包。

2. 双击启动；如被系统拦截，右键 → 打开（应用为本地 ad-hoc 签名，未公证）。
3. 把文件拖进窗口，选择 4/6 轨和输出格式，点击“开始分离”。没有任何准备步骤，开箱即用。
4. 一首 3–4 分钟的歌在 Apple Silicon CPU 上约 25–40 秒（Intel 相近，无需 Rosetta）。

输出默认保存到 `~/Music/VocalPeel`，可在界面中更改。

## 为什么体积这么小

v1 内置了完整 TensorFlow conda 环境（解压后约 1.8 GB，每个 App 约 920 MB）。v2 改为：

- **ONNX Runtime**：只保留推理能力，约 50 MB，原生 arm64/x86_64，去掉整套训练框架。
- **fp16 权重**：htdemucs_6s 模型从 fp32 的 316 MB 降到 130 MB，质量差异可忽略。
- **内置而非下载**：模型直接放在 App bundle 内，helper 读取内置路径，完全离线（已用 `HF_HUB_OFFLINE=1` 验证），不向用户目录写任何文件。
- **极小的 ffmpeg**：290 KB ffmpeg + 190 KB ffprobe，用于视频/M4A 输入输出。

推理流程使用 [demucs-onnx](https://pypi.org/project/demucs-onnx/)：`load_audio` → `SessionPool.get(model_path)` → `_chunked_separate_single` → `write_audio`，完全绕开 HuggingFace 下载逻辑。

## 分离质量

`htdemucs_6s` 是 Meta Demucs v4（Hybrid Transformer），普遍认为效果强于 Spleeter。ONNX 导出版经过与原始 PyTorch 模型的一致性验证（最大绝对误差 < 1e-3）。M 系列 Mac CPU 实测：约 4 分钟的歌曲耗时约 25 秒。

## 切换语言与名称

两种方式在中英文之间切换：

- 在 App 内：点击右上角 **ZH / EN** 按钮，整个界面即时切换，偏好会被保存。
- 命令行：

```bash
python3 switch_app_name.py --lang zh     # 中文名：人声分离器
python3 switch_app_name.py --lang en     # 英文名：VocalPeel
python3 switch_app_name.py --name MyTool # 自定义名称
```

脚本会更新 `branding.json`、App 显示名称与 Info.plist，并重新签名。`branding.json` 同时管理版本、作者与项目地址。

## 目录结构

```
.
├── VocalPeel-v2.app       # Apple Silicon 版（约 347 MB）
├── VocalPeel-v2-x86.app   # Intel 版（约 351 MB）
├── app.py                 # GUI + ONNX helper 启动器
├── onnx_helper.py         # 离线推理 helper（stdout 输出 JSON 事件）
├── style.qss              # 样式表
├── branding.json          # 名称 / 作者 / 版本 / 地址
├── switch_app_name.py     # 改名脚本
├── make_icon.py           # 重新生成图标（PIL + iconutil）
├── AppIcon.icns           # App 图标
├── onnx_helper/           # 打包好的 helper 二进制与依赖（构建产物）
├── onnx_models/           # htdemucs_6s_fp16weights.onnx（130 MB，构建产物）
├── bin/                   # ffmpeg / ffprobe（构建产物）
├── preview.png            # 英文截图
├── preview_zh.png         # 中文截图
└── README.md              # 英文文档
```

## 从源码构建

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install PyQt5 onnxruntime numpy soundfile demucs-onnx pyinstaller

# 1) 打包 ONNX helper（arm64）
pyinstaller --noconfirm --onedir --name vp_onnx_helper \
  --collect-all onnxruntime --collect-all demucs_onnx \
  --collect-all soundfile --collect-all numpy onnx_helper.py

# 2) 下载 fp16 模型到 onnx_models/
python3 - <<'PY'
from demucs_onnx.inference import download_single_model
print(download_single_model("htdemucs_6s", cache_dir="./hf_cache", precision="fp16weights"))
PY
cp hf_cache/models--*/snapshots/*/htdemucs_6s_fp16weights.onnx onnx_models/

# 3) 打包 GUI App（macOS 下 --add-data 请用绝对路径）
P="$PWD"
pyinstaller --noconfirm --windowed --onedir --name VocalPeel-v2 \
  --icon "$P/AppIcon.icns" --add-data "$P/style.qss:." \
  --add-data "$P/branding.json:." --add-data "$P/onnx_helper:onnx_helper" \
  --add-data "$P/onnx_models:onnx_models" --add-data "$P/bin:bin" app.py

codesign --force --deep --sign - dist/VocalPeel-v2.app
```

Intel 版在 x86_64 Python 环境中重复以上步骤（可用 Rosetta 下安装的 Python），使用 `--name VocalPeel-v2-x86` 与 x86_64 的 helper 二进制。

开发模式直接运行：`.venv/bin/python app.py`

> 想从源码构建旧版？切到 `v1.0.1` tag（内置引擎）或 `v1.0.0` tag（初版、无引擎），构建流程不同：conda-pack 引擎或外部 Spleeter 安装，加 2/4/5 轨模型。

## 已知限制

- 仅 CPU 推理：CoreML 在导出图的一个算子上编译失败，因此禁用 GPU 路径；CPU 速度仍然可观（M 系列约 25 秒/3 分钟歌曲）。
- fp16 模型只提供 4 轨或 6 轨；v1 的 Spleeter 2/5 轨预设已移除。需要的话请见上文「选择下载哪个版本」下载 1.0.1。
- App 为 ad-hoc 签名、未公证，首次运行需右键 → 打开。
- 内置 ffmpeg/ffprobe 是精简的 x86_64 二进制，Apple Silicon 上通过 Rosetta 处理视频。

## 致谢

- [Meta Demucs](https://github.com/facebookresearch/demucs) — htdemucs_6s 模型
- [demucs-onnx](https://pypi.org/project/demucs-onnx/) — ONNX 导出与推理工具
- [ONNX Runtime](https://onnxruntime.ai/) — 跨平台推理引擎
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) — GUI 框架
- [Deezer Spleeter](https://github.com/deezer/spleeter) — 1.0.x 版本所用引擎

作者：[zrmpop](https://github.com/zrmpop) · 项目：https://github.com/zrmpop/VocalSeparator

## 许可

MIT — 见 [LICENSE](LICENSE)。模型权重遵循 Demucs 原始许可（CC-BY-NC 4.0）。

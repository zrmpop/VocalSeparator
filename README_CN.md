# VocalPeel（人声分离器）

[![平台](https://img.shields.io/badge/platform-macOS-blue)](https://www.apple.com/macos/)
[![引擎](https://img.shields.io/badge/engine-Spleeter-green)](https://github.com/deezer/spleeter)
[![许可](https://img.shields.io/badge/license-MIT-orange)](LICENSE)

**VocalPeel** 是一个 macOS 本地人声分离工具：拖入音频或视频，选择 2/4/5 轨模型，即可在本机导出人声与伴奏等音轨。文件不上传云端，无需注册账号。

[English README](README.md)

![界面截图](preview_zh.png)

## 功能特点

- **纯本地处理**：音频文件不会离开本机。
- **拖拽批量添加**：支持 MP3、WAV、M4A、FLAC、AAC、OGG、WMA、AIFF、MP4、MOV、MKV、AVI、WebM 等格式，可一次选多个文件。
- **三种模型**：2 轨（人声/伴奏）、4 轨（+鼓/贝斯/其他）、5 轨（+钢琴）；模型文件已内置（共约 416MB）。
- **多种输出格式**：WAV、MP3、FLAC、OGG、M4A。
- **批量队列**：带总进度条、单文件进度估算和取消按钮。
- **快速试听**：双击结果列表中的条目即可用系统默认播放器打开。
- **名称可切换**：一键在 **VocalPeel** 与 **人声分离器** 之间切换，也可用脚本修改 App 包名。

## 快速开始

1. 按芯片选择对应版本：

   | App | 适用 CPU | 运行方式 |
   | --- | --- | --- |
   | `VocalPeel.app` | Apple Silicon（M1/M2/M3/M4） | 原生 arm64 |
   | `VocalPeel-x86.app` | Intel | 原生 x86_64 |

   不确定的话在终端执行 `uname -m`：`arm64` 选 `VocalPeel.app`，`x86_64` 选 `VocalPeel-x86.app`。因为 PyQt5 只提供独立的 arm64 / x86_64 版本，无法做成一个通用二进制。

2. 双击启动；如被系统拦截，右键 → 打开（应用为本地 ad-hoc 签名，未公证）。
3. 首次分离时会自动把内置引擎解压到用户目录（磁盘约 1.8GB，约 1 分钟），无需安装 Conda 或手动配置。
4. 把文件拖进窗口，选择模型与输出格式，点击“开始分离”。

默认输出到 `~/Music/VocalPeel`，可在界面里更改。

## 模型文件与自动下载

模型放在用户可写目录，即便 App 装在 `/Applications` 也能正常工作：

```
~/Library/Application Support/VocalPeel/models/
```

首次使用某个模型时会自动准备：

1. 优先把 App 内置的模型复制到上面的目录（离线、无需下载），或者
2. 如果 App 里没有内置模型，就用系统 `curl` 从 [Spleeter v1.4.0 官方发布页](https://github.com/deezer/spleeter/releases/tag/v1.4.0)下载 `2stems.tar.gz` / `4stems.tar.gz` / `5stems.tar.gz`（70–190MB），支持断点续传并校验 SHA-256。

下载进度会显示在界面进度条上。程序特意绕开了 Spleeter 自带的 Python 下载器——它在某些代理/TLS 环境下会失败。

## 分离引擎（内置，无需 Conda）

每个 App 都带有一份完整的可移植 [Spleeter](https://github.com/deezer/spleeter) + TensorFlow 环境（压缩后约 460MB）。首次分离时会解压到用户可写目录：

```
~/Library/Application Support/VocalPeel/engine/
```

这是一次性步骤（磁盘约 1.8GB），进度会显示在界面上，之后全程离线运行。**无需自行安装 Conda、Python 或 Spleeter。**

程序按以下顺序使用引擎：

1. 用户目录中的内置引擎（首次使用时解压）
2. 环境变量 `SPLEETER_BIN`（可选覆盖）
3. `PATH` 中的 `spleeter`
4. 常见 Conda 目录（`~/anaconda3/envs/spleeter` 等），作为已有安装的兜底

如果本机已有 Spleeter 且想改用它，可在启动前设置：

```bash
launchctl setenv SPLEETER_BIN "$HOME/miniconda3/envs/spleeter/bin/spleeter"
```

> 内置引擎为 x86_64（TensorFlow 1.15）：Intel Mac 原生运行，Apple Silicon 通过 Rosetta 2 运行（系统会提示安装）。界面本身是各架构原生版本。引擎采用 `conda-pack` 打包而非 PyInstaller，以保留 TensorFlow 动态库的原始布局。

## 切换应用名称

两种方式：

- 界面右上角点击 **中 / EN** 按钮（选择会保存在本机）。
- 命令行执行：

```bash
python3 switch_app_name.py --lang zh     # 人声分离器
python3 switch_app_name.py --lang en     # VocalPeel
python3 switch_app_name.py --name 我的工具 # 自定义名称
```

脚本会更新 `branding.json`、App 显示名和 Info.plist，并重新签名。`branding.json` 同时管理版本、作者与链接：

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

## 目录结构

```
.
├── VocalPeel.app          # Apple Silicon 版本（界面 + 模型 + ffmpeg）
├── VocalPeel-x86.app      # Intel 版本（界面 + 模型 + ffmpeg）
├── app.py                 # 界面、模型准备与分离队列
├── style.qss              # 样式表
├── branding.json          # 名称 / 作者 / 版本 / 链接配置
├── switch_app_name.py     # 改名脚本
├── make_icon.py           # 重新生成 App 图标（PIL + iconutil）
├── AppIcon.icns           # App 图标（重新打包时可直接作为 --icon）
├── models/                # 2stems、4stems、5stems
├── preview.png            # 英文界面截图
├── preview_zh.png         # 中文界面截图
├── 启动.command            # 源码启动脚本（开发用）
└── README.md              # English README
```

## 从源码构建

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

用 x86_64 的 Python/PyQt5 虚拟环境、换一个 `--name` 和 bundle identifier 即可构建 Intel 版本；两个版本包含相同的模型和资源。

开发调试时可直接运行：

```bash
.venv/bin/python app.py
```

## 模型

| 模型 | 分离轨 | 内置大小 |
| --- | --- | --- |
| 2stems | 人声、伴奏 | 76 MB |
| 4stems | 人声、鼓、贝斯、其他 | 151 MB |
| 5stems | 人声、鼓、贝斯、钢琴、其他 | 189 MB |

首次使用时会把模型从 App 复制到 `~/Library/Application Support/VocalPeel/models/`；如果发布包里去掉了模型，也会自动下载并按官方 SHA-256 校验。

## 已知限制

- 首次运行需解压内置引擎（磁盘约 1.8GB），Apple Silicon 需要 Rosetta 2。
- 界面主体为中文；切到英文后窗口标题、副标题、关于窗口和按钮会变英文，详细控件标签仍为中文。
- 分离效果取决于源音频质量，Spleeter 并非完美的音源分离器。

## 致谢

- [Deezer Spleeter](https://github.com/deezer/spleeter)：分离模型
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/)：界面框架
- 参考项目：[SpleeterGui](https://github.com/boy1dr/SpleeterGui)、[spleeter-web](https://github.com/JeffreyCA/spleeter-web)、[vocal-separate](https://github.com/jianchang512/vocal-separate)

作者：[zrmpop](https://github.com/zrmpop) · 项目地址：https://github.com/zrmpop/VocalSeparator

## 许可

[MIT](LICENSE)

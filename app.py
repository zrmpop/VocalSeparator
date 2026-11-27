#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""macOS 人声分离器：基于 ONNX / Demucs 的轻量本地图形界面工具（v2）。"""

import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import time
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import Qt, QSettings, QThread, QTimer, QUrl, pyqtSignal
from PyQt5.QtGui import (
    QColor,
    QDesktopServices,
    QDragEnterEvent,
    QDropEvent,
    QFont,
    QIcon,
    QPainter,
    QPen,
    QPixmap,
)
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

FROZEN = getattr(sys, "frozen", False)
if FROZEN:
    # PyInstaller 生成的 .app：可执行在 Contents/MacOS，资源在 Contents/Resources
    APP_ROOT = Path(sys.executable).resolve().parent.parent
    RESOURCE_DIR = APP_ROOT / "Resources"
else:
    APP_ROOT = Path(__file__).resolve().parent
    RESOURCE_DIR = APP_ROOT

BASE_DIR = RESOURCE_DIR
# v2：ONNX helper 与 fp16 模型直接内置在 App Resources，无需解压到用户目录、无需联网。
APP_SUPPORT_DIR = Path.home() / "Library" / "Application Support" / "VocalPeel"
OUTPUT_DIR = Path.home() / "Music" / "VocalPeel" if FROZEN else APP_ROOT / "outputs"

ONNX_HELPER_DIR = RESOURCE_DIR / "onnx_helper"
ONNX_HELPER_BIN = ONNX_HELPER_DIR / "vp_onnx_helper"
ONNX_MODELS_DIR = RESOURCE_DIR / "onnx_models"
ONNX_MODEL_FILE = ONNX_MODELS_DIR / "htdemucs_6s_fp16weights.onnx"
FFMPEG_BIN = RESOURCE_DIR / "bin" / "ffmpeg"

# 品牌配置：同目录下的 branding.json 可改中英文名、作者、版本与默认语言。
# 打包后优先读取 App 同级目录的 branding.json，其次读取内置副本。
DEFAULT_BRANDING = {
    "names": {"zh": "人声分离器", "en": "VocalPeel"},
    "active": "en",
    "version": "1.0.0",
    "author": "zrmpop",
    "url": "https://github.com/zrmpop",
    "repo_url": "https://github.com/zrmpop/VocalSeparator",
}


def load_branding() -> dict:
    roots = [APP_ROOT] if not FROZEN else [APP_ROOT.parent.parent, RESOURCE_DIR]
    for root in roots:
        path = root / "branding.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("names"), dict):
                merged = dict(DEFAULT_BRANDING)
                merged.update(data)
                merged["names"] = dict(DEFAULT_BRANDING["names"], **data["names"])
                return merged
        except (OSError, ValueError, TypeError):
            continue
    return dict(DEFAULT_BRANDING)


BRANDING = load_branding()
APP_VERSION = str(BRANDING.get("version", "1.0.0"))
APP_AUTHOR = str(BRANDING.get("author", "zrmpop"))
APP_URL = str(BRANDING.get("url", "https://github.com/zrmpop"))
REPO_URL = str(BRANDING.get("repo_url", APP_URL))


def brand_name(lang=None) -> str:
    lang = lang or BRANDING.get("active", "en")
    names = BRANDING["names"]
    return str(names.get(lang, names.get("en", "VocalPeel")))

def onnx_ready() -> bool:
    """v2：内置 ONNX helper 与模型是否就绪（随 App 分发，开箱即用）。"""
    return ONNX_HELPER_BIN.exists() and ONNX_MODEL_FILE.exists()

# 完整双语文案表：zh / en。tr() 根据当前界面语言返回对应文本。
STRINGS = {
    "app.subtitle": ("本地分离人声与伴奏，文件不上传云端", "Local vocal separation — files never leave your Mac"),
    "drop.title": ("拖入音频或视频文件，或点击选择", "Drop audio or video files here, or click to browse"),
    "drop.hint": ("支持 MP3 / WAV / M4A / FLAC / MP4 / MOV 等格式，可多选", "Supports MP3 / WAV / M4A / FLAC / MP4 / MOV and more — multiple files allowed"),
    "about.window": ("关于 {name}", "About {name}"),
    "about.version": ("版本 {version}    ·    本地音频分离工具", "Version {version}    ·    Local audio stem separator"),
    "about.author": ("作者：{author}", "Author: {author}"),
    "about.note": (
        "基于 Meta Demucs / ONNX 轻量引擎，内置 fp16 模型，支持 4/6 轨分离。\n无需联网、无需 conda，所有处理均在本机完成。",
        "Powered by Meta Demucs via lightweight ONNX Runtime. Built-in fp16 model, 4/6 stems.\nNo network or conda needed — everything runs locally on your Mac.",
    ),
    "header.model_tip": ("ONNX 引擎与模型已内置，开箱即用 / Ready to use — engine and model are bundled"),
    "header.lang_tip": ("切换语言 / Switch language", "Switch language / 切换语言"),
    "ui.about": ("关于", "About"),
    "ui.queue": ("待处理文件", "Input files"),
    "ui.files_count": ("{n} 个文件", "{n} file(s)"),
    "ui.clear": ("清空", "Clear"),
    "ui.model": ("分离模型", "Separation model"),
    "ui.model_tip": ("4 轨：人声/鼓/贝斯/其他；6 轨另含吉他/钢琴（模型已内置）", "4 stems: vocals/drums/bass/other; 6 adds guitar & piano (model bundled)"),
    "ui.format": ("输出格式", "Output format"),
    "ui.output_dir": ("输出目录", "Output folder"),
    "ui.change": ("更改…", "Change…"),
    "ui.start": ("开始分离", "Start separation"),
    "ui.cancel": ("取消", "Cancel"),
    "ui.results": ("分离结果", "Results"),
    "ui.open_folder": ("打开输出目录", "Open output folder"),
    "log.placeholder": ("处理日志将在这里显示", "Processing log will appear here"),
    "progress.total": ("总进度 %p%", "Overall %p%"),
    "progress.preparing": ("准备模型 %p%", "Preparing model %p%"),
    "progress.separating": ("分离中 %p%", "Separating %p%"),
    "detail.separating": ("正在进行 ONNX 推理…", "Running ONNX inference…"),
    "detail.writing": ("正在写出分离结果…", "Writing separated stems…"),
    "status.ready": ("就绪", "Ready"),
    "status.selected": ("已选择 {n} 个文件，点击“开始分离”", "{n} file(s) selected — click “Start separation”"),
    "status.preparing": ("正在准备模型…", "Preparing model…"),
    "status.checking": ("模型状态 · 检查中", "Model status · Checking"),
    "status.cancelling": ("正在取消，请稍候…", "Cancelling, please wait…"),
    "status.separating": ("正在分离：{name}", "Separating: {name}"),
    "status.file_done": ("已完成 {a}/{b}，双击结果可试听", "Finished {a}/{b} — double-click a result to preview"),
    "status.failed": ("处理失败，详情见日志", "Processing failed — see the log for details"),
    "status.cancelled": ("已取消", "Cancelled"),
    "status.all_done": ("全部完成，共生成 {n} 个音频文件", "All done — {n} audio file(s) generated"),
    "status.no_output": ("处理结束，未生成音频文件", "Finished, but no audio files were generated"),
    "detail.preparing": ("正在准备 {key} 模型…", "Preparing the {key} model…"),
    "detail.preparing_pct": ("正在准备 {key} 模型 · {pct}%", "Preparing the {key} model · {pct}%"),
    "detail.current": ("当前文件约 {pct}%    ·    已用 {secs} 秒    ·    第 {i}/{total} 个", "Current file ~{pct}%    ·    {secs}s elapsed    ·    file {i}/{total}"),
    "detail.loading": ("正在加载模型与音频…", "Loading model and audio…"),
    "detail.file_done": ("第 {i}/{total} 个文件已完成", "File {i}/{total} finished"),
    "detail.file_failed": ("第 {i}/{total} 个文件处理失败", "File {i}/{total} failed"),
    "detail.cancelled": ("任务已取消", "Task cancelled"),
    "detail.completed": ("完成 {done}/{total} 个文件", "Completed {done}/{total} file(s)"),
    "model.ready": ("模型状态 · 已就绪", "Model status · Ready"),
    "model.auto": ("模型状态 · 首次使用将自动准备", "Model status · Prepared on first use"),
    "model.preparing": ("模型状态 · 准备中", "Model status · Preparing"),
    "model.prepared": ("模型状态 · 准备完成", "Model status · Ready to use"),
    "row.separating": ("分离中…", "Separating…"),
    "row.done": ("完成", "Done"),
    "row.failed": ("失败", "Failed"),
    "dlg.notice": ("提示", "Notice"),
    "dlg.no_files": ("请先添加需要分离的音频或视频文件。", "Please add audio or video files first."),
    "dlg.mkdir_failed": ("无法创建输出目录", "Cannot create output folder"),
    "dlg.select_files": ("选择音频或视频文件", "Select audio or video files"),
    "dlg.media_files": ("媒体文件 ({patterns})", "Media files ({patterns})"),
    "dlg.select_output": ("选择输出目录", "Select output folder"),
    "dlg.no_output": ("输出目录尚不存在。", "The output folder does not exist."),
    "dlg.quit_title": ("仍在分离", "Separation in progress"),
    "dlg.quit_text": ("任务尚未完成，确定退出吗？", "The task is not finished yet. Quit anyway?"),
    "log.error": ("[错误] {message}", "[Error] {message}"),
    "worker.spleeter_missing": ("找不到 Spleeter 环境或模型配置文件，请检查安装。", "Spleeter environment or model config not found. Please check the installation."),
    "worker.engine_failed": ("内置分离引擎准备失败", "Failed to prepare the built-in separation engine"),
    "worker.model_failed": ("模型准备失败", "Failed to prepare the model"),
    "worker.mkdir_failed": ("无法创建输出目录：{exc}", "Cannot create output folder: {exc}"),
    "worker.process_failed": ("分离进程异常退出", "Separation process exited unexpectedly"),
    "worker.no_outputs": ("分离结束但未找到输出文件", "Separation finished but no output files were found"),
    "engine.extracting": ("首次使用，正在解压内置分离引擎（{size}）…", "First run: extracting the built-in engine ({size})…"),
    "engine.extract_failed": ("解压内置引擎失败：{exc}", "Failed to extract the built-in engine: {exc}"),
    "engine.ready_log": ("内置分离引擎已就绪", "Built-in separation engine is ready"),
    "engine.missing": ("未找到分离引擎，请安装 Spleeter 或重新下载完整安装包。", "No separation engine found. Install Spleeter or re-download the full installer."),
    "detail.preparing_engine": ("正在准备内置分离引擎…", "Preparing the built-in separation engine…"),
    "detail.preparing_engine_pct": ("正在解压内置分离引擎… {pct}%", "Extracting the built-in engine… {pct}%"),
    "model.mkdir_failed": ("无法创建模型目录：{exc}", "Cannot create model folder: {exc}"),
    "model.copy_failed": ("复制内置模型失败：{exc}", "Failed to copy the bundled model: {exc}"),
    "model.size_unknown": ("约 70–190MB", "about 70–190 MB"),
    "model.downloading": ("模型 {key} 缺失，正在下载（{size}）…", "Model {key} is missing; downloading ({size})…"),
    "model.curl_failed": ("无法启动下载：{exc}", "Cannot start download: {exc}"),
    "model.resume": ("下载中断，正在续传（第 {n} 次）…", "Download interrupted; resuming (attempt {n})…"),
    "model.file_missing": ("下载文件不存在", "Downloaded file not found"),
    "model.checksum_retry": ("校验未通过，正在重新下载…", "Checksum mismatch; downloading again…"),
    "model.checksum_failed": ("模型校验失败，请重新尝试", "Model verification failed. Please try again."),
    "model.download_failed": ("下载失败：{error}", "Download failed: {error}"),
    "model.extracting": ("模型 {key} 下载完成，正在校验并解压…", "Model {key} downloaded; verifying and extracting…"),
    "model.extract_failed": ("解压模型失败：{exc}", "Failed to extract the model: {exc}"),
    "model.ready_log": ("模型 {key} 已就绪", "Model {key} is ready"),
}

MODEL_LABELS = {
    "4stems": ("4 轨：人声 / 鼓 / 贝斯 / 其他", "4 stems: vocals / drums / bass / other"),
    "6stems": ("6 轨：+ 吉他 / 钢琴", "6 stems: + guitar / piano"),
}

STEM_NAMES = {
    "vocals": ("人声", "Vocals"),
    "accompaniment": ("伴奏", "Accompaniment"),
    "drums": ("鼓", "Drums"),
    "bass": ("贝斯", "Bass"),
    "piano": ("钢琴", "Piano"),
    "guitar": ("吉他", "Guitar"),
    "other": ("其他", "Other"),
}

CURRENT_LANG = BRANDING.get("active", "en")


def tr(text_key: str, lang: str = None, **kwargs) -> str:
    """按当前界面语言返回文案；kwargs 用于格式化占位符。"""
    pair = STRINGS.get(text_key)
    if not pair:
        return text_key
    text = pair[0] if (lang or CURRENT_LANG) == "zh" else pair[1]
    return text.format(**kwargs) if kwargs else text


def localized(pair, lang=None) -> str:
    return pair[0] if (lang or CURRENT_LANG) == "zh" else pair[1]


def stem_name(stem: str, lang=None) -> str:
    pair = STEM_NAMES.get(stem)
    return localized(pair, lang) if pair else stem


MODELS = {
    "4stems": {"six": False, "stems": ("vocals", "drums", "bass", "other")},
    "6stems": {"six": True, "stems": ("vocals", "drums", "bass", "other", "guitar", "piano")},
}

CODECS = ("wav", "mp3", "flac", "ogg", "m4a")
MEDIA_EXTS = {
    ".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".wma", ".aiff", ".aif",
    ".mp4", ".mov", ".mkv", ".avi", ".mpeg", ".mpg", ".webm", ".m4v",
}

NOISY_PREFIXES = (
    "Error in sitecustomize",
    "AttributeError: dlsym",
    "WARNING:tensorflow:",
)


def is_noisy(line: str) -> bool:
    """过滤与分离结果无关的 TensorFlow/Rosetta 提示。"""
    if line.startswith(NOISY_PREFIXES):
        return True
    return len(line) > 10 and line[:4].isdigit() and line[4] == "-" and line[7] == "-"


def human_size(num_bytes: int) -> str:
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def model_ready(model_key: str) -> bool:
    """v2：模型随 App 内置，始终就绪。"""
    return onnx_ready()


def estimate_seconds(path: Path, model_key: str) -> float:
    """读取媒体时长并估算分离耗时，仅用于进度条推进。"""
    duration = 30.0
    ffprobe = RESOURCE_DIR / "bin" / "ffprobe"
    if ffprobe.exists():
        try:
            result = subprocess.run(
                [
                    str(ffprobe), "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=8,
            )
            value = float(result.stdout.strip())
            if value > 0:
                duration = value
        except (ValueError, subprocess.SubprocessError):
            pass
    # ONNX CPU 推理：一首 3-4 分钟的歌约 25-40 秒。
    factor = 0.16
    return max(8.0, duration * factor + 5.0)


def make_app_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QColor("#2F6FED"))
    painter.setPen(Qt.NoPen)
    painter.drawRoundedRect(2, 2, 60, 60, 14, 14)
    painter.setPen(QPen(QColor("#FFFFFF"), 4, Qt.SolidLine, Qt.RoundCap))
    bars = [(14, 32, 8), (24, 20, 42), (34, 27, 30), (44, 16, 46), (54, 24, 24)]
    for x, top, height in bars:
        painter.drawLine(x, top, x, top + height)
    painter.end()
    return QIcon(pixmap)


class SeparationWorker(QThread):
    file_started = pyqtSignal(int, str)
    file_finished = pyqtSignal(int, object)
    file_failed = pyqtSignal(int, str)
    log_line = pyqtSignal(str)
    all_finished = pyqtSignal()
    model_preparing = pyqtSignal(str)
    model_progress = pyqtSignal(str, int)

    def __init__(self, files, model_key, codec, output_dir):
        super().__init__()
        self.files = list(files)
        self.model_key = model_key
        self.codec = codec
        self.output_dir = Path(output_dir)
        self._process = None
        self._stopping = False

    def run(self):
        """v2：调用内置 ONNX helper（完全离线），逐行解析 JSON 事件。"""
        if not onnx_ready():
            self.file_failed.emit(-1, tr("worker.engine_failed"))
            self.all_finished.emit()
            return

        model = MODELS[self.model_key]
        env = os.environ.copy()
        env["HF_HUB_OFFLINE"] = "1"

        for index, source in enumerate(self.files):
            if self._stopping:
                break
            self.file_started.emit(index, source.name)
            stamp = datetime.now().strftime("%m%d_%H%M%S")
            job_dir = self.output_dir / f"{source.stem}_{stamp}_{index + 1}"
            try:
                job_dir.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                self.file_failed.emit(index, tr("worker.mkdir_failed", exc=exc))
                continue

            cfg = {
                "input": str(source),
                "out": str(job_dir),
                "workdir": str(job_dir),
                "model_path": str(ONNX_MODEL_FILE),
                "codec": self.codec,
                "six": model["six"],
                "ffmpeg": str(FFMPEG_BIN),
            }
            command = [str(ONNX_HELPER_BIN), json.dumps(cfg, ensure_ascii=False)]
            error_message = ""
            done_files = []
            try:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                    cwd=str(BASE_DIR),
                    start_new_session=True,
                )
                self._process = process
                assert process.stdout is not None
                for raw_line in process.stdout:
                    if self._stopping:
                        break
                    line = raw_line.strip()
                    if not line:
                        continue
                    try:
                        event = json.loads(line)
                    except ValueError:
                        if not is_noisy(line):
                            self.log_line.emit(line)
                        continue
                    kind = event.get("event")
                    if kind == "loaded":
                        self.log_line.emit("ONNX model loaded · " + ", ".join(event.get("stems", [])))
                    elif kind == "separated":
                        self.log_line.emit("Inference finished in %s s" % event.get("seconds", "?"))
                        self.model_progress.emit(self.model_key, 85)
                    elif kind == "written":
                        self.log_line.emit("Wrote " + Path(event.get("path", "")).name)
                        self.model_progress.emit(self.model_key, 90 + min(9, len(event.get("path", "")) // 20))
                    elif kind == "error":
                        error_message = event.get("message", "")
                        self.log_line.emit(tr("log.error", message=error_message))
                    elif kind == "warn":
                        self.log_line.emit("Warn: " + event.get("message", ""))
                    elif kind == "done":
                        done_files = event.get("files", [])
                        self.model_progress.emit(self.model_key, 100)
                code = process.wait()
            except Exception as exc:  # noqa: BLE001 - 线程内需要兜底所有异常
                error_message = str(exc)
                self.file_failed.emit(index, error_message)
                continue
            finally:
                self._process = None

            if self._stopping:
                break
            if code != 0 or error_message:
                self.file_failed.emit(index, error_message or tr("worker.process_failed"))
                continue

            outputs = [Path(p) for p in done_files if Path(p).exists()]
            if not outputs:
                outputs = [
                    job_dir / f"{stem}.{self.codec}"
                    for stem in model["stems"]
                    if (job_dir / f"{stem}.{self.codec}").exists()
                ]
            if not outputs:
                self.file_failed.emit(index, tr("worker.no_outputs"))
            else:
                self.file_finished.emit(index, [str(path) for path in outputs])

        self.all_finished.emit()
    def stop(self):
        self._stopping = True
        process = self._process
        if process is not None and process.poll() is None:
            try:
                os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            except Exception:
                process.terminate()


class DropArea(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        # 注意：不要命名为 parent，否则会覆盖 QWidget.parent() 方法，
        # 在 PyQt/sip 对象析构时可能触发 abort。
        self.main_window = parent
        self.setAcceptDrops(True)
        self.setObjectName("dropArea")
        self.setMinimumHeight(132)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(6)
        icon = QLabel("＋")
        icon.setObjectName("dropIcon")
        icon.setAlignment(Qt.AlignCenter)
        self.title_label = QLabel("")
        self.title_label.setObjectName("dropTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.hint_label = QLabel("")
        self.hint_label.setObjectName("dropHint")
        self.hint_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon)
        layout.addWidget(self.title_label)
        layout.addWidget(self.hint_label)
        self.retranslate()

    def retranslate(self):
        self.title_label.setText(tr("drop.title"))
        self.hint_label.setText(tr("drop.hint"))

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        paths = [Path(url.toLocalFile()) for url in event.mimeData().urls() if url.toLocalFile()]
        self.main_window.add_files(paths)
        event.acceptProposedAction()

    def mousePressEvent(self, event):
        self.main_window.choose_files()


class AboutDialog(QDialog):
    def __init__(self, parent=None, name=None, lang="en"):
        super().__init__(parent)
        name = name or brand_name(lang)
        self.setWindowTitle(tr("about.window", lang, name=name))
        self.setMinimumWidth(430)
        self.setWindowIcon(make_app_icon())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 20)
        layout.setSpacing(10)

        title = QLabel(name)
        title.setObjectName("aboutTitle")
        layout.addWidget(title)

        version = QLabel(tr("about.version", lang, version=APP_VERSION))
        version.setObjectName("aboutInfo")
        layout.addWidget(version)

        author = QLabel(tr("about.author", lang, author=APP_AUTHOR))
        author.setObjectName("aboutInfo")
        author.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(author)

        link = QLabel(f'<a href="{APP_URL}">{APP_URL}</a>')
        link.setObjectName("aboutLink")
        link.setOpenExternalLinks(True)
        layout.addWidget(link)

        if REPO_URL != APP_URL:
            repo = QLabel(f'<a href="{REPO_URL}">{REPO_URL}</a>')
            repo.setObjectName("aboutLink")
            repo.setOpenExternalLinks(True)
            layout.addWidget(repo)

        note = QLabel(tr("about.note", lang))
        note.setObjectName("aboutNote")
        note.setWordWrap(True)
        layout.addWidget(note)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.setObjectName("aboutButtons")
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("LocalTools", "VocalSeparator")
        global CURRENT_LANG
        lang = str(self.settings.value("brand_lang", BRANDING.get("active", "en")))
        self.brand_lang = lang if lang in BRANDING["names"] else "en"
        CURRENT_LANG = self.brand_lang
        self.app_name = brand_name(self.brand_lang)
        self.worker = None
        self.files = []
        self.results = []
        self.file_count = 0
        self.row_states = {}          # 行索引 -> (状态文案 key, 颜色)
        self.status_key = "status.ready"
        self.status_kwargs = {}
        self.detail_key = ""
        self.detail_kwargs = {}
        self.progress_key = "progress.total"
        self.current_index = -1
        self.completed = 0
        self.file_started_at = 0.0
        self.file_expected_seconds = 30.0
        self.progress_timer = QTimer(self)
        self.progress_timer.setInterval(250)
        self.progress_timer.timeout.connect(self._tick_progress)
        self.setWindowTitle(self.app_name)
        self.setWindowIcon(make_app_icon())
        self.resize(940, 760)
        self.setMinimumWidth(780)
        self._build_ui()
        self._load_settings()
        self._apply_brand()
        self._center()
        self._update_model_status()

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(24, 20, 24, 18)
        outer.setSpacing(14)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.title_label = QLabel(self.app_name)
        self.title_label.setObjectName("title")
        self.subtitle_label = QLabel("")
        self.subtitle_label.setObjectName("subtitle")
        title_box.addWidget(self.title_label)
        title_box.addWidget(self.subtitle_label)
        self.model_status = QLabel("")
        self.model_status.setObjectName("modelStatus")
        self.model_status.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.model_status)
        self.lang_btn = QPushButton("")
        self.lang_btn.setObjectName("textButton")
        self.lang_btn.clicked.connect(self.toggle_brand)
        header.addWidget(self.lang_btn)
        self.about_btn = QPushButton("")
        self.about_btn.setObjectName("textButton")
        self.about_btn.clicked.connect(self.show_about)
        header.addWidget(self.about_btn)
        outer.addLayout(header)

        self.drop_area = DropArea(self)
        outer.addWidget(self.drop_area)

        list_header = QHBoxLayout()
        self.list_label = QLabel("")
        self.list_label.setObjectName("sectionTitle")
        self.count_label = QLabel("")
        self.count_label.setObjectName("countLabel")
        list_header.addWidget(self.list_label)
        list_header.addStretch(1)
        list_header.addWidget(self.count_label)
        self.clear_btn = QPushButton("")
        self.clear_btn.setObjectName("textButton")
        self.clear_btn.clicked.connect(self.clear_files)
        list_header.addWidget(self.clear_btn)
        outer.addLayout(list_header)

        self.file_list = QListWidget()
        self.file_list.setObjectName("fileList")
        self.file_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.file_list.setMinimumHeight(80)
        self.file_list.setMaximumHeight(132)
        self.file_list.itemDoubleClicked.connect(self._reveal_source)
        outer.addWidget(self.file_list)

        options = QFrame()
        options.setObjectName("card")
        form = QVBoxLayout(options)
        form.setContentsMargins(16, 14, 16, 14)
        form.setSpacing(10)

        row1 = QHBoxLayout()
        self.model_label = QLabel("")
        row1.addWidget(self.model_label)
        self.model_combo = QComboBox()
        for key in MODELS:
            self.model_combo.addItem(localized(MODEL_LABELS[key]), key)
        self.model_combo.currentIndexChanged.connect(self._update_model_status)
        row1.addWidget(self.model_combo, 1)
        row1.addSpacing(18)
        self.format_label = QLabel("")
        row1.addWidget(self.format_label)
        self.codec_combo = QComboBox()
        for codec in CODECS:
            self.codec_combo.addItem(codec.upper(), codec)
        row1.addWidget(self.codec_combo)
        form.addLayout(row1)

        row2 = QHBoxLayout()
        self.output_label = QLabel("")
        row2.addWidget(self.output_label)
        self.output_edit = QLineEdit()
        self.output_edit.setReadOnly(True)
        row2.addWidget(self.output_edit, 1)
        self.browse_btn = QPushButton("")
        self.browse_btn.setObjectName("secondaryButton")
        self.browse_btn.clicked.connect(self.choose_output_dir)
        row2.addWidget(self.browse_btn)
        form.addLayout(row2)
        outer.addWidget(options)

        actions = QHBoxLayout()
        self.start_btn = QPushButton("")
        self.start_btn.setObjectName("primaryButton")
        self.start_btn.setMinimumHeight(38)
        self.start_btn.clicked.connect(self.start)
        self.cancel_btn = QPushButton("")
        self.cancel_btn.setObjectName("secondaryButton")
        self.cancel_btn.setMinimumHeight(38)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel)
        actions.addWidget(self.start_btn, 3)
        actions.addWidget(self.cancel_btn, 1)
        outer.addLayout(actions)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setFixedHeight(20)
        self.progress.setTextVisible(True)
        outer.addWidget(self.progress)

        self.progress_detail = QLabel("")
        self.progress_detail.setObjectName("progressDetail")
        outer.addWidget(self.progress_detail)

        self.status_label = QLabel("")
        self.status_label.setObjectName("status")
        outer.addWidget(self.status_label)

        result_header = QHBoxLayout()
        self.result_label = QLabel("")
        self.result_label.setObjectName("sectionTitle")
        result_header.addWidget(self.result_label)
        result_header.addStretch(1)
        self.open_folder_btn = QPushButton("")
        self.open_folder_btn.setObjectName("textButton")
        self.open_folder_btn.clicked.connect(self.open_output_folder)
        result_header.addWidget(self.open_folder_btn)
        outer.addLayout(result_header)

        self.result_list = QListWidget()
        self.result_list.setObjectName("resultList")
        self.result_list.setMinimumHeight(76)
        self.result_list.setMaximumHeight(116)
        self.result_list.itemDoubleClicked.connect(self._open_result)
        outer.addWidget(self.result_list)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setObjectName("logView")
        self.log_view.setMaximumHeight(112)
        outer.addWidget(self.log_view)

    def _load_settings(self):
        output = self.settings.value("output_dir", str(OUTPUT_DIR))
        self.output_edit.setText(str(output))
        model_key = self.settings.value("model", "4stems")
        index = self.model_combo.findData(model_key)
        self.model_combo.setCurrentIndex(max(index, 0))
        codec = self.settings.value("codec", "wav")
        index = self.codec_combo.findData(codec)
        self.codec_combo.setCurrentIndex(max(index, 0))

    def _center(self):
        screen = QApplication.primaryScreen()
        if screen:
            geometry = self.frameGeometry()
            geometry.moveCenter(screen.availableGeometry().center())
            self.move(geometry.topLeft())

    def _apply_brand(self):
        """应用当前语言到全部界面文案（不影响分离逻辑）。"""
        global CURRENT_LANG
        CURRENT_LANG = self.brand_lang
        self.app_name = brand_name(self.brand_lang)
        self.setWindowTitle(self.app_name)
        QApplication.setApplicationName(self.app_name)
        self.title_label.setText(self.app_name)
        self.subtitle_label.setText(tr("app.subtitle"))
        # 按钮显示"另一种语言"的缩写，避免界面出现任何中文字符
        self.lang_btn.setText("EN" if self.brand_lang == "zh" else "ZH")
        self.lang_btn.setToolTip(tr("header.lang_tip"))
        self.about_btn.setText(tr("ui.about"))
        self.model_status.setToolTip(tr("header.model_tip"))
        self.list_label.setText(tr("ui.queue"))
        self.count_label.setText(tr("ui.files_count", n=self.file_count))
        self.clear_btn.setText(tr("ui.clear"))
        self.model_label.setText(tr("ui.model"))
        self.format_label.setText(tr("ui.format"))
        self.output_label.setText(tr("ui.output_dir"))
        self.browse_btn.setText(tr("ui.change"))
        self.model_combo.setToolTip(tr("ui.model_tip"))
        self.start_btn.setText(tr("ui.start"))
        self.cancel_btn.setText(tr("ui.cancel"))
        self.result_label.setText(tr("ui.results"))
        self.open_folder_btn.setText(tr("ui.open_folder"))
        self.log_view.setPlaceholderText(tr("log.placeholder"))
        self.progress.setFormat(tr(self.progress_key))
        self._retranslate_combo()
        self._retranslate_rows()
        self._retranslate_results()
        self.status_label.setText(tr(self.status_key, **self.status_kwargs))
        if self.detail_key:
            self.progress_detail.setText(tr(self.detail_key, **self.detail_kwargs))
        self.settings.setValue("brand_lang", self.brand_lang)
        self._update_model_status()

    def _retranslate_combo(self):
        """刷新模型下拉框文字，保持当前选中项不变。"""
        current = self.model_combo.currentData()
        self.model_combo.blockSignals(True)
        for index in range(self.model_combo.count()):
            key = self.model_combo.itemData(index)
            if key in MODEL_LABELS:
                self.model_combo.setItemText(index, localized(MODEL_LABELS[key]))
        if current is not None:
            index = self.model_combo.findData(current)
            if index >= 0:
                self.model_combo.setCurrentIndex(index)
        self.model_combo.blockSignals(False)

    def _retranslate_rows(self):
        """刷新文件列表项的文案（文件名不变，仅状态后缀随语言变化）。"""
        for index in range(self.file_list.count()):
            item = self.file_list.item(index)
            path = item.data(Qt.UserRole)
            if not path:
                continue
            name = Path(path).name
            state = self.row_states.get(index)
            if state:
                key, color = state
                item.setText(f"{name}    ·    {tr(key)}")
                item.setForeground(QColor(color))
            else:
                size = Path(path).stat().st_size if Path(path).exists() else 0
                item.setText(f"{name}    ·    {human_size(size)}")

    def _retranslate_results(self):
        for index in range(self.result_list.count()):
            item = self.result_list.item(index)
            path = item.data(Qt.UserRole)
            if not path:
                continue
            name = Path(path).stem
            item.setText(f"{stem_name(name)}  ·  {path}")

    def _set_status(self, text_key, **kwargs):
        self.status_key = text_key
        self.status_kwargs = kwargs
        self.status_label.setText(tr(text_key, **kwargs))

    def _set_detail(self, text_key, **kwargs):
        self.detail_key = text_key
        self.detail_kwargs = kwargs
        self.progress_detail.setText(tr(text_key, **kwargs))

    def toggle_brand(self):
        """在中文 / 英文之间切换，偏好会保存在本机。"""
        self.brand_lang = "en" if self.brand_lang == "zh" else "zh"
        self._apply_brand()

    def _update_model_status(self, *_args):
        key = self.model_combo.currentData()
        ready = model_ready(key)
        color = "#2A8A55" if ready else "#A96A1B"
        self.model_status.setText(tr("model.ready" if ready else "model.auto"))
        self.model_status.setStyleSheet(f"color: {color};")

    def show_about(self):
        dialog = AboutDialog(self, self.app_name, self.brand_lang)
        dialog.exec_()

    def _on_model_preparing(self, key):
        self.progress_key = "progress.separating"
        self.progress.setFormat(tr("progress.separating"))
        self.progress.setValue(0)
        self._set_detail("detail.separating")
        self._set_status("status.separating", name="")
        self.model_status.setText(tr("model.ready"))
        self.model_status.setStyleSheet("color: #2A8A55;")

    def _on_model_progress(self, key, percent):
        self.progress.setValue(max(0, min(100, percent)))
        if percent >= 85:
            self._set_detail("detail.writing")
        if percent >= 100:
            self.model_status.setText(tr("model.prepared"))
            self.model_status.setStyleSheet("color: #2A8A55;")

    def _release_worker(self):
        """在线程结束后安全地释放旧 worker，避免在信号槽执行期间析构。"""
        worker = self.worker
        if worker is None:
            return
        if worker.isRunning():
            worker.stop()
            worker.wait(3000)
        connections = (
            (worker.file_started, self._on_file_started),
            (worker.file_finished, self._on_file_finished),
            (worker.file_failed, self._on_file_failed),
            (worker.log_line, self._on_log),
            (worker.all_finished, self._on_all_finished),
            (worker.model_preparing, self._on_model_preparing),
            (worker.model_progress, self._on_model_progress),
        )
        for signal, slot in connections:
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):
                pass
        self.worker = None

    def _tick_progress(self):
        if self.current_index < 0 or not self.files:
            return
        elapsed = time.monotonic() - self.file_started_at
        fraction = min(0.95, elapsed / max(self.file_expected_seconds, 1.0))
        total = len(self.files)
        self.progress.setValue(int((self.completed + fraction) * 100 / total))
        self._set_detail(
            "detail.current", pct=int(fraction * 100), secs=int(elapsed),
            i=self.current_index + 1, total=total,
        )

    def add_files(self, paths):
        added = 0
        for path in paths:
            if not path.is_file() or path.suffix.lower() not in MEDIA_EXTS:
                continue
            if path in self.files:
                continue
            self.files.append(path)
            item = QListWidgetItem(f"{path.name}    ·    {human_size(path.stat().st_size)}")
            item.setData(Qt.UserRole, str(path))
            item.setToolTip(str(path))
            self.file_list.addItem(item)
            added += 1
        self.file_count = len(self.files)
        self.count_label.setText(tr("ui.files_count", n=self.file_count))
        if added and self.status_key == "status.ready":
            self._set_status("status.selected", n=self.file_count)

    def choose_files(self):
        patterns = " ".join(f"*{ext}" for ext in sorted(MEDIA_EXTS))
        selected, _ = QFileDialog.getOpenFileNames(
            self, tr("dlg.select_files"), str(Path.home() / "Music"),
            tr("dlg.media_files", patterns=patterns),
        )
        self.add_files([Path(path) for path in selected])

    def clear_files(self):
        if self.worker and self.worker.isRunning():
            return
        self.files.clear()
        self.file_list.clear()
        self.row_states.clear()
        self.file_count = 0
        self.count_label.setText(tr("ui.files_count", n=0))
        self._set_status("status.ready")

    def choose_output_dir(self):
        selected = QFileDialog.getExistingDirectory(
            self, tr("dlg.select_output"), self.output_edit.text() or str(BASE_DIR)
        )
        if selected:
            self.output_edit.setText(selected)
            self.settings.setValue("output_dir", selected)

    def start(self):
        if self.worker and self.worker.isRunning():
            return
        self._release_worker()
        if not self.files:
            QMessageBox.information(self, tr("dlg.notice"), tr("dlg.no_files"))
            return
        output_dir = Path(self.output_edit.text() or str(OUTPUT_DIR))
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.warning(self, tr("dlg.mkdir_failed"), str(exc))
            return

        self.settings.setValue("model", self.model_combo.currentData())
        self.settings.setValue("codec", self.codec_combo.currentData())
        self.results.clear()
        self.result_list.clear()
        self.log_view.clear()
        self.row_states.clear()
        self._retranslate_rows()
        self.completed = 0
        self.current_index = -1
        self.progress.setValue(0)
        self.progress_key = "progress.total"
        self.progress.setFormat(tr("progress.total"))
        self._set_detail("detail.separating")
        self.model_status.setText(tr("model.ready"))
        self.model_status.setStyleSheet("color: #2A8A55;")
        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self._set_status("status.separating", name="")

        self.worker = SeparationWorker(
            self.files, self.model_combo.currentData(), self.codec_combo.currentData(), output_dir
        )
        self.worker.file_started.connect(self._on_file_started)
        self.worker.file_finished.connect(self._on_file_finished)
        self.worker.file_failed.connect(self._on_file_failed)
        self.worker.log_line.connect(self._on_log)
        self.worker.all_finished.connect(self._on_all_finished)
        self.worker.model_preparing.connect(self._on_model_preparing)
        self.worker.model_progress.connect(self._on_model_progress)
        self.worker.start()
        self.progress_timer.start()

    def cancel(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.cancel_btn.setEnabled(False)
            self._set_status("status.cancelling")

    def _set_row_status(self, index, key, color):
        self.row_states[index] = (key, color)
        if 0 <= index < self.file_list.count():
            item = self.file_list.item(index)
            name = Path(item.data(Qt.UserRole)).name
            item.setText(f"{name}    ·    {tr(key)}")
            item.setForeground(QColor(color))

    def _on_file_started(self, index, name):
        self._set_row_status(index, "row.separating", "#2F6FED")
        self.current_index = index
        self.file_started_at = time.monotonic()
        if 0 <= index < len(self.files):
            self.file_expected_seconds = estimate_seconds(
                self.files[index], self.model_combo.currentData()
            )
        self._set_status("status.separating", name=name)
        self.progress_key = "progress.total"
        self.progress.setFormat(tr("progress.total"))
        self._set_detail("detail.loading")
        self._update_model_status()

    def _on_file_finished(self, index, outputs):
        self.results.extend(outputs)
        self._set_row_status(index, "row.done", "#2A8A55")
        for path in outputs:
            name = Path(path).stem
            item = QListWidgetItem(f"{stem_name(name)}  ·  {path}")
            item.setData(Qt.UserRole, path)
            item.setToolTip(path)
            self.result_list.addItem(item)
        self.completed += 1
        self.current_index = -1
        self.progress.setValue(int(self.completed * 100 / max(len(self.files), 1)))
        self._set_detail("detail.file_done", i=index + 1, total=len(self.files))
        self._set_status("status.file_done", a=index + 1, b=len(self.files))

    def _on_file_failed(self, index, message):
        if index >= 0:
            self._set_row_status(index, "row.failed", "#C0392B")
            self.completed += 1
            self.current_index = -1
            self.progress.setValue(int(self.completed * 100 / max(len(self.files), 1)))
            self._set_detail("detail.file_failed", i=index + 1, total=len(self.files))
        self._on_log(tr("log.error", message=message))
        self._set_status("status.failed")

    def _on_log(self, line):
        self.log_view.append(line)
        self.log_view.verticalScrollBar().setValue(self.log_view.verticalScrollBar().maximum())

    def _on_all_finished(self):
        self.progress_timer.stop()
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.current_index = -1
        if self.worker and self.worker._stopping:
            self._set_status("status.cancelled")
            self._set_detail("detail.cancelled")
        else:
            self.progress.setValue(100)
            self._set_detail("detail.completed", done=self.completed, total=len(self.files))
            if self.results:
                self._set_status("status.all_done", n=len(self.results))
            else:
                self._set_status("status.no_output")
        # 不在此处释放 worker：all_finished 可能仍在 worker 的信号投递栈中，
        # 立即析构 sip 包装对象会触发 abort。worker 会在下次 start/退出时释放。
        self._update_model_status()

    def _open_result(self, item):
        path = item.data(Qt.UserRole)
        if path and Path(path).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _reveal_source(self, item):
        path = item.data(Qt.UserRole)
        if path and Path(path).exists():
            subprocess.run(["open", "-R", path], check=False)

    def open_output_folder(self):
        path = self.output_edit.text()
        if path and Path(path).exists():
            subprocess.run(["open", path], check=False)
        else:
            QMessageBox.information(self, tr("dlg.notice"), tr("dlg.no_output"))

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self, tr("dlg.quit_title"), tr("dlg.quit_text"),
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                event.ignore()
                return
            self.worker.stop()
        self.progress_timer.stop()
        self._release_worker()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("PingFang SC", 13))
    style_path = BASE_DIR / "style.qss"
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

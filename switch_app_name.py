#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""切换 VocalPeel / 人声分离器 的显示名称与 App 包名。

Examples:
    python3 switch_app_name.py --lang zh
    python3 switch_app_name.py --lang en
    python3 switch_app_name.py --name MyVocalTool
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "branding.json"
BUNDLE_ID = "local.tools.VocalSeparator"


def load_config():
    default = {
        "names": {"zh": "人声分离器", "en": "VocalPeel"},
        "active": "en",
        "version": "1.0.0",
        "author": "zrmpop",
        "url": "https://github.com/zrmpop",
        "repo_url": "https://github.com/zrmpop/VocalSeparator",
    }
    if CONFIG.exists():
        try:
            data = json.loads(CONFIG.read_text(encoding="utf-8"))
            default.update(data)
            default["names"] = dict(default["names"], **data.get("names", {}))
        except (OSError, ValueError):
            pass
    return default


def find_app(explicit=None):
    if explicit:
        path = Path(explicit).expanduser().resolve()
        return path if path.exists() and path.suffix == ".app" else None
    candidates = [ROOT / "VocalPeel.app", ROOT / "人声分离器.app"]
    for path in candidates:
        if path.exists():
            return path
    for path in ROOT.glob("*.app"):
        plist = path / "Contents" / "Info.plist"
        if plist.exists():
            try:
                output = subprocess.run(
                    ["plutil", "-extract", "CFBundleIdentifier", "raw", str(plist)],
                    capture_output=True, text=True, timeout=10,
                )
                if output.stdout.strip() == BUNDLE_ID:
                    return path
            except (OSError, subprocess.SubprocessError):
                continue
    return None


def safe_filename(name):
    cleaned = re.sub(r'[\\/:*?"<>|]', "", name).strip()
    return cleaned or "VocalPeel"


def main():
    parser = argparse.ArgumentParser(description="切换人声分离器的显示名称")
    parser.add_argument("--lang", choices=["zh", "en"], help="使用内置中文名或英文名")
    parser.add_argument("--name", help="自定义名称（会写入当前语言）")
    parser.add_argument("--app", help="指定要重命名的 .app 路径")
    args = parser.parse_args()

    config = load_config()
    if args.lang:
        config["active"] = args.lang
    lang = config.get("active", "en")
    if lang not in config["names"]:
        lang = "en"
        config["active"] = "en"
    if args.name:
        config["names"][lang] = args.name

    name = config["names"][lang]
    CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"配置已更新：active={lang}，名称={name}")

    app = find_app(args.app)
    if app is None:
        print("未找到打包的 .app；源码运行时的显示名称已切换。")
        return 0

    plist = app / "Contents" / "Info.plist"
    if plist.exists():
        for key in ("CFBundleName", "CFBundleDisplayName"):
            subprocess.run(["plutil", "-replace", key, "-string", name, str(plist)], check=False)
        subprocess.run(["plutil", "-lint", str(plist)], check=False)

    resources = app / "Contents" / "Resources" / "branding.json"
    if resources.parent.exists():
        resources.write_text(CONFIG.read_text(encoding="utf-8"), encoding="utf-8")

    target = app.parent / f"{safe_filename(name)}.app"
    if target != app:
        if target.exists():
            print(f"目标已存在，跳过重命名：{target}", file=sys.stderr)
        else:
            try:
                app.rename(target)
                app = target
                print(f"App 已重命名为：{app.name}")
            except OSError as exc:
                print(f"重命名失败（App 是否正在运行？）：{exc}", file=sys.stderr)

    subprocess.run(["codesign", "--force", "--deep", "--sign", "-", str(app)], check=False)
    print(f"完成。双击 {app} 即可使用新名称。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

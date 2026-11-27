#!/bin/zsh
# 双击运行 VocalPeel（人声分离器）：使用项目内 arm64 虚拟环境（避免 Rosetta 下 PyQt 崩溃）
cd "$(dirname "$0")"
export PATH="$(dirname "$0")/.venv/bin:$PATH"
exec "$(dirname "$0")/.venv/bin/python" "$(dirname "$0")/app.py"

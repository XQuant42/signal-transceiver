#!/usr/bin/env bash
#
# 将项目上传到远程服务器
#
# 用法:
#   bash upload.sh user@host              # 上传到远程 ~/signal-transceiver
#   bash upload.sh user@host /opt/app     # 上传到远程指定目录
#   bash upload.sh user@host /opt/app 22  # 指定 SSH 端口
#
set -euo pipefail

REMOTE="${1:?用法: bash upload.sh user@host [远程目录] [SSH端口]}"
REMOTE_DIR="${2:-~/signal-transceiver}"
SSH_PORT="${3:-22}"

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$PROJECT_DIR")"

# 排除列表（与 .gitignore 保持一致）
EXCLUDES=(
    "__pycache__"
    "*.pyc"
    "*.pyo"
    ".Python"
    "build/"
    "dist/"
    "*.egg-info"
    "*.egg"
    "venv/"
    ".venv/"
    "env/"
    "ENV/"
    ".idea/"
    ".vscode/"
    "*.swp"
    "*.swo"
    ".env"
    ".env.local"
    ".env.*.local"
    "logs/"
    "data/"
    "*.db"
    "*.sqlite"
    "*.sqlite3"
    ".coverage"
    "htmlcov/"
    ".pytest_cache/"
    ".tox/"
    ".nox/"
    ".DS_Store"
    "Thumbs.db"
    "docker/ssl/"
    "*.pem"
    "*.key"
    "*.crt"
    "secrets/"
    ".git/"
    "reports/"
    "backups/"
)

# 构建 rsync 排除参数
RSYNC_EXCLUDES=()
for pattern in "${EXCLUDES[@]}"; do
    RSYNC_EXCLUDES+=(--exclude "$pattern")
done

echo "================================================"
echo "  项目上传工具 - Signal Transceiver"
echo "================================================"
echo "  本地目录: ${PROJECT_DIR}"
echo "  远程目标: ${REMOTE}:${REMOTE_DIR}"
echo "  SSH 端口: ${SSH_PORT}"
echo "================================================"

# 在远程创建目标目录
echo "[1/2] 创建远程目录..."
ssh -p "${SSH_PORT}" "${REMOTE}" "mkdir -p ${REMOTE_DIR}"

# 使用 rsync 同步文件
echo "[2/2] 正在上传文件..."
rsync -avz --delete \
    -e "ssh -p ${SSH_PORT}" \
    "${RSYNC_EXCLUDES[@]}" \
    "${PROJECT_DIR}/" \
    "${REMOTE}:${REMOTE_DIR}/"

echo ""
echo "✅ 上传完成！"
echo ""
# echo "后续操作提示："
# echo "  ssh -p ${SSH_PORT} ${REMOTE}"
# echo "  cd ${REMOTE_DIR}"
# echo "  pip install -r requirements.txt"
# echo "  python src/init_db.py"
# echo "  python src/main.py"

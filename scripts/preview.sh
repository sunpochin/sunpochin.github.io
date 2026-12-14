#!/usr/bin/env bash
# scripts/preview.sh - 各 Worktree 獨立動態 Port 的本地 Hot-Reload 預覽伺服器
#
# 為何需要此腳本：
# 1. 本專案採 Git Worktree 隔離開發（主目錄鎖定 main，修改在 ../sunpochin-worktrees/<name>）。
# 2. 若靠 merge PR 到 main 才看畫面，會有 GitHub Pages 部署延遲、污染 Git 歷史與多任務互踩的問題。
# 3. 因此讓每個 worktree 各自以動態分配的空閒 Port 啟動 live-server，實現毫秒級即時預覽且多工不打架。

set -euo pipefail

# 動態定位「目前執行所在 worktree」的根目錄，確保只預覽與監聽當前 worktree 的檔案
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKTREE_NAME="$(basename "$REPO_ROOT")"
BRANCH_NAME="$(git -C "$REPO_ROOT" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "unknown")"

REQUESTED_PORT=""
FORCE_NO_BROWSER=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --port|-p)
      REQUESTED_PORT="${2:-}"
      shift 2
      ;;
    --no-browser)
      FORCE_NO_BROWSER=true
      shift
      ;;
    *)
      if [[ "$1" =~ ^[0-9]+$ ]] && [[ -z "$REQUESTED_PORT" ]]; then
        REQUESTED_PORT="$1"
        shift
      else
        echo "用法: ./scripts/preview.sh [--port <port>] [--no-browser]" >&2
        exit 1
      fi
      ;;
  esac
done

# 透過 Python socket 探測空閒 Port（從 4173 開始遞增），避免多個 worktree 同時預覽時發生 Port 衝突
find_free_port() {
  python3 - "$1" <<'PY'
import socket
import sys

start_port = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else 4173
for port in range(start_port, start_port + 100):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", port)) != 0:
            print(port)
            sys.exit(0)
sys.exit(1)
PY
}

if [[ -n "$REQUESTED_PORT" ]]; then
  PORT="$REQUESTED_PORT"
else
  PORT="$(find_free_port 4173)"
fi

# 非互動式執行（例如由 AI Agent 在背景啟動）預設不自動彈出桌面瀏覽器，避免打斷使用者視窗
BROWSER_FLAG=""
if [[ "$FORCE_NO_BROWSER" == true ]] || [[ ! -t 1 ]]; then
  BROWSER_FLAG="--no-browser"
fi

echo "🚀 啟動本地 Hot-Reload 預覽伺服器"
echo "   Worktree : $WORKTREE_NAME ($BRANCH_NAME)"
echo "   Root Dir : $REPO_ROOT"
echo "   URL      : http://127.0.0.1:$PORT"
echo "============================================================"

# 優先使用本機已安裝的 live-server，其次透過 npx 即時執行；若無網路環境則退回 Python 靜態伺服器
if command -v live-server >/dev/null 2>&1; then
  exec live-server "$REPO_ROOT" --host=127.0.0.1 --port="$PORT" --wait=100 $BROWSER_FLAG
elif command -v npx >/dev/null 2>&1; then
  exec npx --yes live-server "$REPO_ROOT" --host=127.0.0.1 --port="$PORT" --wait=100 $BROWSER_FLAG
else
  echo "⚠️ 找不到 live-server 或 npx，改用 python3 http.server（無自動重整功能）" >&2
  exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$REPO_ROOT"
fi

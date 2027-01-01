#!/usr/bin/env python3
"""
scripts/submit-indexnow.py — IndexNow 公開頁面變更偵測與推播腳本

為何將推播邏輯抽成獨立 Python 腳本（而非全塞在 YAML Shell 裡）：
1. 可於本機透過 --dry-run 直接單元驗證變更路徑轉換、非公開頁過濾、跳轉頁排除與上限截斷邏輯。
2. 零外部套件依賴（僅使用 Python 標準函式庫 urllib / subprocess / json），在 GitHub Actions
   Ubuntu Runner 上啟動極快且無需安裝 pip 套件。
3. IndexNow 協議要求將驗證金鑰公開放於網域根目錄 <key>.txt；本腳本會自動驗證該檔存在且內容吻合，
   並在正式推播前等待 GitHub Pages 部署就緒，避免推播時因 keyLocation 或新頁面尚為 404 被退件。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_HOST = "sunpochin.github.io"
SITE_BASE = f"https://{SITE_HOST}"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
KEY_PATTERN = re.compile(r"^[0-9a-f]{32}\.txt$")
# 驗證 Git SHA 參數格式（7~40 碼 hex 或 HEAD），避免惡意以 "-" 開頭觸發 git diff 參數注入
GIT_REF_PATTERN = re.compile(r"^(?:[0-9a-fA-F]{7,40}|HEAD(?:~\d+)?)$")

# 預設單次 push 自動推播上限：避免全站改版樣板一次更動 616 篇時瞬間洗版，同時保護推播配額
DEFAULT_PUSH_LIMIT = 100
MANUAL_DISPATCH_LIMIT = 1000
# 等待 GitHub Pages 非同步部署完成的輪詢參數（落在 workflow timeout-minutes: 5 之內）
DEFAULT_WAIT_TIMEOUT_SECONDS = 120
DEFAULT_WAIT_INTERVAL_SECONDS = 5

# 永遠排除的非公開、舊跳轉或 iframe 嵌入專用架構圖路徑前綴／檔名
EXCLUDED_PREFIXES = (
    "docs/",
    "scripts/",
    ".github/",
    ".agents/",
    "life/",
    "work/deep-dives/diagrams/",
)
EXCLUDED_SUFFIXES = ("_template.html",)

# 手動 workflow_dispatch 選擇 "core" 時推播的核心入口網址清單
CORE_URLS = [
    f"{SITE_BASE}/",
    f"{SITE_BASE}/work/",
    f"{SITE_BASE}/dance/",
    f"{SITE_BASE}/dance/blog/",
    f"{SITE_BASE}/dance/knowledge/",
    f"{SITE_BASE}/dance/playlist.html",
    f"{SITE_BASE}/flamenco/",
    f"{SITE_BASE}/flamenco/archive/",
    f"{SITE_BASE}/salsa/",
    f"{SITE_BASE}/svetlana/",
    f"{SITE_BASE}/family-health-note/",
    f"{SITE_BASE}/care-translate/",
]


def discover_indexnow_key(repo_root: Path) -> tuple[str, str]:
    """於 repo 根目錄尋找唯一的 32 碼 hex IndexNow 金鑰檔，並驗證檔名與內容一致。"""
    candidates = [
        p for p in repo_root.iterdir() if p.is_file() and KEY_PATTERN.match(p.name)
    ]
    if len(candidates) != 1:
        raise RuntimeError(
            f"預期在根目錄找到 1 個 IndexNow <32-hex>.txt 驗證檔，實際找到 {len(candidates)} 個"
        )
    key_file = candidates[0]
    expected_key = key_file.stem
    actual_key = key_file.read_text(encoding="utf-8").strip()
    if actual_key != expected_key:
        raise RuntimeError(
            f"IndexNow 驗證檔內容與檔名不符：{key_file.name} 內容應為 {expected_key}"
        )
    return expected_key, f"{SITE_BASE}/{key_file.name}"


def normalize_rel_path(rel_path: str) -> str | None:
    """正規化專案相對路徑，保留 .github/ 等開頭點號並阻擋路徑穿越（..）。"""
    # 不可使用 str.lstrip("./")，因其會把 .github/ 或 .agents/ 的前導點號一併剝除導致排除規則失效
    normalized = re.sub(r"^(?:\./)+", "", rel_path.replace("\\", "/")).lstrip("/")
    if not normalized or ".." in Path(normalized).parts:
        return None
    return normalized


def is_public_html_file(rel_path: str, repo_root: Path) -> bool:
    """判斷變更的 .html 檔是否為應推播的公開索引頁（排除範本、meta refresh 跳轉與 noindex）。"""
    normalized = normalize_rel_path(rel_path)
    if not normalized or not normalized.endswith(".html"):
        return False
    if any(normalized.startswith(prefix) for prefix in EXCLUDED_PREFIXES):
        return False
    if any(normalized.endswith(suffix) for suffix in EXCLUDED_SUFFIXES):
        return False

    full_path = repo_root / normalized
    if not full_path.is_file():
        return False

    # 切取完整 <head> 區段而非固定 4096 字元，避免含長段 inline CSS 或 JSON-LD 的頁面漏判後方 meta 標籤
    low = full_path.read_text(encoding="utf-8", errors="ignore").lower()
    head_end = low.find("</head>")
    head_chunk = low[:head_end] if head_end != -1 else low[:16384]

    # 排除舊路徑 meta refresh 跳轉頁與明確標記 noindex 的頁面（同時相容 name/content 任意屬性順序），避免浪費爬蟲配額
    if 'http-equiv="refresh"' in head_chunk or "http-equiv='refresh'" in head_chunk:
        return False
    for meta_tag in re.findall(r"<meta\b[^>]*>", head_chunk):
        if re.search(r'name=["\']robots["\']', meta_tag) and re.search(
            r'content=["\'][^"\']*noindex', meta_tag
        ):
            return False
    return True


def html_path_to_url(rel_path: str) -> str:
    """將專案相對 HTML 路徑轉為符合 RFC 3986 百分比編碼的對外標準 Canonical URL。"""
    normalized = normalize_rel_path(rel_path)
    if not normalized:
        raise ValueError(f"不合法的相對 HTML 路徑：{rel_path}")
    if normalized == "index.html":
        return f"{SITE_BASE}/"
    if normalized.endswith("/index.html"):
        rel_url_path = normalized[: -len("index.html")]
    else:
        rel_url_path = normalized
    # 對空白、# 或非 ASCII 檔名執行 RFC 3986 編碼，防止 IndexNow 整批回傳 HTTP 422
    return f"{SITE_BASE}/{urllib.parse.quote(rel_url_path, safe='/')}"


def _run_git_diff(diff_range: str, repo_root: Path) -> subprocess.CompletedProcess[str]:
    # 必須納入 R（Rename）與 C（Copy），因為 Git 預設啟用重新命名偵測，只篩 AM 會漏掉純更名的頁面新路徑；
    # 搭配 -z 以 NUL 分隔避免含空白或非 ASCII 檔名被 core.quotepath 轉義，並以 "--" 阻斷參數注入。
    cmd = [
        "git",
        "-C",
        str(repo_root),
        "diff",
        "-z",
        "--name-only",
        "--diff-filter=AMCR",
        diff_range,
        "--",
    ]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def detect_changed_html_urls(before_sha: str, after_sha: str, repo_root: Path) -> list[str]:
    """透過 git diff 偵測本次 push 新增、修改、複製或更名（A/M/C/R）後的公開 HTML 頁面。"""
    zero_sha = "0" * 40
    after_ref = after_sha or "HEAD"
    if not GIT_REF_PATTERN.match(after_ref):
        print(f"::warning::略過不合法的 Git after SHA 參數：{after_ref}")
        return []

    if before_sha and before_sha != zero_sha:
        if not GIT_REF_PATTERN.match(before_sha):
            print(f"::warning::略過不合法的 Git before SHA 參數：{before_sha}")
            return []
        primary_range = f"{before_sha}..{after_ref}"
        fallback_range = f"{after_ref}~1..{after_ref}"
    else:
        primary_range = f"{after_ref}~1..{after_ref}"
        fallback_range = ""

    res = _run_git_diff(primary_range, repo_root)
    if res.returncode != 0 and fallback_range:
        # force-push 導致 before_sha 不可達時，退回比對最新一次 commit 避免完全漏推
        print(f"::warning::git diff {primary_range} 失敗，改以 {fallback_range} 重試：{res.stderr.strip()}")
        res = _run_git_diff(fallback_range, repo_root)

    if res.returncode != 0:
        print(f"::warning::git diff 無法比對 ({primary_range})：{res.stderr.strip()}")
        return []

    urls: list[str] = []
    for entry in res.stdout.split("\0"):
        rel = entry.strip()
        if rel and is_public_html_file(rel, repo_root):
            urls.append(html_path_to_url(rel))

    # 依路徑深度由淺到深排序，確保核心入口頁在觸及單次上限時優先被推播
    return sorted(set(urls), key=lambda u: (u.count("/"), u))


def parse_manual_urls(raw_input: str) -> list[str]:
    """解析 workflow_dispatch 手動輸入的 URL 清單或預設關鍵字（core）。"""
    cleaned = raw_input.strip()
    if not cleaned or cleaned.lower() == "core":
        return list(CORE_URLS)

    urls: list[str] = []
    for token in re.split(r"[\s,]+", cleaned):
        token = token.strip()
        if not token:
            continue
        if token.startswith("/"):
            token = f"{SITE_BASE}{token}"
        elif token == SITE_BASE:
            token = f"{SITE_BASE}/"
        parsed = urllib.parse.urlsplit(token)
        # 嚴格比對 https 與完整網域，避免非本站網址或異常 scheme 被誤送至 IndexNow
        if parsed.scheme != "https" or parsed.netloc != SITE_HOST or not parsed.path.startswith("/"):
            print(f"::warning::忽略非本站網域網址：{token}")
            continue
        urls.append(token)
    return list(dict.fromkeys(urls))


def _check_live_url(url: str, expected_body: str | None = None, timeout: int = 10) -> bool:
    """檢查遠端 GitHub Pages URL 是否已部署並回傳 HTTP 200（可選驗證純文字內容）。"""
    method = "GET" if expected_body is not None else "HEAD"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "sunpochin-github-io-indexnow/1.0",
            "Cache-Control": "no-cache",
        },
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            if expected_body is not None:
                return resp.read().decode("utf-8", errors="ignore").strip() == expected_body
            return True
    except Exception:  # noqa: BLE001
        return False


def wait_for_live_deployment(
    key: str,
    key_location: str,
    urls: list[str],
    max_wait_seconds: int = DEFAULT_WAIT_TIMEOUT_SECONDS,
    interval_seconds: int = DEFAULT_WAIT_INTERVAL_SECONDS,
) -> bool:
    """等待 GitHub Pages 完成發布，確保 keyLocation 與代表目標頁皆回傳 HTTP 200 後再呼叫 IndexNow。

    為何必須等待部署就緒：
    push 觸發本 workflow 與 GitHub Pages 建置是平行執行的；若未等 Pages 上線就推播，
    新發布的驗證檔或新增 HTML 頁面會仍回傳 404，導致 IndexNow 退回 HTTP 422 或浪費爬蟲請求。
    """
    sample_urls = list(dict.fromkeys([urls[0], urls[-1]])) if urls else []
    deadline = time.monotonic() + max(0, max_wait_seconds)
    attempt = 0
    while True:
        attempt += 1
        key_ok = _check_live_url(key_location, expected_body=key)
        samples_ok = key_ok and all(_check_live_url(u) for u in sample_urls)
        if key_ok and samples_ok:
            print(f"✅ GitHub Pages 部署就緒（第 {attempt} 次檢查通過：{key_location} 與抽樣目標頁皆為 HTTP 200）")
            return True
        if time.monotonic() >= deadline:
            print(
                f"::warning::等待 GitHub Pages 就緒逾時（{max_wait_seconds}s；key_ok={key_ok}, "
                f"samples_ok={samples_ok}），略過本次推播避免 HTTP 422 / 404（可於部署後改用手動 workflow_dispatch）"
            )
            return False
        time.sleep(interval_seconds)


def submit_to_indexnow(
    key: str,
    key_location: str,
    urls: list[str],
    dry_run: bool,
    wait_timeout: int = DEFAULT_WAIT_TIMEOUT_SECONDS,
) -> int:
    """呼叫 IndexNow API 推播網址清單；失敗僅記警告不阻擋部署。"""
    payload = {
        "host": SITE_HOST,
        "key": key,
        "keyLocation": key_location,
        "urlList": urls,
    }
    print(f"📡 準備推播 {len(urls)} 個網址至 IndexNow（keyLocation: {key_location}）")
    for u in urls[:15]:
        print(f"   - {u}")
    if len(urls) > 15:
        print(f"   ... 以及其餘 {len(urls) - 15} 個網址")

    if dry_run:
        print("🧪 Dry-run 模式：略過部署等待與實際 HTTP 請求。")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if wait_timeout > 0:
        ready = wait_for_live_deployment(
            key=key,
            key_location=key_location,
            urls=urls,
            max_wait_seconds=wait_timeout,
        )
        if not ready:
            return 0

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "sunpochin-github-io-indexnow/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", errors="ignore").strip()
            if status in (200, 202):
                print(f"✅ IndexNow 推播成功（HTTP {status}）{f'：{body}' if body else ''}")
                return 0
            print(f"::warning::IndexNow 回傳非預期狀態碼 HTTP {status}：{body}")
            return 0
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore").strip()
        print(f"::warning::IndexNow API 回傳錯誤 HTTP {exc.code}（不阻擋部署）：{body}")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::IndexNow 推播連線失敗（不阻擋部署）：{exc}")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="偵測公開 HTML 變更並推播至 IndexNow")
    parser.add_argument("--before", default=os.environ.get("GITHUB_BEFORE", ""), help="Git diff 起始 SHA")
    parser.add_argument("--after", default=os.environ.get("GITHUB_SHA", "HEAD"), help="Git diff 結束 SHA")
    parser.add_argument("--manual-urls", default="", help="手動指定 URL 清單或 'core'")
    parser.add_argument("--max-urls", type=int, default=0, help="覆寫單次推播上限")
    parser.add_argument(
        "--wait-timeout",
        type=int,
        default=DEFAULT_WAIT_TIMEOUT_SECONDS,
        help="推播前等待 GitHub Pages 部署就緒的最長秒數（設為 0 可略過等待）",
    )
    parser.add_argument("--dry-run", action="store_true", help="僅列印即將送出的 payload，不實際發送請求")
    args = parser.parse_args()

    key, key_location = discover_indexnow_key(REPO_ROOT)

    if args.manual_urls:
        urls = parse_manual_urls(args.manual_urls)
        limit = args.max_urls or MANUAL_DISPATCH_LIMIT
    else:
        urls = detect_changed_html_urls(args.before, args.after, REPO_ROOT)
        limit = args.max_urls or DEFAULT_PUSH_LIMIT

    if not urls:
        print("ℹ️ 本次變更沒有需要推播的公開 HTML 頁面，略過 IndexNow 呼叫。")
        return 0

    if len(urls) > limit:
        print(
            f"⚠️ 偵測到 {len(urls)} 個變更頁面，依單次上限截斷為前 {limit} 個優先網址"
            "（其餘可透過 sitemap_index.xml 自動收錄或手動 workflow_dispatch 分批推播）。"
        )
        urls = urls[:limit]

    return submit_to_indexnow(
        key,
        key_location,
        urls,
        dry_run=args.dry_run,
        wait_timeout=args.wait_timeout,
    )


if __name__ == "__main__":
    sys.exit(main())

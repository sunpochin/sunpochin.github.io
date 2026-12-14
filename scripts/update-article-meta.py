#!/usr/bin/env python3
"""同步更新或檢查 /dance/knowledge/ 文章的發布／修改時間與瀏覽數結構。

用法：
  python3 scripts/update-article-meta.py <html_path>   # 將指定文章的最後更新時間改為現在 (+08:00)
  python3 scripts/update-article-meta.py --check       # 檢查所有知識文章的時間格式與 Vercount 結構是否齊全
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# 固定使用台灣時區 (+08:00)，避免在不同 CI 環境或系統時區下產出不一致的時間字串
TZ_TAIPEI = timezone(timedelta(hours=8))
KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "dance" / "knowledge"


def format_now_taipei() -> tuple[str, str]:
    """回傳 (ISO 8601 字串, 畫面顯示用 YYYY-MM-DD HH:mm 字串)。"""
    now = datetime.now(TZ_TAIPEI)
    return now.strftime("%Y-%m-%dT%H:%M:00+08:00"), now.strftime("%Y-%m-%d %H:%M")


def update_modified_timestamp(html_path: Path) -> None:
    """更新單篇文章的 JSON-LD dateModified 與畫面上的最後更新 <time>。"""
    content = html_path.read_text(encoding="utf-8")
    iso_now, display_now = format_now_taipei()

    # 同時更新 JSON-LD 與畫面上的 <time>，避免只改一處導致 SEO 結構化資料與畫面不同步
    updated, count_json = re.subn(
        r'("dateModified"\s*:\s*")[^"]+(")',
        rf"\g<1>{iso_now}\g<2>",
        content,
        count=1,
    )
    updated, count_time = re.subn(
        r'(<time class="article-modified-time" datetime=")[^"]+(">)[^<]+(</time>)',
        rf"\g<1>{iso_now}\g<2>{display_now}\g<3>",
        updated,
        count=1,
    )

    if count_json != 1 or count_time != 1:
        raise ValueError(
            f"{html_path} 缺少標準 dateModified 或 .article-modified-time 標記 "
            f"(json={count_json}, time={count_time})"
        )

    html_path.write_text(updated, encoding="utf-8")
    print(f"Updated {html_path.relative_to(KNOWLEDGE_DIR.parent.parent)} -> {display_now} ({iso_now})")


def check_article(html_path: Path) -> list[str]:
    """驗證單篇文章是否符合憲法第 7 條的時間戳記與 Vercount 規範。"""
    content = html_path.read_text(encoding="utf-8")
    errors: list[str] = []

    pub_json = re.search(r'"datePublished"\s*:\s*"([^"]+)"', content)
    mod_json = re.search(r'"dateModified"\s*:\s*"([^"]+)"', content)
    pub_dom = re.search(r'<time class="article-published-time" datetime="([^"]+)">([^<]+)</time>', content)
    mod_dom = re.search(r'<time class="article-modified-time" datetime="([^"]+)">([^<]+)</time>', content)

    if not pub_json or not pub_dom:
        errors.append("缺少 JSON-LD datePublished 或 .article-published-time")
    elif pub_json.group(1) != pub_dom.group(1):
        errors.append(f"datePublished 不一致: JSON-LD={pub_json.group(1)} vs DOM={pub_dom.group(1)}")

    if not mod_json or not mod_dom:
        errors.append("缺少 JSON-LD dateModified 或 .article-modified-time")
    elif mod_json.group(1) != mod_dom.group(1):
        errors.append(f"dateModified 不一致: JSON-LD={mod_json.group(1)} vs DOM={mod_dom.group(1)}")

    if 'id="vercount_container_page_pv"' not in content or 'id="vercount_value_page_pv"' not in content:
        errors.append("缺少 Vercount 單篇瀏覽數容器 (vercount_container_page_pv / vercount_value_page_pv)")

    if "https://events.vercount.one/js" not in content:
        errors.append("缺少 Vercount 腳本 (https://events.vercount.one/js)")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="更新或檢查知識文章時間戳記與瀏覽數設定")
    parser.add_argument("target", nargs="?", help="要更新最後修改時間的文章 HTML 路徑")
    parser.add_argument("--check", action="store_true", help="檢查 /dance/knowledge/ 所有文章與範本是否合規")
    args = parser.parse_args()

    if args.check:
        files = sorted(
            p for p in KNOWLEDGE_DIR.glob("*.html") if p.name != "index.html"
        )
        has_error = False
        for path in files:
            errs = check_article(path)
            if errs:
                has_error = True
                print(f"[FAIL] {path.name}: {'; '.join(errs)}")
            else:
                print(f"[OK]   {path.name}")
        return 1 if has_error else 0

    if not args.target:
        parser.print_help()
        return 2

    target_path = Path(args.target).resolve()
    if not target_path.exists():
        print(f"找不到檔案：{target_path}", file=sys.stderr)
        return 1

    update_modified_timestamp(target_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

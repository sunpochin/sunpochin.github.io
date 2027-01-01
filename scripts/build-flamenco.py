#!/usr/bin/env python3
"""
scripts/build-flamenco.py — Flamenco 佛拉明哥與舊部落格典藏（/flamenco/）靜態頁面生成腳本

為何需要此腳本：
1. 以 flamenco/data/posts.json（自 https://flamenco-pachinko.blogspot.com/ 完整備份之 616 篇文章）為唯一資料來源，
   一次生成總覽頁（flamenco/index.html）、616 篇獨立靜態文章頁（flamenco/posts/*.html）、
   輕量篩選索引（flamenco/posts-index.json）與全文搜尋索引（flamenco/search-index.json）。
2. 零外部套件依賴（僅使用 Python 標準函式庫），確保在本機與 CI 皆可快速重現。
3. 所有內含 YouTube 影片的文章一律生成 Lite YouTube Embed（靜態封面圖＋點擊才載入 iframe），
   嚴格遵守 docs/ai/frontend-performance.md 規範。
"""

import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from person_entity import PERSON_NAME, SITE_BASE, person_compact, person_full, person_ref

REPO_ROOT = Path(__file__).resolve().parent.parent
FLAMENCO_ROOT = REPO_ROOT / "flamenco"
DATA_PATH = FLAMENCO_ROOT / "data" / "posts.json"
POSTS_OUT_DIR = FLAMENCO_ROOT / "posts"

CAT_LABELS = {
    "flamenco": "💃 Flamenco 佛拉明哥",
    "world": "🌍 世界音樂",
    "latin": "🎵 Salsa / 拉丁",
    "life": "📝 隨筆與其他",
}

# 純靜態總目錄專用的精簡分類標籤，降低 616 筆清單的視覺雜訊與 HTML 體積
ARCHIVE_CAT_SHORT = {
    "flamenco": "Flamenco",
    "world": "世界音樂",
    "latin": "Salsa/拉丁",
    "life": "隨筆",
}


def render_lite_youtube(yt_id: str, title: str) -> str:
    """輸出符合全站效能規範的 Lite YouTube Embed HTML 片段（不含靜態 iframe）。"""
    safe_id = html.escape(yt_id, quote=True)
    safe_title = html.escape(title, quote=True)
    return (
        f'<div class="video-wrapper" data-yt-id="{safe_id}" data-yt-title="{safe_title}">'
        f'<button type="button" class="yt-lite-trigger" aria-label="播放影片：{safe_title}">'
        f'<img src="https://i.ytimg.com/vi/{safe_id}/hqdefault.jpg" alt="{safe_title}" loading="lazy" decoding="async">'
        f'<span class="yt-lite-play" aria-hidden="true">'
        f'<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>'
        f"</span></button></div>"
    )


def build_post_page(post: dict, prev_post: dict | None, next_post: dict | None) -> str:
    title_esc = html.escape(post["title"])
    desc_esc = html.escape(post["excerpt"] or post["title"], quote=True)
    date_esc = html.escape(post["date"])
    cat_label = CAT_LABELS.get(post["category"], post["category"])
    canonical = f"{SITE_BASE}/flamenco/posts/{post['slug']}.html"

    # 若文章含 YouTube 影片，最多於文首呈現前 3 支 Lite Embed 播放器，避免過多 DOM
    yt_ids = post.get("youtube_ids") or []
    videos_html = ""
    has_yt = len(yt_ids) > 0
    if has_yt:
        embeds = "\n".join(
            render_lite_youtube(vid, post["title"]) for vid in yt_ids[:3]
        )
        videos_html = f'<section class="flamenco-video-stack" aria-label="相關影音">{embeds}</section>'

    tags_html = "".join(
        f'<span class="flamenco-tag">#{html.escape(t)}</span>'
        for t in (post.get("tags") or [])
    )
    tags_block = (
        f'<div class="flamenco-card-tags" style="margin-top: 0.75rem;">{tags_html}</div>'
        if tags_html
        else ""
    )

    orig_url = post.get("original_url") or "https://flamenco-pachinko.blogspot.com/"
    orig_link = f'<a href="{html.escape(orig_url, quote=True)}" target="_blank" rel="noopener noreferrer">查看原 Blogger 存檔連結 ↗</a>'

    nav_prev = (
        f'<a href="./{html.escape(prev_post["slug"])}.html" class="article-nav-link prev">'
        f'<span class="article-nav-label">← 較新一篇</span>'
        f'<span class="article-nav-title">{html.escape(prev_post["title"])}</span></a>'
        if prev_post
        else "<div></div>"
    )
    nav_next = (
        f'<a href="./{html.escape(next_post["slug"])}.html" class="article-nav-link next">'
        f'<span class="article-nav-label">較舊一篇 →</span>'
        f'<span class="article-nav-title">{html.escape(next_post["title"])}</span></a>'
        if next_post
        else "<div></div>"
    )

    # 採用 @graph 結合 BlogPosting 與 BreadcrumbList，並透過共用 #person @id 串聯全站作者權威
    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BlogPosting",
                    "headline": post["title"],
                    "datePublished": post["published"],
                    "dateModified": post["updated"],
                    "url": canonical,
                    "inLanguage": "zh-TW",
                    "isAccessibleForFree": True,
                    "articleSection": cat_label,
                    "author": person_compact(),
                    "publisher": person_compact(),
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{SITE_BASE}/"},
                        {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{SITE_BASE}/dance/"},
                        {"@type": "ListItem", "position": 3, "name": "Flamenco 佛拉明哥典藏", "item": f"{SITE_BASE}/flamenco/"},
                        {"@type": "ListItem", "position": 4, "name": post["title"], "item": canonical},
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    yt_script = (
        '<script src="../../dance/knowledge/yt-lite.js" defer></script>'
        if has_yt
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title_esc} | Flamenco 佛拉明哥典藏 | SunPoChin</title>
  <meta name="description" content="{desc_esc}">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{html.escape(canonical, quote=True)}">
  <meta property="og:title" content="{title_esc}">
  <meta property="og:description" content="{desc_esc}">
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <script type="application/ld+json">{ld_json}</script>
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
  <link rel="stylesheet" href="../styles.css">
</head>
<body>
  <header class="site-header">
    <div class="container">
      <nav class="nav-bar" aria-label="文章導覽">
        <a href="../../" class="brand-link">
          <span class="brand-name">孫柏青</span>
          <span class="brand-title">SunPoChin</span>
        </a>
        <div class="nav-links">
          <a href="../../dance/" class="nav-link">💃 Dance 雙人舞</a>
          <a href="../" class="nav-link active" style="color: var(--flamenco-accent); font-weight: 700;">🌹 Flamenco 典藏</a>
          <a href="../../salsa/" class="nav-link">📖 Salsa 字彙表</a>
          <a href="../../work/" class="nav-btn">工程履歷 (/work/)</a>
        </div>
      </nav>
    </div>
  </header>

  <main class="main-content">
    <div class="container article-container">
      <nav class="breadcrumb" aria-label="麵包屑導覽" style="font-size: 0.875rem; color: var(--text-muted); margin-bottom: 1.25rem;">
        <a href="../../" style="color: inherit; text-decoration: none;">首頁</a> /
        <a href="../../dance/" style="color: inherit; text-decoration: none;">Dance 雙人舞</a> /
        <a href="../" style="color: var(--flamenco-accent); text-decoration: none; font-weight: 600;">Flamenco 佛拉明哥典藏</a>
      </nav>

      <article>
        <header class="article-header">
          <div class="flamenco-card-meta" style="margin-bottom: 0.75rem;">
            <span class="flamenco-cat-badge" data-cat="{html.escape(post['category'])}">{cat_label}</span>
            <time datetime="{date_esc}">{date_esc}</time>
          </div>
          <h1 class="article-title">{title_esc}</h1>
          {tags_block}
        </header>

        {videos_html}

        <div class="article-body flamenco-article-body">
          {post["content_html"]}
        </div>

        <aside class="flamenco-origin-box">
          <span>📚 收錄自 2005–2024 舊部落格完整備份（flamenco-pachinko.blogspot.com）</span>
          {orig_link}
        </aside>

        <nav class="article-nav" aria-label="上下篇文章導覽" style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 2rem;">
          {nav_prev}
          {nav_next}
        </nav>
      </article>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-content">
        <p>&copy; 2026 孫柏青 SunPoChin (Pachinko) &middot; Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a></p>
        <p class="footer-subtext"><a href="../">返回 Flamenco 典藏總覽</a> &bull; <a href="../archive/">616 篇年份總目錄</a> &bull; <a href="../../dance/">Dance 雙人舞門牌</a></p>
      </div>
    </div>
  </footer>
  {yt_script}
</body>
</html>
"""


def build_index_page(posts: list[dict]) -> str:
    cat_counts = Counter(p["category"] for p in posts)
    years = sorted({p["year"] for p in posts if p["year"].isdigit()}, reverse=True)
    year_options = "\n".join(
        f'<option value="{y}">{y} 年</option>' for y in years
    )

    # 預先靜態渲染最新 30 篇卡片供首屏快速顯示與零 JS 瀏覽
    initial_cards = []
    for p in posts[:30]:
        cat_label = CAT_LABELS.get(p["category"], p["category"])
        yt_count = len(p.get("youtube_ids") or [])
        yt_badge = (
            f'<span class="flamenco-yt-badge">▶ {yt_count} 支影片</span>'
            if yt_count > 0
            else ""
        )
        tags_html = "".join(
            f'<span class="flamenco-tag">#{html.escape(t)}</span>'
            for t in (p.get("tags") or [])[:5]
        )
        tags_block = (
            f'<div class="flamenco-card-tags">{tags_html}</div>' if tags_html else ""
        )
        excerpt_html = (
            f'<p class="flamenco-card-excerpt">{html.escape(p["excerpt"])}</p>'
            if p.get("excerpt")
            else ""
        )
        initial_cards.append(
            f'<a href="./posts/{html.escape(p["slug"])}.html" class="flamenco-card">'
            f'<div class="flamenco-card-meta">'
            f'<span class="flamenco-cat-badge" data-cat="{html.escape(p["category"])}">{cat_label}</span>'
            f'<time datetime="{html.escape(p["date"])}">{html.escape(p["date"])}</time>'
            f"{yt_badge}</div>"
            f'<h2 class="flamenco-card-title">{html.escape(p["title"])}</h2>'
            f"{excerpt_html}{tags_block}</a>"
        )

    # 主入口頁（/flamenco/）於 @graph 內保留完整 Person 實體（含 sameAs 與 knowsAbout）供知識圖譜聚合
    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Blog",
                    "name": "Flamenco 佛拉明哥與舊部落格典藏 | SunPoChin",
                    "description": f"完整備份自 flamenco-pachinko.blogspot.com（2005–2024），收錄 {len(posts)} 篇佛拉明哥曲式、歌詞翻譯、吉他與吟唱賞析、世界音樂及生活隨筆。",
                    "url": f"{SITE_BASE}/flamenco/",
                    "inLanguage": "zh-TW",
                    "author": person_ref(),
                    "publisher": person_ref(),
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{SITE_BASE}/"},
                        {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{SITE_BASE}/dance/"},
                        {"@type": "ListItem", "position": 3, "name": "Flamenco 佛拉明哥典藏", "item": f"{SITE_BASE}/flamenco/"},
                    ],
                },
                person_full(),
            ],
        },
        ensure_ascii=False,
    )

    return f"""<!--
  檔案用途：Flamenco 佛拉明哥與舊部落格典藏總覽頁 (/flamenco/index.html)
  為何由 scripts/build-flamenco.py 生成：
  1. 完整備份 flamenco-pachinko.blogspot.com 共 {len(posts)} 篇文章至站內靜態維護，避免外部 Blogger 連結失效。
  2. 首屏靜態渲染最新 30 篇卡片，並透過 posts-index.json 與懶載入 search-index.json 支援全量 616 篇分頁、年份與全文搜尋。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Flamenco 佛拉明哥與舊部落格典藏 ({len(posts)} 篇) | SunPoChin</title>
  <meta name="description" content="完整典藏孫柏青 Pachinko 自 2005 至 2024 年的 {len(posts)} 篇部落格文章，涵蓋 Flamenco 佛拉明哥歌詞翻譯、Cante 吟唱與吉他賞析、Fado / Sevdah 世界音樂與拉丁舞筆記。">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE_BASE}/flamenco/">
  <meta property="og:title" content="Flamenco 佛拉明哥與舊部落格典藏 ({len(posts)} 篇) | SunPoChin">
  <meta property="og:description" content="2005–2024 完整備份！收錄 {cat_counts['flamenco']} 篇佛拉明哥筆記與歌詞翻譯、世界音樂與舊部落格全文檢索。">
  <link rel="canonical" href="{SITE_BASE}/flamenco/">
  <script type="application/ld+json">{ld_json}</script>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg">
  <link rel="stylesheet" href="./styles.css">
</head>
<body>
  <header class="site-header life-header">
    <div class="container">
      <nav class="nav-bar" aria-label="全站導覽" style="margin-bottom: 1.5rem;">
        <a href="../" class="brand-link">
          <span class="brand-name">孫柏青</span>
          <span class="brand-title">SunPoChin</span>
        </a>
        <div class="nav-links">
          <a href="../" class="nav-link">首頁</a>
          <a href="../dance/" class="nav-link">💃 Dance 雙人舞</a>
          <a href="./" class="nav-link active" style="color: var(--flamenco-accent); font-weight: 700;">🌹 Flamenco 典藏</a>
          <a href="../salsa/" class="nav-link">📖 Salsa 字彙表</a>
          <a href="../work/" class="nav-btn">工程履歷 (/work/)</a>
        </div>
      </nav>

      <div class="section-meta">
        <span class="meta-label">FLAMENCO &amp; ARCHIVE</span>
        <span class="meta-badge-warm flamenco-badge">2005–2024 完整備份</span>
      </div>
      <h1 class="site-title life-title" style="font-size: 2.2rem; font-weight: 800; margin-top: 0.5rem; color: var(--text-main);">Flamenco 佛拉明哥與舊部落格典藏</h1>
      <p class="site-subtitle" style="font-size: 1.05rem; color: var(--text-muted); margin-top: 0.35rem;">
        完整抓取自 <a href="https://flamenco-pachinko.blogspot.com/" target="_blank" rel="noopener noreferrer" style="color: var(--flamenco-accent);">flamenco-pachinko.blogspot.com</a>，共收錄 <strong>{len(posts)}</strong> 篇文章（含 {cat_counts['flamenco']} 篇佛拉明哥歌詞翻譯、曲式、吉他與吟唱筆記）。
      </p>
      <div>
        <a href="./archive/" class="flamenco-archive-cta">📚 完整 {len(posts)} 篇年份總目錄（純文字索引） →</a>
      </div>
    </div>
  </header>

  <main class="main-content">
    <div class="container article-container">
      <section class="blog-controls" aria-label="篩選與搜尋">
        <div class="blog-filter-row" role="tablist" aria-label="主題分類">
          <button type="button" class="blog-pill is-active" data-group="all">全部典藏 <span class="blog-pill-count">{len(posts)}</span></button>
          <button type="button" class="blog-pill" data-group="flamenco">💃 佛拉明哥 Flamenco <span class="blog-pill-count">{cat_counts['flamenco']}</span></button>
          <button type="button" class="blog-pill" data-group="world">🌍 世界音樂 <span class="blog-pill-count">{cat_counts['world']}</span></button>
          <button type="button" class="blog-pill" data-group="latin">🎵 Salsa / 拉丁 <span class="blog-pill-count">{cat_counts['latin']}</span></button>
          <button type="button" class="blog-pill" data-group="life">📝 隨筆與其他 <span class="blog-pill-count">{cat_counts['life']}</span></button>
        </div>

        <div id="flamenco-sub-row" class="blog-series-row" hidden>
          <span style="font-size: 0.8rem; color: var(--text-muted); font-weight: 600;">細分主題：</span>
          <button type="button" class="blog-sub-pill is-active" data-sub="all">全部佛拉明哥</button>
          <button type="button" class="blog-sub-pill" data-sub="lyrics">✍️ 歌詞翻譯 Letras</button>
          <button type="button" class="blog-sub-pill" data-sub="cante-guitar">🎸 曲式 / 吉他 / 吟唱</button>
          <button type="button" class="blog-sub-pill" data-sub="events">🎬 電影與演出紀錄</button>
        </div>

        <div class="flamenco-controls-row">
          <div class="blog-search-wrap">
            <input type="search" id="flamenco-search-input" class="blog-search-input" placeholder="搜尋曲名、歌者（如 Morente, Camarón）、Palo 或內文關鍵字…" aria-label="搜尋文章">
            <button type="button" id="flamenco-search-clear" class="blog-search-clear" aria-label="清除搜尋" hidden>&times;</button>
          </div>
          <select id="flamenco-year-select" class="flamenco-select" aria-label="依年份篩選">
            <option value="all">全部年份 (2005–2024)</option>
            {year_options}
          </select>
          <select id="flamenco-sort-select" class="flamenco-select" aria-label="排序方式">
            <option value="newest">最新發布</option>
            <option value="oldest">最早發布</option>
          </select>
        </div>

        <div id="flamenco-result-status" style="font-size: 0.85rem; color: var(--text-muted);">
          共 {len(posts)} 篇典藏文章（目前顯示第 1–{min(30, len(posts))} 篇）
        </div>
      </section>

      <div id="flamenco-list" class="flamenco-grid">
        {"".join(initial_cards)}
      </div>

      <div id="flamenco-empty-state" class="blog-empty-state" hidden style="text-align: center; padding: 3rem 1rem;">
        <p style="color: var(--text-muted); margin-bottom: 1rem;">找不到符合條件的文章。</p>
        <button type="button" id="flamenco-reset-btn" class="flamenco-page-btn">重設所有篩選條件</button>
      </div>

      <nav id="flamenco-pagination" class="flamenco-pagination" aria-label="分頁導覽">
        <button type="button" id="flamenco-prev-btn" class="flamenco-page-btn" disabled>← 上一頁</button>
        <span id="flamenco-page-info" class="flamenco-page-info">第 1 / {(len(posts) + 29) // 30} 頁</span>
        <button type="button" id="flamenco-next-btn" class="flamenco-page-btn">下一頁 →</button>
      </nav>
      <div class="flamenco-archive-footer-link">
        <a href="./archive/" class="flamenco-archive-cta">📚 完整 {len(posts)} 篇年份總目錄（純文字索引） →</a>
      </div>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-content">
        <p>&copy; 2026 孫柏青 SunPoChin (Pachinko) &middot; Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a></p>
        <p class="footer-subtext"><a href="../dance/">Dance 雙人舞門牌</a> &bull; <a href="../dance/blog/">雙人舞新部落格</a> &bull; <a href="../work/">完整工程履歷 (/work/)</a></p>
      </div>
    </div>
  </footer>

  <script src="./flamenco.js" defer></script>
</body>
</html>
"""


def build_archive_page(posts: list[dict]) -> str:
    """生成零 JS 依賴的純靜態全目錄頁 /flamenco/archive/index.html。

    為何獨立提供純靜態總目錄頁：
    OAI-SearchBot、PerplexityBot、Claude-SearchBot 等多數 AI 爬蟲不執行前端 JS；
    /flamenco/index.html 為了首屏效能僅靜態渲染前 30 篇，因此透過 /flamenco/archive/
    一次輸出全部 616 篇靜態 HTML 超連結，徹底解除非 JS 爬蟲盲區並維持檔案小於 200 KB。
    """
    posts_by_year: dict[str, list[dict]] = {}
    for p in posts:
        yr = p["year"] if p["year"].isdigit() else "其他"
        posts_by_year.setdefault(yr, []).append(p)

    sorted_years = sorted(
        posts_by_year.keys(),
        key=lambda y: (0, -int(y)) if y.isdigit() else (1, 0),
    )

    year_nav_pills = "".join(
        f'<a href="#year-{y}" class="archive-year-pill">{y}<span>({len(posts_by_year[y])})</span></a>'
        for y in sorted_years
    )

    year_sections = []
    for y in sorted_years:
        items_html = []
        for p in posts_by_year[y]:
            cat = p["category"]
            short_cat = ARCHIVE_CAT_SHORT.get(cat, cat)
            date_esc = html.escape(p["date"])
            slug_esc = html.escape(p["slug"])
            title_esc = html.escape(p["title"])
            items_html.append(
                f'<li class="archive-item">'
                f'<time datetime="{date_esc}">{date_esc}</time>'
                f'<span class="flamenco-cat-badge" data-cat="{html.escape(cat)}">{short_cat}</span>'
                f'<a href="../posts/{slug_esc}.html">{title_esc}</a>'
                f"</li>"
            )
        year_sections.append(
            f'<section id="year-{y}" class="archive-year-section" aria-labelledby="heading-{y}">'
            f'<h2 id="heading-{y}" class="archive-year-heading">{y} 年'
            f'<span class="archive-year-count">共 {len(posts_by_year[y])} 篇</span></h2>'
            f'<ul class="archive-list">{"".join(items_html)}</ul>'
            f"</section>"
        )

    canonical = f"{SITE_BASE}/flamenco/archive/"
    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "name": f"Flamenco 佛拉明哥與舊部落格完整年份總目錄 ({len(posts)} 篇)",
                    "description": f"依年份（{sorted_years[0]}–{sorted_years[-1]}）完整列出孫柏青 Pachinko 自舊部落格備份之全部 {len(posts)} 篇佛拉明哥、世界音樂與拉丁音樂文章純靜態索引。",
                    "url": canonical,
                    "inLanguage": "zh-TW",
                    "isPartOf": {"@type": "Blog", "url": f"{SITE_BASE}/flamenco/"},
                    "author": person_compact(),
                    "publisher": person_compact(),
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{SITE_BASE}/"},
                        {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{SITE_BASE}/dance/"},
                        {"@type": "ListItem", "position": 3, "name": "Flamenco 佛拉明哥典藏", "item": f"{SITE_BASE}/flamenco/"},
                        {"@type": "ListItem", "position": 4, "name": "年份總目錄", "item": canonical},
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    return f"""<!--
  檔案用途：Flamenco 佛拉明哥與舊部落格完整年份總目錄 (/flamenco/archive/index.html)
  為何由 scripts/build-flamenco.py 生成：
  1. 零 JavaScript 依賴，直接輸出全部 {len(posts)} 篇文章的純 HTML 連結，供不執行 JS 的 AI 搜尋爬蟲與純文字瀏覽器一次抓取。
  2. 依年份（{sorted_years[0]}–{sorted_years[-1]}）分組並保持緊湊結構，兼顧手機瀏覽體驗與 < 200 KB 輕量檔案體積。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>完整 {len(posts)} 篇年份總目錄 | Flamenco 佛拉明哥典藏 | SunPoChin</title>
  <meta name="description" content="依年份（{sorted_years[0]}–{sorted_years[-1]}）一次瀏覽全部 {len(posts)} 篇 Flamenco 佛拉明哥歌詞翻譯、曲式、吉他、吟唱、世界音樂與舊部落格典藏純文字索引。">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="完整 {len(posts)} 篇年份總目錄 | Flamenco 佛拉明哥典藏 | SunPoChin">
  <meta property="og:description" content="零 JS 純靜態全目錄：{sorted_years[0]}–{sorted_years[-1]} 共 {len(posts)} 篇佛拉明哥與世界音樂文章一次查閱。">
  <link rel="canonical" href="{canonical}">
  <script type="application/ld+json">{ld_json}</script>
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
  <link rel="stylesheet" href="../styles.css">
</head>
<body>
  <header class="site-header life-header">
    <div class="container">
      <nav class="nav-bar" aria-label="全站導覽" style="margin-bottom: 1.5rem;">
        <a href="../../" class="brand-link">
          <span class="brand-name">孫柏青</span>
          <span class="brand-title">SunPoChin</span>
        </a>
        <div class="nav-links">
          <a href="../../" class="nav-link">首頁</a>
          <a href="../../dance/" class="nav-link">💃 Dance 雙人舞</a>
          <a href="../" class="nav-link active" style="color: var(--flamenco-accent); font-weight: 700;">🌹 Flamenco 典藏</a>
          <a href="../../salsa/" class="nav-link">📖 Salsa 字彙表</a>
          <a href="../../work/" class="nav-btn">工程履歷 (/work/)</a>
        </div>
      </nav>

      <nav class="breadcrumb" aria-label="麵包屑導覽" style="font-size: 0.875rem; color: var(--text-muted); margin-bottom: 0.75rem;">
        <a href="../../" style="color: inherit; text-decoration: none;">首頁</a> /
        <a href="../../dance/" style="color: inherit; text-decoration: none;">Dance 雙人舞</a> /
        <a href="../" style="color: inherit; text-decoration: none;">Flamenco 佛拉明哥典藏</a> /
        <span style="color: var(--flamenco-accent); font-weight: 600;">年份總目錄</span>
      </nav>

      <div class="section-meta">
        <span class="meta-label">COMPLETE ARCHIVE INDEX</span>
        <span class="meta-badge-warm flamenco-badge">{sorted_years[-1]}–{sorted_years[0]} 全量 {len(posts)} 篇</span>
      </div>
      <h1 class="site-title life-title" style="font-size: 2rem; font-weight: 800; margin-top: 0.5rem; color: var(--text-main);">Flamenco 典藏完整年份總目錄</h1>
      <p class="site-subtitle" style="font-size: 1rem; color: var(--text-muted); margin-top: 0.35rem;">
        本頁為純靜態 HTML 全文索引（免載入分頁腳本），一次列出全部 <strong>{len(posts)}</strong> 篇文章。若需要關鍵字搜尋或細分主題篩選，請前往 <a href="../" style="color: var(--flamenco-accent); font-weight: 600;">互動式典藏總覽頁 ↗</a>。
      </p>
    </div>
  </header>

  <main class="main-content">
    <div class="container article-container">
      <nav class="archive-year-nav" aria-label="年份快速跳轉">
        {year_nav_pills}
      </nav>
      {"".join(year_sections)}
    </div>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-content">
        <p>&copy; 2026 孫柏青 SunPoChin (Pachinko) &middot; Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a></p>
        <p class="footer-subtext"><a href="../">返回 Flamenco 互動總覽</a> &bull; <a href="../../dance/">Dance 雙人舞門牌</a> &bull; <a href="../../work/">完整工程履歷 (/work/)</a></p>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def build_flamenco_sitemap(posts: list[dict], today_iso: str) -> str:
    """產出包含 /flamenco/ 入口、/flamenco/archive/ 全目錄與全部 616 篇靜態文章頁的 sitemap-flamenco.xml。

    為何獨立拆出 sitemap-flamenco.xml：
    616 篇歷史典藏與主站頁面更新頻率不同，獨立子地圖可由建置腳本全自動維護精確 lastmod，
    同時避免人工維護主站 sitemap 時誤刪或遺漏任何一篇文章網址。
    """
    entries = [
        (
            "  <url>\n"
            f"    <loc>{SITE_BASE}/flamenco/</loc>\n"
            f"    <lastmod>{today_iso}</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n"
            "    <priority>0.9</priority>\n"
            "  </url>"
        ),
        (
            "  <url>\n"
            f"    <loc>{SITE_BASE}/flamenco/archive/</loc>\n"
            f"    <lastmod>{today_iso}</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n"
            "    <priority>0.85</priority>\n"
            "  </url>"
        ),
    ]
    for p in posts:
        lastmod = (p.get("updated") or p.get("published") or p["date"])[:10]
        loc = html.escape(f"{SITE_BASE}/flamenco/posts/{p['slug']}.html")
        entries.append(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            "    <changefreq>yearly</changefreq>\n"
            "    <priority>0.7</priority>\n"
            "  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def sync_sitemap_index_lastmod(today_iso: str) -> None:
    """同步更新 sitemap_index.xml 與向下相容 sitemap.xml 中的 sitemap-flamenco.xml lastmod。"""
    pattern = r"(<loc>https://sunpochin\.github\.io/sitemap-flamenco\.xml</loc>\s*<lastmod>)[^<]+(</lastmod>)"
    for idx_name in ("sitemap_index.xml", "sitemap.xml"):
        idx_path = REPO_ROOT / idx_name
        if idx_path.exists():
            idx_text = idx_path.read_text(encoding="utf-8")
            updated = re.sub(pattern, rf"\g<1>{today_iso}\g<2>", idx_text, count=1)
            idx_path.write_text(updated, encoding="utf-8")


def build_blogger_map(posts: list[dict]) -> dict[str, str]:
    """建立舊 Blogger 路徑（pathname）到新站獨立文章網址的 1 對 1 對照表。

    為何只用 pathname 當作鍵名：
    Google Blogger 會依讀者國家自動導向 .blogspot.com / .blogspot.tw / .blogspot.com.es，
    且行動版常附帶 ?m=1 查詢參數；以純 pathname（例如 /2015/10/foo.html）查表可完整相容
    所有網域變體與行動版網址，不會因主機名或參數不同而漏接。
    """
    mapping: dict[str, str] = {}
    for p in posts:
        orig_url = (p.get("original_url") or "").strip()
        if not orig_url:
            raise ValueError(f"文章缺少 original_url：{p['slug']}")
        path = urlparse(orig_url).path
        if not path or not path.startswith("/"):
            raise ValueError(f"文章 original_url 路徑異常：{p['slug']} -> {orig_url}")
        if path in mapping:
            raise ValueError(f"偵測到重複的 Blogger 舊路徑鍵名：{path}")
        mapping[path] = f"{SITE_BASE}/flamenco/posts/{p['slug']}.html"
    return dict(sorted(mapping.items()))


def build_blogger_bridge_js(post_count: int) -> str:
    """產出供舊 Blogger 主題 <head> 引入的單行搬遷橋接腳本（flamenco/blogger-bridge.js）。

    為何由 build-flamenco.py 自動產出而非手寫死：
    確保腳本內建的典藏總篇數、站點基底網址與對照表路徑永遠與建置資料同步，
    未來只需在單一腳本中開啟 AUTO_REDIRECT 即可統一控制舊站跳轉行為，無須再手動登入 Blogger 編輯 XML。
    使用純字串替換佔位符（而非 f-string），避免 JS/CSS 大括號跳脫錯誤。
    """
    template = r"""/*
 * flamenco/blogger-bridge.js — 舊 Blogger (flamenco-pachinko.blogspot.com) 搬遷橋接腳本
 * 由 scripts/build-flamenco.py 自動產出，共對應 __POST_COUNT__ 篇文章。
 *
 * 為何採用外部腳本而非直接寫死 616 條規則進 Blogger XML：
 * 1. Google Blogger API v3 不支援直接改寫主題 XML，只需在 Blogger 主題 </head> 前一次性貼上
 *    <script src="__SITE_BASE__/flamenco/blogger-bridge.js" defer></script>，日後所有對照表、
 *    Canonical 訊號、橫幅文案與自動跳轉開關皆可 100% 由本 GitHub repo 維護。
 * 2. 腳本載入即刻非同步讀取 CORS 友善的 blogger-map.json，優先更新 <link rel="canonical">
 *    讓 Googlebot 辨識文章主頁已搬遷，再於頁面頂部顯示搬遷導流橫幅。
 */
(function () {
  "use strict";

  var NEW_BASE = "__SITE_BASE__/flamenco/";
  var MAP_URL = "__SITE_BASE__/flamenco/blogger-map.json";
  var POST_COUNT = __POST_COUNT__;

  // 未來若欲啟用自動跳轉，將預設值改為 true，或於 Blogger <script> 加上 data-auto-redirect="true"
  // 網址帶上 ?noredirect=1 可強制停留在舊站方便站長驗證
  var scriptEl = document.currentScript;
  var AUTO_REDIRECT =
    Boolean(scriptEl && scriptEl.getAttribute("data-auto-redirect") === "true") || false;

  function hasNoRedirectParam() {
    try {
      return new URLSearchParams(window.location.search).get("noredirect") === "1";
    } catch (_err) {
      return false;
    }
  }

  function isHomepagePath(pathname) {
    return !pathname || pathname === "/" || pathname === "/index.html";
  }

  function isValidTarget(val) {
    return typeof val === "string" && val.indexOf(NEW_BASE) === 0;
  }

  function lookupFromMap(map, key) {
    if (Object.prototype.hasOwnProperty.call(map, key) && isValidTarget(map[key])) {
      return map[key];
    }
    return null;
  }

  function lookupTargetUrl(map, pathname) {
    if (!map || typeof map !== "object") return null;
    var direct = lookupFromMap(map, pathname);
    if (direct) return direct;

    // 容錯處理：去除尾端斜線或處理百分比編碼路徑
    var trimmed = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
    var trimmedHit = lookupFromMap(map, trimmed);
    if (trimmedHit) return trimmedHit;

    try {
      var decoded = decodeURIComponent(trimmed);
      var decodedHit = lookupFromMap(map, decoded);
      if (decodedHit) return decodedHit;
    } catch (_err) {
      // 忽略非法 URI 編碼，避免拋出例外中斷舊頁閱讀
    }
    return null;
  }

  function setCanonical(targetUrl) {
    try {
      var head = document.head || document.getElementsByTagName("head")[0];
      if (!head) return;

      // Blogger 預設主題可能已內建 <link rel="canonical">；覆寫第一筆並移除多餘重複標籤，避免訊號衝突
      var existing = head.querySelectorAll('link[rel="canonical"]');
      if (existing.length > 0) {
        existing[0].setAttribute("href", targetUrl);
        for (var i = 1; i < existing.length; i++) {
          existing[i].parentNode && existing[i].parentNode.removeChild(existing[i]);
        }
      } else {
        var link = document.createElement("link");
        link.setAttribute("rel", "canonical");
        link.setAttribute("href", targetUrl);
        head.appendChild(link);
      }
    } catch (_err) {
      // 安全降級，不拋出未捕捉例外影響舊站頁面渲染
    }
  }

  function injectBanner(targetUrl, isMatchedPost) {
    if (document.getElementById("spc-blogger-bridge-banner")) return;

    var mount = function () {
      if (!document.body || document.getElementById("spc-blogger-bridge-banner")) return;

      // 注入獨立前綴樣式，避免被舊 Blogger 主題 CSS 覆蓋導致按鈕或字色難以閱讀
      if (!document.getElementById("spc-blogger-bridge-style")) {
        var style = document.createElement("style");
        style.id = "spc-blogger-bridge-style";
        style.textContent =
          "#spc-blogger-bridge-banner{position:sticky;top:0;z-index:2147483000;background:linear-gradient(90deg,#7f1d1d,#b91c1c);color:#fff;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans TC',sans-serif;font-size:14px;line-height:1.5;box-shadow:0 2px 10px rgba(0,0,0,.18);padding:10px 14px;}" +
          "#spc-blogger-bridge-banner .spc-bb-inner{max-width:980px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;}" +
          "#spc-blogger-bridge-banner .spc-bb-text{margin:0;color:#fff;flex:1 1 280px;}" +
          "#spc-blogger-bridge-banner .spc-bb-actions{display:inline-flex;align-items:center;gap:8px;flex-shrink:0;}" +
          "#spc-blogger-bridge-banner .spc-bb-btn{display:inline-block;background:#fff;color:#991b1b !important;text-decoration:none !important;font-weight:700;padding:6px 14px;border-radius:999px;font-size:13px;white-space:nowrap;transition:opacity .15s ease;}" +
          "#spc-blogger-bridge-banner .spc-bb-btn:hover{opacity:.9;}" +
          "#spc-blogger-bridge-banner .spc-bb-close{background:transparent;border:1px solid rgba(255,255,255,.45);color:#fff;border-radius:999px;width:28px;height:28px;line-height:24px;text-align:center;cursor:pointer;font-size:16px;padding:0;}";
        (document.head || document.documentElement).appendChild(style);
      }

      var banner = document.createElement("aside");
      banner.id = "spc-blogger-bridge-banner";
      banner.setAttribute("role", "region");
      banner.setAttribute("aria-label", "網站搬遷通知");

      var inner = document.createElement("div");
      inner.className = "spc-bb-inner";

      var text = document.createElement("p");
      text.className = "spc-bb-text";
      text.textContent = isMatchedPost
        ? "✨ 本文章已完整搬遷典藏至 sunpochin.github.io/flamenco/，提供全文搜尋與曲式分類"
        : "✨ 本部落格已完整搬遷典藏至 sunpochin.github.io/flamenco/（共 " +
          POST_COUNT +
          " 篇），提供全文搜尋與曲式分類";

      var actions = document.createElement("div");
      actions.className = "spc-bb-actions";

      var cta = document.createElement("a");
      cta.className = "spc-bb-btn";
      cta.href = targetUrl;
      cta.textContent = "立即前往 →";
      cta.setAttribute("rel", "noopener");

      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "spc-bb-close";
      closeBtn.setAttribute("aria-label", "關閉搬遷通知");
      closeBtn.textContent = "×";
      closeBtn.addEventListener("click", function () {
        if (banner.parentNode) banner.parentNode.removeChild(banner);
      });

      actions.appendChild(cta);
      actions.appendChild(closeBtn);
      inner.appendChild(text);
      inner.appendChild(actions);
      banner.appendChild(inner);

      document.body.insertBefore(banner, document.body.firstChild);
    };

    if (document.body) {
      mount();
    } else {
      document.addEventListener("DOMContentLoaded", mount, { once: true });
    }
  }

  function applyMigration(targetUrl, isMatchedPost, isHomepage) {
    // 僅在首頁或精準對應至新站文章時才覆寫 canonical 與執行 AUTO_REDIRECT；
    // 未命中路徑（如標籤頁、歸檔頁）或 fetch 暫時失敗時僅顯示非侵入橫幅，避免覆寫原頁 canonical 或踢離正在閱讀的文章。
    if (isHomepage || isMatchedPost) {
      setCanonical(targetUrl);
      if (AUTO_REDIRECT && !hasNoRedirectParam()) {
        window.location.replace(targetUrl);
        return;
      }
    }
    injectBanner(targetUrl, isMatchedPost);
  }

  function init() {
    var pathname = window.location.pathname || "/";
    if (isHomepagePath(pathname)) {
      applyMigration(NEW_BASE, false, true);
      return;
    }

    if (typeof window.fetch !== "function") {
      applyMigration(NEW_BASE, false, false);
      return;
    }

    window
      .fetch(MAP_URL, { mode: "cors", credentials: "omit" })
      .then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then(function (map) {
        var matchedUrl = lookupTargetUrl(map, pathname);
        if (matchedUrl) {
          applyMigration(matchedUrl, true, false);
        } else {
          applyMigration(NEW_BASE, false, false);
        }
      })
      .catch(function () {
        // 網路異常或跨域受阻時僅顯示總覽導流橫幅，保留原頁 canonical 與正常閱讀體驗
        applyMigration(NEW_BASE, false, false);
      });
  }

  init();
})();
"""
    return (
        template.replace("__SITE_BASE__", SITE_BASE)
        .replace("__POST_COUNT__", str(post_count))
    )


def main() -> None:
    posts = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    POSTS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    today_iso = date.today().isoformat()

    # 1. 生成 616 篇靜態 HTML
    for i, post in enumerate(posts):
        prev_p = posts[i - 1] if i > 0 else None
        next_p = posts[i + 1] if i + 1 < len(posts) else None
        out_html = build_post_page(post, prev_p, next_p)
        (POSTS_OUT_DIR / f"{post['slug']}.html").write_text(out_html, encoding="utf-8")

    # 2. 生成輕量 posts-index.json（不含 content_html 與 plain_text，供前端瞬間篩選與分頁）
    posts_index = [
        {
            "slug": p["slug"],
            "title": p["title"],
            "date": p["date"],
            "year": p["year"],
            "category": p["category"],
            "sub_type": p["sub_type"],
            "tags": p["tags"],
            "excerpt": p["excerpt"],
            "ytCount": len(p.get("youtube_ids") or []),
        }
        for p in posts
    ]
    (FLAMENCO_ROOT / "posts-index.json").write_text(
        json.dumps(posts_index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 3. 生成懶載入全文檢索索引 search-index.json
    search_index = {p["slug"]: p["plain_text"] for p in posts}
    (FLAMENCO_ROOT / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 4. 生成總覽頁 index.html 與零 JS 全目錄頁 archive/index.html
    (FLAMENCO_ROOT / "index.html").write_text(build_index_page(posts), encoding="utf-8")
    archive_dir = FLAMENCO_ROOT / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    (archive_dir / "index.html").write_text(build_archive_page(posts), encoding="utf-8")

    # 5. 生成全量 sitemap-flamenco.xml 並同步 sitemap_index.xml
    (REPO_ROOT / "sitemap-flamenco.xml").write_text(
        build_flamenco_sitemap(posts, today_iso), encoding="utf-8"
    )
    sync_sitemap_index_lastmod(today_iso)

    # 6. 生成 Blogger 舊站搬遷對照表（blogger-map.json）與橋接腳本（blogger-bridge.js）
    blogger_map = build_blogger_map(posts)
    (FLAMENCO_ROOT / "blogger-map.json").write_text(
        json.dumps(blogger_map, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (FLAMENCO_ROOT / "blogger-bridge.js").write_text(
        build_blogger_bridge_js(len(posts)), encoding="utf-8"
    )

    print(
        f"✅ 已生成 {len(posts)} 篇 Flamenco 典藏頁面、posts-index.json、"
        "search-index.json、index.html、archive/index.html、sitemap-flamenco.xml、"
        f"blogger-map.json ({len(blogger_map)} 筆) 與 blogger-bridge.js"
    )


if __name__ == "__main__":
    main()

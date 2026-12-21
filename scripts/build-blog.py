#!/usr/bin/env python3
"""
scripts/build-blog.py — 雙人舞與拉丁音樂部落格（/dance/blog/）靜態頁面生成腳本

為何需要此腳本：
1. 以 dance/blog/posts/**/*.md 為唯一資料來源（Single Source of Truth），讓未來新增或修改歌詞翻譯、
   Podcast 訪談與樂評時，只需編輯純文字 Markdown 並執行本腳本，不必手動維護 60 份 HTML 樣板。
2. 零外部套件依賴（僅用 Python 標準函式庫），確保在本機與任何 CI 環境都能穩定重現。
3. 自動將所有 YouTube 嵌入（含原 GitBook {% embed %} 與舊 <iframe>）轉為全站規範的
   Lite YouTube Embed（靜態封面圖＋點擊才載入 iframe），符合 docs/ai/frontend-performance.md。
"""

import html
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOG_ROOT = REPO_ROOT / "dance" / "blog"
POSTS_ROOT = BLOG_ROOT / "posts"
SITE_BASE = "https://sunpochin.github.io"

GROUP_LABELS = {
    "lyrics": "✍️ 歌詞翻譯",
    "podcast": "🎙️ Podcast 與訪談",
    "new-releases": "💿 新發行樂評",
}

SERIES_META = {
    "salsa-lyrics": ("🎵 Salsa 歌詞翻譯", "lyrics"),
    "zouk-lyrics": ("🌊 Zouk / Lambada 歌詞", "lyrics"),
    "behind-the-shine": ("✨ Behind the Shine", "podcast"),
    "podcast-translations": ("🎙️ Podcast 翻譯", "podcast"),
    "zouknerds": ("🎧 ZoukNerds", "podcast"),
    "salsa-language": ("🗣️ Salsa Language", "podcast"),
    "new-releases": ("💿 藝人新發行樂評", "new-releases"),
}


@dataclass
class Post:
    folder: str
    slug: str
    title: str
    group: str
    series: str
    series_label: str
    date_iso: str
    updated_iso: str
    description: str
    cover: str
    tags: list[str]
    order: int
    body_md: str
    read_minutes: int = 3
    has_youtube: bool = False
    body_html: str = ""
    rel_url: str = ""
    canonical_url: str = ""


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    """解析標準 YAML frontmatter（支援字串、數字與字串陣列，無須額外 PyYAML 依賴）。"""
    if not raw.startswith("---\n"):
        return {}, raw
    parts = raw.split("---\n", 2)
    if len(parts) < 3:
        return {}, raw
    meta: dict = {}
    for line in parts[1].splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                meta[key] = []
            else:
                meta[key] = [
                    item.strip().strip('"').strip("'")
                    for item in re.findall(r'"(?:\\.|[^"])*"|\'(?:\\.|[^\'])*\'|[^,]+', inner)
                ]
        elif val.startswith('"') and val.endswith('"'):
            meta[key] = bytes(val[1:-1], "utf-8").decode("unicode_escape") if "\\u" in val else val[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        elif val.startswith("'") and val.endswith("'"):
            meta[key] = val[1:-1]
        elif val.isdigit():
            meta[key] = int(val)
        else:
            meta[key] = val
    return meta, parts[2].lstrip("\n")


def extract_youtube_id(url: str) -> tuple[str, str]:
    """從各類 YouTube 網址萃取 video ID 與保留查詢參數（如 list、start）。"""
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower()
    qs = parse_qs(parsed.query)
    yt_id = ""
    if "youtu.be" in host:
        yt_id = parsed.path.strip("/").split("/")[0]
    elif "youtube.com" in host or "youtube-nocookie.com" in host:
        if parsed.path.startswith("/watch"):
            yt_id = qs.get("v", [""])[0]
        elif parsed.path.startswith(("/embed/", "/shorts/", "/live/")):
            yt_id = parsed.path.split("/")[2] if len(parsed.path.split("/")) > 2 else ""
    extra = []
    if "list" in qs and qs["list"][0]:
        extra.append(f"list={qs['list'][0]}")
    if "t" in qs and qs["t"][0]:
        secs = re.sub(r"\D", "", qs["t"][0])
        if secs:
            extra.append(f"start={secs}")
    elif "start" in qs and qs["start"][0]:
        extra.append(f"start={qs['start'][0]}")
    return yt_id, "&".join(extra)


def render_lite_youtube(yt_id: str, extra_query: str, title: str) -> str:
    """產出符合全站前端效能規範的 Lite YouTube 靜態封面圖＋點擊載入結構。"""
    safe_id = html.escape(yt_id)
    safe_title = html.escape(title)
    query_attr = f' data-yt-query="{html.escape(extra_query)}"' if extra_query else ""
    return (
        f'<div class="video-wrapper" data-yt-id="{safe_id}"{query_attr} data-yt-title="{safe_title}">\n'
        f'  <button type="button" class="yt-lite-trigger" aria-label="播放影片：{safe_title}">\n'
        f'    <img src="https://i.ytimg.com/vi/{safe_id}/hqdefault.jpg" alt="{safe_title}" loading="lazy" decoding="async">\n'
        f'    <span class="yt-lite-play" aria-hidden="true">\n'
        f'      <svg viewBox="0 0 68 48" width="68" height="48"><path fill="#ff0000" d="M66.52 7.74c-.78-2.93-2.49-5.41-5.42-6.19C55.79.13 34 0 34 0S12.21.13 6.9 1.55c-2.93.78-4.63 3.26-5.42 6.19C.06 13.05 0 24 0 24s.06 10.95 1.48 16.26c.78 2.93 2.49 5.41 5.42 6.19C12.21 47.87 34 48 34 48s21.79-.13 27.1-1.55c2.93-.78 4.64-3.26 5.42-6.19C67.94 34.95 68 24 68 24s-.06-10.95-1.48-16.26z"/><path fill="#fff" d="M45 24 27 14v20"/></svg>\n'
        f'    </span>\n'
        f'  </button>\n'
        f'</div>'
    )


def format_inline(text: str) -> str:
    """轉換行內 Markdown（行內程式碼、圖片、連結、粗斜體、刪除線與 GitBook 跳脫字元）。"""
    placeholders: list[str] = []

    def stash(html_snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(html_snippet)
        return f"\x00PH{idx}\x00"

    # 1. 保留現有的安全 <a href="...">...</a> 與 <br> 標籤
    text = re.sub(
        r'<a\s+href="([^"]+)"[^>]*>(.*?)</a>',
        lambda m: stash(
            f'<a href="{html.escape(m.group(1), quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(m.group(2))}</a>'
        ),
        text,
        flags=re.I,
    )
    text = re.sub(r"<br\s*/?>", lambda _: stash("<br>"), text, flags=re.I)

    # 2. 行內程式碼 `...`
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"),
        text,
    )

    # 3. 圖片 ![alt](url)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)",
        lambda m: stash(
            f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}" loading="lazy" decoding="async">'
        ),
        text,
    )

    # 4. Markdown 連結 [label](url)（支援單層成對括號如 Wikipedia 條目網址）
    def repl_link(m: re.Match) -> str:
        label = m.group(1)
        url = m.group(2).strip()
        is_ext = url.startswith(("http://", "https://"))
        attrs = ' target="_blank" rel="noopener noreferrer"' if is_ext else ""
        # 連結文字內部可能含有粗體或斜體，遞迴做輕量處理
        inner = html.escape(re.sub(r"\\([\-_&\.\(\)\[\]#\*!])", r"\1", label))
        inner = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", inner)
        return stash(f'<a href="{html.escape(url, quote=True)}"{attrs}>{inner}</a>')

    text = re.sub(r"\[([^\]]+)\]\(((?:[^()\s]+|\([^()\s]*\))+)(?:\s+\"[^\"]*\")?\)", repl_link, text)

    # 5. <https://...> 自動連結
    text = re.sub(
        r"<(https?://[^>]+)>",
        lambda m: stash(
            f'<a href="{html.escape(m.group(1), quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(m.group(1))}</a>'
        ),
        text,
    )

    # 6. 處理 GitBook 常見反斜線跳脫（如 \& \- \. \_）並跳脫剩餘 HTML
    text = re.sub(r"\\([\-_&\.\(\)\[\]#\*!~>])", r"\1", text)
    text = html.escape(text, quote=False)

    # 7. 粗斜體、粗體、斜體、刪除線
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
    # 避免把網址或英文底線誤判為斜體，只對成對 *...* 做斜體處理
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)

    # 8. 裸網址自動連結（避開已被 stash 的連結）
    text = re.sub(
        r"(?<!['\"=])(https?://[^\s<>\x00]+)",
        lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a>',
        text,
    )

    # 9. 還原佔位符
    for idx, snippet in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", snippet)
    return text


def markdown_to_html(md_text: str, page_title: str) -> tuple[str, bool]:
    """
    將 Markdown 正文轉為結構化 HTML，並回傳 (html_content, has_youtube)。
    為何自行實作區塊解析器：
    1. 能精準支援歌詞常用的行尾反斜線硬換行（\\ -> <br>）。
    2. 能直接把 {% embed url="..." %} 與舊 YouTube <iframe> 轉為 Lite YouTube Facade。
    """
    lines = md_text.replace("\r\n", "\n").splitlines()
    out: list[str] = []
    has_youtube = False
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # 空行
        if not stripped:
            i += 1
            continue

        # HTML 註解單行略過
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            i += 1
            continue

        # GitBook {% embed url="..." %}
        embed_m = re.match(r'^\{%\s*embed\s+url="([^"]+)"\s*%\}$', stripped)
        if embed_m:
            url = embed_m.group(1)
            yt_id, extra = extract_youtube_id(url)
            if yt_id:
                out.append(render_lite_youtube(yt_id, extra, page_title))
                has_youtube = True
            else:
                out.append(
                    f'<p><a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(url)}</a></p>'
                )
            i += 1
            continue

        # 舊版 YouTube <iframe> 自動降級為 Lite YouTube Embed，嚴守全站零初始 iframe 憲法
        iframe_m = re.search(r'<iframe[^>]+src="([^"]+)"', stripped, flags=re.I)
        if iframe_m:
            yt_id, extra = extract_youtube_id(iframe_m.group(1))
            if yt_id:
                out.append(render_lite_youtube(yt_id, extra, page_title))
                has_youtube = True
            i += 1
            continue

        # Fenced Code Block ```
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 略過結束 ```
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # 水平分隔線（--- / *** / ___）
        if re.match(r"^(\*\s*){3,}$|^(\-\s*){3,}$|^(_\s*){3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # 標題 # ~ ######（將正文中的 H1 降階為 H2，確保全頁僅有單一 <h1>）
        heading_m = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", stripped)
        if heading_m:
            level = max(2, min(4, len(heading_m.group(1))))
            out.append(f"<h{level}>{format_inline(heading_m.group(2))}</h{level}>")
            i += 1
            continue

        # GFM 表格（| col | col | 搭配下一行 | --- | --- |）
        if (
            stripped.startswith("|")
            and stripped.endswith("|")
            and i + 1 < n
            and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip())
        ):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{format_inline(h)}</th>" for h in headers)
            tbody_rows = []
            for r in rows:
                tds = "".join(f"<td>{format_inline(c)}</td>" for c in r)
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="table-responsive"><table class="music-structure-table">'
                f"<thead><tr>{thead}</tr></thead>"
                f"<tbody>{''.join(tbody_rows)}</tbody>"
                "</table></div>"
            )
            continue

        # 引言區塊 >
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner_html, inner_yt = markdown_to_html("\n".join(bq_lines), page_title)
            has_youtube = has_youtube or inner_yt
            out.append(f"<blockquote>{inner_html}</blockquote>")
            continue

        # 無序清單 (- / * / +)
        if re.match(r"^[-*+]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                i += 1
                # 吸收縮排延續行
                while i < n and lines[i].startswith(("  ", "\t")) and not re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i]):
                    cont = lines[i].strip()
                    if cont:
                        item_text += "<br>" + cont
                    i += 1
                items.append(f"<li>{format_inline(item_text)}</li>")
            out.append("<ul>\n" + "\n".join(items) + "\n</ul>")
            continue

        # 有序清單 (1. / 2.)
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                i += 1
                while i < n and lines[i].startswith(("  ", "\t")) and not re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i]):
                    cont = lines[i].strip()
                    if cont:
                        item_text += "<br>" + cont
                    i += 1
                items.append(f"<li>{format_inline(item_text)}</li>")
            out.append("<ol>\n" + "\n".join(items) + "\n</ol>")
            continue

        # 一般段落（特別支援 Setext `----` 標題與歌詞行尾 `\` 硬換行）
        para_lines = []
        while i < n:
            cur = lines[i]
            cur_s = cur.strip()
            if not cur_s:
                break
            if re.match(r"^(\*\s*){3,}$|^(\-\s*){3,}$|^(_\s*){3,}$", cur_s):
                # 若緊接在段落第一行後方出現 -----，在原 GitBook 歌詞裡多為分隔線，不誤轉成大標題
                break
            if (
                cur_s.startswith(("#", ">", "```", "{%", "<iframe"))
                or re.match(r"^[-*+]\s+", cur_s)
                or re.match(r"^\d+\.\s+", cur_s)
                or (cur_s.startswith("|") and cur_s.endswith("|"))
            ):
                break
            para_lines.append(cur)
            i += 1

        if para_lines:
            rendered_parts = []
            for idx, pl in enumerate(para_lines):
                hard_break = pl.rstrip().endswith("\\") or pl.endswith("  ")
                clean_pl = pl.rstrip()[:-1].rstrip() if pl.rstrip().endswith("\\") else pl.strip()
                rendered_parts.append(format_inline(clean_pl))
                if idx < len(para_lines) - 1:
                    rendered_parts.append("<br>" if hard_break else "\n")
            out.append(f"<p>{''.join(rendered_parts)}</p>")

    return "\n\n".join(out), has_youtube


def estimate_read_minutes(text: str) -> int:
    """以中文字數約 320 字/分估算閱讀時間（最少 1 分鐘）。"""
    plain = re.sub(r"https?://\S+|\{%.*?%\}|<[^>]+>|[^\w\u4e00-\u9fff]+", "", text)
    return max(1, math.ceil(len(plain) / 340))


def extract_plain_text_for_search(md_text: str) -> str:
    """
    將 Markdown 正文清為可全文檢索的純文字（保留西文／葡文重音字元以利顯示命中片段）。
    為何獨立輸出到 search-index.json 而非塞入 index.html：
    60 篇文章正文合計約 900 KB，若直接塞進 index.html 的 data-search 會拖慢首屏載入；
    改由 search-index.json 在使用者聚焦或輸入搜尋框時才懶載入（lazy-load），兼顧首屏速度與全文檢索。
    """
    txt = re.sub(r"<!--.*?-->", " ", md_text, flags=re.S)
    txt = re.sub(r"\{%.*?%\}", " ", txt)
    txt = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"https?://\S+", " ", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\\([\-_&\.\(\)\[\]#\*!~>])", r"\1", txt)
    txt = re.sub(r"[#*`>_~|\\]+", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def format_display_time(iso_str: str) -> str:
    """將 ISO 8601 時間格式化為 YYYY-MM-DD HH:mm。"""
    m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})", iso_str)
    if m:
        return f"{m.group(1)} {m.group(2)}"
    return iso_str[:10]


def extract_faq_items(md_text: str) -> list[dict]:
    """
    從 Markdown「## 常見問題」區塊自動擷取問答項目，轉為 FAQPage JSON-LD（AIEO 強化）。
    為何自動擷取：確保文章內文與結構化問答單一來源同步，避免手動維護兩份重複文字。
    """
    faq_m = re.search(r"^##\s+常見問題[^\n]*\n(.*?)(?=^##\s+|\Z)", md_text, flags=re.M | re.S)
    if not faq_m:
        return []
    block = faq_m.group(1)
    items: list[dict] = []
    for q_m in re.finditer(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*\n((?:\s{2,}.+\n?)+)", block, flags=re.M):
        question = q_m.group(1).strip()
        answer = " ".join(line.strip() for line in q_m.group(2).splitlines() if line.strip())
        # 剝除 Markdown 粗斜體與連結語法，保持 JSON-LD 純文字乾淨
        answer = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", answer)
        answer = re.sub(r"[*_`]", "", answer)
        if question and answer:
            items.append(
                {
                    "@type": "Question",
                    "name": question,
                    "acceptedAnswer": {"@type": "Answer", "text": answer},
                }
            )
    return items


def render_article_page(post: Post, prev_post: Post | None, next_post: Post | None) -> str:
    """產出單篇靜態 HTML 文章頁，包含 SEO JSON-LD、麵包屑、Vercount/GoatCounter 與上下篇導覽。"""
    group_label = GROUP_LABELS.get(post.group, post.series_label)
    series_badge = SERIES_META.get(post.series, (post.series_label, post.group))[0]
    keywords = ", ".join(dict.fromkeys(post.tags + ["雙人舞", "拉丁音樂", "孫柏青", "Pachinko"]))

    article_ld: dict = {
        "@type": "Article",
        "headline": post.title,
        "description": post.description,
        "url": post.canonical_url,
        "inLanguage": "zh-TW",
        "isAccessibleForFree": True,
        "keywords": post.tags,
        "datePublished": post.date_iso,
        "dateModified": post.updated_iso,
        "articleSection": post.series_label,
        "author": {
            "@type": "Person",
            "name": "孫柏青 SunPoChin (Pachinko)",
            "url": f"{SITE_BASE}/",
        },
        "publisher": {
            "@type": "Person",
            "name": "孫柏青 SunPoChin (Pachinko)",
        },
    }
    if post.cover:
        article_ld["image"] = post.cover

    breadcrumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{SITE_BASE}/"},
            {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{SITE_BASE}/dance/"},
            {"@type": "ListItem", "position": 3, "name": "雙人舞部落格", "item": f"{SITE_BASE}/dance/blog/"},
            {
                "@type": "ListItem",
                "position": 4,
                "name": group_label,
                "item": f"{SITE_BASE}/dance/blog/?category={post.group}",
            },
            {"@type": "ListItem", "position": 5, "name": post.title, "item": post.canonical_url},
        ],
    }

    graph: list[dict] = [article_ld, breadcrumb_ld]
    faq_items = extract_faq_items(post.body_md)
    if faq_items:
        graph.append({"@type": "FAQPage", "mainEntity": faq_items})

    jsonld = {"@context": "https://schema.org", "@graph": graph}

    cover_block = ""
    if post.cover:
        cover_block = (
            f'        <div class="article-album-hero">\n'
            f'          <img src="{html.escape(post.cover, quote=True)}" alt="{html.escape(post.title, quote=True)} 專輯封面" loading="lazy" decoding="async">\n'
            f'          <div class="article-album-caption">\n'
            f'            <strong>{html.escape(post.title)}</strong>\n'
            f'            <span>{html.escape(post.series_label)} · 收錄於孫柏青 Pachinko 雙人舞與拉丁音樂部落格</span>\n'
            f'          </div>\n'
            f'        </div>\n'
        )

    pager_items = []
    if prev_post:
        pager_items.append(
            f'          <a href="../{html.escape(prev_post.rel_url, quote=True)}" class="pager-link">\n'
            f'            <span class="pager-dir">← 上一篇（同分類）</span>\n'
            f'            <span class="pager-title">{html.escape(prev_post.title)}</span>\n'
            f'          </a>'
        )
    else:
        pager_items.append(
            f'          <a href="../?category={html.escape(post.group, quote=True)}" class="pager-link">\n'
            f'            <span class="pager-dir">← 回到分類列表</span>\n'
            f'            <span class="pager-title">瀏覽更多「{html.escape(group_label)}」文章</span>\n'
            f'          </a>'
        )

    if next_post:
        pager_items.append(
            f'          <a href="../{html.escape(next_post.rel_url, quote=True)}" class="pager-link is-next">\n'
            f'            <span class="pager-dir">下一篇（同分類） →</span>\n'
            f'            <span class="pager-title">{html.escape(next_post.title)}</span>\n'
            f'          </a>'
        )
    else:
        pager_items.append(
            f'          <a href="../" class="pager-link is-next">\n'
            f'            <span class="pager-dir">全部文章 →</span>\n'
            f'            <span class="pager-title">返回雙人舞部落格總覽</span>\n'
            f'          </a>'
        )

    yt_script = '  <script defer src="../../knowledge/yt-lite.js"></script>\n' if post.has_youtube else ""
    og_image_tag = f'  <meta property="og:image" content="{html.escape(post.cover, quote=True)}">\n' if post.cover else ""
    # 為歌詞分類加上專屬 class，讓雙語逐句翻譯能套用成對排版而不影響其他文章的通用 blockquote
    article_cls = "article-body is-lyrics-article" if post.group == "lyrics" else "article-body"

    return f"""<!--
  檔案用途：雙人舞部落格單篇文章頁（由 scripts/build-blog.py 依據 dance/blog/posts/{post.folder}/{post.slug}.md 自動生成）
  為何由腳本統一產出：確保 60 篇文章一致遵循 Lite YouTube Embed、SEO JSON-LD、時間戳記與全站謙遜播歌者稱謂規範。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>{html.escape(post.title)} | SunPoChin 雙人舞部落格</title>
  <meta name="description" content="{html.escape(post.description, quote=True)}">
  <meta name="keywords" content="{html.escape(keywords, quote=True)}">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">

  <meta property="og:type" content="article">
  <meta property="og:url" content="{html.escape(post.canonical_url, quote=True)}">
  <meta property="og:title" content="{html.escape(post.title, quote=True)}">
  <meta property="og:description" content="{html.escape(post.description, quote=True)}">
{og_image_tag}
  <link rel="canonical" href="{html.escape(post.canonical_url, quote=True)}">
  <script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False, indent=2)}
  </script>

  <link rel="icon" type="image/svg+xml" href="../../../favicon.svg">
  <link rel="stylesheet" href="../styles.css">
</head>
<body>

  <header class="site-header" style="padding: 2.5rem 0 1.25rem;">
    <div class="article-container">

      <nav class="breadcrumb-nav" aria-label="路徑導覽">
        <a href="../../../" class="breadcrumb-link">
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
          首頁
        </a>
        <span class="breadcrumb-separator">/</span>
        <a href="../../" class="breadcrumb-link"><span aria-hidden="true">💃</span> Dance 雙人舞筆記</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../" class="breadcrumb-link"><span aria-hidden="true">✍️</span> 雙人舞部落格</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../?category={html.escape(post.group, quote=True)}" class="breadcrumb-link">{html.escape(group_label)}</a>
      </nav>

      <div style="margin-bottom: 1rem;">
        <span class="blog-cat-badge group-{html.escape(post.group, quote=True)}">{html.escape(series_badge)}</span>
      </div>
      <h1 class="article-title">{html.escape(post.title)}</h1>

      <div class="article-meta-row">
        <div class="article-meta-item">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
          <span>孫柏青 Pachinko (Salsa/Bachata 播歌者 &amp; Social Dancer)</span>
        </div>
        <div class="article-meta-item">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span>閱讀時間約 {post.read_minutes} 分鐘</span>
        </div>
        <div class="article-meta-item">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <span>發布於 <time class="article-published-time" datetime="{html.escape(post.date_iso, quote=True)}">{format_display_time(post.date_iso)}</time> · 最後更新 <time class="article-modified-time" datetime="{html.escape(post.updated_iso, quote=True)}">{format_display_time(post.updated_iso)}</time></span>
        </div>
        <div id="vercount_container_page_pv" class="article-meta-item" style="display: none;">
          <span class="article-meta-item-inner">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <span>瀏覽 <span id="vercount_value_page_pv">—</span> 次</span>
          </span>
        </div>
        <div id="goatcounter_container_page_uv" class="article-meta-item" data-goatcounter-site="pachinko" style="display: none;">
          <span class="article-meta-item-inner">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span><span id="goatcounter_value_page_uv">—</span> 人讀過</span>
          </span>
        </div>
      </div>

    </div>
  </header>

  <main class="main-content">
    <div class="article-container">
      <article class="{article_cls}">
{cover_block}
{post.body_html}

        <nav class="article-pager" aria-label="文章上下篇導覽">
{chr(10).join(pager_items)}
        </nav>

      </article>
    </div>
  </main>

  <footer class="site-footer" style="margin-top: 4rem;">
    <div class="article-container">
      <div class="footer-content" style="text-align: center;">
        <!-- 依作者偏好採 CC BY 4.0 開放授權，取代傳統 All rights reserved 以利社群分享引用 -->
        <p>&copy; <span id="year">2026</span> 孫柏青 SunPoChin (Pachinko) &middot; Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">CC BY 4.0</a></p>
        <p style="margin-top: 0.5rem; font-size: 0.875rem; color: var(--text-muted);">
          <a href="../" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">← 返回雙人舞部落格列表</a>
          &bull;
          <a href="../../" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">Dance 雙人舞專區</a>
          &bull;
          <a href="../../../" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">首頁作品集</a>
        </p>
      </div>
    </div>
  </footer>

  <script>
    document.addEventListener('DOMContentLoaded', () => {{
      const yearEl = document.getElementById('year');
      if (yearEl) yearEl.textContent = new Date().getFullYear();
    }});
  </script>
{yt_script}  <script defer src="https://events.vercount.one/js"></script>
  <script data-goatcounter="https://pachinko.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
  <script defer src="../../../assets/js/goatcounter-views.js"></script>
</body>
</html>
"""


def render_index_page(posts: list[Post]) -> str:
    """產出 /dance/blog/index.html 總覽列表頁，包含全部 60 篇靜態卡片與篩選工具列。"""
    counts = {"all": len(posts), "lyrics": 0, "podcast": 0, "new-releases": 0}
    series_counts: dict[str, int] = {}
    for p in posts:
        counts[p.group] = counts.get(p.group, 0) + 1
        series_counts[p.series] = series_counts.get(p.series, 0) + 1

    # 依最新發布日期優先排序作為預設靜態呈現順序
    sorted_posts = sorted(posts, key=lambda p: (p.date_iso, -p.order), reverse=True)

    cards_html = []
    blog_posts_ld = []
    for p in sorted_posts:
        series_badge = SERIES_META.get(p.series, (p.series_label, p.group))[0]
        search_tokens = " ".join([p.title, p.description, p.series_label, " ".join(p.tags)]).lower()
        thumb_html = ""
        if p.cover:
            thumb_html = (
                f'\n          <div class="blog-card-thumb">\n'
                f'            <img src="{html.escape(p.cover, quote=True)}" alt="{html.escape(p.title, quote=True)} 封面" loading="lazy" decoding="async">\n'
                f'          </div>'
            )

        cards_html.append(
            f"""        <a href="./{html.escape(p.rel_url, quote=True)}" class="blog-card" data-post-id="{html.escape(p.rel_url, quote=True)}" data-group="{html.escape(p.group, quote=True)}" data-series="{html.escape(p.series, quote=True)}" data-date="{html.escape(p.date_iso, quote=True)}" data-order="{p.order}" data-search="{html.escape(search_tokens, quote=True)}">
          <div class="blog-card-main">
            <div class="blog-card-meta">
              <span class="blog-cat-badge group-{html.escape(p.group, quote=True)}">{html.escape(series_badge)}</span>
              <time datetime="{html.escape(p.date_iso, quote=True)}">{p.date_iso[:10]}</time>
              <span>· 約 {p.read_minutes} 分鐘</span>
            </div>
            <h2 class="blog-card-title">{html.escape(p.title)}</h2>
            <p class="blog-card-excerpt">{html.escape(p.description)}</p>
            <p class="blog-card-match" hidden></p>
            <div class="blog-card-footer">
              <span>孫柏青 Pachinko</span>
              <span class="blog-card-cta">閱讀全文 →</span>
            </div>
          </div>{thumb_html}
        </a>"""
        )

        blog_posts_ld.append(
            {
                "@type": "BlogPosting",
                "headline": p.title,
                "url": p.canonical_url,
                "datePublished": p.date_iso,
                "articleSection": p.series_label,
            }
        )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Blog",
                "name": "Salsa, BrZouk, Bachata 歌詞翻譯與雙人舞部落格 | SunPoChin",
                "description": f"孫柏青 Pachinko 的站內雙人舞與拉丁音樂部落格，完整收錄 {len(posts)} 篇經典舞曲繁中歌詞翻譯、Behind the Shine / ZoukNerds / Salsa Language 國外 Podcast 全文翻譯，以及拉丁藝人新發行樂評。",
                "url": f"{SITE_BASE}/dance/blog/",
                "inLanguage": "zh-TW",
                "author": {
                    "@type": "Person",
                    "name": "孫柏青 SunPoChin (Pachinko)",
                    "url": f"{SITE_BASE}/",
                },
                "blogPost": blog_posts_ld,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{SITE_BASE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{SITE_BASE}/dance/"},
                    {"@type": "ListItem", "position": 3, "name": "雙人舞部落格", "item": f"{SITE_BASE}/dance/blog/"},
                ],
            },
        ],
    }

    sub_pills = [
        '<button type="button" class="blog-sub-pill is-active" data-series="all" data-parent-group="all" aria-pressed="true">全部系列</button>'
    ]
    for s_key, (s_label, parent_g) in SERIES_META.items():
        if parent_g == "new-releases":
            continue
        cnt = series_counts.get(s_key, 0)
        if cnt == 0:
            continue
        sub_pills.append(
            f'<button type="button" class="blog-sub-pill" data-series="{html.escape(s_key)}" data-parent-group="{html.escape(parent_g)}" aria-pressed="false">'
            f"{html.escape(s_label)} ({cnt})</button>"
        )

    return f"""<!--
  檔案用途：雙人舞與拉丁音樂部落格總覽頁 (/dance/blog/index.html)
  為何由 scripts/build-blog.py 生成：
  1. 原 Hashnode 歌詞部落格已失效（404），原 GitBook（social-dancing-notes）共 {len(posts)} 篇文章已完整移轉至站內靜態維護。
  2. 總覽頁預先靜態輸出全部卡片，不呼叫外部 API、亦不灌水單篇瀏覽數，同時支援分類膠囊、子系列、關鍵字搜尋與 ?category= 深度連結。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>Salsa, BrZouk, Bachata 歌詞翻譯與雙人舞部落格 | SunPoChin</title>
  <meta name="description" content="孫柏青 Pachinko 的站內雙人舞與拉丁音樂部落格！完整收錄 {len(posts)} 篇 Salsa 與 Zouk/Lambada 繁中歌詞翻譯、國外舞者 Podcast 全文翻譯（Behind the Shine、ZoukNerds、Salsa Language）與藝人新發行樂評。">
  <meta name="keywords" content="Salsa歌詞翻譯, Brazilian Zouk歌詞, Bachata歌詞, 雙人舞部落格, Behind the Shine, ZoukNerds, 拉丁音樂樂評, 孫柏青, Pachinko">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">

  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE_BASE}/dance/blog/">
  <meta property="og:title" content="Salsa, BrZouk, Bachata 歌詞翻譯與雙人舞部落格 | SunPoChin">
  <meta property="og:description" content="站內完整收錄 {len(posts)} 篇舞曲繁中歌詞翻譯、國外雙人舞 Podcast 全文翻譯與拉丁新曲樂評，支援分類篩選與即時搜尋。">

  <link rel="canonical" href="{SITE_BASE}/dance/blog/">
  <script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False, indent=2)}
  </script>

  <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
  <link rel="stylesheet" href="styles.css">
</head>
<body>

  <header class="site-header" style="padding: 2.5rem 0 1.25rem;">
    <div class="article-container">

      <nav class="breadcrumb-nav" aria-label="路徑導覽">
        <a href="../../" class="breadcrumb-link">
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
          </svg>
          首頁
        </a>
        <span class="breadcrumb-separator">/</span>
        <a href="../" class="breadcrumb-link"><span aria-hidden="true">💃</span> Dance 雙人舞筆記</a>
        <span class="breadcrumb-separator">/</span>
        <span class="breadcrumb-current">✍️ 雙人舞部落格 (Blog)</span>
      </nav>

      <div class="hub-header" style="margin-bottom: 1.75rem;">
        <div class="hub-badge">
          <span>✍️ 歌詞翻譯 · Podcast 訪談 · 拉丁新曲樂評</span>
        </div>
        <h1 class="hub-title">Salsa, BrZouk, Bachata 歌詞翻譯與雙人舞部落格</h1>
        <p class="hub-subtitle">
          原本散落在 Hashnode 與 GitBook（social-dancing-notes）的所有翻譯與筆記已完整搬回站內！共收錄 {len(posts)} 篇文章，包含經典舞曲繁中歌詞翻譯、國外舞者 Podcast 全文翻譯，以及拉丁藝人新發行樂評。
        </p>
      </div>

    </div>
  </header>

  <main class="main-content">
    <div class="article-container">

      <section class="blog-controls" aria-label="文章分類與搜尋">
        <div class="blog-filter-row" role="group" aria-label="主分類篩選">
          <button type="button" class="blog-pill is-active" data-group="all" aria-pressed="true">
            全部文章 <span class="blog-pill-count">({counts['all']})</span>
          </button>
          <button type="button" class="blog-pill" data-group="lyrics" aria-pressed="false">
            ✍️ 歌詞翻譯 <span class="blog-pill-count">({counts['lyrics']})</span>
          </button>
          <button type="button" class="blog-pill" data-group="podcast" aria-pressed="false">
            🎙️ Podcast 與訪談 <span class="blog-pill-count">({counts['podcast']})</span>
          </button>
          <button type="button" class="blog-pill" data-group="new-releases" aria-pressed="false">
            💿 新發行樂評 <span class="blog-pill-count">({counts['new-releases']})</span>
          </button>
        </div>

        <div class="blog-series-row" id="blog-series-row" role="group" aria-label="子系列篩選" hidden>
          <span class="blog-series-label">系列：</span>
          {' '.join(sub_pills)}
        </div>

        <div class="blog-search-row">
          <div class="blog-search-wrap">
            <svg class="blog-search-icon" xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 11a6 6 0 11-12 0 6 6 0 0112 0z" />
            </svg>
            <input type="search" id="blog-search-input" class="blog-search-input" placeholder="全文搜尋歌名、歌詞、藝人、舞者或關鍵字（例：Ayé、Aye、Frankie、Rubén）..." aria-label="全文搜尋部落格文章">
            <button type="button" id="blog-search-clear" class="blog-search-clear" aria-label="清除搜尋" hidden>&times;</button>
          </div>
          <select id="blog-sort-select" class="blog-sort-select" aria-label="文章排序方式">
            <option value="newest">最新發布優先</option>
            <option value="oldest">最早發布優先</option>
            <option value="category">依原目錄順序</option>
          </select>
          <span id="blog-result-status" class="blog-result-status" aria-live="polite">顯示 {len(posts)} / {len(posts)} 篇文章</span>
        </div>
      </section>

      <div class="blog-list" id="blog-list">
{chr(10).join(cards_html)}
      </div>

      <div class="blog-empty-state" id="blog-empty-state" hidden>
        <p style="margin: 0; font-size: 1rem; font-weight: 600; color: var(--text-main);">找不到符合條件的文章</p>
        <p style="margin: 0.4rem 0 0; font-size: 0.9rem;">試試換個關鍵字，或點下方按鈕回到全部 {len(posts)} 篇文章。</p>
        <button type="button" id="blog-reset-btn" class="blog-reset-btn">顯示全部文章</button>
      </div>

    </div>
  </main>

  <footer class="site-footer" style="margin-top: 2rem;">
    <div class="article-container">
      <div class="footer-content" style="text-align: center;">
        <!-- 依作者偏好採 CC BY 4.0 開放授權，取代傳統 All rights reserved 以利社群分享引用 -->
        <p>&copy; <span id="year">2026</span> 孫柏青 SunPoChin (Pachinko) &middot; Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">CC BY 4.0</a></p>
        <p style="margin-top: 0.5rem; font-size: 0.875rem; color: var(--text-muted);">
          <a href="../" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">← 返回 Dance 雙人舞專區</a>
          &bull;
          <a href="../knowledge/" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">知識分享專區</a>
          &bull;
          <a href="../playlist.html" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">現場播歌歌單</a>
          &bull;
          <a href="../../" style="color: var(--accent-primary, #38bdf8); text-decoration: none;">首頁作品集</a>
        </p>
      </div>
    </div>
  </footer>

  <script>
    document.addEventListener('DOMContentLoaded', () => {{
      const yearEl = document.getElementById('year');
      if (yearEl) yearEl.textContent = new Date().getFullYear();
    }});
  </script>
  <script defer src="blog.js"></script>
  <script data-goatcounter="https://pachinko.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def load_posts() -> list[Post]:
    """掃描 dance/blog/posts/**/*.md 並解析所有文章中繼資料與 HTML 內容。"""
    posts: list[Post] = []
    for md_file in sorted(POSTS_ROOT.rglob("*.md")):
        folder = md_file.parent.name
        slug = md_file.stem
        raw = md_file.read_text(encoding="utf-8")
        meta, body_md = parse_frontmatter(raw)
        title = str(meta.get("title") or slug)
        group = str(meta.get("group") or folder)
        series = str(meta.get("series") or folder)
        series_label = str(meta.get("series_label") or series)
        date_iso = str(meta.get("date") or "2026-06-01T00:00:00+08:00")
        updated_iso = str(meta.get("updated") or date_iso)
        description = str(meta.get("description") or title)
        cover = str(meta.get("cover") or "")
        tags = list(meta.get("tags") or [])
        order = int(meta.get("order") or 999)

        body_html, has_yt = markdown_to_html(body_md, title)
        rel_url = f"{folder}/{slug}.html"
        posts.append(
            Post(
                folder=folder,
                slug=slug,
                title=title,
                group=group,
                series=series,
                series_label=series_label,
                date_iso=date_iso,
                updated_iso=updated_iso,
                description=description,
                cover=cover,
                tags=tags,
                order=order,
                body_md=body_md,
                read_minutes=estimate_read_minutes(body_md),
                has_youtube=has_yt,
                body_html=body_html,
                rel_url=rel_url,
                canonical_url=f"{SITE_BASE}/dance/blog/{rel_url}",
            )
        )
    return posts


def main() -> None:
    posts = load_posts()
    if not posts:
        raise SystemExit("❌ dance/blog/posts/ 內沒有找到任何 .md 文章")

    # 依同分類 + 發布日期排序，產生流暢的上下篇閱讀體驗
    by_group: dict[str, list[Post]] = {}
    for p in posts:
        by_group.setdefault(p.group, []).append(p)
    for grp_posts in by_group.values():
        grp_posts.sort(key=lambda p: (p.date_iso, -p.order), reverse=True)
        for idx, p in enumerate(grp_posts):
            prev_p = grp_posts[idx - 1] if idx > 0 else None
            next_p = grp_posts[idx + 1] if idx + 1 < len(grp_posts) else None
            out_dir = BLOG_ROOT / p.folder
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / f"{p.slug}.html").write_text(
                render_article_page(p, prev_p, next_p),
                encoding="utf-8",
            )

    (BLOG_ROOT / "index.html").write_text(render_index_page(posts), encoding="utf-8")

    # 輸出獨立的全文搜尋索引（供 blog.js 在輸入搜尋時懶載入，不拖累 index.html 初次載入速度）
    search_index = {p.rel_url: extract_plain_text_for_search(p.body_md) for p in posts}
    (BLOG_ROOT / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 同步更新 sitemap-main.xml 中的部落格區塊（以標記註解取代，避免覆蓋全站其他條目）
    # 為何改更新 sitemap-main.xml：全站已升級為 sitemap_index.xml 分拆架構，主站 URL 皆收錄於 sitemap-main.xml
    sitemap_main_path = REPO_ROOT / "sitemap-main.xml"
    if sitemap_main_path.exists():
        sm_text = sitemap_main_path.read_text(encoding="utf-8")
        if "<!-- BLOG_SITEMAP_START -->" in sm_text and "<!-- BLOG_SITEMAP_END -->" in sm_text:
            latest_date = max(p.updated_iso[:10] for p in posts)
            entries = [
                f"  <url>\n    <loc>{SITE_BASE}/dance/blog/</loc>\n    <lastmod>{latest_date}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.9</priority>\n  </url>"
            ]
            for p in sorted(posts, key=lambda x: (x.folder, x.slug)):
                entries.append(
                    f"  <url>\n    <loc>{html.escape(p.canonical_url)}</loc>\n    <lastmod>{p.updated_iso[:10]}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.75</priority>\n  </url>"
                )
            block = "<!-- BLOG_SITEMAP_START -->\n" + "\n".join(entries) + "\n  <!-- BLOG_SITEMAP_END -->"
            sm_text = re.sub(
                r"<!-- BLOG_SITEMAP_START -->.*?<!-- BLOG_SITEMAP_END -->",
                block,
                sm_text,
                count=1,
                flags=re.S,
            )
            sitemap_main_path.write_text(sm_text, encoding="utf-8")

            # 同步更新 sitemap_index.xml 與向下相容之 sitemap.xml 中的 sitemap-main.xml lastmod
            for idx_name in ("sitemap_index.xml", "sitemap.xml"):
                idx_path = REPO_ROOT / idx_name
                if idx_path.exists():
                    idx_text = idx_path.read_text(encoding="utf-8")
                    idx_text = re.sub(
                        r"(<loc>https://sunpochin\.github\.io/sitemap-main\.xml</loc>\s*<lastmod>)[^<]+(</lastmod>)",
                        rf"\g<1>{latest_date}\g<2>",
                        idx_text,
                        count=1,
                    )
                    idx_path.write_text(idx_text, encoding="utf-8")

    yt_pages = sum(1 for p in posts if p.has_youtube)
    print(f"✅ 已生成 /dance/blog/index.html、{len(posts)} 篇靜態文章頁並同步 sitemap-main.xml（其中 {yt_pages} 篇啟用 Lite YouTube Embed）")


if __name__ == "__main__":
    main()

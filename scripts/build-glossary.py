#!/usr/bin/env python3
"""
scripts/build-glossary.py — Salsa NY On2 字彙表靜態生成腳本

為何需要此腳本：
1. 以 salsa-ny-on2/glossary/moves.json 為唯一資料來源（Single Source of Truth）。
2. 將 Rivera y Yaritza 的 Footworks 百式（100 招）與 Partnerworks 百式（目前 29 招）
   靜態寫入 salsa-ny-on2/glossary/index.html 的 DOM 與 Schema.org DefinedTermSet，
   確保 Google 與 AI 爬蟲無須執行 JavaScript 即可完整索引所有舞步名稱與群組。
"""

import html
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MOVES_JSON = REPO_ROOT / "salsa-ny-on2" / "glossary" / "moves.json"
INDEX_HTML = REPO_ROOT / "salsa-ny-on2" / "glossary" / "index.html"
BASE_URL = "https://sunpochin.github.io/salsa-ny-on2/glossary/"


def replace_block(content: str, marker: str, replacement: str) -> str:
    start_tag = f"<!-- {marker}_START -->"
    end_tag = f"<!-- {marker}_END -->"
    pattern = re.compile(
        rf"{re.escape(start_tag)}.*?{re.escape(end_tag)}",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"找不到標記區塊: {start_tag}")
    return pattern.sub(f"{start_tag}\n{replacement}\n{end_tag}", content, count=1)


def build_filters_html(families: list, moves: list, aria_label: str) -> str:
    """為 Footworks 與 Partnerworks 共用同一套篩選膠囊產生邏輯，避免重複程式碼。"""
    counts = {f["id"]: 0 for f in families}
    for m in moves:
        counts[m["family"]] = counts.get(m["family"], 0) + 1

    buttons = [
        f'<button type="button" class="filter-pill is-active" data-family="all" aria-pressed="true">'
        f'全部 <span class="filter-pill-count">({len(moves)})</span></button>'
    ]
    for f in families:
        cnt = counts.get(f["id"], 0)
        buttons.append(
            f'<button type="button" class="filter-pill" data-family="{html.escape(f["id"])}" '
            f'data-desc="{html.escape(f["desc"])}" aria-pressed="false">'
            f'{html.escape(f["label"])} <span class="filter-pill-count">({cnt})</span></button>'
        )
    return (
        f'          <div class="glossary-filter-pills" role="group" aria-label="{html.escape(aria_label)}">\n            '
        + "\n            ".join(buttons)
        + "\n          </div>"
    )


def build_cards_html(moves: list, family_map: dict, grid_id: str) -> str:
    """為 Footworks 與 Partnerworks 共用同一套卡片產生邏輯，維持一致的 Lite Embed 與 SEO 結構。"""
    cards = []
    for m in moves:
        fam = family_map[m["family"]]
        step_str = f"Step {m['step']:02d}/100"
        search_tokens = f"{m['step']} {m['name']} {fam['label']} {fam['en']}".lower()
        yt_url = f"https://www.youtube.com/watch?v={m['youtubeId']}&list={m['playlistId']}&index={m['playlistIndex']}"
        cards.append(
            f"""          <article class="glossary-card" id="{html.escape(m['id'])}" data-family="{html.escape(m['family'])}" data-search="{html.escape(search_tokens)}">
            <div>
              <div class="glossary-card-top">
                <span class="step-badge">{step_str}</span>
                <span class="family-tag">{html.escape(fam['label'])}</span>
              </div>
              <h3 class="glossary-card-title">
                <a href="#{html.escape(m['id'])}">{html.escape(m['name'])}</a>
              </h3>
            </div>
            <div class="glossary-card-actions">
              <button type="button" class="yt-toggle-btn" data-yt-id="{html.escape(m['youtubeId'])}" data-list-id="{html.escape(m['playlistId'])}" data-title="{html.escape(m['name'])}" aria-expanded="false">▶ 觀看示範</button>
              <a class="yt-ext-link" href="{html.escape(yt_url)}" target="_blank" rel="noopener noreferrer">YouTube 原片 ↗</a>
            </div>
          </article>"""
        )
    return f'        <div class="glossary-grid" id="{html.escape(grid_id)}">\n' + "\n".join(cards) + "\n        </div>"


def main() -> None:
    data = json.loads(MOVES_JSON.read_text(encoding="utf-8"))
    fw_families = data["footworkFamilies"]
    fw_family_map = {f["id"]: f for f in fw_families}
    fw_moves = data["footworkMoves"]

    pw_families = data["partnerworkFamilies"]
    pw_family_map = {f["id"]: f for f in pw_families}
    pw_moves = data["partnerworkMoves"]

    # 1. 生成包含 Footworks 與 Partnerworks 的 DefinedTermSet JSON-LD
    defined_terms = []
    for series_label, moves, fmap in [
        ("Rivera y Yaritza 的 Footworks 百式", fw_moves, fw_family_map),
        ("Rivera y Yaritza 的 Partnerworks 百式", pw_moves, pw_family_map),
    ]:
        for m in moves:
            fam = fmap[m["family"]]
            defined_terms.append(
                {
                    "@type": "DefinedTerm",
                    "name": m["name"],
                    "termCode": f"Step {m['step']}/100",
                    "description": f"{series_label}（{fam['label']} / {fam['en']}），第 {m['step']} 步。",
                    "url": f"{BASE_URL}#{m['id']}",
                    "inDefinedTermSet": BASE_URL,
                }
            )

    jsonld_obj = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": BASE_URL,
        "name": "Salsa NY On2 字彙表｜Rivera y Yaritza 的 Footworks 百式 & Partnerworks 百式",
        "description": "整理自 Rivera y Yaritza 的 Salsa On2 Footwork 100 Steps 與 Partnerwork 100 Steps 教學歌單，依 Suzy Q、Flare、Pachanga、Right Turn、Left Turn 等群組分類。",
        "url": BASE_URL,
        "inLanguage": ["zh-TW", "en"],
        "hasDefinedTerm": defined_terms,
    }
    jsonld_html = (
        '  <script type="application/ld+json">\n'
        + json.dumps(jsonld_obj, ensure_ascii=False, indent=2)
        + "\n  </script>"
    )

    content = INDEX_HTML.read_text(encoding="utf-8")
    content = replace_block(content, "GLOSSARY_JSONLD", jsonld_html)
    content = replace_block(content, "GLOSSARY_FILTERS", build_filters_html(fw_families, fw_moves, "Footworks 群組篩選"))
    content = replace_block(content, "GLOSSARY_CARDS", build_cards_html(fw_moves, fw_family_map, "footwork-grid"))
    content = replace_block(content, "PARTNERWORK_FILTERS", build_filters_html(pw_families, pw_moves, "Partnerworks 群組篩選"))
    content = replace_block(content, "PARTNERWORK_CARDS", build_cards_html(pw_moves, pw_family_map, "partnerwork-grid"))
    INDEX_HTML.write_text(content, encoding="utf-8")
    print(f"✅ 已成功生成 {len(fw_moves)} 招 Footworks 與 {len(pw_moves)} 招 Partnerworks 至 {INDEX_HTML}")


if __name__ == "__main__":
    main()

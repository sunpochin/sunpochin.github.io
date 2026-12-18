#!/usr/bin/env python3
"""
scripts/build-glossary.py — Salsa NY On2 字彙表靜態生成腳本

為何需要此腳本：
1. 以 salsa-ny-on2/glossary/moves.json 為唯一資料來源（Single Source of Truth）。
2. 將 100 招詞條與 Schema.org DefinedTermSet 靜態寫入 salsa-ny-on2/glossary/index.html，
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


def main() -> None:
    data = json.loads(MOVES_JSON.read_text(encoding="utf-8"))
    families = data["footworkFamilies"]
    family_map = {f["id"]: f for f in families}
    moves = data["footworkMoves"]
    roadmap = data["partnerworkRoadmap"]

    # 計算每個群組的詞條數量，方便篩選膠囊顯示即時筆數
    family_counts = {f["id"]: 0 for f in families}
    for m in moves:
        family_counts[m["family"]] = family_counts.get(m["family"], 0) + 1

    # 1. 生成 DefinedTermSet JSON-LD
    defined_terms = []
    for m in moves:
        fam = family_map[m["family"]]
        defined_terms.append(
            {
                "@type": "DefinedTerm",
                "name": m["name"],
                "termCode": f"Step {m['step']}/100",
                "description": f"Salsa NY On2 Footwork（{fam['label']} / {fam['en']}），收錄於 Diego Rivera 100 Steps 教學序列第 {m['step']} 步。",
                "url": f"{BASE_URL}#{m['id']}",
                "inDefinedTermSet": BASE_URL,
            }
        )

    jsonld_obj = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": BASE_URL,
        "name": "Salsa NY On2 Footwork Glossary (100 Steps)",
        "description": "整理自 Diego Rivera Salsa On2 Footwork 100 Steps 的雙語動作字彙表，依 Suzy Q、Flare、Pachanga、Turns 等十大群組分類。",
        "url": BASE_URL,
        "inLanguage": ["zh-TW", "en"],
        "hasDefinedTerm": defined_terms,
    }
    jsonld_html = (
        '  <script type="application/ld+json">\n'
        + json.dumps(jsonld_obj, ensure_ascii=False, indent=2)
        + "\n  </script>"
    )

    # 2. 生成群組篩選膠囊 HTML
    filter_buttons = [
        f'<button type="button" class="filter-pill is-active" data-family="all" aria-pressed="true">'
        f'全部 <span class="filter-pill-count">({len(moves)})</span></button>'
    ]
    for f in families:
        cnt = family_counts.get(f["id"], 0)
        filter_buttons.append(
            f'<button type="button" class="filter-pill" data-family="{html.escape(f["id"])}" '
            f'data-desc="{html.escape(f["desc"])}" aria-pressed="false">'
            f'{html.escape(f["label"])} <span class="filter-pill-count">({cnt})</span></button>'
        )
    filters_html = (
        '          <div id="glossary-filters" class="glossary-filter-pills" role="group" aria-label="舞步群組篩選">\n            '
        + "\n            ".join(filter_buttons)
        + "\n          </div>"
    )

    # 3. 生成 100 招靜態詞條卡片 HTML
    cards = []
    for m in moves:
        fam = family_map[m["family"]]
        step_str = f"Step {m['step']:02d}/100"
        search_tokens = f"{m['step']} {m['name']} {fam['label']} {fam['en']}".lower()
        yt_url = f"https://www.youtube.com/watch?v={m['youtubeId']}&list={m['playlistId']}&index={m['playlistIndex']}"
        card_html = f"""          <article class="glossary-card" id="{html.escape(m['id'])}" data-family="{html.escape(m['family'])}" data-search="{html.escape(search_tokens)}">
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
        cards.append(card_html)

    cards_html = '        <div class="glossary-grid" id="glossary-grid">\n' + "\n".join(cards) + "\n        </div>"

    # 4. 生成 Partnerwork 100 招路線圖 HTML
    roadmap_cards = []
    for pf in roadmap["families"]:
        roadmap_cards.append(
            f"""          <article class="roadmap-card" id="partnerwork-{html.escape(pf['id'])}">
            <h3>{html.escape(pf['label'])}</h3>
            <p>{html.escape(pf['desc'])}</p>
          </article>"""
        )
    roadmap_html = '        <div class="roadmap-grid">\n' + "\n".join(roadmap_cards) + "\n        </div>"

    content = INDEX_HTML.read_text(encoding="utf-8")
    content = replace_block(content, "GLOSSARY_JSONLD", jsonld_html)
    content = replace_block(content, "GLOSSARY_FILTERS", filters_html)
    content = replace_block(content, "GLOSSARY_CARDS", cards_html)
    content = replace_block(content, "PARTNERWORK_ROADMAP", roadmap_html)
    INDEX_HTML.write_text(content, encoding="utf-8")
    print(f"✅ 已成功生成 {len(moves)} 招 Salsa On2 字彙與 JSON-LD 至 {INDEX_HTML}")


if __name__ == "__main__":
    main()

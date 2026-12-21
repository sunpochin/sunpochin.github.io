#!/usr/bin/env python3
"""
scripts/build-glossary.py — Salsa Footwork & Partnerworks 字彙表靜態生成腳本

為何需要此腳本：
1. 以 salsa/moves.json 為唯一資料來源（Single Source of Truth）。
2. 分別將 On2 Footworks（100 招）、On2 Partnerworks（29 招）與 On1 Footworks（20 招）
   靜態寫入對應頁面與各自獨立的 DefinedTermSet JSON-LD，確保搜尋引擎與 AI 爬蟲完整索引。
"""

import html
import json
import re
from pathlib import Path

from person_entity import person_compact

REPO_ROOT = Path(__file__).resolve().parent.parent
MOVES_JSON = REPO_ROOT / "salsa" / "moves.json"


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
    """為各分頁共用同一套篩選膠囊產生邏輯，只顯示有收錄動作的群組與全部按鈕。"""
    counts = {f["id"]: 0 for f in families}
    for m in moves:
        counts[m["family"]] = counts.get(m["family"], 0) + 1

    buttons = [
        f'<button type="button" class="filter-pill is-active" data-family="all" aria-pressed="true">'
        f'全部 <span class="filter-pill-count">({len(moves)})</span></button>'
    ]
    for f in families:
        cnt = counts.get(f["id"], 0)
        if cnt == 0:
            continue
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
    """為各分頁共用同一套卡片產生邏輯，維持一致的 Lite Embed 與 SEO 結構。"""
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


def build_jsonld_html(title: str, description: str, page_url: str, series_label: str, moves: list, family_map: dict) -> str:
    """為獨立頁面產生專屬的 Schema.org DefinedTermSet JSON-LD。"""
    defined_terms = []
    for m in moves:
        fam = family_map[m["family"]]
        defined_terms.append(
            {
                "@type": "DefinedTerm",
                "name": m["name"],
                "termCode": f"Step {m['step']}/100",
                "description": f"{series_label}（{fam['label']} / {fam['en']}），第 {m['step']} 步，示範來源：Diego Rivera y Yaritza。",
                "url": f"{page_url}#{m['id']}",
                "inDefinedTermSet": page_url,
            }
        )
    jsonld_obj = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": page_url,
        "name": title,
        "description": description,
        "url": page_url,
        "inLanguage": ["zh-TW", "en"],
        # 透過全站統一 #person @id 標註字彙表整理者與發布者
        "creator": person_compact(),
        "publisher": person_compact(),
        "hasDefinedTerm": defined_terms,
    }
    return (
        '  <script type="application/ld+json">\n'
        + json.dumps(jsonld_obj, ensure_ascii=False, indent=2)
        + "\n  </script>"
    )


def render_page(target_html: Path, prefix: str, title: str, desc: str, page_url: str, series_label: str, families: list, moves: list, grid_id: str) -> None:
    family_map = {f["id"]: f for f in families}
    content = target_html.read_text(encoding="utf-8")
    content = replace_block(content, f"{prefix}_JSONLD", build_jsonld_html(title, desc, page_url, series_label, moves, family_map))
    content = replace_block(content, f"{prefix}_FILTERS", build_filters_html(families, moves, f"{series_label} 群組篩選"))
    content = replace_block(content, f"{prefix}_CARDS", build_cards_html(moves, family_map, grid_id))
    target_html.write_text(content, encoding="utf-8")


def main() -> None:
    data = json.loads(MOVES_JSON.read_text(encoding="utf-8"))

    render_page(
        REPO_ROOT / "salsa" / "on2" / "footwork" / "index.html",
        "ON2_FOOTWORK",
        "Salsa On2 Footworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On2 Footwork 100 Steps 教學歌單，依 Suzy Q、Flare、Pachanga、Turns 等十大群組分類。",
        "https://sunpochin.github.io/salsa/on2/footwork/",
        "Salsa On2 Footworks 百式",
        data["footworkFamilies"],
        data["footworkMoves"],
        "on2-footwork-grid",
    )

    render_page(
        REPO_ROOT / "salsa" / "on2" / "partnerwork" / "index.html",
        "ON2_PARTNERWORK",
        "Salsa On2 Partnerworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On2 Partnerwork 100 Steps 教學歌單，依 Right Turn、Left Turn 與 Foundation 分類。",
        "https://sunpochin.github.io/salsa/on2/partnerwork/",
        "Salsa On2 Partnerworks 百式",
        data["partnerworkFamilies"],
        data["partnerworkMoves"],
        "on2-partnerwork-grid",
    )

    render_page(
        REPO_ROOT / "salsa" / "on1" / "footwork" / "index.html",
        "ON1_FOOTWORK",
        "Salsa On1 Footworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On1 Footwork 100 Steps 教學歌單，依 Suzy Q、Flare、Pachanga 等群組分類。",
        "https://sunpochin.github.io/salsa/on1/footwork/",
        "Salsa On1 Footworks 百式",
        data["footworkFamilies"],
        data["on1FootworkMoves"],
        "on1-footwork-grid",
    )

    print(
        f"✅ 已成功生成：On2 Footworks ({len(data['footworkMoves'])} 招)、"
        f"On2 Partnerworks ({len(data['partnerworkMoves'])} 招)、"
        f"On1 Footworks ({len(data['on1FootworkMoves'])} 招)"
    )


if __name__ == "__main__":
    main()

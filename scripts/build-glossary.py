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
import posixpath
import re
from pathlib import Path

from person_entity import person_compact

REPO_ROOT = Path(__file__).resolve().parent.parent
MOVES_JSON = REPO_ROOT / "salsa" / "moves.json"
BASE_URL = "https://sunpochin.github.io"
FAMILIES_DIR = REPO_ROOT / "salsa" / "families"

SERIES_META = {
    "on2-fw": {
        "data_key": "footworkMoves",
        "dir": "salsa/on2/footwork",
        "short": "On2 FW",
        "label": "On2 Footwork",
    },
    "on2-pw": {
        "data_key": "partnerworkMoves",
        "dir": "salsa/on2/partnerwork",
        "short": "On2 PW",
        "label": "On2 Partnerwork",
    },
    "on1-fw": {
        "data_key": "on1FootworkMoves",
        "dir": "salsa/on1/footwork",
        "short": "On1 FW",
        "label": "On1 Footwork",
    },
}


def build_skill_path_index(data: dict) -> tuple[dict, dict]:
    """驗證並建立全站動作索引與反向 nextMoves（Single Source of Truth）。"""
    move_index: dict[str, dict] = {}
    for series_key, meta in SERIES_META.items():
        for m in data[meta["data_key"]]:
            mid = m["id"]
            if mid in move_index:
                raise ValueError(f"重複的動作 ID：{mid}")
            move_index[mid] = {
                "move": m,
                "series": series_key,
                "dir": meta["dir"],
                "series_short": meta["short"],
            }

    # 驗證前置／跨區參照 ID 皆存在、禁止自我引用，且 prerequisites 須留在同系列以免誤混 On1/On2/PW
    for mid, info in move_index.items():
        m = info["move"]
        for pid in m.get("prerequisites", []):
            if pid not in move_index:
                raise ValueError(f"動作 {mid} 引用了不存在的 prerequisite：{pid}")
            if pid == mid:
                raise ValueError(f"動作 {mid} 不可將自己設為 prerequisite")
            if move_index[pid]["series"] != info["series"]:
                raise ValueError(
                    f"動作 {mid} 的 prerequisite {pid} 跨系列，請改放 relatedMoves"
                )
        for rid in m.get("relatedMoves", []):
            if rid not in move_index:
                raise ValueError(f"動作 {mid} 引用了不存在的 relatedMove：{rid}")
            if rid == mid:
                raise ValueError(f"動作 {mid} 不可將自己設為 relatedMove")

    # DFS 循環偵測：確保學習路徑為有向無環圖（DAG），讓抽卡「照路徑遞進」排序永遠終止
    state: dict[str, int] = {}  # 0=未訪, 1=拜訪中, 2=已完成

    def dfs(node_id: str) -> None:
        state[node_id] = 1
        for pid in move_index[node_id]["move"].get("prerequisites", []):
            p_state = state.get(pid, 0)
            if p_state == 1:
                raise ValueError(f"偵測到學習路徑循環依賴：{node_id} -> {pid}")
            if p_state == 0:
                dfs(pid)
        state[node_id] = 2

    for mid in move_index:
        if state.get(mid, 0) == 0:
            dfs(mid)

    # 反向推導每個動作的 nextMoves（依步驟編號穩定排序）
    next_map: dict[str, list[str]] = {mid: [] for mid in move_index}
    for mid, info in move_index.items():
        for pid in info["move"].get("prerequisites", []):
            next_map[pid].append(mid)
    for pid in next_map:
        next_map[pid].sort(key=lambda x: move_index[x]["move"]["step"])

    return move_index, next_map


def resolve_move_href(
    target_id: str,
    move_index: dict,
    current_page_dir: str,
    local_ids: set[str],
) -> str:
    """若目標動作就在本頁直接用錨點；否則以 posixpath.relpath 算出跨頁相對網址。"""
    if target_id in local_ids:
        return f"#{target_id}"
    target_dir = move_index[target_id]["dir"]
    rel = posixpath.relpath(target_dir, current_page_dir)
    if rel == ".":
        return f"#{target_id}"
    return f"{rel}/#{target_id}"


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
        # 指向獨立動作家族專頁，讓使用者篩選單一家族時能一鍵進入練習導讀與 On2/On1 對照頁
        family_url = f"../../families/{f['id']}/"
        buttons.append(
            f'<button type="button" class="filter-pill" data-family="{html.escape(f["id"])}" '
            f'data-desc="{html.escape(f["desc"])}" data-family-label="{html.escape(f["label"])}" '
            f'data-family-url="{html.escape(family_url)}" aria-pressed="false">'
            f'{html.escape(f["label"])} <span class="filter-pill-count">({cnt})</span></button>'
        )
    return (
        f'          <div class="glossary-filter-pills" role="group" aria-label="{html.escape(aria_label)}">\n            '
        + "\n            ".join(buttons)
        + "\n          </div>"
    )


def build_tag_filters_html(tags: list, moves: list, aria_label: str) -> str:
    """產生雙人互動 8 大機制標籤篩選列，支援與主群組交集篩選。"""
    counts = {t["id"]: 0 for t in tags}
    for m in moves:
        for tid in m.get("tags", []):
            counts[tid] = counts.get(tid, 0) + 1

    buttons = [
        '<button type="button" class="tag-pill is-active" data-tag="all" aria-pressed="true">全部機制</button>'
    ]
    for t in tags:
        cnt = counts.get(t["id"], 0)
        if cnt == 0:
            continue
        buttons.append(
            f'<button type="button" class="tag-pill" data-tag="{html.escape(t["id"])}" '
            f'data-tag-label="{html.escape(t["label"])}" '
            f'data-desc="{html.escape(t["desc"])}" '
            f'data-leader-focus="{html.escape(t.get("leaderFocus", ""))}" '
            f'data-follower-focus="{html.escape(t.get("followerFocus", ""))}" '
            f'aria-pressed="false">'
            f'{html.escape(t["label"])} <span class="filter-pill-count">({cnt})</span></button>'
        )
    return (
        '          <div class="glossary-tag-row">\n'
        '            <div class="tag-filter-header">互動機制標籤（可複選，搭配上方主群組交集篩選）：</div>\n'
        f'            <div class="glossary-tag-pills" role="group" aria-label="{html.escape(aria_label)}">\n              '
        + "\n              ".join(buttons)
        + "\n            </div>\n"
        "          </div>"
    )


def build_path_html(
    move: dict,
    move_index: dict | None,
    next_map: dict | None,
    current_page_dir: str,
    local_ids: set[str],
) -> str:
    """為單張卡片渲染精簡的「先學 ← / 接續 → / 對應 ↔」連結列，無資料則不輸出。"""
    if not move_index or not next_map:
        return ""
    mid = move["id"]
    prereqs = move.get("prerequisites", [])
    nexts = next_map.get(mid, [])
    related = move.get("relatedMoves", [])
    if not prereqs and not nexts and not related:
        return ""

    def render_row(row_label: str, ids: list[str], chip_cls: str, show_series: bool = False) -> str:
        if not ids:
            return ""
        chips = []
        for tid in ids:
            info = move_index[tid]
            tm = info["move"]
            href = resolve_move_href(tid, move_index, current_page_dir, local_ids)
            prefix = f"{info['series_short']} " if show_series else ""
            chip_text = f"{prefix}#{tm['step']:02d} {tm['name']}"
            chips.append(
                f'<a class="path-chip {chip_cls}" href="{html.escape(href)}">{html.escape(chip_text)}</a>'
            )
        return (
            f'\n                <div class="card-path-row">'
            f'<span class="card-path-label">{html.escape(row_label)}</span>'
            f'<div class="card-path-chips">{"".join(chips)}</div>'
            f"</div>"
        )

    rows = (
        render_row("先學 ←", prereqs, "path-chip--prereq")
        + render_row("接續 →", nexts, "path-chip--next")
        + render_row("對應 ↔", related, "path-chip--related", show_series=True)
    )
    return f'\n              <div class="card-path-section">{rows}\n              </div>'


def build_cards_html(
    moves: list,
    family_map: dict,
    grid_id: str,
    list_back_url: str = "",
    series_badge: str = "",
    tag_map: dict | None = None,
    move_index: dict | None = None,
    next_map: dict | None = None,
    current_page_dir: str = "",
    local_ids: set[str] | None = None,
) -> str:
    """為列表頁與家族專頁共用同一套卡片產生邏輯，維持一致的 Lite Embed、學習路徑與 SEO 結構。"""
    cards = []
    tag_map = tag_map or {}
    local_ids = local_ids if local_ids is not None else {m["id"] for m in moves}
    for m in moves:
        fam = family_map[m["family"]]
        step_str = f"Step {m['step']:02d}/100"
        move_tags = m.get("tags", [])
        tag_labels = [tag_map[t]["shortLabel"] for t in move_tags if t in tag_map]
        # 僅在有標籤時才串接，避免替無標籤的 Footwork 卡片引入多餘尾端空白 diff
        search_tokens = " ".join(
            [str(m["step"]), m["name"], fam["label"], fam["en"], *tag_labels]
        ).lower()
        yt_url = f"https://www.youtube.com/watch?v={m['youtubeId']}&list={m['playlistId']}&index={m['playlistIndex']}"
        tag_html = (
            f'<span class="family-tag">{html.escape(series_badge)}</span>'
            if series_badge
            else f'<span class="family-tag">{html.escape(fam["label"])}</span>'
        )
        card_tags_html = (
            '\n              <div class="card-tags">'
            + "".join(f'<span class="card-tag-pill">#{html.escape(lbl)}</span>' for lbl in tag_labels)
            + "</div>"
            if tag_labels
            else ""
        )
        path_html = build_path_html(m, move_index, next_map, current_page_dir, local_ids)
        back_link_html = (
            f'<a class="family-step-meta" href="{html.escape(list_back_url)}#{html.escape(m["id"])}">總表 ↗</a>'
            if list_back_url
            else ""
        )
        data_tags_attr = f' data-tags="{html.escape(",".join(move_tags))}"' if move_tags else ""
        cards.append(
            f"""          <article class="glossary-card" id="{html.escape(m['id'])}" data-family="{html.escape(m['family'])}"{data_tags_attr} data-search="{html.escape(search_tokens)}">
            <div>
              <div class="glossary-card-top">
                <span class="step-badge">{step_str}</span>
                {tag_html}
              </div>
              <h3 class="glossary-card-title">
                <a href="#{html.escape(m['id'])}">{html.escape(m['name'])}</a>
              </h3>{card_tags_html}{path_html}
            </div>
            <div class="card-practice-row">
              <button type="button" class="practice-toggle-btn" data-toggle="practiced" data-move-id="{html.escape(m['id'])}" aria-pressed="false">○ 已練</button>
              <button type="button" class="practice-toggle-btn" data-toggle="saved" data-move-id="{html.escape(m['id'])}" aria-pressed="false">☆ 收藏</button>
            </div>
            <div class="glossary-card-actions">
              <button type="button" class="yt-toggle-btn" data-yt-id="{html.escape(m['youtubeId'])}" data-list-id="{html.escape(m['playlistId'])}" data-title="{html.escape(m['name'])}" aria-expanded="false">▶ 觀看示範</button>
              <div style="display: inline-flex; align-items: center; gap: 0.65rem;">
                {back_link_html}
                <a class="yt-ext-link" href="{html.escape(yt_url)}" target="_blank" rel="noopener noreferrer">YouTube 原片 ↗</a>
              </div>
            </div>
          </article>"""
        )
    return f'        <div class="glossary-grid" id="{html.escape(grid_id)}">\n' + "\n".join(cards) + "\n        </div>"


def build_jsonld_html(title: str, description: str, page_url: str, series_label: str, moves: list, family_map: dict, tag_map: dict | None = None) -> str:
    """為獨立頁面產生專屬的 Schema.org DefinedTermSet JSON-LD。"""
    defined_terms = []
    tag_map = tag_map or {}
    for m in moves:
        fam = family_map[m["family"]]
        move_tags = [tag_map[t]["shortLabel"] for t in m.get("tags", []) if t in tag_map]
        tag_suffix = f" 互動機制：{', '.join(move_tags)}。" if move_tags else ""
        defined_terms.append(
            {
                "@type": "DefinedTerm",
                "name": m["name"],
                "termCode": f"Step {m['step']}/100",
                "description": f"{series_label}（{fam['label']} / {fam['en']}），第 {m['step']} 步，示範來源：Diego Rivera y Yaritza。{tag_suffix}",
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


def render_page(
    target_html: Path,
    prefix: str,
    title: str,
    desc: str,
    page_url: str,
    series_label: str,
    families: list,
    moves: list,
    grid_id: str,
    tags: list | None = None,
    move_index: dict | None = None,
    next_map: dict | None = None,
    current_page_dir: str = "",
) -> None:
    family_map = {f["id"]: f for f in families}
    tag_map = {t["id"]: t for t in (tags or [])}
    content = target_html.read_text(encoding="utf-8")
    content = replace_block(content, f"{prefix}_JSONLD", build_jsonld_html(title, desc, page_url, series_label, moves, family_map, tag_map))
    content = replace_block(content, f"{prefix}_FILTERS", build_filters_html(families, moves, f"{series_label} 群組篩選"))
    if tags:
        content = replace_block(content, f"{prefix}_TAG_FILTERS", build_tag_filters_html(tags, moves, f"{series_label} 互動機制標籤篩選"))
    content = replace_block(
        content,
        f"{prefix}_CARDS",
        build_cards_html(
            moves,
            family_map,
            grid_id,
            tag_map=tag_map,
            move_index=move_index,
            next_map=next_map,
            current_page_dir=current_page_dir,
        ),
    )
    target_html.write_text(content, encoding="utf-8")


def build_family_skill_path_html(
    fam: dict,
    kind: str,
    sections: list,
    move_index: dict,
    next_map: dict,
    all_family_map: dict,
) -> str:
    """為家族專頁產生學習路徑地圖：跨家族前置／延伸連結＋家族內部衍生鏈＋抽卡直達連結。"""
    fam_id = fam["id"]
    primary_series = "on2-pw" if kind == "partnerwork" else "on2-fw"
    primary_moves = sections[0]["moves"] if sections else []
    primary_ids = {m["id"] for m in primary_moves}
    local_ids = {m["id"] for s in sections for m in s["moves"]}

    prereq_families: set[str] = set()
    next_families: set[str] = set()
    for m in primary_moves:
        for pid in m.get("prerequisites", []):
            pfam = move_index[pid]["move"]["family"]
            if pfam != fam_id:
                prereq_families.add(pfam)
        for nid in next_map.get(m["id"], []):
            nfam = move_index[nid]["move"]["family"]
            if nfam != fam_id:
                next_families.add(nfam)

    # 僅挑出「在本家族主系列內有後續動作」的節點，組裝精簡的家族內遞進列
    chain_rows = []
    for m in primary_moves:
        internal_nexts = [nid for nid in next_map.get(m["id"], []) if nid in primary_ids]
        if not internal_nexts:
            continue
        src_href = f"#{m['id']}" if m["id"] in local_ids else resolve_move_href(m["id"], move_index, f"salsa/families/{fam_id}", local_ids)
        next_chips = []
        for nid in internal_nexts:
            nm = move_index[nid]["move"]
            n_href = f"#{nid}" if nid in local_ids else resolve_move_href(nid, move_index, f"salsa/families/{fam_id}", local_ids)
            next_chips.append(
                f'<a class="path-chip path-chip--next" href="{html.escape(n_href)}">#{nm["step"]:02d} {html.escape(nm["name"])}</a>'
            )
        chain_rows.append(
            f'          <div class="family-chain-row">'
            f'<a class="path-chip path-chip--prereq" href="{html.escape(src_href)}">#{m["step"]:02d} {html.escape(m["name"])}</a>'
            f'<span class="family-chain-arrow" aria-hidden="true">→</span>'
            f'<div class="card-path-chips">{"".join(next_chips)}</div>'
            f'</div>'
        )

    cross_blocks = []
    if prereq_families:
        links = "".join(
            f'<a class="family-nav-pill" href="../{html.escape(fid)}/">← {html.escape(all_family_map[fid]["label"])}</a>'
            for fid in sorted(prereq_families)
            if fid in all_family_map
        )
        cross_blocks.append(
            f'          <div class="family-cross-group">'
            f'<span class="card-path-label">跨家族前置</span>'
            f'<div class="card-path-chips">{links}</div></div>'
        )
    if next_families:
        links = "".join(
            f'<a class="family-nav-pill" href="../{html.escape(fid)}/">{html.escape(all_family_map[fid]["label"])} →</a>'
            for fid in sorted(next_families)
            if fid in all_family_map
        )
        cross_blocks.append(
            f'          <div class="family-cross-group">'
            f'<span class="card-path-label">延伸家族</span>'
            f'<div class="card-path-chips">{links}</div></div>'
        )

    chains_html = (
        '        <div class="family-chain-list">\n' + "\n".join(chain_rows) + "\n        </div>\n"
        if chain_rows
        else '        <p class="family-path-empty">此家族目前以獨立風格動作為主，未強制設定單一先後順序；可依個人偏好挑選或交給抽卡工具隨機練習。</p>\n'
    )
    cross_html = (
        '        <div class="family-cross-links">\n' + "\n".join(cross_blocks) + "\n        </div>\n"
        if cross_blocks
        else ""
    )

    practice_href = f"../../practice/?series={primary_series}&family={fam_id}&mode=path"
    return (
        '      <section class="family-skill-path" aria-label="本家族學習路徑">\n'
        '        <div class="family-skill-path-header">\n'
        '          <div>\n'
        '            <div class="family-guide-label">SKILL PATH · 學習路徑地圖</div>\n'
        '            <h2 class="family-skill-path-title">本家族前後關係與延伸方向</h2>\n'
        '          </div>\n'
        f'          <a class="family-banner-link" href="{html.escape(practice_href)}">🎲 用此家族抽卡練習 →</a>\n'
        '        </div>\n'
        + cross_html
        + chains_html
        + '      </section>\n'
    )


def build_family_page(
    fam: dict,
    kind: str,
    sections: list,
    all_families: list,
    prev_fam: dict | None,
    next_fam: dict | None,
    tag_map: dict | None = None,
    move_index: dict | None = None,
    next_map: dict | None = None,
) -> None:
    """生成單一動作家族專頁 /salsa/families/<family-id>/index.html（保留總表，額外提供專攻練習視圖）。"""
    fam_id = fam["id"]
    fam_label = fam["label"]
    fam_en = fam["en"]
    fam_desc = fam["desc"]
    page_url = f"{BASE_URL}/salsa/families/{fam_id}/"
    kind_label = "Footwork 單人腳步" if kind == "footwork" else "Partnerwork 雙人引帶"
    total_count = sum(len(s["moves"]) for s in sections)

    # 挑選第一支影片縮圖作為 LINE / IG 社群分享預覽圖
    first_yt = ""
    for s in sections:
        if s["moves"]:
            first_yt = s["moves"][0]["youtubeId"]
            break
    og_image_tag = (
        f'  <meta property="og:image" content="https://i.ytimg.com/vi/{html.escape(first_yt)}/hqdefault.jpg">\n'
        if first_yt
        else ""
    )

    # 組裝 DefinedTermSet JSON-LD
    defined_terms = []
    for s in sections:
        for m in s["moves"]:
            defined_terms.append(
                {
                    "@type": "DefinedTerm",
                    "name": m["name"],
                    "termCode": f"Step {m['step']}/100",
                    "description": f"{s['series_label']}（{fam_label} / {fam_en}），第 {m['step']} 步，示範來源：Diego Rivera y Yaritza。",
                    "url": f"{page_url}#{m['id']}",
                    "inDefinedTermSet": page_url,
                }
            )
    termset_jsonld = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": page_url,
        "name": f"{fam_label}（{fam_en}）｜Salsa {kind_label} 家族專頁",
        "description": f"{fam_desc} 收錄 {total_count} 招示範與練習要訣，來源：Diego Rivera y Yaritza。",
        "url": page_url,
        "inLanguage": ["zh-TW", "en"],
        # 透過全站統一 #person @id 串聯家族專頁與作者個人實體圖譜
        "creator": person_compact(),
        "publisher": person_compact(),
        "hasDefinedTerm": defined_terms,
    }
    breadcrumb_jsonld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{BASE_URL}/dance/"},
            {"@type": "ListItem", "position": 3, "name": "Salsa 字彙表", "item": f"{BASE_URL}/salsa/"},
            {"@type": "ListItem", "position": 4, "name": "動作家族專頁", "item": f"{BASE_URL}/salsa/families/"},
            {"@type": "ListItem", "position": 5, "name": fam_label, "item": page_url},
        ],
    }

    # 統計膠囊與快速跳轉膠囊
    stat_pills = [
        f'<span class="glossary-stat-pill">🗂️ <strong>{html.escape(kind_label)}</strong></span>',
        f'<span class="glossary-stat-pill">🎯 合計：<strong>{total_count} 招</strong></span>',
    ]
    for s in sections:
        stat_pills.append(
            f'<a class="glossary-stat-pill" href="#{html.escape(s["anchor"])}" style="text-decoration: none; color: var(--text-main);">'
            f'{html.escape(s["short_label"])}：<strong>{len(s["moves"])} 招</strong></a>'
        )
    stat_pills.append(
        '<a class="glossary-stat-pill" href="https://www.instagram.com/dysalsaacademy/" target="_blank" rel="noopener noreferrer" style="text-decoration: none; color: var(--accent-warm); font-weight: 700;">'
        '📷 Instagram (@dysalsaacademy) ↗</a>'
    )

    # 練習導讀區（有填入 focus / music / practiceTip 才渲染）
    guide_items = []
    if fam.get("focus"):
        guide_items.append(
            f'          <div class="family-guide-item">\n'
            f'            <div class="family-guide-label">CORE FOCUS · 核心動作要訣</div>\n'
            f'            <p class="family-guide-text">{html.escape(fam["focus"])}</p>\n'
            f'          </div>'
        )
    if fam.get("music"):
        guide_items.append(
            f'          <div class="family-guide-item family-guide-item--music">\n'
            f'            <div class="family-guide-label">MUSICALITY · 適合音樂段落</div>\n'
            f'            <p class="family-guide-text">{html.escape(fam["music"])}</p>\n'
            f'          </div>'
        )
    if fam.get("practiceTip"):
        guide_items.append(
            f'          <div class="family-guide-item family-guide-item--tip">\n'
            f'            <div class="family-guide-label">DRILL PATH · 建議練習順序</div>\n'
            f'            <p class="family-guide-text">{html.escape(fam["practiceTip"])}</p>\n'
            f'          </div>'
        )
    guide_html = (
        '      <section class="family-guide-card" aria-label="動作家族練習導讀">\n'
        + "\n".join(guide_items)
        + "\n      </section>\n"
        if guide_items
        else ""
    )

    # 各拍點／系列卡片區塊
    family_map = {fam_id: fam}
    all_family_map = {af["id"]: af for af in all_families}
    local_ids = {m["id"] for s in sections for m in s["moves"]}
    page_dir = f"salsa/families/{fam_id}"
    skill_path_html = (
        build_family_skill_path_html(fam, kind, sections, move_index, next_map, all_family_map)
        if move_index and next_map
        else ""
    )
    sections_html_parts = []
    for s in sections:
        cards_html = build_cards_html(
            s["moves"],
            family_map,
            s["grid_id"],
            list_back_url=s["list_url"],
            series_badge=s["short_label"],
            tag_map=tag_map,
            move_index=move_index,
            next_map=next_map,
            current_page_dir=page_dir,
            local_ids=local_ids,
        )
        sections_html_parts.append(
            f"""      <section id="{html.escape(s['anchor'])}" aria-label="{html.escape(s['series_label'])}">
        <div class="family-section-heading">
          <h2>{html.escape(s['series_label'])}（{len(s['moves'])} 招）</h2>
          <a class="family-section-meta" href="{html.escape(s['list_url'])}?family={html.escape(fam_id)}">回到{html.escape(s['list_name'])}篩選檢視 →</a>
        </div>
{cards_html}
      </section>"""
        )

    # 上一個 / 下一個家族與全部 13 家族快速導覽
    prev_html = (
        f'<a class="series-jump-link" href="../{html.escape(prev_fam["id"])}/">← {html.escape(prev_fam["label"])}</a>'
        if prev_fam
        else '<span></span>'
    )
    next_html = (
        f'<a class="series-jump-link" href="../{html.escape(next_fam["id"])}/">{html.escape(next_fam["label"])} →</a>'
        if next_fam
        else '<span></span>'
    )
    nav_pills = []
    for af in all_families:
        cls = "family-nav-pill is-current" if af["id"] == fam_id else "family-nav-pill"
        aria = ' aria-current="page"' if af["id"] == fam_id else ""
        nav_pills.append(
            f'          <a class="{cls}" href="../{html.escape(af["id"])}/"{aria}>{html.escape(af["label"])}</a>'
        )

    # 計算總覽頁摘要（含 On2/On1 數量）
    summary_parts = [f"{s['short_label']} {len(s['moves'])} 招" for s in sections]
    summary_str = " / ".join(summary_parts)

    page_html = f"""<!--
  檔案用途：Salsa 動作家族專頁 — {html.escape(fam_label)} (/salsa/families/{html.escape(fam_id)}/)
  所在層：sunpochin.github.io/salsa/families/{html.escape(fam_id)}/index.html
  設計說明：由 scripts/build-glossary.py 從 salsa/moves.json 自動生成，提供專攻練習導讀、On2/On1 同頁對照與 Lite YouTube Embed。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>{html.escape(fam_label)}（{html.escape(fam_en)}）｜Salsa {html.escape(kind_label)} — SunPoChin</title>
  <meta name="description" content="{html.escape(fam_desc)} 收錄 {html.escape(summary_str)}（共 {total_count} 招），整理自 Diego Rivera y Yaritza 教學歌單，附練習要訣與示範影片。">
  <meta name="keywords" content="{html.escape(fam_en)}, {html.escape(fam_label)}, Salsa On2, Salsa On1, Salsa {html.escape(kind)}, Diego Rivera y Yaritza">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">

  <meta property="og:type" content="website">
  <meta property="og:url" content="{html.escape(page_url)}">
  <meta property="og:title" content="{html.escape(fam_label)}（{html.escape(fam_en)}）｜Salsa 動作家族專頁">
  <meta property="og:description" content="{html.escape(fam_desc)}（{html.escape(summary_str)}）">
{og_image_tag}
  <link rel="canonical" href="{html.escape(page_url)}">
  <link rel="icon" type="image/svg+xml" href="../../../favicon.svg">
  <link rel="stylesheet" href="../../styles.css">

  <script type="application/ld+json">
{json.dumps(breadcrumb_jsonld, ensure_ascii=False, indent=2)}
  </script>
  <script type="application/ld+json">
{json.dumps(termset_jsonld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site-header life-header" style="padding-bottom: 0;">
    <div class="container">
      <nav class="nav-bar" aria-label="門牌頁面導覽" style="margin-bottom: 1.5rem;">
        <a href="../../../" class="brand-link">
          <span class="brand-name">孫柏青</span>
          <span class="brand-title">SunPoChin</span>
        </a>
        <div class="nav-links">
          <a href="../../../dance/" class="nav-link">Dance 雙人舞專區</a>
          <a href="../../" class="nav-link">📖 Salsa 總覽</a>
          <a href="../../practice/" class="nav-link">🎲 練舞抽卡</a>
          <a href="../" class="nav-link active" style="color: var(--accent-warm); font-weight: 700;">🗂️ 動作家族</a>
          <a href="../../on2/footwork/" class="nav-link">🦶 On2 百式</a>
          <a href="../../on2/partnerwork/" class="nav-link">🤝 Partnerwork</a>
        </div>
      </nav>

      <nav class="breadcrumb-nav" aria-label="路徑導覽" style="margin-bottom: 1.25rem;">
        <a href="../../../" class="breadcrumb-link">首頁</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../../../dance/" class="breadcrumb-link">Dance 雙人舞筆記</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../../" class="breadcrumb-link">Salsa 字彙表</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../" class="breadcrumb-link">動作家族</a>
        <span class="breadcrumb-separator">/</span>
        <span class="breadcrumb-current">{html.escape(fam_label)}</span>
      </nav>
    </div>
  </header>

  <main class="main-content">
    <div class="container">
      <section class="glossary-hero" aria-label="{html.escape(fam_label)} 介紹">
        <div class="section-meta">
          <span class="meta-label">SALSA FAMILY · {html.escape(fam_en.upper())}</span>
          <span class="meta-badge-warm">Diego Rivera y Yaritza</span>
        </div>
        <h1 class="site-title life-title" style="font-size: 2.05rem; font-weight: 800; margin-top: 0.5rem;">{html.escape(fam_label)}</h1>
        <p class="site-subtitle" style="font-size: 1.05rem; color: var(--text-muted); margin-top: 0.4rem; max-width: 780px;">
          {html.escape(fam_desc)} 本頁整理此家族全部變體與練習重點；想一次瀏覽百式總表可隨時返回 <a href="../../on2/footwork/" style="color: var(--accent-warm); font-weight: 700;">On2 Footworks 百式</a> 或 <a href="../../on2/partnerwork/" style="color: var(--accent-primary); font-weight: 700;">On2 Partnerworks 百式</a>。
        </p>

        <div class="glossary-stats-row">
          {" ".join(stat_pills)}
        </div>
      </section>

{guide_html}
{skill_path_html}
{chr(10).join(sections_html_parts)}

      <nav class="family-nav-section" aria-label="其他 Salsa 動作家族導覽">
        <div class="family-prev-next">
          {prev_html}
          {next_html}
        </div>
        <div style="font-size: 0.85rem; font-weight: 700; color: var(--text-muted); margin-bottom: 0.65rem;">切換其他動作家族專頁（共 {len(all_families)} 類）</div>
        <div class="family-nav-grid">
{chr(10).join(nav_pills)}
        </div>
      </nav>

      <footer class="article-footer" style="margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--border-subtle); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem; color: var(--text-muted); font-size: 0.875rem;">
        <div>
          <span>整理維護：<a href="../../../" style="color: var(--text-main); font-weight: 600;">孫柏青 SunPoChin</a></span>
          <span style="margin: 0 0.5rem;">·</span>
          <span>Credit：Diego Rivera y Yaritza（<a href="https://www.instagram.com/dysalsaacademy/" target="_blank" rel="noopener noreferrer" style="color: var(--accent-primary);">IG @dysalsaacademy</a>）</span>
        </div>
        <div id="vercount_container_page_pv" style="display: none;">
          瀏覽人次：<span id="vercount_value_page_pv">0</span>
        </div>
      </footer>
    </div>
  </main>

  <script src="../../practice-store.js"></script>
  <script src="../../glossary.js"></script>
  <script defer src="https://events.vercount.one/js"></script>
</body>
</html>
"""
    out_dir = FAMILIES_DIR / fam_id
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(page_html, encoding="utf-8")


def build_families_index_page(fw_entries: list, pw_entries: list) -> None:
    """生成 /salsa/families/index.html 家族總覽頁，方便瀏覽全部 13 個主題專頁。"""
    page_url = f"{BASE_URL}/salsa/families/"
    total_families = len(fw_entries) + len(pw_entries)

    def render_hub_cards(entries: list) -> str:
        items = []
        for entry in entries:
            fam = entry["fam"]
            badge_str = " · ".join(f"{s['short_label']} {len(s['moves'])}" for s in entry["sections"])
            items.append(
                f"""          <a class="family-hub-card" href="./{html.escape(fam['id'])}/">
            <div class="family-hub-card-top">
              <span class="family-hub-en">{html.escape(fam['en'])}</span>
              <span class="step-badge">{html.escape(badge_str)}</span>
            </div>
            <h3 class="family-hub-title">{html.escape(fam['label'])}</h3>
            <p class="family-hub-desc">{html.escape(fam['desc'])}</p>
          </a>"""
            )
        return "\n".join(items)

    # 以 @graph 同時宣告 CollectionPage（串聯全站 #person @id）與 BreadcrumbList，確保總覽頁符合實體圖譜稽核
    page_jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": page_url,
                "name": f"Salsa 動作家族專頁總覽（{total_families} 類）",
                "description": "依動作家族專攻練習 Salsa：彙整 10 個 Footwork 家族與 3 個 Partnerwork 家族專頁，支援 On2 / On1 同頁對照。",
                "url": page_url,
                "inLanguage": ["zh-TW", "en"],
                "author": person_compact(),
                "publisher": person_compact(),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首頁", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Dance 雙人舞筆記", "item": f"{BASE_URL}/dance/"},
                    {"@type": "ListItem", "position": 3, "name": "Salsa 字彙表", "item": f"{BASE_URL}/salsa/"},
                    {"@type": "ListItem", "position": 4, "name": "動作家族專頁", "item": page_url},
                ],
            },
        ],
    }

    page_html = f"""<!--
  檔案用途：Salsa 動作家族專頁總覽 (/salsa/families/)
  所在層：sunpochin.github.io/salsa/families/index.html
  設計說明：由 scripts/build-glossary.py 從 salsa/moves.json 自動生成，彙整 10 個 Footwork 家族與 3 個 Partnerwork 家族專頁。
-->
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <title>Salsa 動作家族專頁總覽（{total_families} 類）— SunPoChin</title>
  <meta name="description" content="依動作家族專攻練習 Salsa：彙整 Suzy Q、Pachanga、Flare、Crossover、Swing、Turns、Kicks、Clave 等 10 個 Footwork 家族與 3 個 Partnerwork 家族專頁，支援 On2 / On1 同頁對照。">
  <meta name="author" content="孫柏青 SunPoChin (Pachinko)">

  <meta property="og:type" content="website">
  <meta property="og:url" content="{html.escape(page_url)}">
  <meta property="og:title" content="Salsa 動作家族專頁總覽（{total_families} 類）">
  <meta property="og:description" content="保留百式總表的同時，依動作家族整理專攻練習指南與 On2 / On1 對照。">

  <link rel="canonical" href="{html.escape(page_url)}">
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
  <link rel="stylesheet" href="../styles.css">

  <script type="application/ld+json">
{json.dumps(page_jsonld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  <header class="site-header life-header" style="padding-bottom: 0;">
    <div class="container">
      <nav class="nav-bar" aria-label="門牌頁面導覽" style="margin-bottom: 1.5rem;">
        <a href="../../" class="brand-link">
          <span class="brand-name">孫柏青</span>
          <span class="brand-title">SunPoChin</span>
        </a>
        <div class="nav-links">
          <a href="../../dance/" class="nav-link">Dance 雙人舞專區</a>
          <a href="../" class="nav-link">📖 Salsa 總覽</a>
          <a href="../practice/" class="nav-link">🎲 練舞抽卡</a>
          <a href="./" class="nav-link active" style="color: var(--accent-warm); font-weight: 700;">🗂️ 動作家族</a>
          <a href="../on2/footwork/" class="nav-link">🦶 On2 百式</a>
          <a href="../on2/partnerwork/" class="nav-link">🤝 Partnerwork</a>
        </div>
      </nav>

      <nav class="breadcrumb-nav" aria-label="路徑導覽" style="margin-bottom: 1.25rem;">
        <a href="../../" class="breadcrumb-link">首頁</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../../dance/" class="breadcrumb-link">Dance 雙人舞筆記</a>
        <span class="breadcrumb-separator">/</span>
        <a href="../" class="breadcrumb-link">Salsa 字彙表</a>
        <span class="breadcrumb-separator">/</span>
        <span class="breadcrumb-current">動作家族專頁</span>
      </nav>
    </div>
  </header>

  <main class="main-content">
    <div class="container">
      <section class="glossary-hero" aria-label="動作家族專頁介紹">
        <div class="section-meta">
          <span class="meta-label">SALSA FAMILIES · DRILL HUBS</span>
          <span class="meta-badge-warm">主題專攻 · On2 / On1 對照</span>
        </div>
        <h1 class="site-title life-title" style="font-size: 2.05rem; font-weight: 800; margin-top: 0.5rem;">Salsa 動作家族專頁（{total_families} 類）</h1>
        <p class="site-subtitle" style="font-size: 1.05rem; color: var(--text-muted); margin-top: 0.4rem; max-width: 780px;">
          想今天專攻某一系（例如練透 Suzy Q 或 Pachanga）、對照 On2 與 On1 差異，或分享練習清單給舞友？從下方選擇家族進入專頁。想一次瀏覽完整編號總表，可前往 <a href="../on2/footwork/" style="color: var(--accent-warm); font-weight: 700;">On2 Footworks 百式（100 招）</a>。
        </p>
      </section>

      <section class="section-block" style="margin-top: 0; padding-top: 0; border-top: none;" aria-label="Footwork 單人腳步家族">
        <div class="section-header">
          <h2 class="section-heading">Footwork 單人腳步家族（{len(fw_entries)} 類）</h2>
          <p class="section-subheading">涵蓋 On2 百式全部 100 招與 On1 已收錄 20 招，有雙版本者將於同頁分區對照</p>
        </div>
        <div class="family-hub-grid">
{render_hub_cards(fw_entries)}
        </div>
      </section>

      <section class="section-block" aria-label="Partnerwork 雙人引帶家族">
        <div class="section-header">
          <h2 class="section-heading">Partnerwork 雙人引帶家族（{len(pw_entries)} 類）</h2>
          <p class="section-subheading">依旋轉軸心與基礎換位整理目前已發布的 On2 雙人百式</p>
        </div>
        <div class="family-hub-grid">
{render_hub_cards(pw_entries)}
        </div>
      </section>

      <footer class="article-footer" style="margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--border-subtle); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem; color: var(--text-muted); font-size: 0.875rem;">
        <div>
          <span>整理維護：<a href="../../" style="color: var(--text-main); font-weight: 600;">孫柏青 SunPoChin</a></span>
          <span style="margin: 0 0.5rem;">·</span>
          <span>Credit：Diego Rivera y Yaritza（<a href="https://www.instagram.com/dysalsaacademy/" target="_blank" rel="noopener noreferrer" style="color: var(--accent-primary);">IG @dysalsaacademy</a>）</span>
        </div>
        <div id="vercount_container_page_pv" style="display: none;">
          瀏覽人次：<span id="vercount_value_page_pv">0</span>
        </div>
      </footer>
    </div>
  </main>
  <script defer src="https://events.vercount.one/js"></script>
</body>
</html>
"""
    FAMILIES_DIR.mkdir(parents=True, exist_ok=True)
    (FAMILIES_DIR / "index.html").write_text(page_html, encoding="utf-8")


def main() -> None:
    data = json.loads(MOVES_JSON.read_text(encoding="utf-8"))
    move_index, next_map = build_skill_path_index(data)

    render_page(
        REPO_ROOT / "salsa" / "on2" / "footwork" / "index.html",
        "ON2_FOOTWORK",
        "Salsa On2 Footworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On2 Footwork 100 Steps 教學歌單，依 Suzy Q、Flare、Pachanga、Turns 等十大群組分類。",
        f"{BASE_URL}/salsa/on2/footwork/",
        "Salsa On2 Footworks 百式",
        data["footworkFamilies"],
        data["footworkMoves"],
        "on2-footwork-grid",
        move_index=move_index,
        next_map=next_map,
        current_page_dir="salsa/on2/footwork",
    )

    render_page(
        REPO_ROOT / "salsa" / "on2" / "partnerwork" / "index.html",
        "ON2_PARTNERWORK",
        "Salsa On2 Partnerworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On2 Partnerwork 100 Steps 教學歌單，依 Right Turn、Left Turn、Foundation & CBL 主群組與八大雙人互動機制標籤分類。",
        f"{BASE_URL}/salsa/on2/partnerwork/",
        "Salsa On2 Partnerworks 百式",
        data["partnerworkFamilies"],
        data["partnerworkMoves"],
        "on2-partnerwork-grid",
        tags=data.get("partnerworkTags", []),
        move_index=move_index,
        next_map=next_map,
        current_page_dir="salsa/on2/partnerwork",
    )

    render_page(
        REPO_ROOT / "salsa" / "on1" / "footwork" / "index.html",
        "ON1_FOOTWORK",
        "Salsa On1 Footworks 百式｜Diego Rivera y Yaritza",
        "整理自 Diego Rivera y Yaritza 的 Salsa On1 Footwork 100 Steps 教學歌單，依 Suzy Q、Flare、Pachanga 等群組分類。",
        f"{BASE_URL}/salsa/on1/footwork/",
        "Salsa On1 Footworks 百式",
        data["footworkFamilies"],
        data["on1FootworkMoves"],
        "on1-footwork-grid",
        move_index=move_index,
        next_map=next_map,
        current_page_dir="salsa/on1/footwork",
    )

    # 組裝並生成 10 個 Footwork 家族與 3 個 Partnerwork 家族專頁
    fw_entries = []
    for fam in data["footworkFamilies"]:
        on2_moves = [m for m in data["footworkMoves"] if m["family"] == fam["id"]]
        on1_moves = [m for m in data["on1FootworkMoves"] if m["family"] == fam["id"]]
        sections = []
        if on2_moves:
            sections.append(
                {
                    "anchor": "on2",
                    "grid_id": f"family-{fam['id']}-on2-grid",
                    "short_label": "On2",
                    "series_label": "Salsa On2 Footworks",
                    "list_name": "On2 百式總表",
                    "list_url": "../../on2/footwork/",
                    "moves": on2_moves,
                }
            )
        if on1_moves:
            sections.append(
                {
                    "anchor": "on1",
                    "grid_id": f"family-{fam['id']}-on1-grid",
                    "short_label": "On1",
                    "series_label": "Salsa On1 Footworks",
                    "list_name": "On1 百式總表",
                    "list_url": "../../on1/footwork/",
                    "moves": on1_moves,
                }
            )
        if sections:
            fw_entries.append({"fam": fam, "kind": "footwork", "sections": sections})

    pw_entries = []
    for fam in data["partnerworkFamilies"]:
        pw_moves = [m for m in data["partnerworkMoves"] if m["family"] == fam["id"]]
        if pw_moves:
            pw_entries.append(
                {
                    "fam": fam,
                    "kind": "partnerwork",
                    "sections": [
                        {
                            "anchor": "on2-partnerwork",
                            "grid_id": f"family-{fam['id']}-pw-grid",
                            "short_label": "On2 雙人",
                            "series_label": "Salsa On2 Partnerworks",
                            "list_name": "On2 雙人百式總表",
                            "list_url": "../../on2/partnerwork/",
                            "moves": pw_moves,
                        }
                    ],
                }
            )

    pw_tag_map = {t["id"]: t for t in data.get("partnerworkTags", [])}
    all_entries = fw_entries + pw_entries
    all_families = [e["fam"] for e in all_entries]
    for i, entry in enumerate(all_entries):
        prev_fam = all_families[i - 1] if i > 0 else None
        next_fam = all_families[i + 1] if i < len(all_families) - 1 else None
        build_family_page(
            entry["fam"],
            entry["kind"],
            entry["sections"],
            all_families,
            prev_fam,
            next_fam,
            tag_map=pw_tag_map if entry["kind"] == "partnerwork" else None,
            move_index=move_index,
            next_map=next_map,
        )

    build_families_index_page(fw_entries, pw_entries)

    print(
        f"✅ 已成功生成：On2 Footworks ({len(data['footworkMoves'])} 招)、"
        f"On2 Partnerworks ({len(data['partnerworkMoves'])} 招)、"
        f"On1 Footworks ({len(data['on1FootworkMoves'])} 招)、"
        f"動作家族專頁 ({len(all_entries)} 類 + 總覽頁)"
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
scripts/person_entity.py — 全站統一 Schema.org Personal Entity Graph 唯一事實來源

為何將作者實體抽成共用模組：
1. 本站橫跨「資深前端工程師（KKBOX 13 年、家健錄、Care Translate）」與
   「佛拉明哥／拉丁音樂文化研究者」兩大領域，全站必須共用同一個 Canonical `@id`
   （https://sunpochin.github.io/#person），才能讓 Google Knowledge Graph 與 AI 搜尋引擎
   將所有頁面的專業權威正確歸屬至同一實體。
2. 主入口頁（/、/work/、/dance/、/flamenco/）輸出完整 Person 節點（含 sameAs 與 knowsAbout），
   其餘文章頁與子頁輸出精簡引用（含 @type、@id、name、url），兼顧跨頁實體串聯與單頁 Rich Results 驗證。
3. 未來若要補充 Instagram 或 YouTube 官方頻道連結至 sameAs，只需更新此檔並重新執行建置／同步即可。
"""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

SITE_BASE = "https://sunpochin.github.io"
PERSON_ID = f"{SITE_BASE}/#person"
PERSON_NAME = "孫柏青 SunPoChin (Pachinko)"

# 主入口頁專用的完整 Person 實體定義（所有 sameAs 皆為已驗證之真實官方個人檔案）
FULL_PERSON_ENTITY: dict = {
    "@type": "Person",
    "@id": PERSON_ID,
    "name": PERSON_NAME,
    "alternateName": ["Pachinko", "SunPoChin", "孫柏青"],
    "url": f"{SITE_BASE}/",
    "image": f"{SITE_BASE}/assets/images/sunpochin-outdoor.jpg",
    "jobTitle": "Senior Frontend Engineer & Music Culture Researcher",
    "sameAs": [
        "https://github.com/sunpochin",
        "https://www.linkedin.com/in/sunpochin/",
        "https://open.spotify.com/user/sunpochin",
        "https://flamenco-pachinko.blogspot.com/",
        "https://sunpochin.hashnode.dev/",
    ],
    "knowsAbout": [
        "Frontend Architecture",
        "TypeScript",
        "React",
        "Automated Testing",
        "Caregiving Web Apps",
        "Flamenco",
        "Salsa Musicality",
        "Bachata",
        "Brazilian Zouk",
        "Fado",
        "Sevdah",
    ],
}

# 同頁 @graph 已內含 FULL_PERSON_ENTITY 時使用的純 @id 參照
PERSON_ID_REF: dict = {"@id": PERSON_ID}

# 文章頁／子頁專用的精簡 Person 參照
# 為何保留 @type、name 與 url：Google Rich Results 針對單頁獨立檢查 Article/BlogPosting，
# 若 author 僅寫 {"@id": ...} 而該頁未重複完整 Person 節點，可能觸發缺少 name 警告。
COMPACT_PERSON_REF: dict = {
    "@type": "Person",
    "@id": PERSON_ID,
    "name": PERSON_NAME,
    "url": f"{SITE_BASE}/",
}


def person_full() -> dict:
    """回傳完整 Person 實體字典的深拷貝。"""
    return copy.deepcopy(FULL_PERSON_ENTITY)


def person_ref() -> dict:
    """回傳純 @id 參照（供同頁 @graph 已包含 person_full() 的入口頁使用）。"""
    return copy.deepcopy(PERSON_ID_REF)


def person_compact() -> dict:
    """回傳含 @id、name、url 的精簡 Person 參照（供文章頁與子頁使用）。"""
    return copy.deepcopy(COMPACT_PERSON_REF)


def _has_person_id_node(obj: object) -> bool:
    """遞迴檢查 JSON-LD 結構中是否存在 @id 精確等於 PERSON_ID 的節點（避免單純字串包含誤判）。"""
    if isinstance(obj, dict):
        if obj.get("@id") == PERSON_ID:
            return True
        return any(_has_person_id_node(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_person_id_node(item) for item in obj)
    return False


def audit_site_jsonld(repo_root: Path) -> int:
    """檢查全站所有公開 HTML 的 JSON-LD 語法與 Personal Entity Graph 一致性。"""
    hub_pages = {
        "index.html",
        "work/index.html",
        "dance/index.html",
        "flamenco/index.html",
    }
    errors: list[str] = []
    checked = 0

    for html_path in sorted(repo_root.rglob("*.html")):
        rel = html_path.relative_to(repo_root).as_posix()
        if rel.endswith("_template.html"):
            continue
        # 跳過 Archify 自動產製的獨立互動架構圖嵌入頁（由深度長文以 iframe 引用，重跑 archify 會覆寫手改內容）
        if rel.startswith("work/deep-dives/diagrams/"):
            continue
        txt = html_path.read_text(encoding="utf-8")
        low = txt.lower()
        # 跳過純 meta refresh 跳轉 stub 頁（同時相容單引號與雙引號）
        if 'http-equiv="refresh"' in low or "http-equiv='refresh'" in low:
            continue

        checked += 1
        blocks = re.findall(
            r'<script\b[^>]*\btype=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            txt,
            re.I | re.S,
        )
        if not blocks:
            errors.append(f"{rel}: 缺少 JSON-LD 區塊")
            continue

        found_person_id = False
        found_full_person = False
        for i, block in enumerate(blocks):
            try:
                obj = json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: JSON-LD #{i+1} 語法錯誤 ({exc})")
                continue

            if _has_person_id_node(obj):
                found_person_id = True

            nodes = obj.get("@graph", [obj]) if isinstance(obj, dict) else []
            for node in nodes:
                if (
                    isinstance(node, dict)
                    and node.get("@type") == "Person"
                    and node.get("@id") == PERSON_ID
                    and isinstance(node.get("sameAs"), list)
                    and len(node["sameAs"]) >= 3
                    and isinstance(node.get("knowsAbout"), list)
                    and len(node["knowsAbout"]) >= 5
                ):
                    found_full_person = True

        if not found_person_id:
            errors.append(f"{rel}: 未引用 {PERSON_ID}")
        if rel in hub_pages and not found_full_person:
            errors.append(f"{rel}: 主入口頁缺少完整 Person 實體（@id + sameAs + knowsAbout）")

    if errors:
        print(f"❌ JSON-LD 稽核發現 {len(errors)} 項問題（共檢查 {checked} 頁）：")
        for err in errors[:30]:
            print(f"  - {err}")
        return 1

    print(f"✅ 全站 JSON-LD 與 Personal Entity Graph 稽核通過（共檢查 {checked} 個公開 HTML 頁面）")
    return 0


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(audit_site_jsonld(Path(__file__).resolve().parent.parent))
    print(json.dumps(FULL_PERSON_ENTITY, ensure_ascii=False, indent=2))

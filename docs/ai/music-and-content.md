# 播歌、知識文章與內容分流規範 (Music, Content & Knowledge Rules)

> **適用情境**：當任務涉及 `/life/playlist.html`、`/life/knowledge/`、`/dance/knowledge/`、現場播歌紀錄、Tally 表單、Spotify 歌單或新增文章時，才需載入本規範。

---

## 1. 稱謂謙遜與播歌憲法 (Humility & Music Sharing)

嚴格遵守以下稱謂與文案規範，避免自我膨脹並保持對音樂與舞池的謙遜：

* **嚴格禁止自稱或標榜為「DJ」**：
  - 核心精神：老師提醒現場放歌要常懷謙遜，不用稱自己是 DJ。
  - 全站統一改用「**播歌**」或「**播歌者**」：全站公開頁面（包含 Title、Meta、Hero 標題、作者與團隊簡介、個人標籤等）、技術文件、代碼註解及活動紀錄中，全面禁止使用「DJ」稱謂（例如：原「Salsa DJ」改為「Salsa 播歌」或「現場播歌」，原「DJ 歌單」改為「播歌歌單」，原「Salsa & Bachata DJ」改為「Salsa & Bachata 播歌者與社交舞者」）。
* **活動心得欄位標籤固定為「播歌心裡話」**：
  - 現場播歌專頁（如 `/life/playlist.html`）中的心得標籤一律統一為「**播歌心裡話**」，嚴格禁止使用「DJ 碎碎念」或「DJ 心得」。
* **Tally 匿名回饋與現場歌單固定更新網頁位置**：
  - **唯一目標網頁**：固定為 `/life/playlist.html`（正式線上網址：`https://sunpochin.github.io/life/playlist.html`）。
  - **自動定位**：只要使用者提供 Tally 表單連結（如 `https://tally.so/r/...`）或現場播歌歌單，一律自動置頂新增至 `/life/playlist.html` 的時間軸（`.dj-events-timeline`）頂端，無須使用者再次提醒加到哪裡。
  - **自動萃取規格**：
    1. 抓取 Tally 頁面標題作為活動名稱與日期（如 `11.10 Brass Monkey 週二 Salsa Bachata night`）。
    2. 自動抓取表單說明欄中的 Spotify 播放清單連結作為綠色按鈕。
    3. 自動將問卷提問或說明文字填入「播歌心裡話」備忘欄。
    4. 恪遵例行快速通道，完成驗證後自動發 PR 並 `--merge` 部署上線。

---

## 2. 知識文章時間戳記與瀏覽數規範 (Knowledge Article Metadata & Analytics)

所有位於 `/life/knowledge/` 之知識分享文章（含範本 `_template.html`）皆須遵守以下可追溯性與統計規範：

* **發布與最後修改時間雙軌同步（顯示 + SEO）**：
  - **畫面呈現**：每篇文章頂部的 `.article-meta-row` 必須使用語意化 `<time datetime="...">` 顯示「發布於 `YYYY-MM-DD HH:mm`」與「最後更新 `YYYY-MM-DD HH:mm`」（採用台灣時區 `+08:00`）。
  - **結構化資料同步**：`JSON-LD` 中的 `datePublished` 與 `dateModified` 必須使用完整 ISO 8601 格式（`YYYY-MM-DDTHH:mm:00+08:00`），與畫面顯示時間保持一致。
  - **自動更新工具**：修改現有文章內容後，執行 `python3 scripts/update-article-meta.py <文章路徑>`（或使用 `--all` 檢查）自動更新「最後更新」時間與 `dateModified`，禁止只改內文而漏改時間，亦禁止依賴 `document.lastModified`（因靜態託管會回傳整站部署時間而非單篇真實時間）。
* **單篇瀏覽數計數（Vercount）**：
  - 每篇知識文章須內嵌 Vercount 容器（`id="vercount_container_page_pv"` 預設 `display: none;`、數值 `id="vercount_value_page_pv"`）並於頁尾載入 `<script defer src="https://events.vercount.one/js"></script>`，使外部 API 失敗或被廣告阻擋器攔截時能優雅隱藏，不破壞版面。
  - 嚴禁在 `/life/knowledge/index.html` 總覽頁以循環呼叫計數 API 的方式讀取各篇數值，避免僅瀏覽目錄頁就灌水各篇文章之瀏覽數。

---

## 3. 內容自動分流與發布憲法 (Content Routing)

當使用者提供新文章、筆記、曲目解析、歌單或活動紀錄而未指定放置頁面時，AI Agent 須依下列特徵自動判斷目標位置（詳細發布 SOP 參見 `.agents/skills/life-content-router/SKILL.md`）：

* **路線 A：`/life/playlist.html`（現場播歌紀錄與歌單時間軸）**
  - **判斷訊號**：含特定日期與舞會場地（如 Brass Monkey、Copa）、Tally 回饋連結（`tally.so/r/...`）、Spotify 活動播放清單（`open.spotify.com/playlist/...`），或針對當晚現場的簡短「播歌心裡話」。
  - **執行原則**：置頂新增至 `life/playlist.html` 時間軸頂端，並走 `AGENTS.md` 例行快速通道自動開 PR 並 `--merge` 部署上線。
* **路線 B：`/life/knowledge/`（舞蹈與音樂知識專區）**
  - **判斷訊號**：具長期保存與教學價值之內容（Evergreen），如音樂結構解析（Clave、Son Timing、Conga）、單曲深度拆解、編曲與舞步對應、播歌選曲哲學或舞池文化探討（即使內含單曲 YouTube/Spotify 示範連結亦屬此類）。
  - **執行原則**：以 `life/knowledge/_template.html` 建立新文章，同步更新 `life/knowledge/index.html`、`sitemap.xml` 與 `llms.txt`，並恪遵第 2 節時間戳記與 Vercount 規範。
* **路線 C：雙軌分流＋雙向互連（混合型內容）**
  - **判斷訊號**：同時包含「某場特定派對歌單/Tally」與「可獨立成篇的深度音樂/舞蹈解析」。
  - **執行原則**：嚴禁硬塞同一頁；將場次歌單與短心得放入 `/life/playlist.html`，知識長文獨立成篇放入 `/life/knowledge/<slug>.html`，並於兩側互相加上超連結。
* **曖昧邊界處理**：若素材過短或資訊不足以明確歸類（例如僅數句單曲感想，既無活動日期也無知識結構），先向使用者提出 1 個簡短確認問題再動手。

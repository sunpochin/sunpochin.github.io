# Salsa Footwork & Partnerworks 字彙表（On2 / On1）分類憲法與更新依據

> **適用情境**：當任務涉及 `/salsa/`、`salsa/moves.json`、On2 / On1 Footwork 與 Partnerwork 之新增、重新分群、新增創作者來源或 SEO/AEO 結構調整時，必須載入並遵守本規範。

---

## 1. 單一資料來源與署名規範 (Single Source of Truth & Attribution)

1. **資料來源唯一性**：所有詞彙、步驟編號、所屬群組與示範連結，一律維護於 [`salsa/moves.json`](../../salsa/moves.json)。
2. **靜態 HTML 同步渲染**：每次修改 `moves.json` 後，**必須執行** `python3 scripts/build-glossary.py` 重新生成 `salsa/on2/footwork/index.html`、`salsa/on2/partnerwork/index.html`、`salsa/on1/footwork/index.html` 以及 `/salsa/families/` 下的 13 個動作家族專頁與總覽頁中的靜態詞條卡片與 `JSON-LD DefinedTermSet`。
3. **創作者署名（Credit）**：引用 Diego Rivera y Yaritza 之教學影片時，頁面與資料必須明確署名 **Diego Rivera y Yaritza**，並附上原 YouTube 歌單與官方 Instagram（`https://www.instagram.com/dysalsaacademy/`）。未來納入其他老師來源時亦同。
4. **輕量 YouTube 嵌入（Lite Embed）**：恪遵 [`docs/ai/frontend-performance.md`](frontend-performance.md)，點擊「▶ 觀看示範」才動態載入 `youtube-nocookie.com` 播放器。

---

## 2. Footwork 100 招分類群組（Rivera y Yaritza 的 Footworks 百式）

參考來源歌單：[Rivera y Yaritza — Salsa On2 Footwork 100 Steps](https://www.youtube.com/playlist?list=PLTWMRScIuPdU)。
以下為十大核心群組（`family` ID 與中文名稱對照），作為日後擴充與重新分類的標準依據：

| Family ID | 群組名稱 | 分類核心定義與代表動作 |
| :--- | :--- | :--- |
| `suzy-q` | **Suzy Q 類** | 交叉踏步與重心左右移轉家族（如 Suzy Q、Suzy Q Plus、Downtown Suzy Q、In and Out Suzy Q、Suzy Q Twist）。 |
| `flare` | **Flare 類** | 腿部畫圓掃腿與擺盪家族（如 Monti Flare、Half Flare、Full Flare、Reverse Shuffle Flare、Extended Flair）。 |
| `pachanga` | **Pachanga 類** | 古巴 Pachanga 膝蓋彈跳、滑步與律動家族（如 Single/Double Pachanga、Wakana Pachanga、Palladium Slide）。 |
| `crossover` | **Crossover / 交叉行進類** | 前後交叉換位與橫向/縱向行進（如 Front Double Cross、Crossover、Reverse Crossover、Grapevine）。 |
| `swing` | **Swing 類** | 擺盪重心與弧線切換步法（如 Half Swing、Swing 3-7、Full Swing、Circular Swing、V Swing、Reverse Swing）。 |
| `turns-spins` | **Turns & Spins 旋轉類** | 單人自轉、螺旋轉與軸心轉（如 Spiral、Hook Turn、Single/Double Axl Turn、Tornado、Triple Pivot）。 |
| `kicks-taps` | **Kicks, Flicks & Taps 踢點類** | 踢腿、勾腳、點地與切分頓點（如 Toe Heel Tap Step、Flick Side Basic、Scissor Kicks、Triple Tap、Heel Drops）。 |
| `clave-rhythm` | **Clave & Syncopation 音樂性類** | 對準 Clave、切分拍與特定節奏型（如 2123、Changui、Son Basic、Anibal Triplets、Clave 2-3 / 3-2）。 |
| `partner-mirror` | **Partnerwork Mirror 雙人對應類** | 在 Solo Shines 中練習雙人引帶或跟隨之對應腳步（如 Cross Body Lead Leader/Follow、Inside/Outside Turn）。 |
| `classic-style` | **Classic & Signature 經典大招類** | 經典 Mambo 致敬、身體律動與特色造型步法（如 Freddy Mambo Jazz、Tootsie Roll、Babarabatiri、K-Mambo）。 |

---

## 3. Partnerwork 100 招分類規範（主家族 + 八大雙人互動機制標籤）

參考來源歌單：[Rivera y Yaritza — Salsa On2 Partnerwork 100 Steps](https://www.youtube.com/playlist?list=PLZx5Ru_U4Md8)（目前已收錄 Step 1–29/100，持續隨歌單更新）。
採用 **「主家族（Single Family）＋ 互動機制標籤（Multi-Tag）」雙軌分類法**：

### 3.1 主家族（單選，維持 `/salsa/families/` 穩定網址）

| Family ID | 群組名稱 | 分類核心定義 |
| :--- | :--- | :--- |
| `right-turn` | **Right Turn 類（右轉系）** | 以順時針右轉（Right Turn / Outside Turn / Copa Right Turn / Shadow）為核心軸線的雙人組合。 |
| `left-turn` | **Left Turn 類（左轉系）** | 以逆時針左轉（Left Turn / CBL Inside Turn / 360 / Loop）為核心軸線的雙人組合。 |
| `foundation-cbl` | **Foundation & CBL 基礎換位類** | Basic、Open Break、Crossbody Lead、Walk 與基礎 Check/張力框架語彙。 |

### 3.2 八大雙人互動機制標籤（`partnerworkTags`，可複選交集篩選）

參照 Salsa 雙人互動八大核心維度（Leader 與 Follower 各自檢核之時機、Connection 與重心機制），為每招 Partnerwork 標註一至多個能力標籤，解決單一分類無法呈現「如 Copa 既是右轉又是 Check」的跨維度需求：

| Tag ID | 標籤名稱 | Leader / Follower 互動核心 |
| :--- | :--- | :--- |
| `position` | **#1 Position 站位** | Close / Open / Shadow 等架型切換與基礎站位空間。 |
| `turn-spin` | **#2 左/右轉與 Spin** | 單圈或多圈旋轉（Spin）、轉向時機與手部軸心維持。 |
| `cbl` | **#3 Cross Body Lead** | Open / Close Position 換位（含 0.5 / 1.5 / 2.5 圈與讓道線條）。 |
| `hand-change` | **#4 換手** | 左右轉或 CBL 過程中的換手時機、給手與接手默契。 |
| `hand-height` | **#5 手位高/中/低** | 高／中／低手位空間引導，以及無手牽時的 Connection 延續。 |
| `check` | **#6 Check 煞車變向** | Check on 1（Copa）、on 2（Enchufa / CBL Block）、on 3、on 6（Inside Turn Check）等煞車反轉。 |
| `counter-balance` | **#7 Counter Balance** | Pull / Push 拉推抗衡重心與張力回饋（如 Elastic、Open Break、Toss & Go）。 |
| `leader-turn` | **#8 Leader 自轉** | Walking Turn on 123 / 567 與 Spot Turn 等 Leader 主動轉換身位（如 360、Loop、Back to Back）。 |

> **擴充原則**：未來新增或調整 Partnerwork 詞條時，須同時檢查 `family`（單選）與 `tags`（可複選陣列），並執行 `python3 scripts/build-glossary.py` 同步靜態卡片與 JSON-LD。

---

## 4. Skill Path 學習路徑與練舞抽卡架構 (`prerequisites` / `relatedMoves` / `/salsa/practice/`)

1. **寧缺勿濫與單向資料來源**：
   - 在 `salsa/moves.json` 中僅維護正向前置依賴 `prerequisites: string[]`（**限定同系列**）與跨系列鏡像對應 `relatedMoves: string[]`（如 `partner-mirror` #56–59 ↔ Partnerwork #05 / #11 / #13）。
   - 未經確認或本身無強制先後順序的動作（例如 `classic-style` 造型步法，以及 Partnerwork `#19 Lasso`、`#23 Behind the Back`、`#28 Back to Back`）一律留空，嚴禁憑名稱硬編。
   - `scripts/build-glossary.py` 於建置時自動**反向推導**「接續 →（`nextMoves`）」並執行完整性檢查（ID 存在性、禁止自我引用、禁止跨系列 `prerequisites`、DFS DAG 循環偵測）。
2. **練舞抽卡專頁與跨頁進度同步**：
   - 獨立入口頁 `/salsa/practice/` 直接讀取 `../moves.json`，支援依系列、家族與 Partnerwork 8 大標籤抽 3～4 招，並提供「🎲 隨機組合」與「🧭 照學習路徑遞進」兩種排序模式。
   - 已練過（`salsa-glossary-practiced-v1`）、收藏（`salsa-glossary-saved-v1`）與最近組合（`salsa-practice-history-v1`）統一透過 `salsa/practice-store.js` 管理，於 `/salsa/practice/`、百式總表及 13 個家族專頁即時同步。

---

## 5. AEO / GEO 與網域遷移規範 (SEO & Domain Migration)

1. **詞條 URL 與錨點穩定性**：所有詞條 `#step-XX-<slug>` 錨點一經發布不得隨意更動，確保外部引用與 AI 索引穩定。
2. **Schema.org 結構化資料**：維持 `DefinedTermSet` + `DefinedTerm`（描述每個舞步名稱與所屬家族）、`FAQPage`（回答學習者常見問題）與 `BreadcrumbList`。
3. **未來綁定 Custom Domain 不掉權重原則**：
   - 保持 `/salsa/`（含 `/salsa/on2/footwork/`、`/salsa/on2/partnerwork/`、`/salsa/on1/footwork/`、`/salsa/on1/partnerwork/`）路徑結構不變，GitHub Pages 綁定 Custom Domain 後會自動以 **HTTP 301** 轉址至新網域同路徑。
   - 綁定新網域當天，使用 `scripts/fast-replace.sh` 將全站 `canonical`、`og:url`、`JSON-LD`、`sitemap.xml` 與 `llms.txt` 的網域前綴統一替換，並於 Google Search Console 提交「變更網址」。

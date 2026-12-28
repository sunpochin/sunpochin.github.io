# TECHNICAL.md - sunpochin.github.io 技術架構與設計決策

本文件記錄 `sunpochin.github.io` 個人工程作品集架構設計決策、Hallmark 反 AI 樣板重構、PM2 本地預覽流程與排除的替代方案。

---

## 1. 孫柏青前端工程作品集架構設計 (Personal Engineering Portfolio Architecture)

依據 Hallmark 設計原則與個人定位，首頁由傳統「SaaS 服務目錄 / 數位門牌」升級重構成**以孫柏青為核心、家健錄為旗艦案例的前端工程作品集**：

```text
sunpochin.github.io/
├── index.html       # [作品集首頁] 以孫柏青為核心的前端工程作品集 (包含家健錄旗艦案例與音樂/播歌介紹)
├── styles.css       # Clean Editorial Slate 全站樣式表 (高閱讀舒適度與 WCAG AAA 對比度)
├── favicon.svg      # 門牌徽章標誌
├── assets/
│   └── images/
│       ├── sunpochin-outdoor.jpg  # 孫柏青野外照片 (配置於 Hero / 工程師簡介區塊)
│       └── sunpochin-dj.jpg       # 孫柏青耳機播歌照片 (配置於 Life / 音樂與社交雙人舞區塊)
├── services.json    # 服務與連結數據
│
└── work/
    ├── index.html   # [Work 履歷專頁] 💻 資深前端/架構師履歷、全棧作品與技術棧展演
    └── styles.css   # 作品集專屬 Clean Editorial Slate 樣式表
```

* **作品集首頁 (`/`)**：
  - **Hero 工程師定位**：展示孫柏青前端工程特質，搭配高山草原野外照片（`sunpochin-outdoor.jpg`），建立真實自信的第一印象。
  - **旗艦案例（家健錄 JiaJian Log）**：深入展示「媽媽今天吃的是新藥單，還是上週的舊藥單？」真實需求、中印雙語 UI、Supabase RLS 資料庫層存取防護與 92.9% Vitest 測試。
  - **精選專案 (Care Translate & Cloudflare Workers)**：收納印尼語照護翻譯 LINE Bot 與無伺服器通知整合。
  - **人生的地方（Salsa 播歌 & Social Dancing）**：搭配耳機播歌照片（`sunpochin-dj.jpg`），展示對介面流暢度與使用者感情脈動的敏銳觀察。
* **Work 履歷專頁 (`/work/`)**：提供求職面試官與獵頭極詳細的全棧技術棧、系統架構設計決策與工作履歷展演。

---

## 2. PM2 本地開發與 PR 預覽流程 (PM2 Local Preview Workflow)

在 GitHub PR 尚未 Merge 前，GitHub Pages 官方 Workflow 不會自動將未合併的分支部署至正式網域。因此在 local / dev 環境採用 PM2 提供即時預覽：

### 啟動預覽服務
```bash
pm2 serve . 4173 --name sunpochin-preview
```

### 本地測試入口
* **一般使用者首頁預覽**：`http://localhost:4173/`
* **面試官作品頁面預覽**：`http://localhost:4173/work/`

### PR Merge 後正式網址
* **服務門牌**：`https://sunpochin.github.io/`
* **作品經歷**：`https://sunpochin.github.io/work/`

---

## 3. 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **使用典型暗色 Glassmorphism 與藍紫發光漸層** | 容易形成同質化的「AI SaaS Template / API Response 穿西裝」廉價感。改採 Hallmark Editorial Warm 典雅溫暖風格，更具個性與專業度。 |
| **首頁僅作為純服務選單 (Service Catalog)** | 無法在 5 秒內讓面試官理解「孫柏青是誰、能力為何」，缺乏前端工程師個人辨識度。 |
| **完全刪除社交雙人舞與音樂筆記** | 個人跨領域愛好（Salsa 播歌）是強大的記憶點與人文辨識度，能使工程形象更加立體生動。 |
| **採用 `/portfolio/` 或 `/hire-me/` 路徑** | `/work/` 比 `/portfolio/` 更簡潔專業，且不若 `/hire-me/` 過於著急求職。 |

---

## 4. 家健錄 (JiaJian Log) 求職技術細節展演設計 (JiaJian Log Tech Stack Exhibition)

為了讓面試官與獵頭能在 `/work/` 頁面中直接了解專案的全棧深度，於 `/work/index.html` 之作品卡片新增 `.tech-stack-details` 架構專區：
- **前端 Ecosystem**: React 18, TypeScript 5.6 (全型別覆蓋), Vite 6, Tailwind CSS v4, Bun 1.3
- **後端與資安**: Supabase (PostgreSQL), Row Level Security (RLS) DB 層級限制, Google OAuth 2.0 雙重白名單驗證
- **UX 創新**: iOS 原創 WheelPicker 雙向滾輪選擇器、台灣高血壓學會 722 原則雙次量測自動流轉與 1 分鐘休息計時器
- **印台雙語 i18n**: 印尼文（看護主用）+ 繁體中文（家屬主用）對稱切換
- **DevOps & CI/CD**: 92.9%+ Vitest 單元測試涵蓋率、GitHub Actions 自動觸發拋棄式 Local Supabase 執行 DB Reset 測試與隔離 Staging 驗收環境

---

## 5. 雙人舞與拉丁音樂知識專區架構 (Life Knowledge Sharing Subportal Architecture)

為滿足社交舞池音樂性、傳統步法（Footwork）與經典拉丁舞曲深度賞析之需求，於 `/life/knowledge/` 建立高擴充性之靜態文章專區：

### 5.1 目錄結構與多文章體系 (Multi-Article Architecture)
```text
life/
├── index.html          # [Life 入口] 雙人舞與生活筆記 (提供知識專區總覽入口推薦卡片)
├── styles.css          # 生活專區微調樣式
├── blood-pressure.html # 722 雙次量測 1 分鐘休息計時輔助工具
└── knowledge/
    ├── index.html      # [知識專區總覽 Hub] 精選文章卡片網格 (提供標籤、閱讀時間、摘要與導覽)
    ├── styles.css      # 專區共用模組化樣式表 (重構精簡，支援卡片網格、雙欄聽覺/動作對照、對照表與影音容器)
    ├── bachata-mambo.html                 # [專文 1] Bachata Mambo 段聽覺判斷與 Footwork 步法拆解
    └── cuban-sound-project-taka-taka.html # [專文 2] Demetrio Muñiz《Taka Taka》與 1972 年原版跨世代深度對比
```

### 5.2 樣式表重構與色彩系統校準 (Stylesheet & Palette Calibration)
針對原先僅針對單篇教學特化且色彩過度雜亂的 `life/knowledge/styles.css` 進行系統性重構：
1. **雙核心模式支援**：明確切分「專區總覽卡片網格 (`.articles-grid`, `.article-card`)」與「深度長文閱讀排版 (`.article-container`, `.article-body`)」。
2. **全面接軌全站 Slate Dark Editorial 色彩體系**：
   - 淘汰高飽和度霓虹粉紫（`#ec4899`, `#a855f7`）與刺眼亮橘色塊，杜絕廉價 AI 範本感。
   - 回歸石墨暗底（`#090d16` / `#111726`）、極致微透光細線（`rgba(255, 255, 255, 0.08)`）與純淨白標題（`#f8fafc`）。
   - 以克制的天藍（`#38bdf8`，主視覺與聽覺）、薄荷綠（`#34d399`，身體動作）與溫潤琥珀（`#fbbf24`，古巴與歷史文化）建立專業、冷靜且高耐讀性的編輯部雜誌風格。
3. **組件複用性強化**：`.video-wrapper`、`.action-duo-grid`、`.music-structure-table` 與 `.sources-card` 成為跨文章通用組件。

### 5.3 專文二內容與音樂性設計 (Cuban Sound Project 《Taka Taka》)
1. **跨世代雙版本對比**：
   - **原版 (1972)**：Joe Dassin《Taka takata (La femme du toréro)》（改編自 Paco Paco 與 Al Verlane），聚焦於幽默法語香頌、西班牙鬥牛步 (Paso Doble) 與佛朗明哥響板。
   - **古巴大樂團改編版 (2015)**：Buena Vista Social Club 音樂總監 Demetrio Muñiz & Cuban Sound Project，將歐洲流行歌改造成純血古巴 Big Band Salsa / Son Montuno。
2. **舞者與播歌視角解析**：
   - 拆解長號組重擊（Trombone Breaks）、鋼琴 Montuno 滾動與天巴鼓牛鈴（Campana）推進機制。
   - 分析古巴傳統呼應結構（Coro-Pregón）如何將「Taka-taka」轉化為舞池全場的狂歡號角。
   - 附上雙 YouTube 播放器嵌入與雙人舞實戰應對技巧（前奏、主歌、Solo Shines）。

### 5.4 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **將所有文章直接串接在單一 `index.html` 內** | 隨著文章增多，單一長頁面會造成捲動負擔過大、SEO 與社群分享預覽卡片 (Open Graph) 標題混淆，亦違背使用者明確要求的不同頁面架構。 |
| **使用 SPA / 前端路由 (React / Vue Hash Routing)** | 增加不必要的打包與客戶端渲染負擔。靜態多頁（Multi-Page Application）具備最佳的秒開速度、直接連結分享性與 GitHub Pages 最佳相容性。 |
| **僅提供純樂器樂理教學** | 對社交舞者過於抽象難懂。舞者需要知道「聽到這個聲音該跳什麼步、什麼時候放開手、以及歌曲背後的脈絡」。 |
| **引入龐大前端 CSS 框架 (Tailwind / Bootstrap)** | 會破壞既有全站高質感 Slate Dark Glassmorphism 設計系統，並增加建置工具鏈的複雜度。純原生 CSS 變數與重構後的模組化樣式維護性更高。 |

---

## 6. 好溝通翻譯 (Care Translate) 官方定價與金流審核專頁架構設計 (Merchant Review Landing Architecture)

為解決申請藍新金流（NewebPay）特店時「需要公開商品頁面但尚未能串接信用卡金流」的假循環問題，並嚴格遵循 `docs/product/payg-pricing-mvp.md` 的既定產品決策，於 `care-translate/` 建立專屬獨立靜態說明頁：

### 6.1 解決的核心認知盲點 (Breaking the False Circular Dependency)
* **常見誤解**：以為必須先在 `bahasa-tw-bot` 實作完成 Issue #35（藍新金流刷卡串接與 callback 驗證），才能向藍新申請商店。
* **真實審查常態**：
  - 藍新審核人員檢核的是「特店服務是否存在、賣什麼商品、價格多少、是否有服務條款、退款政策以及聯絡客服資訊」。
  - 刷卡能力（HashKey / HashIV / 特店代號）是金流公司「審核通過後」才核發給商家的憑證。在尚未過審前，特店本來就無法提供真刷卡功能。
  - 因此特店審核必備的是**公開、可存取、資訊齊全的商品與服務說明頁面**。

### 6.2 頁面構成要素與法令合規性 (Compliance & Page Elements)
1. **商品與服務說明 (`#features`)**：
   - 明確標示「好溝通翻譯 Care Translate」為 LINE 官方帳號（`@652ouobw`），提供台印雙向即時文字翻譯、長輩語音轉譯與藥單圖片辨識。
2. **公開透明 PAYG 預付定價 (`#pricing`)**：
   - 完全採用 `payg-pricing-mvp.md` 規格：
     - Free：NT$0 / 每月 30 units（不可累積）
     - 小包：NT$10 / 100 units
     - 標準包：NT$30 / 500 units
     - 大包：NT$50 / 1,000 units
   - 清楚列出 units 扣量加權標準（文字 1~3 units、語音 5 units/30s、圖片辨識 5 units、本地常用短句與系統指令 0 units 免費）。
3. **購買與開通流程 (`#workflow`)**：
   - 加入 LINE 好友 → 聊天室輸入 `/加值` → 導向藍新安全收銀台 → 完成付款 → LINE 推播即刻入帳。
4. **服務條款 (`#terms`)**：
   - 載明非醫療診斷之重要免責聲明（照護長輩急症仍須就醫）。
5. **退款政策 (`#refund`)**：
   - 依消保法第 19 條第 2 項及《通訊交易解除權合理例外情事適用準則》第 2 條第 5 款，明定本服務屬「經消費者事先同意始提供之非以有形媒介提供之數位內容」，購買開通後排除 7 日鑑賞期解除權。
   - 保留重大伺服器故障連續 7 日無法使用之例外退款申訴管道。
6. **特店資訊與客服管道 (`#contact`)**：
   - 載明負責人孫柏青、客服信箱 `sunpochin@gmail.com`、官方 LINE `@652ouobw` 及服務時間。
   - 明確標示金流交易委由藍新金流處理，採 TLS 256-bit 加密，本站不儲存信用卡機敏資料。

### 6.4 UI/UX Pro Max 視覺審查與照護信任淡色設計系統重構 (UI/UX Pro Max Redesign)

針對初版頁面產生的「視覺層次扁平、大片純白刺眼、文字密度過高而像政府申請文件/README」之問題，依據 `ui-ux-pro-max` 技能進行設計系統稽核與視覺層次重塑：

1. **色彩層次交替 (Rhythmic Surface Alternation)**：
   - **柔和灰底 (`#F5F7F8`)**：作為全頁基底，消除刺眼反光感，提升長時間閱讀舒適度。
   - **純淨白卡片 (`#FFFFFF`)**：搭載微浮凸陰影（`0 4px 20px -2px rgba(23, 37, 43, 0.05)`），使特色功能與流程清晰分明。
   - **淡藍綠交替區塊 (`#EEF7F5`)**：收費定價區專屬交替底色，打破縱向閱讀單調感。
   - **照護深湖水綠 (`#167C80`)**：專業、溫暖且沈穩的品牌主色，WCAG AA 對比度達標（>4.5:1）。
   - **LINE 官方綠 (`#06C755`)**：CTA 按鈕採用原生 LINE 綠，顯著強化加好友轉化動能。
2. **寬度與垂直節奏擴展 (1160px Container & Generous Vertical Rhythm)**：
   - 解決舊版繼承全站 920px 寬度導致 4 欄方案卡片壓迫窒息的缺陷，擴增至 `1160px`，並給予區塊 `5rem` 充裕呼吸空間。
3. **收費方案優雅突顯 (Scannable Pricing)**：
   - 500 units（標準包）作為主力推薦，採用深湖水綠外框、微幅縮放（`scale(1.02)`）與「最受歡迎 · 照護家庭首選」膠囊標籤，杜絕廉價霓虹發光或過度漸層。
4. **法規條款無障礙手風琴收納 (Accessible Legal Accordions)**：
   - 使用原生 `<details>` / `<summary>` 手風琴元件收納「服務條款」與「退款政策」。
   - **雙重優勢**：一般家庭造訪者不再被 200 行法律文字淹沒；藍新金流審核員亦可一鍵展開完整法規，且點擊頂部導覽列 `#terms` / `#refund` 錨點時透過 JavaScript 自動展開對應手風琴。

### 6.5 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **等 Worker 端 Issue #35 實作完成後再送件審核** | 陷入「沒商店代號無法測試真實扣款、沒頁面無法申請商店」的無效等待。商品頁先行即可立即解鎖金流特店審查流程。 |
| **在 Cloudflare Worker 中新增動態 HTML 路由** | Worker 的職責是 API 與 Webhook 處理，增加靜態 HTML 排版與條款渲染會造成程式碼雜亂且消耗 Worker 請求次數。放於 GitHub Pages 零維護成本且永久免費。 |
| **另外開獨立專案以 Cloudflare Pages 部署** | 增加額外 Git 倉儲與維護負擔。作者作品門牌 `sunpochin.github.io` 已具備高可信度之個人工程品牌背書，放於子目錄 `/care-translate/` 對藍新審核員更具真實性與信任度。 |
| **將頁面改為深色石墨主題 (Slate Dark)** | 照護服務面對的是台灣高齡長輩家屬，深色暗黑風格偏向開發者/終端機質感，缺乏居家照護的溫暖與醫療信任感。 |
| **直接刪除或大幅簡化服務條款與退款條文** | 藍新金流特店審核嚴格要求消費者權益保護與消保法第 19 條法定告知。條文過度簡化將導致特店審核退件。改採手風琴折疊在合規與 UX 間取得最佳平衡。 |
| **使用 AI SaaS 常見的高彩度霓虹漸層與大型玻璃擬態 (Glassmorphism)** | 造成浮誇不實的「AI 套版 Startup」廉價感，減損照護家庭對醫療溝通與金流交易的真實信賴度。 |
---

## 7. 現場播歌歌單與匿名回饋專頁架構 (Playlists & Feedback Subpage Architecture)

為滿足社交舞會（Social）現場播歌後的歌單公開與舞客匿名回饋蒐集需求，並恪遵「稱謂謙遜憲法規範（不自稱 DJ，統一代稱為現場播歌；心得欄標籤正名為播歌心裡話）」，建立專屬頁面 `/life/playlist.html`，並於 `/life/` 門牌提供一致的導覽入口：

### 7.1 目錄結構與架構設計 (Architecture & Navigation)
```text
life/
├── index.html       # [Life 入口] 雙人舞與生活筆記 (提供 /life/playlist.html 入口卡片)
├── styles.css       # 生活專區與播放清單專頁共用樣式表
├── playlist.html    # [播歌歌單專頁] 🎧 現場播歌 Spotify 歌單與匿名回饋專屬歷史紀錄
└── knowledge/       # 雙人舞與拉丁音樂知識專區
```

1. **門牌目錄與專頁職責分離 (`/life/` vs `/life/playlist.html`)**：
   - `/life/index.html` 維持高概括性門牌目錄，將 `/life/playlist.html` 播歌與回饋入口置頂呈現，並依謙遜原則不自稱 DJ，專注於高效實用的生活與音樂連結導覽。
   - `/life/playlist.html` 作為專用紀錄專頁，具備麵包屑導覽（Breadcrumb Nav），供舞者在各頁面間順暢切換。
2. **常駐點歌推薦專區 (`.playlist-banner-box`)**：
   - 頁面頂部以柔和漸層與天藍邊框設立獨立橫幅，保留 Google Forms 常駐點歌與舞曲推薦連結（`https://forms.gle/BX6eccCHhBU4E4f98`），供舞客平日隨時推薦新歌。
3. **活動時間軸與卡片設計 (`.dj-events-timeline`, `.dj-event-card`)**：
   - **日期與場次標籤 (`.dj-event-date`, `.dj-event-badge`)**：採用石墨暗色等寬字體與琥珀/天藍色標籤（如 `11.10 (二) Brass Monkey 週二 Salsa Bachata night`、`10.30 (五) Copa Friday Social 上半場`、`10.27 (二) Brass Monkey 週二 Latin Night`、`10.02 (五) Copa Friday social 上半場`），支援直覺由新至舊按時間倒序排列。
   - **播歌心裡話備忘欄 (`.dj-event-note`)**：以暖琥珀邊條提示現場播歌者的即時心得或重要備註（例如：致謝舞客與現場即時提醒之調整心得），標籤固定為「播歌心裡話」，不使用「DJ 碎碎念」或「DJ 心得」。
   - **雙操作按鈕 (`.dj-event-actions`)**：
     - **Spotify 歌單按鈕 (`.dj-btn-spotify`)**：採用 Spotify 官方綠色調，一鍵直達當晚播放清單。
     - **Tally 匿名回饋按鈕 (`.dj-btn-tally`)**：採用天藍對比色調，引導舞客填寫匿名點評與曲風喜好。

### 7.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **自稱「DJ」或使用「DJ 碎碎念」標籤** | 違反音樂謙遜憲法原則。老師提醒放歌要保持謙遜，不用自稱 DJ。以「現場播歌」與「播歌心裡話」更能傳遞對音樂的尊重與舞客真實平等的交流。 |
| **直接將多次活動紀錄內嵌在 `/life/` 門牌頁面** | 隨著活動場次增加，大量卡片會使 `/life/` 頁面極端膨脹，干擾知識專區與舞班推薦等其他重要資訊的瀏覽。獨立成專頁（`/life/playlist.html`）能提供最好的擴展性與閱讀沉浸感。 |
| **直接嵌入 Spotify 播放器 iframe** | iframe 載入資源繁重，顯著拉長頁面 LCP (Largest Contentful Paint) 與增加第三方 Cookie，在手機版面亦會佔據過大版面空間。改採輕量按鈕引導外開原生 App 或 Web 播放。 |
| **直接覆蓋刪除原 Google Forms 常駐表單** | 常駐表單用於平時長期蒐集舞曲推薦，與特定單場活動的放歌回饋性質不同。保留兩者入口能滿足不同場景。 |
| **使用不可維護的純文字條列** | 缺乏視覺階層、按鈕點擊熱區過小且易在手機上造成誤觸。元件化封裝便於日後複製 `.dj-event-card` 新增場次。 |

---

## 8. 家健錄 (Family Health Note) 官方定價與金流審核專頁架構設計 (Merchant Review Landing Architecture)

為解決申請藍新金流（NewebPay）特店時「需要公開商品頁面但尚未能串接信用卡金流」的假循環問題，並嚴格遵循 `family-health-note/docs/product/monetization-plan.md`、ADR-011 與 ADR-012 的既定產品決策，於 `family-health-note/` 建立專屬獨立靜態說明專頁：

### 8.1 解決的核心認知盲點與審查補件需求 (Breaking the False Circular Dependency & Review Criteria)
* **補件緣由**：金流特店申請審核時，藍新金流人員要求商家必須提供公開、透明且完整的收費標準與商品內容說明頁面。
* **真實審查常態**：
  - 藍新審核人員檢核的是「特店服務是否存在、賣什麼商品、價格多少、是否有服務條款、退款政策以及聯絡客服資訊」。
  - 刷卡能力（HashKey / HashIV / 特店代號）是金流公司「審核通過後」才核發給商家的憑證。在尚未過審前，特店本來就無法提供真刷卡功能。
  - 因此特店審核必備的是**公開、可存取、第一頁即清楚揭露收費標準的商品說明頁面**。

### 8.2 頁面構成要素與法令合規性 (Compliance & Page Elements)
1. **第一頁即公開收費標準 (`#pricing`)**：
   - 解決金流審查員「找不到收費標準」之退件痛點，於 Hero 區塊下方第一順位即設置核心定價卡片與詳細方案對照表：
     - **免費方案 (Free)**：NT$ 0 / 永遠免費（包含每日血壓量測與趨勢分析、血壓危險等級 Telegram 個人即時警報、用藥打卡與提醒、TFDA 健保藥品目錄庫、基礎版藥袋文字辨識每人每日 4 次、Gemini AI 藥袋草稿辨識每家庭每日 3 次、被照顧者上限 2 位、照片保存 30 天、資料隨時可攜與帳號完全刪除權益）。
     - **Premium 家庭方案**：NT$ 150 / 月（定期定額信用卡自動扣款，全家庭共用；包含免費方案所有功能、被照顧者上限擴充至 5 位、AI 藥袋辨識大幅提高至每家庭每日 20 次、個人化進階通知加值包含 LINE 官方推播與日曆到期提醒、照片保存延長至 180 天 VIP 儲存、7 天扣款寬限期與續約日前 7 天 Email 友善提醒）。
2. **商品與服務說明 (`#features`)**：
   - 明確標示「家健錄 Family Health Note」為 PWA 照護協作系統（`family-health-note.vercel.app`），提供台印雙向多語介面協作、智慧用藥打卡與 AI 藥袋辨識、血壓趨勢追蹤與危險急迫警報、照護迴路與就診日程整合。
3. **購買與開通流程 (`#workflow`)**：
   - 註冊登入 PWA 網頁 → 家庭設定點選升級 Premium → 導向藍新安全收銀台完成線上授權 → 系統驗證簽章自動開通全家共享。
4. **服務條款 (`#terms`)**：
   - 完整載明非醫療診斷之重要免責聲明（緊急病徵立即撥打 119 或前往急診），並載明家庭共用原則、自動續約、取消生效時點、扣款失敗 7 天寬限期與降級資料全保留承諾。
5. **退款政策 (`#refund`)**：
   - 依消保法第 19 條第 2 項及《通訊交易解除權合理例外情事適用準則》第 2 條第 5 款，明定本服務屬「經消費者事先同意始提供之非以有形媒介提供之數位內容」，購買開通後排除 7 日鑑賞期解除權。
   - 明訂重複扣款、取消後扣款或系統伺服器端重大故障連續 7 日無法使用時之全額退款處理方式。
6. **特店資訊與客服管道 (`#contact`)**：
   - 載明負責人孫柏青、客服信箱 `sunpochin@gmail.com`、服務時間與官方服務網址。
   - 明確標示金流交易委由藍新金流處理，採 TLS 256-bit 加密，本站不儲存信用卡機敏資料。

### 8.3 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **只在登入後的 App 設定頁呈現價格** | 審核人員無商家測試帳號或無法登入時，將直接判定「無公開收費標準」並退件補件。公開靜態網頁可保證隨時可存取。 |
| **在頁面隱藏或淡化價格數字** | 違反金流審查對特店商品「價格明確、標示幣別」之核心硬性要求。 |
| **直接套用好溝通翻譯 (Care Translate) 頁面** | 好溝通翻譯為 LINE Bot 且採 PAYG 預付用量制（units），與家健錄之家庭 PWA 定期定額訂閱制（月費 NT$ 150）在產品定位與計費模型上截然不同，混用將造成使用者與審查員嚴重混淆。 |
| **使用複雜的動態前後端渲染** | 靜態 HTML + 原生 CSS 具備零伺服器故障率、秒開（Sub-second LCP）、永久免維護成本之優勢。 |

---

## 9. 服務命名與網域標準化：全面統一為 `family-health-note` (Unified Service & Domain Naming)

### 9.1 決策背景與動機 (Context & Rationale)
專案初期在 Vercel 佈署之主網域與 Staging 環境使用了歷史專案代號 `jia-jian-log`（如 `jia-jian-log.vercel.app`、`staging-jia-jian-log`）。隨著家健錄官方收費專頁以 `family-health-note/` 形式確立，且英文正式名稱定調為「Family Health Note」，保留舊代號會導致以下問題：
1. **金流審查一致性**：藍新金流審查人員比對官方網站入口、定價說明頁面與實際註冊網址時，若主網域為 `jia-jian-log.vercel.app` 而定價頁標示為 `Family Health Note`，容易引發審核人員對特店主體與服務一致性的疑問。
2. **跨平台認知統一**：包含個人作品集入口 (`index.html`)、服務目錄清單 (`services.json`)、求職技術細節展示頁 (`work/index.html`) 與官方收費標準頁 (`family-health-note/index.html`)，統一採用 `family-health-note.vercel.app`，使全站內外部連結、Staging 標識與文件路徑達成百分之百一致。

### 9.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **部分保留 `jia-jian-log`（如僅改首頁，保留內部連結）** | 造成站內不同頁面連結分歧，增加維護負擔並給使用者不專業或尚未遷移完成的混亂印象。 |
| **維持雙網域並存不更新文件與展示連結** | 增加特店審查被要求二次補件說明的風險，且無法展現工程師對專案識別度與標準化架構的嚴謹態度。 |

---

## 10. 官方品牌中文定名：正式確立為「家健錄」 (Official Brand Naming: JiaJian Log)

### 10.1 決策背景與動機 (Context & Rationale)
專案文案在不同時期曾短暫出現「家簡錄」與「家健錄」兩種中文命名。經整體品牌價值梳理，正式拍板定名為**「家健錄」**：
1. **核心價值傳遞**：「健」字直接傳達家庭健康監測、慢性病血壓管理與守護家人健康的產品初心；相較於「簡」，更能喚起照護者對健康安全感與醫療專業度的信任。
2. **全站品牌一致性**：對齊個人作品集入口 (`index.html`)、服務目錄清單 (`services.json`) 與技術細節專頁 (`work/index.html`)，徹底消除同名產品字詞不一的問題，在藍新金流審核與外部履歷展演上呈現一致且專業的品牌形象。

### 10.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **維持「家簡錄」命名** | 「簡」偏向操作簡單或極簡主義，未能直接點出核心「健康 (Health)」意涵，在特店申請分類為「醫療健康」時辨識度稍弱。 |
| **兩字並用或不統一** | 造成首頁、定價頁與條款內品牌稱謂混亂，容易讓使用者與金流審查人員質疑是否為同一套系統。 |

---

## 11. UI/UX 全站色彩系統重構：Clean Editorial Slate 設計系統 (High-Readability Clean Editorial Slate Design System)

### 11.1 決策背景與動機 (Context & Rationale)
原有站點採用深暗石墨底色 (`#090d16`)、Slate 400 低對比灰字 (`#94a3b8`) 搭配高飽和電競天藍 (`#38bdf8`) 按鈕。此配色在使用者體驗與視覺設計上存在以下關鍵缺陷：
1. **閱讀眩光與眼部疲勞 (Halation & Visual Fatigue)**：在深暗底色下閱讀長篇文章、工程架構與案例解說時，散光使用者容易產生邊緣模糊光暈，灰底白字長時間注視易引發眼睛乾澀與閱讀疲憊。
2. **色彩語彙廉價且同質化**：純黑底搭配霓虹天藍與漸層，常呈現早期加密貨幣或 AI 玩具專案的模板感，與孫柏青資深工程師背景、以及旗艦代表作「家健錄 (JiaJian Log)」以家人與看護長照健康為核心的溫潤、嚴謹信賴形象格格不入。
3. **站內頁面斷層與割裂**：子專頁（如 `/care-translate/` 與 `/family-health-note/`）已採用溫暖清爽的淺色照護信任色盤，但首頁 (`/`)、履歷 (`/work/`) 與生活專區 (`/life/`) 卻維持深黑底色，造成站內跳轉時強烈的視覺割裂感。

### 11.2 設計系統重構規格 (Design Tokens Specification)
依據 `ui-ux-pro-max` 現代無障礙標準與 WCAG AAA 規範，全面確立 **Clean Editorial Slate** 統一設計語彙：
- **畫布底色 (Page Canvas)**：採用微藍暖灰 `--bg-page: #f8fafc;`，避免純白眩光，營造紙本般平靜舒適的閱讀基底。
- **卡片容器 (Card Surface)**：採用純白 `--bg-surface: #ffffff;` 搭配柔和邊框 `--border-subtle: #e2e8f0;` 與微層次陰影，形成明確的視覺容器層次。
- **文字系統 (Typography Hierarchy)**：
  - 標題與重點：深墨石板黑 `--text-main: #0f172a;`（對比度 >15:1，WCAG AAA 極高標準）。
  - 內文與段落：高易讀石板深灰 `--text-body: #334155;`（對比度 >7:1，保證長時間閱讀流暢無負擔）。
  - 次要輔助資訊：石板中灰 `--text-muted: #64748b;`（對比度 >4.5:1）。
- **品牌強調色 (Accents & Buttons)**：
  - 核心行動按鈕：採用沈穩內斂的深石板黑 (`#0f172a`) 與白色字體，懸停時微升與陰影擴散，展現資深軟體工程師之穩健質感。
  - 主強調色：專業海洋藍 `--accent-primary: #0284c7;`，搭配淺藍標籤背景 (`#e0f2fe`)。
  - 健康照護語意：自然翡翠綠 `--accent-emerald: #059669;`，用於家健錄狀態燈號與成功標記。
  - 生活與音樂語意：暖調金琥珀 `--accent-warm: #d97706;`，用於雙人舞與拉丁音樂文化標註。

### 11.3 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **維持黑底僅調亮文字顏色** | 根本問題在於暗黑底色與家健錄照護主題之溫暖專業特質衝突，且在一般日常日光環境下文字閱讀性仍不如淺色底紙本感。 |
| **採用極高飽和度亮白 (#ffffff) 作為整個 Body 背景** | 大面積純白缺乏空間層次感，且在 OLED/高亮度螢幕上容易產生刺眼眩光。改用 `#f8fafc` 暖灰畫布搭配 `#ffffff` 卡片能營造兼具層次與護眼的現代感。 |
| **首頁改淺色但 `/work/` 仍保留黑色電競風** | 破壞全站品牌統一性，使求職面試官在首頁與工程作品頁跳轉時感受割裂。統一為 Clean Editorial Slate 能一以貫之地展現設計敏銳度與專業水準。 |

---

## 12. SEO / GEO 基礎建設與知識專區範本化 (SEO, AI Search & Knowledge Authoring)

### 12.1 決策背景與架構目標
為提升原創雙人舞與拉丁音樂知識專區（`/life/knowledge/`）在 Google 搜尋（SEO）與 AI 搜尋引擎（GEO，如 ChatGPT、Perplexity、Gemini）的可見度與引用準確度，同時降低後續新增文章的門檻，本次新增以下基礎建設：
1. **全站爬蟲與索引導引**：
   - `robots.txt`：明確允許搜尋引擎與主流 AI 爬蟲（`GPTBot`、`PerplexityBot`、`ClaudeBot`、`Google-Extended`）抓取公開內容，並排除範本頁 `/life/knowledge/_template.html`。
   - `sitemap.xml`：列出全站 10 個公開頁面之標準網址與優先權重。
   - `llms.txt`：依 `llmstxt.org` 規範提供簡潔的 Markdown 網站導覽，協助 LLM 快速定位知識庫文章與工程作品集。
2. **結構化資料與標準網址 (`JSON-LD` & `canonical`)**：
   - 於 `life/knowledge/index.html`（`CollectionPage`）與既有文章（`Article`）補齊 `<link rel="canonical">` 與 `application/ld+json`。
3. **文章範本 (`life/knowledge/_template.html`)**：
   - 預先內建全站麵包屑、Clean Editorial Slate 樣式表、Open Graph、JSON-LD 與問答式標題結構，並加上 `noindex, nofollow` 防止範本頁本身被索引。
4. **`/life/` 入口頁順序調整**：
   - 依使用者指示將「💡 雙人舞與拉丁音樂知識專區 (Knowledge Sharing)」置頂於 `/life/index.html` 連結清單最上方。

### 12.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **導入 Jekyll / Hugo / Astro 等靜態網站生成器 (SSG)** | 現有網站為零建置依賴（Zero-build）純靜態 HTML/CSS，直接在 GitHub Pages 部署最穩定且無套件維護成本；導入 SSG 會增加目錄結構與 CI 建置複雜度。透過 `_template.html` 範本搭配 AI 輔助將草稿轉為 HTML，即可兼顧快速發文與零依賴優勢。 |
| **將原創舞蹈教學主文章放在 GitBook** | GitBook 無法自由注入 `JSON-LD` 與客製化 `<head>` 標籤，且免費平台殼層雜訊較多；將主文章保留於 GitHub Pages 可兼顧 Git 版本保存、SEO 與 AI 爬蟲擷取效果。 |







## 12. 知識專區 SEO / AI 搜尋強化與文章範本架構 (SEO, GEO & Knowledge Template)

### 12.1 決策背景與動機 (Context & Rationale)
為了讓原創雙人舞與拉丁音樂教學文章（如 Salsa Conga 拍點辨識、Bachata Mambo 拆解等）更容易被 Google 搜尋引擎與 AI 搜尋服務（ChatGPT、Perplexity、Gemini、Claude）正確收錄與引用，並降低日後新增文章的維護門檻，進行本次基礎設施與入口排序優化：
1. **搜尋與 AI 索引基礎建設**：全站補齊 `robots.txt`、`sitemap.xml` 與 `llms.txt`，並在 `/life/knowledge/` 總覽與各篇文章頁面加入 `<link rel="canonical">` 與 Schema.org `JSON-LD`（`CollectionPage` / `Article`）。
2. **文章範本化 (`life/knowledge/_template.html`)**：提供預先接好 CSS、麵包屑、Open Graph、Canonical 與 `JSON-LD` 的 HTML 範本，同時以 `noindex, nofollow` 與 `robots.txt` 避免範本本身被搜尋引擎索引。
3. **`/life/` 入口置頂調整**：依使用者指示將「雙人舞與拉丁音樂知識專區 (Knowledge Sharing)」卡片移至 `/life/index.html` 清單最上方，讓訪客第一眼即可進入原創知識庫。

### 12.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **導入 Hugo / Jekyll / VitePress 等靜態網站生成器** | 目前知識庫屬於輕量、精緻排版且常內嵌客製化互動表格與影音時間軸的純靜態 HTML 頁面；引入建置工具鏈會增加部署複雜度與維護成本，不如保留純靜態 HTML 搭配 `_template.html` 與 AI 協作產出文章來得直接可靠。 |
| **將原創舞蹈教學主文放於 GitBook 平台** | GitBook 免費子網域客製化技術性 SEO（如 `JSON-LD`、`llms.txt`）受限，且本專案已於 GitHub Pages 建立主題相符的 `/life/knowledge/` 專區，放於自家網域更能累積主題權威性並由 Git 完整保存。 |

---

## 13. 知識文章時間戳記與單篇瀏覽數統計架構 (Article Timestamps & Page Views)

### 13.1 決策背景與動機 (Context & Rationale)
為了讓讀者清楚掌握每篇知識文章的發布時間與最後修訂時間，並能即時查看單篇文章的瀏覽人次，在維持純靜態網站零建置工具鏈（Zero-Build）的前提下，導入以下雙軌機制：
1. **憲法規範 + 輔助腳本管理發布／修改時間**：
   - 於 [`AGENTS.md`](AGENTS.md) 第 7 條規範所有 `/life/knowledge/` 文章（含 `_template.html`）須在 `.article-meta-row` 顯示語意化 `<time>`（精確至 `YYYY-MM-DD HH:mm`），並與 `JSON-LD` 的 `datePublished` / `dateModified`（ISO 8601 `+08:00`）完全同步。
   - 新增 [`scripts/update-article-meta.py`](scripts/update-article-meta.py)，支援一鍵更新「最後更新時間」與 `--check` 一致性檢查，避免人工編輯時漏改。
2. **Vercount 單篇瀏覽數計數**：
   - 於每篇文章頁尾非同步載入 `https://events.vercount.one/js`，並於 `.article-meta-row` 放置預設隱藏（`display: none;`）的 `vercount_container_page_pv` 容器。當 API 成功回應時才顯示瀏覽次數；若遭廣告阻擋器攔截或連線逾時，則維持隱藏以確保版面完整。
   - 內層搭配 `.article-meta-item-inner`（`inline-flex`），避免 Vercount 將外層容器切換為 `display: inline` 時破壞 SVG 圖示與文字的垂直置中對齊。
3. **GoatCounter 單篇不重複訪客數（Per-Page Unique Visitors）**：
   - 由於 Vercount 僅提供單頁總瀏覽次數（`page_pv`）與全站獨立訪客數（`site_uv`），不支援單頁去重複（`page_uv`），因此保留 Vercount 既有累積次數並補上 GoatCounter（`pachinko.goatcounter.com`）。
   - 於每篇文章頁尾載入官方 `count.js` 與共用腳本 [`assets/js/goatcounter-views.js`](assets/js/goatcounter-views.js)，讀取 `/counter/<pathname>.json` 的 `count_unique` 顯示為「`X 人讀過`」。若後台尚未開啟公開計數（HTTP 403）、尚無紀錄（HTTP 404）或遭隱私擴充套件阻擋，容器維持隱藏不影響版面。

### 13.2 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **使用瀏覽器端 `document.lastModified` 自動顯示修改時間** | GitHub Pages 為靜態部署，HTTP header 中的 `Last-Modified` 反映的是最近一次全站部署時間，而非單篇文章真實修訂時間，會導致所有文章顯示相同的過期／錯誤日期。 |
| **使用 `counterapi.dev/v1` 或 `busuanzi.ibruce.info`** | `counterapi.dev` v1 API 已棄用（HTTP 410）且 v2 需註冊與金鑰；傳統不蒜子（`busuanzi.ibruce.info`）偶有海外連線不穩或憑證問題，相較之下 Vercount 透過 Cloudflare CDN 派送且支援 localStorage 快取降級，穩定度更佳。 |
| **在每篇文章內嵌獨立的 GoatCounter `fetch` 腳本** | 在十餘篇靜態 HTML 重複貼上相同邏輯會造成維護困難，抽出單一共用腳本 [`assets/js/goatcounter-views.js`](assets/js/goatcounter-views.js) 可集中處理錯誤與降級邏輯。 |
| **僅保留單一計數器而移除 Vercount** | 保留 Vercount 可延續既有的歷史累積瀏覽次數，同時以 GoatCounter 補足去重複人數指標，兩者在 `.article-meta-row` 分別顯示為「瀏覽 X 次」與「Y 人讀過」，語意清楚不衝突。 |
| **在 `/life/knowledge/index.html` 總覽頁批次查詢各篇瀏覽數** | Vercount 端點以「造訪紀錄」方式計數，若在總覽頁循環呼叫各篇文章 URL，會導致訪客僅瀏覽目錄頁就灌水所有文章的瀏覽次數，造成數據失真。 |

---

## 14. 靜態站點開發效能優化與批次工具鏈 (Static Site Performance & Batch Toolchain)

### 14.1 決策背景與痛點分析 (Context & Pain Points)
在進行全站專案代號（如 `jia-jian-log` 遷移至 `family-health-note`）或品牌正名（如「家簡錄」更正為「家健錄」）時，若 AI 代理器採取「單檔開啟 ➔ 單一區塊修改 ➔ 再次開啟」的微操迴圈（Micro-loop），會產生以下嚴重瓶頸：
1. **極度漫長之 LLM Round-trip**：一次全局改名可能耗費超過 200 個 Tool Call 步驟與 12 分鐘以上等待時間，絕大部分時間浪費在網路傳輸與微小字詞推論。
2. **缺乏單一指令的自動化驗證機制**：AI 依賴反覆執行 `grep` 與人工比對，容易遺漏邊角檔案（如特定樣式表註解或 JSON 鍵值）。

### 14.2 為什麼不採用 Code Review Graph (CRG)？
經實測評估，在 `sunpochin.github.io` 靜態專案中引入 CRG 具備以下負面效應：
* **AST 節點為 0**：CRG 基於 Tree-sitter 針對 TypeScript、JavaScript、Python、Swift、SQL 等高階語言建立 AST 函式調用與依賴半徑（在隔壁 `jia-jian-log` 具有 12,382 個節點與 128,273 條邊）。而本作品集為純靜態網站（HTML、CSS、JSON、Markdown），CRG 掃描結果為 0 檔案、0 節點，完全無法建立關聯圖譜。
* **無法支援文字替換**：CRG 是「架構查詢工具」，不具備重構與批次字串替換能力。
* **Prompt 膨脹與推論延遲**：引入 CRG MCP Server 會在每輪對話的 System Prompt 中注入整套工具規格，增加無謂的 Token 開銷並降低回應速度。

### 14.3 批次工具鏈架構設計 (Batch Toolchain Design)

為此專案量身打造輕量無外部依賴的自動化工具：
1. **`scripts/fast-replace.sh`（全專案安全批次替換工具）**：
   - 透過 Python 3 內建純字串字面量替換（`str.replace`），徹底克服 macOS BSD `sed` 與 Linux GNU `sed` 的參數相容性問題，並消除包含 URL 斜線時的 RegExp delimiter 轉義陷阱。
   - 支援 `--dry-run` 預覽匹配數量，執行後自動調用 `git diff --stat` 輸出受影響範圍。
   - 執行耗時由原本的 12 分鐘降低至 **0.05 秒**（提升數百倍）。
2. **`scripts/check-brand.sh`（全站品牌正名、網域與靜態資源一致性檢查工具）**：
   - 一鍵自動化檢查：
     - 是否殘留歷史廢棄名稱（「家簡錄」）。
     - 是否殘留舊 Vercel 網域（`jia-jian-log.vercel.app`）。
     - `services.json` 語法合法性。
     - 關鍵靜態資源（圖片與專頁）是否存在（防止破圖與 404）。
   - 結合 `AGENTS.md` 憲法 §4.1，作為提交與發布前之強制驗證防線。

### 14.4 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **引入 Code Review Graph (CRG) MCP Server** | 本專案為純 HTML/CSS 靜態站點，CRG 索引結果為 0 節點，且徒增每輪 LLM 的 Prompt Token 消耗。 |
| **依賴 AI `replace_file_content` 逐段替換** | 單次任務需耗費 200+ 步驟與十數分鐘，大幅浪費 API 費用與開發者等待時間。 |
| **使用 Bash `sed -i` 進行替換** | macOS (BSD) 與 Linux (GNU) 的 `-i` 參數行為不一致（macOS 強制要求 `-i ''`），且替換包含 `/` 之 URL 時容易因分隔符錯誤損毀檔案。改用 Python 3 純字串字面量替換最穩定安全。 |

---

## 15. 內容自動分流與雙層規範架構 (Content Routing Architecture)

為解決使用者提供新文章、曲目筆記、活動回顧或歌單時，需每次手動指定應放入 `/life/knowledge/` 或 `/life/playlist.html` 的問題，專案採用「**憲法原則 + Skill SOP**」雙層架構：

1. **憲法層（`AGENTS.md` 第 8 節）**：
   - 作為所有 AI Agent（Claude Code、Antigravity 等）必讀的單一事實來源（Single Source of Truth），定義三條分流路線（路線 A 現場播歌、路線 B 知識長文、路線 C 雙軌互連）與曖昧邊界處理原則。
2. **執行層（`.agents/skills/life-content-router/SKILL.md`）**：
   - 封裝兩條路線的具體發布檢查清單（包含 `_template.html`、`index.html`、`sitemap.xml`、`llms.txt`、`update-article-meta.py` 與 `check-brand.sh`），避免將冗長的操作步驟塞入 `AGENTS.md` 造成日常對話的 Context 膨脹。

### 排除的替代方案 (Rejected Alternatives)

| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **把所有發布清單與模板規則全寫進 `AGENTS.md`** | 會使 `AGENTS.md` 過於冗長，讓處理其他任務的 Agent 每次都載入不必要的出版細節（違反精簡憲法原則）。 |
| **僅靠使用者口頭提醒或單純寫在記憶體中** | 跨工具（例如切換 Claude Code 與 Antigravity）時容易失憶或標準不一，寫入版本控制的 `AGENTS.md` 與專案 Skill 才能確保所有 Agent 行為一致。 |
| **將混合型內容硬塞入同一頁面** | 現場派對歌單有時效性與 Tally 互動屬性，知識文章有 SEO 與長期閱讀價值；硬塞會破壞 `/life/playlist.html` 的時間軸輕量感，也不利知識文章被搜尋與引用。 |


---

## 15. 內容自動分流與雙層規範架構 (Content Routing Architecture)

### 15.1 問題背景
隨著 `/life/knowledge/`（知識長文）與 `/life/playlist.html`（現場播歌紀錄與 Tally 回饋）持續累積，過去僅在 `AGENTS.md` §6 規範了 Tally 連結固定寫入 `playlist.html`，卻缺少統一的「新文章／素材自動分流準則」，導致每次新增內容仍需使用者口頭指定目標頁面。

### 15.2 設計決策：雙層架構（憲法決策矩陣 + Skill 發布 SOP）
1. **憲法層（`AGENTS.md` §8）**：
   - 所有 AI Agent 於對話起始皆會載入 `AGENTS.md`。在此定義精簡的「三路線決策矩陣」（路線 A 現場播歌進 `playlist.html`、路線 B 長期知識進 `knowledge/`、路線 C 混合內容雙軌分流並互相連結），確保任何工具都能第一時間正確判斷目標位置。
2. **執行層（`.agents/skills/life-content-router/SKILL.md`）**：
   - 將路線 A 與路線 B 的詳細發布檢查清單（如 `_template.html`、`index.html`、`sitemap.xml`、`llms.txt`、`update-article-meta.py`、`check-brand.sh`、例行快速通道）封裝於獨立 Skill，按需載入，避免 `AGENTS.md` 過度膨脹（恪守 Single Source of Truth + Thin/Modular SOP 原則）。

### 15.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **將所有詳細發布 SOP 全塞進 `AGENTS.md`** | 會大幅拉長每次對話的系統上下文長度，增加 Token 消耗並稀釋核心規範的注意力。 |
| **僅建立 Skill 而不在 `AGENTS.md` 立憲** | 部分未主動觸發該 Skill 的代理或跨工具工作流可能忽略分流規則；將決策準則寫入 `AGENTS.md` §8 可確保 100% 強制生效。 |
| **混合型內容整篇塞進 `playlist.html`** | 會讓時間軸卡片過於臃腫，且無法享有 `/life/knowledge/` 的獨立 SEO 結構化資料、時間戳記與單篇 Vercount 瀏覽統計。 |

---

## 16. `/life/` 更名 `/dance/` 與 Svetlana Ray《Salsa 開外掛》專區架構

### 16.1 設計決策
1. **路徑更名與向下相容導向**：將原 `life/` 目錄更名為 `dance/`（對應 `https://sunpochin.github.io/dance/`），並同步更新全站導覽、`sitemap.xml`、`llms.txt`、`robots.txt`、`services.json` 與 `scripts/update-article-meta.py`。同時於 `life/index.html` 保留輕量 `<meta http-equiv="refresh">` 與 `window.location.replace('../dance/')` 導向頁，確保舊書籤與外部引用不致出現 404。
2. **Svetlana Ray 獨立專區 (`/svetlana/`)**：於 `dance/index.html` 的「精選生活與音樂連結」上方新增「Svetlana Ray 的 Salsa 開外掛」入口，導向獨立目錄 `/svetlana/`。專區繼承 `dance/knowledge/styles.css` 閱讀系統，提供 Row 條列文章索引、返回 `/dance` 導覽、Svetlana Ray 官方連結（`taplink.cc/svetlanaray` 與 `@svetlana_ray`）以及中文、俄文、英文三語授權致謝區塊。
3. **首篇全文翻譯與統計規範**：新增 `svetlana/salsa-cheat-codes-ep2-how-to-copy-movements.html`，完整收錄 Episode 2《How To Copy Movements》繁體中文翻譯，並比照知識文章納入 ISO 8601 (`+08:00`) 時間戳記、`JSON-LD` (`Article`) 與 Vercount 單篇瀏覽計數。

### 16.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **直接刪除 `life/` 而不留任何導向** | 過去已公開分享 `/life/` 連結或被搜尋引擎收錄，直接刪除會造成舊訪客 404 斷鏈；保留輕量 `life/index.html` 導向即可零成本維持相容性。 |
| **將 Svetlana Ray 翻譯文章直接放進 `/dance/knowledge/`** | 使用者明確指定獨立網址 `https://sunpochin.github.io/svetlana` 與專屬 Row 列表、三語致謝及老師個人連結，獨立 `/svetlana/` 目錄更符合系列授權專區的定位與擴充性。 |

---

## 17. 本地 Hot-Reload 預覽與多 Worktree 隔離機制 (Local Preview Architecture)

### 17.1 問題背景
本專案採 `AGENTS.md` §4.2 的 Git Worktree 隔離開發流程（主目錄鎖定 `main`，各任務於 `../sunpochin-worktrees/<worktree-name>` 平行推進）。若依賴每次修改後 merge PR 至 `main` 再透過 GitHub Pages 查看變化，除了等待編譯與 CDN 快取延遲外，更會導致多個並行的 worktree 互相覆蓋線上預覽並污染 Git 歷史。

### 17.2 設計決策：`scripts/preview.sh` 動態 Port + `live-server`
1. **Worktree 自我定位**：腳本以 `BASH_SOURCE[0]` 反推所在 worktree 根目錄並顯示分支名稱，確保每個 worktree 只監聽與服務自身的檔案。
2. **動態空閒 Port 探測**：透過 Python `socket` 從 `4173` 起自動尋找未被佔用的本機 Port（`127.0.0.1`），讓多個 worktree 能同時啟動各自的 hot-reload 伺服器而互不衝突。
3. **非侵入式零依賴與雙模式**：優先使用 `live-server`（或 `npx --yes live-server`）提供存檔即重整的 hot-reload 體驗，不須在專案內維護 `package.json` 或 `node_modules`；在非互動式終端（如 AI 背景執行）自動帶入 `--no-browser` 避免搶佔使用者桌面視窗，若離線或缺乏 Node 環境則自動降級為 `python3 -m http.server`。
4. **憲法級規範**：於 `AGENTS.md` §4.3 明訂「日常預覽一律走本地 worktree hot-reload，禁止靠 merge PR 看畫面」，僅保留低風險例行內容（如歌單與 Tally 連結更新）走快速通道。

### 17.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **直接 Merge PR 看 GitHub Pages** | 每次等待部署耗時數十秒至數分鐘，且多 worktree 同時推向 `main` 會互相干擾並產生大量無意義的調整 commit。 |
| **主目錄開單一固定 Port 伺服器** | 主目錄鎖定於 `main`，無法反映各個 worktree 分支的即時修改，多任務並行時也無法同時比對不同分支畫面。 |
| **引入 Vite / Webpack 打包工具** | 本專案為零建置步驟（Zero-Build）純靜態站點，引入 bundler 與 `package.json` 會平白增加依賴維護成本與部署複雜度。 |

---

## 18. 輕量 YouTube 靜態封面圖嵌入機制 (Lite YouTube Facade)

### 18.1 問題背景
在文章中直接嵌入 `<iframe src="https://www.youtube-nocookie.com/embed/...">`（即使加上 `loading="lazy"`），只要播放器位於手機螢幕可視範圍內或接近頂部（如 `svetlana/salsa-cheat-codes-ep4-psychological-tricks.html`），手機瀏覽器一打開頁面就會立刻向 YouTube 請求並執行數百 KB 至 1 MB 以上的播放器 JS、CSS 與額外網路連線，造成行動端首屏載入變慢與耗電。

### 18.2 設計決策
1. **Facade 靜態封面圖模式**：在 `.video-wrapper` 上標註 `data-yt-id`、`data-yt-query`（選填，如 `list=...` 或 `start=...`）與 `data-yt-title`，初始 HTML 僅渲染 `<button class="yt-lite-trigger">`、來自 `i.ytimg.com/vi/<VIDEO_ID>/hqdefault.jpg` 的靜態縮圖與純 CSS/SVG 播放按鈕。
2. **選用 `hqdefault.jpg` 搭配 `object-fit: cover`**：並非所有 YouTube 影片都提供 `maxresdefault.jpg`（部分舊片或非 1080p 影片會回傳 404 灰底佔位圖），而 `hqdefault.jpg`（480×360）為全站影片必備縮圖，搭配 `object-fit: cover` 可自動裁切上下 4:3 黑邊並完美填滿 16:9 `.video-wrapper`。
3. **共用點擊載入器 (`dance/knowledge/yt-lite.js`)**：以約 25 行零依賴 Vanilla JS 事件委派，在點擊 `.yt-lite-trigger` 時才動態建立 `youtube-nocookie.com/embed/...` `<iframe>` 並自動附加 `autoplay=1`，讓讀者點一次就能直接播放。
4. **全站一致性與憲法化**：將此規則寫入 `AGENTS.md` §11，並將既有的 `svetlana/salsa-cheat-codes-ep4-psychological-tricks.html`、`dance/knowledge/cuban-sound-project-taka-taka.html` 與 `dance/knowledge/bachata-mambo.html` 共 8 處嵌入全面切換為輕量模式。

### 18.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **僅靠 `<iframe loading="lazy">`** | 當影片位於頁面頂部（Above the fold）時，`loading="lazy"` 會立即觸發載入，無法解決手機初次開頁的負擔。 |
| **引入第三方 Web Component（如 `lite-youtube-embed` npm 套件）** | 本站為 Zero-Build 純靜態架構，引入外部套件或 CDN JS 反而多出一筆請求與版本維護成本；25 行原生 JS + 既有的 `dance/knowledge/styles.css` 更輕量且完全可控。 |
| **將封面圖下載存進 Git 倉庫** | 每部影片都下載實體 JPG 會膨脹倉庫體積，且直接讀取 YouTube 官方 CDN `i.ytimg.com` 單張縮圖僅約 20~40 KB，快取效率更佳。 |

---

## 19. 「Svetlana Ray 教你分析你的 Salsa 跳舞錄影」階層化專頁與 SEO 設計 (`/svetlana/how-to-analyze-your-salsa/`)

### 19.1 設計決策與 URL 結構考量
1. **採用階層式子目錄 `svetlana/how-to-analyze-your-salsa/index.html`**：讓 `https://sunpochin.github.io/svetlana/how-to-analyze-your-salsa` 在 GitHub Pages 與本地 `live-server` 皆能以乾淨網址（自動對應 `index.html`）正確回傳 `text/html`，同時自然歸屬於 `/svetlana/` 主題叢集（Topic Cluster），利於搜尋引擎集中權重、AI 爬蟲依 `/svetlana/` 前綴批量收錄，以及在 Search Console / Analytics 中以單一前綴條件統計整個 Svetlana 專區流量。
2. **結構化資料與雙向導覽**：搭配 `BreadcrumbList` JSON-LD（`/` → `/dance/` → `/svetlana/` → `/svetlana/how-to-analyze-your-salsa/`）、`Article` JSON-LD（含 `isBasedOn` 連結至 YouTube 原片 `vUQd8c0P7So`）、`/svetlana/` 索引頁獨立區塊導流，以及 `sitemap.xml` 與 `llms.txt` 登錄。
3. **沿用既有基礎設施**：共用 `../styles.css` 出版物排版樣式、`../../dance/knowledge/yt-lite.js` 輕量 YouTube 封面圖點擊載入器，以及 Vercount 單篇瀏覽次數統計與 ISO 8601 (`+08:00`) 時間戳記。

### 19.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **建立無副檔名檔案 `svetlana/how-to-analyze-your-salsa`** | 靜態伺服器缺少 `.html` 副檔名會無法正確推斷 `Content-Type: text/html`，可能導致瀏覽器直接下載檔案而非渲染網頁。 |
| **放在根目錄 `/svetlana-how-to-analyze-your-salsa/`** | 雖網址略短，但脫離 `/svetlana/` 目錄階層不利於主題叢集權重集中、AI 爬蟲前綴抓取與流量分群統計，且未來擴充八大標準系列時會使根目錄雜亂。 |




---

## 20. Svetlana 專區雙子目錄分流架構 (`/svetlana/cheatcodes/` 與 `/svetlana/analyze/`)

### 20.1 設計決策與網址結構
1. **系列分流**：將原本平鋪在 `/svetlana/` 根目錄的 Podcast 翻譯文章收攏至 `svetlana/cheatcodes/`（如 `ep1-find-your-teacher.html`），並將八大錄影分析系列收攏至 `svetlana/analyze/`（如 `part1-weight-placement.html`），讓兩個系列擁有清楚的資料夾與 URL 階層，同時保留英文語意關鍵字（slug）。
2. **舊網址無痛轉址**：因 GitHub Pages 無伺服器端 301 Redirect，於舊路徑（`svetlana/salsa-cheat-codes-ep*.html` 與 `svetlana/how-to-analyze-your-salsa/index.html`）保留輕量 `<meta http-equiv="refresh">` + `canonical` 轉址頁，避免既有的社群連結與搜尋索引失效；同時於 `svetlana/cheatcodes/index.html` 與 `svetlana/analyze/index.html` 放置導回 `/svetlana/` 的跳轉頁，防止使用者截斷網址時出現 404。
3. **跨站設定同步**：全面更新 `svetlana/index.html`、各文章相對路徑（`../styles.css`、`../../favicon.svg`、`../../dance/`）、`canonical` / `og:url` / `JSON-LD`、`sitemap.xml` 與 `llms.txt`。

### 20.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **直接刪除舊 HTML 檔案** | GitHub Pages 沒有伺服器端轉址，直接刪除會讓已分享出去的舊網址立刻 404。 |
| **純編號 URL（如 `ep1`、`analyze-1`）** | 雖較短，但會失去 URL 本身的英文主題關鍵字語意，不如 `ep1-find-your-teacher.html` 兼顧可讀性與 SEO。 |

---

## 21. AI 憲法模組化拆分與多平台轉接器架構 (`AGENTS.md` + `docs/ai/` + Thin Adapters)

### 21.1 設計決策
隨著專案規範擴展至 11 節（近 30 KB），單一 `AGENTS.md` 導致任何小修改都會一次載入 IG Reel `ffmpeg` 參數、IG Carousel 8 張圖卡規則與 YouTube 輕量嵌入規格，造成 Context 膨脹與跨任務注意力稀釋（context 錯亂）。本次重構採用 **Single Source of Truth + Modular Sub-docs + Thin Adapters** 架構：
1. **精簡核心憲法 (`AGENTS.md`)**：僅保留所有任務通用的核心規範（工具定位、Prime Directive 四原則、安全邊界、Worktree 隔離與預覽規範、回報格式）及第 6 節「領域子規範按需載入索引」。
2. **領域子檔案 (`docs/ai/`)**：將專業規範拆為三個互不干擾的模組，Agent 僅於觸發該任務時按需讀取：
   - `docs/ai/music-and-content.md`：謙遜播歌稱謂、知識文章時間戳記與 Vercount、三路線內容分流。
   - `docs/ai/ig-media-production.md`：IG Reel 短影片規格、Salsa Cheat Codes Carousel 圖卡與 Comment-to-DM CTA 規範。
   - `docs/ai/frontend-performance.md`：Lite YouTube Embed 靜態封面圖嵌入規範。
3. **跨平台 Thin Adapters（AGY / Claude / GPT）**：
   - **Antigravity (AGY)**：`GEMINI.md`（約 20 行）指向 `AGENTS.md` 與 `docs/ai/`，補充 Scout 角色與 Worktree / `ctx_search` 習慣。
   - **Claude Code**：`CLAUDE.md`（約 20 行）指向 `AGENTS.md` 與 `docs/ai/`，補充 Main Surgeon 角色與審查職責。
   - **GPT / Codex / Copilot**：Codex 原生讀取 `AGENTS.md`，並新增 `.github/copilot-instructions.md`（約 20 行）供 GitHub Copilot 與 GPT 生態使用。

### 21.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **在 `GEMINI.md`、`CLAUDE.md`、`.github/copilot-instructions.md` 各自維護完整規則** | 三份檔案極易產生規則漂移（Rule Drift），未來每次修改憲法需同步改三處，違背 Single Source of Truth 原則。 |
| **繼續將所有領域規範塞在單一 `AGENTS.md`** | 檔案已達 30 KB，與當下任務無關的媒體製作或音樂規則會持續消耗 Token 並干擾模型判斷。 |


---

## 22. Salsa Footwork & Partnerworks 字彙表 (`/salsa/` + `moves.json` + `docs/ai/salsa-glossary.md`)

### 22.1 設計決策
1. **On2 / On1 四象限獨立分頁架構 (`/salsa/`)**：
   - `/salsa/` 作為總覽入口頁，可彙整 Diego Rivera y Yaritza 及未來其他創作者來源。
   - 底下拆分為四個獨立專頁：`/salsa/on2/footwork/`（100 招）、`/salsa/on2/partnerwork/`（29 招）、`/salsa/on1/footwork/`（20 招）與 `/salsa/on1/partnerwork/`（分類架構頁），共用 `salsa/styles.css` 與 `salsa/glossary.js`。
2. **Single Source of Truth + 靜態 HTML 輸出**：所有詞彙統一維護於 `salsa/moves.json`，並透過 `scripts/build-glossary.py` 靜態寫入各專頁 DOM 與專屬 `DefinedTermSet` JSON-LD，兼顧原生搜尋篩選與 AEO/SEO 爬蟲可索引性。
3. **創作者署名與分類憲法 (`docs/ai/salsa-glossary.md`)**：所有引用 Diego Rivera y Yaritza 之頁面皆附上 YouTube 歌單與官方 IG（`https://www.instagram.com/dysalsaacademy/`）署名；Footwork 十大群組與 Partnerwork 三大群組（`Right Turn`、`Left Turn`、`Foundation & CBL`）明確規範於子憲法。
4. **效能與網域遷移**：示範影片嚴格遵守 Lite Embed 原則（點擊「▶ 觀看示範」才動態建立 `youtube-nocookie.com` iframe）；未來綁定 Custom Domain 可藉由 GitHub Pages 自動 301 轉址無痛繼承權重。

### 22.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **純客戶端 `fetch('moves.json')` 動態渲染詞條** | 部分輕量爬蟲與 AI 檢索器不會等待非同步 JS 渲染，將導致 100 招舞步名稱無法被穩定收錄。 |
| **在頁面初始靜態放置 100 個 YouTube `<iframe>`** | 會觸發數十 MB 的播放器腳本與追蹤請求，嚴重拖慢手機首屏載入。 |

### 22.3 動作家族專頁升級 (`/salsa/families/*` — Issue #114)
1. **雙軌並存架構**：完整保留既有的百式總表（`/salsa/on2/footwork/` 100 招等），並由同一份 `salsa/moves.json` 與 `scripts/build-glossary.py` 自動額外生成 13 個動作家族專頁（10 Footwork + 3 Partnerwork）與總覽頁 `/salsa/families/`。
2. **UI/UX 與內容厚度**：
   - 於 `moves.json` 家族定義中新增 `focus`、`music`、`practiceTip` 三項導讀欄位，避免空殼頁。
   - 若該家族同時具備 On2 與 On1 詞條（如 Suzy Q、Pachanga、Flare），同頁分區並列方便跨拍點對照。
   - 補齊 `.glossary-card` 的 `scroll-margin-top`，並於 `salsa/glossary.js` 將篩選狀態寫回 URL（`?family=&q=`），避免從家族專頁返回時遺失狀態。
   - 每頁 `og:image` 指向代表動作影片縮圖（`i.ytimg.com/vi/<id>/hqdefault.jpg`），提升 LINE / IG 社群分享預覽品質。
3. **排除將 149 招直接全數拆成獨立單招頁**：目前單招層級僅有影片與 Step 編號、尚未撰寫逐招文字拆解，直接拆成 149 頁對活人 UX 反而造成頻繁跳頁，且易被判定為 Thin Content；改以 13 個高厚度家族頁（Topic Hubs）兼顧主題練習、On2/On1 對照與 SEO/GEO 權重集中。

---

## 23. 雙人舞部落格站內遷移架構 (`/dance/blog/` + `scripts/build-blog.py`)

### 23.1 問題背景
原 `/dance/index.html` 中「Salsa, BrZouk, Bachata 歌詞翻譯部落格」外部連結指向的 `salsa-br-zouk-bachata-lyrics.hashnode.dev` 已失效（HTTP 404），且大量歌詞翻譯、國外 Podcast 全文翻譯與藝人新發行樂評分散於 GitBook（`sunpochin/social-dancing-notes`）。使用者希望改為站內「部落格列表」體驗，並一次性將全部內容搬回 `sunpochin.github.io` 獨立維護，不再依賴 Hashnode 或 GitBook。

### 23.2 設計決策
1. **Markdown 單一事實來源 + 零依賴 Python 生成器 (`scripts/build-blog.py`)**：
   - 將原 `social-dancing-notes` 的 60 篇正式文章（排除自動化測試殘檔 `auto-test-page.md` 與 4 份重複草稿，保留未列入目錄但完整的 Fernando Sosa Part 1 訪談並修正誤植標題）匯入至 `dance/blog/posts/<category>/<slug>.md`，保留每篇自原 Git 歷史萃取的真實發布與修改時間戳記（ISO 8601 `+08:00`）。
   - `scripts/build-blog.py` 僅使用 Python 標準函式庫（無須額外 pip/npm 套件），將 Markdown 編譯為 `/dance/blog/index.html` 與 60 篇獨立靜態 HTML 文章頁，同時自動將所有 GitBook `{% embed %}` 與舊版 YouTube `<iframe>` 轉譯為符合全站憲法的 **Lite YouTube Embed**（靜態封面圖＋點擊才載入 `iframe`）。
2. **站內預渲染列表 + 懶載入全文檢索 (`dance/blog/blog.js` + `search-index.json`)**：
   - 60 張文章卡片全部靜態輸出於 `/dance/blog/index.html`（含 `Blog` / `BlogPosting` Schema.org JSON-LD），確保搜尋引擎與 AI 爬蟲完整索引；前端透過 `data-group`、`data-series`、`data-search` 與 `data-date` 屬性即時篩選與排序，並同步網址列 `?category=lyrics` / `?category=podcast` 參數。
   - 60 篇文章正文純文字合計約 900 KB，不直接塞進 `index.html` 以免拖慢首屏；由 `scripts/build-blog.py` 另行輸出 `dance/blog/search-index.json`，在讀者聚焦或輸入搜尋框時才懶載入（lazy-load）。同時透過 Unicode NFD 去除重音符號比對（輸入 `Ayé` 或 `Aye`、`Rubén` 或 `Ruben` 皆可命中），並在命中卡片顯示 `<mark>` 內文高亮片段。
3. **純 ASCII Slug 規範**：
   - 將原始含中文字元之檔名（如 `ai巷仔內-*`、`podcast-翻譯-影片-*`）轉換為乾淨語意 ASCII slug，避免跨瀏覽器與爬蟲環境出現冗長 Percent-Encoding 網址。
4. **入口卡片去重合併**：
   - 因歌詞翻譯與 Podcast 全文翻譯皆已整併至 `/dance/blog/`，將 `/dance/index.html` 與 `services.json` 原本對應 Hashnode 與 GitBook 的兩張重複入口卡片合併為單一「Salsa, BrZouk, Bachata 歌詞翻譯與雙人舞部落格」入口，同時於部落格內保留 `?category=podcast` 等深連結篩選供文章麵包屑回跳使用。
5. **根目錄加入 `.nojekyll` 停用 GitHub Pages 預設 Jekyll 建置**：
   - 本站為 100% 預先編譯完成的純靜態 HTML 網站，並未使用 Jekyll。未放置 `.nojekyll` 時，GitHub Pages 預設會啟動 `actions/jekyll-build-pages`，嘗試用 Liquid 解析 `dance/blog/posts/**/*.md` 原始 Markdown 中的 GitBook `{% embed url="..." %}` 語法，導致部署報錯 `Liquid Exception: Unknown tag 'embed'` 而無法上線。
   - 新增根目錄空檔 `.nojekyll` 後，GitHub Pages 直接發布靜態檔案，徹底根除 Liquid 解析衝突，同時顯著縮短部署時間。

### 23.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **導入 Hugo / Jekyll / Astro 等靜態網站生成器** | 全站其餘頁面皆為 Zero-Build 純靜態 HTML（搭配輕量 Python 腳本如 `build-glossary.py`）；引入大型 SSG 會增加 CI/本地工具鏈維護成本，不如純標準庫 `scripts/build-blog.py` 輕巧可控。 |
| **僅建立列表頁、點擊文章仍跳轉回 GitBook** | 無法達成「站內獨立維護、不再依賴外部平台」的目標，且外連至 GitBook 會分散主網域 SEO 權重並喪失全站一致的閱讀體驗與 Lite YouTube 效能優化。 |
| **使用前端 JS 動態 `fetch()` 讀取 `.md` 即時渲染（SPA）** | 搜尋引擎與 AI 爬蟲難以穩定索引 60 篇文章正文，且單篇無法各自擁有獨立的 `<title>`、Open Graph 預覽圖與 `Article` JSON-LD 結構化資料。 |
| **建立 `_config.yml` 僅 `exclude: [dance/blog/posts]` 或改寫原始 `.md` 語法** | 全站原本就不需要 Jekyll；保留 Jekyll 只會浪費建置時間，未來任何文件或新文章若含 `{{` / `{%` 仍可能再度觸發 Liquid 爆錯。直接加入 `.nojekyll` 才是純靜態站點最乾淨的標準作法。 |

---

## 24. 全站 SEO 與 AIEO（AI 搜尋引擎優化）結構化升級

### 24.1 問題背景
在為 `/dance/blog/lyrics/pa-que-venga-el-ire.html` 導入快速導讀表與 `FAQPage` 問答結構時，盤點全站發現：
1. `/dance/blog/` 雖然每篇皆有 `Article` JSON-LD，但缺少 `BreadcrumbList`、`keywords`、`isAccessibleForFree` 以及由 `## 常見問題` 自動萃取的 `FAQPage` 結構化資料；且 `build-blog.py` 的 Markdown 連結正則會被含括號的網址（如 Wikipedia 的 `Ori_(Yoruba)`）截斷。
2. 主入口頁（`index.html`、`dance/index.html`、`dance/playlist.html`、`family-health-note/index.html`、`care-translate/index.html`）缺少 `canonical` 與 Schema.org 實體描述，且 `work/index.html` 遺留了與 `sitemap.xml`／`llms.txt` 相衝突的 `noindex, nofollow`。

### 24.2 設計決策
1. **生成器層級統一強化（`scripts/build-blog.py`）**：
   - 採用 `@graph` 統一輸出 `Article`（含 `keywords`、`isAccessibleForFree`）、`BreadcrumbList` 與自動從 `## 常見問題` 擷取的 `FAQPage` JSON-LD，避免手動複製 61 份 HTML 或為短篇樂評硬塞樣板字。
   - 修正 Markdown 連結正則支援單層成對括號，確保百科條目外鏈不破版。
2. **核心入口頁（含 `/work/`）補齊實體 Schema 與 Canonical**：
   - 依使用者裁示將「全站公開頁面（含 `/work/`）一律允許搜尋與 AI 索引」寫入 `AGENTS.md` 第 8 節憲法，移除 `work/index.html` 的 `noindex, nofollow` 並補上 `ProfilePage` + `BreadcrumbList` JSON-LD。
   - 於其餘 5 個公開入口頁補齊 `<link rel="canonical">` 與對應的 JSON-LD 實體，並同步更新 `llms.txt` 記載的部落格總篇數（61 篇，含 12 篇歌詞翻譯）。

### 24.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **批次為所有 60 篇舊文章強行補寫「導讀表＋FAQ」正文** | 短篇樂評或單段訪談摘要本就精簡，硬塞重複樣板反而稀釋原創內容價值且增加維護負擔；由生成器統一補強結構化 Schema 才是零維護成本的正解。 |

---

## 25. Flamenco 佛拉明哥與舊部落格典藏分區（`/flamenco/`）

### 25.1 背景與目標
將 2005–2024 年累積於 Blogger（`https://flamenco-pachinko.blogspot.com/`）的 616 篇文章完整抓取備份至站內獨立分區 `/flamenco/`，並以 Flamenco 佛拉明哥（440 篇）為核心分類主軸，同時保留世界音樂（Fado / Sevdah / Tango，63 篇）、Salsa/Bachata/Zouk（41 篇）與早期隨筆（72 篇）。

### 25.2 設計決策與架構
1. **Single Source of Truth（`flamenco/data/posts.json`）＋ 零依賴生成器（`scripts/build-flamenco.py`）**：
   - 透過 Blogger JSON Feed 分頁抓取全部 616 篇文章並本地備份 4 張 Blogger 圖片至 `flamenco/assets/images/`，消除外部圖床失效風險。
   - 清除早期 2010 年失效 Flash `<object>` 嵌入，並自動萃取文章內 YouTube 連結轉為 **Lite YouTube Embed**（靜態縮圖 + 點擊載入 `iframe`，複用 `dance/knowledge/yt-lite.js`）。
2. **首屏 SEO ＋ 616 篇高效能分頁與懶載入全文檢索**：
   - `flamenco/index.html` 靜態輸出最新 30 篇文章卡片確保零 JS 可讀性與 SEO，前端 `flamenco/flamenco.js` 透過輕量 `posts-index.json`（288 KB）提供 616 篇分類／子主題／年份篩選與每頁 30 篇分頁，避免一次在 DOM 渲染 616 張卡片造成卡頓。
   - 全文搜尋（`search-index.json`，1.2 MB）在使用者聚焦或輸入搜尋框時才懶載入，並沿用 NFD 去重音正規化比對西班牙文／葡萄牙文重音字（如 `alegría` / `Camarón`）。

### 25.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **只抓有 `flamenco` 標籤的文章、捨棄其餘文章** | 許多早年佛拉明哥文章未打 `flamenco` 標籤（僅標記曲式或歌者名），且使用者希望完整備份舊站；採全量 616 篇抓取並提供分類與子篩選才不遺漏任何紀錄。 |
| **將 616 張卡片與全文直接塞入 `flamenco/index.html`** | 會讓單一 HTML 超過 1.5 MB 且初始 DOM 過肥；拆分為靜態首頁 30 篇 + `posts-index.json` + 懶載入 `search-index.json` 兼顧首屏速度與完整檢索。 |

---

## 26. `/dance/` 頂部 2026 年度 Salsa 音樂獎票選焦點入口

### 26.1 背景與目標
為即將展開的「2026 年度 Salsa 音樂獎票選」（`https://salsa-awards-2026.pages.dev/`，期間 `2026.12.22 – 12.31`）在 `/dance/` 入口頁提供最明顯且直覺的首屏導流，確保桌面與手機訪客進站第一眼即能掌握票選亮點並點擊投票。

### 26.2 設計決策
1. **雙重曝光入口（非 Sticky 頂端快訊條 ＋ `<main>` 最上方高對比焦點大卡）**：
   - 於 `<body>` 最頂端、sticky `.site-header` 之外放置 `.awards-top-ribbon`，讓訪客在頁首（y=0）立即看到投票時間與 CTA，同時避免捲動時長期佔用手機固定導覽列的可視高度。
   - 於 `<main class="main-content life-main">` 最上方放置深墨底金邊的 `.awards-spotlight-card`（整卡單一 `<a>` 連結），清楚呈現 50 首精選、選出 Top 3、免登入邊聽邊投、IG 限動黑膠圖卡與 2027.01.03 揭曉時間。
2. **樣式隔離（僅修改 `dance/styles.css`）**：
   - 新增樣式與 `.life-main` 微調全部限定於 `dance/styles.css`，不更動全站共用 `styles.css`，並支援 `@media (max-width: 720px)` RWD 與 `@media (prefers-reduced-motion: reduce)` 無障礙降噪。

### 26.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **將活動快訊條放進 sticky `.site-header` 內** | `styles.css` 將 `.site-header` 設為 `position: sticky; top: 0;`，塞入快訊條會在手機捲動瀏覽下方清單時長期遮擋過多螢幕高度。 |
| **僅做成一般 `.life-link-item` 列表項** | 與下方常駐連結視覺同質化，在活動期間缺乏足夠的辨識度與倒數／獎勵提示。 |

---

## 27. Partnerwork 雙軌分類架構：主家族 + 八大互動機制標籤 (`salsa/moves.json` + `docs/ai/salsa-glossary.md`)

### 27.1 設計決策
1. **為何採用「主家族（Single Family）＋ 八大互動標籤（Multi-Tag）」雙軌制**：
   - 雙人動作往往跨越多種力學機制（例如 `Copa Right Turn` 既是 Right Turn 又是 `#6 Check` 與 `#7 Counter Balance`；`Shadow Titanic` 同時涉及 `#1 Position`、`#2 旋轉`、`#4 換手` 與 `#5 手位高度`）。
   - 保留現有 3 大主家族（`right-turn`、`left-turn`、`foundation-cbl`）確保已建立的 `/salsa/families/<id>/` SEO 專頁網址完全不變（Zero Breaking URLs），同時在 `salsa/moves.json` 新增 `partnerworkTags`（參照 Martin Hong《Salsa 雙人的基本規則－框架》八大互動維度：`position`、`turn-spin`、`cbl`、`hand-change`、`hand-height`、`check`、`counter-balance`、`leader-turn`）。
2. **多維交集篩選與角色提示**：
   - `salsa/glossary.js` 支援主群組 × 互動標籤（可複選 AND 交集）× 關鍵字搜尋，並同步至網址 `?family=...&tags=...&q=...`。
   - 選取單一互動標籤時，`.tag-banner` 會動態顯示對應的 **Leader 練習重點** 與 **Follower 練習重點**。
   - `scripts/build-glossary.py` 亦將標籤寫入卡片 `.card-tags` 與 Schema.org `DefinedTerm` 描述，提升 AI 與搜尋引擎索引完整度。

### 27.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **直接拆掉 `foundation-cbl`、改為 6 個單選主群組** | 會讓 `/salsa/families/foundation-cbl/` 網址失效，且像 `Copa Right Turn` 仍無法同時出現在「右轉」與「Check」篩選結果中。 |
| **僅在 `docs/ai/salsa-glossary.md` 紀錄原則、不實作前端篩選** | 使用者無法直接在 `/salsa/on2/partnerwork/` 快速找出所有含 Check、Counter Balance 或 Leader 自轉的雙人招式。 |

---

## 28. 2026 技術深度長文與 Archify 互動架構圖專區 (`/work/deep-dives/`，#124)

### 28.1 設計決策
1. **專區分層與零額外建置步驟**：
   - 新增 `/work/deep-dives/` 總覽頁、共用樣式表 `styles.css` 與三篇深度長文（`family-health-note-rls-edge-security.html`、`reviewlatch-empirical-oss-audit.html`、`three-piece-agent-harness.html`），延續全站純靜態 HTML 與 Clean Editorial Slate 設計系統，不引入額外前端框架或建置相依。
   - 三張互動式架構圖以 `archify` 產製並同時保留typed JSON 原始規格與 standalone `.html` 產出於 `/work/deep-dives/diagrams/`，皆通過 `--quality showcase` 9/9 驗證與無頭瀏覽器 `visual-check`；文章頁採同源 `loading="lazy"` `<iframe>` 嵌入並附全螢幕連結（不受限於僅針對 YouTube 的 Lite Embed 規範，初次載入零外部網路請求）。
2. **語系與證據誠實原則**：
   - Archify 內建 Viewer UI 僅支援 `en` 與 `zh-CN`，故省略 `meta.locale` 並在文章圖說與頁尾明確揭露固定按鈕文字回退為英文，以確保繁體中文內容與精確技術識別碼不被誤標或混雜。
   - ReviewLatch 實證文章先以已驗證的 25-repo / 500-PR 基準上架並預留 `[KH-2]` 佔位區，隨後依 `reviewlatch` PR #35（`docs/empirical-150-audit.md` 與 `docs/data/empirical-150-summary.json`）補齊 **149 / 150 倉（2,980 筆 PR）** 實測數據、8 大生態系分層表與 `review.user: null`／`POST /graphql -i` 配額標頭發現，同時保留 25-repo 欄位作為對照基準不覆寫；三件式 Harness 文章亦明列離線合成基準之驗證界線。
   - 依全站 SEO／AIEO 規範維持公開可索引，同步更新 `work/index.html` 入口連結、`sitemap.xml` 與 `llms.txt`（各文章皆含 canonical、Open Graph 與 Schema.org `TechArticle` / `BreadcrumbList` JSON-LD）。

### 28.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **一併提交 `.visual-check.*` 截圖與 JSON sidecar** | 單次驗證會產生 18 個、逾 3 MB 的臨時 PNG/JSON 產物，會無謂膨脹靜態站 repo；僅保留可重現的 JSON 規格與正式交付 HTML。 |
| **直接複製 `work/index.html` 中已過期的 Cloudflare Worker 舊敘事** | 查證 `family-health-note/TECHNICAL.md` 與 `blood-pressure-notifier/index.ts` 後確認舊 Worker 已於 2026-09-07 停用、共用 Telegram 群組於 2026-10-09 退場；新長文必須以實際原始碼為準。 |
| **將 `archify` `meta.locale` 設為 `zh-CN`** | 會讓繁體中文架構圖混入簡體 Viewer UI 按鈕與錯置 `<html lang="zh-CN">`，不如省略並誠實揭露英文固定 UI 回退。 |

---

## 29. Salsa Skill Path 學習路徑與練舞抽卡專頁 (`/salsa/practice/` + `salsa/practice-store.js`)

### 29.1 設計決策
1. **Single Source of Truth + 建置期 DAG 驗證**：
   - `salsa/moves.json` 僅儲存正向 `prerequisites`（限定同系列）與跨系列鏡像對應 `relatedMoves`（避免將 `partner-mirror` 鏡像練習誤標為硬性前置條件）。
   - `scripts/build-glossary.py` 自動反向算出 `nextMoves`，並驗證所有 ID 存在、無自我引用且透過 DFS 確保為有向無環圖（DAG），再以 `posixpath.relpath` 產生跨頁相對連結渲染至總表卡片與 13 個 `/salsa/families/*` 學習路徑地圖。
   - 遵循「寧缺勿濫」原則：`classic-style` 多數造型步法與待確認的 Partnerwork `#19 Lasso`、`#23 Behind the Back`、`#28 Back to Back` 暫時留空；使用者明確拍板保留 `#17 Extended Titanic` 與 `#29 Toss and Go` 前置關係。
2. **獨立 `/salsa/practice/` 專頁與共用 `localStorage` 儲存層**：
   - 依使用者需求額外開立獨立頁面 `/salsa/practice/`，直接 `fetch('../moves.json')` 保持與資料單一來源同步，並透過共用 `salsa/practice-store.js` 與所有字彙表頁同步「已練過 / 收藏 / 最近 8 組紀錄」。
   - 「照學習路徑遞進」模式會依據 DAG 拓撲深度優先從篩選池抽出具有直接前後關係的動作鏈；若範圍內尚無串聯邊（如 `classic-style`），誠實顯示提示並退回隨機搭配。
   - 全程恪遵 Lite YouTube Embed（點擊播放才載入 `youtube-nocookie.com`）與 SEO/AIEO 公開索引規範（完整 `canonical`、`Open Graph`、`WebApplication` + `BreadcrumbList` JSON-LD，同步 `sitemap.xml` 與 `llms.txt`）。

### 29.2 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **在 `moves.json` 同時手寫 `prerequisites` 與 `nextMoves`** | 雙向手寫極易出現單邊漏改或不同步，改由 `build-glossary.py` 與 `practice.js` 反向計算更可靠。 |
| **強行幫 100 + 29 招全部填滿前後順序** | 造型風格步法本無強制先後順序，硬猜會誤導練習者。 |
| **把抽卡器只塞進各列表頁上方折疊區** | 依使用者選擇，獨立專頁 `/salsa/practice/` 更適合在教室手機直開使用、支援 URL 深連結與進度總覽卡片。 |
| **依賴後端資料庫儲存練舞進度** | 本站為 GitHub Pages 純靜態架構；免登入 `localStorage` 零維護成本且保有完全隱私。 |

---

## 30. SEO / AIEO Phase 1：基礎爬蟲解鎖與舊站權重移轉（Issues #104–#108）

### 30.1 問題背景
完成 616 篇 `/flamenco/` 典藏搬遷後，全站突破 730 個公開頁面，但仍存在五大搜尋與 AI 爬蟲瓶頸：
1. `sitemap.xml` 僅收錄 `/flamenco/` 首頁，未暴露 616 篇獨立文章網址與 `lastmod`，且 `robots.txt` 尚未明確放行新一代 AI 搜尋爬蟲（`OAI-SearchBot`、`ChatGPT-User`、`Claude-SearchBot`、`Applebot`）。
2. `/flamenco/index.html` 為兼顧首屏效能僅靜態輸出前 30 篇，第 31–616 篇仰賴 `flamenco.js` 動態分頁，導致不執行 JavaScript 的 AI 搜尋爬蟲幾乎看不到 95% 歷史文章。
3. 各分區頁面的 Schema.org `Person` 定義各自為政且缺少統一 `@id`、`sameAs` 與完整跨領域 `knowsAbout`，搜尋與 AI 知識圖譜難以將「前端工程師」與「佛拉明哥／拉丁音樂研究者」聚合為同一實體。
4. 舊部落格 `flamenco-pachinko.blogspot.com` 累積近 20 年網域權重與外鏈，尚未建立跨網域 Canonical 訊號與訪客搬遷導流橋接。
5. 靜態站點每次發布新內容需被動等待 Bing / Google 重新爬取，影響 ChatGPT Search（底層依賴 Bing）的收錄時效。

### 30.2 設計決策與實作架構
1. **分拆式 Sitemap Index 與 RFC 9309 `robots.txt`（#104）**：
   - 建立 `sitemap_index.xml` 指向 `sitemap-main.xml`（主站 112 頁，含 `/salsa/families/*`、`/salsa/practice/` 與 `/work/deep-dives/*`，並由 `scripts/build-blog.py` 維護部落格區塊）與 `sitemap-flamenco.xml`（由 `scripts/build-flamenco.py` 每次自動產出 `/flamenco/`、`/flamenco/archive/` 與全部 616 篇含精確 `lastmod` 之獨立網址）。
   - 因 GitHub Pages 無法為 `sitemap.xml` 設定 HTTP 301 重定向，將原 `sitemap.xml` 升級為與 `sitemap_index.xml` 內容一致之合法 `<sitemapindex>`，確保既有 Search Console 提交不中斷且立即解鎖 616 篇文章。
   - `robots.txt` 指向 `sitemap_index.xml`，並逐一放行 `Googlebot`、`Bingbot`、`Applebot`、`OAI-SearchBot`、`ChatGPT-User`、`GPTBot`、`PerplexityBot`、`Claude-SearchBot`、`ClaudeBot`、`Google-Extended`；依 RFC 9309 規則於每組皆明確保留 `Disallow: /dance/knowledge/_template.html`。
2. **零 JS 純靜態全目錄頁 `/flamenco/archive/`（#105）**：
   - 於 `scripts/build-flamenco.py` 新增 `build_archive_page()`，依年份（2024 → 2005）直接輸出全部 616 篇 `<a href="../posts/<slug>.html">` 純 HTML 清單、日期與精簡分類標籤，並內嵌 `CollectionPage` + `BreadcrumbList` JSON-LD。
   - 全頁零可執行 `<script>`、檔案僅約 175.5 KB（遠低於 200 KB 上限），並於 `/flamenco/index.html` 頁首與分頁列下方、文章頁尾、`sitemap-flamenco.xml` 及 `llms.txt` 全面串聯。
3. **全站統一 Personal Entity Graph（#106）**：
   - 新增 `scripts/person_entity.py` 作為唯一事實來源，定義 Canonical `"@id": "https://sunpochin.github.io/#person"`、已驗證之 `sameAs`（GitHub、LinkedIn、Spotify、舊 Blogger、Hashnode）與跨領域 `knowsAbout`（前端架構、TypeScript、自動化測試、Flamenco、Salsa Musicality、Brazilian Zouk、Fado、Sevdah 等）。
   - 四大主入口頁（`/`、`/work/`、`/dance/`、`/flamenco/`）在 `@graph` 中保留完整 `Person` 節點；其餘 726 個公開文章與子頁（涵蓋 `build-blog.py`、`build-flamenco.py`、`build-glossary.py`、`/salsa/families/*`、`/salsa/practice/`、`/work/deep-dives/*` 與靜態知識／Svetlana 頁面）採用含 `@type`、`@id`、`name`、`url` 之精簡參照，兼顧跨頁知識圖譜串聯與單頁 Google Rich Results 驗證不缺 `name` 欄位。
   - 內建 `python3 scripts/person_entity.py --check` 自動化稽核指令（略過 `_template.html`、`meta refresh` 跳轉頁與 `work/deep-dives/diagrams/` 由 Archify 產製之獨立 iframe 架構圖，並以結構化 `@id` 節點走訪驗證），可於 1 秒內驗證全站 730 個公開 HTML 的 JSON-LD 語法與實體參照一致性。
4. **Blogger 舊站單行外部腳本橋接（#107）**：
   - `scripts/build-flamenco.py` 自動產出 `flamenco/blogger-map.json`（616 筆純 pathname → 新站網址對照表，相容 `.blogspot.tw` 等區域網域與 `?m=1` 行動版參數）與 `flamenco/blogger-bridge.js`。
   - 橋接腳本非同步讀取對照表後，僅於首頁或精準命中新站文章（搭配 `hasOwnProperty` 與 `NEW_BASE` 前綴驗證）時覆寫／插入 `<link rel="canonical">` 與執行 `AUTO_REDIRECT`（附 `?noredirect=1` 豁免參數）；遇未命中路徑（如標籤頁）或網路異常時僅顯示非侵入式頂部導流橫幅，保留舊頁原有 canonical 與正常閱讀體驗。
   - 撰寫 [`docs/blogger-migration-guide.md`](docs/blogger-migration-guide.md) 提供 30 秒一次性貼上步驟與未來純靜態 XML Canonical 升級路線。
5. **GitHub Actions IndexNow 自動推播與驗證清單（#108）**：
   - 於根目錄建立公開網域驗證檔 `fd997637de0948b188f55f93c2aa50f6.txt`（依 IndexNow 協議刻意公開，非機密憑證）。
   - 新增零依賴推播腳本 `scripts/submit-indexnow.py` 與 `.github/workflows/indexnow.yml`（採最小權限 `contents: read`、40 碼 commit SHA 釘選外部 Actions、`persist-credentials: false`、`timeout-minutes: 5` 與全環境變數傳參防注入）：當 `main` 分支有 `.html` 新增、修改、複製或更名（`--diff-filter=AMCR -z`，含 RFC 3986 路徑百分比編碼與完整 `<head>` `noindex`/跳轉過濾）時自動篩出公開頁（略過 `_template.html`、`work/deep-dives/diagrams/`、`meta refresh` 與 `noindex` 頁），單次上限 100 筆（優先淺層入口頁）；正式推播前先輪詢確認 GitHub Pages `keyLocation` 與抽樣目標頁皆回傳 HTTP 200（避免平行部署競態導致 422/404），並以腳本內異常攔截 + `continue-on-error: true` 雙重防呆確保不阻擋部署；同時支援 `workflow_dispatch`（預設 `core` 12 個核心入口與 `dry_run` 模式）。
   - 撰寫 [`docs/search-console-setup.md`](docs/search-console-setup.md) 供站長於上線後 5 分鐘完成 GSC、Bing Webmaster Tools 與 IndexNow 端對端驗證。

### 30.3 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **把 616 篇 Flamenco 網址全部塞回單一 `sitemap.xml`** | 單檔將突破 4,300 行且 `build-blog.py` 與 `build-flamenco.py` 容易互相覆寫；拆分 `sitemap_index.xml` → `sitemap-main.xml` + `sitemap-flamenco.xml` 更利於 GSC 分區診斷與獨立自動化維護。 |
| **在子頁僅寫 `"author": {"@id": "..."}` 而不附 `name`** | Google Rich Results Test 針對單頁獨立檢查 `Article` / `BlogPosting` 結構化資料時，缺少 `author.name` 會產生警告；採精簡四欄位（`@type`、`@id`、`name`、`url`）可同時滿足跨頁圖譜與單頁驗證。 |
| **在 `sameAs` 臆測尚未提供的 Instagram / YouTube 個人頻道網址** | 錯誤或 404 的 `sameAs` 會污染實體圖譜可信度；現階段僅放入經 GitHub Profile 與站內實證的 5 個真實官方檔案，日後補齊新帳號時只需編輯 `scripts/person_entity.py` 單檔即可同步。 |
| **於 repo 根目錄直接新增 616 份 `/YYYY/MM/*.html` 舊 Blogger 路徑跳轉檔** | 會大幅污染主站根目錄結構且維護成本高；先採零侵入的單行 `blogger-bridge.js` 即可完成 Canonical 與導流，並於 `docs/blogger-migration-guide.md` 保留進階靜態 XML 升級方案供日後按需評估。 |
| **在 `.github/workflows/indexnow.yml` 內用純 Bash/jq 手拼 JSON 與路徑過濾** | Bash 處理含空白／特殊字元檔名、HTML 內容 `meta refresh` 檢查與本機 `--dry-run` 測試均較脆弱；改以零依賴 `scripts/submit-indexnow.py` 更易測試與維護。 |

---

## 31. Agent Harness Reference Architecture (`work/agent-harness/`)

### 設計決策
1. **五件式生產級可靠性閉環與權屬透明化**：
   - 新增 `work/agent-harness/index.html`、`work/agent-harness/styles.css`、`work/agent-harness/harness-loop.workflow.json` 與 `work/agent-harness/diagram.html`，完整串聯 5 階段：`Compaction Guard` &rarr; `Antigravity Session Radar` &rarr; `Agent Verification Skills` &rarr; `ReviewLatch` &rarr; `Archify`。
   - 頁面與實證指標皆明確區分 **3 套自建倉庫**（`sunpochin/antigravity-session-radar`、`sunpochin/agent-verification-skills`、`sunpochin/reviewlatch`）與 **2 套整合使用並維護 Fork 之第三方開源專案**（`Riho-He/antigravity-compaction-guard`、`tt-a1i/archify`），並保留離線合成基準、反事實日誌重播與 GitHub 基準稽核的誠實界線。
2. **Archify Trace-Motion Workflow v2 與 Showcase 門禁**：
   - 採用 `schema_version: 2`（`readable-v2`）、`quality_profile: "showcase"` 與 `animation: "trace"`，將 5 階段主軸置於中央泳道 `pipeline`、本地儲存與 Fail-Closed 護欄置於下方相鄰泳道 `guards`，確保所有垂直／跨段邊線零交叉、零模糊共線走廊，通過 9/9 Showcase 檢查與 `visual-check`（1440&times;900、1600&times;1000、1920&times;1080、2048&times;1320 雙主題零溢位）。
   - 為避免與 `work/styles.css` 及進行中的 `work/deep-dives/` PR (#125) 互相干擾，新增頁面樣式完全隔離於 `work/agent-harness/styles.css`（支援深淺色手動與系統偏好切換），`work/index.html` 入口插於 `.projects-grid` 起點、`sitemap-main.xml` 獨立標記 `AGENT_HARNESS_SITEMAP`（原 `sitemap.xml` 已於 #120 改為 `<sitemapindex>`）、`llms.txt` 附於檔尾。

### 排除的替代方案 (Rejected Alternatives)
| 替代方案 | 排除原因 (Why Rejected) |
| :--- | :--- |
| **直接將新入口插在 `work/index.html` 的 `.hero-links` 或修改共用 `work/styles.css`** | `.hero-links` 與 `sitemap.xml` `/work/` 區段正由 PR #125 修改，改動同區段會製造無謂合併衝突；隔離樣式與獨立區段可維持零衝突整合。 |
| **在 `archify` 規格中使用 `meta.locale: "zh-CN"`** | Archify 固定 Viewer UI 僅支援 `en` 與 `zh-CN`，設為 `zh-CN` 會讓繁體中文站點出現簡體控制按鈕；改採英文圖表標籤搭配 `meta.locale: "en"` 並於圖說註明。 |
| **將 `.visual-check.*` 截圖與 JSON sidecar 一併提交至 Git** | 4 張截圖與聯絡表單次會產生數 MB 臨時二進位檔，保留可重現的 `harness-loop.workflow.json` 與 `deliver` 產出之 `diagram.html` 即可。 |

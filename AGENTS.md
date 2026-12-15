# Project Rules & Constitution (核心憲法)

All AI agents must strictly follow this canonical source of truth. Do not invent or follow conflicting rules.
所有 AI Agent 必須嚴格遵守此規則。請勿自行發明或遵循相衝突之規則。

---

## 1. Tool Hierarchy (工具定位)

* **Primary Engineer (Claude Code)**: 
  - Main Surgeon (主刀醫師). Handles architecture decisions, production code changes, database migrations, security policies, and final reviews of other agents' work.
* **Secondary Assistant (Antigravity)**: 
  - Intern/Scout (實習生/探路員). Handles implementation planning, UI prototyping, browser verification, low-risk patches, and task screenshots. Important changes must be reviewed by Claude Code or the User.

---

## 2. Prime Directive (最高原則)

Every code modification, regardless of size, must execute these 4 steps:
每次修改，不論大小，都必須執行以下四個步驟：

1. **ELI5 Explanation (小朋友解說)**: 
   - Provide a extremely simple, non-technical explanation of the changes in the final chat response.
   - 在回應裡用最簡單的語言說明這個改動做了什麼，讓完全不懂技術的人也看得懂。
2. **Why-Not-What Comments (程式碼註解)**: 
   - Add concise Traditional Chinese comments in the modified code explaining "why" a change was made (not just "what" the code does). Highlight traps, non-obvious decisions, or execution orders.
   - 在修改的程式碼裡加上繁體中文註解，說明「為什麼這樣做」。特別標明有坑、非直覺決策與重要執行順序。
3. **Technical Docs (技術文件)**: 
   - Update `TECHNICAL.md` for feature or architectural changes, detailing design decisions and rejected alternatives.
   - 涉及架構或新功能時更新 `TECHNICAL.md`，說明設計決策與排除的替代方案。
4. **Commit, Push & PR (自動推送與開立 PR)**: 
   - Work on a new branch. Commit and push immediately after completing a single task. Do not accumulate commits.
   - 所有修正都必須開新分支。每做好一件事立刻 commit 且 push，不累積。
   - Commit Message Format: `type: Title\n\nDetailed why-explanation`
   - **Git Workflow Strict Rule**: If committing on a branch other than `main`, automatically and directly push the changes to the remote Git repository without waiting for user instructions. Do not push directly to the `main` branch.
   - **Auto PR Creation & Auto-Merge (自動開立 PR 與例行內容自動合併上線)**:
     - 功能或修正完成、驗證、提交並推送到遠端分支後，必須**立即**使用 `gh pr create` 自動開立**非 Draft** 的 Pull Request（目標分支通常為 `main` 或專案之預設基線分支，如 `staging`）。不得等待使用者額外提醒，也不得讓遠端分支推上去卻沒有 PR。
     - PR 內容須包含：變更摘要、動機原因、受影響範圍與驗證結果。
     - **例行內容自動合併與部署 (Routine Content Auto-Merge & Deploy)**：針對如現場播歌紀錄、Spotify 歌單新增與 Tally 回饋連結更新（例如 `/life/playlist.html`）等低風險例行靜態內容變更，開立 PR 且驗證無誤後，一律直接自動執行 `gh pr merge --merge` 合併進 `main` 分支並確認 GitHub Pages 部署上線，提供正式線上連結供使用者直接檢閱。

---

## 3. Safety Boundaries & Destructive Commands (安全政策)

Never run destructive commands without explicit user approval.
未經使用者明確同意，絕對不可執行破壞性指令。

* **Forbidden Commands**: `rm -rf` (mass deletion), `git reset --hard`, `git clean -fd`, `drop table`, `truncate table`, `supabase db reset`, `supabase db push`, `vercel deploy --prod`, overwriting `.env` files.
* **Protected Resources**: `.env*` files, OAuth credentials, Supabase service role keys, private certificates, production databases.

---

## 4. Coding & Testing Workflow (開發與測試流程)

1. Claude Code reads `AGENTS.md` and implements the primary feature/fix.
2. Antigravity can be called to draft plans, prototype UI, and perform browser-based verification.
3. Verify changes by running existing unit tests and linters.
4. Inspect `git diff` carefully before preparing the commit.
5. Create a clean commit on a feature branch, and push immediately.
6. Automatically create a non-draft Pull Request using `gh pr create`.
7. **Routine Fast-Track (例行快速通道)**：針對低風險例行靜態更新（如現場播歌歌單與 Tally 回饋表單），PR 開立後直接執行 `gh pr merge --merge`，並驗證 GitHub Pages 正式部署上線，提供最終網址供使用者直接檢視。

### 4.1 靜態專案加速與防微操防線 (Static Site Fast-Path & Anti-Micro-Loop Rules)
* **禁止微操迴圈 (Anti-Micro-Loop)**：凡跨檔案字串更名、網域替換或專有名詞統一，嚴禁使用 `view_file` 與 `replace_file_content` 進行逐段微操（避免因數十次 LLM 往返陷入數百步驟與極高延遲）。
* **強制優先使用批次工具**：跨檔案字串更名必須優先使用 `scripts/fast-replace.sh` 或 Shell 批次指令一鍵替換，並以 `git diff` 審查變更。
* **自動化全站驗證**：提交變更前必須執行 `./scripts/check-brand.sh`，確保無殘留舊品牌名稱、無無效網域、JSON 語法完好且關鍵靜態資產齊全。

### 4.2 Git Worktree 隔離工作流 (Git Worktree Isolation Workflow)
為避免多對話同時作業時在主目錄切換分支導致互相覆蓋或干擾，所有需要修改檔案的任務皆須遵守：
* **主目錄鎖定 `main`**：禁止在主工作目錄執行 `git checkout -b` 切換分支（若主目錄當前不在 `main`，應先切回乾淨的 `main`）。
* **獨立 Worktree 開發**：接到修改任務時，先從最新 `origin/main` 建立獨立 worktree 進行編輯、驗證、Commit、Push 與開立 PR：
  ```bash
  git fetch origin main
  git worktree add ../sunpochin-worktrees/<worktree-name> -b <branch-name> origin/main
  ```
* **完成後清理**：PR 推上遠端並完成開立（或依例行快速通道 `--merge`）後，執行 `git worktree remove ../sunpochin-worktrees/<worktree-name>` 清理暫存工作區，並視需要執行 `git worktree prune`。

### 4.3 本地即時預覽與多 Worktree 隔離規範 (Local Hot-Reload Preview & Multi-Worktree Isolation)
為確保每次修改都能即時看到畫面變化，且多個並行工作在不同 worktree 進行時互不干擾，所有 AI Agent 與開發者須遵守：
* **禁止以 Merge PR 作為預覽手段**：日常樣式微調、版面開發與新頁面製作，嚴禁透過「直接 merge 到 `main`」來觀察 GitHub Pages 變化（避免 1～2 分鐘部署延遲、污染 Git 歷史，以及未完成改動彼此覆蓋）。
* **Worktree 獨立動態 Port 預覽**：必須在**當前開發的 worktree 目錄內**執行 `./scripts/preview.sh`（可選 `--no-browser`），腳本會自動探測未佔用的動態 Port（預設從 `4173` 起跳）並啟動僅監聽該 worktree 目錄的 `live-server` hot-reload 伺服器。嚴禁在主目錄（`main`）啟動固定 Port 的伺服器來預覽其他 worktree，亦嚴禁不同 worktree 共用同一 Port。
* **完成後回報 Localhost Preview 位置**：每次任務完成（尤其涉及頁面、樣式或內容修改時），必須在最終回報的 `### Preview` 區塊明確告知使用者去哪裡看本機預覽——包含可點擊的 `http://127.0.0.1:<PORT>/<變更頁面路徑>` 網址、對應的 worktree 路徑與啟動指令（若預覽伺服器已於背景啟動，請保留該 worktree 至 PR 合併或使用者確認檢視完畢後再清理）。
* **例行快速通道例外**：僅第 4 節定義之低風險純靜態內容例行更新（例如在 `/life/playlist.html` 或 `/dance/playlist.html` 新增已知格式之 Tally 連結與 Spotify 歌單），得依例行快速通道直接開立 PR 並 `--merge` 部署上線。


---

## 5. Task Completion Report (任務完成回報規範)

When finishing implementation or git-related work, the final response must end with a structured summary:

### Done
- Bulleted list of key changes made.

### Validation
- Tests/linters/typechecks executed and their pass/fail results (e.g. `bun test tests/unit/... ✅`).

### Git
- **Branch**: `<branch-name>`
- **Commit**: `<short-sha>` (if a commit was created)
- **PR**: Query via `gh pr view --json url --jq '.url'`
  - Pull Request URL: `https://github.com/<owner>/<repo>/pull/<number>`

### Preview
- **Localhost URL**: `http://127.0.0.1:<port>/<path>` (for any visual/page/content work; state the worktree path and `./scripts/preview.sh` command if not kept running)

---

## 6. Humility & Music Sharing Constitution (稱謂謙遜與播歌憲法)

嚴格遵守以下稱謂與文案規範，避免自我膨脹並保持對音樂與舞池的謙遜：

* **嚴格禁止自稱或標榜為「DJ」**：
  - 核心精神：老師提醒現場放歌要常懷謙遜，不用稱自己是 DJ。
  - 全站統一改用「**播歌**」或「**播歌者**」：全站公開頁面（包含 Title, Meta, Hero 標題、作者與團隊簡介、個人標籤等）、技術文件、代碼註解及活動紀錄中，全面禁止使用「DJ」稱謂（例如：原「Salsa DJ」改為「Salsa 播歌」或「現場播歌」，原「DJ 歌單」改為「播歌歌單」，原「Salsa & Bachata DJ」改為「Salsa & Bachata 播歌者與社交舞者」）。
* **活動心得欄位標籤固定為「播歌心裡話」**：
  - 現場播歌專頁（如 `/life/playlist.html`）中的心得標籤一律統一為「**播歌心裡話**」，嚴格禁止使用「DJ 碎碎念」或「DJ 心得」。
* **Tally 匿名回饋與現場歌單固定更新網頁位置 (Tally & Playlist Fixed Location)**：
  - **唯一目標網頁**：固定為 **`/life/playlist.html`**（本地檔案路徑：[`life/playlist.html`](file:///Users/pac/codes/interview/family-care-ops/sunpochin.github.io/life/playlist.html)，正式線上網址：`https://sunpochin.github.io/life/playlist.html`）。
  - **自動定位**：日後只要使用者提供 Tally 表單連結（如 `https://tally.so/r/...`）或現場播歌歌單，一律自動置頂新增至 `/life/playlist.html` 的時間軸（`.dj-events-timeline`）頂端，無須使用者再次提醒加到哪裡。
  - **自動萃取規格**：
    1. 抓取 Tally 頁面標題作為活動名稱與日期（如 `11.10 Brass Monkey 週二 Salsa Bachata night`）。
    2. 自動抓取表單說明欄中的 Spotify 播放清單連結作為綠色按鈕。
    3. 自動將問卷提問或說明文字填入「播歌心裡話」備忘欄。
    4. 恪遵例行快速通道，完成驗證後自動發 PR 並 `--merge` 部署上線。
* **防範原則**：
  - 未來任何新增或更新之頁面、代碼註解與活動紀錄，皆不得再次出現自稱「DJ」或「DJ 碎碎念」之字眼。

---

## 7. Knowledge Article Metadata & Analytics Constitution (知識文章時間戳記與瀏覽數規範)

所有位於 `/life/knowledge/` 之知識分享文章（含範本 `_template.html`）皆須遵守以下可追溯性與統計規範：

* **發布與最後修改時間雙軌同步（顯示 + SEO）**：
  - **畫面呈現**：每篇文章頂部的 `.article-meta-row` 必須使用語意化 `<time datetime="...">` 顯示「發布於 `YYYY-MM-DD HH:mm`」與「最後更新 `YYYY-MM-DD HH:mm`」（採用台灣時區 `+08:00`）。
  - **結構化資料同步**：`JSON-LD` 中的 `datePublished` 與 `dateModified` 必須使用完整 ISO 8601 格式（`YYYY-MM-DDTHH:mm:00+08:00`），與畫面顯示時間保持一致。
  - **自動更新工具**：修改現有文章內容後，執行 `python3 scripts/update-article-meta.py <文章路徑>`（或使用 `--all` 檢查）自動更新「最後更新」時間與 `dateModified`，禁止只改內文而漏改時間，亦禁止依賴 `document.lastModified`（因靜態託管會回傳整站部署時間而非單篇真實時間）。
* **單篇瀏覽數計數（Vercount）**：
  - 每篇知識文章須內嵌 Vercount 容器（`id="vercount_container_page_pv"` 預設 `display: none;`、數值 `id="vercount_value_page_pv"`）並於頁尾載入 `<script defer src="https://events.vercount.one/js"></script>`，使外部 API 失敗或被廣告阻擋器攔截時能優雅隱藏，不破壞版面。
  - 嚴禁在 `/life/knowledge/index.html` 總覽頁以循環呼叫計數 API 的方式讀取各篇數值，避免僅瀏覽目錄頁就灌水各篇文章之瀏覽數。

---

## 8. Content Routing Constitution (內容自動分流與發布憲法)

當使用者提供新文章、筆記、曲目解析、歌單或活動紀錄而未指定放置頁面時，AI Agent 須依下列特徵自動判斷目標位置（詳細發布 SOP 參見 `.agents/skills/life-content-router/SKILL.md`）：

* **路線 A：`/life/playlist.html`（現場播歌紀錄與歌單時間軸）**
  - **判斷訊號**：含特定日期與舞會場地（如 Brass Monkey、Copa）、Tally 回饋連結（`tally.so/r/...`）、Spotify 活動播放清單（`open.spotify.com/playlist/...`），或針對當晚現場的簡短「播歌心裡話」。
  - **執行原則**：置頂新增至 `life/playlist.html` 時間軸頂端，並走第 4 節「例行快速通道」自動開 PR 並 `--merge` 部署上線。
* **路線 B：`/life/knowledge/`（舞蹈與音樂知識專區）**
  - **判斷訊號**：具長期保存與教學價值之內容（Evergreen），如音樂結構解析（Clave、Son Timing、Conga）、單曲深度拆解、編曲與舞步對應、播歌選曲哲學或舞池文化探討（即使內含單曲 YouTube/Spotify 示範連結亦屬此類）。
  - **執行原則**：以 `life/knowledge/_template.html` 建立新文章，同步更新 `life/knowledge/index.html`、`sitemap.xml` 與 `llms.txt`，並恪遵第 7 節時間戳記與 Vercount 規範。
* **路線 C：雙軌分流＋雙向互連（混合型內容）**
  - **判斷訊號**：同時包含「某場特定派對歌單/Tally」與「可獨立成篇的深度音樂/舞蹈解析」。
  - **執行原則**：嚴禁硬塞同一頁；將場次歌單與短心得放入 `/life/playlist.html`，知識長文獨立成篇放入 `/life/knowledge/<slug>.html`，並於兩側互相加上超連結。
* **曖昧邊界處理**：若素材過短或資訊不足以明確歸類（例如僅數句單曲感想，既無活動日期也無知識結構），先向使用者提出 1 個簡短確認問題再動手。

---

## 9. IG Reel Short Video Generation Constitution (IG Reel 短影片自動化產出規範)

當使用者要求為文章（如 Svetlana Ray 系列或雙人舞知識文章）產出 **Instagram Reel 短影片（`.mp4`）** 時，所有 AI Agent 須依下列標準化流程執行，確保視覺版面、安全邊界、音樂版權與輸出規格一致：

1. **版面設計、破圈鉤子與安全邊界（1080 × 1920 直式圖卡）**：
   - 使用獨立 HTML/CSS 範本渲染為 **7 張左右**之高對比深色卡片（`1080x1920`，建議背景 `radial-gradient(circle at 80% 15%, #271515 0%, #09090b 45%, #09090b 100%)`，繁體中文黑體字型 `"PingFang TC", "Noto Sans TC", sans-serif`，重點金黃 `#fbbf24`、警示紅 `#ef4444`）。
   - **IG Reels 安全邊界（Safe Area）**：強制保留 `padding: 190px 150px 300px 88px;`，避開頂部狀態列、右側按讚/留言圖示欄與底部文案遮罩區。
   - **非粉絲破圈演算法規則（Non-Follower Reach Optimization）**：
     - **前 3 秒黃金 Hook（3-Second Hold Rate）**：首張卡片（0～3 秒）決定非粉絲是否停留的關鍵，在於第一人稱的「我」帶出的是**「可複製的實測解法」**還是**「個人狀態標籤」**。**嚴禁**將主詞鎖死在個人狀態的日記式自白（如「身為一個很沒有動力的人，pachinko 自己沒有做到的是……」並把乾貨壓成小字）；應直擊**通用舞者痛點＋可複製工具／實測解法**（可採第二人稱，或保留「實測／整理者」第一人稱，例如：「練舞常沒動力？我自己對照 Svetlana Ray 8 個心法後，發現最容易漏掉這 2 塊」），搭配大字高對比主標，讓陌生舞者在 0.5 秒內看懂對自己的幫助。
     - **高完播率與無聲友善（Completion & Sound-Off Friendly）**：每張卡片停留約 `4.8s`～`6.0s`，單卡只講 1 個核心觀念，確保手機 3 秒內可讀完且靜音狀態下也能看懂；末張前可搭配精簡重點清單誘導重播或暫停閱讀。
     - **高權重互動誘因（Sends > Saves > Story Share 具體場景 CTA）**：
       - 演算法權重排序為：**私訊轉發（Sends per reach）> 收藏（Saves）> 轉發限動（靠人肉二次曝光帶入新路人）**。
       - **嚴禁**無意義的生硬乞求（如「喜歡請按讚收藏分享」等 Engagement Bait）；必須給出**「腦中立刻浮現某張臉」或「未來具體使用時機」**的場景誘因：
         - **私訊轉發**：例如「傳給那個每次記動作都當機／最近練舞卡關的舞伴 💌」
         - **收藏**：例如「下次去舞會或上課前拿出來複習，先按珍藏存起來 📌」
         - **轉發限動（選用）**：適合舞池共鳴金句，例如「如果你也遇過這種舞池瞬間，轉限動看看多少舞友中槍」
       - 末張並附上導流網址（如 `sunpochin.github.io/svetlana`）及原作者 `@svetlana_ray`。CTA 是臨門一腳的放大器，仍須搭配前 3 秒黃金 Hook 才能發揮效果。
2. **無頭瀏覽器截圖渲染（HTML → PNG）**：
   - 透過本機 Google Chrome Headless 將每張 HTML 圖卡輸出為 `1080x1920` PNG：
     ```bash
     "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
       --headless --disable-gpu --hide-scrollbars --window-size=1080,1920 \
       --screenshot=<out.png> "file://<slide.html>"
     ```
   - 產出後須抽樣檢視至少首張與多項目卡片 PNG，確認無文字溢位、裁切或重疊。
3. **無版權原生 Salsa 配樂合成（Python `wave`）**：
   - 使用 Python 標準函式庫（`math`、`struct`、`wave`）於 44.1 kHz 合成 **180 BPM** 原生 Salsa 節奏配樂（含 **2-3 Son Clave**、正拍 **Cowbell**、切分 **Tumbao Bass** 與 **Piano Montuno** 和弦行進 `Am → F → G → E7`），並加上首尾淡入淡出（約 `0.8s`），確保無版權爭議且具備舞池律動感。
4. **FFmpeg 轉場與成片封裝（PNG + WAV → MP4）**：
   - 使用 `ffmpeg` 將各張 PNG 以 `fps=30,format=yuv420p` 與 `xfade=transition=fade:duration=0.4` 串接淡入淡出轉場，並混入合成音軌：
     - 視訊編碼：`libx264`、`-preset medium`、`-crf 20`、`-pix_fmt yuv420p`
     - 音訊編碼：`aac`、`-b:a 192k`、`-shortest`
     - 串流最佳化：`-movflags +faststart`
5. **產物存放與驗證**：
   - 暫存 HTML/PNG/WAV 統一置於當前對話之 `scratch/` 目錄，最終 `.mp4` 輸出至 Artifact 目錄（如 `svetlana-cheat-code-<ep>-reel.mp4`），避免將大型二進位影片檔誤提交進 Git 倉庫（除非明確指定）。
   - 完成後須執行 `ffprobe` 驗證 `1080x1920` 解析度、`h264` + `aac` 編碼與實際總秒數，並於最終回報提供 `.mp4` 絕對路徑。

---

## 10. Salsa Cheat Codes IG Carousel Constitution (Salsa Cheat Codes IG 圖卡製作憲法)

本節規範將 **Svetlana Ray 的《Salsa Cheat Codes》Podcast 繁中翻譯筆記**（作者：Pachinko / 孫柏青），轉化為適合發布在 Instagram 的 **4:5 輪播圖卡（Carousel, 1080x1350px）** 文案、貼文內文（Caption）與視覺生成指令。

1. **寫作人設與語氣規範 (Persona & Tone)**：
   - **創作者身分**：Pachinko（孫柏青），台北 Salsa / Zouk 社交舞者、現場播歌者與舞樂文化研究者（嚴格遵守第 6 節謙遜憲法，不使用「DJ」稱謂）。
   - **語氣風格**：誠實、接地氣、帶點適度的自嘲與幽默感。不說教、不裝大師，以「同為舞者的學習筆記與自我剖析」出發。
   - **語言規範**：一律使用**台灣繁體中文**，保留關鍵 Salsa 與心理學英文專有名詞（如 `arm styling`、`ideomotor training`、`Clave`、`routine`）作為對照。

2. **IG 輪播圖卡標準結構 (Carousel Structure — 固定 8 張架構與破圈規範)**：
   每集 Podcast 摘要預設拆解為 **8 張圖卡**，並嚴格遵守以下起承轉合與非粉絲破圈原則：
   - **Card 1（封面鉤子 — 實測／乾貨主標＋人味副標，嚴禁個人狀態標籤式日記）**：
     - **破圈原則**：Instagram 演算法依賴「首圖停留／滑動率」、「珍藏（Saves）」與「私訊分享（Sends）」決定是否推給非粉絲。「第一人稱」本身沒有問題，關鍵在於這個「我」是**「幫你踩過雷的實測員／整理者（輸出工具與解法）」**還是**「自我剖析的個人狀態標籤」**。陌生人看到「pachinko 沒做到什麼」會直接滑走，但看到「我自己上課實測最有感的 3 件事」或「乾貨主標＋對照心得」會立刻珍藏。
     - **推薦句型（二擇一，讓非粉絲 0.5 秒內看懂幫助並保留人味）**：
       - **寫法 A（實測／整理者視角）**：「練舞常覺得沒動力？**我自己對照 Svetlana Ray 8 個動力心法後**，發現最容易漏掉這 2 塊：」／「聽完這集 Salsa Podcast，**我自己上課實測**最有感的 3 件事」
       - **寫法 B（乾貨放主標＋人味放副標）**：主標「**Svetlana Ray 給舞者的 8 個動力心法**」＋副標「**我自己對照完發現，有 2 塊完全沒做到👇**」
     - **嚴禁寫法**：把主詞鎖死在個人狀態標籤且把乾貨壓在底部小字（如「身為一個很沒有動力的人，pachinko 自己沒有做到的是……」）。
     - 底部標註：`雙人舞學習筆記 💃｜Salsa Cheat Codes EP[X]` 與 `原著 Svetlana Ray ｜ 翻譯 Pachinko (孫柏青) · 1 / 8 →`。
   - **Card 2（主題引言）**：
     - 點出本集標題、副標題，並用 2~3 句話揭示舞者常見的心理卡關與大腦隱形壓力，承接 Card 1 痛點吸引繼續滑動（提高滑動完成率，有助 IG 隔日將第 2 張圖重新推播給未互動者）。
   - **Card 3 ~ Card 7（核心心法拆解 + 個人誠實筆記）**：
     - 依序整理本集的核心觀念（每張 1~2 個重點，字數精簡、適合手機閱讀）。
     - **將個人自嘲與真實卡關移入內頁**：在 pachinko 自己「沒做到」或「最有感」的那幾張卡片底部，加上 `⚠️ pachinko 誠實筆記：` 區塊，保留誠實接地氣的人設溫度，同時不犧牲首圖對非粉絲的吸引力。
   - **Card 8（總結與高權重互動 CTA）**：
     - 提煉本集心理學終極提醒（如「一連串的小蛋糕」比喻）。
     - **強制包含「場景化高權重 CTA」（嚴禁生硬互動誘餌）**：
       - **權重順序**：私訊轉發（Sends per reach，權重最高）> 收藏（Saves，實用價值指標）> 轉發限動（人肉二次曝光帶進非粉絲流量）。
       - **嚴禁寫法**：「喜歡這篇請按讚收藏分享支持一下」（無場景動機，易被判為低質互動誘餌）。
       - **珍藏誘因（給未來使用時機）**：「下次去舞會或上課前拿出來翻一下，先按珍藏存起來 📌」
       - **私訊分享誘因（讓腦中浮現某張臉）**：「傳給那個上課常大腦打結、或是最近練舞卡關的舞伴 💌」
       - **轉發限動誘因（選用，適合共鳴金句）**：「如果你也遇過這種舞池瞬間，轉限動看看身邊多少舞友中槍」
       - **低門檻留言提問**：例如「這幾個秘訣中，你做到了幾個？哪一個對你來說最難？」
     - 頁尾固定附上導流與致謝：`完整翻譯筆記請點主頁連結 🔗`、`原音 Podcast：@svetlana_ray ｜ 翻譯筆記：Pachinko (孫柏青)`。

3. **視覺設計規範 (Visual & Image Generation Rules)**：
   當要求生成或設計圖卡時，必須維持高停留率與全系列視覺一致性：
   - **尺寸比例（硬性規定）**：**一律強制使用 `4:5` 直式滿版（`1080 x 1350 px`）**，**嚴禁使用 `1:1` 正方形**（`4:5` 在手機動態牆佔比面積比 `1:1` 多出約 25%，停留率與滑動率顯著較高）。
   - **首圖對比與配色系統**：首圖須具備高視覺對比與抓眼力（優先採用深色夜店／舞池高對比背景搭配亮色標題，或高反差色塊），避免低對比淺色插畫在動態牆被快速滑過；內頁可使用暖米白底色（`#F7F3EE`）搭配陶土橘（`#D96B43`）、深炭黑（`#23272A`）與暖沙金點綴，遇到「外部刺激 / 夜晚派對 / 痛點警示」卡片可切換為深炭黑底色反轉對比。
   - **排版原則**：資訊層級分明、留白充足、每張卡片右上或頂部標示頁碼進度（如 `3 / 8 →`），避免文字過度擁擠。

4. **IG 貼文內文規範 (Caption Rules)**：
   每次產出圖卡文案時，需同步附上一份可直接複製的 IG 貼文內文：
   - **開頭第一句（痛點＋價值破題）**：延續 Card 1 的通用舞者痛點或具體收穫破題，讓非粉絲在「展開全文」前就被吸引。
   - **中段共鳴（誠實自嘲＋核心心法）**：此處再融入 pachinko 自己沒做到的項目與真實反思，接著條列本集最實用的 3~4 個心法。
   - **結尾高權重 CTA、關鍵字私訊導流與觀察期**：
     - 明確放入**珍藏**與**傳給舞伴**的行動呼籲，並提出具體問題引導留言。
     - **關鍵字私訊導流 CTA（Comment-to-DM，選用）**：可視需求於內文結尾（Hashtags 之前）加上低門檻關鍵字領取連結話術，並務必附上個人檔案 Bio 連結作為備援（避免留言者關閉陌生訊息請求而無法收到私訊），例如：「**留言回覆 `dance` 我就把全文連結傳給你，省下你點我 IG bio 的時間 📩（若未開放陌生訊息或沒收到私訊，也可直接點我個人檔案 Bio 連結閱讀）**」（目的：1. 單字關鍵字降低留言與領取門檻；2. 減少 IG 內文網址不可點擊、須跳出至 Bio 找連結的流失摩擦，方便讀者取得文章連結；不宣稱私訊互動可提升演算法觸及。人工私訊時建議微調問候語，避免短時間內大量複製貼上相同文字被系統誤判為垃圾訊息）。
     - 固定標註 `@svetlana_ray` 與 `sunpochin.github.io/svetlana` 雙人舞專區導流提示，最後附上精準中英文 Hashtags。發布後須觀察 **24～48 小時**（因 IG 輪播具長尾推播效應，隔日仍可能觸發第 2 張圖再推薦），再評估是否調整後續題材。

5. **Agent 執行工作流 (Workflow)**：
   1. 當使用者貼上新的 Podcast 翻譯稿時，**先主動詢問或確認**：「這一集裡面，有沒有哪 1~2 點是 pachinko 自己覺得最難做到、或最有共鳴的？」（若使用者已直接指定，則直接進入下一步）。
   2. 產出 **Card 1 ~ Card 8 完整結構化文字稿**（方便直接貼入設計工具或歸檔於 Git）。
   3. 產出對應的 **IG 貼文內文（Caption）**。
   4. 若使用者下達「做圖卡」指令，依據第 3 點視覺規範逐張生成高解析度圖卡。

6. **產物歸檔與跨裝置同步規範 (Artifact & Git Sync)**：
   為避免在行動裝置（iPhone）網頁端難以檢索特定 Agent Session，所有產出的圖卡檔案必須實體化並同步至遠端倉庫：
   - **實體存檔**：生成圖卡後，必須將圖片依序儲存於 `svetlana/images/epXX/` 資料夾（命名格式：`01.png` 至 `08.png`，並於同目錄存檔 `post-copy.md`）。
   - **自動推送與 PR**：確認 8 張圖卡與 `post-copy.md` 皆已寫入本地磁碟後，依第 4.2 節 Worktree 隔離工作流建立獨立分支、執行 `git commit -m "docs(epXX): add IG carousel cards and copy"`、推送至遠端並以 `gh pr create` 開立 PR（嚴禁直接推送至 `main`）。
   - **完成回報**：PR 建立或合併完成後，在對話中提供該集數 `svetlana/images/epXX/` 資料夾的 GitHub 網頁直達連結，方便使用者直接於手機端下載。

---

## 11. Lite YouTube Embed Constitution (輕量 YouTube 靜態封面圖嵌入規範)

為確保手機瀏覽器開啟文章時幾乎零額外負擔，全站所有頁面（包含 `/svetlana/`、`/dance/knowledge/`、`/life/knowledge/` 等）在嵌入 YouTube 影片或原音播放器時，必須嚴格遵守以下「靜態封面圖＋點擊才載入（Lite Embed / Facade）」規範：

1. **禁止直接靜態放置 `<iframe src="https://www.youtube...">`**：
   - 即使加上 `loading="lazy"` 與 `youtube-nocookie.com`，若播放器位於頁面靠前位置，手機開啟網頁時仍會立即觸發下載數百 KB 至 1 MB 以上的 YouTube 播放器 JS 與追蹤請求。
   - 因此嚴禁在初始 HTML 中直接寫入 YouTube `<iframe>`。
2. **強制採用「靜態縮圖 + 播放按鈕」外觀（Facade Pattern）**：
   - 使用 `<div class="video-wrapper" data-yt-id="<VIDEO_ID>" [data-yt-query="..."] data-yt-title="...">` 包裹 `<button type="button" class="yt-lite-trigger" aria-label="播放影片：...">`。
   - 內含 `<img src="https://i.ytimg.com/vi/<VIDEO_ID>/hqdefault.jpg" alt="..." loading="lazy" decoding="async">` 與 `.yt-lite-play` 播放圖示（統一使用 `hqdefault.jpg` 確保所有影片皆有圖不致 404，並以 CSS `object-fit: cover` 裁切填滿 16:9 容器）。
3. **點擊後才動態載入 `<iframe>`**：
   - 頁尾引入共用輕量腳本 `dance/knowledge/yt-lite.js`（依相對路徑如 `yt-lite.js` 或 `../dance/knowledge/yt-lite.js`）。
   - 使用者實際點擊播放按鈕後，才動態建立 `<iframe src="https://www.youtube-nocookie.com/embed/<VIDEO_ID>?autoplay=1&...">`（保留 `list`、`start` 等原始參數），達成「初次載入零負擔、點一次即可直接播放」的體驗。
4. **純文字／按鈕超連結不受限**：
   - `<a href="https://www.youtube.com/...">` 不會觸發任何外部資源載入，可自由放置於頁首、頁尾或圖說中。







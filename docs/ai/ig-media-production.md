# IG 短影片與輪播圖卡製作規範 (IG Reel & Carousel Production)

> **適用情境**：當任務涉及產出 Instagram Reel 短影片（`.mp4`）、Salsa Cheat Codes 輪播圖卡（Carousel `01.png`~`08.png`）或 IG 貼文內文（`post-copy.md`）時，才需載入本規範。

---

## 1. IG Reel 短影片自動化產出規範

當使用者要求為文章（如 Svetlana Ray 系列或雙人舞知識文章）產出 **Instagram Reel 短影片（`.mp4`）** 時，所有 AI Agent 須依下列標準化流程執行：

1. **版面設計、破圈鉤子與安全邊界（1080 × 1920 直式圖卡）**：
   - 使用獨立 HTML/CSS 範本渲染為 **7 張左右**之高對比深色卡片（`1080x1920`，建議背景 `radial-gradient(circle at 80% 15%, #271515 0%, #09090b 45%, #09090b 100%)`，繁體中文黑體字型 `"PingFang TC", "Noto Sans TC", sans-serif`，重點金黃 `#fbbf24`、警示紅 `#ef4444`）。
   - **IG Reels 安全邊界（Safe Area）**：強制保留 `padding: 190px 150px 300px 88px;`，避開頂部狀態列、右側按讚/留言圖示欄與底部文案遮罩區。
   - **非粉絲破圈演算法規則（Non-Follower Reach Optimization）**：
     - **前 3 秒黃金 Hook（3-Second Hold Rate）**：首張卡片（0～3 秒）決定非粉絲是否停留的關鍵，在於第一人稱的「我」帶出的是**「可複製的實測解法」**還是**「個人狀態標籤」**。**嚴禁**將主詞鎖死在個人狀態的日記式自白（如「身為一個很沒有動力的人，pachinko 自己沒有做到的是……」並把乾貨壓成小字）；應直擊**通用舞者痛點＋可複製工具／實測解法**，搭配大字高對比主標，讓陌生舞者在 0.5 秒內看懂對自己的幫助。
     - **高完播率與無聲友善（Completion & Sound-Off Friendly）**：每張卡片停留約 `4.8s`～`6.0s`，單卡只講 1 個核心觀念，確保手機 3 秒內可讀完且靜音狀態下也能看懂；末張前可搭配精簡重點清單誘導重播或暫停閱讀。
     - **高權重互動誘因（Sends > Saves > Story Share 具體場景 CTA）**：
       - 演算法權重排序：**私訊轉發（Sends per reach）> 收藏（Saves）> 轉發限動**。
       - **嚴禁**無意義的生硬乞求（如「喜歡請按讚收藏分享」等 Engagement Bait）；必須給出「腦中立刻浮現某張臉」或「未來具體使用時機」的場景誘因。
       - 末張附上導流網址（如 `sunpochin.github.io/svetlana`）及原作者 `@svetlana_ray`。
2. **無頭瀏覽器截圖渲染（HTML → PNG）**：
   - 透過本機 Google Chrome Headless 將每張 HTML 圖卡輸出為 `1080x1920` PNG：
     ```bash
     "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
       --headless --disable-gpu --hide-scrollbars --window-size=1080,1920 \
       --screenshot=<out.png> "file://<slide.html>"
     ```
   - 產出後須抽樣檢視至少首張與多項目卡片 PNG，確認無文字溢位、裁切或重疊。
3. **無版權原生 Salsa 配樂合成（Python `wave`）**：
   - 使用 Python 標準函式庫（`math`、`struct`、`wave`）於 44.1 kHz 合成 **180 BPM** 原生 Salsa 節奏配樂（含 **2-3 Son Clave**、正拍 **Cowbell**、切分 **Tumbao Bass** 與 **Piano Montuno** 和弦行進 `Am → F → G → E7`），並加上首尾淡入淡出（約 `0.8s`）。
4. **FFmpeg 轉場與成片封裝（PNG + WAV → MP4）**：
   - 使用 `ffmpeg` 將各張 PNG 以 `fps=30,format=yuv420p` 與 `xfade=transition=fade:duration=0.4` 串接淡入淡出轉場，並混入合成音軌（`libx264`、`-preset medium`、`-crf 20`、`aac -b:a 192k`、`-shortest`、`-movflags +faststart`）。
5. **產物存放與驗證**：
   - 暫存 HTML/PNG/WAV 統一置於當前對話之 `scratch/` 目錄，最終 `.mp4` 輸出至 Artifact 目錄（如 `svetlana-cheat-code-<ep>-reel.mp4`），避免將大型二進位影片檔誤提交進 Git 倉庫。
   - 完成後須執行 `ffprobe` 驗證 `1080x1920` 解析度、`h264` + `aac` 編碼與實際總秒數，並於最終回報提供 `.mp4` 絕對路徑。

---

## 2. Salsa Cheat Codes IG Carousel 圖卡製作憲法

本節規範將 **Svetlana Ray 的《Salsa Cheat Codes》Podcast 繁中翻譯筆記**（作者：Pachinko / 孫柏青），轉化為適合發布在 Instagram 的 **4:5 輪播圖卡（Carousel, 1080x1350px）** 文案、貼文內文（Caption）與視覺生成指令。

1. **寫作人設與語氣規範 (Persona & Tone)**：
   - **創作者身分**：Pachinko（孫柏青），台北 Salsa / Zouk 社交舞者、現場播歌者與舞樂文化研究者（嚴格遵守謙遜憲法，不使用「DJ」稱謂）。
   - **語氣風格**：誠實、接地氣、帶點適度的自嘲與幽默感。不說教、不裝大師，以「同為舞者的學習筆記與自我剖析」出發。
   - **語言規範**：一律使用**台灣繁體中文**，保留關鍵 Salsa 與心理學英文專有名詞（如 `arm styling`、`ideomotor training`、`Clave`、`routine`）作為對照。
   - **正向友善原則（略過批判性文字，保護台灣舞圈同好）**：圖卡與貼文內容一律**略過批判性、貶抑或易令人對號入座的負面文字**（例如貼負面標籤、嘲諷特定教學風格或批評老師／同好），避免傷及台灣舞蹈圈的同好與前輩；聚焦於「正向實用的學習心法」與「對學習者有幫助的具體方法」。

2. **IG 輪播圖卡標準結構 (Carousel Structure — 固定 8 張架構與破圈規範)**：
   - **Card 1（封面鉤子 — 實測／乾貨主標＋人味副標，嚴禁個人狀態標籤式日記）**：
     - **推薦句型（二擇一）**：
       - **寫法 A（實測／整理者視角）**：「練舞常覺得沒動力？**我自己對照 Svetlana Ray 8 個動力心法後**，發現最容易漏掉這 2 塊：」／「聽完這集 Salsa Podcast，**我自己上課實測**最有感的 3 件事」
       - **寫法 B（乾貨放主標＋人味放副標）**：主標「**Svetlana Ray 給舞者的 8 個動力心法**」＋副標「**我自己對照完發現，有 2 塊完全沒做到👇**」
     - **嚴禁寫法**：把主詞鎖死在個人狀態標籤且把乾貨壓在底部小字。
     - 底部標註：`雙人舞學習筆記 💃｜Salsa Cheat Codes EP[X]` 與 `原著 Svetlana Ray ｜ 翻譯 Pachinko (孫柏青) · 1 / 8 →`。
   - **Card 2（主題引言）**：點出本集標題、副標題，並用 2~3 句話揭示舞者常見的心理卡關與大腦隱形壓力，承接 Card 1 痛點吸引繼續滑動。
   - **Card 3 ~ Card 7（核心心法拆解 + 個人誠實筆記）**：依序整理本集的核心觀念（每張 1~2 個重點，字數精簡）；在 pachinko 自己「沒做到」或「最有感」的那幾張卡片底部，加上 `⚠️ pachinko 誠實筆記：` 區塊。
   - **Card 8（總結與高權重互動 CTA）**：
     - 提煉本集心理學終極提醒。
     - **強制包含「場景化高權重 CTA」（嚴禁生硬互動誘餌）**：
       - **珍藏誘因**：「下次去舞會或上課前拿出來翻一下，先按珍藏存起來 📌」
       - **私訊分享誘因**：「傳給那個上課常大腦打結、或是最近練舞卡關的舞伴 💌」
       - **轉發限動誘因（選用）**：「如果你也遇過這種舞池瞬間，轉限動看看身邊多少舞友中槍」
       - **低門檻留言提問**：例如「這幾個秘訣中，你做到了幾個？哪一個對你來說最難？」
     - 頁尾固定附上導流與致謝：`回覆 dance 我就把全文傳給你，省下你到我 IG Bio 找的時間 📩`、`原音 Podcast：@svetlana_ray ｜ 翻譯筆記：Pachinko (孫柏青)`。

3. **視覺設計規範 (Visual & Image Generation Rules)**：
   - **尺寸比例（硬性規定）**：**一律強制使用 `4:5` 直式滿版（`1080 x 1350 px`）**，**嚴禁使用 `1:1` 正方形**。
   - **首圖對比與配色系統**：首圖須具備高視覺對比與抓眼力（優先採用深色夜店／舞池高對比背景搭配亮色標題）；內頁可使用暖米白底色（`#F7F3EE`）搭配陶土橘（`#D96B43`）、深炭黑（`#23272A`）與暖沙金點綴。
   - **排版原則**：資訊層級分明、留白充足、每張卡片右上或頂部標示頁碼進度（如 `3 / 8 →`）。
   - **每頁原著致敬（Svetlana 標註）**：若版面空間允許，每張圖卡（Card 1～Card 8）的頁尾或頂部皆應加上原著標註（如 `原著 Svetlana Ray (@svetlana_ray)`），以表達對原作者的尊重。

4. **IG 貼文內文規範 (Caption Rules)**：
   每次產出圖卡文案時，需同步附上一份可直接複製的 IG 貼文內文：
   - **Threads 同步字數上限（硬性規定 ≤ 450 字元）**：Instagram 內文上限為 2,200 字元，但 **Threads 單篇上限為 500 字元**（含換行、標點與 Emoji）。為避免 IG 同步發布到 Threads 時被截斷或需手動刪字，**IG 貼文內文總字數必須精簡控制在 450 字元以內**（保留約 50 字元給 Emoji UTF-16 編碼緩衝）。
   - **開頭第一句（痛點＋價值破題）**：延續 Card 1 的通用舞者痛點或具體收穫破題，讓非粉絲在「展開全文」前就被吸引。
   - **中段共鳴（誠實自嘲＋核心心法）**：此處再融入 pachinko 自己沒做到的項目與真實反思，接著條列本集最實用的 3~4 個心法。
   - **結尾高權重 CTA、關鍵字私訊導流與觀察期**：
     - 明確放入**珍藏**與**傳給舞伴**的行動呼籲，並提出具體問題引導留言。
     - **精簡高權重 CTA 標準範本（Threads 同步省字版）**：為了同時滿足高觸及互動與 Threads 500 字元上限，結尾 CTA 建議採用「單行合併＋極簡 Bio 備援」格式，例如：
       ```text
       📌 報課前先珍藏 💌 傳給卡關的雙人舞伴
       👇 你是「模仿型」還是「邏輯拆解型」？

       回覆 dance 我就把全文傳給你，省下你到我 IG Bio 找的時間 📩（也可直接點主頁 Bio 連結）
       ```
     - **關鍵字私訊導流 CTA（Comment-to-DM，選用）**：
       - **選用原則與 Bio 備援**：可視需求於內文結尾（Hashtags 之前）加上低門檻關鍵字領取連結話術，並務必附上個人檔案 Bio 連結作為備援（避免留言者關閉陌生訊息請求或未追蹤而無法收到私訊），例如：「**留言回覆 `dance` 我就把全文連結傳給你，省下你點我 IG bio 的時間 📩（若未開放陌生訊息或沒收到私訊，也可直接點我個人檔案 Bio 連結閱讀）**」（目的：1. 單字關鍵字降低留言與領取門檻；2. 減少 IG 內文網址不可點擊、須跳出至 Bio 找連結的流失摩擦，方便讀者取得文章連結；不宣稱私訊互動可提升演算法觸及）。
       - **置頂留言備援**：若搭配自動私訊，建議發布貼文後於留言區置頂一則提醒：「📌 小提醒：有追蹤才能直接收到私訊通知喔！沒追蹤的話記得去『陌生訊息』夾收信，或直接點主頁 Bio 連結 💌」。
       - **自動化 Bot 設定防踩坑（LinkDM / ManyChat）**：① 關鍵字須設為指定領取詞（如 `全文`、`筆記`、`+1`、`dance`）並勾選 `Exclude @Mentions`，**嚴禁設為 `Any word`** 以免誤觸純稱讚或標記朋友的路人；② 每篇貼文須於 `Posts & Reels` 獨立綁定對應網址並確認為 `Active` 且已按 `Save Changes`，**嚴禁勾選 `Apply Next Post to all future posts`** 導致不同集數錯亂；③ 私訊按鈕文字須明確（如 `點我看完整筆記 📖`），嚴禁保留預設 `Shop Now` 或測試字樣。人工私訊時亦須微調問候語，避免短時間內大量複製貼上相同文字被系統誤判為垃圾訊息。
     - 固定標註 `@svetlana_ray` 與 `sunpochin.github.io/svetlana` 雙人舞專區導流提示，並於所有 Svetlana 相關文章與貼文內文最後固定附上 `https://taplink.cc/svetlanaray`（同時仍須確保 IG/Threads 內文總字數 ≤ 450 字元）。
     - **Hashtag 省略與內文 SEO 原則（2025–2026 IG 官方實況）**：依據 Instagram 負責人 Adam Mosseri 公開說明與平台改版（已移除「追蹤特定 Hashtag」功能並對單篇貼文設定最多 5 個 Hashtag 上限），**Hashtag 已不再提升貼文觸及率**；IG 搜尋與推薦改以「**貼文內文與圖卡文字的自然語言關鍵字（SEO）**」以及「**私訊轉發率（Sends per Reach）> 收藏率（Saves）> 停留時間**」為核心。因此 **一律省略文末冗長 Hashtag 牆（預設 0 個）**，改將關鍵字（如 `Salsa`、`雙人舞`、`台北`、`Svetlana Ray`）自然融入內文即可。
     - 發布後須觀察 **24～48 小時**（因 IG 輪播具長尾推播效應，隔日仍可能觸發第 2 張圖再推薦），再評估是否調整後續題材。

5. **Agent 執行工作流 (Workflow)**：
   1. 當使用者貼上新的 Podcast 翻譯稿時，**先主動詢問或確認**：「這一集裡面，有沒有哪 1~2 點是 pachinko 自己覺得最難做到、或最有共鳴的？」（若使用者已直接指定，則直接進入下一步）。
   2. 產出 **Card 1 ~ Card 8 完整結構化文字稿**。
   3. 產出對應的 **IG 貼文內文（Caption）**。
   4. 若使用者下達「做圖卡」指令，依據第 3 點視覺規範逐張生成高解析度圖卡。

6. **產物歸檔與跨裝置同步規範 (Artifact & Git Sync)**：
   - **實體存檔與 IG 內文紀錄**：生成圖卡或產出 IG 貼文內文後，必須將圖片依序儲存於 `svetlana/images/epXX/` 資料夾（命名格式：`01.png` 至 `08.png`），並於同目錄存檔 `post-copy.md`（完整保存 Card 1～Card 8 文字稿、**定稿版 IG 貼文內文 Caption** 與置頂留言備援），隨定稿一併 commit 留存 Git 紀錄。
   - **草稿先審後送（Draft-First Approval — `svetlana` 專區適用）**：針對 `svetlana` 相關之 IG 圖卡與貼文產出，**必須先在對話中讓使用者看過文字草稿並預覽圖卡確認**，待使用者明確同意定稿後，才執行 `svetlana/images/epXX/` 存檔、`git commit`、`push` 與 `gh pr create`；嚴禁未經草稿確認即每次微調就自動 commit、push 與開立 PR。
   - **定稿推送與 PR**：使用者確認定稿且 8 張圖卡與 `post-copy.md` 皆已寫入本地磁碟後，依 `AGENTS.md` Worktree 隔離工作流建立獨立分支、執行 `git commit -m "docs(epXX): add IG carousel cards and copy"`、推送至遠端並以 `gh pr create` 開立 PR（嚴禁直接推送至 `main`）。
   - **完成回報**：PR 建立或合併完成後，在對話中提供該集數 `svetlana/images/epXX/` 資料夾的 GitHub 網頁直達連結，方便使用者直接於手機端下載。
   - **對話即時預覽（Inline Image Preview）**：生成圖卡後，除了存檔至 `svetlana/images/epXX/` 並推送 PR 外，必須將 `01.png` 至 `08.png` 複製一份至當前對話之 Artifact 目錄（如 `<ArtifactDir>/epXX/`），並於最終回覆中使用 Markdown 圖片語法（`![Card 01](/abs/path/to/01.png)` 或 `carousel`）直接內嵌呈現，讓使用者在對話視窗即可立即預覽所有圖卡，無須另開網頁或資料夾。

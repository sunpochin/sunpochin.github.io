# Google Search Console、Bing Webmaster Tools 與 IndexNow 5 分鐘驗證清單

本清單供站長在 **Phase 1 PR 合併上線後**，於 5 分鐘內完成 Google 與 Bing（含 ChatGPT Search 底層索引）的提交與端對端驗證。

---

## 一、上線後 1 分鐘基礎檢查（確認檔案已部署生效）

PR 合併至 `main` 且 GitHub Pages 部署完成後（約 1–2 分鐘），可直接點擊或用 `curl` 確認以下 URL 皆回傳 HTTP 200：

- [ ] `https://sunpochin.github.io/robots.txt`（最末行應指向 `https://sunpochin.github.io/sitemap_index.xml`）
- [ ] `https://sunpochin.github.io/sitemap_index.xml`（應列出 `sitemap-main.xml` 與 `sitemap-flamenco.xml`）
- [ ] `https://sunpochin.github.io/sitemap-flamenco.xml`（應包含 618 筆 URL：首頁、`/archive/` 與 616 篇文章）
- [ ] `https://sunpochin.github.io/flamenco/archive/`（純靜態 616 篇目錄頁）
- [ ] `https://sunpochin.github.io/fd997637de0948b188f55f93c2aa50f6.txt`（IndexNow 網域所有權驗證檔，內容應僅有一行 `fd997637de0948b188f55f93c2aa50f6`）

快速終端機一鍵驗證指令：

```bash
for u in \
  "https://sunpochin.github.io/robots.txt" \
  "https://sunpochin.github.io/sitemap_index.xml" \
  "https://sunpochin.github.io/sitemap-flamenco.xml" \
  "https://sunpochin.github.io/flamenco/archive/" \
  "https://sunpochin.github.io/fd997637de0948b188f55f93c2aa50f6.txt"; do
  printf "%s -> HTTP %s\n" "$u" "$(curl -s -o /dev/null -w '%{http_code}' "$u")"
done
```

---

## 二、Google Search Console（GSC）提交清單（約 2 分鐘）

前往 [Google Search Console](https://search.google.com/search-console)：

1. [ ] 選擇資源 **`https://sunpochin.github.io/`**（若尚未驗證，使用「HTML 檔案」或「HTML 標記」完成驗證）。
2. [ ] 點擊左側 **「Sitemap」**：
   - 在「新增新的 Sitemap」填入 **`sitemap_index.xml`** 並點擊 **「提交」**。
   - 重新整理後展開 `sitemap_index.xml`，確認同時抓到：
     - `sitemap-main.xml`（主站 ~93 頁）
     - `sitemap-flamenco.xml`（Flamenco 典藏 618 頁）
   - 若原本已提交過舊的 `sitemap.xml`，由於本站已將 `sitemap.xml` 轉為向下相容之 `<sitemapindex>`，不會產生錯誤；確認 `sitemap_index.xml` 狀態為「成功」後，可選擇移除重複的舊 `sitemap.xml` 項目保持報表整潔。
3. [ ] 使用頂部 **「網址審查（URL Inspection）」** 手動請求優先建立索引：
   - `https://sunpochin.github.io/flamenco/` → 點擊 **「要求建立索引」**
   - `https://sunpochin.github.io/flamenco/archive/` → 點擊 **「要求建立索引」**
   - `https://sunpochin.github.io/work/` → 點擊 **「要求建立索引」**
4. [ ] （選用）若同時擁有舊站 `https://flamenco-pachinko.blogspot.com/` 的 GSC 權限，可在貼上 [`docs/blogger-migration-guide.md`](blogger-migration-guide.md) 腳本後，每 2 週觀察「網頁 → 網頁未編入索引 → 含有正確標準標記的替代網頁」數字上升，代表 Google 已順利將舊站權重移轉至新站。

---

## 三、Bing Webmaster Tools 提交清單（約 1 分鐘 — 影響 ChatGPT Search）

> **為何必做 Bing Webmaster Tools**：OpenAI 的 ChatGPT Search 與 Microsoft Copilot 高度依賴 Bing 網頁索引，提交 `sitemap_index.xml` 並啟用 IndexNow 是加速 AI 搜尋引用的最快路徑。

前往 [Bing Webmaster Tools](https://www.bing.com/webmasters)：

1. [ ] 登入後選擇 **「從 Google Search Console 匯入（Import from GSC）」**（10 秒免重新驗證網域！）。
2. [ ] 選擇左側 **「Sitemaps」** → 點擊 **「Submit sitemap」** → 輸入：
   `https://sunpochin.github.io/sitemap_index.xml`
3. [ ] 確認右側 **「IndexNow」** 分頁已能看到網域紀錄（在下一步觸發推播後約數分鐘內會顯示已收到的 URL 紀錄）。

---

## 四、測試 GitHub Actions IndexNow 自動推播（約 1 分鐘）

1. [ ] 前往 GitHub Repo → **Actions** → 左側選擇 **「IndexNow Auto-Notify」**。
2. [ ] 點擊右上角 **「Run workflow」**：
   - `urls` 保留預設值 **`core`**（推播全站 12 個核心入口頁，含 `/flamenco/` 與 `/flamenco/archive/`）。
   - `dry_run` 維持 **`false`** → 點擊 **「Run workflow」**。
3. [ ] 點開執行記錄，確認步驟 `Notify IndexNow (Bing / Yandex / Seznam)` 輸出：
   `✅ IndexNow 推播成功（HTTP 200）` 或 `HTTP 202`。
4. [ ] 之後每次推送 `.html` 更新至 `main` 分支時，GitHub Actions 會自動偵測變更的公開 HTML 頁面並推播至 IndexNow，無需任何手動操作。

---

## 五、Schema.org Personal Entity Graph 驗收（選用）

- [ ] 使用 [Schema Markup Validator](https://validator.schema.org/) 或 [Google Rich Results Test](https://search.google.com/test/rich-results) 貼上以下網址抽測：
  - `https://sunpochin.github.io/`（確認完整 `Person` `@id: https://sunpochin.github.io/#person`、`sameAs`、`knowsAbout`）
  - `https://sunpochin.github.io/flamenco/archive/`（確認 `CollectionPage` + `BreadcrumbList`）
  - 任一篇 `/flamenco/posts/*.html` 與 `/dance/blog/lyrics/pa-que-venga-el-ire.html`（確認無 Rich Results 錯誤）

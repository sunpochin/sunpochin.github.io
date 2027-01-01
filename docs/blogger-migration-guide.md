# Blogger 舊站搬遷橋接貼上指南（30 秒一次性設定）

> **適用舊站**：`https://flamenco-pachinko.blogspot.com/`（2005–2024，共 616 篇文章）  
> **目標新站**：`https://sunpochin.github.io/flamenco/`  
> **自動維護來源**：[`flamenco/blogger-bridge.js`](../flamenco/blogger-bridge.js) 與 [`flamenco/blogger-map.json`](../flamenco/blogger-map.json)（皆由 `scripts/build-flamenco.py` 自動生成）

---

## 為何只要貼一行外部腳本？

Google Blogger API v3 不支援直接以程式改寫主題 XML。只需在 Blogger 主題 `<head>` 一次性貼入單行外部腳本，之後全部 616 篇的網址對照表、`<link rel="canonical">` 權重移轉訊號、頂部搬家導流橫幅與未來的自動跳轉開關，**100% 都由本 GitHub repo 自動維護**，再也不必重複登入 Blogger 後台修改模板。

---

## 30 秒一次性安裝步驟

1. 登入 [Blogger 後台](https://www.blogger.com/)，確認左上角選中 **`flamenco-pachinko`** 部落格。
2. 點選左側選單 **「主題」（Theme）**。
3. 點擊橘色「自訂」按鈕右側的下拉箭頭 **`▾`** → 選擇 **「編輯 HTML」（Edit HTML）**。
4. 在程式碼編輯區按 `Cmd + F`（Windows 為 `Ctrl + F`）搜尋 `</head>`。
5. 在 `</head>` **正上方** 貼上以下單行程式碼：

```html
<script src="https://sunpochin.github.io/flamenco/blogger-bridge.js" defer></script>
```

6. 點擊右上角 **磁碟片圖示（儲存）** 即完成！

---

## 安裝後驗證方式（1 分鐘確認）

1. 開啟任一篇舊文章，例如：
   `https://flamenco-pachinko.blogspot.com/2024/06/las-migas-baila-mi-morena-lyrics.html`
2. **視覺確認**：頁面最上方應出現深紅色「✨ 本文章已完整搬遷典藏至 sunpochin.github.io/flamenco/…」橫幅，點擊 **「立即前往 →」** 會精準導向對應的新站靜態文章頁。
3. **Canonical 訊號確認**：按 `F12` 開啟瀏覽器 DevTools Console，貼上執行：
   ```js
   document.querySelector('link[rel="canonical"]')?.href
   ```
   應回傳對應的 `https://sunpochin.github.io/flamenco/posts/<slug>.html`（舊站首頁則回傳 `https://sunpochin.github.io/flamenco/`）。
4. **行動版與找不到路徑測試**：
   - 在舊文章網址後加上 `?m=1`（Blogger 手機版參數），仍應精準對應同一篇新站文章。
   - 造訪舊標籤頁（如 `/search/label/flamenco`），應安全 fallback 導向 `https://sunpochin.github.io/flamenco/` 且無任何 Console 報錯。

---

## 未來如何開啟「自動跳轉（Auto-Redirect）」

目前預設模式為 **「溫和搬家橫幅 + Canonical 移轉（不強制跳轉）」**，方便你在 Google Search Console 觀察索引穩定度。待 1–3 個月新站收錄穩定後，若想將舊站訪客直接 100% 自動轉址至新站，有兩種開關方式（任選其一）：

1. **免進 Blogger 後台（推薦）**：於本 repo 修改 `scripts/build-flamenco.py` 中的 `AUTO_REDIRECT` 預設值為 `true`，重新執行 `python3 scripts/build-flamenco.py` 並部署上線即可。
2. **於 Blogger `<script>` 標籤開啟**：改為
   ```html
   <script src="https://sunpochin.github.io/flamenco/blogger-bridge.js" data-auto-redirect="true" defer></script>
   ```
3. **站長除錯豁免參數**：即使開啟自動跳轉，只要在任何舊站網址加上 `?noredirect=1` 即可強制停留在舊站檢查畫面。

---

## 進階選項：若未來想升級「純靜態 XML Canonical」（不依賴 JS）

雖然 Googlebot 的 Web Rendering Service (WRS) 會執行 JavaScript 並讀取動態更新的 `<link rel="canonical">`，但若未來希望連**完全不執行 JS 的爬蟲**也能在舊站原始 HTML 第一時間讀到新站網址，可依下列架構升級：

1. **於本 repo 建立舊路徑靜態跳轉頁（Static Stub）**：
   - 利用 `flamenco/blogger-map.json` 在新站生成對應路徑（例如 `/2015/10/old-slug.html`），頁內放 `<meta http-equiv="refresh" content="0;url=/flamenco/posts/<slug>.html">` 與 `<link rel="canonical" href="https://sunpochin.github.io/flamenco/posts/<slug>.html">`。
2. **於 Blogger 主題 XML `<head>` 加上靜態替換規則**：
   - 先移除（或註解）Blogger 預設 `<b:include data='blog' name='all-head-content'/>` 產出的舊 canonical，或於其下方改寫為條件式輸出：
     ```xml
     <b:if cond='data:view.isHomepage'>
       <link rel='canonical' href='https://sunpochin.github.io/flamenco/'/>
     <b:elseif cond='data:view.isSingleItem'/>
       <link rel='canonical' expr:href='"https://sunpochin.github.io" + data:view.url.path'/>
     </b:if>
     ```
   - 如此一來，即使爬蟲不跑 JS，也能從舊站 HTML 靜態讀到新站對應路徑，再由新站靜態 stub 導向最終 `/flamenco/posts/<slug>.html`。

> **建議策略**：先以目前的單行 `blogger-bridge.js` 零風險上線並觀察 Google Search Console 1–2 個月；若確認舊站長尾頁面的 Canonical 轉移速度已達預期，則無須承擔在根目錄新增 616 份年份目錄 stub 的維護複雜度。

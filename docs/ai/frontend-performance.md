# 前端效能與輕量嵌入規範 (Frontend & Performance Rules)

> **適用情境**：當任務涉及網頁 HTML/CSS/JS 開發、YouTube 影片嵌入、或靜態資源調整時，才需載入本規範。

---

## 1. Lite YouTube Embed Constitution (輕量 YouTube 靜態封面圖嵌入規範)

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

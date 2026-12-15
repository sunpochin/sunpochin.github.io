/**
 * 輕量 YouTube 靜態封面圖點擊載入器（Lite YouTube Embed）
 *
 * 為什麼這樣做：
 * 直接在 HTML 放置 <iframe src="youtube-nocookie.com/..."> 會讓手機瀏覽器在初次開啟網頁時
 * 即使未點擊播放也提前下載數百 KB 至 1 MB 以上的播放器 JS 與追蹤請求。
 * 改採 Facade 模式後，初始只顯示靜態縮圖與播放按鈕，直到使用者點擊才動態建立 iframe 並加上 autoplay=1。
 */
(function () {
  document.addEventListener("click", function (event) {
    const trigger = event.target.closest(".yt-lite-trigger");
    if (!trigger) return;

    const wrapper = trigger.closest(".video-wrapper[data-yt-id]");
    if (!wrapper) return;

    const ytId = wrapper.dataset.ytId;
    if (!ytId) return;

    // 保留原始查詢參數（如播放清單 list=... 或起始秒數 start=...），並強制加入 autoplay=1 讓使用者點一次即可播放
    const extraQuery = wrapper.dataset.ytQuery ? "&" + wrapper.dataset.ytQuery : "";
    const iframe = document.createElement("iframe");
    iframe.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(ytId) + "?autoplay=1" + extraQuery;
    iframe.title = wrapper.dataset.ytTitle || "YouTube 影片播放器";
    iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    iframe.allowFullscreen = true;

    wrapper.replaceChildren(iframe);
  });
})();

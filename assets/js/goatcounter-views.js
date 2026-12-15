/**
 * 從 GoatCounter 公開 JSON 端點讀取單篇文章的不重複訪客數（count_unique）。
 * 為何獨立抽出此腳本：避免在十餘篇靜態文章中重複複製 fetch 邏輯，並集中處理
 * 403（後台尚未開啟公開計數）、404（尚無瀏覽紀錄）或廣告阻擋器攔截時的靜默降級。
 */
(function () {
  function loadGoatCounterUniqueViews() {
    var container = document.getElementById('goatcounter_container_page_uv');
    var valueEl = document.getElementById('goatcounter_value_page_uv');
    if (!container || !valueEl) return;

    // 本機 file:// 開啟時 pathname 不對應線上路徑，跳過請求避免無意義錯誤
    if (window.location.protocol === 'file:') return;

    var site = container.getAttribute('data-goatcounter-site') || 'pachinko';
    var path = window.location.pathname || '/';
    var endpoint = 'https://' + site + '.goatcounter.com/counter/' + encodeURIComponent(path) + '.json';

    fetch(endpoint)
      .then(function (res) {
        if (!res.ok) return null;
        return res.json();
      })
      .then(function (data) {
        if (!data) return;
        // 優先顯示去重複的 count_unique；若端點僅回傳 count 則作為備援
        var uniqueCount = data.count_unique !== undefined ? data.count_unique : data.count;
        if (uniqueCount === undefined || uniqueCount === null || uniqueCount === '') return;

        valueEl.textContent = uniqueCount;
        // 清空 inline display: none，恢復 CSS 類別原本的 inline-flex 對齊
        container.style.display = '';
      })
      .catch(function () {
        // 遭瀏覽器隱私擴充功能攔截或網路異常時維持隱藏，確保版面完整
      });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', loadGoatCounterUniqueViews);
  } else {
    loadGoatCounterUniqueViews();
  }
})();

/*
 * flamenco/blogger-bridge.js — 舊 Blogger (flamenco-pachinko.blogspot.com) 搬遷橋接腳本
 * 由 scripts/build-flamenco.py 自動產出，共對應 616 篇文章。
 *
 * 為何採用外部腳本而非直接寫死 616 條規則進 Blogger XML：
 * 1. Google Blogger API v3 不支援直接改寫主題 XML，只需在 Blogger 主題 </head> 前一次性貼上
 *    <script src="https://sunpochin.github.io/flamenco/blogger-bridge.js" defer></script>，日後所有對照表、
 *    Canonical 訊號、橫幅文案與自動跳轉開關皆可 100% 由本 GitHub repo 維護。
 * 2. 腳本載入即刻非同步讀取 CORS 友善的 blogger-map.json，優先更新 <link rel="canonical">
 *    讓 Googlebot 辨識文章主頁已搬遷，再於頁面頂部顯示搬遷導流橫幅。
 */
(function () {
  "use strict";

  var NEW_BASE = "https://sunpochin.github.io/flamenco/";
  var MAP_URL = "https://sunpochin.github.io/flamenco/blogger-map.json";
  var POST_COUNT = 616;

  // 未來若欲啟用自動跳轉，將預設值改為 true，或於 Blogger <script> 加上 data-auto-redirect="true"
  // 網址帶上 ?noredirect=1 可強制停留在舊站方便站長驗證
  var scriptEl = document.currentScript;
  var AUTO_REDIRECT =
    Boolean(scriptEl && scriptEl.getAttribute("data-auto-redirect") === "true") || false;

  function hasNoRedirectParam() {
    try {
      return new URLSearchParams(window.location.search).get("noredirect") === "1";
    } catch (_err) {
      return false;
    }
  }

  function isHomepagePath(pathname) {
    return !pathname || pathname === "/" || pathname === "/index.html";
  }

  function lookupTargetUrl(map, pathname) {
    if (!map || typeof map !== "object") return NEW_BASE;
    if (map[pathname]) return map[pathname];

    // 容錯處理：去除尾端斜線或處理百分比編碼路徑
    var trimmed = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
    if (map[trimmed]) return map[trimmed];

    try {
      var decoded = decodeURIComponent(trimmed);
      if (map[decoded]) return map[decoded];
    } catch (_err) {
      // 忽略非法 URI 編碼，安全退回典藏首頁
    }
    return NEW_BASE;
  }

  function setCanonical(targetUrl) {
    try {
      var head = document.head || document.getElementsByTagName("head")[0];
      if (!head) return;

      // Blogger 預設主題可能已內建 <link rel="canonical">；覆寫第一筆並移除多餘重複標籤，避免訊號衝突
      var existing = head.querySelectorAll('link[rel="canonical"]');
      if (existing.length > 0) {
        existing[0].setAttribute("href", targetUrl);
        for (var i = 1; i < existing.length; i++) {
          existing[i].parentNode && existing[i].parentNode.removeChild(existing[i]);
        }
      } else {
        var link = document.createElement("link");
        link.setAttribute("rel", "canonical");
        link.setAttribute("href", targetUrl);
        head.appendChild(link);
      }
    } catch (_err) {
      // 安全降級，不拋出未捕捉例外影響舊站頁面渲染
    }
  }

  function injectBanner(targetUrl, isMatchedPost) {
    if (document.getElementById("spc-blogger-bridge-banner")) return;

    var mount = function () {
      if (!document.body || document.getElementById("spc-blogger-bridge-banner")) return;

      // 注入獨立前綴樣式，避免被舊 Blogger 主題 CSS 覆蓋導致按鈕或字色難以閱讀
      if (!document.getElementById("spc-blogger-bridge-style")) {
        var style = document.createElement("style");
        style.id = "spc-blogger-bridge-style";
        style.textContent =
          "#spc-blogger-bridge-banner{position:sticky;top:0;z-index:2147483000;background:linear-gradient(90deg,#7f1d1d,#b91c1c);color:#fff;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans TC',sans-serif;font-size:14px;line-height:1.5;box-shadow:0 2px 10px rgba(0,0,0,.18);padding:10px 14px;}" +
          "#spc-blogger-bridge-banner .spc-bb-inner{max-width:980px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;}" +
          "#spc-blogger-bridge-banner .spc-bb-text{margin:0;color:#fff;flex:1 1 280px;}" +
          "#spc-blogger-bridge-banner .spc-bb-actions{display:inline-flex;align-items:center;gap:8px;flex-shrink:0;}" +
          "#spc-blogger-bridge-banner .spc-bb-btn{display:inline-block;background:#fff;color:#991b1b !important;text-decoration:none !important;font-weight:700;padding:6px 14px;border-radius:999px;font-size:13px;white-space:nowrap;transition:opacity .15s ease;}" +
          "#spc-blogger-bridge-banner .spc-bb-btn:hover{opacity:.9;}" +
          "#spc-blogger-bridge-banner .spc-bb-close{background:transparent;border:1px solid rgba(255,255,255,.45);color:#fff;border-radius:999px;width:28px;height:28px;line-height:24px;text-align:center;cursor:pointer;font-size:16px;padding:0;}";
        (document.head || document.documentElement).appendChild(style);
      }

      var banner = document.createElement("aside");
      banner.id = "spc-blogger-bridge-banner";
      banner.setAttribute("role", "region");
      banner.setAttribute("aria-label", "網站搬遷通知");

      var inner = document.createElement("div");
      inner.className = "spc-bb-inner";

      var text = document.createElement("p");
      text.className = "spc-bb-text";
      text.textContent = isMatchedPost
        ? "✨ 本文章已完整搬遷典藏至 sunpochin.github.io/flamenco/，提供全文搜尋與曲式分類"
        : "✨ 本部落格已完整搬遷典藏至 sunpochin.github.io/flamenco/（共 " +
          POST_COUNT +
          " 篇），提供全文搜尋與曲式分類";

      var actions = document.createElement("div");
      actions.className = "spc-bb-actions";

      var cta = document.createElement("a");
      cta.className = "spc-bb-btn";
      cta.href = targetUrl;
      cta.textContent = "立即前往 →";
      cta.setAttribute("rel", "noopener");

      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "spc-bb-close";
      closeBtn.setAttribute("aria-label", "關閉搬遷通知");
      closeBtn.textContent = "×";
      closeBtn.addEventListener("click", function () {
        if (banner.parentNode) banner.parentNode.removeChild(banner);
      });

      actions.appendChild(cta);
      actions.appendChild(closeBtn);
      inner.appendChild(text);
      inner.appendChild(actions);
      banner.appendChild(inner);

      document.body.insertBefore(banner, document.body.firstChild);
    };

    if (document.body) {
      mount();
    } else {
      document.addEventListener("DOMContentLoaded", mount, { once: true });
    }
  }

  function applyMigration(targetUrl, isMatchedPost) {
    setCanonical(targetUrl);
    if (AUTO_REDIRECT && !hasNoRedirectParam()) {
      window.location.replace(targetUrl);
      return;
    }
    injectBanner(targetUrl, isMatchedPost);
  }

  function init() {
    var pathname = window.location.pathname || "/";
    if (isHomepagePath(pathname)) {
      applyMigration(NEW_BASE, false);
      return;
    }

    if (typeof window.fetch !== "function") {
      applyMigration(NEW_BASE, false);
      return;
    }

    window
      .fetch(MAP_URL, { mode: "cors", credentials: "omit" })
      .then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then(function (map) {
        var targetUrl = lookupTargetUrl(map, pathname);
        var isMatchedPost = targetUrl !== NEW_BASE;
        applyMigration(targetUrl, isMatchedPost);
      })
      .catch(function () {
        // 網路異常或跨域受阻時安全退回新站總覽頁，絕不影響舊頁正常閱讀
        applyMigration(NEW_BASE, false);
      });
  }

  init();
})();

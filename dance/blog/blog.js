/**
 * 雙人舞部落格總覽頁前端互動腳本（分類篩選、子系列篩選、全文檢索＋無重音比對、排序與 URL 同步）
 *
 * 為什麼這樣做：
 * 1. 60 篇文章卡片皆靜態預渲染在 index.html，兼顧 SEO 與零 JS 可讀性。
 * 2. 全文正文合計約 900 KB，若直接塞入 index.html 會拖慢首屏；改由 search-index.json 在使用者聚焦或輸入
 *    搜尋框時才懶載入（lazy-load），並在記憶體快取。
 * 3. 拉丁舞曲含大量西文／葡文重音字（如 Ayé、Babalú、Plástico、Rubén、Niña），統一透過 NFD 去除重音符號比對，
 *    讓使用者輸入「Ayé」或「Aye」都能準確命中歌詞與內文，同時顯示命中段落高亮預覽。
 */
(function () {
  const listEl = document.getElementById("blog-list");
  if (!listEl) return;

  const cards = Array.from(listEl.querySelectorAll(".blog-card"));
  const groupBtns = Array.from(document.querySelectorAll(".blog-pill[data-group]"));
  const seriesRow = document.getElementById("blog-series-row");
  const seriesBtns = Array.from(document.querySelectorAll(".blog-sub-pill[data-series]"));
  const searchInput = document.getElementById("blog-search-input");
  const clearBtn = document.getElementById("blog-search-clear");
  const sortSelect = document.getElementById("blog-sort-select");
  const statusEl = document.getElementById("blog-result-status");
  const emptyEl = document.getElementById("blog-empty-state");
  const resetBtn = document.getElementById("blog-reset-btn");

  const VALID_GROUPS = new Set(["all", "lyrics", "podcast", "new-releases"]);
  const SERIES_TO_GROUP = {
    "salsa-lyrics": "lyrics",
    "zouk-lyrics": "lyrics",
    "behind-the-shine": "podcast",
    "podcast-translations": "podcast",
    "zouknerds": "podcast",
    "salsa-language": "podcast",
  };

  function normalizeText(str) {
    return (str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  // 預先正規化卡片中繼資料（標題、摘要、標籤），確保還沒載完全文索引前即可即時比對重音字
  const cardMeta = new Map();
  cards.forEach((card) => {
    cardMeta.set(card, {
      postId: card.dataset.postId || "",
      normMeta: normalizeText(card.dataset.search || ""),
      matchEl: card.querySelector(".blog-card-match"),
    });
  });

  // 全文索引懶載入狀態：postId -> { raw: string, norm: string }
  let fullTextIndex = null;
  let fullTextLoading = false;

  function ensureFullTextIndex() {
    if (fullTextIndex || fullTextLoading) return;
    fullTextLoading = true;
    fetch("./search-index.json")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data) return;
        const map = new Map();
        Object.keys(data).forEach((postId) => {
          const raw = data[postId] || "";
          map.set(postId, { raw, norm: normalizeText(raw) });
        });
        fullTextIndex = map;
        // 若使用者在載入期間已輸入關鍵字，索引就緒後立刻重算結果
        if (searchQuery) applyFilters();
      })
      .catch(() => {
        // 離線或讀取失敗時靜默降級回標題／摘要比對，不中斷介面操作
      })
      .finally(() => {
        fullTextLoading = false;
      });
  }

  /**
   * 在保留重音字的原文中，以去除重音後的位置精準反查對應區間並安全建立 <mark> 高亮片段。
   */
  function renderMatchSnippet(matchEl, rawText, normToken) {
    if (!matchEl) return;
    if (!rawText || !normToken) {
      matchEl.hidden = true;
      matchEl.textContent = "";
      return;
    }

    // 逐字建立「正規化字元 -> 原文索引」對應表，只對命中的少數卡片執行以維持流暢度
    const normChars = [];
    const origIdx = [];
    for (let i = 0; i < rawText.length; i += 1) {
      const piece = rawText[i]
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase();
      for (let j = 0; j < piece.length; j += 1) {
        normChars.push(piece[j]);
        origIdx.push(i);
      }
    }
    const normStr = normChars.join("");
    const pos = normStr.indexOf(normToken);
    if (pos === -1) {
      matchEl.hidden = true;
      matchEl.textContent = "";
      return;
    }

    const rawStart = origIdx[pos];
    const rawEnd = origIdx[Math.min(pos + normToken.length - 1, origIdx.length - 1)] + 1;
    const ctxStart = Math.max(0, rawStart - 34);
    const ctxEnd = Math.min(rawText.length, rawEnd + 56);

    const prefix = (ctxStart > 0 ? "…" : "") + rawText.slice(ctxStart, rawStart);
    const hit = rawText.slice(rawStart, rawEnd);
    const suffix = rawText.slice(rawEnd, ctxEnd) + (ctxEnd < rawText.length ? "…" : "");

    matchEl.textContent = "";
    const label = document.createElement("span");
    label.className = "blog-card-match-label";
    label.textContent = "內文命中：";
    const mark = document.createElement("mark");
    mark.textContent = hit;

    matchEl.appendChild(label);
    matchEl.appendChild(document.createTextNode(prefix));
    matchEl.appendChild(mark);
    matchEl.appendChild(document.createTextNode(suffix));
    matchEl.hidden = false;
  }

  let activeGroup = "all";
  let activeSeries = "all";
  let searchQuery = "";
  let sortMode = "newest";

  function readUrlState() {
    const params = new URLSearchParams(window.location.search);
    const cat = params.get("category") || "";
    const series = params.get("series") || "";
    const q = params.get("q") || "";

    if (VALID_GROUPS.has(cat)) {
      activeGroup = cat;
    } else if (SERIES_TO_GROUP[cat]) {
      // 相容直接用子系列名稱當 category 參數（例如 ?category=behind-the-shine）
      activeGroup = SERIES_TO_GROUP[cat];
      activeSeries = cat;
    }

    if (series && SERIES_TO_GROUP[series]) {
      activeGroup = SERIES_TO_GROUP[series];
      activeSeries = series;
    }

    if (q) {
      searchQuery = q.trim();
      if (searchInput) searchInput.value = searchQuery;
      ensureFullTextIndex();
    }
  }

  function syncUrlState() {
    const params = new URLSearchParams();
    if (activeGroup !== "all") params.set("category", activeGroup);
    if (activeSeries !== "all") params.set("series", activeSeries);
    if (searchQuery) params.set("q", searchQuery);
    const qs = params.toString();
    const nextUrl = window.location.pathname + (qs ? "?" + qs : "") + window.location.hash;
    window.history.replaceState(null, "", nextUrl);
  }

  function updateSeriesVisibility() {
    if (!seriesRow) return;
    const hasSubSeries = activeGroup === "lyrics" || activeGroup === "podcast";
    seriesRow.hidden = !hasSubSeries;
    seriesBtns.forEach((btn) => {
      const targetGroup = btn.dataset.parentGroup;
      const shouldShow = targetGroup === "all" || targetGroup === activeGroup;
      btn.hidden = !shouldShow;
      const isActive = btn.dataset.series === activeSeries;
      btn.classList.toggle("is-active", isActive);
      btn.setAttribute("aria-pressed", String(isActive));
    });
  }

  function sortCards() {
    const sorted = [...cards].sort((a, b) => {
      if (sortMode === "oldest") {
        return (a.dataset.date || "").localeCompare(b.dataset.date || "");
      }
      if (sortMode === "category") {
        const orderA = Number(a.dataset.order || 999);
        const orderB = Number(b.dataset.order || 999);
        if (orderA !== orderB) return orderA - orderB;
        return (b.dataset.date || "").localeCompare(a.dataset.date || "");
      }
      // 預設最新發布優先，同日以原目錄順序穩定排序
      const dateCmp = (b.dataset.date || "").localeCompare(a.dataset.date || "");
      if (dateCmp !== 0) return dateCmp;
      return Number(a.dataset.order || 999) - Number(b.dataset.order || 999);
    });
    const frag = document.createDocumentFragment();
    sorted.forEach((card) => frag.appendChild(card));
    listEl.appendChild(frag);
  }

  function applyFilters() {
    const tokens = normalizeText(searchQuery).split(/\s+/).filter(Boolean);
    let visibleCount = 0;

    cards.forEach((card) => {
      const info = cardMeta.get(card);
      const matchGroup = activeGroup === "all" || card.dataset.group === activeGroup;
      const matchSeries = activeSeries === "all" || card.dataset.series === activeSeries;

      const bodyEntry = fullTextIndex ? fullTextIndex.get(info.postId) : null;
      const normBody = bodyEntry ? bodyEntry.norm : "";
      const matchSearch =
        tokens.length === 0 ||
        tokens.every((t) => info.normMeta.includes(t) || normBody.includes(t));

      const show = matchGroup && matchSeries && matchSearch;
      card.hidden = !show;

      if (show) {
        visibleCount += 1;
        // 僅在有輸入搜尋詞且正文命中時，顯示高亮片段（讓使用者一眼看到是哪段歌詞或內文符合）
        if (tokens.length > 0 && bodyEntry) {
          const hitToken = tokens.find((t) => bodyEntry.norm.includes(t));
          renderMatchSnippet(info.matchEl, bodyEntry.raw, hitToken || "");
        } else {
          renderMatchSnippet(info.matchEl, "", "");
        }
      } else {
        renderMatchSnippet(info.matchEl, "", "");
      }
    });

    groupBtns.forEach((btn) => {
      const isActive = btn.dataset.group === activeGroup;
      btn.classList.toggle("is-active", isActive);
      btn.setAttribute("aria-pressed", String(isActive));
    });

    updateSeriesVisibility();

    if (clearBtn) clearBtn.hidden = searchQuery.length === 0;
    if (statusEl) {
      const loadingNote = fullTextLoading && tokens.length > 0 ? "（載入全文索引中…）" : "";
      statusEl.textContent = `顯示 ${visibleCount} / ${cards.length} 篇文章${loadingNote}`;
    }
    if (emptyEl) emptyEl.hidden = visibleCount > 0;
  }

  groupBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeGroup = btn.dataset.group || "all";
      activeSeries = "all";
      applyFilters();
      syncUrlState();
    });
  });

  seriesBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeSeries = btn.dataset.series || "all";
      applyFilters();
      syncUrlState();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("focus", ensureFullTextIndex);
    searchInput.addEventListener("input", () => {
      ensureFullTextIndex();
      searchQuery = searchInput.value.trim();
      applyFilters();
      syncUrlState();
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      searchQuery = "";
      if (searchInput) {
        searchInput.value = "";
        searchInput.focus();
      }
      applyFilters();
      syncUrlState();
    });
  }

  if (sortSelect) {
    sortSelect.addEventListener("change", () => {
      sortMode = sortSelect.value;
      sortCards();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      activeGroup = "all";
      activeSeries = "all";
      searchQuery = "";
      if (searchInput) searchInput.value = "";
      applyFilters();
      syncUrlState();
    });
  }

  readUrlState();
  sortCards();
  applyFilters();
})();

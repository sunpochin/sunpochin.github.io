/**
 * 雙人舞部落格總覽頁前端互動腳本（分類篩選、子系列篩選、即時關鍵字搜尋、排序與 URL 同步）
 *
 * 為什麼這樣做：
 * 60 篇文章全部以靜態 HTML 預先輸出在 index.html，確保搜尋引擎爬蟲與無 JS 環境都能完整讀取；
 * 前端僅透過輕量 DOM 屬性比對（data-group / data-series / data-search / data-date）即時篩選，
 * 並同步網址列 ?category=... 參數，讓 /dance/blog/?category=lyrics 或 ?category=podcast 可直接深度連結。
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
    const tokens = searchQuery.toLowerCase().split(/\s+/).filter(Boolean);
    let visibleCount = 0;

    cards.forEach((card) => {
      const matchGroup = activeGroup === "all" || card.dataset.group === activeGroup;
      const matchSeries = activeSeries === "all" || card.dataset.series === activeSeries;
      const haystack = card.dataset.search || "";
      const matchSearch = tokens.every((t) => haystack.includes(t));
      const show = matchGroup && matchSeries && matchSearch;
      card.hidden = !show;
      if (show) visibleCount += 1;
    });

    groupBtns.forEach((btn) => {
      const isActive = btn.dataset.group === activeGroup;
      btn.classList.toggle("is-active", isActive);
      btn.setAttribute("aria-pressed", String(isActive));
    });

    updateSeriesVisibility();

    if (clearBtn) clearBtn.hidden = searchQuery.length === 0;
    if (statusEl) statusEl.textContent = `顯示 ${visibleCount} / ${cards.length} 篇文章`;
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
    searchInput.addEventListener("input", () => {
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

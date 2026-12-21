/**
 * Flamenco 佛拉明哥與舊部落格典藏分區前端互動腳本
 *
 * 為什麼這樣做：
 * 1. 全站典藏共 616 篇文章，若把全部 616 張卡片硬塞進 index.html 的初始 DOM 會造成 HTML 體積過大與渲染遲緩；
 *    因此 index.html 預先靜態輸出最新 30 篇供 SEO 與零 JS 瀏覽，並透過輕量 posts-index.json 支援全量 616 篇分頁、分類與年份篩選。
 * 2. 正文全文合計逾 1.4 MB，改在 search-index.json 懶載入（使用者聚焦或輸入搜尋框時才抓取），並使用 NFD 去除西文重音符號比對，
 *    確保輸入「alegría」或「alegria」、「Camarón」或「Camaron」皆能精準命中。
 */
(function () {
  const listEl = document.getElementById("flamenco-list");
  if (!listEl) return;

  const groupBtns = Array.from(document.querySelectorAll(".blog-pill[data-group]"));
  const subRow = document.getElementById("flamenco-sub-row");
  const subBtns = Array.from(document.querySelectorAll(".blog-sub-pill[data-sub]"));
  const yearSelect = document.getElementById("flamenco-year-select");
  const sortSelect = document.getElementById("flamenco-sort-select");
  const searchInput = document.getElementById("flamenco-search-input");
  const clearBtn = document.getElementById("flamenco-search-clear");
  const statusEl = document.getElementById("flamenco-result-status");
  const emptyEl = document.getElementById("flamenco-empty-state");
  const resetBtn = document.getElementById("flamenco-reset-btn");
  const paginationEl = document.getElementById("flamenco-pagination");
  const prevBtn = document.getElementById("flamenco-prev-btn");
  const nextBtn = document.getElementById("flamenco-next-btn");
  const pageInfoEl = document.getElementById("flamenco-page-info");

  const PAGE_SIZE = 30;
  const CAT_LABELS = {
    flamenco: "💃 Flamenco 佛拉明哥",
    world: "🌍 世界音樂",
    latin: "🎵 Salsa / 拉丁",
    life: "📝 隨筆與其他",
  };

  let allPosts = null; // 從 posts-index.json 載入的全量中繼資料
  let fullTextIndex = null; // 從 search-index.json 懶載入的全文索引
  let fullTextLoading = false;

  let activeGroup = "all";
  let activeSub = "all";
  let activeYear = "all";
  let activeSort = "newest";
  let searchQuery = "";
  let currentPage = 1;

  function normalizeText(str) {
    return (str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  function escapeHtml(str) {
    return (str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadPostsIndex() {
    if (allPosts) return Promise.resolve(allPosts);
    return fetch("./posts-index.json")
      .then((res) => (res.ok ? res.json() : []))
      .then((data) => {
        allPosts = data.map((p) => ({
          ...p,
          normMeta: normalizeText(
            [p.title, p.excerpt, ...(p.tags || [])].join(" ")
          ),
        }));
        return allPosts;
      })
      .catch(() => []);
  }

  function ensureFullTextIndex() {
    if (fullTextIndex || fullTextLoading) return;
    fullTextLoading = true;
    fetch("./search-index.json")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data) return;
        const map = new Map();
        Object.keys(data).forEach((slug) => {
          const raw = data[slug] || "";
          map.set(slug, { raw, norm: normalizeText(raw) });
        });
        fullTextIndex = map;
        if (searchQuery) applyFilters();
      })
      .catch(() => {})
      .finally(() => {
        fullTextLoading = false;
      });
  }

  function buildSnippetHtml(rawText, normToken) {
    if (!rawText || !normToken) return "";
    const normRaw = normalizeText(rawText);
    const idx = normRaw.indexOf(normToken);
    if (idx === -1) return "";
    const start = Math.max(0, idx - 45);
    const end = Math.min(rawText.length, idx + normToken.length + 75);
    const prefix = start > 0 ? "…" : "";
    const suffix = end < rawText.length ? "…" : "";
    const before = escapeHtml(rawText.slice(start, idx));
    const hit = escapeHtml(rawText.slice(idx, idx + normToken.length));
    const after = escapeHtml(rawText.slice(idx + normToken.length, end));
    return `${prefix}${before}<mark>${hit}</mark>${after}${suffix}`;
  }

  function renderCards(pageItems, normToken) {
    if (pageItems.length === 0) {
      listEl.innerHTML = "";
      if (emptyEl) emptyEl.hidden = false;
      return;
    }
    if (emptyEl) emptyEl.hidden = true;

    const htmlParts = pageItems.map((p) => {
      const catLabel = CAT_LABELS[p.category] || p.category;
      const ytBadge =
        p.ytCount > 0
          ? `<span class="flamenco-yt-badge">▶ ${p.ytCount} 支影片</span>`
          : "";
      const tagsHtml = (p.tags || [])
        .slice(0, 5)
        .map((t) => `<span class="flamenco-tag">#${escapeHtml(t)}</span>`)
        .join("");

      let snippetHtml = "";
      if (normToken && fullTextIndex && fullTextIndex.has(p.slug)) {
        const snip = buildSnippetHtml(
          fullTextIndex.get(p.slug).raw,
          normToken
        );
        if (snip) {
          snippetHtml = `<p class="flamenco-card-excerpt">${snip}</p>`;
        }
      }
      if (!snippetHtml && p.excerpt) {
        snippetHtml = `<p class="flamenco-card-excerpt">${escapeHtml(p.excerpt)}</p>`;
      }

      return `
        <a href="./posts/${encodeURIComponent(p.slug)}.html" class="flamenco-card">
          <div class="flamenco-card-meta">
            <span class="flamenco-cat-badge" data-cat="${escapeHtml(p.category)}">${catLabel}</span>
            <time datetime="${escapeHtml(p.date)}">${escapeHtml(p.date)}</time>
            ${ytBadge}
          </div>
          <h2 class="flamenco-card-title">${escapeHtml(p.title)}</h2>
          ${snippetHtml}
          ${tagsHtml ? `<div class="flamenco-card-tags">${tagsHtml}</div>` : ""}
        </a>
      `;
    });

    listEl.innerHTML = htmlParts.join("");
  }

  function applyFilters() {
    if (!allPosts) return;
    const normQuery = normalizeText(searchQuery.trim());
    const tokens = normQuery ? normQuery.split(/\s+/).filter(Boolean) : [];

    let filtered = allPosts.filter((p) => {
      if (activeGroup !== "all" && p.category !== activeGroup) return false;
      if (
        activeGroup === "flamenco" &&
        activeSub !== "all" &&
        p.sub_type !== activeSub
      ) {
        return false;
      }
      if (activeYear !== "all" && p.year !== activeYear) return false;
      if (tokens.length > 0) {
        const fullNorm =
          fullTextIndex && fullTextIndex.has(p.slug)
            ? fullTextIndex.get(p.slug).norm
            : "";
        const combined = p.normMeta + " " + fullNorm;
        return tokens.every((tok) => combined.includes(tok));
      }
      return true;
    });

    if (activeSort === "oldest") {
      filtered = filtered.slice().reverse();
    }

    const total = filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
    if (currentPage > totalPages) currentPage = totalPages;

    const startIdx = (currentPage - 1) * PAGE_SIZE;
    const pageItems = filtered.slice(startIdx, startIdx + PAGE_SIZE);

    renderCards(pageItems, tokens[0] || "");

    if (statusEl) {
      statusEl.textContent =
        total === allPosts.length && !normQuery
          ? `共 ${total} 篇典藏文章（目前顯示第 ${startIdx + 1}–${startIdx + pageItems.length} 篇）`
          : `符合條件：${total} 篇（第 ${currentPage} / ${totalPages} 頁）`;
    }

    if (paginationEl && prevBtn && nextBtn && pageInfoEl) {
      paginationEl.hidden = total <= PAGE_SIZE;
      prevBtn.disabled = currentPage <= 1;
      nextBtn.disabled = currentPage >= totalPages;
      pageInfoEl.textContent = `第 ${currentPage} / ${totalPages} 頁`;
    }
  }

  function syncUrl() {
    const params = new URLSearchParams();
    if (activeGroup !== "all") params.set("category", activeGroup);
    if (activeGroup === "flamenco" && activeSub !== "all")
      params.set("sub", activeSub);
    if (activeYear !== "all") params.set("year", activeYear);
    if (activeSort !== "newest") params.set("sort", activeSort);
    if (searchQuery.trim()) params.set("q", searchQuery.trim());
    if (currentPage > 1) params.set("page", String(currentPage));
    const qs = params.toString();
    const newUrl = qs ? `${location.pathname}?${qs}` : location.pathname;
    history.replaceState(null, "", newUrl);
  }

  function updateSubVisibility() {
    if (!subRow) return;
    subRow.hidden = activeGroup !== "flamenco";
  }

  function setGroup(group) {
    activeGroup = group;
    activeSub = "all";
    currentPage = 1;
    groupBtns.forEach((btn) =>
      btn.classList.toggle("is-active", btn.dataset.group === group)
    );
    subBtns.forEach((btn) =>
      btn.classList.toggle("is-active", btn.dataset.sub === "all")
    );
    updateSubVisibility();
    loadPostsIndex().then(() => {
      applyFilters();
      syncUrl();
    });
  }

  groupBtns.forEach((btn) => {
    btn.addEventListener("click", () => setGroup(btn.dataset.group || "all"));
  });

  subBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeSub = btn.dataset.sub || "all";
      currentPage = 1;
      subBtns.forEach((b) =>
        b.classList.toggle("is-active", b.dataset.sub === activeSub)
      );
      loadPostsIndex().then(() => {
        applyFilters();
        syncUrl();
      });
    });
  });

  if (yearSelect) {
    yearSelect.addEventListener("change", () => {
      activeYear = yearSelect.value || "all";
      currentPage = 1;
      loadPostsIndex().then(() => {
        applyFilters();
        syncUrl();
      });
    });
  }

  if (sortSelect) {
    sortSelect.addEventListener("change", () => {
      activeSort = sortSelect.value || "newest";
      currentPage = 1;
      loadPostsIndex().then(() => {
        applyFilters();
        syncUrl();
      });
    });
  }

  let searchTimer = null;
  if (searchInput) {
    searchInput.addEventListener("focus", () => {
      loadPostsIndex();
      ensureFullTextIndex();
    });
    searchInput.addEventListener("input", () => {
      searchQuery = searchInput.value;
      if (clearBtn) clearBtn.hidden = !searchQuery;
      currentPage = 1;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        ensureFullTextIndex();
        loadPostsIndex().then(() => {
          applyFilters();
          syncUrl();
        });
      }, 160);
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      searchQuery = "";
      if (searchInput) searchInput.value = "";
      clearBtn.hidden = true;
      currentPage = 1;
      applyFilters();
      syncUrl();
    });
  }

  if (prevBtn) {
    prevBtn.addEventListener("click", () => {
      if (currentPage > 1) {
        currentPage -= 1;
        applyFilters();
        syncUrl();
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener("click", () => {
      currentPage += 1;
      applyFilters();
      syncUrl();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      activeGroup = "all";
      activeSub = "all";
      activeYear = "all";
      activeSort = "newest";
      searchQuery = "";
      currentPage = 1;
      if (searchInput) searchInput.value = "";
      if (clearBtn) clearBtn.hidden = true;
      if (yearSelect) yearSelect.value = "all";
      if (sortSelect) sortSelect.value = "newest";
      groupBtns.forEach((b) =>
        b.classList.toggle("is-active", b.dataset.group === "all")
      );
      updateSubVisibility();
      applyFilters();
      syncUrl();
    });
  }

  // 初始化讀取 URL 參數與預載輕量索引，確保分頁按鈕立即運作
  const initParams = new URLSearchParams(location.search);
  if (initParams.get("category")) activeGroup = initParams.get("category");
  if (initParams.get("sub")) activeSub = initParams.get("sub");
  if (initParams.get("year")) activeYear = initParams.get("year");
  if (initParams.get("sort")) activeSort = initParams.get("sort");
  if (initParams.get("q")) searchQuery = initParams.get("q");
  if (initParams.get("page"))
    currentPage = Math.max(1, parseInt(initParams.get("page"), 10) || 1);

  groupBtns.forEach((b) =>
    b.classList.toggle("is-active", b.dataset.group === activeGroup)
  );
  subBtns.forEach((b) =>
    b.classList.toggle("is-active", b.dataset.sub === activeSub)
  );
  if (yearSelect) yearSelect.value = activeYear;
  if (sortSelect) sortSelect.value = activeSort;
  if (searchInput && searchQuery) {
    searchInput.value = searchQuery;
    if (clearBtn) clearBtn.hidden = false;
    ensureFullTextIndex();
  }
  updateSubVisibility();

  loadPostsIndex().then(() => {
    applyFilters();
  });
})();

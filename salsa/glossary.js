/*
檔案用途：Salsa NY On2 字彙表共用互動腳本（搜尋、群組篩選、Lite YouTube Embed）
所在層：sunpochin.github.io/salsa/glossary.js
為何抽成共用檔案：讓 /salsa/on2/footwork/、/salsa/on2/partnerwork/ 與 /salsa/on1/footwork/ 共用同一份輕量原生 JS，避免重複程式碼。
*/
(function () {
  document.querySelectorAll('[data-glossary-section]').forEach((section) => {
    const searchInput = section.querySelector('[data-search-input]');
    const filterContainer = section.querySelector('.glossary-filter-pills');
    const cards = Array.from(section.querySelectorAll('.glossary-card'));
    const countLabel = section.querySelector('[data-visible-count]');
    const emptyState = section.querySelector('[data-empty-state]');
    const familyBanner = section.querySelector('[data-family-banner]');

    let activeFamily = 'all';

    function syncUrlState(query) {
      // 將篩選群組與搜尋字詞寫回網址查詢參數，從家族專頁按「返回」時才不會遺失原本篩選狀態
      if (!window.history || !window.history.replaceState) return;
      const params = new URLSearchParams(window.location.search);
      if (activeFamily && activeFamily !== 'all') {
        params.set('family', activeFamily);
      } else {
        params.delete('family');
      }
      if (query) {
        params.set('q', query);
      } else {
        params.delete('q');
      }
      const nextSearch = params.toString();
      const nextUrl = `${window.location.pathname}${nextSearch ? `?${nextSearch}` : ''}${window.location.hash}`;
      window.history.replaceState(null, '', nextUrl);
    }

    function updateFamilyBanner(btn) {
      if (!familyBanner) return;
      const desc = btn ? btn.dataset.desc || '' : '';
      const familyUrl = btn ? btn.dataset.familyUrl || '' : '';
      const familyName = btn ? (btn.dataset.familyLabel || '').trim() : '';

      if (activeFamily === 'all' || (!desc && !familyUrl)) {
        familyBanner.hidden = true;
        familyBanner.innerHTML = '';
        return;
      }

      familyBanner.innerHTML = '';
      const textEl = document.createElement('span');
      textEl.textContent = desc;
      familyBanner.appendChild(textEl);

      if (familyUrl) {
        const link = document.createElement('a');
        link.className = 'family-banner-link';
        link.href = familyUrl;
        link.textContent = `前往 ${familyName || '家族'} 專頁（練習要訣 / 對照） →`;
        familyBanner.appendChild(link);
      }
      familyBanner.hidden = false;
    }

    function applyFilters(shouldSyncUrl) {
      const query = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
      let visibleCount = 0;

      cards.forEach((card) => {
        const family = card.dataset.family;
        const searchText = card.dataset.search || '';
        const matchFamily = activeFamily === 'all' || family === activeFamily;
        const matchQuery = !query || searchText.includes(query);

        if (matchFamily && matchQuery) {
          card.classList.remove('is-hidden');
          visibleCount += 1;
        } else {
          card.classList.add('is-hidden');
        }
      });

      if (countLabel) countLabel.textContent = `顯示 ${visibleCount} / ${cards.length} 招`;
      if (emptyState) emptyState.hidden = visibleCount > 0;
      if (shouldSyncUrl) syncUrlState(query);
    }

    if (filterContainer) {
      filterContainer.addEventListener('click', (event) => {
        const btn = event.target.closest('.filter-pill');
        if (!btn) return;

        activeFamily = btn.dataset.family || 'all';
        filterContainer.querySelectorAll('.filter-pill').forEach((el) => {
          el.classList.toggle('is-active', el === btn);
          el.setAttribute('aria-pressed', el === btn ? 'true' : 'false');
        });

        updateFamilyBanner(btn);
        applyFilters(true);
      });
    }

    if (searchInput) {
      searchInput.addEventListener('input', () => applyFilters(true));
    }

    // 載入頁面時還原網址中的 ?family= 與 ?q= 狀態，支援分享篩選結果與返回保留狀態
    const initParams = new URLSearchParams(window.location.search);
    const initQuery = initParams.get('q') || '';
    const initFamily = initParams.get('family') || 'all';
    if (searchInput && initQuery) {
      searchInput.value = initQuery;
    }
    if (filterContainer && initFamily !== 'all') {
      const targetBtn = filterContainer.querySelector(`.filter-pill[data-family="${CSS.escape(initFamily)}"]`);
      if (targetBtn) {
        activeFamily = initFamily;
        filterContainer.querySelectorAll('.filter-pill').forEach((el) => {
          el.classList.toggle('is-active', el === targetBtn);
          el.setAttribute('aria-pressed', el === targetBtn ? 'true' : 'false');
        });
        updateFamilyBanner(targetBtn);
      }
    }
    if (initQuery || initFamily !== 'all') {
      applyFilters(false);
    }
  });

  // Lite YouTube Embed：點擊播放按鈕才動態建立 iframe，避免初始載入過多播放器拖垮手機效能
  document.addEventListener('click', (event) => {
    const btn = event.target.closest('.yt-toggle-btn');
    if (!btn) return;

    const card = btn.closest('.glossary-card');
    if (!card) return;

    const existingSlot = card.querySelector('.yt-embed-slot');
    if (existingSlot) {
      existingSlot.remove();
      btn.textContent = '▶ 觀看示範';
      btn.setAttribute('aria-expanded', 'false');
      return;
    }

    const ytId = btn.dataset.ytId;
    const listId = btn.dataset.listId || '';
    const title = btn.dataset.title || 'Salsa NY On2';
    if (!ytId) return;

    const slot = document.createElement('div');
    slot.className = 'yt-embed-slot';

    const iframe = document.createElement('iframe');
    const listParam = listId ? `&list=${encodeURIComponent(listId)}` : '';
    iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(ytId)}?autoplay=1&rel=0${listParam}`;
    iframe.title = title;
    iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    iframe.allowFullscreen = true;

    slot.appendChild(iframe);
    card.appendChild(slot);
    btn.textContent = '✕ 收起影片';
    btn.setAttribute('aria-expanded', 'true');
  });
})();

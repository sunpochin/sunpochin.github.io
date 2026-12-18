/*
檔案用途：Salsa NY On2 字彙表共用互動腳本（搜尋、群組篩選、Lite YouTube Embed）
所在層：sunpochin.github.io/salsa-ny-on2/glossary/glossary.js
為何抽成共用檔案：讓 /salsa-ny-on2/glossary/footwork/ 與 /salsa-ny-on2/glossary/partnerwork/ 共用同一份輕量原生 JS，避免重複程式碼。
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

    function applyFilters() {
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

        const desc = btn.dataset.desc || '';
        if (familyBanner) {
          if (activeFamily !== 'all' && desc) {
            familyBanner.textContent = desc;
            familyBanner.hidden = false;
          } else {
            familyBanner.hidden = true;
          }
        }

        applyFilters();
      });
    }

    if (searchInput) {
      searchInput.addEventListener('input', applyFilters);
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

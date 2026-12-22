/*
檔案用途：Salsa 字彙表共用互動腳本（搜尋、主群組篩選、互動標籤交集篩選、Lite YouTube Embed）
所在層：sunpochin.github.io/salsa/glossary.js
為何抽成共用檔案：讓 /salsa/on2/footwork/、/salsa/on2/partnerwork/、/salsa/on1/footwork/ 與家族專頁共用同一份輕量原生 JS，避免重複程式碼。
*/
(function () {
  document.querySelectorAll('[data-glossary-section]').forEach((section) => {
    const searchInput = section.querySelector('[data-search-input]');
    const filterContainer = section.querySelector('.glossary-filter-pills');
    const tagContainer = section.querySelector('.glossary-tag-pills');
    const cards = Array.from(section.querySelectorAll('.glossary-card'));
    const countLabel = section.querySelector('[data-visible-count]');
    const emptyState = section.querySelector('[data-empty-state]');
    const familyBanner = section.querySelector('[data-family-banner]');
    const tagBanner = section.querySelector('[data-tag-banner]');

    let activeFamily = 'all';
    const activeTags = new Set();

    function syncUrlState(query) {
      // 將篩選群組、標籤與搜尋字詞寫回網址查詢參數，從家族專頁按「返回」時才不會遺失原本篩選狀態
      if (!window.history || !window.history.replaceState) return;
      const params = new URLSearchParams(window.location.search);
      if (activeFamily && activeFamily !== 'all') {
        params.set('family', activeFamily);
      } else {
        params.delete('family');
      }
      if (activeTags.size > 0) {
        params.set('tags', Array.from(activeTags).join(','));
      } else {
        params.delete('tags');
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

    function updateTagBanner() {
      if (!tagBanner || !tagContainer) return;
      if (activeTags.size === 0) {
        tagBanner.hidden = true;
        tagBanner.innerHTML = '';
        return;
      }

      const selectedIds = Array.from(activeTags);
      const selectedBtns = selectedIds
        .map((id) => tagContainer.querySelector(`.tag-pill[data-tag="${CSS.escape(id)}"]`))
        .filter(Boolean);

      if (selectedBtns.length === 1) {
        const btn = selectedBtns[0];
        const title = btn.dataset.tagLabel || btn.textContent.trim();
        const desc = btn.dataset.desc || '';
        const leader = btn.dataset.leaderFocus || '';
        const follower = btn.dataset.followerFocus || '';

        tagBanner.innerHTML = '';
        const header = document.createElement('div');
        const strong = document.createElement('strong');
        strong.textContent = `${title}：`;
        header.appendChild(strong);
        header.appendChild(document.createTextNode(desc));
        tagBanner.appendChild(header);

        if (leader || follower) {
          const grid = document.createElement('div');
          grid.className = 'tag-banner-grid';
          if (leader) {
            const box = document.createElement('div');
            box.className = 'tag-banner-role';
            const roleTitle = document.createElement('strong');
            roleTitle.textContent = 'Leader 練習重點';
            box.appendChild(roleTitle);
            box.appendChild(document.createTextNode(leader));
            grid.appendChild(box);
          }
          if (follower) {
            const box = document.createElement('div');
            box.className = 'tag-banner-role';
            const roleTitle = document.createElement('strong');
            roleTitle.textContent = 'Follower 練習重點';
            box.appendChild(roleTitle);
            box.appendChild(document.createTextNode(follower));
            grid.appendChild(box);
          }
          tagBanner.appendChild(grid);
        }
        tagBanner.hidden = false;
        return;
      }

      const labels = selectedBtns.map((b) => b.dataset.tagLabel || b.textContent.trim());
      tagBanner.textContent = `已同時篩選標籤（交集）：${labels.join(' ＋ ')}`;
      tagBanner.hidden = false;
    }

    function updateTagButtonsUI() {
      if (!tagContainer) return;
      const allBtn = tagContainer.querySelector('.tag-pill[data-tag="all"]');
      if (allBtn) {
        const isAll = activeTags.size === 0;
        allBtn.classList.toggle('is-active', isAll);
        allBtn.setAttribute('aria-pressed', isAll ? 'true' : 'false');
      }
      tagContainer.querySelectorAll('.tag-pill:not([data-tag="all"])').forEach((btn) => {
        const active = activeTags.has(btn.dataset.tag);
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    }

    function applyFilters(shouldSyncUrl) {
      const query = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
      let visibleCount = 0;

      cards.forEach((card) => {
        const family = card.dataset.family;
        const cardTags = card.dataset.tags ? card.dataset.tags.split(',').filter(Boolean) : [];
        const searchText = card.dataset.search || '';
        const matchFamily = activeFamily === 'all' || family === activeFamily;
        const matchTags =
          activeTags.size === 0 ||
          Array.from(activeTags).every((tagId) => cardTags.includes(tagId));
        const matchQuery = !query || searchText.includes(query);

        if (matchFamily && matchTags && matchQuery) {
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

    if (tagContainer) {
      tagContainer.addEventListener('click', (event) => {
        const btn = event.target.closest('.tag-pill');
        if (!btn) return;

        const tagId = btn.dataset.tag || 'all';
        if (tagId === 'all') {
          activeTags.clear();
        } else if (activeTags.has(tagId)) {
          activeTags.delete(tagId);
        } else {
          activeTags.add(tagId);
        }

        updateTagButtonsUI();
        updateTagBanner();
        applyFilters(true);
      });
    }

    if (searchInput) {
      searchInput.addEventListener('input', () => applyFilters(true));
    }

    // 載入頁面時還原網址中的 ?family=、?tags= 與 ?q= 狀態，支援分享篩選結果與返回保留狀態
    const initParams = new URLSearchParams(window.location.search);
    const initQuery = initParams.get('q') || '';
    const initFamily = initParams.get('family') || 'all';
    const initTagsRaw = initParams.get('tags') || '';
    const initTagIds = initTagsRaw.split(',').map((t) => t.trim()).filter(Boolean);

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
    if (tagContainer && initTagIds.length > 0) {
      initTagIds.forEach((tagId) => {
        if (tagContainer.querySelector(`.tag-pill[data-tag="${CSS.escape(tagId)}"]`)) {
          activeTags.add(tagId);
        }
      });
      updateTagButtonsUI();
      updateTagBanner();
    }
    if (initQuery || initFamily !== 'all' || activeTags.size > 0) {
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

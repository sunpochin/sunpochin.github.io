/*
檔案用途：Salsa 字彙表共用互動腳本（搜尋、主群組篩選、互動標籤交集篩選、已練/收藏同步、Lite YouTube Embed）
所在層：sunpochin.github.io/salsa/glossary.js
為何抽成共用檔案：讓 /salsa/on2/footwork/、/salsa/on2/partnerwork/、/salsa/on1/footwork/ 與家族專頁共用同一份輕量原生 JS，避免重複程式碼。
*/
(function () {
  const store = window.SalsaPracticeStore || null;

  function syncCardToggleUI(card, practicedSet, savedSet) {
    const moveId = card.id;
    if (!moveId) return;
    const practiced = practicedSet.has(moveId);
    const saved = savedSet.has(moveId);
    card.classList.toggle('is-practiced', practiced);
    card.classList.toggle('is-saved', saved);

    const pBtn = card.querySelector('.practice-toggle-btn[data-toggle="practiced"]');
    if (pBtn) {
      pBtn.classList.toggle('is-active', practiced);
      pBtn.setAttribute('aria-pressed', practiced ? 'true' : 'false');
      pBtn.textContent = practiced ? '✓ 已練' : '○ 已練';
    }
    const sBtn = card.querySelector('.practice-toggle-btn[data-toggle="saved"]');
    if (sBtn) {
      sBtn.classList.toggle('is-active', saved);
      sBtn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      sBtn.textContent = saved ? '★ 已藏' : '☆ 收藏';
    }
  }

  function syncAllCards() {
    if (!store) return;
    const practicedSet = store.getPracticed();
    const savedSet = store.getSaved();
    document.querySelectorAll('.glossary-card').forEach((card) => {
      syncCardToggleUI(card, practicedSet, savedSet);
    });
  }

  document.querySelectorAll('[data-glossary-section]').forEach((section) => {
    const searchInput = section.querySelector('[data-search-input]');
    const filterContainer = section.querySelector('.glossary-filter-pills');
    const tagContainer = section.querySelector('.glossary-tag-pills');
    const controlsBar = section.querySelector('.glossary-controls');
    const cards = Array.from(section.querySelectorAll('.glossary-card'));
    const countLabel = section.querySelector('[data-visible-count]');
    const emptyState = section.querySelector('[data-empty-state]');
    const familyBanner = section.querySelector('[data-family-banner]');
    const tagBanner = section.querySelector('[data-tag-banner]');

    let activeFamily = 'all';
    const activeTags = new Set();
    let activeProgressFilter = 'all'; // 'all' | 'unpracticed' | 'saved'
    let progressStatsEl = null;
    let progressButtons = [];

    function updateProgressSummary() {
      if (!store || !progressStatsEl) return;
      const practicedSet = store.getPracticed();
      const savedSet = store.getSaved();
      const pCount = cards.filter((c) => practicedSet.has(c.id)).length;
      const sCount = cards.filter((c) => savedSet.has(c.id)).length;
      progressStatsEl.textContent = `已練 ${pCount} / ${cards.length}・收藏 ${sCount}`;
    }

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
        link.textContent = `前往 ${familyName || '家族'} 專頁（練習要訣 / 學習路徑） →`;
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
      const practicedSet = store ? store.getPracticed() : new Set();
      const savedSet = store ? store.getSaved() : new Set();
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
        const matchProgress =
          activeProgressFilter === 'all' ||
          (activeProgressFilter === 'saved' && savedSet.has(card.id)) ||
          (activeProgressFilter === 'unpracticed' && !practicedSet.has(card.id));

        if (matchFamily && matchTags && matchQuery && matchProgress) {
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

    // 動態插入個人練習進度篩選列，避免污染靜態 SEO HTML 模板且能與 /salsa/practice/ 即時同步
    if (store && controlsBar) {
      const progressRow = document.createElement('div');
      progressRow.className = 'glossary-progress-row';

      progressStatsEl = document.createElement('span');
      progressStatsEl.className = 'glossary-progress-stats';
      progressRow.appendChild(progressStatsEl);

      const filterGroup = document.createElement('div');
      filterGroup.className = 'glossary-progress-filters';
      filterGroup.setAttribute('role', 'group');
      filterGroup.setAttribute('aria-label', '練習進度篩選');

      [
        { key: 'all', label: '全部狀態' },
        { key: 'unpracticed', label: '尚未練過' },
        { key: 'saved', label: '★ 只看收藏' },
      ].forEach((opt) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `progress-filter-pill${opt.key === 'all' ? ' is-active' : ''}`;
        btn.dataset.progressFilter = opt.key;
        btn.setAttribute('aria-pressed', opt.key === 'all' ? 'true' : 'false');
        btn.textContent = opt.label;
        btn.addEventListener('click', () => {
          activeProgressFilter = opt.key;
          progressButtons.forEach((b) => {
            const isActive = b === btn;
            b.classList.toggle('is-active', isActive);
            b.setAttribute('aria-pressed', isActive ? 'true' : 'false');
          });
          applyFilters(false);
        });
        progressButtons.push(btn);
        filterGroup.appendChild(btn);
      });

      progressRow.appendChild(filterGroup);

      const practiceLink = document.createElement('a');
      practiceLink.className = 'progress-practice-link';
      const path = window.location.pathname;
      const seriesParam = path.includes('/on2/partnerwork')
        ? 'on2-pw'
        : path.includes('/on1/footwork')
          ? 'on1-fw'
          : 'on2-fw';
      practiceLink.href = `../../practice/?series=${seriesParam}`;
      practiceLink.textContent = '🎲 抽卡練習這系列 →';
      progressRow.appendChild(practiceLink);

      controlsBar.appendChild(progressRow);
      updateProgressSummary();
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

    // 供外部卡片勾選或跨分頁 storage 變化時刷新統計與篩選結果
    section._refreshProgress = () => {
      updateProgressSummary();
      if (activeProgressFilter !== 'all') {
        applyFilters(false);
      }
    };

    // 點擊同頁學習路徑錨點時，若目標卡片正被篩選隱藏，自動重設本區篩選以免跳轉無反應
    section._revealCardIfHidden = (targetId) => {
      const targetCard = cards.find((c) => c.id === targetId);
      if (!targetCard || !targetCard.classList.contains('is-hidden')) return;

      activeFamily = 'all';
      activeTags.clear();
      activeProgressFilter = 'all';
      if (searchInput) searchInput.value = '';

      if (filterContainer) {
        const allBtn = filterContainer.querySelector('.filter-pill[data-family="all"]');
        filterContainer.querySelectorAll('.filter-pill').forEach((el) => {
          const isAll = el === allBtn;
          el.classList.toggle('is-active', isAll);
          el.setAttribute('aria-pressed', isAll ? 'true' : 'false');
        });
        updateFamilyBanner(allBtn);
      }
      updateTagButtonsUI();
      updateTagBanner();
      progressButtons.forEach((b) => {
        const isAll = b.dataset.progressFilter === 'all';
        b.classList.toggle('is-active', isAll);
        b.setAttribute('aria-pressed', isAll ? 'true' : 'false');
      });
      applyFilters(true);
    };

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

  // 初始化卡片上的已練／收藏狀態（包含無 data-glossary-section 的 13 個家族專頁）
  syncAllCards();

  document.addEventListener('click', (event) => {
    const pathChip = event.target.closest('.path-chip[href^="#"]');
    if (pathChip) {
      const rawHash = pathChip.getAttribute('href').slice(1);
      let targetId = rawHash;
      try {
        targetId = decodeURIComponent(rawHash);
      } catch (_err) {
        // 保留原始片段值作為回退
      }
      const section = pathChip.closest('[data-glossary-section]');
      if (section && typeof section._revealCardIfHidden === 'function') {
        section._revealCardIfHidden(targetId);
      }
      return;
    }

    const toggleBtn = event.target.closest('.practice-toggle-btn');
    if (toggleBtn && store) {
      const card = toggleBtn.closest('.glossary-card');
      const moveId = toggleBtn.dataset.moveId || (card ? card.id : '');
      const kind = toggleBtn.dataset.toggle;
      if (!moveId) return;

      if (kind === 'practiced') {
        store.togglePracticed(moveId);
      } else if (kind === 'saved') {
        store.toggleSaved(moveId);
      }

      const practicedSet = store.getPracticed();
      const savedSet = store.getSaved();
      document.querySelectorAll(`.glossary-card[id="${CSS.escape(moveId)}"]`).forEach((el) => {
        syncCardToggleUI(el, practicedSet, savedSet);
      });
      document.querySelectorAll('[data-glossary-section]').forEach((section) => {
        if (typeof section._refreshProgress === 'function') section._refreshProgress();
      });
      return;
    }

    // Lite YouTube Embed：點擊播放按鈕才動態建立 iframe，避免初始載入過多播放器拖垮手機效能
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

  window.addEventListener('storage', (event) => {
    // 僅針對練舞進度相關 key 同步，避免同站其他頁面的 localStorage 寫入觸發多餘重繪
    if (
      store &&
      event.key &&
      ![store.PRACTICED_KEY, store.SAVED_KEY, store.HISTORY_KEY].includes(event.key)
    ) {
      return;
    }
    syncAllCards();
    document.querySelectorAll('[data-glossary-section]').forEach((section) => {
      if (typeof section._refreshProgress === 'function') section._refreshProgress();
    });
  });
})();

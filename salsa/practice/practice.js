/*
檔案用途：Salsa 練舞抽卡與組合生成器互動腳本 (/salsa/practice/)
所在層：sunpochin.github.io/salsa/practice/practice.js
設計說明：
1. 直接讀取 ../moves.json 作為單一資料來源，未來新增 Step 30–100 無須改寫本檔。
2. 共用 window.SalsaPracticeStore（../practice-store.js），確保已練過／收藏進度與所有字彙表頁同步。
3. 「照學習路徑遞進」模式會依據 prerequisites 計算拓撲深度並優先挑選有前後連接的動作，避免只做假隨機排序。
*/
(function () {
  const store = window.SalsaPracticeStore;
  const SERIES_CONFIG = {
    'on2-pw': {
      dataKey: 'partnerworkMoves',
      familyKey: 'partnerworkFamilies',
      hasTags: true,
      icon: '🤝',
      label: 'On2 Partnerwork',
      listUrl: '../on2/partnerwork/',
    },
    'on2-fw': {
      dataKey: 'footworkMoves',
      familyKey: 'footworkFamilies',
      hasTags: false,
      icon: '🦶',
      label: 'On2 Footwork',
      listUrl: '../on2/footwork/',
    },
    'on1-fw': {
      dataKey: 'on1FootworkMoves',
      familyKey: 'footworkFamilies',
      hasTags: false,
      icon: '🦶',
      label: 'On1 Footwork',
      listUrl: '../on1/footwork/',
    },
  };

  const state = {
    series: 'on2-pw',
    family: 'all',
    tags: new Set(),
    count: 3,
    mode: 'random',
    excludePracticed: false,
    onlySaved: false,
    combo: [],
    // 記錄「當前畫面這組」抽出時的系列與模式，避免切換篩選按鈕尚未重抽時標示錯亂
    comboSeries: 'on2-pw',
    comboMode: 'random',
    resetArmed: false,
    resetTimer: null,
  };

  let rawData = null;
  let moveIndex = new Map();
  let nextMap = new Map();
  let depthMap = new Map();
  let familyMap = new Map();
  let tagMap = new Map();

  const el = {
    seriesGroup: document.getElementById('series-group'),
    familyGroup: document.getElementById('family-group'),
    tagField: document.getElementById('tag-field'),
    tagGroup: document.getElementById('tag-group'),
    excludePracticed: document.getElementById('exclude-practiced'),
    onlySaved: document.getElementById('only-saved'),
    drawBtn: document.getElementById('draw-btn'),
    copyBtn: document.getElementById('copy-btn'),
    resetBtn: document.getElementById('reset-btn'),
    poolHint: document.getElementById('pool-hint'),
    notice: document.getElementById('practice-notice'),
    comboList: document.getElementById('combo-list'),
    historyList: document.getElementById('history-list'),
    resultHeading: document.getElementById('result-heading'),
    resultSubheading: document.getElementById('result-subheading'),
  };

  function shuffle(arr) {
    const copy = arr.slice();
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = copy[i];
      copy[i] = copy[j];
      copy[j] = tmp;
    }
    return copy;
  }

  function buildIndexes(data) {
    moveIndex = new Map();
    nextMap = new Map();
    depthMap = new Map();
    familyMap = new Map();
    tagMap = new Map();

    (data.footworkFamilies || []).concat(data.partnerworkFamilies || []).forEach((f) => {
      familyMap.set(f.id, f);
    });
    (data.partnerworkTags || []).forEach((t) => {
      tagMap.set(t.id, t);
    });

    Object.entries(SERIES_CONFIG).forEach(([seriesKey, cfg]) => {
      (data[cfg.dataKey] || []).forEach((move) => {
        moveIndex.set(move.id, { move, series: seriesKey, listUrl: cfg.listUrl, seriesLabel: cfg.label });
        nextMap.set(move.id, []);
      });
    });

    moveIndex.forEach(({ move }) => {
      (move.prerequisites || []).forEach((pid) => {
        if (nextMap.has(pid)) nextMap.get(pid).push(move.id);
      });
    });

    // 計算每個動作在 DAG 中的最長前置深度（加 visiting 防護避免未來資料意外出現環時爆棧）
    const visiting = new Set();
    function computeDepth(id) {
      if (depthMap.has(id)) return depthMap.get(id);
      if (visiting.has(id)) return 0;
      visiting.add(id);
      const info = moveIndex.get(id);
      const prereqs = info ? info.move.prerequisites || [] : [];
      let maxPrev = -1;
      prereqs.forEach((pid) => {
        if (moveIndex.has(pid)) {
          maxPrev = Math.max(maxPrev, computeDepth(pid));
        }
      });
      visiting.delete(id);
      const d = maxPrev + 1;
      depthMap.set(id, d);
      return d;
    }

    moveIndex.forEach((_val, id) => computeDepth(id));
  }

  function getSeriesMoves(seriesKey) {
    const cfg = SERIES_CONFIG[seriesKey];
    return rawData ? rawData[cfg.dataKey] || [] : [];
  }

  function getFilteredPool() {
    const cfg = SERIES_CONFIG[state.series];
    const practicedSet = store ? store.getPracticed() : new Set();
    const savedSet = store ? store.getSaved() : new Set();

    return getSeriesMoves(state.series).filter((move) => {
      if (state.family !== 'all' && move.family !== state.family) return false;
      if (cfg.hasTags && state.tags.size > 0) {
        const moveTags = move.tags || [];
        if (!Array.from(state.tags).every((tid) => moveTags.includes(tid))) return false;
      }
      if (state.excludePracticed && practicedSet.has(move.id)) return false;
      if (state.onlySaved && !savedSet.has(move.id)) return false;
      return true;
    });
  }

  function updateUrlParams() {
    if (!window.history || !window.history.replaceState) return;
    const params = new URLSearchParams();
    params.set('series', state.series);
    if (state.family !== 'all') params.set('family', state.family);
    if (SERIES_CONFIG[state.series].hasTags && state.tags.size > 0) {
      params.set('tags', Array.from(state.tags).join(','));
    }
    if (state.count !== 3) params.set('count', String(state.count));
    if (state.mode !== 'random') params.set('mode', state.mode);
    window.history.replaceState(null, '', `${window.location.pathname}?${params.toString()}`);
  }

  function showNotice(text) {
    if (!text) {
      el.notice.hidden = true;
      el.notice.textContent = '';
      return;
    }
    el.notice.textContent = text;
    el.notice.hidden = false;
  }

  function renderSummary() {
    if (!rawData || !store) return;
    const practiced = store.getPracticed();
    const saved = store.getSaved();

    Object.entries(SERIES_CONFIG).forEach(([seriesKey, cfg]) => {
      const moves = rawData[cfg.dataKey] || [];
      const done = moves.filter((m) => practiced.has(m.id)).length;
      const pct = moves.length > 0 ? Math.round((done / moves.length) * 100) : 0;
      const statEl = document.querySelector(`[data-stat="${seriesKey}"]`);
      const barEl = document.querySelector(`[data-bar="${seriesKey}"]`);
      if (statEl) statEl.textContent = `${done} / ${moves.length}`;
      if (barEl) barEl.style.width = `${pct}%`;
    });

    const savedEl = document.querySelector('[data-stat="saved"]');
    if (savedEl) savedEl.textContent = `${saved.size} 招`;
  }

  function syncSeriesButtonCounts() {
    if (!rawData) return;
    // 依 moves.json 動態同步系列招數，日後新增 Step 30–100 無須手動改 HTML 數字
    el.seriesGroup.querySelectorAll('[data-series]').forEach((btn) => {
      const cfg = SERIES_CONFIG[btn.dataset.series];
      if (!cfg) return;
      const total = (rawData[cfg.dataKey] || []).length;
      btn.textContent = `${cfg.icon} ${cfg.label} (${total})`;
    });
  }

  function updateTagPillsUI() {
    // 原地更新標籤按鈕狀態而非重建整個容器，保留鍵盤操作焦點
    el.tagGroup.querySelectorAll('[data-tag]').forEach((btn) => {
      const tid = btn.dataset.tag;
      const active = tid === 'all' ? state.tags.size === 0 : state.tags.has(tid);
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }

  function renderFamilyAndTagPills() {
    const cfg = SERIES_CONFIG[state.series];
    const moves = getSeriesMoves(state.series);
    const families = rawData[cfg.familyKey] || [];
    const counts = new Map();
    moves.forEach((m) => counts.set(m.family, (counts.get(m.family) || 0) + 1));

    let sanitized = false;
    // 切換系列或網址帶入未知 family 時安全退回 all
    if (state.family !== 'all' && !counts.has(state.family)) {
      state.family = 'all';
      sanitized = true;
    }

    el.familyGroup.innerHTML = '';
    const allBtn = document.createElement('button');
    allBtn.type = 'button';
    allBtn.className = `filter-pill${state.family === 'all' ? ' is-active' : ''}`;
    allBtn.dataset.family = 'all';
    allBtn.setAttribute('aria-pressed', state.family === 'all' ? 'true' : 'false');
    allBtn.textContent = `全部家族 (${moves.length})`;
    el.familyGroup.appendChild(allBtn);

    families.forEach((f) => {
      const cnt = counts.get(f.id) || 0;
      if (cnt === 0) return;
      const btn = document.createElement('button');
      btn.type = 'button';
      const active = state.family === f.id;
      btn.className = `filter-pill${active ? ' is-active' : ''}`;
      btn.dataset.family = f.id;
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      btn.textContent = `${f.label} (${cnt})`;
      el.familyGroup.appendChild(btn);
    });

    if (cfg.hasTags) {
      el.tagField.hidden = false;
      const tagCounts = new Map();
      moves.forEach((m) => (m.tags || []).forEach((tid) => tagCounts.set(tid, (tagCounts.get(tid) || 0) + 1)));

      // 過濾網址帶入的無效 ?tags= 參數，避免篩選池鎖死在 0 招且無任何標籤亮起
      Array.from(state.tags).forEach((tid) => {
        if (!tagCounts.has(tid)) {
          state.tags.delete(tid);
          sanitized = true;
        }
      });

      el.tagGroup.innerHTML = '';
      const allTagBtn = document.createElement('button');
      allTagBtn.type = 'button';
      allTagBtn.className = `tag-pill${state.tags.size === 0 ? ' is-active' : ''}`;
      allTagBtn.dataset.tag = 'all';
      allTagBtn.setAttribute('aria-pressed', state.tags.size === 0 ? 'true' : 'false');
      allTagBtn.textContent = '全部機制';
      el.tagGroup.appendChild(allTagBtn);

      (rawData.partnerworkTags || []).forEach((t) => {
        const cnt = tagCounts.get(t.id) || 0;
        if (cnt === 0) return;
        const btn = document.createElement('button');
        btn.type = 'button';
        const active = state.tags.has(t.id);
        btn.className = `tag-pill${active ? ' is-active' : ''}`;
        btn.dataset.tag = t.id;
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        btn.textContent = `${t.label} (${cnt})`;
        el.tagGroup.appendChild(btn);
      });
    } else {
      el.tagField.hidden = true;
      if (state.tags.size > 0) {
        state.tags.clear();
        sanitized = true;
      }
    }

    if (sanitized) updateUrlParams();
  }

  function updatePoolHint() {
    const pool = getFilteredPool();
    el.poolHint.textContent = `符合條件：${pool.length} 招`;
    el.drawBtn.disabled = pool.length === 0;
  }

  function syncControlButtons() {
    el.seriesGroup.querySelectorAll('[data-series]').forEach((btn) => {
      const active = btn.dataset.series === state.series;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    document.querySelectorAll('[data-count]').forEach((btn) => {
      const active = Number(btn.dataset.count) === state.count;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    document.querySelectorAll('[data-mode]').forEach((btn) => {
      const active = btn.dataset.mode === state.mode;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    el.excludePracticed.checked = state.excludePracticed;
    el.onlySaved.checked = state.onlySaved;
  }

  function pickCombo(pool, targetCount, mode) {
    if (pool.length <= targetCount) {
      const sorted = mode === 'path'
        ? pool.slice().sort((a, b) => (depthMap.get(a.id) || 0) - (depthMap.get(b.id) || 0) || a.step - b.step)
        : shuffle(pool);
      return { moves: sorted, notice: pool.length < targetCount ? `目前條件只有 ${pool.length} 招符合，已全部列出。` : '' };
    }

    if (mode !== 'path') {
      return { moves: shuffle(pool).slice(0, targetCount), notice: '' };
    }

    // Path 模式：優先沿單條前驅→進階鏈往深處走（A → B → C），走到底才補鄰近分支或同池動作
    const poolMap = new Map(pool.map((m) => [m.id, m]));
    const seeds = shuffle(
      pool.filter((m) => (nextMap.get(m.id) || []).some((nid) => poolMap.has(nid)))
    );

    let chosen = [];
    if (seeds.length > 0) {
      const seed = seeds[0];
      const visited = new Set([seed.id]);
      chosen.push(seed);
      // 先沿單一子節點往下延伸，避免高分支起點（如 Basic Step）只抽出同層兄弟動作
      let cursorId = seed.id;
      while (chosen.length < targetCount) {
        const nextCandidates = shuffle(
          (nextMap.get(cursorId) || []).filter((nid) => poolMap.has(nid) && !visited.has(nid))
        );
        if (nextCandidates.length === 0) break;
        const pickedId = nextCandidates[0];
        visited.add(pickedId);
        chosen.push(poolMap.get(pickedId));
        cursorId = pickedId;
      }

      // 若單條鏈深度不足目標招數，再從已選動作的鄰近延伸分支補齊
      for (let i = 0; i < chosen.length && chosen.length < targetCount; i += 1) {
        const branchCandidates = shuffle(
          (nextMap.get(chosen[i].id) || []).filter((nid) => poolMap.has(nid) && !visited.has(nid))
        );
        for (const nid of branchCandidates) {
          if (chosen.length >= targetCount) break;
          visited.add(nid);
          chosen.push(poolMap.get(nid));
        }
      }

      // 若同一連通分支仍不足目標數量，補齊同池中其他尚未選入的動作
      if (chosen.length < targetCount) {
        const rest = shuffle(pool.filter((m) => !visited.has(m.id)));
        chosen = chosen.concat(rest.slice(0, targetCount - chosen.length));
      }

      chosen.sort((a, b) => (depthMap.get(a.id) || 0) - (depthMap.get(b.id) || 0) || a.step - b.step);
      return { moves: chosen, notice: '' };
    }

    const fallback = shuffle(pool).slice(0, targetCount).sort(
      (a, b) => (depthMap.get(a.id) || 0) - (depthMap.get(b.id) || 0) || a.step - b.step
    );
    return {
      moves: fallback,
      notice: '目前篩選範圍內的動作尚未設定互相串聯的前後關係，已改以隨機搭配並依步數排序。',
    };
  }

  function buildPathMiniRow(label, ids, chipClass, showSeries) {
    if (!ids || ids.length === 0) return null;
    const row = document.createElement('div');
    row.className = 'card-path-row';

    const labelEl = document.createElement('span');
    labelEl.className = 'card-path-label';
    labelEl.textContent = label;
    row.appendChild(labelEl);

    const chipsWrap = document.createElement('div');
    chipsWrap.className = 'card-path-chips';
    ids.forEach((tid) => {
      const info = moveIndex.get(tid);
      if (!info) return;
      const a = document.createElement('a');
      a.className = `path-chip ${chipClass}`;
      a.href = `${info.listUrl}#${tid}`;
      const prefix = showSeries ? `${info.seriesLabel} ` : '';
      a.textContent = `${prefix}#${String(info.move.step).padStart(2, '0')} ${info.move.name}`;
      chipsWrap.appendChild(a);
    });
    row.appendChild(chipsWrap);
    return row;
  }

  function syncComboCardToggleUI() {
    // 原地更新已練／收藏按鈕狀態，避免重繪整張卡片導致正在播放的 YouTube 影片被中斷或鍵盤焦點遺失
    const practicedSet = store ? store.getPracticed() : new Set();
    const savedSet = store ? store.getSaved() : new Set();

    el.comboList.querySelectorAll('.practice-combo-card').forEach((card) => {
      const moveId = card.dataset.moveId;
      if (!moveId) return;
      const isPracticed = practicedSet.has(moveId);
      const isSaved = savedSet.has(moveId);
      card.classList.toggle('is-practiced', isPracticed);

      const pBtn = card.querySelector('[data-toggle="practiced"]');
      if (pBtn) {
        pBtn.classList.toggle('is-active', isPracticed);
        pBtn.setAttribute('aria-pressed', isPracticed ? 'true' : 'false');
        pBtn.textContent = isPracticed ? '✓ 已練' : '○ 已練';
      }

      const sBtn = card.querySelector('[data-toggle="saved"]');
      if (sBtn) {
        sBtn.classList.toggle('is-active', isSaved);
        sBtn.setAttribute('aria-pressed', isSaved ? 'true' : 'false');
        sBtn.textContent = isSaved ? '★ 已藏' : '☆ 收藏';
      }
    });
  }

  function renderCombo() {
    el.comboList.innerHTML = '';
    el.copyBtn.disabled = state.combo.length === 0;

    if (state.combo.length === 0) {
      el.resultHeading.textContent = '本組練習組合';
      el.resultSubheading.textContent = '按「抽一組練習」即可產生組合；抽完後可單獨重抽某一招，或直接展開示範影片';
      return;
    }

    const cfg = SERIES_CONFIG[state.comboSeries] || SERIES_CONFIG[state.series];
    const modeText = state.comboMode === 'path' ? '🧭 學習路徑遞進' : '🎲 隨機組合';
    el.resultHeading.textContent = `${cfg.label}・${state.combo.length} 招練習組合`;
    el.resultSubheading.textContent = `模式：${modeText}（可單獨「換這招」或直接點「▶ 觀看示範」）`;

    const practicedSet = store ? store.getPracticed() : new Set();
    const savedSet = store ? store.getSaved() : new Set();

    state.combo.forEach((move, idx) => {
      if (idx > 0 && state.comboMode === 'path') {
        const prev = state.combo[idx - 1];
        const connector = document.createElement('div');
        connector.className = 'practice-combo-connector';
        const isDirectEdge = (move.prerequisites || []).includes(prev.id);
        const prevDepth = depthMap.get(prev.id) || 0;
        const currDepth = depthMap.get(move.id) || 0;
        connector.textContent = isDirectEdge
          ? `↓ 直接進階（接續 #${String(prev.step).padStart(2, '0')} ${prev.name}）`
          : currDepth > prevDepth
            ? '↓ 難度遞增練習'
            : '↓ 延伸變化搭配';
        el.comboList.appendChild(connector);
      }

      const card = document.createElement('article');
      const isPracticed = practicedSet.has(move.id);
      const isSaved = savedSet.has(move.id);
      card.className = `practice-combo-card${isPracticed ? ' is-practiced' : ''}`;
      card.dataset.moveId = move.id;

      const head = document.createElement('div');
      head.className = 'practice-combo-head';

      const slotBadge = document.createElement('span');
      slotBadge.className = 'practice-slot-index';
      slotBadge.textContent = `0${idx + 1}`;
      head.appendChild(slotBadge);

      const stepBadge = document.createElement('span');
      stepBadge.className = 'step-badge';
      stepBadge.textContent = `Step ${String(move.step).padStart(2, '0')}/100`;
      head.appendChild(stepBadge);

      const fam = familyMap.get(move.family);
      if (fam) {
        const famTag = document.createElement('span');
        famTag.className = 'family-tag';
        famTag.textContent = fam.label;
        head.appendChild(famTag);
      }

      card.appendChild(head);

      const title = document.createElement('h3');
      title.className = 'practice-combo-title';
      title.textContent = move.name;
      card.appendChild(title);

      if (move.tags && move.tags.length > 0) {
        const tagsDiv = document.createElement('div');
        tagsDiv.className = 'card-tags';
        tagsDiv.style.marginBottom = '0';
        move.tags.forEach((tid) => {
          const tInfo = tagMap.get(tid);
          if (!tInfo) return;
          const pill = document.createElement('span');
          pill.className = 'card-tag-pill';
          pill.textContent = `#${tInfo.shortLabel}`;
          tagsDiv.appendChild(pill);
        });
        card.appendChild(tagsDiv);
      }

      const prereqs = move.prerequisites || [];
      const nexts = nextMap.get(move.id) || [];
      const related = move.relatedMoves || [];
      if (prereqs.length > 0 || nexts.length > 0 || related.length > 0) {
        const pathWrap = document.createElement('div');
        pathWrap.className = 'card-path-section';
        pathWrap.style.margin = '0';
        const r1 = buildPathMiniRow('先學 ←', prereqs, 'path-chip--prereq', false);
        const r2 = buildPathMiniRow('接續 →', nexts, 'path-chip--next', false);
        const r3 = buildPathMiniRow('對應 ↔', related, 'path-chip--related', true);
        if (r1) pathWrap.appendChild(r1);
        if (r2) pathWrap.appendChild(r2);
        if (r3) pathWrap.appendChild(r3);
        card.appendChild(pathWrap);
      }

      const actions = document.createElement('div');
      actions.className = 'practice-combo-actions';

      const ytBtn = document.createElement('button');
      ytBtn.type = 'button';
      ytBtn.className = 'yt-toggle-btn';
      ytBtn.dataset.ytId = move.youtubeId;
      ytBtn.dataset.listId = move.playlistId || '';
      ytBtn.dataset.title = move.name;
      ytBtn.setAttribute('aria-expanded', 'false');
      ytBtn.textContent = '▶ 觀看示範';
      actions.appendChild(ytBtn);

      const rerollBtn = document.createElement('button');
      rerollBtn.type = 'button';
      rerollBtn.className = 'practice-toggle-btn';
      rerollBtn.textContent = '🔄 換這招';
      rerollBtn.addEventListener('click', () => rerollSlot(idx));
      actions.appendChild(rerollBtn);

      const pBtn = document.createElement('button');
      pBtn.type = 'button';
      pBtn.className = `practice-toggle-btn${isPracticed ? ' is-active' : ''}`;
      pBtn.dataset.toggle = 'practiced';
      pBtn.setAttribute('aria-pressed', isPracticed ? 'true' : 'false');
      pBtn.textContent = isPracticed ? '✓ 已練' : '○ 已練';
      pBtn.addEventListener('click', () => {
        if (!store) return;
        store.togglePracticed(move.id);
        syncComboCardToggleUI();
        renderSummary();
        updatePoolHint();
      });
      actions.appendChild(pBtn);

      const sBtn = document.createElement('button');
      sBtn.type = 'button';
      sBtn.className = `practice-toggle-btn${isSaved ? ' is-active' : ''}`;
      sBtn.dataset.toggle = 'saved';
      sBtn.setAttribute('aria-pressed', isSaved ? 'true' : 'false');
      sBtn.textContent = isSaved ? '★ 已藏' : '☆ 收藏';
      sBtn.addEventListener('click', () => {
        if (!store) return;
        store.toggleSaved(move.id);
        syncComboCardToggleUI();
        renderSummary();
        updatePoolHint();
      });
      actions.appendChild(sBtn);

      const listLink = document.createElement('a');
      listLink.className = 'yt-ext-link';
      listLink.href = `${cfg.listUrl}#${move.id}`;
      listLink.textContent = '總表檢視 ↗';
      actions.appendChild(listLink);

      const ytExt = document.createElement('a');
      ytExt.className = 'yt-ext-link';
      ytExt.href = `https://www.youtube.com/watch?v=${move.youtubeId}&list=${move.playlistId}&index=${move.playlistIndex}`;
      ytExt.target = '_blank';
      ytExt.rel = 'noopener noreferrer';
      ytExt.textContent = 'YouTube ↗';
      actions.appendChild(ytExt);

      card.appendChild(actions);
      el.comboList.appendChild(card);
    });
  }

  function renderHistory() {
    if (!store) return;
    const history = store.getHistory();
    el.historyList.innerHTML = '';

    if (history.length === 0) {
      const empty = document.createElement('p');
      empty.className = 'family-path-empty';
      empty.textContent = '目前還沒有抽卡紀錄，先試著抽一組吧！';
      el.historyList.appendChild(empty);
      return;
    }

    history.forEach((entry) => {
      const moves = entry.ids.map((id) => moveIndex.get(id)).filter(Boolean);
      if (moves.length === 0) return;

      const row = document.createElement('div');
      row.className = 'practice-history-item';

      const info = document.createElement('div');
      const title = document.createElement('div');
      title.className = 'practice-history-moves';
      title.textContent = moves.map((x) => `#${String(x.move.step).padStart(2, '0')} ${x.move.name}`).join(' → ');
      info.appendChild(title);

      const meta = document.createElement('div');
      meta.className = 'practice-history-meta';
      const seriesLabel = (SERIES_CONFIG[entry.series] || {}).label || entry.series;
      const modeLabel = entry.mode === 'path' ? '路徑遞進' : '隨機';
      const dateStr =
        typeof entry.createdAt === 'string' && entry.createdAt
          ? entry.createdAt.slice(5, 16).replace('T', ' ')
          : '';
      meta.textContent = `${seriesLabel}・${modeLabel}${dateStr ? `・${dateStr}` : ''}`;
      info.appendChild(meta);

      const loadBtn = document.createElement('button');
      loadBtn.type = 'button';
      loadBtn.className = 'practice-toggle-btn';
      loadBtn.textContent = '載入這組';
      loadBtn.addEventListener('click', () => {
        if (SERIES_CONFIG[entry.series]) state.series = entry.series;
        state.mode = entry.mode === 'path' ? 'path' : 'random';
        state.comboSeries = state.series;
        state.comboMode = state.mode;
        state.combo = moves.map((x) => x.move);
        syncControlButtons();
        renderFamilyAndTagPills();
        updatePoolHint();
        showNotice('');
        renderCombo();
        updateUrlParams();
        window.scrollTo({ top: el.comboList.offsetTop - 90, behavior: 'smooth' });
      });

      row.appendChild(info);
      row.appendChild(loadBtn);
      el.historyList.appendChild(row);
    });
  }

  function drawCombo() {
    const pool = getFilteredPool();
    if (pool.length === 0) {
      state.combo = [];
      showNotice('目前條件沒有符合的動作，請試著取消「排除已練過 / 只從收藏抽」或放寬家族與標籤篩選。');
      renderCombo();
      return;
    }

    const result = pickCombo(pool, state.count, state.mode);
    state.combo = result.moves;
    state.comboSeries = state.series;
    state.comboMode = state.mode;
    showNotice(result.notice);
    renderCombo();

    if (store && state.combo.length > 0) {
      store.pushHistory({
        series: state.series,
        mode: state.mode,
        ids: state.combo.map((m) => m.id),
      });
      renderHistory();
    }
    updateUrlParams();
  }

  function rerollSlot(slotIdx) {
    const pool = getFilteredPool();
    const usedIds = new Set(state.combo.map((m) => m.id));
    const candidates = pool.filter((m) => !usedIds.has(m.id));
    if (candidates.length === 0) {
      showNotice('目前條件下沒有其他未抽出的候補動作可替換。');
      return;
    }
    state.combo[slotIdx] = candidates[Math.floor(Math.random() * candidates.length)];
    // Path 模式單招重抽後重新依拓撲深度排序，確保前後遞進關係不倒置
    if (state.comboMode === 'path') {
      state.combo.sort((a, b) => (depthMap.get(a.id) || 0) - (depthMap.get(b.id) || 0) || a.step - b.step);
    }
    showNotice('');
    renderCombo();
  }

  function copyComboText() {
    if (state.combo.length === 0) return;
    const cfg = SERIES_CONFIG[state.comboSeries] || SERIES_CONFIG[state.series];
    const modeLabel = state.comboMode === 'path' ? '學習路徑遞進' : '隨機組合';
    const lines = [
      `Salsa 練舞抽卡（${cfg.label}・${modeLabel}）`,
      ...state.combo.map((m, idx) => `${idx + 1}. Step ${String(m.step).padStart(2, '0')} ${m.name}`),
      '工具：https://sunpochin.github.io/salsa/practice/',
    ];
    const text = lines.join('\n');
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => {
        el.copyBtn.textContent = '✓ 已複製組合';
        window.setTimeout(() => {
          el.copyBtn.textContent = '📋 複製組合';
        }, 1800);
      }).catch(() => {
        showNotice('瀏覽器未允許自動複製，請手動選取畫面上的動作名稱。');
      });
    } else {
      showNotice('目前瀏覽器不支援一鍵複製，請手動選取畫面上的動作名稱。');
    }
  }

  function readInitParams() {
    const params = new URLSearchParams(window.location.search);
    const series = params.get('series');
    if (series && SERIES_CONFIG[series]) state.series = series;

    const family = params.get('family');
    if (family) state.family = family;

    const tagsRaw = params.get('tags') || '';
    tagsRaw.split(',').map((t) => t.trim()).filter(Boolean).forEach((t) => state.tags.add(t));

    const count = Number(params.get('count'));
    if (count === 3 || count === 4) state.count = count;

    const mode = params.get('mode');
    if (mode === 'path' || mode === 'random') state.mode = mode;
  }

  function bindEvents() {
    el.seriesGroup.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-series]');
      if (!btn) return;
      state.series = btn.dataset.series;
      state.family = 'all';
      state.tags.clear();
      syncControlButtons();
      renderFamilyAndTagPills();
      updatePoolHint();
      updateUrlParams();
      drawCombo();
    });

    el.familyGroup.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-family]');
      if (!btn) return;
      state.family = btn.dataset.family;
      el.familyGroup.querySelectorAll('[data-family]').forEach((b) => {
        const active = b === btn;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      updatePoolHint();
      updateUrlParams();
    });

    el.tagGroup.addEventListener('click', (event) => {
      const btn = event.target.closest('[data-tag]');
      if (!btn) return;
      const tid = btn.dataset.tag;
      if (tid === 'all') {
        state.tags.clear();
      } else if (state.tags.has(tid)) {
        state.tags.delete(tid);
      } else {
        state.tags.add(tid);
      }
      updateTagPillsUI();
      updatePoolHint();
      updateUrlParams();
    });

    document.querySelectorAll('[data-count]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.count = Number(btn.dataset.count);
        syncControlButtons();
        updateUrlParams();
        if (rawData && getFilteredPool().length > 0) drawCombo();
      });
    });

    document.querySelectorAll('[data-mode]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.mode = btn.dataset.mode;
        syncControlButtons();
        updateUrlParams();
        if (rawData && getFilteredPool().length > 0) drawCombo();
      });
    });

    el.excludePracticed.addEventListener('change', () => {
      state.excludePracticed = el.excludePracticed.checked;
      updatePoolHint();
    });

    el.onlySaved.addEventListener('change', () => {
      state.onlySaved = el.onlySaved.checked;
      updatePoolHint();
    });

    el.drawBtn.addEventListener('click', drawCombo);
    el.copyBtn.addEventListener('click', copyComboText);

    // 兩段式清除確認，避免在手機上誤觸清空所有練舞紀錄
    el.resetBtn.addEventListener('click', () => {
      if (!state.resetArmed) {
        state.resetArmed = true;
        el.resetBtn.textContent = '再按一次確認清除';
        state.resetTimer = window.setTimeout(() => {
          state.resetArmed = false;
          el.resetBtn.textContent = '清除本機紀錄';
        }, 4000);
        return;
      }
      window.clearTimeout(state.resetTimer);
      state.resetArmed = false;
      el.resetBtn.textContent = '清除本機紀錄';
      if (store) store.clearProgress();
      syncComboCardToggleUI();
      renderSummary();
      updatePoolHint();
      renderHistory();
      showNotice('已清除所有本機練習與收藏紀錄。');
    });

    // Lite YouTube Embed：僅在點擊時建立 youtube-nocookie.com iframe
    el.comboList.addEventListener('click', (event) => {
      const btn = event.target.closest('.yt-toggle-btn');
      if (!btn) return;
      const card = btn.closest('.practice-combo-card');
      if (!card) return;

      const existing = card.querySelector('.yt-embed-slot');
      if (existing) {
        existing.remove();
        btn.textContent = '▶ 觀看示範';
        btn.setAttribute('aria-expanded', 'false');
        return;
      }

      const ytId = btn.dataset.ytId;
      if (!ytId) return;
      const listId = btn.dataset.listId || '';
      const slot = document.createElement('div');
      slot.className = 'yt-embed-slot';
      const iframe = document.createElement('iframe');
      const listParam = listId ? `&list=${encodeURIComponent(listId)}` : '';
      iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(ytId)}?autoplay=1&rel=0${listParam}`;
      iframe.title = btn.dataset.title || 'Salsa 示範影片';
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      iframe.allowFullscreen = true;
      slot.appendChild(iframe);
      card.appendChild(slot);
      btn.textContent = '✕ 收起影片';
      btn.setAttribute('aria-expanded', 'true');
    });

    window.addEventListener('storage', (event) => {
      // 僅針對練舞進度相關 key 同步，避免其他分頁寫入無關資料時觸發重繪
      if (
        store &&
        event.key &&
        ![store.PRACTICED_KEY, store.SAVED_KEY, store.HISTORY_KEY].includes(event.key)
      ) {
        return;
      }
      syncComboCardToggleUI();
      renderSummary();
      updatePoolHint();
      renderHistory();
    });
  }

  readInitParams();
  bindEvents();

  fetch('../moves.json')
    .then((res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    })
    .then((data) => {
      rawData = data;
      buildIndexes(data);
      syncSeriesButtonCounts();
      syncControlButtons();
      renderFamilyAndTagPills();
      renderSummary();
      updatePoolHint();
      renderHistory();
      // 進頁先自動抽出一組，讓使用者不用多點一下就能立刻體驗抽卡效果
      drawCombo();
    })
    .catch((err) => {
      el.poolHint.textContent = '載入資料失敗';
      showNotice(`無法載入動作資料庫（${err.message}），請重新整理或返回字彙表總覽。`);
      el.drawBtn.disabled = true;
    });
})();

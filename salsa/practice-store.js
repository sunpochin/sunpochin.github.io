/*
檔案用途：Salsa 練舞進度與收藏共用儲存層（localStorage）
所在層：sunpochin.github.io/salsa/practice-store.js
為何獨立共用：讓 /salsa/practice/ 抽卡頁與 /salsa/on2/、/salsa/on1/、/salsa/families/ 所有字彙表頁共用同一份「已練過 / 收藏 / 最近組合」資料，避免各頁各寫一套 key 而不同步。
*/
(function () {
  const PRACTICED_KEY = 'salsa-glossary-practiced-v1';
  const SAVED_KEY = 'salsa-glossary-saved-v1';
  const HISTORY_KEY = 'salsa-practice-history-v1';
  const MAX_HISTORY = 8;

  function readArray(key) {
    try {
      const raw = window.localStorage.getItem(key);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch (_err) {
      // 無痕模式或瀏覽器封鎖 localStorage 時安全降級，不中斷頁面互動
      return [];
    }
  }

  function writeArray(key, list) {
    try {
      window.localStorage.setItem(key, JSON.stringify(list));
    } catch (_err) {
      // 忽略配額超限或停用儲存例外
    }
  }

  function getSet(key) {
    return new Set(readArray(key).filter((item) => typeof item === 'string'));
  }

  function toggleInSet(key, moveId) {
    const next = getSet(key);
    if (next.has(moveId)) {
      next.delete(moveId);
    } else {
      next.add(moveId);
    }
    writeArray(key, Array.from(next));
    return next.has(moveId);
  }

  function getHistory() {
    // 嚴格驗證 ids 與 createdAt 型別，避免本機儲存資料受損時在載入頁觸發例外
    return readArray(HISTORY_KEY).filter(
      (entry) =>
        entry &&
        typeof entry === 'object' &&
        Array.isArray(entry.ids) &&
        entry.ids.every((id) => typeof id === 'string') &&
        (entry.createdAt === undefined || typeof entry.createdAt === 'string')
    );
  }

  function pushHistory(entry) {
    const list = getHistory().filter((item) => {
      // 若抽出完全相同的系列＋動作順序，避免重複堆疊紀錄
      return !(item.series === entry.series && item.ids.join(',') === entry.ids.join(','));
    });
    list.unshift({
      series: entry.series,
      mode: entry.mode || 'random',
      label: entry.label || '',
      ids: entry.ids,
      createdAt: entry.createdAt || new Date().toISOString(),
    });
    writeArray(HISTORY_KEY, list.slice(0, MAX_HISTORY));
  }

  window.SalsaPracticeStore = {
    PRACTICED_KEY,
    SAVED_KEY,
    HISTORY_KEY,
    getPracticed: () => getSet(PRACTICED_KEY),
    getSaved: () => getSet(SAVED_KEY),
    isPracticed: (id) => getSet(PRACTICED_KEY).has(id),
    isSaved: (id) => getSet(SAVED_KEY).has(id),
    togglePracticed: (id) => toggleInSet(PRACTICED_KEY, id),
    toggleSaved: (id) => toggleInSet(SAVED_KEY, id),
    clearProgress: () => {
      writeArray(PRACTICED_KEY, []);
      writeArray(SAVED_KEY, []);
      writeArray(HISTORY_KEY, []);
    },
    getHistory,
    pushHistory,
  };
})();

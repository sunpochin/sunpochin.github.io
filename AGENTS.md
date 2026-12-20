# Project Rules & Constitution (核心憲法 — Single Source of Truth)

All AI agents (Antigravity, Claude Code, GPT / Codex) must strictly follow this canonical source of truth. Do not invent or follow conflicting rules.
所有 AI Agent（Antigravity、Claude Code、GPT / Codex）必須嚴格遵守此規則。請勿自行發明或遵循相衝突之規則。

---

## 1. Tool Hierarchy (工具定位)

* **Primary Engineer (Claude Code)**: Main Surgeon (主刀醫師). Handles architecture decisions, production code changes, security policies, and final reviews.
* **Secondary Assistant (Antigravity / AGY)**: Intern/Scout (實習生/探路員). Handles implementation planning, UI prototyping, browser verification, low-risk patches, and screenshots.
* **GPT / Codex**: Reads `AGENTS.md` natively (and `.github/copilot-instructions.md` in GitHub/Copilot). Follows the same core rules and loads domain sub-docs on demand.

---

## 2. Prime Directive (最高原則)

Every modification, regardless of size, must execute these 4 steps:

1. **ELI5 Explanation (小朋友解說)**: Provide an extremely simple, non-technical explanation of the changes in the final chat response.
2. **Why-Not-What Comments (程式碼註解)**: Add concise Traditional Chinese comments in modified code explaining *why* a change was made (not just *what*). Highlight traps, non-obvious decisions, or execution orders.
3. **Technical Docs (技術文件)**: Update `TECHNICAL.md` for feature or architectural changes, detailing design decisions and rejected alternatives.
4. **Commit, Push & PR (自動推送與開立 PR)**:
   - Work on a new branch/worktree. Commit and push immediately after completing a single task.
   - Commit format: `type: Title\n\nDetailed why-explanation`
   - Never push directly to `main`. Immediately open a non-draft PR via `gh pr create` with summary, motivation, scope, and validation results.
   - **Routine Fast-Track (例行快速通道與免本地預覽直推)**：本專案為 Public Repo（GitHub Actions 與 Pages 建置額度免費）。針對 `/dance/playlist.html` 現場播歌紀錄、`/salsa/` 字彙表資料更新、純文字/文章/文件微調等低風險靜態更新，只要通過 `./scripts/check-brand.sh` 與對應生成/語法檢查，開立 PR 後即可直接執行 `gh pr merge --merge` 上線，無須強制使用者手動本地預覽。

---

## 3. Safety Boundaries & Destructive Commands (安全政策)

Never run destructive commands without explicit user approval:
* **Forbidden**: `rm -rf` (mass deletion), `git reset --hard`, `git clean -fd`, `drop table`, `truncate table`, `supabase db reset`, `supabase db push`, `vercel deploy --prod`, overwriting `.env` files.
* **Protected**: `.env*` files, OAuth credentials, service role keys, private certificates, production databases.

---

## 4. Coding, Worktree & Local Preview Workflow (開發與隔離工作流)

1. **防微操與全站驗證**：跨檔案字串替換優先用 `scripts/fast-replace.sh` 或 Shell 批次指令；提交前必跑 `./scripts/check-brand.sh`。
2. **Git Worktree 隔離（主目錄鎖定 `main`）**：嚴禁在主工作目錄 `git checkout -b` 切換分支。修改任務一律從最新 `origin/main` 建立獨立 worktree：
   ```bash
   git fetch origin main
   git worktree add ../sunpochin-worktrees/<worktree-name> -b <branch-name> origin/main
   ```
   PR 開立（或例行快速通道 `--merge`）後，執行 `git worktree remove ../sunpochin-worktrees/<worktree-name>` 與 `git worktree prune` 清理。
3. **本地即時預覽（按風險分級）**：僅在「大幅改版 CSS、調整 RWD 手機排版或改動全站共用樣式」時，才需於當前 worktree 執行 `./scripts/preview.sh` 啟動獨立動態 Port（`4173+`）預覽並在回報附上 `### Preview` 網址；其餘已通過自動化檢查的低風險靜態內容更新，可依例行快速通道直接 Merge PR 上線。

---

## 5. Task Completion Report (任務完成回報規範)

When finishing implementation or git-related work, end the final response with:

### Done
- Bulleted list of key changes made.

### Validation
- Tests/linters/checks executed and pass/fail results (e.g. `./scripts/check-brand.sh ✅`).

### Git
- **Branch**: `<branch-name>`
- **Commit**: `<short-sha>`
- **PR**: `<URL from gh pr view --json url --jq '.url'>`

### Preview
- **Localhost URL**: `http://127.0.0.1:<port>/<path>` (required for visual/page/content changes; state worktree path and `./scripts/preview.sh`).

---

## 6. Domain Sub-Rules Index (領域子規範按需載入索引)

為避免無關規範佔用 Context 導致注意力稀釋或規則錯亂，領域細節已拆分為以下子檔案。**僅在執行對應任務時才讀取所需檔案**：

| 任務類型 | 觸發關鍵字 / 目標路徑 | 必須讀取的子規範 |
| :--- | :--- | :--- |
| **播歌紀錄、知識文章、內容分流** | `/life/playlist.html`、`/life/knowledge/`、Tally、Spotify、DJ 稱謂規範 | [`docs/ai/music-and-content.md`](docs/ai/music-and-content.md) |
| **IG 短影片與輪播圖卡** | IG Reel (`.mp4`)、IG Carousel (`01.png`~`08.png`)、貼文 Caption、Comment-to-DM CTA | [`docs/ai/ig-media-production.md`](docs/ai/ig-media-production.md) |
| **前端效能與 YouTube 嵌入** | HTML/CSS/JS、`<iframe>`、YouTube 嵌入、`/svetlana/` 或知識頁播放器 | [`docs/ai/frontend-performance.md`](docs/ai/frontend-performance.md) |
| **Salsa 字彙表與分類（On2 / On1）** | `/salsa/`、`salsa/moves.json`、Footwork / Partnerwork 百式 | [`docs/ai/salsa-glossary.md`](docs/ai/salsa-glossary.md) |

---

## 7. Multi-Agent Thin Adapters (多工具轉接器架構)

本專案採 **Single Source of Truth + Thin Adapters** 架構，各平台轉接器僅保留工具專屬角色與索引指標，嚴禁重複複製本憲法：
* **Antigravity (AGY)**：[`GEMINI.md`](GEMINI.md) + `AGENTS.md`
* **Claude Code**：[`CLAUDE.md`](CLAUDE.md) → `AGENTS.md`
* **GPT / Codex / Copilot**：原生讀取 `AGENTS.md`，並於 [`.github/copilot-instructions.md`](.github/copilot-instructions.md) 提供精簡轉接。

---

## 8. SEO & AIEO 全站公開索引憲法 (Public Search & AI Indexing)

* **公開頁面一律允許搜尋與 AI 索引**：
  - 全站所有公開作品集、履歷與內容頁面（包含 `/work/`、`/`、`/dance/`、`/salsa/`、`/svetlana/`、`/family-health-note/`、`/care-translate/`）**必須維持可被搜尋引擎與 AI 爬蟲索引**，嚴禁擅自加上 `noindex` 或 `nofollow`（僅 `robots.txt` 排除之 `_template.html` 範本頁為例外）。
  - 公開入口頁與文章頁應維持完整的 `<link rel="canonical">`、Open Graph 與 Schema.org JSON-LD（`Person`、`ProfilePage`、`Article`、`BreadcrumbList`、`FAQPage`、`SoftwareApplication` 等），並於新增或更新公開頁面時同步 `sitemap.xml` 與 `llms.txt`。

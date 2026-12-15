# GPT / Codex / GitHub Copilot Adapter

> **Rule Architecture**: `AGENTS.md` is the Single Source of Truth (OpenAI Codex reads `AGENTS.md` natively; GitHub Copilot & ChatGPT workflows use this adapter). Do NOT duplicate rules here.

1. **Always obey [`AGENTS.md`](AGENTS.md)** — including the 4-step Prime Directive (ELI5 explanation in Traditional Chinese, Traditional Chinese why-not-what code comments, `TECHNICAL.md` updates for architectural changes, and Worktree + auto-PR workflow).
2. **On-Demand Context Loading (防止 Context 錯亂)**:
   - Only read the relevant domain file under `docs/ai/` when needed:
     - Music / Playlist / Knowledge articles → [`docs/ai/music-and-content.md`](docs/ai/music-and-content.md)
     - IG Reel / IG Carousel / Caption CTA → [`docs/ai/ig-media-production.md`](docs/ai/ig-media-production.md)
     - Frontend / YouTube Lite Embed → [`docs/ai/frontend-performance.md`](docs/ai/frontend-performance.md)
3. **GPT / Codex Workflow Notes**:
   - Keep edits strictly scoped to the task; run `./scripts/check-brand.sh` before committing.
   - Never push directly to `main`; use `../sunpochin-worktrees/<name>` and open a non-draft PR via `gh pr create`.

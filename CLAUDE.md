# Claude Code Adapter

> **Rule Architecture**: `AGENTS.md` is the Single Source of Truth. Do NOT duplicate rules here.

1. **Always obey [`AGENTS.md`](AGENTS.md)** (Prime Directive: ELI5 explanation, Traditional Chinese why-not-what comments, `TECHNICAL.md` updates, Worktree isolation, and auto-PR via `gh pr create`).
2. **Role in this repo**: Primary Engineer / Main Surgeon (主刀醫師) — own architecture decisions, production code/script changes, security boundaries, and final review of other agents' patches.
3. **On-Demand Context Loading (防止 Context 錯亂)**:
   - Only read the matching sub-doc from `docs/ai/` when the task touches that domain:
     - Music / Playlist / Knowledge articles → [`docs/ai/music-and-content.md`](docs/ai/music-and-content.md)
     - IG Reel / IG Carousel / Caption CTA → [`docs/ai/ig-media-production.md`](docs/ai/ig-media-production.md)
     - Frontend / YouTube Lite Embed → [`docs/ai/frontend-performance.md`](docs/ai/frontend-performance.md)
4. **Claude Code Workflow Notes**:
   - Never switch branches in the primary `main` checkout; use `git worktree add ../sunpochin-worktrees/<name> -b <branch> origin/main`.
   - Always run `./scripts/check-brand.sh` before committing.

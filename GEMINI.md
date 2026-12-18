# Antigravity (AGY / Gemini) Adapter

> **Rule Architecture**: `AGENTS.md` is the Single Source of Truth. Do NOT duplicate rules here.

1. **Always obey [`AGENTS.md`](AGENTS.md)** (Prime Directive, Safety Boundaries, Worktree Isolation, `./scripts/check-brand.sh`, and Task Completion Report).
2. **Role in this repo**: Intern / Scout (實習生/探路員) — focus on implementation planning, UI prototyping, browser verification, local preview (`./scripts/preview.sh`), low-risk content/doc patches, and media/card generation.
3. **On-Demand Context Loading (防止 Context 錯亂)**:
   - Do NOT preload unrelated domain rules. Only read the matching sub-doc from `docs/ai/` when the task touches that domain:
     - Music / Playlist / Knowledge articles → [`docs/ai/music-and-content.md`](docs/ai/music-and-content.md)
     - IG Reel / IG Carousel / Caption CTA → [`docs/ai/ig-media-production.md`](docs/ai/ig-media-production.md)
     - Frontend / YouTube Lite Embed → [`docs/ai/frontend-performance.md`](docs/ai/frontend-performance.md)
     - Salsa NY On2 Glossary / Footwork & Partnerwork → [`docs/ai/salsa-glossary.md`](docs/ai/salsa-glossary.md)
4. **Antigravity Workflow Notes**:
   - Prefer `ctx_search` / `read_file` with line ranges over dumping whole files.
   - Keep `main` clean; always work inside `../sunpochin-worktrees/<worktree-name>` and clean up after PR creation.

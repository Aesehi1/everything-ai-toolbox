# Everything AI — The Internet's AI Toolbox

A goal-first catalog of real AI resources. Search by the outcome you want, then open the original source.

## Run locally

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Production:

```bash
npm run build
npm start
```

## Search

Search works without a paid API. Every item is tagged with goals, categories, resource type, use cases, and keywords. The matcher expands synonyms (`inbox` → `gmail`, `writing` → `humanize`, `game` → `godot`) and goal phrases such as “make my writing sound less like AI”, “build a game with AI”, and “make my site look less generic”.

Optional re-rank: set `OPENAI_API_KEY` or `XAI_API_KEY` and `POST /api/rerank` with `{ "query": "..." }`. If no key is present, the route returns the local ranking.

## Catalog

Structured data lives in `data/catalog.json`. Schema notes are in `data/SCHEMA.md`.

The catalog merges:

- `data/seed-catalog.json`, the earlier 316-item snapshot
- `data/x-pull-2026-12-27.json`, the 2026-12-27 X pull
- verified curated fills for thin categories

Rebuild:

```bash
npm run catalog:build
```

Refresh GitHub stars, then rebuild:

```bash
npm run catalog:refresh
```

`scripts/refresh_catalog.py` reads star counts from [ungh.cc](https://ungh.cc) and writes `data/stars-cache.json`. It also scans public awesome-list READMEs and writes GitHub links that are not yet in the catalog to `data/awesome-candidates.json`. Review a candidate and add it to `scripts/build_catalog.py` before it appears on the site. X view counts come from the dated export and are not fetched live. To update them, replace `data/x-pull-2026-12-27.json` and rebuild.

Roundup posts do not give their full view count to every resource they list. Trending uses the split views, likes, posts from the last four weeks, and GitHub stars.

## What is in the catalog

Twenty categories: Claude Skills, ChatGPT prompts, Codex skills, MCP servers, AI agents, n8n workflows, Automation templates, AI cheat sheets, Open-source AI tools, Design, Removing AI slop, Gaming, Vibe coding and app builders, Image, video, and voice generation, Marketing and growth, Research and data, Browser and computer-use agents, Local and private AI, Memory, context, and RAG, and Security and evals.

Every category can hold skills, MCP servers, prompts, rules files, agents, workflows, cheat sheets, and tools. Each category page has type filters.

Every item links to a public source. Prompt text from prompts.chat is CC0 and attributed. Other items are summarized and linked, not copied in full. Curated items are marked separately from items trending on X.

## Hosting

The app is a Next.js site with a JSON catalog checked into the repo. Permanent hosting needs a Node host that can run `next build` and `next start`, or any platform that supports Next.js. Favorites are stored in the visitor's browser, so no database is required. Do not rely on local disk for saved data on ephemeral hosts.

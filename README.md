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

Search works without a paid API. Every item is tagged with goals, use cases, and keywords. The matcher expands synonyms (`inbox` → `gmail`, `summarize` → `digest`) and allows one-character typos on longer words.

Optional re-rank: set `OPENAI_API_KEY` or `XAI_API_KEY` and `POST /api/rerank` with `{ "query": "..." }`. If no key is present, the route returns the local ranking.

## Catalog

Structured data lives in `data/catalog.json`. Schema notes are in `data/SCHEMA.md`.

Rebuild from the seed lists and the CC0 prompts.chat CSV:

```bash
npm run catalog:build
```

Refresh GitHub stars, then rebuild:

```bash
npm run catalog:refresh
```

`scripts/refresh_catalog.py` reads star counts from [ungh.cc](https://ungh.cc) and writes `data/stars-cache.json`. It also scans public awesome-list READMEs and writes GitHub links that are not yet in the catalog to `data/awesome-candidates.json`. Review a candidate and add it to `scripts/build_catalog.py` before it appears on the site. X view counts come from a dated export and are not fetched live. To update them, replace the X snapshot fields and rebuild.

## What is in the catalog

Nine categories: Claude Skills, ChatGPT prompts, Codex skills, MCP servers, AI agents, n8n workflows, Automation templates, AI cheat sheets, and Open-source AI tools.

Every item links to a public source. Prompt text from prompts.chat is CC0 and attributed. Other items are summarized and linked, not copied in full.

## Hosting

The app is a Next.js site with a JSON catalog checked into the repo. Permanent hosting needs a Node host that can run `next build` and `next start`, or any platform that supports Next.js. Favorites are stored in the visitor's browser, so no database is required. Do not rely on local disk for saved data on ephemeral hosts.

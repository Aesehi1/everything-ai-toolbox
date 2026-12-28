# Phase 1 candidate counts

These files are count-only harvest output. The site does not read them. `data/catalog.json` is unchanged.

- `counts.json` — raw, filtered, and deduped counts for n8n, Hugging Face, and prompts.chat.
- `github-raw.json` — GitHub `owner/repo` candidates with source lists/topics and a category guess. No stars or other enrichment.
- `n8n-candidates.json`, `hf-spaces-candidates.json`, `hf-models-candidates.json`, `prompt-candidates.json` — non-GitHub rows that passed the strict filters and dedupe.

GitHub strict filtering waits on an enriched metadata file. Topic harvest on this branch may still be incomplete; `github-raw.json` records the snapshot status.

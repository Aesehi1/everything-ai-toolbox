# Everything AI — reviewer notes

This README is written for an AI reviewer, such as ChatGPT. It describes what the directory contains, where the data lives, which quality rules were used, and what kind of review is useful. Do not treat marketing copy on the site as a second source of truth. The files below are the source of truth.

Everything AI is a directory of public AI tools. Each entry links to a public source: a GitHub repository, an n8n workflow, a Hugging Face Space or model, a prompts.chat prompt, official docs, or the X post where the tool was shared. The site is a Next.js app. It does not call a paid model API for search.

The live directory has **10,212** entries:

| Tier | Count |
| --- | ---: |
| Loved on X | 1,633 |
| The Library | 8,579 |
| Total | 10,212 |

Library sources:

| Source | Count |
| --- | ---: |
| GitHub | 3,917 |
| n8n | 2,479 |
| Hugging Face | 1,515 |
| prompts.chat | 668 |

`data/catalog.json` is unchanged by the Library build. Library rows live in `data/library.json`. The combined search file is `data/search-index.json`.

## Two tiers

### Loved on X

Loved on X is the existing catalog of 1,633 items in `data/catalog.json`. These are tools that showed up in X posts, plus a smaller curated set. Of the 1,633 items, 1,430 have `origin` `trending-on-x` and 203 have `origin` `curated`.

Ranking on the home page and `/loved`:

- Sort by `popularity.xViews`, then `popularity.xLikes`, then name.
- `xViews` and `xLikes` are weighted. When a roundup post names several tools, that post's views are split across the tools it names. `xViewsRaw` is the sum before that split.
- News and articles stay out of the top-tools ranking. A catalog item is treated as news or an article when its slug ends in `-article`, or its name ends in article, newsletter, or roundup, or its name contains the word news or newsletter.
- The X snapshot date is `2026-12-27`. The catalog date is `2026-12-28`. View counts are a recorded snapshot. They are not fetched live.

Trending, used on some older lists, blends weighted views, likes, posts from the last four weeks, and GitHub stars. See `trendScore` in `lib/catalog.ts`.

### The Library

The Library is the wider set added after the catalog. It is not ranked by X views. Each Library row has a `rankScore`:

```text
log10(stars or likes or views + 1) * 10
+ a recency bonus of max(0, 8 - days_since_update / 20)
```

The build date used for recency is 2026-12-29. Home page Library highlights exclude n8n workflows so templates do not dominate that block. `/library` also lists non-n8n Library rows. n8n workflows have their own section.

Library inputs before the final dedupe and spot-check:

| Input file | Rows used |
| --- | ---: |
| `data/candidates/github-library-pass.json` | 3,982 |
| `data/candidates/n8n-candidates.json` | 2,479 |
| `data/candidates/hf-spaces-candidates.json` | 1,170 |
| `data/candidates/hf-models-candidates.json` | 394 |
| `data/candidates/prompt-candidates.json` | 668 |

An earlier GitHub count summary said 3,998 passing repos. The file actually used on this branch contains 3,982. Use the file, not that earlier summary.

## Sections

Section slugs are defined in `lib/types.ts`. A catalog item can belong to more than one section through `categories`. A Library item has one `section`.

Combined counts below include catalog membership plus Library rows. A catalog item counted in two sections is counted in both.

| Slug | Name | Combined count |
| --- | --- | ---: |
| `n8n-workflows` | n8n Workflows | 2,550 |
| `mcp-servers` | MCP servers | 1,543 |
| `ai-agents` | AI agents | 1,186 |
| `image-video-voice` | Image, video, and voice generation | 1,092 |
| `open-source-ai-tools` | Open-source AI tools | 958 |
| `claude-skills` | Claude Skills | 742 |
| `models` | Models | 698 |
| `vibe-coding` | Vibe coding and app builders | 527 |
| `codex-skills` | Codex skills | 315 |
| `chatgpt-prompts` | ChatGPT prompts | 312 |
| `memory-rag` | Memory, context, and RAG | 297 |
| `design` | Design | 296 |
| `research-data` | Research and data | 250 |
| `gaming` | Gaming | 197 |
| `automation-templates` | Automation templates | 194 |
| `marketing-growth` | Marketing and growth | 108 |
| `browser-agents` | Browser and computer-use agents | 80 |
| `removing-ai-slop` | Removing AI slop | 78 |
| `security-evals` | Security and evals | 78 |
| `ai-cheat-sheets` | AI cheat sheets | 73 |
| `local-private-ai` | Local and private AI | 52 |

`models` and `n8n-workflows` are the sections added or separated for the Library. Models holds Hugging Face models and GitHub model or LLM tooling. n8n workflows stay in their own section so they do not flood search. In global search, n8n hits are ranked below other matches of similar relevance and grouped under `n8n workflows (N)`, unless the query itself mentions n8n.

## Where the data lives

| Path | What it is |
| --- | --- |
| `data/catalog.json` | Loved on X catalog. 1,633 items. Schema version 2. |
| `data/SCHEMA.md` | Older catalog schema notes. The Models section was added later; use `lib/types.ts` for the current section list. |
| `data/library.json` | Library tier. 8,579 items. Built 2026-12-29. |
| `data/search-index.json` | Compact search index of catalog plus Library. 10,212 rows. Searched on the server. |
| `data/library-build-report.json` | Counts, every drop, and every section relabel from the Library build. |
| `data/candidates/github-library-pass.json` | 3,982 GitHub repos that passed the quality gates, before the later spot-check. |
| `data/candidates/n8n-candidates.json` | n8n workflows that passed the strict filter. |
| `data/candidates/hf-spaces-candidates.json` | Hugging Face Spaces that passed the strict filter. |
| `data/candidates/hf-models-candidates.json` | Hugging Face models that passed the strict filter. |
| `data/candidates/prompt-candidates.json` | prompts.chat prompts that passed the strict filter. |
| `data/candidates/counts.json` | Phase 1 harvest counts and filter thresholds. |
| `data/candidates/github-raw.json` | Earlier raw GitHub candidate list. Not the quality-pass set. |
| `data/x-pull-2026-12-27.json` | First X pull used to build the catalog. |
| `data/x-pull-recent-2026-12-27.json` | Later X pull covering 2026-12-13 through 2026-12-27. |
| `scripts/build_library.py` | Builds `data/library.json`, `data/search-index.json`, and `data/library-build-report.json`. Does not modify `data/catalog.json`. |
| `lib/types.ts` | TypeScript types for catalog items, Library items, and sections. |

### Catalog record (`data/catalog.json`)

Top level:

- `name`, `generatedAt`, `xDataGatheredAt`, `verifiedAt`, `schemaVersion`
- `counts`: catalog membership count per section slug
- `items`: array of catalog items

Each item:

| Field | Meaning |
| --- | --- |
| `slug` | URL id, used at `/items/<slug>` |
| `name` | Display name |
| `category` | Primary section slug |
| `categories` | Every section the item belongs to |
| `resourceType` | Skill, Prompt, MCP server, Agent, Workflow, Template, Cheat sheet, Rules file, Design resource, Tool, Plugin, or Benchmark |
| `origin` | `trending-on-x` or `curated` |
| `summary` | Short description |
| `whoItsFor` | Audience |
| `howTo` | Steps |
| `copyLabel`, `copyText` | Copy-ready text or source URL |
| `sourceUrl`, `sourceLabel` | Public source |
| `goals` | Coding, Marketing, Sales, Research, Content, Productivity, Data, Design, Personal |
| `keywords`, `useCases` | Search tags |
| `sourcePosts` | X posts: `url`, `author`, `created_at`, `views`, `likes`, `reposts` |
| `popularity.githubStars` | Star snapshot |
| `popularity.githubRepo` | `owner/repo` when known |
| `popularity.xViews` | Weighted X views |
| `popularity.xViewsRaw` | Views before the roundup split |
| `popularity.xLikes` | Weighted X likes |
| `popularity.xPostUrl` | Best source post |
| `popularity.xGatheredAt` | X snapshot date |
| `popularity.trendScore` | Trending blend |
| `popularity.latestPostAt` | Latest attached post date |
| `licenseNote` | Attribution note |
| `added`, `updated` | Catalog dates |
| `firstSeen` | Earliest known post date |
| `isNew` | First seen on or after 2026-12-21 |
| `verified_at` | Verification date |
| `stale` | Marked stale during verification |
| `sources` | Extra source list. Currently empty on catalog rows. |

### Library record (`data/library.json`)

Top level: `generatedAt`, `items`.

Each item:

| Field | Meaning |
| --- | --- |
| `slug` | URL id, used at `/items/<slug>` |
| `name` | Display name |
| `description` | One-line description taken from the source and shortened. Not a newly invented feature list. |
| `source` | `github`, `n8n`, `huggingface`, or `prompts.chat` |
| `tier` | Always `library` |
| `section` | One section slug |
| `stars` | GitHub stars, otherwise null |
| `likes` | Hugging Face likes or prompt votes, otherwise null |
| `views` | n8n views, or prompt views, otherwise null |
| `lastUpdated` | `YYYY-MM-DD` |
| `license` | License when known |
| `language` | GitHub language when known |
| `url` | Public source URL |
| `githubRepo` | `owner/repo` for GitHub rows |
| `previewImage` | `https://opengraph.githubassets.com/1/<owner>/<repo>` for GitHub rows |
| `contributors` | Contributors observed on the default branch, when known |
| `rankScore` | Library ranking score |

### Search index record (`data/search-index.json`)

Each row: `slug`, `name`, `description`, `section`, `source`, `tier`, `keywords`, `stars`, `views`. Catalog rows use `source` `x` and `tier` `loved-on-x`.

## Quality rules used

### Loved on X

The catalog was built from dated X pulls and then verified. Items need a public source URL. Metrics come from the recorded snapshot. News and articles can remain in the catalog, but they are excluded from the top-tools ranking. Roundup view counts are split across the tools a post names.

### GitHub

The Library GitHub set started from repos that were not already in the catalog, had an AI signal, and had at least 500 stars. A repo then had to pass all of these gates:

- 500 or more stars
- last push on or after 2026-06-28
- not archived
- a README that describes install, setup, or usage
- a license
- at least 2 contributors
- a real tool, not a course, tutorial, book, interview guide, roadmap, awesome list, paper list, or prompt dump
- safe: offensive pentest or exploit repos, deepfake or face-swap repos, leaked prompts or source, and spam or shared-account repos were excluded

The passing file on this branch has 3,982 repos. Every one of those rows has at least 500 stars and a push date on or after 2026-06-28. The file does not store a fork flag. The earlier quality-pass summary said forks were not a separate gate in that pass, and that 14 archived or forked repos were still in the then-passing set. Treat fork status as something to re-check. Do not assume every Library GitHub row was proven to be a non-fork.

After that pass, `scripts/build_library.py` applied a further spot-check. It dropped general non-AI software, a course, a checklist, crypto trading bots and a crypto wallet, and one repo whose description said it was archived. It also deduped against the catalog and the other Library sources by URL, GitHub `owner/repo`, and near-identical names.

### n8n, Hugging Face, and prompts.chat

These strict filters are recorded in `data/candidates/counts.json`.

n8n:

- free workflows only
- description at least 80 characters
- at least 3 nodes
- created on or after 2025-12-28, or at least 50 total views
- strict views floor of 50
- near-duplicate names collapsed, keeping the highest views
- crypto, NSFW or deepfake, and offensive workflows dropped
- 2,479 remained after catalog dedupe

Hugging Face Spaces:

- discovery floor of 10 likes, strict floor of 50 likes
- `lastModified` on or after 2025-12-28
- a title, description, or README
- NSFW, deepfake, and uncensored Spaces dropped
- 1,170 remained after catalog and cross-source dedupe

Hugging Face models:

- discovery floor of 50 likes, strict floor of 500 likes
- `lastModified` on or after 2025-12-28
- gated models dropped
- quantized variants of the same family collapsed
- a README required
- NSFW, deepfake, and uncensored models dropped
- 394 remained after catalog and cross-source dedupe

prompts.chat:

- updated on or after 2025-12-28
- description at least 40 characters
- content preview at least 80 characters
- `voteCount` at least 1, or featured
- 668 remained after catalog and cross-source dedupe

Other prompt libraries were not added. The ai-boost awesome-prompts CSV mostly overlapped prompts.chat, and the unique leftovers did not have resolving per-prompt URLs. Leaked-prompt repositories were excluded. The Anthropic prompt library URL no longer serves a prompt catalog.

## What was excluded later, and why

The Library build dropped 114 rows after the source filters. The full list is in `data/library-build-report.json`.

- 49 Hugging Face rows whose names were near-identical to an item already kept.
- 1 GitHub row, `cloudflare/mcp`, whose name was near-identical to a catalog item.
- 64 GitHub rows that had passed the earlier gates but were not kept. Reasons include general non-AI software, a course, a checklist, interview notes, a personal config repo, crypto trading bots, a crypto wallet, and tools whose only AI signal was a stuffed topic or an owner name. Examples: `ai/nanoid`, `paperless-ngx/paperless-ngx`, `tw93/Pake`, `DuarteSantos8/openGym`, `vercel/turborepo`, `apache/camel`, `thedaviddias/Front-End-Checklist`.

n8n and prompts.chat lost no rows in that later build. The 2,479 n8n workflows and 668 prompts are the Phase 1 strict sets.

24 section labels were corrected after a spot-check. Monitoring apps such as `ruvnet/RuView`, `koala73/worldmonitor`, and `netdata/netdata` were moved out of MCP servers. Model tooling such as `huggingface/peft` and `openvinotoolkit/openvino` was moved into Models. A resume builder and a database diagram editor were moved out of MCP servers. The relabel list is in the same report.

Some Library descriptions are still the source's own wording, including non-English text and leftover hype. Do not invent features that the source does not state.

## How to help

Please review the directory and look for:

1. Missing popular or high-quality AI tools that meet the rules above and are not already present under the same URL, GitHub `owner/repo`, or a near-identical name.
2. Wrong sections, including monitoring apps, general developer tools, or model libraries filed under MCP servers or image/video/voice.
3. Duplicates across Loved on X and the Library, or across GitHub, Hugging Face, n8n, and prompts.chat.
4. Dead links, archived repos, forks presented as original projects, and pages that no longer describe the listed tool.
5. Descriptions that claim features the source does not support.

Return proposed additions as a CSV with this header and one row per tool:

```csv
name,url,section,source,why
```

- `section` must be one of the slugs in the sections table.
- `source` must be `x`, `github`, `n8n`, `huggingface`, or `prompts.chat`.
- `why` should say why the tool is missing and which quality rule it meets.
- Do not include tools that fail the quality rules, even if they are popular.
- List suspected duplicates, wrong sections, and dead links separately from the additions CSV. For those, give the current `slug`, the URL, and the problem.

## Run the site locally

Node.js 20 or newer is enough. From the repository root:

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Production build:

```bash
npm run build
npm start
```

The production build prerenders the catalog and Library item pages, so it takes several minutes.

Rebuild the Library files after changing candidates or `scripts/build_library.py`:

```bash
python3 scripts/build_library.py
```

That command rewrites `data/library.json`, `data/search-index.json`, and `data/library-build-report.json`. It does not rewrite `data/catalog.json`.

Saved items stay in the visitor's browser. No database is required.

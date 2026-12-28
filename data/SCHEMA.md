# Catalog schema

`data/catalog.json` is the source of truth for the site. Schema version 2.

## Top level

- `name`, `generatedAt`, `xDataGatheredAt`, `schemaVersion`
- `counts`: item count per category slug, including `also` membership
- `items`: array of catalog items

## Categories

`claude-skills`, `chatgpt-prompts`, `codex-skills`, `mcp-servers`, `ai-agents`, `n8n-workflows`, `automation-templates`, `ai-cheat-sheets`, `open-source-ai-tools`, `design`, `removing-ai-slop`, `gaming`, `vibe-coding`, `image-video-voice`, `marketing-growth`, `research-data`, `browser-agents`, `local-private-ai`, `memory-rag`, `security-evals`.

An item has one primary `category` and a `categories` array. It appears in every listed category. Any category can hold any resource type.

## Item

| Field | Meaning |
| --- | --- |
| `slug` | Stable URL id |
| `name` | Display name |
| `category` | Primary category slug |
| `categories` | Every category the item belongs to |
| `resourceType` | Skill, Prompt, MCP server, Agent, Workflow, Template, Cheat sheet, Rules file, Design resource, Tool, Plugin, or Benchmark |
| `origin` | `trending-on-x` or `curated` |
| `summary` | Short summary from the source, the repo README, or the GitHub description |
| `whoItsFor` | Audience |
| `howTo` | Steps |
| `copyLabel` / `copyText` | Copy-ready prompt, command, config, or source URL |
| `sourceUrl` / `sourceLabel` | Original public source |
| `goals` | Coding, Marketing, Sales, Research, Content, Productivity, Data, Design, Personal |
| `keywords` / `useCases` | Search tags |
| `sourcePosts` | X posts attached to the item: url, author, created_at, views, likes, reposts |
| `popularity.githubStars` | Snapshot from ungh.cc |
| `popularity.xViews` | Views after roundup posts are split across the resources they name |
| `popularity.xViewsRaw` | Sum of source-post views before that split |
| `popularity.xLikes` | Likes after the same split |
| `popularity.trendScore` | Blend of weighted views, likes, last-four-weeks views, and GitHub stars |
| `popularity.xPostUrl` | Best dedicated post when one exists, otherwise the highest-view source post |
| `popularity.gatheredAt` / `xGatheredAt` | Catalog date and X snapshot date |
| `licenseNote` | Attribution and reuse note |

Do not add an item unless `sourceUrl` resolves and the metrics come from a recorded snapshot. Do not invent views, likes, or stars.

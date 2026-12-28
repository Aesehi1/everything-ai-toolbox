# Catalog schema

`data/catalog.json` is the source of truth for the site.

## Top level

- `name`, `generatedAt`, `xDataGatheredAt`, `schemaVersion`
- `counts`: item count per category slug
- `items`: array of catalog items

## Item

| Field | Meaning |
| --- | --- |
| `slug` | Stable URL id |
| `name` | Display name |
| `category` | One of the nine category slugs |
| `summary` | Short original summary |
| `whoItsFor` | Audience |
| `howTo` | Steps |
| `copyLabel` / `copyText` | Copy-ready prompt, command, config, or source URL |
| `sourceUrl` / `sourceLabel` | Original public source |
| `goals` | Coding, Marketing, Sales, Research, Content, Productivity, Data, Design, Personal |
| `keywords` / `useCases` | Search tags |
| `popularity.githubStars` | Snapshot from ungh.cc |
| `popularity.xViews` / `xLikes` / `xPostUrl` | Snapshot from the X export |
| `popularity.gatheredAt` / `xGatheredAt` | Date the snapshot was taken |
| `licenseNote` | Attribution and reuse note |

Do not add an item unless `sourceUrl` resolves and the metrics come from a recorded snapshot.

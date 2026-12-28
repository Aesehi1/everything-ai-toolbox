# Everything AI: recent X pull (2026-12-27)

## Method

- Read-only X search (search_posts_all). Nothing was posted.
- Window: start_time 2026-12-13T00:00:00Z (last two weeks), plus an extra pass from 2026-12-22T00:00:00Z (last five days). Both relevancy and recency sorts were used. Retweets and replies excluded.
- Queries targeted skills, MCP servers, agents, repos, prompt packs, workflows and tools, including launch wording (released, launched, introducing, open sourced, new).
- Long posts were read from note_tweet when a later copy of the same post included it. GitHub links came from expanded URLs or github.com text.
- Deduped against x-pull-2026-12-27.json by GitHub repo (plus a few known owner renames such as all-hands-ai/openhands) and by named non-GitHub items. status is new or updated.
- total_views and total_likes are sums over the recent source posts only, not the previous catalog totals. first_seen is the earliest source-post date known for the item (previous source posts included for updated items). For new items this is the earliest recent post seen, not a verified launch date.
- Roundup posts give their full views to each linked repo. Truncated GitHub links and leaked-prompt bait were dropped.

## Calls

- Saved recent search responses: 257, including 1 exploratory call and 65 second pages. This is within the ~300 call budget.
- Post rows returned: 5951.
- Raw responses: /workspace/everything-ai/recent/raw/

## New vs updated by primary category

| Category | New | Updated |
|---|---:|---:|
| Claude Skills | 34 | 20 |
| ChatGPT prompts | 5 | 1 |
| Codex skills | 12 | 18 |
| MCP servers | 26 | 20 |
| AI agents | 50 | 29 |
| n8n workflows | 10 | 3 |
| Automation templates | 3 | 20 |
| AI cheat sheets | 1 | 1 |
| Open-source AI tools | 13 | 1 |
| Design | 48 | 33 |
| Removing AI slop | 9 | 10 |
| Gaming | 104 | 32 |
| Vibe coding and app builders | 41 | 50 |
| Image, video, and voice generation | 82 | 46 |
| Marketing and growth | 28 | 16 |
| Research and data | 27 | 30 |
| Browser and computer-use agents | 28 | 15 |
| Local and private AI | 5 | 5 |
| Memory, context, and RAG | 33 | 35 |
| Security and evals | 35 | 14 |
| **Total** | **594** | **399** |

## Top 15 new items by recent views

| # | Item | Category | Views | Likes | Link |
|---|---|---|---:|---:|---|
| 1 | Motion design skill for AI UI animations (heyyashd) | Removing AI slop | 655,869 | 5,894 | https://heyyashd-skills.pages.dev |
| 2 | postprocessing | Gaming | 334,943 | 3,018 | https://github.com/pmndrs/postprocessing |
| 3 | rapier.js | Gaming | 333,767 | 3,009 | https://github.com/dimforge/rapier.js |
| 4 | omega | AI agents | 256,505 | 328 | https://github.com/future-agi/omega |
| 5 | drei | Gaming | 249,663 | 2,258 | https://github.com/pmndrs/drei |
| 6 | three-mesh-bvh | Gaming | 226,926 | 1,947 | https://github.com/gkjohnson/three-mesh-bvh |
| 7 | cinecode | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/sarpstar/cinecode |
| 8 | every-frame-is-code | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/kiselas/every-frame-is-code |
| 9 | marketing-videos | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/sub-level/marketing-videos |
| 10 | cinematic-video-skill | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/mylxsw/cinematic-video-skill |
| 11 | video-motion-craft | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/vibegameengine/video-motion-craft |
| 12 | motion-lab | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/berlinify/motion-lab |
| 13 | escapement | Image, video, and voice generation | 162,050 | 1,502 | https://github.com/leonxlnx/escapement |
| 14 | Free Codex skill for Blender anime character modeling | Gaming | 158,949 | 1,141 | https://x.com/dycwjb5992363/status/2133472721027916073 |
| 15 | gsap | Image, video, and voice generation | 155,910 | 1,380 | https://github.com/greensock/gsap |

## Notes

- AI cheat sheets, ChatGPT prompts, Automation templates and Local and private AI had few new distinct resources in this window.
- Many new Gaming and video items come from large repo roundups, so their view totals reflect those list posts.
- Some new items are established libraries that were simply absent from the previous catalog, not necessarily launched in the last two weeks.
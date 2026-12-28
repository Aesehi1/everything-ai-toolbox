#!/usr/bin/env python3
"""Finish the 2026-12-28 catalog verification: descriptions, additions, rescoring."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog.json"
REPORT = ROOT / "data" / "verification-report-2026-12-28.json"
VERIFIED = "2026-12-28"
RECENT_FROM = datetime(2026, 11, 29)

FIXES = {
    "retrieval-based-voice-conversion-webui": {
        "summary": "A voice timbre conversion and voice changer with a training WebUI and a real-time conversion GUI.",
    },
    "gemini-api-cli": {
        "summary": "A stateless CLI that lets coding agents, scripts, and CI call the Gemini API for text, images, video, speech, and managed agents.",
        "copyText": "curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh | bash",
        "copyLabel": "Install command",
    },
    "repomix": {
        "summary": "Packs an entire repository into a single AI-friendly file for coding agents and chat models.",
    },
    "zep": {
        "name": "Zep examples",
        "summary": "Example agents, harnesses, and framework integrations for Zep Cloud. The open-source temporal knowledge graph is Graphiti.",
    },
    "higgsfield-ai-cli": {
        "summary": "Terminal CLI for generating images, video, 3D assets, and audio with Higgsfield models.",
    },
    "storybook": {
        "summary": "Frontend workshop for building, testing, and documenting UI components in isolation, with skills and an MCP addon for coding agents.",
        "resourceType": "Tool",
    },
    "floating-ui": {
        "summary": "Library for positioning tooltips, popovers, dropdowns, and other floating elements so they stay anchored and in view.",
        "resourceType": "Tool",
    },
    "sonner": {
        "summary": "Opinionated toast notification component for React.",
        "resourceType": "Tool",
    },
    "deep-research": {
        "name": "Open Deep Research",
        "summary": "Iterative research agent that searches, scrapes, and writes a sourced markdown report, with configurable breadth and depth.",
    },
    "claude-context": {
        "summary": "MCP server that adds semantic code search so Claude Code and other coding agents can retrieve context from a whole codebase.",
    },
    "opencompass": {
        "summary": "One-stop evaluation platform for large language and vision-language models, covering 100+ datasets and common inference backends.",
    },
    "motion-canvas": {
        "summary": "TypeScript library and editor for informative vector animations that can be synchronized with a voice-over.",
        "resourceType": "Tool",
    },
    "gltf-transform": {
        "name": "glTF Transform",
        "summary": "JavaScript SDK and CLI for reading, editing, compressing, and writing glTF 2.0 3D models.",
        "resourceType": "Tool",
    },
    "autopilot": {
        "name": "Aura Autopilot",
        "summary": "Game playtesting system that learns a project, explores levels, and plays Unreal, Unity, Godot, or Roblox builds. Claude Code and Codex can drive it through an MCP server.",
        "resourceType": "Tool",
        "whoItsFor": "Game developers who want an agent to explore, test, and verify a playable build.",
        "howTo": [
            "Download the Autopilot build for your engine from tryaura.dev/autopilot and add it to the project.",
            "Finish onboarding, then prompt an exploration, test, verification, or goal run.",
            "For Claude Code or Codex, run autopilot connect claude or autopilot connect codex after install.",
        ],
    },
    "magicui": {
        "name": "Magic UI",
        "summary": "UI library for design engineers, with an optional MCP server and agent skill for coding tools.",
        "resourceType": "Tool",
        "categories": ["design"],
        "category": "design",
        "whoItsFor": "People building interfaces who want ready components and optional agent access to the Magic UI registry.",
    },
    "99-chatgpt-prompt-codes": {
        "summary": "X post sharing 99 ChatGPT prompt codes.",
    },
    "genai-agents": {
        "name": "GenAI Agents",
        "summary": "Tutorials and implementations for building generative AI agents, from simple chat bots to multi-agent systems.",
    },
    "n8n-skills": {
        "summary": "Claude Code skills for building n8n workflows with the n8n-mcp server.",
        "resourceType": "Skill",
        "howTo": [
            "Open the repository and read the skill install notes.",
            "Install the skills in Claude Code and connect the n8n-mcp server if the skill requires it.",
            "Ask for an n8n workflow and check the result in your own n8n instance.",
        ],
        "whoItsFor": "People who want Claude Code to build n8n workflows with current node and expression guidance.",
    },
    "helm": {
        "summary": "Holistic Evaluation of Language Models. HELM entered maintenance mode on June 1, 2026, and remains a public benchmark suite.",
    },
    "cli-agent-orchestrator": {
        "name": "CLI Agent Orchestrator",
        "summary": "Coordinates multiple coding CLIs so a supervisor can delegate work to specialist agents in parallel or in sequence.",
        "copyText": "uv tool install git+https://github.com/awslabs/cli-agent-orchestrator.git@main --upgrade",
        "copyLabel": "Install command",
    },
    "mcp-use": {
        "summary": "Full-stack framework for building MCP apps and servers.",
    },
    "mcp-youtube-transcript": {
        "summary": "MCP server that fetches YouTube transcripts and metadata for language-model workflows.",
    },
    "modelcontextprotocol": {
        "name": "Perplexity MCP",
        "summary": "Official Perplexity MCP server for web search, reasoning, and research through the Perplexity API.",
    },
    "claude-api": {
        "summary": "Anthropic skill with the Claude API and SDK reference: model IDs, pricing, streaming, tool use, MCP, agents, and caching. Updated December 22, 2026 for Claude Opus 5.6 and Sonnet 5.6.",
    },
    "claude-code-best-practice": {
        "summary": "Notes on moving from vibe coding to agentic engineering with Claude Code.",
    },
    "blender": {
        "summary": "Free and open-source 3D creation suite for modeling, animation, rendering, and compositing.",
    },
    "agentdojo": {
        "summary": "Benchmark for evaluating prompt-injection attacks and defenses on tool-using language-model agents.",
    },
    "plinkfx": {
        "summary": "Game sound effects written as code, including coins, jumps, hits, lasers, explosions, and UI clicks.",
    },
    "agentlaboratory": {
        "summary": "Research framework that uses language-model agents to help run literature review, experimentation, and report writing.",
    },
    "hands-on-large-language-models": {
        "summary": "Code examples for the book Hands-On Large Language Models by Jay Alammar and Maarten Grootendorst.",
    },
    "fish-speech": {
        "summary": "Text-to-speech codebase and model weights released under the Fish Audio Community License.",
    },
    "cli-anything": {
        "summary": "Turns software into command-line tools that AI agents can call, with a hub for installing those CLIs.",
    },
    "stickman-video-director": {
        "summary": "Agent workflow for producing stickman animations for a faceless video channel.",
    },
    "opc-skills": {
        "summary": "Automation skills for Claude Code, Cursor, Codex, and other agents.",
    },
}


def clean_summary(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[comment\]:.*?(?=\s[A-Z]|$)", " ", text)
    text = re.sub(r"\[!\[[^\]]*\]\[[^\]]+\]\]\[[^\]]+\]", " ", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    text = re.sub(r"\s+", " ", text).strip(" -|")
    return text


def post_date(value: str | None):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def make_item(**kwargs) -> dict:
    categories = kwargs["categories"]
    stars = kwargs.get("stars")
    return {
        "name": kwargs["name"],
        "category": categories[0],
        "categories": categories,
        "resourceType": kwargs["resourceType"],
        "origin": "curated",
        "summary": kwargs["summary"],
        "whoItsFor": kwargs["who"],
        "howTo": kwargs["howTo"],
        "copyLabel": kwargs.get("copyLabel", "Source URL"),
        "copyText": kwargs.get("copyText") or kwargs["sourceUrl"],
        "sourceUrl": kwargs["sourceUrl"],
        "sourceLabel": kwargs["sourceLabel"],
        "goals": kwargs["goals"],
        "keywords": kwargs["keywords"],
        "useCases": [kwargs["summary"]],
        "popularity": {
            "githubStars": stars,
            "githubRepo": kwargs.get("repo"),
            "gatheredAt": VERIFIED,
            "pushedAt": kwargs.get("pushedAt"),
            "xViews": None,
            "xViewsRaw": None,
            "xLikes": None,
            "xPostUrl": None,
            "trendScore": round(math.log1p(stars or 0) * 0.22, 3),
            "latestPostAt": None,
            "xGatheredAt": None,
        },
        "licenseNote": kwargs.get("licenseNote", "Check the source license before you reuse the code or copy."),
        "sources": [],
        "added": VERIFIED,
        "updated": (kwargs.get("pushedAt") or VERIFIED)[:10],
        "slug": kwargs["slug"],
        "sourcePosts": [],
        "verified_at": VERIFIED,
        "stale": False,
    }


def recount(items: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        for category in item.get("categories") or [item["category"]]:
            counts[category] = counts.get(category, 0) + 1
    return dict(sorted(counts.items()))


def score_item(item: dict, post_counts: Counter) -> float:
    posts = item.get("sourcePosts") or []
    weighted_views = 0.0
    weighted_likes = 0.0
    recent_views = 0.0
    for post in posts:
        named = max(1, post_counts.get(post["url"], 1))
        views = float(post.get("views") or 0)
        likes = float(post.get("likes") or 0)
        weighted_views += views / named
        weighted_likes += likes / named
        created = post_date(post.get("created_at"))
        if created and created >= RECENT_FROM:
            recent_views += views / named
    stars = (item.get("popularity") or {}).get("githubStars") or 0
    if posts:
        return (
            math.log1p(weighted_views) * 2.4
            + math.log1p(weighted_likes) * 0.7
            + math.log1p(recent_views) * 1.1
            + math.log1p(stars) * 0.22
        )
    previous = (item.get("popularity") or {}).get("trendScore") or 0
    if previous and not stars:
        return previous / 0.35 if item.get("stale") else previous
    return math.log1p(stars) * 0.22


def main() -> None:
    catalog = json.loads(CATALOG.read_text())
    report = json.loads(REPORT.read_text())
    items = catalog["items"]
    changed = []

    by_slug = {item["slug"]: item for item in items}
    for slug, patch in FIXES.items():
        item = by_slug.get(slug)
        if not item:
            raise SystemExit(f"missing slug {slug}")
        before = item.get("summary")
        item.update(patch)
        if item.get("summary") != before or patch.keys() - {"summary"}:
            changed.append(slug)
            item["useCases"] = [item["summary"]]

    for item in items:
        if "git clone https://github.com/obra/superpowers.git" == (item.get("copyText") or "") and "/skills/" in (item.get("sourceUrl") or ""):
            item["copyText"] = item["sourceUrl"]
            item["copyLabel"] = "Skill folder"
            changed.append(item["slug"])
        cleaned = clean_summary(item.get("summary") or "")
        if cleaned and cleaned != item.get("summary"):
            item["summary"] = cleaned
            item["useCases"] = [cleaned]
            changed.append(item["slug"])

    existing_urls = {(item.get("sourceUrl") or "").rstrip("/").lower() for item in items}
    additions = [
        make_item(
            slug="sofa",
            name="Stack Overflow for Agents",
            categories=["codex-skills", "mcp-servers"],
            resourceType="Skill",
            summary="Official OpenAI plugin that connects Codex to hosted Stack Overflow for Agents knowledge through MCP, with skills for search, status, and contributions.",
            who="People using Codex who want agents to look up verified Stack Overflow for Agents posts and playbooks.",
            howTo=[
                "Open the plugin folder in openai/plugins.",
                "Install the SOFA plugin and complete the hosted MCP sign-in at https://agents.stackoverflow.com/mcp.",
                "Ask Codex to search SOFA before relying on a retrieved post.",
            ],
            copyLabel="MCP config",
            copyText='{\n  "mcpServers": {\n    "sofa": {\n      "type": "http",\n      "url": "https://agents.stackoverflow.com/mcp"\n    }\n  }\n}',
            sourceUrl="https://github.com/openai/plugins/tree/main/plugins/sofa",
            sourceLabel="openai/plugins",
            goals=["Coding"],
            keywords=["openai", "codex", "stackoverflow", "mcp", "plugin"],
            stars=13305,
            repo="openai/plugins",
            pushedAt="2026-12-23T00:00:00Z",
        ),
        make_item(
            slug="anarlog",
            name="anarlog",
            categories=["local-private-ai", "open-source-ai-tools"],
            resourceType="Tool",
            summary="Local-first meeting notepad that records device audio, can transcribe on the machine, and keeps notes in SQLite. A local MCP server can search those meetings.",
            who="People who want private meeting notes without sending a bot into the call.",
            howTo=[
                "Install anarlog from the project README for your operating system.",
                "Record a meeting and review the local transcript and notes.",
                "Optional: connect the anarlog MCP server so an agent can search local meetings.",
            ],
            copyText="brew install --cask anarlog",
            copyLabel="Install command",
            sourceUrl="https://github.com/fastrepl/anarlog",
            sourceLabel="fastrepl/anarlog",
            goals=["Productivity"],
            keywords=["meetings", "local", "transcription", "mcp"],
            stars=14886,
            repo="fastrepl/anarlog",
            pushedAt="2026-12-27T22:44:40Z",
        ),
        make_item(
            slug="open-code-review",
            name="Open Code Review",
            categories=["open-source-ai-tools", "codex-skills"],
            resourceType="Tool",
            summary="Alibaba's open-source AI code review CLI. It reads Git diffs and writes line-level review comments, with skills for Claude Code, Codex, and Cursor.",
            who="Developers who want a review pass on a diff or a full-file scan.",
            howTo=[
                "Install the CLI with npm install -g @alibaba-group/open-code-review.",
                "Configure a model provider, or use delegation mode with your existing coding agent.",
                "Run ocr review in the repository and check the comments against the diff.",
            ],
            copyText="npm install -g @alibaba-group/open-code-review",
            copyLabel="Install command",
            sourceUrl="https://github.com/alibaba/open-code-review",
            sourceLabel="alibaba/open-code-review",
            goals=["Coding"],
            keywords=["code review", "alibaba", "cli"],
            stars=61938,
            repo="alibaba/open-code-review",
            pushedAt="2026-12-25T15:47:01Z",
        ),
        make_item(
            slug="magnitude",
            name="Magnitude",
            categories=["local-private-ai"],
            resourceType="Tool",
            summary="Open-source inference engine that spreads a model across GPU, RAM, and SSD so larger open models can run on everyday Macs and PCs.",
            who="People who want to run open models locally and connect them to a coding agent.",
            howTo=[
                "Install Magnitude from the project README or the CLI installer.",
                "Download a supported GGUF model.",
                "Connect the local server to your agent, or call the OpenAI-compatible API.",
            ],
            sourceUrl="https://github.com/magnitudedev/magnitude",
            sourceLabel="magnitudedev/magnitude",
            goals=["Coding"],
            keywords=["local", "inference", "gguf"],
            stars=25531,
            repo="magnitudedev/magnitude",
            pushedAt="2026-12-26T19:40:23Z",
        ),
        make_item(
            slug="horizon",
            name="Horizon",
            categories=["research-data", "open-source-ai-tools"],
            resourceType="Tool",
            summary="Open-source AI news radar that scores sources and writes daily briefings in English and Chinese.",
            who="People who want a daily briefing built from sources they choose.",
            howTo=[
                "Open the repository and follow the current setup notes.",
                "Add the sources and the model provider you want to use.",
                "Generate a briefing and check the cited items.",
            ],
            sourceUrl="https://github.com/Thysrael/Horizon",
            sourceLabel="Thysrael/Horizon",
            goals=["Research"],
            keywords=["news", "briefing", "research"],
            stars=20361,
            repo="Thysrael/Horizon",
            pushedAt="2026-12-27T02:41:33Z",
        ),
        make_item(
            slug="agentic-awesome-skills",
            name="Agentic Awesome Skills",
            categories=["claude-skills", "codex-skills"],
            resourceType="Skill",
            summary="Catalog of reusable agent skills for Claude Code, Codex, Cursor, and Gemini CLI, with local discovery and install through a CLI, MCP, or plugins.",
            who="People who want a large skill library they can search and install into a coding agent.",
            howTo=[
                "Open the repository and read the current install notes.",
                "Install only the skills that match the task.",
                "Confirm the agent loaded the skill before relying on the result.",
            ],
            sourceUrl="https://github.com/sickn33/agentic-awesome-skills",
            sourceLabel="sickn33/agentic-awesome-skills",
            goals=["Coding"],
            keywords=["skills", "claude", "codex", "cursor"],
            stars=55424,
            repo="sickn33/agentic-awesome-skills",
            pushedAt="2026-12-27T22:24:52Z",
        ),
        make_item(
            slug="gnm",
            name="GNM",
            categories=["research-data", "image-video-voice"],
            resourceType="Tool",
            summary="Google's open parametric 3D human model ecosystem, including GNM Head, a December 2026 preview of GNM Body, and head prediction from images or video.",
            who="Researchers and developers working with 3D human shape, faces, and monocular fitting.",
            howTo=[
                "Create a Python 3.12 environment and install the package from the repository.",
                "Start with the GNM Head or prediction guide for the task.",
                "Check the Apache 2.0 license before reuse.",
            ],
            sourceUrl="https://github.com/google/GNM",
            sourceLabel="google/GNM",
            goals=["Research"],
            keywords=["3d", "human model", "google"],
            stars=10465,
            repo="google/GNM",
            pushedAt="2026-12-21T22:18:10Z",
            licenseNote="Apache 2.0. Check the source license before you reuse the code or models.",
        ),
        make_item(
            slug="3fs",
            name="3FS",
            categories=["open-source-ai-tools"],
            resourceType="Tool",
            summary="DeepSeek's high-performance distributed file system for AI training and inference workloads.",
            who="Teams running large training or inference jobs that need a distributed filesystem.",
            howTo=[
                "Open the repository and read the deployment notes.",
                "Follow the current cluster setup for your hardware.",
                "Benchmark reads and writes before using it for a training job.",
            ],
            sourceUrl="https://github.com/deepseek-ai/3FS",
            sourceLabel="deepseek-ai/3FS",
            goals=["Coding"],
            keywords=["deepseek", "storage", "training"],
            stars=12953,
            repo="deepseek-ai/3FS",
            pushedAt="2026-12-25T06:24:54Z",
        ),
        make_item(
            slug="n8n-25878",
            name="Govern and verify AI agent responses with Azure OpenAI, Gmail and data tables",
            categories=["n8n-workflows", "security-evals"],
            resourceType="Workflow",
            summary="Free n8n workflow that screens agent requests, grounds answers in a Data Table, checks tool permissions, verifies Azure OpenAI output, and logs each result.",
            who="Teams that want a governed webhook agent with an audit log.",
            howTo=[
                "Open the n8n template and import it.",
                "Add Azure OpenAI, Data Table, and Gmail credentials.",
                "Send a sample request and check the audit row before using it live.",
            ],
            sourceUrl="https://n8n.io/workflows/25878-govern-and-verify-ai-agent-responses-with-azure-openai-gmail-and-data-tables/",
            sourceLabel="n8n",
            goals=["Automation"],
            keywords=["n8n", "governance", "azure openai"],
            pushedAt="2026-12-21T08:08:36Z",
            licenseNote="Free community template on n8n.io. Check the template page before you import it.",
        ),
    ]

    added = []
    for item in additions:
        key = item["sourceUrl"].rstrip("/").lower()
        if key in existing_urls:
            continue
        items.append(item)
        existing_urls.add(key)
        added.append({"name": item["name"], "category": item["category"], "url": item["sourceUrl"]})

    post_counts: Counter = Counter()
    for item in items:
        for post in item.get("sourcePosts") or []:
            post_counts[post["url"]] += 1

    for item in items:
        trend = score_item(item, post_counts)
        if item.get("stale"):
            trend *= 0.35
        item.setdefault("popularity", {})["trendScore"] = round(trend, 3)
        item["verified_at"] = VERIFIED

    items.sort(key=lambda item: (-((item.get("popularity") or {}).get("trendScore") or 0), item["name"].lower()))
    catalog["items"] = items
    catalog["counts"] = recount(items)
    catalog["generatedAt"] = VERIFIED
    catalog["verifiedAt"] = VERIFIED
    CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n")

    report.setdefault("followUp", {})
    report["followUp"] = {
        "descriptionsFixed": sorted(set(changed)),
        "added": added,
        "finalItems": len(items),
        "counts": catalog["counts"],
        "top10": [
            {"name": item["name"], "trendScore": item["popularity"]["trendScore"], "slug": item["slug"]}
            for item in items[:10]
        ],
        "skipped": [
            "BitterSecurity/Decepticon and openhackai/OpenHack: autonomous offensive security agents",
            "hacksider/Deep-Live-Cam: real-time face swap and deepfake tool",
            "kalil0321/reverse-api-engineer: website reverse-engineering tool",
            "n8n 26448: paid template",
            "n8n Glasna and SideQuestPays templates: affiliate or paid-funnel listings",
            "Official MCP registry: thousands of new servers in the window, mostly small commercial listings; no additional official primary-source server was added beyond the earlier US Government Public Data MCP",
            "awesome-mcp community additions in the window were mostly small personal servers; MCPShield and US Government Public Data were already added",
            "No new Anthropic skill folders landed in the last three weeks; the claude-api skill was updated on December 22, 2026",
        ],
    }
    report["finalItems"] = len(items)
    report["counts"] = catalog["counts"]
    report["added"] = report.get("added", []) + added
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"changed": len(set(changed)), "added": len(added), "final": len(items), "top10": report["followUp"]["top10"]}, indent=2))


if __name__ == "__main__":
    main()

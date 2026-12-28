#!/usr/bin/env python3
"""Rebuild data/catalog.json from the seed catalog, the X pull, and verified fills.

Every item must point at a public URL that resolved during the build.
X metrics come only from data/x-pull-2026-12-27.json or the earlier seed snapshot.
Roundup posts do not give their full view count to every resource they list.
"""

from __future__ import annotations

import json
import math
import re
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = DATA / "seed-catalog.json"
PULL = DATA / "x-pull-2026-12-27.json"
STARS = DATA / "stars-cache.json"
REPO_CACHE = DATA / "repo-cache.json"
URL_CACHE = DATA / "url-cache.json"
README_CACHE = DATA / "readme-cache.json"
OUT = DATA / "catalog.json"

GATHERED = "2026-12-28"
X_GATHERED = "2026-12-27"
RECENT_FROM = datetime(2026, 11, 29, tzinfo=timezone.utc)
UA = "EverythingAI-catalog/2.0"

CATEGORY_SLUGS = {
    "Claude Skills": "claude-skills",
    "ChatGPT prompts": "chatgpt-prompts",
    "Codex skills": "codex-skills",
    "MCP servers": "mcp-servers",
    "AI agents": "ai-agents",
    "n8n workflows": "n8n-workflows",
    "Automation templates": "automation-templates",
    "AI cheat sheets": "ai-cheat-sheets",
    "Open-source AI tools": "open-source-ai-tools",
    "Design": "design",
    "Removing AI slop": "removing-ai-slop",
    "Gaming": "gaming",
    "Vibe coding and app builders": "vibe-coding",
    "Image, video, and voice generation": "image-video-voice",
    "Marketing and growth": "marketing-growth",
    "Research and data": "research-data",
    "Browser and computer-use agents": "browser-agents",
    "Local and private AI": "local-private-ai",
    "Memory, context, and RAG": "memory-rag",
    "Security and evals": "security-evals",
}

TYPE_MAP = {
    "Claude Skill": "Skill",
    "Codex skill": "Skill",
    "Skill": "Skill",
    "Prompt": "Prompt",
    "Prompt pack": "Prompt",
    "MCP server": "MCP server",
    "AI agent": "Agent",
    "n8n workflow": "Workflow",
    "Automation template": "Template",
    "Cheat sheet / list": "Cheat sheet",
    "Design resource": "Design resource",
    "Open-source tool": "Tool",
    "Plugin": "Plugin",
    "Benchmark": "Benchmark",
    "Rules file": "Rules file",
}

DROP_REPOS = {
    "asgeirtj/system_prompts_leaks",
    "jujumilk3/leaked-system-prompts",
    "x1xhlol/system-prompts-and-models-of-ai-tools",
}
DROP_NAME = re.compile(
    r"(leaked[- ]system[- ]prompts|system_prompts_leaks|l1b3rt4s|uncensored prompt|jailbreak prompt)",
    re.I,
)
BAIT = re.compile(
    r"(like and (comment|repost)|follow (me|for)|dm me|comment [\"']?\w+[\"']?|steal my|100% free.*follow)",
    re.I,
)
FALLBACK = re.compile(r"^GitHub repository .+, shared in X posts about ", re.I)

# Verified fills for categories that stay thin after the merge.
# Each URL is checked before it is added. Descriptions are written from the source, not invented metrics.
CURATED = [
    # Local and private AI
    ("Jan", "https://github.com/janhq/jan", "local-private-ai", "Tool", "Desktop app for running open models offline.", ["local", "offline", "desktop"]),
    ("llamafile", "https://github.com/mozilla-ai/llamafile", "local-private-ai", "Tool", "Distributes a model as a single file you can run locally.", ["local", "llamafile"]),
    ("KoboldCpp", "https://github.com/LostRuins/koboldcpp", "local-private-ai", "Tool", "Local inference app for GGUF models, with a built-in UI.", ["local", "gguf"]),
    ("MLC LLM", "https://github.com/mlc-ai/mlc-llm", "local-private-ai", "Tool", "Runs language models locally across phones, browsers, and desktops.", ["local", "mlc"]),
    ("exo", "https://github.com/exo-explore/exo", "local-private-ai", "Tool", "Splits a local model across devices on your own network.", ["local", "cluster"]),
    ("whisper.cpp", "https://github.com/ggml-org/whisper.cpp", "local-private-ai", "Tool", "Local speech-to-text port of Whisper.", ["local", "transcribe", "whisper"]),
    ("LM Studio", "https://lmstudio.ai", "local-private-ai", "Tool", "Desktop app for downloading and running local models.", ["local", "lm studio"]),
    ("Pinokio", "https://github.com/pinokiocomputer/pinokio", "local-private-ai", "Tool", "Installs and runs local AI apps from a desktop launcher.", ["local", "pinokio"]),
    ("llama.cpp", "https://github.com/ggml-org/llama.cpp", "local-private-ai", "Tool", "Runs LLMs locally in C/C++ on consumer hardware.", ["local", "gguf"]),
    ("Ollama", "https://github.com/ollama/ollama", "local-private-ai", "Tool", "Run open models locally with a simple CLI and API.", ["local", "ollama"]),
    ("GPT4All", "https://github.com/nomic-ai/gpt4all", "local-private-ai", "Tool", "Run local models on a laptop without a cloud account.", ["local", "gpt4all"]),
    ("LocalAI", "https://github.com/mudler/LocalAI", "local-private-ai", "Tool", "Local OpenAI-compatible API for running models yourself.", ["local", "openai compatible"]),
    ("Open WebUI", "https://github.com/open-webui/open-webui", "local-private-ai", "Tool", "Self-hosted chat interface for local and remote models.", ["local", "chat"]),
    ("AnythingLLM", "https://github.com/Mintplex-Labs/anything-llm", "local-private-ai", "Tool", "Desktop and self-hosted app for chatting with your documents.", ["local", "documents"]),
    ("text-generation-webui", "https://github.com/oobabooga/text-generation-webui", "local-private-ai", "Tool", "Local web UI for running and chatting with open models.", ["local", "ui"]),
    ("PrivateGPT", "https://github.com/zylon-ai/private-gpt", "local-private-ai", "Tool", "Ask questions of private documents without a hosted chat app.", ["private", "documents"]),
    # Removing AI slop
    ("stop-slop", "https://github.com/hardikpandya/stop-slop", "removing-ai-slop", "Skill", "Skill file that lists phrases and patterns to remove from AI writing.", ["slop", "writing", "phrases"]),
    ("Humanizer", "https://github.com/blader/humanizer", "removing-ai-slop", "Skill", "Writing skill that removes AI-sounding phrasing.", ["slop", "humanize", "writing"]),
    ("Impeccable", "https://github.com/pbakaus/impeccable", "removing-ai-slop", "Skill", "Design skills and checks that push agents away from generic AI UI.", ["slop", "design", "ui"]),
    ("Anthropic frontend design skill", "https://github.com/anthropics/skills/tree/main/skills/frontend-design", "removing-ai-slop", "Skill", "Official skill for distinctive frontend UI instead of generic templates.", ["slop", "design", "frontend"]),
    ("Web Interface Guidelines", "https://github.com/vercel-labs/web-interface-guidelines", "removing-ai-slop", "Rules file", "Vercel guidelines for interface details that generic AI pages often miss.", ["slop", "ui", "guidelines"]),
    ("taste-skill", "https://github.com/leonxlnx/taste-skill", "removing-ai-slop", "Skill", "Design skill aimed at less generic layouts, type, and imagery.", ["slop", "design", "taste"]),
    ("unslop", "https://github.com/heydamir/unslop", "removing-ai-slop", "Skill", "Finds AI-looking design patterns and revises them.", ["slop", "design"]),
    ("UI UX Pro Max", "https://github.com/nextlevelbuilder/ui-ux-pro-max-skill", "removing-ai-slop", "Skill", "UI skill with palettes, font pairings, and design rules for coding agents.", ["slop", "ui", "design"]),
    ("Hallmark", "https://github.com/nutlope/hallmark", "removing-ai-slop", "Skill", "Anti-AI-slop design skill for Claude Code, Cursor, and Codex.", ["slop", "design", "website"]),
    ("no-ai-slop", "https://github.com/petergyang/no-ai-slop", "removing-ai-slop", "Skill", "Removes 20+ patterns of AI slop from writing without flattening the writer's voice.", ["slop", "writing", "humanize"]),
    ("avoid-ai-writing", "https://github.com/conorbronsdon/avoid-ai-writing", "removing-ai-slop", "Skill", "Skill that audits and rewrites content to remove AI writing patterns.", ["slop", "writing"]),
    ("humanizer-skill", "https://github.com/Aboudjem/humanizer-skill", "removing-ai-slop", "Skill", "Pattern detector and rewriter that scores why a draft sounds like AI.", ["slop", "writing", "detector"]),
    ("avoid-slop", "https://github.com/shannhk/avoid-slop", "removing-ai-slop", "Cheat sheet", "Curated directory of open-source tools for removing AI slop from text, code, and design.", ["slop", "writing", "design", "code"]),
    ("stop-slop phrases", "https://github.com/hardikpandya/stop-slop/blob/main/references/phrases.md", "removing-ai-slop", "Cheat sheet", "Slop-word and phrase list used by the stop-slop writing skill.", ["slop", "phrases", "word list", "writing"]),
    ("skill-deslop", "https://github.com/stephenturner/skill-deslop", "removing-ai-slop", "Skill", "Claude skill for removing AI writing patterns, weighted toward scientific prose.", ["slop", "writing", "science"]),
    ("anti-ai-slop-writing", "https://github.com/jalaalrd/anti-ai-slop-writing", "removing-ai-slop", "Skill", "Writing skill with banned words, phrases, and sentence patterns that often mark AI text.", ["slop", "writing", "word list"]),
    ("soundshuman", "https://github.com/aashaexo/soundshuman", "removing-ai-slop", "Tool", "Writing skill plus a CLI that scores prose and flags AI slop in a repo.", ["slop", "writing", "detector"]),
    ("unslop profiler", "https://github.com/mshumer/unslop", "removing-ai-slop", "Tool", "Detects a model's default writing and design patterns, then writes a profile that avoids them.", ["slop", "writing", "design"]),
    ("anti-slop Oxlint rules", "https://github.com/dmmulroy/anti-slop", "removing-ai-slop", "Rules file", "Oxlint rules that reject low-evidence TypeScript and JavaScript patterns common in generated code.", ["slop", "code", "rules"]),
    ("slopkit", "https://github.com/ehmo/slopkit", "removing-ai-slop", "Skill", "Anti-slop skills: slopbeth cleans shipped writing and slopgent cleans an agent's own status reports.", ["slop", "writing"]),
    ("brandonwise humanizer", "https://github.com/brandonwise/humanizer", "removing-ai-slop", "Skill", "Skill that detects and removes signs of AI-generated writing.", ["slop", "writing", "humanize"]),
    ("Wikipedia signs of AI writing", "https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing", "removing-ai-slop", "Cheat sheet", "Public guide to wording and patterns that often mark AI-written text.", ["slop", "writing", "tells"]),
    ("tropes.fyi", "https://tropes.fyi/", "removing-ai-slop", "Cheat sheet", "Catalog of AI writing tropes used as a reference for de-slop skills.", ["slop", "writing", "tropes"]),
    ("GPTZero", "https://gptzero.me", "removing-ai-slop", "Tool", "Detector that estimates whether text was written by an AI model.", ["slop", "detector", "writing"]),
    ("Originality.ai", "https://originality.ai", "removing-ai-slop", "Tool", "AI detector and writing-quality checker for published content.", ["slop", "detector", "writing"]),
    ("Copyleaks AI detector", "https://copyleaks.com/ai-detector", "removing-ai-slop", "Tool", "AI text detector for checking whether a draft reads as model-written.", ["slop", "detector", "writing"]),
    ("Sapling AI detector", "https://sapling.ai/ai-content-detector", "removing-ai-slop", "Tool", "AI content detector for checking drafts before they are published.", ["slop", "detector", "writing"]),
    ("Writer AI detector", "https://writer.com/ai-content-detector/", "removing-ai-slop", "Tool", "AI content detector for checking posts and drafts.", ["slop", "detector", "posts"]),
    ("OpenAI RoBERTa detector", "https://huggingface.co/openai-community/roberta-base-openai-detector", "removing-ai-slop", "Tool", "OpenAI's RoBERTa model for detecting GPT-2-style generated text.", ["slop", "detector", "model"]),
    ("ZeroGPT", "https://www.zerogpt.com", "removing-ai-slop", "Tool", "Public AI text detector for checking whether writing looks model-generated.", ["slop", "detector", "writing"]),
    ("Vale", "https://github.com/vale-cli/vale", "removing-ai-slop", "Tool", "Markup-aware prose linter used to enforce house style and cut generic phrasing.", ["slop", "writing", "lint"]),
    ("write-good", "https://github.com/btford/write-good", "removing-ai-slop", "Tool", "Naive English prose linter that flags wordy or weak phrasing.", ["slop", "writing", "lint"]),
    ("Impeccable site", "https://impeccable.style", "removing-ai-slop", "Design resource", "Design toolkit site for steering coding agents away from generic AI UI.", ["slop", "design", "ui"]),
    ("ThinkUI", "https://x.com/Abmankendrick/status/2131695572339785914", "removing-ai-slop", "MCP server", "MCP that gives coding agents live product UI references and paste-ready components.", ["slop", "ui", "mcp"]),
    # Browser and computer-use agents
    ("Browser Use", "https://github.com/browser-use/browser-use", "browser-agents", "Agent", "Agent that operates a browser to complete web tasks.", ["browser", "agent"]),
    ("Stagehand", "https://github.com/browserbase/stagehand", "browser-agents", "Agent", "Browser automation SDK for agents that act on real pages.", ["browser", "stagehand"]),
    ("Skyvern", "https://github.com/Skyvern-AI/skyvern", "browser-agents", "Agent", "Automates browser workflows with an agent rather than fixed scripts.", ["browser", "skyvern"]),
    ("Playwright", "https://github.com/microsoft/playwright", "browser-agents", "Tool", "Browser automation library used by many computer-use agents.", ["browser", "playwright", "test"]),
    ("Puppeteer", "https://github.com/puppeteer/puppeteer", "browser-agents", "Tool", "Chrome automation library for scripts and agents.", ["browser", "puppeteer"]),
    ("Selenium", "https://github.com/SeleniumHQ/selenium", "browser-agents", "Tool", "Browser automation suite for driving real browsers.", ["browser", "selenium"]),
    ("Playwright MCP", "https://github.com/microsoft/playwright-mcp", "browser-agents", "MCP server", "Lets an agent open pages, click, and check a web app.", ["browser", "mcp", "playwright"]),
    ("Chrome DevTools MCP", "https://github.com/ChromeDevTools/chrome-devtools-mcp", "browser-agents", "MCP server", "Connects an agent to Chrome DevTools for page inspection and debugging.", ["browser", "devtools", "mcp"]),
    ("Steel Browser", "https://github.com/steel-dev/steel-browser", "browser-agents", "Tool", "Browser infrastructure for agents that need a real session.", ["browser", "steel"]),
    ("Midscene", "https://github.com/web-infra-dev/midscene", "browser-agents", "Agent", "Vision-driven UI automation for web and mobile apps.", ["browser", "vision"]),
    ("BrowserGym", "https://github.com/ServiceNow/BrowserGym", "browser-agents", "Benchmark", "Research environment for evaluating browser agents.", ["browser", "eval"]),
    ("shot-scraper", "https://github.com/simonw/shot-scraper", "browser-agents", "Tool", "Takes screenshots and scrapes pages from the command line.", ["browser", "screenshot"]),
    # n8n, if the merge is still thin
    ("n8n", "https://github.com/n8n-io/n8n", "n8n-workflows", "Tool", "Open workflow automation platform with AI nodes.", ["n8n", "workflow"]),
    ("n8n AI workflows", "https://n8n.io/workflows/categories/ai/", "n8n-workflows", "Workflow", "Official n8n library of AI workflow templates.", ["n8n", "templates"]),
    ("awesome n8n templates", "https://github.com/enescingoz/awesome-n8n-templates", "n8n-workflows", "Cheat sheet", "Community collection of n8n templates.", ["n8n", "templates"]),
    ("n8n workflows collection", "https://github.com/Zie619/n8n-workflows", "n8n-workflows", "Workflow", "Public collection of n8n workflow files.", ["n8n", "workflows"]),
    ("n8n MCP", "https://github.com/czlonkowski/n8n-mcp", "n8n-workflows", "MCP server", "MCP server for building and inspecting n8n workflows.", ["n8n", "mcp"]),
    # prompts, codex, cheat sheets, automation if still thin
    ("prompts.chat", "https://github.com/f/prompts.chat", "chatgpt-prompts", "Prompt", "CC0 collection of reusable ChatGPT-style prompts.", ["prompts", "chatgpt"]),
    ("OpenAI prompt engineering guide", "https://developers.openai.com/api/docs/guides/prompt-engineering", "chatgpt-prompts", "Cheat sheet", "Official OpenAI guide to writing clearer prompts.", ["prompt", "openai"]),
    ("Claude prompt engineering overview", "https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview", "ai-cheat-sheets", "Cheat sheet", "Anthropic guide to writing clearer Claude prompts.", ["claude", "prompt"]),
    ("Codex skills docs", "https://learn.chatgpt.com/docs/build-skills", "codex-skills", "Cheat sheet", "Official documentation for Codex skills.", ["codex", "skills"]),
    ("awesome Codex skills", "https://github.com/composio-community/awesome-codex-skills", "codex-skills", "Cheat sheet", "Community list of Codex skills.", ["codex", "skills"]),
    ("OpenAI Codex", "https://github.com/openai/codex", "codex-skills", "Agent", "OpenAI terminal coding agent.", ["codex", "coding"]),
    ("Prompt Engineering Guide", "https://www.promptingguide.ai", "ai-cheat-sheets", "Cheat sheet", "DAIR.AI guide to prompting techniques.", ["prompt", "guide"]),
    ("Phaser", "https://github.com/phaserjs/phaser", "gaming", "Tool", "HTML5 game framework for making desktop and mobile browser games.", ["game", "phaser", "html5"]),
    ("pygame", "https://github.com/pygame/pygame", "gaming", "Tool", "Python library for making games.", ["game", "pygame", "python"]),
    ("Godot Engine", "https://godotengine.org", "gaming", "Tool", "Official site for the Godot game engine.", ["game", "godot", "engine"]),
    ("MCP introduction", "https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro", "ai-cheat-sheets", "Cheat sheet", "Official introduction to the Model Context Protocol.", ["mcp", "docs"]),
    ("Activepieces", "https://github.com/activepieces/activepieces", "automation-templates", "Tool", "Open-source automation builder.", ["automation", "activepieces"]),
    ("Node-RED", "https://github.com/node-red/node-red", "automation-templates", "Tool", "Flow-based tool for wiring APIs and services.", ["automation", "flows"]),
    ("Huginn", "https://github.com/huginn/huginn", "automation-templates", "Agent", "Self-hosted agents that watch sources and act on what they find.", ["automation", "agents"]),
]


def load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text())
    return default


def save_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def slugify(value: str) -> str:
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value[:80] or "item"


def github_repo(url: str) -> str | None:
    match = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url or "")
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    if owner.lower() in {"topics", "features", "settings", "orgs"}:
        return None
    return f"{owner}/{repo}"


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    parsed = urlparse(url)
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    return f"{host}{path}".lower()


def fetch(url: str, timeout: int = 20) -> tuple[int, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            body = response.read(200_000).decode("utf-8", "replace")
            return response.status, response.geturl(), body
    except urllib.error.HTTPError as error:
        return error.code, url, ""
    except Exception:
        return 0, url, ""


def ungh_repo(repo: str, cache: dict) -> dict | None:
    key = repo.lower()
    if key in cache:
        return cache[key]
    status, _, body = fetch(f"https://ungh.cc/repos/{repo}")
    if status != 200:
        cache[key] = None
        return None
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        cache[key] = None
        return None
    row = payload.get("repo") or None
    cache[key] = row
    return row


def readme_summary(repo: str, branch: str, cache: dict) -> str | None:
    key = repo.lower()
    if key in cache:
        return cache[key]
    urls = [
        f"https://raw.githubusercontent.com/{repo}/{branch}/README.md",
        f"https://cdn.jsdelivr.net/gh/{repo}@{branch}/README.md",
    ]
    text = ""
    for url in urls:
        status, _, body = fetch(url)
        if status == 200 and body.strip():
            text = body
            break
    summary = summarize_readme(text) if text else None
    cache[key] = summary
    return summary


def summarize_readme(text: str) -> str | None:
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("[!") or line.startswith("<") or line.startswith("!["):
            continue
        if line.startswith("|") or line.startswith("```") or line.startswith("---"):
            continue
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"[*_`]", "", line)
        if len(line) < 40:
            continue
        lines.append(line)
        if sum(len(part) for part in lines) > 220:
            break
    if not lines:
        return None
    summary = " ".join(lines)
    summary = re.sub(r"\s+", " ", summary).strip()
    if len(summary) > 280:
        summary = summary[:277].rsplit(" ", 1)[0] + "…"
    if summary.startswith(">") or "Follow @" in summary or summary.lower().startswith("documentation:"):
        return None
    return summary


def url_ok(url: str, cache: dict) -> bool:
    key = normalize_url(url)
    if key in cache:
        return cache[key]
    if "x.com/" in url or "twitter.com/" in url:
        cache[key] = True
        return True
    status, final, _ = fetch(url)
    ok = status in {200, 201, 202, 203, 204, 301, 302, 303, 307, 308, 403} or (200 <= status < 400)
    # 403 means the host answered. 0 and 404 are dead.
    if status == 0 or status in {404, 410, 451}:
        ok = False
    cache[key] = ok
    return ok


def goals_for(categories: list[str], text: str) -> list[str]:
    goals = []
    mapping = {
        "claude-skills": "Productivity",
        "chatgpt-prompts": "Productivity",
        "codex-skills": "Coding",
        "mcp-servers": "Coding",
        "ai-agents": "Productivity",
        "n8n-workflows": "Productivity",
        "automation-templates": "Productivity",
        "ai-cheat-sheets": "Productivity",
        "open-source-ai-tools": "Coding",
        "design": "Design",
        "removing-ai-slop": "Content",
        "gaming": "Coding",
        "vibe-coding": "Coding",
        "image-video-voice": "Content",
        "marketing-growth": "Marketing",
        "research-data": "Research",
        "browser-agents": "Productivity",
        "local-private-ai": "Personal",
        "memory-rag": "Research",
        "security-evals": "Coding",
    }
    for category in categories:
        goal = mapping.get(category)
        if goal and goal not in goals:
            goals.append(goal)
    blob = text.lower()
    extra = []
    if any(word in blob for word in ["code", "github", "pull request", "debug"]):
        extra.append("Coding")
    if any(word in blob for word in ["market", "seo", "growth", "ads"]):
        extra.append("Marketing")
    if any(word in blob for word in ["research", "paper", "source"]):
        extra.append("Research")
    if any(word in blob for word in ["design", "ui", "website"]):
        extra.append("Design")
    if any(word in blob for word in ["write", "video", "image", "voice"]):
        extra.append("Content")
    for goal in extra:
        if goal not in goals:
            goals.append(goal)
    return goals[:4] or ["Productivity"]


CATEGORY_HINTS = {
    "design": ["design", "figma", "frontend", "css", "typography", "landing", "interface"],
    "removing-ai-slop": ["slop", "humaniz", "generic", "ai writing", "ai-looking", "ai looking", "tells"],
    "gaming": ["game", "minecraft", "godot", "unity", "unreal", "roblox", "playable", "sprite", "phaser", "pygame"],
    "vibe-coding": ["claude code", "cursor", "vibe", "codex", "lovable", "bolt", "app builder"],
    "image-video-voice": ["image", "video", "voice", "comfy", "whisper", "tts", "speech"],
    "marketing-growth": ["marketing", "seo", "growth", "ads", "outreach", "social"],
    "research-data": ["research", "spreadsheet", "sql", "pdf", "ocr", "data", "dataset"],
    "browser-agents": ["browser", "playwright", "computer use", "puppeteer", "selenium"],
    "local-private-ai": ["local", "ollama", "llama.cpp", "offline", "private", "on-device"],
    "memory-rag": ["memory", "rag", "retrieval", "knowledge", "context"],
    "security-evals": ["eval", "security", "guardrail", "injection", "benchmark", "red team"],
}

TYPE_CATEGORIES = {
    "Skill": {"claude-skills", "codex-skills"},
    "Prompt": {"chatgpt-prompts"},
    "MCP server": {"mcp-servers"},
    "Agent": {"ai-agents", "browser-agents"},
    "Workflow": {"n8n-workflows"},
    "Template": {"automation-templates"},
    "Cheat sheet": {"ai-cheat-sheets"},
    "Tool": {"open-source-ai-tools"},
}


TOPIC_CATEGORIES = {
    "design",
    "removing-ai-slop",
    "gaming",
    "vibe-coding",
    "image-video-voice",
    "marketing-growth",
    "research-data",
    "browser-agents",
    "local-private-ai",
    "memory-rag",
    "security-evals",
}

GAME_REPO_MARKERS = (
    "godot",
    "unity",
    "unreal",
    "roblox",
    "minecraft",
    "phaser",
    "pygame",
    "blender-mcp",
    "mcp-for-blender",
    "blender-skills",
    "agentcraft",
    "threejs-game",
)


CATEGORY_TOKENS = set(CATEGORY_SLUGS.values()) | {label.lower() for label in CATEGORY_SLUGS}


def item_blob(item: dict) -> str:
    repo = ((item.get("popularity") or {}).get("githubRepo") or "")
    # Fit on the name, summary, repo, and URL. Keywords and category slugs are labels,
    # and a prompts library can mention "AI writing" without being an anti-slop tool.
    return " ".join(
        [
            item.get("name", ""),
            item.get("summary", ""),
            repo,
            item.get("sourceUrl", ""),
        ]
    ).lower()


def hint_in(blob: str, hint: str) -> bool:
    if " " in hint or any(char in hint for char in ".-"):
        return hint in blob
    return re.search(rf"(?<![a-z0-9]){re.escape(hint)}", blob) is not None


def junk_summary(text: str) -> bool:
    value = (text or "").strip()
    low = value.lower()
    if not value or len(value) < 28 or FALLBACK.match(value):
        return True
    needles = (
        "follow @",
        "i will share",
        "12 repos",
        "hub repos that",
        "user-attachments",
        "languages:",
        "shared in x posts",
        "no blender",
        "no openspace",
        "save this.",
        "paste this post",
    )
    if any(needle in low for needle in needles):
        return True
    if value.startswith("=") or value.startswith("⭐") or value.startswith("http"):
        return True
    return False


def category_fits(item: dict, category: str) -> bool:
    resource_type = item.get("resourceType") or ""
    if category in TYPE_CATEGORIES.get(resource_type, set()):
        return True
    hints = CATEGORY_HINTS.get(category)
    if not hints:
        return True
    blob = item_blob(item)
    if category == "gaming":
        if any(hint_in(blob, marker) for marker in GAME_REPO_MARKERS):
            return True
        return any(hint_in(blob, hint) for hint in hints)
    if category == "removing-ai-slop":
        return any(hint_in(blob, hint) for hint in hints) or hint_in(blob, "unslop") or hint_in(blob, "deslop") or "anti-slop" in blob or "anti slop" in blob
    return any(hint_in(blob, hint) for hint in hints)


def clean_categories(item: dict) -> None:
    original = list(item.get("categories") or [item.get("category")])
    locked = set(item.get("lockedCategories") or [])
    kept: list[str] = []
    for category in original:
        if category in TOPIC_CATEGORIES and category not in locked and not category_fits(item, category):
            continue
        if category not in kept:
            kept.append(category)
    for category in locked:
        if category not in kept:
            kept.append(category)
    if not kept:
        resource_type = item.get("resourceType") or "Tool"
        fallback = {
            "Skill": "claude-skills",
            "Prompt": "chatgpt-prompts",
            "MCP server": "mcp-servers",
            "Agent": "ai-agents",
            "Workflow": "n8n-workflows",
            "Template": "automation-templates",
            "Cheat sheet": "ai-cheat-sheets",
        }.get(resource_type, "open-source-ai-tools")
        kept = [fallback]
    # Prefer a topic category that still fits, otherwise the first remaining category.
    primary = item.get("category")
    if primary not in kept:
        primary = kept[0]
    item["categories"] = [primary, *[category for category in kept if category != primary]]
    item["category"] = primary
    item["goals"] = goals_for(item["categories"], item_blob(item))
    item["whoItsFor"] = who_for(item.get("resourceType") or "Tool", item["categories"])
    keywords = list(item.get("keywords") or [])
    for category in item["categories"]:
        if category not in keywords:
            keywords.append(category)
    item["keywords"] = keywords


def infer_extra_categories(item: dict) -> list[str]:
    blob = " ".join(
        [
            item.get("name", ""),
            item.get("summary", ""),
            " ".join(item.get("keywords") or []),
            item.get("category", ""),
        ]
    ).lower()
    found = []
    rules = [
        ("design", ["design", "figma", "frontend", "css", "landing", "interface"]),
        ("removing-ai-slop", ["slop", "humanize", "generic ui", "ai writing"]),
        ("gaming", ["game", "minecraft", "godot", "unity", "unreal", "roblox", "phaser", "pygame"]),
        ("vibe-coding", ["claude code", "cursor", "vibe", "codex", "lovable"]),
        ("image-video-voice", ["image", "video", "voice", "comfy", "whisper", "tts"]),
        ("marketing-growth", ["marketing", "seo", "growth", "ads", "outreach"]),
        ("research-data", ["research", "spreadsheet", "sql", "pdf", "ocr", "data"]),
        ("browser-agents", ["browser", "playwright", "computer use", "puppeteer"]),
        ("local-private-ai", ["local", "ollama", "llama.cpp", "offline", "private"]),
        ("memory-rag", ["memory", "rag", "retrieval", "knowledge base", "context"]),
        ("security-evals", ["eval", "security", "guardrail", "injection", "benchmark"]),
    ]
    for slug, words in rules:
        if any(word in blob for word in words):
            found.append(slug)
    return found


def how_to(resource_type: str) -> list[str]:
    if resource_type == "Skill":
        return [
            "Open the source and read the skill or rules file.",
            "Copy it into the skills folder your agent already loads.",
            "Ask for the outcome in plain language and check the result.",
        ]
    if resource_type == "MCP server":
        return [
            "Open the source and follow its current install notes.",
            "Add the server to your MCP client config.",
            "Restart the client and confirm the new tools appear.",
        ]
    if resource_type == "Prompt":
        return [
            "Copy the prompt or open the prompt pack.",
            "Paste it into the chat model you use.",
            "Replace placeholders with your own material.",
        ]
    if resource_type == "Workflow":
        return [
            "Open the workflow or template page.",
            "Import it into n8n or the named automation tool.",
            "Connect your own credentials and test it on sample data.",
        ]
    return [
        "Open the source and follow the current install or usage notes.",
        "Start with a small task you can check yourself.",
    ]


def who_for(resource_type: str, categories: list[str]) -> str:
    if "removing-ai-slop" in categories:
        return "People who want writing, sites, UI, code, images, or posts to sound and look less generic."
    if resource_type == "Skill":
        return "People who want a reusable skill instead of rewriting the same instructions."
    if resource_type == "MCP server":
        return "People connecting an agent to a real tool, file, browser, or data source."
    return "People who want a concrete resource for this job and will open the original source before relying on it."


def should_drop(name: str, url: str, description: str) -> bool:
    repo = github_repo(url)
    if repo and repo.lower() in {item.lower() for item in DROP_REPOS}:
        return True
    blob = f"{name} {url} {description}"
    if DROP_NAME.search(blob):
        return True
    if BAIT.search(blob) and ("x.com/" in url or "twitter.com/" in url):
        return True
    return False


def post_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def main() -> None:
    seed = load_json(SEED, {"items": []})
    pull = load_json(PULL, [])
    stars = load_json(STARS, {})
    repo_cache = load_json(REPO_CACHE, {})
    url_cache = load_json(URL_CACHE, {})
    readme_cache = load_json(README_CACHE, {})

    post_dates = {}
    for row in pull:
        for post in row.get("source_posts") or []:
            if post.get("url") and post.get("created_at"):
                post_dates[post["url"]] = post["created_at"]
    # Dates from the earlier Dec 27 snapshot, used when a seed post is absent from the new pull.
    post_dates.setdefault("https://x.com/deepseek_ai/status/2132452693746864478", "2026-12-14T12:28:35.000Z")
    post_dates.setdefault("https://x.com/0xPontiuz/status/2129232013731176610", "2026-12-05T00:00:00.000Z")

    repos = set()
    urls = set()
    for item in seed.get("items", []):
        repo = (item.get("popularity") or {}).get("githubRepo") or github_repo(item.get("sourceUrl", ""))
        if repo:
            repos.add(repo)
        urls.add(item["sourceUrl"])
    for row in pull:
        repo = github_repo(row.get("resource_url", ""))
        if repo:
            repos.add(repo)
        urls.add(row.get("resource_url") or "")
    for _, url, *_ in CURATED:
        repo = github_repo(url)
        if repo:
            repos.add(repo)
        urls.add(url)

    print(f"checking {len(repos)} repos and {len(urls)} urls")
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(ungh_repo, repo, repo_cache): repo for repo in sorted(repos)}
        for future in as_completed(futures):
            future.result()
    save_json(REPO_CACHE, repo_cache)

    # Canonicalize renamed repos when ungh returns a different full name.
    def canonical_repo(repo: str | None) -> str | None:
        if not repo:
            return None
        row = repo_cache.get(repo.lower())
        if row and row.get("repo"):
            return row["repo"]
        return repo

    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(url_ok, url, url_cache): url for url in sorted(u for u in urls if u)}
        for future in as_completed(futures):
            future.result()
    save_json(URL_CACHE, url_cache)

    items: list[dict] = []
    by_key: dict[str, dict] = {}

    def remember(item: dict) -> None:
        keys = {normalize_url(item["sourceUrl"]), slugify(item["name"])}
        repo = (item.get("popularity") or {}).get("githubRepo")
        # Repo key only when the URL is the repo root, so skill folders stay distinct.
        if repo and normalize_url(item["sourceUrl"]) in {
            f"github.com/{repo.lower()}",
            f"github.com/{repo.lower()}.git",
        }:
            keys.add("repo:" + repo.lower())
        existing = None
        for key in keys:
            if key in by_key:
                existing = by_key[key]
                break
        if existing is None:
            items.append(item)
            for key in keys:
                by_key[key] = item
            return
        merge_into(existing, item)
        for key in keys:
            by_key[key] = existing

    def merge_into(base: dict, extra: dict) -> None:
        if FALLBACK.match(base.get("summary") or "") and not FALLBACK.match(extra.get("summary") or ""):
            base["summary"] = extra["summary"]
        elif len(extra.get("summary") or "") > len(base.get("summary") or "") and not FALLBACK.match(extra.get("summary") or ""):
            if FALLBACK.match(base.get("summary") or "") or len(base.get("summary") or "") < 40:
                base["summary"] = extra["summary"]
        for category in extra.get("categories") or []:
            if category not in base["categories"]:
                base["categories"].append(category)
        posts = {(post["url"]): post for post in base.get("sourcePosts") or []}
        for post in extra.get("sourcePosts") or []:
            posts[post["url"]] = post
        base["sourcePosts"] = list(posts.values())
        if extra.get("origin") == "trending-on-x":
            base["origin"] = "trending-on-x"
        for field in ("keywords", "goals", "useCases"):
            merged = list(base.get(field) or [])
            for value in extra.get(field) or []:
                if value not in merged:
                    merged.append(value)
            base[field] = merged
        if not base["popularity"].get("githubStars") and extra["popularity"].get("githubStars"):
            base["popularity"]["githubStars"] = extra["popularity"]["githubStars"]
        if extra["popularity"].get("xViews") and not base["popularity"].get("xPostUrl"):
            base["popularity"]["xPostUrl"] = extra["popularity"].get("xPostUrl")

    # Seed catalog first so curated descriptions win over fallbacks.
    for raw in seed.get("items", []):
        if should_drop(raw["name"], raw["sourceUrl"], raw.get("summary", "")):
            continue
        if not url_ok(raw["sourceUrl"], url_cache) and "x.com/" not in raw["sourceUrl"]:
            print("drop dead seed", raw["sourceUrl"])
            continue
        repo = canonical_repo((raw.get("popularity") or {}).get("githubRepo") or github_repo(raw["sourceUrl"]))
        categories = [raw["category"]]
        for extra in infer_extra_categories(raw):
            if extra not in categories:
                categories.append(extra)
        item = dict(raw)
        item["categories"] = categories
        item["resourceType"] = TYPE_MAP.get(raw.get("resourceType") or "", None) or guess_type(raw)
        item["origin"] = "trending-on-x" if (raw.get("popularity") or {}).get("xPostUrl") else "curated"
        item["sourcePosts"] = []
        if raw.get("popularity", {}).get("xPostUrl"):
            post_url = raw["popularity"]["xPostUrl"]
            item["sourcePosts"].append(
                {
                    "url": post_url,
                    "author": "",
                    "created_at": post_dates.get(post_url, ""),
                    "views": raw["popularity"].get("xViews") or 0,
                    "likes": raw["popularity"].get("xLikes") or 0,
                    "reposts": 0,
                }
            )
        if repo:
            item["popularity"]["githubRepo"] = repo
            row = repo_cache.get(repo.lower()) or {}
            if isinstance(row, dict) and isinstance(row.get("stars"), int):
                item["popularity"]["githubStars"] = row["stars"]
                item["popularity"]["pushedAt"] = row.get("pushedAt")
                stars[repo] = {"stars": row["stars"], "description": row.get("description"), "pushedAt": row.get("pushedAt")}
        remember(item)

    rewritten = 0
    dropped = 0
    for row in pull:
        name = row.get("name") or ""
        url = row.get("resource_url") or ""
        description = (row.get("short_description") or "").strip()
        if not url or should_drop(name, url, description):
            dropped += 1
            continue
        repo = canonical_repo(github_repo(url))
        if repo:
            meta = repo_cache.get(repo.lower())
            if meta is None and repo.lower() not in repo_cache:
                meta = ungh_repo(repo, repo_cache)
            if meta is None:
                print("drop missing repo", repo)
                dropped += 1
                continue
        elif not url_ok(url, url_cache):
            print("drop dead", url)
            dropped += 1
            continue
        if FALLBACK.match(description) or len(description) < 24:
            summary = None
            if repo:
                meta = repo_cache.get(repo.lower()) or {}
                branch = (meta or {}).get("defaultBranch") or "main"
                summary = readme_summary(repo, branch, readme_cache)
                if (not summary or summary.startswith(">") or "Follow @" in summary) and meta and meta.get("description"):
                    summary = meta["description"].strip()
            if not summary:
                dropped += 1
                continue
            description = summary
            rewritten += 1
        categories = []
        primary = CATEGORY_SLUGS.get(row.get("category") or "")
        if primary:
            categories.append(primary)
        for label in row.get("also_categories") or []:
            slug = CATEGORY_SLUGS.get(label)
            if slug and slug not in categories:
                categories.append(slug)
        if not categories:
            dropped += 1
            continue
        resource_type = TYPE_MAP.get(row.get("resource_type") or "", "Tool")
        posts = row.get("source_posts") or []
        best = max(posts, key=lambda post: post.get("views") or 0) if posts else None
        item = {
            "slug": slugify(name),
            "name": name,
            "category": categories[0],
            "categories": categories,
            "resourceType": resource_type,
            "origin": "trending-on-x",
            "summary": description,
            "whoItsFor": who_for(resource_type, categories),
            "howTo": how_to(resource_type),
            "copyLabel": "Source URL",
            "copyText": url,
            "sourceUrl": url,
            "sourceLabel": repo or urlparse(url).netloc,
            "goals": goals_for(categories, f"{name} {description}"),
            "keywords": [name.lower(), resource_type.lower(), *categories],
            "useCases": [description],
            "popularity": {
                "githubRepo": repo,
                "githubStars": (repo_cache.get(repo.lower()) or {}).get("stars") if repo else None,
                "pushedAt": (repo_cache.get(repo.lower()) or {}).get("pushedAt") if repo else None,
                "gatheredAt": GATHERED,
                "xGatheredAt": X_GATHERED,
                "xPostUrl": best["url"] if best else None,
            },
            "licenseNote": "Summarized from the linked source. Open the original for the full text, license, and latest install steps.",
            "added": GATHERED,
            "updated": ((repo_cache.get(repo.lower()) or {}).get("pushedAt") or GATHERED)[:10] if repo else GATHERED,
            "sourcePosts": posts,
        }
        remember(item)

    save_json(README_CACHE, readme_cache)
    save_json(REPO_CACHE, repo_cache)

    # Rewrite tweet-fragment summaries from the repo README or the GitHub description.
    for item in items:
        repo = (item.get("popularity") or {}).get("githubRepo")
        summary = item.get("summary") or ""
        replacement = None
        if junk_summary(summary) and repo:
            meta = repo_cache.get(repo.lower()) or {}
            branch = (meta or {}).get("defaultBranch") or "main"
            replacement = readme_summary(repo, branch, readme_cache)
            if (not replacement or junk_summary(replacement)) and meta.get("description"):
                replacement = meta["description"].strip()
        if replacement and not junk_summary(replacement):
            item["summary"] = replacement
            item["useCases"] = [replacement]
            rewritten += 1
            continue
        if repo:
            meta = repo_cache.get(repo.lower()) or {}
            description = (meta.get("description") or "").strip()
            last = summary.split()[-1] if summary.split() else ""
            # Tweet leftovers often append the next repo name, such as "Unslop" or "HyperFrames".
            if description and len(description) >= 28 and last[:1].isupper() and last.lower() not in item["name"].lower() and last.lower() not in description.lower():
                item["summary"] = description
                item["useCases"] = [description]
                rewritten += 1

    # Drop topic categories that the name and summary do not support, then fill thin shelves.
    for item in items:
        clean_categories(item)

    # Fill thin categories from the curated list, skipping anything already present.
    present_urls = {normalize_url(item["sourceUrl"]) for item in items}
    present_repos = {
        ((item.get("popularity") or {}).get("githubRepo") or "").lower()
        for item in items
        if (item.get("popularity") or {}).get("githubRepo")
    }
    counts = category_counts(items)
    for name, url, category, resource_type, summary, keywords in CURATED:
        repo = canonical_repo(github_repo(url))
        if normalize_url(url) in present_urls or (repo and repo.lower() in present_repos and "/tree/" not in url and "/blob/" not in url):
            # Still attach the category to the existing item.
            for item in items:
                same_url = normalize_url(item["sourceUrl"]) == normalize_url(url)
                same_repo = repo and ((item.get("popularity") or {}).get("githubRepo") or "").lower() == repo.lower() and "/tree/" not in item["sourceUrl"] and "/blob/" not in item["sourceUrl"] and "/tree/" not in url and "/blob/" not in url
                if same_url or same_repo:
                    if category not in item["categories"]:
                        item["categories"].append(category)
                    locked = item.setdefault("lockedCategories", [])
                    if category not in locked:
                        locked.append(category)
                    for keyword in keywords:
                        if keyword not in item["keywords"]:
                            item["keywords"].append(keyword)
            counts = category_counts(items)
            continue
        if counts.get(category, 0) >= (42 if category == "removing-ai-slop" else 30):
            continue
        if repo and repo_cache.get(repo.lower()) is None:
            print("skip unverified curated", url)
            continue
        if not repo and not url_ok(url, url_cache):
            print("skip dead curated", url)
            continue
        meta = repo_cache.get(repo.lower()) if repo else None
        item = {
            "slug": slugify(name),
            "name": name,
            "category": category,
            "categories": [category],
            "resourceType": resource_type,
            "origin": "curated",
            "summary": summary,
            "whoItsFor": who_for(resource_type, [category]),
            "howTo": how_to(resource_type),
            "copyLabel": "Source URL",
            "copyText": url,
            "sourceUrl": url,
            "sourceLabel": repo or urlparse(url).netloc,
            "goals": goals_for([category], f"{name} {summary}"),
            "keywords": keywords + [category, resource_type.lower()],
            "lockedCategories": [category],
            "useCases": [summary],
            "popularity": {
                "githubRepo": repo,
                "githubStars": (meta or {}).get("stars") if meta else None,
                "pushedAt": (meta or {}).get("pushedAt") if meta else None,
                "gatheredAt": GATHERED,
            },
            "licenseNote": "Summarized from the linked source. Open the original for the full text, license, and latest install steps.",
            "added": GATHERED,
            "updated": ((meta or {}).get("pushedAt") or GATHERED)[:10],
            "sourcePosts": [],
        }
        remember(item)
        present_urls.add(normalize_url(url))
        counts = category_counts(items)

    # Score after merges so roundup weights use the final item set.
    final_post_counts: dict[str, int] = {}
    for item in items:
        for post in item.get("sourcePosts") or []:
            final_post_counts[post["url"]] = final_post_counts.get(post["url"], 0) + 1

    used_slugs = set()
    for item in items:
        base = item["slug"]
        slug = base
        n = 2
        while slug in used_slugs:
            slug = f"{base}-{n}"
            n += 1
        item["slug"] = slug
        used_slugs.add(slug)
        clean_categories(item)
        score_item(item, final_post_counts)

    # Category cleanup can thin a shelf, so fill again from the verified curated list.
    counts = category_counts(items)
    present_urls = {normalize_url(item["sourceUrl"]) for item in items}
    for name, url, category, resource_type, summary, keywords in CURATED:
        if counts.get(category, 0) >= (42 if category == "removing-ai-slop" else 30):
            continue
        if normalize_url(url) in present_urls:
            continue
        repo = canonical_repo(github_repo(url))
        if repo and repo_cache.get(repo.lower()) is None and "github.com/" in url:
            continue
        if not repo and not url_ok(url, url_cache):
            continue
        meta = repo_cache.get(repo.lower()) if repo else None
        item = {
            "slug": slugify(name),
            "name": name,
            "category": category,
            "categories": [category],
            "resourceType": resource_type,
            "origin": "curated",
            "summary": summary,
            "whoItsFor": who_for(resource_type, [category]),
            "howTo": how_to(resource_type),
            "copyLabel": "Source URL",
            "copyText": url,
            "sourceUrl": url,
            "sourceLabel": repo or urlparse(url).netloc,
            "goals": goals_for([category], f"{name} {summary}"),
            "keywords": keywords + [category, resource_type.lower()],
            "lockedCategories": [category],
            "useCases": [summary],
            "popularity": {
                "githubRepo": repo,
                "githubStars": (meta or {}).get("stars") if meta else None,
                "pushedAt": (meta or {}).get("pushedAt") if meta else None,
                "gatheredAt": GATHERED,
            },
            "licenseNote": "Summarized from the linked source. Open the original for the full text, license, and latest install steps.",
            "added": GATHERED,
            "updated": ((meta or {}).get("pushedAt") or GATHERED)[:10],
            "sourcePosts": [],
        }
        remember(item)
        present_urls.add(normalize_url(url))
        counts = category_counts(items)

    used_slugs = set()
    for item in items:
        base = slugify(item["name"])
        slug = base
        n = 2
        while slug in used_slugs:
            slug = f"{base}-{n}"
            n += 1
        item["slug"] = slug
        used_slugs.add(slug)
        if "trendScore" not in (item.get("popularity") or {}):
            clean_categories(item)
            score_item(item, final_post_counts)
        item.pop("lockedCategories", None)

    counts = category_counts(items)
    thin = [slug for slug, count in counts.items() if count < 25]
    catalog = {
        "name": "Everything AI",
        "generatedAt": GATHERED,
        "xDataGatheredAt": X_GATHERED,
        "schemaVersion": 2,
        "counts": counts,
        "items": items,
    }
    save_json(OUT, catalog)
    save_json(STARS, stars)
    save_json(URL_CACHE, url_cache)
    print(json.dumps(counts, indent=2))
    print("total", len(items), "rewritten", rewritten, "dropped", dropped)
    if thin:
        print("thin", thin)


def guess_type(item: dict) -> str:
    category = item.get("category")
    return {
        "claude-skills": "Skill",
        "codex-skills": "Skill",
        "chatgpt-prompts": "Prompt",
        "mcp-servers": "MCP server",
        "ai-agents": "Agent",
        "n8n-workflows": "Workflow",
        "automation-templates": "Template",
        "ai-cheat-sheets": "Cheat sheet",
        "open-source-ai-tools": "Tool",
    }.get(category, "Tool")


def category_counts(items: list[dict]) -> dict[str, int]:
    counts = {slug: 0 for slug in CATEGORY_SLUGS.values()}
    for item in items:
        for category in item.get("categories") or [item.get("category")]:
            if category in counts:
                counts[category] += 1
    return counts


def score_item(item: dict, post_counts: dict[str, int]) -> None:
    posts = item.get("sourcePosts") or []
    weighted_views = 0.0
    weighted_likes = 0.0
    recent_views = 0.0
    dedicated = None
    latest = None
    for post in posts:
        named = max(1, post_counts.get(post["url"], 1))
        views = float(post.get("views") or 0)
        likes = float(post.get("likes") or 0)
        weighted_views += views / named
        weighted_likes += likes / named
        created = post_date(post.get("created_at"))
        if created and created >= RECENT_FROM:
            recent_views += views / named
        if named == 1 and (dedicated is None or views > (dedicated.get("views") or 0)):
            dedicated = post
        if created and (latest is None or created > latest):
            latest = created
    best = dedicated or (max(posts, key=lambda post: post.get("views") or 0) if posts else None)
    stars = item.get("popularity", {}).get("githubStars") or 0
    trend = (
        math.log1p(weighted_views) * 2.4
        + math.log1p(weighted_likes) * 0.7
        + math.log1p(recent_views) * 1.1
        + math.log1p(stars) * 0.22
    )
    item["popularity"]["xViews"] = int(round(weighted_views)) if posts else item.get("popularity", {}).get("xViews")
    item["popularity"]["xViewsRaw"] = int(sum(post.get("views") or 0 for post in posts)) if posts else item.get("popularity", {}).get("xViews")
    item["popularity"]["xLikes"] = int(round(weighted_likes)) if posts else item.get("popularity", {}).get("xLikes")
    item["popularity"]["xPostUrl"] = (best or {}).get("url") or item.get("popularity", {}).get("xPostUrl")
    item["popularity"]["trendScore"] = round(trend, 3)
    item["popularity"]["latestPostAt"] = latest.date().isoformat() if latest else None
    item["popularity"]["xGatheredAt"] = X_GATHERED if posts else item.get("popularity", {}).get("xGatheredAt")
    if posts:
        item["origin"] = "trending-on-x"


if __name__ == "__main__":
    main()

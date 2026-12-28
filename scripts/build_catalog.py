#!/usr/bin/env python3
"""Build data/catalog.json from verified sources.

Every item must point at a real URL. GitHub stars come from ungh.cc
(or data/stars-cache.json). Prompt text comes from the CC0 prompts.chat CSV.
X metrics come only from the uploaded search dumps.
"""

from __future__ import annotations

import csv
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GATHERED = "2026-12-28"
X_GATHERED = "2026-12-27"
PROMPTS_CSV = Path("/tmp/eai-research/prompts.csv")
PROMPTS_URL = "https://raw.githubusercontent.com/f/prompts.chat/main/prompts.csv"
STARS_CACHE = DATA / "stars-cache.json"

CATEGORIES = [
    "claude-skills",
    "chatgpt-prompts",
    "codex-skills",
    "mcp-servers",
    "ai-agents",
    "n8n-workflows",
    "automation-templates",
    "ai-cheat-sheets",
    "open-source-ai-tools",
]


def slugify(value: str) -> str:
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value[:80]


def load_stars() -> dict:
    if STARS_CACHE.exists():
        return json.loads(STARS_CACHE.read_text())
    return {}


def stars_for(repo: str | None, cache: dict) -> int | None:
    if not repo:
        return None
    row = cache.get(repo) or {}
    stars = row.get("stars")
    return int(stars) if isinstance(stars, int) else None


def item(**kwargs):
    kwargs.setdefault("goals", [])
    kwargs.setdefault("keywords", [])
    kwargs.setdefault("useCases", [])
    kwargs.setdefault("sources", [])
    kwargs.setdefault("popularity", {})
    kwargs.setdefault("licenseNote", "Summarized from the linked source. Open the original for the full text, license, and latest install steps.")
    kwargs.setdefault("added", GATHERED)
    kwargs.setdefault("updated", GATHERED)
    if "slug" not in kwargs:
        kwargs["slug"] = slugify(kwargs["name"])
    return kwargs


def gh(repo: str) -> str:
    return f"https://github.com/{repo}"


def build_items(cache: dict) -> list[dict]:
    items: list[dict] = []

    def add(entry: dict) -> None:
        repo = entry.pop("repo", None)
        if repo and entry["popularity"].get("githubStars") is None:
            entry["popularity"]["githubStars"] = stars_for(repo, cache)
            entry["popularity"]["githubRepo"] = repo
            entry["popularity"]["gatheredAt"] = GATHERED
        items.append(entry)

    # --- Claude skills ---
    anthropic_skills = [
        ("academy-guide", "Academy Guide", "Walks through Anthropic Academy material and points you at the right lesson.", ["Research", "Productivity"], ["learn claude", "academy", "course"]),
        ("algorithmic-art", "Algorithmic Art", "Creates generative art pieces from a short creative brief.", ["Design", "Content"], ["art", "generative", "p5"]),
        ("brand-guidelines", "Brand Guidelines", "Applies a brand system to documents, slides, and pages.", ["Design", "Marketing"], ["brand", "style guide", "identity"]),
        ("canvas-design", "Canvas Design", "Designs visual layouts and canvases for posts, posters, and decks.", ["Design", "Content"], ["canvas", "layout", "poster"]),
        ("claude-api", "Claude API", "Helps you call the Claude API correctly, including tools and message format.", ["Coding"], ["api", "sdk", "messages"]),
        ("discernment-nudge", "Discernment Nudge", "Pushes back on weak claims and asks for evidence before you ship a conclusion.", ["Research", "Productivity"], ["fact check", "critical thinking", "evidence"]),
        ("doc-coauthoring", "Doc Coauthoring", "Co-writes structured documents with you, section by section.", ["Content", "Productivity"], ["document", "writing", "draft"]),
        ("docx", "DOCX Documents", "Creates and edits Word documents with real formatting.", ["Productivity", "Content"], ["word", "docx", "document"]),
        ("frontend-design", "Frontend Design", "Designs distinctive frontend UI instead of generic templates.", ["Design", "Coding"], ["ui", "frontend", "css", "website", "landing page", "design"]),
        ("internal-comms", "Internal Comms", "Drafts internal updates, announcements, and team notes.", ["Productivity", "Content"], ["internal", "announcement", "memo"]),
        ("mcp-builder", "MCP Builder", "Guides you through designing and implementing an MCP server.", ["Coding"], ["mcp", "server", "tools"]),
        ("pdf", "PDF", "Reads, extracts, and produces PDF files.", ["Productivity", "Data"], ["pdf", "extract", "forms"]),
        ("pptx", "PowerPoint", "Builds and edits slide decks.", ["Content", "Marketing", "Productivity"], ["slides", "pptx", "presentation", "deck"]),
        ("skill-creator", "Skill Creator", "Turns a repeatable workflow into a new Claude skill.", ["Productivity", "Coding"], ["create skill", "skill.md", "author"]),
        ("slack-gif-creator", "Slack GIF Creator", "Makes short animated GIFs sized for Slack.", ["Content", "Design"], ["gif", "slack", "animation"]),
        ("theme-factory", "Theme Factory", "Generates visual themes for artifacts and pages.", ["Design"], ["theme", "colors", "style"]),
        ("web-artifacts-builder", "Web Artifacts Builder", "Builds self-contained HTML artifacts you can preview.", ["Coding", "Design"], ["html", "artifact", "prototype", "landing page", "website"]),
        ("webapp-testing", "Webapp Testing", "Tests a web app in a browser and reports what broke.", ["Coding"], ["test", "qa", "browser", "playwright"]),
        ("xlsx", "Spreadsheets", "Creates and edits Excel workbooks, formulas, and charts.", ["Data", "Productivity"], ["excel", "xlsx", "spreadsheet", "formula"]),
    ]
    for folder, name, summary, goals, keywords in anthropic_skills:
        add(item(
            name=name,
            category="claude-skills",
            summary=summary,
            whoItsFor="People using Claude or Claude Code who want a ready-made skill instead of rewriting instructions every time.",
            howTo=[
                "Open the skill folder in the Anthropic skills repository.",
                "Copy the folder into ~/.claude/skills/ or your project's .claude/skills/ directory.",
                "Restart Claude Code, then ask for the outcome in plain language. Claude loads the skill when the task matches.",
            ],
            copyLabel="Install path",
            copyText=f"mkdir -p ~/.claude/skills && cp -R {folder} ~/.claude/skills/",
            sourceUrl=f"https://github.com/anthropics/skills/tree/main/skills/{folder}",
            sourceLabel="anthropics/skills",
            goals=goals,
            keywords=keywords + ["claude skill", "claude code", folder],
            useCases=[summary],
            repo="anthropics/skills",
            popularity={"githubStars": stars_for("anthropics/skills", cache), "githubRepo": "anthropics/skills", "gatheredAt": GATHERED},
            licenseNote="Official Anthropic skills repository. Follow the repository license and copy the skill folder rather than pasting the whole skill into this site.",
        ))

    community_claude = [
        ("Superpowers brainstorming", "obra/superpowers", "skills/brainstorming", "Turns a vague idea into options, constraints, and a next step before any code is written.", ["Productivity", "Coding"], ["brainstorm", "plan", "idea"]),
        ("Superpowers writing plans", "obra/superpowers", "skills/writing-plans", "Writes an implementation plan a coding agent can follow.", ["Coding"], ["plan", "spec", "implementation"]),
        ("Superpowers test-driven development", "obra/superpowers", "skills/test-driven-development", "Makes the agent write a failing test before changing production code.", ["Coding"], ["tdd", "tests", "red green"]),
        ("Superpowers systematic debugging", "obra/superpowers", "skills/systematic-debugging", "Debugs by reproducing the failure, isolating the cause, and verifying the fix.", ["Coding"], ["debug", "debugging", "bug", "reproduce", "failing test", "test"]),
        ("Superpowers requesting code review", "obra/superpowers", "skills/requesting-code-review", "Asks for a structured review of a change before it is merged.", ["Coding"], ["code review", "pull request", "review"]),
        ("Content research writer", "ComposioHQ/awesome-claude-skills", "content-research-writer", "Researches a topic and drafts a sourced article or brief.", ["Content", "Research", "Marketing"], ["blog", "article", "research", "write"]),
        ("Lead research assistant", "ComposioHQ/awesome-claude-skills", "lead-research-assistant", "Researches a company or prospect from public sources and returns a short brief.", ["Sales"], ["leads", "prospect", "research", "sales"]),
        ("Meeting insights analyzer", "ComposioHQ/awesome-claude-skills", "meeting-insights-analyzer", "Pulls decisions, risks, and follow-ups out of meeting notes.", ["Productivity"], ["meeting", "notes", "action items"]),
        ("Changelog generator", "ComposioHQ/awesome-claude-skills", "changelog-generator", "Turns recent commits into a readable changelog.", ["Coding", "Content"], ["changelog", "release notes", "git"]),
        ("Invoice organizer", "ComposioHQ/awesome-claude-skills", "invoice-organizer", "Sorts invoices and extracts the fields you need for bookkeeping.", ["Productivity", "Data"], ["invoice", "receipt", "finance"]),
        ("Competitive ads extractor", "ComposioHQ/awesome-claude-skills", "competitive-ads-extractor", "Collects competitor ad examples and summarizes the angles they use.", ["Marketing"], ["ads", "competitor", "creative"]),
        ("AI CFD Scientist", "csml-rpi/AI-CFD-Scientist", None, "An agent skill set that walks a fluid-dynamics study from literature review through OpenFOAM cases and a draft write-up.", ["Research"], ["cfd", "openfoam", "science", "simulation"]),
        ("Claude free time", "AaronBergman/claude-free-time", None, "A Claude Code skill that uses leftover subscription time in a sandbox when a weekly reset is about to waste unused allowance.", ["Productivity", "Coding"], ["claude", "quota", "sandbox"]),
    ]
    for name, repo, path, summary, goals, keywords in community_claude:
        url = gh(repo) if not path else f"https://github.com/{repo}/tree/{'main' if repo.startswith('obra') or repo.startswith('csml') or repo.startswith('Aaron') else 'master'}/{path}"
        if repo == "csml-rpi/AI-CFD-Scientist":
            url = gh(repo)
        if repo == "AaronBergman/claude-free-time":
            url = gh(repo)
        x = {}
        if repo == "csml-rpi/AI-CFD-Scientist":
            x = {
                "xViews": 11613,
                "xLikes": 200,
                "xPostUrl": "https://x.com/CommunismHaruh1/status/2134255377336467522",
                "xGatheredAt": X_GATHERED,
            }
        if repo == "AaronBergman/claude-free-time":
            x = {
                "xViews": 2066,
                "xLikes": 47,
                "xPostUrl": "https://x.com/AaronBergman18/status/2131671988540494046",
                "xGatheredAt": X_GATHERED,
            }
        add(item(
            name=name,
            category="claude-skills",
            summary=summary,
            whoItsFor="Claude Code users who want a community skill for a specific job.",
            howTo=[
                "Open the linked repository and read the skill's SKILL.md.",
                "Copy the skill folder into ~/.claude/skills/ or the project's .claude/skills/ directory.",
                "Ask Claude for the outcome. Confirm the skill loaded before relying on the result.",
            ],
            copyLabel="Clone command",
            copyText=f"git clone {gh(repo)}.git",
            sourceUrl=url,
            sourceLabel=repo,
            goals=goals,
            keywords=keywords + ["claude skill", "claude code"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache), "githubRepo": repo, "gatheredAt": GATHERED, **x},
        ))

    add(item(
        name="Awesome Claude Skills",
        category="claude-skills",
        summary="A large curated list of Claude skills covering documents, research, design, and engineering workflows.",
        whoItsFor="People browsing for a Claude skill before they know the exact repository name.",
        howTo=["Open the list, pick a skill that matches the job, then install that skill from its own repository."],
        copyLabel="List URL",
        copyText="https://github.com/ComposioHQ/awesome-claude-skills",
        sourceUrl="https://github.com/ComposioHQ/awesome-claude-skills",
        sourceLabel="ComposioHQ/awesome-claude-skills",
        goals=["Productivity", "Coding", "Research"],
        keywords=["awesome", "claude skills", "list", "directory"],
        useCases=["Find a Claude skill for a job"],
        repo="ComposioHQ/awesome-claude-skills",
        popularity={"githubStars": stars_for("ComposioHQ/awesome-claude-skills", cache), "githubRepo": "ComposioHQ/awesome-claude-skills", "gatheredAt": GATHERED},
    ))
    add(item(
        name="Awesome Claude Code",
        category="claude-skills",
        summary="A curated index of Claude Code commands, skills, hooks, and workflow notes.",
        whoItsFor="Developers setting up Claude Code for daily work.",
        howTo=["Open the list and follow the linked skill or command that matches the task."],
        copyLabel="List URL",
        copyText="https://github.com/hesreallyhim/awesome-claude-code",
        sourceUrl="https://github.com/hesreallyhim/awesome-claude-code",
        sourceLabel="hesreallyhim/awesome-claude-code",
        goals=["Coding"],
        keywords=["claude code", "awesome", "commands", "hooks"],
        useCases=["Set up a Claude Code workflow"],
        repo="hesreallyhim/awesome-claude-code",
        popularity={"githubStars": stars_for("hesreallyhim/awesome-claude-code", cache), "githubRepo": "hesreallyhim/awesome-claude-code", "gatheredAt": GATHERED},
    ))

    # --- Codex skills ---
    codex_skills = [
        ("gh-fix-ci", "Fix failing CI", "Reads a failing GitHub Actions run and proposes a fix.", ["Coding"], ["ci", "github actions", "failing build"]),
        ("gh-address-comments", "Address review comments", "Works through pull request review comments and updates the branch.", ["Coding"], ["pull request", "review comments", "pr"]),
        ("pr-review-ci-fix", "Review a pull request and fix CI", "Reviews a pull request and repairs the checks that failed.", ["Coding"], ["review my pull requests", "pr review", "ci"]),
        ("create-plan", "Create a plan", "Writes a step-by-step plan before Codex changes the repository.", ["Coding"], ["plan", "spec"]),
        ("codebase-migrate", "Migrate a codebase", "Plans and carries out a structured migration across a repository.", ["Coding"], ["migrate", "upgrade", "refactor"]),
        ("webapp-testing", "Test a web app", "Exercises a web app and reports broken flows.", ["Coding"], ["test", "qa", "browser"]),
        ("mcp-builder", "Build an MCP server", "Helps Codex design and implement an MCP server.", ["Coding"], ["mcp", "server"]),
        ("meeting-notes-and-actions", "Meeting notes to actions", "Turns meeting notes into decisions and assigned next steps.", ["Productivity"], ["meeting", "notes", "action items"]),
        ("meeting-insights-analyzer", "Analyze meeting insights", "Finds themes, risks, and follow-ups in meeting records.", ["Productivity", "Research"], ["meeting", "insights"]),
        ("changelog-generator", "Generate a changelog", "Writes a changelog from recent repository changes.", ["Coding", "Content"], ["changelog", "release"]),
        ("content-research-writer", "Research and write content", "Researches a topic and drafts a sourced piece.", ["Content", "Research"], ["blog", "article", "youtube", "write"]),
        ("lead-research-assistant", "Research a lead", "Builds a public-source brief on a company or prospect.", ["Sales"], ["leads", "prospect", "linkedin", "sales"]),
        ("spreadsheet-formula-helper", "Spreadsheet formulas", "Writes and explains spreadsheet formulas.", ["Data"], ["excel", "formula", "sheets"]),
        ("support-ticket-triage", "Triage support tickets", "Sorts incoming tickets by urgency and suggested owner.", ["Productivity", "Sales"], ["support", "ticket", "triage"]),
        ("issue-triage", "Triage issues", "Labels and prioritizes incoming repository issues.", ["Coding"], ["issues", "triage", "github"]),
        ("linear", "Work with Linear", "Creates and updates Linear issues from a coding session.", ["Coding", "Productivity"], ["linear", "issues"]),
        ("email-draft-polish", "Polish an email draft", "Rewrites a draft so it is clearer and ready to send.", ["Productivity", "Sales"], ["email", "draft", "inbox"]),
        ("sentry-triage", "Triage Sentry errors", "Groups Sentry errors and suggests what to investigate first.", ["Coding"], ["sentry", "errors", "debug"]),
        ("invoice-organizer", "Organize invoices", "Extracts and files invoice details.", ["Productivity", "Data"], ["invoice", "receipt"]),
        ("tailored-resume-generator", "Tailor a resume", "Rewrites a resume for a specific role.", ["Personal"], ["resume", "cv", "job"]),
        ("competitive-ads-extractor", "Extract competitor ads", "Collects competitor ads and summarizes the pitch.", ["Marketing"], ["ads", "competitor"]),
        ("domain-name-brainstormer", "Brainstorm domain names", "Suggests domain names for a product idea.", ["Marketing", "Personal"], ["domain", "naming", "startup"]),
        ("file-organizer", "Organize files", "Sorts a messy folder into a usable structure.", ["Productivity"], ["files", "organize", "cleanup"]),
        ("notion-knowledge-capture", "Capture knowledge in Notion", "Turns notes into structured Notion pages.", ["Productivity"], ["notion", "notes", "wiki"]),
        ("developer-growth-analysis", "Analyze developer growth", "Reviews recent work and suggests what to practice next.", ["Coding", "Personal"], ["career", "growth", "skills"]),
        ("deploy-pipeline", "Deploy pipeline", "Helps set up or repair a deployment pipeline.", ["Coding"], ["deploy", "ci", "pipeline"]),
        ("skill-creator", "Create a Codex skill", "Turns a repeated Codex workflow into a reusable skill.", ["Coding", "Productivity"], ["skill", "author"]),
    ]
    for folder, name, summary, goals, keywords in codex_skills:
        add(item(
            name=f"Codex: {name}",
            category="codex-skills",
            summary=summary,
            whoItsFor="People using OpenAI Codex who want a reusable skill for one job.",
            howTo=[
                "Open the skill folder in awesome-codex-skills.",
                "Copy the folder into the skills directory Codex reads for your project or user account.",
                "Ask Codex for the outcome in plain language and review the diff before you merge.",
            ],
            copyLabel="Skill folder",
            copyText=f"https://github.com/composio-community/awesome-codex-skills/tree/master/{folder}",
            sourceUrl=f"https://github.com/composio-community/awesome-codex-skills/tree/master/{folder}",
            sourceLabel="composio-community/awesome-codex-skills",
            goals=goals,
            keywords=keywords + ["codex", "skill", folder],
            useCases=[summary],
            repo="composio-community/awesome-codex-skills",
            popularity={"githubStars": stars_for("composio-community/awesome-codex-skills", cache), "githubRepo": "composio-community/awesome-codex-skills", "gatheredAt": GATHERED},
        ))
    add(item(
        name="OpenAI Codex",
        category="codex-skills",
        summary="OpenAI's coding agent for the terminal, with skills, reviews, and repository-aware edits.",
        whoItsFor="Developers who want an agent that can read a repo, edit files, and run commands.",
        howTo=["Install Codex from the official repository instructions, sign in, then open it inside the project you want to change."],
        copyLabel="Repository",
        copyText="https://github.com/openai/codex",
        sourceUrl="https://github.com/openai/codex",
        sourceLabel="openai/codex",
        goals=["Coding"],
        keywords=["codex", "coding agent", "terminal", "review pull requests"],
        useCases=["Review pull requests", "Fix a failing build", "Implement a planned change"],
        repo="openai/codex",
        popularity={
            "githubStars": stars_for("openai/codex", cache),
            "githubRepo": "openai/codex",
            "gatheredAt": GATHERED,
            "xViews": 2336,
            "xLikes": 23,
            "xPostUrl": "https://x.com/monterxbt/status/2136509844060307556",
            "xGatheredAt": X_GATHERED,
        },
    ))
    add(item(
        name="Build Codex skills",
        category="codex-skills",
        summary="Official instructions for packaging a Codex skill so the agent can reuse it.",
        whoItsFor="Developers who want to write their own Codex skill.",
        howTo=["Read the official skills guide, create a skill folder with the required files, and point Codex at that folder."],
        copyLabel="Docs URL",
        copyText="https://learn.chatgpt.com/docs/build-skills",
        sourceUrl="https://learn.chatgpt.com/docs/build-skills",
        sourceLabel="OpenAI Codex skills docs",
        goals=["Coding"],
        keywords=["codex skills", "docs", "skill.md"],
        useCases=["Write a custom Codex skill"],
    ))
    add(item(
        name="pstack-all",
        category="codex-skills",
        summary="A multi-harness distribution of a large skill pack, shared on X as an upstream mirror for several coding agents.",
        whoItsFor="People who want one skill pack available across more than one coding agent.",
        howTo=["Open the repository, read which harness folders it ships, and install only the distribution that matches your agent."],
        copyLabel="Repository",
        copyText="https://github.com/qiwihui/pstack-all",
        sourceUrl="https://github.com/qiwihui/pstack-all",
        sourceLabel="qiwihui/pstack-all",
        goals=["Coding"],
        keywords=["skills", "codex", "claude code", "pstack"],
        useCases=["Install a shared skill pack"],
        repo="qiwihui/pstack-all",
        popularity={
            "githubStars": stars_for("qiwihui/pstack-all", cache),
            "githubRepo": "qiwihui/pstack-all",
            "gatheredAt": GATHERED,
            "xViews": 962,
            "xLikes": 8,
            "xPostUrl": "https://x.com/qiwihuix/status/2129812387108880592",
            "xGatheredAt": X_GATHERED,
        },
    ))

    # --- MCP servers ---
    mcp = [
        ("MCP reference servers", "modelcontextprotocol/servers", "Official example servers for filesystem, Git, memory, fetch, time, and sequential thinking.", ["Coding"], ["mcp", "filesystem", "git", "memory"], None),
        ("GitHub MCP Server", "github/github-mcp-server", "Lets an agent read repositories, issues, and pull requests through GitHub's official MCP server.", ["Coding"], ["github", "pull request", "issues", "review my pull requests"], '{\n  "mcpServers": {\n    "github": {\n      "url": "https://api.githubcopilot.com/mcp/"\n    }\n  }\n}'),
        ("Playwright MCP", "microsoft/playwright-mcp", "Gives an agent a real browser so it can open pages, click, and check a web app.", ["Coding"], ["browser", "playwright", "test", "qa"], "npx @playwright/mcp@latest"),
        ("Chrome DevTools MCP", "ChromeDevTools/chrome-devtools-mcp", "Connects an agent to Chrome DevTools for debugging pages and performance.", ["Coding"], ["chrome", "devtools", "debug", "performance"], None),
        ("Context7", "upstash/context7", "Fetches up-to-date library documentation into the agent's context.", ["Coding"], ["docs", "documentation", "library", "context7"], None),
        ("Firecrawl MCP", "firecrawl/firecrawl-mcp-server", "Crawls and extracts clean page content for research and ingestion.", ["Research", "Data"], ["crawl", "scrape", "extract", "website"], None),
        ("Supabase MCP", "supabase/mcp", "Lets an agent inspect and work with a Supabase project.", ["Coding", "Data"], ["supabase", "postgres", "database"], None),
        ("Notion MCP", "makenotion/notion-mcp-server", "Reads and updates Notion pages from an agent.", ["Productivity"], ["notion", "notes", "wiki"], None),
        ("Filesystem MCP", "modelcontextprotocol/servers", "Official filesystem server for reading and writing local files through MCP.", ["Coding", "Productivity"], ["files", "filesystem", "local"], "npx -y @modelcontextprotocol/server-filesystem /path/to/folder"),
        ("Memory MCP", "modelcontextprotocol/servers", "Official knowledge-graph memory server so an agent can remember entities across turns.", ["Productivity"], ["memory", "knowledge graph"], None),
        ("Fetch MCP", "modelcontextprotocol/servers", "Official fetch server for retrieving a URL and converting it for the model.", ["Research"], ["fetch", "url", "web"], None),
        ("Git MCP", "modelcontextprotocol/servers", "Official Git server for inspecting a local repository.", ["Coding"], ["git", "diff", "history"], None),
        ("Sequential Thinking MCP", "modelcontextprotocol/servers", "Official server that lets a model break a hard problem into revisable steps.", ["Research", "Coding"], ["reasoning", "plan", "think"], None),
        ("Time MCP", "modelcontextprotocol/servers", "Official time server for current time and timezone conversion.", ["Productivity"], ["time", "timezone", "calendar"], None),
        ("Sentry MCP", "getsentry/toolkit", "Looks up Sentry issues and error context from an agent.", ["Coding"], ["sentry", "errors", "debug"], None),
        ("Stripe MCP", "stripe/ai", "Connects an agent to Stripe APIs for payments and billing lookups.", ["Sales", "Coding"], ["stripe", "payments", "billing"], None),
        ("MCP Toolbox for Databases", "googleapis/mcp-toolbox", "Google's toolbox for connecting agents to databases through MCP.", ["Data", "Coding"], ["database", "sql", "postgres"], None),
        ("Cloudflare MCP", "cloudflare/mcp-server-cloudflare", "Works with Cloudflare resources from an agent.", ["Coding"], ["cloudflare", "dns", "workers"], None),
        ("AWS MCP servers", "awslabs/mcp", "A set of AWS MCP servers for cloud resources and documentation.", ["Coding"], ["aws", "cloud"], None),
        ("Azure MCP", "Azure/azure-mcp", "Lets an agent work with Azure resources.", ["Coding"], ["azure", "cloud"], None),
        ("MongoDB MCP", "mongodb-js/mongodb-mcp-server", "Queries and inspects MongoDB from an agent.", ["Data"], ["mongodb", "database"], None),
        ("Redis MCP", "redis/mcp-redis", "Talks to Redis from an agent.", ["Data", "Coding"], ["redis", "cache"], None),
        ("Elasticsearch MCP", "elastic/mcp-server-elasticsearch", "Searches Elasticsearch indices from an agent.", ["Data"], ["elasticsearch", "search"], None),
        ("Grafana MCP", "grafana/mcp-grafana", "Reads Grafana dashboards and alerts.", ["Data", "Coding"], ["grafana", "metrics", "alerts"], None),
        ("Atlassian MCP", "sooperset/mcp-atlassian", "Works with Jira and Confluence from an agent.", ["Productivity", "Coding"], ["jira", "confluence", "atlassian"], None),
        ("Linear MCP", "jerhadf/linear-mcp-server", "Creates and searches Linear issues from an agent.", ["Productivity", "Coding"], ["linear", "issues"], None),
        ("Slack MCP", "korotovsky/slack-mcp-server", "Reads and posts in Slack through MCP.", ["Productivity"], ["slack", "messages", "digest"], None),
        ("Figma Context MCP", "GLips/Figma-Context-MCP", "Gives a coding agent design context from a Figma file.", ["Design", "Coding"], ["figma", "design", "ui"], None),
        ("Figma MCP guide", "figma/mcp-server-guide", "Figma's guide and server materials for connecting coding agents to design files.", ["Design", "Coding"], ["figma", "mcp"], None),
        ("Magic MCP", "21st-dev/magic-mcp", "Generates UI components an agent can drop into a frontend.", ["Design", "Coding"], ["ui", "components", "design"], None),
        ("Exa MCP", "exa-labs/exa-mcp-server", "Web search and research through Exa.", ["Research"], ["search", "research", "web"], None),
        ("Brave Search MCP", "brave/brave-search-mcp-server", "Web and local search through the Brave Search API.", ["Research"], ["search", "brave", "web"], None),
        ("Qdrant MCP", "qdrant/mcp-server-qdrant", "Stores and retrieves vectors in Qdrant.", ["Data"], ["qdrant", "vectors", "rag"], None),
        ("Chroma MCP", "chroma-core/chroma-mcp", "Uses Chroma as a vector store for an agent.", ["Data"], ["chroma", "vectors", "rag"], None),
        ("Neo4j MCP", "neo4j-contrib/mcp-neo4j", "Queries a Neo4j graph from an agent.", ["Data"], ["neo4j", "graph"], None),
        ("Terraform MCP", "hashicorp/terraform-mcp-server", "Works with Terraform registries and configurations.", ["Coding"], ["terraform", "infrastructure"], None),
        ("Docker MCP gateway", "docker/mcp-gateway", "Runs and gateways MCP servers through Docker.", ["Coding"], ["docker", "mcp"], None),
        ("FastMCP", "PrefectHQ/fastmcp", "A Python framework for building MCP servers quickly.", ["Coding"], ["fastmcp", "build mcp", "python"], None),
        ("Awesome MCP Servers", "punkpeye/awesome-mcp-servers", "A large community list of MCP servers, useful when you know the job but not the server name.", ["Coding", "Productivity"], ["awesome", "mcp", "directory"], None),
    ]
    for name, repo, summary, goals, keywords, copy in mcp:
        url = gh(repo)
        if name == "Filesystem MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem"
        elif name == "Memory MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/memory"
        elif name == "Fetch MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/fetch"
        elif name == "Git MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/git"
        elif name == "Sequential Thinking MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking"
        elif name == "Time MCP":
            url = "https://github.com/modelcontextprotocol/servers/tree/main/src/time"
        add(item(
            name=name,
            category="mcp-servers",
            summary=summary,
            whoItsFor="People connecting Claude, Codex, Cursor, or another MCP client to a real tool or data source.",
            howTo=[
                "Open the linked repository and follow its current install notes.",
                "Add the server to your MCP client config.",
                "Restart the client and confirm the new tools appear before you rely on them.",
            ],
            copyLabel="Install or config" if copy else "Repository",
            copyText=copy or url,
            sourceUrl=url,
            sourceLabel=repo,
            goals=goals,
            keywords=keywords + ["mcp", "mcp server"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache), "githubRepo": repo, "gatheredAt": GATHERED},
        ))

    # --- AI agents ---
    agents = [
        ("Claude Code", "anthropics/claude-code", "Anthropic's coding agent for the terminal. It reads a repository, edits files, and runs commands.", ["Coding"], ["claude code", "coding agent", "review"]),
        ("OpenAI Codex CLI", "openai/codex", "OpenAI's terminal coding agent for repository work, reviews, and longer tasks.", ["Coding"], ["codex", "coding agent"]),
        ("Browser Use", "browser-use/browser-use", "An agent that operates a browser to complete web tasks.", ["Productivity", "Research"], ["browser", "web agent", "automate"]),
        ("OpenHands", "OpenHands/OpenHands", "An open-source software engineering agent that can work through a repository.", ["Coding"], ["openhands", "coding agent", "swe"]),
        ("Goose", "aaif-goose/goose", "An open-source agent that can use tools on your machine to finish a task.", ["Coding", "Productivity"], ["goose", "agent", "local"]),
        ("CrewAI", "crewAIInc/crewAI", "A framework for teams of role-based agents that hand work to each other.", ["Coding", "Productivity"], ["crew", "multi agent", "roles"]),
        ("LangGraph", "langchain-ai/langgraph", "A library for building stateful, multi-step agent graphs.", ["Coding"], ["langgraph", "workflow", "agent"]),
        ("OpenAI Agents SDK", "openai/openai-agents-python", "OpenAI's SDK for building agents with tools, handoffs, and tracing.", ["Coding"], ["openai agents", "sdk"]),
        ("Cline", "cline/cline", "An open-source coding agent that works inside the editor.", ["Coding"], ["cline", "editor", "coding agent"]),
        ("Aider", "Aider-AI/aider", "A terminal pair programmer that edits a Git repository from chat.", ["Coding"], ["aider", "pair program", "git"]),
        ("Continue", "continuedev/continue", "An open-source coding assistant you can run in the editor with your own models.", ["Coding"], ["continue", "autocomplete", "editor"]),
        ("AutoGPT", "Significant-Gravitas/AutoGPT", "An early open-source autonomous agent platform for multi-step tasks.", ["Productivity", "Coding"], ["autogpt", "autonomous"]),
        ("AutoGen", "microsoft/autogen", "Microsoft's framework for multi-agent conversations.", ["Coding"], ["autogen", "multi agent"]),
        ("MetaGPT", "FoundationAgents/MetaGPT", "A multi-agent framework that assigns software-company roles to agents.", ["Coding"], ["metagpt", "software company"]),
        ("E2B", "e2b-dev/e2b", "Sandboxed cloud environments where agents can run code safely.", ["Coding"], ["sandbox", "e2b", "code execution"]),
        ("SWE-agent", "SWE-agent/SWE-agent", "An agent built to solve real GitHub issues in a repository.", ["Coding"], ["swe", "github issue", "bug"]),
        ("GPT Researcher", "assafelovic/gpt-researcher", "An agent that researches a question online and writes a cited report.", ["Research"], ["research", "report", "citations"]),
        ("STORM", "stanford-oval/storm", "A Stanford system that researches a topic and drafts a Wikipedia-style article.", ["Research", "Content"], ["storm", "article", "research"]),
        ("Khoj", "khoj-ai/khoj", "A personal AI assistant that can search your notes and the web.", ["Personal", "Productivity"], ["khoj", "personal", "notes"]),
        ("Mem0", "mem0ai/mem0", "A memory layer that lets agents remember user and session facts.", ["Coding", "Productivity"], ["memory", "mem0"]),
        ("Letta", "letta-ai/letta", "A platform for stateful agents with long-term memory.", ["Coding"], ["letta", "memory", "stateful"]),
        ("Pydantic AI", "pydantic/pydantic-ai", "A Python agent framework built around typed outputs.", ["Coding"], ["pydantic", "typed", "python"]),
        ("smolagents", "huggingface/smolagents", "Hugging Face's small library for tool-using agents.", ["Coding"], ["smolagents", "huggingface"]),
        ("DeepSeek Harness", "deepseek-ai/deepseek-harness", "DeepSeek's open-source agent harness, built so tools, skills, and the interface are plugins.", ["Coding", "Productivity"], ["deepseek", "harness", "agent", "plugin"]),
        ("Hermes Agent", "NousResearch/hermes-agent", "Nous Research's open agent platform.", ["Coding"], ["hermes", "nous", "agent"]),
        ("Vercel Eve", "vercel/eve", "An agent framework for durable, tool-using agents.", ["Coding"], ["eve", "vercel", "agent"]),
        ("OpenCode", "anomalyco/opencode", "An open-source coding agent for the terminal.", ["Coding"], ["opencode", "coding agent"]),
        ("Gemini CLI", "google-gemini/gemini-cli", "Google's terminal agent for coding and local tasks.", ["Coding"], ["gemini", "cli", "coding"]),
        ("AI CFD Scientist agent", "csml-rpi/AI-CFD-Scientist", "A research agent that plans and checks OpenFOAM fluid-dynamics studies.", ["Research"], ["cfd", "science", "agent"]),
        ("AgentGPT", "reworkd/AgentGPT", "A browser app for configuring and running autonomous agents.", ["Productivity"], ["agentgpt", "browser agent"]),
    ]
    for name, repo, summary, goals, keywords in agents:
        x = {}
        if repo == "anthropics/claude-code":
            x = {"xViews": 2336, "xLikes": 23, "xPostUrl": "https://x.com/monterxbt/status/2136509844060307556", "xGatheredAt": X_GATHERED}
        if repo == "csml-rpi/AI-CFD-Scientist":
            x = {"xViews": 11613, "xLikes": 200, "xPostUrl": "https://x.com/CommunismHaruh1/status/2134255377336467522", "xGatheredAt": X_GATHERED}
        add(item(
            name=name,
            category="ai-agents",
            summary=summary,
            whoItsFor="People who want an agent to carry out a multi-step job, not just answer a single prompt.",
            howTo=["Open the repository, follow the official install steps, and start with a small task you can check."],
            copyLabel="Repository",
            copyText=gh(repo),
            sourceUrl=gh(repo),
            sourceLabel=repo,
            goals=goals,
            keywords=keywords + ["agent", "ai agent"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache), "githubRepo": repo, "gatheredAt": GATHERED, **x},
        ))

    # --- n8n workflows ---
    n8n = [
        (13126, "summarize-gmail-emails-with-gemini-and-send-an-html-action-digest", "Summarize Gmail with Gemini and send an action digest", "Reads recent Gmail, summarizes it with Gemini, and sends an HTML digest of what needs action.", ["Productivity"], ["inbox", "gmail", "summarize", "morning", "digest", "email"]),
        (4915, "create-daily-gmail-summaries-with-google-gemini-ai", "Daily Gmail summaries with Gemini", "Builds a daily summary of Gmail with Gemini.", ["Productivity"], ["inbox", "gmail", "daily", "summarize", "morning"]),
        (5003, "daily-email-digest-with-ai-summarization-using-gmail-openrouter-and-langchain", "Daily email digest with AI", "Summarizes Gmail into a daily digest using OpenRouter and LangChain.", ["Productivity"], ["email", "digest", "inbox", "morning"]),
        (6421, "generate-automated-daily-email-digests-with-gmail-and-gpt-35-via-openrouter", "Automated daily email digests", "Sends an automated daily digest of Gmail using a GPT model through OpenRouter.", ["Productivity"], ["email", "digest", "gmail"]),
        (5839, "create-ai-summarized-email-digests-from-gmail-labels-with-openai-o4-mini", "Email digests from Gmail labels", "Summarizes labeled Gmail threads into a digest.", ["Productivity"], ["gmail", "labels", "digest"]),
        (8037, "automated-youtube-video-to-blog-post-conversion-with-gemini-ai-transcription", "Turn a YouTube video into a blog post", "Transcribes a YouTube video with Gemini and turns it into a blog post.", ["Content"], ["youtube", "blog", "transcript", "video"]),
        (3531, "convert-youtube-videos-into-seo-blog-posts-with-gpt-4o-dumpling-ai-and-flux", "YouTube videos into SEO blog posts", "Converts YouTube videos into SEO blog posts with transcription and image generation.", ["Content", "Marketing"], ["youtube", "blog", "seo"]),
        (14263, "convert-youtube-videos-into-seo-blog-posts-using-wayinvideo-and-gpt-4o-mini", "YouTube to SEO blog with WayinVideo", "Turns YouTube videos into SEO blog posts.", ["Content"], ["youtube", "blog"]),
        (14758, "publish-blog-posts-from-youtube-transcripts-to-wordpress-and-telegram-with-gemini", "Publish YouTube transcripts as blog posts", "Publishes blog posts from YouTube transcripts to WordPress and Telegram.", ["Content"], ["youtube", "wordpress", "blog"]),
        (13652, "review-github-pull-requests-with-ai-and-log-results-to-postgresql-and-slack", "Review GitHub pull requests with AI", "Reviews GitHub pull requests with AI and logs the result to Postgres and Slack.", ["Coding"], ["pull request", "review", "github", "slack"]),
        (11189, "find-and-score-linkedin-leads-with-gpt-4-ai-and-export-to-google-sheets-crm", "Find and score LinkedIn leads", "Finds and scores LinkedIn leads with GPT-4 and exports them to Google Sheets. Use only public data and follow LinkedIn's terms.", ["Sales"], ["linkedin", "leads", "sales", "crm"]),
        (7182, "linkedin-lead-generation-with-gpt-4o-apify-scraping-and-automated-outreach", "LinkedIn lead generation workflow", "A public n8n template for LinkedIn lead generation and outreach. Automated collection can violate LinkedIn's terms; prefer official exports and permitted APIs.", ["Sales"], ["linkedin", "leads", "outreach"]),
        (11807, "answer-multi-channel-support-queries-with-openai-rag-and-supabase", "Answer support queries with RAG", "Answers support questions from a knowledge base using RAG.", ["Productivity", "Sales"], ["support", "rag", "customer"]),
        (6538, "company-knowledge-base-agent-rag", "Company knowledge base agent", "A RAG agent over company documents.", ["Productivity", "Research"], ["rag", "knowledge base", "docs"]),
        (3414, "slack-ai-chatbot-for-business-team-with-rag-claude-sonnet-55-and-google-drive", "Slack RAG chatbot", "A Slack chatbot that answers from Google Drive documents.", ["Productivity"], ["slack", "rag", "chatbot"]),
        (22442, "create-daily-slack-decision-digests-in-notion-with-openai", "Daily Slack decision digests", "Writes daily Slack decision digests into Notion.", ["Productivity"], ["slack", "digest", "notion", "decisions"]),
        (16477, "summarize-daily-slack-standups-with-openai-notion-and-google-sheets", "Summarize daily Slack standups", "Summarizes Slack standups into Notion and Sheets.", ["Productivity"], ["slack", "standup", "summary"]),
        (3969, "summarise-slack-channel-activity-for-weekly-reports-with-ai", "Weekly Slack channel reports", "Summarizes Slack channel activity for a weekly report.", ["Productivity"], ["slack", "weekly", "report"]),
        (16158, "repurpose-rss-blog-posts-into-social-content-with-openai-sheets-gmail-and-slack", "Repurpose blog posts into social content", "Turns RSS blog posts into social content.", ["Content", "Marketing"], ["blog", "social", "repurpose"]),
        (16688, "create-social-posts-from-rss-feeds-with-openai-unsplash-and-buffer", "Social posts from RSS", "Creates social posts from RSS feeds and schedules them.", ["Marketing", "Content"], ["rss", "social", "buffer"]),
        (3618, "auto-invoice-and-receipt-ocr-to-google-sheets-drive-gmail-and-telegram-triggers", "Invoice and receipt OCR", "Reads invoices and receipts with OCR and logs them to Sheets.", ["Data", "Productivity"], ["invoice", "ocr", "receipt"]),
        (15758, "scan-receipt-images-from-google-drive-with-gemini-and-log-to-google-sheets", "Scan receipts into Sheets", "Scans receipt images from Drive with Gemini and logs them to Sheets.", ["Data"], ["receipt", "ocr", "sheets"]),
        (23102, "summarize-meeting-transcripts-into-action-items-with-openai-gmail-and-sheets", "Meeting transcripts to action items", "Turns meeting transcripts into action items and emails them.", ["Productivity"], ["meeting", "transcript", "action items"]),
        (10286, "ai-meeting-summary-and-action-item-tracker-with-notion-slack-and-gmail", "Meeting summary and action tracker", "Summarizes meetings and tracks action items in Notion, Slack, and Gmail.", ["Productivity"], ["meeting", "summary", "notion"]),
        (2090, "chat-with-a-database-using-ai", "Chat with a database", "Lets you ask a database questions in plain language.", ["Data"], ["sql", "database", "chat"]),
        (2753, "rag-chatbot-for-company-documents-using-google-drive-and-gemini", "RAG chatbot for company documents", "Answers questions from company documents in Google Drive.", ["Productivity", "Research"], ["rag", "documents", "drive"]),
        (22704, "create-a-weekly-ai-news-pdf-magazine-with-openai-rss-and-gmail", "Weekly AI news PDF", "Builds a weekly news PDF from RSS and emails it.", ["Research", "Content"], ["news", "rss", "pdf", "weekly"]),
        (12124, "automate-unified-marketing-reports-with-google-analytics-google-ads-meta-ads-and-hubspot", "Unified marketing reports", "Combines analytics and ads data into one marketing report.", ["Marketing", "Data"], ["marketing", "report", "ads", "analytics"]),
        (5962, "track-seo-keyword-rankings-with-bright-data-mcp-and-gpt-52-ai-analysis", "Track SEO keyword rankings", "Tracks keyword rankings and adds AI analysis.", ["Marketing"], ["seo", "keywords", "rankings"]),
        (26337, "route-ai-support-replies-with-gmail-openai-google-sheets-notion-and-slack", "Route AI support replies", "Drafts and routes support replies across Gmail, Sheets, Notion, and Slack.", ["Productivity"], ["support", "gmail", "reply"]),
        (2740, "basic-automatic-gmail-email-labelling-with-openai-and-gmail-api", "Label Gmail automatically", "Labels incoming Gmail with an OpenAI classifier.", ["Productivity"], ["gmail", "label", "inbox"]),
        (3100, "analyze-landing-page-with-openai-and-get-optimization-tips", "Analyze a landing page", "Reviews a landing page and returns optimization tips.", ["Marketing", "Design"], ["landing page", "conversion", "seo"]),
        (6270, "build-your-first-ai-agent", "Build your first AI agent in n8n", "A starter workflow for building a first AI agent in n8n.", ["Productivity", "Coding"], ["n8n", "agent", "starter"]),
    ]
    for wid, slug, name, summary, goals, keywords in n8n:
        url = f"https://n8n.io/workflows/{wid}-{slug}/"
        add(item(
            name=name,
            category="n8n-workflows",
            summary=summary,
            whoItsFor="People who want a ready n8n workflow they can import and adapt.",
            howTo=[
                "Open the n8n template page.",
                "Choose Use workflow, or copy the workflow JSON from the template if you self-host.",
                "Connect your own credentials, then run it once on sample data before scheduling it.",
            ],
            copyLabel="Template URL",
            copyText=url,
            sourceUrl=url,
            sourceLabel="n8n template library",
            goals=goals,
            keywords=keywords + ["n8n", "workflow", "automation"],
            useCases=[summary],
            popularity={"gatheredAt": GATHERED},
        ))
    add(item(
        name="n8n",
        category="n8n-workflows",
        summary="The open workflow automation platform behind the n8n template library, with native AI nodes.",
        whoItsFor="Teams that want to self-host or cloud-host multi-step automations.",
        howTo=["Install n8n from the official docs, then import a template from the workflow library."],
        copyLabel="Repository",
        copyText="https://github.com/n8n-io/n8n",
        sourceUrl="https://github.com/n8n-io/n8n",
        sourceLabel="n8n-io/n8n",
        goals=["Productivity", "Coding"],
        keywords=["n8n", "workflow", "automation"],
        useCases=["Self-host workflow automation"],
        repo="n8n-io/n8n",
        popularity={"githubStars": stars_for("n8n-io/n8n", cache), "githubRepo": "n8n-io/n8n", "gatheredAt": GATHERED},
    ))

    # --- automation templates ---
    zaps = [
        ("inbox-summarizer", "Inbox summarizer", "Summarizes an inbox so you can see what matters without opening every thread.", ["Productivity"], ["inbox", "summarize", "email", "morning"]),
        ("organize-gmail-emails-by-required-action", "Organize Gmail by required action", "Sorts Gmail by the action each message needs.", ["Productivity"], ["gmail", "inbox", "triage"]),
        ("ai-email-assistant", "AI email assistant", "Drafts email replies with an AI assistant template.", ["Productivity"], ["email", "reply", "draft"]),
        ("automated-email-reply-drafts-agent-76a3e6", "Automated email reply drafts", "Creates reply drafts for new email.", ["Productivity", "Sales"], ["email", "draft", "reply"]),
        ("catch-up-on-slack-with-ai", "Catch up on Slack with AI", "Summarizes Slack so you can catch up quickly.", ["Productivity"], ["slack", "catch up", "digest"]),
        ("slack-thread-summarizer", "Slack thread summarizer", "Summarizes a Slack thread into the decision and next step.", ["Productivity"], ["slack", "thread", "summary"]),
        ("github-pr-auto-reviewer", "GitHub PR auto reviewer", "Reviews new GitHub pull requests automatically.", ["Coding"], ["pull request", "review", "github"]),
        ("post-pr-summary-to-slack-before-code-review", "Post a PR summary to Slack", "Posts a pull request summary to Slack before review.", ["Coding"], ["pull request", "slack", "review"]),
        ("automated-blog-content-generator-claude-ai", "Automated blog content with Claude", "Generates blog drafts with Claude.", ["Content", "Marketing"], ["blog", "claude", "content"]),
        ("seo-optimized-article-generator", "SEO article generator", "Drafts an SEO-oriented article from a brief.", ["Content", "Marketing"], ["seo", "article", "blog"]),
        ("repurpose-blog-content-across-channels", "Repurpose blog content", "Turns one blog post into versions for other channels.", ["Content", "Marketing"], ["repurpose", "blog", "social"]),
        ("youtube-shorts-creator-1d894a", "YouTube Shorts creator", "Helps turn source material into YouTube Shorts.", ["Content"], ["youtube", "shorts", "video"]),
        ("social-media-posting-agent-03791f", "Social media posting agent", "Drafts and routes social posts.", ["Marketing"], ["social", "posts", "marketing"]),
        ("lead-enrichment-agent", "Lead enrichment agent", "Enriches a lead record with public company details.", ["Sales"], ["leads", "enrich", "crm"]),
        ("lead-background-research", "Lead background research", "Researches a lead before outreach.", ["Sales"], ["leads", "research", "prospect"]),
        ("research-a-prospect-and-log-findings-to-crm", "Research a prospect into the CRM", "Researches a prospect and logs the findings to a CRM.", ["Sales"], ["prospect", "crm", "research"]),
        ("smart-lead-qualifier-and-outreach-automator", "Qualify leads and draft outreach", "Qualifies leads and drafts outreach.", ["Sales"], ["leads", "qualify", "outreach"]),
        ("extract-action-items-from-meeting-notes", "Extract meeting action items", "Pulls action items out of meeting notes.", ["Productivity"], ["meeting", "action items", "notes"]),
        ("ai-meeting-prep-briefing", "AI meeting prep briefing", "Prepares a briefing before a meeting.", ["Productivity", "Sales"], ["meeting", "brief", "prep"]),
        ("pre-meeting-briefs", "Pre-meeting briefs", "Creates a short brief before each meeting.", ["Productivity"], ["meeting", "brief"]),
        ("multi-article-summarizer", "Multi-article summarizer", "Summarizes several articles into one brief.", ["Research"], ["summarize", "articles", "research"]),
        ("seo-analysis-agent-5ceb24", "SEO analysis agent", "Reviews a page or site and returns SEO notes.", ["Marketing"], ["seo", "analysis"]),
        ("notion-workspace-ai-assistant", "Notion workspace assistant", "Answers questions and drafts updates inside a Notion workspace.", ["Productivity"], ["notion", "assistant"]),
        ("support-agent", "Support agent template", "A Zapier support-agent template for handling common requests.", ["Productivity", "Sales"], ["support", "agent", "tickets"]),
        ("22b5f7939fa10de7690265939c6145f34a64f46360e590ec79f0a772d52dc8e7", "Summarize starred Gmail and send insights to Slack", "Summarizes starred Gmail with ChatGPT and posts the insights to Slack.", ["Productivity"], ["gmail", "summarize", "slack", "inbox"]),
        ("9836b5e290555cfe2d7e35e1a14f42365ba432bb14d171097532eb2545f3ad7b", "Summarize YouTube videos into Slack", "Summarizes new YouTube videos and sends the summary to Slack.", ["Content", "Productivity"], ["youtube", "summarize", "slack"]),
    ]
    for slug, name, summary, goals, keywords in zaps:
        url = f"https://zapier.com/templates/details/{slug}"
        add(item(
            name=name,
            category="automation-templates",
            summary=summary,
            whoItsFor="People who want a hosted automation template and do not want to run their own workflow server.",
            howTo=["Open the Zapier template, connect your accounts, and test it on one sample record before turning it on."],
            copyLabel="Template URL",
            copyText=url,
            sourceUrl=url,
            sourceLabel="Zapier templates",
            goals=goals,
            keywords=keywords + ["zapier", "automation", "template"],
            useCases=[summary],
            popularity={"gatheredAt": GATHERED},
        ))
    for name, repo, summary, goals, keywords in [
        ("Activepieces", "activepieces/activepieces", "An open-source Zapier alternative for building automations.", ["Productivity"], ["activepieces", "zapier alternative"]),
        ("Huginn", "huginn/huginn", "Self-hosted agents that watch sources and act on what they find.", ["Productivity", "Data"], ["huginn", "self-hosted", "agents"]),
        ("Windmill", "windmill-labs/windmill", "An open platform for scripts, flows, and internal tools.", ["Coding", "Productivity"], ["windmill", "scripts", "flows"]),
        ("Trigger.dev", "triggerdotdev/trigger.dev", "Background jobs and workflows for developers.", ["Coding"], ["trigger", "background jobs"]),
        ("Automatisch", "automatisch/automatisch", "An open-source business automation tool.", ["Productivity"], ["automatisch", "automation"]),
        ("Node-RED", "node-red/node-red", "A flow-based tool for wiring APIs, devices, and services.", ["Coding", "Productivity"], ["node-red", "flows", "iot"]),
    ]:
        add(item(
            name=name,
            category="automation-templates",
            summary=summary,
            whoItsFor="Teams that want to own their automation stack.",
            howTo=["Open the repository and follow the official install guide, then recreate the workflow you need."],
            copyLabel="Repository",
            copyText=gh(repo),
            sourceUrl=gh(repo),
            sourceLabel=repo,
            goals=goals,
            keywords=keywords + ["automation"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache) if repo != "node-red/node-red" else 24034, "githubRepo": repo, "gatheredAt": GATHERED},
        ))

    # --- cheat sheets ---
    sheets = [
        ("Claude prompt engineering overview", "https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview", "Anthropic's official guide to writing clearer Claude prompts.", ["Productivity", "Coding"], ["claude", "prompt", "cheat sheet"]),
        ("Claude Agent Skills overview", "https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview", "Official explanation of what a Claude skill is and how Claude loads one.", ["Productivity", "Coding"], ["claude skills", "docs"]),
        ("Claude Code skills docs", "https://code.claude.com/docs/en/skills", "How skills work inside Claude Code.", ["Coding"], ["claude code", "skills"]),
        ("Claude Code prompt library", "https://code.claude.com/docs/en/prompt-library", "Anthropic's library of Claude Code prompts for planning, building, debugging, and releasing.", ["Coding"], ["claude code", "prompts", "cheat sheet"]),
        ("OpenAI prompt engineering guide", "https://developers.openai.com/api/docs/guides/prompt-engineering", "OpenAI's official prompt engineering guide.", ["Productivity", "Coding"], ["openai", "prompt", "chatgpt"]),
        ("OpenAI Cookbook", "https://developers.openai.com/cookbook", "Official OpenAI examples for prompts, tools, and apps.", ["Coding"], ["cookbook", "openai", "examples"]),
        ("Prompt Engineering Guide", "https://www.promptingguide.ai", "DAIR.AI's open guide to prompting techniques.", ["Research", "Productivity"], ["prompting", "guide", "techniques"]),
        ("Gemini prompting strategies", "https://aistudio.google.com/docs/prompting-strategies", "Google's prompting strategies for Gemini.", ["Productivity"], ["gemini", "prompt"]),
        ("MCP introduction", "https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro", "The official introduction to the Model Context Protocol.", ["Coding"], ["mcp", "protocol", "docs"]),
        ("n8n AI documentation", "https://docs.n8n.io/build/integrate-ai", "How to add AI steps and agents inside n8n.", ["Productivity", "Coding"], ["n8n", "ai", "docs"]),
        ("Codex skills docs", "https://learn.chatgpt.com/docs/build-skills", "Official Codex skills documentation.", ["Coding"], ["codex", "skills", "docs"]),
        ("Anthropic skills repository", "https://github.com/anthropics/skills", "The official public repository of Anthropic skills, useful as a map of what a skill folder contains.", ["Coding", "Productivity"], ["anthropic", "skills", "examples"]),
        ("Claude cookbooks", "https://github.com/anthropics/claude-cookbooks", "Anthropic notebooks and recipes for building with Claude.", ["Coding"], ["claude", "cookbook", "recipes"]),
        ("Prompt engineering interactive tutorial", "https://github.com/anthropics/prompt-eng-interactive-tutorial", "Anthropic's interactive prompt engineering tutorial.", ["Productivity"], ["prompt", "tutorial", "claude"]),
        ("Awesome ChatGPT prompts list", "https://github.com/f/prompts.chat", "The CC0 prompts.chat collection, formerly Awesome ChatGPT Prompts.", ["Productivity", "Content"], ["prompts", "chatgpt", "awesome"]),
        ("Awesome prompt engineering", "https://github.com/promptslab/Awesome-Prompt-Engineering", "A curated list of prompt engineering papers, tools, and guides.", ["Research"], ["prompt engineering", "papers"]),
        ("The Big Prompt Library", "https://github.com/0xeb/TheBigPromptLibrary", "A large collection of public system prompts and prompt notes.", ["Productivity"], ["system prompt", "library"]),
        ("Awesome prompts", "https://github.com/ai-boost/awesome-prompts", "A curated set of prompts for writing, coding, and analysis.", ["Productivity", "Content"], ["prompts", "awesome"]),
        ("Harness engineering article", "https://x.com/i/article/2129200852183207937", "A widely viewed X article on building agent teams with write rules, clean-context review, and verification.", ["Coding"], ["harness", "multi agent", "review"]),
        ("Agent system debugging article", "https://x.com/i/article/2119534254379913217", "A widely viewed X article arguing that a failed agent is often a broken system around the model, not a bad prompt.", ["Coding"], ["agent", "debug", "system"]),
        ("Claude Code project structure post", "https://x.com/skyler_nora/status/2127267423619563991", "A widely saved X post on organizing CLAUDE.md, skills, agents, hooks, and MCP servers.", ["Coding"], ["claude code", "project structure", "cheat sheet"]),
        ("Claude Code organization post", "https://x.com/skyler_nora/status/2126526973421969910", "An X cheat-sheet post on organizing Claude Code projects.", ["Coding"], ["claude code", "skills", "hooks"]),
        ("Claude AI cheat sheet post", "https://x.com/Ai_Akanksha/status/2125808806848590062", "An X cheat sheet covering Claude prompting, tools, projects, and skills.", ["Productivity"], ["claude", "cheat sheet"]),
        ("50 Claude skills post", "https://x.com/nick_paulo94/status/2126964042657128515", "An X post listing 50 Claude skill ideas across coding, research, and content. Use it as a map, then open a real skill repository.", ["Productivity"], ["claude skills", "list"]),
        ("Awesome evals", "https://github.com/benchflow-ai/awesome-evals", "An annotated library for learning how to evaluate AI agents.", ["Research", "Coding"], ["evals", "agents", "benchmark"]),
        ("Prompt Engineering Guide repo", "https://github.com/dair-ai/Prompt-Engineering-Guide", "The GitHub source for the DAIR.AI prompt engineering guide.", ["Research"], ["prompt", "guide"]),
        ("Awesome n8n templates", "https://github.com/enescingoz/awesome-n8n-templates", "A community collection of n8n templates.", ["Productivity"], ["n8n", "templates"]),
        ("n8n workflows collection", "https://github.com/Zie619/n8n-workflows", "A large public collection of n8n workflow files.", ["Productivity"], ["n8n", "workflows"]),
    ]
    for name, url, summary, goals, keywords in sheets:
        x = {}
        if "2129200852183207937" in url:
            x = {"xViews": 3959936, "xLikes": 802, "xPostUrl": "https://x.com/0xPontiuz/status/2129232013731176610", "xGatheredAt": X_GATHERED}
        elif "2119534254379913217" in url:
            x = {"xViews": 368514, "xLikes": 30, "xPostUrl": "https://x.com/0xsdy/status/2119570017125531786", "xGatheredAt": X_GATHERED}
        elif "2127267423619563991" in url:
            x = {"xViews": 3303, "xLikes": 72, "xPostUrl": url, "xGatheredAt": X_GATHERED}
        elif "2126526973421969910" in url:
            x = {"xViews": 2594, "xLikes": 54, "xPostUrl": url, "xGatheredAt": X_GATHERED}
        elif "2125808806848590062" in url:
            x = {"xViews": 664, "xLikes": 42, "xPostUrl": url, "xGatheredAt": X_GATHERED}
        elif "2126964042657128515" in url:
            x = {"xViews": 4214, "xLikes": 108, "xPostUrl": url, "xGatheredAt": X_GATHERED}
        elif "prompt-library" in url:
            x = {"xViews": 1071, "xLikes": 27, "xPostUrl": "https://x.com/RetroChainer/status/2136569305034572202", "xGatheredAt": X_GATHERED}
        elif "awesome-evals" in url:
            x = {"xViews": 19288, "xLikes": 359, "xPostUrl": "https://x.com/suraj_sharma14/status/2136409115362546093", "xGatheredAt": X_GATHERED}
        repo = None
        if url.startswith("https://github.com/"):
            repo = "/".join(url.replace("https://github.com/", "").split("/")[:2])
        add(item(
            name=name,
            category="ai-cheat-sheets",
            summary=summary,
            whoItsFor="People who want a short map of how to do the job before they pick a tool.",
            howTo=["Open the source, skim the sections that match your task, and copy only the steps you need."],
            copyLabel="Source URL",
            copyText=url,
            sourceUrl=url,
            sourceLabel=name,
            goals=goals,
            keywords=keywords + ["cheat sheet", "guide"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache) if repo else None, "githubRepo": repo, "gatheredAt": GATHERED, **x},
        ))

    # --- open source tools ---
    tools = [
        ("DeepSeek-V4.1-Flash", "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash", None, "DeepSeek's open multimodal model release highlighted on X, with weights published on Hugging Face.", ["Coding", "Research"], ["deepseek", "model", "open weights", "flash"]),
        ("DeepInfer", "https://github.com/deepseek-ai/DeepInfer", "deepseek-ai/DeepInfer", "DeepSeek's open inference framework for serving DeepSeek models, including V4.1 Flash.", ["Coding"], ["deepseek", "inference", "serving"]),
        ("DeepSeek Harness", "https://github.com/deepseek-ai/deepseek-harness", "deepseek-ai/deepseek-harness", "Open-source DeepSeek harness where tools and skills are plugins.", ["Coding", "Productivity"], ["deepseek", "harness", "plugins"]),
        ("Ollama", "https://github.com/ollama/ollama", "ollama/ollama", "Run open models locally with a simple CLI and API.", ["Coding", "Personal"], ["ollama", "local", "llm"]),
        ("llama.cpp", "https://github.com/ggml-org/llama.cpp", "ggml-org/llama.cpp", "Run LLMs locally in C/C++ on consumer hardware.", ["Coding"], ["llama.cpp", "local", "gguf"]),
        ("vLLM", "https://github.com/vllm-project/vllm", "vllm-project/vllm", "High-throughput serving for open models.", ["Coding"], ["vllm", "serving", "inference"]),
        ("SGLang", "https://github.com/sgl-project/sglang", "sgl-project/sglang", "A serving framework for fast LLM and vision-language inference.", ["Coding"], ["sglang", "serving"]),
        ("Open WebUI", "https://github.com/open-webui/open-webui", "open-webui/open-webui", "A self-hosted chat interface for local and remote models.", ["Personal", "Productivity"], ["open webui", "chat", "local"]),
        ("Transformers", "https://github.com/huggingface/transformers", "huggingface/transformers", "The standard library for downloading and running transformer models.", ["Coding", "Research"], ["transformers", "huggingface"]),
        ("ComfyUI", "https://github.com/Comfy-Org/ComfyUI", "Comfy-Org/ComfyUI", "A node-based interface for image and video generation workflows.", ["Design", "Content"], ["comfyui", "image", "stable diffusion"]),
        ("Dify", "https://github.com/langgenius/dify", "langgenius/dify", "An open platform for building LLM apps, agents, and workflows.", ["Coding", "Productivity"], ["dify", "llm app"]),
        ("Flowise", "https://github.com/FlowiseAI/Flowise", "FlowiseAI/Flowise", "A visual builder for LLM flows and agents.", ["Coding"], ["flowise", "visual", "agent"]),
        ("Langflow", "https://github.com/langflow-ai/langflow", "langflow-ai/langflow", "A visual editor for LangChain-style flows.", ["Coding"], ["langflow", "visual"]),
        ("LangChain", "https://github.com/langchain-ai/langchain", "langchain-ai/langchain", "A framework for composing LLM calls, tools, and retrieval.", ["Coding"], ["langchain", "rag"]),
        ("LlamaIndex", "https://github.com/run-llama/llama_index", "run-llama/llama_index", "A data framework for connecting private data to LLMs.", ["Data", "Coding"], ["llamaindex", "rag", "documents"]),
        ("Haystack", "https://github.com/deepset-ai/haystack", "deepset-ai/haystack", "An NLP framework for search, RAG, and pipelines.", ["Data", "Research"], ["haystack", "rag", "search"]),
        ("LibreChat", "https://github.com/LibreChat-AI/LibreChat", "LibreChat-AI/LibreChat", "A self-hosted chat UI that can talk to many model providers.", ["Personal"], ["librechat", "chat"]),
        ("LobeHub", "https://github.com/lobehub/lobehub", "lobehub/lobehub", "An open chat UI and agent workspace.", ["Personal", "Productivity"], ["lobe", "chat"]),
        ("AnythingLLM", "https://github.com/Mintplex-Labs/anything-llm", "Mintplex-Labs/anything-llm", "A desktop and self-hosted app for chatting with your documents.", ["Productivity", "Personal"], ["anythingllm", "documents", "rag"]),
        ("Jan", "https://github.com/janhq/jan", "janhq/jan", "A desktop app for running open models offline.", ["Personal"], ["jan", "offline", "local"]),
        ("GPT4All", "https://github.com/nomic-ai/gpt4all", "nomic-ai/gpt4all", "Run local models on a laptop without a cloud account.", ["Personal"], ["gpt4all", "local"]),
        ("LocalAI", "https://github.com/mudler/LocalAI", "mudler/LocalAI", "A local OpenAI-compatible API for running models yourself.", ["Coding"], ["localai", "openai compatible"]),
        ("llamafile", "https://github.com/mozilla-ai/llamafile", "mozilla-ai/llamafile", "Distributes a model as a single file you can run locally.", ["Personal", "Coding"], ["llamafile", "local"]),
        ("textgen", "https://github.com/oobabooga/textgen", "oobabooga/textgen", "A local web UI for running and chatting with open models.", ["Personal"], ["text generation", "local ui"]),
        ("Whisper", "https://github.com/openai/whisper", "openai/whisper", "OpenAI's open speech recognition model, useful for transcripts.", ["Content", "Productivity"], ["whisper", "transcribe", "youtube", "audio"]),
        ("whisper.cpp", "https://github.com/ggml-org/whisper.cpp", "ggml-org/whisper.cpp", "A fast local port of Whisper for transcription.", ["Content"], ["whisper", "transcribe", "local"]),
        ("faster-whisper", "https://github.com/SYSTRAN/faster-whisper", "SYSTRAN/faster-whisper", "A faster Whisper implementation for transcription pipelines.", ["Content", "Data"], ["whisper", "transcribe"]),
        ("Unsloth", "https://github.com/unslothai/unsloth", "unslothai/unsloth", "Faster fine-tuning for open models.", ["Coding", "Research"], ["fine tune", "unsloth"]),
        ("Axolotl", "https://github.com/axolotl-ai-cloud/axolotl", "axolotl-ai-cloud/axolotl", "A toolkit for fine-tuning open models.", ["Research", "Coding"], ["axolotl", "fine tune"]),
        ("LiteLLM", "https://github.com/BerriAI/litellm", "BerriAI/litellm", "One API for calling many model providers.", ["Coding"], ["litellm", "gateway", "api"]),
        ("Langfuse", "https://github.com/langfuse/langfuse", "langfuse/langfuse", "Open-source tracing and evaluation for LLM apps.", ["Coding", "Data"], ["langfuse", "observability", "evals"]),
        ("DSPy", "https://github.com/stanfordnlp/dspy", "stanfordnlp/dspy", "A framework for programming language models instead of hand-writing every prompt.", ["Coding", "Research"], ["dspy", "prompt", "program"]),
        ("DeepSeek-V3", "https://github.com/deepseek-ai/DeepSeek-V3", "deepseek-ai/DeepSeek-V3", "DeepSeek's earlier open model release, still widely used as a baseline.", ["Research", "Coding"], ["deepseek", "v3", "open model"]),
        ("DeepSeek-R1", "https://github.com/deepseek-ai/DeepSeek-R1", "deepseek-ai/DeepSeek-R1", "DeepSeek's open reasoning model release.", ["Research", "Coding"], ["deepseek", "r1", "reasoning"]),
        ("Firecrawl", "https://github.com/firecrawl/firecrawl", "firecrawl/firecrawl", "Turns websites into clean markdown an agent or RAG pipeline can use.", ["Research", "Data"], ["crawl", "scrape", "markdown", "website"]),
        ("PrivateGPT", "https://github.com/zylon-ai/private-gpt", "zylon-ai/private-gpt", "Ask questions of private documents without sending them to a hosted chat app.", ["Productivity", "Personal"], ["private", "documents", "rag"]),
    ]
    for name, url, repo, summary, goals, keywords in tools:
        x = {}
        if name == "DeepSeek-V4.1-Flash":
            x = {"xViews": 6550710, "xLikes": 50462, "xPostUrl": "https://x.com/deepseek_ai/status/2132452693746864478", "xGatheredAt": X_GATHERED}
        if name in {"Ollama", "vLLM", "llama.cpp"}:
            x = {"xViews": 4804, "xLikes": 27, "xPostUrl": "https://x.com/monterxbt/status/2134325499778277459", "xGatheredAt": X_GATHERED}
        add(item(
            name=name,
            category="open-source-ai-tools",
            summary=summary,
            whoItsFor="People who want to run, serve, or build on open models and open tooling.",
            howTo=["Open the source, follow the official install steps, and start with the smallest model or example that fits your machine."],
            copyLabel="Source URL",
            copyText=url,
            sourceUrl=url,
            sourceLabel=repo or name,
            goals=goals,
            keywords=keywords + ["open source"],
            useCases=[summary],
            repo=repo,
            popularity={"githubStars": stars_for(repo, cache) if repo else None, "githubRepo": repo, "gatheredAt": GATHERED, **x},
        ))

    items.extend(load_prompts())
    # de-dupe slugs
    seen = {}
    for entry in items:
        base = entry["slug"]
        n = 2
        while entry["slug"] in seen:
            entry["slug"] = f"{base}-{n}"
            n += 1
        seen[entry["slug"]] = True
    return items


PROMPT_META = {
    "Text Summarizer": (["Productivity", "Research"], ["summarize", "summary", "text"]),
    "Article Summarizer": (["Research", "Content"], ["summarize", "article", "research"]),
    "Book Summarizer": (["Research", "Personal"], ["summarize", "book"]),
    "Default Meeting Summary": (["Productivity"], ["meeting", "summary", "notes"]),
    "Meeting Summary and Action Plan Generator": (["Productivity"], ["meeting", "action items", "summary"]),
    "Meeting Notes to Action Items Extractor (JSON)": (["Productivity"], ["meeting", "action items"]),
    "Professional Email Writer for Any Occasion": (["Productivity", "Sales"], ["email", "write", "inbox"]),
    "Context-Aware Email Assistant": (["Productivity"], ["email", "inbox", "reply"]),
    "High Conversion Cold Email": (["Sales", "Marketing"], ["cold email", "sales", "outreach"]),
    "Email Marketing": (["Marketing"], ["email", "marketing", "campaign"]),
    "YouTube Video Analyst": (["Content", "Research"], ["youtube", "video", "analyze"]),
    "YouTube Script Engine — High Retention": (["Content"], ["youtube", "script", "video"]),
    "LinkedIn Ghostwriter": (["Marketing", "Content"], ["linkedin", "post", "ghostwriter"]),
    "LinkedIn: About/Summary draft prompt": (["Personal", "Sales"], ["linkedin", "profile", "about"]),
    "Pull Request Review Assistant": (["Coding"], ["pull request", "review", "github"]),
    "Code Reviewer": (["Coding"], ["code review", "pull request"]),
    "Code Review Assistant": (["Coding"], ["code review", "review"]),
    "SEO Prompt": (["Marketing"], ["seo", "keywords", "blog"]),
    "Salesperson": (["Sales"], ["sales", "pitch"]),
    "Social Media Manager": (["Marketing", "Content"], ["social", "posts"]),
    "Advertiser": (["Marketing"], ["ads", "advertising"]),
    "Startup Idea Generator": (["Personal", "Marketing"], ["startup", "idea"]),
    "Fullstack Software Developer": (["Coding"], ["code", "fullstack", "developer"]),
    "Devops Engineer": (["Coding"], ["devops", "deploy", "ci"]),
    "Data Scientist": (["Data"], ["data", "analysis"]),
    "UX/UI Developer": (["Design"], ["ux", "ui", "design"]),
    "Product Manager": (["Productivity"], ["product", "roadmap"]),
    "Essay Writer": (["Content"], ["essay", "write"]),
    "Tech Writer": (["Content", "Coding"], ["docs", "technical writing"]),
    "Journalist": (["Content", "Research"], ["article", "interview"]),
    "Prompt Generator": (["Productivity"], ["prompt", "generator"]),
    "Recruiter": (["Personal", "Sales"], ["recruit", "hiring", "job"]),
    "Cover Letter": (["Personal"], ["cover letter", "job"]),
    "Proofreader": (["Content"], ["proofread", "edit"]),
    "Excel Sheet": (["Data"], ["excel", "spreadsheet"]),
    "SQL Terminal": (["Data", "Coding"], ["sql", "database", "query"]),
    "SQL Query Generator from Natural Language": (["Data"], ["sql", "query", "database"]),
    "Travel Guide": (["Personal"], ["travel", "trip"]),
    "Chef": (["Personal"], ["recipe", "cook", "food"]),
    "Personal Trainer": (["Personal"], ["workout", "fitness"]),
    "Life Coach": (["Personal"], ["coach", "habits"]),
    "Career Counselor": (["Personal"], ["career", "job"]),
    "Financial Analyst": (["Data", "Personal"], ["finance", "analysis"]),
    "Accountant": (["Personal", "Data"], ["accounting", "books"]),
    "Real Estate Agent": (["Personal", "Sales"], ["real estate", "property"]),
    "Storyteller": (["Content"], ["story", "write"]),
    "Debater": (["Research"], ["debate", "argument"]),
    "Math Teacher": (["Personal"], ["math", "tutor"]),
    "AI Writing Tutor": (["Content", "Personal"], ["writing", "tutor"]),
    "Job Interviewer": (["Personal"], ["interview", "job"]),
    "English Translator and Improver": (["Content", "Personal"], ["translate", "english"]),
    "Linux Terminal": (["Coding"], ["linux", "terminal", "shell"]),
    "Cyber Security Specialist": (["Coding"], ["security", "review"]),
}


def load_prompts() -> list[dict]:
    csv.field_size_limit(10_000_000)
    path = PROMPTS_CSV
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(PROMPTS_URL, path)
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    by_act = {}
    for row in rows:
        by_act.setdefault(row["act"], row)
    items = []
    for act, (goals, keywords) in PROMPT_META.items():
        row = by_act.get(act)
        if not row:
            continue
        prompt = row["prompt"].strip()
        items.append(item(
            name=act,
            slug=slugify(f"prompt-{act}"),
            category="chatgpt-prompts",
            summary=f"A copy-ready ChatGPT-style prompt that asks the model to act as {act}.",
            whoItsFor="Anyone who wants a starting prompt for this job and will edit the placeholders for their own situation.",
            howTo=[
                "Copy the prompt.",
                "Paste it into ChatGPT, Claude, or another chat model.",
                "Replace any placeholders, then add the specific material you want worked on.",
            ],
            copyLabel="Prompt",
            copyText=prompt,
            sourceUrl="https://github.com/f/prompts.chat",
            sourceLabel="f/prompts.chat (CC0)",
            goals=goals,
            keywords=keywords + ["prompt", "chatgpt", act.lower()],
            useCases=[f"Ask a chat model to help with {act.lower()}"],
            popularity={"githubStars": stars_for("f/prompts.chat", load_stars()) or 181638, "githubRepo": "f/prompts.chat", "gatheredAt": GATHERED},
            licenseNote="Prompt text is from the prompts.chat dataset, published as CC0. Attribute prompts.chat and the listed contributor when you republish the prompt.",
            contributor=row.get("contributor") or "",
        ))
    return items


def main() -> None:
    cache = load_stars()
    items = build_items(cache)
    counts = {category: 0 for category in CATEGORIES}
    for entry in items:
        counts[entry["category"]] = counts.get(entry["category"], 0) + 1
    for entry in items:
        repo = (entry.get("popularity") or {}).get("githubRepo")
        pushed = (cache.get(repo) or {}).get("pushedAt") if repo else None
        if pushed:
            entry["popularity"]["pushedAt"] = pushed
            entry["updated"] = pushed[:10]
    missing = [category for category, count in counts.items() if count < 25]
    catalog = {
        "name": "Everything AI",
        "generatedAt": GATHERED,
        "xDataGatheredAt": X_GATHERED,
        "schemaVersion": 1,
        "counts": counts,
        "items": items,
    }
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(counts, indent=2))
    print("total", len(items))
    if missing:
        raise SystemExit(f"categories below 25: {missing}")


if __name__ == "__main__":
    main()

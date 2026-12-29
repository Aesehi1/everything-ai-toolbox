#!/usr/bin/env python3
"""Build the Library tier from strict candidates and the GitHub quality pass.

Does not modify data/catalog.json. Writes data/library.json, data/search-index.json,
and data/library-build-report.json.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GITHUB_PASS = DATA / "candidates" / "github-library-pass.json"
TODAY = datetime(2026, 12, 29, tzinfo=timezone.utc)

SECTION_FROM_GITHUB = {
    "MCP servers": "mcp-servers",
    "AI agents": "ai-agents",
    "Claude Skills": "claude-skills",
    "Open-source models/LLM tooling": "models",
    "Image/video/voice": "image-video-voice",
    "Coding tools": "vibe-coding",
    "Codex/agent skills": "codex-skills",
    "RAG/data": "memory-rag",
    "Design": "design",
    "ChatGPT prompts": "chatgpt-prompts",
    "Other": "open-source-ai-tools",
    "n8n/automation": "automation-templates",
    "Gaming": "gaming",
    "Removing AI slop": "removing-ai-slop",
}

# Spot-checked rows that passed the GitHub gates but are not AI tools,
# are archived, or are crypto trading/wallet software.
GITHUB_DROP = {
    "paperless-ngx/paperless-ngx": "non-ai document manager labeled as model tooling",
    "melonjs/melonJS": "general game engine with no AI signal",
    "Gathin23/cleanyourtv": "Android TV debloat tool with no AI signal",
    "utkuozdemir/nvidia_gpu_exporter": "Prometheus GPU exporter with no AI signal",
    "ccxt/node-binance-api": "Binance API library with no AI signal",
    "xrpcommunity/XRP-community-wallet": "crypto wallet with no AI signal",
    "goat-sdk/goat": "description says the repository is archived",
    "Fechin/reference": "general developer cheat sheets",
    "zxlie/FeHelper": "general browser toolbox",
    "j178/leetgo": "LeetCode helper with no AI signal",
    "Mon-ius/Docker-Warp-Socks": "Cloudflare WARP proxy with no AI signal",
    "ChinaGodMan/UserScripts": "general Tampermonkey scripts",
    "pppscn/SmsForwarder": "SMS forwarder with no AI signal",
    "stack-chan/stack-chan": "embedded robot kit with no AI signal",
    "Lumiwealth/lumibot": "trading bot that places trades",
    "ryanfrigo/kalshi-ai-trading-bot": "prediction-market trading bot",
    "johnkerl/miller": "general CSV toolkit labeled as model tooling",
    "pbek/QOwnNotes": "general notepad labeled as model tooling",
    "unlayer/react-email-editor": "email editor with no AI signal",
    "LeanBitLab/LeanType": "keyboard app with no AI signal",
    "datawhalechina/daily-interview": "interview notes, not a tool",
    "microsoft/generative-ai-with-javascript": "course, not a tool",
    "kubeshark/kubeshark": "Kubernetes traffic monitor labeled as MCP",
    "psalias2006/gpu-hot": "GPU dashboard with no AI signal",
    "kennss/SiliconScope": "system monitor with no AI signal",
    "didi/xiaoju-survey": "general survey platform",
    "microsoft/XStudio": "general cloud testing tool",
    "tw93/Mole": "general Mac and PC cleaner",
    "qier222/YesPlayMusic": "general music player",
    "go-kratos/kratos": "general Go microservices framework",
    "akfamily/akshare": "general financial data library",
    "docmost/docmost": "general wiki software",
    "qax-os/excelize": "general Excel library",
    "nukeop/nuclear": "general music player",
    "electerm/electerm": "general SSH and remote client",
    "spree/spree": "general commerce platform",
    "kunkundi/crossdesk": "general remote desktop software",
    "0xJacky/nginx-ui": "general Nginx UI",
    "Vonage/vonage-php-sdk-core": "general Vonage API client",
    "EDDiscovery/EDDiscovery": "Elite Dangerous companion app, not an AI tool",
    "EDCD/EDDI": "Elite Dangerous companion app, not an AI tool",
    "ai/nanoid": "general ID generator; owner name is the only AI signal",
    "tw93/Pake": "general website-to-desktop wrapper with no AI function in the description",
    "DuarteSantos8/openGym": "gym tracker labeled as MCP",
    "vercel/turborepo": "general JavaScript build system",
    "bombshell-dev/clack": "CLI prompt library, not an AI prompt collection",
    "thedaviddias/Front-End-Checklist": "front-end checklist, not a tool",
    "kubesphere/kubesphere": "general Kubernetes platform labeled as agent skills",
    "apache/camel": "general integration framework labeled as MCP",
    "zhkl0228/unidbg": "Android emulator labeled as MCP",
    "zheznanohana/nekodrop": "AirDrop clone labeled as MCP",
    "JoeanAmier/XHS-Downloader": "social media downloader labeled as MCP",
    "guohuiyuan/go-music-dl": "music downloader with no AI signal in the description",
    "simbasjungles/free-my-tv": "TV home screen with no AI signal in the description",
    "CCOSTAN/Home-AssistantConfig": "personal Home Assistant config, not a tool",
    "step-security/harden-runner": "CI security runner, not an AI agent",
    "htmlstreamofficial/preline": "general UI component library labeled as agent skills",
    "jal-co/shieldcn": "README badge generator labeled as agent skills",
    "superfly/flyctl": "general deploy CLI",
    "dolthub/dolt": "general versioned database",
    "medusajs/medusa": "general commerce platform",
    "gary23w/f-ck_data_brokers": "data-broker opt-out script labeled as MCP",
    "speedyapply/JobSpy": "job scraper library labeled as MCP",
    "0-AI-UG/cate": "general coding canvas with no AI signal in the description",
}

# Spot-checked section fixes. The harvest label is kept unless the description
# clearly belongs somewhere else.
GITHUB_RELABEL = {
    "huggingface/peft": ("models", "fine-tuning library moved out of image/video/voice"),
    "huggingface/datasets": ("research-data", "dataset hub moved out of image/video/voice"),
    "Ebony-Vinyl/dsh-our-free-model": ("models", "LLM gateway moved out of image/video/voice"),
    "openvinotoolkit/openvino": ("models", "inference toolkit moved out of image/video/voice"),
    "cactus-compute/jacobi": ("models", "ML framework moved out of image/video/voice"),
    "Fosowl/agenticSeek": ("ai-agents", "local agent moved out of image/video/voice"),
    "leon-ai/leon": ("ai-agents", "personal assistant moved out of image/video/voice"),
    "ahmedkhaleel2004/gitdiagram": ("vibe-coding", "code diagram tool moved out of image/video/voice"),
    "drawdb-io/drawdb": ("design", "database diagram editor moved out of MCP servers"),
    "reactive-resume/reactive-resume": ("open-source-ai-tools", "resume builder moved out of MCP servers"),
}

AI_SIGNAL = re.compile(
    r"(ai|llm|gpt|claude|agent|mcp|model|prompt|rag|embed|openai|anthropic|"
    r"diffusion|whisper|tts|speech|copilot|codex|ollama|transformer|neural|"
    r"chatbot|inference|langchain|hugging\s?face|gemini|mistral|deepseek|"
    r"comfy|machine learning|deep learning|minimax|flux|qwen|kolors|vlm|"
    r"lora|gguf|sglang|vllm|openclaw|cursor|skill)",
    re.I,
)
CRYPTO_BOT = re.compile(
    r"\b(trading bot|crypto trading bot|binance trading bot|place the trade)\b",
    re.I,
)
ARCHIVED = re.compile(r"\[?archived\]?|read-only historical snapshot", re.I)
NEWS_ITEM = re.compile(r"(^|[-_\s])(article|newsletter|roundup)([-_\s]|$)", re.I)


def norm_name(value: str) -> str:
    text = (value or "").lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def slugify(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return text[:90] or "item"


def plain(text: str, fallback: str) -> str:
    raw = (text or "").strip()
    raw = re.sub(r"[\U00010000-\U0010ffff]", "", raw)
    raw = re.sub(r"[\u2600-\u27bf\u2300-\u23ff\ufe0f\u200d\u200b]", "", raw)
    raw = re.sub(r"[*_`#]+", "", raw)
    raw = re.sub(r"\s+", " ", raw).strip(" -–—|")
    if not raw:
        raw = fallback
    if len(raw) > 180:
        cut = raw[:177].rsplit(" ", 1)[0]
        raw = cut.rstrip(" ,;:") + "…"
    return raw


def blob_of(*parts: object) -> str:
    bits = []
    for part in parts:
        if isinstance(part, list):
            bits.append(" ".join(str(x) for x in part))
        elif part:
            bits.append(str(part))
    return " ".join(bits)


def has_ai_signal(text: str) -> bool:
    return bool(AI_SIGNAL.search(text or ""))


def library_score(stars: int | None, likes: int | None, views: int | None, updated: str | None) -> float:
    popularity = stars or likes or views or 0
    score = math.log10(popularity + 1) * 10
    if updated:
        try:
            stamp = datetime.fromisoformat(str(updated).replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
            days = max(0, (TODAY - stamp).days)
            score += max(0.0, 8.0 - days / 20.0)
        except ValueError:
            pass
    return round(score, 4)


def relabel(section: str, text: str, name: str) -> tuple[str, str | None]:
    low = f"{name} {text}".lower()
    if section == "mcp-servers":
        mcp = "mcp" in low or "model context" in low
        monitoring = re.search(r"\b(worldmonitor|ruview|netdata)\b", low) or (
            re.search(r"\b(wifi signals|vital sign|presence detection|global intelligence dashboard|full-stack observability)\b", low)
        )
        if monitoring:
            return "research-data", "monitoring app moved out of MCP servers"
        if not mcp:
            return "open-source-ai-tools", "MCP label removed because the text has no MCP signal"
    if section == "models" and re.search(r"\b(document management|notepad|email editor|csv)\b", low):
        return "open-source-ai-tools", "general software moved out of Models"
    if section == "automation-templates" and re.search(r"\bterminal\b", low) and "n8n" not in low:
        return "vibe-coding", "AI terminal moved out of n8n/automation"
    if section == "mcp-servers" and "icon" in low and "dashboard" in low:
        return "design", "icon pack moved out of MCP servers"
    if section == "image-video-voice":
        media = re.search(
            r"image|video|voice|speech|tts|audio|music|diffusion|whisper|photo|picture|reel|vision|ocr|caption|audiobook|vits|gaussian|comfy|aigc",
            low,
        )
        if not media and re.search(r"fine-tun|dataset hub|inference|ml framework|llm|gateway|router|model", low):
            return "models", "model tooling moved out of image/video/voice"
        if not media and re.search(r"\b(agent|assistant)\b", low):
            return "ai-agents", "assistant moved out of image/video/voice"
        if not media and re.search(r"diagram|codebase", low):
            return "vibe-coding", "developer diagram tool moved out of image/video/voice"
    return section, None


def license_from_tags(tags: list | None) -> str | None:
    for tag in tags or []:
        if isinstance(tag, str) and tag.startswith("license:"):
            return tag.split(":", 1)[1]
    return None


def load_catalog():
    catalog = json.loads((DATA / "catalog.json").read_text())
    urls, repos, names = set(), set(), set()
    for item in catalog["items"]:
        url = (item.get("sourceUrl") or "").rstrip("/").lower()
        urls.add(url)
        names.add(norm_name(item.get("name") or ""))
        match = re.search(r"github\.com/([^/]+)/([^/#?]+)", url)
        if match:
            repos.add(f"{match.group(1)}/{match.group(2).removesuffix('.git')}".lower())
        repo = (item.get("popularity") or {}).get("githubRepo")
        if repo:
            repos.add(str(repo).lower())
    return catalog, urls, repos, names


def main() -> None:
    catalog, cat_urls, cat_repos, cat_names = load_catalog()
    drops: list[dict] = []
    relabels: list[dict] = []
    kept: list[dict] = []
    seen_urls = set(cat_urls)
    seen_repos = set(cat_repos)
    seen_names = {name for name in cat_names if name}
    used_slugs = {item["slug"] for item in catalog["items"]}

    def drop(source: str, ident: str, reason: str) -> None:
        drops.append({"source": source, "id": ident, "reason": reason})

    def is_duplicate(url: str, name: str, repo: str | None, extra_names: list[str] | None = None) -> str | None:
        key_url = url.rstrip("/").lower()
        candidates = [norm_name(name), *(norm_name(item) for item in extra_names or [])]
        if key_url and key_url in seen_urls:
            return "duplicate URL"
        if repo and repo.lower() in seen_repos:
            return "duplicate GitHub owner/repo"
        for key_name in candidates:
            if key_name and key_name in seen_names:
                return "near-identical name"
        return None

    def remember(url: str, name: str, repo: str | None, extra_names: list[str] | None = None) -> None:
        key_url = url.rstrip("/").lower()
        if key_url:
            seen_urls.add(key_url)
        if repo:
            seen_repos.add(repo.lower())
        for key_name in [norm_name(name), *(norm_name(item) for item in extra_names or [])]:
            if key_name:
                seen_names.add(key_name)

    def unique_slug(base: str) -> str:
        slug = slugify(base)
        if slug not in used_slugs:
            used_slugs.add(slug)
            return slug
        n = 2
        while f"{slug}-{n}" in used_slugs:
            n += 1
        used_slugs.add(f"{slug}-{n}")
        return f"{slug}-{n}"

    github_rows = json.loads(GITHUB_PASS.read_text())
    for row in github_rows:
        ident = row["full_name"]
        repo_name = ident.split("/", 1)[-1]
        text = blob_of(repo_name, row.get("description"), row.get("topics"), row.get("section"))
        if "n8n" in text.lower() or "gaussian" in text.lower():
            text += " ai"
        if ident in GITHUB_DROP:
            drop("github", ident, GITHUB_DROP[ident])
            continue
        if ARCHIVED.search(row.get("description") or ""):
            drop("github", ident, "description says the repository is archived")
            continue
        if CRYPTO_BOT.search(text):
            drop("github", ident, "crypto trading bot")
            continue
        if not has_ai_signal(text):
            drop("github", ident, "no AI signal in name, description, or topics")
            continue
        section = SECTION_FROM_GITHUB.get(row.get("section") or "", "open-source-ai-tools")
        if ident in GITHUB_RELABEL:
            section, why = GITHUB_RELABEL[ident]
            relabels.append({"id": ident, "from": row.get("section"), "to": section, "why": why})
        else:
            section, why = relabel(section, blob_of(row.get("description"), row.get("topics")), ident)
            if why:
                relabels.append({"id": ident, "from": row.get("section"), "to": section, "why": why})
        short = ident.split("/")[-1]
        display = short
        reason = is_duplicate(row["url"], short, ident, [ident])
        if reason == "near-identical name" and norm_name(short) != norm_name(ident):
            # A short repo name can collide with an unrelated catalog title.
            # Keep the repo and show owner/repo unless that name is taken too.
            display = ident
            reason = is_duplicate(row["url"], ident, ident)
        if reason:
            drop("github", ident, reason)
            continue
        remember(row["url"], display, ident, [short, ident])
        desc = row.get("description") or ""
        fallback = f"GitHub repository {ident}."
        if not desc.strip() and row.get("topics"):
            fallback = f"GitHub repository {ident}, tagged {', '.join(row['topics'][:4])}."
        stars = int(row.get("stars") or 0)
        kept.append(
            {
                "slug": unique_slug(ident.replace("/", "-")),
                "name": display,
                "description": plain(desc, fallback),
                "source": "github",
                "tier": "library",
                "section": section,
                "stars": stars,
                "likes": None,
                "views": None,
                "lastUpdated": (row.get("pushed_at") or "")[:10] or None,
                "license": row.get("license") or None,
                "language": row.get("language") or None,
                "url": row["url"],
                "githubRepo": ident,
                "previewImage": f"https://opengraph.githubassets.com/1/{ident}",
                "contributors": row.get("contributors_observed"),
                "rankScore": library_score(stars, None, None, row.get("pushed_at")),
            }
        )

    def add_rows(rows, source, build):
        for row in rows:
            item = build(row)
            text = blob_of(item["name"], item["description"], item.get("keywords"))
            if CRYPTO_BOT.search(text):
                drop(source, item["name"], "crypto trading bot")
                continue
            # Phase 1 already strict-filtered these sources. Do not drop them for a missing keyword.
            check_names = [item["name"], *(item.get("extraNames") or [])]
            if source == "huggingface" and len(norm_name(item["name"])) < 8:
                check_names = item.get("extraNames") or []
            reason = is_duplicate(item["url"], check_names[0] if check_names else item["name"], item.get("githubRepo"), check_names[1:])
            if reason:
                drop(source, item["name"], reason)
                continue
            remember(item["url"], item["name"], item.get("githubRepo"), item.get("extraNames"))
            item.pop("extraNames", None)
            item.pop("keywords", None)
            kept.append(item)

    spaces = json.loads((DATA / "candidates" / "hf-spaces-candidates.json").read_text())

    def space_item(row):
        name = (row.get("title") or row["id"].split("/")[-1]).strip()
        section = row.get("category_guess") or "open-source-ai-tools"
        desc = row.get("short_description") or row.get("title") or ""
        likes = row.get("likes")
        return {
            "slug": unique_slug("hf-space-" + row["id"].replace("/", "-")),
            "name": name,
            "description": plain(desc, f"Hugging Face Space {row['id']}."),
            "source": "huggingface",
            "tier": "library",
            "section": section,
            "stars": None,
            "likes": likes,
            "views": None,
            "lastUpdated": (row.get("lastModified") or "")[:10] or None,
            "license": None,
            "language": None,
            "url": row.get("url") or f"https://huggingface.co/spaces/{row['id']}",
            "githubRepo": None,
            "previewImage": None,
            "contributors": None,
            "rankScore": library_score(None, likes, None, row.get("lastModified")),
            "extraNames": [row["id"], row["id"].split("/")[-1]],
            "keywords": " ".join(row.get("tags") or []),
        }

    add_rows(spaces, "huggingface", space_item)

    models = json.loads((DATA / "candidates" / "hf-models-candidates.json").read_text())

    def model_item(row):
        pipeline = row.get("pipeline_tag")
        if pipeline:
            desc = f"Hugging Face model {row['id']} for {pipeline.replace('-', ' ')}."
        else:
            desc = f"Hugging Face model {row['id']}."
        likes = row.get("likes")
        return {
            "slug": unique_slug("hf-model-" + row["id"].replace("/", "-")),
            "name": row["id"].split("/")[-1],
            "description": plain(desc, desc),
            "source": "huggingface",
            "tier": "library",
            "section": "models",
            "stars": None,
            "likes": likes,
            "views": None,
            "lastUpdated": (row.get("lastModified") or "")[:10] or None,
            "license": license_from_tags(row.get("tags")),
            "language": None,
            "url": row.get("url") or f"https://huggingface.co/{row['id']}",
            "githubRepo": None,
            "previewImage": None,
            "contributors": None,
            "rankScore": library_score(None, likes, None, row.get("lastModified")),
            "extraNames": [row["id"]],
            "keywords": " ".join(row.get("tags") or []),
        }

    add_rows(models, "huggingface", model_item)

    n8n = json.loads((DATA / "candidates" / "n8n-candidates.json").read_text())

    def n8n_item(row):
        views = row.get("totalViews")
        return {
            "slug": unique_slug(f"n8n-{row['id']}"),
            "name": row["name"],
            "description": plain(row.get("description") or "", row["name"]),
            "source": "n8n",
            "tier": "library",
            "section": "n8n-workflows",
            "stars": None,
            "likes": None,
            "views": views,
            "lastUpdated": (row.get("createdAt") or "")[:10] or None,
            "license": None,
            "language": None,
            "url": row["url"],
            "githubRepo": None,
            "previewImage": None,
            "contributors": None,
            "rankScore": library_score(None, None, views, row.get("createdAt")),
            "extraNames": [],
            "keywords": "",
        }

    add_rows(n8n, "n8n", n8n_item)

    prompts = json.loads((DATA / "candidates" / "prompt-candidates.json").read_text())

    def prompt_item(row):
        likes = row.get("voteCount")
        desc = row.get("description") or row.get("contentPreview") or ""
        return {
            "slug": unique_slug("prompt-" + row["id"]),
            "name": row.get("title") or row["id"],
            "description": plain(desc, row.get("title") or row["id"]),
            "source": "prompts.chat",
            "tier": "library",
            "section": row.get("category_guess") or "chatgpt-prompts",
            "stars": None,
            "likes": likes,
            "views": row.get("viewCount"),
            "lastUpdated": (row.get("updatedAt") or "")[:10] or None,
            "license": None,
            "language": None,
            "url": row.get("url") or f"https://prompts.chat/prompts/{row['id']}",
            "githubRepo": None,
            "previewImage": None,
            "contributors": None,
            "rankScore": library_score(None, likes, row.get("viewCount"), row.get("updatedAt")),
            "extraNames": [],
            "keywords": " ".join(
                tag if isinstance(tag, str) else str(tag.get("name") or tag.get("slug") or "")
                for tag in (row.get("tags") or [])
            )
            if isinstance(row.get("tags"), list)
            else "",
        }

    add_rows(prompts, "prompts.chat", prompt_item)

    kept.sort(key=lambda row: (-row["rankScore"], row["name"].lower()))
    section_counts = Counter(row["section"] for row in kept)
    source_counts = Counter(row["source"] for row in kept)
    drop_counts = Counter(f"{row['source']}: {row['reason']}" for row in drops)

    combined = Counter()
    for item in catalog["items"]:
        for slug in item.get("categories") or [item["category"]]:
            combined[slug] += 1
    for row in kept:
        combined[row["section"]] += 1

    index = []
    for item in catalog["items"]:
        index.append(
            {
                "slug": item["slug"],
                "name": item["name"],
                "description": item.get("summary") or "",
                "section": item["category"],
                "source": "x",
                "tier": "loved-on-x",
                "keywords": " ".join(
                    [
                        *(item.get("keywords") or []),
                        *(item.get("goals") or []),
                        item.get("resourceType") or "",
                        item.get("whoItsFor") or "",
                    ]
                ),
                "stars": (item.get("popularity") or {}).get("githubStars"),
                "views": (item.get("popularity") or {}).get("xViews"),
            }
        )
    for row in kept:
        index.append(
            {
                "slug": row["slug"],
                "name": row["name"],
                "description": row["description"],
                "section": row["section"],
                "source": row["source"],
                "tier": "library",
                "keywords": row.get("githubRepo") or "",
                "stars": row.get("stars"),
                "views": row.get("views") or row.get("likes"),
            }
        )

    report = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "catalog": len(catalog["items"]),
        "inputs": {
            "githubPass": len(github_rows),
            "n8n": len(n8n),
            "hfSpaces": len(spaces),
            "hfModels": len(models),
            "prompts": len(prompts),
        },
        "library": len(kept),
        "total": len(catalog["items"]) + len(kept),
        "libraryBySource": dict(source_counts),
        "libraryBySection": dict(section_counts),
        "combinedBySection": dict(combined),
        "dropCount": len(drops),
        "dropCounts": dict(drop_counts),
        "drops": drops,
        "relabelCount": len(relabels),
        "relabels": relabels,
    }
    (DATA / "library.json").write_text(json.dumps({"generatedAt": report["generatedAt"], "items": kept}, ensure_ascii=False) + "\n")
    (DATA / "search-index.json").write_text(json.dumps({"generatedAt": report["generatedAt"], "items": index}, ensure_ascii=False) + "\n")
    (DATA / "library-build-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    summary = {k: report[k] for k in report if k not in {"drops", "relabels"}}
    print(json.dumps(summary, indent=2))
    print("sample drops:")
    for row in drops[:40]:
        print(" ", row)
    print("relabels:")
    for row in relabels:
        print(" ", row)


if __name__ == "__main__":
    main()

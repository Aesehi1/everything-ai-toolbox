#!/usr/bin/env python3
"""Restore full item descriptions, translate non-English text, and store originals.

Reads catalog.json, library.json, candidate files, and search-index.json.
Writes the same files back. Does not invent features.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

os.environ.setdefault("ARGOS_CHUNK_TYPE", "MINISBD")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

NON_LATIN = re.compile(
    r"[\u0400-\u04FF\u0600-\u06FF\u0900-\u097F\u0E00-\u0E7F\u3040-\u30FF\u3400-\u9FFF\uAC00-\uD7AF]"
)
LATIN_MARKS = re.compile(r"[áéíóúñüÁÉÍÓÚÑ¿¡àèùâêîôûçãõäößÀÈÙÂÊÎÔÛÇÃÕÄÖ]")
ENGLISH_HINT = re.compile(
    r"\b(the|and|for|with|from|that|this|your|open[- ]source|agent|model|workflow)\b",
    re.I,
)
SPACE = re.compile(r"\s+")

HYPE = [
    (re.compile(r"\bat your fingertips\b", re.I), ""),
    (re.compile(r"\bsupercharge[sd]?\b", re.I), "improve"),
    (re.compile(r"\bcutting[- ]edge\b", re.I), ""),
    (re.compile(r"\bgame[- ]changer\b", re.I), ""),
    (re.compile(r"\brevolutionary\b", re.I), ""),
    (re.compile(r"\bwhimsy injectors\b", re.I), "design helpers"),
    (re.compile(r"\breality checkers\b", re.I), "reviewers"),
    (re.compile(r"\bReddit community ninjas\b", re.I), "Reddit community agents"),
    (re.compile(r"\bfrontend wizards\b", re.I), "frontend agents"),
    (re.compile(r"\bninjas\b", re.I), "specialists"),
    (re.compile(r"\bwizards\b", re.I), "specialists"),
]


def load(path: Path):
    return json.loads(path.read_text())


def dump(path: Path, data) -> None:
    if path.name == "catalog.json":
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    else:
        path.write_text(json.dumps(data, ensure_ascii=False) + "\n")


def clean_space(text: str) -> str:
    return SPACE.sub(" ", (text or "").replace("…", " ").replace("...", " ")).strip(" -–—|")


def latin_ratio(text: str) -> float:
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 1.0
    return sum(1 for ch in letters if ord(ch) < 128) / len(letters)


def looks_english(text: str) -> bool:
    return latin_ratio(text) >= 0.86 and not NON_LATIN.search(text)


def strip_non_latin(text: str) -> str:
    cleaned = NON_LATIN.sub(" ", text)
    cleaned = re.sub(r"[·•|/]+", " ", cleaned)
    return clean_space(cleaned)


def english_portion(text: str) -> str | None:
    parts = re.split(r"\s+[|/]\s+|\s+/\s+", text)
    english = [part.strip() for part in parts if looks_english(part) and ENGLISH_HINT.search(part) and len(part) >= 24]
    if english:
        return max(english, key=len)
    if looks_english(text) and not LATIN_MARKS.search(text):
        return text
    return None


def detect_lang(text: str) -> str:
    if NON_LATIN.search(text):
        if re.search(r"[\u3040-\u30FF]", text):
            return "ja"
        if re.search(r"[\uAC00-\uD7AF]", text):
            return "ko"
        if re.search(r"[\u0400-\u04FF]", text):
            return "ru"
        if re.search(r"[\u0600-\u06FF]", text):
            return "ar"
        return "zh"
    if LATIN_MARKS.search(text) or not looks_english(text):
        try:
            from langdetect import detect

            code = detect(text)
            return {"zh-cn": "zh", "zh-tw": "zh"}.get(code, code)
        except Exception:
            return "en"
    return "en"


CACHE_PATH = Path("/tmp/description-translate-cache.json")
CACHE: dict[str, str] = json.loads(CACHE_PATH.read_text()) if CACHE_PATH.exists() else {}


def translate(text: str, lang: str) -> str:
    if lang in {"en", "en-US"}:
        return text
    key = f"{lang}::{text}"
    if key in CACHE:
        return CACHE[key]
    translated = text
    try:
        import argostranslate.translate

        result = argostranslate.translate.translate(text, lang, "en")
        if result and result.strip():
            translated = result.strip()
    except Exception:
        translated = text
    CACHE[key] = translated
    if len(CACHE) % 20 == 0:
        CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False))
    return translated


def destyle(text: str) -> str:
    out = text
    for pattern, repl in HYPE:
        out = pattern.sub(repl, out)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([,.;:])", r"\1", out)
    out = re.sub(r"\s+-\s+", " — ", out)
    return out.strip(" -–—,")


def rewrite(original: str) -> str:
    text = clean_space(original)
    english = english_portion(text)
    if latin_ratio(text) >= 0.72 and ENGLISH_HINT.search(text):
        text = strip_non_latin(text) if NON_LATIN.search(text) else text
    elif english:
        text = english
    else:
        lang = detect_lang(text)
        if lang != "en":
            text = translate(text, lang)
    return destyle(clean_space(text)) or clean_space(original)


def candidate_maps():
    github = {row["full_name"]: row.get("description") or "" for row in load(DATA / "candidates" / "github-library-pass.json")}
    n8n = {str(row["id"]): row.get("description") or "" for row in load(DATA / "candidates" / "n8n-candidates.json")}
    prompts = {row.get("url"): (row.get("description") or row.get("contentPreview") or "") for row in load(DATA / "candidates" / "prompt-candidates.json")}
    spaces = {row.get("url"): (row.get("short_description") or row.get("title") or "") for row in load(DATA / "candidates" / "hf-spaces-candidates.json")}
    return github, n8n, prompts, spaces


def fuller(current: str, candidate: str) -> str:
    current = current or ""
    candidate = (candidate or "").strip()
    if not candidate:
        return current
    stripped = current.rstrip("….").rstrip()
    if current.endswith("…") or current.endswith("...") or (stripped and candidate.startswith(stripped[:40]) and len(candidate) > len(current)):
        return candidate
    if len(candidate) > len(current) + 8:
        return candidate
    return current


def main() -> None:
    github, n8n, prompts, spaces = candidate_maps()
    catalog = load(DATA / "catalog.json")
    library = load(DATA / "library.json")
    index = load(DATA / "search-index.json")

    report = []
    catalog_by_slug = {}
    for item in catalog["items"]:
        original = item.get("summary_original") or item.get("summary") or ""
        uses = item.get("useCases") or []
        if uses and len(uses[0]) > len(original):
            original = uses[0]
        rewritten = rewrite(original)
        item["summary_original"] = original
        item["summary"] = rewritten
        catalog_by_slug[item["slug"]] = rewritten
        report.append({"slug": item["slug"], "source": "x", "original": original, "rewritten": rewritten})
        if len(report) % 200 == 0:
            print(f"catalog {len(report)}", flush=True)

    library_by_slug = {}
    for item in library["items"]:
        original = item.get("description_original") or item.get("description") or ""
        if item["source"] == "github" and item.get("githubRepo"):
            original = fuller(original, github.get(item["githubRepo"], ""))
        elif item["source"] == "n8n" and item["slug"].startswith("n8n-"):
            original = fuller(original, n8n.get(item["slug"].split("-", 1)[1], ""))
        elif item["source"] == "prompts.chat":
            original = fuller(original, prompts.get(item.get("url"), ""))
        elif item["source"] == "huggingface":
            original = fuller(original, spaces.get(item.get("url"), ""))
        rewritten = rewrite(original)
        item["description_original"] = original
        item["description"] = rewritten
        library_by_slug[item["slug"]] = rewritten
        report.append({"slug": item["slug"], "source": item["source"], "original": original, "rewritten": rewritten})
        if len(report) % 200 == 0:
            print(f"items {len(report)}", flush=True)

    for row in index["items"]:
        if row["slug"] in catalog_by_slug:
            row["description"] = catalog_by_slug[row["slug"]]
        elif row["slug"] in library_by_slug:
            row["description"] = library_by_slug[row["slug"]]

    CACHE_PATH.write_text(json.dumps(CACHE, ensure_ascii=False))
    dump(DATA / "catalog.json", catalog)
    dump(DATA / "library.json", library)
    dump(DATA / "search-index.json", index)
    Path("/tmp/description-rewrite-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"rewrote {len(report)} items")


if __name__ == "__main__":
    main()

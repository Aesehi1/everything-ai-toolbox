import indexJson from "@/data/search-index.json";
import { directoryCard } from "@/lib/directory";
import { CATEGORIES, type SearchHit, type SourceKind } from "@/lib/types";

type IndexItem = {
  slug: string;
  name: string;
  description: string;
  section: string;
  source: SourceKind;
  tier: string;
  keywords: string;
  stars?: number | null;
  views?: number | null;
};

const INDEX = (indexJson as { items: IndexItem[] }).items;

const SYNONYMS: Record<string, string[]> = {
  summarize: ["summary", "digest", "recap", "summarizes", "summarise"],
  summary: ["summarize", "digest", "recap"],
  inbox: ["email", "gmail", "mail", "mailbox"],
  email: ["inbox", "gmail", "mail"],
  gmail: ["email", "inbox", "mail"],
  morning: ["daily", "digest", "everyday"],
  daily: ["morning", "digest"],
  scrape: ["extract", "collect", "research", "crawl"],
  leads: ["lead", "prospect", "sales", "crm", "outreach"],
  lead: ["leads", "prospect", "sales"],
  linkedin: ["prospect", "leads", "outreach"],
  youtube: ["video", "transcript", "yt"],
  video: ["youtube", "transcript"],
  blog: ["article", "post", "write", "content"],
  post: ["blog", "article", "social"],
  review: ["code review", "pull request", "pr", "audit"],
  "pull request": ["pr", "review", "github"],
  pr: ["pull request", "review"],
  github: ["pull request", "repo", "code"],
  meeting: ["notes", "standup", "transcript", "action items"],
  notes: ["meeting", "notion", "summary"],
  seo: ["keywords", "ranking", "blog"],
  sql: ["database", "query", "postgres"],
  spreadsheet: ["excel", "sheets", "xlsx"],
  excel: ["spreadsheet", "xlsx", "formula"],
  design: ["frontend", "figma", "brand", "landing", "interface"],
  landing: ["landing page", "frontend", "website"],
  debug: ["debugging", "bug", "reproduce"],
  debugging: ["debug", "bug"],
  test: ["tests", "testing", "qa"],
  tests: ["test", "testing"],
  failing: ["fail", "failure", "bug"],
  agent: ["agents", "autonomous", "assistant"],
  mcp: ["server", "tools", "protocol"],
  prompt: ["prompts", "chatgpt", "instruction"],
  skill: ["skills", "claude", "codex"],
  transcribe: ["transcript", "whisper", "youtube", "audio"],
  transcript: ["transcribe", "whisper", "meeting"],
  automate: ["automation", "workflow", "n8n", "zapier"],
  workflow: ["automation", "n8n", "template"],
  writing: ["write", "prose", "humanize", "slop", "copy"],
  write: ["writing", "prose", "humanize"],
  sound: ["tone", "voice", "phrasing", "humanize"],
  slop: ["humanize", "generic", "detector", "writing"],
  humanize: ["slop", "writing", "humanizer"],
  generic: ["slop", "template", "ai-looking"],
  site: ["website", "landing", "frontend"],
  website: ["site", "landing", "frontend"],
  game: ["gaming", "godot", "unity", "unreal", "roblox"],
  gaming: ["game", "godot", "unity"],
  local: ["offline", "ollama", "private", "llama"],
  private: ["local", "offline", "self-hosted"],
  browser: ["playwright", "computer", "puppeteer"],
  memory: ["rag", "retrieval", "context"],
  rag: ["memory", "retrieval", "knowledge"],
  security: ["eval", "guardrail", "injection"],
  image: ["video", "picture", "generate"],
  voice: ["speech", "tts", "audio"],
};

const PHRASES: { phrase: string; terms: string[]; category?: string }[] = [
  { phrase: "less like ai", terms: ["humanize", "writing", "rewrite", "slop"], category: "removing-ai-slop" },
  { phrase: "sound less like", terms: ["humanize", "writing", "rewrite"], category: "removing-ai-slop" },
  { phrase: "ai slop", terms: ["slop", "humanize", "generic"], category: "removing-ai-slop" },
  { phrase: "less generic", terms: ["slop", "generic", "design", "website"], category: "removing-ai-slop" },
  { phrase: "look less generic", terms: ["slop", "design", "website", "generic"], category: "design" },
  { phrase: "build a game", terms: ["game", "gaming", "godot", "unity", "unreal"], category: "gaming" },
  { phrase: "make a game", terms: ["game", "gaming", "godot"], category: "gaming" },
  { phrase: "run locally", terms: ["local", "ollama", "offline", "private"], category: "local-private-ai" },
  { phrase: "browse the web", terms: ["browser", "playwright", "agent"], category: "browser-agents" },
];

function normalize(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9+.#\s-]/g, " ").replace(/\s+/g, " ").trim();
}

function tokens(value: string): string[] {
  return normalize(value)
    .split(" ")
    .filter((token) => token.length > 1 && !STOP.has(token));
}

const STOP = new Set([
  "a", "an", "the", "my", "me", "to", "for", "of", "and", "or", "in", "on", "with", "from", "into", "every", "please", "want", "need", "how", "do", "i", "make", "less", "like", "sound",
]);

function editDistance(a: string, b: string): number {
  if (a === b) return 0;
  if (!a.length) return b.length;
  if (!b.length) return a.length;
  const prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i += 1) {
    let last = i - 1;
    prev[0] = i;
    for (let j = 1; j <= b.length; j += 1) {
      const next = a[i - 1] === b[j - 1] ? last : Math.min(last, prev[j], prev[j - 1]) + 1;
      last = prev[j];
      prev[j] = next;
    }
  }
  return prev[b.length];
}

function haystack(item: IndexItem): string {
  const category = CATEGORIES.find((row) => row.slug === item.section)?.name ?? item.section;
  return normalize([item.name, item.description, item.section, category, item.source, item.keywords].join(" "));
}

function hasTerm(text: string, words: string[], term: string): boolean {
  if (term.includes(" ")) return text.includes(term);
  if (term.length <= 3) return words.includes(term);
  if (words.includes(term) || text.includes(term)) return true;
  return term.length >= 5 && words.some((word) => word.length >= 5 && editDistance(word, term) <= 1);
}

function stemForms(token: string): string[] {
  const forms = [token];
  if (token.endsWith("ing") && token.length > 6) {
    forms.push(token.slice(0, -3), `${token.slice(0, -3)}e`);
  }
  if (token.endsWith("s") && !token.endsWith("ss") && token.length > 4) {
    forms.push(token.slice(0, -1));
  } else if (token.length > 3) {
    forms.push(`${token}s`);
  }
  return forms;
}

function equivalents(token: string): string[] {
  const mapped = SYNONYMS[token] ?? [];
  return [...new Set([...stemForms(token), ...mapped])];
}

function phraseBoost(query: string): { terms: string[]; categories: string[] } {
  const phrase = normalize(query);
  const terms: string[] = [];
  const categories: string[] = [];
  for (const row of PHRASES) {
    if (!phrase.includes(row.phrase)) continue;
    terms.push(...row.terms);
    if (row.category) categories.push(row.category);
  }
  return { terms: [...new Set(terms)], categories: [...new Set(categories)] };
}

function whyFor(item: IndexItem, query: string): string {
  const text = haystack(item);
  const words = text.split(" ");
  const phrase = normalize(query);
  const present: string[] = [];
  if (phrase.includes("pull request") && (text.includes("pull request") || text.includes("pull requests"))) {
    present.push("pull request");
  }
  for (const token of tokens(query)) {
    if (token === "pull" || token === "requests" || token === "request") continue;
    if (hasTerm(text, words, token)) {
      present.push(token);
      continue;
    }
    const synonym = equivalents(token).find((option) => option !== token && hasTerm(text, words, option));
    if (synonym) present.push(synonym);
  }
  const boost = phraseBoost(query);
  for (const term of boost.terms) {
    if (hasTerm(text, words, term)) present.push(term);
  }
  const queryWords = new Set(tokens(query));
  const picked = [...new Set(present)]
    .filter((term) => queryWords.has(term))
    .filter((term) => term.includes(" ") || term.length >= 4)
    .slice(0, 2);
  const category = CATEGORIES.find((row) => row.slug === item.section)?.name ?? "this directory";
  if (!picked.length) return `Listed under ${category}.`;
  const terms = picked.map((term) => `“${term}”`).join(" and ");
  return `Matches ${terms} in ${category}.`;
}

export function searchCatalog(
  query: string,
  limit = 40,
  filters: { source?: string; section?: string; xOnly?: boolean } = {},
): SearchHit[] {
  const trimmed = query.trim();
  if (!trimmed) return [];
  const queryTokens = tokens(trimmed);
  const phrase = normalize(trimmed);
  const boost = phraseBoost(trimmed);
  const hits: SearchHit[] = [];
  const wantsN8n = /\bn8n\b/.test(phrase);

  for (const item of INDEX) {
    if (filters.xOnly && item.source !== "x") continue;
    if (filters.source && filters.source !== "all" && item.source !== filters.source) continue;
    if (filters.section && filters.section !== "all" && item.section !== filters.section) continue;

    const text = haystack(item);
    const words = text.split(" ");
    let score = 0;
    let originalHits = 0;

    if (text.includes(phrase)) {
      score += 18;
    }

    for (const token of queryTokens) {
      const options = equivalents(token);
      const direct = options.some((option) => stemForms(token).includes(option) && hasTerm(text, words, option));
      const synonym = options.find((option) => !stemForms(token).includes(option) && hasTerm(text, words, option));
      if (!direct && !synonym) continue;
      originalHits += 1;
      const hitTerm = direct ? token : synonym!;
      const inName = hasTerm(normalize(item.name), normalize(item.name).split(" "), hitTerm);
      score += direct ? (inName ? 12 : 7) : inName ? 8 : 4;
    }

    let phraseHits = 0;
    for (const term of boost.terms) {
      if (!hasTerm(text, words, term)) continue;
      phraseHits += 1;
      score += 6;
    }
    if (phraseHits > 0) originalHits += 1;

    const writingGoal = phrase.includes("less like ai") || phrase.includes("sound less like");
    const writingText = /\b(writing|humaniz\w*|prose|rewrite|rewriter)\b/.test(text);
    if (boost.categories.includes(item.section)) {
      if (!writingGoal || writingText) score += 10;
      originalHits += 1;
    }

    if (writingGoal) {
      const detectorOnly = /\bdetector\b/.test(text) && !writingText;
      if (writingText) score += 14;
      if (detectorOnly) score -= 10;
    }

    if (originalHits === 0 || score <= 0) continue;
    if (queryTokens.length >= 3 && originalHits < 2 && phraseHits === 0 && !text.includes(phrase)) continue;

    score += Math.min(1.6, Math.log10((item.stars ?? 0) + 10) * 0.22);
    score += Math.min(1.8, Math.log10((item.views ?? 0) + 10) * 0.18);
    if (item.source === "n8n" && !wantsN8n) score -= 4;

    const card = directoryCard(item.slug);
    if (!card) continue;
    hits.push({
      item: card,
      score,
      why: whyFor(item, trimmed),
    });
  }

  return hits.sort((a, b) => b.score - a.score || a.item.name.localeCompare(b.item.name)).slice(0, limit);
}

export function groupHits(hits: SearchHit[]): { groups: Record<string, SearchHit[]>; n8n: SearchHit[] } {
  const groups: Record<string, SearchHit[]> = {};
  const n8n: SearchHit[] = [];
  for (const hit of hits) {
    if (hit.item.source === "n8n") {
      n8n.push(hit);
      continue;
    }
    groups[hit.item.section] ??= [];
    groups[hit.item.section].push(hit);
  }
  return { groups, n8n };
}

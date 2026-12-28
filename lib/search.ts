import { allItems } from "@/lib/catalog";
import type { CatalogItem, SearchHit } from "@/lib/types";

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
  design: ["ui", "figma", "frontend", "brand", "landing"],
  landing: ["landing page", "frontend", "website", "ui"],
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
};

function normalize(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9+.#\s-]/g, " ").replace(/\s+/g, " ").trim();
}

function tokens(value: string): string[] {
  return normalize(value)
    .split(" ")
    .filter((token) => token.length > 1 && !STOP.has(token));
}

const STOP = new Set([
  "a", "an", "the", "my", "me", "to", "for", "of", "and", "or", "in", "on", "with", "from", "into", "every", "please", "want", "need", "how", "do", "i",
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

function haystack(item: CatalogItem): string {
  return normalize(
    [item.name, item.summary, item.category, item.goals.join(" "), item.keywords.join(" "), item.useCases.join(" "), item.whoItsFor].join(" "),
  );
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

function whyFor(item: CatalogItem, query: string): string {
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
  const picked = [...new Set(present)].filter((term) => term.includes(" ") || term.length >= 5).slice(0, 2);
  const goal = item.goals[0] ? `${item.goals[0].toLowerCase()} work` : "this job";
  if (!picked.length) return `Why this fits: useful for ${goal}.`;
  const terms = picked.map((term) => `“${term}”`).join(" and ");
  return `Why this fits: tagged ${terms} for ${goal}.`;
}

export function searchCatalog(query: string, limit = 40): SearchHit[] {
  const trimmed = query.trim();
  if (!trimmed) return [];
  const queryTokens = tokens(trimmed);
  const phrase = normalize(trimmed);
  const hits: SearchHit[] = [];

  for (const item of allItems()) {
    const text = haystack(item);
    const words = text.split(" ");
    let score = 0;
    const matched: string[] = [];
    let originalHits = 0;

    if (text.includes(phrase)) {
      score += 18;
      matched.push(phrase);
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
      matched.push(hitTerm);
    }

    const goalHit = item.goals.some((goal) => phrase.includes(goal.toLowerCase()));
    if (goalHit) score += 4;

    // A result has to match the words the person typed, not only a loose synonym.
    if (originalHits === 0 || score <= 0) continue;
    if (queryTokens.length >= 3 && originalHits < 2 && !text.includes(phrase)) continue;

    // Popularity is a tie-breaker. Relevance has to win, or a famous repo
    // outranks a workflow that actually matches the goal.
    score += Math.min(1.6, Math.log10((item.popularity.githubStars ?? 0) + 10) * 0.22);
    score += Math.min(1.8, Math.log10((item.popularity.xViews ?? 0) + 10) * 0.18);

    hits.push({
      item,
      score,
      why: whyFor(item, trimmed),
    });
  }

  return hits.sort((a, b) => b.score - a.score).slice(0, limit);
}

export function groupHits(hits: SearchHit[]): Record<string, SearchHit[]> {
  const groups: Record<string, SearchHit[]> = {};
  for (const hit of hits) {
    groups[hit.item.category] ??= [];
    groups[hit.item.category].push(hit);
  }
  return groups;
}

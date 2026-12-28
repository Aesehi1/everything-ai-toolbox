export const CATEGORIES = [
  {
    slug: "claude-skills",
    name: "Claude Skills",
    short: "Skills",
    blurb: "Reusable Claude and Claude Code skills for a specific job.",
    color: "#ff7a45",
  },
  {
    slug: "chatgpt-prompts",
    name: "ChatGPT prompts",
    short: "Prompts",
    blurb: "Copy-ready prompts for writing, analysis, sales, and personal work.",
    color: "#f0c14a",
  },
  {
    slug: "codex-skills",
    name: "Codex skills",
    short: "Codex",
    blurb: "Skills and docs for OpenAI Codex.",
    color: "#7aa2ff",
  },
  {
    slug: "mcp-servers",
    name: "MCP servers",
    short: "MCP",
    blurb: "Servers that connect an agent to files, browsers, apps, and data.",
    color: "#5ee0c0",
  },
  {
    slug: "ai-agents",
    name: "AI agents",
    short: "Agents",
    blurb: "Agents and frameworks that carry out multi-step work.",
    color: "#d6ff4b",
  },
  {
    slug: "n8n-workflows",
    name: "n8n workflows",
    short: "n8n",
    blurb: "Importable n8n workflows for inbox, content, sales, and ops.",
    color: "#ff5d8f",
  },
  {
    slug: "automation-templates",
    name: "Automation templates",
    short: "Automations",
    blurb: "Hosted and open automation templates you can turn on.",
    color: "#c084fc",
  },
  {
    slug: "ai-cheat-sheets",
    name: "AI cheat sheets",
    short: "Sheets",
    blurb: "Short guides, prompt libraries, and field notes.",
    color: "#67e8f9",
  },
  {
    slug: "open-source-ai-tools",
    name: "Open-source AI tools",
    short: "Open source",
    blurb: "Models, runtimes, and tools you can run or inspect yourself.",
    color: "#fb7185",
  },
] as const;

export const GOALS = [
  { slug: "coding", name: "Coding", blurb: "Review code, fix CI, ship changes." },
  { slug: "marketing", name: "Marketing", blurb: "SEO, ads, social, and campaigns." },
  { slug: "sales", name: "Sales", blurb: "Research leads and write outreach." },
  { slug: "research", name: "Research", blurb: "Find sources and write a brief." },
  { slug: "content", name: "Content", blurb: "Turn videos, notes, and ideas into posts." },
  { slug: "productivity", name: "Productivity", blurb: "Inbox, meetings, and daily digests." },
  { slug: "data", name: "Data", blurb: "Spreadsheets, SQL, and extraction." },
  { slug: "design", name: "Design", blurb: "UI, brand, slides, and visuals." },
  { slug: "personal", name: "Personal", blurb: "Career, travel, health, and home." },
] as const;

export type CategorySlug = (typeof CATEGORIES)[number]["slug"];
export type GoalName = (typeof GOALS)[number]["name"];

export type Popularity = {
  githubStars?: number | null;
  githubRepo?: string | null;
  xViews?: number;
  xLikes?: number;
  xPostUrl?: string;
  xGatheredAt?: string;
  gatheredAt?: string;
  pushedAt?: string;
};

export type CatalogItem = {
  slug: string;
  name: string;
  category: CategorySlug;
  summary: string;
  whoItsFor: string;
  howTo: string[];
  copyLabel: string;
  copyText: string;
  sourceUrl: string;
  sourceLabel: string;
  goals: string[];
  keywords: string[];
  useCases: string[];
  popularity: Popularity;
  licenseNote: string;
  added: string;
  updated: string;
  contributor?: string;
};

export type Catalog = {
  name: string;
  generatedAt: string;
  xDataGatheredAt: string;
  schemaVersion: number;
  counts: Record<string, number>;
  items: CatalogItem[];
};

export type SearchHit = {
  item: CatalogItem;
  score: number;
  why: string;
};

export function categoryBySlug(slug: string) {
  return CATEGORIES.find((category) => category.slug === slug);
}

export function goalBySlug(slug: string) {
  return GOALS.find((goal) => goal.slug === slug);
}

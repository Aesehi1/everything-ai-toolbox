export const CATEGORIES = [
  {
    slug: "claude-skills",
    name: "Claude Skills",
    short: "Skills",
    blurb: "Reusable Claude and Claude Code skills for a specific job.",
    line: "Hand Claude a new skill in one command.",
    color: "#ff7a45",
    mark: "Sk",
  },
  {
    slug: "chatgpt-prompts",
    name: "ChatGPT prompts",
    short: "Prompts",
    blurb: "Copy-ready prompts for writing, analysis, sales, and personal work.",
    line: "Paste a prompt when you already know the job.",
    color: "#f0c14a",
    mark: "Pr",
  },
  {
    slug: "codex-skills",
    name: "Codex skills",
    short: "Codex",
    blurb: "Skills and docs for OpenAI Codex.",
    line: "Give Codex the steps for one coding job.",
    color: "#7aa2ff",
    mark: "Cx",
  },
  {
    slug: "mcp-servers",
    name: "MCP servers",
    short: "MCP",
    blurb: "Servers that connect an agent to files, browsers, apps, and data.",
    line: "Plug the agent into files, browsers, and apps.",
    color: "#5ee0c0",
    mark: "Mc",
  },
  {
    slug: "ai-agents",
    name: "AI agents",
    short: "Agents",
    blurb: "Agents and frameworks that carry out multi-step work.",
    line: "Hand off a multi-step job and check the result.",
    color: "#d6ff4b",
    mark: "Ag",
  },
  {
    slug: "n8n-workflows",
    name: "n8n Workflows",
    short: "n8n",
    blurb: "Importable n8n workflows for inbox, content, sales, and ops.",
    line: "Import a workflow and connect your own accounts.",
    color: "#ff5d8f",
    mark: "n8",
  },
  {
    slug: "automation-templates",
    name: "Automation templates",
    short: "Automations",
    blurb: "Hosted and open automation templates you can turn on.",
    line: "Let the busywork run itself overnight.",
    color: "#c084fc",
    mark: "Au",
  },
  {
    slug: "ai-cheat-sheets",
    name: "AI cheat sheets",
    short: "Sheets",
    blurb: "Short guides, prompt libraries, and field notes.",
    line: "Keep the short version next to the work.",
    color: "#67e8f9",
    mark: "Ch",
  },
  {
    slug: "models",
    name: "Models",
    short: "Models",
    blurb: "Open model weights and the tooling used to run, train, or serve them.",
    line: "Pick a model, then run it or build on it.",
    color: "#fb7185",
    mark: "Mo",
  },
  {
    slug: "open-source-ai-tools",
    name: "Open-source AI tools",
    short: "Open source",
    blurb: "Models, runtimes, and tools you can run or inspect yourself.",
    line: "Run it yourself and read the code.",
    color: "#fb7185",
    mark: "Os",
  },
  {
    slug: "design",
    name: "Design",
    short: "Design",
    blurb: "UI, frontend, and visual resources for sites, products, and brand work.",
    line: "Design the screen before you argue about the code.",
    color: "#f9a8d4",
    mark: "De",
  },
  {
    slug: "removing-ai-slop",
    name: "Removing AI slop",
    short: "Anti-slop",
    blurb: "Skills, prompts, and checks that pull generic design and writing back toward something specific.",
    line: "Make your site stop looking like ChatGPT made it.",
    color: "#fdba74",
    mark: "Sl",
  },
  {
    slug: "gaming",
    name: "Gaming",
    short: "Games",
    blurb: "Engines, skills, MCP servers, and agents for building and modding games.",
    line: "Let Claude build the level with you.",
    color: "#86efac",
    mark: "Gm",
  },
  {
    slug: "vibe-coding",
    name: "Vibe coding and app builders",
    short: "Vibe coding",
    blurb: "Claude Code, Codex, Cursor, and app builders for shipping software from a prompt.",
    line: "Describe the app, then edit what the builder ships.",
    color: "#a5b4fc",
    mark: "Vb",
  },
  {
    slug: "image-video-voice",
    name: "Image, video, and voice generation",
    short: "Media",
    blurb: "Models, skills, and workflows for images, video, speech, and voice.",
    line: "Make the video, the voice, and the picture.",
    color: "#f0abfc",
    mark: "Md",
  },
  {
    slug: "marketing-growth",
    name: "Marketing and growth",
    short: "Growth",
    blurb: "SEO, campaigns, outreach, and social growth resources.",
    line: "Find the page, the keyword, or the crawl that is stuck.",
    color: "#fcd34d",
    mark: "Gr",
  },
  {
    slug: "research-data",
    name: "Research and data",
    short: "Research",
    blurb: "Research agents, scrapers, PDFs, spreadsheets, and data tools.",
    line: "Pull the source, the table, or the paper into one place.",
    color: "#93c5fd",
    mark: "Rd",
  },
  {
    slug: "browser-agents",
    name: "Browser and computer-use agents",
    short: "Browser",
    blurb: "Agents and MCP servers that operate a browser or desktop.",
    line: "Let the agent click through the site for you.",
    color: "#67e8f9",
    mark: "Br",
  },
  {
    slug: "local-private-ai",
    name: "Local and private AI",
    short: "Local",
    blurb: "Run models and assistants on your own machine, offline or self-hosted.",
    line: "Keep the model on your own machine.",
    color: "#bef264",
    mark: "Lo",
  },
  {
    slug: "memory-rag",
    name: "Memory, context, and RAG",
    short: "Memory",
    blurb: "Memory, retrieval, context, and knowledge-base tools for agents.",
    line: "Give the agent notes it can look up later.",
    color: "#c4b5fd",
    mark: "Rg",
  },
  {
    slug: "security-evals",
    name: "Security and evals",
    short: "Security",
    blurb: "Evaluations, guardrails, scanners, and security checks for models and agents.",
    line: "Test the model before you trust the answer.",
    color: "#fda4af",
    mark: "Se",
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

export const RESOURCE_TYPES = [
  "Skill",
  "Prompt",
  "MCP server",
  "Agent",
  "Workflow",
  "Template",
  "Cheat sheet",
  "Rules file",
  "Design resource",
  "Tool",
  "Plugin",
  "Benchmark",
] as const;

export type CategorySlug = (typeof CATEGORIES)[number]["slug"];
export type GoalName = (typeof GOALS)[number]["name"];
export type ResourceType = (typeof RESOURCE_TYPES)[number];

export type SourcePost = {
  url: string;
  author?: string;
  created_at?: string;
  views?: number;
  likes?: number;
  reposts?: number;
};

export type Popularity = {
  githubStars?: number | null;
  githubRepo?: string | null;
  xViews?: number;
  xViewsRaw?: number;
  xLikes?: number;
  xPostUrl?: string;
  xGatheredAt?: string;
  gatheredAt?: string;
  pushedAt?: string;
  trendScore?: number;
  latestPostAt?: string | null;
  verified_at?: string;
};

export type CatalogItem = {
  slug: string;
  name: string;
  category: CategorySlug;
  categories: CategorySlug[];
  resourceType: string;
  origin: "trending-on-x" | "curated";
  summary: string;
  summary_original?: string;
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
  sourcePosts?: SourcePost[];
  contributor?: string;
  verified_at?: string;
  stale?: boolean;
  firstSeen?: string | null;
  isNew?: boolean;
};

export type Catalog = {
  name: string;
  generatedAt: string;
  xDataGatheredAt: string;
  schemaVersion: number;
  counts: Record<string, number>;
  items: CatalogItem[];
};

export type SourceKind = "x" | "github" | "n8n" | "huggingface" | "prompts.chat";
export type Tier = "loved-on-x" | "library";

export type LibraryItem = {
  slug: string;
  name: string;
  description: string;
  description_original?: string;
  source: Exclude<SourceKind, "x">;
  tier: "library";
  section: CategorySlug;
  stars: number | null;
  likes: number | null;
  views: number | null;
  lastUpdated: string | null;
  license: string | null;
  language: string | null;
  url: string;
  githubRepo: string | null;
  previewImage: string | null;
  contributors: number | null;
  rankScore: number;
};

export type DirectoryCard = {
  slug: string;
  name: string;
  summary: string;
  section: CategorySlug;
  source: SourceKind;
  tier: Tier;
  resourceType?: string;
  stars?: number | null;
  likes?: number | null;
  views?: number | null;
  lastUpdated?: string | null;
  license?: string | null;
  language?: string | null;
  url: string;
  githubRepo?: string | null;
  previewImage?: string | null;
  isNew?: boolean;
  firstSeen?: string | null;
};

export type SearchHit = {
  item: DirectoryCard;
  score: number;
  why: string;
};

export function categoryBySlug(slug: string) {
  return CATEGORIES.find((category) => category.slug === slug);
}

export function goalBySlug(slug: string) {
  return GOALS.find((goal) => goal.slug === slug);
}

export function itemCategories(item: CatalogItem): CategorySlug[] {
  return item.categories?.length ? item.categories : [item.category];
}

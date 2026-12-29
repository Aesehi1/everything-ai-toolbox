import libraryJson from "@/data/library.json";
import reportJson from "@/data/library-build-report.json";
import { catalog, isNewsOrArticle, lovedOnX } from "@/lib/catalog";
import { githubPreviewUrl, githubRepo } from "@/lib/github";
import {
  CATEGORIES,
  itemCategories,
  type CatalogItem,
  type CategorySlug,
  type DirectoryCard,
  type LibraryItem,
  type SourceKind,
} from "@/lib/types";

type LibraryFile = { generatedAt: string; items: LibraryItem[] };
type ReportFile = {
  generatedAt: string;
  catalog: number;
  library: number;
  total: number;
  libraryBySource: Record<string, number>;
  libraryBySection: Record<string, number>;
  combinedBySection: Record<string, number>;
};

const libraryFile = libraryJson as LibraryFile;
const report = reportJson as ReportFile;

export const libraryItems = libraryFile.items;
export const directoryReport = report;
export const directoryTotal = catalog.items.length + libraryItems.length;
export const libraryGeneratedAt = libraryFile.generatedAt;

const libraryBySlug = new Map(libraryItems.map((item) => [item.slug, item]));

export function libraryBySlugLookup(slug: string): LibraryItem | undefined {
  return libraryBySlug.get(slug);
}

export function cardFromCatalog(item: CatalogItem): DirectoryCard {
  const repo = githubRepo(item);
  return {
    slug: item.slug,
    name: item.name,
    summary: item.summary,
    section: item.category,
    source: "x",
    tier: "loved-on-x",
    resourceType: item.resourceType,
    stars: item.popularity.githubStars,
    likes: item.popularity.xLikes,
    views: item.popularity.xViews,
    lastUpdated: item.updated,
    license: null,
    language: null,
    url: item.sourceUrl,
    githubRepo: repo,
    previewImage: githubPreviewUrl(item),
    isNew: item.isNew,
    firstSeen: item.firstSeen,
  };
}

export function cardFromLibrary(item: LibraryItem): DirectoryCard {
  return {
    slug: item.slug,
    name: item.name,
    summary: item.description,
    section: item.section,
    source: item.source,
    tier: "library",
    stars: item.stars,
    likes: item.likes,
    views: item.views,
    lastUpdated: item.lastUpdated,
    license: item.license,
    language: item.language,
    url: item.url,
    githubRepo: item.githubRepo,
    previewImage: item.previewImage,
  };
}

export function directoryCard(slug: string): DirectoryCard | undefined {
  const catalogItem = catalog.items.find((item) => item.slug === slug);
  if (catalogItem) return cardFromCatalog(catalogItem);
  const libraryItem = libraryBySlug.get(slug);
  return libraryItem ? cardFromLibrary(libraryItem) : undefined;
}

export function sectionCounts(): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const category of CATEGORIES) counts[category.slug] = 0;
  for (const item of catalog.items) {
    for (const slug of itemCategories(item)) counts[slug] = (counts[slug] ?? 0) + 1;
  }
  for (const item of libraryItems) counts[item.section] = (counts[item.section] ?? 0) + 1;
  return counts;
}

export function librarySectionCount(slug: string): number {
  return libraryItems.filter((item) => item.section === slug).length;
}

export function cardsInSection(slug: string): DirectoryCard[] {
  const loved = catalog.items
    .filter((item) => itemCategories(item).includes(slug as CategorySlug))
    .map(cardFromCatalog);
  const library = libraryItems.filter((item) => item.section === slug).map(cardFromLibrary);
  return [...loved, ...library];
}

export function sortDirectory(cards: DirectoryCard[], sort: string): DirectoryCard[] {
  const copy = [...cards];
  if (sort === "loved" || sort === "stars") {
    return copy.sort((a, b) => (b.stars ?? b.likes ?? b.views ?? 0) - (a.stars ?? a.likes ?? a.views ?? 0) || a.name.localeCompare(b.name));
  }
  if (sort === "newest") {
    return copy.sort((a, b) => (b.lastUpdated || "").localeCompare(a.lastUpdated || "") || a.name.localeCompare(b.name));
  }
  if (sort === "latest") {
    return copy.sort((a, b) => (b.firstSeen || b.lastUpdated || "").localeCompare(a.firstSeen || a.lastUpdated || "") || a.name.localeCompare(b.name));
  }
  return copy.sort((a, b) => {
    if (a.tier !== b.tier) return a.tier === "loved-on-x" ? -1 : 1;
    if (a.tier === "loved-on-x") return (b.views ?? 0) - (a.views ?? 0) || a.name.localeCompare(b.name);
    const left = libraryBySlug.get(a.slug)?.rankScore ?? 0;
    const right = libraryBySlug.get(b.slug)?.rankScore ?? 0;
    return right - left || a.name.localeCompare(b.name);
  });
}

export function paginate<T>(rows: T[], page: number, size = 40): { rows: T[]; page: number; pages: number; total: number } {
  const pages = Math.max(1, Math.ceil(rows.length / size));
  const current = Math.min(Math.max(1, page), pages);
  const start = (current - 1) * size;
  return { rows: rows.slice(start, start + size), page: current, pages, total: rows.length };
}

export function lovedCards(limit = 5): DirectoryCard[] {
  return lovedOnX(limit).map(cardFromCatalog);
}

export function libraryHomeCards(limit = 8): DirectoryCard[] {
  return libraryItems
    .filter((item) => item.source !== "n8n")
    .slice()
    .sort((a, b) => b.rankScore - a.rankScore || a.name.localeCompare(b.name))
    .slice(0, limit)
    .map(cardFromLibrary);
}

export function libraryCards(limit?: number): DirectoryCard[] {
  const rows = libraryItems
    .slice()
    .sort((a, b) => b.rankScore - a.rankScore || a.name.localeCompare(b.name))
    .map(cardFromLibrary);
  return typeof limit === "number" ? rows.slice(0, limit) : rows;
}

function catalogMatchesSection(item: CatalogItem, section: string): boolean {
  return section === "all" || itemCategories(item).includes(section as CategorySlug);
}

export function cardsForFilters(source = "all", section = "all"): DirectoryCard[] {
  const rows: DirectoryCard[] = [];
  if (source === "all" || source === "x") {
    const ranked = lovedOnX(catalog.items.length)
      .filter((item) => catalogMatchesSection(item, section))
      .map(cardFromCatalog);
    const rankedSlugs = new Set(ranked.map((item) => item.slug));
    const rest = catalog.items
      .filter((item) => !rankedSlugs.has(item.slug) && catalogMatchesSection(item, section))
      .map(cardFromCatalog);
    rows.push(...ranked, ...rest);
  }
  if (source !== "x") {
    const library = libraryItems
      .filter((item) => (source === "all" || item.source === source) && (section === "all" || item.section === section))
      .slice()
      .sort((a, b) => b.rankScore - a.rankScore || a.name.localeCompare(b.name))
      .map(cardFromLibrary);
    rows.push(...library);
  }
  return rows;
}

export function latestCatalogCards(): DirectoryCard[] {
  return catalog.items.map(cardFromCatalog);
}

export function cardsForSlugs(slugs: string[]): DirectoryCard[] {
  return slugs.map((slug) => directoryCard(slug)).filter((card): card is DirectoryCard => Boolean(card));
}

export function sourceCounts(): Record<SourceKind, number> {
  const counts: Record<SourceKind, number> = {
    x: catalog.items.length,
    github: 0,
    n8n: 0,
    huggingface: 0,
    "prompts.chat": 0,
  };
  for (const item of libraryItems) counts[item.source] += 1;
  return counts;
}

export function newsExcludedFromLoved(): string[] {
  return catalog.items.filter(isNewsOrArticle).map((item) => item.slug);
}

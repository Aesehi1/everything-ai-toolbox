import catalogJson from "@/data/catalog.json";
import { formatCount } from "@/lib/format";
import { itemCategories, type Catalog, type CatalogItem } from "@/lib/types";

export { formatCount };

export const catalog = catalogJson as Catalog;

export function isNewsOrArticle(item: CatalogItem): boolean {
  const slug = item.slug.toLowerCase();
  const name = item.name.toLowerCase();
  return slug.endsWith("-article") || /\b(article|newsletter|roundup)$/.test(name) || /\b(news|newsletter)\b/.test(name);
}

export function allItems(): CatalogItem[] {
  return catalog.items;
}

export function itemBySlug(slug: string): CatalogItem | undefined {
  return catalog.items.find((item) => item.slug === slug);
}

export function itemsByCategory(category: string): CatalogItem[] {
  return catalog.items.filter((item) => itemCategories(item).includes(category as CatalogItem["category"]));
}

export function itemsByGoal(goalName: string): CatalogItem[] {
  return catalog.items.filter((item) => item.goals.includes(goalName));
}

export function trendScore(item: CatalogItem): number {
  if (typeof item.popularity.trendScore === "number") return item.popularity.trendScore;
  const views = item.popularity.xViews ?? 0;
  if (views > 0) return 1_000_000_000 + views;
  const stars = item.popularity.githubStars ?? 0;
  const likes = item.popularity.xLikes ?? 0;
  return stars + likes * 20;
}

export function lovedOnX(limit = 8): CatalogItem[] {
  const seen = new Set<string>();
  const picked: CatalogItem[] = [];
  const ranked = [...catalog.items]
    .filter((item) => !isNewsOrArticle(item) && (item.popularity.xViews ?? 0) > 0)
    .sort(
      (a, b) =>
        (b.popularity.xViews ?? 0) - (a.popularity.xViews ?? 0) ||
        (b.popularity.xLikes ?? 0) - (a.popularity.xLikes ?? 0) ||
        a.name.localeCompare(b.name),
    );
  for (const item of ranked) {
    const key = item.popularity.githubRepo || item.slug;
    if (seen.has(key)) continue;
    seen.add(key);
    picked.push(item);
    if (picked.length === limit) break;
  }
  return picked;
}

export function trendingItems(limit = 8): CatalogItem[] {
  const seen = new Set<string>();
  const picked: CatalogItem[] = [];
  const ranked = [...catalog.items]
    .filter((item) => !isNewsOrArticle(item) && ((item.popularity.xViews ?? 0) > 0 || (item.popularity.trendScore ?? 0) > 0))
    .sort((a, b) => trendScore(b) - trendScore(a));
  for (const item of ranked) {
    const key = item.popularity.githubRepo || item.slug;
    if (seen.has(key)) continue;
    seen.add(key);
    picked.push(item);
    if (picked.length === limit) break;
  }
  return picked;
}

export function hotInCategory(category: string, limit = 4): CatalogItem[] {
  return sortItems(
    itemsByCategory(category).filter((item) => (item.popularity.xViews ?? 0) > 0),
    "trending",
  ).slice(0, limit);
}

export function lovedScore(item: CatalogItem): number {
  const stars = item.popularity.githubStars ?? 0;
  const likes = item.popularity.xLikes ?? 0;
  return stars + likes * 40;
}

export function sortItems(items: CatalogItem[], sort: string): CatalogItem[] {
  const copy = [...items];
  if (sort === "loved") {
    return copy.sort((a, b) => lovedScore(b) - lovedScore(a));
  }
  if (sort === "newest") {
    return copy.sort((a, b) => freshness(b).localeCompare(freshness(a)) || a.name.localeCompare(b.name));
  }
  if (sort === "latest") {
    return copy.sort((a, b) => (b.firstSeen || "").localeCompare(a.firstSeen || "") || trendScore(b) - trendScore(a) || a.name.localeCompare(b.name));
  }
  return copy.sort((a, b) => trendScore(b) - trendScore(a) || a.name.localeCompare(b.name));
}

export function newThisWeek(limit = 8): CatalogItem[] {
  return sortItems(
    catalog.items.filter((item) => (item.firstSeen || "") >= "2026-12-21"),
    "latest",
  ).slice(0, limit);
}

function freshness(item: CatalogItem): string {
  return item.popularity.latestPostAt || item.popularity.pushedAt || item.updated || item.added;
}

export function originLabel(item: CatalogItem): string {
  return item.origin === "curated" ? "Added from the source" : "Seen on X";
}

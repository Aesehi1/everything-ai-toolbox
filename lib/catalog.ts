import catalogJson from "@/data/catalog.json";
import type { Catalog, CatalogItem } from "@/lib/types";

export const catalog = catalogJson as Catalog;

export function allItems(): CatalogItem[] {
  return catalog.items;
}

export function itemBySlug(slug: string): CatalogItem | undefined {
  return catalog.items.find((item) => item.slug === slug);
}

export function itemsByCategory(category: string): CatalogItem[] {
  return catalog.items.filter((item) => item.category === category);
}

export function itemsByGoal(goalName: string): CatalogItem[] {
  return catalog.items.filter((item) => item.goals.includes(goalName));
}

export function trendingItems(limit = 8): CatalogItem[] {
  const seen = new Set<string>();
  const picked: CatalogItem[] = [];
  const ranked = [...catalog.items]
    .filter((item) => (item.popularity.xViews ?? 0) > 0)
    .sort((a, b) => (b.popularity.xViews ?? 0) - (a.popularity.xViews ?? 0));
  for (const item of ranked) {
    const key = item.popularity.xPostUrl || item.slug;
    if (seen.has(key)) continue;
    seen.add(key);
    picked.push(item);
    if (picked.length === limit) break;
  }
  return picked;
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
  return copy.sort((a, b) => trendScore(b) - trendScore(a) || a.name.localeCompare(b.name));
}

function trendScore(item: CatalogItem): number {
  const views = item.popularity.xViews ?? 0;
  if (views > 0) return 1_000_000_000 + views;
  const stars = item.popularity.githubStars ?? 0;
  const likes = item.popularity.xLikes ?? 0;
  const pushed = item.popularity.pushedAt ? Date.parse(item.popularity.pushedAt) : 0;
  const snapshot = Date.parse("2026-12-28T00:00:00Z");
  const ageDays = pushed ? Math.max(1, (snapshot - pushed) / 86_400_000) : 180;
  return stars / Math.sqrt(ageDays) + likes * 20;
}

function freshness(item: CatalogItem): string {
  return item.popularity.pushedAt || item.updated || item.added;
}

export function formatCount(value?: number | null): string {
  if (value == null) return "—";
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1).replace(/\.0$/, "")}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(1).replace(/\.0$/, "")}k`;
  return String(value);
}

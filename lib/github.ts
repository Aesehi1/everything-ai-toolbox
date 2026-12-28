import type { CatalogItem } from "@/lib/types";

const REPO = /^[\w.-]+\/[\w.-]+$/;

export function githubRepo(item: CatalogItem): string | null {
  const stored = item.popularity.githubRepo?.trim();
  if (stored && REPO.test(stored)) return stored;
  try {
    const url = new URL(item.sourceUrl);
    if (url.hostname !== "github.com" && url.hostname !== "www.github.com") return null;
    const parts = url.pathname.split("/").filter(Boolean);
    if (parts.length >= 2 && REPO.test(`${parts[0]}/${parts[1]}`)) {
      return `${parts[0]}/${parts[1]}`;
    }
  } catch {
    return null;
  }
  return null;
}

export function githubPreviewUrl(item: CatalogItem): string | null {
  const repo = githubRepo(item);
  return repo ? `https://opengraph.githubassets.com/1/${repo}` : null;
}

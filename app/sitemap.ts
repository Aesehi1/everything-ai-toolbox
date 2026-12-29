import type { MetadataRoute } from "next";
import { allItems } from "@/lib/catalog";
import { libraryItems } from "@/lib/directory";
import { CATEGORIES, GOALS } from "@/lib/types";

export default function sitemap(): MetadataRoute.Sitemap {
  const base = "";
  return [
    { url: `${base}/`, changeFrequency: "daily", priority: 1 },
    { url: `${base}/search`, changeFrequency: "weekly", priority: 0.6 },
    { url: `${base}/library`, changeFrequency: "weekly", priority: 0.7 },
    { url: `${base}/loved`, changeFrequency: "weekly", priority: 0.7 },
    { url: `${base}/about`, changeFrequency: "monthly", priority: 0.3 },
    ...CATEGORIES.map((category) => ({ url: `${base}/categories/${category.slug}`, changeFrequency: "weekly" as const, priority: 0.7 })),
    ...GOALS.map((goal) => ({ url: `${base}/goals/${goal.slug}`, changeFrequency: "weekly" as const, priority: 0.6 })),
    ...allItems().map((item) => ({ url: `${base}/items/${item.slug}`, changeFrequency: "weekly" as const, priority: 0.5 })),
    ...libraryItems.map((item) => ({ url: `${base}/items/${item.slug}`, changeFrequency: "weekly" as const, priority: 0.4 })),
  ];
}

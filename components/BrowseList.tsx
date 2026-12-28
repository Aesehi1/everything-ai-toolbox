"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { ItemCard } from "@/components/ItemCard";
import { sortItems } from "@/lib/catalog";
import type { CatalogItem } from "@/lib/types";

function BrowseInner({ items, basePath }: { items: CatalogItem[]; basePath: string }) {
  const params = useSearchParams();
  const sort = params.get("sort") || "trending";
  const sorted = sortItems(items, sort);
  const options = [
    ["trending", "Trending"],
    ["loved", "Most loved"],
    ["newest", "Newest"],
  ] as const;
  return (
    <div>
      <div className="toolbar">
        {options.map(([value, label]) => (
          <Link
            key={value}
            href={`${basePath}?sort=${value}`}
            className="chip"
            aria-current={sort === value ? "true" : undefined}
          >
            {label}
          </Link>
        ))}
      </div>
      <div className="grid cards">
        {sorted.map((item) => (
          <ItemCard key={item.slug} item={item} />
        ))}
      </div>
    </div>
  );
}

export function BrowseList({ items, basePath }: { items: CatalogItem[]; basePath: string }) {
  return (
    <Suspense fallback={<p className="muted">Loading…</p>}>
      <BrowseInner items={items} basePath={basePath} />
    </Suspense>
  );
}

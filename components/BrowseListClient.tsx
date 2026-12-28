"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { ItemCard } from "@/components/ItemCard";
import { sortItems } from "@/lib/catalog";
import type { CatalogItem } from "@/lib/types";

function hrefFor(basePath: string, sort: string, type: string, defaultSort: string) {
  const params = new URLSearchParams();
  if (sort && sort !== defaultSort) params.set("sort", sort);
  if (type && type !== "all") params.set("type", type);
  const query = params.toString();
  return query ? `${basePath}?${query}` : basePath;
}

function BrowseInner({
  items,
  basePath,
  defaultSort,
}: {
  items: CatalogItem[];
  basePath: string;
  defaultSort: string;
}) {
  const params = useSearchParams();
  const sort = params.get("sort") || defaultSort;
  const type = params.get("type") || "all";
  const types = [...new Set(items.map((item) => item.resourceType))].sort();
  const filtered = type === "all" ? items : items.filter((item) => item.resourceType === type);
  const sorted = sortItems(filtered, sort);
  const options = [
    ["trending", "Trending"],
    ["loved", "Most starred"],
    ["newest", "Recently updated"],
    ["latest", "Latest"],
  ] as const;
  return (
    <div>
      <div className="toolbar" aria-label="Sort">
        {options.map(([value, label]) => (
          <Link
            key={value}
            href={hrefFor(basePath, value, type, defaultSort)}
            className="chip"
            aria-current={sort === value ? "true" : undefined}
          >
            {label}
          </Link>
        ))}
      </div>
      <div className="toolbar" aria-label="Resource type">
        <Link href={hrefFor(basePath, sort, "all", defaultSort)} className="chip" aria-current={type === "all" ? "true" : undefined}>
          All types
        </Link>
        {types.map((value) => (
          <Link
            key={value}
            href={hrefFor(basePath, sort, value, defaultSort)}
            className="chip"
            aria-current={type === value ? "true" : undefined}
          >
            {value}
          </Link>
        ))}
      </div>
      <p className="muted">{sorted.length} entries</p>
      <div className="grid cards">
        {sorted.map((item) => (
          <ItemCard key={item.slug} item={item} preview={false} />
        ))}
      </div>
    </div>
  );
}

export function BrowseListClient({
  items,
  basePath,
  defaultSort = "latest",
}: {
  items: CatalogItem[];
  basePath: string;
  defaultSort?: string;
}) {
  return (
    <Suspense fallback={<p className="muted">Loading the list.</p>}>
      <BrowseInner items={items} basePath={basePath} defaultSort={defaultSort} />
    </Suspense>
  );
}

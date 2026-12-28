import Link from "next/link";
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

function BrowseView({
  items,
  basePath,
  defaultSort,
  sort,
  type,
  preview,
}: {
  items: CatalogItem[];
  basePath: string;
  defaultSort: string;
  sort?: string;
  type?: string;
  preview: boolean;
}) {
  const activeSort = sort || defaultSort;
  const activeType = type || "all";
  const types = [...new Set(items.map((item) => item.resourceType))].sort();
  const filtered = activeType === "all" ? items : items.filter((item) => item.resourceType === activeType);
  const sorted = sortItems(filtered, activeSort);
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
            href={hrefFor(basePath, value, activeType, defaultSort)}
            className="chip"
            aria-current={activeSort === value ? "true" : undefined}
          >
            {label}
          </Link>
        ))}
      </div>
      <div className="toolbar" aria-label="Resource type">
        <Link href={hrefFor(basePath, activeSort, "all", defaultSort)} className="chip" aria-current={activeType === "all" ? "true" : undefined}>
          All types
        </Link>
        {types.map((value) => (
          <Link
            key={value}
            href={hrefFor(basePath, activeSort, value, defaultSort)}
            className="chip"
            aria-current={activeType === value ? "true" : undefined}
          >
            {value}
          </Link>
        ))}
      </div>
      <p className="muted">{sorted.length} entries</p>
      <div className="grid cards">
        {sorted.map((item) => (
          <ItemCard key={item.slug} item={item} preview={preview} />
        ))}
      </div>
    </div>
  );
}

async function BrowseFromQuery({
  items,
  basePath,
  defaultSort,
  preview,
  searchParams,
}: {
  items: CatalogItem[];
  basePath: string;
  defaultSort: string;
  preview: boolean;
  searchParams: Promise<{ sort?: string; type?: string }>;
}) {
  const query = await searchParams;
  return (
    <BrowseView
      items={items}
      basePath={basePath}
      defaultSort={defaultSort}
      sort={query.sort}
      type={query.type}
      preview={preview}
    />
  );
}

export function BrowseList({
  items,
  basePath,
  defaultSort = "trending",
  preview = true,
  searchParams,
}: {
  items: CatalogItem[];
  basePath: string;
  defaultSort?: string;
  preview?: boolean;
  searchParams: Promise<{ sort?: string; type?: string }>;
}) {
  return (
    <Suspense
      fallback={
        <BrowseView items={items} basePath={basePath} defaultSort={defaultSort} preview={preview} />
      }
    >
      <BrowseFromQuery
        items={items}
        basePath={basePath}
        defaultSort={defaultSort}
        preview={preview}
        searchParams={searchParams}
      />
    </Suspense>
  );
}

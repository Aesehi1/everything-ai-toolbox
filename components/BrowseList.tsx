import Link from "next/link";
import { Suspense } from "react";
import { ItemCard } from "@/components/ItemCard";
import { paginate, sortDirectory } from "@/lib/directory";
import type { DirectoryCard } from "@/lib/types";

function hrefFor(basePath: string, sort: string, page: number, defaultSort: string) {
  const params = new URLSearchParams();
  if (sort && sort !== defaultSort) params.set("sort", sort);
  if (page > 1) params.set("page", String(page));
  const query = params.toString();
  return query ? `${basePath}?${query}` : basePath;
}

function BrowseView({
  items,
  basePath,
  defaultSort,
  sort,
  page,
  preview,
}: {
  items: DirectoryCard[];
  basePath: string;
  defaultSort: string;
  sort?: string;
  page?: string;
  preview: boolean;
}) {
  const activeSort = sort || defaultSort;
  const sorted = sortDirectory(items, activeSort);
  const paged = paginate(sorted, Number(page || "1") || 1, 40);
  const options = [
    ["trending", "Ranked"],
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
            href={hrefFor(basePath, value, 1, defaultSort)}
            className="chip"
            aria-current={activeSort === value ? "true" : undefined}
          >
            {label}
          </Link>
        ))}
      </div>
      <p className="muted">
        {paged.total.toLocaleString("en-US")} entries · page {paged.page} of {paged.pages}
      </p>
      <div className="grid cards">
        {paged.rows.map((item) => (
          <ItemCard key={item.slug} item={item} preview={preview} />
        ))}
      </div>
      {paged.pages > 1 ? (
        <div className="toolbar pager">
          {paged.page > 1 ? (
            <Link className="chip" href={hrefFor(basePath, activeSort, paged.page - 1, defaultSort)}>
              Previous
            </Link>
          ) : null}
          {paged.page < paged.pages ? (
            <Link className="chip" href={hrefFor(basePath, activeSort, paged.page + 1, defaultSort)}>
              Next
            </Link>
          ) : null}
        </div>
      ) : null}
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
  items: DirectoryCard[];
  basePath: string;
  defaultSort: string;
  preview: boolean;
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const query = await searchParams;
  return (
    <BrowseView
      items={items}
      basePath={basePath}
      defaultSort={defaultSort}
      sort={query.sort}
      page={query.page}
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
  items: DirectoryCard[];
  basePath: string;
  defaultSort?: string;
  preview?: boolean;
  searchParams: Promise<{ sort?: string; page?: string; type?: string }>;
}) {
  return (
    <Suspense fallback={<BrowseView items={items} basePath={basePath} defaultSort={defaultSort} preview={preview} />}>
      <BrowseFromQuery items={items} basePath={basePath} defaultSort={defaultSort} preview={preview} searchParams={searchParams} />
    </Suspense>
  );
}

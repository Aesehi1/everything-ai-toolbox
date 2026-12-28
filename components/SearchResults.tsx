"use client";

import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { ItemCard } from "@/components/ItemCard";
import { SearchBox } from "@/components/SearchBox";
import { groupHits, searchCatalog } from "@/lib/search";
import { CATEGORIES, type SearchHit } from "@/lib/types";

function ResultsInner() {
  const params = useSearchParams();
  const query = params.get("q") ?? "";
  const localHits = useMemo(() => searchCatalog(query), [query]);
  const [hits, setHits] = useState<SearchHit[]>(localHits);

  useEffect(() => {
    setHits(localHits);
    if (!query) return;
    const controller = new AbortController();
    fetch("/api/rerank", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
      signal: controller.signal,
    })
      .then((response) => response.json())
      .then((payload: { reranked?: boolean; hits?: SearchHit[] }) => {
        if (payload.reranked && payload.hits?.length) setHits(payload.hits);
      })
      .catch(() => undefined);
    return () => controller.abort();
  }, [query, localHits]);

  const groups = groupHits(hits.slice(6));

  return (
    <div>
      <div style={{ margin: "18px 0 8px" }}>
        <SearchBox initial={query} />
      </div>
      {!query ? <p className="muted">Enter a job to see matching tools.</p> : null}
      {query && hits.length === 0 ? <p className="muted">No matches for that search. Try fewer words, such as inbox digest or pull request review.</p> : null}
      {query && hits.length > 0 ? (
        <p className="muted">
          {hits.length} matches for “{query}”
        </p>
      ) : null}
      {hits.length > 0 ? (
        <section className="section">
          <div className="section-head">
            <h2>Top matches</h2>
          </div>
          <div className="grid cards">
            {hits.slice(0, 6).map((hit, index) => (
              <ItemCard key={`top-${hit.item.slug}`} item={hit.item} why={hit.why} showPick={index === 0} />
            ))}
          </div>
        </section>
      ) : null}
      {CATEGORIES.map((category) => {
        const rows = groups[category.slug];
        if (!rows?.length) return null;
        return (
          <section className="section" key={category.slug}>
            <div className="section-head">
              <h2>More in {category.name}</h2>
              <span className="muted">{rows.length}</span>
            </div>
            <div className="grid cards">
              {rows.map((hit) => (
                <ItemCard key={hit.item.slug} item={hit.item} why={hit.why} />
              ))}
            </div>
          </section>
        );
      })}
    </div>
  );
}

export function SearchResults() {
  return (
    <Suspense fallback={<p className="muted">Loading search results.</p>}>
      <ResultsInner />
    </Suspense>
  );
}

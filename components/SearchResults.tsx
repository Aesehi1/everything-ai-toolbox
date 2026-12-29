import { ItemCard } from "@/components/ItemCard";
import { SearchBox } from "@/components/SearchBox";
import { SourceBrowse } from "@/components/SourceBrowse";
import { groupHits, searchCatalog } from "@/lib/search";
import { CATEGORIES } from "@/lib/types";

export function SearchResults({
  query,
  source,
  section,
  page,
  showSearchBox = true,
}: {
  query: string;
  source: string;
  section: string;
  page?: string;
  showSearchBox?: boolean;
}) {
  const browsing = !query && (source !== "all" || section !== "all");
  const hits = query ? searchCatalog(query, 48, { source, section }) : [];
  const wantsN8n = /\bn8n\b/i.test(query) || source === "n8n";
  const grouped = groupHits(hits);
  const primary = wantsN8n ? hits : hits.filter((hit) => hit.item.source !== "n8n");
  const { groups } = groupHits(primary.slice(6));
  const n8n = wantsN8n ? [] : grouped.n8n;

  return (
    <div>
      {showSearchBox ? (
        <div style={{ margin: "18px 0 8px" }}>
          <SearchBox key={`${query}|${source}|${section}`} initial={query} large source={source} section={section} />
        </div>
      ) : null}
      {browsing ? <SourceBrowse source={source} section={section} page={page} basePath="/search" /> : null}
      {!query && !browsing ? <p className="muted">Enter a job to see matching tools.</p> : null}
      {query && hits.length === 0 ? <p className="muted">No matches for that search. Try fewer words, such as inbox digest or pull request review.</p> : null}
      {query && hits.length > 0 ? (
        <p className="muted">
          {hits.length} matches for “{query}”
        </p>
      ) : null}
      {primary.length > 0 ? (
        <section className="section">
          <div className="section-head">
            <h2>Top matches</h2>
          </div>
          <div className="grid cards">
            {primary.slice(0, 6).map((hit) => (
              <ItemCard key={`top-${hit.item.slug}`} item={hit.item} why={hit.why} />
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
      {n8n.length > 0 ? (
        <section className="section">
          <div className="section-head">
            <h2>n8n workflows ({n8n.length})</h2>
            <span className="muted">Ranked below other matches</span>
          </div>
          <div className="grid cards">
            {n8n.map((hit) => (
              <ItemCard key={hit.item.slug} item={hit.item} why={hit.why} preview={false} />
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}

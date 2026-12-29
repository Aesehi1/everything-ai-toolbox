import Link from "next/link";
import { ItemCard } from "@/components/ItemCard";
import { cardsForFilters, paginate } from "@/lib/directory";
import { filterHref, sourceLabel } from "@/lib/format";
import { categoryBySlug } from "@/lib/types";

export function SourceBrowse({
  source,
  section,
  page,
  basePath,
}: {
  source: string;
  section: string;
  page?: string;
  basePath: string;
}) {
  const items = cardsForFilters(source, section);
  const paged = paginate(items, Number(page || "1") || 1, 40);
  const sourceName = source === "all" ? "All sources" : sourceLabel(source);
  const sectionName = section !== "all" ? categoryBySlug(section)?.name : null;
  const heading = sectionName ? `${sourceName} · ${sectionName}` : sourceName;

  return (
    <section className="section" id="source-results">
      <div className="section-head">
        <h2>{heading}</h2>
        <span className="right">
          {paged.total.toLocaleString("en-US")} entries · page {paged.page} of {paged.pages}
        </span>
      </div>
      {paged.rows.length === 0 ? <p className="muted">No tools match this source and section.</p> : null}
      <div className="grid cards">
        {paged.rows.map((item) => (
          <ItemCard key={item.slug} item={item} preview={item.source !== "n8n"} />
        ))}
      </div>
      {paged.pages > 1 ? (
        <div className="toolbar pager">
          {paged.page > 1 ? (
            <Link className="chip" href={filterHref(basePath, { source, section, page: paged.page - 1 })}>
              Previous
            </Link>
          ) : null}
          {paged.page < paged.pages ? (
            <Link className="chip" href={filterHref(basePath, { source, section, page: paged.page + 1 })}>
              Next
            </Link>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}

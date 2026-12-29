import Link from "next/link";
import { librarySectionCount, sectionCounts } from "@/lib/directory";
import { priceMatchFor } from "@/lib/prices";
import { CATEGORIES } from "@/lib/types";

const HOME_ORDER = [
  "models",
  "n8n-workflows",
  "automation-templates",
  "image-video-voice",
  "open-source-ai-tools",
  "mcp-servers",
  "ai-agents",
  "claude-skills",
];

export function CategoryCards({ limit }: { limit?: number }) {
  const counts = sectionCounts();
  const ordered = [
    ...HOME_ORDER.map((slug) => CATEGORIES.find((category) => category.slug === slug)).filter((category) => category != null),
    ...CATEGORIES.filter((category) => !HOME_ORDER.includes(category.slug)),
  ];
  const categories = limit ? ordered.slice(0, limit) : ordered;
  return (
    <div className="cat-grid">
      {categories.map((category) => {
        const count = counts[category.slug] ?? 0;
        const added = librarySectionCount(category.slug);
        const match = priceMatchFor(category.slug);
        const isNew = category.slug === "models" || category.slug === "n8n-workflows";
        return (
          <Link key={category.slug} href={`/categories/${category.slug}`} className="cat-card">
            <div className="cat-count-row">
              <div className="cat-count">{count.toLocaleString("en-US")}</div>
              {isNew ? <span className="new-pill">New</span> : null}
            </div>
            <div className="cat-count-label">entries</div>
            <h3>{category.name}</h3>
            <p className="cat-line">“{category.line}”</p>
            <p className="cat-blurb">{category.blurb}</p>
            {added ? <p className="cat-blurb">{added.toLocaleString("en-US")} in the Library</p> : null}
            {match ? (
              <div className="price-row">
                <p>
                  {match.paidName} <s>{match.paidPrice}</s> → here <b>$0</b>
                </p>
                <p className="price-alt">
                  {match.freeName}, {match.freeNote}
                </p>
              </div>
            ) : null}
          </Link>
        );
      })}
    </div>
  );
}

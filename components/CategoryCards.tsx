import Link from "next/link";
import { catalog } from "@/lib/catalog";
import { priceMatchFor } from "@/lib/prices";
import { CATEGORIES } from "@/lib/types";

export function CategoryCards({ limit }: { limit?: number }) {
  const categories = limit ? CATEGORIES.slice(0, limit) : CATEGORIES;
  return (
    <div className="cat-grid">
      {categories.map((category) => {
        const count = catalog.counts[category.slug] ?? 0;
        const match = priceMatchFor(category.slug);
        return (
          <Link key={category.slug} href={`/categories/${category.slug}`} className="cat-card">
            <div className="cat-count">{count}</div>
            <div className="cat-count-label">entries</div>
            <h3>{category.name}</h3>
            <p className="cat-line">“{category.line}”</p>
            <p className="cat-blurb">{category.blurb}</p>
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

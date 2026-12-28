import Link from "next/link";
import { formatCount } from "@/lib/catalog";
import { categoryBySlug, type CatalogItem } from "@/lib/types";

export function ItemCard({ item, why }: { item: CatalogItem; why?: string }) {
  const category = categoryBySlug(item.category);
  return (
    <article className="card">
      <div className="meta">
        <span className="tag" style={{ borderColor: category?.color, color: category?.color }}>
          {category?.name}
        </span>
        {item.goals.slice(0, 2).map((goal) => (
          <span key={goal}>{goal}</span>
        ))}
      </div>
      <h3>
        <Link href={`/items/${item.slug}`}>{item.name}</Link>
      </h3>
      <p className="muted">{item.summary}</p>
      {why ? <p className="why">{why}</p> : null}
      <div className="meta" style={{ marginTop: 12 }}>
        {item.popularity.githubStars != null ? <span>{formatCount(item.popularity.githubStars)} GitHub stars</span> : null}
        {item.popularity.xViews ? <span>{formatCount(item.popularity.xViews)} X views</span> : null}
      </div>
    </article>
  );
}

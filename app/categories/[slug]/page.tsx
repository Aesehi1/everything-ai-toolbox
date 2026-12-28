import Link from "next/link";
import { notFound } from "next/navigation";
import { BrowseList } from "@/components/BrowseList";
import { catalog, formatCount, hotInCategory, itemsByCategory } from "@/lib/catalog";
import { CATEGORIES, categoryBySlug } from "@/lib/types";

export function generateStaticParams() {
  return CATEGORIES.map((category) => ({ slug: category.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const category = categoryBySlug(slug);
  if (!category) return { title: "Category" };
  return {
    title: category.name,
    description: category.blurb,
  };
}

export default async function CategoryPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const category = categoryBySlug(slug);
  if (!category) notFound();
  const items = itemsByCategory(slug);
  const hot = hotInCategory(slug, 4);
  return (
    <div className="shell category-page" style={{ padding: "32px 0 64px", ["--accent" as string]: category.color }}>
      <p className="kicker">
        <span className="cat-mark" style={{ background: category.color }}>{category.mark}</span>
        {items.length} sourced items
      </p>
      <h1 className="page-title">{category.name}</h1>
      <p className="muted">{category.blurb}</p>
      <p className="muted">Any resource type can live here. Filter by type below. X snapshot {catalog.xDataGatheredAt}.</p>
      {hot.length > 0 ? (
        <section className="section">
          <div className="section-head">
            <h2>Hot on X</h2>
            <span className="muted">Weighted views, likes, recency, and stars</span>
          </div>
          <div className="trend-row">
            {hot.map((item) => (
              <Link key={item.slug} href={`/items/${item.slug}`} className="trend">
                <div className="meta">{item.resourceType}</div>
                <h3>{item.name}</h3>
                <strong>{formatCount(item.popularity.xViews)} views</strong>
                <p className="muted">{item.summary}</p>
              </Link>
            ))}
          </div>
        </section>
      ) : null}
      <BrowseList items={items} basePath={`/categories/${slug}`} />
    </div>
  );
}

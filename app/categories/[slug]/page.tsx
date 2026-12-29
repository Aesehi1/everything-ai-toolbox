import Link from "next/link";
import { notFound } from "next/navigation";
import { BrowseList } from "@/components/BrowseList";
import { ToolPreview } from "@/components/ToolPreview";
import { catalog, hotInCategory } from "@/lib/catalog";
import { cardsInSection } from "@/lib/directory";
import { formatExact } from "@/lib/format";
import { priceMatchFor } from "@/lib/prices";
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

export default async function CategoryPage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const { slug } = await params;
  const category = categoryBySlug(slug);
  if (!category) notFound();
  const items = cardsInSection(slug);
  const hot = hotInCategory(slug, 5);
  const featured = hot[0];
  const match = priceMatchFor(slug);
  return (
    <div className="shell category-page page">
      <div className="category-head">
        <div className="count-block">
          <p className="page-count">{items.length.toLocaleString("en-US")}</p>
          <p className="kicker">entries</p>
        </div>
        <div className="copy-block">
          <h1 className="page-title">{category.name}</h1>
          <p className="cat-line">“{category.line}”</p>
          <p className="muted">{category.blurb}</p>
          <p className="muted">Popular on X and Library entries in this section. X snapshot {catalog.xDataGatheredAt}.</p>
          {match ? (
            <div className="price-row">
              <p>
                {match.paidName} <s>{match.paidPrice}</s> → here <b>$0</b>
              </p>
              <p className="price-alt">
                <Link href={`/items/${match.freeSlug}`}>{match.freeName}</Link>, {match.freeNote}
              </p>
            </div>
          ) : null}
        </div>
      </div>
      {featured ? (
        <section className="section">
          <div className="section-head">
            <h2>Most discussed on X</h2>
            <span className="right">Views, likes, recent posts, and stars</span>
          </div>
          <article className="feature">
            <div>
              <ToolPreview
                name={featured.name}
                src={featured.popularity.githubRepo ? `https://opengraph.githubassets.com/1/${featured.popularity.githubRepo}` : null}
                fallback={featured.popularity.githubRepo}
                size="lg"
              />
              <p className="kicker" style={{ marginTop: 12 }}>
                {featured.resourceType}
                {featured.isNew ? " · New" : ""}
              </p>
              <h3>
                <Link href={`/items/${featured.slug}`}>{featured.name}</Link>
              </h3>
              <p>{featured.summary}</p>
              <p className="muted">{formatExact(featured.popularity.xViews)} views</p>
            </div>
            <div className="side-list">
              {hot.slice(1).map((item, index) => (
                <Link key={item.slug} href={`/items/${item.slug}`} className="tool-row">
                  <span className="rank">{String(index + 2).padStart(2, "0")}</span>
                  <span className="tool-name">{item.name}</span>
                  <span className="tool-sum">{item.summary}</span>
                  <span className="tool-stat">{formatExact(item.popularity.xViews)} views</span>
                </Link>
              ))}
            </div>
          </article>
        </section>
      ) : null}
      <BrowseList items={items} basePath={`/categories/${slug}`} searchParams={searchParams} preview={slug !== "n8n-workflows"} />
    </div>
  );
}

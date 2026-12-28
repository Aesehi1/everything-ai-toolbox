import { notFound } from "next/navigation";
import { ItemActions } from "@/components/ItemActions";
import { allItems, formatCount, itemBySlug } from "@/lib/catalog";
import { categoryBySlug } from "@/lib/types";

export function generateStaticParams() {
  return allItems().map((item) => ({ slug: item.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const item = itemBySlug(slug);
  if (!item) return { title: "Item" };
  return {
    title: item.name,
    description: item.summary,
  };
}

export default async function ItemPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const item = itemBySlug(slug);
  if (!item) notFound();
  const category = categoryBySlug(item.category);
  return (
    <div className="shell detail">
      <article className="panel">
        <p className="kicker">{category?.name}</p>
        <h1 className="page-title">{item.name}</h1>
        <h2>What it does</h2>
        <p>{item.summary}</p>
        <h2>Who it&apos;s for</h2>
        <p className="muted">{item.whoItsFor}</p>
        <h2>How to use it</h2>
        <ol>
          {item.howTo.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
        <h2>{item.copyLabel}</h2>
        <pre className="copybox">{item.copyText}</pre>
        <ItemActions slug={item.slug} copyText={item.copyText} title={item.name} />
        <p className="muted" style={{ marginTop: 16 }}>{item.licenseNote}</p>
      </article>
      <aside className="panel">
        <h2>Source</h2>
        <p>
          <a href={item.sourceUrl} target="_blank" rel="noreferrer">
            {item.sourceLabel}
          </a>
        </p>
        {item.popularity.xPostUrl ? (
          <p>
            <a href={item.popularity.xPostUrl} target="_blank" rel="noreferrer">
              Original X post
            </a>
          </p>
        ) : null}
        <h2>Popularity</h2>
        {item.popularity.githubStars != null ? <p className="muted">GitHub stars: {formatCount(item.popularity.githubStars)}</p> : null}
        {item.popularity.xViews ? <p className="muted">X views: {formatCount(item.popularity.xViews)}</p> : null}
        {item.popularity.xLikes ? <p className="muted">X likes: {formatCount(item.popularity.xLikes)}</p> : null}
        <p className="muted">Metrics gathered: {item.popularity.xGatheredAt || item.popularity.gatheredAt || item.updated}</p>
        <h2>Goals</h2>
        <div className="meta">
          {item.goals.map((goal) => (
            <span className="tag" key={goal}>{goal}</span>
          ))}
        </div>
      </aside>
    </div>
  );
}

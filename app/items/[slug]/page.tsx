import Link from "next/link";
import { notFound } from "next/navigation";
import { ItemActions } from "@/components/ItemActions";
import { ToolPreview } from "@/components/ToolPreview";
import { allItems, catalog, formatCount, itemBySlug, originLabel } from "@/lib/catalog";
import { githubRepo } from "@/lib/github";
import { pickedBecause } from "@/lib/picks";
import { categoryBySlug, itemCategories } from "@/lib/types";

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
  const categories = itemCategories(item)
    .map((categorySlug) => categoryBySlug(categorySlug))
    .filter((category) => category != null);
  const posts = item.sourcePosts ?? [];
  const repo = githubRepo(item);
  const note = pickedBecause(item.slug);
  return (
    <div className="shell detail">
      <article className="panel">
        <p className="kicker">{item.resourceType} · {originLabel(item)}{item.isNew ? " · New" : ""}</p>
        <h1 className="page-title">{item.name}</h1>
        <ToolPreview item={item} size="lg" />
        {repo ? <p className="repo">{repo}</p> : null}
        <div className="meta" style={{ margin: "12px 0 8px" }}>
          {categories.map((category) => (
            <Link key={category.slug} href={`/categories/${category.slug}`} className="tag">
              {category.name}
            </Link>
          ))}
        </div>
        {note ? <p className="pick-note">{note}</p> : null}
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
              Highest-view X post
            </a>
          </p>
        ) : null}
        <h2>Popularity</h2>
        {item.popularity.githubStars != null ? <p className="muted">GitHub stars: {formatCount(item.popularity.githubStars)}</p> : null}
        {item.popularity.xViews ? <p className="muted">Weighted X views: {formatCount(item.popularity.xViews)}</p> : null}
        {item.popularity.xViewsRaw && item.popularity.xViewsRaw !== item.popularity.xViews ? (
          <p className="muted">Raw X views before roundup split: {formatCount(item.popularity.xViewsRaw)}</p>
        ) : null}
        {item.popularity.xLikes ? <p className="muted">Weighted X likes: {formatCount(item.popularity.xLikes)}</p> : null}
        <p className="muted">X snapshot: {item.popularity.xGatheredAt || catalog.xDataGatheredAt}</p>
        <p className="muted">Catalog date: {item.popularity.gatheredAt || catalog.generatedAt}</p>
        {item.verified_at ? <p className="muted">Verified: {item.verified_at}</p> : null}
        {item.firstSeen ? <p className="muted">First seen on X: {item.firstSeen}</p> : null}
        {item.stale ? <p className="muted">Ranked lower because the source has not been updated in six months and there are no recent X posts.</p> : null}
        {posts.length > 0 ? (
          <>
            <h2>X posts</h2>
            <ul className="post-list">
              {posts.slice(0, 8).map((post) => (
                <li key={post.url}>
                  <a href={post.url} target="_blank" rel="noreferrer">
                    {post.author ? `@${post.author}` : "X post"}
                  </a>
                  <span className="muted">
                    {post.created_at ? ` · ${post.created_at.slice(0, 10)}` : ""}
                    {post.views ? ` · ${formatCount(post.views)} views` : ""}
                  </span>
                </li>
              ))}
            </ul>
          </>
        ) : null}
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

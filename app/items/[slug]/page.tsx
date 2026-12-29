import Link from "next/link";
import { notFound } from "next/navigation";
import { ItemActions } from "@/components/ItemActions";
import { ToolPreview } from "@/components/ToolPreview";
import { allItems, catalog, itemBySlug, originLabel } from "@/lib/catalog";
import { libraryBySlugLookup, libraryItems } from "@/lib/directory";
import { formatDay, formatExact, openLabel, sourceLabel, tierLabel } from "@/lib/format";
import { githubRepo } from "@/lib/github";
import { pickedBecause } from "@/lib/picks";
import { categoryBySlug, itemCategories } from "@/lib/types";

export function generateStaticParams() {
  return [...allItems().map((item) => ({ slug: item.slug })), ...libraryItems.map((item) => ({ slug: item.slug }))];
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const catalogItem = itemBySlug(slug);
  if (catalogItem) return { title: catalogItem.name, description: catalogItem.summary };
  const libraryItem = libraryBySlugLookup(slug);
  if (!libraryItem) return { title: "Item" };
  return { title: libraryItem.name, description: libraryItem.description };
}

export default async function ItemPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const catalogItem = itemBySlug(slug);
  if (catalogItem) {
    const categories = itemCategories(catalogItem)
      .map((categorySlug) => categoryBySlug(categorySlug))
      .filter((category) => category != null);
    const posts = catalogItem.sourcePosts ?? [];
    const repo = githubRepo(catalogItem);
    const note = pickedBecause(catalogItem.slug);
    return (
      <div className="shell detail">
        <article className="panel">
          <div className="meta">
            <span className="tier-badge">{tierLabel("loved-on-x")}</span>
            <span className="tag">Source: X</span>
          </div>
          <p className="kicker">
            {catalogItem.resourceType} · {originLabel(catalogItem)}
            {catalogItem.isNew ? " · New" : ""}
          </p>
          <h1 className="page-title">{catalogItem.name}</h1>
          <ToolPreview name={catalogItem.name} src={repo ? `https://opengraph.githubassets.com/1/${repo}` : null} fallback={repo} size="lg" />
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
          <p>{catalogItem.summary}</p>
          <h2>Who it&apos;s for</h2>
          <p className="muted">{catalogItem.whoItsFor}</p>
          <h2>How to use it</h2>
          <ol>
            {catalogItem.howTo.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
          <h2>{catalogItem.copyLabel}</h2>
          <pre className="copybox">{catalogItem.copyText}</pre>
          <ItemActions slug={catalogItem.slug} copyText={catalogItem.copyText} title={catalogItem.name} />
          <p className="muted" style={{ marginTop: 16 }}>
            {catalogItem.licenseNote}
          </p>
        </article>
        <aside className="panel loved-aside">
          <p className="kicker">Loved on X</p>
          <p className="loved-views">{formatExact(catalogItem.popularity.xViews)}</p>
          <p className="muted">Weighted X views</p>
          {catalogItem.popularity.xLikes ? <p className="muted">Weighted X likes: {formatExact(catalogItem.popularity.xLikes)}</p> : null}
          {catalogItem.popularity.githubStars != null ? <p className="muted">GitHub stars: {formatExact(catalogItem.popularity.githubStars)}</p> : null}
          <p className="muted">X snapshot: {catalogItem.popularity.xGatheredAt || catalog.xDataGatheredAt}</p>
          {catalogItem.popularity.xPostUrl ? (
            <p>
              <a className="btn open-btn" href={catalogItem.popularity.xPostUrl} target="_blank" rel="noreferrer">
                View post on X
              </a>
            </p>
          ) : null}
          <h2>Source</h2>
          <p>
            <a href={catalogItem.sourceUrl} target="_blank" rel="noreferrer">
              {catalogItem.sourceLabel}
            </a>
          </p>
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
                      {post.views ? ` · ${formatExact(post.views)} views` : ""}
                    </span>
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </aside>
      </div>
    );
  }

  const item = libraryBySlugLookup(slug);
  if (!item) notFound();
  const category = categoryBySlug(item.section);
  return (
    <div className="shell detail library-detail">
      <article className="panel library-panel">
        <p className="crumb">
          <Link href="/">Home</Link> / <Link href="/library">The Library</Link>
          {category ? (
            <>
              {" "}
              / <Link href={`/categories/${category.slug}`}>{category.name}</Link>
            </>
          ) : null}{" "}
          / {item.name}
        </p>
        <div className="meta">
          <span className="tier-badge library">{tierLabel(item.tier)}</span>
          <span className="tag">Source: {sourceLabel(item.source)}</span>
          {category ? <span className="tag">{category.name}</span> : null}
        </div>
        <h1 className="page-title">{item.name}</h1>
        <p className="repo">{item.url.replace(/^https?:\/\//, "")}</p>
        <p className="library-lede">{item.description}</p>
        <ToolPreview name={item.name} src={item.previewImage} fallback={item.githubRepo || item.name} size="lg" />
        {item.previewImage ? <p className="muted">Preview image from GitHub.</p> : null}
        <dl className="record-stats">
          <div>
            <dt>{item.stars != null ? "GitHub stars" : item.likes != null ? "Likes" : "Views"}</dt>
            <dd>{formatExact(item.stars ?? item.likes ?? item.views)}</dd>
          </div>
          <div>
            <dt>Last updated</dt>
            <dd>{formatDay(item.lastUpdated)}</dd>
          </div>
          <div>
            <dt>License</dt>
            <dd>{item.license || "—"}</dd>
          </div>
          <div>
            <dt>Language</dt>
            <dd>{item.language || "—"}</dd>
          </div>
        </dl>
        {item.contributors ? (
          <p className="muted">
            {item.contributors} contributors were observed on the default branch. Last updated is the date of the latest push.
          </p>
        ) : null}
        <div className="actions">
          <a className="btn open-btn" href={item.url} target="_blank" rel="noreferrer">
            {openLabel(item.source)}
          </a>
          <ItemActions slug={item.slug} copyText={item.url} title={item.name} />
        </div>
      </article>
      <aside className="panel">
        <h2>Two tiers</h2>
        <p>
          <b>Loved on X:</b> tools people are sharing widely on X, ranked by views of those posts.
        </p>
        <p>
          <b>Library:</b> a wider set of tools screened for maintenance, usability and license.
        </p>
      </aside>
    </div>
  );
}

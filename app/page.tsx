import Link from "next/link";
import { CategoryCards } from "@/components/CategoryCards";
import { SearchBox } from "@/components/SearchBox";
import { ToolPreview } from "@/components/ToolPreview";
import { catalog, formatCount, newThisWeek, trendingItems } from "@/lib/catalog";
import { pickedBecause } from "@/lib/picks";
import { CATEGORIES, GOALS } from "@/lib/types";
import type { CatalogItem } from "@/lib/types";

function mostStarred(limit: number): CatalogItem[] {
  const seen = new Set<string>();
  const picked: CatalogItem[] = [];
  const ranked = [...catalog.items].sort((a, b) => (b.popularity.githubStars ?? 0) - (a.popularity.githubStars ?? 0));
  for (const item of ranked) {
    const key = item.popularity.githubRepo || item.slug;
    if (seen.has(key)) continue;
    seen.add(key);
    picked.push(item);
    if (picked.length === limit) break;
  }
  return picked;
}

function rankLabel(index: number) {
  return String(index + 1).padStart(2, "0");
}

export default function HomePage() {
  const trending = trendingItems(12);
  const featured = trending[0];
  const rest = trending.slice(1);
  const fresh = newThisWeek(8);
  const starred = mostStarred(6);
  const count = catalog.items.length.toLocaleString("en-US");
  return (
    <div className="shell">
      <section className="hero">
        <div className="hero-copy">
          <h1>
            Everything
            <br />
            AI<span>.</span>
          </h1>
          <p className="lede">The internet&apos;s AI toolbox. Search by the job you need done.</p>
        </div>
        <div className="side">
          <p className="count">
            {count}
            <small>entries in {CATEGORIES.length} sections</small>
          </p>
          <SearchBox large />
        </div>
      </section>

      <section className="section" id="categories">
        <div className="section-head">
          <h2>Categories</h2>
          <span className="right">{CATEGORIES.length} of {CATEGORIES.length}</span>
        </div>
        <CategoryCards />
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Trending</h2>
          <span className="right">{trending.length} shown</span>
        </div>
        <p className="muted" style={{ margin: "12px 0 0" }}>
          Ranked from X views, likes, posts in the last four weeks, and GitHub stars. If one post names several tools, its views are split across those tools. X data from {catalog.xDataGatheredAt}. Catalog dated {catalog.generatedAt}.
        </p>
        {featured ? (
          <article className="feature">
            <div>
              <ToolPreview item={featured} size="lg" />
              <p className="kicker" style={{ marginTop: 12 }}>01 · Top pick{featured.isNew ? " · New" : ""}</p>
              <h3>
                <Link href={`/items/${featured.slug}`}>{featured.name}</Link>
              </h3>
              <p>{featured.summary}</p>
              {pickedBecause(featured.slug) ? <p className="pick-note">{pickedBecause(featured.slug)}</p> : null}
            </div>
            <div className="side-list">
              {rest.slice(0, 4).map((item, index) => (
                <Link key={item.slug} href={`/items/${item.slug}`} className="tool-row">
                  <span className="rank">{rankLabel(index + 1)}</span>
                  <span className="tool-name">{item.name}</span>
                  <span className="tool-sum">{item.summary}</span>
                  <span className="tool-stat">{formatCount(item.popularity.xViews)} views</span>
                </Link>
              ))}
            </div>
          </article>
        ) : null}
        {rest.slice(4).map((item, index) => (
          <div key={item.slug}>
            <Link href={`/items/${item.slug}`} className="tool-row">
              <span className="rank">{rankLabel(index + 5)}</span>
              <span className="tool-name">{item.name}</span>
              <span className="tool-sum">{item.summary}</span>
              <span className="tool-stat">{formatCount(item.popularity.xViews)} views{item.isNew ? " · New" : ""}</span>
            </Link>
            {pickedBecause(item.slug) ? <p className="pick-note">{pickedBecause(item.slug)}</p> : null}
          </div>
        ))}
      </section>

      <section className="section">
        <div className="section-head">
          <h2>New this week</h2>
          <Link href="/latest" className="right">All latest</Link>
        </div>
        <p className="muted" style={{ margin: "12px 0" }}>
          First seen on X on or after December 21, 2026. That date is the earliest post we have, which can be later than the day the tool was released.
        </p>
        <table className="dense">
          <thead>
            <tr>
              <th>Name</th>
              <th>What it does</th>
              <th className="num">First seen</th>
            </tr>
          </thead>
          <tbody>
            {fresh.map((item) => (
              <tr key={item.slug}>
                <td>
                  <Link href={`/items/${item.slug}`}>{item.name}</Link>
                  {item.isNew ? <span className="tag new-badge"> New</span> : null}
                </td>
                <td>{item.summary}</td>
                <td className="num">{item.firstSeen}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Browse by goal</h2>
          <span className="right">{GOALS.length} goals</span>
        </div>
        <div className="goal-list">
          {GOALS.map((goal) => (
            <Link key={goal.slug} href={`/goals/${goal.slug}`}>
              <b>{goal.name}</b>
              <span className="muted">{goal.blurb}</span>
            </Link>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Most starred</h2>
          <Link href="/categories/open-source-ai-tools?sort=loved" className="right">Open-source tools</Link>
        </div>
        {starred.map((item, index) => (
          <Link key={item.slug} href={`/items/${item.slug}`} className="star-row">
            <span className="rank">{rankLabel(index)}</span>
            <ToolPreview item={item} />
            <span>
              <span className="tool-name">{item.name}</span>
              <span className="tool-sum">{item.summary}</span>
              {pickedBecause(item.slug) ? <span className="pick-note">{pickedBecause(item.slug)}</span> : null}
            </span>
            <span className="tool-stat">{formatCount(item.popularity.githubStars)} stars</span>
          </Link>
        ))}
      </section>
    </div>
  );
}

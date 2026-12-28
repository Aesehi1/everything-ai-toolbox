import Link from "next/link";
import { SearchBox } from "@/components/SearchBox";
import { catalog, formatCount, newThisWeek, trendingItems } from "@/lib/catalog";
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

export default function HomePage() {
  const trending = trendingItems(8);
  const fresh = newThisWeek(8);
  return (
    <div className="shell">
      <section className="hero">
        <p className="kicker">{catalog.items.length} entries in {CATEGORIES.length} sections</p>
        <h1>Find a tool for the job</h1>
        <p className="lede">
          Search skills, prompts, MCP servers, workflows, and open-source projects. Each entry says what the tool does and links to the original source.
        </p>
        <SearchBox large />
      </section>

      <section className="section">
        <div className="split">
          <div>
            <div className="section-head">
              <h2>Trending</h2>
            </div>
            <p className="muted">
              Ranked from X views, likes, posts in the last four weeks, and GitHub stars. If one post names several tools, its views are split across those tools. X data from {catalog.xDataGatheredAt}. Catalog dated {catalog.generatedAt}.
            </p>
            <ol className="index">
              {trending.map((item, index) => (
                <li key={item.slug}>
                  <Link href={`/items/${item.slug}`} className="index-row">
                    <span className="rank">{index + 1}</span>
                    <span>
                      <h3>{item.name}</h3>
                      <p>{item.summary}</p>
                    </span>
                    <span className="stat">{formatCount(item.popularity.xViews)} views{item.isNew ? " · New" : ""}</span>
                  </Link>
                </li>
              ))}
            </ol>
          </div>
          <div>
            <div className="section-head">
              <h2>New this week</h2>
              <Link href="/latest">All latest</Link>
            </div>
            <p className="muted">
              First seen on X on or after December 21, 2026. That date is the earliest post we have, which can be later than the day the tool was released.
            </p>
            <ol className="index">
              {fresh.map((item) => (
                <li key={item.slug}>
                  <Link href={`/items/${item.slug}`} className="index-row">
                    <span className="rank">New</span>
                    <span>
                      <h3>{item.name}</h3>
                      <p>{item.summary}</p>
                    </span>
                    <span className="stat">{item.firstSeen}</span>
                  </Link>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Browse by goal</h2>
        </div>
        <div className="grid goals">
          {GOALS.map((goal) => (
            <Link key={goal.slug} href={`/goals/${goal.slug}`} className="goal">
              <b>{goal.name}</b>
              <p className="muted">{goal.blurb}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Browse by category</h2>
        </div>
        <div className="grid cats">
          {CATEGORIES.map((category) => (
            <Link key={category.slug} href={`/categories/${category.slug}`} className="cat">
              <b>{category.name}</b>
              <p className="muted">{category.blurb}</p>
              <span className="muted">{catalog.counts[category.slug]} entries</span>
            </Link>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Most starred</h2>
          <Link href="/categories/open-source-ai-tools?sort=loved">Open-source tools</Link>
        </div>
        <ol className="index">
          {mostStarred(6).map((item, index) => (
            <li key={item.slug}>
              <Link href={`/items/${item.slug}`} className="index-row">
                <span className="rank">{index + 1}</span>
                <span>
                  <h3>{item.name}</h3>
                  <p>{item.summary}</p>
                </span>
                <span className="stat">{formatCount(item.popularity.githubStars)} stars</span>
              </Link>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}

import Link from "next/link";
import { ItemCard } from "@/components/ItemCard";
import { SearchBox } from "@/components/SearchBox";
import { catalog, formatCount, trendingItems } from "@/lib/catalog";
import type { CatalogItem } from "@/lib/types";

function mostLoved(limit: number): CatalogItem[] {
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
import { CATEGORIES, GOALS } from "@/lib/types";

export default function HomePage() {
  const trending = trendingItems(6);
  return (
    <div className="shell">
      <section className="hero">
        <div className="kicker">Goal-first catalog · {catalog.items.length} sourced tools</div>
        <h1>Start with the job, not the tool.</h1>
        <p>
          Everything AI is a toolbox for the outcome you want. Search “summarize my inbox every morning” or “review my pull requests” and get ranked matches across skills, prompts, MCP servers, workflows, and open-source tools.
        </p>
        <SearchBox large />
      </section>

      <section className="section">
        <div className="section-head">
          <div>
            <h2>Trending on X</h2>
            <p className="muted">Hot this week from the latest public posts, ranked by views. Snapshot {catalog.xDataGatheredAt}.</p>
          </div>
        </div>
        <div className="trend-row">
          {trending.map((item) => (
            <Link key={item.slug} href={`/items/${item.slug}`} className="trend">
              <div className="meta">{item.popularity.xPostUrl ? "X source" : "Catalog"}</div>
              <h3>{item.name}</h3>
              <strong>{formatCount(item.popularity.xViews)} views</strong>
              <p className="muted">{item.summary}</p>
            </Link>
          ))}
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
              <span className="swatch" style={{ background: category.color }} />
              <div>
                <b>{category.name}</b>
                <p className="muted">{category.blurb}</p>
                <span className="muted">{catalog.counts[category.slug]} items</span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="section-head">
          <h2>Most loved</h2>
          <Link href="/categories/open-source-ai-tools?sort=loved" className="muted">See more</Link>
        </div>
        <div className="grid cards">
          {mostLoved(4).map((item) => (
              <ItemCard key={item.slug} item={item} />
            ))}
        </div>
      </section>
    </div>
  );
}

import Link from "next/link";
import { Suspense } from "react";
import { CategoryCards } from "@/components/CategoryCards";
import { SearchBox } from "@/components/SearchBox";
import { SearchResults } from "@/components/SearchResults";
import { SourceBrowse } from "@/components/SourceBrowse";
import { ToolPreview } from "@/components/ToolPreview";
import { catalog, newThisWeek } from "@/lib/catalog";
import {
  directoryReport,
  directoryTotal,
  libraryHomeCards,
  lovedCards,
  sourceCounts,
} from "@/lib/directory";
import { formatDay, formatExact } from "@/lib/format";
import { categoryBySlug, GOALS } from "@/lib/types";

function rankLabel(index: number) {
  return String(index + 1).padStart(2, "0");
}

type HomeParams = { q?: string; source?: string; section?: string; page?: string };

async function HomeFromQuery({ searchParams }: { searchParams: Promise<HomeParams> }) {
  const params = await searchParams;
  return <HomeView params={params} />;
}

export default function HomePage({
  searchParams,
}: {
  searchParams: Promise<HomeParams>;
}) {
  return (
    <Suspense fallback={<HomeView params={{}} />}>
      <HomeFromQuery searchParams={searchParams} />
    </Suspense>
  );
}

function HomeView({ params }: { params: HomeParams }) {
  const query = (params.q ?? "").trim();
  const source = params.source || "all";
  const section = params.section || "all";
  const filtering = Boolean(query) || source !== "all" || section !== "all";
  const showLoved = source === "all" || source === "x";
  const loved = lovedCards(5);
  const library = libraryHomeCards(8);
  const featured = library[0];
  const rest = library.slice(1);
  const fresh = newThisWeek(8);
  const sources = sourceCounts();
  const total = directoryTotal.toLocaleString("en-US");
  return (
    <div className="shell">
      <section className="hero hero-two">
        <div className="hero-copy">
          <p className="kicker accent">Two tiers, one directory</p>
          <h1>
            <span>{total}+</span>
            <br />
            quality-checked
            <br />
            AI tools.
          </h1>
        </div>
        <div className="stat-grid">
          <p>
            <b>{formatExact(sources.x)}</b>
            <span>Loved on X</span>
          </p>
          <p>
            <b>{formatExact(directoryReport.library)}</b>
            <span>Library, after dedupe</span>
          </p>
          <p>
            <b>{formatExact(sources.github)}</b>
            <span>GitHub, passed quality checks</span>
          </p>
          <p>
            <b>{formatExact(directoryTotal)}</b>
            <span>Total, overlaps removed</span>
          </p>
        </div>
      </section>

      <section className="search-block">
        <SearchBox key={`${query}|${source}|${section}`} large initial={query} source={source} section={section} />
      </section>

      {showLoved ? (
        <section className="section" id="loved-on-x">
          <div className="section-head">
            <h2>Loved on X</h2>
            <span className="right">Tier 1 · Tools from the current catalog, ranked by weighted views of X posts.</span>
          </div>
          {loved.map((item, index) => (
            <Link key={item.slug} href={`/items/${item.slug}`} className="tool-row loved-row">
              <span className="rank">{rankLabel(index)}</span>
              <span className="tool-name">
                {item.name}
                <small>{item.githubRepo || item.resourceType}</small>
              </span>
              <span className="tool-sum">{item.summary}</span>
              <span className="tool-stat">
                {formatExact(item.views)}
                <small>weighted X views</small>
              </span>
            </Link>
          ))}
          <p className="muted" style={{ marginTop: 12 }}>
            <Link href="/loved">See the Loved on X ranking</Link>
          </p>
        </section>
      ) : null}

      {query ? (
        <SearchResults query={query} source={source} section={section} page={params.page} showSearchBox={false} />
      ) : filtering ? (
        <SourceBrowse source={source} section={section} page={params.page} basePath="/" />
      ) : null}

      {!filtering ? (
      <>
      <section className="section" id="library">
        <div className="section-head">
          <h2>The Library</h2>
          <span className="right">Tier 2 · A wider collection from GitHub, n8n, Hugging Face and prompt collections.</span>
        </div>
        {featured ? (
          <div className="library-home">
            <article className="library-feature">
              <ToolPreview name={featured.name} src={featured.previewImage} fallback={featured.githubRepo} size="lg" />
              <p className="kicker">Featured · Library · GitHub</p>
              <h3>
                <Link href={`/items/${featured.slug}`}>{featured.githubRepo || featured.name}</Link>
              </h3>
              <p>{featured.summary}</p>
              <dl className="mini-stats">
                <div>
                  <dt>Section</dt>
                  <dd>{categoryBySlug(featured.section)?.name || featured.section}</dd>
                </div>
                <div>
                  <dt>GitHub stars</dt>
                  <dd>{formatExact(featured.stars)}</dd>
                </div>
                <div>
                  <dt>Last push</dt>
                  <dd>{formatDay(featured.lastUpdated)}</dd>
                </div>
                <div>
                  <dt>License</dt>
                  <dd>{featured.license || "—"}</dd>
                </div>
              </dl>
              <a className="btn open-btn" href={featured.url} target="_blank" rel="noreferrer">
                Open on GitHub
              </a>
            </article>
            <div className="library-table">
              <div className="library-head">
                <span>Repository</span>
                <span>Section</span>
                <span>Stars</span>
                <span>Last push</span>
              </div>
              {rest.map((item) => (
                <Link key={item.slug} href={`/items/${item.slug}`} className="library-row">
                  <span>
                    <b>{item.githubRepo || item.name}</b>
                    <small>{item.summary}</small>
                  </span>
                  <span>{categoryBySlug(item.section)?.name || item.section}</span>
                  <span>{formatExact(item.stars ?? item.likes)}</span>
                  <span>{formatDay(item.lastUpdated)}</span>
                </Link>
              ))}
            </div>
          </div>
        ) : null}
        <p className="muted" style={{ marginTop: 12 }}>
          <Link href="/library">Open the Library</Link>
        </p>
      </section>

      <section className="section" id="sections">
        <div className="section-head">
          <h2>Browse by section</h2>
          <span className="right">Real counts after dedupe. Includes Loved on X and the Library.</span>
        </div>
        <CategoryCards />
      </section>

      <section className="section">
        <div className="section-head">
          <h2>New this week</h2>
          <Link href="/latest" className="right">
            All latest
          </Link>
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
      <p className="muted" style={{ margin: "18px 0 32px" }}>
        X snapshot {catalog.xDataGatheredAt}. Catalog dated {catalog.generatedAt}.
      </p>
      </>
      ) : (
      <p className="muted" style={{ margin: "18px 0 32px" }}>
        X snapshot {catalog.xDataGatheredAt}. Catalog dated {catalog.generatedAt}.
      </p>
      )}
    </div>
  );
}

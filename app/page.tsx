import Link from "next/link";
import { Suspense } from "react";
import { CategoryCards } from "@/components/CategoryCards";
import { SearchBox } from "@/components/SearchBox";
import { SearchResults } from "@/components/SearchResults";
import { SourceBrowse } from "@/components/SourceBrowse";
import { ToolPreview } from "@/components/ToolPreview";
import { HomeBookmark } from "@/components/HomeBookmark";
import { catalog, newThisWeek } from "@/lib/catalog";
import { directoryReport, directoryTotal, libraryHomeCards, lovedCards, sourceCounts } from "@/lib/directory";
import { formatDay, formatExact } from "@/lib/format";
import { categoryBySlug, GOALS } from "@/lib/types";

const tasks = [
  ["Create a video", "video generation", "M2 4h20v16H2z M10 8l6 4-6 4z"],
  ["Build a website", "website builder", "M7 6l-6 6 6 6M17 6l6 6-6 6M15 2 9 22"],
  ["Analyze a PDF", "PDF", "M5 2h9l5 5v15H5z M14 2v6h5M8 12h8M8 16h6"],
  ["Automate Excel", "Excel", "M2 3h20v18H2z M2 9h20M2 15h20M9 9v12M16 9v12"],
  ["Generate images", "image generator", "M2 3h20v18H2z M2 18l7-7 4 4 3-3 6 6 M15 8h2"],
  ["Write better posts", "social media posts", "M3 21l1-5L17 3l4 4L8 20z M14 6l4 4"],
] as const;

type HomeParams = { q?: string; source?: string; section?: string; page?: string };
type Props = { searchParams: Promise<HomeParams> };

async function HomeFromQuery({ searchParams }: Props) {
  return <HomeView params={await searchParams} />;
}

export default function HomePage({ searchParams }: Props) {
  return <Suspense fallback={<HomeView params={{}} />}><HomeFromQuery searchParams={searchParams} /></Suspense>;
}

function Discovery() {
  const count = Math.floor(directoryTotal / 1000) * 1000;
  return (
    <section className="ea-intro" aria-labelledby="ea-title">
      <p className="ea-kicker">The internet&apos;s AI toolbox</p>
      <h1 id="ea-title">Stop paying for AI tools<br /> you can use <span>for free.</span></h1>
      <p className="ea-sub">Discover {count ? formatExact(count) + "+" : formatExact(directoryTotal)} AI tools, prompts, models and workflows in one place.</p>
      <form className="ea-search" role="search" action="/search" method="get">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true">
          <circle cx="10" cy="10" r="7" /><path d="m15 15 7 7" />
        </svg>
        <input type="search" name="q" aria-label="Search by job" placeholder="What do you want to get done today?" required />
        <button type="submit" aria-label="Search"><span>Search</span> →</button>
      </form>
      <nav className="ea-tasks" aria-label="Popular tasks">
        {tasks.map(([label, term, path]) => (
          <Link key={label} href={`/search?q=${encodeURIComponent(term)}`} prefetch={false}>
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.85" strokeLinejoin="round" aria-hidden="true"><path d={path} /></svg>
            {label}
          </Link>
        ))}
      </nav>
      <div className="ea-note"><span>Some tools require paid APIs or your own hardware.</span><Link href="/search">Search filters ↗</Link></div>
    </section>
  );
}

function HomeView({ params }: { params: HomeParams }) {
  const query = (params.q ?? "").trim();
  const source = params.source || "all";
  const section = params.section || "all";
  if (query || source !== "all" || section !== "all") {
    return <div className="shell">
      <section className="search-block"><SearchBox key={`${query}|${source}|${section}`} large initial={query} source={source} section={section} /></section>
      {query ? <SearchResults query={query} source={source} section={section} page={params.page} showSearchBox={false} />
        : <SourceBrowse source={source} section={section} page={params.page} basePath="/" />}
    </div>;
  }

  const loved = lovedCards(5);
  const [featured, ...rest] = libraryHomeCards(8);
  const fresh = newThisWeek(8);
  const sources = sourceCounts();
  return (
    <div className="shell ea-home">
      <Discovery />
      <section id="loved-on-x" className="ea-loved">
        <div className="ea-head">
          <h2>Popular on X <span aria-hidden="true">↗</span></h2>
          <Link href="/loved">View all ↗</Link>
        </div>
        {loved.map((item, index) => (
          <div className="ea-row" key={item.slug}>
            <Link href={`/items/${item.slug}`}>
              <span className="ea-rank">{String(index + 1).padStart(2, "0")}</span>
              <span><strong>{item.name}</strong><span className="ea-summary">{item.summary}</span></span>
            </Link>
            <HomeBookmark slug={item.slug} name={item.name} />
          </div>
        ))}
        <p className="ea-note">Ranked by weighted X views as of {catalog.xDataGatheredAt}.</p>
      </section>
      <section className="section" id="library">
        <div className="section-head"><h2>The Library</h2><Link href="/library" className="right">Open the Library ↗</Link></div>
        {featured ? (
          <div className="library-home">
            <article className="library-feature">
              <ToolPreview name={featured.name} src={featured.previewImage} fallback={featured.githubRepo} size="lg" />
              <p className="kicker">Featured · GitHub</p>
              <h3><Link href={`/items/${featured.slug}`}>{featured.githubRepo || featured.name}</Link></h3>
              <p>{featured.summary}</p>
              <dl className="mini-stats">
                <div><dt>Section</dt><dd>{categoryBySlug(featured.section)?.name || featured.section}</dd></div>
                <div><dt>GitHub stars</dt><dd>{formatExact(featured.stars)}</dd></div>
                <div><dt>Last push</dt><dd>{formatDay(featured.lastUpdated)}</dd></div>
                <div><dt>License</dt><dd>{featured.license || "—"}</dd></div>
              </dl>
              <a className="btn open-btn" href={featured.url} target="_blank" rel="noreferrer">Open on GitHub</a>
            </article>
            <div className="library-table">
              <div className="library-head"><span>Repository</span><span>Section</span><span>Stars</span><span>Last push</span></div>
              {rest.map(item => (
                <Link key={item.slug} href={`/items/${item.slug}`} className="library-row">
                  <span><b>{item.githubRepo || item.name}</b><small>{item.summary}</small></span>
                  <span>{categoryBySlug(item.section)?.name || item.section}</span>
                  <span>{formatExact(item.stars ?? item.likes)}</span>
                  <span>{formatDay(item.lastUpdated)}</span>
                </Link>
              ))}
            </div>
          </div>
        ) : null}
      </section>
      <section className="section" id="sections">
        <div className="section-head"><h2>Browse by section</h2></div>
        <CategoryCards />
      </section>
      <section className="section">
        <div className="section-head"><h2>New this week</h2><Link href="/latest" className="right">All latest ↗</Link></div>
        <p className="muted">First seen on X in the latest snapshot. Release dates may differ.</p>
        <table className="dense">
          <thead><tr><th>Name</th><th>What it does</th><th className="num">First seen</th></tr></thead>
          <tbody>{fresh.map(item => (
            <tr key={item.slug}>
              <td><Link href={`/items/${item.slug}`}>{item.name}</Link>{item.isNew && <span className="tag new-badge"> New</span>}</td>
              <td>{item.summary}</td><td className="num">{item.firstSeen}</td>
            </tr>
          ))}</tbody>
        </table>
      </section>
      <section className="section">
        <div className="section-head"><h2>Browse by goal</h2></div>
        <div className="goal-list">
          {GOALS.map(goal => <Link key={goal.slug} href={`/goals/${goal.slug}`}><b>{goal.name}</b><span className="muted">{goal.blurb}</span></Link>)}
        </div>
      </section>
      <section className="section">
        <div className="section-head"><h2>Inside the directory</h2><Link href="/about" className="right">How we select entries ↗</Link></div>
        <div className="stat-grid">
          <p><b>{formatExact(directoryTotal)}</b><span>Total entries</span></p>
          <p><b>{formatExact(sources.x)}</b><span>Popular on X</span></p>
          <p><b>{formatExact(directoryReport.library)}</b><span>Library entries</span></p>
          <p><b>{formatExact(sources.github)}</b><span>GitHub projects in the Library</span></p>
        </div>
      </section>
    </div>
  );
}


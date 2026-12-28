import { catalog } from "@/lib/catalog";

export const metadata = {
  title: "About",
  description: "How Everything AI sources, ranks, and refreshes its catalog.",
};

export default function AboutPage() {
  return (
    <div className="shell" style={{ padding: "32px 0 64px", maxWidth: 760 }}>
      <h1 className="page-title">About the toolbox</h1>
      <p>
        Everything AI is a goal-first catalog. Every item links to a public source: a GitHub repository, official docs, a template library, or the X post where it circulated.
      </p>
      <p className="muted">
        Search runs in the browser with tags, synonyms, and fuzzy matching. If <code>OPENAI_API_KEY</code> or <code>XAI_API_KEY</code> is set, <code>/api/rerank</code> can optionally reorder the top matches. The site works fully without a key.
      </p>
      <p className="muted">Catalog generated {catalog.generatedAt}. X snapshot {catalog.xDataGatheredAt}. {catalog.items.length} items across 20 categories. Items marked curated were added from official docs, template libraries, or verified repositories. Items marked trending on X came from the public post snapshot.</p>
      <p className="muted">Trending splits a roundup post&apos;s views across the resources that post names, then blends likes, posts from the last four weeks, and GitHub stars.</p>
      <h2>Refresh the data</h2>
      <pre className="copybox">{`python3 scripts/refresh_catalog.py
python3 scripts/build_catalog.py`}</pre>
    </div>
  );
}

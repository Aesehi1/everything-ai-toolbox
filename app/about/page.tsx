import { catalog } from "@/lib/catalog";

export const metadata = {
  title: "About",
  description: "How Everything AI collects, ranks, and dates its directory.",
};

export default function AboutPage() {
  return (
    <div className="shell page page-narrow">
      <h1 className="page-title">About this directory</h1>
      <p>
        Everything AI is a directory of public AI tools. Each entry links to a GitHub repository, official docs, a template page, or the X post where the tool was shared.
      </p>
      <p className="muted">
        Search runs in the browser. It matches words, synonyms, and close spellings. No API key is required.
      </p>
      <p className="muted">
        Catalog dated {catalog.generatedAt}. X snapshot {catalog.xDataGatheredAt}. {catalog.items.length} entries in 20 categories. Entries marked “Added from the source” came from official docs, template libraries, or checked repositories. Entries marked “Seen on X” came from the public post snapshot.
      </p>
      <p className="muted">
        Trending splits a roundup post’s views across the tools that post names, then combines likes, posts from the last four weeks, and GitHub stars.
      </p>
      <p className="muted">
        First seen is the earliest X post date we have for an entry. It is the date the tool showed up in these posts, which can be later than the release date.
      </p>
      <h2 className="kicker">Refresh the data</h2>
      <pre className="copybox">{`python3 scripts/refresh_catalog.py
python3 scripts/build_catalog.py`}</pre>
    </div>
  );
}

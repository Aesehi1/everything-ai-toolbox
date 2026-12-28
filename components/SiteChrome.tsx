import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="shell header-row">
        <Link href="/" className="brand" aria-label="Everything AI home">
          <span className="brand-name">
            <strong>Everything AI</strong>
            <span>Directory of AI tools</span>
          </span>
        </Link>
        <nav className="nav" aria-label="Primary">
          <Link href="/latest">Latest</Link>
          <Link href="/search">Search</Link>
          <Link href="/saved">Saved</Link>
          <Link href="/about">About</Link>
        </nav>
        <nav className="nav-mobile" aria-label="Mobile">
          <Link href="/latest">Latest</Link>
          <Link href="/search">Search</Link>
          <Link href="/saved">Saved</Link>
          <Link href="/about">About</Link>
        </nav>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="shell">
        Each entry links to its public source. View and star counts are snapshots from December 27, 2026, not live totals.
      </div>
    </footer>
  );
}

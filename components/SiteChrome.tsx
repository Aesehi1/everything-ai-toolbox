import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="shell header-row">
        <Link href="/" className="brand" aria-label="Everything AI home">
          <span className="mark">EA</span>
          <span className="brand-name">
            <strong>Everything AI</strong>
            <span>The internet&apos;s AI toolbox</span>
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
        Everything AI collects public AI resources and links back to the original source. Metrics are snapshots, not live counters. X data gathered 2026-12-27.
      </div>
    </footer>
  );
}

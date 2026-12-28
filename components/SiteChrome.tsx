import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="shell header-row">
        <Link href="/" className="brand" aria-label="Everything AI home">
          Everything AI
        </Link>
        <p className="tagline">The internet&apos;s AI toolbox</p>
        <nav className="nav" aria-label="Primary">
          <Link href="/latest">Latest</Link>
          <Link href="/#categories">Categories</Link>
          <Link href="/search">Search</Link>
          <Link href="/saved">Saved</Link>
          <Link href="/about">About</Link>
        </nav>
        <nav className="nav-mobile" aria-label="Mobile">
          <Link href="/latest">Latest</Link>
          <Link href="/#categories">Categories</Link>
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
      <div className="shell footer-row">
        <span>Each entry links to its public source.</span>
        <span>Star counts are snapshots from December 27, 2026.</span>
      </div>
    </footer>
  );
}

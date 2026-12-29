import Link from "next/link";
import { catalog } from "@/lib/catalog";
import { directoryTotal, libraryGeneratedAt } from "@/lib/directory";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="shell header-row">
        <Link href="/" className="brand" aria-label="Everything AI home">
          Everything AI
        </Link>
        <p className="tagline">The internet&apos;s AI toolbox</p>
        <nav className="nav" aria-label="Primary">
          <Link href="/loved">Loved on X</Link>
          <Link href="/library">The Library</Link>
          <Link href="/#sections">Sections</Link>
          <Link href="/saved">Saved</Link>
          <Link href="/latest">Latest</Link>
          <Link href="/about">About</Link>
        </nav>
        <nav className="nav-mobile" aria-label="Mobile">
          <Link href="/loved">Loved on X</Link>
          <Link href="/library">The Library</Link>
          <Link href="/#sections">Sections</Link>
          <Link href="/saved">Saved</Link>
          <Link href="/latest">Latest</Link>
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
        <span>
          {directoryTotal.toLocaleString("en-US")} entries. X snapshot {catalog.xDataGatheredAt}. Library built {libraryGeneratedAt.slice(0, 10)}.
        </span>
      </div>
    </footer>
  );
}

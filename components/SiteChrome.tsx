import { ThemeSwitcher } from "@/components/ThemeSwitcher";
import Link from "next/link";
import { catalog } from "@/lib/catalog";
import { directoryTotal, libraryGeneratedAt } from "@/lib/directory";
import "./toolbox.css";

function MenuLinks() {
  return <>
    <Link href="/loved">Popular on X</Link>
    <Link href="/library">Library</Link>
    <Link href="/#sections">Sections</Link>
    <Link href="/saved">Saved <svg width="15" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h14v18l-7-5-7 5z" fill="none" stroke="currentColor" strokeWidth="2.3" /></svg></Link>
  </>;
}

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="shell ea-top">
        <Link href="/" className="ea-brand" aria-label="Everything AI home">Everything AI</Link>
        <nav aria-label="Primary"><MenuLinks /></nav>
        <ThemeSwitcher />
        <details className="ea-menu">
          <summary aria-label="Navigation menu">
            <svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
              <path d="M2 5h22M2 13h22M2 21h22" stroke="currentColor" strokeWidth="2.6" />
            </svg>
          </summary>
          <nav aria-label="Mobile">
            <a href="/loved">Popular on X</a><a href="/library">Library</a>
            <a href="/#sections">Sections</a><a href="/saved">Saved</a>
            <a href="/latest">Latest</a><a href="/about">About</a>
          </nav>
        </details>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="shell footer-row">
        <span><Link href="/latest">Latest</Link> · <Link href="/about">About the directory</Link></span>
        <span>{directoryTotal.toLocaleString("en-US")} entries. X snapshot {catalog.xDataGatheredAt}. Library built {libraryGeneratedAt.slice(0, 10)}.</span>
      </div>
    </footer>
  );
}

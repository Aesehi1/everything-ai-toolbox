import { BrowseList } from "@/components/BrowseList";
import { allItems } from "@/lib/catalog";

export const metadata = {
  title: "Latest",
  description: "AI resources ordered by the earliest X post that mentioned them.",
};

export default function LatestPage() {
  const items = allItems();
  const week = items.filter((item) => (item.firstSeen || "") >= "2026-12-21").length;
  return (
    <div className="shell" style={{ padding: "32px 0 64px" }}>
      <p className="kicker">{week} first seen this week</p>
      <h1 className="page-title">Latest</h1>
      <p className="muted">
        The full catalog, ordered by first seen on X: the earliest known post date, not a launch date. {week} items were first seen on December 21, 2026 or later. Items first seen in the last two weeks carry a New badge. Many recent entries are established tools that were missing from the catalog.
      </p>
      <BrowseList items={items} basePath="/latest" defaultSort="latest" />
    </div>
  );
}

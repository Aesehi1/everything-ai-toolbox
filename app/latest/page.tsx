import { BrowseList } from "@/components/BrowseList";
import { latestCatalogCards } from "@/lib/directory";

export const metadata = {
  title: "Latest",
  description: "Directory entries ordered by the earliest X post that mentioned them.",
};

export default function LatestPage({
  searchParams,
}: {
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const items = latestCatalogCards();
  const week = items.filter((item) => (item.firstSeen || "") >= "2026-12-21").length;
  return (
    <div className="shell page">
      <p className="page-count">{week}</p>
      <p className="kicker">first seen this week</p>
      <h1 className="page-title">Latest</h1>
      <p className="muted">
        The Popular on X catalog, ordered by the earliest X post we have for each entry. {week} entries were first seen on December 21, 2026 or later. Entries first seen in the last two weeks are marked New. That date can be later than the day the tool was released.
      </p>
      <BrowseList items={items} basePath="/latest" defaultSort="latest" searchParams={searchParams} preview={false} />
    </div>
  );
}

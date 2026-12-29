import { BrowseList } from "@/components/BrowseList";
import { catalog, lovedOnX } from "@/lib/catalog";
import { cardFromCatalog } from "@/lib/directory";

export const metadata = {
  title: "Popular on X",
  description: "Tools from the current catalog, ranked by weighted views of X posts.",
};

export default function LovedPage({
  searchParams,
}: {
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const items = lovedOnX(catalog.items.length).map(cardFromCatalog);
  return (
    <div className="shell page">
      <p className="page-count">{items.length.toLocaleString("en-US")}</p>
      <p className="kicker">Popular on X</p>
      <h1 className="page-title">Popular on X</h1>
      <p className="muted">
        Tools from the current catalog, ranked by weighted views of X posts. News and articles stay out of this ranking. X snapshot {catalog.xDataGatheredAt}.
      </p>
      <BrowseList items={items} basePath="/loved" searchParams={searchParams} />
    </div>
  );
}

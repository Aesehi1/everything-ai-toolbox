import { BrowseList } from "@/components/BrowseList";
import { directoryReport, libraryCards } from "@/lib/directory";

export const metadata = {
  title: "The Library",
  description: "Library tools from GitHub, n8n, Hugging Face, and prompt collections.",
};

export default function LibraryPage({
  searchParams,
}: {
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const items = libraryCards().filter((item) => item.source !== "n8n");
  const n8nCount = directoryReport.libraryBySource.n8n ?? 0;
  return (
    <div className="shell page">
      <p className="page-count">{items.length.toLocaleString("en-US")}</p>
      <p className="kicker">Library entries</p>
      <h1 className="page-title">The Library</h1>
      <p className="muted">
        Ranked by a mix of stars or likes, on a log scale, and how recently the source was updated. {n8nCount.toLocaleString("en-US")} n8n workflows stay in their own section so they do not flood this list.
      </p>
      <BrowseList items={items} basePath="/library" searchParams={searchParams} />
    </div>
  );
}

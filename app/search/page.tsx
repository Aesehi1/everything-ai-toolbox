import { SearchResults } from "@/components/SearchResults";

export const metadata = {
  title: "Search",
  description: "Search Everything AI by the outcome you want, across every category.",
};

export default function SearchPage() {
  return (
    <div className="shell" style={{ padding: "32px 0 64px" }}>
      <h1 className="page-title">Search by goal</h1>
      <p className="muted">Results are ranked locally with keywords, synonyms, and fuzzy matching. No paid API is required.</p>
      <SearchResults />
    </div>
  );
}

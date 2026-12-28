import { SearchResults } from "@/components/SearchResults";

export const metadata = {
  title: "Search",
  description: "Search the Everything AI directory by the job you need done.",
};

export default function SearchPage() {
  return (
    <div className="shell page">
      <h1 className="page-title">Search</h1>
      <p className="muted">Results are ranked in the browser from names, descriptions, and tags.</p>
      <SearchResults />
    </div>
  );
}

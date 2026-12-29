import { Suspense } from "react";
import { SearchResults } from "@/components/SearchResults";

export const metadata = {
  title: "Search",
  description: "Search the Everything AI directory by the job you need done.",
};

async function SearchBody({
  searchParams,
}: {
  searchParams: Promise<{ q?: string; source?: string; section?: string; x?: string }>;
}) {
  const params = await searchParams;
  const query = params.q ?? "";
  const xOnly = params.x === "1" || params.source === "x";
  return <SearchResults query={query} source={params.source || "all"} section={params.section || "all"} xOnly={xOnly} />;
}

export default function SearchPage({
  searchParams,
}: {
  searchParams: Promise<{ q?: string; source?: string; section?: string; x?: string }>;
}) {
  return (
    <div className="shell page">
      <h1 className="page-title">Search</h1>
      <p className="muted">Results come from a prebuilt index of names, descriptions, and sections. n8n workflows are grouped separately.</p>
      <Suspense fallback={<p className="muted">Loading search results.</p>}>
        <SearchBody searchParams={searchParams} />
      </Suspense>
    </div>
  );
}

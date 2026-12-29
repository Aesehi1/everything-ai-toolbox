"use client";

import { usePathname, useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { filterHref } from "@/lib/format";
import { CATEGORIES } from "@/lib/types";

const SOURCES = [
  ["all", "All"],
  ["x", "X"],
  ["github", "GitHub"],
  ["n8n", "n8n"],
  ["huggingface", "Hugging Face"],
  ["prompts.chat", "Prompts"],
] as const;

export function SearchBox({
  initial = "",
  large = false,
  source = "all",
  section = "all",
}: {
  initial?: string;
  large?: boolean;
  source?: string;
  section?: string;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const [query, setQuery] = useState(initial);
  const activeSource = source;
  const activeSection = section;

  function filterPath() {
    return pathname === "/search" ? "/search" : "/";
  }

  function applyFilters(nextSource: string, nextSection: string) {
    router.push(
      filterHref(filterPath(), {
        q: query.trim(),
        source: nextSource,
        section: nextSection,
      }),
    );
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    const next = query.trim();
    if (!next) return;
    router.push(
      filterHref("/search", {
        q: next,
        source: activeSource,
        section: activeSection,
      }),
    );
  }

  return (
    <div>
      <form className="search-panel" onSubmit={onSubmit} role="search">
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Describe the job, such as review a pull request"
          aria-label="Search by job"
          autoFocus={large}
        />
        <button type="submit">Search</button>
      </form>
      {large ? (
        <div className="filter-row">
          <div className="filter-sources" role="group" aria-label="Source">
            <span className="filter-label">Source</span>
            {SOURCES.map(([value, label]) => (
              <button
                key={value}
                type="button"
                className="chip"
                aria-pressed={activeSource === value}
                onClick={() => applyFilters(value, activeSection)}
              >
                {label}
              </button>
            ))}
          </div>
          <label className="filter-section">
            <span className="sr-only">Section</span>
            <select
              value={activeSection}
              onChange={(event) => applyFilters(activeSource, event.target.value)}
              aria-label="Section"
            >
              <option value="all">Section: All sections</option>
              {CATEGORIES.map((category) => (
                <option key={category.slug} value={category.slug}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>
        </div>
      ) : null}
    </div>
  );
}

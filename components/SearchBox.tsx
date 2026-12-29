"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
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
  xOnly = false,
}: {
  initial?: string;
  large?: boolean;
  source?: string;
  section?: string;
  xOnly?: boolean;
}) {
  const router = useRouter();
  const [query, setQuery] = useState(initial);
  const [activeSource, setActiveSource] = useState(xOnly ? "x" : source);
  const [activeSection, setActiveSection] = useState(section);
  const [onlyX, setOnlyX] = useState(xOnly);

  function hrefFor(nextQuery: string) {
    const params = new URLSearchParams();
    if (nextQuery) params.set("q", nextQuery);
    const sourceValue = onlyX ? "x" : activeSource;
    if (sourceValue && sourceValue !== "all") params.set("source", sourceValue);
    if (activeSection && activeSection !== "all") params.set("section", activeSection);
    if (onlyX) params.set("x", "1");
    const encoded = params.toString();
    return encoded ? `/search?${encoded}` : "/search";
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    const next = query.trim();
    if (!next) return;
    router.push(hrefFor(next));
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
                aria-pressed={(!onlyX && activeSource === value) || (onlyX && value === "x")}
                onClick={() => {
                  setActiveSource(value);
                  setOnlyX(value === "x");
                }}
              >
                {label}
              </button>
            ))}
          </div>
          <label className="filter-section">
            <span className="sr-only">Section</span>
            <select value={activeSection} onChange={(event) => setActiveSection(event.target.value)} aria-label="Section">
              <option value="all">Section: All sections</option>
              {CATEGORIES.map((category) => (
                <option key={category.slug} value={category.slug}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>
          <label className="filter-toggle">
            <input
              type="checkbox"
              checked={onlyX}
              onChange={(event) => {
                setOnlyX(event.target.checked);
                if (event.target.checked) setActiveSource("x");
                else if (activeSource === "x") setActiveSource("all");
              }}
            />
            On X only
          </label>
        </div>
      ) : null}
    </div>
  );
}

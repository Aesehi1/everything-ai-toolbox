"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";

const EXAMPLES = [
  "summarize my inbox every morning",
  "make my writing sound less like AI",
  "build a game with AI",
  "make my site look less generic",
  "review my pull requests",
];

export function SearchBox({ initial = "", large = false }: { initial?: string; large?: boolean }) {
  const router = useRouter();
  const [query, setQuery] = useState(initial);

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    const next = query.trim();
    if (!next) return;
    router.push(`/search?q=${encodeURIComponent(next)}`);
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
        <div className="examples">
          {EXAMPLES.map((example) => (
            <button
              key={example}
              type="button"
              className="chip"
              onClick={() => router.push(`/search?q=${encodeURIComponent(example)}`)}
            >
              {example}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}

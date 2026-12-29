export function formatCount(value?: number | null): string {
  if (value == null) return "none";
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1).replace(/\.0$/, "")}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(1).replace(/\.0$/, "")}k`;
  return String(value);
}

export function formatExact(value?: number | null): string {
  if (value == null) return "—";
  return value.toLocaleString("en-US");
}

export function formatDay(value?: string | null): string {
  if (!value) return "—";
  const stamp = new Date(`${value.slice(0, 10)}T00:00:00Z`);
  if (Number.isNaN(stamp.getTime())) return value;
  return stamp.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
}

export function sourceLabel(source: string): string {
  if (source === "x") return "X";
  if (source === "github") return "GitHub";
  if (source === "n8n") return "n8n";
  if (source === "huggingface") return "Hugging Face";
  if (source === "prompts.chat") return "Prompts";
  return source;
}

export function openLabel(source: string): string {
  if (source === "github") return "Open on GitHub";
  if (source === "n8n") return "Open on n8n";
  if (source === "huggingface") return "Open on Hugging Face";
  if (source === "prompts.chat") return "Open on prompts.chat";
  return "Open source";
}

export function tierLabel(tier: string): string {
  return tier === "library" ? "Library" : "Popular on X";
}

export function filterHref(
  basePath: string,
  filters: { q?: string; source?: string; section?: string; page?: number },
): string {
  const params = new URLSearchParams();
  if (filters.q) params.set("q", filters.q);
  if (filters.source && filters.source !== "all") params.set("source", filters.source);
  if (filters.section && filters.section !== "all") params.set("section", filters.section);
  if (filters.page && filters.page > 1) params.set("page", String(filters.page));
  const encoded = params.toString();
  return encoded ? `${basePath}?${encoded}` : basePath;
}

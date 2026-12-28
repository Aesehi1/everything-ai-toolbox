"use client";

import { useState } from "react";
import { githubPreviewUrl, githubRepo } from "@/lib/github";
import type { CatalogItem } from "@/lib/types";

export function ToolPreview({
  item,
  size = "sm",
}: {
  item: CatalogItem;
  size?: "sm" | "lg";
}) {
  const src = githubPreviewUrl(item);
  const repo = githubRepo(item);
  const [failed, setFailed] = useState(!src);

  if (!src) return null;

  if (failed) {
    return (
      <div className={`preview preview-${size} preview-fallback`} aria-hidden="true">
        <span>{repo || item.resourceType}</span>
      </div>
    );
  }

  return (
    // GitHub social previews are remote and already sized; a plain img keeps the page fast.
    // eslint-disable-next-line @next/next/no-img-element
    <img
      className={`preview preview-${size}`}
      src={src}
      alt={`${item.name} preview`}
      loading="lazy"
      decoding="async"
      onError={() => setFailed(true)}
    />
  );
}

"use client";

import { useState } from "react";

export function ToolPreview({
  name,
  src,
  fallback,
  size = "sm",
}: {
  name: string;
  src?: string | null;
  fallback?: string | null;
  size?: "sm" | "lg";
}) {
  const [failed, setFailed] = useState(!src);

  if (!src) return null;

  if (failed) {
    return (
      <div className={`preview preview-${size} preview-fallback`} aria-hidden="true">
        <span>{fallback || name}</span>
      </div>
    );
  }

  return (
    // GitHub social previews are remote and already sized; a plain img keeps the page fast.
    // eslint-disable-next-line @next/next/no-img-element
    <img
      className={`preview preview-${size}`}
      src={src}
      alt={`${name} preview`}
      loading="lazy"
      decoding="async"
      onError={() => setFailed(true)}
    />
  );
}

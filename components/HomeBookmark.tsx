"use client";

import { useEffect, useState } from "react";

const key = "everything-ai-saved";

function read() {
  const data: unknown = JSON.parse(localStorage.getItem(key) ?? "[]");
  if (!Array.isArray(data) || data.some(value => typeof value !== "string")) {
    throw new Error("Invalid saved list");
  }
  return new Set<string>(data);
}

export function HomeBookmark({ slug, name }: { slug: string; name: string }) {
  const [saved, setSaved] = useState(false);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    function sync() {
      try { setSaved(read().has(slug)); } catch { setFailed(true); }
    }
    sync();
    window.addEventListener("storage", sync);
    window.addEventListener("pageshow", sync);
    return () => {
      window.removeEventListener("storage", sync);
      window.removeEventListener("pageshow", sync);
    };
  }, [slug]);

  function toggle() {
    try {
      const list = read();
      if (list.has(slug)) list.delete(slug);
      else list.add(slug);
      localStorage.setItem(key, JSON.stringify([...list]));
      setSaved(list.has(slug));
      setFailed(false);
    } catch { setFailed(true); }
  }

  return (
    <button type="button" className="ea-save" aria-label={`Save ${name}`} aria-pressed={saved}
      title={saved ? "Remove from saved" : "Save tool"} onClick={toggle}>
      <svg width="22" height="24" viewBox="0 0 24 24" aria-hidden="true">
        <path d="M5 3h14v18l-7-5-7 5z" stroke="currentColor" strokeWidth="2" fill={saved ? "currentColor" : "none"} />
      </svg>
      {failed && <span role="alert">Browser storage unavailable</span>}
    </button>
  );
}

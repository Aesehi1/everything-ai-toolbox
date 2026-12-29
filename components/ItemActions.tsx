"use client";

import { useEffect, useState } from "react";

const KEY = "everything-ai-saved";

function readSaved(): string[] {
  try {
    return JSON.parse(localStorage.getItem(KEY) || "[]") as string[];
  } catch {
    return [];
  }
}

export function ItemActions({ slug, copyText, title }: { slug: string; copyText: string; title: string }) {
  const [saved, setSaved] = useState(false);
  const [copied, setCopied] = useState(false);
  const [shared, setShared] = useState(false);

  useEffect(() => {
    setSaved(readSaved().includes(slug));
  }, [slug]);

  async function copy() {
    await navigator.clipboard.writeText(copyText);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1400);
  }

  function toggleSave() {
    const current = new Set(readSaved());
    if (current.has(slug)) current.delete(slug);
    else current.add(slug);
    localStorage.setItem(KEY, JSON.stringify([...current]));
    setSaved(current.has(slug));
  }

  async function share() {
    const url = window.location.href;
    if (navigator.share) {
      await navigator.share({ title, url });
    } else {
      await navigator.clipboard.writeText(url);
    }
    setShared(true);
    window.setTimeout(() => setShared(false), 1400);
  }

  return (
    <div className="actions">
      <button className="btn" type="button" onClick={copy}>
        {copied ? "Copied" : "Copy"}
      </button>
      <button className="btn ghost" type="button" onClick={toggleSave}>
        {saved ? "Saved" : "Save"}
      </button>
      <button className="btn ghost" type="button" onClick={share}>
        {shared ? "Link copied" : "Share"}
      </button>
    </div>
  );
}

export function SavedList() {
  const [items, setItems] = useState<{ slug: string; name: string; summary: string; tier?: string }[]>([]);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const slugs = readSaved();
    if (!slugs.length) {
      setReady(true);
      return;
    }
    fetch(`/api/saved?slugs=${encodeURIComponent(slugs.join(","))}`)
      .then((response) => response.json())
      .then((payload: { items?: { slug: string; name: string; summary: string; tier?: string }[] }) => {
        setItems(payload.items ?? []);
        setReady(true);
      })
      .catch(() => setReady(true));
  }, []);
  if (!ready) return <p className="muted">Loading saved entries.</p>;
  if (!items.length) {
    return <p className="muted">No saved entries yet. Open an entry and choose Save. Saved entries stay in this browser.</p>;
  }
  return (
    <div className="grid cards">
      {items.map((item) => (
        <article className="card" key={item.slug}>
          <h3>
            <a href={`/items/${item.slug}`}>{item.name}</a>
          </h3>
          <p className="muted">{item.summary}</p>
        </article>
      ))}
    </div>
  );
}

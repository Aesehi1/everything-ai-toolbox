import Link from "next/link";
import { ToolPreview } from "@/components/ToolPreview";
import { formatCount, originLabel } from "@/lib/catalog";
import { githubPreviewUrl, githubRepo } from "@/lib/github";
import { pickedBecause } from "@/lib/picks";
import { categoryBySlug, itemCategories, type CatalogItem } from "@/lib/types";

export function ItemCard({
  item,
  why,
  showPick = false,
  preview = true,
}: {
  item: CatalogItem;
  why?: string;
  showPick?: boolean;
  preview?: boolean;
}) {
  const categories = itemCategories(item)
    .map((slug) => categoryBySlug(slug))
    .filter((category) => category != null);
  const repo = githubRepo(item);
  const note = showPick ? pickedBecause(item.slug) : undefined;
  const showPreview = preview && Boolean(githubPreviewUrl(item));
  return (
    <article className={`card${showPreview ? " card-preview" : ""}`}>
      {showPreview ? <ToolPreview item={item} /> : null}
      <div className="card-body">
        <div className="meta">
          {categories.slice(0, 2).map((category) => (
            <span key={category.slug} className="tag">{category.name}</span>
          ))}
          <span className="tag">{item.resourceType}</span>
          {item.isNew ? <span className="tag new-badge">New</span> : null}
          <span>{originLabel(item)}</span>
        </div>
        <h3>
          <Link href={`/items/${item.slug}`}>{item.name}</Link>
        </h3>
        {repo ? <p className="repo">{repo}</p> : null}
        <p className="muted">{item.summary.length > 180 ? `${item.summary.slice(0, 177).replace(/\s+\S*$/, "")}…` : item.summary}</p>
        {note ? <p className="pick-note">{note}</p> : null}
        {why ? <p className="why">{why}</p> : null}
        <div className="meta" style={{ marginTop: 8 }}>
          {item.popularity.githubStars != null ? <span>{formatCount(item.popularity.githubStars)} GitHub stars</span> : null}
          {item.popularity.xViews ? <span>{formatCount(item.popularity.xViews)} weighted X views</span> : null}
          {item.firstSeen ? <span>First seen {item.firstSeen}</span> : null}
        </div>
      </div>
    </article>
  );
}

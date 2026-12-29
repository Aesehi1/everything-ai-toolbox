import Link from "next/link";
import { ToolPreview } from "@/components/ToolPreview";
import { formatCount, sourceLabel, tierLabel } from "@/lib/format";
import { categoryBySlug, type DirectoryCard } from "@/lib/types";

export function ItemCard({
  item,
  why,
  preview = true,
}: {
  item: DirectoryCard;
  why?: string;
  preview?: boolean;
}) {
  const category = categoryBySlug(item.section);
  const showPreview = preview && Boolean(item.previewImage);
  return (
    <article className={`card${showPreview ? " card-preview" : ""}`}>
      {showPreview ? <ToolPreview name={item.name} src={item.previewImage} fallback={item.githubRepo} /> : null}
      <div className="card-body">
        <div className="meta">
          <span className={`tier-badge${item.tier === "library" ? " library" : ""}`}>{tierLabel(item.tier)}</span>
          <span className="tag">Source: {sourceLabel(item.source)}</span>
          {category ? <span className="tag">{category.name}</span> : null}
          {item.resourceType ? <span className="tag">{item.resourceType}</span> : null}
          {item.isNew ? <span className="tag new-badge">New</span> : null}
        </div>
        <h3>
          <Link href={`/items/${item.slug}`}>{item.name}</Link>
        </h3>
        {item.githubRepo ? <p className="repo">{item.githubRepo}</p> : null}
        <p className="muted">{item.summary.length > 180 ? `${item.summary.slice(0, 177).replace(/\s+\S*$/, "")}…` : item.summary}</p>
        {why ? <p className="why">{why}</p> : null}
        <div className="meta" style={{ marginTop: 8 }}>
          {item.stars != null ? <span>{formatCount(item.stars)} GitHub stars</span> : null}
          {item.tier === "loved-on-x" && item.views ? <span>{formatCount(item.views)} weighted X views</span> : null}
          {item.source === "n8n" && item.views ? <span>{formatCount(item.views)} views</span> : null}
          {item.likes != null ? <span>{formatCount(item.likes)} likes</span> : null}
          {item.firstSeen ? <span>First seen {item.firstSeen}</span> : null}
          {item.lastUpdated && item.tier === "library" ? <span>Updated {item.lastUpdated}</span> : null}
        </div>
      </div>
    </article>
  );
}

import { notFound } from "next/navigation";
import { BrowseList } from "@/components/BrowseList";
import { itemsByCategory } from "@/lib/catalog";
import { CATEGORIES, categoryBySlug } from "@/lib/types";

export function generateStaticParams() {
  return CATEGORIES.map((category) => ({ slug: category.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const category = categoryBySlug(slug);
  if (!category) return { title: "Category" };
  return {
    title: category.name,
    description: category.blurb,
  };
}

export default async function CategoryPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const category = categoryBySlug(slug);
  if (!category) notFound();
  const items = itemsByCategory(slug);
  return (
    <div className="shell" style={{ padding: "32px 0 64px" }}>
      <p className="kicker">{items.length} sourced items</p>
      <h1 className="page-title">{category.name}</h1>
      <p className="muted">{category.blurb}</p>
      <BrowseList items={items} basePath={`/categories/${slug}`} />
    </div>
  );
}

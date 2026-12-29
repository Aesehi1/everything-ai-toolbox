import { notFound } from "next/navigation";
import { BrowseList } from "@/components/BrowseList";
import { itemsByGoal } from "@/lib/catalog";
import { cardFromCatalog } from "@/lib/directory";
import { GOALS, goalBySlug } from "@/lib/types";

export function generateStaticParams() {
  return GOALS.map((goal) => ({ slug: goal.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const goal = goalBySlug(slug);
  if (!goal) return { title: "Goal" };
  return { title: goal.name, description: goal.blurb };
}

export default async function GoalPage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<{ sort?: string; page?: string }>;
}) {
  const { slug } = await params;
  const goal = goalBySlug(slug);
  if (!goal) notFound();
  const items = itemsByGoal(goal.name).map(cardFromCatalog);
  return (
    <div className="shell page">
      <p className="page-count">{items.length}</p>
      <p className="kicker">entries</p>
      <h1 className="page-title">{goal.name}</h1>
      <p className="muted">{goal.blurb}</p>
      <BrowseList items={items} basePath={`/goals/${slug}`} searchParams={searchParams} />
    </div>
  );
}

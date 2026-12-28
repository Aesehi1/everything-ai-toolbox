import { SavedList } from "@/components/ItemActions";
import { allItems } from "@/lib/catalog";

export const metadata = {
  title: "Saved",
  description: "Entries saved in this browser.",
};

export default function SavedPage() {
  const items = allItems().map((item) => ({ slug: item.slug, name: item.name, summary: item.summary }));
  return (
    <div className="shell page">
      <h1 className="page-title">Saved</h1>
      <SavedList items={items} />
    </div>
  );
}

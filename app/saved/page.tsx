import { SavedList } from "@/components/ItemActions";
import { allItems } from "@/lib/catalog";

export const metadata = {
  title: "Saved",
  description: "Items you saved in this browser.",
};

export default function SavedPage() {
  const items = allItems().map((item) => ({ slug: item.slug, name: item.name, summary: item.summary }));
  return (
    <div className="shell" style={{ padding: "32px 0 64px" }}>
      <h1 className="page-title">Saved</h1>
      <SavedList items={items} />
    </div>
  );
}

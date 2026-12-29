import { SavedList } from "@/components/ItemActions";

export const metadata = {
  title: "Saved",
  description: "Entries saved in this browser.",
};

export default function SavedPage() {
  return (
    <div className="shell page">
      <h1 className="page-title">Saved</h1>
      <SavedList />
    </div>
  );
}

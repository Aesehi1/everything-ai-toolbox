import { NextResponse } from "next/server";
import { cardsForSlugs } from "@/lib/directory";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const slugs = (url.searchParams.get("slugs") || "")
    .split(",")
    .map((slug) => slug.trim())
    .filter(Boolean)
    .slice(0, 100);
  return NextResponse.json({ items: cardsForSlugs(slugs) });
}

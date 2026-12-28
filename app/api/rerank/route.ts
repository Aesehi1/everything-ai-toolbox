import { NextResponse } from "next/server";
import { searchCatalog } from "@/lib/search";

export async function POST(request: Request) {
  let query = "";
  try {
    const body = (await request.json()) as { query?: unknown };
    if (typeof body.query === "string") query = body.query.slice(0, 200);
  } catch {
    return NextResponse.json({ reranked: false, hits: [] }, { status: 400 });
  }
  const hits = searchCatalog(query, 12);
  return NextResponse.json({ reranked: false, hits });
}

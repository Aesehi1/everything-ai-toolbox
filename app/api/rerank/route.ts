import { NextResponse } from "next/server";
import { searchCatalog } from "@/lib/search";

const hitsByMinute = new Map<string, { count: number; reset: number }>();

function allow(request: Request): boolean {
  const key = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "local";
  const now = Date.now();
  const row = hitsByMinute.get(key);
  if (!row || row.reset < now) {
    hitsByMinute.set(key, { count: 1, reset: now + 60_000 });
    return true;
  }
  if (row.count >= 20) return false;
  row.count += 1;
  return true;
}

export async function POST(request: Request) {
  if (!allow(request)) {
    return NextResponse.json({ reranked: false, error: "rate limited" }, { status: 429 });
  }
  const body = (await request.json()) as { query?: string };
  const query = (body.query || "").slice(0, 200);
  const hits = searchCatalog(query, 12);
  const key = process.env.OPENAI_API_KEY || process.env.XAI_API_KEY;
  if (!key || hits.length === 0) {
    return NextResponse.json({ reranked: false, hits });
  }

  const endpoint = process.env.XAI_API_KEY
    ? "https://api.x.ai/v1/chat/completions"
    : "https://api.openai.com/v1/chat/completions";
  const model = process.env.XAI_API_KEY ? "grok-4" : "gpt-4o-mini";

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${key}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model,
        temperature: 0,
        messages: [
          {
            role: "system",
            content: "Reorder catalog ids for the user's goal. Return JSON only: {\"ids\":[...]} using the given ids.",
          },
          {
            role: "user",
            content: JSON.stringify({
              query,
              items: hits.map((hit) => ({ id: hit.item.slug, name: hit.item.name, summary: hit.item.summary })),
            }),
          },
        ],
      }),
    });
    if (!response.ok) {
      return NextResponse.json({ reranked: false, hits });
    }
    const payload = (await response.json()) as { choices?: { message?: { content?: string } }[] };
    const content = payload.choices?.[0]?.message?.content || "";
    const parsed = JSON.parse(content) as { ids?: string[] };
    const order = new Map((parsed.ids || []).map((id, index) => [id, index]));
    const reranked = [...hits].sort((a, b) => (order.get(a.item.slug) ?? 99) - (order.get(b.item.slug) ?? 99));
    return NextResponse.json({ reranked: true, hits: reranked });
  } catch {
    return NextResponse.json({ reranked: false, hits });
  }
}

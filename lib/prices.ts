import { itemBySlug } from "@/lib/catalog";
import { itemCategories, type CategorySlug } from "@/lib/types";

export type PriceMatch = {
  category: CategorySlug;
  paidName: string;
  paidPrice: string;
  freeSlug: string;
  freeName: string;
  freeNote: string;
  source: string;
};

// Prices checked on the vendor pricing pages on 2026-12-28.
// Show a match only when the free alternative is in this category.
export const PRICE_MATCHES: PriceMatch[] = [
  {
    category: "automation-templates",
    paidName: "Zapier",
    paidPrice: "$19.99/mo",
    freeSlug: "activepieces",
    freeName: "Activepieces",
    freeNote: "open-source Zapier alternative",
    source: "https://zapier.com/pricing",
  },
  {
    category: "design",
    paidName: "Figma full seat",
    paidPrice: "$16/mo",
    freeSlug: "open-pencil",
    freeName: "open-pencil",
    freeNote: "open-source Figma alternative",
    source: "https://www.figma.com/pricing/",
  },
  {
    category: "image-video-voice",
    paidName: "ElevenLabs Starter",
    paidPrice: "$6/mo",
    freeSlug: "soundbox",
    freeName: "soundbox",
    freeNote: "free local alternative to ElevenLabs and Suno",
    source: "https://elevenlabs.io/pricing",
  },
  {
    category: "marketing-growth",
    paidName: "Screaming Frog",
    paidPrice: "£199/yr",
    freeSlug: "librecrawl",
    freeName: "librecrawl",
    freeNote: "free SEO crawler",
    source: "https://www.screamingfrog.co.uk/seo-spider/pricing/",
  },
];

export function priceMatchFor(category: string): PriceMatch | null {
  const match = PRICE_MATCHES.find((entry) => entry.category === category);
  if (!match) return null;
  const free = itemBySlug(match.freeSlug);
  if (!free) return null;
  if (!itemCategories(free).includes(match.category)) return null;
  return match;
}

import type { Metadata } from "next";
import { Inter, Inter_Tight } from "next/font/google";
import { SiteFooter, SiteHeader } from "@/components/SiteChrome";
import "./globals.css";

const sans = Inter({
  subsets: ["latin"],
  variable: "--font-sans",
});

const tight = Inter_Tight({
  subsets: ["latin"],
  variable: "--font-tight",
});

export const metadata: Metadata = {
  title: {
    default: "Everything AI, a directory of AI tools",
    template: "%s · Everything AI",
  },
  description:
    "A directory of AI skills, prompts, MCP servers, agents, and workflows. Search by the job you need done and open the original source.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${sans.variable} ${tight.variable}`}>
      <head>
        <meta property="og:title" content="Everything AI" />
        <meta property="og:image" content="/og.jpg" />
        <meta property="og:image:type" content="image/jpeg" />
        <meta property="og:image:width" content="1200" />
        <meta property="og:image:height" content="630" />
        <meta name="twitter:card" content="summary_large_image" />
      </head>
      <body>
        <SiteHeader />
        <main>{children}</main>
        <SiteFooter />
      </body>
    </html>
  );
}

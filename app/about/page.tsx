import { catalog } from "@/lib/catalog";
import { directoryReport, directoryTotal, sourceCounts } from "@/lib/directory";

export const metadata = {
  title: "About",
  description: "How Everything AI collects, ranks, and dates its directory.",
};

export default function AboutPage() {
  const sources = sourceCounts();
  return (
    <div className="shell page page-narrow">
      <h1 className="page-title">About this directory</h1>
      <p>
        Everything AI is a directory of public AI tools. Each entry links to a GitHub repository, official docs, a template page, a model page, or the X post where the tool was shared.
      </p>
      <p className="muted">
        The directory has two tiers. Popular on X is the current catalog of {sources.x.toLocaleString("en-US")} tools, ranked by weighted views of X posts. The Library adds {directoryReport.library.toLocaleString("en-US")} tools from GitHub, n8n, Hugging Face, and prompts.chat after duplicate URLs, repositories, and near-identical names are removed. The total is {directoryTotal.toLocaleString("en-US")}.
      </p>
      <p className="muted">
        Search uses a prebuilt index on the server. It matches words, synonyms, and close spellings. n8n workflows are grouped separately so templates do not flood the results.
      </p>
      <p className="muted">
        Catalog dated {catalog.generatedAt}. X snapshot {catalog.xDataGatheredAt}. Library sources: GitHub {sources.github.toLocaleString("en-US")}, n8n {sources.n8n.toLocaleString("en-US")}, Hugging Face {sources.huggingface.toLocaleString("en-US")}, prompts.chat {sources["prompts.chat"].toLocaleString("en-US")}.
      </p>
      <p className="muted">
        Popular on X ranking splits a roundup post’s views across the tools that post names. News and articles stay out of the top-tools ranking. Library ranking mixes stars or likes, on a log scale, with recency.
      </p>
      <h2 className="kicker">Refresh the data</h2>
      <pre className="copybox">{`python3 scripts/refresh_catalog.py
python3 scripts/build_catalog.py
python3 scripts/build_library.py`}</pre>
    </div>
  );
}

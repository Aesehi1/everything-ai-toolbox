export const PICKED_BECAUSE: Record<string, string> = {
  "deepseek-v4-1-flash":
    "Picked because the weights for this open multimodal model are published on Hugging Face.",
  "harness-engineering-article":
    "Picked because the article covers write rules, clean-context review, and verification for agent teams.",
  cinetic: "Picked because it makes launch films that a coding agent directs.",
  "motion-design-skill-for-ai-ui-animations-heyyashd":
    "Picked because the skill is meant to keep AI UI animation off generic transitions and glows.",
  "meta-code-proof-skill-proofcert-flight-breeze":
    "Picked because it uses formal proof to check safety properties in code.",
  "ai-engineer-roadmap":
    "Picked because it lays out AI engineer skills from Python basics through agents.",
  omega: "Picked because it keeps agent teams planning and using tools across sessions.",
  "claude-code-action":
    "Picked because it runs Claude Code on GitHub issues and pull requests.",
  "frontend-design":
    "Picked because it is a skill for distinctive frontend UI, not a generic template.",
  agentcraft: "Picked because a team of Claude agents plans and builds inside Minecraft.",
  "free-codex-skill-for-blender-anime-character-modeling":
    "Picked because it turns a Blender anime-character workflow into a Codex skill.",
  "openai-codex":
    "Picked because it is OpenAI's terminal coding agent, with skills, reviews, and repository edits.",
  "rag-anything":
    "Picked because it runs multimodal RAG over PDFs, tables, charts, images, and equations.",
  "epic-games-unreal-engine-plugin-for-claude-code":
    "Picked because the official Epic plugin lets Claude Code control the Unreal Editor.",
  zapier: "Picked because automation posts keep naming it for no-code workflows and agent connectors.",
  dify: "Picked because it is an open platform for LLM apps, agents, and workflows.",
  impeccable: "Picked because it gives coding agents design checks for generic UI.",
  context7: "Picked because it fetches up-to-date library documentation into the agent's context.",
  hyperframes: "Picked because it turns HTML into video.",
  activepieces: "Picked because it is an open-source Zapier alternative for building automations.",
};

export function pickedBecause(slug: string): string | undefined {
  return PICKED_BECAUSE[slug];
}

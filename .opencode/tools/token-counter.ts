import { tool } from "@opencode-ai/plugin";
export default tool({
  description: "Estimate tokens in text (chars/4 heuristic) and suggest cuts.",
  args: { text: tool.schema.string() },
  async execute(args: any) {
    const chars = String(args.text ?? "").length;
    return JSON.stringify({ chars, est_tokens: Math.ceil(chars / 4) });
  },
});

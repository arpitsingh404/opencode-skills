import { tool } from "@opencode-ai/plugin";
import { execSync } from "node:child_process";
export default tool({
  description: "Grep project memory/ and AGENTS.md for a term. Bounded output.",
  args: { query: tool.schema.string() },
  async execute(args: any) {
    const q = String(args.query ?? "").replace(/[^\w .@/-]/g, "");
    try {
      return execSync("grep -Rin -- " + JSON.stringify(q) + " memory AGENTS.md 2>/dev/null | head -30", { encoding: "utf8" }) || "no matches";
    } catch { return "no matches"; }
  },
});

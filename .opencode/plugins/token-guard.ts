// Token guard: warn on huge tool outputs, block obvious secret leaks in bash.
export const TokenGuard = async () => ({
  "tool.execute.before": async (input: any, output: any) => {
    try {
      const cmd = String(output?.args?.command ?? "");
      if (/curl[^|]*\|\s*(sh|bash)/.test(cmd)) throw new Error("Blocked: pipe-to-shell. Download, inspect, then run.");
      if (/(AKIA|ghp_|sk-)[A-Za-z0-9]{16,}/.test(cmd)) throw new Error("Blocked: looks like a secret in the command.");
    } catch (e: any) { if (String(e?.message).startsWith("Blocked")) throw e; }
  },
  "tool.execute.after": async (_input: any, output: any) => {
    try {
      const text = String(output?.output ?? "");
      if (text.length > 20000) output.output = text.slice(0, 20000) + "\n[truncated by token-guard: " + text.length + " chars]";
    } catch {}
  },
});

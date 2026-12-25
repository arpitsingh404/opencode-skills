// Token guard: cap tool outputs at 10KB (head+tail), block obvious secret leaks in bash.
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
      const CAP = 10000; // audit rule: tool output <= ~8-10KB, >30KB is waste
      if (text.length > CAP) output.output = text.slice(0, 7000) + "\n[truncated by token-guard: " + text.length + " chars, middle dropped — re-run narrower: grep/head/tail/read slice]\n" + text.slice(-2500);
    } catch {}
  },
});

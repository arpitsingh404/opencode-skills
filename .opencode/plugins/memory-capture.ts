// Memory capture: append a one-line session note on idle (opt-in via OPENCODE_MEMORY=1).
import { appendFileSync, mkdirSync } from "node:fs";
export const MemoryCapture = async ({ directory }: any) => ({
  event: async ({ event }: any) => {
    try {
      if (process.env.OPENCODE_MEMORY !== "1") return;
      if (event?.type !== "session.idle") return;
      mkdirSync(directory + "/memory", { recursive: true });
      appendFileSync(directory + "/memory/sessions.log", new Date().toISOString() + " session idle\n");
    } catch {}
  },
});

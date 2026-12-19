import { createTool } from "@mastra/core/tools";
import { z } from "zod";
import type { Plugin } from "./mastra.js";

export const greetPlugin: Plugin = (options) => {
  const prefix = z.string().parse(options.prefix);
  return {
    greet: createTool({
      id: "greet",
      description: "Welcome someone by name.",
      inputSchema: z.object({ name: z.string() }),
      execute: async ({ name }) => `${prefix}, ${name}!`,
    }),
  };
};

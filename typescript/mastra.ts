import { Agent, type ToolsInput } from "@mastra/core/agent";
import type { AgentSpec, MagnumAgentAdapter } from "./declaration.js";

export type Plugin = (options: Record<string, unknown>) => ToolsInput | Promise<ToolsInput>;

export class MastraAdapter implements MagnumAgentAdapter<Agent, Plugin> {
  async build(spec: AgentSpec, plugins: ReadonlyMap<string, Plugin>) {
    const tools: ToolsInput = Object.create(null);
    for (const { plugin, options } of spec.tools ?? []) {
      const create = plugins.get(plugin)!;
      for (const [name, tool] of Object.entries(await create(options ?? {}))) {
        if (name in tools) throw new Error(`Duplicate tool: ${name}`);
        tools[name] = tool;
      }
    }
    return new Agent({
      id: spec.name,
      name: spec.name,
      instructions: spec.instructions,
      model: spec.model,
      tools,
    });
  }
}

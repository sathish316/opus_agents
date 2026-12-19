import { readFile } from "node:fs/promises";
import { Ajv } from "ajv";
import { parse } from "yaml";
import schema from "../magnum_agent_base/src/magnum_agent_base/agent.schema.json" with { type: "json" };

export interface AgentSpec {
  version: 1;
  name: string;
  instructions: string;
  model: string;
  tools?: { plugin: string; options?: Record<string, unknown> }[];
}

const validate = new Ajv().compile<AgentSpec>(schema);

export interface MagnumAgentAdapter<A, P> {
  build(spec: AgentSpec, plugins: ReadonlyMap<string, P>): Promise<A>;
}

export async function loadAgent<A, P>(
  path: string | URL,
  adapter: MagnumAgentAdapter<A, P>,
  plugins: ReadonlyMap<string, P>,
): Promise<A> {
  const spec: unknown = parse(await readFile(path, "utf8"));
  if (!validate(spec)) throw new Error(JSON.stringify(validate.errors));
  const seen = new Set<string>();
  for (const { plugin } of spec.tools ?? []) {
    if (seen.has(plugin)) throw new Error(`Duplicate plugin: ${plugin}`);
    if (!plugins.has(plugin)) throw new Error(`Unknown plugin: ${plugin}`);
    seen.add(plugin);
  }
  return adapter.build(spec, plugins);
}

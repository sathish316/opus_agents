import assert from "node:assert/strict";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { loadAgent } from "./declaration.js";
import { greetPlugin } from "./greet.js";
import { MastraAdapter } from "./mastra.js";

const sample = new URL("../examples/greeter.yaml", import.meta.url);
const plugins = new Map([["custom/greet", greetPlugin]]);

test("Mastra exposes the configured greeting", async () => {
  const agent = await loadAgent(sample, new MastraAdapter(), plugins);
  assert.equal(agent.name, "greeter");
  const { greet } = await agent.listTools();
  assert.ok("execute" in greet && greet.execute);
  assert.equal(await greet.execute({ name: "Ada" }, {} as never), "Hello, Ada!");
});

test("reject invalid declarations before installing plugins", async (t) => {
  const dir = await mkdtemp(join(tmpdir(), "magnum-"));
  t.after(() => rm(dir, { recursive: true }));
  const path = join(dir, "bad.yaml");
  for (const [extra, message] of [
    ["version2: 2", /additionalProperties/],
    ["  - plugin: custom/greet", /Duplicate plugin/],
    ["  - plugin: meta/missing", /Unknown plugin/],
  ] as const) {
    await writeFile(path, (await readFile(sample, "utf8")) + extra);
    await assert.rejects(loadAgent(path, new MastraAdapter(), plugins), message);
  }
});

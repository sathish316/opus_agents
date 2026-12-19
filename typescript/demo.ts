import { loadAgent } from "./declaration.js";
import { greetPlugin } from "./greet.js";
import { MastraAdapter } from "./mastra.js";

const agent = await loadAgent(
  new URL("../examples/greeter.yaml", import.meta.url),
  new MastraAdapter(),
  new Map([["custom/greet", greetPlugin]]),
);
console.log((await agent.generate(process.argv[2])).text);

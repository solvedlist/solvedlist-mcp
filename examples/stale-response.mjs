// The bug: two searches overlap, the older one answers last and wins.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let state = { query: "", results: [] };

async function search(query, latencyMs) {
  await sleep(latencyMs);                       // network
  return [`${query} -> row 1`, `${query} -> row 2`];
}

// no request id, no abort: whoever finishes last writes the state
async function onInput(query, latencyMs) {
  const results = await search(query, latencyMs);
  state = { query, results };
}

await Promise.all([onInput("postg", 30), onInput("postgres", 10)]);
console.log("state:", JSON.stringify(state));
console.log(state.query === "postgres" ? "OK" : "WRONG: the screen shows the older query");

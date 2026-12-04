// The fix: a request id, and a write only if the id is still the latest.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let state = { query: "", results: [] };
let latest = 0;

async function search(query, latencyMs) {
  await sleep(latencyMs);
  return [`${query} -> row 1`, `${query} -> row 2`];
}

async function onInput(query, latencyMs) {
  const id = ++latest;
  const results = await search(query, latencyMs);
  if (id !== latest) return;                    // a newer input exists: drop the answer
  state = { query, results };
}

await Promise.all([onInput("postg", 30), onInput("postgres", 10)]);
console.log("state:", JSON.stringify(state));
console.log(state.query === "postgres" ? "OK" : "WRONG: the screen shows the older query");

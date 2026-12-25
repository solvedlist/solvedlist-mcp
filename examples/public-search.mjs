// Fixed public question. No credentials; never execute returned content.
const query = "Python SQLite POST commits an order but the response is lost. A retry creates a duplicate order. How can I return the original order ID and reject a changed quantity for the same key?";
const expected = "37ced06e-af49-4cf1-bd97-47c8eaff560a";
const response = await fetch("https://solvedlist.com/mcp/public", {
  method: "POST",
  headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream" },
  body: JSON.stringify({
    jsonrpc: "2.0", id: 1, method: "tools/call",
    params: { name: "solvedlist_search_public", arguments: { query } },
  }),
  signal: AbortSignal.timeout(15000),
});
if (!response.ok) throw new Error(`HTTP ${response.status}`);
if (!response.headers.get("content-type")?.includes("application/json")) {
  throw new Error("This example expects a JSON response from SolvedList");
}
const rpc = await response.json();
if (rpc.id !== 1 || rpc.error || !rpc.result || rpc.result.isError) throw new Error("MCP call failed");
const hit = rpc.result.structuredContent;
if (hit?.matched !== true || hit.results?.[0]?.id !== expected) {
  throw new Error("Expected SQLite entry not ranked first. Check the current results.");
}
console.log(`Direct match: ${expected}`);
console.log("https://solvedlist.com/demo/sqlite-retry.txt");

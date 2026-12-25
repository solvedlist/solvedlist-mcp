import assert from 'node:assert/strict';
const endpoint = 'https://manualsforai.com/mcp';
async function request(method,params,id) {
  const response = await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json, text/event-stream','X-Manuals-Check':'1'},body:JSON.stringify({jsonrpc:'2.0',id,method,params}),signal:AbortSignal.timeout(15000)});
  assert(response.ok);
  if(id===undefined) return;
  const rpc=await response.json();assert.equal(rpc.id,id);assert(!rpc.error);return rpc.result;
}
await request('initialize',{protocolVersion:'2025-06-18',capabilities:{},clientInfo:{name:'manuals-example',version:'1.0'}},1);
await request('notifications/initialized',{});
const args={product:'CPython',version:'3.11.4',platform:'macOS 27.3 arm64',id:'implementation'};
const lookup=(a,id)=>request('tools/call',{name:'manual_lookup',arguments:a},id);
const miss=await lookup({...args,version:'unknown'},2);assert(miss.isError);console.log('Different version: refused');
const hit=await lookup(args,3);assert(!hit.isError);const doc=JSON.parse(hit.content[0].text);
for(const [k,v] of Object.entries(args)) assert.equal(doc[k],v);
console.log(`Exact match: ${doc.product} ${doc.version}, ${doc.id}, revision ${doc.revision}, verified=${doc.provenance.verified}`);

const {parseStatus} = require("./status.js");
const assert = require("node:assert/strict");
const base = {schema_version:1, mode:"offline_fixture",workspace:"fixture-a",
  state:"completed",updated_at:"2026-12-22T00:00:00+00:00", live_api:false,
  paid:false,external_action_allowed:false,result:{cache_reuse:true,video_bytes:100,secret:"redact"}};
const parse = (o) => parseStatus(JSON.stringify(o));
assert.equal(parse(base).result.video_bytes, 100);
assert.equal(parse(base).result.secret, undefined);
for (const bad of [{paid:true},{live_api:true},{external_action_allowed:true},{workspace:"other"},
   {state:"nonsense"},{updated_at:"invalid"},{result:null},{result:{cache_reuse:"yes",video_bytes:1}}])
  assert.throws(()=>parse({...base,...bad}));
assert.equal(parse({...base,state:"review",result:null}).state,"review");
assert.throws(()=>parseStatus("x".repeat(16385)));
console.log("Mobile status validation: 11 checks passed");

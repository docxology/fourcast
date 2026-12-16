import test from "node:test";
import assert from "node:assert/strict";
import {cueSummary,locate,restorePin,sceneMatch} from "../src/fourcast/static/handoff.mjs";
const list=["Opening","First","Second","Closing"].map((label,i)=>({
  label, id:i===2?"First":label, seconds:60, status:i===1?"done":"pending"
}));
const pin={scope:"one",index:2,elapsed:3500};

test("pending, wrap, duplicate scenes and temporary selection",()=>{
  assert.equal(cueSummary(list,0,null).detail,"Next pending 03");
  assert.equal(cueSummary(list,3,null).detail,"Earlier pending 01");
  assert.equal(cueSummary(list,1,pin).heading,"Pinned 03");
  assert.equal(cueSummary(list,1,pin).other,"First");
  assert.equal(cueSummary(list,1,pin).window,"00:02:00 – 00:03:00");
  assert.equal(cueSummary([list[0]],0,null).other,"No other pending cues");
  assert.equal(cueSummary([],0,null),null);
});

test("pins expire across launches or a status decision",()=>{
  assert.deepEqual(restorePin(pin,list,"one"),pin);
  for(const invalid of [{index:1},{index:4},{index:-1},{index:1.2},{scope:"two"},{elapsed:-1},{elapsed:Infinity}]){
    assert.equal(restorePin({...pin,...invalid},list,"one"),null);
  }
  assert.equal(restorePin(pin,list.map(r=>({...r,status:"deferred"})),"one"),null);
  assert.equal(restorePin(null,list,"one"),null);
});

test("locating run time respects elapsed boundaries even on long schedules",()=>{
  assert.deepEqual([-1,0,59,60,119,120,240,NaN].map(t=>locate(list,t)),[-1,0,0,1,1,2,-1,-1]);
  assert.equal(locate(Array(256).fill({seconds:86400}),256*86400-1),255);
});

test("only fresh observations report matches and Program takes precedence",()=>{
  const state={studio:true,preview:"First",program:"Opening"};
  const match=(s,fresh=true,found=true)=>sceneMatch(list[2],s,fresh,found);
  assert.equal(match(state)[1],"ready");
  assert.equal(match({...state,program:"First"})[1],"program");
  assert.equal(match(state,false)[1],"warn");
  assert.equal(match(state,true,false)[1],"warn");
  assert.equal(match({...state,studio:false})[0],"Studio off");
  assert.equal(match(null)[0],"Offline");
});

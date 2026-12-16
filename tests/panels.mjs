import {test} from "node:test";
import assert from "node:assert/strict";
import {panels,renderLag,layoutData,parseLayout,videoId,queueFrom,restorePlan,nextPending} from "../src/fourcast/static/panels.mjs";

test("back off on recent render misses, recover after ten seconds or a reset",()=>{
  const sample=(ms,render)=>[ms,{render}];
  const first=sample(0,320);
  assert.equal(renderLag([]),false);
  assert.equal(renderLag([first,sample(500,320)]),false);
  assert.equal(renderLag([first,sample(1200,321),sample(2400,322)]),true);
  assert.equal(renderLag([first,sample(1200,322),sample(11000,322)]),false);
  assert.equal(renderLag([first,sample(500,null),sample(1200,324)]),false);
  assert.equal(renderLag([first,sample(500,400),sample(1200,324)]),false);
  assert.equal(renderLag([first,sample(500,0),sample(1200,2)]),true);
});

function random(seed) {
  return limit=>{
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return Math.floor(seed/4294967296*limit);
  };
}

test("all 84 combinations of panel order, visibility and health round trip",()=>{
  let count=0;
  for (const a of panels) for (const b of panels) {
    if (a===b) continue;
    const order=[a,b,...panels.filter(k=>k!==a&&k!==b)];
    for(let mask=1;mask<8;mask++) for(const health of [true,false]) {
      const visible=order.filter((_,i)=>mask&(1<<i));
      const result=layoutData(order,visible,health);
      assert.deepEqual(parseLayout(JSON.parse(JSON.stringify(result))),result);
      assert.deepEqual(result.visible,visible);
      assert.deepEqual(result.order,order);
      count++;
    }
  }
  assert.equal(count,84);
});

test("seed 0xabc4 refuses 2048 malformed layouts and ignores extraneous queue fields",()=>{
  const rand=random(0xabc4);
  const invalid=[null,[],{},42,"record","frames",["scenePanel","scenePanel"],[false]];
  const valid=layoutData(panels,panels,true);
  for(let i=0;i<2048;i++){
    const field=["version","order","visible","health","keys","frames","notes"][rand(7)];
    const bad=invalid[rand(invalid.length)];
    assert.throws(()=>parseLayout({...valid,[field]:bad}));
    const data=queueFrom([{text:"Question "+i,pinned:true,notes:"private",answered:bad},null,{text:"two\nlines"}]);
    assert.deepEqual(data,[{text:"Question "+i,answered:false,pinned:true}]);
  }
  assert.equal(queueFrom(Array(101).fill({text:"x"})).length,100);
});

test("seed 0xdda4 exercises 2048 reloads and next-pending wraparounds",()=>{
  const rand=random(0xdda4);
  for(let i=0;i<2048;i++) {
    const list=Array.from({length:1+rand(64)},(_,j)=>({
      label:"Row "+j,id:String(rand(5)),seconds:60*(1+rand(1440)),
      status:["pending","done","deferred"][rand(3)]
    }));
    const current=rand(list.length);
    const saved={list,current,elapsed:12345,runningSince:45000,expanded:false};
    assert.deepEqual(restorePlan(saved),saved);
    const pending=list.map((x,i)=>x.status==="pending"?i:-1).filter(n=>n!==-1);
    const index=nextPending(list,current);
    assert.equal(index,pending.find(n=>n>current)??pending[0]??-1);
    assert.equal(restorePlan({...saved,current:list.length}),null);
    list[current].seconds=[-1,0,30,null,86460,Infinity][rand(6)];
    assert.equal(restorePlan(saved),null);
  }
});

test("a video reference retains the ID alone and questions remain single lines",()=>{
  const id="aBc01De_2-3";
  for (const text of [id,"https://youtu.be/"+id+"?t=10","https://www.youtube.com/live/"+id,
    "https://youtube.com/watch?list=xyz&v="+id]) assert.equal(videoId(text),id);
  for(const text of [undefined,"","x\nx","https://example.com/watch?v="+id,id+"123","javascript:alert(1)"])
    assert.equal(videoId(text),"");
  assert.deepEqual(queueFrom([{text:"x\u2028y"},{text:"\u0085"},{text:"a".repeat(401)},{text:"\ud800"}]),[]);
});

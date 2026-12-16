import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync,readdirSync} from "node:fs";
import {bind, chapters, portable, timestamp, validate} from "../src/fourcast/static/bundles.mjs";

const load = name => JSON.parse(readFileSync(
  new URL("../src/fourcast/static/examples/"+name+".json", import.meta.url), "utf8"));
const example = load("interview");
const catalog = new Map(["Opening","Discussion","Slides","Holding","Closing","Solar title","Solar wind","Gateway","Solar standby",
  "NOAA · Solar title","NOAA · Current wind","NOAA · Gateway","NOAA · Discussion"].map(s=>[s,s]));

for (const file of readdirSync(new URL("../src/fourcast/static/examples/",import.meta.url)).filter(f=>f.endsWith(".json"))) {
  const name=file.slice(0,-5);
  test("bundled "+name+" imports, binds and round trips",()=>{
    const data=validate(load(name));
    const plan=bind(data,catalog,catalog);
    const copy=portable(data.title,plan);
    const roles=new Map(copy.segments.map((s,i)=>[s.role,plan[i].id]));
    assert.deepEqual(bind(copy,roles,catalog),plan);
    if (name==="synthobs" || name==="synthobs-current") assert.equal(plan.reduce((n,row)=>n+row.seconds,0),1080);
    if (name==="review") assert.equal(plan.reduce((n,row)=>n+row.seconds,0),4800);
  });
}

test("reject inactive scene bindings",()=>{
  assert.throws(()=>bind(example,new Map(),catalog));
  assert.throws(()=>bind(example,catalog,new Map()));
});

test("schema excludes actions and unbounded input",()=>{
  const row=example.segments[0];
  for (const invalid of [null,{}, {...example,output:"stream"}, {...example,version:2},
    {...example,segments:[]},{...example,segments:Array(257).fill(row)},
    ...[{role:""},{role:"a\nb"},{url:"site"},{minutes:0},{minutes:1.5},{minutes:1441},
        {minutes:true},{label:"x".repeat(81)}].map(fields=>({...example,segments:[{...row,...fields}]}))]) {
    assert.throws(()=>validate(invalid));
  }
});

test("portable export strips local fields but preserves repeated roles",()=>{
  const rows=["local-uuid","other","local-uuid"].map(id=>({id,label:"Topic",seconds:120,notes:"private"}));
  const copy=portable("Event",rows);
  assert.deepEqual(copy.segments.map(s=>s.role),["Shot 1","Shot 2","Shot 1"]);
  assert.doesNotMatch(JSON.stringify(copy),/local-uuid|private/);
});

test("draft chapter text excludes private notes",()=>{
  assert.equal(timestamp(3723),"01:02:03");
  assert.equal(chapters([{kind:"note",text:"secret",seconds:0},
    {kind:"chapter",text:"Topic",seconds:100}]),"00:01:40 Topic");
});

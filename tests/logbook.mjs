import {test} from "node:test";
import assert from "node:assert/strict";
import {timestamp} from "../src/fourcast/static/bundles.mjs";
import {
  emptyRun, elapsedSeconds, toggleClock, restoreWorkspace,
  parseMarkTime, checkedEntry, chapterText
} from "../src/fourcast/static/logbook.mjs";

const chapter=(seconds,text="Chapter")=>({kind:"chapter",text,seconds});
const note=(seconds,text="Private")=>({kind:"note",text,seconds});
const save=run=>JSON.stringify({title:"Show",run});
function random(seed) {
  return n=>{
    seed=(Math.imul(1664525,seed)+1013904223)>>>0;
    return Math.floor((seed/4294967296)*n);
  };
}

test("clock preserves pauses across reload and reads original v1 sessions",()=>{
  const v1={start:5000,entries:[chapter(0),note(1)]};
  const {run}=restoreWorkspace(save(v1));
  assert.deepEqual(run,{...v1,pausedAt:null,pauseMs:0});
  assert.equal(elapsedSeconds(run,7100),2);
  toggleClock(run,7550);
  assert.equal(elapsedSeconds(run,10000),2);
  const revived=restoreWorkspace(save(run)).run;
  toggleClock(revived,20100);
  assert.equal(elapsedSeconds(revived,20550),3);
  assert.equal(revived.start,v1.start);
  assert.deepEqual(revived.entries,v1.entries);
});

test("invalid persisted clocks and malformed entries fail before painting",()=>{
  const run={start:20,entries:[]};
  const bad=[{},null,{start:null,entries:[chapter(1)]},
    {...run,start:"2"},{...run,pauseMs:-1},{...run,pausedAt:19},
    {...run,pausedAt:21,pauseMs:2},{...run,entries:{}},
    ...[note(-1),chapter("5"),chapter(0,"  "),note(1,"a\nb"),
      {kind:"other",text:"test",seconds:0}].map(entry=>({...run,entries:[entry]})),
    {...run,entries:[chapter(1),note(1),chapter(1)]}];
  for (const record of bad) assert.throws(()=>restoreWorkspace(save(record)));
  for (const raw of ["", "null", "{", "[]"]) assert.throws(()=>restoreWorkspace(raw));
  assert.deepEqual(restoreWorkspace(save(emptyRun())).run,emptyRun());
});

test("edits and removal undo retain the original when a chapter conflicts",()=>{
  const entries=[chapter(5),note(5),chapter(6)];
  assert.throws(()=>checkedEntry(entries,chapter(5),entries[2]));
  assert.equal(checkedEntry(entries,chapter(5,"Updated"),entries[0]).text,"Updated");
  assert.equal(checkedEntry(entries,note(5)).kind,"note");
  const removed=entries.splice(0,1)[0];
  entries.push(checkedEntry(entries,chapter(5,"Replacement")));
  assert.throws(()=>checkedEntry(entries,removed));
  assert.equal(entries[2].text,"Replacement");
});

test("offset preview sorts only chapters, rejects negatives and preserves local marks",()=>{
  const rows=[note(0),chapter(3601,"Third"),chapter(10,"First"),note(50),chapter(50,"Second")];
  const before=structuredClone(rows);
  assert.equal(chapterText(rows,"-10"),"00:00:00 First\n00:00:40 Second\n00:59:51 Third");
  assert.match(chapterText(rows,"+1"),/^00:00:11 First/);
  assert.throws(()=>chapterText(rows,"-11"));
  for (const offset of ["", "1.0", "+", "1e2", "0x10", "9007199254740991"]) {
    assert.throws(()=>chapterText(rows,offset));
  }
  assert.throws(()=>chapterText([chapter(1),chapter(1)]));
  assert.deepEqual(rows,before);
  assert.equal(chapterText([note(100)],"-1000"),"");
});

test("timestamp parsing rejects malformed or impossible times",()=>{
  assert.equal(parseMarkTime("5:08"),308);
  assert.equal(parseMarkTime("100:00:00"),360000);
  for (const value of ["00:60","1:60:00","123:00","1:5","1:04:1.5","-1:20",
      "0x1:05:05","1e2:01:00","1:04:00\nextra","999999999999999:01:01"]) {
    assert.throws(()=>parseMarkTime(value));
  }
});

test("seed 0xf04ca57 checks 4096 time round trips and 4096 clock steps",()=>{
  const rand=random(0xf04ca57);
  let run=emptyRun(), now=100000, activeMs=0, running=true;
  toggleClock(run,now);
  for (let i=0;i<4096;i++) {
    const t=rand(1000000000);
    assert.equal(parseMarkTime(timestamp(t)),t);
    const delta=rand(5000);
    now+=delta;
    if (running) activeMs+=delta;
    if (!rand(4)) {toggleClock(run,now);running=!running;}
    if (!rand(8)) run=restoreWorkspace(save(run)).run;
    assert.equal(elapsedSeconds(run,now),Math.floor(activeMs/1000));
  }
});

test("seed 0x51a7 checks 1024 mixed logs with correction, collision and privacy cases",()=>{
  const rand=random(0x51a7);
  for (let i=0;i<1024;i++) {
    const rows=[], times=[];
    for (let j=rand(24)+1;j>0;j--) {
      const t=rand(120);
      if (rand(3)) {
        rows.push(chapter(t,String(t)));
        times.push(t);
      } else rows.push(note(t));
    }
    const offset=rand(101)-50;
    const before=JSON.stringify(rows);
    if (new Set(times).size!==times.length || times.some(t=>t+offset<0)) {
      assert.throws(()=>chapterText(rows,String(offset)));
    } else {
      const result=chapterText(rows,String(offset));
      const expected=times.sort((a,b)=>a-b).map(t=>timestamp(t+offset)+" "+t).join("\n");
      assert.equal(result,expected);
      assert.doesNotMatch(result,/Private/);
    }
    assert.equal(JSON.stringify(rows),before);
  }
});

import test from "node:test";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFiles,validateLesson} from "../src/fourcast/static/media.mjs";

const digest="d".repeat(64), rows=[{seconds:60},{seconds:60}];
const blobs={"poster.jpg":Buffer.from("ffd8ff","hex"),"lesson.mp4":"0000ftyp","captions.srt":"Hello",
             "captions.vtt":"WEBVTT\n","transcript.txt":"Hello"};
const m={version:1, title:"Wind",bundle:"demo",agenda_sha256:digest,segment:2,duration_ms:5000,
  chapters:[{start_ms:0,title:"Prologue"}], credits:["Demo"], rights:"Test",
  sha256:Object.fromEntries(Object.entries(blobs).map(([k,v])=>[k,createHash("sha256").update(v).digest("hex")]))};
test("exact cue, agenda, bounded timings and no unknown fields",()=>{
  assert.equal(validateLesson(m,digest,rows).segment,2);
  for(const invalid of [{segment:false},{version:2},{segment:3},{duration_ms:61000},{duration_ms:-1},
      {agenda_sha256:"e".repeat(64)},{chapters:[]},{chapters:[...m.chapters,...m.chapters]},{url:"file:///"},
      {bundle:"../x"},{sha256:[]},{credits:null}]) {
    assert.throws(()=>validateLesson({...m,...invalid},digest,rows));
  }
});
test("verify all five payload hashes and refuse duplicates or missing files",async()=>{
  const files=Object.entries({...blobs,"lesson.json":JSON.stringify(m)}).map(([name,b])=>new File([b],name));
  assert.equal((await readFiles(files,digest,rows)).m.title,m.title);
  await assert.rejects(readFiles(files.slice(1),digest,rows));
  await assert.rejects(readFiles([...files,files[0]],digest,rows));
  for(let i=0;i<files.length-1;i++)
    await assert.rejects(readFiles(files.with(i,new File(["bad"],files[i].name)),digest,rows));
});

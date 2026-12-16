import test from "node:test";
import assert from "node:assert/strict";
import {windowPeaks} from "../src/fourcast/static/levels.mjs";

test("independent maxima ignore old, future and previous-pass samples",()=>{
  const points=[[0,0,0],[2000,-2,-3],[2250,-3,-6],[2900,-8,-2],[11000,0,0]];
  assert.deepEqual(windowPeaks(points,-1,10000),{input:-2,post:-2});
  assert.deepEqual(windowPeaks(points,2000,10000),{input:-3,post:-2});
  assert.equal(windowPeaks(points,2900,10000),null);
});
test("zero dBFS, a muted return and no samples are distinct",()=>{
  assert.deepEqual(windowPeaks([[30,0,null]],0,50),{input:0,post:null});
  assert.deepEqual(windowPeaks([[30,null,null]],0,50),{input:null,post:null});
  assert.equal(windowPeaks([],0,50),null);
});

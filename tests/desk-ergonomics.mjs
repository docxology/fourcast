import {test} from "node:test";
import assert from "node:assert/strict";
import {nextPending} from "../src/fourcast/static/panels.mjs";

test("browsing pending segments wraps both ways and leaves every status intact",()=>{
  const rows=["done","pending","deferred","pending","done"].map(status=>Object.freeze({status}));
  assert.deepEqual(rows.map((_,i)=>nextPending(rows,i,-1)), [3,3,1,1,3]);
  assert.deepEqual(rows.map((_,i)=>nextPending(rows,i,1)), [1,3,3,1,1]);
  assert.equal(nextPending([],0,-1),-1);
  assert.equal(nextPending([{status:"deferred"},{status:"done"}],1,-1),-1);
  assert.equal(nextPending([{}, {status:"deferred"}],0,-1),0);
});

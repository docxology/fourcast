import assert from "node:assert/strict";
import {test} from "node:test";
import {
  MAX_BYTES, bind, chapters, parseBundle, portable, timestamp, validLabel, validate
} from "../src/fourcast/static/bundles.mjs";

// A small deterministic generator keeps the action sequence repeatable across runtimes.
function generator(seed) {
  let state = seed >>> 0;
  return limit => {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return Math.floor((state / 2**32) * limit);
  };
}

test("strict UTF-8 decoding, row bounds and UTF-16 label limits", () => {
  const bundle = {version:1,title:"  🎥  ",segments:[{role:" A ", label:" Opening ", minutes:1}]};
  const normalized = {version:1,title:"🎥",segments:[{role:"A", label:"Opening", minutes:1}]};
  const bytes = new TextEncoder().encode("\ufeff" + JSON.stringify(bundle));
  const full = new Uint8Array(MAX_BYTES).fill(32);
  full.set(bytes);
  assert.deepEqual(parseBundle(bytes.buffer), normalized);
  assert.deepEqual(parseBundle(full), normalized);
  assert.throws(() => parseBundle(new Uint8Array(MAX_BYTES+1)), /128 KiB/);
  const malformed = bytes.slice();
  malformed[malformed.indexOf(0xf0)] = 0xff;
  assert.throws(() => parseBundle(malformed), /UTF-8/);
  assert.throws(() => parseBundle(bytes.slice(0,-1)), SyntaxError);
  assert.throws(() => validate({...bundle,segments:new Array(1)}));
  for (const length of [0,257]) {
    assert.throws(() => validate({...bundle,segments:Array(length).fill(bundle.segments[0])}));
  }
  assert.equal(validLabel("🎥".repeat(40)), "🎥".repeat(40));
  for (const title of ["\ufeff", "a\u2028b", "a\u2029b", "a\u0085b", "\ud800", "\udfff", "🎥".repeat(41)]) {
    assert.throws(() => validLabel(title));
  }
});

test("portable exports reject incomplete scene IDs and invalid stored durations", () => {
  const row = {id:"A",label:"Opening",seconds:60};
  for (const id of [null, undefined, true, [], 2, "", " "]) {
    assert.throws(() => portable("Demo", [{...row,id}]));
  }
  for (const seconds of [null, "60", 59, 86460, NaN, Infinity, 2.5]) {
    assert.throws(() => portable("Demo", [{...row,seconds}]));
  }
});

test("seed 0x4f4253 · 512 schedules retain order and duration across export, parse and bind", () => {
  const random = generator(0x4f4253);
  const labels = ["Studio", "質疑応答", "Résumé", "🎥", "ضيف", "Break"];
  const encoder = new TextEncoder();
  for (let sample=0; sample<512; ++sample) {
    const length = [1,255,256][sample] ?? 1 + random(40);
    const rows = Array.from({length}, () => ({
      id:"Local-" + random(12),
      label:labels[random(labels.length)],
      seconds:60 * (sample===2 ? 1440 : 1 + random(1440)),
      note:"Local-note",
      status:"deferred"
    }));
    const before = JSON.stringify(rows);
    const plan = portable("Demo",rows);
    const serialized = JSON.stringify(plan,null,2);
    assert.doesNotMatch(serialized,/Local-|deferred/);
    const imported = parseBundle(encoder.encode(serialized).buffer);
    const roles = new Map(imported.segments.map(({role},i) => [role,rows[i].id]));
    const catalog = new Map(rows.map(({id}) => [id,"Scene " + id]));
    assert.equal(roles.size, catalog.size);
    const bound = bind(imported,roles,catalog);
    assert.deepEqual(bound,rows.map(({id,label,seconds}) => ({id,label,seconds})));
    assert.deepEqual(portable(imported.title,bound),plan);
    assert.equal(JSON.stringify(rows),before);
    let elapsed = 0;
    for (const {seconds} of bound) {
      const [hours,minutes,rest] = timestamp(elapsed).split(":").map(Number);
      assert.equal(hours*3600 + minutes*60 + rest,elapsed);
      elapsed += seconds;
    }
    if (sample===2) assert.equal(timestamp(elapsed),"6144:00:00");
  }
});

test("seed 0x4348 · 1024 log entries retain chapter boundaries and exclude notes", () => {
  const random = generator(0x4348);
  const separators = ["\n","\r\n","\u2029","\u0085","\u2028"];
  const events = [];
  const expected = [];
  for (let i=0; i<1024; ++i) {
    const seconds = i * 369;
    if (random(2)) {
      events.push({kind:"note",text:"Only in log",seconds});
    } else {
      const separator = separators[random(separators.length)];
      events.push({kind:"chapter",text:"Cue"+separator+i,seconds});
      expected.push(timestamp(seconds)+" Cue "+i);
    }
  }
  assert.deepEqual(chapters(events).split("\n"),expected);
  for (const seconds of [-1,1.5,NaN,"60",Infinity,Number.MAX_SAFE_INTEGER+1]) {
    assert.throws(() => timestamp(seconds));
  }
});

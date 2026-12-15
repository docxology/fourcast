// All times in entries and exports are local run seconds. Only the clock uses milliseconds.
import {chapters, validLabel} from "./bundles.mjs";

const whole = value => Number.isSafeInteger(value) && value >= 0;
export const emptyRun = () => ({start:null, entries:[], pausedAt:null, pauseMs:0});

export function elapsedSeconds(run, now=Date.now()) {
  if (run?.start == null) return 0;
  return Math.max(0, Math.floor(((run.pausedAt ?? now) - run.start - run.pauseMs) / 1000));
}

export function toggleClock(run, now=Date.now()) {
  if (run.start == null) run.start = now;
  else if (run.pausedAt == null) run.pausedAt = Math.max(now, run.start + run.pauseMs);
  else {
    run.pauseMs += Math.max(0, now - run.pausedAt);
    run.pausedAt = null;
  }
}

function cleanEntry({kind,seconds,text}) {
  if (!["chapter","note"].includes(kind) || !whole(seconds)) throw Error("Invalid run mark.");
  return {kind,seconds,text:validLabel(text,300)};
}

// Validate storage independently from the UI and keep v1 logs readable.
export function restoreWorkspace(raw) {
  const {title,run} = JSON.parse(raw);
  const {start,entries,pausedAt=null,pauseMs=0} = run;
  if (!Array.isArray(entries) || !whole(pauseMs) ||
      (start == null ? start !== null || entries.length || pauseMs || pausedAt != null :
        !whole(start) || !whole(start+pauseMs) ||
        (pausedAt !== null && (!whole(pausedAt) || pausedAt < start+pauseMs)))) {
    throw Error("Invalid run clock.");
  }
  const cleaned = entries.map(cleanEntry);
  const marks = cleaned.filter(entry=>entry.kind==="chapter");
  if (new Set(marks.map(entry=>entry.seconds)).size !== marks.length) {
    throw Error("Duplicate chapter times.");
  }
  return {title:validLabel(title,80),run:{start,entries:cleaned,pausedAt,pauseMs}};
}

export function parseMarkTime(value) {
  const match = /^(?:(\d+):)?([0-5]?\d):([0-5]\d)$/.exec(value.trim());
  if (!match) throw Error("Enter a run time as HH:MM:SS or MM:SS.");
  const seconds = Number(match[1] || 0)*3600 + Number(match[2])*60 + Number(match[3]);
  if (!whole(seconds)) throw Error("Time is too large.");
  return seconds;
}

export function checkedEntry(entries, candidate, replacing=null) {
  const entry = cleanEntry(candidate);
  if (entry.kind==="chapter" && entries.some(e=>e!==replacing && e.kind==="chapter" && e.seconds===entry.seconds)) {
    throw Error("A chapter already exists at this second.");
  }
  return entry;
}

// Offsets only apply to this derivative. Keep the original marks and note order untouched.
export function chapterText(entries, offset="0") {
  const shift = Number(offset);
  if (!/^[+-]?\d+$/.test(offset.trim()) || !Number.isSafeInteger(shift)) {
    throw Error("Use a whole number of seconds for the offset.");
  }
  const rows = entries.filter(entry=>entry.kind==="chapter").map(cleanEntry)
    .map(entry=>({...entry,seconds:entry.seconds+shift})).sort((a,b)=>a.seconds-b.seconds);
  for (const [i,row] of rows.entries()) {
    if (row.seconds<0) throw Error("A chapter would start before the recording. Adjust the offset or edit the timestamp.");
    if (!whole(row.seconds)) throw Error("Offset is too large.");
    if (row.seconds===rows[i-1]?.seconds) throw Error("Two chapters share a timestamp.");
  }
  return chapters(rows);
}

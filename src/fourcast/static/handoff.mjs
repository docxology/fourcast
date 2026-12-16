import {nextPending} from "./panels.mjs";
import {timestamp} from "./bundles.mjs";

// The schedule is a sequence of half-open intervals. Status never moves a boundary.
export function locate(list, seconds) {
  if (!Number.isSafeInteger(seconds) || seconds<0) return -1;
  for (const [i,row] of list.entries()) {
    if (seconds < row.seconds) return i;
    seconds-=row.seconds;
  }
  return -1;
}

export function pending(row) {
  return !!row && (!row.status || row.status==="pending");
}

export function restorePin(pin, list, scope) {
  if (!scope || pin?.scope!==scope || !Number.isInteger(pin.index) ||
      !pending(list[pin.index]) || !Number.isSafeInteger(pin.elapsed) || pin.elapsed<0) return null;
  return {index:pin.index,elapsed:pin.elapsed,scope};
}

export function cueSummary(list, current, pin) {
  const i=pin?.index ?? current, row=list[i];
  if (!row) return null;
  const away=i!==current;
  const j=away ? current : nextPending(list,i);
  const start=list.slice(0,i).reduce((n,r)=>n+r.seconds,0);
  const number=k=>String(k+1).padStart(2,"0");
  const other=j<0 || j===i ? null : list[j];
  return {
    row, away, number:number(i),
    heading:(pin?"Pinned ":"Selected ")+number(i),
    window:timestamp(start)+" – "+timestamp(start+row.seconds),
    detail:!other ? "Rundown" : (away?"Selected ":j<i?"Earlier pending ":"Next pending ")+number(j),
    other:other?.label ?? "No other pending cues"
  };
}

// A tally describes the scene identifier only. No cached image proves the title.
export function sceneMatch(row,state,observed,exists,remind=true) {
  if (!state) return ["Offline",""];
  if (!observed) return ["Recheck state","warn"];
  if (!exists) return ["Missing scene","warn"];
  if (state.program===row.id) return [remind?"On Program · check title":"On Program","program"];
  if (!state.studio) return ["Studio off",""];
  if (state.preview===row.id) return [remind?"In Preview · check title":"In Preview","ready"];
  return ["Not cued",""];
}

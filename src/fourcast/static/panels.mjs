import {validLabel} from "./bundles.mjs";

// Only a recent increase counts. OBS reports cumulative missed frames, and
// the counter can reset when reconnecting or switching video settings.
export function renderLag(samples) {
  if (samples.length<2) return false;
  const [end,{render:latest}]=samples.at(-1);
  if (!Number.isSafeInteger(latest) || latest<0) return false;
  let after=latest;
  for (let i=samples.length-2;i>=0;i--) {
    const [at,{render}]=samples[i];
    if (end-at>10000 || !Number.isSafeInteger(render) || render<0 || render>after) break;
    if (latest-render>=2) return true;
    after=render;
  }
  return false;
}

// Pure data contracts. A layout file cannot change output, snapshot or shortcut permissions.
export const panels = ["scenePanel","sourcePanel","mixerPanel"];
export const presets = {
  Studio: [...panels],
  Interview: ["mixerPanel","scenePanel"],
  Presentation: ["scenePanel","sourcePanel"]
};
export function layoutData(order, visible, health) {
  const isPanel = name => panels.includes(name);
  if (!Array.isArray(order) || order.length !== panels.length ||
      new Set(order).size !== panels.length || !order.every(isPanel) ||
      !Array.isArray(visible) || !visible.length || !visible.every(isPanel) ||
      new Set(visible).size !== visible.length || typeof health !== "boolean")
    throw Error("Select at least one panel and use each panel once.");
  return {version:1, order:[...order], visible:order.filter(k=>visible.includes(k)), health};
}
export function parseLayout(data) {
  if (data?.version !== 1 || Object.keys(data).sort().join(",") !== "health,order,version,visible")
    throw Error("Use a FourCast layout file.");
  return layoutData(data.order,data.visible,data.health);
}

export function videoId(value) {
  if (typeof value!=="string") return "";
  const text=value.trim();
  const valid = id => typeof id==="string" && /^[A-Za-z0-9_-]{11}$/.test(id);
  if (valid(text)) return text;
  let url;
  try { url = new URL(text); } catch { return ""; }
  if (url.protocol !== "https:" || url.username || url.password || url.port) return "";
  const pieces = url.pathname.split("/").filter(Boolean);
  let id;
  if (url.hostname==="youtu.be" && pieces.length===1) id=pieces[0];
  if (["youtube.com","www.youtube.com","m.youtube.com"].includes(url.hostname)) {
    if (url.pathname==="/watch") id=url.searchParams.get("v");
    if (["live","embed"].includes(pieces[0]) && pieces.length===2) id=pieces[1];
  }
  return valid(id) ? id : "";
}
export function questionText(value) {
  try { return validLabel(value,400); }
  catch { return ""; }
}
export function queueFrom(data) {
  if (!Array.isArray(data)) return [];
  return data.slice(0,100).flatMap(q=>{
    const text=questionText(q?.text);
    return text ? [{text,answered:q.answered===true,pinned:q.pinned===true}] : [];
  });
}

export function restorePlan(data) {
  if (!data || !Array.isArray(data.list) || !data.list.length || data.list.length>256 ||
      !Number.isInteger(data.current) || !data.list[data.current]) return null;
  const list=[];
  for (const row of data.list) {
    if (typeof row?.id!=="string" || !row.id || !questionText(row.label) || row.label.length>80 ||
        !Number.isInteger(row.seconds) || row.seconds%60 || row.seconds<60 || row.seconds>86400) return null;
    list.push({id:row.id,label:row.label,seconds:row.seconds,
      status:["done","deferred"].includes(row.status)?row.status:"pending"});
  }
  const elapsed=Number.isFinite(data.elapsed) && data.elapsed>=0 && data.elapsed<=Number.MAX_SAFE_INTEGER ? data.elapsed : 0;
  const runningSince=Number.isSafeInteger(data.runningSince) && data.runningSince>0 ? data.runningSince : null;
  return {list,current:data.current,expanded:data.expanded!==false,elapsed,runningSince};
}
export function nextPending(list,index,direction=1) {
  for(let step=1;step<=list.length;step++){
    const i=(index+direction*step+list.length)%list.length;
    if (!["deferred","done"].includes(list[i].status)) return i;
  }
  return -1;
}

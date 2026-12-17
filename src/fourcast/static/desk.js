import {lessonDeck} from "./media.mjs";
import {tools} from "./tools.js";
import {storage,saved} from "./session.js";
import {panels,renderLag} from "./panels.mjs";
import {mixer} from "./mixer.js";
import {editCrop} from "./crop.js";
import {rundown} from "./rundown.js";
import {icon} from "./icons.js";

const $ = id => document.getElementById(id);
const all = selector => document.querySelectorAll(selector);
const el = (tag, text = "", cls = "") => {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  return node;
};
function button(text, fn, cls = "") {
  const node = el("button", text, cls);
  node.onclick = fn;
  return node;
}
function symbol(name, label, fn) {
  const node = button("", fn, "icon");
  node.title = label;
  node.setAttribute("aria-label", label);
  node.append(icon(name));
  return node;
}
all("[data-icon]").forEach(node => node.prepend(icon(node.dataset.icon)));

const reviewKey="unconfirmedCommand";
const previousKey = storage.getItem("desk");
const key = location.hash.slice(1) || previousKey;
// Reusing a port can restore the tab store from a different launcher.
// Retain a pending review on reload, but never compare two separate shows.
if (key !== previousKey) {
  for (const item of [reviewKey, "launchPending", "launchConsumed"]) storage.removeItem(item);
}
if (key !== previousKey || !storage.getItem("pinScope")) storage.setItem("pinScope",crypto.randomUUID());
history.replaceState(null, "", "/");
if (key) storage.setItem("desk", key);
const prefs = {scenePanel: true, sourcePanel: true, mixerPanel: true, health: true, frames: true, keys: false};
prefs.order = [...panels];
const preferences = saved("preferences");
for (const k of ["frames","keys"]) if(typeof preferences?.[k]==="boolean") prefs[k]=preferences[k];
let state, busy = false, revision = 0, seen = 0, polling = false, toastTimer;
let rendered = {}, historyPoints = [];
const monitors = ["preview", "program"];
const outputNames = {stream:"Stream", record:"Recording", camera:"Virtual camera", replay:"Replay buffer"};
const names = () => new Map(state.scenes.map(scene => [scene.id, scene.name]));
const fresh = () => performance.now()-seen <= 4500 && !document.hidden;
// Retain only a human-readable observation. Never persist a replayable
// request, ticket or guard. An interrupted reload can outlive the fetch.
let review=saved(reviewKey);
const awaitingLesson = () => !!state?.media && $("lessonDeck").hidden;
const writable = () => !!state && !awaitingLesson() && state.mode !== "monitor" && !state.lock && !review && !busy && fresh();
const fixed = (n, d = 1) => Number.isFinite(n) ? n.toFixed(d) : "—";
const clock = n => [Math.floor(n/3600000), Math.floor(n/60000)%60, Math.floor(n/1000)%60]
  .map(value => String(value).padStart(2,"0")).join(":");

async function request(path, data = {}) {
  const response = await fetch("/" + path, {
    method: "POST", headers: {"Content-Type":"application/json", "X-Desk-Key":key || ""},
    body: JSON.stringify(data), signal: AbortSignal.timeout(path === "action" ? 15000 : 9000),
    cache: "no-store", redirect: "error"
  });
  const result = await response.json();
  if (!response.ok) throw Object.assign(new Error(result.error), {status:response.status});
  return result;
}
function toast(text) {
  clearTimeout(toastTimer);
  $("toast").textContent = text;
  $("toast").hidden = false;
  toastTimer = setTimeout(() => $("toast").hidden = true, 3500);
}
function dialog(title, wide = false) {
  outputPrompt = null;
  $("dialog").dataset.local = String(["Run log","Edit rundown","Stream bundles","Bind scenes","Rundown progress","YouTube chat","Action history","Remove question?"].includes(title));
  $("dialogTitle").textContent = title;
  $("body").replaceChildren();
  $("dialog").classList.toggle("wide", wide);
  if (!$("dialog").open) $("dialog").showModal();
  return $("body");
}
function close() { $("dialog").close(); }
$("close").onclick = close;
$("dialog").onclose = () => { if (!$("dialog").open) $("body").replaceChildren(); };
let frameGuard, lastTake = -Infinity, outputPrompt = null, healthSamples = [];
const audio = mixer({$, el, button, act, request, fresh, current:()=>state, prefs, dialog, fixed});
const media=lessonDeck({$,el,button,dialog,close,toast,act,current:()=>state,
  choose:i=>showPlan.choose(i), writable,
  async read(name) {
    const r=await fetch("/lesson",{method:"POST",redirect:"error",cache:"no-store",
      headers:{"Content-Type":"application/json","X-Desk-Key":key||""},
      body:JSON.stringify({name}),signal:AbortSignal.timeout(30000)});
    if (!r.ok) throw Error("Check the lesson folder and relaunch.");
    return r.blob();
  }});
const showPlan = rundown({media,$, el, button, dialog, close, toast, request, replaceAudience:()=>deskTools.newEpisode(), cue:(id,index) => act("cue", {scene:id},state?.guard,index)});
const deskTools=tools({$,el,button,dialog,close,toast,plan:showPlan,prefs,layout,current:()=>state});
$("paperDesk").onclick=()=>{
  if (state?.reviewKey && !review && !busy && fresh() && !state.lock)
    window.open("/review-stage#"+state.reviewKey,"_blank","noopener,noreferrer");
};
const capturedAt={preview:0,program:0};
const isRecent=(time,age)=>performance.now()-time<age;
const hasPicture=()=>state && frameGuard===state.guard && isRecent(capturedAt.preview,5500);
function scenePair() {
  const scenes=names();
  return "Program · "+(scenes.get(state.program)||"unknown")+"     /     Preview · "+
    (state.studio?scenes.get(state.preview)||"unknown":"Studio off");
}
function showReview() {
  $("review").hidden=!review;
  if (!review) return;
  const ready=state && !busy && fresh();
  const rehearsal=state?.mode==="rehearsal";
  const update=(id,value)=>{ if ($(id).textContent!==value) $(id).textContent=value; };
  update("reviewHeading","Unconfirmed "+(typeof review.title==="string"?review.title:"command")+" · Controls paused");
  update("reviewBefore",typeof review.before==="string"?"Before  /  "+review.before:"");
  update("reviewNow",ready?"Now  /  "+scenePair():"Waiting for a fresh observation…");
  update("reviewAdvice",review.take?
    "Check both pictures in "+(rehearsal?"the simulator":"OBS")+". A second take could undo the first.":
    "Verify the affected controls in "+(rehearsal?"the simulator.":"OBS. Use OBS directly for urgent changes."));
  update("reviewChecked",rehearsal?"I checked the simulator":"I checked OBS");
  $("reviewChecked").disabled=!ready;
}
$("reviewChecked").onclick=()=>{
  if (!review || !state || !fresh() || busy) return;
  review=null;
  storage.removeItem(reviewKey);
  controls();
  toast("Review complete. No command repeated.");
};
function controls() {
  $("paperDesk").disabled=!state?.reviewKey || !!review || !!busy || !fresh() || !!state.lock;
  const enabled = writable();
  showReview();
  showPlan.update(state,enabled,!!state && fresh() && !busy);
  media.update(state,fresh() && !review);
  $("checkShow").disabled = !state;
  updatePreflight();
  $("framesInfo").disabled = !state;
  $("rundownButton").setAttribute("aria-label","Toggle rundown");
  $("studio").disabled = !enabled || state.reconnecting || Object.keys(outputNames).some(k => state[k] !== false);
  $("studio").title = $("studio").disabled ? "Change Studio Mode in OBS when any output is active or unknown" : "Toggle Studio Mode";
  $("cut").disabled = $("fade").disabled = !enabled || !state.studio || state.preview === state.program ||
    (prefs.frames && !hasPicture()) || performance.now() - lastTake < 850;
  const reason=review?"Check the unconfirmed command":!state?"Waiting for OBS":state.lock || (state.mode==="monitor"?"Monitor only":!state.studio?
    "Enable Studio Mode":state.preview===state.program?"Cue a different scene":
    !fresh()?"Waiting for current state":prefs.frames&&!hasPicture()?"Waiting for Preview":"");
  for(const k of ["cut","fade"]) $(k).title=reason || "Take "+(names().get(state.preview)||"Preview")+" to Program";
  $("stream").disabled = $("record").disabled = $("outputs").disabled = !state || busy;
  for (const node of all("#scenes button")) node.disabled = !enabled || !state.studio;
  for (const node of all("#items button")) node.disabled = !enabled || !state.edit || node.dataset.block === "yes";
  for (const node of all("#mixer button, #mixer input")) node.disabled = !enabled;
}
function clearFrame(which, message) {
  capturedAt[which]=0;
  if (which === "preview") frameGuard = null;
  const img = $(which).querySelector("img");
  img.hidden = true;
  img.removeAttribute("src");
  const label = $(which).querySelector(".frame span");
  label.hidden = false;
  label.textContent = message;
  $(which).querySelector("button").disabled = true;
}
let windTimer;
function paintWind() {
  clearTimeout(windTimer);
  const bar=$("solarStatus"), wind=state?.solar;
  bar.hidden=!wind;
  if (!wind) return;
  // Count from request start so even a delayed reply cannot extend validity.
  const remaining=Math.min(4500,wind.expiresIn*1000)-(performance.now()-seen);
  const current=fresh() && wind.status==="current" && remaining>0;
  const status=current?"current":fresh() && wind.status==="waiting"?"waiting":"hold";
  bar.dataset.status=status;
  const text=current ? wind.speed.toFixed(1)+" km/s  ·  Observed "+wind.observed.slice(11,16)+" UTC" :
    status==="waiting" ? "Waiting for the first measurement" : "Check the reader and cue standby";
  if ($("windLabel").textContent!==status.toUpperCase()) $("windLabel").textContent=status.toUpperCase();
  if ($("windValue").textContent!==text) $("windValue").textContent=text;
  if (current) windTimer=setTimeout(paintWind,Math.ceil(remaining));
}
function offline(reason) {
  if (state && $("dialog").dataset.local !== "true") close();
  if(state) deskTools.disconnect();
  cache.clear();
  state = null;
  paintWind();
  healthSamples = [];
  rendered = {};
  revision++;
  controls();
  $("mode").className = "";
  $("mode").textContent = "Disconnected";
  $("stream").classList.remove("active");
  $("record").classList.remove("active");
  $("notice").hidden = false;
  $("notice").textContent = reason;
  $("stream").replaceChildren(icon("radio"), "Stream unknown");
  $("record").replaceChildren(icon("record"), "Record unknown");
  $("studio").setAttribute("aria-checked", "false");
  for (const which of monitors) {
    $(which).querySelector(".sceneName").textContent = "—";
    clearFrame(which,"No connection");
  }
  for (const id of ["scenes","items","mixer","identity","extra","framesInfo"]) $(id).replaceChildren();
  audio.clear();
  paintHealth({});
}
async function act(action, args, guard = state?.guard, index) {
  if (!writable() || state.guard !== guard || (action==="take" && prefs.frames && !hasPicture())) {
    toast("State changed. Recheck OBS before acting.");
    return;
  }
  const title=action==="output"?args.operation+" "+args.output:action==="take"?args.style:action;
  const requested=performance.now();
  const observation={title,before:scenePair(),take:action==="take"};
  storage.setItem(reviewKey,JSON.stringify(observation));
  busy = true;
  const version=++revision;
  $("notice").hidden=false;
  $("notice").textContent="Waiting for "+title+" · check OBS before repeating a command.";
  controls();
  try {
    const next = await request("action", {action, guard, ticket:state.ticket, ...args});
    busy = false;
    if (version!==revision || document.hidden || !isRecent(requested,4500)) {
      review=observation;
      deskTools.record(title,"Recheck state");
      offline("Command reply received. Refreshing state. Check OBS before another action.");
      poll(); return;
    }
    receive(next,requested);
    storage.removeItem(reviewKey);
    deskTools.record(title,next.advisory?"Check transition":"Accepted");
    if(next.advisory) {
      media.interrupt();
      dialog("Check OBS").append(el("p",next.advisory),button("Dismiss",close));
      return;
    }
    media.confirm(action,args,index,next);
    if (action === "take") toast("Program · " + names().get(next.program));
    if (action === "output") toast(args.operation + " " + args.output + (next.mode === "rehearsal" ? " · Simulated" : " · OBS request accepted"));
  } catch (error) {
    busy = false;
    deskTools.record(title,error.status===429?"Busy":error.status===409?"Check state":"Unconfirmed");
    const refused=error.status===409 || error.status===429;
    if (refused) storage.removeItem(reviewKey);
    else review=observation;
    offline(error.status ? error.message : "Action unconfirmed. Check before retrying.");
    if (refused) dialog("Check OBS").append(el("p",$("notice").textContent), button("Dismiss",close));
    else {
      $("reviewHeading").focus();
      poll();
    }
  }
}

function receive(next,requested) {
  const changed = next.guard !== state?.guard;
  if (state && (state.collection!==next.collection || state.profile!==next.profile) && $("dialog").open) close();
  if (changed && outputPrompt != null && $("dialog").open) {
    close();
    toast("OBS changed. Recheck outputs before confirming.");
  }
  if (changed) {
    if (!state || next.collection!==state.collection || next.profile!==state.profile || next.lock) cache.clear();
    else if (JSON.stringify(next.items)!==JSON.stringify(state.items)) cache.delete(next.preview);
    rendered.scenes="";
    revision++;
    for (const which of monitors) clearFrame(which,"Refreshing…");
  }
  if (next.profile !== state?.profile || next.collection !== state?.collection ||
      next.stream !== state?.stream || next.timers.stream < state?.timers.stream) {
    historyPoints = [];
    healthSamples = [];
  }
  state = next;
  seen = requested;
  paintWind();
  const s = state;
  $("mode").textContent = {monitor:"Monitor only",test:"Offline test",control:"Control",rehearsal:"Rehearsal"}[s.mode];
  $("mode").className = s.mode;
  $("paperDesk").hidden = !s.reviewKey;
  $("paperDesk").textContent = "Paper desk ↗";
  $("paperDesk").title = s.lastCard ? "Last verified card #"+s.lastCard+" · Open offline presenter" :
    "Open the offline ReviewStream presenter";
  if (s.mode==="test") {
    $("mode").prepend(icon("lock"));
    $("mode").title="Real OBS controls. FourCast output commands are locked.";
  }
  $("notice").hidden = !s.lock && !s.reconnecting && s.studio && !awaitingLesson();
  $("notice").textContent = s.lock || (awaitingLesson()?"Waiting for the bound lesson. Use Bundles → Resume launch bundle if pending.":"") || (s.reconnecting ? "Stream reconnecting · Check ingest in OBS" :
    "Studio Mode is off. Enable it to cue scenes and use Preview.");
  $("studio").setAttribute("aria-checked",String(s.studio));
  for (const k of ["stream","record"]) {
    const label = k === "stream" ? (s.reconnecting ? "Reconnecting" : "Stream") : (s.paused ? "Paused" : "Record");
    $(k).replaceChildren(icon(k === "stream" ? "radio":"record"),
      label + " " + (s[k] ? clock(s.timers[k]) : k === "stream" ? "offline" : "idle"));
    $(k).classList.toggle("active",s[k]);
  }
  for (const which of monitors) {
    const title = $(which).querySelector(".sceneName");
    title.textContent = title.title = names().get(s[which]) || "—";
    if (!s[which]) clearFrame(which,"Studio Mode off");
  }
  $("identity").textContent = [s.version === "Simulation" ? "Simulated OBS" : "OBS " + s.version, s.collection, s.profile].join("  /  ");
  $("extra").textContent = "CPU " + fixed(s.health.cpu) + "%   ·   Render " + fixed(s.health.ms) + " ms   ·   Free " + fixed(s.health.disk/1024) + " GB";
  paintScenes();
  paintItems();
  audio.paint();
  healthSamples = healthSamples.filter(([time]) => seen - time < 60000);
  healthSamples.push([seen,s.health]);
  frameLabel();
  paintHealth(s.health);
  controls();
  deskTools.changeContext();
  if (changed || (prefs.frames && !frameGuard && state.preview)) refreshFrames();
}
async function poll() {
  if (busy || polling || document.hidden || !key) return;
  const version = revision;
  polling = true;
  const requested=performance.now();
  try {
    const next = await request("state");
    if (version === revision) {
      if (isRecent(requested,4500)) receive(next,requested);
      else offline("Slow state update. Waiting for current OBS status.");
    }
  } catch (error) {
    if (version === revision) offline(error.status ? error.message : "Bridge unavailable. Relaunch FourCast.");
  } finally { polling = false; }
}
function reducedSnapshots() {
  return state?.mode!=="rehearsal" && renderLag(healthSamples);
}
function frameLabel() {
  $("framesInfo").textContent = !prefs.frames ? "Manual · refresh" :
    reducedSnapshots() ? "Render lag · 4 s" : "Scene snapshots · 2 s";
}
let capturing = false, lastCapture = -Infinity;
async function refreshFrames(manual=false) {
  if (!state || document.hidden || busy || capturing || !(prefs.frames || manual)) return;
  capturing = true;
  lastCapture = performance.now();
  const version = revision;
  try {
    for (const which of ["program","preview"]) {
      if (version !== revision || !state || !(prefs.frames || manual)) break;
      if (!state[which]) continue;
      try {
        const requested=performance.now();
        const shot = await request("snapshot",{which, guard:state.guard});
        if (version !== revision || !fresh() || !(prefs.frames || manual) || shot.guard !== state?.guard) break;
        if(!isRecent(requested,5500)) { clearFrame(which,"Snapshot expired");continue; }
        const decoded=new Image();
        decoded.src = shot.data;
        await decoded.decode();
        if (version !== revision || !fresh() || !(prefs.frames || manual) || shot.guard !== state?.guard) break;
        if(!isRecent(requested,5500)) { clearFrame(which,"Snapshot expired");continue; }
        const img = $(which).querySelector("img");
        img.src=shot.data;
        img.hidden = false;
        capturedAt[which]=requested;
        if (which === "preview") frameGuard = shot.guard;
        $(which).querySelector(".frame span").hidden = true;
        $(which).querySelector("button").disabled = false;
      } catch {
        if (version === revision) clearFrame(which, "Snapshot unavailable");
      }
    }
  } finally {
    capturing = false;
    controls();
    if (version !== revision && state && !busy) refreshFrames();
  }
}
for (const which of monitors) {
  $(which).querySelector("button").onclick = () => {
    if (!state) return;
    const img = $(which).querySelector("img");
    if (media.overlay(which)) return toast("Lesson visible. Use Media to inspect its chapters.");
    if (img.hidden) return;
    const body = dialog("Scene snapshot · " + names().get(state[which]),true);
    body.append(img.cloneNode(),el("p","Still image. Verify the actual output in the OBS Program pane."));
  };
}

// Rehearsal or explicitly bound test scenes only. Load one visible thumbnail at a time and invalidate on show changes.
const cache=new Map();
let thumbnailBusy=false;
setInterval(async()=>{
  if ((!state?.thumbnails?.length && state?.mode!=="rehearsal") || busy || capturing || thumbnailBusy || document.hidden ||
      !prefs.frames || !prefs.scenePanel || state.lock || reducedSnapshots()) return;
  const list=$("scenes");
  const tile=[...list.querySelectorAll(".tile[data-scene]")].find(t=>{
    const y=t.parentNode.getBoundingClientRect().top-list.getBoundingClientRect().top;
    return y>=-30 && y<list.clientHeight;
  });
  if (!tile) return;
  const guard=state.guard, scene=tile.dataset.scene;
  thumbnailBusy=true;
  try {
    const {data}=await request("snapshot",{which:"thumbnail",scene,guard});
    if (!tile.isConnected || guard!==state?.guard) return;
    cache.set(scene,data);
    const img=el("img");img.alt="";img.src=data;tile.replaceWith(img);
  } catch {delete tile.dataset.scene;} finally {thumbnailBusy=false;}
},520);

function paintScenes() {
  const stamp = JSON.stringify([state.scenes, state.program, state.preview, state.thumbnails, prefs.keys, $("search").value, state.mode === "rehearsal" && state.items]);
  if (rendered.scenes === stamp) return;
  rendered.scenes = stamp;
  const list = $("scenes");
  const previousScroll = list.scrollTop;
  const followPreview = rendered.follow !== state.preview;
  rendered.follow = state.preview;
  list.replaceChildren();
  state.scenes.forEach(({id,name},index) => {
    if (!name.toLowerCase().includes($("search").value.toLowerCase())) return;
    const row = button("", () => act("cue",{scene:id}),"scene");
    const pgm = id === state.program, pvw = id === state.preview;
    row.title = [name, pgm && "Program", pvw && "Preview"].filter(Boolean).join(" · ");
    row.setAttribute("aria-label",row.title);
    row.classList.toggle("pgm",pgm);
    row.classList.toggle("pvw",pvw);
    const tile = el("span","","tile");
    tile.append(icon("layers"));
    row.append(tile,el("span",name,"label"));
    if (prefs.keys && index < 9) row.append(el("kbd",String(index + 1)));
    list.append(row);
    if ((state.mode==="rehearsal" || state.thumbnails?.includes(id)) && prefs.frames) {
      if (cache.has(id)) {
        const img=el("img");img.alt="";img.src=cache.get(id);tile.replaceWith(img);
      } else tile.dataset.scene=id;
    }

  });
  if (!list.childElementCount) list.append(el("p","No matching scenes","empty"));
  list.scrollTop = previousScroll;
  // Follow a newly cued scene without scrolling the page or stealing keyboard focus.
  const preview = list.querySelector(".pvw");
  if (followPreview && preview && list.clientHeight && !$("search").value) {
    const area = list.getBoundingClientRect(), row = preview.getBoundingClientRect();
    if (row.top < area.top || row.bottom > area.bottom) {
      list.scrollTop += row.top - area.top - (area.height - row.height) / 2;
    }
  }
}
function search() {
  $("search").hidden = !$("search").hidden;
  $("search").value = "";
  if (!$("search").hidden) $("search").focus();
  if (state) { paintScenes(); controls(); }
}
$("find").onclick = search;
$("search").oninput = () => { if (state) { paintScenes(); controls(); } };
document.addEventListener("keydown",event => {
  if (event.repeat || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey || $("dialog").open) return;
  if (event.key === "Escape" && !$("search").hidden) return search();
  if (event.target.matches("input, select, textarea, [contenteditable]")) return;
  if (event.key === "/" && prefs.scenePanel) {
    event.preventDefault();
    if ($("search").hidden) search(); else $("search").focus();
  }
  if (prefs.keys && prefs.scenePanel && $("search").hidden && writable() && state.studio && /^[1-9]$/.test(event.key)) {
    $("scenes").children[Number(event.key)-1]?.click();
  }
});
$("studio").onclick = () => act("studio",{enabled:!state.studio});
for (const style of ["cut","fade"]) {
  $(style).onclick = event => {
    if (event.detail > 1 || performance.now() - lastTake < 850) return;
    const guard = state.guard;
    if (prefs.frames && !hasPicture()) return;
    function take() {
      lastTake = performance.now();
      setTimeout(controls,875);
      act("take",{style,duration:Number($("duration").value)},guard);
    }
    if (prefs.frames) take();
    else {
      const body = dialog("Confirm Preview in OBS");
      body.append(el("p","Check the native Preview before taking " + names().get(state.preview) + " to Program."),
        button("Take with " + style,() => { close(); take(); },"primary"));
    }
  };
}

function paintItems() {
  const stamp = JSON.stringify([state.preview,state.items]);
  if (rendered.items === stamp) return;
  rendered.items = stamp;
  const list = $("items");
  list.replaceChildren();
  if (!state.items.length) list.append(el("p","No sources in Preview","empty"));
  for (const item of state.items) {
    const type = item.kind.includes("text") ? "text" : /wave/i.test(item.name) ? "wave" :
      item.kind.includes("image") || item.kind.includes("color") ? "image" : "monitor";
    const row = el("div","","source" + (item.visible ? "" : " off"));
    row.title = item.name + " · " + item.size.join(" × ") + " · #" + item.id;
    const crop = symbol("crop","Crop " + item.name,() => editCrop(item, {state, $, el, dialog, close, button, request, act}));
    if (item.locked || !item.visible || item.size.some(side => side <= 0)) crop.dataset.block = "yes";
    if (item.size.some(side=>side<=0)) crop.title="Waiting for valid source dimensions";
    if (item.locked) crop.title = "Unlock this item in OBS to crop";
    const eye = symbol(item.visible ? "eye" : "hidden",(item.visible ? "Hide " : "Show ") + item.name,
      () => act("visibility",{item:item.id, stamp:item.stamp, visible:!item.visible}));
    row.append(icon(type),el("span",item.name),crop,eye);
    list.append(row);
  }
}

function paintHealth(h) {
  $("fps").textContent = fixed(h.fps,2);
  $("kbps").textContent = h.kbps == null ? "—" : h.kbps.toLocaleString() + " kbps";
  for (const item of ["network","render","encode"]) $(item).textContent = h[item] ?? "—";
  const now = performance.now();
  historyPoints = state?.stream ? historyPoints.filter(p => now - p[0] < 60000) : [];
  if (Number.isFinite(h.kbps)) historyPoints.push([now,h.kbps]);
  const c = $("chart"), ctx = c.getContext("2d");
  ctx.clearRect(0,0,c.width,c.height);
  ctx.strokeStyle = "#555961";
  ctx.beginPath(); ctx.moveTo(0,66); ctx.lineTo(c.width,66); ctx.stroke();
  const max = Math.max(1,...historyPoints.map(p => p[1]));
  ctx.beginPath();
  historyPoints.forEach(([when,value]) => ctx.lineTo(c.width * (1 - (now-when)/60000),66-60*value/max));
  ctx.lineWidth = 3; ctx.strokeStyle = "#77efad"; ctx.stroke();
}

function layout() {
  for (const k of ["scenePanel","sourcePanel","mixerPanel","health"]) $(k).hidden = !prefs[k];
  const count = all(".modules > section:not([hidden])").length;
  const grid = document.querySelector(".modules");
  grid.classList.toggle("pair",count === 2);
  grid.classList.toggle("single",count === 1);
  for(const id of prefs.order) grid.append($(id));
  grid.dataset.first=prefs.order.find(id=>prefs[id]);
  storage.setItem("preferences",JSON.stringify({keys:prefs.keys,frames:prefs.frames}));
  deskTools.remember();
  rendered.scenes = "";
  if (state) {
    if (!prefs.frames) cache.clear();
    paintScenes();
    if (!prefs.frames) for (const which of monitors) clearFrame(which,"Snapshots off");
    frameLabel();
    controls();
    refreshFrames();
  }
}
$("framesInfo").onclick=()=>{
  cache.clear();rendered.scenes="";if (state) paintScenes();refreshFrames(true);
};
$("checkShow").onclick=()=>{
  if (!state) return;
  const body=dialog("Preflight"), observed=el("div");
  observed.id="observedChecks";
  deskTools.checklist(body);
  body.append(el("strong","Observed state"),observed,
    el("p","Verify picture, audio and destination in OBS. This check makes no changes."));
  updatePreflight();
};
function updatePreflight() {
  const body=$("observedChecks"), s=state;
  if (!body || !$("dialog").open) return;
  if (!s || !fresh()) {
    const stale=el("p","State expired. Waiting for a fresh observation. Check outputs in OBS.","warning");
    stale.setAttribute("role","status");
    if (body.textContent!==stale.textContent) body.replaceChildren(stale);
    return;
  }
  const observedAt=new Date(Date.now()-(performance.now()-seen));
  const counts=showPlan.inspect();
  body.replaceChildren(el("p","Last sample requested at "+observedAt.toLocaleTimeString()+" · updates automatically"));
  const rows=[
    ["OBS context",s.profile+" · "+s.collection],
    ["Access",s.lock || $("mode").textContent+" · output commands "+(s.outputs?"enabled":"locked")],
    ["Studio Mode",s.studio?"On":"Off — cue and take unavailable"],
    ["Scene bindings",s.hasLaunch && !storage.getItem("launchConsumed")?"Agenda pending":counts.missing?counts.missing+" missing":counts.total+" segments bound"],
    ["Preview",names().get(s.preview) || "Unavailable"],
    ["Program",names().get(s.program) || "Unavailable"],
    ["Preview image",prefs.frames && hasPicture()?"Current selection":"Check in OBS"],
    ...($("lessonDeck").hidden?[]:[["Lesson", $("lessonJump").textContent],["Playback", $("lessonStatus").textContent]]),
    ...Object.entries(outputNames).map(([key,label])=>[label,
      key==="stream" && s.reconnecting?"Reconnecting":key==="record" && s.paused?"Paused":
      s[key]==null?"Unavailable":s[key]?"Active":"Off"]),
    ...s.mixer.map(ch=>[ch.name,(ch.mute?"Muted":"Open")+" · "+fixed(ch.db)+" dB · tracks "+(ch.tracks.join(", ")||"off")])
  ];
  if (!s.mixer.length) rows.push(["Mixer","No active channels observed"]);
  for (const [label,value] of rows) {
    const row=el("div","","checkRow"); row.append(el("span",label),el("strong",value)); body.append(row);
  }
}
layout();
controls();
if (!key) offline("Open FourCast from its local launcher.");
poll();
setInterval(poll,1200);
// Slow only periodic captures under load. New guards and explicit operator
// refreshes still request both pictures immediately. Never extend image TTL.
setInterval(()=>{
  if (reducedSnapshots() && performance.now()-lastCapture<3500) return;
  refreshFrames();
},2000);
setInterval(()=>{
  if(!state || document.hidden) return;
  let expired=false;
  for (const which of monitors) {
    if(!$(which).querySelector("img").hidden && (!fresh() ||
        (prefs.frames && !isRecent(capturedAt[which],5500)))) {
      clearFrame(which, fresh()?"Snapshot expired":"Waiting for current state");
      expired=true;
    }
  }
  if(expired || !fresh()) controls();
},400);

document.addEventListener("visibilitychange",() => {
  if (document.hidden) {
    seen = -Infinity;
    paintWind();
    audio.expire();
    revision++;
    if ($("dialog").open && $("dialog").dataset.local !== "true") close();
    if (state) for (const which of monitors) clearFrame(which,"Refreshing…");
    controls();
  }
  else { poll(); }
});
function showOutputs() {
  if (!state) return;
  const s = state;
  const body = dialog("Output controls");
  body.append(el("p",review ? "Check the unconfirmed command before changing outputs." : s.mode === "rehearsal" ? "Rehearsal simulates all outputs." :
    s.outputs ? "These controls operate OBS on this computer." : "Outputs locked. Launch Control with --outputs to enable them."));
  for (const [key,title] of Object.entries(outputNames)) {
    const row = el("div","","line");
    const active = s[key];
    const status = active === null ? "Unavailable" : active ? (key === "record" && s.paused ? "Paused" : "On") : "Off";
    row.append(el("strong",title + " · " + status));
    const suffix = {stream:"Stream",record:"Record",camera:"VirtualCam",replay:"ReplayBuffer"}[key];
    const operations = [active ? "Stop" : "Start"];
    if (key === "record" && active) operations.unshift(s.paused ? "Resume" : "Pause");
    if (key === "replay" && active) operations.unshift("Save");
    for (const label of operations) {
      const operation = label.toLowerCase();
      const control = button(label,() => {
        const question = label + " " + title.toLowerCase();
        const pane = dialog(question + "?");
        const issued = performance.now();
        outputPrompt = issued;
        setTimeout(() => {
          if (outputPrompt === issued && $("dialog").open) {
            close();
            toast("Confirmation expired. Check the current output.");
          }
        },10000);
        const line = el("div","","line");
        const confirm = button(question,() => {
          close();
          if (outputPrompt !== issued || performance.now() - issued >= 10000) return;
          act("output",{output:key,operation,confirm:operation+" "+key},s.guard);
        },"primary");
        line.append(button("Cancel",close),confirm);
        const note = s.mode === "rehearsal" ? "Simulation only." :
          key === "stream" && !active ? "The destination may publish immediately." : "This changes a real OBS output.";
        pane.append(el("p",note),el("strong",s.profile + " · " + s.collection),
          el("p","Program · " + s.scenes.find(scene => scene.id === s.program)?.name),line);
        line.firstChild.focus();
      });
      control.setAttribute("aria-label", label + " " + title.toLowerCase());
      control.disabled = !!review || !s.outputs || !!s.lock || (key==="stream" && s.reconnecting && !active) || active === null || !s.available.includes(label+suffix);
      row.append(control);
    }
    body.append(row);
  }
}
for (const id of ["stream","record","outputs"]) $(id).onclick = showOutputs;


function healthDetails() {
  if (!state || !healthSamples.length) return;
  const body = dialog("Output health");
  const [start,base] = healthSamples[0];
  const [end,h] = healthSamples.at(-1);
  const valid = historyPoints.map(point => point[1]);
  const seconds = Math.round((end-start)/1000);
  body.append(el("p","Snapshot of the last " + seconds + " s of desk samples. Check destination health separately."));
  for (const [key,label] of Object.entries({network:"Network drops",render:"Render lag",encode:"Encoder skips"})) {
    const row = el("div","","line");
    const change = seconds && h[key] != null && base[key] != null && h[key] >= base[key] ? h[key]-base[key] : null;
    row.append(el("strong",label),el("span",change == null ? "—" : "+" + change,change ? "warning":""));
    body.append(row);
  }
  if (valid.length) {
    body.append(el("p","Bitrate range " + Math.min(...valid) + " – " + Math.max(...valid) + " kbps"));
  }
  body.append(el("p",state.reconnecting ? "Reconnecting" : state.stream ?
    "Stream active · Congestion " + fixed(h.congestion*100) + "%" : "Stream offline"));
}
$("health").onclick = healthDetails;
$("health").onkeydown = event => {
  if (event.key === "Enter" || event.key === " ") { event.preventDefault(); healthDetails(); }
};

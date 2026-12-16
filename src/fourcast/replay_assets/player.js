"use strict";
(() => {
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const byId = id => document.getElementById(id);
const films = JSON.parse(byId("data").textContent);
const master = $("#edit video");
const monitors = ["desk", "program", "lesson"];
const player = name => byId(name).querySelector("video");
const pad = n => String(n).padStart(2, "0");
const clock = ms => ms === null ? "—" : pad(Math.floor(ms / 60000)) + ":" + pad(Math.floor(ms / 1000) % 60);
const clamp = (n, max) => Math.min(max, Math.max(0, n));
const node = (tag, text, cls) => {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = text;
  if (cls) item.className = cls;
  return item;
};
const pressed = (el, value) => el.setAttribute("aria-pressed", String(value));
const icons = {
  keys: "M2 5h20v14H2z M5 9h1m3 0h1m3 0h1m3 0h1 M5 12h1m3 0h1m3 0h1m3 0h1 M8 15h8",
  note: "M5 3h14v18l-7-4-7 4z",
  list: "M8 6h13M8 12h13M8 18h13M3 6h.5M3 12h.5M3 18h.5",
  expand: "M14 4h6v6M20 4l-6 6M10 20H4v-6M4 20l6-6",
  shrink: "M20 10h-6V4M14 10l6-6M4 14h6v6M10 14l-6 6",
  play: "M5 3v18l15-9z", pause: "M5 4h4v16H5zM15 4h4v16h-4z",
  prev: "M5 5v14M19 5v14L8 12z", next: "M19 5v14M5 5v14l11-7z",
  sound: "M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q7 7 0 14",
  silent: "M3 9h4l5-4v14l-5-4H3zM16 10l5 5m-5 0 5-5",
  loop: "M4 10V9a4 4 0 0 1 4-4h12m-3-3 3 3-3 3M20 14v1a4 4 0 0 1-4 4H4m3 3-3-3 3-3",
  full: "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5",
  close: "M5 5l14 14M5 19 19 5",
  search: "M18 10.5a7.5 7.5 0 1 0-15 0 7.5 7.5 0 0 0 15 0M16 16l5 5"
};
function icon(el, name) {
  el.querySelector("svg")?.remove();
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const path = document.createElementNS(svg.namespaceURI, "path");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  path.setAttribute("d", icons[name]);
  path.setAttribute("stroke", "currentColor");
  path.setAttribute("stroke-linejoin", "round");
  path.setAttribute("stroke-linecap", "round");
  path.setAttribute("stroke-width", "1.8");
  path.setAttribute("fill", ["play","pause","prev","next"].includes(name) ? "currentColor" : "none");
  svg.append(path);
  el.prepend(svg);
}
all("[data-icon]").forEach(el => icon(el, el.dataset.icon));

let film, view = "compare", tab = "changes", showCC = false, loop, selection;
let pending = 0, generation = 0, visibleSpan, running = false, lastPaint = -1;
const notes = [];
const unavailable = new Set();
let animation, paired = [];
function matchTime(t, choices = paired) {
  const source = sourceAt(t);
  if (source === null) return;
  for (const other of choices) {
    for (const [first, end, start] of other.spans) {
      if (start === null) continue;
      const ms = first + source - start;
      if (ms >= first && ms < end) return [other, ms];
    }
  }
}
function matchEdition(match = matchTime(time())) {
  if (!match) return;
  const [other, at] = match;
  const resume = !master.paused;
  load(other, at);
  location.hash = other.id;
  if (resume) start();
}
const time = () => pending ?? Math.round(master.currentTime * 1000);
const pct = t => 100 * t / film.duration + "%";
function active(rows, ms) {
  let a = 0, b = rows.length;
  while (a < b) {
    const i = (a + b) >> 1;
    if (rows[i][0] <= ms) a = i + 1;
    else b = i;
  }
  return rows[a - 1];
}
const spanAt = t => active(film.spans, t);
function sourceAt(t) {
  const [first, , start] = spanAt(t);
  return start === null ? null : t - first + start;
}
const inLesson = t => sourceAt(t) !== null && sourceAt(t) >= film.lessonAt && sourceAt(t) < film.lessonAt + film.lessonLength;
function lessonEntry() {
  for (const [a, b, s] of film.spans) {
    if (s === null) continue;
    const start = a + Math.max(0, film.lessonAt - s);
    if (start < b && s < film.lessonAt + film.lessonLength) return start;
  }
  return null;
}
function status(message) {
  $("#status").textContent = message;
  $("#status").hidden = !message;
}
function failure(name) {
  if (unavailable.has(name)) return;
  unavailable.add(name);
  if (name === "edit") {
    master.pause();
    $("#play").disabled = true;
    status("The finished film could not play. Check the media folder and reopen this page.");
    return;
  }
  if (!byId(name).hidden) angle("edit");
  status("The " + name + " recording is missing or too short. The finished edit remains available.");
}
function angle(name) {
  if (name === "lesson" && !inLesson(time())) {
    const entry = lessonEntry();
    if (entry === null) return;
    seek(entry);
  }
  if (unavailable.has(name) || (name === "compare" &&
      (unavailable.has("desk") || unavailable.has("program")))) name = "edit";
  if (sourceAt(time()) === null) name = "edit";
  view = name;
  for (const item of [...monitors, "edit"]) {
    byId(item).hidden = item !== name && !(name === "compare" && ["desk", "program"].includes(item));
  }
  for (const el of all("[data-view]")) pressed(el, el.dataset.view === view);
  for (const el of all("[data-max]")) {
    icon(el, name === "compare" ? "expand" : "shrink");
    el.setAttribute("aria-label", name === "compare" ? "Expand " + el.dataset.max : "Compare views");
  }
  $("#screens").classList.toggle("single", name !== "compare");
  visibleSpan = undefined;
  sync();
}
function sync() {
  const t = time(), span = spanAt(t);
  if (view !== "edit" && span[2] === null) return angle("edit");
  if (view === "lesson" && !inLesson(t)) return angle("edit");
  const jump = visibleSpan !== span;
  visibleSpan = span;
  for (const name of monitors) {
    const el = player(name);
    if (byId(name).hidden || unavailable.has(name)) {
      if (!el.paused) el.pause();
      continue;
    }
    if (!el.readyState) continue;
    const subms = pending === null ? master.currentTime - t / 1000 : 0;
    const target = Math.max(0, (sourceAt(t) - (name === "lesson" ? film.lessonAt : 0)) / 1000 + subms);
    const drift = target - el.currentTime;
    const moving = running && !master.paused && !master.seeking;
    // Seek once at a discontinuity. Catch up smoothly after decoder startup
    // instead of repeatedly requesting a new keyframe while the master moves.
    const distance = Math.abs(drift);
    const reset = jump || (moving ? !el.seeking && distance > .35 : distance > .002);
    if (reset) el.currentTime = target;
    const rate = master.playbackRate;
    const correction = !moving || reset || el.seeking || distance < .009 ? 0 :
      Math.sign(drift) * Math.min(rate * .2, Math.round(distance * 300) / 50);
    const speed = rate + correction;
    if (Math.abs(el.playbackRate - speed) > .001) el.playbackRate = speed;
    if (!moving && !el.paused) el.pause();
    if (moving && el.paused && !el.ended) {
      const token = generation;
      el.play().catch(error => {
        if (token === generation && !byId(name).hidden && error.name !== "AbortError") failure(name);
      });
    }
  }
  paint(t);
}
function seek(ms, keepLoop = false) {
  if (!keepLoop) clearLoop();
  selection = clamp(ms, film.duration);
  if (master.readyState) {
    pending = null;
    master.currentTime = selection / 1000;
  } else pending = selection;
  visibleSpan = undefined;
  sync();
}
function clearLoop() {
  loop = null;
  $("#range").hidden = true;
  pressed($("#loop"), false);
}
function toggleLoop() {
  if (loop) return clearLoop();
  const t = selection !== null && Math.abs(selection - time()) < 500 ? selection : time();
  loop = [Math.max(0, t - 2000), Math.min(film.duration, t + 3000)];
  const box = $("#range");
  box.style.left = pct(loop[0]);
  box.style.width = pct(loop[1] - loop[0]);
  box.hidden = false;
  pressed($("#loop"), true);
  seek(loop[0], true);
  start();
}
function step(delta) {
  master.pause();
  // The displayed frame contains the playhead. Aim inside the next frame
  // so neither media timescale nor millisecond rounding can turn it back.
  const seconds = pending === null ? master.currentTime : pending / 1000;
  const frame = Math.floor(seconds * 30 + 1e-7);
  seek((frame + delta + .5) * 1000 / 30);
}
function start() {
  if (unavailable.has("edit")) return;
  if (master.ended || time() >= film.duration) seek(0);
  const token = generation;
  master.play().catch(error => {
    if (token === generation && error.name !== "AbortError") status("Playback failed. Check the local MP4 files.");
  });
}
function toggle() { if (master.paused) start(); else master.pause(); }
function frame() {
  if (running) {
    if (loop && time() >= loop[1]) seek(loop[0], true);
    sync();
    animation = requestAnimationFrame(frame);
  }
}
function playButton() {
  const label = master.paused ? "Play" : "Pause";
  $("#play").title = label + " (Space)";
  $("#play").setAttribute("aria-label", label);
  icon($("#play"), label.toLowerCase());
}
function freeze() {
  cancelAnimationFrame(animation);
  running = false;
  sync();
  playButton();
}
master.addEventListener("pause", freeze);
master.addEventListener("waiting", freeze);
master.addEventListener("playing", () => {
  if (master.paused || running) return;
  running = true;
  playButton();
  frame();
});
master.addEventListener("ended", () => { if (loop) { seek(loop[0], true); start(); } });
master.addEventListener("seeked", sync);
master.addEventListener("ratechange", sync);
for (const name of ["edit", ...monitors]) {
  const el = player(name);
  el.onclick = toggle;
  el.onerror = () => { if (el.error) failure(name); };
  el.onloadedmetadata = () => {
    const end = Math.max(...film.spans.map(([a,b,s]) => s === null ? 0 : s + b - a));
    const required = name === "edit" ? film.duration : name === "lesson" ? film.lessonLength : end;
    const difference = el.duration * 1000 - required;
    if (!Number.isFinite(difference) || difference < -40 ||
        (name === "edit" && difference > 40)) return failure(name);
    if (name === "edit" && pending !== null) seek(pending);
    else sync();
  };
}

function ticks() {
  const n = innerWidth < 620 ? 3 : film.duration % 9 === 0 ? 9 : 6;
  $("#ticks").replaceChildren();
  for (let i = 0; i <= n; i++) {
    const tick = node("span", clock(i * film.duration / n));
    tick.style.left = 100 * i / n + "%";
    $("#ticks").append(tick);
  }
}
function rails() {
  ticks();
  $("#marks").replaceChildren();
  for (const [t, kind] of film.changes) {
    if (kind !== "program" && kind !== "join") continue;
    const mark = node("i", undefined, kind);
    mark.style.left = pct(t);
    $("#marks").append(mark);
  }
  for (const [id, col] of [["previewRail",2], ["programRail",3]]) {
    const el = byId(id);
    el.replaceChildren();
    const list = film.changes.filter((r,i,a) => !i || r[col] !== a[i-1][col]);
    for (const [i, event] of list.entries()) {
      const end = list[i+1]?.[0] ?? film.duration;
      const role = film.roles[event[col]-1]?.[0] || "—";
      const piece = node("span", role);
      piece.dataset.at = event[0];
      piece.style.width = pct(end - event[0]);
      el.append(piece);
    }
  }
  const canvas = $("#wave"), ctx = canvas.getContext("2d");
  canvas.hidden = !film.peaks.length;
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle = "#999ca4";
  const dx = canvas.width / film.peaks.length;
  film.peaks.forEach((peak,i) => {
    const height = Math.max(1, peak * .5);
    ctx.fillRect(dx * i, 27 - height / 2, dx + .1, height);
  });
}
function rowButton(at, text, tag) {
  const el = node("button", undefined, "row");
  const stamp = node("time", clock(at));
  stamp.title = clock(at) + "." + String(at % 1000).padStart(3, "0");
  el.dataset.at = at;
  el.append(stamp);
  if (tag) el.append(node("span", tag, "tag"));
  el.append(node("span", text));
  el.onclick = () => seek(at);
  return el;
}
const tags = {program:"Program", preview:"Preview", join:"Edit join", start:"Start",
              desk:"Desk", lesson:"Lesson", pair:"Pair", "native-audio":"OBS", replay:"Replay", card:"Card"};
function listCues() {
  all("[data-tab]").forEach(el => pressed(el, el.dataset.tab === tab));
  $("#events").replaceChildren(...film[tab].map(([t, kind, p, g]) => {
    if (tab === "chapters") return rowButton(t, kind);
    if (tab === "cuts") return rowButton(t, active(film.chapters, t)[1], tags[kind]);
    if (kind === "card") return rowButton(t, "Edit only", tags.card);
    const row = kind === "preview" ? p : g;
    const [role, label] = film.roles[row-1];
    const button = rowButton(t, role, tags[kind]);
    button.append(node("small", pad(row) + " · " + label));
    return button;
  }));
  paint(time(), true);
}
function transcript() {
  const query = $("#search").value.trim().toLowerCase();
  const rows = film.cues.filter(c => c[2].toLowerCase().includes(query)).map(c => rowButton(c[0],c[2]));
  $("#transcript").replaceChildren(...(rows.length ? rows : [node("p","No matching captions.","muted")]));
  paint(time(), true);
}
function highlight(container, at, follow) {
  const current = container.querySelector(".current");
  const next = at === undefined ? null : container.querySelector('[data-at="' + at + '"]');
  if (current === next) return;
  current?.classList.remove("current");
  next?.classList.add("current");
  if (next && follow && !container.matches(":hover, :focus-within")) {
    const dy = next.getBoundingClientRect().top - container.getBoundingClientRect().top;
    if (dy < 0 || dy + next.offsetHeight > container.clientHeight) {
      container.scrollTop += dy - container.clientHeight * .35;
    }
  }
}
function setText(selector, text) {
  const el = $(selector);
  if (el.textContent !== text) el.textContent = text;
}
function paint(t, force = false) {
  if (!force && t === lastPaint) return;
  lastPaint = t;
  const match = matchTime(t);
  $("#match").hidden = !match;
  if (match) {
    setText("#match", match[0].duration < film.duration ? "To shorter edit" : "To longer edit");
    $("#match").title = "Match " + clock(match[1]) + " in " + match[0].title + " (T)";
  }
  setText("#time", clock(t));
  setText("#sourceTime", clock(sourceAt(t)));
  for (const button of all("[data-view]")) {
    const mode = button.dataset.view;
    if (mode !== "lesson") button.disabled = sourceAt(t) === null && mode !== "edit";
  }
  setText("#origin", tags[active(film.cuts, t)[1]] + " · " + clock(sourceAt(t)));
  $("#playhead").style.left = pct(t);
  $("#seek").value = t;
  $("#seek").setAttribute("aria-valuetext", clock(t));
  highlight($("#events"), active(film[tab], t)[0], true);
  const cue = active(film.cues, t);
  const spoken = cue && t < cue[1];
  highlight($("#transcript"), spoken ? cue[0] : undefined, !$("#search").value);
  $("#caption").hidden = !(showCC && spoken);
  setText("#caption", spoken && showCC ? cue[2] : "");
  for (const id of ["previewRail","programRail"]) {
    const el = byId(id);
    const current = [...el.children].findLast(part => Number(part.dataset.at) <= t);
    highlight(el, current?.dataset.at, false);
  }
}
function navigate(dir) {
  const here = time();
  const points = film[tab].map(r => r[0]);
  const target = dir < 0 ? points.findLast(p => p < here) ?? 0 :
                        points.find(p => p > here) ?? film.duration;
  seek(target);
}
function load(next, at = 0) {
  generation++;
  master.pause();
  running = false;
  film = next;
  const index = films.indexOf(next);
  paired = films.slice(index+1).concat(films.slice(0,index))
    .filter(f => f.desk === film.desk && f.program === film.program);
  selection = null;
  lastPaint = -1;
  pending = clamp(at, film.duration);
  clearLoop();
  status("");
  unavailable.clear();
  $("#play").disabled = false;
  document.title = film.title + " · FourCast Replay";
  $("h1").textContent = film.title;
  $("#lessonTitle").textContent = film.lessonTitle;
  $("#info").textContent = film.note;
  $("#total").textContent = clock(film.duration);
  $("#seek").max = film.duration;
  $("#search").value = "";
  $('[data-view="lesson"]').disabled = lessonEntry() === null;
  for (const name of ["edit", ...monitors]) {
    const el = player(name);
    el.src = film[name];
    el.defaultPlaybackRate = parseFloat($("#speed").value);
    el.load();
  }
  rails();
  listCues();
  transcript();
  angle(view === "lesson" ? "compare" : view);
  playButton();
}

function dialog(title) {
  master.pause();
  $("#contents").replaceChildren();
  $("#panelTitle").textContent = title;
  $("#panel").showModal();
  return $("#contents");
}
function library() {
  const list = dialog("All films · " + films.length);
  const options = paired.map(f => matchTime(time(), [f])).filter(Boolean);
  if (options.length) {
    list.append(node("p","This moment in other editions"));
    for (const [f, at] of options) {
      const option = rowButton(at, f.title);
      option.classList.add("other");
      option.onclick = () => { $("#panel").close(); matchEdition([f, at]); };
      list.append(option);
    }
    list.append(node("p","Start at the beginning"));
  }
  for (const f of films) {
    const item = rowButton(f.duration, f.title);
    item.classList.add("edition");
    item.classList.toggle("current", film === f);
    item.onclick = () => {
      $("#panel").close();
      if (film !== f) {
        load(f);
        location.hash = f.id;
      } else seek(0);
    };
    list.append(item);
  }
}
function notebook() {
  const at = Math.round(time()), source = sourceAt(at);
  const context = {film:film.id, sha256:film.digest, edit_ms:at, source_ms:source, view};
  const box = dialog("Review notes · " + clock(at));
  box.append(node("p", film.title + " · Source " + clock(source)));
  const text = node("textarea");
  text.rows = 3;
  text.maxLength = 1200;
  text.placeholder = "What would you change at this moment?";
  text.setAttribute("aria-label", "Review note");
  const actions = node("div", undefined, "actions");
  const add = node("button","Add note","primary");
  const save = node("button","Export all (" + notes.length + ")");
  save.disabled = !notes.length;
  add.onclick = () => {
    if (!text.value.trim()) return text.focus();
    notes.push({...context, note:text.value.trim()});
    notebook();
  };
  save.onclick = () => {
    const blob = new Blob([JSON.stringify({version:1,notes}, null, 2)], {type:"application/json"});
    const link = node("a");
    link.href = URL.createObjectURL(blob);
    link.download = "fourcast-review.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 5000);
  };
  actions.append(add, save);
  box.append(text, actions, node("p", "Notes stay in this tab. Export them before closing or reloading."));
  for (const n of notes) {
    const item = rowButton(n.edit_ms, n.film + " · " + n.note);
    item.onclick = () => {
      $("#panel").close();
      if (film.id !== n.film) {
        load(films.find(f => f.id === n.film), n.edit_ms);
        location.hash = n.film;
      } else seek(n.edit_ms);
      angle(n.view);
    };
    box.append(item);
  }
  text.focus();
}
function help() {
  const box = dialog("Keyboard shortcuts");
  for (const [key,label] of [
    ["Space","Play or pause"],["← / →","Seek five seconds"],[", / .","Step one frame at 30 fps"],
    ["J / L","Previous or next item in the selected list"],["R","Loop from two seconds before a cue to three seconds after"],
    ["T","Match this moment in another edition when both use this footage"],
    ["1 – 5","Compare, Desk, Program, Edit, Lesson"],["C / M","Captions or mute"],
    ["/","Search transcript"],["N","New timestamped note"],["F","Fullscreen"],["Esc","Close this window"]
  ]) {
    const p = node("p");
    p.append(node("kbd", key), label);
    box.append(p);
  }
  box.append(node("p","The edit supplies sound and captions in every view. Lesson jumps to the insert and returns to the edit when it ends. A hollow diamond marks a jump in source time."));
  if (film.note) box.append(node("p", film.note));
}
function fullscreen() {
  const change = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.();
  change?.catch(() => status("Fullscreen unavailable in this browser."));
}
all("[data-view]").forEach(el => el.onclick = () => angle(el.dataset.view));
all("[data-max]").forEach(el => el.onclick = () => angle(view === "compare" ? el.dataset.max : "compare"));
all("[data-tab]").forEach(el => el.onclick = () => {tab = el.dataset.tab; listCues();});
$("#match").onclick = () => matchEdition();
$("#seek").onpointermove = event => {
  const rect = event.target.getBoundingClientRect();
  const x = clamp(event.clientX - rect.left, rect.width);
  const t = Math.round(x * film.duration / rect.width);
  const hint = $("#hoverTime");
  hint.textContent = clock(t) + " · " + (film.roles[active(film.changes, t)[3] - 1]?.[0] || "Edit only");
  hint.hidden = false;
  hint.style.maxWidth = rect.width + "px";
  const half = hint.offsetWidth / 2;
  hint.style.left = Math.max(half, Math.min(rect.width - half, x)) + "px";
};
$("#seek").onpointerleave = () => $("#hoverTime").hidden = true;
$("#help").onclick = help;
$("#notes").onclick = notebook;
$("#library").onclick = library;
$("#close").onclick = () => $("#panel").close();
$("#search").oninput = transcript;
$("#play").onclick = toggle;
$("#prev").onclick = () => navigate(-1);
$("#next").onclick = () => navigate(1);
$("#loop").onclick = toggleLoop;
$("#seek").oninput = e => seek(Number(e.target.value));
$("#speed").onchange = el => master.playbackRate = parseFloat(el.target.value);
$("#mute").onclick = () => {
  master.muted = !master.muted;
  pressed($("#mute"), master.muted);
  icon($("#mute"), master.muted ? "silent" : "sound");
};
$("#cc").onclick = () => {
  showCC = !showCC;
  pressed($("#cc"), showCC);
  paint(time(), true);
};
$("#full").onclick = fullscreen;
document.addEventListener("keydown", event => {
  if ($("#panel").open || event.metaKey || event.ctrlKey || event.altKey ||
      event.target.closest("input,textarea,select,[contenteditable]")) return;
  if (event.key === " " && event.target.closest("button")) return;
  const key = event.key.toLowerCase();
  const actions = {
    " ":toggle, arrowleft:() => seek(time()-5000), arrowright:() => seek(time()+5000),
    ",":() => step(-1), ".":() => step(1), j:() => navigate(-1), l:() => navigate(1),
    t:matchEdition, r:toggleLoop, c:$("#cc").onclick, m:$("#mute").onclick, n:notebook, f:fullscreen,
    "?":help, "/":() => $("#search").focus()
  };
  if (/^[1-5]$/.test(key)) actions[key] = () => all("[data-view]")[Number(key)-1].click();
  if (Object.hasOwn(actions,key)) {
    event.preventDefault();
    actions[key]();
  }
});
function route() {
  const [id, offset] = location.hash.slice(1).split("@");
  const next = films.find(f => f.id === id) || films[0];
  const ms = /^\d{1,7}$/.test(offset) ? Number(offset) : 0;
  if (next !== film) load(next, ms);
  else if (offset !== undefined) seek(ms);
}
window.addEventListener("hashchange", route);
window.addEventListener("resize", ticks);
route();
})();

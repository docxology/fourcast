import {icon} from "./icons.js";

export function mixer({$, el, button, act, request, current, prefs, dialog, fixed}) {
  let channels = new Map();
  const rendered = {};
  function level(value) { return Math.min(100,Math.max(0,(value + 60)/.6)); }
  function paintMixer() {
    const state = current();
    const stamp = JSON.stringify(state.mixer.map(ch => [ch.id,ch.name]));
    if (stamp !== rendered.mixer) {
      channels = new Map();
      rendered.mixer = stamp;
      $("mixer").replaceChildren();
      if (!state.mixer.length) $("mixer").append(el("p","Waiting for active OBS audio inputs…","empty"));
      state.mixer.forEach(({name,id}) => {
        const row = el("div","","channel");
        const mic = el("div","","mic");
        mic.title = name;
        mic.append(icon(/mic|quadcast/i.test(name) ? "mic" : /play/i.test(name) ? "play" : "headphones"),el("span",name));
        const meters = el("div","","meters");
        const bars = [el("i"),el("i")];
        meters.append("L",bars[0],el("span","R"),bars[1]);
        const readout = el("output");
        const range = el("input");
        Object.assign(range,{type:"range",min:-60,max:6,step:.5});
        range.setAttribute("aria-label", name + " gain in dB");
        const mute = button("",() => act("mute",{name,input:id,mute:!channel.data.mute}),"icon");
        row.append(mic,meters,readout,mute,range);
        const channel = {row,bars,range,readout,mute,meters};
        range.onpointerdown = () => channel.drag = {previous:channel.data.db, guard:current()?.guard};
        range.onpointercancel = () => { channel.drag = null; };
        range.onpointerup = () => setTimeout(() => channel.drag = null,0);
        range.oninput = () => showFader(channel,Number(range.value));
        range.onchange = () => {
          const prior = channel.drag || {previous:channel.data.db, guard:current()?.guard};
          channel.drag = null;
          act("volume",{name,input:id,db:Number(range.value),previous:prior.previous},prior.guard);
        };
        channels.set(name,channel);
        $("mixer").append(row);
      });
    }
    for (const data of state.mixer) {
      const channel = channels.get(data.name);
      const {mute} = channel;
      channel.data = data;
      if (!channel.drag) showFader(channel,data.db);
      mute.classList.toggle("muted",data.mute);
      mute.title = (data.mute ? "Unmute " : "Mute ") + data.name + " across all scenes";
      mute.setAttribute("aria-label",mute.title);
      mute.replaceChildren(icon(data.mute ? "mute":"sound"));
    }
  }
  function showFader(channel,db) {
    channel.range.value = db;
    channel.range.style.setProperty("--vol",((Number(channel.range.value)+60)/66*100) + "%");
    channel.readout.value = fixed(db) + " dB";
  }
  let sampling = false;
  async function sample() {
    if (!current() || document.hidden || sampling || !prefs.mixerPanel) return;
    sampling = true;
    try {
      const values = await request("meters").catch(() => ({}));
      for (const [name,channel] of channels) {
        const reading = values[name];
        channel.bars.forEach((bar,index) => {
          const db = reading?.levels?.[index];
          bar.style.setProperty("--level",(Number.isFinite(db) ? level(db) : 0) + "%");
        });
        channel.row.classList.toggle("noSample",!reading);
        channel.meters.title = !reading ? "Waiting for meter data" : "Input peak " + fixed(reading?.input) + " dBFS · Post-fader " +
          (reading?.levels || []).map(n => fixed(n)).join(" / ") + " dBFS";
      }
    } finally { sampling = false; }
  }
  $("routing").onclick = () => {
    const body = dialog("Audio routing");
    body.append(el("p","Mute and gain affect every scene using the input. Confirm the delivery track in OBS."));
    for (const ch of current()?.mixer || []) {
      const row = el("div");
      row.append(el("strong",ch.name),el("p","Tracks " + (ch.tracks.join(", ") || "off") + " · Monitor " +
        ch.monitor + (ch.mute ? " · Muted" : "")));
      body.append(row);
    }
  };
  setInterval(sample,150);
  return {paint:paintMixer, clear() {channels.clear(); rendered.mixer = null;}};
}

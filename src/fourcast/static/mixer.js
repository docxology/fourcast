import {icon} from "./icons.js";

export function mixer({$, el, button, act, request, current, prefs, dialog, fixed}) {
  let channels = new Map();
  const rendered = {};
  function level(value) { return Math.min(100,Math.max(0,(value + 60)/.6)); }
  function trace(channel,reading,time) {
    const {plot,points}=channel;
    const ctx=plot.getContext("2d");
    ctx.clearRect(0,0,plot.width,plot.height);
    if (!reading) {points.length=0;return;}
    const peaks=reading.levels.filter(Number.isFinite);
    points.push([time,reading.input,peaks.length?Math.max(...peaks):null]);
    while(points.length && points[0][0]<time-8000) points.shift();
    for(const [field,color] of [[1,"#8d939b"],[2,"#ff7280"]]) {
      ctx.beginPath();ctx.lineWidth=2;ctx.strokeStyle=color;
      let last=-Infinity;
      for(const sample of points) {
        if (!Number.isFinite(sample[field])) {last=-Infinity;continue;}
        const x=plot.width*(1-(time-sample[0])/8000), y=plot.height*(1-level(sample[field])*.01);
        if(sample[0]-last>500) ctx.moveTo(x,y);else ctx.lineTo(x,y);
        last=sample[0];
      }
      ctx.stroke();
    }
  }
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
        const plot=el("canvas","","trace");plot.width=168;plot.height=46;
        plot.title="Last 8 s · input peak in gray · post-fader peak in red";
        plot.setAttribute("aria-hidden","true");mic.append(plot);
        const meters = el("div","","meters");
        const bars = [el("i"),el("i")];
        meters.append("L",bars[0],el("span","R"),bars[1]);
        const readout = el("output");
        const range = el("input");
        Object.assign(range,{type:"range",min:-60,max:6,step:.5});
        range.setAttribute("aria-label", name + " gain in dB");
        const mute = button("",() => act("mute",{name,input:id,mute:!channel.data.mute}),"icon");
        row.append(mic,meters,readout,mute,range);
        const channel = {row,bars,range,readout,mute,meters,plot,points:[]};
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
  let sampling = false, lastSample=-Infinity, generation=0;
  function expire(){
    generation++;lastSample=-Infinity;
    for(const channel of channels.values()) {
      channel.row.classList.add("noSample");
      channel.meters.title="Waiting for meter data";
      channel.bars.forEach(bar=>bar.style.setProperty("--level","0%"));
      trace(channel,null);
    }
  }
  async function sample() {
    if (lastSample!==-Infinity && (performance.now()-lastSample>1500 || !prefs.mixerPanel)) expire();
    if (!current() || document.hidden || sampling || !prefs.mixerPanel) return;
    const active=channels,version=generation;
    sampling = true;
    try {
      const values = await request("meters").catch(() => ({}));
      if (document.hidden || !prefs.mixerPanel || active!==channels || version!==generation) return;
      lastSample=performance.now();
      for (const [name,channel] of channels) {
        const reading = Object.hasOwn(values,name) && Array.isArray(values[name]?.levels) ? values[name] : null;
        trace(channel,reading,lastSample);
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
    body.append(el("p","Mute and gain affect every scene using the input. The eight-second traces show input peak in gray and post-fader peak in red. Confirm the delivery track in OBS."));
    if(current()?.mode==="rehearsal")body.append(el("p","Meters are simulated. The Playback fader controls local lesson sound up to 0 dB."));
    for (const ch of current()?.mixer || []) {
      const row = el("div");
      row.append(el("strong",ch.name),el("p","Tracks " + (ch.tracks.join(", ") || "off") + " · Monitor " +
        ch.monitor + (ch.mute ? " · Muted" : "")));
      body.append(row);
    }
  };
  setInterval(sample,150);
  return {paint:paintMixer, expire, clear() {expire();channels.clear(); rendered.mixer = null;}};
}

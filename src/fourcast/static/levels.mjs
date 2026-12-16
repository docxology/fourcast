// Comparing observed peak envelopes stores neither samples of speech nor a device identity on disk.
export function windowPeaks(points, since, now) {
  let input=null, post=null, samples=0;
  for(const [at,x,y] of points) {
    if (at<=since || now-at>8000 || at>now) continue;
    if (Number.isFinite(x)) input=input===null?x:Math.max(input,x);
    if (Number.isFinite(y)) post=post===null?y:Math.max(post,y);
    samples++;
  }
  return samples ? {input,post} : null;
}

export function soundCheck({el,button,body,current,channels,fresh,fixed,visible}) {
  const controls=el("div","","line"), status=el("p"), table=el("div","","passGrid");
  table.setAttribute("aria-live","off");
  const note=el("p","Host speaks alone. Wait for levels to settle, then hold A. Repeat with the guest and hold B. Each window shows input / post-fader peaks in dBFS.");
  const legend=el("p","Each hold starts a new window of up to eight seconds. Input covers all channels, post-fader the first two. Mute and gain affect shared inputs. A dash means no finite peak. Waiting means no fresh sample. Close to discard holds.");
  body.append(note,controls,status,table,legend);
  if (current()?.mode==="rehearsal") body.append(el("p","Simulated signals. The Playback fader controls local lesson sound up to 0 dB."));
  status.setAttribute("role","status");
  let signature, rows=[], since=0, a=null, b=null;
  const holdA=button("Hold A",()=>hold(0)), holdB=button("Hold B",()=>hold(1));
  controls.append(holdA,holdB,button("Clear passes",()=>reset("Both holds cleared.")));
  function reset(message) {
    a=b=null; since=performance.now();
    status.textContent=message;
    paint();
  }
  const format=value=>value ? fixed(value.input)+" / "+fixed(value.post) : "Waiting";
  function build(state) {
    rows=[];
    table.replaceChildren();
    for (const ch of state.mixer) {
      const row=el("div","","passRow"), source=el("div");
      const path=el("small","Tracks "+(ch.tracks.join(", ")||"off")+" · Monitor "+ch.monitor+" · "+
        (ch.mute?"Muted":fixed(ch.db)+" dB"));
      source.append(el("strong",ch.name),path);
      row.append(source);
      const cells=["Window","Pass A","Pass B"].map(label=>{
        const cell=el("div"), value=el("span","—");
        cell.append(el("small",label),value);
        row.append(cell);
        return value;
      });
      rows.push({name:ch.name,cells});
      table.append(row);
    }
  }
  function hold(slot) {
    const values=paint();
    if (!values || !values.some(Boolean)) return;
    if (slot===0) a=values; else b=values;
    since=performance.now();
    status.textContent="Held "+(slot===0?"A":"B")+" · new window started.";
    paint();
  }
  function paint() {
    if (!table.isConnected) return null;
    const state=current(), ready=state && fresh() && visible();
    if (!ready) {
      holdA.disabled=holdB.disabled=true;
      if (signature!==undefined) {signature=undefined;a=b=null;table.replaceChildren();}
      const message=visible()?"Waiting for current routing. Holds cleared.":"Show the mixer in Desk settings to sample levels.";
      if (status.textContent!==message) status.textContent=message;
      return null;
    }
    const key=JSON.stringify([state.profile,state.collection,state.mixer.map(
      ({id,name,tracks,monitor,mute,db})=>[id,name,tracks,monitor,mute,db])]);
    if (signature!==key) {
      const changed=signature!==undefined;
      signature=key; since=performance.now();a=b=null;
      build(state);
      status.textContent=!rows.length?"No active inputs.":changed?"Mixer changed. Holds cleared.":"Check the delivery track in OBS.";
    }
    const now=performance.now();
    const values=rows.map(({name,cells},i)=>{
      const points=channels().get(name)?.points;
      const value=points?.length && now-points.at(-1)[0]<1500 ? windowPeaks(points,since,now) : null;
      const text=[format(value),a?format(a[i]):"—",b?format(b[i]):"—"];
      cells.forEach((cell,k)=>{if(cell.textContent!==text[k]) cell.textContent=text[k];});
      return value;
    });
    holdA.disabled=holdB.disabled=!values.some(Boolean);
    return values;
  }
  paint();
  return ()=>{if(!table.isConnected)return false;paint();return true;};
}

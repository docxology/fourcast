import {MAX_BYTES, validate, portable, bind, timestamp, chapters} from "./bundles.mjs";

export function download(filename, data) {
  const text = typeof data === "string" ? data : JSON.stringify(data,null,2);
  const url = URL.createObjectURL(new Blob([text],{type:"application/octet-stream"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(url),10000);
}

// A tab-local production log and a portable show plan have deliberately separate lifetimes.
export function workspace({$, el, button, dialog, close, toast, getPlan, setPlan, request}) {
  let show, title, run;
  const empty = () => ({start:null,entries:[]});
  const persist = () => sessionStorage.setItem(show, JSON.stringify({title,run}));
  const seconds = () => run?.start == null ? 0 : Math.max(0,Math.floor((Date.now()-run.start)/1000));

  function tick() {
    $("runTime").textContent = timestamp(seconds());
  }
  function paint() {
    $("showTitle").textContent = title;
    $("startClock").hidden = run.start != null;
    $("runTime").hidden = run.start == null;
    $("mark").disabled = run.start == null;
    $("notes").textContent = "Log (" + run.entries.length + ")";
    tick();
  }
  setInterval(tick,500);
  $("startClock").onclick = () => {
    run.start=Date.now();
    persist();
    paint();
    toast("Run clock started. OBS outputs are unchanged.");
  };
  function mark(kind,text) {
    if (run.start == null || !text.trim()) return;
    const t = seconds();
    if (kind==="chapter" && run.entries.some(e=>e.seconds===t && e.kind===kind)) {
      toast("Already marked this second.");
      return;
    }
    run.entries.push({kind,seconds:t,text:text.trim()});
    persist();
    paint();
    toast(timestamp(t) + " · " + text.trim());
  }
  $("mark").onclick = () => mark("chapter",getPlan().segment || "Chapter");
  $("notes").onclick = () => {
    const original = run;
    const body = dialog("Run log");
    const input = el("input");
    input.type="text";
    input.maxLength=300;
    input.placeholder="Note or custom chapter";
    input.setAttribute("aria-label",input.placeholder);
    const lines = el("div","","logEntries");
    const refresh = () => {
      lines.replaceChildren();
      for (const entry of run.entries) {
        const row = el("div","","logEntry");
        row.append(el("code",timestamp(entry.seconds)),el("span",entry.kind),el("strong",entry.text));
        const remove = button("Remove",()=>{
          if (run!==original) return;
          run.entries=run.entries.filter(e=>e!==entry);
          persist(); paint(); refresh();
        });
        row.append(remove);
        lines.append(row);
      }
    };
    const add = el("div","","line");
    for (const kind of ["note","chapter"]) {
      const b = button("Add "+kind,()=>{
        if (run!==original) return;
        mark(kind,input.value);
        input.value="";
        refresh();
      });
      b.disabled = run.start==null;
      add.append(b);
    }
    const actions=el("div","","line");
    actions.append(button("Reset log",()=>{
      if (original!==run) return;
      const prompt=dialog("Clear marks and stop this clock?");
      prompt.append(el("p","Download anything you need first. The plan and OBS will stay unchanged."),
        button("Cancel",close),button("Clear run log",()=>{
          if (original===run) {run=empty();persist();paint();}
          close();
        },"warning"));
    }),button("Chapter text",()=>download("chapters.txt",chapters(original.entries))),
      button("Export log",()=>download("run.fourcast-log.json",original),"primary"));
    body.append(el("p",run.start==null ? "Start the run clock on the desk to make marks." :
      "These are rough times from your local clock. Check them against the recording before publishing."),
      input,add,lines,actions);
    refresh();
  };

  function mapRoles(bundle, before) {
    const {catalog,rehearsal}=getPlan();
    const body=dialog("Bind scenes");
    const selects=new Map();
    const total=bundle.segments.reduce((sum,s)=>sum+s.minutes,0);
    body.append(el("strong",bundle.title),el("p",bundle.segments.length+" segments · "+total+
      " min. Replace the rundown and reset its timer. Your run log stays in this tab."));
    for (const role of new Set(bundle.segments.map(s=>s.role))) {
      const label=el("label",role,"binding");
      const select=el("select");
      select.append(new Option("Choose scene",""));
      for (const [id,name] of catalog) select.append(new Option(name,id));
      if (rehearsal && catalog.has(role)) select.value=role;
      label.append(select);
      body.append(label);
      selects.set(role,select);
    }
    const preview=el("details");
    preview.append(el("summary","Inspect agenda"));
    for (const s of bundle.segments) preview.append(el("p",s.label+" · "+s.minutes+" min · "+s.role));
    const error=el("p","","warning");
    body.append(preview,error,button("Load rundown",()=>{
      if (before!==show || !getPlan().connected) { close();return; }
      try {
        const roles=new Map([...selects].map(([r,select])=>[r,select.value]));
        const plan=bind(bundle,roles,getPlan().catalog);
        title=bundle.title;
        setPlan(plan);
        sessionStorage.setItem("launchConsumed","1");
        persist(); paint(); close();
        toast("Rundown loaded. Cue a segment when ready.");
      } catch (e) {error.textContent=e.message;}
    },"primary"));
  }

  $("bundles").onclick=()=>{
    const before=show;
    const body=dialog("Stream bundles");
    const message=el("p");
    body.append(el("p","Load a portable agenda. Scene bindings stay on this machine. Loading a bundle never changes OBS."));
    async function load(file) {
      try {
        if (file.size>MAX_BYTES) throw Error("Use a JSON file up to 128 KiB.");
        const data=validate(JSON.parse(await file.text()));
        if (message.isConnected && before===show && $("dialog").open) mapRoles(data,before);
      } catch (error) {
        message.textContent=error instanceof SyntaxError ? "Invalid JSON file." : error.message;
      }
    }
    for (const [id,label] of [["interview","Guest interview"],["roundtable","Roundtable"],["review","ReviewStream · Year in review"]]) {
      body.append(button(label,async()=>{
        try {
          const r=await fetch("/examples/"+id+".json",{redirect:"error"});
          if (!r.ok) throw Error();
          await load(await r.blob());
        } catch {message.textContent="Example unavailable. Check the installation.";}
      }));
    }
    const input=el("input");
    input.type="file";
    input.accept=".json,application/json";
    input.setAttribute("aria-label","Import JSON bundle");
    input.onchange=()=>{if (input.files.length) load(input.files[0]);};
    const name=el("input");
    name.type="text";
    name.value=title;
    name.maxLength=80;
    name.setAttribute("aria-label","Bundle title");
    const local=button("Save local bindings",()=>{});
    local.hidden=true;
    const privacy=el("p","This separate file contains your OBS profile, collection and scene IDs. Keep it local.");
    privacy.hidden=true;
    name.oninput=()=>{local.hidden=privacy.hidden=true;};
    body.append(el("strong","Import a JSON file"),input,el("strong","Save a portable copy"),name,
      el("p","Check the title and segment labels for private details. This export omits scene names, IDs and run notes."),
      button("Export bundle",()=>{
        if (before!==show) return;
        try {
          const data=portable(name.value,getPlan().list);
          if (new Blob([JSON.stringify(data,null,2)]).size>MAX_BYTES) throw Error("Reduce label lengths or the number of segments.");
          download("show.fourcast.json",data);
          title=data.title;persist();paint();
          const {list,profile,collection}=getPlan();
          const scenes=list.map(r=>r.id);
          local.hidden=privacy.hidden=false;
          local.onclick=async()=>{
            const bytes=new TextEncoder().encode(JSON.stringify(data,null,2));
            const digest=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
            const sha256=Array.from(digest,n=>n.toString(16).padStart(2,"0")).join("");
            download("local.fourcast-bindings.json",{profile,collection,scenes,sha256});
          };
        } catch(e) {message.textContent=e.message;}
      },"primary"),privacy,local,message);
  };
  let loading=false, retryAt=0;
  async function startup(id) {
    if (loading || performance.now()<retryAt || sessionStorage.getItem("launchConsumed")) return;
    loading=true;
    try {
      const data=await request("launch");
      if (show!==id || !getPlan().connected) return;
      if (!data) {sessionStorage.setItem("launchConsumed","1");return;}
      const bundle=validate(data.bundle);
      const {catalog,rehearsal,profile,collection}=getPlan();
      const local=data.binding;
      if (local && (local.collection!==collection || local.profile!==profile ||
          local.scenes.some(scene=>!catalog.has(scene)))) {
        retryAt=performance.now()+4000;
        toast("Binding unavailable. Check Preflight.");
        return;
      }
      if (!local && !rehearsal) {
        mapRoles(bundle,id);
        sessionStorage.setItem("launchConsumed","1");
        return;
      }
      const rows=bundle.segments.map(({role,minutes,label},i)=>({
        id:local ? local.scenes[i] : role, label, seconds:minutes*60
      }));
      if (rows.some(row=>!catalog.has(row.id))) {
        mapRoles(bundle,id);
      } else {
        title=bundle.title;
        setPlan(rows);persist();paint();
      }
      sessionStorage.setItem("launchConsumed","1");
    } catch {retryAt=performance.now()+6000;toast("Could not open the launch bundle. Use Bundles to review it.");}
    finally {loading=false;}
  }
  return id=>{
    $("bundles").disabled=!id;
    if (!id) return;
    if (id===show) {startup(id);return;}
    if (show && $("dialog").open) close();
    $("startClock").disabled=$("notes").disabled=false;
    show=id;
    const saved=JSON.parse(sessionStorage.getItem(show) || "null");
    title=saved?.title || "Untitled show";
    run=saved?.run || empty();
    paint();
    startup(id);
  };
}

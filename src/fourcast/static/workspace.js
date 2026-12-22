import {MAX_BYTES, validate, portable, bind, timestamp, parseBundle, validLabel} from "./bundles.mjs";
import {storage} from "./session.js";
import {emptyRun, elapsedSeconds, toggleClock, restoreWorkspace, parseMarkTime, checkedEntry, chapterText} from "./logbook.mjs";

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
  let show, title, run, generation=0;
  const persist = () => storage.setItem(show, JSON.stringify({title,run}));

  const runTime=()=>run?.start==null ? null : elapsedSeconds(run);
  function tick() {
    const value = timestamp(elapsedSeconds(run));
    $("runTime").textContent = (run?.pausedAt != null ? "⏸ " : "") + value;
    if ($("logClock")) $("logClock").textContent = value;
  }
  function paint() {
    $("showTitle").textContent = title;
    $("startClock").hidden = run.start != null;
    $("runTime").hidden = run.start == null;
    $("mark").disabled = run.start == null;
    $("notes").textContent = "Log (" + run.entries.length + ")";
    tick();
  }
  function save() { persist(); paint(); }
  setInterval(tick,500);
  $("startClock").onclick = () => {
    if (!run || run.start != null) return;
    toggleClock(run);
    save();
    toast("Run clock started. OBS outputs are unchanged.");
  };
  function mark(kind,text) {
    if (run?.start == null) return false;
    try {
      const seconds = elapsedSeconds(run);
      run.entries.push(checkedEntry(run.entries,{kind,seconds,text}));
      save();
      toast(timestamp(seconds) + (kind==="note" ? " · Private note saved" : " · Chapter saved"));
      return true;
    } catch (error) {
      toast(error.message);
      return false;
    }
  }
  $("mark").onclick = () => mark("chapter",getPlan().segment || "Chapter");
  $("notes").onclick = () => {
    const original = run;
    const body = dialog("Run log");
    const current = () => run===original && clock.isConnected;
    const clock = el("strong");
    clock.id = "logClock";
    const controls = el("div","","line");
    const toggle = button("",()=>{
      if (!current()) return;
      toggleClock(run);
      save();
      updateClock();
    });
    controls.append(clock,toggle);
    const field = (label,type="text") => {
      const node = el("input");
      node.type=type;
      node.placeholder=label;
      node.setAttribute("aria-label",label);
      return node;
    };
    const input = field("Note or custom chapter");
    input.maxLength=300;
    const search = field("Search log","search");
    const lines = el("div","","logEntries");
    const add = el("div","","line");
    const warning = el("p","","warning");
    warning.setAttribute("role","alert");
    let removed;
    const undo = button("Undo removal",()=>{
      if (!current() || !removed) return;
      try {
        const {index,entry}=removed;
        run.entries.splice(index,0,checkedEntry(run.entries,entry));
        removed=null;
        commit();
      } catch (error) {warning.textContent=error.message;}
    });
    add.append(undo);
    for (const kind of ["note","chapter"]) {
      add.append(button("Add "+kind,()=>{
        if (!current()) return;
        if (mark(kind,input.value)) {
          input.value="";
          search.value="";
          refresh();
          lines.scrollTop=lines.scrollHeight;
          input.focus();
        } else {
          warning.textContent=kind==="chapter" && input.value.trim() ?
            "Check the title and make sure this second is free." : "Enter a single line of text.";
        }
      }));
    }

    function updateClock() {
      toggle.textContent=run.start==null ? "Start clock" : run.pausedAt==null ? "Pause clock" : "Resume clock";
      input.disabled=run.start==null;
      for (const b of add.children) b.disabled=input.disabled;
      tick();
    }

    const offset = field("Recording offset in seconds");
    offset.value="0";
    const sample = el("pre","","logPreview");
    const review = el("div","","logEdit");
    const offsetLabel=el("label","Offset in seconds","binding");
    offsetLabel.append(offset);
    const preview=button("Preview chapters",()=>{
      if (review.hidden) {
        review.hidden=false;
        preview.textContent="Use original times";
        review.append(offsetLabel,el("p","Add seconds to each chapter. If recording started 8 seconds late, enter -8. Edits and pauses may need individual corrections."),sample);
        offset.select();
      } else {
        review.hidden=true;
        review.replaceChildren();
        offset.value="0";
        preview.textContent="Preview chapters";
      }
      renderPreview();
    });
    review.hidden=true;
    const exportText=button("Chapter text",()=>{
      if (!current()) return;
      const text=renderPreview();
      if (text) download("chapters.txt",text);
    });
    function renderPreview() {
      exportText.disabled=true;
      try {
        const text=chapterText(run.entries,offset.value);
        sample.classList.remove("warning");
        sample.textContent=text || "Add a chapter to preview its time.";
        exportText.disabled=!text;
        return text;
      } catch (error) {
        sample.classList.add("warning");
        sample.textContent=error.message;
      }
    }
    offset.oninput=renderPreview;

    function lockExports(value) {
      for (const node of exportsLine.children) node.disabled=value;
      preview.disabled=offset.disabled=value;
    }
    function edit(row,entry) {
      lockExports(true);
      const pane=el("div","","logEdit");
      const time=field("Run time (HH:MM:SS)");
      time.value=timestamp(entry.seconds);
      const text=field("Edit "+entry.kind+" text");
      text.maxLength=300;
      text.value=entry.text;
      const actions=el("div","","line");
      const error=el("p","","warning");
      error.setAttribute("role","alert");
      actions.append(button("Cancel",refresh),button("Save changes",()=>{
        if (!current() || !pane.isConnected) return;
        try {
          const updated=checkedEntry(run.entries,{
            kind:entry.kind,text:text.value,seconds:parseMarkTime(time.value)
          },entry);
          Object.assign(entry,updated);
          search.value="";
          commit();
        } catch (e) {error.textContent=e.message;}
      },"primary"));
      pane.append(el("strong",entry.kind==="note" ? "Private note" : "Chapter"),time,text,error,actions);
      row.replaceWith(pane);
      // Keep the editor intact until the operator saves or cancels.
      for (const node of lines.querySelectorAll(".logTools button")) node.disabled=true;
      for (const node of add.children) node.disabled=true;
      search.disabled=input.disabled=toggle.disabled=true;
      text.focus();
    }
    function commit() { save(); refresh(); }
    function refresh() {
      lockExports(false);
      lines.replaceChildren();
      warning.textContent="";
      toggle.disabled=search.disabled=false;
      updateClock();
      undo.hidden=!removed;
      renderPreview();
      const query=search.value.trim().toLowerCase();
      run.entries.forEach((entry,index)=>{
        const time=timestamp(entry.seconds);
        if (!(entry.kind+" "+entry.text+" "+time).toLowerCase().includes(query)) return;
        const row=el("div","","logEntry");
        row.dataset.kind=entry.kind;
        const tools=el("div","","line logTools");
        tools.append(button("Edit",()=>edit(row,entry)),button("Remove",()=>{
          if (!current() || run.entries[index]!==entry) return;
          removed={entry,index};
          run.entries.splice(index,1);
          commit();
        }));
        row.append(el("code",time),el("span",entry.kind),el("strong",entry.text),tools);
        lines.append(row);
      });
      if (!lines.childElementCount) lines.append(el("p",query ? "No matching marks." : "No marks yet."));
    }
    search.oninput=refresh;
    const exportsLine=el("div","","line");
    exportsLine.append(button("Reset log",()=>{
      if (!current()) return;
      const prompt=dialog("Clear marks and stop this clock?");
      prompt.append(el("p","Download anything you need first. The plan and OBS will stay unchanged."),
        button("Cancel",close),button("Clear run log",()=>{
          if (original===run) {run=emptyRun();save();}
          close();
        },"warning"));
    }),exportText,button("Export log",()=>{
      if (current()) download("run.fourcast-log.json",{start:run.start,entries:run.entries});
    },"primary"));
    body.append(controls,el("p","The local clock is independent of OBS. Chapter text excludes notes. Export log includes private notes. Search only filters this view."),
      input,add,warning,search,lines,preview,review,exportsLine);
    refresh();
  };

  function mapRoles(bundle, before, digest, lesson) {
    const {catalog,rehearsal}=getPlan();
    const body=dialog("Bind scenes");
    const selects=new Map();
    const total=bundle.segments.reduce((sum,s)=>sum+s.minutes,0);
    body.append(el("strong",bundle.title),el("p",bundle.segments.length+" segments · "+total+
      " min. Replace the rundown and reset its timer. Q&A starts fresh. You can export the last queue. The run log stays in this tab."));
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
    const strip=el("div","","durationStrip");
    strip.setAttribute("aria-hidden","true");
    const preview=el("details","","agendaPlan");
    preview.append(el("summary","Inspect agenda"));
    let at=0;
    for (const s of bundle.segments) {
      const block=el("span");
      block.style.flexGrow=String(s.minutes);
      block.title=timestamp(at)+" · "+s.label+" · "+s.minutes+" min";
      strip.append(block);
      const item=el("p");
      item.append(el("time",timestamp(at)),el("span",s.label),el("small",s.role+" · "+s.minutes+" min"));
      preview.append(item);
      at+=s.minutes*60;
    }
    body.append(strip);
    const error=el("p","","warning");
    body.append(preview,error,button("Load rundown",()=>{
      if (getPlan().lockedLesson) {error.textContent="Relaunch to replace a bound lesson agenda.";return;}
      if (before!==show || !getPlan().connected) {error.textContent="Reconnect to this show before loading.";return;}
      try {
        const roles=new Map([...selects].map(([r,select])=>[r,select.value]));
        const plan=bind(bundle,roles,getPlan().catalog);
        title=bundle.title;
        setPlan(plan,digest,lesson);
        storage.setItem("launchConsumed","1");
        save(); close();
        toast("Rundown loaded. Cue a segment when ready.");
      } catch (e) {error.textContent=e.message;}
    },"primary"));
  }

  $("bundles").onclick=()=>{
    const before=show;
    const body=dialog("Stream bundles");
    const message=el("p","","warning");
    message.setAttribute("role","alert");
    const active=()=>message.isConnected && before===show && $("dialog").open;
    body.append(el("p","Load a portable agenda. Scene bindings stay on this machine. Loading a bundle never changes OBS."));
    if (storage.getItem("launchPending") && !storage.getItem("launchConsumed")) {
      body.append(button("Resume launch bundle",async()=>{
        const serial=++selection;
        try {
          const data=await request("launch");
          if(!active() || serial!==selection) return;
          if (!data) throw Error("Launch bundle unavailable.");
          const bundle=validate(data.bundle);
          if (!data.binding) return mapRoles(bundle,before,data.sha256,data.lesson);
          const bound=data.binding;
          const pane=dialog("Load launch plan?");
          pane.append(el("strong",bundle.title),
            el("p","Replace the rundown and reset its timer and Q&A. The run log stays in this tab."),
            button("Cancel",close),button("Load bound plan",()=>{
              const plan=getPlan();
              if(before!==show || !plan.connected || bound.profile!==plan.profile ||
                bound.collection!==plan.collection || bound.scenes.length!==bundle.segments.length ||
                bound.scenes.some(k=>!plan.catalog.has(k))) {
                pane.append(el("p","Check the launch binding in Preflight."));return;
              }
              title=bundle.title;
              setPlan(bundle.segments.map(({minutes,label},i)=>({id:bound.scenes[i],label,seconds:minutes*60})),data.sha256,data.lesson);
              save();storage.setItem("launchConsumed","1");close();
            },"primary"));
        } catch(e) { if(active()) message.textContent="Launch bundle unavailable. Check the connection."; }
      }));
    }
    if(getPlan().lockedLesson)body.append(el("p","This lesson is bound to the launch agenda. Relaunch to change shows."));
    let selection=0;
    async function load(source) {
      if(getPlan().lockedLesson){message.textContent="Relaunch to replace a bound lesson agenda.";return;}
      const serial=++selection;
      message.textContent="";
      try {
        const file=await source();
        if (file.size>MAX_BYTES) throw Error("Use a JSON file up to 128 KiB.");
        const bytes=await file.arrayBuffer();
        const data=parseBundle(bytes);
        const hash=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
        const digest=Array.from(hash,n=>n.toString(16).padStart(2,"0")).join("");
        if (serial===selection && active()) mapRoles(data,before,digest);
      } catch (error) {
        if (serial===selection && active()) message.textContent=error instanceof SyntaxError ? "Invalid JSON file." : error.message;
      }
    }
    const selectExample=(id,label)=>button(label,()=>load(async()=>{
      const r=await fetch("/examples/"+id+".json",{redirect:"error"});
      if (!r.ok) throw Error("Example unavailable. Check the installation.");
      return r.blob();
    }));
    const feature=el("section","","solarKit");
    const image=el("img");
    image.src="/kits/synthobs.jpg";
    image.alt="SynthOBS eclipse opening slate";
    const kit=el("a","Download media kit");
    kit.href="/kits/synthobs.zip";
    kit.download="SynthOBS.zip";
    const detail=el("div");
    detail.append(selectExample("synthobs","SynthOBS · Solar wind"),el("p","18 min · 7 segments · NOAA replay"),kit);
    feature.append(image,detail);
    body.append(feature);
    const library=el("section","","showLibrary");
    const search=el("input");
    search.type="search";
    search.placeholder="Find a show, episode or scene role";
    search.setAttribute("aria-label","Search examples");
    const header=el("div","","libraryHead");
    const count=el("span","Loading examples…");
    count.setAttribute("role","status");
    const all=el("a","Download library");
    all.href="/kits/library.zip";
    all.download="FourCast.zip";
    header.append(count,all);
    const cards=el("div","","libraryCards");
    library.append(header,search,cards);
    body.append(library);
    fetch("/catalog.json",{redirect:"error"}).then(r=>{
      if (!r.ok) throw Error();
      return r.json();
    }).then(entries=>{
      if (!active()) return;
      function draw() {
        const q=search.value.trim().toLowerCase();
        const rows=entries.filter(row=>[row.id,row.title,...row.roles].join(" ").toLowerCase().includes(q));
        feature.hidden=!!q;
        cards.replaceChildren();
        count.textContent=rows.length+" of "+entries.length+" shows";
        let group="";
        for (const row of rows) {
          if (!q && row.id==="synthobs") continue;
          if (row.group!==group) {
            group=row.group;
            cards.append(el("h3",group==="Shows" ? "Standalone shows" : group));
          }
          const card=el("div","","libraryRow");
          const title=row.title.replace(/^DAF ReviewStream 2026 · /,"");
          const choose=selectExample(row.id,title);
          const fork=el("a","Fork ZIP");
          fork.href="/fork/"+row.id+".zip";
          fork.download=row.id+".zip";
          fork.setAttribute("aria-label","Fork "+row.title);
          const info=el("small",row.minutes+" min  ·  "+row.count+" segments  ·  "+row.roles.length+" roles");
          if (row.id==="synthobs-current") info.textContent+=" · SynthOBS reader required for current data · Rehearsal uses replay";
          card.append(choose,info,fork);
          if (row.id==="review-2026") {
            const deck=el("a","Open presenter deck ↗","reviewDeck");
            deck.href="/review-2026";
            deck.target="_blank";
            deck.rel="noopener noreferrer";
            info.textContent+=" · 130 papers + 11 companions";
            card.append(deck);
          }
          if (row.id==="aii-2026" || row.id==="aii-screening") {
            const links=el("div","","reviewDeck");
            const companions=[
              ["Watch list ↗","/aii-2026/watch-list.html"],
              ["Lecture edition ↗","/aii-2026/lecture-guide.html"],
            ];
            if (row.id==="aii-2026") {
              companions.splice(1,0,["Host guide ↗","/aii-2026/host-guide.html"]);
              info.textContent+=" · "+row.recordings+" public recordings";
            }
            for (const [label,href] of companions) {
              const link=el("a",label);
              link.href=href;
              link.target="_blank";
              link.rel="noopener noreferrer";
              links.append(link);
            }
            card.append(links);
          }
          cards.append(card);
        }
        if (!rows.length) cards.append(el("p","Try a title, a scene role or an episode number."));
      }
      search.oninput=draw;
      draw();
    }).catch(()=>{count.textContent="Library unavailable. Import a local agenda below.";});
    const input=el("input");
    input.type="file";
    input.accept=".json,application/json";
    input.setAttribute("aria-label","Import JSON bundle");
    input.onchange=()=>{if (input.files.length) load(()=>input.files[0]);};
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
        if (!active()) return;
        ++selection;
        local.hidden=privacy.hidden=true;
        message.textContent="";
        try {
          const {list,profile,collection}=getPlan();
          const data=portable(name.value,list);
          const bytes=new TextEncoder().encode(JSON.stringify(data,null,2));
          if (bytes.length>MAX_BYTES) throw Error("Reduce label lengths or the number of segments.");
          download("show.fourcast.json",data);
          title=data.title;save();
          const scenes=list.map(r=>r.id);
          function checkBinding() {
            const now=getPlan();
            if (!now.connected || now.profile!==profile || now.collection!==collection ||
                now.list!==list || scenes.some(id=>!now.catalog.has(id))) {
              throw Error("Check the connected scenes and export again before saving bindings.");
            }
            for (const name of [profile,collection,...scenes]) validLabel(name,MAX_BYTES);
          }
          checkBinding();
          const currentGeneration=generation;
          local.hidden=privacy.hidden=false;
          local.onclick=async function saveBinding() {
            try {
              checkBinding();
              const digest=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
              if (!active() || local.hidden || local.onclick!==saveBinding) return;
              if (generation!==currentGeneration) throw Error("The connection changed. Export the bundle again.");
              checkBinding();
              const sha256=Array.from(digest,n=>n.toString(16).padStart(2,"0")).join("");
              const data={profile,collection,scenes,sha256};
              if (new Blob([JSON.stringify(data,null,2)]).size>MAX_BYTES) throw Error("Local bindings exceed 128 KiB.");
              download("local.fourcast-bindings.json",data);
            } catch (error) {
              if (active()) message.textContent=error.message;
            }
          };
        } catch(e) {message.textContent=e.message;}
      },"primary"),privacy,local,message);
  };

  let loading=false, retryAt=0, initialPlan,initialInteraction;
  async function startup(id) {
    if (loading || storage.getItem("launchPending") || $("dialog").open || performance.now()<retryAt || storage.getItem("launchConsumed")) return;
    const version=generation;
    loading=true;
    try {
      const data=await request("launch");
      if (version!==generation || show!==id || !getPlan().connected || $("dialog").open || storage.getItem("launchConsumed")) return;
      if (!data) {storage.setItem("launchConsumed","1");return;}
      if (getPlan().interaction!==initialInteraction || JSON.stringify(getPlan().list)!==initialPlan) {
        storage.setItem("launchPending","1");
        toast("Kept the active rundown. Review the launch plan in Bundles.");
        return;
      }
      const bundle=validate(data.bundle);
      const {catalog,rehearsal,profile,collection}=getPlan();
      const local=data.binding;
      if (local && (local.collection!==collection || local.profile!==profile ||
          local.scenes.length!==bundle.segments.length || local.scenes.some(scene=>!catalog.has(scene)))) {
        retryAt=performance.now()+4000;
        toast("Binding unavailable. Check Preflight.");
        return;
      }
      const rows=bundle.segments.map(({role,minutes,label},i)=>({
        id:local ? local.scenes[i] : role, label, seconds:minutes*60
      }));
      if ((!local && !rehearsal) || rows.some(row=>!catalog.has(row.id))) {
        storage.setItem("launchPending","1");
        mapRoles(bundle,id,data.sha256,data.lesson);
        return;
      } else {
        title=bundle.title;
        setPlan(rows,data.sha256,data.lesson);save();
      }
      storage.setItem("launchConsumed","1");
    } catch {
      if (version===generation && !storage.getItem("launchConsumed")) {
        retryAt=performance.now()+6000;
        toast("Could not open the launch bundle. Use Bundles to review it.");
      }
    }
    finally {loading=false;}
  }
  function updateWorkspace(id) {
    $("bundles").disabled=!id;
    if (!id) {generation++;return;}
    if (id===show) {startup(id);return;}
    if (show && $("dialog").open) close();
    generation++;
    $("startClock").disabled=$("notes").disabled=false;
    show=id;
    initialPlan=JSON.stringify(getPlan().list);
    initialInteraction=getPlan().interaction;
    const raw=storage.getItem(show);
    let saved;
    try {if (raw!=null) saved=restoreWorkspace(raw);}
    catch {toast("Saved run log could not be read. Starting with an empty clock.");}
    title=saved?.title || "Untitled show";
    run=saved?.run || emptyRun();
    paint();
    startup(id);
  }
  return {updateWorkspace,runTime};
}

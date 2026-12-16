import {workspace,download} from "./workspace.js";
import {storage,saved} from "./session.js";
import {restorePlan,nextPending} from "./panels.mjs";
import {timestamp,validLabel} from "./bundles.mjs";
import {cueSummary,locate,pending as isPending,restorePin,sceneMatch} from "./handoff.mjs";
import {icon} from "./icons.js";

export function rundown({$,el,button,dialog,close,cue,toast,request,replaceAudience,media}) {
  let show, list=[], current=0, elapsed=0, started=null, catalog=new Map();
  let state, canCue=false, previousDecision, interaction=0;
  let pin=null, observed=false;
  const scope=storage.getItem("pinScope");
  const selected=()=>list[current];
  function persist() {
    if (show) storage.setItem(show,JSON.stringify({list,current,pin,expanded:!$("rundown").hidden,
      elapsed:now(),runningSince:started==null?null:Date.now()}));
  }
  function expand(open) {
    $("rundown").hidden=!open;
    $("rundownButton").setAttribute("aria-expanded",String(open));
  }
  const {updateWorkspace,runTime}=workspace({$,el,button,dialog,close,toast,request,
    getPlan:()=>({list,catalog,interaction,lockedLesson:!!state?.media,rehearsal:state?.mode==="rehearsal",connected:!!state,
      profile:state?.profile,collection:state?.collection,segment:selected()?.label}),
    setPlan:(rows,digest,lesson)=>{media.bind(rows,digest,lesson);replaceAudience();previousDecision=null;pin=null;list=rows;expand(true);choose(0,true);$("agendaTab").click();}
  });
  const now=()=>elapsed+(started==null?0:performance.now()-started);
  function clock() {
    const ms=(selected()?.seconds||0)*1000-now();
    const seconds=Math.ceil(Math.abs(ms)/1000);
    $("timer").textContent=(ms<0?"+":"")+String(Math.floor(seconds/60)).padStart(2,"0")+
      ":"+String(seconds%60).padStart(2,"0");
    $("timer").classList.toggle("warning",ms<0);
    $("goTimer").textContent=started!=null?"Pause":elapsed?"Resume":"Start";
  }
  function reset(){started=null;elapsed=0;clock();}
  function reference() {
    const cue=cueSummary(list,current,pin);
    $("cueStrip").hidden=!cue;
    $("pinCue").disabled=!cue || (!pin && !isPending(selected()));
    $("returnCue").hidden=$("returnCue").disabled=!cue?.away;
    if (!cue) return;
    const [match,flag]=sceneMatch(cue.row,state,observed,catalog.has(cue.row.id));
    const fields={cueIndex:cue.heading,cueName:cue.row.label,cueWindow:cue.window,
      cueMatch:match,cueDetail:cue.detail,cueOther:cue.other,returnCue:"Return to "+cue.number};
    for (const [key,value] of Object.entries(fields)) {
      if ($(key).textContent!==value) $(key).textContent=value;
    }
    $("cueMatch").dataset.flag=flag;
    $("cueStrip").dataset.pinned=String(!!pin);
    $("pinCue").setAttribute("aria-pressed",String(!!pin));
    $("pinCue").setAttribute("aria-label",pin?"Unpin cue":"Pin cue");
    const label=pin?"Unpin":"Pin cue";
    if ($("pinCue").lastChild.textContent!==label) $("pinCue").lastChild.textContent=label;
    $("pinCue").title=pin?"Forget this local reminder":"Keep a pending cue in view while browsing";
    $("returnCue").title="Select the pinned row with its timer paused. No OBS change.";
  }
  $("pinCue").onclick=()=>{
    if (!pin && !isPending(selected())) return;
    interaction++;
    pin=pin?null:{index:current,elapsed:Math.floor(now()),scope};
    reference();persist();
    toast(pin?"Cue pinned. Returning restores its paused timer.":"Cue unpinned.");
  };
  $("returnCue").onclick=()=>{
    if (!pin || pin.index===current) return;
    expand(true);$("agendaTab").click();choose(pin.index);focusRow(current);
    toast("Returned to the pinned cue. Check the title before switching.");
  };
  function alignment() {
    reference();
    const row=selected(), status=$("segmentState");
    const [text,flag]=row ? sceneMatch(row,state,observed,catalog.has(row.id),false) : ["No selection",""];
    // A matching identifier cannot confirm which slide or window is visible.
    const shared=flag==="program" && current>0 && row.id===list[current-1].id;
    const handoff=$("handoff");
    if (handoff.hidden===shared) {
      handoff.hidden=!shared;
      handoff.textContent=shared?"Same scene as the previous row. Check the title on Program before switching.":"";
    }
    const title=row?.label||"Select a segment";
    if (status.dataset.flag===flag && status.title===title && status.lastChild?.textContent===text) return;
    status.dataset.flag=flag;status.title=title;
    status.replaceChildren(el("strong",title),el("span",text));
  }
  function availability() {
    const row=selected();
    alignment();
    $("cueSegment").disabled=!canCue || !catalog.has(row?.id);
    $("cueSegment").title=observed && row?.id===state?.program?"Already on Program. Cue stages this same scene.":"Stage selected scene in Preview";
    $("nextSegment").disabled=current+1>=list.length;
    const pending=nextPending(list,current);
    $("pendingSegment").disabled=pending<0 || pending===current;
    for(const k of ["goTimer","resetTimer","done","defer","report"]) $(k).disabled=!row;
  }
  function inspect() {
    const count=v=>list.filter(x=>x.status===v).length;
    return {total:list.length,done:count("done"),deferred:count("deferred"),
      missing:list.filter(x=>!catalog.has(x.id)).length};
  }
  function draw(follow=false) {
    const select=$("segment"),agenda=$("agenda");
    const pos=agenda.scrollTop;
    const focus=[...agenda.children].indexOf(document.activeElement);
    select.replaceChildren(); agenda.replaceChildren();
    let offset=0;
    list.forEach(({label,id,seconds,status},i)=>{
      const name=catalog.get(id)||"Missing scene";
      select.append(new Option((i+1)+" · "+label+" / "+name,i));
      const row=button("",()=>choose(i),"cueRow");
      const info=el("span","","cueLabel");
      const position=!observed || i!==current?"":id===state?.program?"Program":id===state?.preview?"Preview":"";
      const tag=status==="deferred"?"Deferred":status==="done"?"Done":position;
      const secondary=tag?tag+" · "+name:name;
      info.append(el("strong",label),el("small",secondary));
      const number=status==="done"?"✓":String(i+1).padStart(2,"0");
      row.append(el("span",number),info,el("time",timestamp(offset)),el("small",Math.floor(seconds/60)+"m"));
      row.setAttribute("aria-current",String(i===current));
      row.tabIndex=i===current?0:-1;
      row.title=label+" · "+name;
      row.classList.toggle("deferred",status==="deferred");
      row.classList.toggle("missing",!catalog.has(id));
      agenda.append(row);
      offset+=seconds;
    });
    select.value=String(current);
    agenda.scrollTop=pos;
    // Keep keyboard focus across poll-driven repaints without moving the window.
    if (focus>=0) agenda.children[focus]?.focus({preventScroll:true});
    if (follow && focus<0 && agenda.children[current]) {
      const active=agenda.children[current];
      const top=active.offsetTop-agenda.scrollTop;
      if (top<0 || top+active.offsetHeight>agenda.clientHeight)
        agenda.scrollTop=active.offsetTop-50;
    }
    const counts=inspect();
    $("summary").textContent=counts.done+"/"+counts.total+" done · "+counts.deferred+" deferred";
    const total=Math.max(1,counts.total);
    $("progressTrack").firstElementChild.style.width=100*counts.done/total+"%";
    $("progressTrack").lastElementChild.style.width=100*counts.deferred/total+"%";
    $("total").textContent=(offset/60)+" min";
    $("done").lastChild.textContent=selected()?.status==="done"?"Undo done":"Mark done";
    $("defer").lastChild.textContent=selected()?.status==="deferred"?"Restore":"Defer";
    availability();clock();
  }
  function choose(index,force=false) {
    if (!list[index] || (!force && index===current)) return;
    const focused=$("agenda").contains(document.activeElement);
    if (pin?.index===current) pin.elapsed=Math.floor(now());
    interaction++;current=index;reset();
    if (pin?.index===current) elapsed=pin.elapsed;
    draw(true);persist();
    if (focused) focusRow(index);
  }
  function focusRow(i) {
    const agenda=$("agenda"), row=agenda.children[i];
    if (!row) return;
    row.focus({preventScroll:true});
    const y=row.offsetTop;
    if (y<agenda.scrollTop) agenda.scrollTop=y;
    else if (y+row.offsetHeight>agenda.scrollTop+agenda.clientHeight)
      agenda.scrollTop=y+row.offsetHeight-agenda.clientHeight;
  }
  // Arrows browse pending rows. Native Enter or Space selects a row. Browsing
  // alone must preserve the active segment, elapsed time and switcher state.
  $("agenda").addEventListener("keydown",event=>{
    const i=[...$("agenda").children].indexOf(event.target);
    if (i<0 || event.metaKey || event.altKey || event.ctrlKey || event.shiftKey || event.isComposing) return;
    const key=event.key;
    if (!["ArrowDown","ArrowUp","Home","End"].includes(key)) return;
    event.preventDefault();
    const target=key==="Home"?0:key==="End"?list.length-1:nextPending(list,i,key==="ArrowDown"?1:-1);
    if (target>=0) focusRow(target); else toast("No pending segments.");
  });
  function pending() {
    const next=nextPending(list,current);
    if (next<0) toast("No pending segments.");
    else if(next===current) toast("Only the selected segment is pending.");
    else choose(next);
  }
  $("pendingSegment").onclick=pending;
  function decide(status) {
    if (!selected()) return;
    interaction++;previousDecision={row:selected(),status:selected().status||"pending"};
    selected().status=selected().status===status?"pending":status;
    if (pin?.index===current && !isPending(selected())) pin=null;
    draw();persist();
  }
  $("done").onclick=()=>decide("done");
  $("defer").onclick=()=>decide("deferred");
  $("report").onclick=()=>{
    const before=show;
    const body=dialog("Rundown progress");
    const rows=list.map(({label,seconds,status="pending"},i)=>({number:i+1,label,seconds,status}));
    const actions=el("div","","line");
    actions.append(button("Next pending",()=>{
      if (before!==show) return close();
      const next=nextPending(rows,current);
      close();if (next>=0) choose(next);else toast("No pending segments.");
    }),button("Export progress",()=>download("progress.fourcast-log.json",{segments:rows}),"primary"));
    if(previousDecision) actions.prepend(button("Undo status",()=>{
      if (before!==show || !previousDecision || !list.includes(previousDecision.row)) return close();
      previousDecision.row.status=previousDecision.status;
      if (pin && !isPending(list[pin.index])) pin=null;
      previousDecision=null; draw();persist();close();
    }));
    const remaining=rows.reduce((t,r)=>t+(r.status==="pending"?r.seconds:0),0);
    body.append(el("strong",remaining/60+" planned minutes pending"));
    body.append(el("p","Local decisions only. Export labels, durations and statuses before replacing this plan."),actions);
    const seconds=runTime();
    if (seconds!==null) {
      // Freeze both the read time and the target while the operator decides.
      const i=locate(rows,seconds);
      const target=rows[i], at=timestamp(seconds);
      body.append(el("p",target ? "Scheduled at "+at+" · "+target.label+" · "+target.status :
        "Planned end reached at this clock reading ("+at+")."));
      if (target && i!==current) body.append(button("Select scheduled cue "+(i+1),()=>{
        if (before===show) choose(i);
        close();
      },"jump"));
    }
    for(const row of rows) {
      const jump=button(row.number+" · "+row.label+" · "+row.status,()=>{
        if (before===show) choose(row.number-1); close();
      },"jump");
      body.append(jump);
    }
  };
  $("segment").onchange=()=>choose(Number($("segment").value));
  $("nextSegment").onclick=()=>choose(current+1);
  $("cueSegment").onclick=()=>{ interaction++;cue(selected().id,current); };
  $("resetTimer").onclick=()=>{ interaction++;reset();persist(); };
  $("goTimer").onclick=()=>{
    interaction++;
    if (started!=null) {elapsed=now();started=null;}
    else started=performance.now();
    clock();persist();
  };
  setInterval(clock,250);
  $("rundownButton").onclick=()=>{expand($("rundown").hidden);persist();draw(true);};
  $("plan").onclick = () => {
    const body = dialog("Edit rundown",true);
    const before = show;
    const rows = el("div","","planRows");
    function add({id,label,seconds,status="pending"}) {
      const row = el("div","","planRow");
      row.dataset.status=status;
      const name = el("input");
      Object.assign(name,{type:"text",maxLength:80,placeholder:"Segment",value:label});
      name.setAttribute("aria-label","Segment title");
      const scene = el("select");
      scene.setAttribute("aria-label","Scene");
      if (!catalog.has(id)) scene.append(new Option("Missing scene",""));
      for (const [value,title] of catalog) scene.append(new Option(title,value));
      scene.value = id;
      const duration = el("input");
      Object.assign(duration,{type:"number",min:1,max:1440,step:1,value:seconds/60});
      duration.setAttribute("aria-label","Minutes");
      const up = button("",() => {
        if (row.previousElementSibling) rows.insertBefore(row,row.previousElementSibling);
      });
      up.append(icon("up"));
      up.setAttribute("aria-label","Move up");
      row.append(name,scene,duration,up,button("Remove",() => row.remove()));
      rows.append(row);
    }
    list.forEach(add);
    const line = el("div","","line");
    const error = el("p","","warning");
    line.append(button("Add segment",() => add({id:catalog.keys().next().value,label:"",seconds:300})),
      button("Save and reset timer",() => {
        if (before !== show) { close(); return; }
        const next = Array.from(rows.children,row => {
          const [name,scene,duration] = row.children;
          return {status:row.dataset.status,id:scene.value, label:name.value.trim() || "Segment", seconds:duration.valueAsNumber*60};
        });
        if (!next.length || next.length > 256) {
          error.textContent = "Use 1 to 256 segments.";
          return;
        }
        if (next.some(c => !catalog.has(c.id) || !Number.isInteger(c.seconds/60) || c.seconds < 60 || c.seconds > 86400)) {
          error.textContent = "Select a scene and enter 1–1440 whole minutes for each segment.";
          return;
        }
        try { for(const row of next) row.label=validLabel(row.label); }
        catch(e) { error.textContent=e.message;return; }
        media.clear();pin=null;list = next; previousDecision=null;
        choose(0,true);
        close();
      },"primary"));
    body.append(el("p","Set the title, scene and minutes for each segment. Changing rows resets the segment timer unless you return to a pin. Cue sends the selected scene to Preview. The timer never changes OBS."),rows,error,line);
  };
  function update(next,enabled,isObserved) {
    const freshnessChanged=observed!==isObserved;
    observed=isObserved;
    const moved=next?.program!==state?.program || next?.preview!==state?.preview;
    state=next;
    $("rundownButton").disabled=!state;
    $("plan").disabled=!state || !!state.media;
    $("plan").title=state?.media?"Relaunch to replace the bound lesson agenda.":"Edit rundown";
    canCue=enabled && state.studio;
    availability();
    if (!state) { if (moved) draw(); updateWorkspace(null);return; }
    const id=JSON.stringify(["rundown",state.mode,state.collection,state.profile]);
    const scenes=new Map(state.scenes.map(s=>[s.id,s.name]));
    const changed=show!==id;
    if (changed) {
      media.clear();persist();
      previousDecision=null;show=id;
      const snapshot=saved(show);
      const stored=restorePlan(snapshot);
      pin=stored ? restorePin(snapshot.pin,stored.list,scope) : null;
      list=stored?.list || state.scenes.slice(0,256).map((s,i)=>({id:s.id,label:"Segment "+(i+1),seconds:300}));
      current=stored?.current||0;
      expand(stored?.expanded??true);
      elapsed=stored?.elapsed||0;
      started=null;
      if (stored?.runningSince) {
        elapsed+=Math.max(0,Date.now()-stored.runningSince);
        started=performance.now();
      }
      clock();
    }
    if (changed && next.media && next.hasLaunch && storage.getItem("launchConsumed")) {
      const original=list;
      request("launch").then(data=>{
        if(!data?.lesson || original!==list || !state || data.binding?.profile!==state.profile ||
          data.binding.collection!==state.collection || data.binding.sha256!==data.sha256)return;
        if(list.length!==data.bundle.segments.length || list.some((r,i)=>r.id!==data.binding.scenes[i] ||
          r.label!==data.bundle.segments[i].label || r.seconds!==60*data.bundle.segments[i].minutes)) {
          storage.setItem("launchPending","1");
          storage.removeItem("launchConsumed");
          toast("Rundown differs. Use Bundles → Resume launch bundle before operating.");
          return;
        }
        media.bind(list,data.sha256,data.lesson);
      }).catch(()=>toast("Reopen the bound lesson to use its controls."));
    }
    if (changed || moved || freshnessChanged || JSON.stringify([...scenes])!==JSON.stringify([...catalog])) {
      catalog=scenes;draw(changed || moved);
    }
    updateWorkspace("workspace:"+id);
  }
  return {update,inspect, choose, scope:()=>show,
    pending,
    reveal:()=>{expand(true);persist();draw(true);}
  };
}

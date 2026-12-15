import {workspace,download} from "./workspace.js";
import {timestamp} from "./bundles.mjs";
import {icon} from "./icons.js";

export function rundown({$,el,button,dialog,close,cue,toast,request}) {
  let show, list=[], current=0, elapsed=0, started=null, catalog=new Map();
  let state, canCue=false;
  const selected=()=>list[current];
  function persist() {
    sessionStorage.setItem(show,JSON.stringify({list,current,expanded:!$("rundown").hidden}));
  }
  function expand(open) {
    $("rundown").hidden=!open;
    $("rundownButton").setAttribute("aria-expanded",String(open));
  }
  const updateWorkspace=workspace({$,el,button,dialog,close,toast,request,
    getPlan:()=>({list,catalog,rehearsal:state?.mode==="rehearsal",connected:!!state,
      profile:state?.profile,collection:state?.collection,segment:selected()?.label}),
    setPlan:rows=>{list=rows;expand(true);choose(0);}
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
  function availability() {
    const row=selected();
    $("cueSegment").disabled=!canCue || !catalog.has(row?.id);
    $("cueSegment").title=row?.id===state?.program?"Already on Program. Cue stages this same scene.":"Stage selected scene in Preview";
    $("nextSegment").disabled=current+1>=list.length;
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
    select.replaceChildren(); agenda.replaceChildren();
    let offset=0;
    list.forEach(({label,id,seconds,status},i)=>{
      const name=catalog.get(id)||"Missing scene";
      select.append(new Option((i+1)+" · "+label+" / "+name,i));
      const row=button("",()=>choose(i),"cueRow");
      const info=el("span","","cueLabel");
      const position=id===state?.program?"Program":id===state?.preview?"Preview":"";
      const secondary=status==="deferred"?"Deferred":status==="done"?"Done":position ||
        (name.endsWith(label)?"Scene "+String(i+1).padStart(2,"0"):name);
      info.append(el("strong",label),el("small",secondary));
      const number=status==="done"?"✓":String(i+1).padStart(2,"0");
      row.append(el("span",number),info,el("time",timestamp(offset)),el("small",Math.floor(seconds/60)+"m"));
      row.setAttribute("aria-current",String(i===current));
      row.title=label+" · "+name;
      row.classList.toggle("deferred",status==="deferred");
      row.classList.toggle("missing",!catalog.has(id));
      agenda.append(row);
      offset+=seconds;
    });
    select.value=String(current);
    agenda.scrollTop=pos;
    if (follow && agenda.children[current]) {
      const active=agenda.children[current];
      const top=active.offsetTop-agenda.scrollTop;
      if (top<0 || top+active.offsetHeight>agenda.clientHeight)
        agenda.scrollTop=active.offsetTop-50;
    }
    const counts=inspect();
    $("summary").textContent=counts.done+"/"+counts.total+" done · "+counts.deferred+" deferred";
    $("total").textContent=(offset/60)+" min";
    $("done").lastChild.textContent=selected()?.status==="done"?"Undo done":"Mark done";
    $("defer").lastChild.textContent=selected()?.status==="deferred"?"Restore":"Defer";
    availability();clock();
  }
  function choose(index) {
    if (!list[index]) return;
    current=index;reset();draw(true);persist();
  }
  function decide(status) {
    if (!selected()) return;
    selected().status=selected().status===status?"pending":status;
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
      const index=rows.findIndex((x,i)=>i>current && x.status==="pending");
      const next=index<0?rows.findIndex(x=>x.status==="pending"):index;
      close();if (next>=0) choose(next);else toast("No pending segments.");
    }),button("Export progress",()=>download("progress.fourcast-log.json",{segments:rows}),"primary"));
    body.append(el("p","Local decisions only. Export labels, durations and statuses before replacing this plan."),actions);
    for(const row of rows) {
      const jump=button(row.number+" · "+row.label+" · "+row.status,()=>{
        if (before===show) choose(row.number-1); close();
      },"jump");
      body.append(jump);
    }
  };
  $("segment").onchange=()=>choose(Number($("segment").value));
  $("nextSegment").onclick=()=>choose(current+1);
  $("cueSegment").onclick=()=>cue(selected().id);
  $("resetTimer").onclick=reset;
  $("goTimer").onclick=()=>{
    if (started!=null) {elapsed=now();started=null;}
    else started=performance.now();
    clock();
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
        list = next;
        choose(0);
        close();
      },"primary"));
    body.append(el("p","Set the title, scene and minutes for each segment. Next resets the clock. Cue sends the selected scene to Preview. The timer never changes OBS."),rows,error,line);
  };
  function update(next,enabled) {
    const moved=next?.program!==state?.program || next?.preview!==state?.preview;
    state=next;
    $("rundownButton").disabled=$("plan").disabled=!state;
    canCue=enabled && state.studio;
    availability();
    if (!state) {updateWorkspace(null);return;}
    const id=JSON.stringify(["rundown",state.mode,state.collection,state.profile]);
    const scenes=new Map(state.scenes.map(s=>[s.id,s.name]));
    const changed=show!==id;
    if (changed) {
      show=id;
      const saved=JSON.parse(sessionStorage.getItem(show)||"null");
      list=saved?.list || state.scenes.map((s,i)=>({id:s.id,label:"Segment "+(i+1),seconds:300}));
      current=saved?.current||0;
      expand(saved?.expanded??true);
      reset();
    }
    if (changed || moved || JSON.stringify([...scenes])!==JSON.stringify([...catalog])) {
      catalog=scenes;draw(true);
    }
    updateWorkspace("workspace:"+id);
  }
  return {update,inspect};
}

import {workspace} from "./workspace.js";
import {icon} from "./icons.js";

// Entirely tab-local. Only an explicit Cue can send a Preview request.
export function rundown({$, el, button, dialog, close, cue, toast}) {
  let show, list = [], current = 0, elapsed = 0, started = null, catalog, canCue = false;
  let connected=false, rehearsal=false;
  const updateWorkspace=workspace({$,el,button,dialog,close,
    toast,
    getPlan:()=>({list,catalog,rehearsal,connected,segment:selected()?.label}),
    setPlan:next=>{
      list=next;
      sessionStorage.setItem(show,JSON.stringify(list));
      choose(0);
      $("rundown").hidden=false;
      $("rundownButton").setAttribute("aria-expanded","true");
    }
  });
  const selected = () => list[current];
  const now = () => elapsed + (started == null ? 0 : performance.now() - started);
  function clock() {
    const ms = (selected()?.seconds || 0) * 1000 - now();
    const seconds = Math.ceil(Math.abs(ms) / 1000);
    $("timer").textContent = (ms < 0 ? "+" : "") + String(Math.floor(seconds/60)).padStart(2,"0") +
      ":" + String(seconds%60).padStart(2,"0");
    $("timer").classList.toggle("warning",ms < 0);
    $("goTimer").textContent = started != null ? "Pause" : elapsed ? "Resume" : "Start";
  }
  function reset() {
    started = null;
    elapsed = 0;
    clock();
  }
  function draw() {
    const select = $("segment");
    select.replaceChildren();
    if (!list.length) select.append(new Option("Edit rundown to add a cue",""));
    list.forEach(({label,id},i) => select.append(new Option(
      (i+1) + "  ·  " + label + "  /  " + (catalog.get(id) || "Missing scene"),i)));
    select.value = String(current);
    select.disabled = !list.length;
    $("nextSegment").disabled = current + 1 >= list.length;
    $("goTimer").disabled = $("resetTimer").disabled = !selected();
    $("cueSegment").disabled = !canCue || !catalog.has(selected()?.id);
    clock();
  }
  function choose(index) {
    current = index;
    reset();
    draw();
  }
  $("segment").onchange = () => choose(Number($("segment").value));
  $("nextSegment").onclick = () => choose(current+1);
  $("cueSegment").onclick = () => cue(selected().id);
  $("resetTimer").onclick = reset;
  $("goTimer").onclick = () => {
    if (started != null) { elapsed = now(); started = null; }
    else started = performance.now();
    clock();
  };
  setInterval(clock,250);
  $("rundownButton").onclick = () => {
    $("rundown").hidden = !$("rundown").hidden;
    $("rundownButton").setAttribute("aria-expanded", String(!$("rundown").hidden));
  };
  $("plan").onclick = () => {
    const body = dialog("Edit rundown",true);
    const before = show;
    const rows = el("div","","planRows");
    function add({id,label,seconds}) {
      const row = el("div","","planRow");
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
          return {id:scene.value, label:name.value.trim() || "Segment", seconds:duration.valueAsNumber*60};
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
        sessionStorage.setItem(show,JSON.stringify(list));
        choose(0);
        close();
      },"primary"));
    body.append(el("p","Set the title, scene and minutes for each segment. Next resets the clock. Cue sends the selected scene to Preview. The timer never changes OBS."),rows,error,line);
  };
  return (state,enabled) => {
    $("rundownButton").disabled = $("plan").disabled = !state;
    canCue = enabled && state.studio;
    $("cueSegment").disabled = !canCue || !catalog?.has(selected()?.id);
    connected=Boolean(state);
    if (!state) {updateWorkspace(null);return;}
    rehearsal=state.mode==="rehearsal";
    const id = JSON.stringify(["rundown",state.mode,state.collection,state.profile]);
    updateWorkspace("workspace:"+id);
    const scenes = new Map(state.scenes.map(s => [s.id,s.name]));
    if (id !== show) {
      show = id;
      list = JSON.parse(sessionStorage.getItem(show) || "null") ||
        state.scenes.map((s,i) => ({id:s.id, label:"Segment " + (i+1), seconds:300}));
      current = 0;
      reset();
    } else if (JSON.stringify([...scenes]) === JSON.stringify([...catalog])) return;
    catalog = scenes;
    draw();
  };
}

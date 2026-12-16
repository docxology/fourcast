import {storage,saved} from "./session.js";
import {download} from "./workspace.js";
import {presets,panels,layoutData,parseLayout,queueFrom,questionText,videoId} from "./panels.mjs";

export function tools({$,el,button,dialog,close,toast,plan,prefs,layout,current}) {
  let context,queue=[], answered=false, video="", history=[], checks=[];
  const labels={scenePanel:"Scenes",sourcePanel:"Preview sources",mixerPanel:"Audio mixer"};
  const defaults=["Check the Program picture and title","Check the queued scene in Preview",
    "Listen to each microphone and remote channel","Verify output destinations and recording tracks"];
  const key = kind=>kind+":"+context;
  function saveQueue(follow) {
    storage.setItem(key("audience"),JSON.stringify({queue,video}));
    drawQueue(follow);
  }
  function switchRail(questions) {
    $("questions").hidden=!questions;
    $("agenda").hidden=$("agendaKeys").hidden=$("plan").hidden=$("total").hidden=questions;
    $("agendaTab").setAttribute("aria-pressed",String(!questions));
    $("questionsTab").setAttribute("aria-pressed",String(questions));
    if (questions) $("questionText").focus({preventScroll:true});
  }
  $("agendaTab").onclick=()=>switchRail(false);
  $("questionsTab").onclick=()=>switchRail(true);
  function drawQueue(follow) {
    const count=queue.filter(q=>!q.answered).length;
    $("pendingCount").textContent=count||"";
    $("openQuestions").textContent="Pending "+count;
    $("answeredQuestions").textContent="Answered "+(queue.length-count);
    $("exportQuestions").disabled=!queue.length;
    $("previousQueue").hidden=!storage.getItem(key("previousQuestions"));
    $("openQuestions").setAttribute("aria-pressed",String(!answered));
    $("answeredQuestions").setAttribute("aria-pressed",String(answered));
    const list=$("queue");
    list.replaceChildren();
    const rows=queue.filter(q=>q.answered===answered).sort((a,b)=>Number(b.pinned)-Number(a.pinned));
    if (!rows.length) list.append(el("p",answered?"No answered questions.":"Add questions from chat or your notes. They stay on this desk.","empty"));
    let target;
    for (const question of rows) {
      const card=el("article","","question"+(question.pinned?" pinned":""));
      const actions=el("div","","line");
      if (!answered) actions.append(button(question.pinned?"Unpin":"Pin",()=>{
        question.pinned=!question.pinned;saveQueue(question);
      }));
      actions.append(button(answered?"Reopen":"Answered",()=>{
        question.answered=!question.answered;question.pinned=false;saveQueue();
      }));
      if (answered) actions.append(button("Remove",()=>{
        const before=context;
        dialog("Remove question?").append(el("p",question.text),button("Cancel",close),
          button("Remove question",()=>{if(before===context){queue=queue.filter(q=>q!==question);saveQueue();} close();}));
      }));
      card.append(el("p",question.text),actions);
      list.append(card);
      if (follow===question) target=card;
    }
    // A pin may move the focused row completely outside the visible list.
    if (target) {
      target.querySelector("button").focus({preventScroll:true});
      list.scrollTop+=target.getBoundingClientRect().top-list.getBoundingClientRect().top;
    }
  }
  $("openQuestions").onclick=()=>{answered=false;drawQueue();$("queue").scrollTop=0;};
  $("answeredQuestions").onclick=()=>{answered=true;drawQueue();$("queue").scrollTop=0;};
  $("addQuestion").onclick=()=>{
    if (!context) return;
    const input=$("questionText"), text=questionText(input.value);
    if (!text) return toast("Enter a single line of up to 400 characters.");
    if(queue.length>=100) return toast("Queue full. Export and remove answered questions.");
    if(queue.some(q=>q.text===text)) return toast("Already in the question queue.");
    queue.push({text,answered:false,pinned:false}); answered=false;
    input.value=""; saveQueue(); input.focus();
    $("queue").scrollTop=$("queue").scrollHeight;
  };
  $("questionText").onkeydown=event=>{
    if(event.key==="Enter" && !event.isComposing && !event.repeat) $("addQuestion").click();
  };
  $("previousQueue").onclick=()=>{
    const previous=queueFrom(saved(key("previousQuestions")));
    if(previous.length) download("previous-questions.fourcast-log.json",{questions:previous});
  };
  function newEpisode(){
    if(!context) return;
    if(queue.length) storage.setItem(key("previousQuestions"),JSON.stringify(queue));
    checks.forEach(check=>check.done=false);
    queue=[];video="";answered=false;$("questionText").value="";
    saveQueue();switchRail(false);
  }
  $("exportQuestions").onclick=()=>download("questions.fourcast-log.json",{questions:queue});
  $("chatLink").onclick=()=>{
    const before=context, body=dialog("YouTube chat");
    const field=el("input"), links=el("div","","line");
    field.type="text";field.placeholder="YouTube video ID or link";field.maxLength=500;
    field.setAttribute("aria-label","YouTube video ID or link");field.value=video;
    const message=el("p");
    function draw() {
      const id=videoId(field.value);
      links.replaceChildren();
      message.textContent=field.value&&!id?"Use an 11-character video ID or a YouTube watch, live or share link.":"";
      if (id) {
        for(const [name,path] of [["Watch page","watch"],["Open chat","live_chat"]]) {
          const link=el("a",name);
          link.target="_blank";link.rel="noopener noreferrer";
          link.href="https://www.youtube.com/"+path+"?v="+id;
          links.append(link);
        }
      }
    }
    field.oninput=draw;
    body.append(el("p","Open YouTube in a separate tab. Copy questions here manually. FourCast never reads chat or posts messages."),field,message,links,
      button("Save in this tab",()=>{
        if(before!==context) return close();
        const next=videoId(field.value);
        if (field.value&&!next) return;
        video=next;saveQueue();close();
      },"primary"));
    draw();
  };

  // Portable layout data contains only presentation choices.
  function apply(data) {
    prefs.order=data.order;
    for (const id of panels) prefs[id]=data.visible.includes(id);
    prefs.health=data.health;
    layout();
  }
  function selectedLayout() {
    return layoutData(prefs.order,panels.filter(id=>prefs[id]),prefs.health);
  }
  function check(label,checked,toggle) {
    const row=el("label","","check");
    const box=el("input");
    box.type="checkbox";box.checked=checked;
    box.onchange=()=>{ if (toggle(box.checked)===false) box.checked=!box.checked; };
    row.append(box,label);
    return row;
  }
  $("settings").onclick=function settings() {
    const before=context, body=dialog("Desk settings"), profiles=el("div","","line layoutChoices");
    for(const [name,visible] of Object.entries(presets)) profiles.append(button(name,()=>{
      apply(layoutData([...visible,...panels.filter(id=>!visible.includes(id))],visible,true));
      settings();
    }));
    body.append(el("strong","Panel layout"),profiles);
    for(const id of prefs.order) {
      const row=el("div","","line layoutChoice");
      const i=prefs.order.indexOf(id);
      const move=(step)=>{
        const next=selectedLayout();
        next.order.splice(i,1); next.order.splice(i+step,0,id);
        apply(next);settings();
      };
      const up=button("↑",()=>move(-1)),down=button("↓",()=>move(1));
      up.setAttribute("aria-label","Move "+labels[id]+" up");
      down.setAttribute("aria-label","Move "+labels[id]+" down");
      up.disabled=i===0;down.disabled=i===panels.length-1;
      row.append(check(labels[id],prefs[id],value=>{
        if(!value && selectedLayout().visible.length===1) { toast("Keep one panel visible.");return false; }
        prefs[id]=value;layout();
      }),up,down); body.append(row);
    }
    body.append(check("Output health",prefs.health,value=>{prefs.health=value;layout();}));
    const file=el("input");file.type="file";file.accept=".json,application/json";file.hidden=true;
    file.setAttribute("aria-label","Import layout file");
    const error=el("p","","warning");
    file.onchange=async()=>{
      const input=file.files[0];file.value="";
      if(!input) return;
      try {
        if(input.size>4096) throw Error("Layout must be under 4 KiB.");
        const data=parseLayout(JSON.parse(await input.text()));
        if(!file.isConnected || !$("dialog").open || before!==context) return;
        apply(data);settings();toast("Layout loaded.");
      } catch(e) { error.textContent=e instanceof SyntaxError?"Invalid layout JSON.":e.message; }
    };
    const line=el("div","","line");
    line.append(button("Import layout",()=>file.click()),button("Export layout",()=>download("layout.fourcast.json",selectedLayout())));
    body.append(file,error,line,el("strong","Local controls"));
    for(const [id,label] of [["frames","Automatic scene snapshots"],["keys","Number keys 1–9 cue Preview"]]) {
      body.append(check(label,prefs[id],value=>{prefs[id]=value;layout();}));
    }
    body.append(el("p","Panel order and visibility are saved for this setup in this tab. Exports exclude shortcut and snapshot settings. Press / to find a scene or Ctrl / ⌘ K for quick actions."));
  };
  function changeContext() {
    const id=plan.scope();
    if (!id || id===context) return;
    context=id;
    history=[];
    const data=saved(key("audience"));
    queue=queueFrom(data?.queue);
    video=videoId(typeof data?.video==="string"?data.video:"");
    $("questionText").value="";
    answered=false;switchRail(false);drawQueue();
    const manual=saved(key("steps"));
    const labels=Array.isArray(manual)?manual.map(questionText).filter(Boolean).slice(0,16):[];
    checks=(labels.length?labels:defaults).map(label=>({label,done:false}));
    const local=saved(key("layout"));
    try { apply(parseLayout(local)); }
    catch { apply(layoutData(panels,panels,true)); }
  }
  function checklist(body) {
    const section=el("section","","manualChecks"), header=el("strong"),list=el("div");
    const input=el("input");input.type="text";input.placeholder="Add a setup check";input.maxLength=90;
    input.setAttribute("aria-label","New setup check");
    const before=context;
    function draw() {
      header.textContent="Operator checks · "+checks.filter(x=>x.done).length+"/"+checks.length;
      list.replaceChildren();
      for (const item of checks) {
        const row=el("div","","line layoutChoice");
        const remove=button("×",()=>{
          if(before!==context || checks.length===1) return;
          checks=checks.filter(x=>x!==item);save();
        });
        remove.setAttribute("aria-label","Remove check "+item.label);remove.disabled=checks.length===1;
        row.append(check(item.label,item.done,value=>{
          item.done=value;
          header.textContent="Operator checks · "+checks.filter(x=>x.done).length+"/"+checks.length;
        }),remove); list.append(row);
      }
    }
    function save(){storage.setItem(key("steps"),JSON.stringify(checks.map(x=>x.label)));draw();}
    const line=el("div","","questionInput");
    const add=button("Add",()=>{
      const label=questionText(input.value);
      if (!label || checks.length>=16 || checks.some(x=>x.label===label))
        return toast("Enter a unique check. Up to 16 per setup.");
      checks.push({label,done:false});input.value=""; save();
    });
    input.onkeydown=e=>{if(e.key==="Enter"&&!e.isComposing) add.click();};
    line.append(input,add);
    section.append(header,list,line,button("Reset checks",()=>{checks.forEach(x=>x.done=false);draw();}),
      el("p","Labels stay in this tab. Ticks clear on reload, disconnect or a change of setup. These checks never enable outputs."));
    body.prepend(section);draw();
  }

  $("activity").onclick=()=>{
    const body=dialog("Action history");
    body.append(el("p","Last 40 requests from this desk. Verify uncertain changes in OBS. An accepted response cannot confirm delivery."));
    if(!history.length) body.append(el("p","No actions yet for this setup."));
    for (const event of history) {
      const row=el("div","","checkRow");
      row.append(el("span",event.when+" · "+event.name),el("strong",event.result));body.append(row);
    }
  };
  const actions=[
    ["Find a scene","find"],["Show rundown","agendaTab"],["Audience questions","questionsTab"],
    ["Pin or unpin cue","pinCue"],["Return to pinned cue","returnCue"],
    ["Next pending segment",null],["Run log","notes"],["Rundown progress","report"],
    ["Edit rundown","plan"],["Stream bundles","bundles"],["Preflight","checkShow"],
    ["Audio routing","routing"],["Action history","activity"],["Output health","health"],["Desk settings","settings"]
  ];
  $("commands").onclick=()=>{
    const body=dialog("Quick actions"),input=el("input"),list=el("div","","quickList");
    input.type="search";input.placeholder="Find a tool or panel";input.setAttribute("aria-label",input.placeholder);
    function draw(){
      list.replaceChildren();
      for (const [label,id] of actions) {
        if(!label.toLowerCase().includes(input.value.trim().toLowerCase()))continue;
        const row=button(label,()=>{
          close();
          if(["agendaTab","questionsTab"].includes(id)) plan.reveal();
          if(!id) { plan.reveal();switchRail(false);plan.pending(); }
          else if(id==="find" && !$("search").hidden) $("search").focus();
          else $(id).click();
        },"jump");
        row.disabled=!!(id && $(id).disabled) || (!context && !["settings","activity"].includes(id)) ||
          (id==="find" && !prefs.scenePanel) || (["health","routing","find"].includes(id) && !current());
        list.append(row);
      }
      if (!list.children.length) list.append(el("p","No matching tools."));
    }
    input.oninput=draw;
    input.onkeydown=e=>{
      if(e.key==="Enter" && !e.isComposing && !e.repeat) list.querySelector("button:enabled")?.click();
    };
    body.append(input,list,el("p","Shortcuts open local tools. No quick action sends a command to OBS."));
    draw();input.focus();
  };
  document.addEventListener("keydown",e=>{
    if ((e.metaKey||e.ctrlKey) && e.key.toLowerCase()==="k" && !e.altKey && !e.shiftKey && !e.repeat && !$("dialog").open){
      e.preventDefault();$("commands").click();
    }
  });
  return {changeContext,checklist,newEpisode,
    disconnect(){checks.forEach(item=>item.done=false);},
    remember(){ if(context) storage.setItem(key("layout"),JSON.stringify(selectedLayout())); },
    record(name,result){
      history.unshift({name,result,when:new Date().toLocaleTimeString()});history.length=Math.min(40,history.length);
    }
  };
}

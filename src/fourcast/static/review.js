"use strict";
// Only served on the opt-in loopback stage. No switcher credentials in deck exports.
(()=>{
  const link=$("obsLink"), follow=$("obsFollow"), once=$("obsSend");
  link.hidden=false;
  $("scope").textContent="Link OBS sends the selected card to offline Program and follows navigation. Pause the link before browsing privately.";
  let key=location.hash.slice(1);
  history.replaceState(null,"",location.pathname);
  try{
    if(key)sessionStorage.setItem("review-stage",key);
    else key=sessionStorage.getItem("review-stage");
  }catch{}
  let observed=null, confirmed="", active=false, busy=false, reading=false, held=false;
  let serial=0, dragging=false;
  // If the deck's clock interface is missing, treat it as running so the hold still fires.
  const clockRunning=()=>!window.reviewClock||window.reviewClock.running();
  const controls="#pin,#returnPin,#prev,#next,#forward,#back,#finish,#play,#reveal,#ticks button,.jump,.mark";
  // No queue of delayed takes. Preserve keyboard focus while a step is in flight.
  document.addEventListener("click",e=>{
    if(busy&&e.target.closest(controls))e.stopImmediatePropagation();
  },true);
  document.addEventListener("keydown",e=>{
    if(busy&&!e.target.matches("input,select")&&["j","k","m","r"," ","arrowright","arrowleft"].includes(e.key.toLowerCase())){
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  },true);
  const picture=()=>({i:current,reveal:!$("figure").hidden});
  const id=p=>p.i+"/"+p.reveal;
  const describe=p=>"Cue "+sec(p.cue)+(cards[p.i].number?" · #"+cards[p.i].number:"")+(p.reveal?" · Comparison":"");
  function display(state,title,detail){
    link.dataset.state=state;
    $("obsState").textContent=title;
    $("obsDetail").textContent=detail;
    follow.setAttribute("aria-pressed",String(active));
    follow.textContent=held?"Check OBS":active?"Pause link":"Link OBS";
    follow.disabled=(!active&&busy)||(!key)||(!held&&!observed);
    once.hidden=active||held;
    once.disabled=!observed||busy;
  }
  function idle(){
    const same=observed&&id(observed)===id(picture());
    display("idle","Offline test · "+(observed?describe(observed):"Checking OBS"),
      same?"Link to follow each step on Program. Outputs locked.":"Link OBS sends this selection to offline Program.");
  }
  function hold(reason){
    serial++;
    held=true;
    $("follow").checked=false;
    active=dragging=false;
    confirmed="";
    observed=null;
    display("hold","Link paused",reason+" Check Program and Preview before reconnecting.");
  }
  async function request(path,body){
    const response=await fetch("/review-"+path,{method:"POST",cache:"no-store",redirect:"error",
      headers:{"X-Review-Key":key,"Content-Type":"application/json"},
      signal:AbortSignal.timeout(10000),body:JSON.stringify(body)});
    const data=await response.json();
    if(!response.ok)throw Error(data.error||"Reopen from Paper desk.");
    return data;
  }
  async function observe(){
    if(busy||reading||held||document.hidden)return;
    reading=true;
    const start=serial;
    try{
      const status=await request("probe",{});
      if(start!==serial)return;
      if(active&&observed?.stamp!==status.stamp)return hold("OBS changed outside this deck.");
      observed=status;
      if(!active)idle();
    }catch(e){if(start===serial)hold(e.message);}
    finally{reading=false;}
  }
  async function send(manual=false){
    if(!observed||held||document.hidden||(!active&&!manual))return;
    if(busy)return hold("Clock advanced during a step.");
    if(!manual&&id(picture())===confirmed)return;
    busy=true;
    $("seek").disabled=$("follow").disabled=true;
    document.body.classList.add("sending");
    const start=++serial, desired=picture();
    display("wait","Checking cue "+sec(cards[current].cue),"Offline test · Verifying the scene and artwork…");
    try{
      const probe=await request("probe",{...desired,previous:observed.stamp});
      if(start!==serial||document.hidden)return hold("Step cancelled before sending.");
      if(id(desired)!==id(picture()))return hold("Selection changed.");
      display("wait","Updating offline Program","Waiting for the OBS picture and scene…");
      const result=await request("step",{ticket:probe.ticket});
      if(start!==serial||id(result)!==id(desired))return hold("Step unconfirmed.");
      observed=result;
      confirmed=id(result);
      display(active?"follow":"idle",(active?"Following":"Sent once")+" · "+describe(result),
        "Program cue confirmed · Scene image verified · Outputs locked");
    }catch(e){hold(e.message);}
    finally{
      busy=false;
      $("seek").disabled=$("follow").disabled=false;
      document.body.classList.remove("sending");
      if(!active)follow.disabled=!key;
      if(held||!active)once.disabled=!observed;
    }
  }
  follow.onclick=()=>{
    if(held){
      held=false;
      idle();
      observe();
    }else if(active){
      if(busy)return hold("An in-flight change may finish.");
      active=dragging=false;
      confirmed="";
      idle();
    }else{
      active=true;
      send(true);
    }
  };
  once.onclick=()=>send(true);
  document.addEventListener("review-picture",()=>{
    if(held||dragging)return;
    if(active)send();
    else if(!busy)idle();
  });
  // Scrub locally. Only the released position is eligible for a switch.
  $("seek").addEventListener("input",()=>{dragging=true;},true);
  function settleSeek(){
    if(!dragging)return;
    dragging=false;
    if(active)send();
  }
  $("seek").addEventListener("change",settleSeek);
  $("seek").addEventListener("pointerup",settleSeek);
  $("seek").addEventListener("blur",settleSeek);
  $("seek").addEventListener("pointercancel",()=>{
    dragging=false;
    if(active)hold("Seek interrupted.");
  });
  document.addEventListener("visibilitychange",()=>{
    if(document.hidden){
      if(dragging||busy||(active&&$("follow").checked&&clockRunning()))hold("Automatic steps stopped in the background.");
    }else if(active&&id(picture())!==confirmed)hold("Selection changed while hidden.");
    else observe();
  });
  if(!key)return hold("Open Paper desk from the local launcher.");
  observe();
  setInterval(observe,2500);
})();

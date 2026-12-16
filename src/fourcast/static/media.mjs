// A local movie belongs to an exact agenda and row. Selecting a scene is never playback.
import {validLabel} from "./bundles.mjs";

const sizes={"lesson.mp4":512<<20,"poster.jpg":8<<20,"captions.vtt":2<<20,
  "captions.srt":2<<20,"transcript.txt":2<<20};

function check(ok) {if(!ok) throw Error("Check the lesson files, segment and original agenda.");}
function fields(value,keys) {
  check(value && typeof value==="object" && !Array.isArray(value) &&
    Object.keys(value).length===keys.length && keys.every(k=>Object.hasOwn(value,k)));
}
export function validateLesson(m,digest,rows) {
  fields(m,["version","title","bundle","agenda_sha256","segment","duration_ms","chapters","credits","rights","sha256"]);
  check(m.version===1 && /^[a-f0-9]{64}$/.test(digest) && m.agenda_sha256===digest);
  check(typeof m.bundle==="string" && /^[a-z0-9][a-z0-9_-]{0,79}$/.test(m.bundle));
  validLabel(m.title,200);validLabel(m.rights,2048);
  check(Array.isArray(m.credits) && m.credits.length>0 && m.credits.length<=128);
  m.credits.forEach(s=>validLabel(s,2048));
  check(Number.isInteger(m.segment) && m.segment>=1 && m.segment<=rows.length);
  check(Number.isInteger(m.duration_ms) && m.duration_ms>0 &&
    m.duration_ms<=rows[m.segment-1].seconds*1000+100);
  check(Array.isArray(m.chapters) && m.chapters.length>0 && m.chapters.length<=256);
  let previous=-1;
  for (const item of m.chapters) {
    fields(item,["start_ms","title"]);
    validLabel(item.title,200);
    const t=item.start_ms;
    check(Number.isInteger(t) && t>previous && t<m.duration_ms && (previous>=0 || t===0));
    previous=t;
  }
  fields(m.sha256,Object.keys(sizes));
  for (const v of Object.values(m.sha256)) check(typeof v==="string" && /^[a-f0-9]{64}$/.test(v));
  return m;
}

export async function readFiles(files,digest,rows) {
  const byName=new Map(Array.from(files,f=>[f.name,f]));
  check(files.length===6 && byName.size===6 && byName.get("lesson.json")?.size<=131072);
  const m=validateLesson(JSON.parse(await byName.get("lesson.json").text()),digest,rows);
  const assets={};
  for(const [name,limit] of Object.entries(sizes)) {
    const file=byName.get(name);
    check(file?.size>0 && file.size<=limit);
    const bytes=await file.arrayBuffer();
    const hash=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
    check(Array.from(hash,n=>n.toString(16).padStart(2,"0")).join("")===m.sha256[name]);
    if(name==="lesson.mp4") check(String.fromCharCode(...new Uint8Array(bytes,4,4))==="ftyp");
    if(name==="poster.jpg") check(new Uint8Array(bytes,0,3).join()==="255,216,255");
    if(name==="captions.vtt") check(new TextDecoder().decode(bytes).startsWith("WEBVTT"));
    assets[name]=new Blob([bytes],{type:{"lesson.mp4":"video/mp4","poster.jpg":"image/jpeg",
        "captions.vtt":"text/vtt"}[name]||"text/plain"});
  }
  return {m,assets};
}

const clock=ms=>[Math.floor(ms/60000),Math.floor(ms/1000)%60].map(n=>String(n).padStart(2,"0")).join(":");

export function lessonDeck({$,el,button,dialog,close,toast,act,current,choose,writable,read}) {
  let rows=[],digest,pack,video,still,armed=false,onAir=false,cc=true,version=0,urls=[],problem="";
  const deck=$("lessonDeck"), status=$("lessonStatus"), play=$("lessonPlay");
  const index=()=>pack.segment-1;
  const row=()=>rows[index()];
  const sameReturn=()=>video && rows[index()+1]?.id===row().id;
  const native=()=>current()?.media;
  const ready=()=>video && video.readyState>=2 && !video.error && !problem;
  const active=()=>pack && (video ? onAir : native()?.verified && native().active && native().scene===row().id);
  function url(blob) {const u=URL.createObjectURL(blob);urls.push(u);return u;}
  function interrupt() {
    armed=onAir=false;
    if(video) { video.pause();video.hidden=true; }
    if(still) still.hidden=true;
  }
  function clear() {
    version++;interrupt();
    if(video){video.removeAttribute("src");video.load();video.remove();}
    still?.remove();urls.forEach(u=>URL.revokeObjectURL(u));
    video=pack=still=digest=null;rows=[];urls=[];deck.hidden=true;problem="";
  }
  function paint() {
    if(!pack) return;
    const live=active(), state=current(), obs=native();
    const phase=video ? (video.ended?"Ended":video.paused?"Paused":"Playing") : obs?.phase;
    const ms=phase==="ENDED"?pack.duration_ms:video ? video.currentTime*1000 : obs?.position||0;
    const canPlay=live && writable() && (video?ready():["PLAYING","PAUSED","STOPPED","ENDED"].includes(phase));
    let text=video?(ready()?"Ready":"Loading…"):(obs?.verified?"OBS ready":"Check source");
    if(armed) text="Preview";
    if(live) text=video?phase:"OBS · "+phase.toLowerCase();
    if(!state || state.lock || !state.studio) text="Check desk";
    status.textContent=problem||text;
    status.classList.toggle("warning",!!problem||(!video&&!obs?.verified));
    deck.classList.toggle("playing",!!live);
    $("lessonProgress").value=live?Math.min(1,ms/pack.duration_ms):0;
    $("lessonClock").textContent=clock(Math.max(0,pack.duration_ms-(live?ms:0)))+" / "+clock(pack.duration_ms);
    play.textContent=(video?!video.paused:phase==="PLAYING")?"Pause":"Play";
    play.disabled=!canPlay || (!video && !["PLAYING","PAUSED"].includes(phase));
    $("lessonRestart").disabled=!canPlay || (!video && phase==="PLAYING" && ms<1000);
    $("lessonReturn").textContent=sameReturn()?"Return to scene":"Cue return";
    $("lessonReturn").title=sameReturn()?"End the lesson and reveal this same scene":"Cue the next row in Preview";
    $("lessonReturn").disabled=!live || !writable() || !rows[index()+1];
    $("lessonJump").disabled=!state;
    $("lessonCC").hidden=!video;
    $("lessonCC").setAttribute("aria-pressed",String(cc));
    if(still) still.hidden=!armed;
    if(video) {
      video.hidden=!onAir;
      const audio=state?.mixer?.find(c=>c.name==="Playback");
      video.muted=!audio || audio.mute || audio.db<=-100;
      video.volume=audio?Math.min(1,10**(audio.db/20)):0;
      status.title="Rehearsal meters are simulated. Playback follows mute and gain up to unity.";
    }
  }
  function attach(m,assets) {
    pack=validateLesson(m,digest,rows);
    if(assets) {
      video=el("video");video.preload="auto";video.playsInline=true;video.hidden=true;
      const v=video;
      v.setAttribute("aria-label",m.title);
      v.poster=url(assets["poster.jpg"]);
      still=el("img","","lessonPoster");still.alt="Lesson preview";still.src=v.poster;still.hidden=true;
      const track=el("track");
      Object.assign(track,{kind:"captions",label:"English",srclang:"en",default:cc,src:url(assets["captions.vtt"])});
      v.append(track);
      $("program").querySelector(".frame").append(v);
      $("preview").querySelector(".frame").append(still);
      v.onloadedmetadata=()=>{
        if(video===v && (!Number.isFinite(v.duration)||Math.abs(v.duration*1000-m.duration_ms)>150)){
          problem="Duration mismatch"; interrupt();paint();
        }
      };
      v.onerror=()=>{if(video===v){problem="Cannot decode";interrupt();paint();}};
      for(const name of ["loadeddata","timeupdate","playing","pause","ended"]) v.addEventListener(name,paint);
      v.src=url(assets["lesson.mp4"]);
    }
    deck.hidden=false;
    $("lessonJump").textContent=String(m.segment).padStart(2,"0")+"   "+m.title;
    $("lessonJump").title="Select "+row().label;
    paint();
  }
  async function bind(plan,hash,m) {
    clear();rows=plan;digest=hash;
    const serial=version;
    if(!m) return;
    try {
      const assets=current()?.mode==="rehearsal"?{}:null;
      if(assets) for(const k of ["poster.jpg","captions.vtt","lesson.mp4"]) assets[k]=await read(k);
      if(serial===version && !pack) attach(m,assets);
    } catch {if(serial===version) toast("Lesson unavailable. Check the pack and relaunch.");}
  }
  function update(state,fresh) {
    $("mediaButton").disabled=!state;
    if(!pack)return;
    if(!fresh || !state?.studio || state.lock || !state.scenes.some(s=>s.id===row().id)) interrupt();
    else {
      if(onAir && state.program!==row().id) interrupt();
      if(armed && state.preview!==row().id && state.program!==row().id) armed=false;
    }
    paint();
  }
  async function run(restart) {
    if(!active() || !writable())return;
    if(!video) {
      const data=native();
      return act("media",{source:data.source,operation:restart?"RESTART":data.phase==="PLAYING"?"PAUSE":"PLAY"});
    }
    if(!ready())return;
    if(!restart && !video.paused) return video.pause();
    if(restart || video.ended)video.currentTime=0;
    try {await video.play();} catch {if(onAir)toast("Playback paused. Press Play to start the lesson.");}
  }
  function confirm(action,args,i,next) {
    if(!pack || !video)return;
    if(action==="cue") {
      armed=!!(ready() && i===index() && args.scene===row().id && next.preview===row().id && !onAir);
    } else if(action==="take") {
      onAir=!!(armed && next.program===row().id && ready());
      armed=false;
      if(onAir) run(true);else interrupt();
    }
    paint();
  }
  $("lessonPlay").onclick=()=>run(false);
  $("lessonRestart").onclick=()=>run(true);
  $("lessonJump").onclick=()=>{choose(index());toast("Check the row, then Cue to preview.");};
  $("lessonReturn").onclick=()=>{
    if(!active() || !writable())return;
    choose(index()+1);
    if(sameReturn()){interrupt();paint();toast("Lesson ended. Check the next topic on the same scene.");}
    else $("cueSegment").click();
  };
  $("lessonCC").onclick=()=>{
    if(!video)return;
    cc=!cc;video.textTracks[0].mode=cc?"showing":"hidden";paint();
  };
  $("mediaButton").onclick=()=>{
    const body=dialog("Lesson media");
    if(pack) {
      body.append(el("h3",pack.title),el("p","Segment "+pack.segment+" · "+row().label+" · "+clock(pack.duration_ms)));
      for(const c of pack.chapters) body.append(el("p",clock(c.start_ms)+"    "+c.title,"chapterLine"));
      body.append(el("p",pack.credits.join(" · ")),el("p",pack.rights),
        button("Select lesson",()=>{choose(index());close();},"primary"));
      if(video)body.append(button("Unload lesson",()=>{const plan=rows,hash=digest;clear();rows=plan;digest=hash;close();}));
      return;
    }
    if(current()?.mode!=="rehearsal") {
      body.append(el("p","For native playback, launch Offline test with --lesson-pack and a dedicated scene in --bindings. Check the Media Source in OBS."));
      return;
    }
    if(!digest){body.append(el("p","Load the original agenda from Bundles first."));return;}
    body.append(el("p","Select all six files from the unzipped lesson folder. FourCast checks the agenda, timing and file hashes here in this tab."));
    const input=el("input"), note=el("p");
    input.type="file";input.multiple=true;input.id="lessonFiles";
    input.setAttribute("aria-label","Six lesson files");
    note.setAttribute("role","status");
    const serial=version;
    input.onchange=async()=>{
      input.disabled=true;note.textContent="Verifying lesson…";
      try {
        const {m,assets}=await readFiles(input.files,digest,rows);
        if(pack || version!==serial || !input.isConnected || !$("dialog").open || current()?.mode!=="rehearsal")return;
        attach(m,assets);close();toast("Lesson loaded. Select its row, cue and check Preview.");
      } catch(e) {note.textContent="Check all six files against the loaded agenda.";input.disabled=false;}
    };
    body.append(input,note);
  };
  window.addEventListener("pagehide",interrupt);
  return {bind,clear,update,confirm,interrupt,overlay:bus=>!!video && (bus==="program"?onAir:armed)};
}

"use strict";
// The portable deck emits local picture events. Only the separate, bound Test page has a switcher.
const $ = id => document.getElementById(id);
const book = JSON.parse($("edition").textContent);
const cards = book.cards;
const works = cards.filter(c => c.number);
const chapters = cards.filter(c => c.kind === "chapter");
const marks = new Map();
const folded = new Set(chapters.slice(1).map(c => c.chapter));
const sec = n => String(Math.floor(n)).padStart(2,"0");
const clock = t => [sec(t/3600), sec(t/60%60), sec(t%60)].join(":");
const text = (tag, value, cls="") => {
  const node = document.createElement(tag);
  node.textContent = value;
  node.className = cls;
  return node;
};
const link = (url, label) => {
  const a = text("a", label+" ↗");
  a.href = url;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  return a;
};
let current = 0, offset = 0, started = null, screenWindow = null, screenDocument = null;
const position = () => Math.min(book.seconds, offset + (started === null ? 0 : (performance.now()-started)/1000));
// Explicit read-only interface for the opt-in /review-stage presenter (review.js).
window.reviewClock = Object.freeze({running: () => started !== null});
const at = seconds => cards.findIndex(c => seconds>=c.start && seconds<c.end);

// A family of closed parametric curves. The chapter changes the winding count.
function engraving(canvas, card) {
  const ctx=canvas.getContext("2d"), size=canvas.width, tau=2*Math.PI;
  ctx.clearRect(0,0,size,size);
  const n=[2,3,4,2,5,3,6,4,5,2][card.chapter];
  const turn=(card.number||0)*.17;
  const samples=600, lines=64, paths=[];
  let x0=Infinity, y0=Infinity, x1=-Infinity, y1=-Infinity;
  for(let j=0;j<lines;j++){
    const v=j*tau/lines, path=[];
    for(let i=0;i<=samples;i++){
      const t=i*tau/samples, r=1.2+.59*Math.cos(v+t), R=2.14+.37*Math.sin(v-2*t);
      const u=n*t+turn+.16*Math.cos(v);
      const x=r*Math.sin(t)+R*Math.sin(u), y=-r*Math.cos(t)+R*Math.cos(u);
      x0=Math.min(x0,x); x1=Math.max(x1,x);
      y0=Math.min(y0,y); y1=Math.max(y1,y);
      path.push([x,y]);
    }
    paths.push(path);
  }
  const k=.94*size/Math.max(x1-x0,y1-y0);
  const gradient=ctx.createLinearGradient(size*.15,0,size*.85,size*.87);
  for(const [point,color] of [[0,"#fff7df"],[.21,"#fff7df"],[.33,"#ff5032"],[.46,"#fd3b22"],
      [.54,"#fff9ec"],[.68,"#ff4328"],[.79,"#ff4127"],[.95,"#fff7df"]])gradient.addColorStop(point,color);
  ctx.lineWidth=1.65;
  ctx.strokeStyle=gradient;
  for (const path of paths) {
    ctx.beginPath();
    for(const [x,y] of path)ctx.lineTo(size/2+k*(x-(x1+x0)/2),size/2+k*(y-(y1+y0)/2));
    ctx.stroke();
  }
}

function drawSlate(slate,c) {
  const set=(which,s)=>{slate.querySelector("."+which).textContent=s;};
  slate.className = "slate "+c.kind+(c.number?" work":"");
  const title=slate.querySelector(".headline");
  set("folio", c.chapter ? "DAF   /   "+sec(c.chapter)+"   /   "+c.kind : "DAF   /   ReviewStream   2026");
  set("headline",c.short);
  set("byline",c.question);
  set("foot","Daniel Ari Friedman   /   ReviewStream 2026");
  if(c.kind==="opening"){
    title.replaceChildren("A year in",document.createElement("br"),text("em","130")," papers");
    set("byline","Daniel Ari Friedman");
    set("foot","9 chapters  ·  11 companion works");
  }else if(c.number){
    set("folio","DAF  /  "+sec(c.chapter)+"  /  "+c.type+"  "+c.number+(c.kind==="spotlight"?"  /  Spotlight":""));
    const author=c.number===2?"Active Inference Institute":c.number===237?"Presenter program":
      c.authors[0].split(",")[0]+(c.authors.length>1?" et al.":"");
    set("foot",author+"  ·  "+(c.doi || "danielarifriedman.com  /  "+c.number));
  }
  // Bound long titles independently of the audience viewport.
  title.style.fontSize="";
  const by=slate.querySelector(".byline");
  by.style.fontSize="";
  for(const el of [title,by]){
    for(let n=0;n<14;n++){
      if(el.offsetHeight<=slate.clientHeight*(el===title?(c.number ? .36 : .46):.23))break;
      el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)*95/slate.clientWidth)+"cqw";
    }
  }
  engraving(slate.querySelector("canvas"),c);
}

// A spotlight starts with the question. Only the host reveals the comparison.
function drawEvidence(c) {
  const figure=$("figure");
  figure.replaceChildren();
  figure.hidden=true;
  $("reveal").hidden=!c.figure;
  $("reveal").textContent="Reveal comparison";
  $("reveal").setAttribute("aria-pressed","false");
  if(!c.figure)return;
  const [label,title,...rows]=c.figure;
  const caption=rows.pop();
  figure.append(text("small",label),text("strong",title));
  for(const [name,value,scale,display] of rows){
    const row=text("div","","result");
    row.append(text("span",name),text("b",display|| (scale ? value+" / "+scale : value)));
    if(scale){
      const track=text("div","","bar");
      const fill=text("div","");
      fill.style.width=100*value/scale+"%";
      track.append(fill);
      if(c.number===256)track.classList.add("target");
      row.append(track);
    }
    figure.append(row);
  }
  figure.append(text("p",caption));
}
$("reveal").onclick=()=>{
  const figure=$("figure");
  if(!cards[current].figure)return;
  figure.hidden=!figure.hidden;
  $("reveal").textContent=figure.hidden?"Reveal comparison":"Hide comparison";
  $("reveal").setAttribute("aria-pressed",String(!figure.hidden));
  syncScreen();
  pictureChanged();
};

function pictureChanged(){
  document.dispatchEvent(new Event("review-picture"));
}

function syncScreen(){
  if(!screenWindow || screenWindow.closed)return;
  try{
    if(screenWindow.document!==screenDocument)throw Error();
  }catch{
    screenWindow=null;
    screenDocument=null;
    $("status").textContent="Audience disconnected. Reopen the window and verify capture.";
    $("audience").textContent="Audience window ↗";
    return;
  }
  const target=screenWindow.document;
  const source=document.querySelector("#preview .slate");
  const clean=source.cloneNode(true);
  target.body.replaceChildren(clean);
  clean.querySelector("canvas").getContext("2d").drawImage(source.querySelector("canvas"),0,0);
}
$("audience").onclick=()=>{
  if(screenWindow && !screenWindow.closed){
    syncScreen();
    if(screenWindow){screenWindow.focus();return;}
  }
  screenWindow=window.open("","_blank","popup,width=1280,height=720");
  if(!screenWindow){$("status").textContent="Allow the audience window for this page, then try again.";return;}
  const d=screenWindow.document;
  screenDocument=d;
  d.title="FourCast · Audience · ReviewStream 2026";
  d.head.append(document.querySelector("style,link[rel=stylesheet]").cloneNode(true));
  d.body.className="screen";
  syncScreen();
  $("audience").textContent="Show audience ↗";
  $("status").textContent="Audience window open. Card changes appear there immediately.";
};

function mark(c) {
  if(!c.number)return;
  if(marks.has(c.number))marks.delete(c.number);
  else marks.set(c.number,Math.floor(position()));
  drawList();
}
function drawList(reveal=false){
  const q=$("query").value.toLowerCase().trim(), f=$("filter").value;
  const pane=$("rows"), start=pane.scrollTop, frag=document.createDocumentFragment();
  const focus=document.activeElement;
  const key=focus.dataset?.item;
  const index=key?[...pane.querySelectorAll(".mark")].indexOf(focus):-1;
  $("progress").value=marks.size;
  updateSteps();
  $("count").textContent=marks.size+" / "+works.length+" reviewed";
  let block=0;
  for(const [i,c] of cards.entries()){
    if(f==="pending" ? (!c.number||marks.has(c.number)) : f && Number(f)!==c.chapter)continue;
    if(q && ![c.short,c.title,c.number && "#"+c.number,c.type,c.doi,c.citation_key,c.hook,
       ...(c.authors||[])].join(" ").toLowerCase().includes(q))continue;
    if(c.chapter && block!==c.chapter){
      block=c.chapter;
      const group=text("button","","group");
      const list=works.filter(w=>w.chapter===c.chapter), open=q||f||!folded.has(block);
      group.append(text("span",(open?"⌄ ":"› ")+sec(block)+"  "+chapters[block-1].short),
        text("small",list.filter(w=>marks.has(w.number)).length+" / "+list.length));
      group.setAttribute("aria-expanded",String(Boolean(open)));
      group.dataset.item="chapter"+block;
      group.onclick=()=>{
        if(q||f){$("query").value="";$("filter").value="";folded.delete(c.chapter);}
        else if(folded.has(c.chapter))folded.delete(c.chapter);
        else folded.add(c.chapter);
        drawList();
      };
      frag.append(group);
    }
    if(!q&&!f&&c.chapter&&folded.has(c.chapter))continue;
    const row=text("div","","row"+(current===i?" current":""));
    const jump=text("button","","jump");
    jump.append(text("span",c.number||"—","num"),text("time",clock(c.start)),text("span",c.kind==="chapter"?"Chapter introduction":c.short));
    jump.title=c.title||c.short;
    jump.dataset.item="card"+i;
    if(i===current)jump.setAttribute("aria-current","true");
    jump.onclick=()=>go(i);
    row.append(jump);
    if(c.number){
      const check=text("button",marks.has(c.number)?"✓":"","mark");
      check.dataset.item="mark"+i;
      check.setAttribute("aria-label","Reviewed #"+c.number);
      check.setAttribute("aria-pressed",String(marks.has(c.number)));
      check.onclick=()=>mark(c);
      row.append(check);
    }
    frag.append(row);
  }
  if(!frag.childNodes.length)frag.append(text("p",f==="pending"&&!q?"All works marked.":"No matches. Try a number or an author."));
  pane.replaceChildren(frag);
  pane.scrollTop=start;
  if(key){
    const same=[...pane.querySelectorAll("[data-item]")].find(el=>el.dataset.item===key);
    const buttons=pane.querySelectorAll(".mark");
    (same||buttons[Math.min(index,buttons.length-1)]||$("filter")).focus({preventScroll:true});
  }
  if(reveal){
    const now=pane.querySelector(".current");
    if(now){
      const y=now.getBoundingClientRect(), box=pane.getBoundingClientRect();
      if(y.bottom>box.bottom||y.top<box.top)pane.scrollTop+=y.top-box.top-box.height*.35;
    }
  }
}

// Jump by catalog type without implying that skipped works have been reviewed.
let route="papers", pinned=null;
const sequences={
  papers:cards.filter(c=>c.type==="Paper"),
  works,
  show:cards
};
function neighbor(direction){
  const order=sequences[route];
  return direction>0 ? order.find(c=>c.start>cards[current].start) :
    [...order].reverse().find(c=>c.start<cards[current].start);
}
$("pin").onclick=()=>{
  pinned=pinned===current?null:current;
  updateSteps();
};
$("returnPin").onclick=()=>{
  if(pinned===null)return;
  $("query").value=$("filter").value="";
  go(pinned);
};
function updateSteps(){
  const pin=cards[pinned], here=pinned===current;
  $("pin").textContent=here?"Unpin":pin?"Replace pin":"Pin card";
  $("pin").setAttribute("aria-pressed",String(here));
  $("returnPin").hidden=!pin||here;
  $("shortcuts").hidden=!$("returnPin").hidden;
  if(pin){
    $("returnPin").textContent="Return to "+(pin.number?"#"+pin.number:clock(pin.start))+" · "+pin.short;
    $("returnPin").title=$("returnPin").textContent;
  }
  const c=cards[current], next=neighbor(1), order=sequences[route], n=order.indexOf(c);
  const noun={papers:"paper",works:"work",show:"card"}[route];
  $("stepIndex").textContent=(n<0?"—":n+1)+" / "+order.length;
  $("back").disabled=!neighbor(-1);
  $("forward").disabled=!next;
  $("forward").textContent="Next "+noun+" →";
  $("finish").disabled=!c.number||(!next&&marks.has(c.number));
  $("finish").textContent=marks.has(c.number)?(next?"Reviewed · Next →":"Reviewed ✓"):next?"Mark & next":"Mark reviewed";
  $("upNext").textContent=next?"Up next   "+(next.number?"#"+next.number+" · ":"")+next.short:"End of sequence";
  $("upNext").title=$("upNext").textContent;
}
function step(direction,reviewed=false){
  const next=neighbor(direction), c=cards[current];
  if(reviewed){
    if(!c.number)return;
    if(!marks.has(c.number))mark(c);
  }
  if(!next)return;
  $("query").value=$("filter").value="";
  go(cards.indexOf(next));
}
for(const name of Object.keys(sequences))$(name).onclick=()=>{
  route=name;
  for(const other of Object.keys(sequences))$(other).setAttribute("aria-pressed",String(name===other));
  updateSteps();
};
$("back").onclick=()=>step(-1);
$("forward").onclick=()=>step(1);
$("finish").onclick=()=>step(1,true);

function present(i,reveal=true){
  current=i;
  const c=cards[i];
  if(c.chapter)folded.delete(c.chapter);
  drawEvidence(c);
  drawSlate(document.querySelector("#preview .slate"),c);
  syncScreen();
  $("heading").textContent=c.short;
  $("speech").replaceChildren(...[c.hook,c.demo].filter(Boolean).map(s=>text("p",s)));
  $("question").textContent=c.question;
  $("bridge").textContent=c.bridge||"";
  const source=$("source");
  source.replaceChildren();
  if(c.number){
    source.append(text("p",c.title),text("p",c.authors.join(" · ")||"Active Inference Institute"),
      link(c.page,"Catalog #"+c.number),link(c.url,c.doi||"Source"));
    if(c.number===265)source.append(link("https://youtu.be/8RNEMBwJDHw","Within the Wind"));
  }
  $("prev").disabled=i===0;
  $("next").disabled=i===cards.length-1;
  for(const [idx,b] of [...$("ticks").children].entries())b.classList.toggle("now",idx+1===c.chapter);
  drawList(reveal);
  pictureChanged();
}

function seek(t){
  offset=Math.min(book.seconds,Math.max(0,t));
  if(started!==null)started=performance.now();
  const i=at(offset);
  present(i<0?cards.length-1:i);
  tick();
}
function go(i){
  if(!cards[i])return;
  if(started===null)return seek(cards[i].start);
  $("follow").checked=false;
  present(i);
  tick();
}
$("compact").onclick=()=>{
  const on=document.querySelector(".panel").classList.toggle("compact");
  $("compact").setAttribute("aria-pressed",String(on));
  $("compact").textContent=on?"Full preview":"Focus notes";
  document.querySelector(".panel").scrollTop=0;
};
function transport(){
  const play=$("play");
  play.textContent=started===null?"▶":"Ⅱ";
  play.setAttribute("aria-label",started===null?"Start clock":"Pause clock");
}
function tick(){
  const t=Math.floor(position());
  if(t===book.seconds && started!==null){
    offset=t;
    started=null;
    transport();
    if($("follow").checked&&current!==cards.length-1)present(cards.length-1);
  }
  const i=at(t);
  if($("follow").checked&&i>=0&&i!==current)present(i);
  const c=cards[current], left=c.end-t;
  $("elapsed").textContent=clock(t);
  const delta=t<c.start?"Early "+clock(c.start-t):(left<=0?"Over ":"")+clock(Math.abs(left));
  $("remaining").textContent=t===book.seconds?"End of show":"Cue "+sec(c.cue)+" · "+delta;
  $("seek").value=t;
  $("seek").setAttribute("aria-valuetext",clock(t));
  if(screenWindow && screenWindow.closed){
    screenWindow=null;
    screenDocument=null;
    $("audience").textContent="Audience window ↗";
    $("status").textContent="Audience window closed. Reopen and verify capture before continuing.";
  }
}
$("play").onclick=()=>{
  if(started===null){
    if(offset>=book.seconds)seek(0);
    started=performance.now();
  }else{offset=position();started=null;}
  transport();tick();
};
$("prev").onclick=()=>go(current-1);
$("next").onclick=()=>go(current+1);
$("query").oninput=()=>drawList();
$("filter").onchange=()=>drawList();
$("follow").onchange=tick;
$("seek").oninput=()=>seek(Number($("seek").value));
// Restore marks from this edition only. A file never changes the picture or clock.
$("restore").onclick=()=>$("coverage").click();
$("coverage").onchange=async e=>{
  const file=e.target.files[0];
  if(!file)return;
  e.target.value="";
  try{
    if(file.size>256*1024)throw Error();
    const data=JSON.parse(await file.text());
    if(data.edition!==book.agenda_sha256||data.source!==book.source||
       !Array.isArray(data.works)||data.works.length!==works.length)throw Error();
    const restored=new Map();
    for(const [i,row] of data.works.entries()){
      const w=works[i];
      if(row.number!==w.number||row.citation_key!==w.citation_key||
         row.planned!==clock(w.start)||typeof row.reviewed!=="boolean")throw Error();
      if(!row.reviewed)continue;
      if(typeof row.markedAt!=="string"||!/^0[0-2]:[0-5]\d:[0-5]\d$/.test(row.markedAt))throw Error();
      const [h,m,s]=row.markedAt.split(":").map(Number);
      const t=h*3600+m*60+s;
      if(t>book.seconds)throw Error();
      restored.set(row.number,t);
    }
    const before=marks.size;
    for(const [id,t] of restored)if(!marks.has(id))marks.set(id,t);
    drawList();
    $("status").textContent="Merged "+(marks.size-before)+" new marks. Clock and audience unchanged.";
  }catch{
    $("status").textContent="Choose a coverage log from this edition. No marks changed.";
  }
};
$("indexLink").href=book.source;
$("export").onclick=()=>{
  const list=works.map(c=>({number:c.number,citation_key:c.citation_key,planned:clock(c.start),
    reviewed:marks.has(c.number),markedAt:marks.has(c.number)?clock(marks.get(c.number)):null}));
  const data={edition:book.agenda_sha256,source:book.source,clock:clock(position()),works:list};
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
  a.download="ReviewStream-2026-coverage.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
for(const c of chapters){
  const opt=text("option",sec(c.chapter)+" · "+c.short);
  opt.value=c.chapter;$("filter").append(opt);
  const b=text("button","Ch. "+c.chapter);
  b.title=c.short+" · "+clock(c.start);
  b.style.left=(100*c.start/book.seconds)+"%";
  b.onclick=()=>{$("filter").value="";$("query").value="";go(cards.indexOf(c));};
  $("ticks").append(b);
}
document.addEventListener("keydown",e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||e.repeat||e.target.matches("input,select")||
     (e.key===" "&&e.target.matches("button,a")))return;
  const actions={ArrowRight:"next",ArrowLeft:"prev"," ":"play"};
  if(actions[e.key]){e.preventDefault();$(actions[e.key]).click();}
  const key=e.key.toLowerCase();
  if(key==="m")mark(cards[current]);
  if(key==="j")$(e.shiftKey?"finish":"forward").click();
  if(key==="k")$("back").click();
  if(key==="r"&&!$("reveal").hidden)$("reveal").click();
});
present(0,false);
tick();
setInterval(tick,200);

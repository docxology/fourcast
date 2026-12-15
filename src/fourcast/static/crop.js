export async function editCrop(item, {state, $, el, dialog, close, button, request, act}) {
  const guard = state.guard;
  const body = dialog("Crop · " + item.name, true);
  const pending = el("p","Reading source…");
  body.append(pending);
  const ref = {item:item.id,stamp:item.stamp};
  let data;
  try {
    data = (await request("snapshot",{which:"source",guard,...ref})).data;
  } catch {
    pending.textContent = "Source unavailable. Check the capture in Preview.";
    return;
  }
  if (!pending.isConnected || !$("dialog").open) return;
  const [w,h] = item.size;
  const area = el("div","","cropArea");
  const img = el("img");
  img.draggable = false;
  img.alt = "Uncropped source";
  img.src = data;
  const box = el("div");
  area.append(img,box);
  const coords = el("div","","coords");
  const inputs = ["Left","Top","Right edge","Bottom edge"].map((title,i) => {
    const label = el("label",title);
    const field = el("input");
    Object.assign(field,{type:"number",min:0,max:i%2 ? h : w,value:item.rect[i],step:1});
    field.oninput = draw;
    label.append(field);
    coords.append(label);
    return field;
  });
  const values = () => inputs.map(n => n.valueAsNumber);
  const line = el("div","","line");
  const size=el("output","","cropStats");
  const apply = button("Apply to Preview",() => {
    close();
    act("crop",{...ref,rect:values()},guard);
  },"primary");
  const fit=ratio=>{
    const width=Math.min(w,Math.max(1,Math.round(h*ratio)));
    const height=Math.min(h,Math.max(1,Math.round(w/ratio)));
    const x=Math.floor((w-width)/2), y=Math.floor((h-height)/2);
    update([x,y,x+width,y+height]);
  };
  line.append(button("Center 16∶9",()=>fit(16/9)),button("Square",()=>fit(1)),
    button("Original",() => update(item.rect)),button("Full frame",() => update([0,0,w,h])),apply);
  function draw() {
    const [x,y,r,b] = values();
    box.hidden = apply.disabled = !(values().every(Number.isInteger) && 0 <= x && x < r && r <= w && 0 <= y && y < b && b <= h);
    size.textContent=apply.disabled?"Enter a nonempty rectangle inside the source.":
      (r-x)+" × "+(b-y)+" px kept · "+Math.round((r-x)*(b-y)/(w*h)*100)+"% of source";
    Object.assign(box.style,{left:x/w*100+"%", top:y/h*100+"%", width:(r-x)/w*100+"%",height:(b-y)/h*100+"%"});
  }
  function update(rect) {
    rect.forEach((v,i) => inputs[i].value = v);
    draw();
  }
  function nativePoint(event) {
    const rect = img.getBoundingClientRect();
    const scale = (n,limit) => Math.round(limit * Math.min(1,Math.max(0,n)));
    return [scale((event.clientX-rect.left)/rect.width,w),scale((event.clientY-rect.top)/rect.height,h)];
  }
  let start;
  area.onpointerdown = event => {
    if (!event.isPrimary || event.button !== 0) return;
    area.setPointerCapture(event.pointerId);
    start = nativePoint(event);
  };
  area.onpointermove = event => {
    if (!start || !area.hasPointerCapture(event.pointerId)) return;
    const [x,y] = nativePoint(event);
    update([Math.min(x,start[0]),Math.min(y,start[1]),Math.max(x,start[0]),Math.max(y,start[1])]);
  };
  area.onlostpointercapture = () => start = null;
  body.replaceChildren(el("p","Drag to keep a region, or enter edge coordinates in " + w + " × " + h +
    " source pixels. Position and bounds stay unchanged."),area,coords,size,line);
  draw();
}

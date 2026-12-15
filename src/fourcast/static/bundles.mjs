// Bundle v1 is deliberately data only. A label cannot name a command or a URL to open.
export const MAX_BYTES = 131072;

function shape(value, keys) {
  if (value === null || typeof value !== "object" || Array.isArray(value) ||
      Object.keys(value).length !== keys.length || !keys.every(key => Object.hasOwn(value,key))) {
    throw Error("Expected fields " + keys.join(", ") + ".");
  }
}

// Match launch.py. The Unicode flag rejects unpaired surrogates, while valid
// astral symbols count as two UTF-16 units toward the original length limit.
export function validLabel(value, limit=80) {
  if (typeof value !== "string" || !value.trim() || value.length > limit ||
      /[\u0000-\u001f\u007f-\u009f\ud800-\udfff\u2028-\u202e\u2066-\u2069]/u.test(value)) {
    throw Error("Use short, single-line names and labels.");
  }
  return value.trim();
}

export function parseBundle(bytes) {
  if (!(bytes instanceof ArrayBuffer || bytes instanceof Uint8Array)) {
    throw Error("Expected UTF-8 bundle bytes.");
  }
  if (bytes.byteLength > MAX_BYTES) throw Error("Use a JSON file up to 128 KiB.");
  let text;
  try {
    text = new TextDecoder("utf-8", {fatal:true}).decode(bytes);
  } catch {
    throw Error("Save the bundle as UTF-8 JSON.");
  }
  return validate(JSON.parse(text));
}

export function validate(value) {
  shape(value, ["version","title","segments"]);
  if (value.version !== 1) throw Error("Unsupported bundle version.");
  if (!Array.isArray(value.segments) || !value.segments.length || value.segments.length > 256) {
    throw Error("A bundle needs 1 to 256 segments.");
  }
  return {
    version:1,
    title:validLabel(value.title),
    segments:Array.from(value.segments, segment => {
      shape(segment, ["role","label","minutes"]);
      const {minutes} = segment;
      if (!Number.isInteger(minutes) || minutes < 1 || minutes > 1440) {
        throw Error("Durations must be whole minutes from 1 to 1440.");
      }
      return {role:validLabel(segment.role,40),label:validLabel(segment.label),minutes};
    })
  };
}

export function bind(bundle, roles, catalog) {
  return validate(bundle).segments.map(({role,label,minutes}) => {
    const id = roles.get(role);
    if (typeof id !== "string" || !id.trim() || !catalog.has(id)) {
      throw Error("Choose a current scene for " + role + ".");
    }
    return {id,label,seconds:minutes*60};
  });
}

// Emit opaque aliases. Never serialize the local scene names, IDs, profile or run notes.
export function portable(title, rows) {
  if (!Array.isArray(rows) || !rows.length || rows.length>256) {
    throw Error("A bundle needs 1 to 256 segments.");
  }
  const aliases = new Map();
  const segments = Array.from(rows, ({id,label,seconds}) => {
    if (typeof id !== "string" || !id.trim()) throw Error("Choose a scene for every segment.");
    if (!Number.isInteger(seconds)) throw Error("Use whole minutes for every segment.");
    if (!aliases.has(id)) aliases.set(id,"Shot " + (aliases.size + 1));
    return {role:aliases.get(id),label,minutes:seconds/60};
  });
  return validate({version:1,title,segments});
}

export function timestamp(seconds) {
  if (!Number.isSafeInteger(seconds) || seconds<0) throw Error("Use whole elapsed seconds.");
  return [Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60]
    .map(n=>String(n).padStart(2,"0")).join(":");
}

export function chapters(entries) {
  return entries.filter(e=>e.kind==="chapter").map(e=>{
    if (typeof e.text!=="string") throw Error("Check chapter titles before exporting.");
    const title = e.text.replace(/[\r\n\u0085\u2028\u2029]+/gu," ");
    return timestamp(e.seconds)+" "+validLabel(title,300);
  }).join("\n");
}

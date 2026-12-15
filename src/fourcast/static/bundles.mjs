// Bundle v1 is deliberately data only. A label cannot name a command or a URL to open.
export const MAX_BYTES = 131072;

function shape(value, keys) {
  if (value === null || typeof value !== "object" || Array.isArray(value) ||
      Object.keys(value).length !== keys.length || !keys.every(key => Object.hasOwn(value,key))) {
    throw Error("Expected fields " + keys.join(", ") + ".");
  }
}

function field(value, limit) {
  if (typeof value !== "string" || !value.trim() || value.length > limit ||
      /[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/u.test(value)) {
    throw Error("Use short, single-line names and labels.");
  }
  return value.trim();
}

export function validate(value) {
  shape(value, ["version","title","segments"]);
  if (value.version !== 1) throw Error("Unsupported bundle version.");
  if (!Array.isArray(value.segments) || !value.segments.length || value.segments.length > 256) {
    throw Error("A bundle needs 1 to 256 segments.");
  }
  return {
    version:1,
    title:field(value.title,80),
    segments:value.segments.map(segment => {
      shape(segment, ["role","label","minutes"]);
      const {minutes} = segment;
      if (!Number.isInteger(minutes) || minutes < 1 || minutes > 1440) {
        throw Error("Durations must be whole minutes from 1 to 1440.");
      }
      return {role:field(segment.role,40),label:field(segment.label,80),minutes};
    })
  };
}

export function bind(bundle, roles, catalog) {
  return validate(bundle).segments.map(({role,label,minutes}) => {
    const id = roles.get(role);
    if (!id || !catalog.has(id)) throw Error("Choose a current scene for " + role + ".");
    return {id,label,seconds:minutes*60};
  });
}

// Emit opaque aliases. Never serialize the local scene names, IDs, profile or run notes.
export function portable(title, rows) {
  const aliases = new Map();
  const segments = rows.map(({id,label,seconds}) => {
    if (!aliases.has(id)) aliases.set(id,"Shot " + (aliases.size + 1));
    return {role:aliases.get(id),label,minutes:seconds/60};
  });
  return validate({version:1,title,segments});
}

export function timestamp(seconds) {
  return [Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60]
    .map(n=>String(n).padStart(2,"0")).join(":");
}

export function chapters(entries) {
  return entries.filter(e=>e.kind==="chapter")
    .map(e=>timestamp(e.seconds)+" "+e.text).join("\n");
}

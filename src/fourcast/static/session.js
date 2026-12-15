// A disabled or full tab store must not interrupt controls, even during polling.
const shadow = new Map();
let fallback = false;
function useMemory() {
  if (fallback) return;
  fallback = true;
  document.getElementById("storageNotice").hidden = false;
}
export const storage = {
  getItem(name) {
    if (shadow.has(name)) return shadow.get(name);
    try { return sessionStorage.getItem(name); }
    catch { useMemory(); return null; }
  },
  setItem(name, value) {
    shadow.set(name, String(value));
    try { sessionStorage.setItem(name, value); }
    catch {
      useMemory();
      // Do not restore an older plan when a larger replacement failed.
      try { sessionStorage.removeItem(name); } catch {}
    }
  },
  removeItem(name) {
    shadow.set(name, null);
    try { sessionStorage.removeItem(name); } catch { useMemory(); }
  }
};
export function saved(name) {
  try { return JSON.parse(storage.getItem(name)); }
  catch { storage.removeItem(name); return null; }
}

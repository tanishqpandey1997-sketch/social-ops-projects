/* Detent: the one place for colours, parts, prices and orders. Used by the build page and the order desk.
   Orders live only in this browser (localStorage). Nothing is sent anywhere. */
export const COLORS = {
  bone: { name: "Bone", hex: "#e4dfd3" }, white: { name: "Chalk", hex: "#f4f1ea" }, graphite: { name: "Graphite", hex: "#2e2f31" },
  signal: { name: "Signal", hex: "#ff4f1a" }, moss: { name: "Moss", hex: "#5d6b4e" }, sky: { name: "Sky", hex: "#9db9cf" }
};
export const SWITCHES = { smooth: { name: "Smooth", note: "No bump, light press" }, bump: { name: "Bump", note: "You feel each press" }, silent: { name: "Silent", note: "For shared rooms", add: 400 } };
export const PRESETS = {
  bone: { body: "bone", keys: "white", first: "signal", knob: "signal" },
  graphite: { body: "graphite", keys: "graphite", first: "bone", knob: "bone" },
  signal: { body: "signal", keys: "white", first: "graphite", knob: "graphite" }
};
export const BASE = 7400, ENGRAVE = 300;
export const price = s => BASE + (SWITCHES[s.sw].add || 0) + (s.text ? ENGRAVE : 0);
export const inr = n => "₹" + n.toLocaleString("en-IN");
export const STAGES = ["New", "Quoted", "Building", "Packed", "Sent"];
const KEY = "detent-orders-v1", DAY = 864e5;
export const day = (n, from = Date.now()) => from + n * DAY;
export const nice = t => new Date(t).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });

// made-up orders, dated from today so the desk always looks like a normal week
function sample() {
  const o = (id, who, via, stage, p, sw, text, due, ago, msg, done = []) => ({ id, who, via, stage, spec: { ...PRESETS[p], ...(typeof p === "object" ? p : {}), sw, text }, due: day(due), msgs: msg.map(([me, t], i) => ({ me: !!me, t, at: Date.now() - (ago - i * .6) * 36e5 })), done });
  return [
    o("D-1048", "Mira", "Instagram", 0, "signal", "bump", "", 9, 3, [[0, "Hi! Can I get this in orange? And does it work with a Mac?"]]),
    o("D-1047", "Jonas", "Email", 0, "graphite", "silent", "STUDIO B", 9, 7, [[0, "Looking for two quiet ones for our edit room. Can you engrave them?"]]),
    o("D-1046", "Aditi", "Instagram", 1, { body: "sky", keys: "white", first: "signal", knob: "white" }, "smooth", "ADITI", 8, 20, [[0, "Is the sky blue one real??"], [1, "It is. Sky body, chalk keys, your name on it: ₹7,700. Want me to start?"], [0, "Yes! How long does it take?"]]),
    o("D-1045", "Leo", "Website", 1, "bone", "bump", "", 7, 26, [[0, "Ordered from the site. Can I pay by UPI?"], [1, "Yes. I’ll send the link with your quote today."]]),
    o("D-1043", "Farah", "Website", 2, { body: "moss", keys: "bone", first: "bone", knob: "graphite" }, "silent", "", 2, 70, [[0, "Ordered! Take your time with it."], [1, "Thank you. The body is printing today."]], [0, 1]),
    o("D-1042", "Kabir", "Instagram", 2, "graphite", "bump", "KBR", 0, 96, [[0, "Any update on my pad?"]], [0, 1, 2]),
    o("D-1040", "Noor", "Email", 3, "bone", "silent", "", 0, 120, [[0, "Please use the office address, not home."], [1, "Updated. It goes to the office."]], [0, 1, 2, 3]),
    o("D-1039", "Tom", "Website", 4, "signal", "smooth", "", -1, 190, [[1, "It’s on the way. Tracking is in your email."]], [0, 1, 2, 3])
  ];
}
export function load() {
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (Array.isArray(s) && s.length) return s; } catch (e) {}
  const s = sample(); save(s); return s;
}
export function save(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {} }
export function reset() { try { localStorage.removeItem(KEY); } catch (e) {} return load(); }
export function add(spec, who) {
  const list = load(), id = "D-" + (Math.max(...list.map(o => +o.id.slice(2))) + 1);
  list.unshift({ id, who: who || "You", via: "Website", stage: 0, mine: true, spec, due: day(9), msgs: [{ me: false, t: "Ordered from the build page.", at: Date.now() }], done: [] });
  save(list); return id;
}
// the pad from above, in the order's own colours
export function padSvg(s) {
  const c = k => COLORS[k].hex, esc = t => t.replace(/[<&>"]/g, "");
  let k = ""; for (let i = 0; i < 9; i++) k += `<rect x="${11.6 + (i % 3) * 19.8}" y="${14 + Math.floor(i / 3) * 19.8}" width="18" height="18" rx="3" fill="${c(i ? s.keys : s.first)}"/><rect x="${13.8 + (i % 3) * 19.8}" y="${15.7 + Math.floor(i / 3) * 19.8}" width="13.6" height="13.6" rx="3.4" fill="#fff" opacity=".13"/>`;
  return `<svg viewBox="0 0 130 86" aria-hidden="true"><rect width="130" height="86" rx="12.5" fill="${c(s.body)}"/><rect x="8.900" y="12.400" width="61.200" height="61.200" rx="4.200" fill="#151516"/>${k}<rect x="89" y="12" width="33" height="15" rx="3" fill="#0b0b0c"/><rect x="92" y="18" width="14" height="3" rx="1" fill="#ff4f1a"/><circle cx="105.500" cy="55.500" r="16.600" fill="${c(s.knob)}"/><circle cx="105.500" cy="55.500" r="13.800" fill="#fff" opacity=".12"/><rect x="104.800" y="43" width="1.500" height="6" rx=".7" fill="${s.knob === "signal" ? "#fff" : "#ff4f1a"}"/>${s.text ? `<text x="9.500" y="81" font-size="4" font-weight="600" fill="#888">${esc(s.text)}</text>` : ""}</svg>`;
}

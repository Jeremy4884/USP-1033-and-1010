// Static QC: script syntax, banned characters/patterns, and structure checks. Exit 1 on failure.
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const target = process.argv[2] || "usp1033_en.html";
const html = fs.readFileSync(path.join(here, "..", target), "utf8");
let fail = 0; const log = (ok, msg) => { if (!ok) fail++; console.log(`${ok ? "PASS" : "FAIL"} ${msg}`); };
for (const m of html.matchAll(/<script(?: id="(\w+)")?>([\s\S]*?)<\/script>/g)) {
  try { new Function(m[2]); log(true, `script ${m[1] || "inline"} parses (${m[2].length} chars)`); } catch (e) { log(false, `script ${m[1]} syntax: ${e.message}`); }
}
const text = html.replace(/<script[\s\S]*?<\/script>/g, "").replace(/<style[\s\S]*?<\/style>/g, "");
const visible = text.replace(/<[^>]+>/g, " ");
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).join("\n");
const strings = [...scripts.matchAll(/(["`])((?:\\.|(?!\1).)*)\1/g)].map(m => m[2]).join("\n");
const all = visible + "\n" + strings;
log(!/\u2014|&mdash;/.test(all), "no em dashes in visible text or UI strings");
log(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(all), "no emoji");
log(!/[\u201C\u201D\u2018\u2019]/.test(all), "no curly quotes");
const banned = ["delve", "tapestry", "showcase", "leverage", "SYSTEM ONLINE", "FPS", "seamless", "unlock"];
for (const b of banned) log(!new RegExp(b, "i").test(visible), `no "${b}" in visible text`);
log(!/https?:\/\/(?!doi)/.test(html.replace(/xmlns="[^"]*"|createElementNS\("[^"]*"|const NS = "[^"]*"/g, "")), "no external URLs (self-contained, works offline)");
const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]); const dup = ids.filter((v, i) => ids.indexOf(v) !== i);
log(dup.length === 0, `no duplicate ids ${dup.join(",")}`);
const refs = [...scripts.matchAll(/\$\("#([A-Za-z0-9_]+)"\)/g)].map(m => m[1]);
const missing = [...new Set(refs)].filter(r => !ids.includes(r) && !/^t1ln/.test(r));
log(missing.length === 0, `every $("#id") in script exists in HTML ${missing.join(",")}`);
const sizes = [...html.matchAll(/font-size:\s*(\d+(?:\.\d+)?)px/g)].map(m => +m[1]).concat([...scripts.matchAll(/"font-size": (\d+)/g)].map(m => +m[1]));
log(Math.min(...sizes) >= 10, `minimum font size ${Math.min(...sizes)}px (SVG chart tick labels allowed at 10px)`);
for (let i = 1; i <= 10; i++) log(html.includes(`id="m${i}"`), `module m${i} present`);
console.log(fail ? `\n${fail} static check(s) failed` : "\nAll static checks passed");
process.exit(fail ? 1 : 0);

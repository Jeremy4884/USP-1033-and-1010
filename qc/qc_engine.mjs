// Engine QC: extracts <script id="engine"> from index.html, runs it in a sandbox, and compares
// every result with (a) the values printed in USP <1033> and (b) the independent Python reference.
// Run: node qc_engine.mjs   (exit code 1 on any failure)
import fs from "node:fs"; import vm from "node:vm"; import path from "node:path"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const target = process.argv[2] || "usp1033_en.html";
const html = fs.readFileSync(path.join(here, "..", target), "utf8");
const m = html.match(/<script id="engine">([\s\S]*?)<\/script>/);
if (!m) { console.error("engine block not found"); process.exit(1); }
const ctx = {}; vm.createContext(ctx); vm.runInContext(m[1], ctx);
const U = ctx.USP1033;
const ref = JSON.parse(fs.readFileSync(path.join(here, "qc_reference.json"), "utf8"));
const rows = []; const add = (label, got, want, tol) => rows.push({ label, got, want, tol, ok: Math.abs(got - want) <= tol });

const A = U.allLevels();
const key = { "0.50": "0.5", "0.71": "0.71", "1.00": "1.0", "1.41": "1.41", "2.00": "2.0" };
// (a) USP printed
const p6 = { "0.50": [0.003568, 0.000766, 6.8], "0.71": [0.000648, 0.004303, 7.3], "1.00": [0.003639, 0.002954, 8.5], "1.41": [0.003135, 0.000577, 6.3], "2.00": [0.002623, 0.002258, 7.2] };
const p7 = { "0.50": [-0.6613, -0.7034, -0.6192, 0.52, 0.49, 0.54, 3.23, -1.02, 7.67], "0.71": [-0.3419, -0.3773, -0.3064, 0.71, 0.69, 0.74, 0.06, -3.42, 3.67],
  "1.00": [0.0485, 0.0006, 0.0964, 1.05, 1.00, 1.10, 4.97, 0.06, 10.12], "1.41": [0.3723, 0.3331, 0.4115, 1.45, 1.40, 1.51, 2.91, -1.04, 7.03], "2.00": [0.7859, 0.7449, 0.8269, 2.19, 2.11, 2.29, 9.72, 5.31, 14.32] };
const a05 = A.levels["0.50"].anova;
add("USP T5 SS run", a05.ssRun, 0.055317, 5e-6); add("USP T5 SS error", a05.ssErr, 0.006130, 5e-6); add("USP T5 SS total", a05.ssTot, 0.061447, 5e-6);
add("USP T5 MS run", a05.msRun, 0.007902, 5e-6); add("USP T5 MS error", a05.msErr, 0.000766, 5e-6);
add("USP T5 df run", a05.dfRun, 7, 0); add("USP T5 df error", a05.dfErr, 8, 0);
for (const L of U.LEVELS) {
  const a = A.levels[L].anova, r = A.levels[L].ra, [vr, ve, ip] = p6[L], q = p7[L];
  add(`USP T6 Var(Run) ${L}`, a.varRun, vr, 5e-6); add(`USP T6 Var(Error) ${L}`, a.varErr, ve, 5e-6); add(`USP T6 IP ${L}`, a.ip, ip, 0.05);
  add(`USP T7 log avg ${L}`, r.avg, q[0], 6e-5); add(`USP T7 log lo ${L}`, r.lo, q[1], 1.5e-4); add(`USP T7 log hi ${L}`, r.hi, q[2], 1.5e-4);
  add(`USP T7 potency ${L}`, r.potency, q[3], 0.005); add(`USP T7 pot lo ${L}`, r.potLo, q[4], 0.005); add(`USP T7 pot hi ${L}`, r.potHi, q[5], 0.005);
  add(`USP T7 RB ${L}`, r.rb, q[6], 0.006); add(`USP T7 RB lo ${L}`, r.rbLo, q[7], 0.02); add(`USP T7 RB hi ${L}`, r.rbHi, q[8], 0.02);
  // (b) Python reference, tight tolerance
  const P = ref.levels[key[L]];
  add(`PY var_run ${L}`, a.varRun, P.var_run, 1e-12); add(`PY var_err ${L}`, a.varErr, P.var_err, 1e-12);
  add(`PY rb_ci_lo ${L}`, r.rbLo, P.rb_ci[0], 1e-6); add(`PY rb_ci_hi ${L}`, r.rbHi, P.rb_ci[1], 1e-6);
}
add("USP T6 avg Var(Run)", A.avgVarRun, 0.002723, 5e-6); add("USP T6 avg Var(Error)", A.avgVarErr, 0.002172, 5e-6); add("USP T6 overall IP", A.ip, 7.2, 0.05);
add("USP ratio run 5.6", A.ratioRun, 5.6, 0.05); add("USP ratio error 7.5", A.ratioErr, 7.5, 0.05);
const t1 = U.relAcc(U.T4["1.00"], 1, 0.9);
add("USP T1 avg", t1.avg, 0.0485, 6e-5); add("USP T1 SD", t1.sd, 0.0715, 6e-5); add("USP T1 GM", t1.potency, 1.0497, 6e-5); add("USP T1 %GCV", t1.gcv, 7.4, 0.05);
add("USP CI ln lo (0.0007)", t1.lo, 0.0007, 1.5e-4); add("USP CI ln hi (0.0963)", t1.hi, 0.0963, 1.5e-4);
const t3 = [[20, 20, 0.54, 10.5], [8, 12, 0.94, 0.48], [10, 5, 1.55, 0.0003]];
for (const [ip, rb, c, p] of t3) { const r = U.cpm({ lsl: 0.71, usl: 1.41, ip, rb, k: 3, prodGcv: 0 }); add(`USP T3 Cpm ${ip}/${rb}`, r.cpm, c, 0.006); add(`USP T3 OOS% ${ip}/${rb}`, 100 * r.oos, p, Math.max(0.25, p * 0.05)); }
add("USP P(OOS) 0.0048 at Cpm 0.94", 2 * U.normCdf(-3 * 0.94), 0.0048, 5e-5);
add("Cpm 1.3 ~ 1 in 10,000", 2 * U.normCdf(-3 * 1.3), 1e-4, 1e-5);
const p8 = { "1,1": 7.2, "1,2": 5.1, "1,3": 4.1, "1,6": 2.9, "2,1": 6.4, "2,2": 4.5, "2,3": 3.6, "2,6": 2.6, "3,1": 6.0, "3,2": 4.2, "3,3": 3.4, "3,6": 2.4, "6,1": 5.7, "6,2": 4.0, "6,3": 3.3, "6,6": 2.3 };
for (const [nk, v] of Object.entries(p8)) { const [n, k] = nk.split(",").map(Number); add(`USP T8 n=${n} k=${k}`, U.formatVar(A.avgVarRun, A.avgVarErr, k, n), v, 0.05); }
add("USP t(0.05,7)=1.89", U.tUpper(0.05, 7), 1.89, 0.006); add("USP t(0.025,7)=2.36", U.tUpper(0.025, 7), 2.36, 0.006);
add("t(0.025,30) table 2.042", U.tUpper(0.025, 30), 2.042, 0.001); add("t(0.05,1) table 6.314", U.tUpper(0.05, 1), 6.314, 0.001);
add("Phi(-1.96) 0.025", U.normCdf(-1.96), 0.0249979, 1e-6); add("Phi(-4.66) 1.5810e-6", U.normCdf(-4.66), 1.5810e-6, 2e-9);
const ss = U.sampleSizeAt(8, 12, 0.05, 0.05, 7); add("Sample size expr (df 7)", ss.value, ref.n_example2, 1e-6);
add("Sample size iterative", U.sampleSizeIter(8, 12, 0.05, 0.05), ref.n_iter_example2, 0);
add("Geometric levels 0.5..2 (0.71)", U.geomLevels(0.5, 2, 5)[1], 0.7071, 1e-4); add("Geometric levels (1.41)", U.geomLevels(0.5, 2, 5)[3], 1.4142, 1e-4);
add("CFD same runs k=3", U.cfdSame(A.avgVarRun, A.avgVarErr, 3, 1), ref.cfd_same_k3, 1e-9);
add("CFD diff runs k=3", U.cfdDiff(A.avgVarRun, A.avgVarErr, 3, 1), ref.cfd_diff_k3, 1e-9);
const tr = U.trend();

let fail = 0; for (const r of rows) { if (!r.ok) fail++; console.log(`${r.ok ? "PASS" : "FAIL"} ${r.label.padEnd(34)} got=${(+r.got).toPrecision(7)} want=${r.want}`); }
console.log(`\nTrend slope (illustrative OLS on 40 run averages): ${tr.slope.toFixed(4)} (90% CI ${tr.lo.toFixed(4)} to ${tr.hi.toFixed(4)})`);
console.log(`${rows.length - fail}/${rows.length} engine checks passed`);
fs.writeFileSync(path.join(here, "qc_engine_result.json"), JSON.stringify({ rows, trend: tr }, null, 1));
process.exit(fail ? 1 : 0);

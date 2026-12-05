"""Render QC: headless Edge self-test. Loads index.html?selftest=1, which exercises every slider, select,
number input and button, then writes a JSON report into the DOM. Exit 1 on JS errors or dead controls
(excluding known no-op cases listed below)."""
import json, os, re, subprocess, sys, html as H
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
target = sys.argv[1] if len(sys.argv) > 1 else "usp1033_en.html"
url = "file:///" + root.replace("\\", "/") + f"/{target}?selftest=1"
prof = os.path.join(os.environ["TEMP"], "usp1033_selftest_" + target.replace(".", "_"))
p = subprocess.run([edge, "--headless", "--disable-gpu", f"--user-data-dir={prof}", "--window-size=1440,3000",
                    "--virtual-time-budget=600000", "--dump-dom", url], capture_output=True, timeout=600)
dom = p.stdout.decode("utf-8", "replace")
m = re.search(r"SELFTEST (.*?)</pre>", dom, re.S)
if not m:
    print("SELFTEST block not found; DOM length", len(dom)); sys.exit(1)
res = json.loads(H.unescape(m.group(1)))
json.dump(res, open(os.path.join(here, "selftest_result.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# Buttons that legitimately produce no DOM change when clicked in the default state
NOOP_OK = {"button:Full factorial (Table 2)", "button:1. Data and plot", "button:1. ข้อมูลดิบและกราฟ", "button:t1Reset", "button:fReset", "button:Level 0.50", "button:IP 8 / RB 12", "button:USP Table 6 (7.2%)"}
dead = [d for d in res["dead"] if d not in NOOP_OK]
print("JS errors:", res["errors"] or "none")
print("Desktop horizontal overflow (px):", res.get("overflow"))
print("Controls exercised:", res["checked"])
print("No-change controls (raw):", res["dead"])
print("Unexpected dead controls:", dead or "none")
print("Empty SVGs:", res["svgEmpty"] or "none")
print("Vocabulary card opens:", res["vocabOpens"])
# Also check mobile (420px) horizontal overflow
pm = subprocess.run([edge, "--headless", "--disable-gpu", f"--user-data-dir={prof}_mob", "--window-size=420,900",
                     "--virtual-time-budget=600000", "--dump-dom", url], capture_output=True, timeout=600)
mm = re.search(r"SELFTEST (.*?)</pre>", pm.stdout.decode("utf-8", "replace"), re.S)
mob_ov = json.loads(H.unescape(mm.group(1))).get("overflow", 999) if mm else 999
print("Mobile (420px) horizontal overflow (px):", mob_ov)
res["mobile_overflow"] = mob_ov
for k, v in res["readouts"].items():
    print(f"  {k}: {v[:260]}")
# Rendered page values must equal the values printed in USP <1033>
R = res["readouts"]
is_th = target.endswith("_th.html")
expect = [("t1GM", "1.0497", "Table 1 GM"), ("t1RB", "4.97%", "Table 1 RB"), ("t1GCV", "7.4%", "Table 1 %GCV"),
          ("t1CI", "0.06% ถึง 10.12%" if is_th else "0.06% to 10.12%", "Table 7 RB CI at 1.00"), ("cCpm", "0.94", "Table 3 Cpm (IP 8, RB 12)"), ("cOos", "0.48%", "Table 3 P(OOS)"),
          ("fVal", "4.1%", "Section 3.4 format variability k=3"),
          ("t6", "Var(Run)0.0035680.0006480.0036390.0031350.0026230.002723", "Table 6 Var(Run)"),
          ("t6", "Var(Error)0.0007660.0043030.0029540.0005770.0022580.002172", "Table 6 Var(Error)"),
          ("t6", "Overall IP6.8%7.3%8.5%6.3%7.2%7.2%", "Table 6 IP"),
          ("t8", "17.2%5.1%4.1%2.9%26.4%4.5%3.6%2.6%36.0%4.2%3.4%2.4%65.7%4.0%3.3%2.3%", "Table 8"),
          ("t7", "3.23% (\u22121.02, 7.67)", "Table 7 RB 0.50"), ("t7", "0.06% (\u22123.42, 3.67)", "Table 7 RB 0.71"),
          ("t7", "4.97% (0.06, 10.12)", "Table 7 RB 1.00"), ("t7", "2.91% (\u22121.04, 7.03)", "Table 7 RB 1.41"),
          ("t7", "9.72% (5.31, 14.32)", "Table 7 RB 2.00"), ("range", "Range 0.50 ถึง 1.41" if is_th else "Range 0.50 to 1.41", "Section 3.3 range"),
          ("pool", "= 5.6", "Section 3.1 ratio 5.6"), ("pool", "= 7.5", "Section 3.1 ratio 7.5")]
bad = 0
for key, want, label in expect:
    ok = want in R[key]
    bad += not ok
    print(("PASS " if ok else "FAIL ") + f"rendered {label}: expects '{want}'")
res["dom_vs_usp_fail"] = bad
json.dump(res, open(os.path.join(here, "selftest_result.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sys.exit(1 if bad or res["errors"] or dead or res["svgEmpty"] or not res["vocabOpens"] or res.get("overflow", 1) > 0 or mob_ov > 0 else 0)

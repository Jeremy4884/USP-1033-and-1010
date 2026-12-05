"""Independent Python recomputation of every number USP <1033> states in its worked example.
Run: python qc_reference.py  -> writes qc_reference.json and exits non-zero on any mismatch."""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Table 4 (USP <1033>): rows = level, 2 rows per level (duplicate dilution series), cols = 8 runs
# column order: (lot1/an1 run1, run2), (lot1/an2 r1, r2), (lot2/an1 r1, r2), (lot2/an2 r1, r2)
T4 = {
    0.50: [[0.5215, 0.4532, 0.5667, 0.5054, 0.5222, 0.5179, 0.5314, 0.5112],
           [0.5026, 0.4497, 0.5581, 0.5350, 0.5017, 0.5077, 0.5411, 0.5488]],
    0.71: [[0.7558, 0.6689, 0.6843, 0.7050, 0.6991, 0.7463, 0.6928, 0.7400],
           [0.7082, 0.6182, 0.8217, 0.7143, 0.6421, 0.6877, 0.7688, 0.7399]],
    1.00: [[1.1052, 0.9774, 1.1527, 0.9901, 1.0890, 1.0314, 1.1459, 1.0273],
           [1.1551, 0.8774, 1.1074, 1.0391, 0.9233, 1.0318, 1.1184, 1.0730]],
    1.41: [[1.5220, 1.2811, 1.5262, 1.4476, 1.4199, 1.3471, 1.4662, 1.5035],
           [1.5164, 1.3285, 1.5584, 1.4184, 1.4025, 1.4255, 1.5495, 1.5422]],
    2.00: [[2.3529, 1.8883, 2.3501, 2.2906, 2.2402, 2.1364, 2.3711, 2.0420],
           [2.2307, 1.9813, 2.4013, 2.1725, 2.0966, 2.1497, 2.1708, 2.3126]],
}

# ---------- independent Student t quantile (regularized incomplete beta, Numerical Recipes betacf) ----------
def betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > FPMIN else FPMIN); h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = d if abs(d) > FPMIN else FPMIN
        c = 1 + aa / c; c = c if abs(c) > FPMIN else FPMIN
        d = 1 / d; h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = d if abs(d) > FPMIN else FPMIN
        c = 1 + aa / c; c = c if abs(c) > FPMIN else FPMIN
        d = 1 / d; de = d * c; h *= de
        if abs(de - 1) < EPS: break
    return h

def betai(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    return bt * betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * betacf(b, a, 1 - x) / b

def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betai(df / 2, 0.5, x)
    return 1 - p if t > 0 else p

def t_upper(alpha, df):  # value with P(T > t) = alpha
    lo, hi = 0.0, 200.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - t_cdf(mid, df) > alpha: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))

# ---------- computations ----------
out = {"levels": {}}
var_run, var_err = [], []
for lvl, rows in T4.items():
    y = np.log(np.array(rows))          # 2 x 8
    k, n = y.shape[1], y.shape[0]       # 8 runs, 2 reps
    run_means = y.mean(axis=0)
    grand = y.mean()
    ss_run = n * ((run_means - grand) ** 2).sum()
    ss_err = ((y - run_means) ** 2).sum()
    ms_run, ms_err = ss_run / (k - 1), ss_err / (k * (n - 1))
    vr = max((ms_run - ms_err) / n, 0.0)
    ve = ms_err
    ip = 100 * (math.exp(math.sqrt(vr + ve)) - 1)
    # relative accuracy on run averages of duplicates (USP: average of duplicates per run, n = 8)
    # USP footnote to Table 1: RP = geometric mean of duplicates, i.e. mean on log scale
    ravg = run_means
    avg, sd = ravg.mean(), ravg.std(ddof=1)
    t = t_upper(0.05, k - 1)
    lo, hi = avg - t * sd / math.sqrt(k), avg + t * sd / math.sqrt(k)
    tgt = math.log(lvl)
    rb = 100 * (math.exp(avg - tgt) - 1)
    out["levels"][str(lvl)] = dict(
        df_run=k - 1, df_err=k * (n - 1), ss_run=ss_run, ss_err=ss_err, ms_run=ms_run, ms_err=ms_err,
        var_run=vr, var_err=ve, ip_gcv=ip,
        log_avg=avg, log_ci=[lo, hi], potency=math.exp(avg), potency_ci=[math.exp(lo), math.exp(hi)],
        rb=rb, rb_ci=[100 * (math.exp(lo - tgt) - 1), 100 * (math.exp(hi - tgt) - 1)], sd_runavg=sd,
        gcv_runavg=100 * (math.exp(sd) - 1))
    var_run.append(vr); var_err.append(ve)

VR, VE = float(np.mean(var_run)), float(np.mean(var_err))
out["avg_var_run"], out["avg_var_err"] = VR, VE
out["ip_overall"] = 100 * (math.exp(math.sqrt(VR + VE)) - 1)
out["ratio_run"] = max(var_run) / min(var_run)
out["ratio_err"] = max(var_err) / min(var_err)

def fmt(k, n, vr=VR, ve=VE):
    return 100 * (math.exp(math.sqrt(vr / k + ve / (n * k))) - 1)
out["format_table"] = {f"n{n}_k{k}": fmt(k, n) for n in (1, 2, 3, 6) for k in (1, 2, 3, 6)}

def cpm(lsl, usl, ip, rb, k, prod_var=0.0):
    s_ra2 = math.log(1 + ip / 100) ** 2 / k
    return (math.log(usl) - math.log(lsl)) / (6 * math.sqrt(prod_var + math.log(1 + rb / 100) ** 2 + s_ra2))
out["table3"] = []
for ip, rb in ((20, 20), (8, 12), (10, 5)):
    c = cpm(0.71, 1.41, ip, rb, 3)
    out["table3"].append(dict(ip=ip, rb=rb, cpm=c, oos_pct=100 * 2 * phi(-3 * c)))

t7_05, t7_025 = t_upper(0.05, 7), t_upper(0.025, 7)
out["t_7_0.05"], out["t_7_0.025"] = t7_05, t7_025
out["n_example1"] = (t7_05 + t7_025) ** 2 * 0.076 ** 2 / 0.11 ** 2
out["n_example2"] = (t7_05 + t7_025) ** 2 * math.log(1.08) ** 2 / math.log(1.12) ** 2
out["n_example2_usp_rounded_t"] = (1.89 + 2.36) ** 2 * math.log(1.08) ** 2 / math.log(1.12) ** 2

def n_iter(sigma, theta, a=0.05, b=0.05):
    for n in range(3, 500):
        df = n - 1
        if (t_upper(a, df) + t_upper(b / 2, df)) ** 2 * sigma ** 2 / theta ** 2 <= n:
            return n
out["n_iter_example1"] = n_iter(0.076, 0.11)
out["n_iter_example2"] = n_iter(math.log(1.08), math.log(1.12))

# Table 1 illustration (run averages at 1.00 as printed in Table 1)
t1 = np.array([0.9261, 1.1299, 1.0143, 1.0027, 1.0316, 1.1321, 1.0499])
out["table1_printed_rows"] = len(t1)
l1 = out["levels"]["1.0"]
out["table1"] = dict(avg=l1["log_avg"], sd=l1["sd_runavg"], gm=l1["potency"], rb=l1["rb"], gcv=l1["gcv_runavg"],
                     ci=l1["log_ci"], rb_ci=l1["rb_ci"])
# critical fold difference (k=3, n=1)
out["cfd_same_k3"] = math.exp(2 * math.sqrt(VR / 3 + VE / 3))
out["cfd_diff_k3"] = math.exp(2 * math.sqrt(2 * (VR / 3 + VE / 3)))
out["lal_12"] = 100 * (1 / 1.12 - 1)
out["mid_050_100"] = math.sqrt(0.5 * 1.0)

# ---------- compare to values printed in USP <1033> ----------
USP = []  # (label, computed, printed, abs tol)
L = out["levels"]
USP += [("Table5 SS run @0.50", L["0.5"]["ss_run"], 0.055317, 5e-6),
        ("Table5 SS error @0.50", L["0.5"]["ss_err"], 0.006130, 5e-6),
        ("Table5 MS run @0.50", L["0.5"]["ms_run"], 0.007902, 5e-6),
        ("Table5 MS error @0.50", L["0.5"]["ms_err"], 0.000766, 5e-6)]
printed6 = {"0.5": (0.003568, 0.000766, 6.8), "0.71": (0.000648, 0.004303, 7.3), "1.0": (0.003639, 0.002954, 8.5),
            "1.41": (0.003135, 0.000577, 6.3), "2.0": (0.002623, 0.002258, 7.2)}
for k_, (vr, ve, ip) in printed6.items():
    USP += [(f"Table6 Var(Run) @{k_}", L[k_]["var_run"], vr, 5e-6), (f"Table6 Var(Error) @{k_}", L[k_]["var_err"], ve, 5e-6),
            (f"Table6 IP %GCV @{k_}", L[k_]["ip_gcv"], ip, 0.05)]
USP += [("Table6 avg Var(Run)", VR, 0.002723, 5e-6), ("Table6 avg Var(Error)", VE, 0.002172, 5e-6),
        ("Table6 overall IP", out["ip_overall"], 7.2, 0.05),
        ("Ratio Var(Run) max/min", out["ratio_run"], 5.6, 0.05), ("Ratio Var(Error) max/min", out["ratio_err"], 7.5, 0.05)]
printed7 = {"0.5": (-0.6613, -0.7034, -0.6192, 0.52, 3.23, -1.02, 7.67), "0.71": (-0.3419, -0.3773, -0.3064, 0.71, 0.06, -3.42, 3.67),
            "1.0": (0.0485, 0.0006, 0.0964, 1.05, 4.97, 0.06, 10.12), "1.41": (0.3723, 0.3331, 0.4115, 1.45, 2.91, -1.04, 7.03),
            "2.0": (0.7859, 0.7449, 0.8269, 2.19, 9.72, 5.31, 14.32)}
for k_, (a, lo, hi, p, rb, rlo, rhi) in printed7.items():
    d = L[k_]
    USP += [(f"Table7 log avg @{k_}", d["log_avg"], a, 6e-5), (f"Table7 log CI lo @{k_}", d["log_ci"][0], lo, 1.5e-4),
            (f"Table7 log CI hi @{k_}", d["log_ci"][1], hi, 1.5e-4), (f"Table7 potency @{k_}", d["potency"], p, 0.005),
            (f"Table7 RB @{k_}", d["rb"], rb, 0.006), (f"Table7 RB CI lo @{k_}", d["rb_ci"][0], rlo, 0.02),
            (f"Table7 RB CI hi @{k_}", d["rb_ci"][1], rhi, 0.02)]
USP += [("Table1 SD", out["table1"]["sd"], 0.0715, 6e-5), ("Table1 GM", out["table1"]["gm"], 1.0497, 6e-5),
        ("Table1 %GCV", out["table1"]["gcv"], 7.4, 0.05)]
for row, (c, p) in zip(out["table3"], ((0.54, 10.5), (0.94, 0.48), (1.55, 0.0003))):
    USP += [(f"Table3 Cpm IP{row['ip']} RB{row['rb']}", row["cpm"], c, 0.006),
            (f"Table3 OOS% IP{row['ip']} RB{row['rb']}", row["oos_pct"], p, max(0.06, p * 0.12))]
printed8 = {(1, 1): 7.2, (1, 2): 5.1, (1, 3): 4.1, (1, 6): 2.9, (2, 1): 6.4, (2, 2): 4.5, (2, 3): 3.6, (2, 6): 2.6,
            (3, 1): 6.0, (3, 2): 4.2, (3, 3): 3.4, (3, 6): 2.4, (6, 1): 5.7, (6, 2): 4.0, (6, 3): 3.3, (6, 6): 2.3}
for (n, k), v in printed8.items():
    USP.append((f"Table8 n={n} k={k}", fmt(k, n), v, 0.05))
USP += [("t(0.05,7)", t7_05, 1.89, 0.006), ("t(0.025,7)", t7_025, 2.36, 0.006),
        ("Lower acceptance limit for 12%", out["lal_12"], -11, 0.3), ("Mid level 0.50-1.00", out["mid_050_100"], 0.71, 0.005)]

fails = []
rows = []
for label, c, p, tol in USP:
    c = float(c)
    ok = bool(abs(c - p) <= tol)
    rows.append(dict(check=label, computed=round(c, 6), usp_printed=p, tol=tol, pass_=ok))
    if not ok: fails.append(label)
out["usp_checks"] = rows
out["usp_fail"] = fails
json.dump(out, open(os.path.join(HERE, "qc_reference.json"), "w"), indent=1)
for r in rows:
    print(("PASS " if r["pass_"] else "FAIL ") + f"{r['check']:<34} computed={r['computed']:<12} printed={r['usp_printed']}")
print(f"\n{len(rows) - len(fails)}/{len(rows)} USP-printed values reproduced")
print("Sample size examples: formula value ex1 = %.2f, ex2 = %.2f (USP rounded t gives %.2f); strict iterative n = %d, %d" %
      (out["n_example1"], out["n_example2"], out["n_example2_usp_rounded_t"], out["n_iter_example1"], out["n_iter_example2"]))
print("Critical fold difference k=3: same runs %.3f, different runs %.3f" % (out["cfd_same_k3"], out["cfd_diff_k3"]))
sys.exit(1 if fails else 0)

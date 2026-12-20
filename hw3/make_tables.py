"""Regenerate every table, figure and number of the paper from stored results (no LLM calls)."""
import collections, csv, glob, os, re, statistics
from analyze_swap import ROOT, HERE, baseline, load, mcnemar
OUT = os.environ.get("TABLES_OUT", HERE + "/paper/generated"); os.makedirs(OUT, exist_ok=True)
NAMES = {"look_at_obj_in_light": "Examine in light", "pick_and_place_simple": "Pick and place",
         "pick_clean_then_place_in_recep": "Clean and place", "pick_cool_then_place_in_recep": "Cool and place",
         "pick_heat_then_place_in_recep": "Heat and place", "pick_two_obj_and_place": "Pick two and place"}
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
def put(n, s):
    # tables carry their own \bottomrule: LaTeX rejects it directly after \input
    open(f"{OUT}/{n}.tex", "w").write(s + ("\n\\bottomrule" if n.startswith("table") else "") + "\n")
M = {}                                            # numbers used in the text, as LaTeX macros

# --- Experiment 1: goal form vs. planner outcome in the baseline answers
base_all = baseline(); C, F = collections.Counter(), collections.Counter()
for x in base_all:
    key = (x["task_type"], x["quant"], x["own"]); C[key] += 1
    if x["first"]: F[key] += 1
rows = []
def cols(c, k=None):
    n = lambda f, s=(0, 1): sum(v for (a, b, o), v in c.items() if k in (None, a) and b == f and o in s)
    return f"{n(False) + n(True)} & {n(False, (1,))}/{n(False)} & " + (f"{n(True, (1,))}/{n(True)}" if n(True) else "--")
for k, n in NAMES.items():
    g, q = [sum(C[k, f, s] for s in (0, 1)) for f in (False, True)]
    rows.append(f"{n} & {g+q} & {C[k, False, True]}/{g} & {C[k, True, True]}/{q} & " + cols(F, k) + r" \\")
tot = lambda f, s=None: sum(v for (a, b, c), v in C.items() if b == f and (s is None or c == s))
rows.append(f"\\midrule\nTotal & {len(base_all)} & {tot(False, True)}/{tot(False)} & {tot(True, True)}/{tot(True)} & " + cols(F) + r" \\")
put("table_baseline", "\n".join(rows))
first = [x["quant"] for x in base_all if x["first"]]
M.update(NAnswers=len(base_all), NGround=tot(False), NQuant=tot(True), NTasks=len(first), FirstGround=first.count(False), FirstQuant=first.count(True))

# --- Candidate counts in the example scenes
lines = []
for k in ("clean", "cool", "heat"):
    cells = []
    for e in (ROOT + "/delta_kit/alfred_examples", *(f"{HERE}/examples/{s}" for s in "ABC")):
        x = open(glob.glob(f"{e}/pick_{k}_*.pddl")[0]).read()
        pair = re.search(r"\(inReceptacle (\w+?)_\d+ (\w+?)_\d+\)", x[x.find("(:goal"):], re.I).groups()
        n = [len(set(re.findall(rf"\b{w}_\d+\b", x, re.I))) for w in pair]
        w = [pair[0], pair[1].replace("diningtable", "table").replace("countertop", "counter")]
        cells.append(", ".join(f"{k_} {x_}{('es' if x_.endswith('o') else 's') if k_ > 1 else ''}" for k_, x_ in zip(n, w)))
    lines.append(f"{k.capitalize()} & " + " & ".join(cells) + r" \\")
put("table_examples", "\n".join(lines))

# --- Experiment 2: example swap
tasks = rd(ROOT + "/valid_unseen_134.csv")
res = {"original": {**load(ROOT + "/results_llmp_all134"), **load(HERE + "/results/original")}}
res.update({s: load(f"{HERE}/results/{s}") if os.path.isdir(f"{HERE}/results/{s}") else {} for s in "ABC"})
lines, bars, final, total, mism, named, pv = [], {s: [] for s in res}, 0, 0, 0, 0, []
for tt in ("clean", "cool", "heat"):
    ids = [t["id"] for t in tasks if t["task_type"].split("_")[1] == tt]; cells = []
    for s, r in res.items():
        if not all(i in r for i in ids):
            cells.append(r"\pending"); continue
        k = sum(r[i]["own"] for i in ids); bars[s].append(f"({tt.capitalize()},{100*k/len(ids):.1f})")
        final += sum(r[i]["final"] == "success" for i in ids); total += len(ids); mism += sum(r[i]["own"] == r[i]["quant"] for i in ids); named += sum(not r[i]["quant"] for i in ids)
        if s == "original": cells.append(f"{k}/{len(ids)}")
        else:
            b = res["original"]; up = sum(r[i]["own"] > b[i]["own"] for i in ids); dn = sum(r[i]["own"] < b[i]["own"] for i in ids)
            cells.append(f"{k}/{len(ids)} ($+{up}/{{-}}{dn}$)")
            pv.append(mcnemar(up, dn)); M[f"P{tt.capitalize()}{s}"] = f"{mcnemar(up, dn):.1e}"
        M[f"{tt.capitalize()}{s.capitalize()}"] = f"{k}/{len(ids)}"
    lines.append(f"{tt.capitalize()} & {'1 $\\to$ many' if tt == 'clean' else 'many $\\to$ 1'} & " + " & ".join(cells) + r" \\")
put("table_swap", "\n".join(lines))
STY = {"original": "fill=black!65", "A": "fill=blue!55", "B": "fill=orange!75", "C": "fill=teal!55"}
put("fig_swap", "\n".join(f"\\addplot+[draw=none,{STY[s]}] coordinates {{{' '.join(b)}}}; \\addlegendentry{{{'Original' if s == 'original' else 'Set ' + s}}}"
                          for s, b in bars.items() if b))
holm, m = [], 0
for i, p in enumerate(sorted(pv)): m = max(m, p * (len(pv) - i)); holm.append(m)
M.update(SwapTotal=total, SwapFinal=final, SwapMismatch=mism, SwapNamed=named, SwapOpen=total - named, SwapOpenSolved=final - named, HolmMax=f"{max(holm):.1e}")
rep = collections.defaultdict(list)               # underspecified goals over three passes with the original example
for x in rd(ROOT + "/results_llmp_round1/results.csv"):
    for s in ("results_llmp_all134", "results_llmp_round2", "results_llmp_round3"):
        g = open(f"{ROOT}/{s}/{x['id']}/problem.pddl").read().lower()
        rep[x["task_type"].split("_")[1]].append(bool(re.search(r"\((exists|or)\b", g[g.find("(:goal"):])))
M.update({f"Rep{k.capitalize()}": f"{sum(rep[k])}/{len(rep[k])}" for k in ("clean", "cool", "heat")})

# --- Experiment 3: remedies
R = rd(HERE + "/results/remedies.csv"); lines = []
for n, label in (("original", r"\texttt{seq-opt-fdss-1} (unchanged)"), ("blind", r"\texttt{astar(blind())}"),
                 ("lama", r"\texttt{lama-first}"), ("rewrite", r"Goal grounding + \texttt{seq-opt-fdss-1}")):
    ok = [r for r in R if r[n + "_status"] == "success"]; T = [float(r[n + "_time"]) for r in R]
    ex = [int(r[n + "_len"]) - int(r["blind_len"]) for r in ok]
    tail = f"{statistics.median(T):.1f} & {max(T):.1f} & {sum(e > 0 for e in ex)} & {sum(ex)}" if ok else "-- & -- & -- & --"
    lines.append(f"{label} & {len(ok)}/{len(R)} & {tail} \\\\")
put("table_remedies", "\n".join(lines)); M["BlindMax"] = f"{max(float(r['blind_time']) for r in R):.1f}"

# --- DELTA rounds
D = [r for k in (1, 2, 3) for r in rd(f"{ROOT}/results_delta_round{k}/results.csv")]
L = [r for k in (1, 2, 3) for r in rd(f"{ROOT}/results_llmp_round{k}/results.csv")]
M.update(DeltaOwn=f"{sum(r['status_own_planner'] == 'success' for r in D)}/{len(D)}", LlmpOwn=f"{sum(r['status_own_planner'] == 'success' for r in L)}/{len(L)}",
         DeltaWhole=f"{sum(r['status_no_decomp'] == 'success' and r['planner_no_decomp'] != 'blind' for r in D)}/{len(D)}",
         TokenRatio=f"{sum(int(r['input_tokens']) for r in D) / sum(int(r['input_tokens']) for r in L):.1f}")
def tex(v):
    m = re.fullmatch(r"([\d.]+)e-0*(\d+)", str(v)); return rf"\ensuremath{{{m[1]}\times10^{{-{m[2]}}}}}" if m else str(v)
put("numbers", "\n".join(rf"\newcommand{{\{k}}}{{{tex(v)}}}" for k, v in M.items()))
print("\n".join(f"{k} = {v}" for k, v in M.items()))

"""Audit paper/main.tex against the stored results. Exit code 1 if any check fails. Writes nothing to the project."""
import argparse, collections, csv, difflib, glob, json, os, re, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
import urllib.parse, urllib.request
sys.dont_write_bytecode = True
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--online", action="store_true", help="also look up every reference on arXiv or Crossref")
ap.add_argument("--tex", help="audit another main.tex (its references.bib and generated/ are taken from the same folder)")
a = ap.parse_args()
d = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(d, "hw3", "make_tables.py")):
    if d == os.path.dirname(d): sys.exit("hw3/make_tables.py not found above this script")
    d = os.path.dirname(d)
HW = os.path.join(d, "hw3"); ROOT = d; sys.path.insert(0, HW)
from analyze_swap import baseline, load, mcnemar
TEX = os.path.abspath(a.tex or os.path.join(HW, "paper", "main.tex")); PAPER = os.path.dirname(TEX)
tex = re.sub(r"(?<!\\)%.*", "", open(TEX).read()); bib = open(os.path.join(PAPER, "references.bib")).read()
count = collections.Counter()


def say(kind, msg): count[kind] += 1; print(f"{kind:5s} {msg}")
def test(ok, msg, detail=""): say("OK" if ok else "FAIL", msg + ("" if ok or not detail else f": {detail}"))
def rows(p): return list(csv.DictReader(open(os.path.join(ROOT, p), encoding="utf-8-sig")))


print("== 1. Generated tables and numbers")
with tempfile.TemporaryDirectory() as tmp:
    p = subprocess.run([sys.executable, "-B", HW + "/make_tables.py"], env={**os.environ, "TABLES_OUT": tmp}, capture_output=True, text=True)
    if p.returncode: sys.exit("make_tables.py failed:\n" + p.stderr)
    names = sorted(os.listdir(tmp))
    for n in names:
        q = os.path.join(PAPER, "generated", n); same = os.path.exists(q) and open(q).read() == open(os.path.join(tmp, n)).read()
        test(same, f"generated/{n}", "differs from the logs; run hw3/make_tables.py")
        test("generated/" + n[:-4] in tex, f"generated/{n} is used in the paper", "no \\input found")
    macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", open(tmp + "/numbers.tex").read()))

print("== 2. Hand-typed numbers and claims, recomputed from the logs")
tasks = rows("valid_unseen_134.csv"); kind = lambda t: t["task_type"].split("_")[1]
ids = {k: [t["id"] for t in tasks if kind(t) == k] for k in ("clean", "cool", "heat")}
sets = {"original": {**load(ROOT + "/results_llmp_all134"), **load(HW + "/results/original")},
        **{s: load(f"{HW}/results/{s}") for s in "ABC"}}
base = sets["original"]; runs = [(k, s, i, sets[s].get(i)) for k in ids for s in sets for i in ids[k]]
moved = lambda k, s, sign: sum(sign * (sets[s][i]["own"] - base[i]["own"]) > 0 for i in ids[k])
pval = lambda k, s: mcnemar(moved(k, s, 1), moved(k, s, -1))
broken = [f"{HW}/results/{s}/{i}/problem.pddl" for k, s, i, r in runs if r and r["final"] != "success"]
undeclared = lambda f: (lambda t: "toastertype" in t and not re.search(r"toastertype\b[^()]*-\s*rtype", t) and "toastertype" not in t[t.find("(:objects"):t.find("(:init")])(open(f).read().lower())
goals = [t[t.find("(:goal"):] for t in (open(f).read().lower() for f in glob.glob(ROOT + "/delta_kit/alfred_examples/*.pddl") + glob.glob(HW + "/examples/?/*.pddl"))]
rem = rows("hw3/results/remedies.csv")
done = {r["id"] for r in rows("results_llmp_all134/results.csv")}; skipped = lambda k: sum(t["task_type"] == k and t["id"] not in done for t in tasks)
decomp = [json.load(open(f))["text"] for f in glob.glob(ROOT + "/results_delta_round?/*/4_decompose.json")]
answers = baseline(); late = [x for x in answers if x["source"] == "hw3/results/original"]
NUMBERS = [  # (pattern with one group, value from the logs)
    (r"with its (\d+) \\texttt\{valid", len(tasks)), (r"covers the same (\d+) tasks in three runs", len(rows("results_delta_round1/results.csv"))),
    (r"contribute (\d+) new answers", 3 * sum(map(len, ids.values()))), (r"None of the (\d+) decompositions", len(decomp)), (r"with a new (\d+)-second limit", int(re.search(r'"llmp": \("seq-opt-fdss-1", (\d+)\)', open(ROOT + "/delta_kit/run.py").read())[1])),
    (r"answers to (\d+) tasks \(", len(late)), (r"in these (\d+) answers", len(late)), (r"\((\d+) ``pick two''", skipped("pick_two_obj_and_place")), (r"and (\d+) heating tasks\) were added", skipped("pick_heat_then_place_in_recep")),
    (r"covers all (\d+) cleaning, cooling, and heating", sum(map(len, ids.values()))),
    (r"visited in a random order with seed~(\d+)", int(re.search(r"^SEED = (\d+)", open(HW + "/make_examples.py").read(), re.M)[1])),
    (r"subset of (\d+) tasks, five per type", len(rows("results_llmp_round2/results.csv"))),
    (r"three times on the (\d+)-task subset", len(rows("results_delta_round1/results.csv"))),
    (r"all cleaning \((\d+)\)", len(ids["clean"])), (r"cooling \((\d+)\)", len(ids["cool"])), (r"heating \((\d+)\)", len(ids["heat"])),
    (r"search-time-limit (\d+)", int(re.search(r'"llmp": \("seq-opt-fdss-1", (\d+)\)', open(ROOT + "/delta_kit/run.py").read())[1])),
]
CLAIMS = [
    ("decompositions contains \\texttt{exists} or \\texttt{or}", lambda: not any(re.search(r"\((exists|or)\b", x, re.I) for x in decomp)),
    ("come from three different tasks, each of which was object-specific in the other two passes", lambda: sorted(sum(x["quant"] for x in answers if x["id"] == i) for i in {x["id"] for x in answers if not x["first"]} if i in ids["cool"] + ids["heat"]) == [0] * 7 + [1] * 3),
    # (phrase in the paper, condition from the logs)
    ("no task changed in the direction opposite to the hypothesis in any set",
     lambda: not any(moved("clean", s, -1) or moved("cool", s, 1) or moved("heat", s, 1) for s in "ABC")),
    ("Goal form again separates success from failure in all", lambda: all(r["own"] != r["quant"] for *_, r in runs)),
    (r"($p\leq\PHeatB$ in all four cases)", lambda: max(pval(k, s) for k in ("cool", "heat") for s in "BC") == pval("heat", "B")),
    (r"($p=\PCleanB$ each)", lambda: pval("clean", "B") == pval("clean", "C")),
    ("The two remaining answers, one heating task each in Sets~B and~C, are also underspecified",
     lambda: sorted((k, s) for k, s, i, r in runs if r["final"] != "success") == [("heat", "B"), ("heat", "C")] and all(r["quant"] for *_, r in runs if r["final"] != "success")),
    ("every object-specific goal is solved by the planner configuration of LLM+P", lambda: all(x["own"] != x["quant"] for x in answers) and {x["id"] for x in answers if x["first"]} == {t["id"] for t in tasks}),
    ("but it has the highest median runtime", lambda: max(("blind", "lama", "rewrite"), key=lambda n: statistics.median(float(r[n + "_time"]) for r in rem)) == "rewrite"),
    ("The pattern reported in Section~\\ref{sec:baseline} holds in these 19 answers", lambda: all(x["own"] != x["quant"] for x in late)),
    ("lengthened nine plans by one step each", lambda: [d for d in (int(r["rewrite_len"]) - int(r["blind_len"]) for r in rem) if d] == [1] * 9),
    (r"they use the constant \texttt{toastertype} without declaring it", lambda: bool(broken) and all(map(undeclared, broken))),
    ("no example goal contains \\texttt{exists} or \\texttt{or}", lambda: len(goals) >= 15 and not any(re.search(r"\((exists|or)\b", g) for g in goals)),
    ("All three remedies solve all", lambda: all(r[n + "_status"] == "success" for r in rem for n in ("blind", "lama", "rewrite"))),
    ("usually returns longer plans", lambda: 2 * sum(int(r["lama_len"]) > int(r["blind_len"]) for r in rem) > len(rem)),
]
missing = [f"{k} {s} {i}" for k, s, i, r in runs if r is None]
test(not missing, "every run of experiment 2 is stored", ", ".join(missing[:5]))
covered = []
for pat, want in NUMBERS:
    m = list(re.finditer(pat, tex))
    if not m: say("CHECK", f"number not found in the text, wording changed? /{pat}/ (logs: {want})")
    for x in m:
        covered.append(x.span(1)); test(int(x[1]) == want, f"number {x[0]!r}", f"logs give {want}")
for phrase, cond in CLAIMS:
    if phrase not in tex: say("CHECK", f"claim not found, wording changed? {phrase!r}")
    elif missing: say("CHECK", f"claim not tested, runs missing: {phrase!r}")
    else: test(cond(), f"claim {phrase!r}", "the logs disagree")
used = set(re.findall(r"\\([A-Z][A-Za-z]+)", tex))
unused = [m for m in macros if m not in used and not m.endswith(("Mismatch",))]
if unused: print("      computed but not used in the text:", ", ".join(unused))
start, end = tex.find(r"\begin{abstract}"), tex.find(r"\section*{AI Usage")
skip = [m.span() for m in re.finditer(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}|\\(?:texttt|cite\w*|ref|label|input)\{[^}]*\}|\(\d\)~", tex, re.S)]
for m in re.finditer(r"(?<![\w.\\{-])\d+(?:[.,]\d+)*(?:/\d+)?%?", tex[start:end]):
    s, e = m.start() + start, m.end() + start
    if not any(x <= s and e <= y for x, y in covered + skip):
        say("CHECK", f"hand-typed number without a rule: ...{' '.join(tex[max(0, s-45):e+30].split())}...")

print("== 3. Citations and cross-references")
entries = re.findall(r"@\w+\{\s*([^,\s]+)\s*,(.*?)(?=\n@|\Z)", bib, re.S); keys = [k for k, _ in entries]
cited = {k.strip() for g in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex) for k in g.split(",")}
test(not cited - set(keys), "citation keys all exist in references.bib", ", ".join(sorted(cited - set(keys))))
test(not set(keys) - cited, "citation entries are all used", ", ".join(sorted(set(keys) - cited)))
test(len(keys) == len(set(keys)), "citation keys are unique", ", ".join(k for k, c in collections.Counter(keys).items() if c > 1))
field = lambda body, f: (lambda m: re.sub(r"\\.|[{}]", "", m[1]) if m else None)(re.search(rf"\b{f}\s*=\s*\{{((?:[^{{}}]|\{{(?:[^{{}}]|\{{[^{{}}]*\}})*\}})*)\}}", body))
lack = [k for k, b in entries if not all(field(b, f) for f in ("title", "author", "year")) or not (field(b, "journal") or field(b, "booktitle"))]
test(not lack, "citation entries have title, author, year and venue", ", ".join(lack))
labels = re.findall(r"\\label\{([^}]*)\}", tex); refs = set(re.findall(r"\\(?:eq|auto)?ref\{([^}]*)\}", tex))
test(not refs - set(labels), "cross-references resolve", ", ".join(refs - set(labels)))
fl = [l for l in labels if l.startswith(("tab:", "fig:")) and l not in refs]
test(not fl, "every table and figure is mentioned in the text", ", ".join(fl))
if a.online:
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    like = lambda x, t: difflib.SequenceMatcher(None, norm(t), norm(x[0])).ratio()
    def get(u):
        for n in range(3):
            try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-audit"}), timeout=20).read().decode()
            except Exception as e: err = e; time.sleep(3 * (n + 1))
        raise err
    def arxiv(query):  # arXiv asks for one request at a time, three seconds apart
        with lock:
            page = get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(query)); time.sleep(3)
        return [(" ".join(re.search(r"<title>(.*?)</title>", e, re.S)[1].split()), re.search(r"<name>(.*?)</name>", e)[1], re.search(r"<id>(.*?)</id>", e)[1])
                for e in re.findall(r"<entry>(.*?)</entry>", page, re.S) if "<name>" in e]
    def look(entry):
        k, b = entry; t = field(b, "title") or ""; ax = re.search(r"arXiv:(\d{4}\.\d{4,5})", b)
        try:
            if ax: found = arxiv({"id_list": ax[1]})
            else:
                q = urllib.parse.urlencode({"query.bibliographic": t, "rows": 5, "select": "title,author,DOI"})
                found = [(x["title"][0], (x.get("author") or [{}])[0].get("family", "?"), x["DOI"])
                         for x in json.loads(get("https://api.crossref.org/works?" + q))["message"]["items"] if x.get("title")]
                if not any(like(x, t) > 0.93 for x in found):  # e.g. ICLR papers are not in Crossref
                    found += arxiv({"search_query": f'ti:"{norm(t)}"', "max_results": 3})
            best = max(found, key=lambda x: like(x, t), default=("nothing", "", ""))
            if like(best, t) <= 0.93: return "CHECK", f"reference {k}: no matching title; closest {best[0]!r}. Look it up by hand"
            mine = norm(field(b, "author").split(",")[0]); same = mine.split()[-1] in norm(best[1])
            return ("OK", f"reference {k}: found, first author {best[1]}, {best[2]}") if same else \
                   ("CHECK", f"reference {k}: title found at {best[2]}, but the first author there is {best[1]}")
        except Exception as e:
            return "CHECK", f"reference {k}: lookup failed ({type(e).__name__}: {e})"
    lock = threading.Lock()
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(look, entries): say(*r)
else:
    print("      references were not looked up online (use --online)")

print("== 4. Draft leftovers")
body = re.sub(r"\\newcommand\{\\(todo|pending)\}.*", "", tex)
left = re.findall(r"\\todo\{[^}]*\}|\\pending\b|\bTODO\b|\bTBD\b|\bXXX\b", body)
test(not left, "draft markers are gone", f"{len(left)} left, e.g. {left[0] if left else ''}")
print(f"\n{count['OK']} OK, {count['FAIL']} FAIL, {count['CHECK']} CHECK (needs a human or agent to judge)")
sys.exit(1 if count["FAIL"] else 0)

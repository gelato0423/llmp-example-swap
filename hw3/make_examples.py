"""Build the swapped in-context examples (experiment 2).

Set A: minimal edit of the original example; only the number of candidate instances changes.
Sets B, C: training scenes from other rooms, drawn with a fixed seed, with the original example's task wording.
  clean     -> ambiguous example (>=2 target objects and >=2 destinations), scene unmodified
  cool/heat -> unique example (1 target object, 1 destination); no training scene has this naturally,
               so the extra candidates are removed as in set A
Every example solution is planned and executed in ALFWorld before it is accepted.
"""
import copy, glob, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "delta_kit"), os.path.join(ROOT, "llmp_kit")]
import run, alfred_scene as A
from make_prompts_all import EXAMPLES as ORIG, TRAIN
SEED = 0
OUT = os.environ.get("EXAMPLES_OUT", os.path.join(HERE, "examples"))
WORDING = {"pick_clean_then_place_in_recep": "clean some {o} and put it in {r}",
           "pick_cool_then_place_in_recep": "put a cool {o} in {r}",
           "pick_heat_then_place_in_recep": "heat some {o} and put it in {r}"}


def cands(s):
    o, r = s["params"]["object_target"].lower(), s["params"]["parent_target"].lower()
    return ([x for x, v in s["objects"].items() if v["type"] == o + "type"],
            [x for x, v in s["receptacles"].items() if v["type"] == r + "type"], o, r)


def add_candidates(s):
    s = copy.deepcopy(s); objs, recs, o, r = cands(s)
    assert len(objs) == len(recs) == 1
    s["objects"][f"{o}_2"] = copy.deepcopy(s["objects"][objs[0]])
    host = next(x for x, v in s["receptacles"].items() if not v["openable"] and x != recs[0]
                and o + "type" in s["contain"].get(v["type"], ()))
    s["receptacles"][host]["items"] = sorted(s["receptacles"][host]["items"] + [f"{o}_2"], key=A.key)
    n = max(int(v["location"].split("_")[1]) for v in s["receptacles"].values()) + 1
    s["receptacles"][f"{r}_2"] = {**copy.deepcopy(s["receptacles"][recs[0]]), "location": f"loc_{n}", "items": []}
    s["objects"] = dict(sorted(s["objects"].items(), key=lambda x: A.key(x[0])))
    s["receptacles"] = dict(sorted(s["receptacles"].items(), key=lambda x: A.key(x[0])))
    return s


def drop_candidates(s):
    s = copy.deepcopy(s); objs, recs, o, r = cands(s)
    for x in recs[1:]:            # other items stay in the scene, on the remaining destination
        s["receptacles"][recs[0]]["items"] += s["receptacles"].pop(x)["items"]
    for v in s["receptacles"].values():
        v["items"] = sorted((i for i in v["items"] if i not in objs[1:]), key=A.key)
    for x in objs[1:]:
        del s["objects"][x]
    return s


def save(name, tt, s, trial):
    prob = A.oracle_problem(s, "example")
    r = run.execute(run.fd(open(A.DOMAIN).read(), A.for_planner(prob), "llmp"), trial)
    assert r["status"] == "success", (name, tt, r["status"], r["error"])
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, tt + ".nl"), "w").write(A.scene_to_nl(s) + "\n")
    open(os.path.join(d, tt + ".pddl"), "w").write(prob)
    o, r_, *_ = cands(s)
    return dict(set=name, task_type=tt, task=s["task"], n_objects=len(o), n_destinations=len(r_),
                chars=len(A.scene_to_nl(s)) + len(prob), source=os.path.relpath(trial, TRAIN))


def text_match(p, wording):
    """Cheap pre-filter on the task sentence, without loading the game."""
    _, o, _, r, _ = p.split("/")[-3].split("-")
    return f"task is to: {wording.format(o=o.lower(), r=r.lower())}." in json.load(open(p))["grammar"]


def build(tt):
    """Scenes are visited in a fixed random order; the first valid ones from new rooms become sets B and C."""
    amb, rel = tt.startswith("pick_clean"), ORIG[tt]
    trial = os.path.join(TRAIN, rel); s = A.read_scene(trial)
    info = [save("A", tt, (add_candidates if amb else drop_candidates)(s), trial)]
    pool = sorted(os.path.dirname(p) for p in glob.glob(f"{TRAIN}/{tt}-*/trial_*/game.tw-pddl"))
    random.Random(SEED).shuffle(pool)
    rooms, names = {rel.split("/")[0].split("-")[-1]}, ["B", "C"]
    for p in pool:
        room = p.split("/")[-2].split("-")[-1]
        if not names:
            break
        if room in rooms or not text_match(p + "/game.tw-pddl", WORDING[tt]):
            continue
        s = A.read_scene(p); o, r, on, rn = cands(s)
        if len(o) < 2 or len(r) < 2 or s["task"] != WORDING[tt].format(o=on, r=rn):
            continue
        try:
            info.append(save(names[0], tt, s if amb else drop_candidates(s), p))
        except AssertionError as e:
            print("rejected", e, flush=True); continue
        names.pop(0); rooms.add(room)
    assert not names, (tt, "not enough scenes")
    return info


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        info = [x for v in ex.map(build, WORDING) for x in v]
    json.dump(info, open(os.path.join(OUT, "info.json"), "w"), indent=1)
    for x in info:
        print(x)

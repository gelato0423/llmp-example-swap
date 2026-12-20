"""以 ALFWorld 的 alfred.pddl 為準：規劃用 domain、場景描述、標準答案 problem、計畫翻指令。

  python alfred_scene.py     重新產生 alfred_domain.pddl 與 alfred_examples/
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "llmp_kit"))
OFFICIAL = os.path.join(ROOT, "alfdata", "logic", "alfred.pddl")
DOMAIN = os.path.join(HERE, "alfred_domain.pddl")
EXAMPLES = os.path.join(HERE, "alfred_examples")
ATTRS = ["pickupable", "cleanable", "heatable", "coolable", "toggleable"]

# 唯一的修改：動作裡直接用到的類型名稱要在 domain 宣告成 constants，否則 Fast Downward 報 Undefined object。
CONST = {"sinkbasintype": "rtype", "microwavetype": "rtype", "fridgetype": "rtype",
         "knifetype": "otype", "butterknifetype": "otype"}
CONSTANTS = """
 (:constants
  SinkBasinType MicrowaveType FridgeType - rtype
  KnifeType ButterKnifeType - otype
  )
"""


def for_planner(problem):
    """Fast Downward 不允許 problem 再宣告一次 domain 的 constants，所以規劃前拿掉重複的宣告。
    GPT 看不到 domain，會照常宣告所有類型，這不算它的錯。其他內容不動；型別寫錯的不處理。"""
    from pddl_state import dump, parse, section, typed
    try:
        p = parse(problem)
        s = section(p, ":objects")
        objs = typed(s[1:])
    except (ValueError, TypeError, IndexError):
        return problem              # 語法本身有錯，原樣交給規劃器報錯
    if not any(n in CONST for n, _ in objs):
        return problem
    s[1:] = [x for n, t in objs if CONST.get(n) not in t
             for x in (n, "-", t[0] if len(t) == 1 else ["either", *t])]
    return "(" + "\n".join(map(dump, p)) + ")\n"


def build_domain():
    text = open(OFFICIAL).read()
    # 去掉整行都是註解的內容（官方停用的動作），保留謂詞後面的說明
    text = "\n".join(l.rstrip() for l in text.splitlines() if not l.lstrip().startswith(";"))
    assert text.count("(:predicates") == 1
    text = text.replace(" (:predicates", CONSTANTS + "\n (:predicates")
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def key(n):
    base, _, num = n.rpartition("_")
    return (base, int(num)) if num.isdigit() else (n, 0)


def read_scene(trial):
    """由遊戲的真實狀態讀出場景。位置重新編號，讓每次結果固定。"""
    import json
    from alfworld_utils import make_env, game_task_desc
    env = make_env(os.path.join(trial, "game.tw-pddl"))
    obs, info = env.reset()
    env.close()
    F = {}
    for p in info["facts"]:
        F.setdefault(p.name, set()).add(tuple(a.name.strip().replace(" ", "_") for a in p.arguments))
    traj = json.load(open(os.path.join(trial, "traj_data.json")))
    rloc, rtype = dict(F["receptacleatlocation"]), dict(F["receptacletype"])
    start = next(iter(F["atlocation"]))[1]
    num = {start: "loc_0"}
    recs = {}
    for r in sorted(rloc, key=key):
        num.setdefault(rloc[r], f"loc_{len(num)}")
        recs[r] = dict(location=num[rloc[r]], type=rtype[r], openable=(r,) in F.get("openable", ()),
                       opened=(r,) in F.get("opened", ()),
                       items=sorted((o for o, x in F["inreceptacle"] if x == r), key=key))
    items = sorted({o for v in recs.values() for o in v["items"]}, key=key)
    otype = dict(F["objecttype"])
    objs = {o: dict(type=otype[o], attrs=[a for a in ATTRS if (o,) in F.get(a, ())]) for o in items}
    kinds = {v["type"] for v in objs.values()}
    contain = {t: sorted(o for r, o in F["cancontain"] if r == t and o in kinds) for t in sorted(set(rtype.values()))}
    return dict(task=game_task_desc(obs), task_type=traj["task_type"], params=traj["pddl_params"],
                receptacles=recs, objects=objs, contain=contain)


def scene_to_nl(s):
    """LLM+P 用的英文場景描述。"""
    out = ["agent1 is at loc_0. The hand of agent1 is empty.", "The room has these receptacles:"]
    for r, v in s["receptacles"].items():
        door = f" It can be opened and is currently {'open' if v['opened'] else 'closed'}." if v["openable"] else ""
        inside = f" In/on it: {', '.join(v['items'])}." if v["items"] else " It is empty."
        out.append(f"- {r} (type {v['type']}) is at {v['location']}.{door}{inside}")
    out.append("The objects have these properties:")
    for o, v in s["objects"].items():
        out.append(f"- {o} (type {v['type']}): {', '.join(v['attrs']) or 'none'}")
    out.append("Each type of receptacle can contain these types of objects:")
    out += [f"- {r}: {', '.join(v)}" for r, v in s["contain"].items() if v]
    out.append(f"Your goal is to: {s['task']}.")
    return "\n".join(out)


def scene_graph(s, name):
    """DELTA 用的巢狀字典，資訊與 scene_to_nl 相同。"""
    return {"name": name,
            "receptacles": {r: {"type": v["type"], "location": v["location"], "openable": v["openable"],
                                "state": ("open" if v["opened"] else "closed") if v["openable"] else None,
                                "items": {o: {"type": s["objects"][o]["type"],
                                              "attributes": s["objects"][o]["attrs"]} for o in v["items"]}}
                            for r, v in s["receptacles"].items()},
            "can_contain": {r: v for r, v in s["contain"].items() if v},
            "agent": {"name": "agent1", "position": "loc_0", "state": "hand-free"}}


def oracle_problem(s, name="task"):
    """標準答案 problem。goal 挑第一個符合類型的物品與容器（與上週相同）。"""
    R, O = s["receptacles"], s["objects"]
    locs = sorted({"loc_0"} | {v["location"] for v in R.values()}, key=key)
    ot = sorted({v["type"] for v in O.values()})
    init = ["(atLocation agent1 loc_0)"]
    for r, v in R.items():
        init += [f"(receptacleAtLocation {r} {v['location']})", f"(receptacleType {r} {v['type']})"]
        init += [f"(openable {r})"] * v["openable"] + [f"(opened {r})"] * v["opened"]
    for o, v in O.items():
        init += [f"(objectType {o} {v['type']})"] + [f"({a} {o})" for a in v["attrs"]]
    for r, v in R.items():
        init += [f"(inReceptacle {o} {r})" for o in v["items"]]
    init += [f"(canContain {r} {o})" for r, v in s["contain"].items() for o in v]

    p, tt = {k: (v.lower() + "type" if isinstance(v, str) else v) for k, v in s["params"].items()}, s["task_type"]
    targets = [o for o, v in O.items() if v["type"] == p["object_target"]]
    if tt == "look_at_obj_in_light":
        lamp = next(o for o, v in O.items() if v["type"] == p["toggle_target"])
        at = next(v["location"] for v in R.values() if lamp in v["items"])
        goal = [f"(holds agent1 {targets[0]})", f"(isToggled {lamp})", f"(atLocation agent1 {at})"]
    else:
        rec = next(r for r, v in R.items() if v["type"] == p["parent_target"])
        goal = [f"(inReceptacle {o} {rec})" for o in targets[:2 if tt == "pick_two_obj_and_place" else 1]]
        state = {"pick_heat_then_place_in_recep": "isHot", "pick_cool_then_place_in_recep": "isCool",
                 "pick_clean_then_place_in_recep": "isClean"}.get(tt)
        if state:
            goal.insert(0, f"({state} {targets[0]})")

    def decl(names, t):
        return f"    {' '.join(names)} - {t}"
    rt = sorted({v["type"] for v in R.values()})
    return "\n".join([f"(define (problem {name})", "  (:domain alfred)", "  (:objects", decl(["agent1"], "agent"),
                      decl(locs, "location"), decl(R, "receptacle"), decl(O, "object"), decl(rt, "rtype"),
                      decl(ot, "otype"), "  )", "  (:init",
                      *["    " + x for x in init], "  )", "  (:goal (and", *["    " + g for g in goal], "  ))", ")"]) + "\n"


def plan_to_commands(plan):
    """計畫 -> ALFWorld 指令（參數順序同 alfred.pddl）"""
    cmds = []
    for step in plan:
        act, *a = step.lower().split()
        t = [x.replace("_", " ") for x in a]
        cmds.append({"gotolocation": lambda: f"go to {t[3]}",
                     "openobject": lambda: f"open {t[2]}",
                     "closeobject": lambda: f"close {t[2]}",
                     "pickupobject": lambda: f"take {t[2]} from {t[3]}",
                     "putobject": lambda: f"move {t[2]} to {t[3]}",
                     "cleanobject": lambda: f"clean {t[3]} with {t[2]}",
                     "heatobject": lambda: f"heat {t[3]} with {t[2]}",
                     "coolobject": lambda: f"cool {t[3]} with {t[2]}",
                     "toggleobject": lambda: f"use {t[2]}",
                     "sliceobject": lambda: f"slice {t[2]} with {t[3]}",
                     "look": lambda: "look", "inventory": lambda: "inventory", "help": lambda: "help",
                     "examinereceptacle": lambda: f"examine {t[1]}",
                     "examineobject": lambda: f"examine {t[1]}"}[act]())
    return cmds


if __name__ == "__main__":
    from make_prompts_all import EXAMPLES as EX, TRAIN
    import run
    domain = build_domain()
    open(DOMAIN, "w").write(domain)
    os.makedirs(EXAMPLES, exist_ok=True)
    for tt, rel in EX.items():
        trial = os.path.join(TRAIN, rel)
        s = read_scene(trial)
        prob = oracle_problem(s, "example")
        r = run.execute(run.fd(domain, for_planner(prob), "llmp"), trial)
        assert r["status"] == "success", (tt, r["status"], r["error"])
        open(os.path.join(EXAMPLES, tt + ".nl"), "w").write(scene_to_nl(s) + "\n")
        open(os.path.join(EXAMPLES, tt + ".pddl"), "w").write(prob)
        print(tt, "success", r["plan_len"], "步，prompt 部分", len(scene_to_nl(s)) + len(prob), "字元")

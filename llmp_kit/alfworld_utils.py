"""共用工具：讀 ALFWorld 題目的真實狀態、產生場景描述與標準答案 problem。"""
import json
import os
import textworld
import textworld.gym
from alfworld.agents.environment.alfred_tw_env import AlfredDemangler
from alfworld.agents.utils.misc import get_templated_task_desc


def make_env(game_file, max_steps=50):
    req = textworld.EnvInfos(won=True, facts=True, admissible_commands=True)
    env_id = textworld.gym.register_game(game_file, req, max_episode_steps=max_steps,
                                         wrappers=[AlfredDemangler()])
    return textworld.gym.make(env_id)


def pddl_name(text_name):
    """'mug 1' -> 'mug_1'"""
    return text_name.strip().replace(" ", "_")


def text_name(pddl):
    """'mug_1' -> 'mug 1'"""
    return pddl.strip().replace("_", " ")


def game_task_desc(obs):
    """遊戲開場的任務描述（'Your task is to: put a mug in desk.' -> 'put a mug in desk'）。
    不用 get_templated_task_desc：它每次隨機挑句型，結果不固定。"""
    for line in obs.splitlines():
        if line.startswith("Your task is to:"):
            return line.split(":", 1)[1].strip().rstrip(".")
    return None


def read_scene(game_file):
    """回傳場景資訊（全部可見的設定）。"""
    env = make_env(game_file)
    obs, info = env.reset()
    trial = os.path.dirname(game_file)
    traj = json.load(open(os.path.join(trial, "traj_data.json")))

    receptacles, openable, opened, contents, otype = [], set(), set(), {}, {}
    toggleable = set()
    for p in info["facts"]:
        args = [a.name.strip() for a in p.arguments]
        if p.name == "receptacletype":
            receptacles.append(args[0])
        elif p.name == "openable":
            openable.add(args[0])
        elif p.name == "opened":
            opened.add(args[0])
        elif p.name == "inreceptacle":
            contents.setdefault(args[1], []).append(args[0])
        elif p.name == "toggleable":
            toggleable.add(args[0])
        elif p.name == "objecttype":
            otype[args[0]] = args[1].replace("type", "")
    rtype = {}
    for p in info["facts"]:
        if p.name == "receptacletype":
            a = [x.name.strip() for x in p.arguments]
            rtype[a[0]] = a[1].replace("type", "")

    def sort_key(n):
        base, _, num = n.rpartition(" ")
        return (base, int(num) if num.isdigit() else 0)

    receptacles = sorted(set(receptacles), key=sort_key)
    return dict(
        task=game_task_desc(obs) or get_templated_task_desc(traj).strip().rstrip("."),
        task_type=traj["task_type"],
        params=traj["pddl_params"],
        receptacles=receptacles,
        openable=openable, opened=opened,
        contents={r: sorted(set(v), key=sort_key) for r, v in contents.items()},
        rtype=rtype, otype=otype, toggleable=toggleable,
    )


def scene_to_nl(s):
    """把場景寫成英文描述（LLM+P 的 .nl 檔）。"""
    lines = ["You are in the middle of a room.",
             "The room has these receptacles: " + ", ".join(s["receptacles"]) + "."]
    for r in s["receptacles"]:
        if r in s["openable"]:
            lines.append(f"{r} can be opened and is currently {'open' if r in s['opened'] else 'closed'}.")
    for r in s["receptacles"]:
        items = s["contents"].get(r, [])
        lines.append(f"In/on {r}: {', '.join(items)}." if items else f"{r} is empty.")
    lines.append("Your hand is empty.")
    lines.append(f"Your goal is to: {s['task']}.")
    return "\n".join(lines)


# 容器類型 -> domain 裡的類型謂詞
RTYPE_PRED = {"microwave": "microwave", "fridge": "fridge",
              "sinkbasin": "sinkbasin", "sink": "sinkbasin"}


def oracle_problem(s, name="alfworld-task"):
    """由真實狀態產生標準答案 problem（支援 6 種題型）。

    官方 goal 是「存在某個該類型的物品／容器」，這裡直接挑第一個符合類型的實例。
    """
    objs = sorted({o for v in s["contents"].values() for o in v})
    tt = s["task_type"]
    target_t = s["params"]["object_target"].lower()
    parent_t = s["params"]["parent_target"].lower()
    toggle_t = s["params"]["toggle_target"].lower()
    targets = [o for o in objs if s["otype"].get(o) == target_t]
    P = pddl_name

    init = ["(at middle)", "(handempty)"]
    for r in s["receptacles"]:
        if r in s["openable"]:
            init.append(f"(openable {P(r)})")
            if r in s["opened"]:
                init += [f"(opened {P(r)})", f"(accessible {P(r)})"]
        else:
            init.append(f"(accessible {P(r)})")
        pred = RTYPE_PRED.get(s["rtype"].get(r))
        if pred:
            init.append(f"({pred} {P(r)})")
    for o in objs:
        if o in s["toggleable"]:
            init.append(f"(toggleable {P(o)})")
    for r, items in s["contents"].items():
        init += [f"(in {P(o)} {P(r)})" for o in items]

    if tt == "look_at_obj_in_light":
        lamp = next(o for o in objs if s["otype"].get(o) == toggle_t)
        lamp_r = next(r for r, v in s["contents"].items() if lamp in v)
        goal = [f"(holding {P(targets[0])})", f"(toggled {P(lamp)})", f"(at {P(lamp_r)})"]
    else:
        parent = next(r for r in s["receptacles"] if s["rtype"].get(r) == parent_t)
        if tt == "pick_two_obj_and_place":
            goal = [f"(in {P(targets[0])} {P(parent)})", f"(in {P(targets[1])} {P(parent)})"]
        else:
            goal = [f"(in {P(targets[0])} {P(parent)})"]
            state = {"pick_heat_then_place_in_recep": "hot",
                     "pick_cool_then_place_in_recep": "cool",
                     "pick_clean_then_place_in_recep": "clean"}.get(tt)
            if state:
                goal.insert(0, f"({state} {P(targets[0])})")
    goal_s = goal[0] if len(goal) == 1 else "(and " + " ".join(goal) + ")"

    return "\n".join([
        f"(define (problem {name})",
        "  (:domain alfworld-simple)",
        "  (:objects",
        "    " + " ".join(P(r) for r in s["receptacles"]) + " - receptacle",
        "    " + " ".join(P(o) for o in objs) + " - object)",
        "  (:init",
        *["    " + x for x in init],
        "  )",
        f"  (:goal {goal_s})",
        ")",
    ])


def plan_to_commands(plan):
    """規劃器輸出 -> ALFWorld 指令"""
    cmds = []
    for step in plan:
        parts = step.lower().strip("() ").split()
        act, args = parts[0], [text_name(a) for a in parts[1:]]
        if act == "goto":
            cmds.append(f"go to {args[1]}")
        elif act == "open":
            cmds.append(f"open {args[0]}")
        elif act == "close":
            cmds.append(f"close {args[0]}")
        elif act == "take":
            cmds.append(f"take {args[0]} from {args[1]}")
        elif act == "move":
            cmds.append(f"move {args[0]} to {args[1]}")
        elif act in ("heat", "cool", "clean"):
            cmds.append(f"{act} {args[0]} with {args[1]}")
        elif act == "use":
            cmds.append(f"use {args[0]}")
        else:
            raise ValueError(f"不認得的動作：{step}")
    return cmds

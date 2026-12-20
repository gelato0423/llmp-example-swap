"""兩種方法的 prompt：直接執行官方程式碼產生，不自己重打。

official/llm_pddl_main.py   Cranial-XIX/llm-pddl    commit f5f897c  create_llm_ic_pddl_prompt（原文不改）
official/prompt.py          boschresearch/DELTA     commit fd334fe  （AGPL-3.0）
official_example/           DELTA 官方的 laundry 範例

DELTA 為了 ALFWorld 必須改的文字全部列在 ADAPT_DOMAIN、ADAPT_PROBLEM，其餘一字不動；官方原文對不上時會報錯。
每個 p_ 函式回傳 (system, user)，與官方相同。
"""
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "official_example")
sys.path.insert(0, os.path.join(HERE, "official"))
import prompt as O            # DELTA 官方 prompt.py
import utils.utils as U       # DELTA 官方 utils


def _read(n):
    return open(os.path.join(EX, n), encoding="utf-8").read()


DOMAIN_EXP = _read("laundry_domain.pddl")
PROBLEM_EXP = _read("kemblesville_laundry_problem.pddl")
SG_EXP = json.loads(_read("kemblesville_sg.json"))
L = json.loads(_read("laundry.json"))


# ---------- LLM+P ----------
def _official_llmp():
    """只取出官方 main.py 的 create_llm_ic_pddl_prompt 來執行（整份匯入需要 openai 套件與金鑰）。"""
    tree = ast.parse(open(os.path.join(HERE, "official", "llm_pddl_main.py"), encoding="utf-8").read())
    f = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "create_llm_ic_pddl_prompt")
    ns = {}
    exec(compile(ast.Module([f], []), "llm_pddl_main.py", "exec"), ns)
    return ns[f.name]


def p_llmp(task_nl, domain_pddl, example_nl, example_pddl):
    """官方函式收到 domain_pddl 但沒有放進 prompt；GPT 只看得到一題範例。system 訊息同官方 query()。"""
    return ("You are a helpful assistant.",
            _official_llmp()(None, task_nl, domain_pddl, (example_nl, example_pddl, "")))


# ---------- DELTA ----------
NAME = "alfworld"
NEW_OBJECTS = ["location", "receptacle (a piece of furniture or appliance which is at a location)",
               "rtype (the type of a receptacle)", "otype (the type of an item)"]
# 動作說明：逐一對應 alfdata/logic/alfred.pddl 的動作、參數順序、前提與效果（6 種題型會用到的 9 個），
# 句型與用詞照 DELTA 官方 data/example.py（hand-free / loaded、must be ...）
ACTIONS = [l.strip() for l in """    GotoLocation(<agent>, <location_1>, <location_2>, <receptacle>): <agent> goes from <location_1> to <location_2>, where <receptacle> is. <agent> must be at <location_1>, and <receptacle> must be at <location_2>. As result, <agent> is at <location_2> and no longer at <location_1>. Every location can be reached directly from every other location.
    OpenObject(<agent>, <location>, <receptacle>): <agent> opens <receptacle>. <agent> and <receptacle> must be at <location>, <receptacle> must be openable and not opened. As result, <receptacle> is opened.
    CloseObject(<agent>, <location>, <receptacle>): <agent> closes <receptacle>. <agent> and <receptacle> must be at <location>, <receptacle> must be openable and opened. As result, <receptacle> is not opened.
    PickupObject(<agent>, <location>, <item>, <receptacle>): <agent> picks up <item> from <receptacle>. <agent> and <receptacle> must be at <location>, <item> must be pickupable and in/on <receptacle>, <agent> state must be hand-free, and <receptacle> must be either not openable or opened. As result, <agent> holds <item>, <agent> state changes to loaded, and <item> is no longer in/on <receptacle>.
    PutObject(<agent>, <location>, <item>, <receptacle>, <otype>, <rtype>): <agent> puts <item> in/on <receptacle>. <agent> must hold <item>, <agent> and <receptacle> must be at <location>, <receptacle> must be either not openable or opened, <item> must be of type <otype>, <receptacle> must be of type <rtype>, and <rtype> must be able to contain <otype>. As result, <item> is in/on <receptacle>, <agent> no longer holds <item>, and <agent> state changes to hand-free.
    CleanObject(<agent>, <location>, <receptacle>, <item>): <agent> cleans <item> with <receptacle>. <item> must be cleanable, <receptacle> must be of type sinkbasintype, <agent> and <receptacle> must be at <location>, and <agent> must hold <item>. As result, <item> is clean. <agent> still holds <item>.
    HeatObject(<agent>, <location>, <receptacle>, <item>): <agent> heats <item> with <receptacle>. <item> must be heatable, <receptacle> must be of type microwavetype (it does not need to be opened), <agent> and <receptacle> must be at <location>, and <agent> must hold <item>. As result, <item> is hot and not cool. <agent> still holds <item>.
    CoolObject(<agent>, <location>, <receptacle>, <item>): <agent> cools <item> with <receptacle>. <item> must be coolable, <receptacle> must be of type fridgetype (it does not need to be opened), <agent> and <receptacle> must be at <location>, and <agent> must hold <item>. As result, <item> is cool and not hot. <agent> still holds <item>.
    ToggleObject(<agent>, <location>, <item>, <receptacle>): <agent> toggles <item>, e.g. a lamp. <item> must be toggleable and in/on <receptacle>, <agent> and <receptacle> must be at <location>. <agent> may hold another item. As result, <item> changes from off to on or from on to off, and <item> is marked as toggled. Looking at or examining an object with a lamp means that <agent> holds the object, the lamp is toggled, and <agent> is at the location of the lamp.""".splitlines()]

# (官方原文, 改成)：ALFWorld 用自己的動作取代官方的 goto / pick / drop，room 換成 location / receptacle
ADAPT_DOMAIN = [
    ("there are the following new object type(s): ", "instead of room, there are the following new object type(s): "),
    ("Besides the basic actions (goto, pick, drop), there are the following additional action(s): ",
     "Instead of the basic actions (goto, pick, drop), there are the following action(s): "),
]
# 新場景圖的欄位和範例不同，補上說明（句型照官方介紹範例場景圖的寫法）
ADAPT_PROBLEM = [
    ("\n    and a new goal description: ", """
    The top level keys are the name of the scene, the receptacles, 'can_contain', and the agent.
    Each receptacle has a 'type' (rtype), a 'location', 'openable' means if the receptacle can be opened and closed, 'state' infers whether it is open or closed, and a dictionary of 'items' in/on the receptacle.
    Each item has a 'type' (otype) and 'attributes'. 'can_contain' lists which item types (otype) a receptacle type (rtype) can contain.
    and a new goal description: """),
]


def adapt(pair, rules):
    system, user = pair
    for old, new in rules:
        assert user.count(old) == 1, f"官方原文對不上：{old!r}"
        user = user.replace(old, new)
    return system, user


def section(text, key):
    """取出 (:types ...) 這類區塊的原文（不依賴註解，LLM 漏寫註解也能用）。"""
    i = text.lower().find("(" + key)
    if i < 0:
        return ""
    depth = 0
    for m in re.finditer(r";[^\n]*|[()]", text[i:]):
        if m.group() == "(":
            depth += 1
        elif m.group() == ")":
            depth -= 1
            if depth == 0:
                return text[i:i + m.end()]
    return text[i:]


def prune(sg, keep, places):
    return {**sg, places: {r: {**v, "items": ({i: d for i, d in v["items"].items() if i in keep}
                                              if isinstance(v["items"], dict)
                                              else [i for i in v["items"] if i in keep])}
                           for r, v in sg[places].items()}}


def items_exp():
    return [i for r in SG_EXP["rooms"].values() for i, d in r["items"].items() if d.get("accessible", True)]


def with_marks(domain):
    """官方用 "; Begin types" 這類註解切出區塊。GPT 漏寫註解時補上，避免切錯。"""
    for key, name in ((":types", "types"), (":predicates", "predicates")):
        if f"; Begin {name}\n" not in domain or f"\n    ; End {name}" not in domain:
            b = section(domain, key)
            domain = domain.replace(b, f"; Begin {name}\n    {b}\n    ; End {name}", 1) if b else domain
    return domain


def p_domain():
    return adapt(O.nl_2_pddl_domain(DOMAIN_EXP, NAME, L["add_obj"], NEW_OBJECTS, L["add_act"], ACTIONS), ADAPT_DOMAIN)


def p_prune(items, goal, domain):
    return O.nl_prune_item(items_exp(), items, L["goal"], goal, L["item_keep"], DOMAIN_EXP, with_marks(domain))


def p_problem(sg, goal, domain):
    return adapt(O.sg_2_pddl_problem("laundry", DOMAIN_EXP, PROBLEM_EXP, prune(SG_EXP, L["item_keep"], "rooms"), sg,
                                     L["goal"], goal, with_marks(domain), NAME), ADAPT_PROBLEM)


def p_decompose(goal, keep, problem, domain):
    return O.decompose_problem_chain(L["goal"], L["subgoal"], L["subgoal_pddl"], L["item_keep"], goal, PROBLEM_EXP,
                                     keep, problem, with_marks(domain), False)

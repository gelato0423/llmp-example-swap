"""小型 PDDL 工具：解析、檢查動作是否合法、套用效果、換掉 problem 的 init／goal。
DELTA 第 5 步用：前一個子問題的結束狀態 = 下一個子問題的初始狀態。
支援 and / or / not / imply / = / forall / exists / when（:strips :typing :adl）。"""
import itertools
import re


def parse(text):
    text = re.sub(r";[^\n]*", "", text).lower()
    stack = [[]]
    for t in re.findall(r"[()]|[^\s()]+", text):
        if t == "(":
            stack.append([])
        elif t == ")":
            if len(stack) < 2:
                raise ValueError("PDDL 括號不對稱")
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t)
    if len(stack) != 1 or not stack[0]:
        raise ValueError("PDDL 括號不對稱")
    return stack[0][0]


def dump(x):
    return x if isinstance(x, str) else "(" + " ".join(map(dump, x)) + ")"


def section(tree, key):
    return next((s for s in tree if isinstance(s, list) and s and s[0] == key), None)


def typed(tokens):
    """['a','b','-','t','c'] -> [('a',['t']),('b',['t']),('c',['object'])]"""
    out, buf, i = [], [], 0
    while i < len(tokens):
        if tokens[i] == "-":
            t = tokens[i + 1]
            ts = t[1:] if isinstance(t, list) else [t]
            out += [(b, ts) for b in buf]
            buf, i = [], i + 2
        else:
            buf.append(tokens[i])
            i += 1
    return out + [(b, ["object"]) for b in buf]


class World:
    def __init__(self, domain_text, problem_text):
        d, self.problem = parse(domain_text), parse(problem_text)
        self.parents = {}
        for n, ps in typed((section(d, ":types") or [0])[1:]):
            self.parents.setdefault(n, []).extend(ps)
        self.objects = dict(typed((section(d, ":constants") or [0])[1:]) +
                            typed((section(self.problem, ":objects") or [0])[1:]))
        self.actions = {}
        for a in d:
            if isinstance(a, list) and a and a[0] == ":action":
                f = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2)}
                self.actions[a[1]] = (typed(f.get(":parameters", [])),
                                      f.get(":precondition", []), f.get(":effect", []))
        self.state = {tuple(x) for x in section(self.problem, ":init")[1:]
                      if x[0] not in ("=", "not")}

    def _is(self, obj, types):
        seen, todo = set(), list(self.objects.get(obj, []))
        while todo:
            t = todo.pop()
            if t not in seen:
                seen.add(t)
                todo += self.parents.get(t, [])
        return "object" in types or bool(seen & set(types))

    def _bindings(self, params, env):
        ps = typed(params)
        doms = [[o for o in self.objects if self._is(o, ts)] for _, ts in ps]
        for combo in itertools.product(*doms):
            yield {**env, **{p: c for (p, _), c in zip(ps, combo)}}

    def holds(self, f, env=None):
        env = env or {}
        if not f:
            return True
        h = f[0]
        if h == "and":
            return all(self.holds(x, env) for x in f[1:])
        if h == "or":
            return any(self.holds(x, env) for x in f[1:])
        if h == "not":
            return not self.holds(f[1], env)
        if h == "imply":
            return not self.holds(f[1], env) or self.holds(f[2], env)
        if h == "=":
            return env.get(f[1], f[1]) == env.get(f[2], f[2])
        if h in ("forall", "exists"):
            return (all if h == "forall" else any)(self.holds(f[2], e) for e in self._bindings(f[1], env))
        return tuple(env.get(x, x) for x in f) in self.state

    def _effects(self, e, env, add, rem):
        if not e:
            return
        h = e[0]
        if h == "and":
            for x in e[1:]:
                self._effects(x, env, add, rem)
        elif h == "not":
            rem.add(tuple(env.get(x, x) for x in e[1]))
        elif h == "when":
            if self.holds(e[1], env):
                self._effects(e[2], env, add, rem)
        elif h == "forall":
            for b in self._bindings(e[1], env):
                self._effects(e[2], b, add, rem)
        elif h not in ("increase", "decrease", "assign"):
            add.add(tuple(env.get(x, x) for x in e))

    def apply(self, step):
        name, *args = step.lower().split()
        params, pre, eff = self.actions[name]
        env = {p: a for (p, _), a in zip(params, args)}
        if not self.holds(pre, env):
            raise ValueError(f"模擬時前提不成立：{step}")
        add, rem = set(), set()
        self._effects(eff, env, add, rem)
        self.state = (self.state - rem) | add

    def sub_problem(self, goal):
        """目前狀態 + 子目標（'(:goal ...)' 字串或解析後的 list）-> problem 文字"""
        goal = parse(goal) if isinstance(goal, str) else goal
        out = []
        for s in self.problem:
            if isinstance(s, list) and s and s[0] == ":init":
                s = [":init"] + [x for x in s[1:] if x[0] == "="] + [list(x) for x in sorted(self.state)]
            elif isinstance(s, list) and s and s[0] == ":goal":
                s = goal
            out.append(s)
        return "(" + "\n".join(map(dump, out)) + ")\n"

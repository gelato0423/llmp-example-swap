# How the In-Context Example Shapes Planner-Compatible PDDL Goals in LLM+P

Code, stored LLM answers and paper source. The question: does the single in-context example influence whether an LLM
writes a PDDL goal that the planner of LLM+P can process?

| Experiment | Paper | Script | Stored results |
|---|---|---|---|
| 1. Goal form vs. planner outcome in 194 baseline answers | Table 2 | `hw3/make_tables.py` | `results_llmp_all134` (115 tasks), `hw3/results/original` (the other 19), `results_llmp_round2..3` |
| 2. Example swap (sets A, B, C) | Table 3, Figure 1 | `hw3/run_swap.py`, `hw3/analyze_swap.py` | `hw3/results/{original,A,B,C}` |
| 3. Remedies without LLM calls | Table 4 | `hw3/remedies.py` | `hw3/results/remedies.csv` |
| DELTA comparison | Section 4.3 | `delta_kit/run.py` | `results_delta_round1..3` |

## 1. Regenerate every number in the paper (seconds, no installation)

Needs only Python 3 (standard library). It reads the stored answers and planner outcomes.

```bash
python3 hw3/analyze_swap.py   # experiment 2 with paired exact McNemar tests
python3 hw3/make_tables.py    # rewrites hw3/paper/generated/*.tex
```

The paper imports all result tables, the figure and most numbers in the text from `hw3/paper/generated/`.
Compile `hw3/paper/main.tex` with any LaTeX distribution or on Overleaf.

## 2. Environment for replanning or new LLM calls

Tested on Linux (WSL2) with Python 3.14.7. Use two virtual environments: installing `up-fast-downward` next to ALFWorld
overwrites files that ALFWorld's text games need. Run everything from the repository root.

```bash
python3 -m venv alfenv && alfenv/bin/pip install -r hw3/requirements-alfenv.txt
python3 -m venv fdenv && fdenv/bin/pip install -r hw3/requirements-fdenv.txt
export ALFWORLD_DATA=$PWD/alfdata
alfenv/bin/alfworld-download
python3 hw3/set_data_path.py   # must print OK
curl -f -o delta_kit/official/llm_pddl_main.py \
  https://raw.githubusercontent.com/Cranial-XIX/llm-pddl/d96f3976f8f207c6a44d26bdd4fba29e69707fee/main.py
```

The last command fetches the official LLM+P code, which supplies the prompt function. That repository states no
licence, so the file is not redistributed here.

## 3. Replan the stored answers (no LLM calls)

```bash
alfenv/bin/python hw3/run_swap.py --set A --no-llm    # also B, C
alfenv/bin/python hw3/remedies.py                     # experiment 3; delete hw3/results/remedies.csv first to time everything again
```

## 4. Query the LLM again

This needs the Codex CLI (0.177.4 was used) unpacked in `codex_cli/`, with `bin/codex` and `codex-resources/bwrap`,
and a ChatGPT login (`codex_cli/bin/codex login`). Stored answers are reused, so first move `hw3/results/<set>` away.

```bash
bash hw3/run_all.sh
```

About 80-120 s per answer with four parallel calls. If the usage limit is reached the run stops;
the same command resumes it.

## Agent skill: audit the paper

`.claude/skills/audit-paper/` packages the pre-submission check as an agent skill. Open the repository in Claude Code and
ask it to audit the paper, or type `/audit-paper`. The script also runs without an agent:

```bash
python3 .claude/skills/audit-paper/scripts/audit.py            # about a second, offline
python3 .claude/skills/audit-paper/scripts/audit.py --online   # also looks up every reference, about 30 s
```

It recomputes all tables and numbers from the stored logs, compares them with the paper, tests the hand-typed numbers and
key claims, and checks citations, cross-references and draft markers. `SKILL.md` tells the agent how to handle each
result and what it must still judge by reading.

## Fixed settings

- **LLM:** `gpt-6.2-sol`, medium reasoning effort, tools disabled, new conversation per task. The Codex CLI exposes
  neither temperature nor seed, so new answers can differ; the stored answers are the ones analysed in the paper.
- **Planner:** Fast Downward, `seq-opt-fdss-1`, 200 s search limit (LLM+P); `seq-opt-lmcut`, 60 s (DELTA);
  fallback `astar(blind())`.
- **Example scenes:** drawn with seed 0 (`hw3/make_examples.py`). To rebuild without overwriting:
  `EXAMPLES_OUT=/some/folder alfenv/bin/python hw3/make_examples.py`
- **Tasks:** the 134 ALFWorld `valid_unseen` tasks listed in `valid_unseen_134.csv`.

## Third-party code

`delta_kit/official/` and `delta_kit/official_example/` contain files from
[boschresearch/DELTA](https://github.com/boschresearch/DELTA) (AGPL-3.0, licence included). The LLM+P prompt
function is downloaded from [Cranial-XIX/llm-pddl](https://github.com/Cranial-XIX/llm-pddl).
`delta_kit/alfred_domain.pddl` is adapted from [ALFWorld](https://github.com/alfworld/alfworld) (MIT).
Some module notes in `delta_kit/` and `llmp_kit/` are in Chinese.

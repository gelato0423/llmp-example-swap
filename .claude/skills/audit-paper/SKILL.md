---
name: audit-paper
description: Audit the LLM+P example-swap paper against its stored experiment logs. Recomputes every table and number, checks hand-typed numbers and key claims in the text, and checks citations. Use before submitting or sharing the paper, after editing hw3/paper/main.tex or references.bib, after new experiment results, or when asked whether the paper's numbers or references are correct.
---

# Audit the paper

Run from the repository root. The script needs only Python 3 and never changes the paper, the logs or the generated tables.

1. Run the audit. Add `--online` when `references.bib` changed or before submission; it looks up each title on arXiv or
   Crossref and sends nothing but the title or arXiv id.

   ```bash
   python3 .claude/skills/audit-paper/scripts/audit.py --online
   ```

2. Act on each line.
   - `FAIL generated/...`: the paper uses outdated results. Run `python3 hw3/make_tables.py`, then audit again.
   - `FAIL number` or `FAIL claim`: the text disagrees with the logs. The logs decide. Show the user the sentence and the
     recomputed value, and propose a wording. Never edit a log or a stored answer to make a check pass.
   - `FAIL citation`: a key is missing from, unused in or duplicated in `references.bib`.
   - `CHECK`: the script cannot decide. Read the sentence or the reference and judge it yourself.
   - `FAIL draft`: a red marker or TODO is left. Statements about what the author did must come from the author; do not invent them.

3. Read the abstract, Section 4 and the conclusion once. Look for what a script cannot see: causal wording that the design
   does not support, results stated without their limits, and a cited paper credited with something it does not say.
   A title match proves that a reference exists, not that it supports the sentence.

4. Report to the user: the FAIL lines with suggested fixes, the CHECK lines with your judgement, and what was not checked.
   Say that the paper passed only if the script exited with 0 and every CHECK line was resolved.

When the text gains a new hand-typed number or claim, add it to `NUMBERS` or `CLAIMS` in `scripts/audit.py`,
computed from the logs. Do not copy the value from the paper.

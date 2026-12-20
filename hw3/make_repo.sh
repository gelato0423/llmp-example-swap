#!/bin/bash
# Collect the files that belong in the public repository into one folder (default: ../hw3_repo).
# Not copied: virtual environments, ALFWorld data, the Codex CLI, login data, weekly reports.
set -e
cd "$(dirname "$0")/.."; ROOT=$(pwd); DST=${1:-$ROOT/hw3_repo}; mkdir -p "$DST"
rsync -a --exclude '*Zone.Identifier' --exclude __pycache__ --exclude old_v1 --exclude 'out_mug' --exclude '*_v1.py' \
  --exclude draft.pdf --exclude overleaf_upload.zip --exclude llm_pddl_main.py --relative delta_kit llmp_kit prompts/pilot30.txt valid_unseen_134.csv \
  results_llmp_all134 results_llmp_round{1,2,3} results_delta_round{1,2,3} .claude/skills/audit-paper hw3 "$DST/"
mv "$DST/hw3/README.md" "$DST/README.md"
# drop this machine's absolute paths from the copies (logs and notes only contain them as prefixes)
grep -rlIF "$HOME" "$DST" --exclude-dir=.git | xargs -r sed -i "s#$ROOT/##g; s#$ROOT#.#g; s#$HOME/miniconda3/bin/##g"
printf '%s\n' alfenv/ fdenv/ alfdata/ codex_cli/ __pycache__/ '*.pyc' '*Zone.Identifier' .env > "$DST/.gitignore"

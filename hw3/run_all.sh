#!/bin/bash
# Experiment 2, in priority order. Cached answers are reused, so this can be rerun to resume.
cd "$(dirname "$0")"; PY=$(cd .. && pwd)/alfenv/bin/python; mkdir -p logs
set -e
$PY run_swap.py --set A --types clean > logs/A_clean.log 2>&1
$PY run_swap.py --set A --types cool,heat > logs/A_coolheat.log 2>&1
$PY run_swap.py --set original --types heat --ids 111,112,113,114,115,116,117 > logs/original_heat.log 2>&1
$PY run_swap.py --set B > logs/B.log 2>&1
$PY run_swap.py --set C > logs/C.log 2>&1
$PY run_swap.py --set original --types two --ids 118,119,120,121,123,124,126,127,128,129,131,132 > logs/original_two.log 2>&1

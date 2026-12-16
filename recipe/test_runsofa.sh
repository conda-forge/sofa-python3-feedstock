#!/bin/bash
# Load SofaPython3 in runSofa, without DYLD_INSERT_LIBRARIES, and run a Python scene.
set -ex
unset DYLD_INSERT_LIBRARIES
export RUNSOFA_REPORT="$PWD/runsofa_report.json"
rm -f "$RUNSOFA_REPORT"
runSofa -l SofaPython3 -g batch -n 5 test_runsofa_scene.py
test -s "$RUNSOFA_REPORT"
cat "$RUNSOFA_REPORT"

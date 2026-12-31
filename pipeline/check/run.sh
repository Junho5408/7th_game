#!/bin/bash
# run.sh test[:argument] ...   runs the named checks side by side; without names, all of them in small groups
cd "$(dirname "$0")"; export OUT=${OUT:-/tmp/check}; mkdir -p $OUT
t(){ timeout 115 node $1.cjs $2 > $OUT/t_$1$2.txt 2>&1; c=$?; echo "== $1 $2 (exit $c)"; tail -c 700 $OUT/t_$1$2.txt; }
all(){ for x in "$@"; do t ${x/:/ } & done; wait; }
if [ $# -gt 0 ]; then all "$@"; else all lady:move lady:fight lady:ult lady:touch; all mender:move mender:fight mender:ult mender:touch; all plum:move plum:fight plum:swift; all plum:ult plum:touch; all nam:move nam:fight nam:hold; all nam:ult nam:touch; all dang:move dang:fight dang:skill; all dang:ult dang:touch; all pick; all neck hk skf dt; all ult g5 spd jerk; all g7 ret g4a g4b sprint; all tremble:lady tremble:mender tremble:plum tremble:nam tremble:dang; all feet feet:lady feet:mender feet:plum feet:nam feet:dang; fi

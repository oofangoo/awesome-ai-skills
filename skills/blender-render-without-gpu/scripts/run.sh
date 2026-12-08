#!/bin/bash
# run.sh LOG SCENE.blend SCRIPT.py [script arguments...]
# Runs one Blender job that leaves the computer usable: low priority, first to be
# stopped if memory runs out, restarted when it was killed, not restarted on a script error.
# Set BLENDER to the program's path if `blender` is not on the PATH.
set -u
log=$1 scene=$2 script=$3; shift 3
echo 900 > /proc/self/oom_score_adj 2>/dev/null || true
for try in 1 2 3 4 5 6; do
  nice -n 10 "${BLENDER:-blender}" -b "$scene" --python-exit-code 3 -P "$script" -- "$@" >>"$log" 2>&1
  code=$?
  [ $code -eq 0 ] && { echo "JOB DONE" >>"$log"; exit 0; }
  case $code in
    134|137|139) ;;  # crashed or killed for memory: finished work is skipped, so go again
    130|143) echo "JOB STOPPED by request" >>"$log"; exit $code ;;
    *) echo "JOB FAILED, exit $code: read the log above" >>"$log"; exit $code ;;
  esac
  echo "JOB KILLED, exit $code, restart $try" >>"$log"; sleep 20
done
echo "JOB GAVE UP after 6 restarts" >>"$log"; exit 1

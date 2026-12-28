#!/usr/bin/env bash
# Post-hoc job queue (2026-12-20). Several workers share one job list; each job runs once.
#
#   bash tools/job_queue.sh <worker-id> <threads> <locks-dir> [jobs-file] [max-idle-hours]
#
# Job list: one job per line, three TAB-separated fields:  name  deps  command
#   name     unique job name ([A-Za-z0-9_.-]); "#" starts a comment line
#   deps     comma-separated job names that must have finished OK first, or "-"
#   command  a bash command line, run from the CRCD-Net folder with stdin closed
# A job is claimed with an atomic mkdir in <locks-dir>, so no job runs twice. It is done when
# logs/postP5/queue/<name>.done exists (exit 0) and failed when <name>.failed exists (exit code
# inside). A job whose dependency failed is skipped and marked failed with the reason.
# Workers re-read the list after every job, so jobs appended while they run are picked up,
# top to bottom. A worker exits after max-idle-hours (default 12) with nothing it can run.
# Nothing is ever deleted. Locks of jobs killed by a reboot stay; use a fresh locks dir then.
set -u
W=${1:?worker id}; T=${2:?threads}; LOCKS=${3:?locks dir}
ROOT=${QUEUE_ROOT:-"/c/Users/pragd/OneDrive/Desktop/SEM 3/IDP/CRCD-Net"}
cd "$ROOT" || exit 1
Q=${QUEUE_DIR:-logs/postP5/queue}
JOBS=${4:-$Q/jobs.tsv}
MAXIDLE=${5:-12}
POLL=${QUEUE_POLL:-60}
LOG=$Q/queue.log
mkdir -p "$Q/out" "$LOCKS"
export OMP_NUM_THREADS=$T MKL_NUM_THREADS=$T
stamp() { date '+%F %T'; }
echo "$(stamp) w$W started (threads $T, jobs $JOBS, locks $LOCKS)" >> "$LOG"
idle_since=$(date +%s)
while true; do
  ran=0; waiting=0
  mapfile -t lines < "$JOBS"
  for line in "${lines[@]}"; do
    line=${line%$'\r'}
    [ -z "$line" ] && continue
    [ "${line:0:1}" = "#" ] && continue
    IFS=$'\t' read -r name deps cmd <<< "$line"
    [ -z "${cmd:-}" ] && { echo "$(stamp) w$W bad line skipped: $line" >> "$LOG"; continue; }
    [ -f "$Q/$name.done" ] || [ -f "$Q/$name.failed" ] && continue
    state=ok
    if [ "$deps" != "-" ]; then
      for d in ${deps//,/ }; do
        if [ -f "$Q/$d.failed" ]; then state=depfail; break; fi
        [ -f "$Q/$d.done" ] || state=wait
      done
    fi
    if [ $state = wait ]; then waiting=1; continue; fi
    mkdir "$LOCKS/$name" 2>/dev/null || { waiting=1; continue; }
    if [ $state = depfail ]; then
      echo "dependency failed: $deps" > "$Q/$name.failed"
      echo "$(stamp) w$W skip $name (dependency failed)" >> "$LOG"; continue
    fi
    echo "$(stamp) w$W start $name" >> "$LOG"
    bash -c "$cmd" < /dev/null > "$Q/out/$name.out" 2>&1
    rc=$?
    if [ $rc -eq 0 ]; then : > "$Q/$name.done"; else echo "exit $rc" > "$Q/$name.failed"; fi
    echo "$(stamp) w$W end $name exit $rc" >> "$LOG"
    ran=1; idle_since=$(date +%s); break
  done
  if [ $ran -eq 0 ]; then
    if [ $waiting -eq 0 ] && [ "${QUEUE_EXIT_WHEN_EMPTY:-0}" = 1 ]; then
      echo "$(stamp) w$W nothing left, exiting" >> "$LOG"; exit 0
    fi
    if awk -v a="$(( $(date +%s) - idle_since ))" -v b="$MAXIDLE" 'BEGIN{exit !(a >= b*3600)}'; then
      echo "$(stamp) w$W idle ${MAXIDLE} h (waiting=$waiting), exiting" >> "$LOG"; exit 0
    fi
    sleep "$POLL"
  fi
done

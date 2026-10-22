#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=3 TOKENIZERS_PARALLELISM=false TZ=Asia/Kolkata
PY=/workspace/tig-env/bin/python
wait_memory() {
  while :; do
    available=$(awk '/MemAvailable:/ {print int($2/1024)}' /proc/meminfo)
    if [ "$available" -ge 4500 ]; then return; fi
    echo "$(date -Is) waiting: MemAvailable=${available} MB <4500 MB"
    sleep 60
  done
}
# Prevent multiple supervisors from writing the same prediction file.
exec 9>results/supervisor.lock
flock -n 9 || { echo 'Another supervisor holds the lock'; exit 1; }
restarts=0
while :; do
  wait_memory
  nice -n 10 "$PY" scripts/run.py --stage full
  status=$?
  echo "$(date -Is) run.py exit=$status restarts=$restarts"
  if [ "$status" -eq 0 ] || [ "$status" -eq 3 ]; then exit "$status"; fi
  if [ "$restarts" -ge 5 ]; then exit "$status"; fi
  restarts=$((restarts+1))
done

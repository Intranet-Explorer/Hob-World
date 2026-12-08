#!/bin/sh
# Branch and pick: from a saved dawn, three continuations of the same day, side by side, then one blind
# three-way read. Runs of the same code differ more than most changes do, so a saga can be grown a day at a
# time by keeping the day the readers would rather keep reading.
#
#   hob/branch.sh <dayN.pkl> <out> [minutes]     three runs to the next dawn, in <out>/b1, b2, b3
#   then three readers on the runs/judge/<n>/ask.txt it prints; the winner's day<N+1>.pkl is the next start
#   hob/branch.sh keep <out>/b<k> <saga dir>     append the winner: its events up to the next dawn, its day, its pkl
set -e
cd "$(dirname "$0")/.."
if [ "$1" = keep ]; then
  b=$2; saga=$3; next=$(ls "$b"/day*.pkl); n=$(basename "$next" | sed -E 's/day([0-9]+)\.pkl/\1/')
  # a branch runs a little past the next dawn to save it; that morning is not kept, the next day starts there
  python3 -c "import json,pickle,sys; t=pickle.load(open(sys.argv[1],'rb')).t
sys.stdout.writelines(l for l in open(sys.argv[2]) if json.loads(l)['t'] < t)" "$next" "$b/events.jsonl" >> "$saga/events.jsonl"
  cp "$b/run.txt" "$saga/day$((n - 1)).txt"; cp "$next" "$saga/"
  exit
fi
pkl=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); out=$2; min=${3:-120}
day=$(basename "$pkl" | sed -E 's/.*day([0-9]+)\.pkl/\1/')
mkdir -p "$out"
for b in 1 2 3; do
  perl -e 'alarm shift; exec @ARGV' $((min * 60 + 120)) python3 -m hob.folk --resume "$pkl" --days "$day.05" \
      --minutes "$min" --out "$out/b$b" --quiet > "$out/b$b.log" 2>&1 &
done
wait
ls "$out"/b*/day$((day + 1)).pkl 2>/dev/null || echo "no branch reached the next dawn in $min minutes"
python3 -m hob.judge pair "$out/b1" "$out/b2" "$out/b3"

#!/bin/sh
# Branch and pick: from a saved dawn, three continuations of the same day, side by side, then one blind
# three-way read. Runs of the same code differ more than most changes do, so a saga can be grown a day at a
# time by keeping the day the readers would rather keep reading.
#
#   hob/branch.sh <dayN.pkl|end.pkl> <out> [minutes] [until]
#                                                three runs to the next dawn, or to `until` (as in --days: 8.25 is
#                                                noon on day 9), in <out>/b1, b2, b3
#   then three readers on the runs/judge/<n>/ask.txt it prints; the winner's day<N+1>.pkl is the next start
#   hob/branch.sh keep <out>/b<k> <saga dir>     append the winner: its events up to where the next part starts,
#                                                its transcript and the pkl to go on from
set -e
cd "$(dirname "$0")/.."
if [ "$1" = keep ]; then
  b=$2; saga=$3; next=$(ls "$b"/day*.pkl 2>/dev/null || echo "$b/end.pkl")
  # a branch runs a little past the next dawn to save it; that morning is not kept, the next day starts there. What
  # the night brought (the dawn, a hatching, a death) has the dawn's own time and is kept; the hobs' turns are not.
  python3 -c "import json,pickle,sys; t=pickle.load(open(sys.argv[1],'rb')).t
ev=[(l, json.loads(l)) for l in open(sys.argv[2])]
sys.stdout.writelines(l for l, e in ev if e['t'] < t or e['t'] == t and e['type'] not in ('look', 'act', 'talk', 'want'))" \
    "$next" "$b/events.jsonl" >> "$saga/events.jsonl"
  # each part's transcript is named for the pkl it went on from: day9.txt, then day9-1200.txt for the afternoon
  sed '/^=== DAWN/,$d' "$b/run.txt" > "$saga/$(cat "$(dirname "$b")/from").txt"
  case $next in */end.pkl) cp "$next" "$saga/$(python3 -c "import pickle,sys; from hob.village import clock
print(clock(pickle.load(open(sys.argv[1],'rb')).t).replace('day ','day').replace(', ','-').replace(':',''))" "$next").pkl" ;;
    *) cp "$next" "$saga/" ;; esac
  exit
fi
pkl=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); out=$2; min=${3:-120}
day=$(python3 -c "import pickle,sys; print(pickle.load(open(sys.argv[1],'rb')).day())" "$pkl")
until=${4:-$day.05}
mkdir -p "$out"; basename "$pkl" .pkl > "$out/from"
for b in 1 2 3; do
  perl -e 'alarm shift; exec @ARGV' $((min * 60 + 120)) python3 -m hob.folk --resume "$pkl" --days "$until" \
      --minutes "$min" --out "$out/b$b" --quiet > "$out/b$b.log" 2>&1 &
done
wait
grep -l "THE END" "$out"/b*/run.txt || echo "no branch reached its end in $min minutes"
python3 -m hob.judge pair "$out/b1" "$out/b2" "$out/b3"

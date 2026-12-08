#!/bin/sh
# One judged test: the yardstick (saga3 from dawn on day 4, the same saved world for every run) on the old code (a
# commit, HEAD by default) and on the working tree, five times each, side by side, every run fresh. Each of the five readers gets its own pair, so the five votes are five
# samples, not five opinions of one sample (the old code against itself went 5 to 0 when all five read one pair).
#
#   [HOURS=6] hob/ab.sh <name> [old-commit] [saved-morning.pkl, default the saga3 day-4 yardstick]
#   then one reader on each runs/judge/<n>/ask.txt it prints, and: python3 -m hob.judge tally <dir> <vote>
#
# Keep a change only at 5 of 5. 4 of 5 is "probably": run it again. Less is a loss.
# Both runs of a pair share the machine, so both are slowed alike; the judge cuts them to the same number of turns.
set -e
cd "$(dirname "$0")/.."
name=$1; base=${2:-HEAD}   # third argument: another saved morning
d=runs/ab/$name
rm -rf "$d"; mkdir -p "$d/old/runs"
git archive "$base" hob | tar -x -C "$d/old"
cp runs/almanac.json "$d/old/runs/" 2>/dev/null || true
pkl=$(pwd)/${3:-docs/yardstick/saga3-day4.pkl}       # the saved morning both sides start from
day=$(basename "$pkl" | sed -E 's/.*day([0-9]+)\.pkl/\1/')
# HOURS=6 runs that many hours of the world from 06:00 (no turn limit) instead of the ten-minute, 30-turn scene: for a change
# that acts slowly. About two and a half hours a round for HOURS=6.
if [ -n "$HOURS" ]; then
  MIN=$((HOURS * 25)); Y="--resume $pkl --days $(python3 -c "print($day - 1 + (6 + $HOURS) / 24)") --minutes $MIN --quiet"
else
  MIN=10; Y="--resume $pkl --days $day --turns 30 --minutes 10 --quiet"
fi
for i in 1 2 3 4 5; do
  (cd "$d/old" && perl -e 'alarm shift; exec @ARGV' $((MIN * 60 + 100)) python3 -m hob.folk $Y --out ../old-$i > ../old-$i.log 2>&1) &
  perl -e 'alarm shift; exec @ARGV' $((MIN * 60 + 100)) python3 -m hob.folk $Y --out "$d/new-$i" > "$d/new-$i.log" 2>&1 || true
  wait
  python3 -m hob.judge pair "$d/old-$i" "$d/new-$i"
done

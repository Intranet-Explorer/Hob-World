#!/bin/sh
# One judged test: the yardstick on the old code (a commit, HEAD by default) and on the working tree, five times
# each, side by side, every run fresh. Each of the five readers gets its own pair, so the five votes are five
# samples, not five opinions of one sample (the old code against itself went 5 to 0 when all five read one pair).
#
#   hob/ab.sh <name> [old-commit]
#   then one reader on each runs/judge/<n>/ask.txt it prints, and: python3 -m hob.judge tally <dir> <vote> ...
#
# Both runs of a pair share the machine, so both are slowed alike; the judge cuts them to the same number of turns.
set -e
cd "$(dirname "$0")/.."
name=$1; base=${2:-HEAD}
d=runs/ab/$name
rm -rf "$d"; mkdir -p "$d/old/runs"
git archive "$base" hob | tar -x -C "$d/old"
cp runs/almanac.json "$d/old/runs/" 2>/dev/null || true
Y="--days 1 --seed 7 --winter 3 --turns 30 --minutes 10 --quiet"
for i in 1 2 3 4 5; do
  (cd "$d/old" && perl -e 'alarm shift; exec @ARGV' 700 python3 -m hob.folk $Y --out ../old-$i > ../old-$i.log 2>&1) &
  perl -e 'alarm shift; exec @ARGV' 700 python3 -m hob.folk $Y --out "$d/new-$i" > "$d/new-$i.log" 2>&1 || true
  wait
  python3 -m hob.judge pair "$d/old-$i" "$d/new-$i"
done

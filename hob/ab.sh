#!/bin/sh
# One judged test: the yardstick on the old code (a commit, HEAD by default) and on the working tree, side by side,
# both fresh, then a blind pair for the readers.
#
#   hob/ab.sh <name> [old-commit]          then: five readers on runs/judge/<n>/ask.txt, and python3 -m hob.judge tally
#
# Both runs share the machine, so both are slowed alike; the judge cuts them to the same number of turns.
set -e
cd "$(dirname "$0")/.."
name=$1; base=${2:-HEAD}
d=runs/ab/$name
rm -rf "$d"; mkdir -p "$d/old/runs"
git archive "$base" hob | tar -x -C "$d/old"
cp runs/almanac.json "$d/old/runs/" 2>/dev/null || true
Y="--days 1 --seed 7 --winter 3 --turns 30 --minutes 10 --quiet"
(cd "$d/old" && perl -e 'alarm shift; exec @ARGV' 700 python3 -m hob.folk $Y --out ../old-run > ../old.log 2>&1) &
perl -e 'alarm shift; exec @ARGV' 700 python3 -m hob.folk $Y --out "$d/new-run" > "$d/new.log" 2>&1 || true
wait
echo "old $(grep -c '^  day 1' "$d/old-run/run.txt") turns, new $(grep -c '^  day 1' "$d/new-run/run.txt") turns"
python3 -m hob.judge pair "$d/old-run" "$d/new-run"

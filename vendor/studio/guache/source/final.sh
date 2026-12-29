#!/bin/bash
# the full-size pass, set by set: passes, then paint (one painter beside the next render), passes deleted once painted. Safe to start again.
cd "$(dirname "$0")/.."; set -u
paint() { # size set geo
  local s=$1 n=$2 g=$3
  if [ $n = 1 ]; then src/corre.sh $g g1-$s p1-$s 1 $s 0-$4; elif [ $n = 2 ]; then src/corre.sh $g g2-$s p2-$s 2 $s 15-39; src/corre.sh $g g2-$s p2b-$s 2 $s 15-0; cp -n p2b-$s/*.png p2-$s/; else src/corre.sh $g g3-$s p3-$s 3 $s 49-0; fi
  local want=$(( $4 + 1 )); [ $(ls p$n-$s/*.png | wc -l) -eq $want ] && { touch p$n-$s/done; rm -f g$n-$s/*.exr; echo "painted $s $n $(date +%T)"; } || echo "PAINT FAILED $s $n"; }
for job in ${@:-phone:3 phone:1 phone:2 desktop:1 desktop:2 desktop:3}; do s=${job%:*}; n=${job#*:}
  [ -e p$n-$s/done ] && continue
  case $n in 1) g=montanha; [ $s = phone ] && last=56 || last=60;; 2) g=subida; last=39;; 3) g=espaco; last=49;; esac
  if [ ! -e g$n-$s/poses ]; then rm -rf g$n-$s; mkdir g$n-$s; if [ $n = 1 ]; then venv/bin/python src/ato1.py $s g1-$s > /dev/null; else venv/bin/python src/ato23.py $s $n g$n-$s >/dev/null; fi; touch g$n-$s/poses; fi
  for try in 1 2 3 4 5; do [ $(ls g$n-$s | grep -c ^ok) -gt $last ] && break; node --disable-warning=ExperimentalWarning src/blender.ts "$PWD/src/rende.py" "$PWD/geo/$g-$s.npz" "$PWD/g$n-$s" 100 32 0-$last | tail -1; done
  echo "rendered $s $n $(date +%T)"; wait; paint $s $n $g $last &
done; wait; echo "all done $(date +%T)"

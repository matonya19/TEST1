#!/bin/bash
cd "$(dirname "$0")"
declare -A N=([01]=456 [03]=450 [04]=468)
for id in 01 03 04; do
 n=${N[$id]}; q=$((n/4+1))
 for layer in back front; do
  rm -rf fr_${id}_${layer}
  for k in 0 1 2 3; do a=$((k*q)); z=$(((k+1)*q)); [ $z -gt $n ] && z=$n; node rend.js $id $layer $a $z & done; wait
  echo "$id $layer $(ls fr_${id}_${layer}|wc -l)/$n"
 done
done
echo ALLDONE

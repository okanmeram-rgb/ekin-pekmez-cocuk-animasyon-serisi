#!/bin/bash
# Kalınan yerden devam eden toplu üretim: 4 süreç, 10 karelik değil sahne bazlı parçalar. NM=three klasörü  ./hepsi.sh KARE_KLASÖRÜ
cd "$(dirname "$0")"; D=$1
for k in 0 1 2 3; do P=$(python3 -c "
b=[0]+[round((5.6+5.4*i)*30) for i in range(41)]+[6858]; n=42; a,c=[0,11,21,32,42][$k],[0,11,21,32,42][$k+1]
print(','.join(f'{b[i]}-{b[i+1]}' for i in range(a,c)))"); ( for d in 1 2 3; do node uret.js plan.json zarf.json $D $P && break; done ) > $D.$k.log 2>&1 & done; wait

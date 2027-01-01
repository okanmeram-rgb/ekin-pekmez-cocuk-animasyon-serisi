#!/bin/bash
# Filmi 12 parçada (4 eşzamanlı) üretir ve birleştirir.
mkdir -p parca; rm -f parca/*.mp4; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
seq 0 11 | xargs -P4 -I{} bash -c 'i={}; python3 film.py $((i*1380)) $(((i+1)*1380)) parca/$(printf %02d $i).mp4 2>&1 | grep -v -i fontconf'
for i in $(seq -w 0 11); do echo "file 'parca/$i.mp4'"; done > liste.txt
ffmpeg -y -v error -f concat -safe 0 -i liste.txt -i karisim.wav -map 0:v -map 1:a -c:v copy -af "volume=2.3dB,aresample=192000,alimiter=limit=0.78:level=false,aresample=48000" -ar 48000 -c:a aac -aac_coder fast -b:a 224k -movflags +faststart -shortest 88_Hayvan_ve_Gercek_Sesleri.yarim.mp4 && mv 88_Hayvan_ve_Gercek_Sesleri.yarim.mp4 88_Hayvan_ve_Gercek_Sesleri.mp4 && echo BITTI

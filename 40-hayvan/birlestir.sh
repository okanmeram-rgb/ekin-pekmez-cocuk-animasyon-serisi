#!/bin/bash
# ./birlestir.sh KARE_KLASÖRÜ ÇIKTI.mp4
set -e; cd "$(dirname "$0")"
ffmpeg -y -v error -framerate 30 -start_number 0 -i "$1/%05d.jpg" -i karisim.wav -af "volume=2dB,aresample=192000,alimiter=limit=0.84:level=false,aresample=48000" -c:v libx264 -preset medium -crf 17 -maxrate 16M -bufsize 32M -profile:v high -pix_fmt yuv420p -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 60 -c:a aac -aac_coder fast -b:a 224k -ar 48000 -movflags +faststart -shortest "$2"

# parcalar + miks -> film
cd /opt/yz; K=${1:-k_film.json}; O=${2:-Ekin_ve_Sihirli_Ormanin_Kayip_Sarkisi}.mp4; P=/home/user/ekin-pekmez-cocuk-animasyon-serisi/kayip-sarki
(cd $P && python3 miks.py /opt/yz/$K /opt/yz/film.wav) || exit 1
X="-c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -colorspace bt709 -r 24"
ffmpeg -y -v error -i parca/01a.mp4 -loop 1 -t 4.2 -i baslik.png -filter_complex "[0]fade=in:0:14[a];[1]fade=in:st=0.3:d=0.5:alpha=1,fade=out:st=3.4:d=0.5:alpha=1[b];[a][b]overlay=eof_action=pass" $X parca/01a_b.mp4
N=$(ls parca/36?.mp4 | grep -v _b | tail -1); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $N)
ffmpeg -y -v error -i $N -loop 1 -t $D -i son.png -filter_complex "[1]fade=in:st=0.3:d=0.5:alpha=1[b];[0][b]overlay=shortest=1,fade=out:st=$(echo "$D-0.9"|bc):d=0.9" $X ${N%.mp4}_b.mp4
K=$K python3 - <<'P'
import json,os
K=json.load(open('/opt/yz/'+os.environ["K"]+'')); o=open('/opt/yz/lf.txt','w')
for c in K:
    for p in c['klipler']:
        f='/opt/yz/parca/'+os.path.basename(p['f']); b=f[:-4]+'_b.mp4'; o.write(f"file '{b if os.path.exists(b) else f}'\n")
P
ffmpeg -y -v error -f concat -safe 0 -i lf.txt -i film.wav -af "volume=1.3dB,aresample=192000,alimiter=limit=0.80:level=disabled,aresample=48000" -c:v libx264 -preset fast -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -movflags +faststart $O

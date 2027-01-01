#!/bin/bash
# Render bitince montaj ve kalite denetimi.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
while pgrep -f kaynak/render.sh >/dev/null || pgrep -f '[.]/render.sh' >/dev/null; do sleep 5; done
mkdir -p ../kontrol
python3 montaj.py ../cikti/Ekin_ve_Pekmez_B01_Gizemli_Isikli_Yildiz.mp4 ../ses/karisim.wav && python3 kalite.py ../cikti/Ekin_ve_Pekmez_B01_Gizemli_Isikli_Yildiz.mp4 ../ses/brielle_orijinal.m4a ../ses/karisim.wav ../kontrol && echo HEPSI_BITTI

#!/bin/bash
# render.sh bittikten sonra: hızlı anların gerçek ara kareleri, montaj ve kalite denetimi.
set -e  # adımlar sırayla; var olan dosyalar atlanır
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
mkdir -p ../kontrol ../cikti ../kareler_ara
[ -e hizli.json ] || python3 hizli_kareler.py
python3 film.py ../kareler_ara hepsi --ara hizli.json   # var olan kareler atlanır
F=../cikti/Ekin_ve_Pekmez_B01_Gizemli_Isikli_Yildiz.mp4
python3 montaj.py "$F" ../ses/karisim.wav
python3 kalite.py "$F" ../ses/brielle_orijinal.m4a ../ses/karisim.wav ../kontrol
echo HEPSI_BITTI

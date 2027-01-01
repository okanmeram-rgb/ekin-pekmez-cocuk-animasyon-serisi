#!/bin/bash
# Kaldığı yerden devam eder: var olan kareler atlanır.
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
for i in 1 2 3 4 5; do python3 film.py ../kareler hepsi && { echo BITTI; exit 0; }; echo "yeniden $i"; sleep 3; done; exit 1

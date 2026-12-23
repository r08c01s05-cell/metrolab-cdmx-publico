#!/bin/bash
# Tecnica de telecomunicaciones del PCC: estudiante_mujer (pantalon largo) sin mochila, con chaleco reflectante y casco.
# Usa la pose base ya horneada de cadena2.sh (b26/pre). Salida: b26/gzepp/tecnica_telecom296.glb.gz
set -e
cd /home/claude/work/tools
W=../b26
rm -rf $W/epp $W/jepp $W/rtepp $W/gzepp $W/gepp;mkdir -p $W/epp $W/gepp $W/jepp $W/rtepp $W/gzepp
EPP=sinmochila,chaleco,casco python3 swap_epp.py $W/pre/estudiante_mujer.glb $W/epp/tecnica_telecom.glb >/dev/null 2>&1||echo FALLO_EPP
python3 tirantes_fix.py $W/epp/tecnica_telecom.glb $W/gepp/tecnica_telecom.glb >/dev/null 2>&1||echo FALLO_TIR
python3 glb2json.py $W/gepp $W/jepp >/dev/null
python3 handfit.py $W/jepp
python3 rigclips.py $W/jepp >/dev/null
python3 staffclips.py $W/jepp >/dev/null 2>&1
python3 prep.py $W/jepp $W/rtepp >/dev/null 2>&1
node opt.mjs $W/rtepp $W/gzepp 2>&1|grep "MB glb"

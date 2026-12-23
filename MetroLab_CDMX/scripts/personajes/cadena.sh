#!/bin/bash
# cadena de mujeres: b22/glb (con pelo) -> tirantes -> b23 -> pose base -> clips -> prep. uso: cadena.sh ARM LEG
set -e
cd /home/claude/work/tools
A=${1:-22};L=${2:-6}
for f in ../b22/glb/*.glb;do n=$(basename $f);q=;[ $n = adulta_mayor_mujer.glb ]&&q=quitar;python3 tirantes_fix.py $f ../b23/glb/$n $q >/dev/null 2>&1;done
rm -rf ../b23/json ../b23/rt ../b23/jsonstaff ../b23/rts;mkdir ../b23/json ../b23/rt ../b23/rts
python3 glb2json.py ../b23/glb ../b23/json >/dev/null
python3 restpose.py ../b23/json $A $L >/dev/null
python3 - <<'P'
import json,glob
for f in glob.glob('../b23/json/*.json'):
    J=json.load(open(f));J.pop('_restpose',None);json.dump(J,open(f,'w'))
P
python3 rigclips.py ../b23/json >/dev/null
cp -r ../b23/json ../b23/jsonstaff;python3 staffclips.py ../b23/jsonstaff >/dev/null 2>&1
python3 prep.py ../b23/json ../b23/rt >/dev/null 2>&1;python3 prep.py ../b23/jsonstaff ../b23/rts >/dev/null 2>&1
ls ../b23/rt | wc -l

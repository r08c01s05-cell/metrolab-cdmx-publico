#!/bin/bash
# Mujeres desde cero: pose base primero (JSON), ropa despues sobre el cuerpo ya posado, luego mochila, pelo, tirantes.
# uso: cadena2.sh ARM LEG
set -e
cd /home/claude/work/tools
A=${1:-17};L=${2:-6};W=../b26
rm -rf $W;mkdir -p $W/src $W/json $W/pre0 $W/pre $W/t $W/g1 $W/g2 $W/glb
for p in "oficinista_mujer b11/glb" "usuaria_mujer_a b11/glb" "viajera_mujer b9/o" "adulta_mayor_mujer b5/glb" "usuaria_mujer_b b5/glb" "joven_mujer b11/glb" "estudiante_mujer b11/glb";do
  set -- $p;cp ../$2/$1.glb $W/src/$1.glb;done
python3 glb2json.py $W/src $W/json >/dev/null
python3 restpose.py $W/json $A $L >/dev/null
python3 json2glb.py $W/json $W/pre0
# pesos de la axila suavizados antes de vestir (la ropa hereda los pesos del cuerpo); la mano la rehace handfit.py al final
for f in $W/pre0/*.glb;do n=$(basename $f);AXR=.16 AXI=30 AXA=.8 python3 skinfix.py $f $W/pre/$n >/dev/null 2>&1||echo FALLO_SKIN $n;done
for f in $W/pre/*.glb;do n=$(basename $f);S=;case $n in adulta_mayor_mujer*) S=SWF=0;; esac;env $S python3 swap_epp.py $f $W/t/$n >/dev/null 2>&1||echo FALLO_TOP $n;done   # la abuela tiene el busto pequeno y en punta: sin pegado de tela (SWF=0)
for n in joven_mujer estudiante_mujer;do python3 swap_bolsas.py $W/t/$n.glb $W/g1/$n.glb mochila >/dev/null 2>&1||echo FALLO_BOLSA $n;done
for f in $W/t/*.glb;do n=$(basename $f .glb);[ -f $W/g1/$n.glb ]||cp $f $W/g1/$n.glb;done
for f in $W/g1/*.glb;do n=$(basename $f .glb);m=shell;case $n in oficinista_mujer|usuaria_mujer_a|viajera_mujer);;*)m=nada;;esac;python3 hair_shell.py $f $W/g2/$n.glb $m >/dev/null 2>&1||echo FALLO_PELO $n;done
for f in $W/g2/*.glb;do n=$(basename $f .glb);q=;python3 tirantes_fix.py $f $W/glb/$n.glb $q >/dev/null 2>&1||echo FALLO_TIR $n;done
mkdir -p $W/j2 $W/rt $W/rts;rm -rf $W/j2/* $W/rt/* $W/rts/*
python3 glb2json.py $W/glb $W/j2 >/dev/null
python3 handfit.py $W/j2
python3 rigclips.py $W/j2 >/dev/null
python3 rigidos.py $W/j2 >/dev/null      # bolsas y maleta rigidas (no heredan pesos de muslo ni dedos)
# ropa al sentarse: la tela se calcula sobre el cuerpo sentado y se guarda como morph target 'sentado' (ver sitfix.py); dos mitades en paralelo
python3 sitfix.py $W/j2 usuaria_mujer_b adulta_mayor_mujer viajera_mujer oficinista_mujer >$W/sf1.log 2>&1 &
python3 sitfix.py $W/j2 usuaria_mujer_a estudiante_mujer joven_mujer >$W/sf2.log 2>&1 &
wait
grep -l Traceback $W/sf1.log $W/sf2.log && echo FALLO_SITFIX
mkdir -p $W/j2s;rm -rf $W/j2s/*;cp $W/j2/* $W/j2s/;python3 staffclips.py $W/j2s >/dev/null
python3 prep.py $W/j2 $W/rt >/dev/null 2>&1;python3 prep.py $W/j2s $W/rts >/dev/null 2>&1
ls $W/rt|wc -l;ls $W/glb

./cadena_epp.sh

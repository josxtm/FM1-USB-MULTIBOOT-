set -u
run(){
 n=$1;shift
 echo "$n" "$@" >>logs/series
 WALL=300 bash sim.sh "$@" >logs/$n.log 2>&1
 echo "$n exit=$?" >>logs/series
}
run l1kick lockstep /corpus/fm-kick-0.5.1.fwsc 150 10000 20
FLUSH=100 run l3mini lockstep /corpus/astra-0.1.fwsc 160 10000 20
run l2diag perfdiff /corpus/astra-0.1.fwsc 1000000 10000
for mode in precise perf upstream; do run bench-$mode bench /corpus/astra-0.1.fwsc 30 120 $mode;done

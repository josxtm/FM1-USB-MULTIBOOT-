set -eu
for m in new upstream; do
 dir=run-$m
 mkdir -p tmp/$dir/firmware
 cp corpus/fm-kick-0.5.1.fwsc tmp/$dir/firmware/
 AUTO=1 ENGINE=$m SCRIPT='11000:lcd;14500:right;18500:lcd;21000:left;27000:lcd;34000:quit' WALL=75 bash sim.sh fm1-brick /work/$dir >logs/ui-$m.log 2>&1 || { echo $? >logs/ui-$m.exit; continue; }
 echo 0 >logs/ui-$m.exit
done

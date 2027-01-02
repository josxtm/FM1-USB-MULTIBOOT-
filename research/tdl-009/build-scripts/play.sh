set -eu
for m in new upstream; do
 dir=play-$m
 mkdir -p tmp/$dir/firmware
 cp corpus/fm-kick-0.5.1.fwsc tmp/$dir/firmware/
 AUTO=1 KEYS=play ENGINE=$m SCRIPT='11000:lcd;27000:lcd;44000:quit' WALL=80 bash sim.sh fm1-brick /work/$dir >logs/play-$m.log 2>&1 || { echo $? >logs/play-$m.exit; continue; }
 echo 0 >logs/play-$m.exit
done

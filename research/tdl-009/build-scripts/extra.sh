set -eu
mkdir -p tmp/demo2/firmware
cp corpus/fm-kick-0.5.1.fwsc tmp/demo2/firmware/
SCRIPT='18000:B;23000:lcd;26000:right;32000:lcd;40000:quit' WALL=65 bash sim.sh fm1-brick /work/demo2 >logs/ui2.log 2>&1
echo $? >logs/ui2.exit
for i in 1 2 3; do for m in precise perf upstream; do
 WALL=140 bash sim.sh bench /corpus/fm-kick-0.5.1.fwsc 350 450 "$m" >logs/kick-"$i"-"$m".log 2>&1
done; done
WALL=780 bash sim.sh lockstep /corpus/fm-kick-0.5.1.fwsc 1120 10000 100 >logs/l1kicklong.log 2>&1
echo $? >logs/l1kicklong.exit

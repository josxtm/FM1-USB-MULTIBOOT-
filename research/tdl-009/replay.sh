set -eu
mkdir -p logs
python3 -B code/real.py logs/db >logs/real.log
python3 -B code/real.py logs/db >logs/replay.log
cmp logs/real.log logs/replay.log
python3 -B code/demo.py logs/sim publish >logs/publish.log
python3 -B code/demo.py logs/sim recover >logs/recover.log
cmp logs/publish.log logs/recover.log
sha256sum logs/{real,replay,publish,recover}.log logs/{db,sim}/receipts.json

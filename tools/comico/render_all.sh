#!/bin/sh
cd /home/claude/wifi
python3 -c "
import json;tl=json.load(open('timeline.json'))
for o in sorted(tl,key=lambda o:-o['N']): print(o['i'],o['N'])" | xargs -P ${PAR:-2} -n 2 sh -c 'rm -rf frames/L$(printf %02d $0); s=$(date +%s); python3 shots.py $0 anim $1 > logs/r$0.txt 2>&1; echo "L$0 N=$1 $(( $(date +%s)-s ))s rc=$?" >> logs/done.txt'
echo ALLDONE >> logs/done.txt

#!/bin/sh
# completa tutte le scene a blocchi (riprende dai fotogrammi mancanti)
cd /home/claude/wifi
while ! grep -q ALLDONE logs/done.txt 2>/dev/null; do sleep 20; done
rm -rf frames/L04
python3 -c "
import json;tl=json.load(open('timeline.json'))
for o in sorted(tl,key=lambda o:-o['N']): print(o['i'],o['N'])" > logs/todo.txt
cat logs/todo.txt | xargs -P 2 -n 2 sh -c 'for k in 1 2 3 4 5 6; do n=$(ls frames/L$(printf %02d $0) 2>/dev/null | wc -l); [ $n -ge $1 ] && break; python3 shots.py $0 anim $1 >> logs/f$0.txt 2>&1; done; echo "fill L$0 $(ls frames/L$(printf %02d $0) | wc -l)/$1" >> logs/done.txt'
echo FINISHED >> logs/done.txt

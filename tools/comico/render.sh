#!/bin/sh
# render di tutte le scene a blocchi di 40 fotogrammi (llvmpipe va in crash dopo ~85), riprende dai mancanti
cd /home/claude/batt
python3 -c "
import json;tl=json.load(open('timeline.json'))['shots']
for o in sorted(tl,key=lambda o:-o['N']): print(o['i'],o['N'])" > logs/todo.txt
cat logs/todo.txt | xargs -P ${PAR:-2} -n 2 sh -c 'for k in 1 2 3 4 5 6 7 8; do n=$(ls frames/L$(printf %02d $0) 2>/dev/null | wc -l); [ $n -ge $1 ] && break; python3 shots.py $0 anim $1 >> logs/r$0.txt 2>&1; done; echo "L$0 $(ls frames/L$(printf %02d $0) | wc -l)/$1" >> logs/done.txt'
echo FINISHED >> logs/done.txt

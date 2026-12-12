#!/bin/sh
W=/home/claude/mw-work/009; D=/home/claude/meisterwerk-/videos/009-stuttgart21
while ! grep -q "halle_zug" $W/render.log; do sleep 20; done
pkill -f run_queue.sh; pkill -f "scenes.py thumb"; sleep 2
for dir in $(cat $W/rerender.txt); do
  line=$(grep "/r/$dir " $W/render_queue.txt); set -- $line; scn=$1; var=$2; out=$3; n=$4
  rm -rf $out; mkdir -p $out
  python3 $D/scenes.py $scn $var $out $n > $out/log.txt 2>&1 < /dev/null
  cnt=$(ls $out/f_*.png 2>/dev/null | wc -l); [ "$cnt" -ge "$n" ] && touch $out/.done && echo "$(date +%H:%M) re-done $out" >> $W/render.log || echo "$(date +%H:%M) re-FAIL $out" >> $W/render.log
done
echo "$(date +%H:%M) RERENDER ENDE" >> $W/render.log

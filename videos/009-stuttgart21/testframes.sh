#!/bin/sh
# je Szene/Variante ein Testbild (mittleres Bild) -> W/test/
W=/home/claude/mw-work/009; D=/home/claude/meisterwerk-/videos/009-stuttgart21
mkdir -p $W/test
grep -v "^bg" $W/render_queue.txt | awk '{print $1, $2, $4}' | sort -u -k1,2 | while read scn var n; do
  out=$W/test/${scn}_${var}; [ -f $out/done ] && continue; mkdir -p $out
  start=$(date +%s); nice -n 19 python3 $D/scenes.py $scn $var $out $n x $((n/2)) > $out/log.txt 2>&1 < /dev/null; echo "$scn $var $(( $(date +%s)-start ))s" >> $W/test/times.txt; touch $out/done
done
echo ENDE >> $W/test/times.txt

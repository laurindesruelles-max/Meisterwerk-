#!/bin/sh
# je Szene/Variante ein Testbild (mittleres Bild) -> W/test/
W=/home/claude/mw-work/007; D=/home/claude/meisterwerk-/videos/007-fehmarnbelt-tunnel
mkdir -p $W/test
grep -v "^bg" $W/render_queue.txt | awk '{print $1, $2, $4}' | sort -u -k1,2 | while read scn var n; do
  out=$W/test/${scn}_${var}; [ -f $out/done ] && continue; mkdir -p $out
  start=$(date +%s); python3 $D/scenes.py $scn $var $out $n x $((n/2)) > $out/log.txt 2>&1; echo "$scn $var $(( $(date +%s)-start ))s" >> $W/test/times.txt; touch $out/done
done
echo ENDE >> $W/test/times.txt

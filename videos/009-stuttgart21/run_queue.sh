#!/bin/sh
# Idempotente Render-Queue: überspringt fertige Shots (.done), Blender überspringt vorhandene Frames (use_overwrite=False)
W=/home/claude/mw-work/009; D=/home/claude/meisterwerk-/videos/009-stuttgart21
while read scn var out n still; do
  [ -z "$scn" ] && continue
  [ -f "$out/.done" ] && continue
  mkdir -p "$out"
  if [ "$still" = "still" ]; then python3 $D/scenes.py $scn $var $out 1 still > $out/log.txt 2>&1 < /dev/null
  else python3 $D/scenes.py $scn $var $out $n > $out/log.txt 2>&1 < /dev/null; fi
  cnt=$(ls $out/f_*.png 2>/dev/null | wc -l)
  if [ "$cnt" -ge "$n" ]; then touch $out/.done; echo "$(date +%H:%M) done $out" >> $W/render.log; else echo "$(date +%H:%M) FAIL $out ($cnt/$n)" >> $W/render.log; fi
done < $W/render_queue.txt
echo "$(date +%H:%M) QUEUE ENDE" >> $W/render.log

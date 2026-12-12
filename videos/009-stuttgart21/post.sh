#!/bin/sh
# Nach dem Rendern: Clips interpolieren, Motion-Clips (ohne Blender-Last), Video in 3 Teilen komponieren, zusammensetzen, mischen
set -e
D=/home/claude/meisterwerk-/videos/009-stuttgart21; W=/home/claude/mw-work/009
cd $D
python3 queue.py > /dev/null
for d in $(cat $W/rerender.txt $W/rerender2.txt); do rm -f $W/c/$d.mp4; done
python3 main.py prep >> $W/post.log 2>&1
python3 main.py motion >> $W/post.log 2>&1
END=$(python3 -c "import json;print(json.load(open('$W/timeline.json'))['end'])")
python3 main.py part p1 0 210 >> $W/post.log 2>&1 &
python3 main.py part p2 210 420 >> $W/post.log 2>&1 &
wait
python3 main.py part p3 420 $END >> $W/post.log 2>&1
printf "file '$W/parts/p1.mp4'\nfile '$W/parts/p2.mp4'\nfile '$W/parts/p3.mp4'\n" > $W/parts/list.txt
ffmpeg -y -v error -f concat -safe 0 -i $W/parts/list.txt -c copy $W/video_stumm.mp4
python3 mix.py $W/video_stumm.mp4 $W/FINAL.mp4 >> $W/post.log 2>&1
echo POST_ENDE >> $W/post.log

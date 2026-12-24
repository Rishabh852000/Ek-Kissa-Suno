#!/bin/bash
# usage: bash tools3d/render.sh episode.json work_dir [gpu backend]   (restarts by itself when the graphics driver gives up or hangs; finished frames are kept)
B=/c/Users/risha/blender/blender-5.3.1-windows-x64/blender.exe; G=${3:-opengl}
for try in $(seq 1 60); do
  "$B" --gpu-backend $G -b --factory-startup -P tools3d/scene3d.py -- "$1" "$2" > "$2/log.txt" 2>&1 & P=$!
  last=-1; still=0
  while kill -0 $P 2>/dev/null; do
    sleep 5; n=$(ls "$2/frames" | wc -l); if [ "$n" = "$last" ]; then still=$((still+1)); else still=0; fi; last=$n
    [ $still -ge 14 ] && { echo "run $try hung at $n frames"; kill -9 $P; break; }
  done
  wait $P 2>/dev/null; c=$?
  grep -q "^ALL DONE" "$2/log.txt" && { echo "ALL DONE after $try run(s)"; exit 0; }
  echo "run $try stopped, code $c, $(ls "$2/frames" | wc -l) frames, $(grep -m1 'GPU LOST' "$2/log.txt")"; sleep 6
done
exit 1

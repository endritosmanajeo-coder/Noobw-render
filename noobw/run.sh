#!/bin/bash
# NOOB W — render "Noob vs Pro in Steal an Egg" on Kaggle (GPU T4 x2, Internet ON)
set -e
W=/kaggle/working; PK=$(cd "$(dirname "$0")" && pwd); cd $W
apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libxrender1 libxxf86vm1 libxfixes3 libgl1 libegl1 > /dev/null 2>&1 || true
if [ ! -x blender/blender ]; then
  echo "Downloading Blender..."; wget -q https://download.blender.org/release/Blender5.0/blender-5.0.1-linux-x64.tar.xz
  tar xf blender-5.0.1-linux-x64.tar.xz && mv blender-5.0.1-linux-x64 blender && rm blender-5.0.1-linux-x64.tar.xz
fi
N=$(python -c "import json;print(int(json.load(open('$PK/timeline.json'))['end']*30))"); H=$((N/2)); NG=$(nvidia-smi -L | wc -l)
echo "Rendering $N frames on $NG GPU(s)..."
if [ "$NG" -ge 2 ]; then
  CUDA_VISIBLE_DEVICES=0 GPU=1 OUT=$W/fr blender/blender -b -noaudio -P $PK/noobw.py -- frames 0 $H > r0.log 2>&1 &
  CUDA_VISIBLE_DEVICES=1 GPU=1 OUT=$W/fr blender/blender -b -noaudio -P $PK/noobw.py -- frames $H $N > r1.log 2>&1 &
else
  GPU=1 OUT=$W/fr blender/blender -b -noaudio -P $PK/noobw.py -- frames 0 $N > r0.log 2>&1 &
fi
while [ $(jobs -r | wc -l) -gt 0 ]; do sleep 30; echo "frames done: $(ls $W/fr/*.png 2>/dev/null | wc -l) / $N"; done
wait
D=$(ls $W/fr/*.png | wc -l); if [ "$D" -lt "$N" ]; then echo "RENDER FAILED, log:"; tail -30 r0.log; exit 1; fi
python $PK/post.py $W/fr $W/noobw_steal_an_egg.mp4
rm -rf $W/ov
echo "✅ DONE -> Output tab: noobw_steal_an_egg.mp4"

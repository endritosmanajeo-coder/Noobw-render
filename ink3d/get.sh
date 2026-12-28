# real human movements, CMU Graphics Lab Motion Capture Database (free for all uses), BVH by B. Hahne
for n in "$@"; do s=$(printf "%03d" $((10#${n%%_*}))); [ -s bvh/$n.bvh ] || curl -s -f -o bvh/$n.bvh "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$s/$n.bvh" || echo "missing $n"; done

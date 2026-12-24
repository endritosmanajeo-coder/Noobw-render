#!/bin/bash
# strip.sh out W shot:t0:t1:n ...  -> one row per shot
cd /home/claude/p38; o=$1; w=$2; shift 2; L=""; N=8; for q in "$@"; do IFS=: read s a b n <<< "$q"; L="$L$(python3 -c "
a,b,n=$a,$b,$n
print(','.join('$s:%.3f' % (a+(b-a)*i/(n-1)) for i in range(n)))"),"; N=$n; done; COLS=$N timeout 590 python3 shots.py stills ${L%,} $o $w 2>&1 | grep -E "Error|line " | tail -5

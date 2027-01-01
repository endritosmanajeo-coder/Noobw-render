cd /home/claude/p57; for f in head57 set57 lid57 shots57 run57; do cat $f.py; echo; done > shots.py; python3 -m py_compile shots.py && echo ok

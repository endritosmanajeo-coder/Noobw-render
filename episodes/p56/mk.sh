cd /home/claude/p56; for f in head56 set56 giant56 down56 shots56 run56; do cat $f.py; echo; done > shots.py; python3 -m py_compile shots.py && echo ok

cd /home/claude/p58; for f in head58 hall58 set58 cast58 shots58 run58; do cat $f.py; echo; done > shots.py; python3 -m py_compile shots.py && echo ok

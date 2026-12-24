#!/bin/bash
cd /home/claude/p38; M=/dev/shm/p38
python3 finish38.py part 3
while [ ! -f $M/part_1.mkv ]; do sleep 2; done
python3 finish38.py join $M/film.mp4; python3 /home/claude/p37/check37.py $M/film.mp4; ls -la $M/film.mp4; echo FINDONE

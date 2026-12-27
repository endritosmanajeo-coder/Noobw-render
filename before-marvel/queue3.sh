#!/bin/bash
cd /home/claude/p44
full() { [ $(ls f/$1 2>/dev/null | wc -l) -ge $2 ]; }
for k in 1 2 3; do full S06a 62 || nice -n 6 python3 panther_shots.py all > panther.log 2>&1; done; echo panther done
for k in 1 2 3; do full S04b 80 || nice -n 6 python3 robot.py b > robot.log 2>&1; done; echo robot b done
for k in 1 2 3; do full S04a 44 || nice -n 6 python3 robot.py a >> robot.log 2>&1; done; echo robot a done
for k in 1 2 3; do full S01 78 || nice -n 6 python3 spider_shots.py S01 > spider.log 2>&1; full S02 58 || nice -n 6 python3 spider_shots.py S02 >> spider.log 2>&1; done; echo spider done

#!/bin/bash
cd /home/claude/p44
for k in 1 2 3; do [ $(ls f/S01 2>/dev/null | wc -l) -ge 78 ] || nice -n 4 python3 spider_shots.py S01 > spider.log 2>&1; done; echo spider done
for k in 1 2 3; do [ $(ls f/S06a 2>/dev/null | wc -l) -ge 62 ] || nice -n 4 python3 panther_shots.py all > panther.log 2>&1; done; echo panther done

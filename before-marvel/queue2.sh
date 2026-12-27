#!/bin/bash
# renders finished shots one after the other; every script keeps the pictures that exist
cd /home/claude/p44
while [ $(ls f/S05b | wc -l) -lt 64 ]; do sleep 2; done; sleep 4
for k in 1 2 3; do nice -n 6 python3 panther_shots.py all > panther.log 2>&1; [ $(ls f/S06a 2>/dev/null | wc -l) -ge 62 ] && break; done
echo panther done

for k in 1 2 3; do nice -n 6 python3 spider_shots.py S01 > spider.log 2>&1; nice -n 6 python3 spider_shots.py S02 >> spider.log 2>&1; [ $(ls f/S02 2>/dev/null | wc -l) -ge 58 ] && break; done
echo spider done

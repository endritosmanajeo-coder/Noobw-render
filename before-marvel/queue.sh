#!/bin/bash
# renders finished shots one after the other; every script keeps the pictures that exist
cd /home/claude/p44
for k in 1 2 3; do nice -n 6 python3 thor_shots.py a > thor.log 2>&1; nice -n 6 python3 thor_shots.py b >> thor.log 2>&1; [ $(ls f/S05b 2>/dev/null | wc -l) -ge 64 ] && break; done
echo thor done
for k in 1 2 3; do nice -n 6 python3 panther_shots.py all > panther.log 2>&1; [ $(ls f/S06a 2>/dev/null | wc -l) -ge 62 ] && break; done
echo panther done

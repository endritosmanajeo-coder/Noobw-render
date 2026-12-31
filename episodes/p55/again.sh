#!/bin/bash
# my painter takes the new code: stop it, throw away the empty placeholder, the loop in go55.sh starts it again
cd /home/claude/p55; P1=$(pgrep -f "python3 shots.py render 0 21"); [ -n "$P1" ] && kill $P1; sleep .6; find out/fr -name 'g_*.jpg' -size 0 -delete; sleep ${1:-30}; tail -1 out/go.log; ls out/fr | wc -l

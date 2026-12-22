#!/bin/bash
# hold.sh stop|go : pauses my own render of video 4 while something short needs the whole machine, and lets it go on
for p in $(pgrep -f "^python3 shots.py render"); do [ "$(readlink /proc/$p/cwd)" = "/home/claude/p32" ] && kill -$([ "$1" = stop ] && echo STOP || echo CONT) $p; done

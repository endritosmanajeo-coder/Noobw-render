#!/bin/bash
# hold.sh stop|go : pauses my own render (video 6 = p34, video 7 = p35, video 8 = p36) while something short needs the whole machine, and lets it go on
for p in $(pgrep -f "^python3 shots.py render"); do case "$(readlink /proc/$p/cwd)" in /home/claude/p34|/home/claude/p35|/home/claude/p36|/home/claude/p33) kill -$([ "$1" = stop ] && echo STOP || echo CONT) $p;; esac; done

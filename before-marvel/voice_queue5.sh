#!/bin/bash
cd /home/claude/p44
while pgrep -f "^/bin/bash ./queue[345].sh" > /dev/null; do sleep 3; done
date +%H:%M:%S; python3 say3.py > say3.log 2>&1; date +%H:%M:%S; python3 hear3.py > hear3.log 2>&1; date +%H:%M:%S; echo voice done

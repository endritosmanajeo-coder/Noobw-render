#!/bin/bash
cd /home/claude/p44; while pgrep -f "qA.sh W08" > /dev/null; do sleep 3; done; ./qA.sh W09 W06

#!/bin/bash
cd /home/claude/p44
python3 say4.py > say4.log 2>&1; python3 hear4.py > hear4.log 2>&1; echo voice done

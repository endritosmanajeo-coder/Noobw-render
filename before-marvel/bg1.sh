#!/bin/bash
cd /home/claude/p44

nice -n 10 python3 ep2_3d.py go E13 E14 E01 E07 > bg_3d.log 2>&1
echo done

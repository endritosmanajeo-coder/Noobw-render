#!/bin/bash
cd /home/claude/p44; for s in $@; do for k in 1 2 3; do python3 - $s <<'P' && break
import sys, os, glob; n = {'W01':78,'W02':120,'W03':76,'W04':112,'W05':102,'W06':66,'W07':140,'W08':182,'W09':118,'W10':136}[sys.argv[1]]; sys.exit(0 if len(glob.glob(f'/home/claude/p44/f/{sys.argv[1]}/*.jpg')) >= n else 1)
P
nice -n 3 python3 bw.py go $s > go_$s.log 2>&1; done; echo $s done; done

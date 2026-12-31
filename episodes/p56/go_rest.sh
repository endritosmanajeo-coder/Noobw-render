#!/bin/bash
# when the second painter has finished its list it helps with the new window shot and the ending
cd /home/claude/p56; while [ ! -f out/done_b ]; do sleep 20; done; rm -f /home/claude/p56/out/done_b; ./go56b.sh "5,21,20,19,18,17,16,11,12" 1

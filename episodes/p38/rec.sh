#!/bin/bash
# keeps recording until every take is there (python3 say.py may be stopped when memory is short)
cd /home/claude/p38; for i in 1 2 3 4 5 6; do [ -d /dev/shm/qbase ] || python3 -c "
from huggingface_hub import snapshot_download
snapshot_download('Qwen/Qwen3-TTS-12Hz-0.6B-Base', local_dir='/dev/shm/qbase')" > /dev/null 2>&1; python3 say.py ${1:-1,2,3} ${@:2} >> /dev/shm/p38/say.log 2>&1; grep -q "ALLDONE ${LAST:-3}" /dev/shm/p38/say.log && break; sleep 2; done; rm -rf /dev/shm/qbase; echo RECDONE >> /dev/shm/p38/say.log

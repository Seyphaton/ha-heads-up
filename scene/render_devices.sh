#!/bin/bash
cd "$(dirname "$0")/../work"; for n in ${*:-intro banner popup push speech email inbox}; do rm -rf seq/dev_$n; blender -b -P ../scene/devices.py -- $n "$PWD/seq/dev_$n" > "seq/$n.log" 2>&1; done; echo done

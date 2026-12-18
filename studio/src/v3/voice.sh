#!/bin/bash
set -eu
if [ -x .voice/bin/python ]; then
 export KOKORO=${KOKORO:-.models/kokoro-en-v0_19}
 exec .voice/bin/python src/v3/speech.py "$@"
elif [ -d /workspace/studio/old ]; then
 export LD_LIBRARY_PATH=/workspace/studio/core/sherpa_onnx/lib PYTHONPATH=/workspace/studio/old
fi
python src/v3/speech.py "$@"

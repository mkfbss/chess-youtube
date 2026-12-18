#!/bin/bash
set -eu
export EPISODE=${EPISODE:-wrong-crown}
out=out/$EPISODE
python src/v3/preflight.py
python src/v3/validate.py
if [[ ! -s episodes/$EPISODE/takes/00.wav || ${REVOICE:-0} = 1 ]]; then
 bash src/v3/voice.sh production
fi
python src/v3/score.py
python src/v3/compile.py
if [[ $EPISODE = wrong-crown ]];then
 python src/v3/animatic.py
 blender -b -t 3 --python-exit-code 1 -P src/v3/geometry.py -- "$out/meshes.npz"
 python src/v3/stage.py
 mkdir -p ../gambit-noir
 python src/v3/poster.py
fi
if [[ $1 = preview ]];then node src/v3/render.cjs preview;exit;fi
node src/v3/render.cjs
bash src/v3/mux.sh
python src/v3/qc.py

#!/usr/bin/env bash
set -eu
mkdir -p .models
cd .models
model=kokoro-en-v0_19
archive="$model.tar.bz2"
if [ ! -f "$archive" ]; then
  curl -fLSs "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$archive" -o "$archive.part"
  mv "$archive.part" "$archive"
fi
echo "912804855a04745fa77a30be545b3f9a5d15c4d66db00b88cbcd4921df605ac7  $archive" | sha256sum -c -
tar -xjf "$archive"

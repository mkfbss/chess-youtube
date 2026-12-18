set -eu
id=${EPISODE:-wrong-crown}
out=out/$id
mkdir -p ../gambit-noir
ffmpeg -y -v error -i "$out/picture.mp4" -i "$out/master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -colorspace bt709 -color_trc bt709 -color_primaries bt709 "../gambit-noir/the-$id.mp4"
cp "$out/the-$id.srt" "$out/the-$id.vtt" ../gambit-noir/

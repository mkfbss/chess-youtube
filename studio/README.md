# Gambit Noir Studio

**Betrayal** is a vertical chess thriller, 54 seconds at 24 fps. The master is 1080 × 1920. This is a constructed exercise in smothered mate. The position is legal and the line is checked by chess.js and Stockfish 19 Lite.

## Edit or export

Open this directory in a terminal. Node 24 was used for the pilot. The motion graphics, finished Blender frames, original board art, voice takes and music mix are included. No TTS account or 3D render is needed to edit the timeline.

    npm ci
    npm test
    npm run studio
    npm run render

Use Remotion Studio to scrub the Betrayal composition. The render writes out/pilot.mp4. On the original Cloud machine use the installed Chromium:

    HOME=/workspace/studio npm run render -- --browser-executable=/usr/lib/chromium/chromium

The first render on another computer may download Chrome Headless Shell. Use a local Chromium binary with the flag above if preferred.

## What to change

- index.jsx contains camera cuts, keyframes, timed moves, captions and typography. Frame numbers 1014 through 1043 use the Blender tracking shot. Keep the board still enough to calculate while the countdown runs.
- check.cjs builds game.json from the starting FEN and the algebraic move sequence. Edit the position and moves there for a new episode. Update the matching fixture in verify-engine.cjs, timings, highlights, narration and cutaways. This pilot is hand-directed for its puzzle.
- set.py creates the 3D set, procedural chessmen, materials, lights and camera animation in Blender 4.3.2. From this folder run npm run blender to render all shots into public. The tracking shot uses 585 × 910 frames, with 900 × 1400 for the other Blender plates. Remotion scales them for the vertical composition.
- narration.txt stores start seconds, voice speed and text, separated by a vertical bar. To use a human narrator, replace the numbered takes with corresponding mono 24 kHz WAVs and run npm run audio. Keep the gaps between lines. The mix script checks for overlapping narration and regenerates cues.json.
- mix.py generates the score, heartbeat, impacts, movement sounds and stereo mix from scratch. The on-screen word emphasis uses estimated timing within each take.

## Regenerate the voice locally

Optional. Use Python 3.12 and a virtual environment. From this directory:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    bash install-voice.sh
    python voice.py
    npm run audio

The helper checks the download against the SHA-256 of the model archive used for production. Set KOKORO to an existing extracted model directory to skip the download. On the original machine the model and packages are available with:

    KOKORO=/workspace/studio/kokoro-en-v0_19 LD_LIBRARY_PATH=/workspace/studio/core/sherpa_onnx/lib PYTHONPATH=/workspace/studio/old python voice.py

## Rights and credits

Narration is synthetic, using speaker 4 of the English Kokoro v0.19 package distributed by sherpa-onnx. See KOKORO-LICENSE.txt (Apache 2.0) and https://huggingface.co/hexgrad/Kokoro-82M. No per-minute voice service. Model weights are not included. The visuals, score and effects were created for this production. No commercial music or stock video is required.

Remotion 4.0.550 permits free commercial video creation for individuals, nonprofits and for-profit organizations of up to three employees. Larger for-profit organizations should review the company license at https://www.remotion.dev/docs/license. Dependencies are installed separately under their own licenses.

## Check the output

With FFmpeg and FFprobe on PATH, run python qc.py after rendering. Confirm the positions and title placement from out/review.jpg. The prepared pilot plays as follows.

| Time | Sequence |
| --- | --- |
| 00:00 | Black king and rook, macro closeups |
| 00:08 | Knight checks, then opens a double check |
| 00:22 | The white rook cuts off f8 |
| 00:27 | Find the mate in two |
| 00:35 | Queen sacrifice and forced rook capture |
| 00:47 | Smothered mate |
| 00:51 | Channel signature |

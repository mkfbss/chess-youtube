# The Wrong Crown · production review

**Delivery** 48.000 s, 1,440 frames, 1080 × 1920, 30 fps progressive. H.264 yuv420p BT.709 with fast-start MP4 and 48 kHz stereo AAC. 10,390,418 bytes. SHA-256 fcdbf3396246f1750ae7f3c3e8aa5d2fb6e2a07fa411a9988e243ddb87214e02. Downloaded from GitHub after upload, compared byte for byte and decoded through the end including audio. No YouTube publication.

## Review of the earlier cuts

The two 54 s, 24 fps Betrayal pilots share the narrative and timed voice approach. Their encoded loudness measured −14.9 and −15 LUFS, peaks −2.1 and −2.2 dBTP, ranges 4.1 and 4.0 LU. Both have four quiet gaps over 250 ms during calculation. The original centre was (506,906). V2 corrected it to (540,960). V2 spends about 66% on analysis, including a 27.1 s continuous run. Its lower-rate camera work, repeated views, partially revealed opening type and wipes across play weakened the sense of physical consequence. Fixed estimated caption timing made revisions fragile. Source probes, regular samples and eight motion strips per film are in review.

## Editorial decisions

- 0–10 s. A gold crown descends, catches red light and backs away. The invitation precedes the cost. The opening silhouette reads at phone size. The pawn, king and rising camera locate the conflict.
- 10–18 s. Four options and a steady full position. Four separate ticks leave room to calculate. No logo intro or camera drift.
- 18–30 s. A queen lands at frame 573. The warm portrait rewards the expected choice. Five exits close at 659, 681, 704, 726 and 761. The last line reaches a6. The score recedes, with a measured 790 ms gap below −45 dB before the stalemate line. No check and no legal move means a draw.
- 30–42 s. Reverse the promotion. The rook lands at 1046. Its horizontal control leaves a6 lit. King arrives at 1166. The tracking camera follows the rook partway, the diagram finishes the same move and the low impact lands at 1260. The friction cues bridge the two views.
- 42–48 s. The mate markers and matched three-square crops explain exactly one missing diagonal. The final crown matches the first framing. The compact comparison is the densest phone shot. The opening is designed for curiosity, with no audience performance claims.

## Validation

The supplied constructed FEN is 8/k1P5/2K5/8/8/8/8/8 w - - 0 1. Stockfish 19 lite at depth 16 reports mate in two. chess.js and python-chess agree on legal moves, attack maps and outcomes. Syzygy WDL was checked for all nine legal first moves. 1.c8=Q stalemates. 1.c8=B and 1.c8=N+ leave insufficient material. 1.c8=R! Ka6 2.Ra8# is forced. White's king covers b6 and b7. The rook covers a8 and b8. The queen also attacked a6 via b7. Kd6 and Kd7 win too, so the question explicitly asks about promotions.

Blender 4.3.2 evaluated meshes, including a new hollow jeweled coronet, felt bases, clock and board. EGL/ModernGL with Mesa llvmpipe rendered the moving geometry, depth blur, reflections and approximate contact shadows. The CPU benchmark took about two seconds for twelve frames and 69 s for 469 full-size frames. No Cycles final pass. Remotion 4.0.550 composed typography, legal positions, movement, cues and cuts. FFmpeg encoded and inspected the result. The render uses the same three-note motif across score and finish. Master WAV −15 LUFS, −2.1 dBTP. Encoded −15.1 LUFS, −2.1 dBTP, 3.5 LU range. Stems have independent gain before bus processing.

Decoded every frame. No off-centre single boards in 881 measurements and no flagged within-shot luma flashes. The strongest motion is the rising camera. Low-motion intervals coincide with the suspended crown, decision, reading and comparison beats. Inspected sampled images, dense motion strips for all eight beats, phone overlays and artwork. Corrected crown framing, a rook obstruction, excessive highlights, wording, a speech overlap and thumbnail text over the rook. Full and detail views share the 864 px square. Paired insets deliberately use different bounds. Simulated controls can touch the outer right file. The relevant squares and subtitles stay clear. Actual platform controls vary.

Kokoro en v0.19 via Sherpa ONNX, speaker 4, rendered in 24 phrase takes. A, B and C use speakers 3, 4 and 9. B supplied the production voice with new line rates and pauses. Selection was based on timing and recognition, with no subjective listening. The auditions show some recognition ambiguity on stalemate. Local Whisper tiny.en recognized the final isolated and encoded lines with spacing variations on stalemate and coordinates. Peak onset offset 21 ms. Last caption ends 40 frames before cut. The mix uses high-pass filtering, adaptive high-band reduction, dynamics and music ducking. No overlapping takes. Listen on a phone before release to judge naturalness, sibilance and balance. No human narrator or editor was hired.

## Readiness

Commercial review remains open. The installed Apache-2.0 Kokoro bundle permits commercial model use. No individual speaker release or separate generated-output guarantee was verified. No reference, cloning or watermark removal. Confirm legacy artwork ownership, speaker terms and Remotion eligibility or substitute cleared recorded narration. The installed Remotion licence covers individuals, nonprofits and for-profit organizations with at most three employees. Larger commercial organizations need a company licence. See asset-licences.json and the included notices. No software binaries, engine weights or model weights are redistributed.

The reusable study layout was previewed at 1920 × 1080 using an Academy starter. No full-length production or Qwen synthesis was tested. New studies can use the shared board and cue system. Pilot camera paths and tactical overlays are specific to this story. See V3.md for installation, commands, alternatives and scope.

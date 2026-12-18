# The Wrong Crown · Qwen voice auditions

Play [all three in sequence](compare.mp3) or download individual files. These are isolated audition takes with new copy. No music, effects, cloned voices, reference recordings or changes to the released film.

| Speaker | Direction | Listen | Edit |
| --- | --- | --- | --- |
| Ryan | Excited live call with a sharp reversal | [MP3](ryan.mp3) | [24-bit WAV](ryan.wav) |
| Aiden | A knowing, conversational delivery with a quieter payoff | [MP3](aiden.mp3) | [24-bit WAV](aiden.wav) |
| Vivian | Playful challenge with a lift on the question | [MP3](vivian.mp3) | [24-bit WAV](vivian.wav) |

> Go on, take the queen. Feels good, right? You just threw away a win! His king can't move, and he's not in check. Stalemate. Now choose the rook. One escape, then checkmate!

Each read was generated as one continuous scene with a dedicated style instruction. The edits shorten the gaps, preserve brief breaths, adjust tempo without shifting pitch and match playback levels. The comparison leaves 0.55 seconds between voices. Original generation rate was 24 kHz mono. WAVs preserve that rate and use 24-bit export after processing.

## Cost and commercial review

Local inference, no paid service or per-use fee. Qwen3-TTS 12Hz 1.7B CustomVoice and tokenizer are identified as Apache 2.0 by the [engine documentation](https://github.com/ServeurpersoCom/qwentts.cpp#license). See the [Qwen repository licence](https://github.com/QwenLM/Qwen3-TTS/blob/main/LICENSE). Apache 2.0 permits commercial model use. The engine is MIT licensed. The preset voice output rights for monetized videos have not been separately confirmed. See [Qwen issue 385](https://github.com/QwenLM/Qwen3-TTS/issues/385) and [issue 353](https://github.com/QwenLM/Qwen3-TTS/issues/353). Treat these files as auditions pending clearance before monetization.

The local CPU build used [qwentts.cpp](https://github.com/ServeurpersoCom/qwentts.cpp/tree/f7e9ad57e01b2fb6a3f55785d683e09a19cc0153) and [Q8_0 GGUF files](https://github.com/Krudims/krudom-tts-assets/releases/tag/v1.0.0). Both files passed the distributor's SHA-256 checks. No weights or executables are included.

## Timing

| Start in comparison | Read | Duration | Words/minute | Longest gap below −40 dB |
|---|---|---:|---:|---:|
| 0.00 s | Ryan | 11.37 s | 169 | 147 ms |
| 11.92 s | Aiden | 10.04 s | 191 | 144 ms |
| 22.51 s | Vivian | 10.52 s | 182 | 139 ms |

All three WAVs measured −16 LUFS integrated. Whisper small.en recovered the intended words on the exported MP3s, including the chess terms, with a spacing variation for “stalemate.” Final performance and accent need a listening check.

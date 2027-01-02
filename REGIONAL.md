# Regional Bangla wording · v1.2.0

Six invented four-turn interviews explore regional forms in Bangla script. Setting names describe the intended inspiration. No native speaker verified the wording or pronunciation. One synthetic voice read every line separately. The scripts vary in content and length. These numbers cannot rank dialects or establish field accuracy. No participant interviews were used.

## How to read the comparison

W means regional Whisper Medium. T means TinyASR Bengali. Lower character and word error rates (CER and WER) indicate closer spelling to the script. Text counts show how often each model returned a nonempty reading. Different and Same count the wording flags when TinyASR returned text. Empty TinyASR results trigger a separate review flag.

| Setting | W CER % | W WER % | W text | T CER % | T WER % | T text | Different | Same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sylhet | 20.0 | 68.8 | 4 | 22.7 | 75.0 | 4 | 4 | 0 |
| Chattogram | 28.8 | 72.2 | 4 | 21.2 | 50.0 | 4 | 4 | 0 |
| Noakhali | 17.9 | 38.1 | 4 | 23.2 | 57.1 | 4 | 4 | 0 |
| Barishal | 21.2 | 47.6 | 4 | 23.2 | 57.1 | 4 | 4 | 0 |
| Rangpur | 9.6 | 23.8 | 4 | 10.6 | 28.6 | 4 | 3 | 1 |
| Dhaka | 12.2 | 31.8 | 4 | 13.3 | 36.4 | 4 | 3 | 1 |
| Overall | 17.9 | 45.4 | 24 | 18.9 | 49.6 | 24 | 22 | 2 |

## Interpretation

The engines disagreed on 22 of 24 turns. Both matching readings also differed from their scripts. For example, both changed “কার কাছে শিখছেন এইডা?” to “কার কাছে শিখছেন এই রাগ”. Agreement is unsafe as an automatic approval rule. The comparison alone does not measure whether human correction improves accuracy.

In the Sylhet-inspired question “আইজ কিতা কিনবা?” both systems produced a different wording. In “দুইটা খাতা কিনমু আর কলম লাগব না।” both rendered the final negative particle as “নাম”. The intended meaning can be lost even when both models make the same substitution. In the Dhaka-inspired script, TinyASR turned “আমি দুই বছর ধইরা এই কাম করি” into “আমি দুই বছর ধইরা এই কাম করিনি”, reversing the meaning. Keep regional forms in the verbatim transcript and document uncertain words. Check negation, kinship, numbers and time expressions against the recording before translating.

## Methods

The 24 clips totalled 46.96 seconds before padding. Sherpa-ONNX VITS coqui-bn-custom_female used speaker 0 at speed 1.0. Each clip was converted to mono 16 kHz with 200 ms leading and 375 ms trailing silence. Both engines received the same clips with known boundaries. Whisper used CPU int8, beam 1, maximum length 340, Bengali transcription without timestamps. TinyASR used bn.tzf.gz with Silero VAD and beam 4, counting committed words. The model links are in references/local.md.

After NFC normalisation, case folding, punctuation removal and whitespace normalisation, sum the insertion, deletion and substitution counts across turns and divide by the total reference length. CER uses Unicode code points including spaces. WER uses whitespace-delimited words. Insertions can take scores above 100%. Empty readings count as deletions. Spelling variation and speech synthesis errors can inflate these figures.

Run python score.py from the GitHub source to recalculate this table from fictional.json. It contains scripts, raw model readings and clip hashes. Audio and weights are excluded. The test compares the two transcribers. It does not evaluate speaker separation, English translation, noise or overlapping speech.
